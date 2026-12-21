"""Train-only TF-IDF/LinearSVC with local feature attribution and baseline defaults."""
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC
from qmlb4.contracts import Bloom, Status, QuestionPrediction

TOKEN_PATTERN = r"(?u)\b\w\w+\b"

def input_text(question: str, context: str | None = None) -> str:
    """Identical feature assembly for fit and predict; no metadata is accepted."""
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Enter a non-blank question.")
    if context is not None and not isinstance(context, str):
        raise ValueError("Context must be text when supplied.")
    return question + "\n" + (context or "")

class TfidfSVMClassifier:
    def __init__(self):
        self.pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(lowercase=True, token_pattern=TOKEN_PATTERN,
                ngram_range=(1, 1), min_df=1, max_df=1.0, sublinear_tf=True,
                norm="l2", use_idf=True, smooth_idf=True)),
            ("svm", LinearSVC(C=1.0, class_weight=None, dual="auto",
                random_state=42, tol=1e-4, max_iter=10000)),
        ])
        self.fitted = False

    def fit_train(self, train):
        if train.empty or not train["Split"].eq("train").all():
            raise ValueError("fit_train accepts only nonempty train rows")
        labels = train["Bloom Label"].tolist()
        if not set(labels) <= {b.value for b in Bloom}:
            raise ValueError("Unknown candidate Bloom label")
        texts = [input_text(q, c) for q, c in
                 zip(train["Question"], train["Question Context"])]
        self.pipeline.fit(texts, labels)
        self.fitted = True
        return self

    def predict(self, question: str, context: str | None = None) -> QuestionPrediction:
        try:
            text = input_text(question, context)
        except ValueError as exc:
            return QuestionPrediction(None, None, "", str(exc), Status.INVALID_INPUT)
        if not self.fitted:
            return QuestionPrediction(None, None, "", "The SVM has not been fitted.", Status.FAILED)
        predicted = self.pipeline.predict([text])[0]
        vectorizer = self.pipeline.named_steps["tfidf"]
        svm = self.pipeline.named_steps["svm"]
        x = vectorizer.transform([text]).tocsr()
        index = list(svm.classes_).index(predicted)
        # Binary LinearSVC stores only the positive-class hyperplane.
        weights = svm.coef_[0] * (1 if index == 1 else -1) if len(svm.classes_) == 2 else svm.coef_[index]
        terms = vectorizer.get_feature_names_out()
        contributions = sorted(((float(value * weights[j]), terms[j])
            for j, value in zip(x.indices, x.data) if value * weights[j] > 0),
            key=lambda pair: (-pair[0], pair[1]))
        sources = [(source, original, list(re.finditer(TOKEN_PATTERN, original)))
                   for source, original in (("Question", question), ("Question Context", context or ""))]
        for contribution, term in contributions:
            tokens = term.split()
            for source, original, matches in sources:
                for i in range(len(matches) - len(tokens) + 1):
                    span = matches[i:i + len(tokens)]
                    if [match.group().lower() for match in span] == tokens:
                        begin, end = max(0, span[0].start()-40), min(len(original), span[-1].end()+40)
                        evidence = original[begin:end]
                        rationale = (f"The model used the text feature '{term}' as a positive cue for {predicted} "
                            f"(TF-IDF times class coefficient = {contribution:.6g}). "
                            f"Evidence is copied from {source}[{begin}:{end}]. "
                            "This is a model text cue, not a semantic proof. Decision scores are not probabilities.")
                        return QuestionPrediction(Bloom(predicted), None, evidence, rationale, Status.OK)
        return QuestionPrediction(Bloom(predicted), None, "",
            "The model predicted from its learned decision function, but no positive contributing "
            "feature could be located in the input. No supporting quotation is available. "
            "Decision scores are not probabilities.", Status.OK)
