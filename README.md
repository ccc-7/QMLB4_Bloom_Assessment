# QMLB4

Automatic classification of written assessments based on the Bloom taxonomy.

Supervisor: Dr Marie-Luce Bourguet.

## Early Term demonstration

Launch the English workbench with Python 3.11.18 and the dependencies in
`requirements.txt`.

```text
python -m pip install -r requirements.txt
python -m streamlit run app_phase11.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

Offline replay, the frozen classifier profile, and official result browsing
require separately authorized project artifacts in their original relative
locations. Keep offline mode enabled for demonstrations. The release includes
a provider settings example for offline Dev planning.

## Run with the existing environment

Python 3.11 is required. Reuse `bloom`; no new virtual environment is needed.

```powershell
conda activate bloom
python -m unittest discover -s tests -v
python -m streamlit run app.py
```

If Conda activation is unavailable, use the existing interpreter directly:

```powershell
& 'D:\AnacondaLoad\envs\bloom\python.exe' -m unittest discover -s tests -v
& 'D:\AnacondaLoad\envs\bloom\python.exe' -m streamlit run app.py
```

Checked environment: Python 3.11.18, Streamlit 1.66.1, pandas 3.1.0,
scikit-learn 1.9.1, numpy 2.4.6. No packages installed. Tests use standard-library
unittest; pytest is not required. requirements.txt contains direct runtime dependencies
for this milestone; it is not an exact environment lock file.

## Dataset and limitations

The read-only local source is `data/source/QMLB4_Integrated_Dataset_Candidate_1000.csv`.
SHA-256:
`53a31bff8c2ff29458294d87974a39a2ee23fe52309e72a112cb7ef3fe7350f2`.

These 1000 records have **candidate annotations**, not verified human gold labels.
Codex labels must never be presented as human gold. Schema/domain checks do not
establish semantic correctness, evidence quality, rationale quality or provenance rights.
No source edits or label corrections are performed. Blank Answer Bloom values stay blank.

Columns, in exact order:

1. Question ID
2. Course
3. Source
4. Question
5. Question Context
6. Bloom Label
7. Evidence
8. Rationale
9. Reference Answer
10. Answer Bloom
11. Answer Evidence
12. Alignment
13. Split
14. Group ID

Bloom classes: Remember, Understand, Apply, Analyse, Evaluate, Create.
Courses: DSA, COA, OS, CN. Splits: train, dev, test.
Alignment values: demonstrates, partly_demonstrates, does_not_demonstrate.
Blank answer annotations and alignment are accepted as missing and counted, not inferred.

Initial structural inspection: 1000 rows, 14 columns, 961 groups; no group crosses
splits. Course counts are 250 each. Train/dev/test counts are 936/32/32.
There are 157 blank Answer Bloom and 157 blank Alignment values.
Small dev/test sets limit later performance interpretation. Group isolation checks only
use supplied Group IDs; they do not prove all semantic duplicates have been grouped.
All future training and results must disclose candidate labels and enforce group isolation.
One train-only SVM and exploratory Dev candidate-label run have now been completed; see the latest milestone below. No human-gold evaluation has been run.

Raw CSVs are ignored both by .gitignore and this repository's local .git/info/exclude.
The CSV must be supplied locally for dataset tests and statistics. Decide data publication,
rights and repository visibility before deliberately tracking any source material.

## Structure and responsibilities

```text
app.py                         English Streamlit entry point
qmlb4/
  contracts.py                 Shared enums, immutable results and protocols
  classifiers/                 Verb Rule and fixed TF-IDF/SVM baselines
  answers/                     Independent answer analysis TODO
  data/dataset.py              Read-only loading, validation, statistics, hash
  experiments/                 Minimal Dev runner and status-aware metrics
  services/                    Dataset service; model coordination TODO
tests/test_initialization.py   Data, contract and UI tests
data/source/                   Local read-only CSV (ignored)
.streamlit/config.toml         Minimal local application configuration
.env.example                   Future API configuration names only
requirements.txt               Minimal current runtime dependencies
AGENTS.md                      Development constraints
PROJECT_STATUS.md              Milestone status and validation evidence
```

QuestionClassifier.predict(question, context=None) returns QuestionPrediction.
AnswerAnalyzer.analyze(question, reference_answer, context=None) returns AnswerPrediction.
Question confidence is nullable and bounded by [0,1]; it is not automatically a calibrated
probability. Common statuses are ok, abstained, invalid_input, failed. Answer evidence_status
uses these statuses; alignment_status uses an Alignment when available or a common status
when unavailable. No Bloom or alignment is inferred by the contracts themselves.

The UI provides dataset statistics and a working Verb Rule Question Classification form.
Answer analysis, model comparison and experiment results remain TODO. Verb Rule and TF-IDF + Linear SVM are implemented. Qwen Zero-shot and Qwen Few-shot have an offline-tested adapter; live API validation remains pending. Streamlit contains no model algorithms. Future experiments will record
predictions, accuracy, macro-F1, precision, recall, confusion matrices and error cases.
Secrets belong in an ignored .env or .streamlit/secrets.toml; the current app reads no API
configuration and makes no Qwen calls.

## Verb Rule milestone (2026-12-06)

`VerbRuleClassifier.predict` implements the existing QuestionClassifier contract.
`classify_question` in services connects it to the English question/context submission form.
Successful submissions show Bloom, verbatim question evidence and an English rationale in
that same interaction. Invalid input and abstention show explicit feedback. Confidence is
always None because no calibration has been performed.

Rules use clause-leading imperative verbs, optional polite/student-directed prefixes,
and conservative handling of coordinated instructions. Background verbs and context alone
do not initiate classification. The overloaded verb `evaluate` needs numerical-expression
or judgment-criteria cues in the question/context; contradictory or absent cues abstain.
Different Bloom levels across recognized directives also abstain. These are deliberately
limited lexical heuristics; they do not support arbitrary English syntax or prove cognitive
demand. Rules were developed against handwritten examples, without consulting Test labels.
No dataset performance conclusion is reported.

Source markers matching `AI-generated` (case-insensitive whole marker, including source
 descriptions) are now required to use train, independently of Group ID leakage checks.
The current 788 matching records all use train. Source text is never rewritten.

### Schema handover discrepancy

The current candidate CSV and loader place Group ID in column **14**, with lowercase
Split values `train`, `dev`, `test`. The handover description supplied for this milestone
places Group ID in column **2**. No independent frozen-interface original was found in the
current project files; original-document verification remains pending. The Group ID position
is a confirmed difference against the supplied handover description. The frozen interface's
Split casing cannot be independently verified. The current CSV order and lowercase split
validation are retained; no column reordering, renaming, split changes or source writes occur.

Before and after this milestone, source SHA-256 was identical:
`53a31bff8c2ff29458294d87974a39a2ee23fe52309e72a112cb7ef3fe7350f2`.

## First SVM / Dev experiment (2026-12-06)

From the repository root, reuse the existing bloom interpreter:

```powershell
& 'D:\AnacondaLoad\envs\bloom\python.exe' -m unittest discover -s tests -v
& 'D:\AnacondaLoad\envs\bloom\python.exe' -m qmlb4.experiments.runner
```

The command checks the recorded source hash, loads/validates the unchanged dataset,
fits one Pipeline on the 936 existing train rows, then predicts the same ordered 32 dev
Question IDs with both models. Test rows receive structural validation only, never prediction,
tuning or error analysis. Each invocation creates a unique ignored outputs/<run_id>/ directory.
The existing Streamlit behavior is preserved; no new model selection page is added.

Feature assembly is exactly Question + newline + optional Question Context for both training
and prediction. No other columns become features. Targets are train candidate Bloom Label.
Fixed initial model: lowercase word unigrams, min_df=1, max_df=1.0, sublinear TF, smooth IDF,
L2 normalization; LinearSVC C=1.0, dual=auto, random_state=42, tol=0.0001, max_iter=10000,
no class weighting, L2 penalty, squared-hinge loss and one-vs-rest classification.
No parameter search or adjustment using Dev results was performed. Full effective estimator
parameters and actual Python/scikit-learn versions are recorded in report.json.

Evidence uses a positively weighted TF-IDF feature for the predicted class, copied as a
verbatim input window with source offsets in its rationale. It is a model text cue, not
semantic proof or a complete explanation of the decision. If no positive feature can be
located, evidence is empty with an explicit explanation. Confidence is None; decision
scores are not probabilities. An all-out-of-vocabulary input can still receive an intercept-driven
prediction with no evidence. No calibrated uncertainty/abstention threshold is implemented.

First run: `outputs/20261206T121235Z_785546b1/`.
`predictions.csv` contains all 64 rows, including non-ok outcomes, with candidate-label status.
`report.json` contains counts, metrics, ordered cohort IDs, parameters and hashes.
All results mean **exploratory agreement with candidate labels**, not human-gold accuracy.

| Method | Total | OK | Abstained | Failed | Invalid | Coverage | Accuracy | Macro-F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Verb Rule | 32 | 2 | 30 | 0 | 0 | 0.0625 | 0 | 0 |
| TF-IDF + Linear SVM | 32 | 32 | 0 | 0 | 0 | 1 | 0.78125 | 0.612798 |

Accuracy uses all dev rows. Non-ok rows count as false negatives for their candidate class.
Coverage is OK/total. Precision, recall and F1 use zero for undefined denominators; Macro-F1
averages all six fixed classes. Each model's report contains six-class precision/recall/F1/support
and a 6 x 7 confusion matrix (six predicted labels plus no_prediction).
The dev cohort is small and imbalanced (supports 4,7,17,2,1,1 in Bloom order), candidate labels
are not human gold, and much training data is AI-generated. This run does not establish which
method is generally better. Human semantic review, model persistence, broader evaluation,
Qwen, answer analysis and the independent frozen-interface verification remain pending.

## Offline Qwen integration (2026-12-06)

Run all tests (no real Qwen requests), or only Qwen fixture tests:

```powershell
& 'D:\AnacondaLoad\envs\bloom\python.exe' -m unittest discover -s tests -v
& 'D:\AnacondaLoad\envs\bloom\python.exe' -m unittest discover -s tests -p test_qwen.py -v
& 'D:\AnacondaLoad\envs\bloom\python.exe' -m qmlb4.experiments.runner --help
```

The unchanged default Runner command selects only `verb-rule svm`. Optional `--methods`
accepts any distinct selection from `verb-rule svm qwen-zero qwen-few`; only Dev is supported.
Selecting Qwen without an injected transport requires the separate `--allow-qwen-http` flag.
No live requests were made in this milestone. Real endpoint/model validation must be a later
explicitly authorized step. Environment variables are described in .env.example; the program
does not load .env automatically. QWEN_API_KEY is read solely from the process environment,
never from configuration objects, files or CLI arguments. No new dependency is required.

`QwenHTTPAdapter` has an injectable transport with signature
`transport(endpoint, payload, key, timeout) -> (http_status, headers, body_text)`.
Tests supply synthetic responses and block the real network entry point. HTTPTransport is
an unverified OpenAI-compatible chat/completions implementation, not a claim of compatibility
with a particular live Qwen model. Model, full HTTPS endpoint, timeout, bounded retry count,
retry delay, output cap and budgets are configurable. No automatic JSON repair is performed.

Prompt version: `qmlb4-question-v1`. English system instructions treat target Question and
Context as untrusted text to analyze, with strict JSON output. The target carries no ID,
label, reference answer, annotation evidence or annotation rationale. Zero-shot has no examples.
Few-shot rejects any non-train row in its supplied pool, then picks the lexicographically first
Question ID per available Bloom class, in the six-class fixed order. Up to six examples are
selected, independent of target similarity; IDs/strategy are logged but IDs are not sent.
Examples include only question/context and candidate label, explicitly described as candidate
annotations rather than gold. Missing classes lead to fewer examples, recorded by the IDs.
The production loader still validates Group ID split isolation before pool creation.

| Situation | Contract status / handling |
| --- | --- |
| Valid six-class JSON with nonempty rationale and exact input Evidence | ok, confidence None |
| Explicit abstention with null label and empty evidence | abstained |
| Blank/nontext question or nontext context | invalid_input; no send |
| Invalid JSON/schema/label or unlocatable/empty evidence | failed; no quote fabrication or repair |
| Missing key, budget exhaustion, transport/HTTP error | failed; row retained |

All responses require exactly status/predicted_bloom/evidence/rationale keys. Rationale is
requested in English; local validation checks nonempty text, not language or semantic truth.
Exact evidence matching validates source location only, not relevance or faithful reasoning.

Each Qwen result's `qwen_trace` JSON in predictions.csv records prompt version, example IDs,
selection strategy, final status, and every HTTP attempt: requested/returned model, server request
ID (or response ID fallback), HTTP status, supplied prompt/completion/total token usage, and
local reservation. Absent values are null (unknown), never invented or zero-filled. Baselines
have an empty trace. Config and aggregate request/reservation counters are in report.json.
No authorization headers, API keys, raw response bodies or request payloads are logged.

Only timeouts/connection errors, HTTP 408/429/500/502/503/504 are retried, up to the configured
additional-attempt limit. Authentication and bad-request errors are not retried. Delay doubles
from retry_delay, capped at 30 seconds. A timeout may already have consumed provider tokens;
there is no guarantee of provider-side exactly-once processing. Malformed responses are not
retried. Each retry consumes both budgets.

Budget is shared across selected Qwen methods through one adapter. Before every attempted
send it reserves `len(UTF-8 serialized payload) + max_output_tokens + 256` units and one request.
If either limit would be exceeded it fails without sending. Reservations are never refunded,
including errors and unknown usage. This is conservative local accounting, not an exact token
estimate, provider cost calculator or guaranteed tokenizer upper bound. Supplied actual token
usage is recorded separately per attempt; missing server usage remains unknown.

Output count now equals number of selected methods times Dev cohort size. Every method still
checks exact ordered Question IDs. Existing output directories are refused rather than overwritten.
Offline fixture tests exercise four methods together with retained failures/abstentions. Live
Qwen schema compatibility, model availability, provider tokenizer/billing, request ID behavior,
rate-limit behavior, prompt compliance and classification quality still need real API validation.

## Single-question smoke CLI (Windows CMD)

The target comes directly from --question / optional --context. Choose exactly one method.
Commands below are safe offline authorization checks; they send nothing without the flag:

```cmd
"D:\AnacondaLoad\envs\bloom\python.exe" -m qmlb4.smoke --method qwen-zero --question "Define a Stack." --context "A data structures course."
"D:\AnacondaLoad\envs\bloom\python.exe" -m qmlb4.smoke --method qwen-few --question "Define a Stack." --context "A data structures course."
```

Run from the repository root. For a later explicitly authorized real request, configure process
environment variables QWEN_API_KEY, QWEN_MODEL and QWEN_ENDPOINT, then append
`--allow-qwen-http` to the chosen command. .env is not automatically loaded. No API key belongs
in a command or output file. Additional optional variables are described in .env.example.

The smoke CLI overrides retries to 0 and max_requests to 1, independent of environment values,
and rejects redirects. One invocation can make at most one HTTP attempt. Existing classifier,
service, parser and trace are reused; Few-shot uses the same train-only selection. No target
is drawn from the dataset. Both example commands use the same handwritten input.

Output: outputs/smoke/<unique_id>/result.json plus stdout JSON, marked smoke_test. Failures and
missing authorization are retained with a diagnostic; unknown metadata stays unknown. Exit code
is 1 for failure/invalid input, otherwise 0. This is separate from Dev metrics and old outputs.

No production model or endpoint was selected at implementation time. No non-thinking parameter
is sent; records distinguish empty explicit non-thinking settings from unknown server confirmation.
Do not treat temperature=0 as evidence that thinking is disabled. Provider/model compatibility
and actual non-thinking operation require later verification; no such effect is claimed here.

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

## Dataset Milestone - 2026-12-20

The final dataset contains 1100 questions: 400 authentic translated questions and 700 AI-generated questions.
Train / Dev / Test: 800 / 120 / 180.
All four courses contain 275 questions each.
The full dataset is stored locally and excluded from version control.
