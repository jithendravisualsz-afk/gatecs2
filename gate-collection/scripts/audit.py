"""Audit a pinned snapshot. Outputs contain metadata and fingerprints, not third-party text."""
from collect import ROOT, META, TMP, COMMIT, dump
from collections import Counter, defaultdict
import json, re, html, hashlib, csv
from pathlib import Path
REPORT=ROOT/'reports'
def writecsv(name,rows):
    with (REPORT/name).open('w') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]))
        out.writeheader();out.writerows(rows)
def clean(text):
    return ' '.join(html.unescape(re.sub(r'<[^>]*>|\[/?latex\]',' ',text,flags=re.I)).casefold().split())
def digest(text):return hashlib.sha256(text.encode()).hexdigest()
def stats(rows):
    groups={(q['exam'],q['branch'],q['year'],q['set']) for q in rows}
    return dict(records=len(rows),paper_label_groups=len(groups),years=sorted({q['year'] for q in rows}),non_null_session_labels=sorted({q['session'] for q in rows if q['session']}),set_counts=Counter(q['set'] for q in rows),subjects=Counter(q['subject'] for q in rows),topic_labels=len({q['topic'] for q in rows}),qualified_topics=len({(q['subject'],q['chapter'],q['topic']) for q in rows}),types=Counter(q['question_type'] for q in rows),exam=Counter(q['exam'] for q in rows),answer_status=Counter(q['answer_status'] for q in rows))
def audit():
    a=json.loads((TMP/'questions.json').read_text())
    cs=[q for q in a if q['exam']=='GATE' and q['branch']=='CS']
    ids=Counter(q['id'] for q in a)
    stems=defaultdict(list); dup=defaultdict(list);flags=Counter(); rows=[]
    for q in a:
        stem=q['question_text']; options=q['options'] or []; material=stem+' '+' '.join(options)
        sig=digest(clean(stem)); stems[sig].append(q['id'])
        dup[(q['exam'],q['branch'],q['year'],q['set'],q['original_question_number'])].append(q['id'])
        tags=[]
        def check(test,label):
            if test: tags.append(label)
        check(ids[q['id']]>1,'duplicate_id')
        check(not q.get('official_paper_url'),'no_official_paper_locator')
        check(not q.get('official_key_url'),'no_official_key_locator')
        check(not str(q.get('correct_answer') or '').strip(),'empty_answer')
        check('.json.json' in (q.get('primary_source_url') or ''),'double_json_suffix')
        check(len(clean(stem))<25,'short_or_image_stem_review')
        check(q['question_type'] in ('MCQ','MSQ') and len(options)!=4,'option_count_review')
        check(any(not re.sub(r'^\s*\([A-D]\)\s*','',clean(o),flags=re.I) for o in options),'empty_text_option_review')
        check(material.count('[latex]')!=material.count('[/latex]') or '\ufffd' in material,'math_or_encoding_review')
        check(re.search(r'<img\b',material,re.I) and not q['image_assets'],'embedded_image_without_asset_inventory')
        check(re.search(r'\b(figure|diagram|circuit shown|graph shown)\b',material,re.I) and not re.search(r'<img\b',material,re.I) and not q['image_assets'],'figure_reference_no_image_review')
        check(re.search(r'\b(mock test|model paper|sample paper|model question)\b',str(q['verification_notes'])+' '+str(q['primary_source_url']),re.I), 'model_source_review')
        check(q['subject']=='Computer Science Core' or q['chapter']=='Core Concepts','broad_taxonomy_review')
        flags.update(tags)
        rows.append(dict(archive_id=q['id'],year=q['year'],set=q['set'],exam=q['exam'],branch=q['branch'],original_label=q['original_question_number'],subject=q['subject'],chapter=q['chapter'],topic=q['topic'],type=q['question_type'],marks=q['marks'],source=q.get('primary_source_url'),stem_hash=sig,image_references=re.findall(r'<img[^>]+src=["\']([^"\']+)',material,re.I),ordered_option_hashes=[digest(o) for o in options],upstream_status=q['answer_status'],issues=tags,status='unreviewed'))
    dump(META/'archive-records.json',rows)
    groups=[v for v in stems.values() if len(v)>1]
    dump(REPORT/'duplicate-candidates.json',dict(normalized_stem_groups=groups,identity_collisions=[v for v in dup.values() if len(v)>1],duplicate_ids=[k for k,v in ids.items() if v>1]))
    cache=[]
    for f in sorted((TMP/'cache').glob('*.json')):
        data=json.loads(f.read_text())
        cache.append(dict(file=f.name,count=len(data),sha256=digest(f.read_text()),kind='paper cache' if f.name.startswith('gate-cse-') else 'subject cache'))
    writecsv('cache-inventory.csv',cache)
    dump(REPORT/'archive-audit.json',dict(commit=COMMIT,source_sha256=digest((TMP/'questions.json').read_text()),all=stats(a),cs=stats(cs),flags=flags,duplicate_stem_groups=len(groups),duplicate_stem_rows=sum(map(len,groups)),duplicate_ids=sum(v-1 for v in ids.values()),identity_collision_groups=sum(len(v)>1 for v in dup.values()),cache_files=len(cache),upstream_json_files=len(list(TMP.rglob('*.json'))),missing_answers_by_type=Counter(q['question_type'] for q in a if not q['correct_answer'])))
if __name__=='__main__':audit()
