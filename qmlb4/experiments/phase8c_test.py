"""Prepare the four-method Test experiment offline. This CLI has no prediction mode."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from qmlb4.classifiers import METHODS, VerbRuleClassifier
from qmlb4.classifiers.frozen import PROFILE_PATH, frozen_qwen, frozen_qwen_config, frozen_svm, load_profile
from qmlb4.classifiers.qwen_http import build_payload, reservation_units
from qmlb4.data.dataset import DEFAULT_DATASET, FROZEN_ROWS, load_dataset, sha256, source_kinds
from qmlb4.experiments.phase8b_preflight import budget, order_sha256, paired_order
from qmlb4.experiments.phase8b_pilot import append_event, run_jobs
from qmlb4.experiments.phase8b_recheck import CompletionTransport
from qmlb4.experiments.runner import LABELS, LABEL_STATUS, evaluate_model, summarize_cohort, write_results


def prepare():
    profile = load_profile()
    before = sha256(DEFAULT_DATASET)
    if before != profile["dataset_sha256"]:
        raise ValueError("Dataset differs from the approved freeze")
    data = load_dataset(expected_rows=FROZEN_ROWS)
    train = data.loc[data["Split"].eq("train")]
    test = data.loc[data["Split"].eq("test")]
    kinds = source_kinds(test["Source"])
    if (len(train), len(test), Counter(kinds)) != (800, 180, {"authentic": 120, "ai_generated": 60}):
        raise ValueError("Unexpected frozen Train or Test counts")
    config = frozen_qwen_config(profile, max_requests=360, max_reserved_tokens=0)
    models = (frozen_qwen("qwen-zero", profile), frozen_qwen("qwen-few", profile, train=train))
    order = paired_order(test)
    estimate = budget(config, models, test)
    if estimate["requests"] != 360 or sha256(DEFAULT_DATASET) != before:
        raise ValueError("Unexpected Test request count or dataset change")
    by_source = {}
    for kind in ("authentic", "ai_generated"):
        counts = Counter(test.loc[kinds.eq(kind), "Bloom Label"])
        by_source[kind] = {"support": {label: counts[label] for label in LABELS},
                           "unsupported_labels": [label for label in LABELS if not counts[label]]}
    profile_hash = sha256(PROFILE_PATH)
    schedule_hash = order_sha256(order)
    run_key = hashlib.sha256(f"{before}:{profile_hash}:{schedule_hash}".encode()).hexdigest()
    return {"phase": "8C", "execution_authorized": False, "label_status": LABEL_STATUS,
            "dataset_sha256": before, "profile_sha256": profile_hash, "schedule_sha256": schedule_hash,
            "run_key": run_key, "methods": list(METHODS), "train_rows": 800, "test_rows": 180,
            "qwen_order": order, "label_support_by_source": by_source, "qwen_budget": estimate,
            "status_policy": "All non-ok rows count as misses within their cohort, including failures and abstentions.",
            "token_estimate": ("Input scenarios divide message UTF-8 bytes by 5, 4 or 3 with 16 framing tokens "
                               "per request. Output planning scenario is 128 per request; cap is 512. "
                               "Local units are serialized bytes plus 512 plus 256 per request. "
                               "The estimates do not authorize a run.") }


def claim_run(root, plan):
    """Reserve a canonical run folder after a future, separate authorization."""
    if not plan["execution_authorized"]:
        raise PermissionError("Test inference has not been authorized")
    folder = root / plan["run_key"]
    folder.mkdir(parents=True, exist_ok=False)
    with (folder / "plan.json").open("x", encoding="utf-8") as handle:
        json.dump(plan, handle, ensure_ascii=False, indent=2)
    return folder


def save_test_results(folder, plan, rows):
    """Verify a complete row matrix, including failure rows, and publish it once."""
    claimed = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    if not plan["execution_authorized"] or claimed != plan or folder.name != plan["run_key"]:
        raise PermissionError("Test results require the matching authorized run claim")
    ids = {item["question_id"] for item in plan["qwen_order"]}
    expected = {(method, qid) for method in plan["methods"] for qid in ids}
    observed = {(row["model_name"], row["Question ID"]) for row in rows}
    if (expected != observed or len(rows) != len(expected)
            or any(row["cohort"] != "test" or row["run_id"] != plan["run_key"]
                   or row["dataset_sha256"] != plan["dataset_sha256"]
                   or row["label_status"] != LABEL_STATUS for row in rows)):
        raise ValueError("Expected exactly one Test result per method and ID from this run")
    metrics = {method: summarize_cohort([r for r in rows if r["model_name"] == method])
               for method in plan["methods"]}
    write_results(folder / "results", rows, {"run_id": plan["run_key"], "label_status": LABEL_STATUS,
                  "dataset_sha256": plan["dataset_sha256"], "profile_sha256": plan["profile_sha256"],
                  "schedule_sha256": plan["schedule_sha256"], "metrics": metrics})


def run_authorized_test(plan, *, transport, max_requests, max_reserved_tokens):
    """Four-method executor for a later authorization. Phase 8C supplies no authorized plan."""
    if not plan["execution_authorized"]:
        raise PermissionError("Test inference has not been authorized")
    approved = {**prepare(), "execution_authorized": True}
    if plan != approved or max_requests != 360 or max_reserved_tokens < plan["qwen_budget"]["reservation_units"]:
        raise ValueError("Test plan or authorized budget differs from the frozen scope")
    if transport is None:
        raise ValueError("An explicitly authorized transport is required")
    profile = load_profile()
    data = load_dataset(expected_rows=FROZEN_ROWS)
    if sha256(DEFAULT_DATASET) != plan["dataset_sha256"]:
        raise ValueError("Dataset changed after preflight")
    train = data.loc[data["Split"].eq("train")]
    test = data.loc[data["Split"].eq("test")]
    records = test.assign(source_kind=source_kinds(test["Source"])).set_index("Question ID").to_dict("index")
    config = frozen_qwen_config(profile, max_requests=max_requests, max_reserved_tokens=max_reserved_tokens)
    methods = dict(zip(("qwen-zero", "qwen-few"), METHODS[2:], strict=True))
    models = {name: frozen_qwen(key, profile, train=train) for key, name in methods.items()}
    order = plan["qwen_order"]
    jobs = []
    for entry in order:
        qid = entry["question_id"]
        row = records[qid]
        for key in entry["methods"]:
            name = methods[key]
            messages = models[name].build_messages(row["Question"], row["Question Context"])
            jobs.append((qid, name, reservation_units(config, build_payload(config, messages))))
    if len(jobs) != max_requests or sum(units for _, _, units in jobs) != plan["qwen_budget"]["reservation_units"]:
        raise ValueError("Serialized budget drift")
    folder = claim_run(Path("outputs/test"), plan)
    local = {METHODS[0]: VerbRuleClassifier(), METHODS[1]: frozen_svm(train, profile)}
    with (folder / "journal.jsonl").open("x", encoding="utf-8") as journal:
        rows = []
        for name, model in local.items():
            for row in evaluate_model(model, test, run_id=plan["run_key"], model_name=name,
                                      dataset_sha256=plan["dataset_sha256"], cohort_name="test"):
                append_event(journal, {"event": "local_result", "prediction": row})
                rows.append(row)
        remote, requests, units, stopped = run_jobs(
            config, models, records, jobs, journal, transport, measured_factory=CompletionTransport,
            run_id=plan["run_key"], cohort="test")
        append_event(journal, {"event": "summary", "requests": requests, "reserved_units": units, "stopped": stopped})
    if stopped or len(remote) != len(jobs):
        raise RuntimeError(f"Test stopped with incomplete outcomes; the journal and run claim remain at {folder}")
    if sha256(DEFAULT_DATASET) != plan["dataset_sha256"]:
        raise ValueError("Dataset changed during Test execution")
    save_test_results(folder, plan, rows + remote)
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("outputs/phase8c_test_plan.json"))
    args = parser.parse_args()
    plan = prepare()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as handle:
        json.dump(plan, handle, ensure_ascii=False, indent=2)
    print(f"Offline plan: {plan['test_rows']} Test rows, {plan['qwen_budget']['requests']} hypothetical Qwen requests, "
          f"{plan['qwen_budget']['reservation_units']} local units. No predictions or calls made.")


if __name__ == "__main__":
    main()
