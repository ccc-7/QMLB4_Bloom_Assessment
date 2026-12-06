"""Application services; UI must not implement model algorithms."""
from qmlb4.data import load_dataset, dataset_statistics
from qmlb4.data.dataset import DEFAULT_DATASET, sha256, SOURCE_SHA256

def dataset_overview():
    frame = load_dataset(expected_rows=1000)
    return {**dataset_statistics(frame), "sha256": sha256(DEFAULT_DATASET),
            "matches_recorded_source": sha256(DEFAULT_DATASET) == SOURCE_SHA256}
from qmlb4.contracts import QuestionClassifier, QuestionPrediction
from qmlb4.classifiers import VerbRuleClassifier


def classify_question(question: str, context: str | None = None, *,
                      classifier: QuestionClassifier | None = None) -> QuestionPrediction:
    """Single application entry; supports any future contract-compatible classifier."""
    model = classifier if classifier is not None else VerbRuleClassifier()
    return model.predict(question, context)

# TODO: coordinate the independent AnswerAnalyzer.
