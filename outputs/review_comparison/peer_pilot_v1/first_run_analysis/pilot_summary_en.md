# First real answer-analysis comparison: developmental pilot

Nine paired computer-course answer stimuli were judged by one anonymous reviewer (PEER-001)
and analyzed once with qwen-plus using qmlb4-answer-v2. The label-matching baseline was also
run on identical inputs. This is a single-reviewer developmental pilot, not an independent
human-gold benchmark or evidence of general effectiveness. Paired and excerpted items are
not nine independent random samples. The first responses, judgments and frozen inputs remain
unchanged; this report was prepared offline without model calls.

Input checks found nine exact matches to the frozen cases. All Qwen attempts returned HTTP 200,
with one attempt per case and no retry. Qwen supplied both substantive fields for all nine.
Answer Bloom agreed with the reviewer in **3/9** cases (33.3%). Alignment agreed in **5/8**
jointly judged cases (62.5%), or **5/9** across all cases (55.6%). The reviewer abstained on
R08 Alignment; that original abstention is excluded only from the jointly judged denominator,
not recoded as a model error or successful match. Human substantive coverage was 9/9 for Bloom
and 8/9 for Alignment. Baseline coverage was 0/9 for both, leaving zero jointly judged cases:
its agreement rate is undefined, rather than 0% or a successful agreement through abstention.

**Explicit requirement coverage.** R02 supplies a syndrome formula but omits the requested
error-free result. Qwen treated that result as implicitly derivable and assigned demonstrates,
where the reviewer assigned partly_demonstrates. In R04, the reviewer credited the supplied
holder-authority relationship but noted missing component enumeration; Qwen assigned
 does_not_demonstrate while describing partial recall. R06 similarly received demonstrates
from Qwen on an implicit scope distinction, although its feedback asked for that distinction
to be stated explicitly. These cases motivate checking each explicit demand separately before
combining them into Alignment, without silently supplying omitted reasoning.

**Context and independent fields.** R07 and R08 share the same question and answer. R07 includes
the implementation; R08 does not. The reviewer retained Understand but abstained on R08
Alignment. Qwen instead assigned Remember/demonstrates, treating the answer's algorithm claims
as sufficient evidence of the unavailable implementation. On R07 Alignment agreed, but Apply
versus the reviewer's Analyse highlights a cognitive-boundary judgment and unresolved storage
conventions, not a transport or parser error.

**Evidence and consistency.** All nine model quotations locate exactly in the answers; human
quotations also locate when checked separately. This establishes textual provenance, not
semantic support. R09 illustrates the difference: the model's quotation supports only a choice,
and its rationale acknowledges no evaluation, yet its Bloom is Evaluate. Alignment
 does_not_demonstrate agrees with the reviewer. Its feedback additionally demands a single,
self-contained structure and overstates the exclusion of a hash-set scan: neither restriction
is stated in the task. Feedback must not introduce unannounced grading constraints.

The proposed next rubric checks explicit demand coverage, separates task-context sufficiency
from answer cognition, and checks label/explanation/feedback consistency against evidence.
These are drafts, not production changes: v2 remains active. Fresh cases, frozen before calls,
and independent reviewer judgments should assess these checks. Existing pilot results should
not be repeatedly tuned and then reused as confirmatory evaluation.
