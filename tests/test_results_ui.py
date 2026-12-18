import csv
import io
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from qmlb4.services.results import discover_runs,load_run,comparison_ids,linked_questions
from qmlb4.services import classify_question,_svm_for_hash
from qmlb4.contracts import Bloom,Status,QuestionPrediction

FOUR='20261207T072409Z_c96cca01'
TWO='20261206T121235Z_785546b1'

class ResultTests(unittest.TestCase):
    def test_real_saved_acceptance_and_two_method_compatibility(self):
        runs,_=discover_runs()
        self.assertNotIn('smoke',runs);self.assertNotIn('preflight',runs)
        old=load_run(runs[TWO]);self.assertEqual(len(old['methods']),2);self.assertEqual(len(old['rows']),64)
        run=load_run(runs[FOUR]);self.assertEqual(len(run['rows']),128);self.assertEqual(len(run['ids']),32)
        counts=[sum(r['status']=='ok' and r['prediction']==r['candidate_label'] for r in bucket.values()) for bucket in run['by_method'].values()]
        self.assertEqual(counts,[0,25,21,18])
        qid='Q408-2022-COA-016'
        self.assertIn(qid,comparison_ids(run,True))
        linked,error=linked_questions(run);self.assertIsNone(error);self.assertTrue(linked[qid]['Question'])
        self.assertEqual([bucket[qid]['prediction'] for bucket in run['by_method'].values()],['','Apply','Apply','Analyse'])
        for name in run['methods'][1:]:
            self.assertTrue(run['by_method'][name][qid]['evidence']);self.assertTrue(run['by_method'][name][qid]['rationale'])
        self.assertEqual(run['report_bytes'],(runs[FOUR]/'report.json').read_bytes())
        self.assertEqual(run['prediction_bytes'],(runs[FOUR]/'predictions.csv').read_bytes())

    def test_hash_mismatch_blocks_join(self):
        runs,_=discover_runs();run=load_run(runs[FOUR]);run['dataset_hash']='wrong'
        linked,error=linked_questions(run);self.assertEqual(linked,{});self.assertIn('hash mismatch',error)

    def test_shuffled_id_alignment_and_bad_duplicates(self):
        runs,_=discover_runs();run=load_run(runs[TWO])
        folder=Path('cache/result_fixture');folder.mkdir(exist_ok=True)
        try:
            (folder/'report.json').write_bytes(run['report_bytes'])
            rows=list(reversed(run['rows']))
            def save(rows):
                with (folder/'predictions.csv').open('w',encoding='utf-8',newline='') as f:
                    writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
            save(rows);loaded=load_run(folder)
            for name in run['methods']:
                for qid in run['ids']:self.assertEqual(loaded['by_method'][name][qid],run['by_method'][name][qid])
            save(rows+[rows[0]])
            with self.assertRaisesRegex(ValueError,'Duplicate'):load_run(folder)
        finally:
            (folder/'report.json').unlink();(folder/'predictions.csv').unlink();folder.rmdir()

    def test_svm_train_once_with_mock_only(self):
        _svm_for_hash.cache_clear()
        result=QuestionPrediction(Bloom.APPLY,None,'input','fixture',Status.OK)
        with patch('qmlb4.classifiers.TfidfSVMClassifier') as constructor:
            constructor.return_value.fit_train.return_value.predict.return_value=result
            a=classify_question('Calculate a value.',method='TF-IDF + Linear SVM')
            b=classify_question('Calculate another value.',method='TF-IDF + Linear SVM')
            self.assertEqual(a,b);constructor.return_value.fit_train.assert_called_once()
            train=constructor.return_value.fit_train.call_args.args[0]
            self.assertTrue(train.Split.eq('train').all())
        _svm_for_hash.cache_clear()

class ResultAppTests(unittest.TestCase):
    def app(self):
        import os
        mkdir=os.mkdir
        def sandbox_mkdir(path,mode=0o777,*,dir_fd=None):return mkdir(path,0o777,dir_fd=dir_fd)
        with patch('tempfile._os.mkdir',side_effect=sandbox_mkdir):
            from streamlit.testing.v1 import AppTest
        return AppTest.from_file(str(Path('app.py').resolve())).run(timeout=30)

    def test_history_browsing_zero_calls_and_download_bytes(self):
        import streamlit as st
        actual=st.download_button
        with patch('qmlb4.services.classify_question',side_effect=AssertionError('No prediction')), \
             patch('qmlb4.classifiers.qwen_http.urlopen',side_effect=AssertionError('No HTTP')), \
             patch('qmlb4.classifiers.TfidfSVMClassifier.fit_train',side_effect=AssertionError('No fit')), \
             patch('streamlit.download_button',wraps=actual) as download:
            app=self.app();app.sidebar.radio[0].set_value('Experiment Results').run()
            for run_id in (TWO,FOUR):
                app.selectbox(key='selected_run').set_value(run_id).run()
                self.assertEqual(len(app.exception),0)
                calls=download.call_args_list[-2:]
                self.assertEqual(calls[0].kwargs['data'],(Path('outputs')/run_id/'report.json').read_bytes())
                self.assertEqual(calls[1].kwargs['data'],(Path('outputs')/run_id/'predictions.csv').read_bytes())
            app.sidebar.radio[0].set_value('Model Comparison').run()
            app.selectbox(key='selected_run').set_value(FOUR).run()
            app.checkbox(key='disagreements_only').check().run()
            app.selectbox(key='comparison_question').set_value('Q408-2022-COA-016').run()
            self.assertEqual(len(app.exception),0)
            self.assertTrue(any('Analyse' in m.value for m in app.markdown))
            self.assertEqual(len(app.code),3)

    def test_question_methods_no_repeat_or_stale_method(self):
        result=QuestionPrediction(Bloom.APPLY,None,'Calculate','Fixture rationale',Status.OK)
        with patch('qmlb4.services.classify_question',return_value=result) as service:
            app=self.app();app.sidebar.radio[0].set_value('Question Classification').run()
            self.assertEqual(len(app.checkbox),0)
            app.selectbox(key='question_method').set_value('Qwen Few-shot').run()
            self.assertEqual(service.call_count,0)
            app.text_area(key='question').set_value('Calculate a value.')
            app.checkbox(key='question_http').check()
            app.button[0].click().run()
            self.assertEqual(service.call_count,1)
            self.assertEqual(service.call_args.kwargs['method'],'Qwen Few-shot')
            self.assertTrue(service.call_args.kwargs['allow_http'])
            app.run();self.assertEqual(service.call_count,1)
            app.selectbox(key='question_method').set_value('TF-IDF + Linear SVM').run()
            self.assertEqual(service.call_count,1);self.assertEqual(len(app.success),0)
            self.assertEqual(len(app.checkbox),0)
            app.sidebar.radio[0].set_value('Answer Cognition Analysis').run()
            self.assertEqual(len(app.checkbox),0)

    def test_qwen_service_guard_and_mock_transport(self):
        from test_qwen import MockTransport,response,QUESTION
        transport=MockTransport([response(),response()])
        from qmlb4.classifiers.qwen_http import QwenHTTPAdapter
        actual=QwenHTTPAdapter
        with patch('qmlb4.classifiers.qwen_http.QwenHTTPAdapter',side_effect=lambda cfg,**kw:actual(cfg,transport=transport)),patch.dict('os.environ',{'QWEN_API_KEY':'mock-key'}):
            for name in ('Qwen Zero-shot','Qwen Few-shot'):
                denied=classify_question(QUESTION,method=name)
                self.assertEqual(denied.status,Status.ABSTAINED)
                result=classify_question(QUESTION,method=name,allow_http=True)
                self.assertEqual(result.status,Status.OK)
        self.assertEqual(len(transport.calls),2)
