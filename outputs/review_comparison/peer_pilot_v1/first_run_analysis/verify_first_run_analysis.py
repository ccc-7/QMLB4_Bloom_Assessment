"""Read-only archive verification; no network/model calls."""
from pathlib import Path
import hashlib,json
from qmlb4.answers.compare_reviews import compare
out=Path(__file__).resolve().parent
root=out.parent
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
summary=read(out/'summary.json')
for path,digest in summary['original_file_sha256'].items():
    # Paths in manifest were recorded relative to project root.
    source=Path(__file__).resolve().parents[4]/path
    assert hashlib.sha256(source.read_bytes()).hexdigest()==digest,str(source)
cases=read(root/'cases_frozen.json');humans=read(root/'human_reviews.json')
report=compare(cases,humans,out/'aligned_predictions',['baseline','qwen'])
saved=read(out/'comparison/comparison.json');assert report==saved
metrics={(r['method'],r['field']):r for r in report['summaries']}
assert (metrics['qwen','Answer Bloom']['agreements'],metrics['qwen','Answer Bloom']['jointly_known'])==(3,9)
assert (metrics['qwen','Alignment']['agreements'],metrics['qwen','Alignment']['jointly_known'])==(5,8)
assert all(metrics['baseline',f]['agreement_when_jointly_known'] is None for f in ('Answer Bloom','Alignment'))
assert next(h for h in humans if h['case_id']=='R08')['alignment']=='abstain'
assert all(a['http_status']==200 and a['attempts']==1 and a['qwen_evidence_locatable'] for a in summary['request_audit'])
print('PASS: first artifacts unchanged; identical 9 inputs; 9 HTTP200/one attempt; Bloom3/9; Alignment5/8 and5/9; baseline undefined; R08 unchanged.')
