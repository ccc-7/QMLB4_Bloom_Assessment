# Next answer-analysis criteria ? draft, not deployed

Production remains qmlb4-answer-v2. No new prompt or model decision is applied to historical
records. These proposals respond to a small, single-reviewer developmental pilot and require
review before implementation.

## 1. Check explicit requirements individually

List each explicit required output or reasoning link from the question, then mark it as shown,
partially shown, absent, or unjudgeable from available task context. Attach exact answer quotes
to shown components; describe absence without fabricating quotes. Do not credit a derivable
but unstated result as an explicit answer unless the rubric authorizes implication. Aggregate
Alignment against the primary cognitive demand and approved partial-fulfillment rule, not mere
presence of one relevant fact. Do not automatically fail every answer with any omitted optional
detail; distinguish essential from optional requirements.

Validation: freeze fresh multi-demand tasks with matched full/one-essential-component-omitted
answers. Ask independent humans to record component-level observations before model output.
Compare missing-component detection and aggregate Alignment separately; control length and
phrasing where possible. No current R02/R04/R06 expected labels enter the production prompt.

## 2. Separate contextual sufficiency from demonstrated cognition

Determine whether the supplied question/context establishes the algorithm/scenario needed to
judge suitability. An answer's claims are not independent proof of a missing scenario. When
context is insufficient, allow Alignment abstention while assessing Answer Bloom from the
reasoning actually expressed. Conversely, a clear task can support a mismatch even when the
answer's cognitive process remains unknown. Preserve those independent fields and the reason
for each unknown; do not force both to disappear.

Validation: freeze fresh context-present/context-absent pairs with identical question/answer,
using supplied implementations or scenario constraints with auditable sources. Show absent
context first to reviewers; retain initial ratings. Report both fields' coverage and judgment
changes, distinguishing availability from correctness. Do not silently adjudicate disputed
parameter-copy or input-storage conventions; state them in new tasks.

## 3. Check label, explanation and feedback against the evidence

After a judgment, verify that the selected Answer Bloom describes reasoning evidenced in the
answer, not merely the task's demanded level. Check that the rationale does not both deny and
credit the same required process. Require feedback to address a specified missing link or a
clearly optional extension, without adding unstated constraints. Exact quote matching remains
a mechanical prerequisite, not a semantic validity test.

Validation: use fresh conclusion-only, explanatory and justified-choice answers on complete
tasks. Independent reviewers rate cognitive evidence, internal consistency, and whether feedback
adds constraints; compare these qualitative ratings separately from label agreement. Include
legitimate alternative solutions so feedback is not rewarded for narrowing the task without
basis. Preserve first outputs and preregister the comparison before changing prompts.

## Acceptance and reporting plan

Select new non-Test development material not used in this pilot or prompt design; obtain at
least one additional independent reviewer, preferably two. Freeze inputs and versioned rubric,
record any revisions and adjudication separately. Use identical inputs for both routes. Report
per-field substantive coverage, jointly-known agreement with denominators, unknown/abstention
patterns, exact-quote location, human evidence relevance and feedback-specificity ratings.
A later prompt trial must be separately authorized and compared without overwriting v2 outputs.
Small development gains are not independent confirmation; reserve further cases for confirmation.
