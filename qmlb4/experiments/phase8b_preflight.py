"""Generate an offline, paired Qwen Dev plan and budget. No transport is constructed."""
import argparse
import hashlib
import json
import math
from dataclasses import replace
from pathlib import Path

from qmlb4.classifiers.qwen import QwenZeroShotClassifier, QwenFewShotClassifier
from qmlb4.classifiers.qwen_http import QwenConfig, build_payload, reservation_units, serialize_payload
from qmlb4.classifiers.qwen_phase8b import (
    EXAMPLE_FIELDS, Phase8BFewShotClassifier, Phase8BZeroShotClassifier, PROMPT_VERSION, SELECTION_STRATEGY,
    SYSTEM_PROMPT,
)
from qmlb4.data.dataset import DEFAULT_DATASET, FROZEN_ROWS, SOURCE_SHA256, load_dataset, sha256, source_kinds
from qmlb4.experiments.runner import LABEL_STATUS

METHODS = ("qwen-zero", "qwen-few")


def select_pilot(dev, quotas, seed):
    if dev.empty or not dev["Split"].eq("dev").all():
        raise ValueError("Pilot selection requires Dev rows only")
    # Keep the follow-up cohort free of pilot groups without dropping Dev questions.
    dev = dev.loc[~dev["Group ID"].duplicated(keep=False)]
    kinds = source_kinds(dev["Source"])
    strata = [
        (dev.loc[kinds.eq(kind) & dev["Bloom Label"].eq(label)], count)
        for kind, labels in quotas.items() for label, count in labels.items()
    ]
    # Allocate the most constrained strata first and keep each pilot group unique.
    used_groups, ids = set(), set()
    for pool, count in sorted(strata, key=lambda pair: len(pair[0]) - pair[1]):
        ranked = sorted(zip(pool["Question ID"], pool["Group ID"]), key=lambda pair: (
            hashlib.sha256(f"{seed}:{pair[0]}".encode("utf-8")).digest(), pair[0]))
        eligible = 0
        for question_id, group in ranked:
            if eligible == count:
                break
            if group not in used_groups:
                ids.add(question_id)
                used_groups.add(group)
                eligible += 1
        if eligible != count:
            raise ValueError("Pilot quotas cannot be met with distinct groups")
    return dev.loc[dev["Question ID"].isin(ids)]


def budget(config, models, dev):
    methods = {}
    for method, model in zip(METHODS, models, strict=True):
        wire_bytes = units = 0
        input_estimates = {"bytes_per_token_5": 0, "bytes_per_token_4": 0, "bytes_per_token_3": 0}
        for question, context in zip(dev["Question"], dev["Question Context"], strict=True):
            messages = model.build_messages(question, context)
            payload = build_payload(config, messages)
            wire_bytes += len(serialize_payload(payload))
            units += reservation_units(config, payload)
            message_bytes = sum(len(message["content"].encode("utf-8")) for message in messages)
            for divisor in (5, 4, 3):
                input_estimates[f"bytes_per_token_{divisor}"] += math.ceil(message_bytes / divisor) + 16
        methods[method] = {
            "requests": len(dev), "serialized_payload_bytes": wire_bytes, "reservation_units": units,
            "input_token_scenarios": input_estimates, "output_token_scenario_128": len(dev) * 128,
            "output_token_cap": len(dev) * config.max_output_tokens,
        }
    return {
        "methods": methods,
        "requests": sum(m["requests"] for m in methods.values()),
        "reservation_units": sum(m["reservation_units"] for m in methods.values()),
    }


def paired_order(cohort):
    return [{"question_id": question_id, "methods": list(METHODS if i % 2 == 0 else reversed(METHODS))}
            for i, question_id in enumerate(cohort["Question ID"])]

def order_sha256(order):
    return hashlib.sha256(json.dumps(order, separators=(",", ":")).encode("utf-8")).hexdigest()


def prepare(config_path, output):
    before = sha256(DEFAULT_DATASET)
    if before != SOURCE_SHA256:
        raise ValueError("Frozen dataset hash mismatch")
    spec = json.loads(config_path.read_text(encoding="utf-8"))
    config = QwenConfig(**spec["qwen_config"])
    if spec["execution"] != "offline_preflight_only" or config.retries != 0:
        raise ValueError("Offline plan requires zero retries")
    data = load_dataset(expected_rows=FROZEN_ROWS)
    train, dev = (data.loc[data["Split"].eq(split)] for split in ("train", "dev"))
    pilot = select_pilot(dev, spec["pilot_quotas"], spec["pilot_seed"])
    remaining = dev.loc[~dev["Question ID"].isin(pilot["Question ID"])]
    cohorts = {"pilot": pilot, "remaining": remaining, "full": dev}
    schedules = {name: paired_order(cohort) for name, cohort in cohorts.items()}
    cohort_hashes = {name: order_sha256(order) for name, order in schedules.items()}
    if cohort_hashes != spec["cohort_order_sha256"]:
        raise ValueError("Pilot, remaining or full Dev order differs from the original Phase 8B.1 plan")
    models = (Phase8BZeroShotClassifier(None), Phase8BFewShotClassifier(None, train, spec["examples"]))
    legacy = (QwenZeroShotClassifier(None), QwenFewShotClassifier(None, train))
    plans = {name: {"order": schedules[name], "budget": budget(config, models, cohort)}
             for name, cohort in cohorts.items()}
    legacy_config = replace(config, max_output_tokens=512)
    report = {
        "kind": "offline_plan_no_model_calls", "label_status": LABEL_STATUS,
        "dataset_sha256": before, "prompt_version": PROMPT_VERSION,
        "cohort_order_sha256": cohort_hashes,
        "system_prompt_sha256": hashlib.sha256(SYSTEM_PROMPT.encode("utf-8")).hexdigest(),
        "example_strategy": SELECTION_STRATEGY, "shared_wire_settings": {
            key: val for key, val in build_payload(config, []).items() if key != "messages"
        },
        "pilot_quotas_against_candidate_labels": spec["pilot_quotas"],
        "token_policy": ("Input planning scenarios: UTF-8 bytes of message contents divided by 5, 4, "
                         "or 3, rounded up per request, plus 16 assumed framing tokens. These are "
                         "sensitivity scenarios, not tokenizer measurements or bounds. Output: "
                         "128 tokens per request as a scenario and 256 as the configured cap."),
        "reservation_policy": "Exact adapter units: serialized payload bytes + max output tokens + 256 per request.",
        "plans": plans,
        "legacy_full_same_output_cap": budget(config, legacy, dev),
        "legacy_full_512_output_cap": budget(legacy_config, legacy, dev),
    }
    sources = source_kinds(train.set_index("Question ID")["Source"])
    reasons = {item["id"]: item["review_reason"] for item in spec["examples"]}
    demos = [{"source_id": example["id"], "source_kind": sources.loc[example["id"]],
              "split": "train", "review_reason_offline": reasons[example["id"]],
              "wire": {key: example[key] for key in EXAMPLE_FIELDS}}
             for example in models[1].examples]
    if sha256(DEFAULT_DATASET) != before:
        raise ValueError("Frozen dataset changed during preflight")
    output.mkdir(parents=True, exist_ok=False)
    (output / "budget_and_plan.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (output / "few_shot_examples.json").write_text(
        json.dumps({"label_status": LABEL_STATUS, "examples": demos}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (output / "system_prompt.txt").write_text(SYSTEM_PROMPT + "\n", encoding="utf-8")
    print(json.dumps({name: plan["budget"] for name, plan in plans.items()}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/qwen_dev_phase8b_1_fixed.json"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    prepare(args.config, args.output)


if __name__ == "__main__":
    main()
