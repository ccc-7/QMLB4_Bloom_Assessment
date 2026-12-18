"""Classifier methods sharing QuestionClassifier; Verb Rule and SVM are implemented."""
from .verb_rule import VerbRuleClassifier
from .tfidf_svm import TfidfSVMClassifier
METHODS = ("Verb Rule", "TF-IDF + Linear SVM", "Qwen Zero-shot", "Qwen Few-shot")
from .qwen import QwenZeroShotClassifier, QwenFewShotClassifier
