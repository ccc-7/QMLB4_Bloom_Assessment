"""Application services; UI must not implement model algorithms."""
from qmlb4.data import load_dataset, dataset_statistics
from qmlb4.data.dataset import DEFAULT_DATASET, sha256, SOURCE_SHA256

def dataset_overview():
    frame = load_dataset(expected_rows=1000)
    return {**dataset_statistics(frame), "sha256": sha256(DEFAULT_DATASET),
            "matches_recorded_source": sha256(DEFAULT_DATASET) == SOURCE_SHA256}
from qmlb4.contracts import QuestionClassifier, QuestionPrediction
from qmlb4.classifiers import VerbRuleClassifier


from functools import lru_cache

@lru_cache(maxsize=1)
def _svm_for_hash(dataset_hash):
    from qmlb4.classifiers import TfidfSVMClassifier
    if sha256(DEFAULT_DATASET)!=dataset_hash: raise ValueError("Source changed before fit")
    frame=load_dataset()
    return TfidfSVMClassifier().fit_train(frame.loc[frame['Split'].eq('train')])


def classify_question(question: str, context: str | None = None, *,
                      classifier: QuestionClassifier | None = None, method="Verb Rule",
                      allow_http=False) -> QuestionPrediction:
    from qmlb4.contracts import Status
    if not isinstance(question,str) or not question.strip() or (context is not None and not isinstance(context,str)):
        return QuestionPrediction(None,None,"","Enter a non-blank question and optional text Context.",Status.INVALID_INPUT)
    if method.startswith('Qwen') and not allow_http:
        return QuestionPrediction(None,None,"","No request sent. Enable real Qwen calls and submit.",Status.ABSTAINED)
    try:
        model=classifier
        if model is None:
            if method=='Verb Rule': model=VerbRuleClassifier()
            elif method=='TF-IDF + Linear SVM':
                digest=sha256(DEFAULT_DATASET)
                if digest!=SOURCE_SHA256: raise ValueError('Source hash mismatch')
                model=_svm_for_hash(digest)
            elif method in ('Qwen Zero-shot','Qwen Few-shot'):
                from dataclasses import replace
                from pathlib import Path
                from qmlb4.classifiers.qwen_http import load_config,QwenHTTPAdapter
                from qmlb4.classifiers.qwen import QwenZeroShotClassifier,QwenFewShotClassifier
                cfg=replace(load_config(Path(__file__).resolve().parents[2]/'configs/qwen_dev_v1.json'),retries=0,max_requests=1)
                adapter=QwenHTTPAdapter(cfg,allow_http=True)
                if method=='Qwen Zero-shot': model=QwenZeroShotClassifier(adapter)
                else:
                    if sha256(DEFAULT_DATASET)!=SOURCE_SHA256: raise ValueError('Source hash mismatch')
                    frame=load_dataset()
                    model=QwenFewShotClassifier(adapter,frame.loc[frame['Split'].eq('train')])
            else: return QuestionPrediction(None,None,"","Unknown classification method.",Status.INVALID_INPUT)
        return model.predict(question,context)
    except Exception as exc:
        return QuestionPrediction(None,None,"","Classification failed: "+type(exc).__name__,Status.FAILED)

# TODO: coordinate the independent AnswerAnalyzer.


def analyze_answer(question, reference_answer, context=None, *, method="Label matching baseline",
                   allow_http=False, analyzer=None):
    """Build models only on explicit submission; optional analyzer injection for offline tests."""
    from qmlb4.answers.analyzers import LabelMatchingAnalyzer, QwenAnswerAnalyzer, unavailable, invalid
    from qmlb4.contracts import Status
    if invalid(question,reference_answer,context):
        return unavailable(Status.INVALID_INPUT,"Enter a non-blank question and answer."), {}
    if method == "Qwen contextual analysis" and not allow_http:
        return unavailable(Status.ABSTAINED,"No request sent. Enable real Qwen calls and submit to analyze."), {}
    try:
        if analyzer is None:
            if method == "Label matching baseline": analyzer=LabelMatchingAnalyzer()
            elif method == "Qwen contextual analysis":
                from dataclasses import replace
                from pathlib import Path
                from qmlb4.classifiers.qwen_http import QwenHTTPAdapter, load_config
                cfg=replace(load_config(Path(__file__).resolve().parents[2]/"configs/qwen_dev_v1.json"),retries=0,max_requests=1)
                analyzer=QwenAnswerAnalyzer(QwenHTTPAdapter(cfg,allow_http=True))
            else: return unavailable(Status.INVALID_INPUT,"Unknown analysis method."), {}
        result=analyzer.analyze(question,reference_answer,context)
        return result,getattr(analyzer,'last_trace',{})
    except Exception as exc:
        return unavailable(Status.FAILED,"Answer analysis failed: "+type(exc).__name__), {}
