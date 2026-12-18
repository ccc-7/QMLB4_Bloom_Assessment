# Answer analysis criteria ? owner-reviewed development policy v2

Basis: Taiyu Chen's 2026-12-07 review in answer_demo_owner_review.md.
These reviewed development examples informed the policy; they are not independent blind gold.

1. Identify the primary cognitive demand and the essential reasoning required by the task,
   including any explicit rubric. Do not reduce a multi-action task to its first verb.
2. Assess the cognitive process actually shown in the answer. A plausible choice alone does
   not reveal how it was reached. Do not infer an unwritten process from the final conclusion.
3. Quote exact answer text, preserving punctuation and line breaks. Describe omissions in
   Rationale, never as invented quotations. Link each required reasoning component to what
   is present or absent. Brevity alone does not establish missing reasoning.
4. Judge Answer Bloom from demonstrated cognition, independently of Alignment. Unknown maps
   to demonstrated_bloom=None. It is not a lower Bloom category.
5. Judge Alignment against the specific task demand, not label equality or rank differences.
   For a clear task primarily requiring justification, a bare choice without core justification
   can warrant does_not_demonstrate. Relevant but incomplete explanation can warrant
   partly_demonstrates; reasoning connecting specific conditions, action and selection criterion
   can warrant demonstrates. State the particular link supporting each decision.
6. Distinguish an answer omission under a complete task from missing essential task context.
   The former permits a supported mismatch judgment; the latter permits Alignment abstention
   while preserving an evidence-supported Answer Bloom. Alignment abstention maps to
   Status.ABSTAINED, represented as null in model JSON, not a fourth alignment class.

## Reviewed development checklist (not model findings)

| Case | Owner Answer Bloom | Owner Alignment | Required development check |
| --- | --- | --- | --- |
| N1 | unknown | does_not_demonstrate | Retain mismatch independently of unknown cognitive process; missing core justification |
| N2 | Understand | partly_demonstrates | General relevant benefit is not the specific column-order argument |
| N3 | Evaluate | demonstrates | Specific conditions and performance criterion support the choice |
| G1 | Understand | abstain | General answer cognition survives unavailable scenario suitability |

Production prompt contains only general criteria, not these cases, IDs, answers or expected labels.
No independent model-quality evidence follows from mock responses or this checklist.

## Representation and limits

Prompt qmlb4-answer-v2 uses existing six JSON keys. A known field uses a valid label; an unknown
field uses null. At least one known judgment requires exact answer evidence and status ok.
If both are unknown, status abstained, both null and empty evidence. Rationale explains each
missing judgment and identifies demonstrated/missing reasoning; Feedback provides a concrete step.
Evidence status describes quote availability, not Bloom certainty. Blank UI input remains invalid_input.
Contract, parser and interface already support these combinations; no contract conflict was found.

Label matching remains a separate weak comparison baseline: equal known labels -> demonstrates,
different known labels -> does_not_demonstrate, unavailable labels -> alignment unavailable.
It does not implement this task-aware rubric and does not infer partial matches from rank.

Further policy refinement for flawed reasoning, explicit rubrics and multi-demand tasks should be
documented after further review. Evaluate both routes against independent human judgments later.
