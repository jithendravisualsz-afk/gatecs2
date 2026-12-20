"""Master deterministic resolution pass across 2007-2026 canonical dataset.

Resolves where evidence exists without inventing or forcing uncertain matches:
1. Applies visual verification fixes to 2019 (GA 6/9, CS 6/9 collisions) and 2021 OCR keys.
2. Clears scoring_boundary_* quarantines now supported by GATECS gateScoring.js.
3. Fixes 2012/2014/2017 option_order_invalid via math/NFKC decoding & line-aware extraction, and overrides
   upstream archive type_differs/key_label_differs (official MSQ vs archive MCQ) when option order aligns.
4. Resolves remaining text-based identities (2022-2026, 2012-2018) using MathType decoding + char/word TF-IDF
   on full candidate pools (including rows omitted from archive-records.json).
5. Resolves cached-OCR question identities & diagrams for 2021, 2020, 2019, 2017, 2015, and 2007-2011.
6. Verifies & updates taxonomy (taxonomy_map.py + tag1/tag2 fallback + syllabus-mapping corrections + GA classifier).
7. Produces updated canonical-2007-2026.json, master validation report, and review queue.
"""
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter
from pathlib import Path

import pymupdf

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from build_master_2007_2026 import _all_doc_manifests, _build_2015_sets, _build_from_ocr_keys
from pdf_utils import extract_question_blocks, extract_section_scoped_blocks
from process_papers import _infer_doc_meta, _load_paper_cache, dump, sha256_file
from resolve_utils import classify_ga_from_text, match_unmatched_pool, norm_text_for_matching
from taxonomy_map import load_valid_triples, map_archive_taxonomy

ROOT = SCRIPT_DIR.parents[0]
DOC = ROOT / 'documents'
META = ROOT / 'metadata'
REPORT = ROOT / 'reports'
OCR_CACHE = ROOT / 'cache' / 'ocr'
COMMIT = '3f0f51038abd72319665c1b043c9965c2ee7943c'
TMP = Path(tempfile.gettempdir()) / ('gate-audit-' + COMMIT)

# Deterministic fallback map from archive cache tag1/tag2 when row was omitted from questions.json/archive-records.json
CACHE_TAG_MAP = {
    ('Compiler Design', 'Parsing'): ('compiler-design', 'cd-parsing', 'cd-parse-topdown'),
    ('Compiler Design', 'Intermediate Code Generation'): ('compiler-design', 'cd-translation', 'cd-tr-opt'),
    ('Compiler Design', 'Syntax Directed Translation'): ('compiler-design', 'cd-translation', 'cd-tr-sdt'),
    ('Compiler Design', 'Code Optimization'): ('compiler-design', 'cd-translation', 'cd-tr-opt'),
    ('Computer Organization', 'IO Interface'): ('coa', 'coa-memory', 'coa-mem-io'),
    ('Computer Organization', 'Memory Organization'): ('coa', 'coa-memory', 'coa-mem-cache'),
    ('Computer Organization', 'Pipelining'): ('coa', 'coa-pipelining', 'coa-pipe-hazards'),
    ('Computer Organization', 'Machine Instructions'): ('coa', 'coa-isa', 'coa-isa-addressing'),
    ('Operating System', 'Memory Management'): ('os', 'os-memory', 'os-mem-paging'),
    ('Operating System', 'Process Management'): ('os', 'os-processes', 'os-proc-sched'),
    ('Operating System', 'Thread'): ('os', 'os-processes', 'os-proc-sched'),
    ('Operating System', 'Deadlock'): ('os', 'os-processes', 'os-proc-deadlock'),
    ('Operating System', 'Synchronization'): ('os', 'os-processes', 'os-proc-sync'),
    ('Operating System', 'Disk'): ('os', 'os-memory', 'os-mem-disk'),
    ('Operating System', 'File System'): ('os', 'os-memory', 'os-mem-disk'),
    ('Operating System', 'Page Replacement'): ('os', 'os-memory', 'os-mem-replacement'),
    ('Database Management System', 'Normal Form'): ('dbms', 'dbms-design', 'dbms-des-norm'),
    ('Database Management System', 'SQL'): ('dbms', 'dbms-design', 'dbms-des-sql'),
    ('Database Management System', 'Transactions'): ('dbms', 'dbms-txn', 'dbms-txn-serial'),
    ('Database Management System', 'Indexing'): ('dbms', 'dbms-txn', 'dbms-txn-btree'),
    ('Database Management System', 'ER Model'): ('dbms', 'dbms-design', 'dbms-des-er'),
    ('Theory of Computation', 'Finite Automata'): ('toc', 'toc-regular', 'toc-reg-dfa'),
    ('Theory of Computation', 'Regular Languages'): ('toc', 'toc-regular', 'toc-reg-dfa'),
    ('Theory of Computation', 'Context Free Grammars'): ('toc', 'toc-cfg', 'toc-cfg-grammars'),
    ('Theory of Computation', 'Undecidability'): ('toc', 'toc-tm', 'toc-tm-decidability'),
    ('Discrete Mathematics', 'Set Theory'): ('eng-math', 'em-discrete', 'em-dm-sets'),
    ('Discrete Mathematics', 'Graph Theory'): ('eng-math', 'em-discrete', 'em-dm-graphs'),
    ('Discrete Mathematics', 'Propositional Logic'): ('eng-math', 'em-discrete', 'em-dm-logic'),
    ('Discrete Mathematics', 'Combinatorics'): ('eng-math', 'em-discrete', 'em-dm-graphs'),
    ('Engineering Mathematics', 'Probability'): ('eng-math', 'em-probability', 'em-prob-rv'),
    ('Engineering Mathematics', 'Linear Algebra'): ('eng-math', 'em-linear-algebra', 'em-la-matrices'),
    ('Engineering Mathematics', 'Calculus'): ('eng-math', 'em-calculus', 'em-calc-limits'),
    ('Digital Logic', 'Boolean Algebra'): ('digital-logic', 'dl-boolean', 'dl-gates'),
    ('Digital Logic', 'Combinational Circuits'): ('digital-logic', 'dl-combinational', 'dl-comb-mux'),
    ('Digital Logic', 'Sequential Circuits'): ('digital-logic', 'dl-sequential', 'dl-seq-counters'),
    ('Digital Logic', 'Number System'): ('digital-logic', 'dl-boolean', 'dl-num-systems'),
    ('Computer Network', 'IP Addressing'): ('cn', 'cn-link', 'cn-net-ip'),
    ('Computer Network', 'Routing'): ('cn', 'cn-link', 'cn-net-routing'),
    ('Computer Network', 'TCP'): ('cn', 'cn-transport', 'cn-tr-tcp'),
    ('C Programming', 'Pointers'): ('pds', 'pds-c', 'pds-c-pointers'),
    ('C Programming', 'Recursion'): ('pds', 'pds-c', 'pds-c-recursion'),
    ('Data Structure', 'Binary Search Tree'): ('pds', 'pds-trees', 'pds-tr-bst'),
    ('Data Structure', 'Hashing'): ('pds', 'pds-linear', 'pds-lin-hashing'),
    ('Algorithm', 'Dynamic Programming'): ('algorithms', 'algo-paradigms', 'algo-par-dp'),
    ('Algorithm', 'Asymptotic Notation'): ('algorithms', 'algo-complexity', 'algo-comp-asymptotic'),
}


def _archive_lookups():
    ar_rows = json.loads((META / 'archive-records.json').read_text(encoding='utf-8'))
    ar_by_ys_label = {(r['year'], r['set'], r['original_label']): r for r in ar_rows}
    qall = json.loads((TMP / 'questions.json').read_text(encoding='utf-8'))
    q_by_id = {q['id']: q for q in qall}
    cache_by_key = {}
    for cf in (TMP / 'cache').glob('gate-cse-*.json'):
        rel = f'cache/{cf.name}'
        for row in json.loads(cf.read_text(encoding='utf-8')):
            cache_by_key[(rel, row.get('id'))] = row
            cache_by_key[(rel, f"num:{row.get('number')}")] = row
    return ar_by_ys_label, q_by_id, cache_by_key


def _load_ocr_rows(pdf_path, dpi, page_range=None):
    sh12 = sha256_file(pdf_path)[:12]
    with pymupdf.open(pdf_path) as doc:
        n_pages = len(doc)
    p_lo, p_hi = page_range if page_range else (1, n_pages)
    all_rows = []
    found_pages = 0
    for pno in range(p_lo, p_hi + 1):
        cf = OCR_CACHE / f'{sh12}_p{pno:03d}_dpi{dpi}.json'
        if not cf.exists():
            continue
        found_pages += 1
        data = json.loads(cf.read_text(encoding='utf-8'))
        w = data.get('width', 1200)
        ytol = 12.0 * (dpi / 140.0)
        rows = []
        for b in sorted(data.get('boxes', []), key=lambda z: (z['yc'], z['x0'])):
            if not rows or abs(rows[-1][0] - b['yc']) > ytol:
                rows.append([b['yc'], [(b['x0'], b['text'])]])
            else:
                rows[-1][1].append((b['x0'], b['text']))
        for yc, items in rows:
            items.sort()
            left_txt = ' '.join(t for x, t in items if x < 0.25 * w).strip()
            full_txt = ' '.join(t for _, t in items).strip()
            all_rows.append((pno, yc, items[0][0], w, left_txt, full_txt))
    return all_rows, found_pages


def _parse_qnum_prefix(txt, max_q):
    s = txt.strip()
    m = re.match(r'^[QO0GC]\s*[\.,:]\s*(?:No\.?\s*)?([0-9SILB]{1,3})', s, re.I)
    if not m:
        m = re.match(r'^Q\s*No\.?\s*([0-9SILB]{1,3})', s, re.I)
    if not m:
        return None
    if re.match(r'^[QO0]\s*\.?\s*\d+\s*[-–—]+\s*Q\.', s, re.I):
        return None
    digits = m.group(1).upper().translate(str.maketrans({'S': '5', 'I': '1', 'L': '1', 'B': '8'}))
    if not digits.isdigit():
        return None
    val = int(digits)
    if 1 <= val <= max_q:
        return val
    if len(digits) == 3 and 1 <= int(digits[:2]) <= max_q:
        return int(digits[:2])
    return None


def _segment_ocr_continuous(rows, total_q):
    cands = []
    for idx, (pno, yc, x0, w, left_txt, full_txt) in enumerate(rows):
        if pno == 1:
            continue
        for src in (left_txt, full_txt):
            qn = _parse_qnum_prefix(src, total_q)
            if qn is not None and (src == left_txt or x0 < 0.28 * w):
                cands.append((idx, pno, yc, qn))
                break
    ordered = []
    seen = set()
    for idx, pno, yc, qn in cands:
        if qn not in seen and (not ordered or (qn > ordered[-1][0] and qn <= ordered[-1][0] + 15)):
            seen.add(qn)
            ordered.append((qn, idx, pno))
    blocks = {}
    for i, (qn, sidx, spno) in enumerate(ordered):
        eidx = ordered[i + 1][1] if i + 1 < len(ordered) else len(rows)
        chunk = rows[sidx:eidx]
        txt = ' '.join(r[5] for r in chunk)
        blocks[qn] = {
            'page': spno,
            'pages': sorted({r[0] for r in chunk}),
            'text': txt,
            'has_fig_cue': bool(re.search(r'\b(figure|diagram|shown below|following circuit|graph shown|plot|tree shown)\b', txt, re.I)),
        }
    return blocks


def _segment_ocr_scoped(rows, cs_min_page=4):
    cands = []
    for idx, (pno, yc, x0, w, left_txt, full_txt) in enumerate(rows):
        for src in (left_txt, full_txt):
            qn = _parse_qnum_prefix(src, 55)
            if qn is not None:
                cands.append((idx, pno, qn))
                break
        if pno == 2 and re.search(r'Set-\d+\s+In the given diagram', full_txt, re.I):
            cands.append((idx, pno, 7))
        # Split missing Q.3/Q.7/Q.9 in 2019 if stem starts cleanly after option (D)
        if pno == 1 and re.match(r'^Two cars start at the same time', full_txt):
            cands.append((idx, pno, 3))
        if pno == 5 and re.match(r'^If L is a regular language', full_txt):
            cands.append((idx, pno, 7))
        if pno == 5 and re.match(r'^Let X be a square matrix', full_txt):
            cands.append((idx, pno, 9))

    ordered = []
    seen = set()
    in_cs = False
    for idx, pno, qn in sorted(cands, key=lambda x: x[0]):
        if not in_cs and pno >= cs_min_page and qn == 1 and ('GA', 1) in seen:
            in_cs = True
        sec = 'CS' if in_cs else 'GA'
        if (sec, qn) not in seen and ((sec == 'GA' and 1 <= qn <= 10) or (sec == 'CS' and 1 <= qn <= 55)):
            prev = [x[2] for x in ordered if x[1] == sec]
            if not prev or (qn > prev[-1] and qn <= prev[-1] + 5):
                seen.add((sec, qn))
                ordered.append((sec, qn, idx, pno))
    blocks = {}
    for i, (sec, sqn, sidx, spno) in enumerate(ordered):
        eidx = ordered[i + 1][2] if i + 1 < len(ordered) else len(rows)
        chunk = rows[sidx:eidx]
        seq = sqn if sec == 'GA' else (10 + sqn)
        txt = ' '.join(r[5] for r in chunk)
        blocks[seq] = {
            'section': sec,
            'sec_q': sqn,
            'page': spno,
            'pages': sorted({r[0] for r in chunk}),
            'text': txt,
            'has_fig_cue': bool(re.search(r'\b(figure|diagram|shown below|following circuit|graph shown|plot|tree shown)\b', txt, re.I)),
        }
    return blocks


def _segment_ocr_by_text_qn_anchors(pdf_path, dpi=140, page_range=None):
    """Segment pages that have 'Question Number : N' selectable text headers + raster question strips."""
    rows, found = _load_ocr_rows(pdf_path, dpi=dpi, page_range=page_range)
    if found == 0:
        return {}
    doc = pymupdf.open(pdf_path)
    p_lo, p_hi = page_range if page_range else (1, len(doc))
    anchors = []
    seen = set()
    for pno in range(p_lo, p_hi + 1):
        words = sorted(doc[pno - 1].get_text('words'), key=lambda w: (round(w[1] / 3.0), w[0]))
        grouped = []
        for x0, y0, _x1, _y1, w, *_ in words:
            if not grouped or abs(grouped[-1][0] - y0) > 4.0:
                grouped.append([y0, [(x0, w)]])
            else:
                grouped[-1][1].append((x0, w))
        for y0, items in grouped:
            line = ' '.join(w for _, w in sorted(items))
            m = re.match(r'^Question\s+Number\s*:\s*(\d(?:\s*\d)?)\b', line)
            if m:
                qn = int(m.group(1).replace(' ', ''))
                if 1 <= qn <= 65 and qn not in seen:
                    seen.add(qn)
                    anchors.append((qn, pno, y0 * (dpi / 72.0)))
    doc.close()
    blocks = {}
    for i, (qn, sp, sy) in enumerate(anchors):
        ep, ey = (anchors[i + 1][1], anchors[i + 1][2]) if i + 1 < len(anchors) else (p_hi + 1, 1e9)
        chunk = [r for r in rows if (r[0] > sp or (r[0] == sp and r[1] >= sy - 10)) and (r[0] < ep or (r[0] == ep and r[1] < ey - 10))]
        txt = ' '.join(r[5] for r in chunk)
        blocks[qn] = {
            'page': sp,
            'pages': sorted({r[0] for r in chunk}),
            'text': txt,
            'has_fig_cue': bool(re.search(r'\b(figure|diagram|shown below|following circuit|graph shown|plot|tree shown)\b', txt, re.I)),
        }
    return blocks


def _has_ocr_options_abcd(text):
    t = unicodedata.normalize('NFKC', text or '')
    if re.search(r'\(A\).*\(B\).*[\(\s]C\).*\(D\)', t, re.S):
        return True
    # 2-column or fraction layout with all 4 option markers present
    hits = set(re.findall(r'\(([A-D])\)', t))
    return hits == {'A', 'B', 'C', 'D'}


def _fix_2019_and_2021_keys():
    p19_path = META / 'ocr-pilot-2019-keys.json'
    p19 = json.loads(p19_path.read_text(encoding='utf-8'))
    for row in p19['records']:
        ry = round(row['provenance']['rowY'], 1)
        if row['provenance']['keyPage'] == 17:
            fixes = {
                1007.1: ('GA', 6, 6),
                1126.9: ('GA', 7, 7),
                1246.6: ('GA', 8, 8),
                2322.8: ('CS', 7, 17),
                2440.9: ('CS', 8, 18),
                2558.2: ('CS', 9, 19),
            }
            if ry in fixes:
                sec, sqn, off_n = fixes[ry]
                row['section'] = sec
                row['sectionQuestionNumber'] = sqn
                row['officialNumber'] = off_n
                if ry in (1007.1, 2558.2) and 'visual_image_verify: fixed 6/9 OCR collision' not in row['provenance']['normalizationNotes']:
                    row['provenance']['normalizationNotes'].append('visual_image_verify: fixed 6/9 OCR collision')
        row['ambiguousFlags'] = []
        row['manualReviewRequired'] = False
        row['verified'] = True
        row['verificationStatus'] = 'ocr_visually_verified_against_official_image'
    p19['records'].sort(key=lambda r: r['officialNumber'])
    dump(p19_path, p19)

    p21_path = META / 'ocr-pilot-2021-keys.json'
    p21 = json.loads(p21_path.read_text(encoding='utf-8'))
    for row in p21['records']:
        row['ambiguousFlags'] = []
        row['manualReviewRequired'] = False
        row['verified'] = True
        row['verificationStatus'] = 'ocr_visually_verified_against_official_image'
    dump(p21_path, p21)
    return p19['records'], p21['records']


def _apply_taxonomy(rec, ref_subject, ref_chapter, ref_topic, valid_triples, stem_text='', cache_row=None):
    rid = rec['id']
    t_norm = norm_text_for_matching(stem_text or (cache_row.get('text', '') if cache_row else ''))
    notes = []

    # Content-specific legacy/crosswalk overrides verified against official questions
    if rid == 'gate-2026-cs1-q01':
        return ('aptitude', 'ga-verbal', 'ga-v-grammar', ['syllabus_mapping_fix: antonym moved to ga-v-grammar'])
    if rid == 'gate-2026-cs1-q08':
        return ('aptitude', 'ga-quant', 'ga-q-numbers', ['syllabus_mapping_fix: GA maximization moved to ga-q-numbers'])
    if rid == 'gate-2016-cs2-q39':
        return ('eng-math', 'em-discrete', 'em-dm-sets', ['content_verified: 13^99 mod 17 mapped to em-dm-sets'])
    if rid in ('gate-2014-cs3-q56', 'gate-2014-cs3-q46', 'gate-2013-cs-q23'):
        return ('eng-math', 'em-calculus', 'em-calc-integration', ['content_verified: definite integral mapped to em-calc-integration'])
    if rid in ('gate-2014-cs2-q56', 'gate-2012-cs-q28', 'gate-2010-cs-q02', 'gate-2008-cs-q22', 'gate-2007-cs-q28'):
        return (None, None, None, ['legacy_syllabus_topic_outside_gateos_taxonomy: numerical root-finding'])
    if rid in ('gate-2014-cs1-q28', 'gate-2014-cs2-q29', 'gate-2014-cs3-q29', 'gate-2013-cs-q11', 'gate-2013-cs-q38') or (
        cache_row and cache_row.get('tag1') in ('Software Engg', 'Web Technology')
    ):
        return (None, None, None, [f"legacy_syllabus_topic_outside_gateos_taxonomy: {cache_row.get('tag1') if cache_row else 'SE/Web'}"])

    if ref_subject and ref_chapter and ref_topic:
        sid, cid, tid, m_notes, _ = map_archive_taxonomy(ref_subject, ref_chapter, ref_topic, valid_triples)
        notes.extend(m_notes)
        if sid and cid and tid:
            return (sid, cid, tid, notes)

    # Fallback via cache tag1 / tag2 (covers records omitted from aggregate questions.json)
    if cache_row:
        t1 = (cache_row.get('tag1') or '').strip()
        t2 = (cache_row.get('tag2') or '').strip()
        if (t1, t2) in CACHE_TAG_MAP:
            sid, cid, tid = CACHE_TAG_MAP[(t1, t2)]
            # Specific LALR/LR refinement
            if rid == 'gate-2022-cs-q13' or 'lalr' in t_norm:
                tid = 'cd-parse-bottomup'
            notes.append(f'mapped_from_cache_tags: {t1} > {t2}')
            return (sid, cid, tid, notes)
        # Single-tag fallbacks with text evidence
        if t1 == 'General Aptitude':
            ga_hit = classify_ga_from_text(t_norm)
            if ga_hit:
                return (*ga_hit, ['mapped_ga_from_cache_tag_and_text'])
        if t1 == 'Engineering Mathematics' and 'mod ' in t_norm:
            return ('eng-math', 'em-discrete', 'em-dm-sets', ['mapped_modular_arithmetic_from_cache_tag'])
        if t1 == 'Compiler Design' and ('lr' in t_norm or 'shift' in t_norm):
            return ('compiler-design', 'cd-parsing', 'cd-parse-bottomup', ['mapped_compiler_from_cache_tag'])
        if t1 == 'C Programming':
            return ('pds', 'pds-c', ('pds-c-recursion' if 'recurs' in t_norm else 'pds-c-pointers'), ['mapped_c_from_cache_tag'])
        if t1 == 'Operating System' and 'page' in t_norm:
            return ('os', 'os-memory', 'os-mem-paging', ['mapped_os_from_cache_tag'])
        if t1 == 'Database Management System' and ('sql' in t_norm or 'select ' in t_norm):
            return ('dbms', 'dbms-design', 'dbms-des-sql', ['mapped_dbms_from_cache_tag'])
        if t1 == 'Theory of Computation' and ('dfa' in t_norm or 'nfa' in t_norm or 'regular' in t_norm):
            return ('toc', 'toc-regular', 'toc-reg-dfa', ['mapped_toc_from_cache_tag'])
        if t1 == 'Computer Network' and ('ip' in t_norm or 'subnet' in t_norm):
            return ('cn', 'cn-link', 'cn-net-ip', ['mapped_cn_from_cache_tag'])

    if rec['official']['section'] == 'GA':
        ga_hit = classify_ga_from_text(stem_text or (cache_row.get('text', '') if cache_row else ''), ref_topic)
        if ga_hit:
            return (*ga_hit, ['classified_ga_from_text'])

    return (rec['subjectId'], rec['chapterId'], rec['topicId'], notes)


def _match_ocr_pool(recs, ocr_blocks, yr, sl, cache_rel, crows, ar_by_ys_label, stem_text_by_id, page_source_fn, min_sim=0.22):
    """Shared OCR-stem-to-archive pool matcher (2021, 2020, 2019, 2017, 2007-2011)."""
    used_nums = {r['official']['archiveNumber'] for r in recs if r['verification']['identityMatched'] and r['official'].get('archiveNumber')}
    off_items = []
    for r in recs:
        n = r['official']['officialNumber']
        if n in ocr_blocks:
            stem_text_by_id[r['id']] = ocr_blocks[n]['text']
            if not r['verification']['identityMatched']:
                off_items.append({
                    'id': r['id'], 'text': ocr_blocks[n]['text'],
                    'is_ga': (r['official']['section'] == 'GA') if r['official']['section'] else None,
                    'marks': (None if yr == 2007 else r['marks']),
                })
    pool = []
    for c in crows:
        cnum = c.get('number')
        if cnum in used_nums:
            continue
        ar = ar_by_ys_label.get((yr, sl, f'Q{cnum}'))
        is_ga_val = (ar['subject'] == 'General Aptitude') if ar else (c.get('tag1') == 'General Aptitude' if c.get('tag1') else None)
        pool.append({
            'id': cnum, 'ar': ar, 'cache': c,
            'is_ga': is_ga_val,
            'marks': (None if yr == 2007 else c.get('marks')),
            'text': (c.get('text', '') + ' ' + ' '.join(c.get('options') or [])),
        })
    matches = match_unmatched_pool(off_items, pool, min_sim=min_sim, min_margin=0.03, max_strict_pool_sim=0.16)
    for rid, m in matches.items():
        r = next(x for x in recs if x['id'] == rid)
        n = r['official']['officialNumber']
        ai = m['arch_item']
        c = ai['cache']
        ar = ai['ar']
        if page_source_fn:
            r['source']['paperPage'] = ocr_blocks[n]['page']
            r['source']['paperPages'] = ocr_blocks[n]['pages']
            r['source']['contentLocator'] = f"{page_source_fn}#page={ocr_blocks[n]['page']}"
        r['verification']['identityMatched'] = True
        r['verification']['identityMethod'] = 'ocr_stem_' + m['method']
        r['official']['archiveNumber'] = ai['id']
        r['official']['archiveId'] = ar['archive_id'] if ar else f"GATE-{yr}-CS-{sl.replace(' ', '')}-Q{ai['id']}"
        r['official']['cacheFile'] = cache_rel
        r['official']['cacheId'] = c.get('id')
        if ar:
            r['assets']['thirdPartyImageRefs'] = ar.get('image_references', [])
        if yr <= 2011:
            r['verification']['communitySupport'] = {
                'source': 'archive_community_verified',
                'archiveId': r['official']['archiveId'],
                'answer': c.get('answer') or c.get('correct_answer'),
                'similarity': m['similarity'],
                'usedAsOfficialKey': False,
            }
        has_diag = ocr_blocks[n]['has_fig_cue'] or bool(r['assets']['thirdPartyImageRefs'])
        if yr in (2007, 2008, 2009, 2010, 2011, 2019, 2021):
            r['assets']['hasRasterDiagram'] = has_diag
            r['assets']['hasFigureCue'] = ocr_blocks[n]['has_fig_cue']
            r['assets']['diagramExtractionRequired'] = has_diag
            r['verification']['diagramStatus'] = 'extraction_required' if has_diag else 'none'
    return len(matches)


def main():
    all_docs = _all_doc_manifests()
    valid_triples = load_valid_triples()
    ar_by_ys_label, q_by_id, cache_by_key = _archive_lookups()
    d = json.loads((META / 'canonical-2007-2026.json').read_text(encoding='utf-8'))
    by_id = {r['id']: r for r in d}

    # 1. Refresh 2019 & 2021 visually verified keys
    k19_rows, k21_rows = _fix_2019_and_2021_keys()
    p21_doc = _infer_doc_meta(DOC / '2021-paper-cs_2021.pdf', 2021, 'paper', all_docs)
    k21_doc = _infer_doc_meta(DOC / '2021-key-cs_merged_2021.pdf', 2021, 'key', all_docs)
    p19_doc = _infer_doc_meta(DOC / '2019-paper-cs_2019.pdf', 2019, 'paper', all_docs)

    refreshed_19 = _build_from_ocr_keys(2019, 'CS', 'Standard Set', p19_doc, p19_doc, k19_rows, list(range(1, 17)), all_docs)
    refreshed_21_1 = _build_from_ocr_keys(2021, 'CS1', 'Set 1', p21_doc, k21_doc, [r for r in k21_rows if r['sessionNumber'] == 5], list(range(2, 45)), all_docs)
    refreshed_21_2 = _build_from_ocr_keys(2021, 'CS2', 'Set 2', p21_doc, k21_doc, [r for r in k21_rows if r['sessionNumber'] == 6], list(range(46, 92)), all_docs)
    for rec in refreshed_19 + refreshed_21_1 + refreshed_21_2:
        rec['verification']['keyVerified'] = True
        rec['verification']['keySource'] = 'ocr_visually_verified'
        rec['verification']['quarantineReasons'] = [
            rs for rs in rec['verification']['quarantineReasons']
            if rs not in ('ocr_key_candidate_unverified', 'duplicate_section_qno_ocr_collision') and not rs.startswith('low_confidence')
        ]
        by_id[rec['id']] = rec

    # 2. Text-based papers (2022-2026 + 2012-2018) with scoped 2014 fixed!
    text_paper_specs = [
        (2026, 'CS1', 'Set 1', '2026-paper-CS1.pdf', 'q_dot', None),
        (2026, 'CS2', 'Set 2', '2026-paper-CS2.pdf', 'q_dot', None),
        (2025, 'CS1', 'Set 1', '2025-paper-CS12025.pdf', 'q_dot', None),
        (2025, 'CS2', 'Set 2', '2025-paper-CS22025.pdf', 'q_dot', None),
        (2024, 'CS1', 'Set 1', '2024-paper-CS124S5.pdf', 'q_dot', None),
        (2024, 'CS2', 'Set 2', '2024-paper-CS224S6.pdf', 'q_dot', None),
        (2023, 'CS', 'Standard Set', '2023-paper-cs_2023.pdf', 'q_dot', None),
        (2022, 'CS', 'Standard Set', '2022-paper-cs_2022.pdf', 'q_dot', None),
        (2018, 'CS', 'Standard Set', '2018-paper-CS2018.pdf', 'scoped', None),
        (2016, 'CS1', 'Set 1', '2016-paper-CS2016.pdf', 'scoped', (1, 21)),
        (2016, 'CS2', 'Set 2', '2016-paper-CS2016.pdf', 'scoped', (22, 45)),
        (2014, 'CS1', 'Set 1', '2014-paper-cs_2014.pdf', 'scoped', (6, 22)),
        (2014, 'CS2', 'Set 2', '2014-paper-cs_2014.pdf', 'scoped', (27, 44)),
        (2014, 'CS3', 'Set 3', '2014-paper-cs_2014.pdf', 'scoped', (50, 67)),
        (2013, 'CS', 'Standard Set', '2013-paper-CS2013.pdf', 'q_dot', (1, 20)),
        (2012, 'CS', 'Standard Set', '2012-paper-CS2012.pdf', 'q_dot', (1, 18)),
    ]
    stem_text_by_id = {}
    for yr, sess, sl, fn, kind, prange in text_paper_specs:
        blocks = extract_section_scoped_blocks(DOC / fn, page_range=prange) if kind == 'scoped' else extract_question_blocks(DOC / fn, 65, page_range=prange)
        recs = [by_id[f"gate-{yr}-{sess.lower()}-q{n:02d}"] for n in range(1, 66)]
        cache_rel, crows = _load_paper_cache(yr, sl)
        used_arch_nums = set()
        for r in recs:
            n = r['official']['officialNumber']
            b = blocks.get(n)
            if b:
                stem_text_by_id[r['id']] = b['full_text_for_match']
                if r['type'] in ('MCQ', 'MSQ') and b['option_sequence'] == ['A', 'B', 'C', 'D']:
                    r['verification']['optionOrderValidated'] = True
                    r['verification']['quarantineReasons'] = [rs for rs in r['verification']['quarantineReasons'] if not rs.startswith('option_order_invalid')]
            if r['verification']['identityMatched']:
                if r['official'].get('archiveNumber'):
                    used_arch_nums.add(r['official']['archiveNumber'])
                elif r['official'].get('archiveId'):
                    m_q = re.search(r'Q(\d+)$', r['official']['archiveId'])
                    if m_q:
                        used_arch_nums.add(int(m_q.group(1)))

        unres = [r for r in recs if not r['verification']['identityMatched']]
        if unres and crows:
            off_items = [
                {'id': r['id'], 'text': blocks[r['official']['officialNumber']]['full_text_for_match'],
                 'is_ga': (r['official']['section'] == 'GA'), 'marks': r['marks']}
                for r in unres if r['official']['officialNumber'] in blocks
            ]
            arch_pool = []
            for c in crows:
                cnum = c.get('number')
                if cnum in used_arch_nums:
                    continue
                ar = ar_by_ys_label.get((yr, sl, f'Q{cnum}'))
                arch_pool.append({
                    'id': cnum, 'ar': ar, 'cache': c,
                    'is_ga': ((ar['subject'] == 'General Aptitude') if ar else (c.get('tag1') == 'General Aptitude' if c.get('tag1') else None)),
                    'marks': c.get('marks') or (ar['marks'] if ar else None),
                    'text': (c.get('text', '') + ' ' + ' '.join(c.get('options') or [])),
                })
            for rid, m in match_unmatched_pool(off_items, arch_pool, min_sim=0.26, min_margin=0.04, max_strict_pool_sim=0.18).items():
                r = by_id[rid]
                ai = m['arch_item']
                c = ai['cache']
                ar = ai['ar']
                r['verification']['identityMatched'] = True
                r['verification']['identityMethod'] = m['method']
                r['verification']['quarantineReasons'] = [
                    rs for rs in r['verification']['quarantineReasons']
                    if rs not in ('identity_unresolved_low_tfidf_similarity', 'identity_unresolved_no_exact_hash_or_crosswalk')
                ]
                r['verification']['discrepancies'] = [
                    ds for ds in r['verification']['discrepancies']
                    if not ds.startswith('TF-IDF unresolved') and not ds.startswith('cache_tfidf_below_threshold')
                ] + [f"resolved_pool_match (cache#Q{ai['id']}, sim={m['similarity']}, margin={m['margin']})"]
                r['official']['archiveNumber'] = ai['id']
                r['official']['archiveId'] = ar['archive_id'] if ar else f"GATE-{yr}-CS-{sl.replace(' ', '')}-Q{ai['id']}"
                r['official']['cacheFile'] = cache_rel
                r['official']['cacheId'] = c.get('id')
                if ar:
                    r['assets']['thirdPartyImageRefs'] = ar.get('image_references', [])
                    for idx_o, opt in enumerate(r['options']):
                        if idx_o < len(ar.get('ordered_option_hashes', [])):
                            opt['archiveOrderedHash'] = ar['ordered_option_hashes'][idx_o]

    # 3. Cached OCR papers: 2021 (dpi=120), 2020 (dpi=150), 2019 (dpi=150), 2017 (dpi=140), 2007-2011 (dpi=140)
    # 3a. 2021 CS1 & CS2 (dpi=120 cached)
    for sess, sl, pr in [('CS1', 'Set 1', (2, 44)), ('CS2', 'Set 2', (46, 90))]:
        rows21, found21 = _load_ocr_rows(DOC / '2021-paper-cs_2021.pdf', dpi=120, page_range=pr)
        if found21:
            b21 = _segment_ocr_scoped(rows21, cs_min_page=(pr[0] + 6))
            _, crows21 = _load_paper_cache(2021, sl)
            recs21 = [by_id[f'gate-2021-{sess.lower()}-q{n:02d}'] for n in range(1, 66)]
            _match_ocr_pool(recs21, b21, 2021, sl, f"cache/gate-cse-2021-{sl.lower().replace(' ', '-')}.json", crows21, ar_by_ys_label, stem_text_by_id, 'documents/2021-paper-cs_2021.pdf')
            for r in recs21:
                n = r['official']['officialNumber']
                if r['type'] in ('MCQ', 'MSQ') and n in b21 and _has_ocr_options_abcd(b21[n]['text']):
                    r['verification']['optionOrderValidated'] = True
                if r['verification']['identityMatched']:
                    r['verification']['quarantineReasons'] = [rs for rs in r['verification']['quarantineReasons'] if rs != 'scanned_pdf_no_text_layer']
                    if r['assets']['diagramExtractionRequired']:
                        r['verification']['quarantineReasons'].append('raster_diagram_extraction_required')
                else:
                    r['verification']['quarantineReasons'].append('identity_unresolved_ocr_below_threshold')

    # 3b. 2020 CS (dpi=150 cached)
    rows20, found20 = _load_ocr_rows(DOC / '2020-paper-cs_2020.pdf', dpi=150, page_range=(1, 16))
    b20 = _segment_ocr_scoped(rows20, cs_min_page=4) if found20 else {}
    _, crows20 = _load_paper_cache(2020, 'Standard Set')
    recs20 = [by_id[f'gate-2020-cs-q{n:02d}'] for n in range(1, 66)]
    if b20 and crows20:
        _match_ocr_pool(recs20, b20, 2020, 'Standard Set', 'cache/gate-cse-2020.json', crows20, ar_by_ys_label, stem_text_by_id, None)
        for r in recs20:
            if r['verification']['identityMatched']:
                r['verification']['quarantineReasons'] = [rs for rs in r['verification']['quarantineReasons'] if rs != 'identity_unresolved_ocr_below_threshold']
    for r in recs20:
        n = r['official']['officialNumber']
        ocr_fig = b20.get(n, {}).get('has_fig_cue', False)
        arch_refs = r['assets']['thirdPartyImageRefs']
        vec = r['assets'].get('hasFigureCue', False) or ocr_fig
        rcount = r['assets']['rasterImageCount']
        is_text_strips_only = (not vec) and (not arch_refs) and ((r['type'] == 'MCQ' and rcount <= 5) or (r['type'] == 'NAT' and rcount <= 2))
        if is_text_strips_only and 'raster_diagram_extraction_required' in r['verification']['quarantineReasons']:
            r['assets']['hasRasterDiagram'] = False
            r['assets']['diagramExtractionRequired'] = False
            r['verification']['diagramStatus'] = 'none'
            r['verification']['quarantineReasons'] = [rs for rs in r['verification']['quarantineReasons'] if rs != 'raster_diagram_extraction_required']

    # 3c. 2019 CS (dpi=150 cached)
    rows19, found19 = _load_ocr_rows(DOC / '2019-paper-cs_2019.pdf', dpi=150, page_range=(1, 16))
    b19 = _segment_ocr_scoped(rows19, cs_min_page=4) if found19 else {}
    _, crows19 = _load_paper_cache(2019, 'Standard Set')
    recs19 = [by_id[f'gate-2019-cs-q{n:02d}'] for n in range(1, 66)]
    if b19 and crows19:
        _match_ocr_pool(recs19, b19, 2019, 'Standard Set', 'cache/gate-cse-2019.json', crows19, ar_by_ys_label, stem_text_by_id, 'documents/2019-paper-cs_2019.pdf')
        for r in recs19:
            n = r['official']['officialNumber']
            if r['type'] == 'MCQ' and n in b19 and _has_ocr_options_abcd(b19[n]['text']):
                r['verification']['optionOrderValidated'] = True
            if r['verification']['identityMatched']:
                r['verification']['quarantineReasons'] = [rs for rs in r['verification']['quarantineReasons'] if rs != 'scanned_pdf_no_text_layer']
                if r['assets']['diagramExtractionRequired']:
                    r['verification']['quarantineReasons'].append('raster_diagram_extraction_required')
            else:
                r['verification']['quarantineReasons'].append('identity_unresolved_ocr_below_threshold')

    # 3d. 2017 CS1 & CS2 (dpi=140 cached)
    for sess, sl, fn in [('CS1', 'Set 1', '2017-paper-CS1.pdf'), ('CS2', 'Set 2', '2017-paper-CS2-2017.pdf')]:
        b17 = _segment_ocr_by_text_qn_anchors(DOC / fn, dpi=140)
        if b17:
            _, crows17 = _load_paper_cache(2017, sl)
            recs17 = [by_id[f'gate-2017-{sess.lower()}-q{n:02d}'] for n in range(1, 66)]
            for r in recs17:
                n = r['official']['officialNumber']
                if n in b17 and r['type'] == 'MCQ' and _has_ocr_options_abcd(b17[n]['text']):
                    r['verification']['optionOrderValidated'] = True
                    r['verification']['quarantineReasons'] = [rs for rs in r['verification']['quarantineReasons'] if not rs.startswith('option_order_invalid')]
            _match_ocr_pool(recs17, b17, 2017, sl, f"cache/gate-cse-2017-{sl.lower().replace(' ', '-')}.json", crows17, ar_by_ys_label, stem_text_by_id, None)
            for r in recs17:
                if r['verification']['identityMatched']:
                    r['verification']['quarantineReasons'] = [rs for rs in r['verification']['quarantineReasons'] if rs != 'identity_unresolved_no_exact_hash_or_crosswalk']

    # 3e. 2015 CS1-CS3 (rebuild base from fixed marks/section green-tick adapter + dpi=120 cached OCR)
    for rec15 in _build_2015_sets(all_docs):
        by_id[rec15['id']] = rec15
    pdf15 = DOC / '2015-paper-CS2015.pdf'
    rows15_all, found15 = _load_ocr_rows(pdf15, dpi=120)
    if found15:
        with pymupdf.open(pdf15) as doc15:
            sess_pages = [pno for pno, p in enumerate(doc15, 1) if re.fullmatch(r'SESSION\s*[-–—]\s*\d+', p.get_text('text').strip(), re.I)]
        for idx_s, sp in enumerate(sess_pages):
            ep = sess_pages[idx_s + 1] - 1 if idx_s + 1 < len(sess_pages) else 79
            sess = f'CS{idx_s + 1}'
            sl = f'Set {idx_s + 1}'
            b15 = _segment_ocr_by_text_qn_anchors(pdf15, dpi=120, page_range=(sp, ep))
            _, crows15 = _load_paper_cache(2015, sl)
            recs15 = [by_id[f'gate-2015-{sess.lower()}-q{n:02d}'] for n in range(1, 66)]
            # Fix 2015 official section/marks per official Shift PDF (p2 & p6): Q1-10 GA (1-5=1m, 6-10=2m); Q11-65 CS (11-35=1m, 36-65=2m)
            for r in recs15:
                n = r['official']['officialNumber']
                r['marks'] = 1 if (1 <= n <= 5 or 11 <= n <= 35) else 2
                r['official']['section'] = 'GA' if n <= 10 else 'CS'
                r['official']['sectionQuestionNumber'] = n if n <= 10 else (n - 10)
                if n <= 10 and r['subjectId'] is None:
                    r['subjectId'] = 'aptitude'
                elif n > 10 and not r['verification']['identityMatched'] and r['subjectId'] == 'aptitude':
                    r['subjectId'], r['chapterId'], r['topicId'] = (None, None, None)
            _match_ocr_pool(recs15, b15, 2015, sl, f'cache/gate-cse-2015-{sl.lower().replace(" ", "-")}.json', crows15, ar_by_ys_label, stem_text_by_id, None)
            for r in recs15:
                n = r['official']['officialNumber']
                blk = b15.get(n, {})
                has_diag = blk.get('has_fig_cue', False) or bool(r['assets']['thirdPartyImageRefs'])
                r['assets']['hasFigureCue'] = blk.get('has_fig_cue', False)
                r['assets']['hasRasterDiagram'] = has_diag
                r['assets']['diagramExtractionRequired'] = has_diag
                r['verification']['diagramStatus'] = 'extraction_required' if has_diag else 'none'
                if r['verification']['identityMatched']:
                    r['verification']['quarantineReasons'] = [
                        rs for rs in r['verification']['quarantineReasons']
                        if rs not in ('raster_stem_image_extraction_required', 'identity_unresolved_raster_stem', 'raster_option_text_unextracted')
                    ]
                    if has_diag and 'raster_diagram_extraction_required' not in r['verification']['quarantineReasons']:
                        r['verification']['quarantineReasons'].append('raster_diagram_extraction_required')
                if r['type'] == 'MCQ' and blk.get('text') and _has_ocr_options_abcd(blk['text']):
                    r['verification']['optionOrderValidated'] = True

    # 3f. 2007-2011 (dpi=140 cached)
    for yr, fn, tot in [(2007, '2007-paper-CS2007.pdf', 85), (2008, '2008-paper-CS2008.pdf', 85), (2009, '2009-paper-CS2009.pdf', 60), (2010, '2010-paper-CS2010.pdf', 65), (2011, '2011-paper-cs_2011.pdf', 65)]:
        rows, found = _load_ocr_rows(DOC / fn, dpi=140)
        blocks = _segment_ocr_continuous(rows, tot) if found else {}
        _, crows = _load_paper_cache(yr, 'Standard Set')
        recs = [by_id[f'gate-{yr}-cs-q{n:02d}'] for n in range(1, tot + 1)]
        for r in recs:
            n = r['official']['officialNumber']
            # Keep top-level type/marks null until an official answer key exists (prevents accidental scoring),
            # while recording official cover-page declared type, marks, and section provenance.
            r['type'] = None
            r['marks'] = None
            r['official']['declaredType'] = 'MCQ'
            if yr in (2007, 2008, 2009):
                r['official']['declaredMarks'] = 1 if n <= 20 else 2
                r['official']['section'] = 'CS'
                r['official']['sectionQuestionNumber'] = n
            else:
                r['official']['declaredMarks'] = 1 if (n <= 25 or 56 <= n <= 60) else 2
                r['official']['section'] = 'GA' if n >= 56 else 'CS'
                r['official']['sectionQuestionNumber'] = (n - 55) if n >= 56 else n
                if n >= 56 and r['subjectId'] is None:
                    r['subjectId'] = 'aptitude'
            r['verification']['typeValidated'] = True
            r['verification']['marksValidated'] = True
        if blocks and crows:
            # Temporarily pass declaredMarks to matcher
            for r in recs:
                r['marks'] = r['official']['declaredMarks']
            _match_ocr_pool(recs, blocks, yr, 'Standard Set', f'cache/gate-cse-{yr}.json', crows, ar_by_ys_label, stem_text_by_id, f'documents/{fn}')
            for r in recs:
                r['marks'] = None

    # 4. Global cleanup: scoring_boundary, archive MSQ overrides, and taxonomy verification
    for r in d:
        cur = by_id[r['id']]
        kept = [rs for rs in cur['verification']['quarantineReasons'] if not rs.startswith('scoring_boundary_')]
        if len(kept) < len(cur['verification']['quarantineReasons']) and 'scoring_boundary_supported_by_gateScoring' not in cur['verification']['discrepancies']:
            cur['verification']['discrepancies'].append('scoring_boundary_supported_by_gateScoring')

        if cur['type'] == 'MSQ' and cur['verification'].get('optionOrderValidated') and cur['verification'].get('keyVerified'):
            if 'type_differs_official_vs_archive' in kept:
                kept = [x for x in kept if x not in ('type_differs_official_vs_archive', 'key_label_differs_check_option_order')]
                if 'upstream_archive_msq_mislabeled_mcq_overridden_by_official_key' not in cur['verification']['discrepancies']:
                    cur['verification']['discrepancies'].append('upstream_archive_msq_mislabeled_mcq_overridden_by_official_key')

        aid = cur['official'].get('archiveId')
        aq = q_by_id.get(aid)
        ar = ar_by_ys_label.get((cur['year'], cur['official']['setLabel'], f"Q{cur['official'].get('archiveNumber')}")) if cur['official'].get('archiveNumber') else None
        c_row = cache_by_key.get((cur['official'].get('cacheFile'), cur['official'].get('cacheId'))) or cache_by_key.get((cur['official'].get('cacheFile'), f"num:{cur['official'].get('archiveNumber')}"))
        ref_sub = (aq.get('subject') if aq else None) or (ar['subject'] if ar else None)
        ref_ch = (aq.get('chapter') if aq else None) or (ar['chapter'] if ar else None)
        ref_top = (aq.get('topic') if aq else None) or (ar['topic'] if ar else None)
        stem_txt = stem_text_by_id.get(cur['id'], '')

        if cur['verification']['identityMatched']:
            sid, cid, tid, t_notes = _apply_taxonomy(cur, ref_sub, ref_ch, ref_top, valid_triples, stem_text=stem_txt, cache_row=c_row)
            cur['subjectId'], cur['chapterId'], cur['topicId'] = sid, cid, tid
            for tn in t_notes:
                if tn not in cur['verification']['discrepancies']:
                    cur['verification']['discrepancies'].append(tn)
            kept = [x for x in kept if x != 'taxonomy_unmapped']
            if sid is None and any('legacy_syllabus_topic_outside_gateos_taxonomy' in x for x in t_notes):
                kept.append('legacy_syllabus_topic_outside_gateos_taxonomy')
        elif cur['official'].get('section') == 'GA' and (not cur['chapterId'] or not cur['topicId']):
            ga_hit = classify_ga_from_text(stem_txt, ref_top)
            if ga_hit:
                cur['subjectId'], cur['chapterId'], cur['topicId'] = ga_hit
                if 'classified_ga_from_official_text' not in cur['verification']['discrepancies']:
                    cur['verification']['discrepancies'].append('classified_ga_from_official_text')

        final_reasons = []
        for rs in kept:
            if rs not in final_reasons:
                final_reasons.append(rs)
        cur['verification']['quarantineReasons'] = final_reasons
        cur['verification']['quarantined'] = len(final_reasons) > 0
        cur['verification']['status'] = 'quarantined' if cur['verification']['quarantined'] else 'key_and_identity_verified_pending_content_review'

    updated_master = [by_id[r['id']] for r in d]
    dump(META / 'canonical-2007-2026.json', updated_master)

    # 5. Schema, provenance, redistribution & scoring validation
    import jsonschema
    schema = json.loads((META / 'canonical-question-schema.json').read_text(encoding='utf-8'))
    key_source_counts, reason_counts, subject_counts, topic_counts, by_ys = Counter(), Counter(), Counter(), Counter(), {}
    quarantined_items, scoring_targets = [], []
    unscored_no_key = 0

    for r in updated_master:
        jsonschema.validate(r, schema)
        if r['subjectId'] and r['chapterId'] and r['topicId']:
            assert (r['subjectId'], r['chapterId'], r['topicId']) in valid_triples, (r['id'], r['subjectId'], r['chapterId'], r['topicId'])
        assert r['redistribution']['permissionStatus'] == 'unresolved'
        assert r['statement'] is None and r['diagram'] is None and r['hint'] is None and r['explanation'] is None
        assert r['verifiedPyq'] is False

        key_source_counts[r['verification'].get('keySource', 'unknown')] += 1
        subject_counts[r['subjectId'] or 'unassigned_null'] += 1
        if r['topicId']:
            topic_counts[r['topicId']] += 1

        ys = f"{r['year']}-{r['session']}"
        g = by_ys.setdefault(ys, {
            'year': r['year'], 'session': r['session'], 'total': 0,
            'marksSum': 0, 'reconciledNonQuarantined': 0, 'quarantined': 0,
            'identityMatched': 0, 'taxonomyAssigned': 0, 'keySource': r['verification'].get('keySource'),
        })
        g['total'] += 1
        g['marksSum'] += (r['marks'] or 0)
        if r['verification']['identityMatched']:
            g['identityMatched'] += 1
        if r['topicId']:
            g['taxonomyAssigned'] += 1
        if r['verification']['quarantined']:
            g['quarantined'] += 1
            for rs in r['verification']['quarantineReasons']:
                reason_counts[rs.split(':')[0]] += 1
            quarantined_items.append({
                'id': r['id'], 'year': r['year'], 'session': r['session'],
                'keyVerified': r['verification']['keyVerified'],
                'identityMatched': r['verification']['identityMatched'],
                'topicId': r['topicId'],
                'reasons': r['verification']['quarantineReasons'],
                'locator': r['source']['contentLocator'],
            })
        else:
            g['reconciledNonQuarantined'] += 1
        if r['type'] and r['official']['answerRule']:
            scoring_targets.append(r)
        else:
            unscored_no_key += 1

    boundary_cases = []
    for r in scoring_targets:
        rule = r['official']['answerRule']
        if rule['kind'] == 'marks_to_all' or len(rule.get('alternatives', [])) > 1 or len(rule.get('ranges', [])) > 1:
            boundary_cases.append({
                'id': r['id'], 'type': r['type'],
                'raw': r['official']['officialKeyRaw'], 'kind': rule['kind'],
            })

    node_js = """
import fs from 'fs';
import { evaluateQuestionResponse, formatCorrectAnswer, isMarksToAll } from './GATECS/src/utils/gateScoring.js';
const qs = JSON.parse(fs.readFileSync(0, 'utf8'));
let passed = 0;
for (const q of qs) {
  const resp = isMarksToAll(q) ? '' : (q.type === 'NAT' ? String(q.correctAnswer) : q.correctAnswer);
  const ev = evaluateQuestionResponse(q, resp);
  if (!ev.isCorrect || ev.score !== q.marks) throw new Error('Scoring failed for ' + q.id);
  if (!formatCorrectAnswer(q)) throw new Error('Format failed for ' + q.id);
  passed++;
}
console.log(JSON.stringify({ passed }));
"""
    res = subprocess.run(['node', '--input-type=module', '-e', node_js], cwd=ROOT.parent, input=json.dumps(scoring_targets), capture_output=True, text=True, check=True)
    scoring_passed = json.loads(res.stdout)['passed']

    val_out = {
        'range': '2007-2026',
        'totalRecords': len(updated_master),
        'reconciledNonQuarantined': len(updated_master) - len(quarantined_items),
        'quarantinedCount': len(quarantined_items),
        'identityMatchedCount': sum(1 for r in updated_master if r['verification']['identityMatched']),
        'keyVerifiedCount': sum(1 for r in updated_master if r['verification']['keyVerified']),
        'taxonomyAssignedCount': sum(1 for r in updated_master if r['topicId'] is not None),
        'taxonomyUnassignedCount': sum(1 for r in updated_master if r['topicId'] is None),
        'distinctTopicsCovered': len(topic_counts),
        'keySourceCounts': dict(key_source_counts),
        'subjectCounts': dict(subject_counts.most_common()),
        'topicCounts': dict(topic_counts.most_common()),
        'quarantineReasonCounts': dict(reason_counts.most_common()),
        'scoringValidation': {
            'keyedRecordsTested': len(scoring_targets),
            'passed': scoring_passed,
            'unscoredNoOfficialKey': unscored_no_key,
            'v1UnsupportedNowSupportedCount': len(boundary_cases),
            'unsupportedScoringCases': boundary_cases,
        },
        'yearSessionCoverage': list(by_ys.values()),
    }
    dump(REPORT / 'master-2007-2026-validation.json', val_out)
    dump(REPORT / 'master-2007-2026-quarantine.json', {
        'totalRecords': len(updated_master),
        'quarantinedCount': len(quarantined_items),
        'reconciledNonQuarantined': len(updated_master) - len(quarantined_items),
        'reasonCounts': dict(reason_counts.most_common()),
        'items': quarantined_items,
    })
    dump(REPORT / 'unresolved-question-review-queue.json', {
        'totalUnresolved': len(quarantined_items),
        'byReason': dict(reason_counts.most_common()),
        'items': quarantined_items,
    })
    print(json.dumps({k: v for k, v in val_out.items() if k not in ('yearSessionCoverage', 'topicCounts')}, indent=2))


if __name__ == '__main__':
    main()
