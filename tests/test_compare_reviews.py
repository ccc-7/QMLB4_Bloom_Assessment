import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from qmlb4.answers.compare_reviews import compare,read,run
BASE=Path('docs/reviews/2026-12-08/simulated_inputs')

class ComparisonTests(unittest.TestCase):
    def test_simulated_normal_unknown_abstention_failure_missing(self):
        r=compare(read(BASE/'cases.json'),read(BASE/'reviews.json'),BASE/'predictions',['baseline','qwen'])
        def metric(method,field):return next(x for x in r['summaries'] if x['method']==method and x['field']==field)
        b=metric('baseline','Answer Bloom');self.assertEqual(b['total'],3)
        self.assertEqual(b['jointly_known'],1);self.assertEqual(b['agreements'],1)
        self.assertEqual(b['prediction_coverage'],1/3)
        q=metric('qwen','Answer Bloom');self.assertIsNone(q['agreement_when_jointly_known'])
        self.assertEqual(q['availability']['prediction'],dict(known=0,unknown=1,abstained=0,failed=1,invalid_input=0,missing=1))
        self.assertTrue(r['rows'][0]['prediction_evidence_locatable'])
        self.assertTrue(any('missing prediction' in w for w in r['warnings']))

    def test_duplicate_and_illegal_rejected(self):
        c=read(BASE/'cases.json');h=read(BASE/'reviews.json')
        with self.assertRaises(ValueError):compare(c+[c[0]],h,BASE/'predictions',['baseline'])
        with self.assertRaises(ValueError):compare(c,h+[h[0]],BASE/'predictions',['baseline'])
        h[0]['alignment']='wrong'
        with self.assertRaises(ValueError):compare(c,h,BASE/'predictions',['baseline'])

    def test_missing_human_and_multiple_reviewers(self):
        c=read(BASE/'cases.json');h=read(BASE/'reviews.json')[:1]
        h.append(dict(h[0],reviewer_id='SIMULATED-SECOND'))
        r=compare(c,h,BASE/'predictions',['baseline'])
        self.assertEqual(len(r['rows']),6)
        self.assertTrue(any('missing human' in w for w in r['warnings']))
        self.assertEqual(len(r['summaries']),4)

    def test_preserve_originals_and_no_overwrite(self):
        import uuid
        folder=Path('cache')/('compare_'+uuid.uuid4().hex)
        try:
            run(BASE/'cases.json',BASE/'reviews.json',BASE/'predictions',folder,['baseline','qwen'])
            self.assertEqual((folder/'human_reviews_original.json').read_bytes(),(BASE/'reviews.json').read_bytes())
            with self.assertRaises(FileExistsError):run(BASE/'cases.json',BASE/'reviews.json',BASE/'predictions',folder,['baseline'])
        finally:
            if folder.exists():
                for p in (folder/'predictions_original').iterdir():p.unlink()
                (folder/'predictions_original').rmdir()
                for p in folder.iterdir():p.unlink()
                folder.rmdir()
