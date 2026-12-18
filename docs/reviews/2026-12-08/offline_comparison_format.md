# Offline comparison input format and use

This entry never calls a model. It consumes existing predictions and independent human records.
No case IDs, number of cases, reviewer IDs or prediction directory is fixed in code.

## Cases

--cases takes a JSON array of objects with case_id and input. input has Question, Context,
Reference Answer, preserving exact source text/newlines. review_cases.json exports the current
nine-item worksheet in display order. No expected labels are present. The cases array is the
authoritative denominator and ordering. Prediction inputs must equal these exact inputs; if an
older artifact normalized null Context to empty text, explicitly reconcile and document input
identity before comparing rather than silently attach mismatched text.

## Independent human records

Copy human_review_template.json to a NEW file per collection. Never overwrite a returned
reviewer's original. Fill reviewer_id (same nonempty identifier on all that person's rows),
answer_bloom, alignment, evidence and rationale. The unfilled template deliberately fails
validation: blank judgments are not silently turned into unknown. Combine reviewers by appending
records, retaining reviewer_id. Each (reviewer_id, case_id) must be unique.

answer_bloom accepts Remember, Understand, Apply, Analyse, Evaluate, Create, unknown, abstain,
failed, invalid_input. alignment accepts demonstrates, partly_demonstrates, does_not_demonstrate,
unknown, abstain, failed, invalid_input. Usually humans use unknown for unidentifiable Bloom
and abstain for unavailable Alignment. failed/invalid_input are administrative states only.
Evidence and rationale must be strings; empty evidence remains unavailable, not an exact match.
Do not add judgments from the project owner or model to an independent review record.

## Existing prediction directory

--predictions-dir contains per-case JSON files, following validate_review output:
case_id, input, and method objects (baseline/qwen by default). Each method object reuses the
AnswerPrediction serialization: demonstrated_bloom (valid Bloom or null), evidence,
evidence_status (ok/abstained/failed/invalid_input), alignment_status (valid Alignment or one
of those statuses), rationale. Extra trace and diagnostic fields are preserved in snapshots.
Use --methods to name other method keys. JSON files without case_id (e.g. manifest) are ignored.
Duplicate cases or invalid labels fail; unexpected case IDs or mismatched input fail. Missing
human records/predictions produce explicit warnings and missing availability rows, not invented
failed predictions. execution=not_requested is missing. Nonexistent predictions directory behaves
as all missing and is reported through warnings.

## Output and denominators

--output must be a new directory. comparison.json contains one row per reviewer/method/case,
separate Bloom/Alignment comparisons, exact-quote checks, summaries and missing-record warnings.
All supplied cases are in each coverage denominator. Known judgments define substantive coverage;
unknown, abstained, failed, invalid_input and missing counts are separate for each side/field.
Agreement is reported only when BOTH judgments are substantive, with numerator/denominator.
Zero jointly-known denominator -> null, never 0% or perfect agreement. Unavailable matches do
not count as substantive agreements. Different reviewers are not pooled into a consensus.
Evidence relevance, explanatory support and feedback specificity are explicitly pending human
review, not inferred from substring matching. Originals are copied unchanged to
human_reviews_original.json, cases_original.json and predictions_original/.

## Executed SIMULATED demonstration (not real human/model results)

```cmd
"D:\AnacondaLoad\envs\bloom\python.exe" -m qmlb4.answers.compare_reviews --cases docs/reviews/2026-12-08/simulated_inputs/cases.json --reviews docs/reviews/2026-12-08/simulated_inputs/reviews.json --predictions-dir docs/reviews/2026-12-08/simulated_inputs/predictions --output outputs/review_comparison/simulated_workflow_v2
```

This creates a new output; v1 was already executed. Fixture SIM-A includes normal known
agreement and an unknown model Bloom with known Alignment; SIM-B includes abstention/failure;
SIM-C intentionally lacks both predictions. All names/text are explicitly simulated. These are
not the nine reviewer items and yield no empirical conclusion. Real comparison waits for returned
human forms and corresponding case-matched predictions. Do not compare R cases against N/G
outputs merely because the directory already exists.


## Multiple human evidence quotations

Optional evidence_segments is a list of nonempty verbatim strings. Keep the original evidence
cell unchanged in evidence (including quotation delimiters/connectors). When evidence_segments
is present, each segment is located independently; aggregate locatability means every supplied
segment locates and at least one exists. Never join separate quotations into one contiguous quote.
Existing single-string records remain supported. Original uncertainty/extra fields are preserved
in human_reviews_original.json. Formal label selection is not inferred from uncertainty prose.
