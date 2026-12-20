"""Validate reference banks and report exact normalized question duplicates."""
import json, re, unicodedata
from pathlib import Path
root = Path(__file__).resolve().parents[1]
def norm(s):
    return ' '.join(unicodedata.normalize('NFKC', s).split())
catalog=json.loads((root/'banks/catalog.json').read_text())['banks']
assert len(catalog)==len(set(catalog))
seen_ids=set()
seen_text=set()
counts={}
for n in catalog:
    b=json.loads((root/f'banks/reference-{n}.json').read_text())
    assert b['reference']==n and (root/b['source']).is_file(), n
    assert b['status'] in ('partial','complete')
    assert b['questions'], n
    counts[n]=len(b['questions'])
    for q in b['questions']:
        assert q['id'] not in seen_ids, q['id']
        seen_ids.add(q['id'])
        t=norm(q['question'])
        assert t not in seen_text, q['id']
        seen_text.add(t)
        assert len(q['options'])==4 and len(set(map(norm,q['options'])))==4, q['id']
        assert q['answer'] in q['options'] and q['explanation'].strip() and q['level'], q['id']
        assert isinstance(q['page'],int) and q['page']>0, q['id']
        if 'pdfPage' in q and b.get('pageConvention')=='printed':
            expected = q['page']//2 if n==23 else q['page']-110 if n==25 and q.get('source','').startswith('https://') and q['page']>=111 else q['page']+b.get('pdfOffset',1)
            assert q['pdfPage']==expected, q['id']
legacy={}
for name in ('evaluation','planning'):
    s=(root/f'{name}.html').read_text()
    m=re.search(r'const groups\s*=\s*',s)
    groups,_=json.JSONDecoder().raw_decode(s[m.end():])
    legacy[name]=sum(len(g['questions']) for g in groups)
print(json.dumps({'referenceCounts':counts,'legacyCounts':legacy,'total':sum(counts.values())+sum(legacy.values()),'referenceUniqueExact':len(seen_text)},ensure_ascii=False))
