"""Read approved experiment archives and route the workbench to frozen services."""
import csv
from dataclasses import replace
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

from qmlb4.data.dataset import load_dataset, DEFAULT_DATASET, SOURCE_SHA256, sha256

ROOT = Path(__file__).resolve().parents[2]
ARCHIVES = {
    "Question classification · Phase 9-R": ("QMLB4_Phase9_R.zip",
        "18610b2fe1228e99fbf14c2e66c284eebe8a85598d8ff59af22e4c061292f010"),
    "Answer cognition · Phase 10C": ("QMLB4_Phase10C.zip",
        "abc321309322ecd1bf4aae34b1644335f3a4ab70444c26466563ddbdbb00d951"),
}
QUESTION_RUN, ANSWER_RUN = ARCHIVES


def approved_archive(name):
    filename, digest = ARCHIVES[name]
    archive_path = ROOT / "package" / filename
    if not archive_path.is_file():
        raise FileNotFoundError(f"Missing approved archive: {filename}")
    if sha256(archive_path) != digest:
        raise ValueError("Approved archive hash mismatch")
    return ZipFile(archive_path)


def official_run(name):
    with approved_archive(name) as archive:
        files = archive.namelist()
        metric_path, = [p for p in files if p.endswith("/metrics_and_audit.json")]
        root = metric_path.rsplit("/", 1)[0]
        metrics = archive.read(metric_path)
        predictions = archive.read(root + "/predictions.csv")
        journal = None
        if name == ANSWER_RUN:
            journal = [json.loads(line) for line in archive.read(root + "/journal.jsonl").splitlines()]
    summary = json.loads(metrics)
    if not summary["complete"]:
        raise ValueError("Approved result is incomplete")
    rows = list(csv.DictReader(io.StringIO(predictions.decode("utf-8-sig"), newline="")))
    expected = 720 if name == QUESTION_RUN else 72
    if len(rows) != expected:
        raise ValueError("Approved result has an unexpected number of rows")
    return {"summary": summary, "rows": rows, "metrics_bytes": metrics,
            "predictions_bytes": predictions, "journal": journal}


def question_inputs():
    if not DEFAULT_DATASET.is_file():
        raise FileNotFoundError("Missing frozen classification CSV")
    if sha256(DEFAULT_DATASET) != SOURCE_SHA256:
        raise ValueError("Frozen question data hash mismatch")
    return load_dataset().set_index("Question ID")[["Question", "Question Context"]].to_dict("index")


def answer_inputs():
    path = ROOT / "outputs/phase10b/frozen_answers.json"
    if not path.is_file():
        raise FileNotFoundError("Missing frozen answer file: frozen_answers.json")
    if sha256(path) != "a7de718895afae22d59171c162ec3d4d86d6bb3fdcbd34213c1e55fc434c333d":
        raise ValueError("Frozen answer data hash mismatch")
    return {r["case_id"]: r["input"] for r in json.loads(path.read_text(encoding="utf-8"))
            if r["answer_partition"] == "test"}


def answer_sections(rationale):
    main, delimiter, feedback = rationale.rpartition("\nFeedback: ")
    if not delimiter:
        main, delimiter, feedback = rationale.rpartition(" Feedback: ")
    return (main, feedback) if delimiter else (rationale, "")


def friendly_status(status):
    return {"ok": "Available", "abstained": "Abstained", "failed": "Failed",
            "invalid_input": "Invalid input", "missing": "Missing"}.get(status, status.replace("_", " ").capitalize())


def answer_runtime_config():
    """Derive inference settings from the approved answer Test run."""
    from qmlb4.answers.analyzers import ANSWER_PROMPT, ANSWER_PROMPT_VERSION
    from qmlb4.classifiers.qwen_http import QwenConfig
    with approved_archive(ANSWER_RUN) as archive:
        plan = json.loads(archive.read("outputs/phase10c_test/execution_config.json"))
    if (plan["prompt_version"] != ANSWER_PROMPT_VERSION
            or plan["prompt_sha256"] != hashlib.sha256(ANSWER_PROMPT.encode()).hexdigest()
            or plan["temperature"] != 0):
        raise ValueError("Production Answer Analyzer does not match the reviewed experiment")
    for path in ("qmlb4/answers/analyzers.py", "qmlb4/classifiers/verb_rule.py",
                 "qmlb4/classifiers/qwen_http.py", "qmlb4/contracts.py"):
        if sha256(ROOT / path) != plan["source_sha256"][path]:
            raise ValueError("Production answer source does not match the reviewed experiment")
    return replace(QwenConfig(**plan["qwen_config"]), max_requests=1)


def remote_question(question, context, method, *, transport=None):
    from qmlb4.classifiers.frozen import frozen_qwen, frozen_qwen_config, load_profile
    from qmlb4.classifiers.qwen_http import QwenHTTPAdapter
    from qmlb4.services import classify_question

    profile = load_profile()
    cfg = frozen_qwen_config(profile, max_requests=1, max_reserved_tokens=profile["dev_budget"]["max_reserved_tokens"])
    adapter = QwenHTTPAdapter(cfg, allow_http=True, transport=transport)
    train = None
    key = "qwen-zero"
    if method == "Qwen Few-shot":
        if not DEFAULT_DATASET.is_file():
            raise FileNotFoundError("Missing frozen classification CSV")
        if sha256(DEFAULT_DATASET) != SOURCE_SHA256:
            raise ValueError("Frozen question data hash mismatch")
        data = load_dataset()
        train = data.loc[data["Split"].eq("train")]
        key = "qwen-few"
    elif method != "Qwen Zero-shot":
        raise ValueError("Unsupported Qwen question method")
    classifier = frozen_qwen(key, profile, adapter=adapter, train=train)
    result = classify_question(question, context, classifier=classifier, method=method, allow_http=True)
    return result, classifier.last_trace


def remote_answer(question, response, context, *, transport=None):
    from qmlb4.answers.analyzers import QwenAnswerAnalyzer
    from qmlb4.classifiers.qwen_http import QwenHTTPAdapter
    from qmlb4.services import analyze_answer
    adapter = QwenHTTPAdapter(answer_runtime_config(), allow_http=True, transport=transport)
    return analyze_answer(question, response, context, method="Qwen contextual analysis",
                          allow_http=True, analyzer=QwenAnswerAnalyzer(adapter))


def request_error(trace):
    """Summarize provider diagnostics without disclosing raw bodies or credentials."""
    status = trace.get("status")
    attempt = (trace.get("attempts") or [{}])[-1]
    http = attempt.get("http_status")
    if status == "missing_api_key":
        return "The server has no Qwen API key configured."
    if http in (401, 403):
        return "Qwen rejected the credential or its permissions."
    if http == 429:
        return "Qwen rate-limited the request or the account quota was reached."
    if http is not None and http >= 500:
        return "Qwen returned a server error."
    if http is not None and http >= 400:
        return "Qwen rejected the request. Check the endpoint and approved settings."
    if status in ("transport_failed", "transport_transient"):
        return "The connection closed or timed out before a usable response arrived. Delivery is unknown."
    if status in ("unlocatable_evidence", "unlocatable_answer_evidence"):
        return "The response evidence was not an exact quotation from the supplied input."
    if status and status.startswith("invalid_"):
        return "The provider response did not satisfy the required output format."
    if status == "budget_exhausted":
        return "The submission exceeds its configured request budget."
    return "No usable Qwen result was returned."
