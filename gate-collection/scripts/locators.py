"""Store document locators and catalogue counts only."""
from collect import *
def main():
    index='https://www.smartailabs.in/previous-year-papers/gate_cs/'
    pairs=links(index)
    rows=[]
    for n,(label,page) in enumerate(pairs[:-1]):
        if not label.startswith('GATE 20') or pairs[n+1][0]!='Official PDF':continue
        yr=int(label[5:9])
        if yr>2018:continue
        row=dict(year=yr,description=label,paper_index=page,paper_locator=pairs[n+1][1],key_locator=None)
        if 'official' in label.lower():
            try:
                for name,url in links(page):
                    if ('key' in name.lower() or 'key' in url.lower()) and ('archive.org' in url or '.pdf' in url.lower()):
                        row['key_locator']=url
            except Exception as e:row['lookup_error']=str(e)
        rows.append(row);dump(META/'historical-paper-key-leads.json',rows)
if __name__=='__main__':main()
