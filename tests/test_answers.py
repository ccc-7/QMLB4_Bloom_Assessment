import json
import unittest
from pathlib import Path
from unittest.mock import patch
from qmlb4.answers.analyzers import LabelMatchingAnalyzer,QwenAnswerAnalyzer
from qmlb4.answers.demo import QUESTION,ANSWERS
from qmlb4.contracts import AnswerAnalyzer,AnswerPrediction,QuestionPrediction,Bloom,Status,Alignment
from qmlb4.classifiers.qwen_http import QwenHTTPAdapter,load_config
from qmlb4.services import analyze_answer
from test_qwen import MockTransport

class AnswerTests(unittest.TestCase):
    def test_baseline_real_demo_outputs(self):
        model=LabelMatchingAnalyzer()
        self.assertIsInstance(model,AnswerAnalyzer)
        for answer in ANSWERS:
            self.assertEqual(model.analyze(QUESTION,answer).evidence_status,Status.ABSTAINED)
        self.assertEqual(model.analyze(QUESTION,'').evidence_status,Status.INVALID_INPUT)

    def test_baseline_answer_only_and_mapping(self):
        class Stub:
            def __init__(self,label): self.calls=[];self.label=label
            def predict(self,text,context=None):
                self.calls.append((text,context))
                return QuestionPrediction(Bloom.EVALUATE if len(self.calls)==1 else self.label,None,text,'fixture',Status.OK)
        for label,alignment in ((Bloom.EVALUATE,Alignment.DEMONSTRATES),(Bloom.REMEMBER,Alignment.DOES_NOT_DEMONSTRATE)):
            stub=Stub(label);result=LabelMatchingAnalyzer(stub).analyze('Question','Answer','Context')
            self.assertEqual(stub.calls,[('Question','Context'),('Answer',None)])
            self.assertEqual(result.alignment_status,alignment)

    def call(self,obj,answer=ANSWERS[2]):
        envelope=json.dumps({'model':'mock','choices':[{'message':{'content':json.dumps(obj)}}]})
        transport=MockTransport([(200,{},envelope)])
        cfg=load_config('configs/qwen_dev_v1.json')
        model=QwenAnswerAnalyzer(QwenHTTPAdapter(cfg,transport=transport))
        with patch.dict('os.environ',{'QWEN_API_KEY':'mock-key'}): result=model.analyze(QUESTION,answer)
        return result,model,transport

    def test_qwen_mock_schema_and_answer_evidence(self):
        # Preset mock labels validate plumbing only, not empirical discrimination.
        for alignment in Alignment:
            obj=dict(status='ok',answer_bloom='Evaluate',evidence=ANSWERS[2][:30],alignment=alignment.value,
                rationale='The task requests a justified choice; the answer links input order to low shifting cost.',
                feedback='Explain when many inversions would make another choice preferable.')
            result,model,transport=self.call(obj)
            self.assertEqual(result.evidence_status,Status.OK)
            self.assertEqual(result.alignment_status,alignment)
            self.assertIn(result.evidence,ANSWERS[2])
            user=json.loads(transport.calls[0]['messages'][1]['content'])
            self.assertEqual(set(user),{'Question','Context','Reference Answer'})
            self.assertEqual(model.last_trace['prompt_version'],'qmlb4-answer-v2')

    def test_qwen_rejects_question_only_quote_and_bad_labels(self):
        obj=dict(status='ok',answer_bloom='Evaluate',evidence=QUESTION,alignment='demonstrates',rationale='Reason.',feedback='Specific step.')
        result,_,_=self.call(obj)
        self.assertEqual(result.evidence_status,Status.FAILED)
        obj['evidence']=ANSWERS[2][:20];obj['answer_bloom']='Invalid'
        self.assertEqual(self.call(obj)[0].evidence_status,Status.FAILED)

    def test_abstention_and_context_insufficient(self):
        obj=dict(status='abstained',answer_bloom=None,evidence='',alignment=None,rationale='The intended criterion is ambiguous.',feedback='Provide the selection criterion.')
        result,_,_=self.call(obj)
        self.assertEqual(result.alignment_status,Status.ABSTAINED)
        transport=MockTransport([])
        model=QwenAnswerAnalyzer(QwenHTTPAdapter(load_config('configs/qwen_dev_v1.json'),transport=transport))
        self.assertEqual(model.analyze(QUESTION,' ').evidence_status,Status.INVALID_INPUT)
        self.assertEqual(transport.calls,[])

    def test_service_denies_unenabled_qwen(self):
        with patch('qmlb4.classifiers.qwen_http.urlopen',side_effect=AssertionError('No network')):
            result,trace=analyze_answer(QUESTION,ANSWERS[0],method='Qwen contextual analysis')
        self.assertEqual(result.evidence_status,Status.ABSTAINED)
        self.assertEqual(trace,{})

class AnswerAppTests(unittest.TestCase):
    def app(self):
        import os
        mkdir=os.mkdir
        def sandbox_mkdir(path,mode=0o777,*,dir_fd=None):return mkdir(path,0o777,dir_fd=dir_fd)
        with patch('tempfile._os.mkdir',side_effect=sandbox_mkdir):
            from streamlit.testing.v1 import AppTest
        app=AppTest.from_file(str(Path('app.py').resolve())).run()
        app.sidebar.radio[0].set_value('Answer Cognition Analysis').run()
        return app

    def test_baseline_and_empty_submission(self):
        app=self.app()
        app.text_area(key='answer_question').set_value(QUESTION)
        app.text_area(key='reference_answer').set_value(ANSWERS[0])
        app.button[0].click().run()
        self.assertEqual(len(app.exception),0)
        self.assertTrue(any('Status: abstained' in m.value for m in app.markdown))
        app.text_area(key='reference_answer').set_value('')
        app.button[0].click().run()
        self.assertTrue(any('Status: invalid_input' in m.value for m in app.markdown))

    def test_qwen_submit_once_refresh_switch_no_repeat(self):
        result=AnswerPrediction(Bloom.EVALUATE,'Insertion sort.',Status.OK,Alignment.DEMONSTRATES,'Fixture rationale. Feedback: Explain the inversion bound.')
        with patch('qmlb4.services.analyze_answer',return_value=(result,{'prompt_version':'mock'})) as service:
            app=self.app()
            app.selectbox[0].set_value('Qwen contextual analysis').run()
            self.assertEqual(service.call_count,0)
            app.text_area(key='answer_question').set_value(QUESTION)
            app.text_area(key='reference_answer').set_value(ANSWERS[0])
            app.checkbox[0].check()
            app.button[0].click().run()
            self.assertEqual(service.call_count,1)
            self.assertTrue(service.call_args.kwargs['allow_http'])
            self.assertEqual(app.code[0].value,'Insertion sort.')
            app.run();self.assertEqual(service.call_count,1)
            app.selectbox[0].set_value('Label matching baseline').run()
            self.assertEqual(service.call_count,1)
            self.assertEqual(len(app.code),0)
