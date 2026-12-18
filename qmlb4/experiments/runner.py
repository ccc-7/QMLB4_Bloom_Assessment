"""Run from root: python -m qmlb4.experiments.runner"""
import argparse
import csv
import json
import platform
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
import sklearn
from qmlb4.contracts import Bloom, Status, QuestionPrediction
from qmlb4.classifiers import VerbRuleClassifier
from qmlb4.classifiers.tfidf_svm import TfidfSVMClassifier
from qmlb4.data.dataset import load_dataset, DEFAULT_DATASET, SOURCE_SHA256, sha256

LABEL_STATUS = "exploratory agreement with candidate labels"
LABELS = [b.value for b in Bloom]
NO_PREDICTION = "no_prediction"
FIELDS = ["run_id", "model_name", "dataset_sha256", "cohort", "Question ID",
          "candidate_label", "label_status", "prediction", "status", "evidence", "rationale", "qwen_trace"]

def evaluate_model(model, cohort, *, run_id, model_name, dataset_sha256):
    """Never drop a row; exceptions become explicit failed predictions."""
    rows = []
    for item in cohort.to_dict("records"):
        try:
            result = model.predict(item["Question"], item["Question Context"] or None)
        except Exception as exc:
            result = QuestionPrediction(None, None, "",
                f"Prediction failed: {type(exc).__name__}: {exc}", Status.FAILED)
        rows.append(dict(zip(FIELDS, [run_id, model_name, dataset_sha256, "dev",
            item["Question ID"], item["Bloom Label"], LABEL_STATUS,
            result.predicted_bloom.value if result.status == Status.OK else "",
            result.status.value, result.evidence, result.rationale,
            json.dumps(getattr(model, "last_trace", {}), ensure_ascii=False)])))
    return rows

def summarize(rows):
    """Non-ok predictions count as false negatives; undefined ratios are zero."""
    counts = Counter(r["status"] for r in rows)
    columns = LABELS + [NO_PREDICTION]
    matrix = [[0 for _ in columns] for _ in LABELS]
    for row in rows:
        predicted = row["prediction"] if row["status"] == "ok" else NO_PREDICTION
        matrix[LABELS.index(row["candidate_label"])][columns.index(predicted)] += 1
    per_class = {}
    for i, label in enumerate(LABELS):
        tp = matrix[i][i]
        support = sum(matrix[i])
        predicted_count = sum(row[i] for row in matrix)
        precision = tp / predicted_count if predicted_count else 0.0
        recall = tp / support if support else 0.0
        f1 = 2*precision*recall/(precision+recall) if precision+recall else 0.0
        per_class[label] = dict(precision=precision, recall=recall, f1=f1, support=support)
    n = len(rows)
    return {"label_status": LABEL_STATUS, "total": n,
        "status_counts": {s.value: counts[s.value] for s in Status},
        "coverage": counts["ok"]/n if n else 0.0,
        "accuracy": sum(matrix[i][i] for i in range(6))/n if n else 0.0,
        "macro_f1": sum(p["f1"] for p in per_class.values())/6,
        "per_class": per_class,
        "confusion_matrix": {"true_rows": LABELS, "prediction_columns": columns, "counts": matrix},
        "denominator_policy": "All dev rows; non-ok results are false negatives. Undefined ratios = 0; macro-F1 averages all six classes."}

def write_results(folder, rows, report):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    with (folder / "predictions.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    (folder / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

METHOD_KEYS = ("verb-rule", "svm", "qwen-zero", "qwen-few")
DEFAULT_METHODS = ("verb-rule", "svm")

def build_models(train, selected=DEFAULT_METHODS, *, adapter=None, allow_http=False, config=None):
    if not selected or len(set(selected)) != len(selected) or set(selected) - set(METHOD_KEYS):
        raise ValueError("Select distinct supported methods")
    if any(key.startswith("qwen-") for key in selected):
        from qmlb4.classifiers.qwen_http import QwenHTTPAdapter, QwenConfig
        from qmlb4.classifiers.qwen import QwenZeroShotClassifier, QwenFewShotClassifier
        if adapter is None:
            adapter = QwenHTTPAdapter(config or QwenConfig.from_env(), allow_http=allow_http)
    models = {}
    for key in selected:
        if key == "verb-rule": models["Verb Rule"] = VerbRuleClassifier()
        elif key == "svm": models["TF-IDF + Linear SVM"] = TfidfSVMClassifier().fit_train(train)
        elif key == "qwen-zero": models["Qwen Zero-shot"] = QwenZeroShotClassifier(adapter)
        elif key == "qwen-few": models["Qwen Few-shot"] = QwenFewShotClassifier(adapter, train)
    return models

def run_models(models, dev, *, run_id, dataset_sha256):
    if dev.empty or not dev["Split"].eq("dev").all():
        raise ValueError("Only a nonempty Dev cohort is supported")
    rows, metrics = [], {}
    for name, model in models.items():
        predictions = evaluate_model(model, dev, run_id=run_id, model_name=name, dataset_sha256=dataset_sha256)
        if [r["Question ID"] for r in predictions] != dev["Question ID"].tolist():
            raise AssertionError("Cohort order mismatch")
        rows.extend(predictions)
        metrics[name] = summarize(predictions)
    if len(rows) != len(models) * len(dev):
        raise AssertionError("Result count differs from selected methods times cohort size")
    return rows, metrics

def main(argv=None):
    parser = argparse.ArgumentParser(description="Dev-only candidate-label exploration")
    parser.add_argument("--methods", nargs="+", choices=METHOD_KEYS, default=list(DEFAULT_METHODS))
    parser.add_argument("--allow-qwen-http", action="store_true", help="Explicitly enable real HTTP (not needed for offline tests)")
    parser.add_argument("--config", help="Frozen experiment configuration JSON")
    args = parser.parse_args(argv)
    from qmlb4.classifiers.qwen_http import load_config
    before = sha256(DEFAULT_DATASET)
    if before != SOURCE_SHA256:
        raise ValueError("Dataset SHA-256 differs from recorded source; refusing experiment")
    data = load_dataset(expected_rows=1000)
    train = data.loc[data["Split"].eq("train")].copy()
    dev = data.loc[data["Split"].eq("dev")].copy()
    if len(dev) != 32:
        raise ValueError("Expected the frozen 32-row dev cohort")
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + uuid4().hex[:8]
    models = build_models(train, args.methods, allow_http=args.allow_qwen_http,
        config=load_config(args.config) if args.config else None)
    rows, metrics = run_models(models, dev, run_id=run_id, dataset_sha256=before)
    after = sha256(DEFAULT_DATASET)
    if after != before:
        raise AssertionError("Source changed")
    svm = models.get("TF-IDF + Linear SVM")
    params = {name: {k: repr(v) for k, v in estimator.get_params(deep=False).items()}
              for name, estimator in svm.pipeline.steps} if svm is not None else {}
    report = {"run_id": run_id, "label_status": LABEL_STATUS,
        "dataset_sha256_before": before, "dataset_sha256_after": after,
        "python": platform.python_version(), "sklearn": sklearn.__version__,
        "parameters": params, "selected_methods": args.methods,
        "preprocessing": "Baseline SVM: Question + newline + optional Question Context; lowercase word unigrams",
        "train_rows": len(train), "dev_question_ids": dev["Question ID"].tolist(),
        "qwen_config": {},
        "test_policy": "Validated structurally only; no test prediction, tuning or error analysis",
        "metrics": metrics}
    for name, model in models.items():
        if hasattr(model, "adapter"):
            from dataclasses import asdict
            report["qwen_config"][name] = dict(config=asdict(model.adapter.config),
                requests=model.adapter.requests, reserved_tokens=model.adapter.reserved_tokens)
    folder = Path("outputs") / run_id
    write_results(folder, rows, report)
    print(json.dumps({"output": str(folder), "metrics": metrics}, indent=2))

if __name__ == "__main__":
    main()
