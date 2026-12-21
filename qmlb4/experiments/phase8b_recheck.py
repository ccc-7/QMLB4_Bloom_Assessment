"""Run the authorized output-protocol recheck on the original Dev Pilot only."""
import argparse
import json
from dataclasses import replace
from pathlib import Path

from qmlb4.classifiers.qwen_http import build_payload, reservation_units
from qmlb4.classifiers.qwen_phase8b import Phase8BZeroShotClassifier, SYSTEM_PROMPT
from qmlb4.contracts import Bloom
from qmlb4.experiments.phase8b_pilot import MeasuredTransport, execute, prepare

OUTPUT = Path("outputs/phase8b_2_recheck")
PROMPT_VERSION = "qmlb4-question-v4-phase8b-supervised-protocol"
PROTOCOL = """Return only one JSON object with exactly four required keys: "status", "predicted_bloom", "evidence", "rationale". No extra keys or markdown.
"status" is a string, exactly "ok" or "abstained". "rationale" is a nonblank English string.
For "ok", "predicted_bloom" is exactly one string: "Remember", "Understand", "Apply", "Analyse", "Evaluate", "Create". "evidence" is a nonblank string quoted verbatim from target Question or Context.
If ambiguous or unsupported use "abstained", with "predicted_bloom": null and "evidence": "". Never omit keys."""
REVISED_PROMPT = SYSTEM_PROMPT.rsplit("\n", 1)[0] + "\n" + PROTOCOL


class RecheckClassifier(Phase8BZeroShotClassifier):
    prompt_version = PROMPT_VERSION

    def build_messages(self, question, context=None):
        messages = super().build_messages(question, context)
        messages[0]["content"] = REVISED_PROMPT
        return messages


def completion_check(content, question, context):
    """Diagnose the existing parser's accept/reject rules without repairing output."""
    try:
        obj = json.loads(content)
    except (ValueError, TypeError):
        return "json_parse_error", {}
    if not isinstance(obj, dict):
        return "json_root_type", {}
    keys = {"status", "predicted_bloom", "evidence", "rationale"}
    if set(obj) != keys:
        return "json_fields", {"missing": sorted(keys - obj.keys()), "extra": sorted(obj.keys() - keys)}
    for field in ("status", "evidence", "rationale"):
        if not isinstance(obj[field], str):
            return "field_type", {"field": field}
    if not obj["rationale"].strip():
        return "blank_rationale", {}
    if obj["status"] == "abstained":
        if obj["predicted_bloom"] is not None or obj["evidence"] != "":
            return "abstention_fields", {}
        return "model_abstained", {}
    if obj["status"] != "ok":
        return "illegal_status", {}
    if not isinstance(obj["predicted_bloom"], str):
        return "field_type", {"field": "predicted_bloom"}
    if obj["predicted_bloom"] not in {b.value for b in Bloom}:
        return "illegal_bloom_label", {}
    if not obj["evidence"].strip():
        return "blank_evidence", {}
    if obj["evidence"] not in question and obj["evidence"] not in context:
        return "evidence_not_verbatim", {}
    return "ok", {}


class CompletionTransport(MeasuredTransport):
    def set_target(self, question, context):
        self.target = question, context

    def __call__(self, endpoint, payload, key, timeout):
        status, headers, body = super().__call__(endpoint, payload, key, timeout)
        if status == 200:
            try:
                content = json.loads(body)["choices"][0]["message"]["content"]
                if not isinstance(content, str):
                    raise TypeError
            except (ValueError, IndexError, TypeError, KeyError):
                self.last["protocol_check"] = "provider_envelope_error"
            else:
                reason, details = completion_check(content, *self.target)
                self.last.update(completion_raw=content, protocol_check=reason, protocol_details=details)
        return status, headers, body


def prepare_recheck():
    config, original, records, jobs, local = prepare()
    config = replace(config, max_reserved_tokens=200000)
    models = {}
    for method, old_model in original.items():
        model = RecheckClassifier(None)
        model.examples = old_model.examples
        models[method] = model
    revised_jobs = []
    for qid, method, _ in jobs:
        row = records[qid]
        messages = models[method].build_messages(row["Question"], row["Question Context"])
        old_messages = original[method].build_messages(row["Question"], row["Question Context"])
        if messages[1:] != old_messages[1:]:
            raise ValueError("Target or demonstration payload changed")
        revised_jobs.append((qid, method, reservation_units(config, build_payload(config, messages))))
    if len(revised_jobs) != 48 or sum(job[2] for job in revised_jobs) > config.max_reserved_tokens:
        raise ValueError("Recheck exceeds authorized request count or budget")
    return config, models, records, revised_jobs, local


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute-authorized-recheck", action="store_true")
    args = parser.parse_args()
    execute(prepare_recheck(), args.execute_authorized_recheck, output=OUTPUT,
            measured_factory=CompletionTransport, prompt_version=PROMPT_VERSION)


if __name__ == "__main__":
    main()
