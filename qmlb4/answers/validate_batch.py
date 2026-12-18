"""Frozen-input answer batch validation; offline by default, one attempt per case."""
import argparse,json
from pathlib import Path
from dataclasses import asdict,replace
from qmlb4.answers.compare_reviews import read,unique
from qmlb4.answers.analyzers import QwenAnswerAnalyzer,ANSWER_PROMPT_VERSION,ANSWER_PROMPT
from qmlb4.classifiers.qwen_http import load_config,QwenHTTPAdapter
from qmlb4.services import analyze_answer

def run(cases_path,config_path,output,*,allow_http=False,transport=None):
    cases=read(cases_path);unique(cases,lambda r:r['case_id'])
    frozen=read(config_path)
    import hashlib
    if frozen['cases_sha256']!=hashlib.sha256(Path(cases_path).read_bytes()).hexdigest():raise ValueError('Frozen case hash mismatch')
    if frozen['prompt_version']!=ANSWER_PROMPT_VERSION:raise ValueError('Prompt version mismatch')
    if frozen['answer_prompt_sha256']!=hashlib.sha256(ANSWER_PROMPT.encode()).hexdigest():raise ValueError('Frozen prompt hash mismatch')
    cfg=load_config(config_path)
    if cfg.retries!=0 or cfg.max_requests!=len(cases):raise ValueError('One-attempt-per-case limit required')
    folder=Path(output);folder.mkdir(parents=True,exist_ok=False)
    adapter=QwenHTTPAdapter(cfg,allow_http=True,transport=transport) if allow_http else None
    responses=[]
    if adapter:
        original=adapter.request
        def observed(messages):
            result=original(messages);responses.append(result[0]);return result
        adapter.request=observed
    for case in cases:
        item=dict(case);item['qwen']={'execution':'not_requested'}
        if adapter:
            model=QwenAnswerAnalyzer(adapter)
            args=case['input']
            result,trace=analyze_answer(args['Question'],args['Reference Answer'],args['Context'],method='Qwen contextual analysis',allow_http=True,analyzer=model)
            item['qwen']=dict(asdict(result),trace=trace,execution='mock' if transport else 'real_http',model_response_content=responses[-1] if responses else None)
        (folder/(case['case_id']+'.json')).write_text(json.dumps(item,indent=2),encoding='utf-8')
    manifest=dict(kind='single-reviewer developmental pilot; not independent gold',mode='mock' if transport and allow_http else 'real_http' if allow_http else 'offline',
        cases=[c['case_id'] for c in cases],prompt_version=ANSWER_PROMPT_VERSION,config=asdict(cfg),requests=adapter.requests if adapter else 0)
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    return manifest

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('cases','config','output'):p.add_argument('--'+name,required=True)
    p.add_argument('--allow-qwen-http',action='store_true');a=p.parse_args()
    print(json.dumps(run(a.cases,a.config,a.output,allow_http=a.allow_qwen_http),indent=2))
if __name__=='__main__':main()
