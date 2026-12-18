import unittest
from qmlb4.answers.analyzers import ANSWER_PROMPT,ANSWER_PROMPT_VERSION
from pathlib import Path

class PolicyTests(unittest.TestCase):
    def test_general_prompt_no_review_cases(self):
        self.assertEqual(ANSWER_PROMPT_VERSION,'qmlb4-answer-v2')
        for forbidden in ('customer_id','created_at','link-state','N1','N2','N3','G1'):
            self.assertNotIn(forbidden,ANSWER_PROMPT)
        for phrase in ('missing task context','fields are independent','JSON null','verbatim','primary cognitive demand'):
            self.assertIn(phrase,ANSWER_PROMPT)

    def test_owner_development_checklist_recorded(self):
        text=Path('docs/answer_analysis_criteria_draft.md').read_text(encoding='utf-8')
        for line in ('| N1 | unknown | does_not_demonstrate |','| N2 | Understand | partly_demonstrates |',
                     '| N3 | Evaluate | demonstrates |','| G1 | Understand | abstain |'):
            self.assertIn(line,text)
