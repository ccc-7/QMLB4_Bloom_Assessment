import csv
import tempfile
from pathlib import Path
_TEST_CACHE = Path(__file__).resolve().parents[1] / "cache"
_TEST_CACHE.mkdir(exist_ok=True)
tempfile.tempdir = str(_TEST_CACHE) 
import tempfile
import unittest
from pathlib import Path
from qmlb4.contracts import (Bloom, Status, Alignment, QuestionPrediction,
                              AnswerPrediction, QuestionClassifier, AnswerAnalyzer)
from qmlb4.data.dataset import (COLUMNS, DEFAULT_DATASET, SOURCE_SHA256,
    load_dataset, validate_dataset, dataset_statistics, sha256, DatasetValidationError)

class DatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = load_dataset(expected_rows=1000)

    def test_source_shape_and_hash(self):
        self.assertEqual(self.df.shape, (1000, 14))
        self.assertEqual(tuple(self.df.columns), COLUMNS)
        self.assertEqual(sha256(DEFAULT_DATASET), SOURCE_SHA256)

    def test_domains_and_groups(self):
        validate_dataset(self.df)
        self.assertEqual(set(self.df['Bloom Label']), set(Bloom))
        self.assertEqual(set(self.df['Course']), {'DSA','COA','OS','CN'})
        self.assertEqual(set(self.df['Split']), {'train','dev','test'})
        self.assertTrue(self.df.groupby('Group ID')['Split'].nunique().eq(1).all())

    def test_blanks_preserved(self):
        self.assertEqual(self.df['Answer Bloom'].eq('').sum(), 157)
        self.assertFalse(self.df.isna().any().any())
        self.assertEqual(dataset_statistics(self.df)['rows'], 1000)

    def test_schema_order(self):
        with self.assertRaises(DatasetValidationError):
            validate_dataset(self.df[list(reversed(COLUMNS))])

    def test_invalid_values(self):
        for column, value in [('Bloom Label','Analyze'), ('Course','Other'),
                ('Split','validation'), ('Group ID',''), ('Question ID',''),
                ('Answer Bloom','Unknown'), ('Alignment','yes')]:
            with self.subTest(column=column):
                frame = self.df.copy()
                frame.loc[0,column] = value
                with self.assertRaises(DatasetValidationError):
                    validate_dataset(frame)

    def test_ai_generated_train_only_without_leakage(self):
        # A single synthetic group has exactly one split, so leakage cannot explain rejection.
        frame = self.df.iloc[:1].copy()
        frame.loc[frame.index[0], 'Source'] = 'AI-generated'
        frame.loc[frame.index[0], 'Group ID'] = 'synthetic-only-group'
        frame.loc[frame.index[0], 'Split'] = 'train'
        validate_dataset(frame)
        for split in ('dev', 'test'):
            with self.subTest(split=split):
                frame.loc[frame.index[0], 'Split'] = split
                self.assertTrue(frame.groupby('Group ID')['Split'].nunique().eq(1).all())
                with self.assertRaisesRegex(DatasetValidationError, 'train-only'):
                    validate_dataset(frame)

    def test_leakage(self):
        frame = self.df.copy()
        frame.loc[1,'Group ID'] = frame.loc[0,'Group ID']
        frame.loc[1,'Split'] = 'test' if frame.loc[0,'Split'] != 'test' else 'train'
        with self.assertRaisesRegex(DatasetValidationError, 'Group leakage'):
            validate_dataset(frame)

    def test_duplicate_id_and_whitespace(self):
        frame = self.df.copy()
        frame.loc[1,'Question ID'] = frame.loc[0,'Question ID']
        with self.assertRaises(DatasetValidationError): validate_dataset(frame)
        frame = self.df.copy()
        frame.loc[0,'Group ID'] += ' '
        with self.assertRaises(DatasetValidationError): validate_dataset(frame)

    def test_wrong_row_count(self):
        with self.assertRaises(DatasetValidationError):
            validate_dataset(self.df, expected_rows=999)

    def test_malformed_csv(self):
        path = _TEST_CACHE / 'malformed_fixture.csv'
        try:
            for width in (13,15):
                with path.open('w',encoding='utf-8',newline='') as handle:
                    writer=csv.writer(handle)
                    writer.writerow(COLUMNS)
                    writer.writerow(['x']*width)
                with self.assertRaises(DatasetValidationError): load_dataset(path)
        finally:
            path.unlink(missing_ok=True)

class ContractTests(unittest.TestCase):
    def test_predictions(self):
        result=QuestionPrediction(Bloom.APPLY,0.5,'quote','reason',Status.OK)
        self.assertEqual(result.predicted_bloom,Bloom.APPLY)
        for status in (Status.ABSTAINED,Status.INVALID_INPUT,Status.FAILED):
            self.assertIsNone(QuestionPrediction(None,None,'','reason',status).predicted_bloom)
        answer=AnswerPrediction(None,'',Status.ABSTAINED,Status.ABSTAINED,'Unavailable')
        self.assertIsNone(answer.demonstrated_bloom)
        self.assertEqual(len(Status),4)

    def test_invalid_contracts(self):
        for confidence in (-0.1,1.1,float('nan')):
            with self.assertRaises(ValueError):
                QuestionPrediction(Bloom.APPLY,confidence,'','',Status.OK)
        with self.assertRaises(ValueError):
            QuestionPrediction(None,None,'','',Status.OK)
        with self.assertRaises(ValueError):
            AnswerPrediction(None,'','unknown',Alignment.DEMONSTRATES,'')

class AppTests(unittest.TestCase):
    def test_pages_render(self):
        # Python 3.11.18 mode=0o700 temp ACLs conflict with the managed sandbox.
        # Restrict this compatibility adjustment to test-framework import only.
        import os
        from unittest.mock import patch
        mkdir = os.mkdir
        def sandbox_mkdir(path, mode=0o777, *, dir_fd=None):
            return mkdir(path, 0o777, dir_fd=dir_fd)
        with patch('tempfile._os.mkdir', side_effect=sandbox_mkdir):
            from streamlit.testing.v1 import AppTest
        app=AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'app.py')).run(timeout=30)
        self.assertEqual(len(app.exception),0)
        for page in ['Question Classification','Answer Cognition Analysis',
                     'Model Comparison','Experiment Results']:
            app.sidebar.radio[0].set_value(page).run()
            self.assertEqual(len(app.exception),0)

if __name__ == '__main__': unittest.main()
