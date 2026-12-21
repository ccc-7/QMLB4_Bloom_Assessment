"""Handwritten examples only; no candidate/test-label-driven rule design."""
import unittest
from pathlib import Path
from qmlb4.classifiers import VerbRuleClassifier
from qmlb4.contracts import Bloom, Status, QuestionClassifier
from qmlb4.services import classify_question

class VerbRuleTests(unittest.TestCase):
    def setUp(self):
        self.model = VerbRuleClassifier()

    def test_six_levels_and_verbatim_evidence(self):
        cases = [
            ('Please DEFINE a stack.', Bloom.REMEMBER, 'DEFINE a stack'),
            ('Explain how virtual memory works.', Bloom.UNDERSTAND, 'Explain how virtual memory works'),
            ('Given this procedure, trace its execution.', Bloom.APPLY, 'trace its execution'),
            ('Compare the two network topologies.', Bloom.ANALYSE, 'Compare the two network topologies'),
            ('Justify the choice of scheduling policy.', Bloom.EVALUATE, 'Justify the choice of scheduling policy'),
            ('Design a new cache protocol.', Bloom.CREATE, 'Design a new cache protocol'),
        ]
        self.assertIsInstance(self.model, QuestionClassifier)
        for question, bloom, evidence in cases:
            with self.subTest(question=question):
                result = self.model.predict(question)
                self.assertEqual(result.status, Status.OK)
                self.assertEqual(result.predicted_bloom, bloom)
                self.assertEqual(result.evidence, evidence)
                self.assertIn(result.evidence, question)
                self.assertTrue(result.rationale)
                self.assertIsNone(result.confidence)

    def test_invalid_input(self):
        for question in ('', '  \n ', None, 42):
            with self.subTest(question=question):
                self.assertEqual(self.model.predict(question).status, Status.INVALID_INPUT)
        self.assertEqual(self.model.predict('Define a stack.', 42).status, Status.INVALID_INPUT)

    def test_no_hit_or_background_words(self):
        for question in ('What happens next?', 'The lecturer will design a system.',
                         'A tool can explain memory.', 'The system can explain and create artifacts.',
                         'The notes mention explain, create and design.', 'Do not create a protocol.',
                         'The word "analyse" appears in the notes.'):
            with self.subTest(question=question):
                self.assertEqual(self.model.predict(question).status, Status.ABSTAINED)
        self.assertEqual(self.model.predict('What happens next?', 'Design a protocol.').status, Status.ABSTAINED)

    def test_background_does_not_override_directive(self):
        question = 'The notes discuss how to create a system. Define a process.'
        result = self.model.predict(question, 'The lecture will analyse and evaluate designs.')
        self.assertEqual(result.predicted_bloom, Bloom.REMEMBER)
        self.assertEqual(result.evidence, 'Define a process')

    def test_conflicting_directives_abstain(self):
        for question in ('Define a stack and design a new stack API.',
                         'Explain memory; calculate its capacity.',
                         'Compare protocols. Create a new protocol.'):
            with self.subTest(question=question):
                result = self.model.predict(question)
                self.assertEqual(result.status, Status.ABSTAINED)
                self.assertIsNone(result.predicted_bloom)
                self.assertEqual(result.evidence, '')

    def test_same_level_directives(self):
        self.assertEqual(self.model.predict('Define a stack and list its operations.').predicted_bloom,
                         Bloom.REMEMBER)

    def test_evaluate_disambiguation(self):
        self.assertEqual(self.model.predict('Evaluate this result.').status, Status.ABSTAINED)
        for context, bloom in [('It is a numerical expression.', Bloom.APPLY),
                               ('Use the stated criteria.', Bloom.EVALUATE)]:
            result = self.model.predict('Evaluate this result.', context)
            self.assertEqual(result.predicted_bloom, bloom)
            self.assertIn(result.evidence, 'Evaluate this result.')
        result = self.model.predict('Evaluate the expression.', 'Use the stated criteria.')
        self.assertEqual(result.status, Status.ABSTAINED)

    def test_explicit_question_forms_and_scenario_directives(self):
        for question, expected in (
            ('What is the definition of a semaphore?', Bloom.REMEMBER),
            ('What are the differences between polling and interrupts?', Bloom.ANALYSE),
            ('Could you paraphrase this definition?', Bloom.UNDERSTAND),
            ('Using the supplied steps, simulate the first round.', Bloom.APPLY),
            ('Based on the requirements, appraise the design.', Bloom.EVALUATE),
            ('You are asked to invent a new routing strategy.', Bloom.CREATE),
        ):
            with self.subTest(question=question):
                result = self.model.predict(question)
                self.assertEqual(result.predicted_bloom, expected)
                self.assertIn(result.evidence, question)
        self.assertEqual(self.model.predict('What is the output?').status, Status.ABSTAINED)
        self.assertEqual(self.model.predict('What is the definition of a lock? Invent a new one.').status,
                         Status.ABSTAINED)

    def test_service_contract(self):
        result = classify_question('Define a stack.')
        self.assertEqual(result.predicted_bloom, Bloom.REMEMBER)
        class Stub:
            def predict(self, question, context=None):
                self.inputs = (question, context)
                return result
        stub = Stub()
        self.assertIs(classify_question('q', 'c', classifier=stub), result)
        self.assertEqual(stub.inputs, ('q', 'c'))

class ClassificationAppTests(unittest.TestCase):
    def make_app(self):
        # Same sandbox-only compatibility adjustment as the initialization UI tests.
        import os
        from unittest.mock import patch
        mkdir = os.mkdir
        def sandbox_mkdir(path, mode=0o777, *, dir_fd=None):
            return mkdir(path, 0o777, dir_fd=dir_fd)
        with patch('tempfile._os.mkdir', side_effect=sandbox_mkdir):
            from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'app.py')).run(timeout=30)
        app.sidebar.radio[0].set_value('Question Classification').run()
        return app

    def test_success_same_submission_and_replace_result(self):
        app = self.make_app()
        app.text_area(key='question').set_value('Please DEFINE a stack.')
        app.text_area(key='context').set_value('The lecture discusses how to design systems.')
        app.button[0].click().run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(app.success[0].value, 'Bloom: Remember')
        self.assertEqual(app.code[0].value, 'DEFINE a stack')
        self.assertTrue(any('recalling a definition' in text.value for text in app.markdown))
        # A later invalid submission must not leave the previous successful result visible.
        app.text_area(key='question').set_value(' ')
        app.button[0].click().run()
        self.assertEqual(len(app.success), 0)
        self.assertEqual(len(app.code), 0)
        self.assertIn('non-blank', app.error[0].value)

    def test_abstention_feedback(self):
        app = self.make_app()
        for question in ('What happens next?', 'Evaluate this result.',
                         'Define a stack and create a new API.'):
            with self.subTest(question=question):
                app.text_area(key='question').set_value(question)
                app.button[0].click().run()
                self.assertEqual(len(app.exception), 0)
                self.assertTrue(any('Abstained:' in item.value for item in app.warning))
                self.assertEqual(len(app.success), 0)

if __name__ == '__main__':
    unittest.main()
