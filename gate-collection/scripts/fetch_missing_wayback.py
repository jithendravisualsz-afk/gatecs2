"""Acquire missing 2007-2021 official GATE CS papers and keys from existing Wayback leads.

Enforces robots.txt, bounded timeouts/retries, PDF header/page/identity checks,
SHA-256 verification, and manifest updates without bypassing access controls.
"""
import hashlib
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import pymupdf
import requests

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / 'documents'
META = ROOT / 'metadata'
REPORT = ROOT / 'reports'

AGENT = 'GateOSResearch/1.0'
TIMEOUT_SEC = 30
MAX_RETRIES = 2
CRAWL_DELAY_SEC = 2.0


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def check_robots(session, url, policies):
    parts = urlsplit(url)
    host = f'{parts.scheme}://{parts.netloc}'
    if host not in policies:
        rp = RobotFileParser()
        try:
            r = session.get(f'{host}/robots.txt', timeout=TIMEOUT_SEC)
            if r.status_code in (404, 410):
                rp.parse([])
            elif r.ok:
                rp.parse(r.text.splitlines())
            else:
                return False, f'robots.txt HTTP {r.status_code}'
        except Exception as exc:
            return False, f'robots.txt fetch error: {exc}'
        policies[host] = rp
    rp = policies[host]
    if not rp.can_fetch(AGENT, url):
        return False, f'Disallowed by {host}/robots.txt for {AGENT}'
    return True, None


def validate_pdf_bytes(data, year, role):
    """Verify PDF header, non-HTML content, page count > 0, and basic identity cues."""
    if data.lstrip()[:20].lower().startswith((b'<!doctype', b'<html')):
        return False, 'Rejected HTML error/interstitial page', 0
    if not data.startswith(b'%PDF-'):
        return False, f'Invalid PDF header: {data[:16]!r}', 0
    try:
        with pymupdf.open(stream=data, filetype='pdf') as doc:
            n_pages = len(doc)
            if n_pages == 0:
                return False, 'PDF has 0 pages', 0
            sample_text = ' '.join(doc[i].get_text('text') for i in range(min(2, n_pages)))
            yr_ok = str(year) in sample_text or str(year % 100) in sample_text
            cs_ok = bool(re.search(r'(?i)\b(CS|Computer\s+Science|GATE)\b', sample_text))
            if role == 'key' and not (cs_ok or re.search(r'(?i)(Answer|Key|Q\.?\s*No|MCQ|NAT)', sample_text)):
                return False, 'Identity check failed: key PDF lacks expected GATE/CS/key cues', n_pages
            if role == 'paper' and n_pages < 3 and not cs_ok:
                return False, 'Identity check failed: paper PDF unexpectedly short or lacks CS/GATE cues', n_pages
            return True, None, n_pages
    except Exception as exc:
        return False, f'PyMuPDF open error: {exc}', 0


def build_target_list():
    inv = json.loads((REPORT / 'inventory-2007-2021.json').read_text(encoding='utf-8'))
    leads = json.loads((META / 'historical-paper-key-leads.json').read_text(encoding='utf-8'))

    targets = []
    # 1. Missing papers (from inventory-2007-2021.json)
    for e in inv['entries']:
        if not e['paperPresent'] and e['officialPaperUrls']:
            url = e['officialPaperUrls'][0]
            fn = url.split('/')[-1]
            targets.append({
                'year': e['year'],
                'set': e['set'],
                'role': 'paper',
                'url': url,
                'dest_name': f"{e['year']}-paper-{fn}",
            })

    # 2. Missing keys (only entries with keyPresent == False and located URLs)
    seen_key_urls = set()
    for e in inv['entries']:
        if e['keyPresent'] is False:
            if not e['officialKeyUrls']:
                continue
            for url in e['officialKeyUrls']:
                if url in seen_key_urls:
                    continue
                seen_key_urls.add(url)
                fn = url.split('/')[-1]
                # Disambiguate 2014/2017/2016 filenames cleanly
                set_tag = e['set'].replace(' ', '')
                prefix = f"{e['year']}-key-"
                dest_name = f"{prefix}{fn}" if str(e['year']) in fn or set_tag in fn else f"{prefix}{set_tag}-{fn}"
                targets.append({
                    'year': e['year'],
                    'set': e['set'],
                    'role': 'key',
                    'url': url,
                    'dest_name': dest_name,
                })
    return targets


def main():
    targets = build_target_list()
    session = requests.Session()
    session.headers['User-Agent'] = AGENT
    policies = {}

    hist_docs = json.loads((META / 'historical-documents.json').read_text(encoding='utf-8'))
    downloaded = []
    inaccessible = []
    skipped_existing = []

    for item in targets:
        dest = DOC / item['dest_name']
        if dest.exists():
            skipped_existing.append({**item, 'path': f"documents/{item['dest_name']}"})
            continue

        allowed, rob_err = check_robots(session, item['url'], policies)
        if not allowed:
            inaccessible.append({**item, 'reason': rob_err})
            print(f"BLOCKED {item['dest_name']}: {rob_err}", flush=True)
            continue

        data = None
        last_err = None
        for attempt in range(1, MAX_RETRIES + 2):
            try:
                time.sleep(CRAWL_DELAY_SEC)
                resp = session.get(item['url'], timeout=TIMEOUT_SEC, allow_redirects=True)
                if resp.status_code == 200:
                    ok, val_err, n_pages = validate_pdf_bytes(resp.content, item['year'], item['role'])
                    if ok:
                        data = resp.content
                        break
                    last_err = val_err
                else:
                    last_err = f'HTTP {resp.status_code}'
            except Exception as exc:
                last_err = str(exc)
            if attempt <= MAX_RETRIES:
                time.sleep(2.0 * attempt)

        if data is None:
            inaccessible.append({**item, 'reason': last_err})
            print(f"FAILED {item['dest_name']}: {last_err}", flush=True)
            continue

        h = sha256_bytes(data)
        dest.write_bytes(data)
        rel_path = f"documents/{item['dest_name']}"
        downloaded.append({
            'year': item['year'],
            'set': item['set'],
            'role': item['role'],
            'url': item['url'],
            'path': rel_path,
            'bytes': len(data),
            'pages': n_pages,
            'sha256': h,
        })
        print(f"OK {item['dest_name']} ({n_pages}p, {len(data)} bytes)", flush=True)

        # Update historical-documents.json
        doc_entry = {
            'year': item['year'],
            'role': item['role'],
            'set': item['set'],
            'url': item['url'],
            'index': 'https://www.smartailabs.in/previous-year-papers/gate_cs/',
            'discovery': 'historical-paper-key-leads.json archived official URL',
            'path': rel_path,
            'id': item['dest_name'],
            'sha256': h,
            'bytes': len(data),
            'pages': n_pages,
            'observed': datetime.fromtimestamp(dest.stat().st_mtime, timezone.utc).isoformat(),
        }
        prior_404 = next(
            (i for i, d in enumerate(hist_docs) if d['year'] == item['year'] and d.get('role') == item['role'] and 'error' in d and 'path' not in d),
            None,
        )
        if prior_404 is not None and item['role'] == 'paper' and item['set'] in ('Standard Set', 'Set 1'):
            hist_docs[prior_404] = doc_entry
        elif not any(d.get('id') == item['dest_name'] for d in hist_docs):
            hist_docs.append(doc_entry)

    (META / 'historical-documents.json').write_text(json.dumps(hist_docs, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')

    report = {
        'targetsCount': len(targets),
        'downloadedCount': len(downloaded),
        'inaccessibleCount': len(inaccessible),
        'skippedExistingCount': len(skipped_existing),
        'downloaded': downloaded,
        'inaccessibleForManualDownload': inaccessible,
        'skippedExisting': skipped_existing,
    }
    (REPORT / 'wayback-acquisition-report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in report.items() if k != 'skippedExisting'}, indent=2))


if __name__ == '__main__':
    main()
