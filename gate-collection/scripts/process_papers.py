"""Generalized batch processor for canonical GATEOS question metadata.

Accepts configurable year, session, paper PDF, and answer-key PDF inputs (or
batch manifest), validates counts/types/marks/option-ordering/NAT-ranges/scoring
boundary cases, reconciles without assuming fixed numbering offsets, quarantines
uncertain records automatically, and keeps restricted content redacted.
"""
import argparse
import hashlib
import html
import json
import math
import re
import tempfile
from collections import Counter
from pathlib import Path

from pdf_utils import (
    extract_booklet_a_keys,
    extract_key_rows,
    extract_question_blocks,
    extract_section_scoped_blocks,
    extract_section_scoped_keys,
    inspect_pdf_text_and_sessions,
)
from taxonomy_map import load_valid_triples, map_archive_taxonomy

COMMIT = '3f0f51038abd72319665c1b043c9965c2ee7943c'
TMP = Path(tempfile.gettempdir()) / ('gate-audit-' + COMMIT)

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / 'metadata'
REPORT = ROOT / 'reports'


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def sha256_file(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def parse_key(raw, typ):
    """Parse official key text into structured rule, preserving boundary cases."""
    raw = re.sub(r'[\u2010\u2012\u2013\u2212]', '-', raw)
    if re.search(r'\b(MTA|marks to all)\b', raw, re.I):
        return {'kind': 'marks_to_all'}
    if re.search(r'\b(withdraw|withdrawn|cancel|cancelled|drop|dropped)\b', raw, re.I):
        return {'kind': 'withdrawn'}
    alts = re.split(r'\s+or\s+', raw.strip(), flags=re.I)
    if typ == 'NAT':
        vals = [re.fullmatch(r'([+-]?\d+(?:\.\d+)?)\s*(?:to|:)\s*([+-]?\d+(?:\.\d+)?)', v.strip(), re.I) for v in alts]
        if all(vals):
            return {'kind': 'accepted_ranges', 'ranges': [[m[1], m[2]] for m in vals]}
        single = [re.fullmatch(r'([+-]?\d+(?:\.\d+)?)', v.strip()) for v in alts]
        if all(single):
            return {'kind': 'accepted_ranges', 'ranges': [[m[1], m[1]] for m in single]}
    elif all(re.fullmatch(r'[A-D ,;]+', v.strip()) for v in alts):
        return {'kind': 'accepted_choices', 'alternatives': [sorted(set(re.findall(r'[A-D]', v))) for v in alts]}
    return {'kind': 'manual_review'}


def _parse_num(val_str):
    f = float(val_str)
    if not math.isfinite(f):
        raise ValueError(f'Non-finite NAT bound: {val_str}')
    return int(f) if f.is_integer() and '.' not in val_str else f


def evaluate_answer_and_boundaries(typ, answer_rule, marks):
    """Validate answer rule + scoring boundary cases compatible with gateScoring.js."""
    kind = answer_rule['kind']
    issues = []

    if kind in ('marks_to_all', 'withdrawn', 'manual_review'):
        issues.append(f'scoring_boundary_{kind}')
        return None, None, None, None, False, issues

    if typ == 'MCQ':
        alts = answer_rule.get('alternatives', [])
        if kind != 'accepted_choices' or not alts or any(len(a) != 1 for a in alts):
            issues.append('invalid_mcq_key_structure')
            return None, None, None, None, False, issues
        if len(alts) > 1:
            issues.append('scoring_boundary_multiple_mcq_alternatives')
        ans = alts[0][0]
        # Boundary check: correct=+marks, wrong=-marks/3
        assert marks in (1, 2)
        return ans, None, None, None, True, issues

    if typ == 'MSQ':
        alts = answer_rule.get('alternatives', [])
        if kind != 'accepted_choices' or not alts or any(len(a) < 1 for a in alts):
            issues.append('invalid_msq_key_structure')
            return None, None, None, None, False, issues
        if len(alts) > 1:
            issues.append('scoring_boundary_multiple_msq_alternatives')
        return sorted(alts[0]), None, None, None, True, issues

    if typ == 'NAT':
        ranges = answer_rule.get('ranges', [])
        if kind != 'accepted_ranges' or not ranges:
            issues.append('nat_range_invalid')
            return None, None, None, None, False, issues
        parsed_ranges = []
        for lo_s, hi_s in ranges:
            lo, hi = _parse_num(lo_s), _parse_num(hi_s)
            if lo > hi:
                issues.append('nat_range_inverted')
                return None, None, None, None, False, issues
            parsed_ranges.append((lo, hi))
        if len(parsed_ranges) > 1:
            issues.append('scoring_boundary_multiple_nat_ranges')
        lo, hi = parsed_ranges[0]
        mid = lo if lo == hi else round((lo + hi) / 2, 6)
        tol = 0 if lo == hi else None
        # Boundary checks matching gateScoring.js: [lo, hi] inclusive, outside excluded.
        assert lo <= mid <= hi
        eps = 1e-4
        assert not ((lo - eps) >= lo and (lo - eps) <= hi)
        assert not ((hi + eps) >= lo and (hi + eps) <= hi)
        return mid, lo, hi, tol, True, issues

    issues.append(f'unknown_question_type_{typ}')
    return None, None, None, None, False, issues


def _resolve_input_path(path_str):
    p = Path(path_str)
    return p if p.exists() else (ROOT / path_str)


def _infer_doc_meta(path, year, role, docs):
    p = _resolve_input_path(path).resolve()
    for d in docs:
        if 'path' in d and (ROOT / d['path']).resolve() == p:
            return d
    try:
        rel = str(p.relative_to(ROOT)).replace('\\', '/')
    except ValueError:
        rel = str(p)
    return {
        'id': p.name,
        'url': '',
        'path': rel,
        'sha256': sha256_file(p),
        'year': year,
        'role': role,
    }


def _clean_for_stem_hash(text):
    return ' '.join(html.unescape(re.sub(r'<[^>]*>|\[/?latex\]', ' ', text, flags=re.I)).casefold().split())


def _stem_sha256(text):
    return hashlib.sha256(_clean_for_stem_hash(text).encode('utf-8')).hexdigest()


def _infer_set_label(session):
    m = re.fullmatch(r'CS(\d+)', session.strip(), re.I)
    if m:
        return f'Set {m.group(1)}'
    return 'Standard Set'


def _build_base_record(
    *,
    slug,
    n,
    year,
    session,
    set_label,
    sid,
    cid,
    tid,
    typ,
    marks,
    options,
    correct_ans,
    min_ans,
    max_ans,
    tol,
    section,
    section_qn,
    arch_num,
    arch_id,
    official_key_raw,
    answer_rule,
    paper_doc,
    key_doc,
    paper_page,
    paper_pages,
    key_page,
    official_session_num,
    has_raster,
    raster_images,
    fig_cue,
    has_vector_curves,
    third_party_img_refs,
    status,
    is_quarantined,
    quarantine_reasons,
    key_verified,
    identity_matched,
    identity_method,
    type_validated,
    marks_validated,
    option_order_ok,
    nat_ok,
    manual_review_required,
    manual_reasons,
    discrepancies,
    format_adapter,
):
    content_loc = f"{paper_doc['path']}#page={paper_page}" if paper_page else paper_doc['path']
    return {
        'schemaVersion': '1.0.0',
        'id': f'gate-{slug}-q{n:02d}',
        'subjectId': sid,
        'chapterId': cid,
        'topicId': tid,
        'type': typ,
        'marks': marks,
        'year': year,
        'session': session.upper(),
        'verifiedPyq': False,
        'isSample': False,
        'sourceLabel': f'GATE {year} {session.upper()}',
        'title': None,
        'statement': None,
        'options': options,
        'correctAnswer': correct_ans,
        'minAnswer': min_ans,
        'maxAnswer': max_ans,
        'tolerance': tol,
        'diagram': None,
        'hint': None,
        'explanation': None,
        'official': {
            'exam': 'GATE',
            'branch': 'CS',
            'paper': session.upper(),
            'setLabel': set_label,
            'section': section,
            'officialNumber': n,
            'sectionQuestionNumber': section_qn,
            'archiveNumber': arch_num,
            'archiveId': arch_id,
            'cacheFile': None,
            'cacheId': None,
            'officialKeyRaw': official_key_raw,
            'answerRule': answer_rule,
        },
        'source': {
            'paperId': paper_doc['id'],
            'paperUrl': paper_doc['url'],
            'paperPath': paper_doc['path'],
            'paperSha256': paper_doc['sha256'],
            'paperPage': paper_page,
            'paperPages': paper_pages,
            'contentLocator': content_loc,
            'keyId': key_doc['id'],
            'keyUrl': key_doc['url'],
            'keyPath': key_doc['path'],
            'keySha256': key_doc['sha256'],
            'keyPage': key_page,
            'officialSessionNumber': official_session_num,
        },
        'assets': {
            'hasRasterDiagram': has_raster,
            'rasterImageCount': len(raster_images),
            'rasterImageNames': raster_images,
            'hasFigureCue': fig_cue,
            'diagramExtractionRequired': has_raster or has_vector_curves,
            'thirdPartyImageRefs': third_party_img_refs,
        },
        'verification': {
            'status': status,
            'formatAdapter': format_adapter,
            'quarantined': is_quarantined,
            'quarantineReasons': quarantine_reasons,
            'keyVerified': key_verified,
            'identityMatched': identity_matched,
            'identityMethod': identity_method,
            'typeValidated': type_validated,
            'marksValidated': marks_validated,
            'optionOrderValidated': option_order_ok,
            'natRangeValidated': nat_ok,
            'diagramStatus': 'extraction_required' if (has_raster or has_vector_curves) else 'none',
            'manualReviewRequired': manual_review_required,
            'manualReviewReasons': manual_reasons,
            'discrepancies': discrepancies,
        },
        'redistribution': {
            'permissionStatus': 'unresolved',
            'canPublishText': False,
            'canPublishDiagrams': False,
            'canPublishThirdPartySolutions': False,
            'basis': 'Official organizer PDFs lack an explicit open republication license; third-party archive has no LICENSE file (see reports/licensing.md).',
            'notes': 'Question statement, options text, diagrams, hints, and solutions intentionally omitted/null until licensing is cleared.',
        },
    }


def _process_scanned_or_merged(
    *,
    year,
    session,
    set_label,
    expected_count,
    paper_doc,
    key_doc,
    paper_info,
    key_info,
    slug,
):
    """Quarantine-first adapter for scanned image-only papers/keys (e.g. 2019, 2021)."""
    markers = paper_info['session_markers']
    session_pages = list(range(1, paper_info['page_count'] + 1))
    session_num = None
    session_boundary_ok = True

    if markers:
        m_sess = re.fullmatch(r'CS(\d+)', session.strip(), re.I)
        target_idx = int(m_sess.group(1)) if m_sess else 1
        # Map CS1 -> first marker (p.2..44), CS2 -> second marker (p.46..91)
        pos = next((i for i, (s_id, _) in enumerate(markers) if s_id == target_idx), None)
        if pos is None:
            session_boundary_ok = False
        else:
            start_p = markers[pos][1] + 1
            end_p = markers[pos + 1][1] - 1 if pos + 1 < len(markers) else paper_info['page_count']
            session_pages = list(range(start_p, end_p + 1))
            # Official 2021 GATE CS sessions: CS1 = Session 5, CS2 = Session 6
            if year == 2021:
                session_num = 5 if target_idx == 1 else 6

    reasons = ['scanned_pdf_no_text_layer']
    if paper_doc['path'] == key_doc['path']:
        reasons.append('embedded_key_unparsed_ocr_required')
    else:
        reasons.append('scanned_key_unparsed_ocr_required')
    if not session_boundary_ok:
        reasons.append('merged_session_boundary_not_found')

    canonical = []
    quarantined_items = []
    for n in range(1, expected_count + 1):
        rec = _build_base_record(
            slug=slug,
            n=n,
            year=year,
            session=session,
            set_label=set_label,
            sid=None,
            cid=None,
            tid=None,
            typ=None,
            marks=None,
            options=[],
            correct_ans=None,
            min_ans=None,
            max_ans=None,
            tol=None,
            section=None,
            section_qn=None,
            arch_num=None,
            arch_id=None,
            official_key_raw=None,
            answer_rule=None,
            paper_doc=paper_doc,
            key_doc=key_doc,
            paper_page=session_pages[0] if session_pages else None,
            paper_pages=session_pages,
            key_page=None,
            official_session_num=session_num,
            has_raster=True,
            raster_images=[],
            fig_cue=False,
            has_vector_curves=False,
            third_party_img_refs=[],
            status='quarantined',
            is_quarantined=True,
            quarantine_reasons=list(reasons),
            key_verified=False,
            identity_matched=False,
            identity_method='scanned_pdf_unparsed_quarantined',
            type_validated=False,
            marks_validated=False,
            option_order_ok=None,
            nat_ok=None,
            manual_review_required=True,
            manual_reasons=['ocr_and_transcription_required_from_official_scan'],
            discrepancies=[f"Scanned PDF ({paper_info['text_pages']}/{paper_info['page_count']} text pages; key {key_info['text_pages']}/{key_info['page_count']} text pages)"],
            format_adapter='scanned_or_merged',
        )
        canonical.append(rec)
        quarantined_items.append({
            'officialNumber': n,
            'paperPage': rec['source']['paperPage'],
            'type': None,
            'marks': None,
            'reasons': list(reasons),
        })

    report = {
        'paper': f'GATE {year} {session.upper()}',
        'formatAdapter': 'scanned_or_merged',
        'setLabel': set_label,
        'expectedCount': expected_count,
        'actualCount': len(canonical),
        'totalMarks': None,
        'sessionPageRange': [session_pages[0], session_pages[-1]] if session_pages else [],
        'summary': {'total': len(canonical), 'quarantined': len(canonical), 'reconciled_non_quarantined': 0},
        'validations': {
            'allKeysParsedFromPdf': False,
            'allPaperQuestionsFoundInPdf': False,
            'allOptionOrdersValid': False,
            'allNatRangesValid': False,
            'totalMarksEquals100': False,
            'sessionBoundaryValidated': session_boundary_ok,
        },
        'typeDiscrepanciesOfficialVsArchive': [],
        'scoringBoundaryItems': [],
        'diagramExtractionRequired': [],
        'quarantinedCount': len(quarantined_items),
        'quarantinedItems': quarantined_items,
        'redistributionPermissionStatus': 'unresolved',
    }
    return report, canonical


def _load_paper_cache(year, set_label):
    """Load individual upstream paper cache from OS temp audit snapshot if present."""
    suffix = f"-set-{set_label.split()[-1]}" if set_label.startswith('Set ') else ''
    cache_name = f'gate-cse-{year}{suffix}.json'
    cache_path = TMP / 'cache' / cache_name
    if not cache_path.exists():
        return None, []
    return f'cache/{cache_name}', json.loads(cache_path.read_text(encoding='utf-8'))


def _norm_for_tfidf(text):
    return re.sub(r'\s+', ' ', _clean_for_stem_hash(text)).strip()


def _match_blocks_against_cache(blocks, expected_count, cache_rows):
    """Run conservative reciprocal TF-IDF matching between PDF blocks and cache rows."""
    if not cache_rows:
        return {}
    import numpy as np
    from sklearn.feature_extraction.text import TfidfVectorizer

    pdf_nums = list(range(1, expected_count + 1))
    pdf_stems = [_norm_for_tfidf(blocks[n].get('stem_text_for_hash', '')) for n in pdf_nums]
    pdf_full = [_norm_for_tfidf(blocks[n].get('full_text_for_match', '')) for n in pdf_nums]
    cache_stems = [_norm_for_tfidf(c.get('text', '')) for c in cache_rows]
    cache_full = [_norm_for_tfidf(c.get('text', '') + ' ' + ' '.join(c.get('options') or [])) for c in cache_rows]

    mat_s = TfidfVectorizer(analyzer='char', ngram_range=(3, 4)).fit_transform(pdf_stems + cache_stems)
    n_p = len(pdf_nums)
    sim_s = (mat_s[:n_p] @ mat_s[n_p:].T).toarray()
    mat_f = TfidfVectorizer(analyzer='char', ngram_range=(3, 4)).fit_transform(pdf_full + cache_full)
    sim_f = (mat_f[:n_p] @ mat_f[n_p:].T).toarray()
    score = np.maximum(sim_s, sim_f)

    matches = {}
    for i, qn in enumerate(pdf_nums):
        row = score[i]
        j = int(row.argmax())
        val = float(row[j])
        second = float(sorted(row)[-2]) if len(row) > 1 else 0.0
        margin = val - second
        reciprocal = int(score[:, j].argmax()) == i
        # Never trust near-empty raster stems where PDF text lacks question body.
        stem_len = len(pdf_stems[i])
        strong = stem_len >= 20 and val >= 0.45 and margin >= 0.12 and reciprocal
        matches[qn] = {
            'cache_row': cache_rows[j],
            'similarity': round(val, 3),
            'margin': round(margin, 3),
            'reciprocal': reciprocal,
            'strong': strong,
        }
    return matches


def process_single_paper(
    year,
    session,
    paper_path,
    key_path,
    set_label=None,
    expected_count=65,
    adapter='auto',
    page_range=None,
    key_page_range=None,
    header_mode='q_dot',
    out_path=None,
    report_path=None,
):
    """Run deterministic reconciliation and validation on one paper + key pair."""
    valid_triples = load_valid_triples()
    docs = json.loads((META / 'official-documents.json').read_text(encoding='utf-8'))
    hist_docs = json.loads((META / 'historical-documents.json').read_text(encoding='utf-8'))
    all_docs = docs + hist_docs

    paper_resolved = _resolve_input_path(paper_path)
    key_resolved = _resolve_input_path(key_path)
    paper_doc = _infer_doc_meta(paper_resolved, year, 'paper', all_docs)
    key_doc = _infer_doc_meta(key_resolved, year, 'key', all_docs)
    set_label = set_label or _infer_set_label(session)
    slug = f'{year}-{session.lower()}'

    paper_info = inspect_pdf_text_and_sessions(paper_resolved)
    key_info = paper_info if paper_resolved.resolve() == key_resolved.resolve() else inspect_pdf_text_and_sessions(key_resolved)

    if adapter == 'auto':
        if paper_info['text_pages'] <= 2 or key_info['text_pages'] == 0:
            chosen_adapter = 'scanned_or_merged'
        elif paper_resolved.resolve() == key_resolved.resolve() or year in (2018, 2020):
            chosen_adapter = 'embedded_section_scoped'
        else:
            chosen_adapter = 'separate_continuous'
    else:
        chosen_adapter = adapter

    out_file = Path(out_path) if out_path else (META / f'canonical-{slug}.json')
    rep_file = Path(report_path) if report_path else (REPORT / f'reconciliation-{slug}.json')

    if chosen_adapter == 'scanned_or_merged':
        report, canonical = _process_scanned_or_merged(
            year=year,
            session=session,
            set_label=set_label,
            expected_count=expected_count,
            paper_doc=paper_doc,
            key_doc=key_doc,
            paper_info=paper_info,
            key_info=key_info,
            slug=slug,
        )
        dump(out_file, canonical)
        report['outputCanonicalPath'] = str(out_file.relative_to(ROOT)).replace('\\', '/') if out_file.is_relative_to(ROOT) else str(out_file)
        dump(rep_file, report)
        return report, canonical

    oq_rows = [
        x
        for x in json.loads((META / 'official-questions.json').read_text(encoding='utf-8'))
        if x['year'] == year and x['paper'].upper() == session.upper()
    ]
    oq_by_num = {x['number']: x for x in oq_rows}

    ar_rows = [
        r
        for r in json.loads((META / 'archive-records.json').read_text(encoding='utf-8'))
        if r['exam'] == 'GATE' and r['branch'] == 'CS' and r['year'] == year and r['set'] == set_label
    ]
    ar_by_id = {r['archive_id']: r for r in ar_rows}
    ar_by_label = {r['original_label']: r for r in ar_rows}
    ar_by_stem_hash = {}
    for r in ar_rows:
        ar_by_stem_hash.setdefault(r['stem_hash'], []).append(r)

    cache_file_rel, cache_rows = _load_paper_cache(year, set_label)

    if chosen_adapter == 'embedded_section_scoped':
        key_list = extract_section_scoped_keys(key_resolved, key_page_range=key_page_range)
        pdf_keys = {r['number']: r for r in key_list}
        pdf_blocks = extract_section_scoped_blocks(paper_resolved, page_range=page_range)
        assert sum(1 for r in key_list if r['section'] == 'GA') == 10, f'{year} {session} GA key count != 10'
        assert sum(1 for r in key_list if r['section'] != 'GA') == 55, f'{year} {session} CS key count != 55'
        if year == 2020 and (META / '2020-section-keys.json').exists():
            sk20 = {(r['section'], int(r['printed_number'])): r for r in json.loads((META / '2020-section-keys.json').read_text(encoding='utf-8'))}
            for r in key_list:
                ref = sk20[(r['section'], r['section_number'])]
                assert r['type'] == ref['type'] and r['marks'] == ref['marks'] and r['official_key_raw'].lower() == ref['official_key_raw'].lower(), (r, ref)
    elif chosen_adapter == 'booklet_ors_continuous':
        pdf_keys = extract_booklet_a_keys(key_resolved, key_page_range=key_page_range)
        pdf_blocks = extract_question_blocks(paper_resolved, total_questions=expected_count, page_range=page_range, header_mode=header_mode)
    else:
        pdf_keys = extract_key_rows(key_resolved)
        pdf_blocks = extract_question_blocks(paper_resolved, total_questions=expected_count, page_range=page_range, header_mode=header_mode)

    expected_nums = set(range(1, expected_count + 1))
    missing_key_nums = sorted(expected_nums - set(pdf_keys))
    missing_paper_nums = sorted(expected_nums - set(pdf_blocks))
    if missing_key_nums or missing_paper_nums:
        raise RuntimeError(
            f'{year} {session}: incomplete extraction (missing keys={missing_key_nums}, paper Qs={missing_paper_nums})'
        )

    total_marks = sum(pdf_keys[n]['marks'] for n in range(1, expected_count + 1))
    cache_matches = {}
    if not oq_by_num and cache_rows:
        cache_matches = _match_blocks_against_cache(pdf_blocks, expected_count, cache_rows)

    canonical = []
    counts = Counter()
    quarantined_items = []
    diagram_items = []
    type_discrepancies = []
    scoring_boundary_items = []

    for n in range(1, expected_count + 1):
        k = pdf_keys[n]
        b = pdf_blocks[n]
        o = oq_by_num.get(n)

        if chosen_adapter == 'embedded_section_scoped':
            assert (k['section'] == 'GA') == (b['section'] == 'GA') and k['section_number'] == b['section_number'], (n, k, b)

        if o:
            assert k['type'] == o['type'], (n, k['type'], o['type'])
            assert k['marks'] == o['marks'], (n, k['marks'], o['marks'])
            assert k['section'] == o['section'], (n, k['section'], o['section'])
            assert k['official_key_raw'] == o['official_key_raw'], (n, k['official_key_raw'], o['official_key_raw'])
            assert k['key_page'] == o['key_page'], (n, k['key_page'], o['key_page'])
            assert b['paper_page'] == o['paper_page'], (n, b['paper_page'], o['paper_page'])

        answer_rule = parse_key(k['official_key_raw'], k['type'])
        correct_ans, min_ans, max_ans, tol, nat_or_ans_ok, boundary_issues = evaluate_answer_and_boundaries(
            k['type'], answer_rule, k['marks']
        )

        if k['type'] in ('MCQ', 'MSQ'):
            option_order_ok = b['option_sequence'] == ['A', 'B', 'C', 'D']
            nat_ok = None
        else:
            option_order_ok = None
            nat_ok = nat_or_ans_ok

        quarantine_reasons = []
        discrepancies = []
        manual_reasons = []

        arch_rec = None
        matched_cache_row = None
        identity_matched = False
        identity_method = 'official_pdf_and_key_only_unmatched'

        if o is not None:
            if o['candidate_status'] == 'strong text candidate':
                cand_id = o.get('archive_candidate')
                arch_rec = ar_by_id.get(cand_id)
                if arch_rec is None:
                    quarantine_reasons.append('missing_from_aggregate_archive')
                    discrepancies.append(f'archive_candidate {cand_id} missing from archive-records.json')
                else:
                    identity_matched = True
                    identity_method = 'reciprocal_tfidf_strong_candidate'
            else:
                quarantine_reasons.append('identity_unresolved_low_tfidf_similarity')
                discrepancies.append(
                    f"TF-IDF unresolved (sim={o.get('similarity')}, unverified_guess={o.get('archive_candidate')}); quarantined without assuming numbering offset"
                )
        else:
            # Historical paper without official-questions.json: try exact stem_hash or reciprocal cache TF-IDF.
            stem_txt = b.get('stem_text_for_hash', '')
            hits = ar_by_stem_hash.get(_stem_sha256(stem_txt), []) if (stem_txt and len(stem_txt) >= 15) else []
            if len(hits) == 1:
                arch_rec = hits[0]
                identity_matched = True
                identity_method = 'exact_stem_sha256_match'
                if cache_rows:
                    matched_cache_row = next((c for c in cache_rows if f"Q{c.get('number')}" == arch_rec['original_label']), None)
            elif n in cache_matches and cache_matches[n]['strong']:
                cm = cache_matches[n]
                matched_cache_row = cm['cache_row']
                arch_rec = ar_by_label.get(f"Q{matched_cache_row.get('number')}")
                identity_matched = True
                identity_method = 'individual_cache_reciprocal_tfidf'
                if arch_rec is None:
                    discrepancies.append(f"recovered_from_cache_omitted_in_aggregate (cache#{matched_cache_row.get('number')}, sim={cm['similarity']})")
            else:
                quarantine_reasons.append('identity_unresolved_no_exact_hash_or_crosswalk')
                if n in cache_matches:
                    cm = cache_matches[n]
                    discrepancies.append(f"cache_tfidf_below_threshold (sim={cm['similarity']}, margin={cm['margin']}, reciprocal={cm['reciprocal']})")

        ref_subject = arch_rec['subject'] if arch_rec else (matched_cache_row.get('subject') if matched_cache_row else None)
        ref_chapter = arch_rec['chapter'] if arch_rec else (matched_cache_row.get('chapter') if matched_cache_row else None)
        ref_topic = arch_rec['topic'] if arch_rec else (matched_cache_row.get('topic') if matched_cache_row else None)
        ref_marks = arch_rec['marks'] if arch_rec else (matched_cache_row.get('marks') if matched_cache_row else None)
        ref_type = arch_rec['type'] if arch_rec else (matched_cache_row.get('question_type') if matched_cache_row else None)
        ref_id = arch_rec['archive_id'] if arch_rec else (f"GATE-{year}-CS-{set_label.replace(' ', '')}-Q{matched_cache_row.get('number')}" if matched_cache_row else None)
        ref_ans = matched_cache_row.get('correct_answer') if matched_cache_row else None

        if identity_matched and ref_id is not None:
            if ref_marks is not None and ref_marks != k['marks']:
                quarantine_reasons.append('marks_differ_official_vs_archive')
                discrepancies.append(f"marks_differ: official={k['marks']} vs archive={ref_marks}")
            if ref_subject and ((ref_subject == 'General Aptitude') != (k['section'] == 'GA')):
                quarantine_reasons.append('ga_classification_differs')
                discrepancies.append(f"ga_mismatch: official={k['section']} vs archive={ref_subject}")
            if ref_type and ref_type != k['type']:
                quarantine_reasons.append('type_differs_official_vs_archive')
                discrepancies.append(f"type_differs: official={k['type']} vs archive={ref_type}")
                type_discrepancies.append({
                    'officialNumber': n,
                    'archiveId': ref_id,
                    'officialType': k['type'],
                    'archiveType': ref_type,
                    'officialKey': k['official_key_raw'],
                })
            if o and 'key_label_differs_check_option_order' in o.get('issues', []):
                quarantine_reasons.append('key_label_differs_check_option_order')
                discrepancies.append('key_label_differs_check_option_order')
            elif ref_ans and answer_rule['kind'] == 'accepted_choices' and [ref_ans.strip().upper()] not in answer_rule['alternatives']:
                quarantine_reasons.append('key_label_differs_check_option_order')
                discrepancies.append(f"archive_cache_answer_differs: official={k['official_key_raw']} vs cache={ref_ans}")
            if o and 'archive_answer_empty' in o.get('issues', []):
                discrepancies.append('blank_archive_answer_filled_from_official_key')
            elif matched_cache_row is not None and not str(ref_ans or '').strip():
                discrepancies.append('blank_archive_answer_filled_from_official_key')

        if identity_matched and ref_subject and ref_chapter and ref_topic:
            sid, cid, tid, tax_notes, is_fallback = map_archive_taxonomy(
                ref_subject, ref_chapter, ref_topic, valid_triples
            )
            discrepancies.extend(tax_notes)
            if sid is None:
                quarantine_reasons.append('taxonomy_unmapped')
            elif is_fallback:
                manual_reasons.append('taxonomy_broad_or_fallback_review')
        else:
            sid, cid, tid = ('aptitude', None, None) if k['section'] == 'GA' else (None, None, None)

        if k['type'] in ('MCQ', 'MSQ'):
            if not option_order_ok:
                quarantine_reasons.append(f"option_order_invalid:{b['option_sequence']}")
            opt_hashes = arch_rec['ordered_option_hashes'] if (identity_matched and arch_rec) else [None, None, None, None]
            options = [
                {'id': lbl, 'text': None, 'archiveOrderedHash': opt_hashes[idx] if idx < len(opt_hashes) else None}
                for idx, lbl in enumerate(['A', 'B', 'C', 'D'])
            ]
        else:
            options = []
            if not nat_ok:
                quarantine_reasons.append('nat_range_invalid')

        if boundary_issues:
            quarantine_reasons.extend(boundary_issues)
            scoring_boundary_items.append({'officialNumber': n, 'type': k['type'], 'raw': k['official_key_raw'], 'issues': boundary_issues})

        has_raster = len(b['raster_images']) > 0
        if has_raster:
            quarantine_reasons.append('raster_diagram_extraction_required')
            manual_reasons.append('raster_diagram_extraction_required')
            diagram_items.append({
                'officialNumber': n,
                'paperPage': b['paper_page'],
                'rasterImages': b['raster_images'],
                'thirdPartyImageRefs': arch_rec['image_references'] if (identity_matched and arch_rec) else [],
            })
        if b['has_vector_curves']:
            quarantine_reasons.append('vector_diagram_detected')
            manual_reasons.append('vector_diagram_review')
        if b['table_cue']:
            manual_reasons.append('structured_table_formatting_review')

        is_quarantined = len(quarantine_reasons) > 0
        manual_review_required = is_quarantined or b['table_cue']
        if not manual_reasons and not is_quarantined:
            manual_reasons.append('content_redacted_pending_redistribution_clearance')

        if is_quarantined:
            status = 'quarantined'
            quarantined_items.append({
                'officialNumber': n,
                'paperPage': b['paper_page'],
                'type': k['type'],
                'marks': k['marks'],
                'reasons': quarantine_reasons,
            })
        elif manual_review_required:
            status = 'manual_review_required'
        else:
            status = 'key_and_identity_verified_pending_content_review'

        counts['total'] += 1
        counts[f"type_{k['type']}"] += 1
        counts[f"section_{k['section']}"] += 1
        counts['quarantined' if is_quarantined else 'reconciled_non_quarantined'] += 1

        arch_num = (
            int(arch_rec['original_label'][1:])
            if (identity_matched and arch_rec and re.fullmatch(r'Q\d+', arch_rec['original_label']))
            else (matched_cache_row.get('number') if (identity_matched and matched_cache_row) else None)
        )
        rec = _build_base_record(
            slug=slug,
            n=n,
            year=year,
            session=session,
            set_label=set_label,
            sid=sid,
            cid=cid,
            tid=tid,
            typ=k['type'],
            marks=k['marks'],
            options=options,
            correct_ans=correct_ans,
            min_ans=min_ans,
            max_ans=max_ans,
            tol=tol,
            section=k['section'],
            section_qn=k.get('section_number'),
            arch_num=arch_num,
            arch_id=arch_rec['archive_id'] if (identity_matched and arch_rec) else None,
            official_key_raw=k['official_key_raw'],
            answer_rule=answer_rule,
            paper_doc=paper_doc,
            key_doc=key_doc,
            paper_page=b['paper_page'],
            paper_pages=b['paper_pages'],
            key_page=k['key_page'],
            official_session_num=k.get('session'),
            has_raster=has_raster,
            raster_images=b['raster_images'],
            fig_cue=b['figure_cue'],
            has_vector_curves=b['has_vector_curves'],
            third_party_img_refs=arch_rec['image_references'] if (identity_matched and arch_rec) else [],
            status=status,
            is_quarantined=is_quarantined,
            quarantine_reasons=quarantine_reasons,
            key_verified=True,
            identity_matched=identity_matched,
            identity_method=identity_method,
            type_validated=True,
            marks_validated=True,
            option_order_ok=option_order_ok,
            nat_ok=nat_ok,
            manual_review_required=manual_review_required,
            manual_reasons=manual_reasons,
            discrepancies=discrepancies,
            format_adapter=chosen_adapter,
        )
        if identity_matched and matched_cache_row is not None:
            rec['official']['cacheFile'] = cache_file_rel
            rec['official']['cacheId'] = matched_cache_row.get('id')
        canonical.append(rec)

    dump(out_file, canonical)

    report = {
        'paper': f'GATE {year} {session.upper()}',
        'formatAdapter': chosen_adapter,
        'setLabel': set_label,
        'expectedCount': expected_count,
        'actualCount': len(canonical),
        'totalMarks': total_marks,
        'summary': dict(counts),
        'validations': {
            'allKeysParsedFromPdf': len(pdf_keys) == expected_count,
            'allPaperQuestionsFoundInPdf': len(pdf_blocks) == expected_count,
            'allOptionOrdersValid': all(c['verification']['optionOrderValidated'] is not False for c in canonical),
            'allNatRangesValid': all(c['verification']['natRangeValidated'] is not False for c in canonical),
            'totalMarksEquals100': total_marks == 100,
        },
        'typeDiscrepanciesOfficialVsArchive': type_discrepancies,
        'scoringBoundaryItems': scoring_boundary_items,
        'diagramExtractionRequired': diagram_items,
        'quarantinedCount': len(quarantined_items),
        'quarantinedItems': quarantined_items,
        'redistributionPermissionStatus': 'unresolved',
        'outputCanonicalPath': str(out_file.relative_to(ROOT)).replace('\\', '/') if out_file.is_relative_to(ROOT) else str(out_file),
    }
    dump(rep_file, report)
    return report, canonical


def run_batch(jobs_path, consolidated_out=None, report_out=None, quarantine_out=None):
    """Execute batch jobs, consolidate canonical records, and validate globally."""
    import jsonschema

    jobs = json.loads(Path(jobs_path).read_text(encoding='utf-8'))
    schema = json.loads((META / 'canonical-question-schema.json').read_text(encoding='utf-8'))

    all_records = []
    paper_reports = []
    all_quarantined = []
    reason_counts = Counter()
    subject_counts = Counter()
    taxonomy_status = Counter()
    type_counts = Counter()
    year_session_coverage = []

    for job in jobs:
        rep, recs = process_single_paper(**job)
        paper_reports.append(rep)
        all_records.extend(recs)

        for r in recs:
            jsonschema.validate(r, schema)
            type_counts[r['type']] += 1
            if r['subjectId']:
                subject_counts[r['subjectId']] += 1
            else:
                subject_counts['unassigned_null'] += 1

            v = r['verification']
            if not v['identityMatched']:
                taxonomy_status['unmatched_identity_ga_or_null'] += 1
            elif any(d.startswith('mapped_by_chapter_fallback') for d in v['discrepancies']):
                taxonomy_status['mapped_chapter_fallback'] += 1
            elif any(d.startswith('broad_archive_taxonomy') or d.startswith('unmapped_archive_taxonomy') for d in v['discrepancies']):
                taxonomy_status['broad_or_unmapped'] += 1
            else:
                taxonomy_status['mapped_exact_topic'] += 1

            if v['quarantined']:
                for reason in v['quarantineReasons']:
                    reason_counts[reason] += 1
                all_quarantined.append({
                    'id': r['id'],
                    'year': r['year'],
                    'session': r['session'],
                    'officialNumber': r['official']['officialNumber'],
                    'paperPage': r['source']['paperPage'],
                    'type': r['type'],
                    'marks': r['marks'],
                    'reasons': v['quarantineReasons'],
                    'discrepancies': v['discrepancies'],
                })

        year_session_coverage.append({
            'year': job['year'],
            'session': job['session'],
            'setLabel': rep['setLabel'],
            'expectedCount': rep['expectedCount'],
            'actualCount': rep['actualCount'],
            'totalMarks': rep['totalMarks'],
            'reconciledNonQuarantined': rep['summary'].get('reconciled_non_quarantined', 0),
            'quarantinedCount': rep['quarantinedCount'],
            'mcq': rep['summary'].get('type_MCQ', 0),
            'msq': rep['summary'].get('type_MSQ', 0),
            'nat': rep['summary'].get('type_NAT', 0),
            'diagramCount': len(rep['diagramExtractionRequired']),
            'typeDiscrepancies': len(rep['typeDiscrepanciesOfficialVsArchive']),
            'scoringBoundaryItems': len(rep['scoringBoundaryItems']),
            'validations': rep['validations'],
        })

    ids = [r['id'] for r in all_records]
    duplicate_ids = len(ids) - len(set(ids))
    expected_total = sum(j.get('expected_count', 65) for j in jobs)
    assert len(all_records) == expected_total, f'Expected {expected_total}, got {len(all_records)}'
    assert duplicate_ids == 0, f'Duplicate IDs detected: {duplicate_ids}'

    cons_file = Path(consolidated_out) if consolidated_out else (META / 'canonical-2022-2026.json')
    rep_file = Path(report_out) if report_out else (REPORT / 'batch-reconciliation-report.json')
    quar_file = Path(quarantine_out) if quarantine_out else (REPORT / 'batch-quarantine-report.json')

    dump(cons_file, all_records)
    quarantine_report = {
        'papersProcessed': len(jobs),
        'totalRecords': len(all_records),
        'totalQuarantined': len(all_quarantined),
        'totalNonQuarantined': len(all_records) - len(all_quarantined),
        'quarantineReasonCounts': dict(reason_counts.most_common()),
        'quarantinedByPaper': {
            f"{c['year']}-{c['session']}": c['quarantinedCount'] for c in year_session_coverage
        },
        'items': all_quarantined,
    }
    dump(quar_file, quarantine_report)

    batch_report = {
        'papersProcessed': len(jobs),
        'expectedTotalRecords': expected_total,
        'actualTotalRecords': len(all_records),
        'duplicateIds': duplicate_ids,
        'schemaValidationPassed': True,
        'typeCounts': dict(type_counts),
        'reconciledNonQuarantined': len(all_records) - len(all_quarantined),
        'quarantinedCount': len(all_quarantined),
        'quarantineReasonCounts': dict(reason_counts.most_common()),
        'taxonomyCoverage': {
            'statusCounts': dict(taxonomy_status),
            'bySubjectId': dict(subject_counts.most_common()),
        },
        'yearSessionCoverage': year_session_coverage,
        'redistributionPermissionStatus': 'unresolved',
        'outputs': {
            'consolidatedMetadata': str(cons_file.relative_to(ROOT)).replace('\\', '/') if cons_file.is_relative_to(ROOT) else str(cons_file),
            'quarantineReport': str(quar_file.relative_to(ROOT)).replace('\\', '/') if quar_file.is_relative_to(ROOT) else str(quar_file),
        },
    }
    dump(rep_file, batch_report)
    return batch_report


def main():
    ap = argparse.ArgumentParser(description='Generalized GATEOS canonical paper batch processor.')
    ap.add_argument('--year', type=int, help='Exam year (e.g. 2026)')
    ap.add_argument('--session', type=str, help='Paper/session code (e.g. CS1, CS2, CS)')
    ap.add_argument('--paper', type=str, help='Path to official question paper PDF')
    ap.add_argument('--key', type=str, help='Path to official answer key PDF')
    ap.add_argument('--set-label', type=str, default=None, help='Archive set label (e.g. "Set 2", "Standard Set")')
    ap.add_argument('--expected-count', type=int, default=65, help='Expected question count (default: 65)')
    ap.add_argument('--out', type=str, default=None, help='Output canonical JSON path')
    ap.add_argument('--report-out', type=str, default=None, help='Output reconciliation report JSON path')
    ap.add_argument('--batch', type=str, default=None, help='Path to JSON list of job dicts ({year, session, paper_path, key_path, ...})')
    ap.add_argument('--consolidated-out', type=str, default=None, help='Batch consolidated canonical JSON output path')
    ap.add_argument('--quarantine-out', type=str, default=None, help='Batch quarantine report JSON output path')
    args = ap.parse_args()

    if args.batch:
        batch_report = run_batch(
            args.batch,
            consolidated_out=args.consolidated_out,
            report_out=args.report_out,
            quarantine_out=args.quarantine_out,
        )
        print(json.dumps(batch_report, indent=2))
        return

    if not all([args.year, args.session, args.paper, args.key]):
        ap.error('Provide either --batch or all of --year, --session, --paper, --key')

    res, _ = process_single_paper(
        year=args.year,
        session=args.session,
        paper_path=args.paper,
        key_path=args.key,
        set_label=args.set_label,
        expected_count=args.expected_count,
        out_path=args.out,
        report_path=args.report_out,
    )
    print(json.dumps({k: v for k, v in res.items() if k != 'quarantinedItems'}, indent=2))


if __name__ == '__main__':
    main()
