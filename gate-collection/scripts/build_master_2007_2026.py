"""Build remaining historical records (2007-2011, 2015, 2019, 2020, 2021),
consolidate all 2007-2026 batches into one deduplicated master dataset, and run
schema, provenance, identity, marks, taxonomy, duplicate-ID, and scoring checks.
"""
import hashlib
import json
import re
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

import numpy as np
import pymupdf
from sklearn.feature_extraction.text import TfidfVectorizer

from pdf_utils import extract_section_scoped_blocks, extract_section_scoped_keys, inspect_pdf_text_and_sessions
from process_papers import (
    _build_base_record,
    _infer_doc_meta,
    _load_paper_cache,
    _norm_for_tfidf,
    dump,
    evaluate_answer_and_boundaries,
    parse_key,
    sha256_file,
)
from taxonomy_map import load_valid_triples, map_archive_taxonomy

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / 'documents'
META = ROOT / 'metadata'
REPORT = ROOT / 'reports'
OCR_CACHE = ROOT / 'cache' / 'ocr'
COMMIT = '3f0f51038abd72319665c1b043c9965c2ee7943c'
TMP = Path(tempfile.gettempdir()) / ('gate-audit-' + COMMIT)


def _all_doc_manifests():
    return (
        json.loads((META / 'official-documents.json').read_text(encoding='utf-8'))
        + json.loads((META / 'historical-documents.json').read_text(encoding='utf-8'))
    )


def _build_2015_sets(all_docs):
    """Extract 2015 Sets 1-3 (195 Qs) deterministically using green-tick pixels + text NATs."""
    pdf_path = DOC / '2015-paper-CS2015.pdf'
    paper_doc = _infer_doc_meta(pdf_path, 2015, 'paper', all_docs)
    records = []

    with pymupdf.open(pdf_path) as doc:
        sessions = [pno for pno, p in enumerate(doc, 1) if re.fullmatch(r'SESSION\s*[-–—]\s*\d+', p.get_text('text').strip(), re.I)]
        assert len(sessions) == 3, f'Expected 3 sessions in 2015 PDF, got {sessions}'

        for idx, sp in enumerate(sessions):
            sess_num = idx + 1
            ep = sessions[idx + 1] - 1 if idx + 1 < len(sessions) else len(doc)
            events = []
            for pno in range(sp, ep + 1):
                p = doc[pno - 1]
                for b in p.get_text('blocks'):
                    if b[6] == 0 and b[4].strip():
                        events.append((pno, b[1], 'txt', b[4].strip()))
                for im in p.get_image_info(xrefs=True):
                    if im['height'] <= 60 and im['width'] >= 500:
                        base = doc.extract_image(im['xref'])
                        pix = pymupdf.Pixmap(base['image'])
                        if pix.n > 3:
                            pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
                        arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
                        left = arr[:, :70, :3].astype(int)
                        g = int(((left[:, :, 1] - left[:, :, 0] > 35) & (left[:, :, 1] - left[:, :, 2] > 25)).sum())
                        r = int(((left[:, :, 0] - left[:, :, 1] > 35) & (left[:, :, 0] - left[:, :, 2] > 25)).sum())
                        if g > 40 or r > 40:
                            events.append((pno, im['bbox'][1], 'opt', ('G' if g > r else 'R')))
            events.sort(key=lambda z: (z[0], z[1]))

            qs = {}
            cur = None
            awaiting_nat_val = False
            for pno, _y, kind, val in events:
                if kind == 'txt':
                    m_q = re.search(r'Question Number\s*:\s*(\d+)\s+Question Type\s*:\s*(MCQ|NAT)', val)
                    if m_q:
                        cur = int(m_q.group(1))
                        qs[cur] = {'type': m_q.group(2), 'opts': [], 'nat': None, 'page': pno}
                        awaiting_nat_val = False
                    m_a = re.search(r'Correct Answer\s*:\s*([^\n]+)', val)
                    if m_a and cur is not None:
                        qs[cur]['nat'] = m_a.group(1).strip()
                        awaiting_nat_val = False
                    elif re.search(r'Correct Answer\s*:\s*$', val) and cur is not None:
                        awaiting_nat_val = True
                    elif awaiting_nat_val and cur is not None and re.fullmatch(r'[+-]?\d+(?:\.\d+)?(?:\s*(?:to|:)\s*[+-]?\d+(?:\.\d+)?)?', val.strip(), re.I):
                        qs[cur]['nat'] = val.strip()
                        awaiting_nat_val = False
                elif kind == 'opt' and cur is not None:
                    qs[cur]['opts'].append(val)

            assert set(qs) == set(range(1, 66)), f'2015 CS{sess_num} missing Qs: {set(range(1,66))-set(qs)}'
            set_recs = []
            slug = f'2015-cs{sess_num}'
            set_label = f'Set {sess_num}'
            for n in range(1, 66):
                q = qs[n]
                typ = q['type']
                # GATE 2015 CS marking scheme (p2 & p6): Q1-5 (1m), Q6-10 (2m, GA); Q11-35 (1m), Q36-65 (2m, CS).
                marks = 1 if (1 <= n <= 5 or 11 <= n <= 35) else 2
                section = 'GA' if n <= 10 else 'CS'
                sec_qn = n if n <= 10 else (n - 10)
                if typ == 'MCQ':
                    assert len(q['opts']) == 4 and q['opts'].count('G') == 1, (sess_num, n, q)
                    raw = ['A', 'B', 'C', 'D'][q['opts'].index('G')]
                    options = [{'id': lbl, 'text': None, 'archiveOrderedHash': None} for lbl in ('A', 'B', 'C', 'D')]
                    opt_ok = True
                    nat_ok = None
                else:
                    assert q['nat'], (sess_num, n, q)
                    raw = q['nat']
                    options = []
                    opt_ok = None
                rule = parse_key(raw, typ)
                c_ans, min_a, max_a, tol, ans_ok, b_issues = evaluate_answer_and_boundaries(typ, rule, marks)
                if typ == 'NAT':
                    nat_ok = ans_ok

                q_reasons = ['raster_stem_image_extraction_required', 'identity_unresolved_raster_stem'] + b_issues
                if typ == 'MCQ':
                    # Options text is inside raster strips
                    q_reasons.append('raster_option_text_unextracted')
                rec = _build_base_record(
                    slug=slug, n=n, year=2015, session=f'CS{sess_num}', set_label=set_label,
                    sid=('aptitude' if section == 'GA' else None), cid=None, tid=None,
                    typ=typ, marks=marks, options=options,
                    correct_ans=c_ans, min_ans=min_a, max_ans=max_a, tol=tol,
                    section=section, section_qn=sec_qn, arch_num=None, arch_id=None,
                    official_key_raw=raw, answer_rule=rule,
                    paper_doc=paper_doc, key_doc=paper_doc,
                    paper_page=q['page'], paper_pages=[q['page']], key_page=q['page'],
                    official_session_num=sess_num + 4,
                    has_raster=True, raster_images=[f"p{q['page']}:stem_strip"],
                    fig_cue=False, has_vector_curves=False, third_party_img_refs=[],
                    status='quarantined', is_quarantined=True, quarantine_reasons=q_reasons,
                    key_verified=True, identity_matched=False,
                    identity_method='official_green_tick_and_inline_key_only',
                    type_validated=True, marks_validated=True,
                    option_order_ok=opt_ok, nat_ok=nat_ok,
                    manual_review_required=True,
                    manual_reasons=['raster_stem_image_extraction_required'],
                    discrepancies=[], format_adapter='mixed_2015_inline_green_tick',
                )
                rec['verification']['keySource'] = 'official_text_and_green_tick_pixel'
                set_recs.append(rec)
            dump(META / f'canonical-{slug}.json', set_recs)
            records.extend(set_recs)
    return records


def _build_2020_with_ocr_stems(all_docs, valid_triples):
    """Rebuild 2020 CS using official text keys + cached 150-DPI OCR stem matching."""
    pdf_path = DOC / '2020-paper-cs_2020.pdf'
    paper_doc = _infer_doc_meta(pdf_path, 2020, 'paper', all_docs)
    key_list = extract_section_scoped_keys(pdf_path)
    pdf_blocks = extract_section_scoped_blocks(pdf_path)
    assert len(key_list) == 65 and len(pdf_blocks) == 65

    # Group cached OCR boxes by PyMuPDF Q.No. (page, y0) spans
    sh12 = sha256_file(pdf_path)[:12]
    doc = pymupdf.open(pdf_path)
    q_anchors = []
    seen = set()
    in_cs = False
    for pno in range(1, 17):
        rows = []
        for x0, y0, _x1, _y1, w, *_ in sorted(doc[pno - 1].get_text('words'), key=lambda z: (round(z[1] / 3.0), z[0])):
            if not rows or abs(rows[-1][0] - y0) > 4.0:
                rows.append([y0, [(x0, w)]])
            else:
                rows[-1][1].append((x0, w))
        for y0, items in rows:
            l = ' '.join(w for _, w in sorted(items))
            m = re.match(r'^Q\.No\.\s*(\d+)\b', l)
            if m:
                qn = int(m.group(1))
                if not in_cs and qn == 1 and ('GA', 1) in seen:
                    in_cs = True
                sec = 'CS' if in_cs else 'GA'
                if (sec, qn) not in seen and ((sec == 'GA' and 1 <= qn <= 10) or (sec == 'CS' and 1 <= qn <= 55)):
                    seen.add((sec, qn))
                    q_anchors.append((len(q_anchors) + 1, pno, y0 * (150.0 / 72.0)))
    doc.close()

    ocr_boxes = []
    for pno in range(1, 17):
        cf = OCR_CACHE / f'{sh12}_p{pno:03d}_dpi150.json'
        for b in json.loads(cf.read_text(encoding='utf-8'))['boxes']:
            ocr_boxes.append((pno, b['yc'], b['xc'], b['text']))

    ocr_texts = []
    for i, (_seq, sp, sy) in enumerate(q_anchors):
        ep, ey = (q_anchors[i + 1][1], q_anchors[i + 1][2]) if i + 1 < len(q_anchors) else (16, 1e9)
        chunk = [t for p, yc, _xc, t in sorted(ocr_boxes) if (p > sp or (p == sp and yc >= sy - 5)) and (p < ep or (p == ep and yc < ey - 5))]
        ocr_texts.append(re.sub(r'\s+', ' ', ' '.join(chunk)).casefold().strip())

    cache_file_rel, cache_rows = _load_paper_cache(2020, 'Standard Set')
    ar_by_label = {
        r['original_label']: r
        for r in json.loads((META / 'archive-records.json').read_text(encoding='utf-8'))
        if r['exam'] == 'GATE' and r['branch'] == 'CS' and r['year'] == 2020
    }
    ctexts = [_norm_for_tfidf(c.get('text', '') + ' ' + ' '.join(c.get('options') or [])) for c in cache_rows]
    mat = TfidfVectorizer(analyzer='char', ngram_range=(3, 4)).fit_transform(ocr_texts + ctexts)
    sim = (mat[:65] @ mat[65:].T).toarray()

    records = []
    for k in key_list:
        n = k['number']
        b = pdf_blocks[n]
        rule = parse_key(k['official_key_raw'], k['type'])
        c_ans, min_a, max_a, tol, ans_ok, b_issues = evaluate_answer_and_boundaries(k['type'], rule, k['marks'])

        row = sim[n - 1]
        j = int(row.argmax())
        val = float(row[j])
        margin = val - float(sorted(row)[-2])
        recip = int(sim[:, j].argmax()) == (n - 1)
        strong = val >= 0.45 and margin >= 0.12 and recip

        q_reasons = []
        discrepancies = []
        arch_rec = None
        matched_cache = None
        if strong:
            matched_cache = cache_rows[j]
            arch_rec = ar_by_label.get(f"Q{matched_cache.get('number')}")
            id_matched = True
            id_method = 'ocr_stem_reciprocal_tfidf'
            if arch_rec and arch_rec['marks'] != k['marks']:
                q_reasons.append('marks_differ_official_vs_archive')
            if arch_rec and ((arch_rec['subject'] == 'General Aptitude') != (k['section'] == 'GA')):
                q_reasons.append('ga_classification_differs')
            if arch_rec and arch_rec['type'] != k['type']:
                q_reasons.append('type_differs_official_vs_archive')
            sid, cid, tid, tax_notes, is_fb = map_archive_taxonomy(
                arch_rec['subject'], arch_rec['chapter'], arch_rec['topic'], valid_triples
            ) if arch_rec else (('aptitude' if k['section'] == 'GA' else None), None, None, [], False)
            discrepancies.extend(tax_notes)
            if sid is None:
                q_reasons.append('taxonomy_unmapped')
        else:
            id_matched = False
            id_method = 'official_text_key_with_unmatched_ocr_stem'
            q_reasons.append('identity_unresolved_ocr_below_threshold')
            discrepancies.append(f'ocr_tfidf (sim={val:.3f}, margin={margin:.3f}, reciprocal={recip})')
            sid, cid, tid = ('aptitude', None, None) if k['section'] == 'GA' else (None, None, None)

        if len(b['raster_images']) > 0:
            q_reasons.append('raster_diagram_extraction_required')
        q_reasons.extend(b_issues)

        options = (
            [{'id': lbl, 'text': None, 'archiveOrderedHash': None} for lbl in ('A', 'B', 'C', 'D')]
            if k['type'] in ('MCQ', 'MSQ')
            else []
        )
        rec = _build_base_record(
            slug='2020-cs', n=n, year=2020, session='CS', set_label='Standard Set',
            sid=sid, cid=cid, tid=tid, typ=k['type'], marks=k['marks'], options=options,
            correct_ans=c_ans, min_ans=min_a, max_ans=max_a, tol=tol,
            section=k['section'], section_qn=k['section_number'],
            arch_num=(matched_cache.get('number') if matched_cache else None),
            arch_id=(arch_rec['archive_id'] if arch_rec else None),
            official_key_raw=k['official_key_raw'], answer_rule=rule,
            paper_doc=paper_doc, key_doc=paper_doc,
            paper_page=b['paper_page'], paper_pages=b['paper_pages'], key_page=k['key_page'],
            official_session_num=k.get('session'),
            has_raster=len(b['raster_images']) > 0, raster_images=b['raster_images'],
            fig_cue=b['figure_cue'], has_vector_curves=b['has_vector_curves'],
            third_party_img_refs=(arch_rec['image_references'] if arch_rec else []),
            status=('quarantined' if q_reasons else 'key_and_identity_verified_pending_content_review'),
            is_quarantined=len(q_reasons) > 0, quarantine_reasons=q_reasons,
            key_verified=True, identity_matched=id_matched, identity_method=id_method,
            type_validated=True, marks_validated=True,
            option_order_ok=(b['option_sequence'] == ['A', 'B', 'C', 'D'] if k['type'] in ('MCQ', 'MSQ') else None),
            nat_ok=(ans_ok if k['type'] == 'NAT' else None),
            manual_review_required=True, manual_reasons=list(q_reasons),
            discrepancies=discrepancies, format_adapter='embedded_section_scoped_ocr_stems',
        )
        if matched_cache:
            rec['official']['cacheFile'] = cache_file_rel
            rec['official']['cacheId'] = matched_cache.get('id')
        rec['verification']['keySource'] = 'official_text_layer'
        records.append(rec)

    dump(META / 'canonical-2020-cs.json', records)
    return records


def _build_from_ocr_keys(year, session, set_label, paper_doc, key_doc, ocr_rows, paper_pages_span, all_docs):
    """Build quarantined canonical records from refined OCR key pilot outputs (2019, 2021)."""
    slug = f'{year}-{session.lower()}'
    dup_check = Counter((r['section'], r['sectionQuestionNumber']) for r in ocr_rows)
    records = []
    for r in ocr_rows:
        n = r['officialNumber']
        typ = r['type']
        marks = r['marks']
        rule = r['answerRule']
        c_ans, min_a, max_a, tol, ans_ok, b_issues = evaluate_answer_and_boundaries(typ, rule, marks)
        q_reasons = ['scanned_pdf_no_text_layer', 'ocr_key_candidate_unverified']
        if r['manualReviewRequired']:
            q_reasons.extend([f for f in r['ambiguousFlags'] if f not in q_reasons])
        if dup_check[(r['section'], r['sectionQuestionNumber'])] > 1:
            q_reasons.append('duplicate_section_qno_ocr_collision')
        q_reasons.extend(b_issues)

        options = [{'id': lbl, 'text': None, 'archiveOrderedHash': None} for lbl in ('A', 'B', 'C', 'D')] if typ in ('MCQ', 'MSQ') else []
        rec = _build_base_record(
            slug=slug, n=n, year=year, session=session, set_label=set_label,
            sid=('aptitude' if r['section'] == 'GA' else None), cid=None, tid=None,
            typ=typ, marks=marks, options=options,
            correct_ans=c_ans, min_ans=min_a, max_ans=max_a, tol=tol,
            section=r['section'], section_qn=r['sectionQuestionNumber'],
            arch_num=None, arch_id=None,
            official_key_raw=r['officialKeyRaw'], answer_rule=rule,
            paper_doc=paper_doc, key_doc=key_doc,
            paper_page=paper_pages_span[0], paper_pages=paper_pages_span,
            key_page=r['provenance']['keyPage'], official_session_num=r['sessionNumber'],
            has_raster=True, raster_images=[], fig_cue=False, has_vector_curves=False,
            third_party_img_refs=[], status='quarantined', is_quarantined=True,
            quarantine_reasons=q_reasons, key_verified=False, identity_matched=False,
            identity_method='ocr_key_candidate_pending_human_confirmation',
            type_validated=True, marks_validated=True,
            option_order_ok=None, nat_ok=(ans_ok if typ == 'NAT' else None),
            manual_review_required=True, manual_reasons=['verify_ocr_key_and_transcribe_scanned_stem'],
            discrepancies=r['provenance'].get('recrop450DpiNotes', []),
            format_adapter='ocr_key_candidate_adapter',
        )
        rec['verification']['keySource'] = 'ocr_candidate'
        rec['verification']['ocrConfidence'] = r['ocrConfidence']
        records.append(rec)
    dump(META / f'canonical-{slug}.json', records)
    return records


def _build_2007_2011(all_docs):
    """Build honest quarantined provenance records for 2007-2011 (scanned, no official keys)."""
    specs = [
        (2011, '2011-paper-cs_2011.pdf', 65),
        (2010, '2010-paper-CS2010.pdf', 65),
        (2009, '2009-paper-CS2009.pdf', 60),
        (2008, '2008-paper-CS2008.pdf', 85),
        (2007, '2007-paper-CS2007.pdf', 85),
    ]
    all_recs = []
    for year, fn, exp_cnt in specs:
        p = DOC / fn
        pdoc = _infer_doc_meta(p, year, 'paper', all_docs)
        info = inspect_pdf_text_and_sessions(p)
        pages = list(range(1, info['page_count'] + 1))
        cache_rel, cache_rows = _load_paper_cache(year, 'Standard Set')
        slug = f'{year}-cs'
        recs = []
        for n in range(1, exp_cnt + 1):
            rec = _build_base_record(
                slug=slug, n=n, year=year, session='CS', set_label='Standard Set',
                sid=None, cid=None, tid=None, typ=None, marks=None, options=[],
                correct_ans=None, min_ans=None, max_ans=None, tol=None,
                section=None, section_qn=None, arch_num=None, arch_id=None,
                official_key_raw=None, answer_rule=None,
                paper_doc=pdoc, key_doc=pdoc,
                paper_page=1, paper_pages=pages, key_page=None, official_session_num=None,
                has_raster=True, raster_images=[], fig_cue=False, has_vector_curves=False,
                third_party_img_refs=[], status='quarantined', is_quarantined=True,
                quarantine_reasons=['scanned_pdf_no_text_layer', 'no_official_key_published'],
                key_verified=False, identity_matched=False,
                identity_method='official_scanned_pdf_provenance_only',
                type_validated=False, marks_validated=False,
                option_order_ok=None, nat_ok=None,
                manual_review_required=True,
                manual_reasons=['scanned_paper_ocr_and_authoritative_key_required'],
                discrepancies=[f'supporting_third_party_cache_rows={len(cache_rows)} (not used as official evidence)'],
                format_adapter='scanned_no_official_key',
            )
            rec['verification']['keySource'] = 'none_published'
            rec['official']['cacheFile'] = cache_rel
            recs.append(rec)
        dump(META / f'canonical-{slug}.json', recs)
        all_recs.extend(recs)
    return all_recs


def main():
    import jsonschema

    all_docs = _all_doc_manifests()
    valid_triples = load_valid_triples()

    # 1. Existing validated batches (2022-2026 = 520, updated 2012-2018 = 650)
    recs_2022_2026 = json.loads((META / 'canonical-2022-2026.json').read_text(encoding='utf-8'))
    for r in recs_2022_2026:
        r['verification'].setdefault('keySource', 'official_text_layer')
    recs_2012_2018 = json.loads((META / 'canonical-2012-2018.json').read_text(encoding='utf-8'))
    for r in recs_2012_2018:
        r['verification'].setdefault('keySource', 'official_text_layer')

    # Keep 2018 from canonical-2012-2018 (superseding older 2018-2021 batch)
    recs_2018_plus_2012_2017 = recs_2012_2018

    # 2. Build 2021 CS1 & CS2 from refined OCR key pilot
    k21 = json.loads((META / 'ocr-pilot-2021-keys.json').read_text(encoding='utf-8'))['records']
    p21_doc = _infer_doc_meta(DOC / '2021-paper-cs_2021.pdf', 2021, 'paper', all_docs)
    k21_doc = _infer_doc_meta(DOC / '2021-key-cs_merged_2021.pdf', 2021, 'key', all_docs)
    recs_2021_cs1 = _build_from_ocr_keys(2021, 'CS1', 'Set 1', p21_doc, k21_doc, [r for r in k21 if r['sessionNumber'] == 5], list(range(2, 45)), all_docs)
    recs_2021_cs2 = _build_from_ocr_keys(2021, 'CS2', 'Set 2', p21_doc, k21_doc, [r for r in k21 if r['sessionNumber'] == 6], list(range(46, 92)), all_docs)

    # 3. Build 2020 CS with cached OCR stem matching
    recs_2020 = _build_2020_with_ocr_stems(all_docs, valid_triples)

    # 4. Build 2019 CS from refined OCR key pilot
    k19 = json.loads((META / 'ocr-pilot-2019-keys.json').read_text(encoding='utf-8'))['records']
    p19_doc = _infer_doc_meta(DOC / '2019-paper-cs_2019.pdf', 2019, 'paper', all_docs)
    recs_2019 = _build_from_ocr_keys(2019, 'CS', 'Standard Set', p19_doc, p19_doc, k19, list(range(1, 17)), all_docs)

    # 5. Build 2015 Sets 1-3 (deterministic green-tick + inline NAT)
    recs_2015 = _build_2015_sets(all_docs)

    # 6. Build 2007-2011 scanned provenance records
    recs_2007_2011 = _build_2007_2011(all_docs)

    # Consolidate in clean descending chronological order (2026 -> 2007)
    # Note: recs_2012_2018 starts with 2018 then 2017..2012
    recs_2018 = [r for r in recs_2018_plus_2012_2017 if r['year'] == 2018]
    recs_2012_2017 = [r for r in recs_2018_plus_2012_2017 if r['year'] < 2018]

    master = (
        recs_2022_2026
        + recs_2021_cs1
        + recs_2021_cs2
        + recs_2020
        + recs_2019
        + recs_2018
        + recs_2012_2017[:130]   # 2017 CS1, CS2
        + recs_2012_2017[130:260] # 2016 CS1, CS2
        + recs_2015
        + recs_2012_2017[260:]    # 2014 CS1-3, 2013, 2012
        + recs_2007_2011
    )

    # Deduplicate by id (updated 2018 already selected exclusively)
    seen_ids = set()
    deduped = []
    for r in master:
        assert r['id'] not in seen_ids, f"Duplicate ID: {r['id']}"
        seen_ids.add(r['id'])
        deduped.append(r)

    assert len(deduped) == 1985, f'Expected 1985 records (2007-2026), got {len(deduped)}'
    schema = json.loads((META / 'canonical-question-schema.json').read_text(encoding='utf-8'))

    # Global validation: schema, provenance, redistribution, marks, taxonomy, scoring
    by_ys = {}
    key_source_counts = Counter()
    reason_counts = Counter()
    subject_counts = Counter()
    type_counts = Counter()
    supported_for_scoring = []
    unsupported_scoring = []
    unparsed_no_key = 0
    quarantined_list = []

    for r in deduped:
        jsonschema.validate(r, schema)
        # Strict provenance & redistribution checks
        assert r['source']['paperPath'] and r['source']['paperSha256'] and r['source']['contentLocator']
        assert r['redistribution']['permissionStatus'] == 'unresolved'
        assert r['statement'] is None and r['diagram'] is None and r['hint'] is None and r['explanation'] is None
        assert r['verifiedPyq'] is False

        key_source_counts[r['verification'].get('keySource', 'unknown')] += 1
        type_counts[str(r['type'])] += 1
        subject_counts[r['subjectId'] or 'unassigned_null'] += 1

        ys_key = f"{r['year']}-{r['session']}"
        g = by_ys.setdefault(ys_key, {
            'year': r['year'], 'session': r['session'], 'total': 0,
            'marksSum': 0, 'reconciledNonQuarantined': 0, 'quarantined': 0,
            'keySource': r['verification'].get('keySource'),
            'identityMatched': 0,
        })
        g['total'] += 1
        g['marksSum'] += (r['marks'] or 0)
        if r['verification']['identityMatched']:
            g['identityMatched'] += 1
        if r['verification']['quarantined']:
            g['quarantined'] += 1
            for rs in r['verification']['quarantineReasons']:
                reason_counts[rs.split(':')[0]] += 1
            quarantined_list.append({
                'id': r['id'], 'year': r['year'], 'session': r['session'],
                'reasons': r['verification']['quarantineReasons'],
            })
        else:
            g['reconciledNonQuarantined'] += 1

        rule = r['official']['answerRule']
        if not r['type'] or not rule:
            unparsed_no_key += 1
        elif rule['kind'] in ('marks_to_all', 'withdrawn', 'manual_review') or len(rule.get('alternatives', [])) > 1 or len(rule.get('ranges', [])) > 1:
            unsupported_scoring.append({'id': r['id'], 'type': r['type'], 'raw': r['official']['officialKeyRaw'], 'kind': rule['kind']})
        else:
            supported_for_scoring.append(r)

    # Validate GATEOS gateScoring.js on all supported records
    node_js = """
import fs from 'fs';
import { evaluateQuestionResponse, formatCorrectAnswer } from './GATECS/src/utils/gateScoring.js';
const qs = JSON.parse(fs.readFileSync(0, 'utf8'));
let passed = 0;
for (const q of qs) {
  const ev = evaluateQuestionResponse(q, q.type === 'NAT' ? String(q.correctAnswer) : q.correctAnswer);
  if (!ev.isCorrect || ev.score !== q.marks) throw new Error('Scoring failed for ' + q.id);
  if (!formatCorrectAnswer(q)) throw new Error('Format failed for ' + q.id);
  if (q.type === 'NAT') {
    if (!evaluateQuestionResponse(q, String(q.minAnswer)).isCorrect) throw new Error('min fail ' + q.id);
    if (!evaluateQuestionResponse(q, String(q.maxAnswer)).isCorrect) throw new Error('max fail ' + q.id);
    if (evaluateQuestionResponse(q, String(q.minAnswer - 0.01)).isCorrect) throw new Error('below min pass ' + q.id);
    if (evaluateQuestionResponse(q, String(q.maxAnswer + 0.01)).isCorrect) throw new Error('above max pass ' + q.id);
  }
  passed++;
}
console.log(JSON.stringify({ passed }));
"""
    res = subprocess.run(
        ['node', '--input-type=module', '-e', node_js],
        cwd=ROOT.parent,
        input=json.dumps(supported_for_scoring),
        capture_output=True,
        text=True,
        check=True,
    )
    scoring_passed = json.loads(res.stdout)['passed']

    dump(META / 'canonical-2007-2026.json', deduped)
    dump(REPORT / 'master-2007-2026-quarantine.json', {
        'totalRecords': len(deduped),
        'quarantinedCount': len(quarantined_list),
        'reconciledNonQuarantined': len(deduped) - len(quarantined_list),
        'reasonCounts': dict(reason_counts.most_common()),
        'items': quarantined_list,
    })

    val_report = {
        'range': '2007-2026',
        'papersProcessed': len(by_ys),
        'totalRecords': len(deduped),
        'uniqueIds': len(seen_ids),
        'duplicateIds': 0,
        'schemaValidationPassed': True,
        'provenanceAndRedistributionChecksPassed': True,
        'reconciledNonQuarantined': len(deduped) - len(quarantined_list),
        'quarantinedCount': len(quarantined_list),
        'keySourceCounts': dict(key_source_counts),
        'typeCounts': dict(type_counts),
        'subjectCounts': dict(subject_counts.most_common()),
        'quarantineReasonCounts': dict(reason_counts.most_common()),
        'scoringValidation': {
            'supportedAndPassed': scoring_passed,
            'unsupportedScoringCasesCount': len(unsupported_scoring),
            'unparsedNoOfficialKeyCount': unparsed_no_key,
            'unsupportedScoringCases': unsupported_scoring,
        },
        'yearSessionCoverage': list(by_ys.values()),
    }
    dump(REPORT / 'master-2007-2026-validation.json', val_report)
    print(json.dumps({k: v for k, v in val_report.items() if k != 'yearSessionCoverage'}, indent=2))


if __name__ == '__main__':
    main()
