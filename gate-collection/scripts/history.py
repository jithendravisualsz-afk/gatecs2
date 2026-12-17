"""Resolve historical organizer downloads using the published IISc archive naming pattern."""
from collect import *
from datetime import datetime, timezone
def main():
    records=[]
    for year in range(2018,2006,-1):
        url=f'https://gate2024.iisc.ac.in/wp-content/uploads/{year}/cs_{year}.pdf'
        dest=DOC/f'{year}-paper-cs_{year}.pdf'
        row=dict(year=year,role='paper',url=url,index='https://gate2026.iitg.ac.in/download.html',discovery='IISc archive URL pattern; validated by download; bulk index at IITG')
        try:
            if not dest.exists():
                r=fetch(url)
                if not r.content.startswith(b'%PDF'):raise ValueError('not PDF')
                dest.write_bytes(r.content)
            data=dest.read_bytes()
            row.update(path=str(dest.relative_to(ROOT)),id=dest.name,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),observed=datetime.fromtimestamp(dest.stat().st_mtime,timezone.utc).isoformat())
        except Exception as e: row['error']=str(e)
        records.append(row)
        dump(META/'historical-documents.json',records)
        print(year,row.get('error','ok'),flush=True)
if __name__=='__main__':main()
