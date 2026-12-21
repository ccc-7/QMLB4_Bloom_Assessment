"""Single-question Qwen smoke CLI; no dataset evaluation or independent calling stack."""
import argparse
import json
from dataclasses import asdict, replace
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from qmlb4.contracts import Status
from qmlb4.services import classify_question
from qmlb4.classifiers.qwen import QwenZeroShotClassifier, QwenFewShotClassifier, PROMPT_VERSION
from qmlb4.classifiers.qwen_http import QwenConfig, QwenHTTPAdapter
from qmlb4.data.dataset import load_dataset, DEFAULT_DATASET, FROZEN_ROWS, SOURCE_SHA256, sha256


def smoke_question(method, question, context=None, *, allow_http=False,
                   config=None, transport=None, train_pool=None):
    """Use the same classifier/service/parser/trace chain, with hard one-attempt limits.

    Injected transport is for tests. Authorization remains required even with a mock.
    This function never loads a Dev/Test target; its target is exactly the input text.
    """
    record = dict(kind="smoke_test", method=method,
        input={"Question": question, "Context": context}, status="failed", bloom="unknown",
        evidence="", rationale="", confidence=None, diagnostic="not_started",
        prompt_version=PROMPT_VERSION, requested_model="unknown", returned_model="unknown",
        request_id="unknown", usage={"prompt_tokens":"unknown", "completion_tokens":"unknown", "total_tokens":"unknown"},
        config={}, trace={}, local_budget={"requests":0, "reserved_units":0},
        non_thinking={"explicit_request_fields": {}, "server_confirmed":"unknown",
            "compatibility":"pending model/endpoint selection and real API validation"},
        transport_mode="mock" if transport is not None else "http",
        source_sha256="not_loaded")
    if method not in ("qwen-zero", "qwen-few"):
        record.update(diagnostic="invalid_method", rationale="Choose qwen-zero or qwen-few.")
        return record
    if not isinstance(question, str) or not question.strip() or (context is not None and not isinstance(context, str)):
        record.update(status="invalid_input", diagnostic="invalid_input", rationale="Supply a non-blank Question and optional text Context.")
        return record
    if not allow_http:
        record.update(diagnostic="http_not_authorized", rationale="No request sent: explicitly enable --allow-qwen-http for a smoke request.")
        return record
    adapter = None
    model = None
    try:
        cfg = replace(config if config is not None else QwenConfig.from_env(), retries=0, max_requests=1)
        record["config"] = asdict(cfg)
        record["requested_model"] = cfg.model
        record["non_thinking"] = dict(explicit_request_fields={"enable_thinking":cfg.enable_thinking}
            if cfg.enable_thinking is not None else {}, server_confirmed="unknown",
            compatibility="Model and endpoint configured; explicit request setting recorded; server effect unconfirmed")
        adapter = QwenHTTPAdapter(cfg, transport=transport, allow_http=True)
        if method == "qwen-zero":
            model = QwenZeroShotClassifier(adapter)
        else:
            if train_pool is None:
                before = sha256(DEFAULT_DATASET)
                if before != SOURCE_SHA256:
                    raise ValueError("Dataset hash mismatch")
                frame = load_dataset(expected_rows=FROZEN_ROWS)
                train_pool = frame.loc[frame["Split"].eq("train")].copy()
                if sha256(DEFAULT_DATASET) != before:
                    raise ValueError("Dataset changed")
                record["source_sha256"] = before
            else:
                record["source_sha256"] = "injected_fixture"
            model = QwenFewShotClassifier(adapter, train_pool)
        result = classify_question(question, context, classifier=model)
        record.update(status=result.status.value,
            bloom=result.predicted_bloom.value if result.predicted_bloom is not None else "unknown",
            evidence=result.evidence, rationale=result.rationale, confidence=result.confidence,
            diagnostic=model.last_trace.get("status", "unknown"))
    except Exception as exc:
        # Preserve a safe diagnostic, never exception text that could contain credentials.
        record.update(status="failed", diagnostic="setup_or_prediction_failed:"+type(exc).__name__,
            rationale="Smoke setup or prediction failed; verify model/endpoint configuration and train-only example source.")
    finally:
        if model is not None:
            record["trace"] = model.last_trace
        if adapter is not None:
            record["local_budget"] = dict(requests=adapter.requests, reserved_units=adapter.reserved_tokens)
        attempts = record["trace"].get("attempts", [])
        if attempts:
            last = attempts[-1]
            record["returned_model"] = last.get("actual_model") or "unknown"
            record["request_id"] = last.get("request_id") or "unknown"
            record["usage"] = {key: value if value is not None else "unknown"
                               for key, value in last["usage"].items()}
    return record


def main(argv=None):
    parser = argparse.ArgumentParser(description="Single CLI-input question smoke test; not a Dev experiment")
    parser.add_argument("--method", required=True, choices=("qwen-zero", "qwen-few"))
    parser.add_argument("--question", required=True)
    parser.add_argument("--context", default=None)
    parser.add_argument("--allow-qwen-http", action="store_true", help="Explicitly allow at most one HTTP attempt; retries disabled")
    parser.add_argument("--config", help="Frozen experiment configuration JSON")
    args = parser.parse_args(argv)
    from qmlb4.classifiers.qwen_http import load_config
    record = smoke_question(args.method, args.question, args.context, allow_http=args.allow_qwen_http,
        config=load_config(args.config) if args.config else None)
    record["smoke_id"] = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"_"+uuid4().hex[:8]
    folder = Path(__file__).resolve().parents[1] / "outputs/smoke" / record["smoke_id"]
    folder.mkdir(parents=True, exist_ok=False)
    record["output_path"] = str(folder / "result.json")
    (folder / "result.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(record, indent=2, ensure_ascii=False))
    return 0 if record["status"] in (Status.OK.value, Status.ABSTAINED.value) else 1

if __name__ == "__main__":
    raise SystemExit(main())
