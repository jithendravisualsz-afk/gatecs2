"""PDF extraction utilities backed by PyMuPDF (pymupdf).

Provides deterministic key table parsing, question boundary/page-span detection,
option-order extraction, and embedded raster/vector diagram detection using
bounding boxes without maintaining a custom raw-PDF parser.
"""
import re
from collections import Counter

import pymupdf


from resolve_utils import decode_math_fonts, extract_clean_option_sequence


def _group_words_into_lines(page, y_tolerance=4.0):
    """Group PyMuPDF page words into reading-order (y0, text) lines."""
    words = page.get_text('words')
    sorted_words = sorted(words, key=lambda w: (round(w[1] / 3.0), w[0]))
    grouped = []
    for x0, y0, _x1, _y1, word, *_ in sorted_words:
        if not grouped or abs(grouped[-1][0] - y0) > y_tolerance:
            grouped.append([y0, [(x0, word)]])
        else:
            grouped[-1][1].append((x0, word))
    lines = []
    for y0, items in grouped:
        items.sort(key=lambda item: item[0])
        text = ' '.join(w for _, w in items).strip()
        if text:
            lines.append((round(y0, 1), text))
    return lines


def _detect_recurring_image_sizes(doc):
    """Identify recurring watermark/logo image sizes appearing on >=50% of pages."""
    page_count = len(doc)
    if page_count <= 2:
        return set()
    size_pages = Counter()
    for page in doc:
        seen_on_page = {(im['width'], im['height']) for im in page.get_image_info(xrefs=False)}
        size_pages.update(seen_on_page)
    threshold = max(3, page_count // 2)
    return {sz for sz, cnt in size_pages.items() if cnt >= threshold}


def _detect_recurring_curve_rects(doc):
    """Identify recurring watermark vector curve bounding boxes appearing on >=50% of pages."""
    page_count = len(doc)
    if page_count <= 2:
        return set()
    rect_pages = Counter()
    for page in doc:
        seen = set()
        for d in page.get_drawings():
            if any(it[0] == 'c' for it in d.get('items', [])) and d.get('rect'):
                r = d['rect']
                seen.add((round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1)))
        rect_pages.update(seen)
    threshold = max(3, page_count // 2)
    return {rc for rc, cnt in rect_pages.items() if cnt >= threshold}


def _extract_option_sequence(lines_with_coords, full_txt):
    """Extract option labels in reading order, handling 2-column (A)(C)/(B)(D) grids."""
    clean_seq = extract_clean_option_sequence(full_txt)
    if clean_seq == ['A', 'B', 'C', 'D']:
        return clean_seq
    decoded_txt = decode_math_fonts(full_txt or '')
    # Fallback for 2-column layouts or wrapped markers
    raw = re.findall(r'(?<!\S)\(([A-D])\)(?=\s|$)', decoded_txt)
    uniq = []
    for lbl in raw:
        if lbl not in uniq:
            uniq.append(lbl)
    if uniq == ['A', 'B', 'C', 'D']:
        return uniq
    # If all 4 markers appear in a 2-column layout where fraction offsets reorder y,
    # verify 2-column spatial ordering: A above C (left col) or A left of B, C left of D.
    if set(uniq) == {'A', 'B', 'C', 'D'}:
        pos = {}
        for _pno, y0, txt in lines_with_coords:
            for m in re.finditer(r'(?<!\S)\(([A-D])\)(?=\s|$)', decode_math_fonts(txt)):
                lbl = m.group(1)
                if lbl not in pos:
                    pos[lbl] = (y0, m.start())
        if len(pos) == 4:
            # Valid 2-column or row-wise grid if A precedes B/C and D is not above A.
            if pos['A'][0] <= pos['C'][0] + 15.0 and pos['B'][0] <= pos['D'][0] + 15.0 and pos['A'][0] <= pos['D'][0] + 15.0:
                return ['A', 'B', 'C', 'D']
    return clean_seq or uniq


def extract_key_rows(key_pdf_path):
    """Parse numbered official answer key table rows from an official key PDF."""
    rows = {}
    with pymupdf.open(key_pdf_path) as doc:
        for pno, page in enumerate(doc, 1):
            for _, line in _group_words_into_lines(page):
                m = re.match(r'^(\d+)\s+(\d+)\s+(MCQ|MSQ|NAT)\s+([\w-]+)\s+(.+?)\s+([12])$', line)
                if m:
                    n, sess, typ, sec, raw, mk = m.groups()
                    qn = int(n)
                    if qn in rows:
                        raise ValueError(f'Duplicate key row Q{qn} in {key_pdf_path}')
                    rows[qn] = {
                        'number': qn,
                        'session': int(sess),
                        'type': typ,
                        'section': sec,
                        'official_key_raw': raw.strip(),
                        'marks': int(mk),
                        'key_page': pno,
                    }
                    continue
                # 5-col format (2017): Q. No. Type Section Key Marks
                m5 = re.match(r'^(\d+)\s+(MCQ|MSQ|NAT)\s+(CS-[12]|GA)\s+(.+?)\s+([12])$', line)
                if m5:
                    n, typ, sec, raw, mk = m5.groups()
                    qn = int(n)
                    if qn in rows:
                        raise ValueError(f'Duplicate key row Q{qn} in {key_pdf_path}')
                    rows[qn] = {
                        'number': qn,
                        'session': None,
                        'type': typ,
                        'section': sec,
                        'official_key_raw': raw.strip(),
                        'marks': int(mk),
                        'key_page': pno,
                    }
    return rows


def extract_question_blocks(paper_pdf_path, total_questions=65, page_range=None, header_mode='q_dot'):
    """Extract continuous-numbered question boundaries, page spans, option order, and diagrams."""
    all_lines = []
    page_images = {}
    page_curves = {}

    with pymupdf.open(paper_pdf_path) as doc:
        recurring_sizes = _detect_recurring_image_sizes(doc)
        recurring_curves = _detect_recurring_curve_rects(doc)
        p_lo, p_hi = page_range if page_range else (1, len(doc))
        for pno in range(p_lo, p_hi + 1):
            page = doc[pno - 1]
            imgs = []
            for idx, im in enumerate(page.get_image_info(xrefs=True), 1):
                if (im['width'], im['height']) in recurring_sizes:
                    continue
                bbox = im['bbox']
                imgs.append({
                    'y0': round(bbox[1], 1),
                    'y1': round(bbox[3], 1),
                    'xref': im.get('xref'),
                    'size': [im['width'], im['height']],
                    'label': f'p{pno}:xref{im.get("xref") or idx}',
                })
            page_images[pno] = imgs

            curve_ys = []
            for d in page.get_drawings():
                if any(it[0] == 'c' for it in d.get('items', [])):
                    r = d.get('rect')
                    if r:
                        key_rect = (round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1))
                        if key_rect not in recurring_curves:
                            curve_ys.append((round(r.y0, 1), round(r.y1, 1)))
            page_curves[pno] = curve_ys

            for y0, txt in _group_words_into_lines(page):
                if (
                    txt.startswith('Computer Science and Information Technology')
                    or re.match(r'^Page \d+ of \d+$', txt)
                    or re.match(r'^(2012|2013)\s+(COMPUTER SCIENCE|Question Booklet)', txt)
                    or re.match(r'^(CS-[A-D]\s+\d+/\d+|GA\s+\d+/\d+)$', txt)
                ):
                    continue
                all_lines.append((pno, y0, txt))

    starts = {}
    for idx, (_pno, _y0, txt) in enumerate(all_lines):
        if header_mode == 'question_number':
            m = re.match(r'^Question\s+Number\s*:\s*(\d(?:\s*\d)?)\b', txt)
            if m:
                qn = int(m.group(1).replace(' ', ''))
                if 1 <= qn <= total_questions and qn not in starts:
                    starts[qn] = idx
        else:
            m = re.match(r'^Q\.\s*(\d+)\b(?!\s*[–—-])', txt)
            if m:
                qn = int(m.group(1))
                if 1 <= qn <= total_questions and qn not in starts:
                    starts[qn] = idx

    ordered = sorted(starts.items(), key=lambda item: item[1])
    blocks = {}
    for i, (qn, sidx) in enumerate(ordered):
        eidx = ordered[i + 1][1] if i + 1 < len(ordered) else len(all_lines)
        chunk = all_lines[sidx:eidx]
        pages_used = sorted({p for p, _, _ in chunk})
        start_page, start_y, _ = chunk[0]
        end_page, end_y, _ = chunk[-1]

        imgs_in_span = []
        for pno in pages_used:
            for im in page_images.get(pno, []):
                in_top = (pno > start_page) or (im['y1'] >= start_y - 12.0)
                in_bot = (pno < end_page) or (im['y0'] <= end_y + 25.0)
                if in_top and in_bot:
                    imgs_in_span.append(im)

        has_vector_curves = False
        for pno in pages_used:
            for cy0, cy1 in page_curves.get(pno, []):
                in_top = (pno > start_page) or (cy1 >= start_y - 12.0)
                in_bot = (pno < end_page) or (cy0 <= end_y + 25.0)
                if in_top and in_bot:
                    has_vector_curves = True
                    break

        full_txt = '\n'.join(t for _, _, t in chunk)
        full_txt = re.split(r'\nQ\.\s*\d+\s*[–—-]\s*Q\.\s*\d+\s+Carry', full_txt, flags=re.I)[0]
        stem_txt = re.split(r'\n\([A-D]\)|(?<!\S)\(A\)\s', full_txt, maxsplit=1)[0]
        stem_txt = re.sub(r'^(?:Question\s+Number\s*:\s*\d(?:\s*\d)?(?:\s+Correct\s*:[^\n]*)?|Q\.\s*\d+)\s*', '', stem_txt).strip()

        opt_seq = _extract_option_sequence(chunk, full_txt)
        fig_cue = bool(re.search(r'\b(figure|diagram|shown below|following circuit|graph shown|plot|tree shown)\b', full_txt, re.I))
        table_cue = bool(re.search(r'\b(List\s+I|List\s+II|Next\s+State|Semantic\s+Rules)\b', full_txt, re.I))

        blocks[qn] = {
            'number': qn,
            'paper_page': start_page,
            'paper_pages': pages_used,
            'stem_text_for_hash': stem_txt,
            'full_text_for_match': full_txt,
            'option_sequence': opt_seq,
            'raster_images': [im['label'] for im in imgs_in_span],
            'raster_image_details': imgs_in_span,
            'has_vector_curves': has_vector_curves,
            'figure_cue': fig_cue,
            'table_cue': table_cue,
        }
    return blocks


def inspect_pdf_text_and_sessions(pdf_path):
    """Inspect text-page coverage and merged SESSION - N divider pages."""
    with pymupdf.open(pdf_path) as doc:
        page_count = len(doc)
        text_pages = 0
        session_markers = []
        for pno, page in enumerate(doc, 1):
            txt = page.get_text('text').strip()
            if txt:
                text_pages += 1
                m = re.fullmatch(r'SESSION\s*[-–—]\s*(\d+)', txt, re.I)
                if m:
                    session_markers.append((int(m.group(1)), pno))
        return {
            'page_count': page_count,
            'text_pages': text_pages,
            'session_markers': session_markers,
        }


def extract_section_scoped_keys(key_pdf_path, key_page_range=None):
    """Parse section-scoped answer key tables (2014 2-col, 2016, 2018, 2020)."""
    rows = []
    seen_keys = set()
    with pymupdf.open(key_pdf_path) as doc:
        p_lo, p_hi = key_page_range if key_page_range else (1, len(doc))
        in_key_section = key_page_range is not None
        for pno in range(p_lo, p_hi + 1):
            page = doc[pno - 1]
            lines = _group_words_into_lines(page)
            page_txt = ' '.join(l for _, l in lines)
            if re.search(r'(?i)(Answer\s+Key|Key/Range|Key\s+Marks|Que\.Type|Key\s*/\s*Range)', page_txt):
                in_key_section = True
            if not in_key_section:
                continue

            # Check for 2-column 2014 key format (GA/CS <num> <key/range> <marks>)
            if re.search(r'(?i)Key\s*/\s*Range\s+Marks\s+Key\s*/\s*Range\s+Marks', page_txt):
                words = page.get_text('words')
                for col in (0, 1):
                    sub = [w for w in words if (w[0] < 300 if col == 0 else w[0] >= 300)]
                    grouped = []
                    for x0, y0, _x1, _y1, w, *_ in sorted(sub, key=lambda z: (round(z[1] / 3.0), z[0])):
                        if not grouped or abs(grouped[-1][0] - y0) > 4.0:
                            grouped.append([y0, [(x0, w)]])
                        else:
                            grouped[-1][1].append((x0, w))
                    for _, items in grouped:
                        l = ' '.join(w for _, w in sorted(items)).replace('\xa0', ' ')
                        m2 = re.match(r'^(GA|CS)\s+(\d+)\s+(.+?)\s+([12])$', l)
                        if m2:
                            sec, n, raw, mk = m2.groups()
                            raw = raw.strip()
                            typ = 'MCQ' if re.fullmatch(r'[A-D]', raw) else ('NAT' if re.search(r'\d', raw) else 'MCQ')
                            key_id = (sec, int(n))
                            if key_id not in seen_keys:
                                seen_keys.add(key_id)
                                rows.append({
                                    'section': sec,
                                    'section_number': int(n),
                                    'session': None,
                                    'type': typ,
                                    'official_key_raw': raw,
                                    'marks': int(mk),
                                    'key_page': pno,
                                })
                continue

            for idx, (_y0, raw_line) in enumerate(lines):
                line = raw_line.replace('\xa0', ' ')
                # 6-col format (2020): Q.No Session Type Section [Key] Marks
                m6 = re.match(r'^(\d+)\s+(\d+)\s+(MCQ|MSQ|NAT)\s+(GA|CS[-\d]*)\s*(.*?)\s*([12])$', line)
                if m6:
                    n, sess, typ, sec, raw, mk = m6.groups()
                    raw = raw.strip()
                    if not raw and 0 < idx < len(lines) - 1:
                        above = lines[idx - 1][1].replace('\xa0', ' ').strip()
                        below = lines[idx + 1][1].replace('\xa0', ' ').strip()
                        raw = f'{above} {below}'.strip()
                    key_id = (sec, int(n))
                    if key_id not in seen_keys:
                        seen_keys.add(key_id)
                        rows.append({
                            'section': sec,
                            'section_number': int(n),
                            'session': int(sess),
                            'type': typ,
                            'official_key_raw': raw,
                            'marks': int(mk),
                            'key_page': pno,
                        })
                    continue

                # 5-col format (2016, 2018): Q.No Type Section Key/Range Marks
                m5 = re.match(r'^(\d+)\s+(MCQ|MSQ|NAT)\s+(GA|CS[-\d]*)\s+(.+?)\s+([12])$', line)
                if m5:
                    n, typ, sec, raw, mk = m5.groups()
                    key_id = (sec, int(n))
                    if key_id not in seen_keys:
                        seen_keys.add(key_id)
                        rows.append({
                            'section': sec,
                            'section_number': int(n),
                            'session': None,
                            'type': typ,
                            'official_key_raw': raw.strip(),
                            'marks': int(mk),
                            'key_page': pno,
                        })
    sec_rank = {'GA': 0}
    rows.sort(key=lambda r: (sec_rank.get(r['section'], 1), r['section_number']))
    for seq, r in enumerate(rows, 1):
        r['number'] = seq
    return rows


def extract_booklet_a_keys(key_pdf_path, key_page_range=None):
    """Parse 4-booklet (Code A..D / ORS A..D) 2012/2013 answer keys using Column A only."""
    rows = {}
    with pymupdf.open(key_pdf_path) as doc:
        p_lo, p_hi = key_page_range if key_page_range else (1, len(doc))
        for pno in range(p_lo, p_hi + 1):
            for _, raw_line in _group_words_into_lines(doc[pno - 1]):
                line = raw_line.replace('\xa0', ' ')
                m = re.match(r'^(CS|GA)\s+(\d+)\s+(.+)$', line)
                if not m:
                    continue
                _sec_lbl, n_str, cols_str = m.groups()
                qn = int(n_str)
                tokens = re.findall(r'Marks\s+to\s+All|[A-D]', cols_str, re.I)
                if len(tokens) != 4:
                    continue
                raw_a = 'MTA' if re.search(r'Marks\s+to\s+All', tokens[0], re.I) else tokens[0].upper()
                # Declared 2012/2013 GATE CS marking scheme: Q1-25 (1m), Q26-55 (2m), Q56-60 (1m), Q61-65 (2m).
                marks = 1 if (1 <= qn <= 25 or 56 <= qn <= 60) else 2
                section = 'GA' if qn >= 56 else 'CS'
                rows[qn] = {
                    'number': qn,
                    'session': None,
                    'type': 'MCQ',
                    'section': section,
                    'official_key_raw': raw_a,
                    'marks': marks,
                    'key_page': pno,
                }
    return rows


def extract_section_scoped_blocks(paper_pdf_path, page_range=None):
    """Extract question blocks for section-scoped papers (GA Q1..10 then CS Q1..55)."""
    all_lines = []
    page_images = {}
    page_curves = {}

    with pymupdf.open(paper_pdf_path) as doc:
        recurring_sizes = _detect_recurring_image_sizes(doc)
        recurring_curves = _detect_recurring_curve_rects(doc)
        p_lo, p_hi = page_range if page_range else (1, len(doc))
        for pno in range(p_lo, p_hi + 1):
            page = doc[pno - 1]
            lines = _group_words_into_lines(page)
            page_txt = ' '.join(l for _, l in lines)
            if re.search(r'(?i)(Answer\s+Key\s*-|Q\.No\.\s+Type\s+Section\s+Key/Range|Q\.No\.\s+Session\s+Que\.Type|Key\s*/\s*Range\s+Marks\s+Key\s*/\s*Range)', page_txt):
                continue

            imgs = []
            for idx, im in enumerate(page.get_image_info(xrefs=True), 1):
                if (im['width'], im['height']) in recurring_sizes:
                    continue
                bbox = im['bbox']
                imgs.append({
                    'y0': round(bbox[1], 1),
                    'y1': round(bbox[3], 1),
                    'xref': im.get('xref'),
                    'size': [im['width'], im['height']],
                    'label': f'p{pno}:xref{im.get("xref") or idx}',
                })
            page_images[pno] = imgs

            curve_ys = []
            for d in page.get_drawings():
                if any(it[0] == 'c' for it in d.get('items', [])) and d.get('rect'):
                    r = d['rect']
                    key_rect = (round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1))
                    if key_rect not in recurring_curves:
                        curve_ys.append((round(r.y0, 1), round(r.y1, 1)))
            page_curves[pno] = curve_ys

            for y0, txt in lines:
                if re.match(r'^(GATE \d{4}|(GA|CS)\s+\d+/\d+|Set-\d+|Copyright\s*:)', txt):
                    continue
                all_lines.append((pno, y0, txt))

    raw_starts = []
    for idx, (pno, y0, txt) in enumerate(all_lines):
        m = re.match(r'^(?:CS0?\d\s+)?(?:Q\.No\.\s*|Q\.\s*)(\d+)\b(?!\s*[–—-])', txt)
        if m:
            raw_starts.append((idx, pno, y0, int(m.group(1))))

    ordered = []
    in_cs = False
    seen_sec_nums = set()
    for idx, pno, y0, qn in raw_starts:
        if not in_cs and qn == 1 and ('GA', 1) in seen_sec_nums:
            in_cs = True
        sec = 'CS' if in_cs else 'GA'
        if (sec, qn) not in seen_sec_nums and ((sec == 'GA' and 1 <= qn <= 10) or (sec == 'CS' and 1 <= qn <= 55)):
            seen_sec_nums.add((sec, qn))
            ordered.append((len(ordered) + 1, sec, qn, idx))

    blocks = {}
    for i, (seq_no, sec, sec_qn, sidx) in enumerate(ordered):
        eidx = ordered[i + 1][3] if i + 1 < len(ordered) else len(all_lines)
        chunk = all_lines[sidx:eidx]
        pages_used = sorted({p for p, _, _ in chunk})
        start_page, start_y, _ = chunk[0]
        end_page, end_y, _ = chunk[-1]

        imgs_in_span = []
        for pno in pages_used:
            for im in page_images.get(pno, []):
                in_top = (pno > start_page) or (im['y1'] >= start_y - 12.0)
                in_bot = (pno < end_page) or (im['y0'] <= end_y + 25.0)
                if in_top and in_bot:
                    imgs_in_span.append(im)

        has_vector_curves = False
        for pno in pages_used:
            for cy0, cy1 in page_curves.get(pno, []):
                in_top = (pno > start_page) or (cy1 >= start_y - 12.0)
                in_bot = (pno < end_page) or (cy0 <= end_y + 25.0)
                if in_top and in_bot:
                    has_vector_curves = True
                    break

        full_txt = '\n'.join(t for _, _, t in chunk)
        full_txt = re.split(r'\nQ\.?\s*\d+\s*[–—-]\s*Q\.?\s*\d+\s+carry', full_txt, flags=re.I)[0]
        stem_txt = re.split(r'\n\([A-D]\)|(?<!\S)\(A\)\s', full_txt, maxsplit=1)[0]
        stem_txt = re.sub(r'^(?:Q\.No\.\s*|Q\.\s*)\d+\s*', '', stem_txt).strip()

        opt_seq = _extract_option_sequence(chunk, full_txt)
        fig_cue = bool(re.search(r'\b(figure|diagram|shown below|following circuit|graph shown|plot|tree shown)\b', full_txt, re.I))
        table_cue = bool(re.search(r'\b(List\s+I|List\s+II|Next\s+State|Semantic\s+Rules)\b', full_txt, re.I))

        blocks[seq_no] = {
            'number': seq_no,
            'section': sec,
            'section_number': sec_qn,
            'paper_page': start_page,
            'paper_pages': pages_used,
            'stem_text_for_hash': stem_txt,
            'full_text_for_match': full_txt,
            'option_sequence': opt_seq,
            'raster_images': [im['label'] for im in imgs_in_span],
            'raster_image_details': imgs_in_span,
            'has_vector_curves': has_vector_curves,
            'figure_cue': fig_cue,
            'table_cue': table_cue,
        }
    return blocks
