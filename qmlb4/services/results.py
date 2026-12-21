"""Read-only experiment discovery and validation. No classifier calls."""
import csv
import io
import json
from pathlib import Path
import pandas as pd
from qmlb4.contracts import Bloom,Status
from qmlb4.data.dataset import DEFAULT_DATASET, SOURCE_KINDS, load_dataset, sha256
from qmlb4.experiments.runner import summarize_cohort
ROOT=Path(__file__).resolve().parents[2]/"outputs"
LEGACY_DATASET = ROOT.parent / "data/source/QMLB4_Integrated_Dataset_Candidate_1000.csv"
LEGACY_SHA256 = "53a31bff8c2ff29458294d87974a39a2ee23fe52309e72a112cb7ef3fe7350f2"


def discover_runs(root=ROOT):
    runs={};warnings=[]
    if not Path(root).exists(): return runs,["No local outputs directory exists."]
    for folder in sorted(Path(root).iterdir(),reverse=True):
        if not folder.is_dir() or folder.name in ('smoke','preflight'): continue
        if not (folder/'report.json').exists() or not (folder/'predictions.csv').exists():
            warnings.append(f"Skipped {folder.name}: report.json or predictions.csv is missing.");continue
        try:
            report=json.loads((folder/'report.json').read_text(encoding='utf-8'))
            run_id=report.get('run_id')
            if not isinstance(run_id,str) or not isinstance(report.get('metrics'),dict):
                warnings.append(f"Skipped {folder.name}: not a recognized experiment report.");continue
            if run_id in runs: warnings.append(f"Duplicate run_id {run_id}; duplicate folder skipped.");continue
            runs[run_id]=folder
        except (OSError,ValueError,AttributeError) as exc:
            warnings.append(f"Skipped {folder.name}: unreadable report ({type(exc).__name__}).")
    return runs,warnings


def load_run(folder):
    folder=Path(folder)
    report_bytes=(folder/'report.json').read_bytes();csv_bytes=(folder/'predictions.csv').read_bytes()
    report=json.loads(report_bytes.decode('utf-8-sig'))
    rows=list(csv.DictReader(io.StringIO(csv_bytes.decode('utf-8-sig'))))
    required={'model_name','Question ID','candidate_label','prediction','status','evidence','rationale'}
    if not rows or not required <= set(rows[0]): raise ValueError('Missing required prediction columns or empty results.')
    warnings=[]
    run_id=report.get('run_id')
    hashes={r.get('dataset_sha256') for r in rows if r.get('dataset_sha256')}
    recorded=report.get('dataset_sha256_before') or report.get('dataset_sha256')
    if recorded: hashes.add(recorded)
    after=report.get('dataset_sha256_after')
    if after: hashes.add(after)
    if len(hashes)>1: raise ValueError('Dataset hashes disagree within this run.')
    dataset_hash=next(iter(hashes),None)
    if not dataset_hash: warnings.append('Legacy run: dataset hash unavailable; question text cannot be linked.')
    for r in rows:
        if r.get('run_id') and r['run_id']!=run_id: raise ValueError('Mixed run IDs in prediction file.')
        if r['candidate_label'] not in {b.value for b in Bloom}: raise ValueError('Invalid candidate label.')
        if r['status'] not in {s.value for s in Status}: raise ValueError('Unknown prediction status.')
        if r['status']=='ok' and r['prediction'] not in {b.value for b in Bloom}: raise ValueError('Invalid successful prediction.')
        if r['status']!='ok' and r['prediction']: raise ValueError('Non-ok row contains a prediction.')
        if 'source_kind' in r and r['source_kind'] not in ('', *SOURCE_KINDS):
            raise ValueError('Unknown source kind.')
    cohorts={r.get('cohort') for r in rows if r.get('cohort')}
    if len(cohorts)>1: raise ValueError('Mixed cohorts in one run.')
    cohort=next(iter(cohorts),'unknown')
    if cohort=='unknown': warnings.append('Legacy run: cohort unavailable.')
    methods=list(dict.fromkeys(r['model_name'] for r in rows))
    by_method={name:{} for name in methods}
    for r in rows:
        bucket=by_method[r['model_name']]
        if r['Question ID'] in bucket: raise ValueError('Duplicate method/Question ID pair.')
        bucket[r['Question ID']]=r
    ids=list(by_method[methods[0]])
    if any(set(bucket)!=set(ids) for bucket in by_method.values()): raise ValueError('Methods have different Question ID cohorts.')
    for qid in ids:
        if len({bucket[qid]['candidate_label'] for bucket in by_method.values()})!=1:
            raise ValueError('Candidate labels disagree across methods.')
        if len({bucket[qid].get('source_kind') for bucket in by_method.values()})!=1:
            raise ValueError('Source kinds disagree across methods.')
    if report.get('dev_question_ids') and set(report['dev_question_ids'])!=set(ids):
        raise ValueError('Report cohort IDs disagree with predictions.')
    metrics={name:summarize_cohort(list(bucket.values())) for name,bucket in by_method.items()}
    for name,m in metrics.items():
        old=report.get('metrics',{}).get(name,{})
        for field in ('accuracy','macro_f1','coverage','total'):
            if field in old and abs(old[field]-m[field])>1e-8:
                warnings.append(f"{name}: reported {field} disagrees with rows; showing row-derived metrics.")
    if not report.get('label_status') or any(not r.get('label_status') for r in rows):
        warnings.append('Legacy annotation status missing; interpret all labels as candidate annotations, not gold.')
    return dict(report=report,rows=rows,run_id=run_id,methods=methods,ids=ids,by_method=by_method,
        metrics=metrics,cohort=cohort,dataset_hash=dataset_hash,warnings=warnings,
        report_bytes=report_bytes,prediction_bytes=csv_bytes)


def linked_questions(run,path=None):
    if not run['dataset_hash']: return {},'Question text unavailable: run has no dataset hash.'
    if path is None:
        path = LEGACY_DATASET if run['dataset_hash'] == LEGACY_SHA256 else DEFAULT_DATASET
    try:
        if sha256(path)!=run['dataset_hash']: return {},'Dataset hash mismatch: question text has not been linked.'
        frame=load_dataset(path)
        records={r['Question ID']:r for r in frame.to_dict('records')}
        for qid in run['ids']:
            row=records.get(qid)
            if row is None or row['Bloom Label']!=run['by_method'][run['methods'][0]][qid]['candidate_label']:
                return {},'Local candidate label/ID differs from the saved run; question text has not been linked.'
            if run['cohort']!='unknown' and row['Split']!=run['cohort']:
                return {},'Local split differs from the saved cohort; question text has not been linked.'
        return {qid:records[qid] for qid in run['ids']},None
    except (OSError,ValueError): return {},'Local source unavailable or invalid; predictions can still be inspected.'


def comparison_ids(run,disagreements_only=False):
    return [qid for qid in run['ids'] if not disagreements_only or len({
        (bucket[qid]['status'],bucket[qid]['prediction']) for bucket in run['by_method'].values()})>1]
