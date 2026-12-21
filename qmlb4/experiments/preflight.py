"""Offline four-method Dev budget inspection. Never constructs HTTP transport or fits SVM."""
import argparse
import json
from dataclasses import asdict
from pathlib import Path
from qmlb4.classifiers.qwen_http import load_config, build_payload, serialize_payload, reservation_units
from qmlb4.classifiers.qwen import QwenZeroShotClassifier, QwenFewShotClassifier, PROMPT_VERSION, SELECTION_STRATEGY
from qmlb4.data.dataset import DEFAULT_DATASET, FROZEN_ROWS, SOURCE_SHA256, load_dataset, sha256
import hashlib

def inspect(config, data):
    train = data.loc[data.Split.eq("train")]
    dev = data.loc[data.Split.eq("dev")]
    methods = {"qwen-zero":QwenZeroShotClassifier(None), "qwen-few":QwenFewShotClassifier(None,train)}
    details = {}
    for name, model in methods.items():
        rows = []
        for item in dev.to_dict("records"):
            payload = build_payload(config,model.build_messages(item["Question"],item["Question Context"] or None))
            wire = serialize_payload(payload)
            rows.append(dict(question_id=item["Question ID"],payload_bytes=len(wire),
                reservation=reservation_units(config,payload),payload_sha256=hashlib.sha256(wire).hexdigest()))
        details[name] = dict(rows=rows,base_units=sum(r["reservation"] for r in rows),
            worst_case_units=sum(r["reservation"] for r in rows)*(1+config.retries))
    total = sum(v["base_units"] for v in details.values())
    requests = len(dev)*2
    return dict(kind="offline_preflight_not_predictions",label_status="candidate labels; not human gold",
        config=asdict(config),temperature=0,prompt_version=PROMPT_VERSION,
        model_version="unknown: returned qwen-plus alias does not identify a snapshot",
        observed_smoke_returned_models=["qwen-plus","qwen-plus"],
        few_shot_ids=[e["id"] for e in methods["qwen-few"].examples],selection_strategy=SELECTION_STRATEGY,
        dev_ids=dev["Question ID"].tolist(),expected_predictions=len(dev)*4,base_requests=requests,
        methods=details,base_units=total,unit_shortfall=max(0,total-config.max_reserved_tokens),
        request_shortfall=max(0,requests-config.max_requests),
        retry_request_headroom=max(0,config.max_requests-requests),
        unit_headroom=config.max_reserved_tokens-total,
        worst_case_requests=requests*(1+config.retries),worst_case_units=total*(1+config.retries))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--config",default="configs/qwen_dev_final_1100.json")
    parser.add_argument("--output",default="outputs/preflight/qwen_dev_final_1100.json")
    args=parser.parse_args()
    before=sha256(DEFAULT_DATASET)
    if before != SOURCE_SHA256: raise ValueError("Source hash mismatch")
    report=inspect(load_config(args.config),load_dataset(expected_rows=FROZEN_ROWS))
    report["dataset_sha256"]=before
    if sha256(DEFAULT_DATASET)!=before: raise ValueError("Source changed")
    path=Path(args.output);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x",encoding="utf-8") as f: json.dump(report,f,indent=2)
    print(json.dumps({k:v for k,v in report.items() if k not in ('methods','dev_ids')},indent=2))

if __name__ == "__main__": main()
