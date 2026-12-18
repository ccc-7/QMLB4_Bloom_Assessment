import json
import shutil
import unittest
from pathlib import Path
from unittest.mock import patch
from qmlb4.answers.validate_review import read_cases,run
from test_qwen import MockTransport

class ReviewValidationTests(unittest.TestCase):
    def test_read_actual_review_without_expectations_in_input(self):
        cases=read_cases()
        self.assertEqual([c['case_id'] for c in cases],['N1','N2','N3','G1'])
        self.assertEqual(cases[0]['human_expectation']['answer_bloom'],'unknown')
        self.assertIn('No preceding topology',cases[-1]['input']['Context'])
        for case in cases:
            self.assertEqual(set(case['input']),{'Question','Context','Reference Answer'})
            self.assertTrue(case['input']['Reference Answer'])

    def test_offline_no_send_and_mock_four_max(self):
        import tempfile
        from uuid import uuid4
        folder=Path('cache')/('review_'+uuid4().hex)
        mock_folder=Path(str(folder)+'_mock')
        try:
            with patch('qmlb4.classifiers.qwen_http.urlopen',side_effect=AssertionError('No real HTTP')):
                report=run(folder)
                self.assertEqual(report['requests'],0)
                for case in read_cases():
                    saved=json.loads((folder/(case['case_id']+'.json')).read_text())
                    self.assertIn('question_status',saved['baseline']['trace'])
                    self.assertEqual(saved['qwen']['execution'],'not_requested')
                body=json.dumps({'choices':[{'message':{'content':json.dumps(dict(status='abstained',
                    answer_bloom=None,alignment=None,evidence='',rationale='Mock uncertainty.',feedback='Provide context.'))}}]})
                transport=MockTransport([(200,{},body)]*4)
                with patch.dict('os.environ',{'QWEN_API_KEY':'mock-key'}):
                    report=run(mock_folder,allow_http=True,transport=transport)
                self.assertEqual(report['requests'],4)
                self.assertEqual(report['config']['retries'],0)
                for payload,case in zip(transport.calls,read_cases()):
                    expected=dict(case['input']);expected['Context']=expected['Context'] or ''
                    self.assertEqual(json.loads(payload['messages'][1]['content']),expected)
                with self.assertRaises(FileExistsError):run(folder)
        finally:
            for target in (folder,mock_folder):
                if target.exists():
                    for p in target.iterdir():p.unlink()
                    target.rmdir()
