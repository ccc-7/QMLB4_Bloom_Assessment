"""Run the approved paired Dev pilot once, with a shared budget and durable journal."""
import argparse
import csv
import hashlib
import json
import os
from collections import Counter
from dataclasses import replace
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

from qmlb4.classifiers.qwen_http import HTTPTransport, QwenHTTPAdapter, QwenConfig, build_payload, reservation_units
from qmlb4.classifiers.qwen_phase8b import Phase8BFewShotClassifier, Phase8BZeroShotClassifier, SYSTEM_PROMPT
from qmlb4.data.dataset import DEFAULT_DATASET, FROZEN_ROWS, SOURCE_SHA256, load_dataset, sha256, source_kinds
from qmlb4.experiments.phase8b_preflight import METHODS, order_sha256, paired_order, select_pilot
from qmlb4.experiments.runner import FIELDS, LABEL_STATUS, summarize_cohort
from qmlb4.services.results import load_run

APPROVED = Path("package/QMLB4_Phase8B_1_FIXED.zip")
APPROVED_SHA256 = "a601dee7b37a356c550c461eb683c1e37de073512ded782e23c145494ba500ed"
PLAN = "outputs/phase8b_1_fixed/budget_and_plan.json"
CONFIG = "configs/qwen_dev_phase8b_1_fixed.json"
OUTPUT = Path("outputs/phase8b_2_pilot")
BASELINE = Path("outputs/phase8a_2026-12-20_refined")


def response_diagnostics(status, body):
    diagnostics = {"finish_reason": None, "completion_json_valid": None}
    if status != 200:
        return diagnostics
    try:
        choice = json.loads(body)["choices"][0]
        diagnostics["finish_reason"] = choice.get("finish_reason")
        diagnostics["completion_json_valid"] = False
        json.loads(choice["message"]["content"])
    except (ValueError, AttributeError, IndexError, TypeError, KeyError):
        return diagnostics
    diagnostics["completion_json_valid"] = True
    return diagnostics


class MeasuredTransport:
    def __init__(self, transport):
        self.transport = transport
        self.last = {}

    def __call__(self, endpoint, payload, key, timeout):
        start = perf_counter()
        try:
            status, headers, body = self.transport(endpoint, payload, key, timeout)
            self.last.update(response_diagnostics(status, body))
            return status, headers, body
        except Exception as exc:
            self.last["transport_exception_type"] = type(exc).__name__
            raise
        finally:
            self.last["request_elapsed_seconds"] = perf_counter() - start


def prepare():
    if sha256(APPROVED) != APPROVED_SHA256 or sha256(DEFAULT_DATASET) != SOURCE_SHA256:
        raise ValueError("Approved archive or dataset hash mismatch")
    with ZipFile(APPROVED) as archive:
        for path in (CONFIG, PLAN, "qmlb4/classifiers/qwen.py", "qmlb4/classifiers/qwen_phase8b.py"):
            if archive.read(path) != Path(path).read_bytes():
                raise ValueError(f"Approved file differs: {path}")
    spec = json.loads(Path(CONFIG).read_text(encoding="utf-8"))
    approved = json.loads(Path(PLAN).read_text(encoding="utf-8"))
    if hashlib.sha256(SYSTEM_PROMPT.encode()).hexdigest() != approved["system_prompt_sha256"]:
        raise ValueError("System prompt hash mismatch")
    config = replace(QwenConfig(**spec["qwen_config"]), max_requests=48, max_reserved_tokens=160000)
    if (config.model, config.retries, config.enable_thinking, config.max_output_tokens) != ("qwen-plus", 0, False, 256):
        raise ValueError("Unexpected authorized inference settings")
    data = load_dataset(expected_rows=FROZEN_ROWS)
    train, dev = (data.loc[data["Split"].eq(split)] for split in ("train", "dev"))
    pilot = select_pilot(dev, spec["pilot_quotas"], spec["pilot_seed"])
    order = approved["plans"]["pilot"]["order"]
    if (len(order) != 24 or order != paired_order(pilot)
            or order_sha256(order) != spec["cohort_order_sha256"]["pilot"]):
        raise ValueError("Pilot schedule mismatch")
    models = dict(zip(METHODS, (Phase8BZeroShotClassifier(None),
                              Phase8BFewShotClassifier(None, train, spec["examples"])), strict=True))
    pilot = pilot.assign(source_kind=source_kinds(pilot["Source"]))
    records = pilot.set_index("Question ID").to_dict("index")
    jobs = []
    for pair in order:
        qid = pair["question_id"]
        row = records[qid]
        for method in pair["methods"]:
            payload = build_payload(config, models[method].build_messages(row["Question"], row["Question Context"]))
            jobs.append((qid, method, reservation_units(config, payload)))
    projected = sum(job[2] for job in jobs)
    if len(jobs) != config.max_requests or projected != approved["plans"]["pilot"]["budget"]["reservation_units"] or projected > config.max_reserved_tokens:
        raise ValueError("Request count or projected budget differs from authorization")
    baseline = load_run(BASELINE)
    if baseline["dataset_hash"] != SOURCE_SHA256:
        raise ValueError("Local baseline dataset mismatch")
    ids = list(records)
    local = {method: [bucket[qid] for qid in ids] for method, bucket in baseline["by_method"].items()}
    for rows in local.values():
        if any((row["candidate_label"], row["source_kind"]) !=
               (records[row["Question ID"]]["Bloom Label"], records[row["Question ID"]]["source_kind"])
               for row in rows):
            raise ValueError("Local comparison labels or sources differ")
    return config, models, records, jobs, local


def append_event(journal, event):
    journal.write(json.dumps(event, ensure_ascii=False) + "\n")
    journal.flush()
    os.fsync(journal.fileno())


def run_jobs(config, models, records, jobs, journal, transport, *,
             measured_factory=MeasuredTransport, run_id=OUTPUT.name, checkpoint=None, cohort="dev"):
    measured = measured_factory(transport)
    adapter = QwenHTTPAdapter(config, transport=measured)
    for model in models.values():
        model.adapter = adapter
    rows, stopped = [], None
    for seq, (qid, method, units) in enumerate(jobs, 1):
        row = records[qid]
        append_event(journal, dict(event="started", sequence=seq, question_id=qid, method=method, reservation=units))
        measured.last = {}
        if hasattr(measured, "set_target"):
            measured.set_target(row["Question"], row["Question Context"])
        start = perf_counter()
        result = models[method].predict(row["Question"], row["Question Context"])
        trace = models[method].last_trace
        attempts = trace["attempts"]
        if attempts and (len(attempts) != 1 or attempts[0]["reservation"] != units):
            raise RuntimeError("Observed attempt differs from planned budget")
        metadata = attempts[0] if attempts else {}
        diagnostics = dict(measured.last)
        finish = diagnostics.get("finish_reason")
        diagnostics.update(
            truncated=None if finish is None else finish in ("length", "max_tokens"),
            evidence_exact=True if result.status.value == "ok" else (
                False if trace["status"] == "unlocatable_evidence" else None),
            elapsed_seconds=perf_counter() - start,
        )
        prediction = dict(zip(FIELDS, [
            run_id, method, SOURCE_SHA256, cohort, qid, row["Bloom Label"], LABEL_STATUS,
            result.predicted_bloom.value if result.predicted_bloom else "",
            result.status.value, result.evidence, result.rationale,
            json.dumps({**trace, **diagnostics}, ensure_ascii=False), row["source_kind"],
        ], strict=True))
        append_event(journal, dict(event="completed", sequence=seq, prediction=prediction,
                                   diagnostics=diagnostics))
        rows.append(prediction)
        if checkpoint is not None:
            stopped = checkpoint(rows, adapter.requests, adapter.reserved_tokens, journal)
            if stopped:
                break
        if not attempts or metadata.get("http_status") in (401, 403):
            stopped = "request_not_attempted_or_authorization_rejected"
            break
        # A transport failure may have delivered a request. Preserve the attempt and never retry.
        if metadata.get("http_status") is None:
            stopped = "transport_failure_delivery_unknown"
            break
    return rows, adapter.requests, adapter.reserved_tokens, stopped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute-authorized-pilot", action="store_true")
    args = parser.parse_args()
    execute(prepare(), args.execute_authorized_pilot)


def execute(prepared, live, *, output=OUTPUT, measured_factory=MeasuredTransport, prompt_version=None,
            checkpoint=None):
    config, models, records, jobs, local = prepared
    print(f"Validated {len(jobs)} requests, {sum(job[2] for job in jobs)} units", flush=True)
    if not live:
        return
    if not os.environ.get("QWEN_API_KEY", "").strip():
        raise RuntimeError("QWEN_API_KEY is unavailable")
    output.mkdir(exist_ok=False)
    from dataclasses import asdict
    (output / "execution_config.json").write_text(json.dumps({
        "qwen_config": asdict(config), "temperature": 0, "label_status": LABEL_STATUS,
        "approved_archive_sha256": APPROVED_SHA256, "dataset_sha256": SOURCE_SHA256, "schedule": jobs,
        "prompt_version": prompt_version,
    }, indent=2), encoding="utf-8")
    with (output / "journal.jsonl").open("x", encoding="utf-8") as journal:
        rows, requests, units, stopped = run_jobs(config, models, records, jobs, journal, HTTPTransport(),
                                                 measured_factory=measured_factory, run_id=output.name,
                                                 checkpoint=checkpoint)
    with (output / "predictions.csv").open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    (output / "local_baselines.json").write_text(json.dumps(local, ensure_ascii=False, indent=2), encoding="utf-8")
    report = {
        "label_status": LABEL_STATUS, "requests": requests, "reservation_units": units,
        "planned_requests": len(jobs), "planned_units": sum(job[2] for job in jobs),
        "complete": len(rows) == len(jobs) and requests == len(jobs),
        "stopped": stopped, "dataset_sha256_after": sha256(DEFAULT_DATASET),
        "metrics_mode": "row metrics; incomplete Qwen arms are diagnostic only",
        "metrics": {**{method: summarize_cohort(group) for method, group in local.items()},
                    **{method: summarize_cohort([r for r in rows if r["model_name"] == method])
                       for method in METHODS}},
    }
    (output / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Finished {requests} attempts, {units} units, statuses {dict(Counter(r['status'] for r in rows))}", flush=True)


if __name__ == "__main__":
    main()
