"""Conservative, reciprocal text matching. Never infer matching by row position."""
import re, json, subprocess
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from audit import REPORT, META, TMP, ROOT, dump, clean, writecsv
def pdf(d):
    return subprocess.check_output(['pdftotext','-layout',str(ROOT/d['path']),'-']).decode()
def blocks(text):
    pat=r'^[ \t]*Q\.[ \t]*(\d+)\.?(?!\d)(?![ \t]*[–—-][ \t]*Q)(?=[ \t\n]|$)[ \t]*'
    heads=list(re.finditer(pat,text.replace("\f","\n"),re.M))
    chunks={}
    for i,m in enumerate(heads):
        n=int(m[1]);assert n not in chunks
        body=text[m.end():heads[i+1].start() if i+1<len(heads) else len(text)]
        chunks[n]=(body,text[:m.start()].count('\f')+1)
    return chunks
def parse_key(raw,typ):
    if re.search(r'MTA|marks to all',raw,re.I):return {'kind':'marks_to_all'}
    if re.search(r'withdraw|cancel|drop',raw,re.I):return {'kind':'withdrawn'}
    alts=re.split(r'\s+or\s+',raw,flags=re.I)
    if typ=='NAT':
        vals=[re.fullmatch(r'(-?[\d.]+)\s+to\s+(-?[\d.]+)',v,re.I) for v in alts]
        if all(vals):return {'kind':'accepted_ranges','ranges':[[m[1],m[2]] for m in vals]}
    elif all(re.fullmatch(r'[A-D ,;]+',v) for v in alts):
        return {'kind':'accepted_choices','alternatives':[re.findall('[A-D]',v) for v in alts]}
    return {'kind':'manual_review'}
def keyrows(d):
    rows={}
    for page,t in enumerate(pdf(d).split('\f'),1):
        for line in t.splitlines():
            m=re.fullmatch(r'\s*(\d+)\s+(\d+)\s+(MCQ|MSQ|NAT)\s+([\w-]+)\s+(.+?)\s+([12])\s*',line)
            if not m:continue
            n,s,typ,sec,raw,marks=m.groups()
            assert int(n) not in rows
            rows[int(n)]=dict(session=int(s),type=typ,section=sec,official_key_raw=raw,answer=parse_key(raw,typ),marks=int(marks),key_page=page)
    return rows
def stem(body):
    return re.split(r'^[ \t]*\(A\)|Organizing Institute:|Organising Institute:',body,flags=re.M)[0]
def norm(x):
    return re.sub(r'\s+',' ',clean(x)).strip()
def compare():
    a=json.loads((TMP/'questions.json').read_text())
    docs=json.loads((META/'official-documents.json').read_text())
    out=[]; coverage=[]
    for year in range(2026,2021,-1):
        papers=[d for d in docs if d['year']==year and d['role']=='paper']
        keys=[d for d in docs if d['year']==year and d['role']=='key']
        for i,(paper,key) in enumerate(zip(papers,keys),1):
            label=f'Set {i}' if len(papers)>1 else 'Standard Set'
            qs=[q for q in a if q['exam']=='GATE' and q['branch']=='CS' and q['year']==year and q['set']==label]
            p=blocks(pdf(paper)); k=keyrows(key)
            assert set(p)==set(k)==set(range(1,66)),(year,label,set(range(1,66))-set(k))
            texts=[norm(stem(p[n][0])) for n in range(1,66)]+[norm(q['question_text']) for q in qs]
            mat=TfidfVectorizer(analyzer='char',ngram_range=(3,4)).fit_transform(texts)
            stem_scores=(mat[:65]@mat[65:].T).toarray()
            full=[norm(re.split(r'Organi[sz]ing Institute:',p[n][0])[0]) for n in range(1,66)]
            full += [norm(q['question_text']+' '+' '.join(q['options'] or [])) for q in qs]
            all_text=TfidfVectorizer(analyzer='char',ngram_range=(3,4)).fit_transform(full)
            import numpy as np
            score=np.maximum(stem_scores,(all_text[:65]@all_text[65:].T).toarray())
            for n,(body,page) in sorted(p.items()):
                s=score[n-1];j=int(s.argmax()); value=float(s[j]); margin=value-sorted(s)[-2]
                strong=value>=0.45 and margin>=0.14 and int(score[:,j].argmax())==n-1
                q=qs[j]
                item=dict(year=year,paper=f'CS{i}' if len(papers)>1 else 'CS',set_label=label,number=n,**k[n],paper_page=page,paper_url=paper['url'],paper_sha256=paper['sha256'],key_url=key['url'],key_sha256=key['sha256'],content_locator=f"{paper['path']}#page={page}",key_revision='downloaded organizer edition; supersession unassessed',review_status='official key transcribed; question reproduction unverified',archive_candidate=q['id'],similarity=round(value,3),candidate_status='strong text candidate' if strong else 'unresolved',issues=[])
                issues=item['issues']
                item['figure_cue']=bool(re.search(r'\b(figure|diagram|shown below|graph shown|following circuit)\b',body,re.I))
                if strong:
                    if q['original_question_number']!=f'Q{n}':issues.append('original_number_differs')
                    if q['question_type']!=item['type']:issues.append('type_differs')
                    if q['marks']!=item['marks']:issues.append('marks_differ')
                    if (q['subject']=='General Aptitude')!=(item['section']=='GA'):issues.append('GA_classification_differs')
                    if not q['correct_answer']:issues.append('archive_answer_empty')
                    elif item['answer']['kind']=='accepted_choices' and [q['correct_answer']] not in item['answer']['alternatives']:issues.append('key_label_differs_check_option_order')
                    if item['figure_cue'] and not q['image_assets']:issues.append('figure_asset_review')
                else:issues.append('compare_original_page_manually')
                out.append(item)
            these=out[-65:]
            coverage.append(dict(year=year,set=label,session=these[0]['session'],expected=len(k),archive_rows=len(qs),archive_GA=sum(q['subject']=='General Aptitude' for q in qs),expected_GA=sum(v['section']=='GA' for v in k.values()),strong_candidates=sum(x['candidate_status'].startswith('strong') for x in these),unresolved_official_numbers=' '.join(str(x['number']) for x in these if x['candidate_status']=='unresolved'),archive_number_gaps=' '.join(str(n) for n in range(1,66) if not any(q['original_question_number']==f'Q{n}' for q in qs)),missing_official_key_numbers='none',figure_review_numbers=' '.join(str(x['number']) for x in these if x['figure_cue']),confirmed_missing_diagrams='undetermined',status='official paper/key indexed; candidate matches require review'))
    dump(META/'official-questions.json',out)
    writecsv('reconciled-papers.csv',coverage)
if __name__=='__main__':compare()
