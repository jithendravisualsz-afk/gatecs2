"""Deterministic inventory of local vs. expected GATE CS papers/keys (2007-2021).

Reuses existing manifests (sources.json, official-documents.json,
historical-documents.json, historical-locators.json,
historical-paper-key-leads.json, coverage-by-year-session.csv) without
downloading files or bypassing robots restrictions.
"""
import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / 'metadata'
DOC = ROOT / 'documents'
REPORT = ROOT / 'reports'

# Expected official session inventory for 2007-2021 from coverage-by-year-session.csv.
EXPECTED_KEY_EXPECTATION = {
    2021: 'separate_merged_scan',
    2020: 'embedded_in_paper',
    2019: 'embedded_in_paper',
    2018: 'embedded_in_paper',
    2017: 'separate_key_expected',
    2016: 'separate_key_expected',
    2015: 'embedded_in_paper',
    2014: 'separate_key_partial_cs1_cs2',
    2013: 'separate_key_expected',
    2012: 'embedded_in_paper',
    2011: 'no_official_key_published',
    2010: 'no_official_key_published',
    2009: 'no_official_key_published',
    2008: 'no_official_key_published',
    2007: 'no_official_key_published',
}


def _match_local_files(year, set_label):
    """Find local PDFs in documents/ matching a given year and optionally set."""
    all_pdfs = sorted(DOC.glob('*.pdf'))
    yr_str = str(year)
    matched_papers = []
    matched_keys = []

    set_num = None
    m_set = re.search(r'Set\s*(\d+)', set_label)
    if m_set:
        set_num = m_set.group(1)

    for p in all_pdfs:
        name = p.name
        if not (name.startswith(f'{yr_str}-') or name.startswith(f'bulk-{yr_str}-') or yr_str in name):
            continue
        low = name.lower()
        is_key = ('key' in low or 'ans' in low)
        # Merged multi-set PDFs cover all sets for that year.
        is_merged = (
            'merged' in low
            or name in (f'{yr_str}-paper-cs_{yr_str}.pdf', f'{yr_str}-paper-CS{yr_str}.pdf')
        )
        if set_num and not is_merged:
            has_set_hint = re.search(rf'(?:cs0?{set_num}|s0?{set_num}|set[-_]?{set_num})', low)
            has_other_set = re.search(r'(?:cs0?[123]|s0?[123567]|set[-_]?[123])', low)
            if has_other_set and not has_set_hint:
                continue
        rel = str(p.relative_to(ROOT)).replace('\\', '/')
        if is_key:
            matched_keys.append(rel)
        else:
            matched_papers.append(rel)
    return matched_papers, matched_keys


def build_inventory():
    sources = json.loads((META / 'sources.json').read_text(encoding='utf-8'))
    leads = json.loads((META / 'historical-paper-key-leads.json').read_text(encoding='utf-8'))
    locators = json.loads((META / 'historical-locators.json').read_text(encoding='utf-8'))
    off_docs = json.loads((META / 'official-documents.json').read_text(encoding='utf-8'))

    bulk_src = next(s for s in sources if s['source'] == 'organizer bulk archive')
    cov_rows = [
        r
        for r in csv.DictReader((REPORT / 'coverage-by-year-session.csv').open(encoding='utf-8'))
        if 2007 <= int(r['year']) <= 2021
    ]

    leads_by_year = {}
    for row in leads:
        leads_by_year.setdefault(row['year'], []).append(row)

    off_by_year = {}
    for d in off_docs:
        if 2007 <= d['year'] <= 2021 and d['role'] in ('paper', 'key'):
            off_by_year.setdefault(d['year'], []).append(d)

    entries = []
    counts = Counter()

    for r in cov_rows:
        year = int(r['year'])
        set_label = r['set']
        papers, keys = _match_local_files(year, set_label)

        key_mode = EXPECTED_KEY_EXPECTATION[year]
        paper_present = len(papers) > 0
        if key_mode in ('embedded_in_paper', 'embedded_in_paper_per_lead'):
            key_present = paper_present
        elif key_mode == 'no_official_key_published':
            key_present = None
        else:
            key_present = len(keys) > 0

        if paper_present and (key_present is True):
            status = 'complete_local_files'
        elif paper_present and (key_present is False):
            status = 'paper_present_key_missing'
        elif paper_present and (key_present is None):
            status = 'paper_present_no_official_key_published'
        elif not paper_present and (key_present is None):
            status = 'missing_paper_no_official_key_published'
        else:
            status = 'missing_paper_and_key'

        counts[status] += 1
        counts['expected_year_sessions'] += 1

        # Match historical leads for this year/set
        yr_leads = leads_by_year.get(year, [])
        m_set = re.search(r'Set\s*(\d+)', set_label)
        if m_set and len(yr_leads) > 1 and len(yr_leads) >= int(m_set.group(1)):
            yr_leads = [yr_leads[int(m_set.group(1)) - 1]]
        paper_urls = [d['url'] for d in off_by_year.get(year, []) if d['role'] == 'paper']
        key_urls = [d['url'] for d in off_by_year.get(year, []) if d['role'] == 'key']
        if not paper_urls:
            paper_urls = [x['paper_locator'] for x in yr_leads if x.get('paper_locator')]
        if not key_urls and key_mode not in ('embedded_in_paper', 'no_official_key_published'):
            key_urls = sorted({x['key_locator'] for x in yr_leads if x.get('key_locator')})

        entries.append({
            'year': year,
            'set': set_label,
            'expectedQuestions': int(r['expected']) if r['expected'] else None,
            'localPapers': papers,
            'localKeys': keys,
            'keyExpectation': key_mode,
            'paperPresent': paper_present,
            'keyPresent': key_present,
            'status': status,
            'officialPaperUrls': paper_urls,
            'officialKeyUrls': key_urls,
        })

    report = {
        'range': '2007-2021',
        'bulkArchive': {
            'folderUrl': bulk_src['url'],
            'csZipUrl': bulk_src['cs_zip'],
            'note': bulk_src['role'],
        },
        'summary': dict(counts),
        'missingPapersCount': sum(1 for e in entries if not e['paperPresent']),
        'missingExpectedKeysCount': sum(1 for e in entries if e['keyPresent'] is False),
        'entries': entries,
    }
    out = REPORT / 'inventory-2007-2021.json'
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in report.items() if k != 'entries'}, indent=2))


if __name__ == '__main__':
    build_inventory()
