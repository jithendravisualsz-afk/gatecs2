"""Reusable cached local OCR pipeline for scanned official GATE answer keys.

Features:
- Per-page RapidOCR caching under gate-collection/cache/ocr/
- Supports both 7-col (2021) and 5-col (2019) GATE key tables
- Multiline cell reconstruction for wrapped NAT ranges
- Targeted 450 DPI padded cell crops for low-confidence/flagged fields
- Safe deterministic formatting normalization (never guesses unreadable values)
- Cross-checks archive metadata only as supporting evidence; never auto-verifies
"""
import argparse
import hashlib
import json
import re
import tempfile
from collections import Counter
from pathlib import Path

import numpy as np
import pymupdf
from rapidocr_onnxruntime import RapidOCR

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / 'metadata'
REPORT = ROOT / 'reports'
CACHE_DIR = ROOT / 'cache' / 'ocr'
COMMIT = '3f0f51038abd72319665c1b043c9965c2ee7943c'
TMP = Path(tempfile.gettempdir()) / ('gate-audit-' + COMMIT)

CONFIDENCE_THRESHOLD = 0.90


def sha256_file(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def _get_cached_page_ocr(ocr, doc, pdf_sha, pno, dpi=300):
    """Run or load cached RapidOCR boxes for a single PDF page."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file = CACHE_DIR / f'{pdf_sha[:12]}_p{pno:03d}_dpi{dpi}.json'
    if cache_file.exists():
        return json.loads(cache_file.read_text(encoding='utf-8'))

    pix = doc[pno - 1].get_pixmap(dpi=dpi, colorspace=pymupdf.csRGB)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    res, _ = ocr(img)
    boxes = []
    for poly, txt, conf in (res or []):
        xs = [float(pt[0]) for pt in poly]
        ys = [float(pt[1]) for pt in poly]
        boxes.append({
            'x0': min(xs),
            'y0': min(ys),
            'x1': max(xs),
            'y1': max(ys),
            'xc': sum(xs) / 4.0,
            'yc': sum(ys) / 4.0,
            'text': txt.strip(),
            'conf': float(conf),
        })
    payload = {'width': pix.width, 'height': pix.height, 'dpi': dpi, 'boxes': boxes}
    cache_file.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')
    return payload


def _ocr_cell_crop_450dpi(ocr, page, bbox_px, base_dpi, expected_kind):
    """Re-render a single flagged table cell at 450 DPI with contrast + white padding."""
    scale = 72.0 / base_dpi
    # Slightly expand bbox for clean glyph margins
    x0, y0, x1, y1 = bbox_px
    rect = pymupdf.Rect(
        max(0.0, (x0 - 10) * scale),
        max(0.0, (y0 - 6) * scale),
        min(page.rect.width, (x1 + 10) * scale),
        min(page.rect.height, (y1 + 6) * scale),
    )
    pix = page.get_pixmap(dpi=450, clip=rect, colorspace=pymupdf.csGRAY)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    # Mild contrast stretch + 24px white padding; convert to 3-channel for RapidOCR
    lo, hi = int(arr.min()), int(arr.max())
    if hi > lo + 20:
        arr = np.clip((arr.astype(np.float32) - lo) * (255.0 / (hi - lo)), 0, 255).astype(np.uint8)
    padded = np.pad(arr, ((24, 24), (24, 24)), mode='constant', constant_values=255)
    rgb = np.stack([padded, padded, padded], axis=-1)
    # Single-line cropped cell: disable angle cls; keep det=True only for multi-word keys
    use_det = (expected_kind == 'key')
    res, _ = ocr(rgb, use_det=use_det, use_cls=False, use_rec=True)
    if not res:
        return None, 0.0
    if use_det:
        parts = sorted([(min(pt[0] for pt in p), t.strip(), float(c)) for p, t, c in res], key=lambda z: z[0])
        txt = ' '.join(t for _, t, _ in parts if t)
        conf = min(c for _, _, c in parts) if parts else 0.0
        return txt, conf
    # use_det=False returns [(text, conf)]
    t, c = res[0][0].strip(), float(res[0][1])
    return t, c


def _parse_key_rule(raw, typ):
    """Parse key string conservatively without guessing malformed tokens."""
    norm = re.sub(r'[\u2010\u2012\u2013\u2212]', '-', raw.strip())
    if re.search(r'\b(MTA|marks\s+to\s+all)\b', norm, re.I):
        return {'kind': 'marks_to_all'}, True
    if re.search(r'\b(withdraw|cancel|drop)\b', norm, re.I):
        return {'kind': 'withdrawn'}, True
    alts = re.split(r'\s+or\s+', norm, flags=re.I)
    if typ == 'NAT':
        vals = [re.fullmatch(r'([+-]?\d+(?:\.\d+)?)\s*(?:to|:)\s*([+-]?\d+(?:\.\d+)?)', a.strip(), re.I) for a in alts]
        if all(vals):
            ranges = [[m[1], m[2]] for m in vals]
            ok = all(float(lo) <= float(hi) for lo, hi in ranges)
            return {'kind': 'accepted_ranges', 'ranges': ranges}, ok
        single = [re.fullmatch(r'([+-]?\d+(?:\.\d+)?)', a.strip()) for a in alts]
        if all(single):
            return {'kind': 'accepted_ranges', 'ranges': [[m[1], m[1]] for m in single]}, True
        return {'kind': 'manual_review'}, False
    if typ in ('MCQ', 'MSQ'):
        if all(re.fullmatch(r'[A-D ,;]+', a.strip()) for a in alts):
            sets = [sorted(set(re.findall(r'[A-D]', a))) for a in alts]
            if typ == 'MCQ' and all(len(s) == 1 for s in sets):
                return {'kind': 'accepted_choices', 'alternatives': sets}, True
            if typ == 'MSQ' and all(len(s) >= 1 for s in sets):
                return {'kind': 'accepted_choices', 'alternatives': sets}, True
        return {'kind': 'manual_review'}, False
    return {'kind': 'manual_review'}, False


def _detect_columns_from_headers(rows):
    """Detect column x-center anchors for 7-col (2021) or 5-col (2019) key tables."""
    anchors = {}
    marks_xcs = []
    for _yc, items in rows[:8]:
        for b in items:
            xc = b['xc']
            low = b['text'].lower().replace(' ', '')
            if 'q.no' in low or low == 'qno':
                anchors['qno'] = xc
            elif 'session' in low:
                anchors['session'] = xc
            elif 'questiontype' in low or 'mcq/msq/nat' in low or low == 'type':
                anchors['type'] = xc
            elif 'section' in low:
                anchors['section'] = xc
            elif 'key/range' in low or 'answer' in low or low == 'key':
                anchors['key'] = xc
            elif 'negative' in low:
                anchors['neg'] = xc
            elif low == 'marks':
                marks_xcs.append(xc)
    if marks_xcs:
        marks_xcs.sort()
        anchors['marks'] = marks_xcs[0]
        if len(marks_xcs) > 1 and 'neg' not in anchors:
            anchors['neg'] = marks_xcs[-1]
    return anchors


def _assign_col(xc, anchors):
    if not anchors:
        return None
    return min(anchors, key=lambda col: abs(xc - anchors[col]))


def _safe_normalize_key(raw, typ):
    """Apply strictly unambiguous formatting normalizations (spacing/case only)."""
    s = re.sub(r'[\u2010\u2012\u2013\u2212]', '-', raw.strip())
    notes = []
    if typ == 'NAT':
        # Insert spaces around 'to' / 'OR' when digits touch letters: e.g. '15.00to16.00' -> '15.00 to 16.00'
        s2 = re.sub(r'(?<=\d)\s*to\s*(?=[+-]?\d)', ' to ', s, flags=re.I)
        s2 = re.sub(r'(?<=\d)\s*OR\s*(?=[+-]?\d)', ' OR ', s2, flags=re.I)
        s2 = re.sub(r'\s+', ' ', s2).strip()
        if s2 != s:
            notes.append(f'normalized_nat_spacing:{s}->{s2}')
            s = s2
    elif typ in ('MCQ', 'MSQ'):
        # Uppercase unambiguous option letters c/a/b/d -> C/A/B/D and normalize 'CORD' -> 'C OR D'
        s2 = re.sub(r'\b([a-d])\b', lambda m: m.group(1).upper(), s)
        s2 = re.sub(r'^([A-D])\s*OR\s*([A-D])$', r'\1 OR \2', s2, flags=re.I)
        if s2 != s:
            notes.append(f'normalized_choice_format:{s}->{s2}')
            s = s2
    return s, notes


def _check_ambiguous_chars(raw_fields):
    flags = []
    for fname, val, conf in raw_fields:
        if conf < CONFIDENCE_THRESHOLD:
            flags.append(f'low_confidence:{fname}={conf:.3f}')
        if fname in ('qno', 'session', 'marks') and re.search(r'[OolISsBZLT]', val):
            flags.append(f'ambiguous_digit_char:{fname}={val}')
        if fname == 'key':
            stripped_kw = re.sub(r'(?:to|or)', '', val, flags=re.I)
            if re.search(r'[OolI]', stripped_kw) and re.search(r'\d', val):
                flags.append(f'ambiguous_nat_char:{val}')
    return flags


def run_ocr_key_pipeline(pdf_path, year, page_numbers=None, dpi=300, out_meta_name=None, out_review_name=None):
    pdf_path = Path(pdf_path).resolve()
    pdf_sha = sha256_file(pdf_path)
    ocr = RapidOCR()

    candidates = []
    page_summaries = []
    session_pages = {}
    current_session_label = f'CS'

    with pymupdf.open(pdf_path) as doc:
        target_pages = page_numbers if page_numbers else list(range(1, len(doc) + 1))
        for pno in target_pages:
            page = doc[pno - 1]
            cached = _get_cached_page_ocr(ocr, doc, pdf_sha, pno, dpi=dpi)
            boxes = sorted(cached['boxes'], key=lambda b: (b['yc'], b['xc']))

            rows = []
            y_tol = 14.0 * (dpi / 250.0)
            for b in boxes:
                if not rows or abs(rows[-1][0] - b['yc']) > y_tol:
                    rows.append([b['yc'], [b]])
                else:
                    rows[-1][1].append(b)

            for _yc, items in rows[:4]:
                joined = ' '.join(b['text'] for b in sorted(items, key=lambda z: z['xc']))
                m_cs = re.search(r'\((CS[- ]?[12])\)', joined, re.I)
                if m_cs:
                    current_session_label = m_cs.group(1).upper().replace(' ', '')
            session_pages.setdefault(current_session_label, []).append(pno)

            anchors = _detect_columns_from_headers(rows)
            has_session_col = 'session' in anchors
            has_neg_col = 'neg' in anchors

            # Separate header rows, candidate data rows, and orphan wrapped lines
            data_rows = []
            orphan_lines = []
            for yc, items in rows:
                items.sort(key=lambda z: z['xc'])
                joined = ' '.join(b['text'] for b in items)
                if re.search(r'(?i)(AnswerKey|GraduateAptitude|Subject/Paper|Question\s*Type|Q\.\s*No\.|MCQ/MSQ/NAT|Key/Range|Page\s+\d+\s+of)', joined):
                    continue
                if len(items) >= 4:
                    cols = {}
                    col_boxes = {}
                    for b in items:
                        col = _assign_col(b['xc'], anchors)
                        if not col:
                            continue
                        cols[col] = (cols[col] + ' ' + b['text']).strip() if col in cols else b['text']
                        col_boxes.setdefault(col, []).append(b)
                    if all(k in cols for k in ('qno', 'type', 'section')):
                        data_rows.append({'yc': yc, 'cols': cols, 'col_boxes': col_boxes, 'items': items})
                        continue
                orphan_lines.append({'yc': yc, 'items': items, 'text': joined})

            # Multiline cell reconstruction: attach orphan lines belonging to Key/Range column to closest row.
            key_x = anchors.get('key')
            unused_orphans = []
            for orph in orphan_lines:
                merged = False
                if key_x is not None and orph['items']:
                    # Check if orphan items sit near Key/Range column
                    if all(_assign_col(b['xc'], anchors) == 'key' for b in orph['items']) and data_rows:
                        nearest = min(data_rows, key=lambda r: abs(r['yc'] - orph['yc']))
                        dy = orph['yc'] - nearest['yc']
                        if abs(dy) <= 95.0 * (dpi / 300.0):
                            prev_k = nearest['cols'].get('key', '')
                            orph_txt = orph['text'].strip()
                            # Join in top-to-bottom order
                            nearest['cols']['key'] = (f'{orph_txt} {prev_k}' if dy < 0 else f'{prev_k} {orph_txt}').strip()
                            nearest['col_boxes'].setdefault('key', []).extend(orph['items'])
                            nearest.setdefault('multiline_merged', []).append(orph_txt)
                            merged = True
                if not merged:
                    unused_orphans.append({'page': pno, 'y': round(orph['yc'], 1), 'text': orph['text']})

            # Estimate column x-bounds for missing-cell targeted crop
            col_x_spans = {}
            for col_name in ('qno', 'session', 'type', 'section', 'key', 'marks', 'neg'):
                xs0 = [b['x0'] for r in data_rows for b in r['col_boxes'].get(col_name, [])]
                xs1 = [b['x1'] for r in data_rows for b in r['col_boxes'].get(col_name, [])]
                if xs0 and xs1:
                    col_x_spans[col_name] = (min(xs0), max(xs1))

            for r in data_rows:
                cols = r['cols']
                col_boxes = r['col_boxes']
                qno_str = cols['qno']
                sess_str = cols.get('session', '')
                typ = cols['type'].upper().replace(' ', '')
                sec = cols['section'].upper().replace(' ', '')
                key_raw = cols.get('key', '')
                mk_str = cols.get('marks', '')
                neg_str = cols.get('neg', '')

                col_confs = {
                    col: min(b['conf'] for b in blist)
                    for col, blist in col_boxes.items()
                }
                recrop_notes = []

                # Targeted 450 DPI padded cell crops for missing/invalid/low-confidence Marks or Key cells
                row_y0 = min(b['y0'] for b in r['items'])
                row_y1 = max(b['y1'] for b in r['items'])

                if (not qno_str or not re.fullmatch(r'\d+', qno_str) or col_confs.get('qno', 0.0) < CONFIDENCE_THRESHOLD) and 'qno' in col_x_spans:
                    qx0, qx1 = col_x_spans['qno']
                    new_q, new_qc = _ocr_cell_crop_450dpi(ocr, page, (qx0, row_y0, qx1, row_y1), dpi, 'qno')
                    if new_q and re.fullmatch(r'\d+', new_q) and new_qc >= 0.70:
                        recrop_notes.append(f'qno_450dpi_recrop:{qno_str!r}->{new_q!r}({new_qc:.3f})')
                        qno_str = new_q
                        col_confs['qno'] = new_qc
                    else:
                        recrop_notes.append(f'qno_450dpi_checked:{new_q!r}({new_qc:.3f})')

                if (not mk_str or not re.fullmatch(r'[12]', mk_str) or col_confs.get('marks', 0.0) < CONFIDENCE_THRESHOLD) and 'marks' in col_x_spans:
                    mx0, mx1 = col_x_spans['marks']
                    new_mk, new_c = _ocr_cell_crop_450dpi(ocr, page, (mx0, row_y0, mx1, row_y1), dpi, 'marks')
                    if new_mk and re.fullmatch(r'[12]', new_mk) and new_c >= 0.70:
                        recrop_notes.append(f'marks_450dpi_recrop:{mk_str!r}->{new_mk!r}({new_c:.3f})')
                        mk_str = new_mk
                        col_confs['marks'] = new_c
                    else:
                        recrop_notes.append(f'marks_450dpi_still_uncertain:{new_mk!r}({new_c:.3f})')

                # Check if Key cell needs 450 DPI re-crop (missing, low confidence, or malformed)
                norm_key, norm_notes = _safe_normalize_key(key_raw, typ)
                _, pre_fmt_ok = _parse_key_rule(norm_key, typ)
                if (not norm_key or not pre_fmt_ok or col_confs.get('key', 0.0) < CONFIDENCE_THRESHOLD) and 'key' in col_x_spans:
                    kx0, kx1 = col_x_spans['key']
                    # Expand y slightly if multiline was merged
                    ky0 = min([b['y0'] for b in col_boxes.get('key', [])] + [row_y0])
                    ky1 = max([b['y1'] for b in col_boxes.get('key', [])] + [row_y1])
                    new_k, new_c = _ocr_cell_crop_450dpi(ocr, page, (kx0, ky0, kx1, ky1), dpi, 'key')
                    if new_k:
                        cand_k, cand_notes = _safe_normalize_key(new_k, typ)
                        _, cand_ok = _parse_key_rule(cand_k, typ)
                        if cand_ok and (not pre_fmt_ok or new_c > col_confs.get('key', 0.0)):
                            recrop_notes.append(f'key_450dpi_recrop:{key_raw!r}->{cand_k!r}({new_c:.3f})')
                            key_raw = cand_k
                            norm_key = cand_k
                            norm_notes.extend(cand_notes)
                            col_confs['key'] = new_c
                        else:
                            recrop_notes.append(f'key_450dpi_checked:{new_k!r}({new_c:.3f})')

                key_raw = norm_key
                raw_fields = [
                    ('qno', qno_str, col_confs.get('qno', 0.0)),
                    ('type', typ, col_confs.get('type', 0.0)),
                    ('section', sec, col_confs.get('section', 0.0)),
                ]
                if has_session_col:
                    raw_fields.append(('session', sess_str, col_confs.get('session', 0.0)))
                if key_raw:
                    raw_fields.append(('key', key_raw, col_confs.get('key', 0.0)))
                if mk_str:
                    raw_fields.append(('marks', mk_str, col_confs.get('marks', 0.0)))
                if has_neg_col and 'neg' in col_confs:
                    raw_fields.append(('neg', neg_str, col_confs['neg']))

                flags = _check_ambiguous_chars(raw_fields)
                if not key_raw:
                    flags.append('missing_ocr_field:key')
                if not mk_str:
                    flags.append('missing_ocr_field:marks')

                qno_int = int(qno_str) if re.fullmatch(r'\d+', qno_str) else None
                sess_int = int(sess_str) if (has_session_col and re.fullmatch(r'\d+', sess_str)) else None
                mk_int = int(mk_str) if re.fullmatch(r'[12]', mk_str) else None

                if qno_int is None:
                    flags.append(f'non_numeric_qno:{qno_str}')
                if has_session_col and sess_int is None:
                    flags.append(f'non_numeric_session:{sess_str}')
                if typ not in ('MCQ', 'MSQ', 'NAT'):
                    flags.append(f'invalid_type:{typ}')
                if sec not in ('GA', 'CS'):
                    flags.append(f'invalid_section:{sec}')
                if mk_int not in (1, 2):
                    flags.append(f'invalid_marks:{mk_str}')

                answer_rule, fmt_ok = _parse_key_rule(key_raw, typ)
                if not fmt_ok:
                    flags.append(f'invalid_answer_format:{key_raw}')

                if has_neg_col and mk_int in (1, 2):
                    expected_neg = {'MCQ': ('1/3' if mk_int == 1 else '2/3'), 'MSQ': '0', 'NAT': '0'}.get(typ)
                    if expected_neg and neg_str.replace(' ', '') != expected_neg:
                        flags.append(f'negative_marks_mismatch:{neg_str}!=expected({expected_neg})')

                min_conf = round(min(c for _, _, c in raw_fields), 4)
                candidates.append({
                    'paperHeaderLabel': current_session_label,
                    'sessionNumber': sess_int,
                    'section': sec,
                    'sectionQuestionNumber': qno_int,
                    'type': typ,
                    'marks': mk_int,
                    'negativeMarksRaw': neg_str if has_neg_col else None,
                    'officialKeyRaw': key_raw,
                    'answerRule': answer_rule,
                    'provenance': {
                        'keyPath': str(pdf_path.relative_to(ROOT)).replace('\\', '/'),
                        'keySha256': pdf_sha,
                        'keyPage': pno,
                        'ocrEngine': 'rapidocr-onnxruntime==1.4.4',
                        'renderDpi': dpi,
                        'rowY': round(r['yc'], 1),
                        'multilineMerged': r.get('multiline_merged', []),
                        'recrop450DpiNotes': recrop_notes,
                        'normalizationNotes': norm_notes,
                    },
                    'ocrConfidence': {
                        'minFieldConfidence': min_conf,
                        'fields': {fn: round(c, 4) for fn, _, c in raw_fields},
                    },
                    'ambiguousFlags': flags,
                    'manualReviewRequired': len(flags) > 0,
                    'verified': False,
                    'verificationStatus': 'ocr_candidate_manual_review_required',
                })

            page_summaries.append({
                'page': pno,
                'paperHeaderLabel': current_session_label,
                'parsedRows': len(data_rows),
                'unparsedRows': unused_orphans,
            })

    by_sess = {}
    for c in candidates:
        by_sess.setdefault(c['sessionNumber'], []).append(c)

    ar_rows = [
        r for r in json.loads((META / 'archive-records.json').read_text(encoding='utf-8'))
        if r['exam'] == 'GATE' and r['branch'] == 'CS' and r['year'] == year
    ]

    session_validations = {}
    manual_review_items = []

    for sess_num, rows in sorted(by_sess.items(), key=lambda z: (z[0] or 0)):
        rows.sort(key=lambda r: (0 if r['section'] == 'GA' else 1, r['sectionQuestionNumber'] or 0))
        ga_nums = [r['sectionQuestionNumber'] for r in rows if r['section'] == 'GA']
        cs_nums = [r['sectionQuestionNumber'] for r in rows if r['section'] == 'CS']
        total_marks = sum(r['marks'] or 0 for r in rows)

        if len(by_sess) > 1:
            set_lbl = 'Set 1' if sess_num == 5 else ('Set 2' if sess_num == 6 else f'Session {sess_num}')
        else:
            set_lbl = 'Standard Set'

        ar_set = [r for r in ar_rows if r['set'] == set_lbl]

        for seq, r in enumerate(rows, 1):
            r['officialNumber'] = seq
            if r['manualReviewRequired']:
                manual_review_items.append({
                    'sessionNumber': sess_num,
                    'paperHeaderLabel': r['paperHeaderLabel'],
                    'officialNumber': seq,
                    'section': r['section'],
                    'sectionQuestionNumber': r['sectionQuestionNumber'],
                    'keyPage': r['provenance']['keyPage'],
                    'type': r['type'],
                    'marks': r['marks'],
                    'officialKeyRaw': r['officialKeyRaw'],
                    'minFieldConfidence': r['ocrConfidence']['minFieldConfidence'],
                    'flags': r['ambiguousFlags'],
                    'recropNotes': r['provenance']['recrop450DpiNotes'],
                })

        session_validations[set_lbl] = {
            'sessionNumber': sess_num,
            'pages': sorted({r['provenance']['keyPage'] for r in rows}),
            'rowCount': len(rows),
            'gaCountEquals10': ga_nums == list(range(1, 11)),
            'csCountEquals55': cs_nums == list(range(1, 56)),
            'totalMarks': total_marks,
            'totalMarksEquals100': total_marks == 100,
            'typeCounts': dict(Counter(r['type'] for r in rows)),
            'allAnswerFormatsValid': all(r['answerRule']['kind'] != 'manual_review' for r in rows),
            'supportingArchiveComparison': {
                'archiveCount': len(ar_set),
                'archiveTypes': dict(Counter(r['type'] for r in ar_set)),
                'archiveMarksSum': sum(r['marks'] or 0 for r in ar_set),
                'typesMatchAggregate': Counter(r['type'] for r in rows) == Counter(r['type'] for r in ar_set),
            },
        }

    meta_out = META / (out_meta_name or f'ocr-pilot-{year}-keys.json')
    rep_out = REPORT / (out_review_name or f'ocr-pilot-{year}-keys-review.json')

    meta_out.write_text(json.dumps({
        'year': year,
        'sourcePdf': str(pdf_path.relative_to(ROOT)).replace('\\', '/'),
        'sourceSha256': pdf_sha,
        'ocrEngine': 'rapidocr-onnxruntime==1.4.4',
        'renderDpi': dpi,
        'verificationPolicy': 'OCR candidates are unverified and require human/secondary confirmation; third-party archive is supporting evidence only.',
        'totalCandidateRows': len(candidates),
        'sessionPages': session_pages,
        'records': candidates,
    }, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')

    review = {
        'year': year,
        'sourcePdf': str(pdf_path.relative_to(ROOT)).replace('\\', '/'),
        'confidenceThreshold': CONFIDENCE_THRESHOLD,
        'totalRowsParsed': len(candidates),
        'manualReviewCount': len(manual_review_items),
        'highConfidenceCleanFormatCount': len(candidates) - len(manual_review_items),
        'pageSummaries': page_summaries,
        'sessionValidations': session_validations,
        'manualReviewItems': manual_review_items,
    }
    rep_out.write_text(json.dumps(review, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in review.items() if k != 'manualReviewItems'}, indent=2))
    return review


def main():
    ap = argparse.ArgumentParser(description='Cached RapidOCR + PyMuPDF key table pipeline.')
    ap.add_argument('--pdf', default=str(ROOT / 'documents' / '2021-key-cs_merged_2021.pdf'))
    ap.add_argument('--year', type=int, default=2021)
    ap.add_argument('--pages', type=int, nargs='*', default=None, help='1-based pages to OCR')
    ap.add_argument('--dpi', type=int, default=300)
    ap.add_argument('--out-meta', default=None)
    ap.add_argument('--out-review', default=None)
    args = ap.parse_args()
    run_ocr_key_pipeline(args.pdf, args.year, page_numbers=args.pages, dpi=args.dpi, out_meta_name=args.out_meta, out_review_name=args.out_review)


if __name__ == '__main__':
    main()
