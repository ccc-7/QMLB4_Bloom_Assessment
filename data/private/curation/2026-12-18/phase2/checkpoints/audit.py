import csv, json, re, hashlib, collections, pathlib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
R=pathlib.Path('phase2work/package/data/private/curation/2026-12-18/phase2')
def read(p):return list(csv.DictReader(open(p,encoding='utf-8-sig',newline='')))
def write(p,rows,fields):
 with open(p,'w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
new=read(R/'real_question_candidates_2009_2017.csv'); provenance=read(R/'real_question_provenance.csv')
oldpath=pathlib.Path('upload/QMLB4_Integrated_Dataset_Candidate_1000(3).csv')
old=read(oldpath)
def stem(r):return re.split(r'\n\s*A[.)]\s+',r['Question'],maxsplit=1)[0].strip()
# Search all old records, real and AI, without reading labels or predictions for the duplicate judgement.
allr=new+old; n=len(new)
X=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),min_df=1).fit_transform([stem(r) for r in allr])
scores=cosine_similarity(X[:n],X)
found=[]
for i,row in enumerate(new):
 for j,other in enumerate(allr):
  if j<=i or row['Course']!=other['Course'] or row['Group ID']==other['Group ID']:continue
  s=scores[i,j]
  if s>=.55:
   found.append(dict(question_id=row['Question ID'],matched_id=other['Question ID'],match_type='same-course stem char_wb TF-IDF cosine',similarity=f'{s:.4f}',matched_pool='new_candidate' if j<n else ('existing_ai' if other['Source']=='AI-generated' else 'existing_real'),status='pending semantic review; no deletion or group merge'))
found.sort(key=lambda r:-float(r['similarity']))
write(R/'duplicate_resolution_log.csv',found,['question_id','matched_id','match_type','similarity','matched_pool','status'])
real=[r for r in old if r['Source']!='AI-generated']; hist=collections.Counter(r['Course'] for r in real)
print('real',hist,'similar',len(found),collections.Counter(r['matched_pool'] for r in found));print('\n'.join(str(x) for x in found[:12]))
assert len(new)==230 and len(provenance)==230
assert all(a['Question ID']==b['question_id'] and a['Group ID']==b['group_id'] for a,b in zip(new,provenance))
assert len({a['Group ID'] for a in new if a['Question ID'].startswith('Q408-2016-CN')})==1
assert len({r['Question ID'] for r in new}&{r['Question ID'] for r in old})==0
assert len({r['Group ID'] for r in new}&{r['Group ID'] for r in old})==0
assert all(not r['Split'] for r in new)
print('QA PASS')
stats=dict(candidates=len(new),groups=len(set(r['Group ID'] for r in new)),old_real=len(real),old_real_by_course=dict(hist),old_csv_sha256=hashlib.sha256(oldpath.read_bytes()).hexdigest(),near_duplicate_threshold=.55,near_duplicate_pairs=len(found),near_duplicates_by_pool=dict(collections.Counter(r['matched_pool'] for r in found)),bloom_counts=dict(collections.Counter(r['Bloom Label'] for r in new)),year_counts=dict(collections.Counter(r['year'] for r in provenance)),question_type_counts=dict(collections.Counter(r['question_type'] for r in provenance)),same_group_2016_CN='Q33–41 (8 rows; Q41 not extracted)',old_candidate_id_overlap=0,old_candidate_group_overlap=0,split_frozen=False)
(R/'structural_audit.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
