"""Development-case validation from owner Markdown; offline unless explicitly enabled."""
import argparse
import hashlib
import json
import re
from dataclasses import asdict,replace
from datetime import datetime,timezone
from pathlib import Path
from uuid import uuid4
from qmlb4.answers.analyzers import ANSWER_PROMPT_VERSION,LabelMatchingAnalyzer,QwenAnswerAnalyzer
from qmlb4.classifiers.qwen_http import load_config,QwenHTTPAdapter
from qmlb4.services import analyze_answer

REVIEW=Path(__file__).resolve().parents[2]/'docs/answer_demo_owner_review.md'

def read_cases(path=REVIEW):
    text=Path(path).read_text(encoding='utf-8')
    common=text.split('## Common task for cases ',1)[1].split('\n',1)[1].split('**N1 answer:**',1)[0].strip()
    g=text.split('## G1',1)[1].split('## Owner judgments',1)[0]
    question=g.split('**Question:**',1)[1].split('**Provided context:**',1)[0].strip()
    context=g.split('**Provided context:**',1)[1].split('**Answer:**',1)[0].strip()
    answer=g.split('**Answer:**',1)[1].strip()
    cases=[]
    for case_id in ('N1','N2','N3','G1'):
        cells=next(line for line in text.splitlines() if line.startswith('| '+case_id+' |')).split('|')[1:-1]
        expected=dict(zip(('case_id','answer_bloom','alignment','evidence','reason'),[v.strip().strip('`') for v in cells]))
        if case_id=='G1':q,c,a=question,context,answer
        else:
            a=text.split('**'+case_id+' answer:**',1)[1].strip().split('\n\n',1)[0]
            q,c=common,None
        cases.append(dict(case_id=case_id,input={'Question':q,'Context':c,'Reference Answer':a},human_expectation=expected))
    return cases

def pack(result,trace,case):
    record=asdict(result)
    record['trace']=trace
    record['evidence_locatable']=bool(result.evidence) and result.evidence in case['input']['Reference Answer']
    expected=case['human_expectation']
    record['development_check']=dict(
        bloom_matches=(result.demonstrated_bloom.value if result.demonstrated_bloom else 'unknown')==expected['answer_bloom'],
        alignment_matches=result.alignment_status.value==('abstained' if expected['alignment']=='abstain' else expected['alignment']),
        explanation_specificity='pending human review; not automatically inferred',
        review_dimensions=['Answer Bloom','Alignment','verbatim evidence','demonstrated/missing reasoning and feedback'])
    return record

def run(output,*,allow_http=False,transport=None,review=REVIEW):
    if ANSWER_PROMPT_VERSION!='qmlb4-answer-v2':raise ValueError('Unexpected prompt version')
    cases=read_cases(review);folder=Path(output);folder.mkdir(parents=True,exist_ok=False)
    cfg=replace(load_config(Path(__file__).resolve().parents[2]/'configs/qwen_dev_v1.json'),retries=0,max_requests=4)
    adapter=QwenHTTPAdapter(cfg,transport=transport,allow_http=True) if allow_http else None
    responses=[]
    if adapter is not None:
        original_request=adapter.request
        def observed_request(messages):
            result=original_request(messages)
            responses.append(result[0])
            return result
        adapter.request=observed_request
    manifest=dict(kind='owner-reviewed development checks; not blind gold',prompt_version=ANSWER_PROMPT_VERSION,
        review_sha256=hashlib.sha256(Path(review).read_bytes()).hexdigest(),mode='real_http' if allow_http and transport is None else 'mock' if allow_http else 'offline',
        config=asdict(cfg),cases=[c['case_id'] for c in cases])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    for case in cases:
        args=case['input'];q,a,c=args['Question'],args['Reference Answer'],args['Context']
        baseline=LabelMatchingAnalyzer()
        result,trace=analyze_answer(q,a,c,analyzer=baseline)
        case['baseline']=pack(result,trace,case)
        case['qwen']=dict(execution='not_requested',reason='Explicit --allow-qwen-http authorization required')
        # Persist preparation before the single allowed attempt; never overwrite an old run.
        path=folder/(case['case_id']+'.json')
        path.write_text(json.dumps(case,indent=2),encoding='utf-8')
        if allow_http:
            model=QwenAnswerAnalyzer(adapter)
            result,trace=analyze_answer(q,a,c,method='Qwen contextual analysis',allow_http=True,analyzer=model)
            case['qwen']=pack(result,trace,case)
            case['qwen']['execution']=manifest['mode']
            case['qwen']['model_response_content']=responses[-1] if responses else None
            path.write_text(json.dumps(case,indent=2),encoding='utf-8')
    manifest['requests']=adapter.requests if adapter else 0
    manifest['reserved_units']=adapter.reserved_tokens if adapter else 0
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    return manifest

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--allow-qwen-http',action='store_true')
    parser.add_argument('--output')
    args=parser.parse_args()
    folder=args.output or 'outputs/answer_review/'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'_'+uuid4().hex[:8]
    report=run(folder,allow_http=args.allow_qwen_http)
    print(json.dumps(dict(output=folder,**report),indent=2))

if __name__=='__main__':main()
