import unittest
from dataclasses import replace
from unittest.mock import patch
from qmlb4.classifiers.qwen_http import load_config,build_payload,serialize_payload,reservation_units,QwenHTTPAdapter
from qmlb4.experiments.preflight import inspect
from qmlb4.smoke import smoke_question
from test_qwen import pool,MockTransport,response,QUESTION
import pandas as pd

class PreflightTests(unittest.TestCase):
    def test_raw_http_false_and_exact_wire_budget(self):
        cfg=load_config('configs/qwen_dev_v1.json')
        payload=build_payload(cfg,[{'role':'user','content':'Unicode: \u03b1'}])
        self.assertIs(payload['enable_thinking'],False)
        self.assertNotIn('extra_body',payload)
        self.assertEqual(reservation_units(cfg,payload),len(serialize_payload(payload))+512+256)
        from qmlb4.classifiers.qwen_http import HTTPTransport
        with patch('qmlb4.classifiers.qwen_http.urlopen',side_effect=TimeoutError()) as send:
            with self.assertRaises(TimeoutError): HTTPTransport()(cfg.endpoint,payload,'mock-key',30)
        self.assertEqual(send.call_args.args[0].data,serialize_payload(payload))

    def test_offline_plan_dynamic_and_deficit(self):
        data=pool();dev=data.iloc[:2].copy();dev['Split']='dev';dev['Question ID']=['d1','d2']
        cfg=replace(load_config('configs/qwen_dev_v1.json'),max_reserved_tokens=1)
        with patch('qmlb4.classifiers.qwen_http.urlopen',side_effect=AssertionError('No HTTP')):
            plan=inspect(cfg,pd.concat([data,dev],ignore_index=True))
        self.assertEqual(plan['expected_predictions'],8)
        self.assertEqual(plan['base_requests'],4)
        self.assertEqual(plan['unit_shortfall'],plan['base_units']-1)
        self.assertEqual(plan['worst_case_units'],plan['base_units']*(1+cfg.retries))
        self.assertEqual(len(plan['few_shot_ids']),6)

    def test_smoke_and_adapter_share_non_thinking_unknown_server(self):
        cfg=load_config('configs/qwen_dev_v1.json');transport=MockTransport([response()])
        with patch.dict('os.environ',{'QWEN_API_KEY':'mock-key'}):
            record=smoke_question('qwen-zero',QUESTION,allow_http=True,config=cfg,transport=transport)
        self.assertIs(transport.calls[0]['enable_thinking'],False)
        self.assertEqual(record['non_thinking']['explicit_request_fields'],{'enable_thinking':False})
        self.assertEqual(record['non_thinking']['server_confirmed'],'unknown')
        self.assertNotIn('pending model/endpoint selection',record['non_thinking']['compatibility'])
