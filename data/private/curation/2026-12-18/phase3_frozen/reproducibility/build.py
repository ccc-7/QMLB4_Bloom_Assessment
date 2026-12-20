import csv, io, zipfile, hashlib, json, re, collections, pathlib, shutil, subprocess
from sklearn.metrics import cohen_kappa_score, confusion_matrix
ROOT=pathlib.Path('.'); U=ROOT/'upload'; W=ROOT/'freeze400'; P=W/'package/data/private/curation/2026-12-18/phase3_frozen'; P.mkdir(parents=True,exist_ok=True)
archive=U/'QMLB4_Phase3_Independent_Review_DRAFT(1).zip'
z=zipfile.ZipFile(archive)
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):return sha(pathlib.Path(p).read_bytes())
def zb(n):return z.read('QMLB4_Phase3_Independent_Review_DRAFT/'+n)
def zrows(n):return list(csv.DictReader(io.StringIO(zb(n).decode('utf-8-sig'))))
def rows(p):return list(csv.DictReader(open(p,encoding='utf-8-sig',newline='')))
def write(n,rows,fields=None):
 fields=fields or list(dict.fromkeys(k for r in rows for k in r))
 with open(P/n,'w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
def idx(rs):return {r['Question ID']:r for r in rs}
for line in zb('SHA256SUMS.txt').decode('utf-8-sig').splitlines():
 h,n=line.split(maxsplit=1);assert sha(zb(n))==h,n
bf=U/'owner_blind_400_COMPLETED.csv';ff=U/'final_owner_review_400_COMPLETED.csv'
b=rows(bf);f=rows(ff);bb=idx(zrows('owner_blind_400.csv'));fb=idx(zrows('final_owner_review_400.csv'));bi=idx(b);fi=idx(f);base=zrows('real_questions_400_REVISED.csv');basei=idx(base);C=list(base[0])
assert len(b)==len(f)==len(base)==len(bi)==len(fi)==400 and set(bi)==set(fi)==set(basei)
for d,old in [(b,bb),(f,fb)]:
 for r in d:
  assert all(r[k]==old[r['Question ID']][k] for k in r if not k.startswith('Owner')),r['Question ID']
assert all(all(r[k]==basei[r['Question ID']][k] for k in C) for r in f)
L=['Remember','Understand','Apply','Analyse','Evaluate','Create']
assert all(r['Owner Bloom Label'] in L and r['Owner Rationale'].strip() and r['Owner Evidence'].strip() and (r['Owner Evidence'] in r['Question'] or r['Owner Evidence'] in r['Question Context']) for r in b)
assert all(r['Owner Decision'] in ['Accept','Revise'] and (r['Owner Decision']=='Accept' or r['Owner Notes'].strip()) for r in f)
revs=[];ann=[];output=[];clar=[]
def setv(r,k,v,why,origin='owner review implementation'):
 if r[k]!=v:
  revs.append({'Question ID':r['Question ID'],'Field':k,'Old Value':r[k],'New Value':v,'Reason':why,'Origin':origin});r[k]=v
def change_ctx(r,v,why):
 setv(r,'Question Context',v,why)
 clar.append({'Question ID':r['Question ID'],'Field':'Question Context','Original value':basei[r['Question ID']]['Question Context'],'Frozen value':v,'Reason / provenance':why,'Status':'Owner-approved clarification / normalization; not newly source-verified'})
def stem(q):return re.split(r'(?m)^\s*A[.)]\s*',q,maxsplit=1)[0].strip()
special={}
for r0 in base:
 r=r0.copy();i=r['Question ID'];a=bi[i];o=fi[i];note=o['Owner Notes'];m=re.search(r'Bloom Label 改为 (\w+)',note)
 if m:
  assert m[1]==a['Owner Bloom Label'] and o['Owner Decision']=='Revise'
  for k,v in [('Bloom Label',a['Owner Bloom Label']),('Evidence',a['Owner Evidence']),('Rationale',a['Owner Rationale'])]:setv(r,k,v,'Owner explicitly adopted independent blind annotation.')
 elif '暂定状态' in note:
  v=re.sub(r'^(Assistant-proposed reannotation, pending independent human adjudication; not gold\.|Codex provisional adjudication, not human gold\.)\s*','',r['Rationale'])
  assert v!=r['Rationale'], i
  setv(r,'Rationale',v,'Move provisional annotation status to audit ledger; retain task rationale.')
 # Explicit author instruction: do not overwrite owner blind record.
 if i in ['Q408-2021-DSA-041a','Q408-2021-DSA-041b']:
  q=r['Question Context'].replace('G is an undirected connected graph','G is an undirected connected simple graph (no self-loops or parallel edges)').replace('} MGraph;\nDesign','} MGraph;\nEdge[i][j] is 1 when an edge exists and 0 otherwise.\nDesign')
  change_ctx(r,q,'Owner specified simple undirected 0/1 adjacency matrix so row sums equal vertex degree.')
  special[i]='matrix clarification'
 if i=='Q408-2022-DSA-041b':
  change_ctx(r,r['Question Context'].replace('number of occupied array positions','length of the represented array, including -1 placeholders'),'Owner clarified ElemNum as represented array length including absent-node placeholders; existing examples 10 and 11 retained.')
  v=r['Reference Answer'].replace('Transcription of answer 2 in the supplied booklet (comments translated):','Adapted from answer 2 in the supplied booklet (comments translated; deallocation added):').replace('   else return false;','   else { free(pmin); free(pmax); return false; }').replace(' return true;',' free(pmin); free(pmax);\n return true;').replace('This is the supplied implementation, not a newly tested project module; the booklet does not show deallocation of its allocated arrays.','The original booklet omits deallocation; the adapted implementation adds cleanup before both return paths. Assume allocation succeeds.')
  assert v!=r['Reference Answer']
  setv(r,'Reference Answer',v,'Owner requested deallocation on both success and failure; source adaptation disclosed.')
  special[i]='BST cleanup'
 if i=='Q408-2024-DSA-041':
  v=r['Reference Answer'].replace('degree[j]+=G.Edge[i][j]; // incoming edges','degree[j]+=(G.Edge[i][j]!=0); // count incoming edges')
  assert v!=r['Reference Answer'];setv(r,'Reference Answer',v,'Owner approved counting nonzero adjacency entries to match decrement rule.')
  special[i]='topological indegree count'
 if i=='Q408-2025-DSA-001':
  v='Let i and j be integer loop variables and count initially 0.\nfor(i=1;i*i<=n;i++)\n for(j=1;j<=i;j++) count++;'
  change_ctx(r,v,'Owner requested source typesetting discrepancy moved to provenance. Preserve normalized loop and inclusive bounds.')
  special[i]='source normalization'
 if i=='Q408-2025-DSA-042':
  v=r['Question Context'].split('\nThese are all twelve source edges.')[0]
  change_ctx(r,v,'Owner requested source/answer booklet l versus h discrepancy moved to provenance; original edge l retained.')
  special[i]='source normalization'
 if i=='Q408-2023-OS-031':
  change_ctx(r,'Assume the textbook file-system model in which the in-memory inode is released on the last close rather than retained in an inode cache.','Owner approved explicit textbook assumption; original stem alone does not require immediate inode eviction.')
  special[i]='textbook inode model clarification'
 if i=='Q408-2013-CN-037':
  v=r['Question'].replace('What bit string corresponds to 01111100 01111110 after HDLC framing?','What bit string results from HDLC zero-bit stuffing of the data field 01111100 01111110, excluding the opening and closing flags?')
  assert v!=r['Question'];setv(r,'Question',v,'Owner clarified data field only; flags excluded, as required by the supplied answer option.')
  # original evidence may contain obsolete wording; repair below.
  clar.append({'Question ID':i,'Field':'Question','Original value':r0['Question'],'Frozen value':v,'Reason / provenance':'Owner-approved scope clarification consistent with source answer; not verbatim original wording.','Status':'Owner-approved clarification'})
  special[i]='HDLC data scope'
 if i=='Q408-2015-CN-039':
  change_ctx(r,'Assume an initial TCP congestion window of 1 MSS.','Owner approved solution-derived initial-window assumption; its origin is retained here in provenance, not as an answer hint.')
  special[i]='TCP assumption'
 if i=='Q408-2022-CN-040':
  change_ctx(r,'Assume an initial TCP congestion window of 1 MSS, sufficient receiver buffer, and that the HTTP request may accompany the final handshake segment.','Owner approved solution-derived textbook assumptions; origin retained in provenance.')
  special[i]='TCP assumption'
 if i=='Q408-2024-CN-038':
  change_ctx(r,'Assume an initial TCP congestion window of 1 MSS, sufficient receive-window capacity, no loss, and immediate acknowledgements. H sends FIN only after receiving the acknowledgement for the final data flight; the peer immediately returns FIN and ACK in a single segment.','Owner approved explicit closure-timing assumptions in addition to the earlier solution-derived TCP model; not original stem conditions.')
  special[i]='TCP assumption and closure timing'
 if r['Evidence'] not in r['Question'] and r['Evidence'] not in r['Question Context']:
  candidate=a['Owner Evidence']
  v=candidate if candidate in r['Question'] or candidate in r['Question Context'] else stem(r['Question'])
  setv(r,'Evidence',v,'Re-anchor exact evidence after owner-approved question/context edits.')
 assert r['Evidence'] and (r['Evidence'] in r['Question'] or r['Evidence'] in r['Question Context'])
 assert r['Rationale'].strip()
 if o['Owner Decision']=='Accept':assert r==r0, i
 if o['Owner Decision']=='Revise':assert r!=r0,i
 output.append(r)
 ann.append({'Question ID':i,'Course':r['Course'],'Original blind Bloom':a['Owner Bloom Label'],'Original blind Evidence':a['Owner Evidence'],'Original blind Rationale':a['Owner Rationale'],'Independent AI Bloom before owner':r0['Bloom Label'],'Final Bloom':r['Bloom Label'],'Final Evidence':r['Evidence'],'Final Rationale':r['Rationale'],'Owner Decision':o['Owner Decision'],'Owner Notes':note,'Annotation provenance':'Owner states they personally completed the blind form without viewing AI labels (2026-12-19); self-reported, not independently observed. Final decision made after comparison.','Question or context changed after blind annotation':str(r['Question']!=r0['Question'] or r['Question Context']!=r0['Question Context']),'Exposure rule':o['Exposure rule']})
assert len(special)==11
# All requested changes and audit data
write('real_questions_400_FINAL.csv',output,C)
write('owner_annotation_ledger.csv',ann)
write('final_revision_log.csv',revs)
write('source_clarification_log.csv',clar)
# Re-use detailed original source records for retained items; replacement records from previous audit ledger.
provold=idx(rows(ROOT/'phase3work/package/data/private/curation/2026-12-18/phase3/real_questions_400_provenance.csv'))
legacy=idx(rows(next((ROOT/'phase3work/legacy_sources').glob('*/source_reverification_ledger(1).csv'))))
rp=idx(zrows('revised_provenance_and_exposure.csv'));repl=idx(zrows('replacement_owner_review.csv'))
pp=[]
for r in output:
 i=r['Question ID'];p=rp[i]; old=provold.get(i,{})
 if not old:
  l=legacy[i]
  old={'question_pdf':pathlib.Path(l['Source Exam PDF']).name,'question_pdf_pages':l['Question PDF Page'],'answer_pdf':pathlib.Path(l['Answer PDF']).name,'answer_pdf_pages':l['Answer PDF Page'],'question_pdf_sha256':l['Source Exam SHA256'],'answer_pdf_sha256':l['Answer PDF SHA256'],'source_note':l['Evidence Note'],'source_status':'replacement freshly checked question and answer key in independent audit; historical ledger hashes inherited'}
 pp.append({**old,**p,'Question ID':i,'Final Group ID':r['Group ID'],'Final Group':r['Group ID'],'Owner content decision':fi[i]['Owner Decision'],'Owner notes':fi[i]['Owner Notes'],'Clarification':next((c['Reason / provenance'] for c in clar if c['Question ID']==i),''),'Final status':'owner accepted after implementation of instructions; private research content freeze only','Source verification this freeze':'No fresh PDF visual review; inherited prior audit and owner-provided notes.'})
write('final_provenance.csv',pp)
write('hold_and_replacement_log.csv',[{**r,'Owner Decision':'Accept','Owner Notes':'Owner explicitly accepted all four replacement proposals in chat before form completion.'} for r in zrows('hold_and_replacement_log.csv')])
write('historical_exposure_register.csv',[{'Question ID':r['Question ID'],'Course':r['Course'],'Group ID':r['Group ID'],'Exposure rule':fi[r['Question ID']]['Exposure rule'],'Split':''} for r in output])
write('duplicate_and_group_review.csv',zrows('duplicate_and_group_review.csv'))
# raw submissions copied unchanged; previous independent logs retained for audit
audit=P/'audit';audit.mkdir(exist_ok=True)
for src in [bf,ff]:shutil.copyfile(src,audit/src.name)
for n in ['review_manifest.json','independent_review_report.md','revision_log.csv','bloom_disagreement.csv','replacement_owner_review.csv','SHA256SUMS.txt']:
 (audit/('prior_'+n)).write_bytes(zb(n))
(audit/'owner_confirmation.md').write_text('2026-12-19 (Asia/Shanghai)\n- Owner explicitly approved all four replacements.\n- Owner confirmed the blind annotations were personally completed without looking at AI labels (self-report; not independently observed).\n- Owner chose to freeze the current 400-question content and retain the lack of Evaluate in the available real holdout pool; independent evaluation augmentation to be considered before formal splits.\n',encoding='utf8')
# Validate
assert len(output)==400 and len(idx(output))==400 and collections.Counter(r['Course'] for r in output)==dict.fromkeys(['DSA','COA','OS','CN'],100)
assert all(list(r)==C and r['Bloom Label'] in L and all(r[k].strip() for k in ['Question ID','Question','Source','Reference Answer','Group ID','Evidence','Rationale']) and all(not r[k] for k in ['Split','Answer Bloom','Answer Evidence','Alignment']) for r in output)
assert len({(' '.join(r['Question'].casefold().split()),' '.join(r['Question Context'].casefold().split())) for r in output})==400
assert not any(re.search(r'pending independent human adjudication|not human gold|not gold',r['Rationale'],re.I) for r in output)
group=collections.defaultdict(list)
for r in output:group[r['Group ID']].append(r)
assert all(len({fi[r['Question ID']]['Exposure rule'] for r in g})==1 for g in group.values())
for r in output:
 m=re.match(r'Q408-\d+-\w+-(\d+)',r['Question ID'])
 if int(m[1])<=40:
  assert sorted(re.findall(r'(?m)^\s*([A-D])[.)]\s*',r['Question']))==list('ABCD'),r['Question ID']
t=[r for r in output if fi[r['Question ID']]['Exposure rule']=='train_only'];u=[r for r in output if fi[r['Question ID']]['Exposure rule']!='train_only'];assert len(t)==190 and len(u)==210
sizes=[len(g) for g in group.values() if fi[g[0]['Question ID']]['Exposure rule']!='train_only']; states={(0,0)};target=200-len(t)
for n in sizes:states|={(a+n,b) for a,b in states if a+n<=target}|{(a,b+n) for a,b in states if b+n<=80}
assert (target,80) in states
blind=[bi[r['Question ID']]['Owner Bloom Label'] for r in output];ai=[basei[r['Question ID']]['Bloom Label'] for r in output];final=[r['Bloom Label'] for r in output]
matrix=confusion_matrix(blind,ai,labels=L)
write('annotation_agreement_confusion.csv',[{'Owner blind / Independent AI':k,**dict(zip(L,map(int,matrix[j])))} for j,k in enumerate(L)])
stats=dict(total=400,course=dict(collections.Counter(r['Course'] for r in output)),bloom=dict(collections.Counter(final)),bloom_train_only=dict(collections.Counter(r['Bloom Label'] for r in t)),bloom_unassigned=dict(collections.Counter(r['Bloom Label'] for r in u)),course_bloom={c:dict(collections.Counter(r['Bloom Label'] for r in output if r['Course']==c)) for c in ['DSA','COA','OS','CN']},group_count=len(group),train_only=len(t),unassigned=len(u),owner_decisions=dict(collections.Counter(r['Owner Decision'] for r in f)),blind_completed=len(b),blind_vs_independent_ai_agree=sum(x==y for x,y in zip(blind,ai)),blind_vs_independent_ai_kappa=float(cohen_kappa_score(blind,ai,labels=L)),blind_vs_final_agree=sum(x==y for x,y in zip(blind,final)),ai_vs_final_agree=sum(x==y for x,y in zip(ai,final)),changed_rows=len({r['Question ID'] for r in revs}),changed_fields=len(revs),changed_field_counts=dict(collections.Counter(r['Field'] for r in revs)),special_content_repairs=len(special),source_clarifications=len(clar),changed_question_context_post_blind=sum(x['Question or context changed after blind annotation']=='True' for x in ann),exact_duplicate_count=0,split_counts_feasible=True,formal_splits_assigned=0,source_pdf_fresh_checks_this_freeze=0,owner_attested_annotation_origin='personally completed blind, self-reported',holdout_evaluate=0,owner_accepted_evaluate_limitation=True)
(P/'freeze_manifest.json').write_text(json.dumps({'version':'real400-content-freeze-v1','freeze_date':'2026-12-19','content_frozen':True,'formal_split_frozen':False,'source_permission':'not verified; private research only','statistics':stats,'input_hashes':{x.name:fsha(x) for x in [bf,ff,archive]},'main_sha256':fsha(P/'real_questions_400_FINAL.csv')},ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(stats,ensure_ascii=False,indent=2))
