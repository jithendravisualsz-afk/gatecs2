"""Lightweight PyMuPDF document-quality inventory across documents/ and bulk-archive/CS/.

Classifies PDFs (text-based, scanned, mixed-content), measures selectable text
coverage, detects embedded raster content, answer-key readability, merged
session boundaries, and compares bulk-archive/CS alternatives without OCR.
"""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / 'documents'
BULK = ROOT / 'bulk-archive' / 'CS'
REPORT = ROOT / 'reports'


def sha256_file(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def _detect_recurring_image_sizes(doc):
    n = len(doc)
    if n <= 2:
        return set()
    c = Counter()
    for p in doc:
        c.update({(im['width'], im['height']) for im in p.get_image_info(xrefs=False)})
    thr = max(3, n // 2)
    return {sz for sz, cnt in c.items() if cnt >= thr}


def inspect_quality(path):
    head = path.read_bytes()[:16]
    if not head.startswith(b'%PDF-'):
        return {'validPdf': False, 'error': f'Invalid header {head[:8]!r}', 'classification': 'corrupted'}

    with pymupdf.open(path) as doc:
        pages = len(doc)
        if pages == 0:
            return {'validPdf': False, 'error': '0 pages', 'classification': 'corrupted'}

        recurring = _detect_recurring_image_sizes(doc)
        text_pages = 0
        total_chars = 0
        non_logo_image_pages = 0
        total_non_logo_images = 0
        fullpage_image_pages = 0
        session_markers = []
        key_cue_pages = []
        set_hints = set()

        for pno, page in enumerate(doc, 1):
            txt = page.get_text('text').strip()
            ch = len(txt)
            total_chars += ch
            if ch > 0:
                text_pages += 1
            if re.fullmatch(r'SESSION\s*[-–—]\s*\d+', txt, re.I):
                session_markers.append({'page': pno, 'label': txt})
            if re.search(r'(?i)(Answer\s+Key|Key\s*/\s*Range|Que\.Type|Code\s*:\s*A\s+Code\s*:\s*B|Q\.?\s*No\.?\s+.*Marks)', txt):
                key_cue_pages.append(pno)
            for m in re.findall(r'(?i)\b(?:Set|Session|CS)[-\s]*(0?[123567])\b', txt[:400]):
                set_hints.add(m.lstrip('0') or m)

            prect = page.rect
            parea = max(1.0, prect.width * prect.height)
            imgs = [im for im in page.get_image_info(xrefs=False) if (im['width'], im['height']) not in recurring]
            if imgs:
                non_logo_image_pages += 1
                total_non_logo_images += len(imgs)
                img_area = sum(
                    max(0.0, (im['bbox'][2] - im['bbox'][0]) * (im['bbox'][3] - im['bbox'][1]))
                    for im in imgs
                )
                if img_area >= 0.45 * parea and ch < 350:
                    fullpage_image_pages += 1

        text_cov = round(text_pages / pages, 3)
        avg_chars = round(total_chars / pages, 1)

        # Classification logic:
        # - scanned: <= 10% pages have selectable text (or only divider pages)
        # - mixed-content: has text layer, but >= 40% pages have large raster stems/images or avg chars < 250 with images
        # - text-based: high selectable text coverage and minimal raster-stem reliance
        if text_pages == 0 or (text_cov <= 0.1 and avg_chars < 50):
            cls = 'scanned'
        elif fullpage_image_pages >= max(2, int(0.35 * pages)) or (non_logo_image_pages >= max(3, int(0.5 * pages)) and avg_chars < 300):
            cls = 'mixed-content'
        else:
            cls = 'text-based'

        return {
            'validPdf': True,
            'pages': pages,
            'textPages': text_pages,
            'textCoverage': text_cov,
            'avgCharsPerPage': avg_chars,
            'nonLogoImagePages': non_logo_image_pages,
            'totalNonLogoImages': total_non_logo_images,
            'fullOrStemImagePages': fullpage_image_pages,
            'classification': cls,
            'keyCuePages': key_cue_pages,
            'sessionMarkers': session_markers,
            'mergedSetHints': sorted(set_hints),
        }


def main():
    doc_files = sorted([p for p in DOC.glob('*.pdf') if p.is_file()])
    bulk_files = sorted([p for p in BULK.glob('*.pdf') if p.is_file()]) if BULK.exists() else []

    doc_rows = []
    doc_by_sha = {}
    cls_counts = Counter()

    for p in doc_files:
        yr_m = re.match(r'^(\d{4})-(paper|key|syllabus)-', p.name)
        year = int(yr_m.group(1)) if yr_m else None
        role = yr_m.group(2) if yr_m else 'other'
        h = sha256_file(p)
        q = inspect_quality(p)
        cls_counts[q['classification']] += 1
        row = {'file': p.name, 'year': year, 'role': role, 'bytes': p.stat().st_size, 'sha256': h, **q}
        doc_rows.append(row)
        doc_by_sha[h] = row

    bulk_comparisons = []
    for p in bulk_files:
        yr_m = re.search(r'(20\d{2})', p.name)
        year = int(yr_m.group(1)) if yr_m else None
        h = sha256_file(p)
        q = inspect_quality(p)
        same_sha = doc_by_sha.get(h)
        # Compare against documents/ entries of the same year & role='paper'
        same_year_docs = [d for d in doc_rows if d['year'] == year and d['role'] == 'paper']
        better_than_docs = False
        if not same_sha and q.get('validPdf'):
            for d in same_year_docs:
                if q['textCoverage'] > d.get('textCoverage', 0) + 0.05 or q['avgCharsPerPage'] > d.get('avgCharsPerPage', 0) * 1.25:
                    better_than_docs = True
        bulk_comparisons.append({
            'file': p.name,
            'year': year,
            'bytes': p.stat().st_size,
            'sha256MatchInDocuments': same_sha['file'] if same_sha else None,
            'classification': q['classification'],
            'pages': q.get('pages', 0),
            'textPages': q.get('textPages', 0),
            'textCoverage': q.get('textCoverage', 0),
            'avgCharsPerPage': q.get('avgCharsPerPage', 0),
            'keyCuePages': q.get('keyCuePages', []),
            'betterTextQualityThanDocuments': better_than_docs,
        })

    out = {
        'documentsCount': len(doc_rows),
        'classificationCounts': dict(cls_counts),
        'documents': doc_rows,
        'bulkArchiveCount': len(bulk_comparisons),
        'bulkArchiveComparisons': bulk_comparisons,
    }
    out_path = REPORT / 'document-quality-inventory.json'
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print('Classification counts:', dict(cls_counts))
    print('\n=== DOCUMENTS SUMMARY (2007-2026) ===')
    for d in doc_rows:
        print(f"{d['file']:34s} | {d['classification']:13s} | p={d.get('pages',0):2d} txt={d.get('textPages',0):2d} ({d.get('textCoverage',0):.2f}) avgCh={d.get('avgCharsPerPage',0):6.1f} | imgP={d.get('nonLogoImagePages',0):2d} stemImgP={d.get('fullOrStemImagePages',0):2d} | keys={d.get('keyCuePages',[])} sess={len(d.get('sessionMarkers',[]))}")
    print('\n=== BULK-ARCHIVE DIFFS VS DOCUMENTS (non-SHA-duplicate) ===')
    for b in bulk_comparisons:
        if not b['sha256MatchInDocuments']:
            print(f"{b['file']:16s} | {b['classification']:13s} | p={b['pages']:2d} txt={b['textPages']:2d} ({b['textCoverage']:.2f}) avgCh={b['avgCharsPerPage']:6.1f} | better={b['betterTextQualityThanDocuments']} | keys={b['keyCuePages']}")


if __name__ == '__main__':
    main()
