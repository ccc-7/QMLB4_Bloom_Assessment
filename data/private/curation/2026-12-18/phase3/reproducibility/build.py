import csv,json,hashlib,re,collections,glob,os,shutil,zipfile
from pathlib import Path
from exclusions import E
from supplement import S
ROOT=Path('.'); W=Path('phase3work'); P=Path('phase2work/package/data/private/curation/2026-12-18/phase2'); OUT=W/'package/data/private/curation/2026-12-18/phase3'; OUT.mkdir(parents=True,exist_ok=True)
L=next((W/'legacy_sources').iterdir()); oldfile=Path('upload/QMLB4_Integrated_Dataset_Candidate_1000(3).csv')
def read(p): return list(csv.DictReader(open(p,encoding='utf-8-sig',newline='')))
def write(name,rows,fields=None):
 if fields is None: fields=list(dict.fromkeys(k for r in rows for k in r))
 with open(OUT/name,'w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ix(rows,key='Question ID'):return {r[key]:r for r in rows}
def norm(s):return s.replace('\\n','\n').strip()
def stem(s):return re.split(r'(?m)^\s*A[.)]\s*',s,maxsplit=1)[0].strip()
oldall=read(oldfile); old=[r for r in oldall if r['Source']!='AI-generated']; new=read(P/'real_question_candidates_2009_2017.csv'); C=list(oldall[0]); assert len(C)==14
prior=ix(read(L/'source_reverification_ledger(1).csv')); audit=ix(read(L/'row_level_audit.csv')); hold=ix(read(L/'408_hold_resolution.csv')); legacyann=ix(read(L/'408_annotation_ledger.csv')); pp=ix(read(P/'real_question_provenance.csv'),'question_id')
inv=ix(read(Path('phase1/data/private/curation/2026-12-18/inventory/source_inventory.csv')),'filename')
pages={(r['filename'],r['pdf_page']):r['render_sha256'] for r in read('phase1/data/private/curation/2026-12-18/inventory/page_inventory.csv')}
for f,r in inv.items(): assert sha(Path('upload')/f)==r['sha256'], f
for line in (P/'SHA256SUMS.txt').read_text().splitlines():
 h,f=line.split('  ',1); assert sha(P/f)==h,f
supp=[]; sp={}
for s in S:
 qid=f"Q408-{s['year']}-{s['course']}-{s['number']}"; y=s['year']; g=s['group'] or f"G408-{y}-{s['number'][:3]}"
 r=dict.fromkeys(C,'');r.update({'Question ID':qid,'Course':s['course'],'Source':f"{y} 408 question paper, Question {s['number']}; original_language=zh; English translation/normalization",'Question':s['question'],'Question Context':s['context'],'Bloom Label':s['label'],'Evidence':s['question'],'Rationale':s['rationale'],'Reference Answer':s['answer'],'Group ID':g})
 supp.append(r);sp[qid]=s
allrows=old+new+supp; assert len(allrows)==468 and len(ix(allrows))==468
oldids=set(ix(old)); newids=set(ix(new)); selected=[r.copy() for r in allrows if r['Question ID'] not in E]; sel=ix(selected)
assert len(selected)==400 and len(E)==68 and set(E)<=set(ix(allrows))
assert collections.Counter(r['Course'] for r in selected)==dict(DSA=100,COA=100,OS=100,CN=100)
# source-parent and semantic grouping
parent={i:i for i in sel}
def find(x):
 while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
 return x
def union(a,b):parent[find(b)]=find(a)
groups=collections.defaultdict(list)
for r in selected:groups[r['Group ID']].append(r['Question ID'])
for g,ids in groups.items():
 for i in ids[1:]:union(ids[0],i)
pairrows=read(W/'similar_selected.csv')
merge_pairs={frozenset([a,b]):why for a,b,why in [
('Q408-2009-CN-038','Q408-2011-CN-040','TCP sequence / acknowledgement template'),
('Q408-2009-CN-038','Q408-2013-CN-039','TCP sequence / acknowledgement template'),
('Q408-2011-CN-040','Q408-2013-CN-039','TCP sequence / acknowledgement template'),
('Q408-2023-DSA-009','Q408-2018-DSA-009','linear probing hash table construction / search'),
('Q408-2014-CN-038','Q408-2015-CN-039','TCP send window / congestion window'),
('Q408-2019-DSA-002','Q408-2020-DSA-004','tree/forest binary-tree conversion and traversal'),
('Q408-2011-DSA-005','Q408-2012-DSA-003','reconstruction constraints given preorder and postorder'),
('Q408-2012-COA-019','Q408-2014-COA-019','multiplexed synchronous bus burst transfer'),
('Q408-2024-COA-020','Q408-2012-COA-019','multiplexed synchronous bus burst transfer'),
('Q408-2019-DSA-005','Q408-2025-DSA-042','AOE network critical-path timing'),
('Q408-2022-DSA-007','Q408-2019-DSA-005','AOE network critical-path timing')]}
dups=[]
for r in pairrows:
 a,b=r['id_a'],r['id_b'];why=merge_pairs.get(frozenset([a,b]))
 if why:union(a,b)
 dups.append(dict(id_a=a,id_b=b,similarity=r['similarity'],origin='phase3 selected stems',decision='merge_family' if why else 'retain_distinct',reason=why or 'Different source task, operative concept/constraints or generic wording; not same template.'))
for r in read(P/'duplicate_resolution_log.csv'):
 a,b=r['question_id'],r['matched_id']
 if a not in sel or b not in sel: decision='one_or_both_excluded'; why='See selection log.'
 elif find(a)==find(b):decision='same_group';why='Shared source parent or reviewed semantic family.'
 else:decision='retain_distinct';why='Distinct task/constraints after candidate comparison.'
 dups.append(dict(id_a=a,id_b=b,similarity=r['similarity'],origin='phase2 flagged pairs',decision=decision,reason=why))
clusters=collections.defaultdict(list)
for i in sel:clusters[find(i)].append(i)
pilot={i for i,p in pp.items() if p['batch_id']=='phase1'}
trainonly=set(); group_log=[]
for ids in clusters.values():
 gs=sorted(set(sel[i]['Group ID'] for i in ids))
 g=gs[0] if len(gs)==1 else 'G408-CLUSTER-'+hashlib.sha256('|'.join(gs).encode()).hexdigest()[:12]
 exposed=any(i in oldids or i in pilot for i in ids)
 if exposed:trainonly.update(ids)
 for i in ids:
  group_log.append({'Question ID':i,'Original Group ID':sel[i]['Group ID'],'Final Group ID':g,'Family merged':len(gs)>1,'Conservative Train-only':exposed});sel[i]['Group ID']=g
# Preserve historical and proposed values; no formal split and no answer-cognition labels.
inline={
'Q408-2021-COA-020':('Which item is not an I/O interface?', ['disk drive','printer adapter','network controller','programmable interrupt controller']),
'Q408-2021-COA-021':('An exception is detected during instruction execution, whereas an interrupt is detected after an instruction. Which event requires the faulting instruction to be restarted after its handler?', ['system call','page fault','DMA completion','printer out-of-paper']),
'Q408-2021-OS-030':('A directory contains file file1. Which operation is not required when deleting the file?', ['deleting a shortcut','releasing its FCB','freeing disk space','removing its directory entry']),
'Q408-2021-OS-032':('Which operation is performed through a system call?', ['page replacement','process scheduling','creating a process','generating a random integer']),
'Q408-2023-OS-024':('Which data structure is most suitable for an interrupt vector table?', ['array','queue','singly linked list','doubly linked list'])}
changes={
'Q408-2015-OS-026':('Understand','Distinguish process/thread properties by interpreting concepts rather than decomposing a specific system.'),
'Q408-2021-OS-031':('Apply','Apply the standard resource-allocation bound to the stated deadlock constraints.'),
'Q408-2016-DSA-007':('Remember','Recall the standard adjacency-list topological-sort complexity.'),
'Q408-2014-DSA-001':('Apply','Execute standard loop-count reasoning for the supplied code.'),
'Q408-2012-CN-040':('Understand','Map email protocol functions to stages of the email exchange.'),
'Q408-2016-CN-039':('Analyse','Diagnose reachability from the described network relationships and addressing constraints.')}
orig=ix(allrows); prov=[]; review=[]; hist=[]; edits=[]; labels=[]; errors=[]; option_checks=[]
for r in selected:
 i=r['Question ID']; before=orig[i]; o=prior.get(i,{}); aa=audit.get(i,{}); p=pp.get(i,{}); s=sp.get(i,{}); h=hold.get(i,{})
 cohort='legacy_2018_2025' if i in oldids else ('phase2_2009_2017' if i in newids else 'phase3_supplement')
 notes=[]
 for k in ['Question','Question Context','Reference Answer','Evidence','Rationale']:r[k]=norm(r[k])
 if r['Question Context']=='No additional shared context is required; the question is interpreted as a standalone assessment item.':
  r['Question Context']='';notes.append('remove standalone boilerplate')
 if i in inline:
  q,opts=inline[i];r['Question']=q+'\n'+'\n'.join(f'{a}. {v}' for a,v in zip('ABCD',opts));notes.append('format existing inline choices as A-D')
 n=int(i.split('-')[-1][:3]);mcq=n<=40
 key=''; answer_kind='translated solution / source-derived reference'
 if mcq:
  opts={m.group(1):m.group(2).strip() for m in re.finditer(r'(?ms)^\s*([A-D])[.)]\s*(.*?)(?=^\s*[A-D][.)]\s*|\Z)',r['Question'])}
  if set(opts)!=set('ABCD'):errors.append((i,'options',list(opts)))
  a=r['Reference Answer'];m=re.search(r'(?i)(?:answer key[^:]*:|question\s+\d+\s*:)\s*([A-D])\.?\s*$',a)
  key=p.get('answer_key','') or (m.group(1) if m else h.get('Official Answer Key',''))
  if m and opts.get(m.group(1)):
   r['Reference Answer']=m.group(1)+'. '+opts[m.group(1)];notes.append('expand inherited answer key using existing translated option');answer_kind='key + existing translated option'
  elif cohort=='phase2_2009_2017' and p.get('answer_extraction_scope','').lower().find('key')>=0:answer_kind=p['answer_extraction_scope']
  if m and key and key!=m.group(1):errors.append((i,'key_conflict',key,m.group(1)))
  if key and key not in opts:errors.append((i,'key_not_in_options',key))
  option_checks.append({'Question ID':i,'Option count':len(opts),'Source key where available':key,'Answer scope':answer_kind,'Check':'four options; key mapped where available'})
 if i in changes:
  r['Bloom Label'],r['Rationale']=changes[i];notes.append('candidate Bloom revised')
 r['Evidence']=r['Evidence'] if r['Evidence'] and (r['Evidence'] in r['Question'] or r['Evidence'] in r['Question Context']) else stem(r['Question'])
 if r['Bloom Label']!=before['Bloom Label']:labels.append({'Question ID':i,'Previous':before['Bloom Label'],'Proposed':r['Bloom Label'],'Rationale':r['Rationale']})
 for k in ['Split','Answer Bloom','Answer Evidence','Alignment']:r[k]=''
 hist.append({'Question ID':i,'Original Split':before['Split'],'Original Answer Bloom':before['Answer Bloom'],'Original Answer Evidence':before['Answer Evidence'],'Original Alignment':before['Alignment'],'Exposure rule':'train_only' if i in trainonly else 'not_formally_assigned','Exposure reason':'historical dataset membership' if i in oldids else 'phase1 pilot' if i in pilot else 'group family with exposed member' if i in trainonly else 'no documented pilot or previous model use; curation seen by assistant'})
 if notes or before['Evidence']!=r['Evidence'] or before['Question']!=r['Question']:edits.append({'Question ID':i,'Changes':'; '.join(notes+(['evidence exact excerpt'] if before['Evidence']!=r['Evidence'] else [])),'Original Question':before['Question'],'Original Context':before['Question Context'],'Original Reference Answer':before['Reference Answer'],'Original Evidence':before['Evidence'],'Original Rationale':before['Rationale']})
 if i in oldids:
  assert aa['Question Annotation Status']=='ready' and o['Current Overall Status']=='verified', (i,aa,o)
  src=dict(question_pdf=Path(o['Source Exam PDF']).name,question_pdf_pages=o['Question PDF Page'],answer_pdf=Path(o['Answer PDF']).name,answer_pdf_pages=o['Answer PDF Page'],question_pdf_sha256=o['Source Exam SHA256'],answer_pdf_sha256=o['Answer PDF SHA256'],source_status='inherited verified historical ledger; not freshly re-read PDF',source_note=o['Evidence Note']+' '+h.get('Source-Based Review Conclusion',''),question_type='MCQ' if mcq else 'constructed_response',original_chinese_question='',original_chinese_context='',source_answer_chinese='',answer_key=key,uncertainty='Historical translation and reference answer require owner review; Chinese original located in referenced PDF.',permission_status='unverified; private only')
 elif p:
  src={k:p.get(k,'') for k in ['question_pdf','question_pdf_pages','answer_pdf','answer_pdf_pages','question_pdf_sha256','answer_pdf_sha256','question_page_render_sha256','answer_page_render_sha256','original_chinese_question','original_chinese_context','source_answer_chinese','answer_key','question_type','uncertainty','permission_status']}
  src.update(source_status='phase1/2 visual extraction; not independent re-review',source_note=p['transcription_method']+'; '+p['answer_extraction_scope'])
 else:
  y=s['year'];qpdf=f'{y}.pdf';apdf=f'{y}-sol.pdf'
  src=dict(question_pdf=qpdf,question_pdf_pages=s['question_pages'],answer_pdf=apdf,answer_pdf_pages=s['answer_pages'],question_pdf_sha256=inv[qpdf]['sha256'],answer_pdf_sha256=inv[apdf]['sha256'],question_page_render_sha256=';'.join(pages[(qpdf,x)] for x in s['question_pages'].split(';')),answer_page_render_sha256=';'.join(pages[(apdf,x)] for x in s['answer_pages'].split(';')),source_status='phase3 visual transcription and translated/adapted answer; AI reviewed',source_note='Source diagrams/tables encoded as text; source answer summary not verbatim.',original_chinese_question=s['chinese_question'],original_chinese_context=s['chinese_context'],source_answer_chinese=s['chinese_answer_summary'],answer_key='',question_type='constructed_response',uncertainty=s['uncertainty'],permission_status='unverified; private only')
 pr={'Question ID':i,'Course':r['Course'],'Cohort':cohort,'Final Group ID':r['Group ID'],'Source Group ID':before['Group ID'],**src,'Answer representation':answer_kind,'Bloom status':'AI-assisted candidate; not independently human-labelled','Exposure rule':'train_only' if i in trainonly else 'unassigned'}
 prov.append(pr)
 priority='HIGH' if not mcq or s or (src.get('uncertainty') and cohort!='legacy_2018_2025') or i in changes or i in inline else 'STANDARD'
 review.append({**{k:r[k] for k in C[:9]},'Group ID':r['Group ID'],'Question PDF':src['question_pdf'],'Question PDF page':src['question_pdf_pages'],'Answer PDF':src['answer_pdf'],'Answer PDF page':src['answer_pdf_pages'],'Source review status':src['source_status'],'Uncertainty / note':src.get('uncertainty',''),'Review priority':priority,'Owner Decision (Accept/Revise/Hold)':'','Owner Notes':''})
 if not all(r[k] for k in ['Question ID','Question','Course','Source','Bloom Label','Evidence','Rationale','Reference Answer','Group ID']):errors.append((i,'empty_required'))
 if not (r['Evidence'] in r['Question'] or r['Evidence'] in r['Question Context']):errors.append((i,'evidence_not_literal'))
 if not all(src.get(k) for k in ['question_pdf','question_pdf_pages','answer_pdf','answer_pdf_pages','question_pdf_sha256','answer_pdf_sha256']):errors.append((i,'missing_provenance'))
print('errors',errors);assert not errors
order={c:i for i,c in enumerate(['DSA','COA','OS','CN'])}
def k(r):return order[r['Course']],r['Question ID']
selected.sort(key=k);review.sort(key=k);prov.sort(key=k)
assert len({re.sub(r'\s+',' ',r['Question']).casefold()+'|'+re.sub(r'\s+',' ',r['Question Context']).casefold() for r in selected})==400
assert len(trainonly)<=200
# feasibility only, no persisted split assignment
sizes=[len(ids) for ids in clusters.values() if not any(i in trainonly for i in ids)]
target=200-len(trainonly); states={(0,0)}
for n in sizes:states|={(a+n,b) for a,b in states if a+n<=target}|{(a,b+n) for a,b in states if b+n<=80}
assert (target,80) in states
write('real_questions_400_REVIEW_READY.csv',selected,C);write('review_400.csv',review);write('real_questions_400_provenance.csv',prov)
write('selection_log_468.csv',[{'Question ID':r['Question ID'],'Course':r['Course'],'Cohort':'legacy' if r['Question ID'] in oldids else 'phase2' if r['Question ID'] in newids else 'supplement','Decision':'reserve_excluded' if r['Question ID'] in E else 'selected_for_owner_review','Reason':E.get(r['Question ID'],'Retained for balanced course coverage, source traceability and cognitive-task diversity.')} for r in allrows])
write('reserve_68.csv',[{**r,'Exclusion reason':E[r['Question ID']]} for r in allrows if r['Question ID'] in E])
write('group_merge_log.csv',group_log);write('duplicate_review.csv',dups);write('historical_split_register.csv',hist);write('normalization_log.csv',edits);write('label_change_log.csv',labels);write('mcq_option_checks.csv',option_checks)
stats={'total':len(selected),'by_course':dict(collections.Counter(r['Course'] for r in selected)),'by_cohort':dict(collections.Counter(p['Cohort'] for p in prov)),'by_bloom':dict(collections.Counter(r['Bloom Label'] for r in selected)),'course_bloom':{c:dict(collections.Counter(r['Bloom Label'] for r in selected if r['Course']==c)) for c in order},'by_year':dict(sorted(collections.Counter(r['Question ID'].split('-')[1] for r in selected).items())),'mcq':len(option_checks),'constructed_response':400-len(option_checks),'groups':len(clusters),'merged_group_families':sum(1 for ids in clusters.values() if len({orig[i]['Group ID'] for i in ids})>1),'train_only':len(trainonly),'unassigned_other':400-len(trainonly),'split_200_80_120_group_feasible':True,'split_frozen':False,'cross_split_leakage':'not applicable until formal split; no actual assignments','mcq_answer_key_expansions':sum('expand inherited' in e['Changes'] for e in edits),'bloom_revisions':len(labels),'old_source_holds_selected':0,'new_pilot_retained':len(pilot&set(sel)),'source_rights':'unverified; private only','owner_review':'pending','human_gold_labels_added':0,'input_master_sha256':sha(oldfile),'phase2_candidate_sha256':sha(P/'real_question_candidates_2009_2017.csv'),'phase2_manifest_sha256':sha(P/'phase2_manifest.json'),'source_pdf_hashes_verified_2009_2017':18,'legacy_pdf_hashes':'inherited prior inventory; no fresh hash check this phase','source_reverification_ledger_sha256':sha(L/'source_reverification_ledger(1).csv'),'legacy_audit_sha256':sha(L/'row_level_audit.csv'),'exact_normalized_question_context_duplicates':0,'similarity_pairs_reviewed':len(pairrows),'phase2_flagged_pairs_revisited':len(dups)-len(pairrows)}
(OUT/'phase3_manifest.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(stats,ensure_ascii=False,indent=2))
