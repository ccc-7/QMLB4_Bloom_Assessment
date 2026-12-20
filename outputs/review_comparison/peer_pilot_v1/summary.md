# Single-reviewer developmental pilot summary

PEER-001 is an anonymous single reviewer; findings are a developmental trial, not blind gold.
All nine R IDs extracted from the original completed Word. Raw judgment fields, quotation cell,
reasons, demonstrated/missing reasoning and uncertainty retained in human_reviews.json.
R09 official Bloom is Remember; its alternative unknown remains only in the uncertainty note.
Multiple quotations are checked separately with evidence_segments, never joined into a false
continuous quote. All supplied segments locate exactly in the corresponding answer.

| Field | Human substantive coverage | Baseline substantive coverage | Joint known | Agreements / joint known |
|---|---|---|---|---|
| Answer Bloom | 9/9 | 0/9 | 0 | 0/0, undefined |
| Alignment | 8/9 | 0/9 | 0 | 0/0, undefined |

Human Alignment has one abstention (R08). Human Bloom has no formal unknown labels; the R09
uncertainty note is not a second formal judgment. Baseline has nine abstentions per field,
zero failures/invalids, and no substantive label differences can be scored. Both question and
answer endpoints are recorded separately in baseline_predictions/. Matching R08 unavailability
must not be advertised as a substantive correct Alignment. Qwen is missing/not_requested for all
nine, not an empirical abstention or failure; its coverage is 0/9 pending execution.

Frozen inputs: cases_frozen.json. Configuration: qwen_config_frozen.json, qmlb4-answer-v2,
qwen-plus, temperature=0, max_tokens=512, enable_thinking=false, max_requests=9, retries=0.
Input and prompt hashes are enforced before any batch; no human labels/reasons enter requests.
Actual API key comes only from QWEN_API_KEY in the process environment. Local reservation cap
240000 is a guard, not an estimate of provider billing. No live calls performed here.

Later authorized command from project root (NOT executed in this preparation):

```cmd
"D:\AnacondaLoad\envs\bloom\python.exe" -m qmlb4.answers.validate_batch --cases outputs/review_comparison/peer_pilot_v1/cases_frozen.json --config outputs/review_comparison/peer_pilot_v1/qwen_config_frozen.json --output outputs/review_comparison/peer_pilot_v1/qwen_first_run --allow-qwen-http
```

Without --allow-qwen-http the same entry is offline. Always use a new output directory.
Future live results must retain the first response and be compared against these unchanged
reviewer records. No prompt tuning against this pilot and then claiming independent evaluation.
