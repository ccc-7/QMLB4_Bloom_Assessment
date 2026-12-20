import csv,re,sys
sys.path.insert(0,'phase3work');from exclusions import E;from supplement import S
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
p='phase2work/package/data/private/curation/2026-12-18/phase2/'
d=[r for p in ['upload/QMLB4_Integrated_Dataset_Candidate_1000(3).csv',p+'real_question_candidates_2009_2017.csv'] for r in csv.DictReader(open(p,encoding='utf-8-sig')) if r['Source']!='AI-generated' and r['Question ID'] not in E]
d +=[{'Question ID':f"Q408-{s['year']}-{s['course']}-{s['number']}",'Course':s['course'],'Question':s['question'],'Question Context':s['context'],'Group ID':s['group'] or f"G408-{s['year']}-{s['number'][:3]}"} for s in S]
def stem(r):return re.split(r'\n\s*A[.)]\s+',r['Question'].replace('\\n','\n'),maxsplit=1)[0]
X=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5)).fit_transform([stem(r) for r in d]);scores=cosine_similarity(X)
out=[]
for i,a in enumerate(d):
 for j,b in enumerate(d[i+1:],i+1):
  if a['Course']==b['Course'] and a['Group ID']!=b['Group ID'] and scores[i,j]>=.55:
   out.append((a['Question ID'],b['Question ID'],round(scores[i,j],4),stem(a)[:170],stem(b)[:170]))
out.sort(key=lambda x:-x[2])
with open('phase3work/similar_selected.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['id_a','id_b','similarity','stem_a','stem_b']);w.writerows(out)
for i,x in enumerate(out,1):print(i,*x,sep=' | ')
print(len(out))
