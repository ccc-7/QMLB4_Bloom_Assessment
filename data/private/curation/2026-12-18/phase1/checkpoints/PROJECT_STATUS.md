# QMLB4 project status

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

## 2026-12-18 — Final dataset rebuild, Phase 1 (cloud pilot; pending review)

- Inspected uploaded repository snapshot (HEAD 8622327; pre-existing dirty worktree, not modified) and uploaded later PROJECT_STATUS(5).md. The live Windows repository and D:\AnacondaLoad\envs\bloom\python.exe were inaccessible; no overwrite of live PROJECT_STATUS.md.
- Verified candidate CSV SHA-256 53a31bff8c2ff29458294d87974a39a2ee23fe52309e72a112cb7ef3fe7350f2; 1,000 rows, 212 Q408 rows (DSA66/COA56/OS50/CN40), 788 AI candidates, 961 groups and zero existing cross-split groups. No original data or historical runs changed.
- Opened and rendered all 18 scanned sources (172 pages); no text layer, Chinese OCR unavailable in this environment. Completed 12 image-based bilingual pilot records (3 per course, 11 source groups) for development review only; no human labels, no final split. All 11 groups excluded from final Test. 2011 title/footer conflict held; no bulk extraction.
- Private curation package contains source/page inventory and hashes, OCR failure diagnostics, 12-row pilot, source provenance, translation/answer review, gap report, development exposure register and manifest.
- Pending: user-side verify Windows Git/environment and merge this status entry, controller review, verify 2011 independently, resolve rights, human review, semantic duplicate check, larger candidate extraction, final split and training. No model training, formal Test, paid external API, commit or push.
