"""Separate edition-specific identity review, paper inventory and pending work."""
from reconcile import *
from audit import digest
import csv
def read(name):return json.loads((META/name).read_text())
def report():
    raw=json.loads((TMP/'questions.json').read_text())
    cs=[q for q in raw if q['exam']=='GATE' and q['branch']=='CS']
    records=read('official-questions.json')
    pilot=[];issues=[]
    # These low similarity pilot pairs were inspected side-by-side against the
    # numbered PDF block and pinned per-paper cache (math, code, tables, etc).
    inspected={(2026,'CS1'):{8,14,17,28,32,37,43,46,50,51,52,53,58},
               (2026,'CS2'):{15,19,27,35,39,41,48},
               (2025,'CS1'):{15,20,40,41,49,58},
               (2025,'CS2'):{3,8,11,12,14,30,42,44,51,52,60}}
    for r in records:
        if r['year']<2025:continue
        yr,p,n=r['year'],r['paper'],r['number']
        number=(n-11)%65+1
        aid=f'GATE-{yr}-CS-Set{p[-1]}-Q{number}'
        src=next((z for z in cs if z['id']==aid),None)
        manual=n in inspected[yr,p]
        if not manual:assert r['archive_candidate']==aid and r['candidate_status'].startswith('strong')
        cache=json.loads((TMP/f'cache/gate-cse-{yr}-set-{p[-1]}.json').read_text())
        c=next(z for z in cache if z['number']==number)
        if src:assert clean(src['question_text'])==clean(c['text'])
        flags=[]
        if not src:flags.append('missing_from_aggregate')
        else:
            if not src['correct_answer']: flags.append('blank_archive_answer')
            if src['question_type']!=r['type']: flags.append('type_differs')
            if src['marks']!=r['marks']:flags.append('marks_differ')
            if r['section']=='GA' and src['subject']!='General Aptitude':flags.append('GA_classification')
            if r['figure_cue'] or '<img' in str([src['question_text'],src['options']]):flags.append('review_figures_at_paper_page')
        pilot.append(dict(year=yr,paper=p,session=r['session'],section=r['section'],official_number=n,archive_id=aid if src else None,cache_file=f'cache/gate-cse-{yr}-set-{p[-1]}.json',cache_id=c['id'],cache_number=number,source_page=r['paper_page'],paper_url=r['paper_url'],key_url=r['key_url'],key_page=r['key_page'],official_key=r['official_key_raw'],type=r['type'],marks=r['marks'],identity_evidence='side-by-side identifier/stem comparison' if manual else 'reciprocal text candidate',issues=flags,status='transcription review pending'))
    dump(META/'pilot-crosswalk.json',pilot)
    counts={}
    for label,url in read('secondary-counts.json'):
        y=int(re.search(r'\d{4}',label)[0]);n=int(re.search(r'(\d+) questions',label)[1]);s=re.search(r'Set (\d+)',label)
        counts[y,'Set '+s[1] if s else 'Standard Set']=(n,url)
    docs=read('official-documents.json')+read('historical-documents.json')
    mapped=list(csv.DictReader((REPORT/'reconciled-papers.csv').open()))
    coverage=[]
    for y in range(2026,1982,-1):
        labels=sorted({s for yr,s in counts if yr==y}|{q['set'] for q in cs if q['year']==y}) or ['unknown' if y<1987 else 'Standard Set']
        for label in labels:
            rows=[q for q in cs if q['year']==y and q['set']==label]
            sec,secondary=counts.get((y,label),(None,'https://gateoverflow.in/previous-years'))
            r=next((q for q in mapped if int(q['year'])==y and q['set']==label),{})
            cache=TMP/('cache/gate-cse-'+str(y)+('-set-'+label[-1] if label.startswith('Set ') else '')+'.json')
            cached=json.loads(cache.read_text()) if cache.exists() else []
            numbers={q['original_question_number'] for q in rows}
            omitted=[str(q['number']) for q in cached if 'Q'+str(q['number']) not in numbers]
            evidence=[z for z in docs if z['year']==y and 'path' in z and z['role']!='syllabus']
            if r:
                evidence=[z for z in evidence if z['url'] in {v['paper_url'] for v in records if v['year']==y and v['set_label']==label}|{v['key_url'] for v in records if v['year']==y and v['set_label']==label}]
            known_missing={(2026,'Set 1'):'28',(2024,'Set 1'):'15',(2022,'Standard Set'):'13 38'}
            expected=int(r['expected']) if r else sec
            key_status='all 65 numbered key rows parsed' if r else ('official scan, section numbers restart' if y==2021 else 'embedded key located' if y in (2019,2020) else 'official key not established')
            coverage.append(dict(year=y,set=label,session=r.get('session') or ({'Set 1':5,'Set 2':6}.get(label) if y==2021 else 6 if y==2020 else None),expected=expected,count_basis='official key' if r else ('secondary catalogue; historical item counting may differ' if sec else 'unknown'),archive_rows=len(rows),raw_cache_rows=len(cached),archive_GA=sum(q['subject']=='General Aptitude' for q in rows),official_GA=r.get('expected_GA',''),confirmed_aggregate_missing_official_numbers=known_missing.get((y,label),'none identified' if y>=2025 else 'undetermined'),raw_cache_numbers_absent_in_aggregate=' '.join(omitted),missing_official_key_numbers=r.get('missing_official_key_numbers','undetermined'),key_status=key_status,figure_review_numbers=r.get('figure_review_numbers','undetermined'),missing_diagrams='undetermined; compare PDF figures and embedded refs',evidence=' | '.join(z['url'] for z in evidence),secondary_inventory=secondary,review='paper/key rows indexed' if r else 'historical reconciliation pending'))
    writecsv('coverage-by-year-session.csv',coverage)
    for r in records:
        if r['issues']:issues.append(dict(year=r['year'],paper=r['paper'],official_number=r['number'],page=r['paper_page'],candidate=r['archive_candidate'],issues=' | '.join(r['issues']),source=r['paper_url']))
    writecsv('manual-review.csv',issues)
if __name__=='__main__':report()
