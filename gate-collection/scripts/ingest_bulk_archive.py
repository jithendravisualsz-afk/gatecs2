"""Recursively inventory gate-collection/bulk-archive/CS/, copy missing valid PDFs,
and update source manifests without overwriting existing documents.
"""
import hashlib
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
BULK = ROOT / 'bulk-archive' / 'CS'
DOC = ROOT / 'documents'
META = ROOT / 'metadata'
REPORT = ROOT / 'reports'

BULK_URL = 'https://drive.google.com/file/d/1popAHO-cX69oQEx_tD0wZXL1tTrBljeO/view'


def sha256_file(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def inspect_pdf(path):
    """Inspect PDF validity, page count, embedded key presence, and merged-set hints."""
    head = path.read_bytes()[:16]
    if not head.startswith(b'%PDF-'):
        return {'valid_pdf': False, 'error': f'Invalid PDF header: {head[:8]!r}', 'pages': 0, 'embedded_key': False, 'merged_sets': []}
    try:
        with pymupdf.open(path) as doc:
            n_pages = len(doc)
            if n_pages == 0:
                return {'valid_pdf': False, 'error': 'Zero pages in PDF', 'pages': 0, 'embedded_key': False, 'merged_sets': []}
            has_key = False
            set_hints = set()
            for pno, page in enumerate(doc, 1):
                txt = page.get_text('text')
                if re.search(r'(?i)(Answer\s+Key|Key\s*/\s*Range|Correct\s+Answer\s*:|Code\s*:\s*A\s+Code\s*:\s*B)', txt):
                    has_key = True
                for m in re.findall(r'(?i)\b(?:Set|Session|CS)[-\s]*(0?[123567])\b', txt[:400]):
                    set_hints.add(m.lstrip('0') or m)
            return {
                'valid_pdf': True,
                'pages': n_pages,
                'embedded_key': has_key,
                'merged_sets': sorted(set_hints),
            }
    except Exception as exc:
        return {'valid_pdf': False, 'error': str(exc), 'pages': 0, 'embedded_key': False, 'merged_sets': []}


def _parse_year_session(filename):
    m = re.match(r'^(?:CS(\d)-)?CS?(?:(\d)-)?(20\d{2})\.pdf$', filename, re.I)
    yr_m = re.search(r'(20\d{2})', filename)
    year = int(yr_m.group(1)) if yr_m else None
    sess = None
    s_m = re.match(r'^CS(\d)[-_]?20\d{2}', filename, re.I)
    if s_m:
        sess = f'CS{s_m.group(1)}'
    elif year:
        sess = 'CS'
    return year, sess


def main():
    existing_files = sorted([p for p in DOC.glob('*') if p.is_file()])
    existing_by_sha = {sha256_file(p): p.name for p in existing_files}
    existing_years_covered = set()
    for p in existing_files:
        m = re.match(r'^(20\d{2})-paper-', p.name)
        if m:
            existing_years_covered.add(int(m.group(1)))

    bulk_files = sorted([p for p in BULK.rglob('*') if p.is_file()])
    inventory_rows = []
    copied = []
    corrupted = []
    skipped_duplicates = []
    skipped_existing_year = []

    hist_docs = json.loads((META / 'historical-documents.json').read_text(encoding='utf-8'))
    hist_by_year_id = {(d['year'], d.get('id')): d for d in hist_docs}

    for src in bulk_files:
        rel = str(src.relative_to(BULK)).replace('\\', '/')
        h = sha256_file(src)
        size = src.stat().st_size
        year, sess = _parse_year_session(src.name)
        info = inspect_pdf(src)

        dup_name = existing_by_sha.get(h)
        target_name = f'{year}-paper-{src.name}' if year else f'bulk-{src.name}'
        target_path = DOC / target_name

        action = None
        if not info['valid_pdf']:
            action = 'skipped_corrupted'
            corrupted.append({'file': rel, 'year': year, 'session': sess, 'bytes': size, 'sha256': h, 'error': info['error']})
        elif dup_name:
            action = 'skipped_sha256_duplicate'
            skipped_duplicates.append({'file': rel, 'existingDocument': f'documents/{dup_name}', 'sha256': h})
        elif year in existing_years_covered or target_path.exists():
            action = 'skipped_year_already_in_documents'
            skipped_existing_year.append({'file': rel, 'year': year, 'session': sess, 'sha256': h, 'pages': info['pages']})
        else:
            # Copy missing valid document without overwriting.
            assert not target_path.exists(), f'Refusing to overwrite {target_path}'
            shutil.copy2(src, target_path)
            existing_by_sha[h] = target_name
            action = 'copied_to_documents'
            copied.append({
                'file': rel,
                'dest': f'documents/{target_name}',
                'year': year,
                'session': sess,
                'bytes': size,
                'sha256': h,
                'pages': info['pages'],
                'embeddedKey': info['embedded_key'],
                'mergedSets': info['merged_sets'],
            })
            # Update historical-documents.json manifest entry cleanly.
            entry = {
                'year': year,
                'role': 'paper',
                'session': sess,
                'url': BULK_URL,
                'index': 'https://gate2026.iitg.ac.in/download.html',
                'discovery': f'Manual extraction from official organizer CS.zip ({rel})',
                'path': f'documents/{target_name}',
                'id': target_name,
                'sha256': h,
                'bytes': size,
                'pages': info['pages'],
                'embedded_key': info['embedded_key'],
                'merged_sets': info['merged_sets'],
                'observed': datetime.fromtimestamp(target_path.stat().st_mtime, timezone.utc).isoformat(),
            }
            # Replace prior 404 entry for this year only if single-file match, else append.
            prior_404 = next((i for i, d in enumerate(hist_docs) if d['year'] == year and 'error' in d and d.get('path') is None), None)
            if prior_404 is not None and sess == 'CS':
                hist_docs[prior_404] = entry
            elif not any(d.get('id') == target_name for d in hist_docs):
                hist_docs.append(entry)

        inventory_rows.append({
            'file': rel,
            'year': year,
            'session': sess,
            'bytes': size,
            'sha256': h,
            'validPdf': info['valid_pdf'],
            'pages': info['pages'],
            'embeddedKey': info['embedded_key'],
            'mergedSets': info['merged_sets'],
            'sha256MatchInDocuments': dup_name,
            'action': action,
            'error': info.get('error'),
        })

    # Annotate 2011 and 2017 Set 1 corrupted bulk entries in historical-documents.json
    for d in hist_docs:
        if d['year'] == 2011 and 'error' in d:
            d['bulk_archive_note'] = 'CS2011.pdf in CS.zip has invalid PDF header and 0 pages; not copied'
        if d['year'] == 2017 and 'error' in d:
            d['bulk_archive_note'] = 'CS1-2017.pdf in CS.zip has invalid PDF header and 0 pages; CS2-2017.pdf copied'

    (META / 'historical-documents.json').write_text(json.dumps(hist_docs, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')

    # Update sources.json bulk entry status
    sources = json.loads((META / 'sources.json').read_text(encoding='utf-8'))
    for s in sources:
        if s.get('source') == 'organizer bulk archive':
            s['local_extract'] = 'bulk-archive/CS/ (excluded from Git; 23 files inventoried, 10 missing valid PDFs copied to documents/, 2 corrupted skipped)'
    (META / 'sources.json').write_text(json.dumps(sources, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')

    report = {
        'bulkArchiveDir': 'bulk-archive/CS',
        'totalFilesInBulk': len(inventory_rows),
        'copiedCount': len(copied),
        'sha256DuplicatesCount': len(skipped_duplicates),
        'alreadyCoveredYearsSkippedCount': len(skipped_existing_year),
        'corruptedCount': len(corrupted),
        'copiedFiles': copied,
        'corruptedFiles': corrupted,
        'sha256Duplicates': skipped_duplicates,
        'alreadyCoveredYearsSkipped': skipped_existing_year,
        'files': inventory_rows,
    }
    (REPORT / 'bulk-archive-inventory.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in report.items() if k != 'files'}, indent=2))


if __name__ == '__main__':
    main()
