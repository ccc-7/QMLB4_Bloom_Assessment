# Comparison and administration plan

Send only reviewer_instructions.md and reviewer_worksheet.md to reviewers initially. Do not send
Dev/answer analysis reports or model artifacts. Obtain at least one independent reviewer before
model/owner discussion, preferably two; record experience, date and initial judgments. Preserve
initial sheets, adjudication notes and later consensus separately. Review is not completed yet.

Nine stimuli are sourced from five primary train records (plus one sibling train implementation for context), not Test, not the six question-prompt examples,
and not N1-N3/G1/sorting policy examples. Check current repository design history before claiming
no informal prior exposure; repository absence cannot prove a person's lack of exposure. Source
provenance is in curator_provenance.json. Three full/excerpt pairs and one full/withheld-context
pair provide variation without authoring new questions. Full/excerpt pairs are dependent and
may still both fulfill a short task; categories are design intentions, not preassigned judgments.
Some sources are AI-generated candidate materials; no semantic correctness is presumed. These
train stimuli may have been seen by SVM training; independence refers to human judgments and
absence from answer prompt design, not model-unseen data. Do not report them as blind gold.

Freeze these inputs and prompt/config before running both answer routes on identical inputs in
a separately authorized step. Keep model output hidden until human sheets are returned. No
calls made for these cases yet. Randomize review order in a later version if memory/order effects
are a concern; retain mapping to R IDs, and never silently overwrite the original sheet.

Compare Alignment and Answer Bloom separately: exact agreement/all 9; substantive coverage
(number of known judgments/9); agreement among jointly known judgments with its denominator;
unknown/abstain matches separately. Show field-level confusion and per-case differences, not
only one score. Label-matching baseline's unavailable fields count toward noncoverage, not a
successful substantive judgment. With two humans, report pre-adjudication human-human agreement
and assess model-human differences against each reviewer as well as any later consensus.

Assess evidence in two stages: exact substring check (mechanical) and human relevance/sufficiency
for the claimed process (qualitative). On absent evidence record unavailable, not perfect relevance.
Review whether explanation identifies specific required/missing links and distinguishes answer
omission from missing context. Compare quote scope with rationale claims. Annotate factual errors
and rubric ambiguity separately. Report small, paired developmental sampling limits; do not tune
on these cases and then advertise the same results as independent validation. Independent human
review and broader fresh cases remain future work.


## Packet v2 finalization

Reviewer-facing worksheet contains R identifiers only. Administrative provenance remains separate.
R01/R02, R03/R04 and R05/R06 retain their full/excerpt pairing and sources. R07/R08 keep exactly
the same question and answer: R07 now includes the actual IsExistEL implementation transcribed
in the sibling train source, whereas R08 still lacks both shared specification and implementation.
R09 is an additional complete scenario with an explicit justification demand and a choice-only
answer excerpt. No expected judgment is assigned. Reviewer denominator is now nine throughout;
report paired observations descriptively, not as nine independent random samples. Preserve the
completed Dev analysis and real four-case answer review as historical development evidence.


## Reusable offline workflow update

Current packet must be answered in displayed order: R08 before R07 to avoid revealing the
implementation before the missing-context judgment. Preserve initial judgments, do not revise
R08 after seeing R07. R09 punctuation was normalized only; source/answer meaning unchanged.
Do not randomize away this ordering instruction for this packet. Nine blank entries verified.

review_cases.json exports neutral stimuli; human_review_template.json is an optional JSON
transcription template. Actual independent records are still unreturned. The reusable entry
qmlb4.answers.compare_reviews matches arbitrary batches and reviewer/method keys by case_id;
see offline_comparison_format.md. Missing records remain visible and in coverage denominators,
not silently excluded. First verification uses only explicitly simulated inputs. Send only the
two established Markdown reviewer documents initially; JSON/template is for recording afterwards.
