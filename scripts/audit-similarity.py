"""Review candidates for semantic overlap using character n-grams. Requires scikit-learn."""
import json,re,unicodedata,heapq
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors
root=Path(__file__).resolve().parents[1]
def norm(s):
 s=unicodedata.normalize('NFKC',s).replace('ـ','')
 s=re.sub('[\u064b-\u065f\u0670]','',s)
 return re.sub(r'\s+',' ',s.translate(str.maketrans('أإآى','اااي'))).strip()
rows=[]
for n in json.loads((root/'banks/catalog.json').read_text())['banks']:
 b=json.loads((root/f'banks/reference-{n}.json').read_text())
 rows.extend((q['id'],q['question']) for q in b['questions'])
for name in ('evaluation','planning'):
 s=(root/f'{name}.html').read_text();m=re.search(r'const groups\s*=\s*',s)
 groups,_=json.JSONDecoder().raw_decode(s[m.end():])
 for gi,g in enumerate(groups):
  rows.extend((f'{name}-{gi+1}-{i+1}',q['q']) for i,q in enumerate(g['questions']))
v=TfidfVectorizer(analyzer='char',ngram_range=(3,5),min_df=1,dtype='float32').fit_transform([norm(q) for _,q in rows])
nn=NearestNeighbors(n_neighbors=5,metric='cosine',algorithm='brute').fit(v)
pairs={}
for i,(ds,js) in enumerate(zip(*nn.kneighbors(v))):
 for d,j in zip(ds,js):
  if i==j:continue
  a,b=sorted((i,int(j)))
  if 1-float(d)>=0.65:pairs[a,b]=round(1-float(d),3)
out=[{'similarity':v,'a':rows[a][0],'b':rows[b][0],'questionA':rows[a][1],'questionB':rows[b][1]} for (a,b),v in sorted(pairs.items(),key=lambda p:-p[1])]
print(json.dumps({'method':'character n-gram cosine; candidates require human review','records':len(rows),'threshold':0.65,'pairs':out},ensure_ascii=False,indent=2))
