"""Small independent fixtures, never real dev/test labels for model design."""
import csv
import json
import unittest
from pathlib import Path
from unittest.mock import patch
import pandas as pd
from qmlb4.contracts import Bloom, Status, QuestionPrediction, QuestionClassifier
from qmlb4.classifiers import TfidfSVMClassifier, VerbRuleClassifier
from qmlb4.experiments.runner import evaluate_model, summarize, write_results, LABELS


def fixture():
    return pd.DataFrame([
        {"Question ID": "t1", "Question": "Define amber memory.", "Question Context": "amber recall",
         "Bloom Label": "Remember", "Split": "train", "Evidence": "forbiddenmetadata"},
        {"Question ID": "t2", "Question": "Name amber memory.", "Question Context": "amber recall",
         "Bloom Label": "Remember", "Split": "train", "Evidence": "forbiddenmetadata"},
        {"Question ID": "t3", "Question": "Design violet protocol.", "Question Context": "violet invention",
         "Bloom Label": "Create", "Split": "train", "Evidence": "forbiddenmetadata"},
        {"Question ID": "t4", "Question": "Create violet protocol.", "Question Context": "violet invention",
         "Bloom Label": "Create", "Split": "train", "Evidence": "forbiddenmetadata"},
    ])

class SVMTests(unittest.TestCase):
    def test_train_vocabulary_and_feature_allowlist(self):
        train = fixture()
        model = TfidfSVMClassifier().fit_train(train)
        self.assertIsInstance(model, QuestionClassifier)
        vocab = model.pipeline.named_steps['tfidf'].vocabulary_
        model.predict('Devonlytoken Define memory.', 'Contextonlytoken')
        self.assertNotIn('devonlytoken', vocab)
        self.assertNotIn('contextonlytoken', vocab)
        self.assertNotIn('forbiddenmetadata', vocab)
        self.assertNotIn('remember', vocab)  # label is not a feature
        self.assertIn('recall', vocab)  # context is an allowed feature
        wrong = train.copy()
        wrong.loc[0, 'Split'] = 'dev'
        with self.assertRaises(ValueError): model.fit_train(wrong)

    def test_predict_evidence_and_shared_preprocessing(self):
        model = TfidfSVMClassifier().fit_train(fixture())
        q, context = 'DEFINE Amber memory!', 'amber recall'
        result = model.predict(q, context)
        self.assertEqual(result.status, Status.OK)
        self.assertEqual(result.predicted_bloom, Bloom.REMEMBER)
        self.assertTrue(result.evidence)
        self.assertTrue(result.evidence in q or result.evidence in context)
        self.assertIn('positive cue', result.rationale)
        self.assertIsNone(result.confidence)
        # The exact assembled text is passed to the fitted pipeline during prediction.
        with patch.object(model.pipeline, 'predict', wraps=model.pipeline.predict) as predict:
            model.predict(q, context)
            self.assertEqual(predict.call_args.args[0], [q+'\n'+context])

    def test_context_evidence(self):
        model = TfidfSVMClassifier().fit_train(fixture())
        q, context = 'zzunknown!', 'VIOLET invention.'
        result = model.predict(q, context)
        self.assertEqual(result.status, Status.OK)
        self.assertTrue(result.evidence in context)
        self.assertIn('Question Context', result.rationale)

    def test_invalid_unfitted_and_no_evidence(self):
        model = TfidfSVMClassifier()
        self.assertEqual(model.predict(' ').status, Status.INVALID_INPUT)
        self.assertEqual(model.predict('Valid question').status, Status.FAILED)
        model.fit_train(fixture())
        result = model.predict('zzunknown')
        self.assertEqual(result.status, Status.OK)
        self.assertEqual(result.evidence, '')
        self.assertIn('No supporting quotation', result.rationale)

class RunnerTests(unittest.TestCase):
    def test_same_ordered_cohort(self):
        dev = fixture().iloc[:2].copy()
        dev['Split'] = 'dev'
        models = [VerbRuleClassifier(), TfidfSVMClassifier().fit_train(fixture())]
        cohorts = []
        for model in models:
            rows = evaluate_model(model, dev, run_id='fixture', model_name='model', dataset_sha256='fixture')
            cohorts.append([r['Question ID'] for r in rows])
            for row, item in zip(rows, dev.to_dict('records')):
                if row['evidence']:
                    self.assertTrue(row['evidence'] in item['Question'] or
                                    row['evidence'] in item['Question Context'])
        self.assertEqual(cohorts, [dev['Question ID'].tolist()]*2)

    def test_all_statuses_in_file_and_denominator(self):
        dev = pd.concat([fixture().iloc[:1]]*4, ignore_index=True)
        dev['Question ID'] = ['d1','d2','d3','d4']
        class Mixed:
            def __init__(self): self.i = 0
            def predict(self, question, context=None):
                i = self.i
                self.i += 1
                if i == 0: return QuestionPrediction(Bloom.REMEMBER,None,'Define','cue',Status.OK)
                if i == 1: return QuestionPrediction(None,None,'','no hit',Status.ABSTAINED)
                if i == 2: raise RuntimeError('synthetic failure')
                return QuestionPrediction(None,None,'','invalid',Status.INVALID_INPUT)
        rows = evaluate_model(Mixed(), dev, run_id='fixture', model_name='Mixed', dataset_sha256='fixture')
        report = summarize(rows)
        self.assertEqual(report['total'], 4)
        self.assertEqual(report['coverage'], .25)
        self.assertEqual(report['accuracy'], .25)
        self.assertEqual(report['status_counts'], dict(ok=1,abstained=1,invalid_input=1,failed=1))
        remember = report['per_class']['Remember']
        self.assertEqual(remember['support'], 4)
        self.assertEqual(remember['recall'], .25)
        self.assertAlmostEqual(report['macro_f1'], .4/6)
        self.assertEqual(report['confusion_matrix']['counts'][0], [1,0,0,0,0,0,3])
        folder = Path('cache/runner_fixture')
        write_results(folder, rows, report)
        try:
            with (folder/'predictions.csv').open(encoding='utf-8',newline='') as f:
                saved = list(csv.DictReader(f))
            self.assertEqual(len(saved), 4)
            self.assertEqual([r['status'] for r in saved], ['ok','abstained','failed','invalid_input'])
            self.assertEqual(json.loads((folder/'report.json').read_text())['total'], 4)
        finally:
            (folder/'predictions.csv').unlink()
            (folder/'report.json').unlink()
            folder.rmdir()

    def test_zero_denominators_fixed_six_classes(self):
        report = summarize([])
        self.assertEqual(report['macro_f1'], 0)
        self.assertEqual(list(report['per_class']), LABELS)
        self.assertTrue(all(p['precision']==p['recall']==p['f1']==p['support']==0
                            for p in report['per_class'].values()))
