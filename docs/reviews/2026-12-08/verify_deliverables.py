"""Read-only verification. Run from any working directory with bloom Python."""
from pathlib import Path
import csv,json,hashlib
root=Path(__file__).resolve().parents[3]
out=Path(__file__).resolve().parent
run=root/'outputs/20261207T072409Z_c96cca01'
with (run/'predictions.csv').open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
report=json.loads((run/'report.json').read_text(encoding='utf-8'))
saved=json.loads((out/'dev_recomputed.json').read_text(encoding='utf-8'))
names=list(saved['methods']);sets=[]
for name in names:
 subset=[r for r in rows if r['model_name']==name]
 assert [r['Question ID'] for r in subset]==saved['dev_ids']==report['dev_question_ids']
 hits=sorted(r['Question ID'] for r in subset if r['status']=='ok' and r['prediction']==r['candidate_label'])
 assert hits==saved['methods'][name]['hits']
 sets.append(set(hits))
assert len(rows)==128 and [len(s) for s in sets]==[0,25,21,18]
assert (len(sets[1]-sets[2]),len(sets[2]-sets[1]))==(8,4)
assert (len(sets[3]-sets[2]),len(sets[2]-sets[3]))==(0,3)
assert hashlib.sha256((root/'data/source/QMLB4_Integrated_Dataset_Candidate_1000.csv').read_bytes()).hexdigest()==saved['source_sha256']
answer=root/'outputs/answer_review/20261207T114034Z_58a92560'
manifest=json.loads((answer/'manifest.json').read_text(encoding='utf-8'))
assert manifest['mode']=='real_http' and manifest['prompt_version']=='qmlb4-answer-v2'
ac=bc=0
for case in ('N1','N2','N3','G1'):
 d=json.loads((answer/(case+'.json')).read_text(encoding='utf-8'));q=d['qwen'];h=d['human_expectation']
 ac+=q['alignment_status']==('abstained' if h['alignment']=='abstain' else h['alignment'])
 bc+=(q['demonstrated_bloom'] or 'unknown')==h['answer_bloom']
 assert d['baseline']['trace']['question_status']==d['baseline']['trace']['answer_status']=='abstained'
 assert q['evidence_locatable']==(bool(q['evidence']) and q['evidence'] in d['input']['Reference Answer'])
assert (ac,bc)==(3,0)
worksheet=(out/'reviewer_worksheet.md').read_text(encoding='utf-8')
assert worksheet.count('## R')==9
assert worksheet.count('| Alignment or abstain | |')==9
assert worksheet.count('| Answer Bloom or unknown | |')==9
for forbidden in ('human_expectation','candidate_label','Qwen','TF-IDF','does_not_demonstrate','partly_demonstrates'):
 assert forbidden not in worksheet
with (root/'data/source/QMLB4_Integrated_Dataset_Candidate_1000.csv').open(encoding='utf-8-sig',newline='') as f:
 train_ids={r['Question ID'] for r in csv.DictReader(f) if r['Split']=='train'}
provenance=json.loads((out/'curator_provenance.json').read_text(encoding='utf-8'))
for case in provenance['cases']:assert case['source_id'] in train_ids
print('PASS: Dev cohorts/counts/hit differences/hash; answer 3/4 and 0/4; 9 blank reviewer entries with train provenance.')

import re
blocks={m.group(1):m.group(2) for m in re.finditer(r"^## (R[0-9]{2})\n(.*?)(?=^## R|\Z)",worksheet,re.M|re.S)}
assert set(blocks)=={f'R{i:02}' for i in range(1,10)}
def field(block,name):return block.split(name+':\n```text\n',1)[1].split('\n```',1)[0]
with (root/'data/source/QMLB4_Integrated_Dataset_Candidate_1000.csv').open(encoding='utf-8-sig',newline='') as f:
 train={r['Question ID']:r for r in csv.DictReader(f) if r['Split']=='train'}
assert field(blocks['R07'],'Question')==field(blocks['R08'],'Question')
assert field(blocks['R07'],'Answer')==field(blocks['R08'],'Answer')
assert train['Q408-2021-DSA-041b']['Reference Answer'] in field(blocks['R07'],'Context')
assert field(blocks['R08'],'Context')=='[No shared context supplied]'
assert train['Q408-2021-DSA-041b']['Group ID']==train['Q408-2021-DSA-041c']['Group ID']
normalized=train['q-b011-197']['Question'].replace('Compare A) A hash set','Compare A: a hash set').replace('enumeration. with B) A trie','enumeration; with B: a trie').replace('memory.; recommend','memory. Recommend')
assert field(blocks['R09'],'Question')==normalized
assert worksheet.index('## R08')<worksheet.index('## R07')
assert field(blocks['R09'],'Answer') in train['q-b011-197']['Reference Answer']
assert 'justify' in field(blocks['R09'],'Question')
assert '(source ' not in worksheet
for case in provenance['cases']:assert case['source_id'] not in worksheet
print('PASS: context-only R07/R08 pair, traceable implementation, choice-only R09, R-only IDs, no prefilled judgments.')
