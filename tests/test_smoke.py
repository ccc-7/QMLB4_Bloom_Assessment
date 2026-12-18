"""Single-question smoke tests; same handwritten target for zero/few, mock only."""
import json
import os
import unittest
from unittest.mock import patch
from qmlb4.smoke import smoke_question
from qmlb4.classifiers.qwen_http import QwenConfig
from test_qwen import pool, MockTransport, response, QUESTION

class SmokeTests(unittest.TestCase):
    def setUp(self):
        self.env=patch.dict(os.environ,{'QWEN_API_KEY':'offline-secret'})
        self.env.start()
        self.network=patch('qmlb4.classifiers.qwen_http.urlopen',side_effect=AssertionError('No network'))
        self.network.start()
        self.cfg=QwenConfig('mock-model','https://example.invalid/chat',retries=5,max_requests=500)
    def tearDown(self):
        self.network.stop();self.env.stop()

    def test_same_question_zero_and_few_reuse_service(self):
        for method in ('qwen-zero','qwen-few'):
            with self.subTest(method=method):
                transport=MockTransport([response()])
                with patch('qmlb4.smoke.classify_question', wraps=__import__('qmlb4.services',fromlist=['classify_question']).classify_question) as service:
                    result=smoke_question(method,QUESTION,'A data structures course.',allow_http=True,
                        config=self.cfg,transport=transport,train_pool=pool())
                service.assert_called_once()
                self.assertEqual(service.call_args.args,(QUESTION,'A data structures course.'))
                self.assertEqual(result['status'],'ok')
                self.assertEqual(result['kind'],'smoke_test')
                self.assertEqual(result['bloom'],'Remember')
                self.assertEqual(result['local_budget']['requests'],1)
                self.assertGreater(result['local_budget']['reserved_units'],0)
                self.assertEqual(result['usage']['total_tokens'],18)
                self.assertEqual(result['returned_model'],'mock-actual-model')
                self.assertEqual(result['request_id'],'mock-request')
                self.assertEqual(result['config']['retries'],0)
                self.assertEqual(result['config']['max_requests'],1)
                user=json.loads(transport.calls[0]['messages'][1]['content'])
                self.assertEqual(user['target'],{'Question':QUESTION,'Context':'A data structures course.'})
                if method=='qwen-zero':
                    self.assertNotIn('candidate_examples',user)
                    self.assertEqual(result['trace']['example_ids'],[])
                else:
                    self.assertEqual(len(user['candidate_examples']),6)
                    self.assertEqual(len(result['trace']['example_ids']),6)
                self.assertNotIn('offline-secret',json.dumps(result))

    def test_no_authorization_never_calls_transport_or_loads_data(self):
        transport=MockTransport([])
        with patch('qmlb4.smoke.load_dataset',side_effect=AssertionError('No dataset load')):
            for method in ('qwen-zero','qwen-few'):
                result=smoke_question(method,QUESTION,config=self.cfg,transport=transport)
                self.assertEqual(result['diagnostic'],'http_not_authorized')
                self.assertEqual(result['local_budget']['requests'],0)
                self.assertEqual(result['usage']['total_tokens'],'unknown')
        self.assertEqual(len(transport.calls),0)

    def test_transient_failure_at_most_one_attempt_diagnostic_retained(self):
        for failure in (TimeoutError(),(429,{},'')):
            transport=MockTransport([failure,response()])
            result=smoke_question('qwen-zero',QUESTION,allow_http=True,config=self.cfg,transport=transport)
            self.assertEqual(result['status'],'failed')
            self.assertEqual(len(transport.calls),1)
            self.assertEqual(len(result['trace']['attempts']),1)
            self.assertIn(result['diagnostic'],('transport_transient','http_429'))
            self.assertEqual(result['usage']['total_tokens'],'unknown')

    def test_non_thinking_not_invented(self):
        transport=MockTransport([response(usage=False)])
        result=smoke_question('qwen-zero',QUESTION,allow_http=True,config=self.cfg,transport=transport)
        self.assertNotIn('enable_thinking',transport.calls[0])
        self.assertEqual(result['non_thinking']['explicit_request_fields'],{})
        self.assertEqual(result['non_thinking']['server_confirmed'],'unknown')
        self.assertEqual(result['trace']['attempts'][0]['request_settings']['non_thinking_fields'],{})
        self.assertEqual(result['usage']['total_tokens'],'unknown')

    def test_bad_configuration_or_response_preserves_failure_record(self):
        with patch('qmlb4.smoke.QwenConfig.from_env',side_effect=ValueError('private detail')):
            result=smoke_question('qwen-zero',QUESTION,allow_http=True)
        self.assertEqual(result['diagnostic'],'setup_or_prediction_failed:ValueError')
        self.assertNotIn('private detail',json.dumps(result))
        transport=MockTransport([(200,{},'not JSON')])
        result=smoke_question('qwen-zero',QUESTION,allow_http=True,config=self.cfg,transport=transport)
        self.assertEqual(result['status'],'failed')
        self.assertEqual(result['diagnostic'],'invalid_envelope')
        self.assertEqual(result['trace']['attempts'][0]['status'],'invalid_envelope')

    def test_no_key_no_send_and_invalid_input(self):
        transport=MockTransport([])
        with patch.dict(os.environ,{'QWEN_API_KEY':''}):
            result=smoke_question('qwen-zero',QUESTION,allow_http=True,config=self.cfg,transport=transport)
        self.assertEqual(result['diagnostic'],'missing_api_key')
        self.assertEqual(len(transport.calls),0)
        self.assertEqual(smoke_question('qwen-zero',' ')['status'],'invalid_input')

    def test_http_redirect_does_not_make_a_second_send(self):
        from qmlb4.classifiers.qwen_http import _NoRedirect, HTTPTransport
        from urllib.error import HTTPError
        import io
        self.assertIsNone(_NoRedirect().redirect_request(None,None,302,'redirect',{},'https://elsewhere.invalid'))
        error=HTTPError('https://example.invalid/chat',302,'redirect',{},io.BytesIO(b''))
        with patch('qmlb4.classifiers.qwen_http.urlopen',side_effect=error) as send:
            result=smoke_question('qwen-zero',QUESTION,allow_http=True,
                config=self.cfg,transport=HTTPTransport())
        self.assertEqual(send.call_count,1)
        self.assertEqual(result['diagnostic'],'http_302')
