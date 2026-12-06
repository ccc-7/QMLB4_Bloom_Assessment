# QMLB4 project status

Initialization milestone completed on 2026-12-06 (Asia/Shanghai).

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

## TODO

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
