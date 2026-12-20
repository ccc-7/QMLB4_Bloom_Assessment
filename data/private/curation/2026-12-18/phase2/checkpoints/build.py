from pathlib import Path
import csv, io, zipfile, hashlib, json, collections, re, datetime
base=Path('phase2work'); R=base/'package/data/private/curation/2026-12-18/phase2'; R.mkdir(parents=True,exist_ok=True)
for x in ('extraction_batches','batch_quality_reports'): (R/x).mkdir(exist_ok=True)
z=zipfile.ZipFile('upload/QMLB4_Phase1_Private_Curation_2026-12-18(1).zip'); root='data/private/curation/2026-12-18/'
def readzip(n):return list(csv.DictReader(io.StringIO(z.read(root+n).decode('utf-8-sig'))))
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')))
def write(p,rows,fields=None):
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rows[0]));w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def md(p,s):p.write_text(s.strip()+'\n',encoding='utf-8')
inv=readzip('inventory/source_inventory.csv'); pi=readzip('inventory/page_inventory.csv')
hashes=dict((i['filename'],i['sha256']) for i in inv)
assert all(sha(Path('upload')/n)==h for n,h in hashes.items())
for line in z.read(root+'SHA256SUMS.txt').decode().splitlines():
 h,n=line.split('  ',1);assert hashlib.sha256(z.read(root+n)).hexdigest()==h
old=read(Path('upload/QMLB4_Integrated_Dataset_Candidate_1000(3).csv'));assert len(old)==1000
P=readzip('extraction/extraction_pilot_12.csv'); V=readzip('extraction/extraction_provenance.csv')
fields=list(P[0]); group_map={r['Group ID'] for r in P}
for r,v in zip(P,V):
 v['batch_id']='phase1'; v['answer_extraction_scope']='source explanation and key or constructed-response solution'; v['source_owner_confirmation']='not applicable'
 if r['Question ID']=='Q408-2017-COA-014':
  v['answer_extraction_scope']='technical correction, source explanation separately preserved'
  v['uncertainty']+=' | Phase 2 controller technical correction: repeated visits to earlier array elements establish temporal locality; consecutive indices establish spatial locality.'
  r['Reference Answer']='A. Both temporal and spatial locality. (Technical correction: the original key is A; the original explanation is preserved in the provenance ledger.) Temporal locality: repeated outer-loop iterations revisit earlier elements, e.g. a[0]. Spatial locality: the inner loop accesses adjacent array elements.'
 v['status']='candidate_pending_independent_review'
for i in inv:
 i['owner_confirmation']=''
 if i['filename_year']=='2011':
  i['status']='eligible_for_extraction_owner_confirmed';i['owner_confirmation']='2026-12-18: owner confirms 2011 paper; 2018 footer misprint. No independent third-party verification.'
 if i['filename_year']=='2016':
  i['status']='eligible_for_extraction_owner_confirmed';i['owner_confirmation']='2026-12-18: owner confirms correct, complete paper; no missing pages. No independent third-party verification.'
write(R/'source_inventory_reviewed.csv',inv)
by={(r['filename'],r['pdf_page']):r for r in pi}
# Answer grids visually transcribed from page 1; independent consistency check of selected keys against grid.
KEYS={}
def grid(y,s): KEYS[y]=s.replace(' ','')
grid(2009,'BCDBCBAD ABCDDCDC AADBDADD CACBAABA BBCADDCA')
grid(2017,'BCAB BDBA BBDCCADA CBADDBDC BDBDBDBB ADBADCAC')
grid(2010,'DCDCBACB BDADBBDA DBADADAC BADBBCCB CCDC BDAA')
grid(2011,'ABBCCDAC DABDABDA CDCCDCBA DBDDACBC ABBDDCCB')
extra=base/'answer_grids.json'
if extra.exists():KEYS.update({int(y):s.replace(' ','') for y,s in json.loads(extra.read_text()).items()})
oldids={r['Question ID'] for r in old}; oldgroups={r['Group ID'] for r in old}
def norm(s):return re.sub(r'\s+',' ',s.strip().lower())
allids=set(r['Question ID'] for r in P); normold={norm(r['Question']):r['Question ID'] for r in old}; normnow={norm(r['Question']):r['Question ID'] for r in P}
dups=[]; batchstats=[]
for f in sorted(base.glob('batch*.txt')):
 lines=f.read_text().splitlines(); assert len(lines)%5==0
 out=[]; vp=[]
 for i in range(0,len(lines),5):
  h,zh,en,zo,eo=lines[i:i+5]; y,c,n,qp,key,label,why=h.split('|');y=int(y);qno=int(n)
  assert len(KEYS[y])==40,(y,KEYS[y]); assert KEYS[y][qno-1]==key,(y,n,key,KEYS[y][qno-1])
  a=zo.split('|'); b=a if eo=='=' else eo.split('|');assert len(a)==len(b)==4,(f,n)
  qid=f'Q408-{y}-{c}-{n}'; g=f'G408-{y}-{n}'; assert qid not in allids and qid not in oldids and g not in oldgroups,(qid,g)
  qzh=zh+'\n'+'\n'.join(f'{k}. {v}' for k,v in zip('ABCD',a)); qen=en+'\n'+'\n'.join(f'{k}. {v}' for k,v in zip('ABCD',b));idx='ABCD'.index(key)
  row=dict(zip(fields,[qid,c,f'{y} 408 question paper, Question {n}; original_language=zh; English translation/normalization',qen,'',label,en,why,f'{key}. {b[idx]}','','','','',g]))
  note='Source answer key verified on PDF page 1; selected option translation only; source explanatory text not transcribed. Independent content/translation/label review pending.'
  context_en=context_zh=''
  if y==2016 and c=='CN' and 33<=qno<=40:
   g='G408-2016-CN-033-041'
   context_zh='题33—41共同拓扑图：R1—R2—R3构成三角形互连。R1接Internet（Web服务器S:130.18.10.1），R1在R1—R2链路地址201.1.3.9；R2端口L0连接R1，标有NAT；L1连接R3（R3侧201.1.3.1）；E0接201.1.1.0/24，DNS服务器201.1.1.1；R3旁网络201.1.2.0/25。R2的E1（192.168.3.254）连100Base-T交换机，交换机直接连H1（192.168.3.2）、H2（192.168.3.3）和100Base-T集线器；集线器连接H3（192.168.3.251）、H4（192.168.3.252）。R1—R3均为路由器；H1—H4默认DNS均为201.1.1.1。'
   context_en='Shared topology for Q33–41: routers R1, R2 and R3 are interconnected in a triangle. R1 connects to the Internet (web server S: 130.18.10.1); its address on the R1–R2 link is 201.1.3.9. R2 port L0 connects to R1 and is marked NAT; L1 connects to R3 (R3-side address 201.1.3.1). E0 connects to 201.1.1.0/24, with DNS server 201.1.1.1; network 201.1.2.0/25 is shown next to R3. R2 E1 (192.168.3.254) connects to a 100Base-T switch, which directly connects H1 (192.168.3.2), H2 (192.168.3.3) and a 100Base-T hub. The hub connects H3 (192.168.3.251) and H4 (192.168.3.252). All four hosts have default DNS server 201.1.1.1.'
   row['Group ID']=g;row['Question Context']=context_en
   note+=' Shared diagram transcribed as text from question PDF page 6; all Q33–41 must remain in the same group, including any future Q41 subitems.'
  if (y,qno) in {(2010,36),(2013,40)}: note+=' Historical protocol interpretation; do not treat as current standards; review for exclusion.'
  if (y,qno)==(2015,40): note+=' Historical exam assumes cookie indicates prior visit; option D is not universally guaranteed; review ambiguity.'
  if (y,qno)==(2013,34): note+=' Waveform represented in text; original visual and convention require review.'
  if y in (2011,2016): note+=' Source owner confirmation recorded in inventory.'
  v=dict(question_id=qid,group_id=g,year=y,original_question_number=n,course=c,question_pdf=f'{y}.pdf',question_pdf_pages=qp,answer_pdf=f'{y}-sol.pdf',answer_pdf_pages='1',original_chinese_question=qzh,original_chinese_context=context_zh,source_answer_chinese=f'{key}. {a[idx]} (答案表选项；选项文字来自题面)',answer_key=key,question_type='MCQ',transcription_method='AI visual reading of rendered PDF page; no Chinese OCR',status='candidate_pending_independent_review',uncertainty=note,annotation_status='AI-assisted candidate only; not human-labelled',development_exposed='no specific model/Prompt development use recorded',test_eligible='undecided; formal eligibility requires independent review',permission_status='private use only pending rights verification',question_pdf_sha256=hashes[f'{y}.pdf'],answer_pdf_sha256=hashes[f'{y}-sol.pdf'],question_page_render_sha256=';'.join(by[(f'{y}.pdf',p)]['render_sha256'] for p in qp.split(';')),answer_page_render_sha256=by[(f'{y}-sol.pdf','1')]['render_sha256'],batch_id=f.stem,answer_extraction_scope='source MCQ key and translated selected option only',source_owner_confirmation='owner confirmed' if y in (2011,2016) else 'not applicable')
  if norm(qen) in normold or norm(qen) in normnow:dups.append(dict(question_id=qid,matched_id=normold.get(norm(qen),normnow.get(norm(qen))),match_type='normalised exact full English question',status='review_required'))
  normnow[norm(qen)]=qid;allids.add(qid);out.append(row);vp.append(v)
 P+=out;V+=vp;write(R/'extraction_batches'/f'{f.stem}.csv',out);write(R/'extraction_batches'/f'{f.stem}_provenance.csv',vp)
 batchstats.append(dict(batch=f.stem,count=len(out),by_course=dict(collections.Counter(r['Course'] for r in out)),input_sha256=sha(f),key_consistency='pass',structure='pass'))
 md(R/'batch_quality_reports'/f'{f.stem}_report.md',f'# {f.stem}\n{len(out)} rows; exact 14 columns; all four options; key verified against manually transcribed source answer grid; original pages and file SHA-256 linked; all labels AI suggestions; no Split; reference answer key-only for MCQs. Independent human review and semantic duplicates pending.')
assert len(P)==len(V)
assert len({r['Question ID'] for r in P})==len(P)
assert all(r['Evidence'] in r['Question'] or r['Evidence'] in r['Question Context'] for r in P)
assert all(not r[x] for r in P for x in ['Split','Answer Bloom','Answer Evidence','Alignment'])
write(R/'real_question_candidates_2009_2017.csv',P);write(R/'real_question_provenance.csv',V)
write(R/'translation_review.csv',[dict(question_id=v['question_id'],status='AI visual transcription and translation; independent review pending',uncertainty=v['uncertainty']) for v in V])
write(R/'answer_mapping_review.csv',[dict(question_id=v['question_id'],answer_pdf=v['answer_pdf'],answer_pages=v['answer_pdf_pages'],answer_key=v['answer_key'],scope=v['answer_extraction_scope'],status='independent review pending') for v in V])
write(R/'bloom_candidate_review.csv',[dict(question_id=r['Question ID'],label=r['Bloom Label'],evidence=r['Evidence'],rationale=r['Rationale'],human_gold='no',status='pending independent review') for r in P])
write(R/'duplicate_candidates.csv',dups,['question_id','matched_id','match_type','status'])
write(R/'development_exposure_register.csv',[dict(group_id=g,exposure='phase1 development pilot',test_eligible='no',recommended_split='train candidate only') for g in sorted(group_map)])
stats=collections.Counter((r['Course'],r['Question ID'].split('-')[1],r['Bloom Label']) for r in P)
write(R/'course_year_bloom_statistics.csv',[dict(course=c,year=y,bloom=b,count=n) for (c,y,b),n in sorted(stats.items())])
count=collections.Counter(r['Course'] for r in P)
ck=dict(target=230,candidates=len(P),new_after_pilot=len(P)-12,course_counts=dict(count),batch_stats=batchstats,exact_text_duplicate_candidates=len(dups),human_gold=0,split_frozen=False,source_pdf_sha256_verified=18,source_phase1_file_hashes_verified=19,updated_at=datetime.datetime.now().isoformat(),status='in_progress' if len(P)<220 else 'candidate_extraction_target_met_pending_review')
(R/'phase2_checkpoint.json').write_text(json.dumps(ck,ensure_ascii=False,indent=2)+'\n')
print(ck)
