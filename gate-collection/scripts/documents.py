from collect import *
from datetime import datetime, timezone
def download():
    rows=[]
    for page in ('QPs-answer-keys.html','download.html','exam-papers-and-syllabus.html'):
        for label,url in json.loads((META/(page+'.links.json')).read_text()):
            if not (re.search(r'Computer Science|^CS[- 12]*$|General Aptitude',label,re.I) and '.pdf' in url): continue
            if any(x['url']==url for x in rows): continue
            fn=url.split('/')[-1]
            year=re.search(r'20(?:19|2[0-6])',url.split('/doc/')[1])
            year=int(year[0]) if year else 2026
            role='syllabus' if 'syllabus' in url.lower() else ('key' if 'key' in url.lower() else 'paper')
            id=f'{year}-{role}-{fn}'
            row=dict(id=id,label=label,url=url,index=BASE+page,year=year,role=role)
            try:
                dest=DOC/id
                if not dest.exists():
                    r=fetch(url)
                    if not r.content.startswith(b'%PDF'): raise ValueError('not PDF')
                    dest.write_bytes(r.content)
                data=dest.read_bytes()
                row.update(path=str(dest.relative_to(ROOT)),bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),observed=datetime.fromtimestamp(dest.stat().st_mtime,timezone.utc).isoformat())
            except Exception as e: row['error']=str(e)
            print(id,row.get('error','ok'),flush=True)
            rows.append(row)
            dump(META/'official-documents.json',rows)
if __name__=='__main__': download()
