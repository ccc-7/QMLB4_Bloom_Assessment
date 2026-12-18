import unittest
from unittest.mock import patch
from qmlb4.contracts import AnswerPrediction,QuestionPrediction,Bloom,Alignment,Status
from qmlb4.answers.analyzers import LabelMatchingAnalyzer
from qmlb4.services import analyze_answer
import test_answers as answer_helpers
from qmlb4.answers.demo import ANSWERS

class IndependentAnswerTests(unittest.TestCase):
    def parse(self,bloom,alignment,status='ok',evidence=None):
        if evidence is None: evidence=ANSWERS[2][:30]
        obj=dict(status=status,answer_bloom=bloom,alignment=alignment,evidence=evidence,
            rationale='Fixture reasoning only.',feedback='Explain the required link.')
        return answer_helpers.AnswerTests().call(obj)

    def test_contract_and_parser_alignment_without_bloom(self):
        for declared in ('ok','abstained'):
            result,model,_=self.parse(None,'partly_demonstrates',declared)
            self.assertIsNone(result.demonstrated_bloom)
            self.assertEqual(result.alignment_status,Alignment.PARTLY_DEMONSTRATES)
            self.assertEqual(result.evidence_status,Status.OK)
            self.assertEqual(model.last_trace['model_declared_status'],declared)
            self.assertEqual(model.last_trace['status'],'independent_result')

    def test_bloom_without_alignment(self):
        result,_,_=self.parse('Understand',None)
        self.assertEqual(result.demonstrated_bloom,Bloom.UNDERSTAND)
        self.assertEqual(result.alignment_status,Status.ABSTAINED)

    def test_missing_is_not_illegal_or_unlocatable(self):
        for bloom,alignment,evidence in [(None,'invalid','Insertion sort.'),
            ('invalid','demonstrates','Insertion sort.'),(None,'demonstrates','invented')]:
            result,_,_=self.parse(bloom,alignment,evidence=evidence)
            self.assertEqual(result.evidence_status,Status.FAILED)
            self.assertEqual(result.alignment_status,Status.FAILED)

    def test_full_model_abstention_trace(self):
        result,model,_=self.parse(None,None,'abstained','')
        self.assertEqual(model.last_trace['status'],'model_abstained')
        self.assertEqual(result.alignment_status,Status.ABSTAINED)

    def test_baseline_separate_endpoint_diagnostics_and_preservation(self):
        for qs,ans in [(Status.ABSTAINED,Status.OK),(Status.OK,Status.ABSTAINED),
                       (Status.ABSTAINED,Status.ABSTAINED),(Status.FAILED,Status.OK)]:
            class Stub:
                def __init__(self):self.i=0
                def predict(self,text,context=None):
                    status=(qs,ans)[self.i];self.i+=1
                    return QuestionPrediction(Bloom.REMEMBER if status==Status.OK else None,None,
                        text if status==Status.OK else '', 'Fixture endpoint reason',status)
            model=LabelMatchingAnalyzer(Stub())
            result=model.analyze('Question','Answer')
            self.assertEqual(model.last_trace['question_status'],qs.value)
            self.assertEqual(model.last_trace['answer_status'],ans.value)
            if ans==Status.OK:self.assertEqual(result.demonstrated_bloom,Bloom.REMEMBER)
            self.assertNotIsInstance(result.alignment_status,Alignment)

    def test_service_does_not_overwrite_independent_result(self):
        result,model,_=self.parse(None,'does_not_demonstrate')
        with patch.object(model,'analyze',return_value=result):
            got,_=analyze_answer('Question','Answer',method='Qwen contextual analysis',allow_http=True,analyzer=model)
        self.assertIs(got,result)

    def test_ui_shows_independent_alignment(self):
        result=AnswerPrediction(None,'Insertion sort.',Status.OK,Alignment.PARTLY_DEMONSTRATES,'Fixture only.')
        with patch('qmlb4.services.analyze_answer',return_value=(result,{})):
            app=answer_helpers.AnswerAppTests().app()
            app.selectbox[0].set_value('Qwen contextual analysis').run()
            app.text_area(key='answer_question').set_value('Question')
            app.text_area(key='reference_answer').set_value('Insertion sort.')
            app.checkbox[0].check();app.button[0].click().run()
            self.assertEqual(len(app.exception),0)
            self.assertTrue(any('Answer Bloom: Unavailable' in m.value for m in app.markdown))
            self.assertTrue(any('Alignment: partly_demonstrates' in m.value for m in app.markdown))
