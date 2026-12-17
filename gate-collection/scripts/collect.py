"""Retrieve the pinned GitHub snapshot for inspection, and officially linked documents.
Private upstream snapshot stays in temporary storage. Run from any directory.
"""
import hashlib, json, re, time, zipfile, io, tempfile
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote, quote
from urllib.robotparser import RobotFileParser
import requests
from bs4 import BeautifulSoup
ROOT = Path(__file__).resolve().parents[1]
META = ROOT/'metadata'
DOC = ROOT/'documents'
COMMIT='3f0f51038abd72319665c1b043c9965c2ee7943c'
REPO='mandalejayesh10-stack/gate-cse-pyq-archive'
BASE='https://gate2026.iitg.ac.in/'
TMP=Path(tempfile.gettempdir())/('gate-audit-'+COMMIT)
AGENT='GateOSResearch/1.0'
session=requests.Session()
session.headers['User-Agent']=AGENT
policies={}
def fetch(url):
    origin=urlsplit(url)
    host=origin.scheme+'://'+origin.netloc
    if host not in policies:
        r=session.get(host+'/robots.txt',timeout=30)
        p=RobotFileParser()
        if r.status_code in (404,410): p.parse([])
        elif r.ok: p.parse(r.text.splitlines())
        else: raise RuntimeError('robots unavailable '+str(r.status_code)+' '+host)
        policies[host]=p
    p=policies[host]
    if not p.can_fetch(AGENT,url): raise RuntimeError('disallowed '+url)
    time.sleep(max(1,p.crawl_delay(AGENT) or 0))
    r=session.get(url,timeout=60,allow_redirects=False)
    if r.is_redirect: return fetch(urljoin(url,r.headers['Location']))
    r.raise_for_status()
    return r
def dump(path,data): path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
def archive():
    TMP.mkdir(exist_ok=True)
    if not (TMP/'questions.json').exists():
        url='https://codeload.github.com/'+REPO+'/zip/'+COMMIT
        z=zipfile.ZipFile(io.BytesIO(fetch(url).content))
        for n in z.namelist():
            rel='/'.join(n.split('/')[1:])
            if rel.endswith(('.json','README.md')) and '..' not in Path(rel).parts:
                dest=TMP/rel
                dest.parent.mkdir(exist_ok=True,parents=True)
                dest.write_bytes(z.read(n))
def links(url):
    soup=BeautifulSoup(fetch(url).content,'html.parser')
    return [(a.get_text(' ',strip=True),urljoin(url,a['href'].replace('\\','/'))) for a in soup.select('a[href]')]
def main():
    archive()
    for page in ('QPs-answer-keys.html','download.html','exam-papers-and-syllabus.html'):
        rows=links(BASE+page)
        dump(META/(page+'.links.json'),rows)
        for label,url in rows:
            if re.search(r'Computer Science|^CS[- 12]*$|General Aptitude|bulk download',label,re.I): print(page,label,url,flush=True)
if __name__=='__main__': main()
