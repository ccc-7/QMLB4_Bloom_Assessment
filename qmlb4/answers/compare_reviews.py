"""Offline case-ID comparison. Never calls models; preserves reviewer originals."""
import argparse
import json
from pathlib import Path
from qmlb4.contracts import AnswerPrediction,Bloom,Alignment,Status

def read(path):return json.loads(Path(path).read_text(encoding="utf-8-sig"))

def unique(records,key):
    result={}
    for r in records:
        k=key(r)
        if not k or (isinstance(k,tuple) and not all(k)):raise ValueError("Blank record identifier")
        if k in result:raise ValueError(f"Duplicate ID: {k}")
        result[k]=r
    return result

def contract(raw):
    # Existing structured analyzer output, including independent field availability.
    result=AnswerPrediction(Bloom(raw['demonstrated_bloom']) if raw['demonstrated_bloom'] is not None else None,
        raw['evidence'],Status(raw['evidence_status']),
        Alignment(raw['alignment_status']) if raw['alignment_status'] in {a.value for a in Alignment} else Status(raw['alignment_status']),raw['rationale'])
    if not isinstance(result.evidence,str) or not isinstance(result.rationale,str):raise ValueError('Evidence/rationale must be text')
    return result

def human(raw):
    if raw['answer_bloom'] not in {b.value for b in Bloom}|{'unknown','abstain','failed','invalid_input'}:raise ValueError('Illegal human Bloom label')
    if raw['alignment'] not in {a.value for a in Alignment}|{'unknown','abstain','failed','invalid_input'}:raise ValueError('Illegal human Alignment')
    if not isinstance(raw['evidence'],str) or not isinstance(raw['rationale'],str):raise ValueError('Human text fields required')
    if 'evidence_segments' in raw:
        segments=raw['evidence_segments']
        if not isinstance(segments,list) or any(not isinstance(v,str) or not v.strip() for v in segments):
            raise ValueError('evidence_segments must contain nonempty text quotations')
    return raw

def quote_checks(raw,answer):
    if raw is None:return None,[]
    segments=raw.get('evidence_segments')
    if segments is None:segments=[raw['evidence']] if raw['evidence'] else []
    checks=[dict(quote=q,locatable=q in answer) for q in segments]
    return bool(checks) and all(c['locatable'] for c in checks),checks

def category(value,status=None):
    if value is not None:return 'known'
    return status if status in ('failed','invalid_input','abstained') else 'unknown'

def fields(result):
    return {'Answer Bloom':(result.demonstrated_bloom.value if result.demonstrated_bloom else None,
        category(result.demonstrated_bloom,result.evidence_status.value)),
        'Alignment':(result.alignment_status.value if isinstance(result.alignment_status,Alignment) else None,
        'known' if isinstance(result.alignment_status,Alignment) else category(None,result.alignment_status.value))}

def human_fields(raw):
    result={}
    for field,key,allowed in [('Answer Bloom','answer_bloom',{b.value for b in Bloom}),('Alignment','alignment',{a.value for a in Alignment})]:
        value=raw[key];result[field]=(value,'known') if value in allowed else (None,'abstained' if value=='abstain' else value)
    return result

def compare(cases,reviews,prediction_dir,methods):
    batch=unique(cases,lambda r:r['case_id'])
    if not batch or not methods or len(set(methods))!=len(methods):raise ValueError('Nonempty case batch and distinct methods required')
    ratings=unique(reviews,lambda r:(r['reviewer_id'],r['case_id']))
    if not ratings:raise ValueError('No reviewer records')
    for (reviewer,cid),raw in ratings.items():
        if cid not in batch:raise ValueError('Review ID not in case batch')
        human(raw)
    predictions={};warnings=[]
    for path in sorted(Path(prediction_dir).glob('*.json')):
        raw=read(path)
        if not isinstance(raw,dict) or 'case_id' not in raw:continue
        cid=raw['case_id']
        if cid not in batch:raise ValueError('Prediction ID not in case batch')
        if cid in predictions:raise ValueError('Duplicate prediction ID')
        if raw.get('input')!=batch[cid]['input']:raise ValueError('Prediction input differs from case batch')
        predictions[cid]=raw
    rows=[];summaries=[]
    for reviewer in dict.fromkeys(k[0] for k in ratings):
        for method in methods:
            group=[]
            for cid,case in batch.items():
                rating=ratings.get((reviewer,cid));raw=predictions.get(cid,{}).get(method)
                hf=human_fields(rating) if rating else {f:(None,'missing') for f in ('Answer Bloom','Alignment')}
                if raw is None or raw.get('execution')=='not_requested':pf={f:(None,'missing') for f in hf};model=None
                else:model=contract(raw);pf=fields(model)
                if rating is None:warnings.append(f'{reviewer}/{cid}: missing human record')
                if model is None:warnings.append(f'{method}/{cid}: missing prediction')
                answer=case['input']['Reference Answer']
                human_locatable,human_segments=quote_checks(rating,answer)
                row=dict(reviewer_id=reviewer,method=method,case_id=cid,
                    human_evidence_locatable=human_locatable,human_evidence_segments=human_segments,
                    prediction_evidence_locatable=bool(model.evidence) and model.evidence in answer if model else None,
                    semantic_evidence_review='pending human review',feedback_specificity_review='pending human review',fields={})
                for f in hf:
                    hv,hc=hf[f];pv,pc=pf[f];both=hc==pc=='known'
                    row['fields'][f]=dict(human_value=hv,human_availability=hc,prediction_value=pv,prediction_availability=pc,
                        jointly_known=both,agreement=hv==pv if both else None)
                rows.append(row);group.append(row)
            for f in ('Answer Bloom','Alignment'):
                values=[r['fields'][f] for r in group];n=len(values)
                count=lambda side,cat:sum(v[side+'_availability']==cat for v in values)
                joint=sum(v['jointly_known'] for v in values);agree=sum(v['agreement'] is True for v in values)
                summaries.append(dict(reviewer_id=reviewer,method=method,field=f,total=n,
                    human_known=count('human','known'),prediction_known=count('prediction','known'),
                    human_coverage=count('human','known')/n,prediction_coverage=count('prediction','known')/n,
                    jointly_known=joint,agreements=agree,agreement_when_jointly_known=agree/joint if joint else None,
                    availability={side:{c:count(side,c) for c in ('known','unknown','abstained','failed','invalid_input','missing')} for side in ('human','prediction')}))
    return dict(kind='offline independent-review comparison; not automatic gold',cases=list(batch),warnings=sorted(set(warnings)),
        rows=rows,summaries=summaries,policy='All supplied cases in coverage denominator. Missing is distinct from failure, unknown and abstention. Joint agreement denominator excludes unavailable judgments; zero denominator -> null.')

def run(cases_path,reviews_path,prediction_dir,output,methods):
    report=compare(read(cases_path),read(reviews_path),prediction_dir,methods)
    folder=Path(output);folder.mkdir(parents=True,exist_ok=False)
    (folder/'comparison.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    (folder/'human_reviews_original.json').write_bytes(Path(reviews_path).read_bytes())
    (folder/'cases_original.json').write_bytes(Path(cases_path).read_bytes())
    snapshot=folder/'predictions_original';snapshot.mkdir()
    for p in Path(prediction_dir).glob('*.json'):(snapshot/p.name).write_bytes(p.read_bytes())
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cases',required=True);p.add_argument('--reviews',required=True)
    p.add_argument('--predictions-dir',required=True);p.add_argument('--output',required=True)
    p.add_argument('--methods',nargs='+',default=['baseline','qwen'])
    a=p.parse_args();r=run(a.cases,a.reviews,a.predictions_dir,a.output,a.methods)
    print(json.dumps(dict(output=a.output,case_count=len(r['cases']),warnings=r['warnings']),indent=2))
if __name__=='__main__':main()
