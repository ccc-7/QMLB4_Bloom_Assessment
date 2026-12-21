# QMLB4 project status

Current milestone: Phase 11C closed for the Early Term demonstration version.

The formal Specification is mapped in the local acceptance materials.
The separate Python 3.11.18 installation, workbench startup and full local
regression passed. Results measure agreement with candidate labels and
AI-assisted review references. Supervisor sampling, source permissions,
robustness checks, and user research remain open.

The local release handoff documents restricted artifacts already present in
Git. Public distribution requires prior review and a clean source-only export.

Historical initialization milestone completed on 2026-12-06 (Asia/Shanghai).

## Implemented

- Independent new Git repository, no remote, no commit or push.
- Shared Bloom/status/alignment enums, immutable prediction contracts and classifier/analyzer protocols.
- Strict read-only CSV loader including physical record width and exact header order.
- Required identifiers, unique Question IDs, domains, row counts and Group ID split isolation.
- Candidate statistics, missing annotation counts and SHA-256 verification.
- English Streamlit entry with dataset statistics and honest TODO views.
- Services boundary, reserved classifier/answer/experiment packages, configuration and ignore rules.
- Twelve unittest tests including negative validation cases and all five UI views.

## Actual verification

Existing interpreter: D:/AnacondaLoad/envs/bloom/python.exe, Python 3.11.18.
Runtime imports passed for qmlb4, Streamlit 1.66.1, pandas 3.1.0,
scikit-learn 1.9.1 and numpy 2.4.6. No environment created or dependency installed.

Command: `python -m unittest discover -s tests -v`
Final result: 12 tests passed, 1.271 seconds. Initial test setup failures were fixed
(absolute AppTest path and Windows sandbox temporary-directory ACL compatibility).
The test-only mkdir compatibility adjustment applies during AppTest import; it does not
change application behavior. A harmless bare-mode ScriptRunContext warning was emitted.

Streamlit real startup smoke check: local port 18541, /_stcore/health returned HTTP 200
and body `ok`. The smoke server was then stopped. UI execution was separately checked
using Streamlit AppTest for all five navigation choices, without application exceptions.

Source: 1000 records, 14 exact ordered fields, legal Bloom/Course/Split values,
961 groups and no cross-split groups. Blank Answer Bloom and Alignment each count 157.
Source SHA-256 verified unchanged:
`53a31bff8c2ff29458294d87974a39a2ee23fe52309e72a112cb7ef3fe7350f2`.
These are structural results only, not semantic approval or human gold certification.

The Conda environment-list plugin failed under restricted Windows permissions;
the existing environment interpreter worked directly. pytest is absent and unnecessary.
Raw CSV ignore rules exist in .gitignore and local .git/info/exclude. Writing the latter
required a sandbox escalation because .git is protected; the write succeeded.

## Initialization TODO (historical; latest completion below)

- Human semantic annotation review, provenance review and a documented gold-label protocol.
- TF-IDF + Linear SVM implementation through QuestionClassifier.
- Qwen Zero-shot and Few-shot implementations and configuration validation.
- Independent answer cognition/evidence/alignment analysis.
- Unified experiment runner, prediction records, metrics, confusion matrices and error analysis.
- Interactive answer inputs and functional comparison/result pages.
- Reproducible experimental configuration, seeds, model artifacts and dependency locking
  when the actual experiment dependencies are selected.

No models trained, API calls made, AI questions generated, source labels changed,
old repository copied/accessed, or historical workflows migrated.

## Suggested next milestone

First define a human semantic review protocol and experimental split policy, considering
only 32 dev and 32 test records. Verb Rule is now implemented behind the shared interface; expand linguistic coverage only
with independent handwritten development examples. Formal evaluation remains a separate authorized step.

## Verb Rule milestone completed (2026-12-06, Asia/Shanghai)

### Actual changed files

- qmlb4/classifiers/verb_rule.py (new): deterministic, conservative action rules, six Bloom
  mappings, context-assisted evaluate disambiguation, abstention and exact source evidence.
- qmlb4/classifiers/__init__.py: export the implemented classifier and retain four method names.
- qmlb4/services/__init__.py: classify_question entry using the shared classifier protocol.
- qmlb4/data/dataset.py: case-insensitive AI-generated marker requires train, independently
  of group leakage; existing candidate schema/order and blank annotation behavior retained.
- app.py: English question/context form, submit action and same-submission result rendering.
- tests/test_initialization.py: synthetic AI group train-only negative test for both dev/test.
- tests/test_verb_rule.py (new): handwritten rule cases, contract/service and submission AppTests.
- README.md and PROJECT_STATUS.md: current behavior, limitations and schema discrepancy.

contracts.py required no changes. No dependencies installed or changed. Interpreter used:
D:/AnacondaLoad/envs/bloom/python.exe (Python 3.11.18). Dependency versions checked:
Streamlit 1.66.1, pandas 3.1.0, scikit-learn 1.9.1, numpy 2.4.6.

### Actual verification

`python -m unittest discover -s tests -v` via the interpreter above: **23 tests passed**,
final run 1.840 seconds. All five views render. Classification AppTests check successful
submission, exact evidence and rationale shown in the same run, invalid follow-up clearing
old output, no hit, ambiguous evaluate and conflicting directives. Unit tests cover all six
classes, background verbs including conjunctions/lists, context-only non-instructions,
context disambiguation, unknown/blank input, nullable confidence and service injection.
A harmless bare-mode ScriptRunContext warning remains from Streamlit testing.
These tests define expected heuristic behavior; they are not dataset performance evaluation.

Dataset reloaded successfully: 1000 x 14, 961 groups, no cross-split groups, legal domains.
AI-generated marker count: 788; all 788 use train. The synthetic train-only test confirms
that a single AI group with no leakage is still rejected in dev or test.
157 blank Answer Bloom values remain unchanged.

SHA-256 before:
`53a31bff8c2ff29458294d87974a39a2ee23fe52309e72a112cb7ef3fe7350f2`

SHA-256 after:
`53a31bff8c2ff29458294d87974a39a2ee23fe52309e72a112cb7ef3fe7350f2`

### Handover interface verification

Current header/loader: Group ID column 14, Split column 13, lowercase train/dev/test.
The user-supplied handover description puts Group ID in column 2. Project file inventory
and text search found no independent frozen-interface original; verification against that
original remains pending. No assertion is made about frozen-interface Split casing.
The current 14-column candidate CSV behavior is preserved, without migration or split changes.

### Remaining work and limits

Rules cover explicit supported imperatives, not arbitrary English questions, nested/quoted
syntax or semantic cognitive demand. Multi-level recognized instructions abstain rather than
assuming the highest level. Evidence is an exact question substring; context only assists
ambiguity resolution. Confidence remains None. Candidate annotations remain non-gold.

Human semantic review, frozen-interface original verification, SVM, Qwen methods, independent
answer analysis, experiment runner/metrics and functional comparison/results remain TODO.
No training, API calls, split changes, source writes, old-repository access, commits or pushes
were performed in this milestone. No formal performance claims are made.

## Current milestone: fixed SVM and first Dev candidate-label run (2026-12-06)

Completed within explicit authorization for one real train-only SVM and exploratory Dev
assessment. Earlier milestone statements about no training describe their historical scope.
No Qwen, human annotation, split/source edits, other-page expansion, commit or push occurred.

### Files changed in this milestone

- NEW qmlb4/classifiers/tfidf_svm.py: Pipeline, shared input assembly, train-only fit,
  prediction contract, feature-based verbatim evidence and nullable confidence.
- NEW qmlb4/experiments/runner.py: root-invoked Dev runner, hash gate, ordered shared cohort,
  complete prediction CSV and status-aware metrics/report JSON.
- qmlb4/classifiers/__init__.py: export SVM alongside Verb Rule.
- qmlb4/experiments/__init__.py: reflect implemented minimum experiment support.
- requirements.txt: declare direct scikit-learn==1.9.1, reusing the existing installation.
- NEW tests/test_svm_runner.py: seven tests using small handwritten fixtures.
- README.md and PROJECT_STATUS.md: invocation, model/metric policy, results and limitations.

No changes to contracts, data loader, Verb Rule, service, app or the existing 23 tests were
needed. The context-only background negative case and the nonleaking AI-group dev/test
negative case were confirmed already covered and reused.

### Actual verification and environment

Interpreter: D:/AnacondaLoad/envs/bloom/python.exe, Python 3.11.18.
scikit-learn 1.9.1, numpy 2.4.6, pandas 3.1.0, Streamlit 1.66.1. Nothing installed.
`python -m unittest discover -s tests -v`: **30 passed**, 2.142 seconds.
The pre-existing bare-mode Streamlit ScriptRunContext warning remains harmless.
New tests check train-only vocabulary, exclusion of metadata/labels, dev-only words absent,
train/predict text consistency, evidence from Question and Context, no-evidence reporting,
shared cohort order, every status retained in CSV/metric denominators and zero denominators.

Actual command: `python -m qmlb4.experiments.runner` using the above interpreter.
Run ID: 20261206T121235Z_785546b1.
Training: 936 train records, full Pipeline fitted once. Evaluation: same 32 dev IDs in CSV
order for both methods. Test: no prediction, tuning or error analysis.
Reopened output confirms exactly 64 rows (32 per method); every nonempty evidence string
is a verbatim substring of that row's Question or Question Context. SVM evidence is present
for all 32 successful predictions; Verb Rule evidence for its two successful predictions.
Git check-ignore confirms outputs remain ignored.

Source SHA-256 before and after (identical to recorded source):
`53a31bff8c2ff29458294d87974a39a2ee23fe52309e72a112cb7ef3fe7350f2`.
Existing loader validations passed; original CSV and Split remain untouched.

### Experiment record: exploratory agreement with candidate labels

Outputs: outputs/20261206T121235Z_785546b1/predictions.csv and report.json.
Report records Python/scikit-learn, complete effective estimator parameters, source hashes,
ordered dev IDs, class metrics and confusion matrices. No trained model serialization yet.

Fixed parameters: lowercase word unigrams, sublinear_tf=True, min_df=1, max_df=1.0,
smooth_idf=True, L2 normalization. LinearSVC: C=1.0, dual=auto, random_state=42,
tol=0.0001, max_iter=10000, class_weight=None, L2/squared_hinge/ovr.
No parameter search or results-driven tuning.

| Method | Total | OK | Abstained | Failed | Invalid | Coverage | Accuracy | Macro-F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Verb Rule | 32 | 2 | 30 | 0 | 0 | 0.0625 | 0 | 0 |
| TF-IDF + Linear SVM | 32 | 32 | 0 | 0 | 0 | 1 | 0.78125 | 0.6127980207 |

Each model reports precision, recall, F1 and support for all six fixed classes. Accuracy uses
all 32 rows; abstained/failed/invalid outcomes are false negatives. Undefined ratios are zero.
Macro-F1 averages all six classes; matrix has six true-label rows and seven prediction columns,
including no_prediction. No human-gold accuracy or overall model-superiority claim is made.

### Remaining limitations / TODO

Candidate annotations and small, imbalanced Dev support (4/7/17/2/1/1) limit interpretation.
AI-generated training data can introduce style/source biases. Group checks do not establish
semantic duplicate isolation. SVM cues are local linear contributions, not a full explanation;
no calibrated probability or confidence threshold exists. OOV predictions may have no evidence.
Human semantic review, frozen-interface original verification, persisted model lifecycle,
full experiment configuration management, Qwen methods, answer analysis and functional
comparison/results pages remain pending. This milestone is not a final performance study.

## Current milestone: offline Qwen Zero/Few-shot integration (2026-12-06)

### Changed files

- NEW qmlb4/classifiers/qwen_http.py: configurable shared HTTP adapter, injected transport,
  environment-only API key, bounded transient retries, request/reservation budgets and safe metadata.
- NEW qmlb4/classifiers/qwen.py: English versioned prompt, strict JSON/evidence handling,
  thin zero/few-shot classifiers and deterministic train-only example selection.
- qmlb4/classifiers/__init__.py: export both Qwen classifiers; imports do not send requests.
- qmlb4/experiments/runner.py: explicit method selection, dynamic method-count x cohort-size
  verification, shared ordered Dev cohort, per-row Qwen traces and no-overwrite output creation.
- NEW tests/test_qwen.py: 13 fully offline tests with mock transport and blocked network entry point.
- .env.example: configuration variable descriptions only; no secrets or live endpoint defaults.
- README.md and PROJECT_STATUS.md: behavior, offline commands, status/budget rules and limitations.

Existing baseline algorithms/parameters, contracts, loader, service and Streamlit page behavior
remain unchanged. The prior 30 tests are retained. No new dependency or environment was created.
Interpreter: D:/AnacondaLoad/envs/bloom/python.exe, Python 3.11.18. Existing versions:
scikit-learn 1.9.1, numpy 2.4.6, pandas 3.1.0, Streamlit 1.66.1.

### Actual offline verification

Full command: `python -m unittest discover -s tests -v` using the existing interpreter.
Final result: **43 tests passed**, 1.946 seconds. Streamlit's existing bare-mode warning remains.
Qwen cases cover success and exact evidence, active abstention, malformed JSON/schema/labels,
fabricated or case-modified evidence, context evidence, timeout/rate-limit retry, exhausted retries,
non-retried auth/bad requests, absent usage, budgets (including retry consumption), no key/blank
input without sending, deterministic six-class train-only examples and excluded private fields.
Default model construction test verifies no Qwen adapter construction. Four-method Dev fixture
verifies matching ID order, dynamic result count, retained failures/abstentions and CSV output.
An existing output directory is refused. A Test cohort is rejected by run_models.

The original real Dev outputs are not rewritten. No real Qwen request or new real dataset
experiment was run. Synthetic fixtures only are used in the new Qwen tests; the full suite
also repeats existing small SVM fixtures and read-only dataset validation.

### Implemented policies

Default CLI remains two baselines only. --methods accepts verb-rule, svm, qwen-zero, qwen-few.
Real HTTP additionally requires --allow-qwen-http; without it inject a transport for offline use.
API key is read only from process environment QWEN_API_KEY; .env is not auto-loaded. Config
objects/logs contain no key. Error payloads and exception details are not copied into logs.

Prompt qmlb4-question-v1 sends only target Question/Context as untrusted analysis text. Zero-shot
has no examples. Few-shot rejects mixed/non-train pools and picks the lexicographically first
Question ID for each available class in fixed Bloom order. It logs IDs/strategy and labels examples
as candidate annotations; payload examples omit IDs, annotation rationale and reference answers.
Production source loading continues to validate Group ID split isolation before selection.

Status mapping: blank/nontext input -> invalid_input; valid exact-label/exact-evidence JSON -> ok;
consistent explicit model abstention -> abstained; invalid JSON/schema/label/evidence, missing key,
HTTP/transport failure or budget stop -> failed. No repair or fabricated quotation; confidence None.
Rationale is prompted in English but local validation checks nonempty text, not language/semantics.

Only transient transport errors or HTTP 408/429/500/502/503/504 retry, at most retries+1 attempts,
with capped exponential delay. HTTP 400/401/403/404/422 do not retry. Each attempt records
requested/returned model, server request/response ID, HTTP/failure status and supplied usage.
Missing model/ID/token fields remain null/unknown. Per-row qwen_trace includes prompt version,
example IDs, strategy and final status. Report includes non-secret config and cumulative counters.

Shared adapter budget checks request count plus reservation units before every attempt:
UTF-8 serialized payload length + max_output_tokens + 256. Every retry reserves again, no refunds,
even when usage is unknown. This is local conservative accounting, not actual billed tokens,
monetary cost or a guaranteed tokenizer bound. Actual returned usage is separately recorded.
Budget exhaustion emits failed without sending and remaining cohort rows stay in output.

### Still needs real API validation

Live endpoint/schema and selected model availability; JSON response_format support, provider
request IDs/usage behavior, tokenizer/billing accuracy, real retry/rate-limit responses, language
and evidence compliance, prompt robustness and classification quality. No Qwen performance
claims are made. Human gold review, answer analysis, model persistence and other pending work
remain outside this milestone. No Test prediction, CSV/Split edit, commit or push occurred.

## Current milestone: single-question Qwen smoke entry (2026-12-06)

### Changes and reuse

- NEW qmlb4/smoke.py: explicit qwen-zero/qwen-few CLI with a direct Question and optional
  Context. Uses existing classify_question service, classifiers, parser and trace; no alternate
  prompt/parser/request stack. Existing CLI had only a batch Dev entry; service already supported
  classifier injection and was reused unchanged.
- qmlb4/classifiers/qwen_http.py: record explicit request settings and unknown server non-thinking
  confirmation. Reject HTTP redirects so one transport attempt cannot silently make another send.
- NEW tests/test_smoke.py: seven offline tests using the same handwritten target for both modes.
- README.md / PROJECT_STATUS.md: CMD commands, authorization, smoke output and compatibility notes.

Default Dev Runner, historical results, baseline parameters and contracts remain unchanged.
No dependencies installed; interpreter D:/AnacondaLoad/envs/bloom/python.exe (Python 3.11.18).

### Non-thinking configuration inspection

Current process inspection found QWEN_MODEL unset and QWEN_ENDPOINT unset; no chosen model or
endpoint is available for provider-specific compatibility verification. No enable_thinking or
other non-thinking field is currently sent, and no provider-specific parameter was invented.
The actual request has model/messages/temperature=0/max_tokens/response_format=json_object.
Temperature zero and the absence of reasoning text do not prove non-thinking operation.
Record explicit_request_fields={} and server_confirmed=unknown; prompt version remains
qmlb4-question-v1. Requested/returned model, config and actual per-attempt settings are preserved.
Selecting a model/endpoint and confirming its documented non-thinking controls/effect remains
pending, including subsequent real API validation. No non-thinking success claim is made.

### Limits and output

Each smoke invocation forces retries=0 and max_requests=1, overriding environment retry/request
limits. Output cap, timeout and local reservation budget still come from existing QwenConfig.
Authorization requires --allow-qwen-http; absence returns http_not_authorized before any adapter
construction or data loading. API key remains process-environment-only QWEN_API_KEY. .env is not
loaded. Models/endpoints require QWEN_MODEL and QWEN_ENDPOINT when authorizing a real call.

The target is exactly CLI text, never a Dev/Test item. Few-shot loads/validates the unchanged
source and passes only train to existing deterministic example selection. Its example IDs and
strategy are in trace. A caller-injected train pool is available solely for offline fixtures.
Smoke outputs are separate under outputs/smoke/<unique_id>/result.json, kind=smoke_test, printed
also to stdout. Include status/Bloom/evidence/rationale, prompt version, model IDs, request ID,
actual usage when supplied, diagnostic trace and local budget consumption. Missing observed
metadata is unknown (nested existing trace retains JSON null). Unknown is not zero.
Failed records are still persisted; CLI returns exit code 1 on failed/invalid_input, 0 on
ok/abstained. Local reservation units retain the prior payload-byte + output-cap + 256 policy,
not a provider token or monetary estimate. Redirects fail rather than being followed.

### Actual offline verification

Full unittest command: python -m unittest discover -s tests -v, with existing bloom interpreter.
**50 tests passed**, 2.059 seconds; prior tests retained. Mock tests verify no zero-shot examples,
few-shot training example IDs, reuse of service and exact target, hard single attempt despite
config retries=5/max_requests=500, missing authorization/key without send, unknown usage,
non-thinking not fabricated, failure diagnostics and redirect rejection. No real API requests.

Two actual CLI calls used the same handwritten Question 'Define a Stack.' and Context
'A data structures course.', without --allow-qwen-http. Both correctly returned failed with
http_not_authorized, requests=0 and reserved_units=0 (expected exit code 1):
- outputs/smoke/20261206T122920Z_21b98dcd/result.json (qwen-zero)
- outputs/smoke/20261206T122922Z_66c8e1d4/result.json (qwen-few)

No full Dev run, Test prediction, CSV/Split change, commit or push occurred. Historical Dev
results were not rewritten. Source hash remains the recorded SHA-256 (checked after work).

## Four-method Dev preparation ? 2026-12-07 (offline only)

New frozen profile: configs/qwen_dev_v1.json. Based on successful HTTP-200 smoke records
20261207T061335Z_aebca9c2 (zero) and 20261207T061708Z_39366546 (few): requested/returned
model qwen-plus, Beijing endpoint https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions.
Returned alias supplies no dated version; exact snapshot unknown. Profile records dataset SHA,
ordered 32 Dev IDs, prompt qmlb4-question-v1, temperature=0, max_tokens=512 and six example IDs.
Official source links and applicability notes saved in docs/qwen_non_thinking_reference.md.

Adapter now sends enable_thinking=false at the top level for this profile. Shared serializer,
payload builder and reservation helper ensure preflight bytes match HTTP body bytes. Smoke and
Runner accept --config and use the same adapter; smoke still forces one attempt/no retries.
Server thinking confirmation remains unknown, and configured smoke diagnostics no longer say
model/endpoint selection is pending. Generic configurations do not automatically add the field.

New offline command: python -m qmlb4.experiments.preflight
Report: outputs/preflight/qwen_dev_v1.json (exclusive creation, no overwrite).
It builds prompts/payloads without fitting models, predicting labels or constructing HTTP transport.
Expected predictions: 128 (4 x 32); Qwen base requests: 64 (2 x 32).

| Method | Base local units | All allowed retries used |
| --- | ---: | ---: |
| qwen-zero | 80112 | 160224 |
| qwen-few | 158736 | 317472 |

Total base reservation: 238848 units; limit unchanged at 200000; deficit 38848.
Request limit unchanged at 64: exactly base calls, zero aggregate retry headroom.
Configured retries=1 per item; all items retrying once would need 128 requests and 477696 units,
exceeding limits by 64 requests and 277696 units. No budget was increased automatically.
Retries earlier in the run consume capacity needed for later base calls. Local reservations
are serialized UTF-8 payload bytes + max_tokens + 256, not billed tokens or monetary cost.
Current profile cannot complete all base calls under the reservation limit. Budget approval
and explicit profile edit/re-preflight are needed before the intended full Qwen run.

Few-shot IDs (fixed Bloom order): Q408-2020-COA-015; Q408-2019-DSA-002;
Q408-2018-COA-015; Q408-2018-DSA-010; q-04b1097b7dc2; Q408-2021-DSA-041a.
These remain candidate annotations, not human gold. Source SHA-256:
53a31bff8c2ff29458294d87974a39a2ee23fe52309e72a112cb7ef3fe7350f2.

Changed: qwen_http.py, qwen.py (shared prompt construction only), smoke.py, runner.py;
new preflight.py, configs/qwen_dev_v1.json, tests/test_preflight.py, official reference note;
README and PROJECT_STATUS updated. Baseline parameters and data splits untouched.
Tests add direct HTTP field/byte verification, exact budget calculations, offline deficit check,
and common smoke non-thinking trace checks. No real requests, batch Dev run or Test predictions
in this milestone; no commit/push. Prior smoke and Dev artifacts remain untouched.

Final full unittest: 53 tests passed in 2.091 seconds using D:/AnacondaLoad/envs/bloom/python.exe (Python 3.11.18). Source hash check passed. No new dependencies installed.

## 2026-12-07: final Dev budget and answer prototype

Task A completed offline: configs/qwen_dev_v1.json now explicitly sets 64 requests,
0 retries, 240000 local reservation units. Actual fees depend on provider usage/pricing,
not this local guard. New report outputs/preflight/qwen_dev_final_20261207.json.
Exact ordered 32 Dev IDs, six train-only example IDs and source SHA were compared with
profile and matched. Expected 128 rows (4 x 32), Qwen base sends 64. Zero-shot reserves
80112 units; Few-shot 158736; total 238848, unchanged from previous preflight. Headroom
1152 units; no request or retry headroom. No model predictions/training/network in preflight.
Test stays held out; historical experiment artifacts remain untouched.

Task B implemented independently in qmlb4/answers/analyzers.py using AnswerAnalyzer and
AnswerPrediction unchanged. No separate approved Specification original was found in project;
the user's explicit two-route requirements are the implementation authority this turn.
LabelMatchingAnalyzer classifies question/context and then answer alone (no question/context
leak into answer classification). Default reuses VerbRuleClassifier, whose imperative-rule
assumptions are unsuitable for declarative answers. If both labels exist, equality maps to
demonstrates and inequality to does_not_demonstrate: a weak label-agreement proxy only, not
semantic grading. No ordinal partly_demonstrates mapping. Missing labels/evidence abstain.
All three demo answers actually abstained with this baseline; preserved without adjustment.

QwenAnswerAnalyzer uses existing HTTP adapter/usage/trace with prompt qmlb4-answer-v1.
Inputs only Question/Context/Reference Answer. Strict schema requires answer Bloom, alignment,
verbatim answer-only evidence, rationale describing present/missing reasoning and concrete
English feedback. Consistent abstention -> abstained; invalid schema/labels/evidence or HTTP
failure -> failed; blank inputs -> invalid_input; valid result -> ok. Feedback is stored in
AnswerPrediction.rationale to preserve the existing contract. Exact quotes do not prove semantic
correctness; English is requested, not independently language-validated. Model quality untested.

Service analyze_answer coordinates both routes. Qwen needs explicit checkbox plus submit;
refresh/method switching never requests. UI keeps results in session state for the same inputs,
shows method/status/Answer Bloom/Evidence/Alignment/feedback and request diagnostics. A single
submission builds a separate one-attempt, zero-retry adapter using the shared non-thinking
profile; it does not spend a batch Runner adapter's counters. Missing key becomes a visible
failure. No API calls were made in this implementation turn.

Handwritten demo material lives in qmlb4/answers/demo.py, separate from source/Test and awaiting
user review. The three answer progressions are illustrative intentions, not gold classifications.
Mock labels validate JSON plumbing and UI only; they are NOT experimental findings. Real Qwen
ability to distinguish the three answers, context ambiguity and feedback quality remains pending.

Changed files: configs/qwen_dev_v1.json; qmlb4/answers/analyzers.py (new); answers/demo.py (new);
qmlb4/services/__init__.py; app.py; tests/test_answers.py (new); tests/test_preflight.py (expected
retry formula now follows configured zero retries); README.md; PROJECT_STATUS.md.
No changes to Verb Rule/SVM algorithms or parameters, contracts or source CSV/Split.

Validation: existing bloom interpreter D:/AnacondaLoad/envs/bloom/python.exe, Python 3.11.18.
No packages installed. Full python -m unittest discover -s tests -v: 61 tests passed in 2.509s.
Includes AppTest submission/results, empty input, explicit enable flag, no calls on refresh or
method switch; mock schema/alignment/exact-answer evidence and baseline answer-only routing.
Existing Streamlit bare-mode warning remains harmless. Source hash after work unchanged:
53a31bff8c2ff29458294d87974a39a2ee23fe52309e72a112cb7ef3fe7350f2.
No Test prediction, commit or push. Four-method real Dev comparison still awaits the user's
batch command; contextual answer quality still awaits real calls and review.

From repository root in Windows CMD (batch command NOT executed this turn):

```cmd
"D:\AnacondaLoad\envs\bloom\python.exe" -m qmlb4.experiments.runner --config configs/qwen_dev_v1.json --methods verb-rule svm qwen-zero qwen-few --allow-qwen-http
"D:\AnacondaLoad\envs\bloom\python.exe" -m streamlit run app.py
```

QWEN_API_KEY must be present in the process environment for real requests; .env is not auto-loaded.
Model/endpoint/non-thinking settings come from the profile. The UI performs no request until
the real-call checkbox is selected and Analyze answer is submitted.

## 2026-12-07: supervisor demonstration UI and saved experiments

Implemented read-only Experiment Results and Model Comparison using new services/results.py
and result_views.py. Immediate output subdirectories with report.json AND predictions.csv
are discovered by run_id; smoke/preflight excluded; runs are never concatenated. Download
buttons return exact saved report/prediction bytes. Incomplete/unreadable runs show English
warnings. Duplicate method/ID rows, inconsistent cohorts/candidate labels/hashes or mixed run
IDs are rejected. Older two-method files without qwen_trace remain supported; missing cohort,
hash or annotation status is explicitly reported. Metrics are derived from complete prediction
rows and checked against saved report values; report disagreements produce warnings.

Results shows cohort, hash, candidate annotation status, matches/total, Accuracy, Macro-F1,
Coverage, failed/abstained/invalid counts, fixed-class support/precision/recall/F1 and 6x7
confusion matrix. Both result views prominently state Exploratory agreement with candidate labels.
Model Comparison joins by Question ID within one run, offers disagreement-only filter and
shows candidate label plus each method's prediction/status/evidence/rationale. Question/context
are joined only if source SHA matches; ID/label/cohort mismatches also prevent linkage. Unknown
hash does not silently attach current text. No browsing code calls classifiers or trains models.

Question Classification now offers all four methods through classify_question service.
Verb Rule unchanged. SVM lazy-fits on validated train only and caches by source hash for the
Python process (one-entry lru cache); refresh/submissions reuse it. Restart clears cache and
future first SVM submit fits again; model persistence remains TODO. No real source SVM training
was run in this implementation turn: cache behavior tested with a mocked fit. Qwen uses the
shared explicit non-thinking profile/adapter with one request, zero retries per submission.
Few-shot uses existing deterministic train-only selection. Only Qwen methods expose real-call
checkbox. Submit is required; input/method signatures prevent stale output being relabeled.
Session results persist across reruns without another request. Answer baseline now hides the
Qwen checkbox, preserving both analysis routes and existing answer outputs/prompts unchanged.

Changed files: app.py; qmlb4/services/__init__.py; NEW qmlb4/services/results.py;
NEW qmlb4/result_views.py; NEW tests/test_results_ui.py; README.md; PROJECT_STATUS.md.
No classifier algorithm/parameter, prompt, source CSV, Split or historical artifact edits.

Actual validation: 68 unittest tests passed in 3.257 seconds using existing bloom Python 3.11.18
(D:/AnacondaLoad/envs/bloom/python.exe). No packages installed. AppTests verify historical
browsing cannot call HTTP/classification/fit, two-method legacy selection, exact downloaded
bytes, chosen four-method case, Qwen explicit submit, refresh no repeat and method switch clears
stale display. Service tests use mocked SVM fit and mock Qwen transport only. Existing Streamlit
bare-mode warning remains harmless.

Read-only actual experiment acceptance: run 20261207T072409Z_c96cca01 has 32 IDs and 128 rows.
Candidate-label matches in method order Verb Rule / SVM / Zero-shot / Few-shot: 0 / 25 / 21 / 18.
These numbers appear only as verification results/tests, not UI constants. Earlier two-method
run 20261206T121235Z_785546b1 loads as 64 rows. For Q408-2022-COA-016, Verb Rule abstains,
SVM=Apply, Zero-shot=Apply, Few-shot=Analyse. All three successful predictions have saved
nonempty evidence/rationale; abstention retains its saved rationale and no evidence.
These are exploratory candidate-label agreement results, not human-gold validation or proof
of general model superiority.

Start from repository root in Windows CMD:
```cmd
"D:\AnacondaLoad\envs\bloom\python.exe" -m streamlit run app.py
```
Navigation: default Dataset Statistics -> sidebar Model Comparison -> Run ID
20261207T072409Z_c96cca01 -> Only questions where methods disagree -> Question ID
Q408-2022-COA-016. Results summary: sidebar Experiment Results -> same Run ID -> Method details.
Browsing needs no API key. Real Qwen submissions need process QWEN_API_KEY plus explicit checkbox.

Limits: candidate labels remain unreviewed; small/imbalanced Dev is not a final evaluation.
SVM first-submit latency/cache resets on process restart; no persisted model yet. Malformed
runs are refused rather than repaired. Unknown-hash runs show predictions without text.
Historical answer outputs remain unmodified; no new answer model-quality conclusion.
No real API call, Dev rerun, Test prediction, commit or push occurred this turn.

## 2026-12-07: answer criteria review and independent-field compatibility

Code audit: AnswerPrediction already permits demonstrated_bloom=None with a valid Alignment,
and a known Bloom with an abstained alignment. Its evidence_status describes evidence availability,
not a Bloom classification status. Before this change QwenAnswerAnalyzer converted answer_bloom
via Bloom(...) and alignment via Alignment(...) together; null in either caused invalid_answer_schema,
then fail()/unavailable() erased both results. qmlb4-answer-v1 itself requests both non-null for ok
or both null and empty evidence for abstained. Thus successful independent fields were contractually
representable but not supported by the original prompt/parser combination.

Minimum compatibility change (prompt unchanged): independently accept null or valid Bloom and
null or valid Alignment, preserving at least one known field only with a nonempty exact answer
quotation. alignment=null becomes Status.ABSTAINED while a valid Bloom/evidence survives;
answer_bloom=null leaves Bloom unavailable while valid Alignment/evidence survives. Model status
ok or abstained is accepted for a valid partial result; declared status and raw field values are
recorded in trace (parser_version=answer-independent-fields-v2, status=independent_result).
A full explicit abstention with both null and empty evidence remains model_abstained.
Invalid non-null labels, unsupported statuses, malformed schema or invented quotations still fail;
this is not semantic validation or approval of an alignment rubric. No sorting-case special rules.
Prompt version qmlb4-answer-v1 remains unchanged until owner decisions on criteria are made.

Sources of unavailable results:
- Model-origin full abstention: parsed JSON explicitly declares abstained/null/null/empty evidence.
- Parser-origin failure: malformed JSON/schema/labels or unlocatable answer quote -> failed/failed.
- Adapter-origin error: request/budget/auth/transport failure -> analyzer fail -> failed/failed.
- Service-origin: invalid input -> invalid_input/invalid_input; Qwen not enabled ->
  abstained/abstained without model call; setup/unhandled exception -> failed/failed.
- Label baseline: either endpoint not ok blocks label-agreement Alignment; failed endpoint wins
  over abstained for alignment status. New trace records each endpoint status, label and rationale.
  If answer alone is valid with exact evidence, retain that answer result independently when
  question classification is unavailable. No partial alignment is inferred from level distance.
UI previously already rendered Bloom and Alignment separately; now a caption clarifies that its
Status is evidence status. Service forwards a valid independent result without overwriting it.

Actual baseline endpoint check with existing handwritten sorting materials: question endpoint
abstained, all three answer-only endpoints abstained, each reason was no supported clause-leading
action. This is direct code execution, not an inference from answer length or generic rationale.
Their top-level Bloom/evidence/alignment outputs remain unavailable. No actual Qwen answer-analysis
response artifact for those three cases was found in current outputs (only question smoke, Dev and
preflight JSON). UI session-only results are not durable raw responses. Therefore historical Qwen
model-vs-parser attribution for those cases cannot be established; do not claim they were all
model-origin abstentions. Pre-existing traces lack raw response JSON; a generic failed result
cannot reconstruct exactly which raw field triggered schema rejection. No historical outputs edited.

Review artifacts, both proposals awaiting owner review:
- docs/answer_analysis_criteria_draft.md: English draft separating demand, answer evidence,
  Answer Bloom, Alignment and missing information; clear-task missing reasoning vs missing task
  context; unresolved choose-and-justify/choice-only rule explicitly not owner-approved.
- docs/answer_demo_owner_review.md: new B-tree index selection task with three distinct answers,
  plus genuinely absent network-scenario context; all human decision/evidence/reason fields blank.
  Independent handwritten material, no Test/source data, no model-filled expected judgments.

Changed: qmlb4/answers/analyzers.py; app.py (evidence-status explanation only);
new tests/test_answer_independence.py; both review docs; PROJECT_STATUS.md.
Existing contracts, answer prompt, rule/SVM parameters, source and experimental results unchanged.

Validation: full python -m unittest discover -s tests -v on existing bloom Python 3.11.18:
75 tests passed in 3.661 seconds (original 68 preserved plus seven targeted tests). Cases include
both independent-field directions, illegal-vs-null distinction, evidence validation, full model
abstention, separate baseline endpoint states, service pass-through and UI partial result rendering.
The usual Streamlit bare-mode warning remains. No dependency installed. Hash comparison confirms
all pre-existing output artifacts and source CSV unchanged. No API, Dev rerun, Test prediction,
commit or push. New criteria and case expectations need owner review before prompt-policy changes.

## 2026-12-07: owner-reviewed answer policy v2 (offline)

Read owner review by Taiyu Chen dated 2026-12-07. N1 unknown/does_not_demonstrate,
N2 Understand/partly_demonstrates, N3 Evaluate/demonstrates, G1 Understand/abstain are
owner-reviewed DEVELOPMENT expectations informed by a worked example, not blind gold.
Updated docs/answer_analysis_criteria_draft.md to reflect those decisions and distinguish
missing core justification in a complete task from missing essential scenario context.
Updated only general production criteria in qmlb4/answers/analyzers.py, versioned
qmlb4-answer-v2. No case IDs, index/routing answers or expected case labels in the prompt.
Prompt now explicitly permits independent null fields and requests demand/evidence/missing
reasoning explanations. Existing parser, service, contract and UI need no structural change:
unknown Bloom -> None, unknown Alignment -> Status.ABSTAINED; JSON uses null, not strings.
Evidence remains an exact answer substring; no inference of unwritten reasoning. Label-matching
baseline unchanged as a weak comparator. No contractual conflict found for reviewed judgments.

Changed files: criteria draft; analyzers.py (prompt/version only); tests/test_answers.py
(version assertion); new tests/test_answer_policy.py; PROJECT_STATUS.md. Owner review and
all history artifacts remain unchanged. Existing independent-field/evidence tests reused;
new tests verify general criteria and exclusion of development-case content from production prompt,
and record the owner checklist. Mock tests are parser/UI checks, NOT real Qwen predictions.

Actual command using D:/AnacondaLoad/envs/bloom/python.exe (Python 3.11.18):
python -m unittest discover -s tests -v
Result: 77 tests passed in 3.715 seconds, including prior 75. No dependency installation.
No real HTTP, Dev rerun, Test prediction, source/Split change, history overwrite or commit/push.

Still requires real Qwen validation: compliance with v2 independent fields, correct original
quotes, task-specific reasoning analysis, and comparison to reviewed expectations without
presenting development fit as independent evaluation. The single-question CLI currently targets
question classification only. Validate answers later through Streamlit Answer Cognition Analysis,
select Qwen contextual analysis, enter question/context/reference answer, explicitly enable
real calls and submit. No live call was made this turn.

Supervisor follow-up tasks: explain four-method classifier disagreements and documented errors;
explore targeted improvements grounded in those errors; compare BOTH answer-analysis routes
against independent human judgments on common cases, separate from these development examples.

## 2026-12-07: traceable owner-case answer validation preparation

Confirmed production qmlb4-answer-v2. Existing Streamlit uses the correct service but does not
persist full per-case diagnostics. Added minimal qmlb4/answers/validate_review.py, reusing
analyze_answer, both existing analyzers and the HTTP adapter/parser. Reads N1/N2/N3/G1 task,
answers and expected judgments directly from docs/answer_demo_owner_review.md. Shared N task
includes its complete supplied scenario; separate Context is None (normalized to empty text by
existing Qwen analyzer). G1 preserves the explicit statement that preceding context is absent;
no missing topology/requirements are invented. Human expectations never enter model messages.

Default is offline: baseline actually executes; Qwen marked not_requested, not a mock prediction
or an empirical abstention. Explicit --allow-qwen-http enables a shared four-request adapter,
retries=0, no automatic repeat, one analyze call per case. Key is read only from process env.
Each new run has an exclusive output directory. Per-case JSON holds inputs/owner expectations,
baseline result and both endpoint diagnostics; if authorized later, Qwen output, parsed field
trace, original returned message content when available, model/request ID/usage in attempt trace,
exact-answer quote check and separate Bloom/Alignment comparisons. Semantic relevance and
specificity of missing-reasoning explanation are explicitly pending human review. Provider
error bodies are not logged by adapter. Interrupted runs retain preparation/completed case files;
never rerun into the same folder. Preserve first results, do not tune prompt against these four.

Actually executed offline preparation:
python -m qmlb4.answers.validate_review --output outputs/answer_review/offline_preparation_v2
Saved manifest plus N1.json, N2.json, N3.json, G1.json. Requests=0, reserved_units=0.
Owner Markdown SHA-256 is recorded in manifest. No Qwen prediction or explanation-specificity
conclusion exists yet for this preparation. Existing baseline outputs are preserved verbatim
in these new per-case files, with question_status and answer_status separately recorded.

New tests/test_review_validation.py verifies real Markdown extraction, no-send offline mode,
exact target-only payload (Context None normalized to empty text), four mock attempts maximum,
zero retries and refusal to reuse an output directory. Mock response labels are synthetic plumbing
checks, not real predictions or independent gold results. Full existing bloom unittest suite:
79 tests passed in 3.409s using Python 3.11.18. No dependencies installed.
Changed: new validation script, new test file, PROJECT_STATUS.md. Prompt unchanged.

Next: only after explicit authorization, execute four real requests once; review each mismatch
separately for Bloom, Alignment, evidence and specificity of rationale/feedback. These four
owner-reviewed development cases are not blind gold and do not establish general accuracy.
Then arrange independent human assessment of both answer routes, and use existing four-method
Dev artifacts for question-classification disagreement/error analysis. No Test use, Dev rerun,
source/Split edit, history overwrite, API request, commit or push in this turn.

## Offline review deliverables prepared for 2026-12-08 meeting

Directory docs/reviews/2026-12-08/. Current work performed 2026-12-07; folder names the target
meeting date, not a claim of a later execution time. Original Dev run:
outputs/20261207T072409Z_c96cca01. First real v2 answer run located:
outputs/answer_review/20261207T114034Z_58a92560 (manifest real_http, four requests).

Dev report verifies identical ordered 32 IDs, 128 rows, hits 0/25/21/18. SVM's net +4 vs
Zero = 8 SVM-only minus 4 Zero-only (17 shared). Few vs Zero = zero gains and three losses:
COA-016, COA-044a, DSA-006 in their full IDs in report. Includes all pairwise and exclusive hit
sets, status separation, class-support denominators, six cases with original text/evidence/rationale,
example-boundary hypotheses and one proposed train-example ablation design. No SVM fit or new
prediction; historical saved feature-contribution rationale used, with attribution limitations.
Results consistently termed exploratory agreement with candidate labels.

Answer development report recomputes Alignment 3/4 and Bloom 0/4; baseline all four dual abstained.
G1 raw response confirms model-origin dual abstention. N1 infers Apply from a selected result;
N3 Analyse/Evaluate boundary and quotation omission of the SELECT-* limitation are documented.
All original artifacts are read-only; no prompt or parameters adjusted in response.

Reviewer packet consists ONLY of reviewer_instructions.md and reviewer_worksheet.md. Eight
stimuli use train-only source records outside fixed few-shot examples and prior answer-policy
cases, with exact/full or excerpted answers and one withheld-context variant. Source IDs provided;
curator_provenance.json separately records transformations/source. No model/owner labels on sheet.
Selection independence means fresh to answer-policy development, not proof of reviewer unexposure
or model-unseen status. Cases are paired/nonrandom; independent human review remains pending.
comparison_plan.md specifies coverage, availability-aware per-field agreement, quote relevance
and explanation specificity, initial independent ratings and later adjudication kept separately.

Read-only verify_deliverables.py recomputes all headline counts and validates blank worksheet
fields/source IDs. No new unittest needed for report-only artifacts; validation command and
actual result recorded below. No API, Dev rerun, Test content analysis, source/Split edit,
history overwrite, commit or push. Follow up: obtain independent reviewers, then authorized
identical-input two-route predictions; perform proposed ablation only after freezing its design.

Actual verification executed with D:/AnacondaLoad/envs/bloom/python.exe:
python docs/reviews/2026-12-08/verify_deliverables.py
PASS: Dev cohorts/counts/hit differences/hash; answer 3/4 and 0/4; 8 blank reviewer entries
with train provenance. This was artifact verification, not a new model experiment.

## 2026-12-07: independent reviewer packet finalization for 2026-12-08

Packet docs/reviews/2026-12-08/ now has nine blank reviewer entries. R07 Context includes the
actual implementation from train Q408-2021-DSA-041b Reference Answer, verified to share Group ID
with primary source Q408-2021-DSA-041c. Original question and answer remain identical in R07/R08;
R08 still lacks the shared specification and implementation. No invented algorithm summary.
R09 uses train q-b011-197's complete prefix-query scenario, with an exact choice-only answer
excerpt (Choose the trie); explicit comparison/justification demand retained. No judgment preset.
Source mappings removed from reviewer-facing headings; only R identifiers remain. Original
pairings/source mappings preserved administratively, including appended context provenance.

Changed: reviewer_worksheet.md, reviewer_instructions.md, curator_provenance.json,
comparison_plan.md, verify_deliverables.py, PROJECT_STATUS.md. Instructions and denominators
now refer to nine items. Send ONLY instructions and worksheet to reviewers. Dev analysis,
dev_recomputed.json and real answer review remain historical records, unchanged by hash check;
all pre-existing outputs and the source CSV also confirmed byte-identical.

Actual validation using existing bloom Python:
python docs/reviews/2026-12-08/verify_deliverables.py
PASS: historical Dev and answer counts, nine blank reviewer entries/train provenance;
PASS: R07/R08 same question/answer with only Context changed, actual implementation provenance,
choice-only R09, R-only IDs and no prefilled judgments. No software behavior changed, so targeted
artifact verification was used; no model training or API requests. No Test content analysis,
source/Split modification, sending, commit or push. Independent reviewer completion still pending.

## 2026-12-07: reusable offline human/prediction comparison

Reviewer worksheet reordered R08 before R07 with explicit display-order/no-read-ahead instruction.
R09 punctuation/capitalization normalized without altering meaning or answer. Source mapping
notes and verification updated. All nine judgment fields remain blank. Only reviewer_instructions.md
and reviewer_worksheet.md are ready for owner-mediated sending; nothing sent by agent.

New qmlb4/answers/compare_reviews.py consumes arbitrary case-array JSON, independent human
record JSON and per-case prediction directory, with selectable method keys default baseline/qwen.
Reuses AnswerPrediction/enums and validate_review per-case wrapper. Duplicates, illegal labels,
unexpected IDs and different prediction inputs rejected. Missing records explicitly warned and
kept in denominators. Per-reviewer/method/field rows and summary give known coverage, jointly-known
agreement numerator/denominator and separate unknown/abstained/failed/invalid/missing counts.
Raw human records, cases and prediction snapshots preserved unchanged in exclusive new output.
Exact quote checks only; semantic relevance/feedback specificity pending human review.

New neutral review_cases.json and unfilled human_review_template.json, format instructions,
explicitly simulated inputs under docs/reviews/2026-12-08/simulated_inputs/ and tests/test_compare_reviews.py.
Changed instructions/worksheet/provenance/comparison plan/verifier and PROJECT_STATUS. Historical
Dev/answer analysis reports not changed. No final dataset packing/source/Split edits or API calls.

Actually executed simulated comparison -> outputs/review_comparison/simulated_workflow_v1/.
Three SIM cases, two methods; SIM-C missing predictions warned. Labels are fixtures only, not
human or model findings. Artifact verifier passed (nine blank entries, R08 before R07, original
historical counts/hashes). Full existing bloom command python -m unittest discover -s tests -q:
83 tests passed in 3.627 seconds (Python 3.11.18); no packages installed. Added tests cover known
agreement, unknown, abstention, failure, missing predictions/humans, multiple reviewers, duplicates,
illegal labels, raw preservation and no-overwrite output. No Test predictions or test-set evaluation.

Real comparison waits for independent human forms and matching structured predictions; no
real reviewer judgments fabricated or inferred. No sending, commit or push.

## 2026-12-07: anonymous peer pilot imported, offline baseline compared

Read original docs/reviews/2026-12-08/QMLB4_Independent_Answer_Review_Completed.docx via OOXML
without modifying Word. New import_review_docx.py maps R headings and judgment tables to
PEER-001, preserving raw evidence cell, reason, demand, demonstrated/missing reasoning and
uncertainty. R09 formal Bloom Remember; alternative unknown kept in note, not substituted.
Output outputs/review_comparison/peer_pilot_v1/ includes human_reviews.json, frozen nine-case
inputs/config, manifest with Word SHA, per-case baseline_predictions, comparison/ original
snapshots and comparison.json, per_case_review.md and summary.md. Single-reviewer developmental
pilot only. Word hash verified unchanged. Existing simulated outputs untouched.

compare_reviews.py now supports optional evidence_segments on human records, validating each
verbatim segment separately, not concatenating quotations; legacy strings still supported.
All nine reviewer cases' quotes locate in frozen answers. Baseline actually executed on identical
inputs via service, each question/answer endpoint abstained. Human Bloom coverage 9/9, Alignment
8/9 (R08 abstains); baseline both 0/9. Joint-known denominator 0, agreements 0/0 -> null, not 0%
or 100%. Qwen all not_requested, counted as missing, no model-quality conclusions. Per-case
Markdown preserves source reviewer reasons/notes and distinguishes noncoverage from wrong labels.

New validate_batch.py is default offline and reuses service/analyzer/adapter. Frozen case/prompt
hashes checked; config requires zero retries and max_requests=case count (nine); one call per case.
Later --allow-qwen-http is required, key environment-only. Requests contain only case Question,
Context and Reference Answer; reviewer judgments are never passed. Fresh output directory only.
No API request in this turn. Full unittest: 86 passed in 3.681 seconds with existing bloom Python
3.11.18. New tests cover Word extraction/R09 notes, disjoint quotation checks and nine mock
attempts/no-send offline. No packages installed. No Test, Dev rerun, CSV/Split change, commit/push.

Changed: compare_reviews.py; new import_review_docx.py, validate_batch.py, tests/test_peer_pilot.py;
format documentation and PROJECT_STATUS. Real qmlb4-answer-v2 peer-case validation remains
pending explicit authorization; independent reviewer replication remains future work.

## 2026-12-07: first nine-case real comparison archived offline

New archive outputs/review_comparison/peer_pilot_v1/first_run_analysis/ only. Read original
cases_frozen.json, human_reviews.json, baseline_predictions/ and qwen_first_run/. All nine inputs
match exactly; frozen input hash verified; manifest confirms real_http, qmlb4-answer-v2, nine
requests, zero retries. Per-case raw response Bloom/Alignment/evidence agree with parsed fields;
each attempt HTTP200 and all nine model quotations locate verbatim. Human segments separately
locate. Original files snapshotted by SHA-256 and verified unchanged. No API or new predictions.

Reused compare_reviews.run after making a derived aligned_predictions/ directory that combines
only matching case IDs, without changing either source method directory. comparison/ contains
comparison.json and original input/human/prediction snapshots. summary.json includes all field
summaries, request audit and pre-existing file hashes. per_case_results.md includes actual inputs,
original human notes, method outputs and analyst comments clearly separated from reviewer text.

Actual results: Qwen Bloom 3/9 jointly-known and all-case agreement. Alignment 5/8 jointly-known,
5/9 all cases. Human coverage Bloom9/9, Alignment8/9; Qwen both9/9; baseline both0/9 with nine
abstentions and no failures. Baseline joint denominator0, agreement null/undefined. Human R08
Alignment abstain preserved, excluded from joint denominator only. Baseline availability equality
is not scored as substantive agreement. No new empirical success attributed to exact quoting.

pilot_summary_en.md provides a one-page-style English developmental summary. R02 credits an
omitted result as derivable; R04 partial possession/definition vs missing components is graded
more harshly than reviewer; R06 credits implicit contrast despite feedback requesting it explicitly.
R07/R08 context dependence fails to induce appropriate model Alignment abstention. R09 labels
Evaluate while denying evidenced evaluation, and feedback invents a single-self-contained-structure
restriction. These are analyst observations, not corrections of raw output or independent gold.

criteria_next_draft.md proposes explicit-requirement checks, independent context/Bloom/Alignment
availability, and evidence-consistency checks for labels/explanation/feedback. Includes fresh-case
and independent-human verification plans. Draft not deployed; production prompt v2, parser,
model parameters and frozen configuration untouched. No changes to existing human judgments.

Artifact validation used existing bloom Python 3.11.18 with runpy from project root:
python -c "import runpy; runpy.run_path('outputs/review_comparison/peer_pilot_v1/first_run_analysis/verify_first_run_analysis.py',run_name='__main__')"
PASS: originals unchanged, nine matching inputs, nine HTTP200 single attempts, 3/9 and 5/8
(and5/9), baseline undefined, R08 unchanged. Report-only turn: no model unittest changes needed.
Originals protected by hash comparison; no main CSV/Split edit, Test access, Dev rerun,
commit/push. Real follow-up trials require separate authorization and new-case freezing.

## 2026-12-20 - Dataset Freeze Completed

- Final dataset: 1100 questions.
- Dataset construction, AI-assisted review, revision and integration completed with owner approval.
- Dev and Test cover all six Bloom categories.
- Authentic and AI-generated evaluation subsets must be reported separately.
- Next: Phase 7 - dataset loader integration and regression testing.
