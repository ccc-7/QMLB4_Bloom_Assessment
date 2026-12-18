"""All Qwen responses are synthetic. Any accidental network access is forbidden."""
import csv
import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch
import pandas as pd
from qmlb4.contracts import Bloom, Status, QuestionClassifier
from qmlb4.classifiers.qwen_http import QwenConfig, QwenHTTPAdapter
from qmlb4.classifiers.qwen import QwenZeroShotClassifier, QwenFewShotClassifier, select_examples
from qmlb4.experiments.runner import build_models, run_models, write_results

QUESTION = 'Define a Stack.'

def response(obj=None, usage=True):
    if obj is None:
        obj = dict(status='ok',predicted_bloom='Remember',evidence='Define a Stack.',rationale='The task asks for recall of a definition.')
    envelope = dict(id='mock-id',model='mock-actual-model',choices=[dict(message=dict(content=json.dumps(obj)))])
    if usage: envelope['usage'] = dict(prompt_tokens=10,completion_tokens=8,total_tokens=18)
    return 200, {'x-request-id':'mock-request'}, json.dumps(envelope)

class MockTransport:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.calls = []
    def __call__(self, endpoint, payload, key, timeout):
        self.calls.append(payload)
        result = next(self.responses)
        if isinstance(result, Exception): raise result
        return result

def pool():
    return pd.DataFrame([dict(**{'Question ID':label.value+'-a','Question':QUESTION,
        'Question Context':'', 'Bloom Label':label.value, 'Split':'train',
        'Reference Answer':'PRIVATEANSWER', 'Rationale':'PRIVATEANNOTATION'}) for label in Bloom])

class QwenTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {'QWEN_API_KEY':'offline-secret'})
        self.env.start()
        self.network = patch('qmlb4.classifiers.qwen_http.urlopen', side_effect=AssertionError('Network forbidden'))
        self.network.start()
    def tearDown(self):
        self.network.stop()
        self.env.stop()
    def make(self, responses, **kwargs):
        transport = MockTransport(responses)
        config = QwenConfig('mock-model','https://example.invalid/chat/completions',retry_delay=0,**kwargs)
        adapter = QwenHTTPAdapter(config,transport=transport,sleep=lambda _:None)
        return QwenZeroShotClassifier(adapter), transport

    def test_success_trace_and_zero_shot_allowlist(self):
        model, transport = self.make([response()])
        self.assertIsInstance(model,QuestionClassifier)
        result = model.predict(QUESTION)
        self.assertEqual(result.status,Status.OK)
        self.assertIsNone(result.confidence)
        self.assertIn(result.evidence,QUESTION)
        user = json.loads(transport.calls[0]['messages'][1]['content'])
        self.assertEqual(user,{'target':{'Question':QUESTION,'Context':''}})
        trace = model.last_trace
        self.assertEqual(trace['example_ids'],[])
        self.assertEqual(trace['attempts'][0]['actual_model'],'mock-actual-model')
        self.assertEqual(trace['attempts'][0]['request_id'],'mock-request')
        self.assertEqual(trace['attempts'][0]['usage']['total_tokens'],18)
        self.assertNotIn('offline-secret',json.dumps(trace))

    def test_active_abstention(self):
        obj = dict(status='abstained',predicted_bloom=None,evidence='',rationale='Insufficient information.')
        model,_ = self.make([response(obj)])
        self.assertEqual(model.predict(QUESTION).status,Status.ABSTAINED)
        self.assertEqual(model.last_trace['status'],'model_abstained')

    def test_invalid_json_label_evidence_and_schema(self):
        cases = [
            (200,{},json.dumps({'choices':[{'message':{'content':'not json'}}]})),
            response(dict(status='ok',predicted_bloom='Analyze',evidence='Define',rationale='Recall.')),
            response(dict(status='ok',predicted_bloom='Remember',evidence='invented quotation',rationale='Recall.')),
            response(dict(status='ok',predicted_bloom='Remember',evidence='define a stack.',rationale='Recall.')),
            response(dict(status='abstained',predicted_bloom='Remember',evidence='',rationale='Unsure.')),
        ]
        for case in cases:
            with self.subTest(case=case):
                model,transport = self.make([case])
                result = model.predict(QUESTION)
                self.assertEqual(result.status,Status.FAILED)
                self.assertEqual(result.evidence,'')
                self.assertIsNone(result.predicted_bloom)
                self.assertEqual(len(transport.calls),1)

    def test_context_evidence(self):
        model,_ = self.make([response(dict(status='ok',predicted_bloom='Remember',
            evidence='Exact Context!',rationale='The context supports recall.'))])
        self.assertEqual(model.predict(QUESTION,'Exact Context!').status,Status.OK)

    def test_transient_retries_and_usage_unknown(self):
        model,transport = self.make([TimeoutError(),(429,{},''),response(usage=False)],retries=2)
        self.assertEqual(model.predict(QUESTION).status,Status.OK)
        self.assertEqual(len(transport.calls),3)
        attempts=model.last_trace['attempts']
        self.assertEqual([e['status'] for e in attempts],['transport_transient','http_429','received'])
        self.assertTrue(all(value is None for event in attempts for value in event['usage'].values()))

    def test_auth_and_bad_request_not_retried(self):
        for code in (400,401,403,404,422):
            with self.subTest(code=code):
                model,transport=self.make([(code,{},'secret server error')],retries=3)
                result=model.predict(QUESTION)
                self.assertEqual(result.status,Status.FAILED)
                self.assertEqual(len(transport.calls),1)
                self.assertNotIn('secret server error',result.rationale)

    def test_retry_limit(self):
        model,transport=self.make([TimeoutError(),TimeoutError()],retries=1)
        self.assertEqual(model.predict(QUESTION).status,Status.FAILED)
        self.assertEqual(len(transport.calls),2)

    def test_request_and_token_budget_stops(self):
        model,transport=self.make([response()],max_requests=1)
        model.predict(QUESTION)
        self.assertEqual(model.predict(QUESTION).status,Status.FAILED)
        self.assertEqual(model.last_trace['status'],'budget_exhausted')
        self.assertEqual(len(transport.calls),1)
        model,transport=self.make([],max_reserved_tokens=1)
        self.assertEqual(model.predict(QUESTION).status,Status.FAILED)
        self.assertEqual(len(transport.calls),0)
        model,transport=self.make([TimeoutError()],max_requests=1,retries=1)
        self.assertEqual(model.predict(QUESTION).status,Status.FAILED)
        self.assertEqual(len(model.last_trace['attempts']),1)
        self.assertGreater(model.adapter.reserved_tokens,0)

    def test_missing_key_and_invalid_input_no_send(self):
        model,transport=self.make([])
        self.assertEqual(model.predict(' ').status,Status.INVALID_INPUT)
        with patch.dict(os.environ,{'QWEN_API_KEY':''}):
            self.assertEqual(model.predict(QUESTION).status,Status.FAILED)
            self.assertEqual(model.last_trace['status'],'missing_api_key')
        self.assertEqual(len(transport.calls),0)

    def test_few_shot_train_only_determinism_and_no_private_fields(self):
        train=pool()
        extra=train.iloc[:1].copy()
        extra['Question ID']='Remember-z'
        train=pd.concat([extra,train],ignore_index=True)
        self.assertEqual(select_examples(train),select_examples(train.iloc[::-1]))
        model,transport=self.make([response()])
        few=QwenFewShotClassifier(model.adapter,train)
        few.predict(QUESTION)
        self.assertEqual(len(few.last_trace['example_ids']),6)
        self.assertEqual(few.last_trace['example_ids'][0],'Remember-a')
        user=json.loads(transport.calls[0]['messages'][1]['content'])
        self.assertEqual(set(user['target']),{'Question','Context'})
        self.assertEqual(len(user['candidate_examples']),6)
        self.assertNotIn('PRIVATE',json.dumps(transport.calls))
        for split in ('dev','test'):
            bad=train.copy();bad.loc[0,'Split']=split
            with self.assertRaises(ValueError):QwenFewShotClassifier(model.adapter,bad)

    def test_default_baselines_never_construct_qwen(self):
        with patch('qmlb4.classifiers.qwen_http.QwenHTTPAdapter',side_effect=AssertionError('Qwen forbidden')), \
             patch('qmlb4.experiments.runner.TfidfSVMClassifier') as svm:
            models=build_models(pool())
        self.assertEqual(list(models),['Verb Rule','TF-IDF + Linear SVM'])
        svm.return_value.fit_train.assert_called_once()

    def test_runner_four_methods_retains_failures_and_abstention(self):
        abstain=dict(status='abstained',predicted_bloom=None,evidence='',rationale='Unsure.')
        model,_=self.make([response(),response(abstain),(401,{},''),response()])
        with patch('qmlb4.experiments.runner.TfidfSVMClassifier') as svm:
            svm.return_value.fit_train.return_value.predict.return_value = model.predict(' ')
            svm.return_value.fit_train.return_value.last_trace = {}
            models=build_models(pool(),['verb-rule','svm','qwen-zero','qwen-few'],adapter=model.adapter)
        dev=pool().iloc[:2].copy();dev['Split']='dev'
        rows,metrics=run_models(models,dev,run_id='offline',dataset_sha256='fixture')
        self.assertEqual(len(rows),8)
        for name in models:
            self.assertEqual([r['Question ID'] for r in rows if r['model_name']==name],dev['Question ID'].tolist())
        self.assertEqual(metrics['Qwen Zero-shot']['status_counts']['abstained'],1)
        self.assertEqual(metrics['Qwen Few-shot']['status_counts']['failed'],1)
        folder=Path('cache/qwen_runner_fixture')
        write_results(folder,rows,metrics)
        try:
            with (folder/'predictions.csv').open(encoding='utf-8',newline='') as f: saved=list(csv.DictReader(f))
            self.assertEqual(len(saved),8)
            self.assertTrue(any(r['status']=='failed' for r in saved))
            with self.assertRaises(FileExistsError):write_results(folder,rows,metrics)
        finally:
            (folder/'predictions.csv').unlink();(folder/'report.json').unlink();folder.rmdir()
        bad=dev.copy();bad['Split']='test'
        with self.assertRaises(ValueError):run_models(models,bad,run_id='offline',dataset_sha256='fixture')

    def test_real_http_disabled_by_default(self):
        with self.assertRaises(ValueError):QwenHTTPAdapter(QwenConfig('mock','https://example.invalid/chat'))
