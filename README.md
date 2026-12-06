# QMLB4

Automatic classification of written assessments based on the Bloom taxonomy.

Supervisor: Dr Marie-Luce Bourguet.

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
No training or formal performance evaluation has been run.

Raw CSVs are ignored both by .gitignore and this repository's local .git/info/exclude.
The CSV must be supplied locally for dataset tests and statistics. Decide data publication,
rights and repository visibility before deliberately tracking any source material.

## Structure and responsibilities

```text
app.py                         English Streamlit entry point
qmlb4/
  contracts.py                 Shared enums, immutable results and protocols
  classifiers/                 Verb Rule implemented; other three methods TODO
  answers/                     Independent answer analysis TODO
  data/dataset.py              Read-only loading, validation, statistics, hash
  experiments/                 Runner, metrics and error analysis TODO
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
Answer analysis, model comparison and experiment results remain TODO. Verb Rule is implemented; TF-IDF + Linear SVM, Qwen Zero-shot and Qwen Few-shot
remain planned. Streamlit contains no model algorithms. Future experiments will record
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
