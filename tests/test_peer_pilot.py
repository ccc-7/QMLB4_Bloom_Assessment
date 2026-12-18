import unittest,json
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4
from qmlb4.answers.import_review_docx import extract
from qmlb4.answers.compare_reviews import quote_checks,human
from qmlb4.answers.validate_batch import run
from test_qwen import MockTransport

ROOT=Path('outputs/review_comparison/peer_pilot_v1')
class PeerPilotTests(unittest.TestCase):
    def test_extract_nine_and_r09_original_notes(self):
        records=extract('docs/reviews/2026-12-08/QMLB4_Independent_Answer_Review_Completed.docx','PEER-001')
        self.assertEqual(len(records),9)
        self.assertEqual(len({r['case_id'] for r in records}),9)
        last=next(r for r in records if r['case_id']=='R09')
        self.assertEqual(last['answer_bloom'],'Remember')
        self.assertIn('unknown',last['uncertainty'])
        r3=next(r for r in records if r['case_id']=='R03')
        self.assertEqual(len(r3['evidence_segments']),3)

    def test_segment_checks_do_not_join_and_legacy_supported(self):
        raw=dict(evidence='raw original cell',evidence_segments=['one','three'])
        available,checks=quote_checks(raw,'one two three')
        self.assertTrue(available);self.assertEqual(len(checks),2)
        raw['evidence_segments'].append('missing')
        self.assertFalse(quote_checks(raw,'one two three')[0])
        self.assertTrue(quote_checks(dict(evidence='one'),'one two')[0])

    def test_frozen_batch_offline_and_nine_mock_only(self):
        folder=Path('cache')/('peer_'+uuid4().hex)
        mockfolder=Path(str(folder)+'_mock')
        try:
            with patch('qmlb4.classifiers.qwen_http.urlopen',side_effect=AssertionError('No network')):
                result=run(ROOT/'cases_frozen.json',ROOT/'qwen_config_frozen.json',folder)
                self.assertEqual(result['requests'],0)
                body=json.dumps({'choices':[{'message':{'content':json.dumps(dict(status='abstained',answer_bloom=None,alignment=None,evidence='',rationale='Mock only.',feedback='Mock next step.'))}}]})
                transport=MockTransport([(200,{},body)]*9)
                with patch.dict('os.environ',{'QWEN_API_KEY':'mock-key'}):
                    result=run(ROOT/'cases_frozen.json',ROOT/'qwen_config_frozen.json',mockfolder,allow_http=True,transport=transport)
                self.assertEqual(result['requests'],9)
                self.assertEqual(result['config']['retries'],0)
                for payload in transport.calls:
                    user=json.loads(payload['messages'][1]['content'])
                    self.assertEqual(set(user),{'Question','Context','Reference Answer'})
                    self.assertNotIn('PEER-001',json.dumps(payload))
        finally:
            for target in (folder,mockfolder):
                if target.exists():
                    for p in target.iterdir():p.unlink()
                    target.rmdir()
