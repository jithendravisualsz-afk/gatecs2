"""Preserve section-scoped numbering and multiple acceptable ranges in the 2020 combined PDF."""
from reconcile import *
def run():
    doc=next(d for d in json.loads((META/'official-documents.json').read_text()) if d['year']==2020)
    rows=[]
    for page,txt in enumerate(pdf(doc).split('\f'),1):
        lines=txt.splitlines()
        for i,line in enumerate(lines):
            m=re.fullmatch(r'\s*(\d+)\s+(6)\s+(NAT|MCQ)\s+(CS|GA)\s+(.*?)\s*([12])\s*',line)
            if not m:continue
            n,s,t,section,raw,mk=m.groups()
            if not raw:
                # CS21 wraps the answer above and below the row in Poppler layout.
                raw=(lines[i-1].strip()+' '+lines[i+1].strip()).strip()
            answer=parse_key(raw,t)
            assert answer['kind']!='manual_review',(n,raw)
            rows.append(dict(year=2020,paper='CS',session=int(s),section=section,printed_number=n,subpart=None,type=t,marks=int(mk),official_key_raw=raw,answer=answer,key_page=page,source=doc['url'],sha256=doc['sha256'],status='transcribed; independent review pending'))
    assert len({(r['section'],r['printed_number']) for r in rows})==len(rows)==65
    dump(META/'2020-section-keys.json',rows)
if __name__=='__main__':run()
