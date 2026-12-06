"""Classifier methods sharing QuestionClassifier; only Verb Rule is implemented."""
from .verb_rule import VerbRuleClassifier
METHODS = ("Verb Rule", "TF-IDF + Linear SVM", "Qwen Zero-shot", "Qwen Few-shot")
# TODO: implement the other three methods.
