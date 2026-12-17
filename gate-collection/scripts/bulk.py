from collect import *
URL='https://drive.google.com/file/d/1popAHO-cX69oQEx_tD0wZXL1tTrBljeO/view'
def main():
    url='https://drive.usercontent.google.com/download?id=1popAHO-cX69oQEx_tD0wZXL1tTrBljeO&export=download'
    r=fetch(url)
    if not r.content.startswith(b'PK'):raise RuntimeError('Download requires further interaction; stop')
    z=zipfile.ZipFile(io.BytesIO(r.content))
    rows=[]
    for n in z.namelist():
        if not n.lower().endswith('.pdf') or n.startswith('__MACOSX'):continue
        data=z.read(n);yr=re.search(r'20(?:0[7-9]|1\d|2[0-5])',n)
        row=dict(member=n,year=int(yr[0]) if yr else None,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),url=URL)
        if row['year'] and row['year']<2019:
            dest=DOC/('bulk-'+str(row['year'])+'-'+Path(n).name)
            dest.write_bytes(data);row['path']=str(dest.relative_to(ROOT))
        rows.append(row)
    dump(META/'official-bulk.json',rows)
    print([(r['member'],r['year']) for r in rows])
if __name__=='__main__':main()
