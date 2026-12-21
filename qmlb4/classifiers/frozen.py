"""Shared final question-classification profile from the reviewed Dev experiments."""
import json
import hashlib
from pathlib import Path
import platform

import sklearn

from qmlb4.classifiers.qwen_http import QwenConfig
from qmlb4.classifiers.qwen_phase8b import train_labeled_examples
from qmlb4.data.dataset import DEFAULT_DATASET, SOURCE_SHA256, sha256
from qmlb4.experiments.phase8b_recheck import PROMPT_VERSION, REVISED_PROMPT, RecheckClassifier

ROOT = Path(__file__).resolve().parents[2]
PROFILE_PATH = ROOT / "configs/phase8c_frozen.json"


def load_profile():
    profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    if profile["prompt_version"] != PROMPT_VERSION or profile["dataset_sha256"] != SOURCE_SHA256:
        raise ValueError("Frozen prompt version or dataset identity changed")
    prompt_digest = hashlib.sha256(REVISED_PROMPT.encode("utf-8")).hexdigest()
    examples = json.dumps(profile["examples"], ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    if (prompt_digest != profile["prompt_sha256"]
            or hashlib.sha256(examples.encode("utf-8")).hexdigest() != profile["examples_spec_sha256"]):
        raise ValueError("Frozen prompt text or examples changed")
    for path, digest in profile["file_sha256"].items():
        if sha256(ROOT / path) != digest:
            raise ValueError(f"Frozen source mismatch: {path}")
    return profile


def frozen_svm(train, profile):
    from qmlb4.classifiers import TfidfSVMClassifier

    if sha256(DEFAULT_DATASET) != profile["dataset_sha256"]:
        raise ValueError("Frozen dataset hash mismatch")
    if platform.python_version() != profile["python"] or sklearn.__version__ != profile["sklearn"]:
        raise ValueError("Use the reviewed bloom Python and scikit-learn versions")
    if len(train) != 800 or not train["Split"].eq("train").all():
        raise ValueError("Final SVM requires the 800 Train rows")
    model = TfidfSVMClassifier()
    parameters = dict(profile["svm_settings"])
    parameters["tfidf__ngram_range"] = tuple(parameters["tfidf__ngram_range"])
    model.pipeline.set_params(**parameters)
    effective = {name: {key: repr(value) for key, value in estimator.get_params(deep=False).items()}
                 for name, estimator in model.pipeline.steps}
    if effective != profile["svm_effective_parameters"]:
        raise ValueError("Effective SVM parameters differ from the reviewed run")
    return model.fit_train(train)


def frozen_qwen_config(profile, *, max_requests, max_reserved_tokens):
    return QwenConfig(**profile["qwen_settings"], max_requests=max_requests,
                      max_reserved_tokens=max_reserved_tokens)


def frozen_qwen(method, profile, *, adapter=None, train=None):
    if method not in ("qwen-zero", "qwen-few"):
        raise ValueError("Unknown frozen Qwen method")
    model = RecheckClassifier(adapter)
    if method == "qwen-few":
        if train is None or len(train) != 800:
            raise ValueError("Final Few-shot requires the 800 Train rows")
        model.examples = train_labeled_examples(train, profile["examples"])
    return model
