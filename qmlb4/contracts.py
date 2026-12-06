"""Shared contracts; None means unavailable, never an invented prediction."""
from dataclasses import dataclass
from enum import Enum
from typing import Protocol, runtime_checkable

class Bloom(str, Enum):
    REMEMBER = "Remember"
    UNDERSTAND = "Understand"
    APPLY = "Apply"
    ANALYSE = "Analyse"
    EVALUATE = "Evaluate"
    CREATE = "Create"

class Status(str, Enum):
    OK = "ok"
    ABSTAINED = "abstained"
    INVALID_INPUT = "invalid_input"
    FAILED = "failed"

class Alignment(str, Enum):
    DEMONSTRATES = "demonstrates"
    PARTLY_DEMONSTRATES = "partly_demonstrates"
    DOES_NOT_DEMONSTRATE = "does_not_demonstrate"

@dataclass(frozen=True)
class QuestionPrediction:
    predicted_bloom: Bloom | None
    confidence: float | None
    evidence: str
    rationale: str
    status: Status

    def __post_init__(self):
        if not isinstance(self.status, Status):
            raise ValueError("status must be a Status")
        if self.predicted_bloom is not None and not isinstance(self.predicted_bloom, Bloom):
            raise ValueError("predicted_bloom must be a Bloom or None")
        if self.confidence is not None and not 0 <= self.confidence <= 1:
            raise ValueError("confidence must be in [0, 1] or None")
        if self.status == Status.OK and self.predicted_bloom is None:
            raise ValueError("ok requires a prediction")
        if self.status != Status.OK and (self.predicted_bloom is not None or self.confidence is not None):
            raise ValueError("non-ok results must not contain a prediction or confidence")

@dataclass(frozen=True)
class AnswerPrediction:
    demonstrated_bloom: Bloom | None
    evidence: str
    evidence_status: Status
    alignment_status: Alignment | Status
    rationale: str

    def __post_init__(self):
        if self.demonstrated_bloom is not None and not isinstance(self.demonstrated_bloom, Bloom):
            raise ValueError("demonstrated_bloom must be a Bloom or None")
        if not isinstance(self.evidence_status, Status):
            raise ValueError("evidence_status must be a Status")
        if not isinstance(self.alignment_status, (Alignment, Status)):
            raise ValueError("alignment_status must be an Alignment or Status")

@runtime_checkable
class QuestionClassifier(Protocol):
    def predict(self, question: str, context: str | None = None) -> QuestionPrediction: ...

@runtime_checkable
class AnswerAnalyzer(Protocol):
    def analyze(self, question: str, reference_answer: str,
                context: str | None = None) -> AnswerPrediction: ...
