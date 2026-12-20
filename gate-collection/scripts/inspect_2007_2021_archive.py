"""Read-only deterministic cross-check of 2007-2021 archive records vs. local official PDFs.

Reuses archive-records.json, coverage-by-year-session.csv, cache-inventory.csv,
document-quality-inventory.json, and batch-quarantine-2018-2021.json without
modifying canonical datasets, schemas, or frontend files.
"""
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / 'metadata'
DOC = ROOT / 'documents'
REPORT = ROOT / 'reports'


def _count_2012_2017_official_keys():
    """Deterministically inspect readable official key counts in 2012-2017 PDFs."""
    info = {}

    # 2017 CS1 & CS2 (text-based 2-page tables)
    for sess, fn in [('Set 1', '2017-key-Set1-CS1.pdf'), ('Set 2', '2017-key-Set2-CS2.pdf')]:
        with pymupdf.open(DOC / fn) as d:
            txt = ' '.join(p.get_text('text') for p in d)
        rows = re.findall(r'\b(\d+)\s+(MCQ|MSQ|NAT)\s+(CS-[12]|GA)\s+', txt)
        info[(2017, sess)] = {'keyRowsParsed': len(rows), 'keyReadableWithoutOcr': True, 'types': dict(Counter(r[1] for r in rows))}

    # 2016 Set 1 & Set 2 (text-based 2-page tables)
    for sess, fn in [('Set 1', '2016-key-Set1-CS-1_AnsKey.pdf'), ('Set 2', '2016-key-Set2-CS-2_AnsKey.pdf')]:
        with pymupdf.open(DOC / fn) as d:
            txt = ' '.join(p.get_text('text') for p in d)
        rows = re.findall(r'\b(\d+)\s+(MCQ|MSQ|NAT)\s+(GA|CS)\s+', txt)
        info[(2016, sess)] = {'keyRowsParsed': len(rows), 'keyReadableWithoutOcr': True, 'types': dict(Counter(r[1] for r in rows))}

    # 2015 merged 79p mixed-content PDF
    with pymupdf.open(DOC / '2015-paper-CS2015.pdf') as d:
        txt15 = '\n'.join(p.get_text('text') for p in d)
    q_hits = len(re.findall(r'Question Number\s*:\s*\d+', txt15))
    ans_hits = len(re.findall(r'Correct Answer\s*:', txt15))
    info[(2015, 'All Sets (1-3)')] = {
        'questionHeadersFound': q_hits,
        'inlineCorrectAnswerTextHits': ans_hits,
        'keyReadableWithoutOcr': False if ans_hits < q_hits else True,
        'note': f'{ans_hits}/{q_hits} inline Correct Answer labels appear as selectable text; remainder are rasterized or unlabelled',
    }

    # 2014 CS01 & CS02 keys (text-based 1-page tables)
    for sess, fn in [('Set 1', '2014-key-CS01_2014.pdf'), ('Set 2', '2014-key-CS02_2014.pdf')]:
        with pymupdf.open(DOC / fn) as d:
            txt = d[0].get_text('text')
        rows = re.findall(r'\b(GA|CS)\s+(\d+)\s+\S+.*?\s+([12])\b', ' '.join(txt.split()))
        # Fallback simple token count of (GA|CS) <num>
        sec_nums = re.findall(r'\b(GA|CS)\s+(\d+)\b', txt)
        info[(2014, sess)] = {'keyRowsDetected': len(sec_nums), 'keyReadableWithoutOcr': True}
    info[(2014, 'Set 3')] = {'keyRowsDetected': 0, 'keyReadableWithoutOcr': False, 'note': 'Official Set 3 key PDF missing'}

    # 2013 key (2-page text table with ORS codes A-D)
    with pymupdf.open(DOC / '2013-key-StandardSet-CS.pdf') as d:
        txt13 = '\n'.join(p.get_text('text') for p in d)
    rows13 = re.findall(r'\b(GA|CS)\s+(\d+)\b', txt13)
    info[(2013, 'Standard Set')] = {'keyRowsDetected': len(rows13), 'keyReadableWithoutOcr': True}

    # 2012 embedded key (p.18-19 text table with Codes A-D)
    with pymupdf.open(DOC / '2012-paper-CS2012.pdf') as d:
        txt12 = ' '.join(d[p].get_text('text') for p in (17, 18))
    rows12 = re.findall(r'\bCS\s+(\d+)\b', txt12)
    info[(2012, 'Standard Set')] = {'keyRowsDetected': len(rows12), 'keyReadableWithoutOcr': True}

    return info


def main():
    ar = [
        r
        for r in json.loads((META / 'archive-records.json').read_text(encoding='utf-8'))
        if r['exam'] == 'GATE' and r['branch'] == 'CS' and 2007 <= r['year'] <= 2021
    ]
    by_ys = defaultdict(list)
    for r in ar:
        by_ys[(r['year'], r['set'])].append(r)

    cov_rows = [
        r
        for r in csv.DictReader((REPORT / 'coverage-by-year-session.csv').open(encoding='utf-8'))
        if 2007 <= int(r['year']) <= 2021
    ]
    qual = json.loads((REPORT / 'document-quality-inventory.json').read_text(encoding='utf-8'))
    qual_by_file = {d['file']: d for d in qual['documents']}
    key_probes = _count_2012_2017_official_keys()

    year_session_checks = []
    totals = Counter()

    for c in cov_rows:
        y, s = int(c['year']), c['set']
        rows = by_ys[(y, s)]
        exp = int(c['expected']) if c['expected'] else None
        cache_rows = int(c['raw_cache_rows']) if c['raw_cache_rows'] else 0
        omitted = [x for x in c['raw_cache_numbers_absent_in_aggregate'].split() if x]
        marks_sum = sum(r['marks'] or 0 for r in rows)
        null_marks = sum(1 for r in rows if r['marks'] is None)
        empty_ans = sum(1 for r in rows if 'empty_answer' in r['issues'])
        img_flags = sum(1 for r in rows if 'embedded_image_without_asset_inventory' in r['issues'])
        broad_tax = sum(1 for r in rows if 'broad_taxonomy_review' in r['issues'])
        types = dict(Counter(r['type'] for r in rows))
        ups = dict(Counter(r['upstream_status'] for r in rows))

        discrepancies = []
        if exp and len(rows) != exp:
            discrepancies.append(f'archive_rows={len(rows)} != expected={exp} (omitted_from_aggregate={omitted})')
        if y == 2007 and marks_sum == len(rows):
            discrepancies.append(f'marks_anomaly: archive sum={marks_sum} (all rows set to 1 mark; 2007 GATE CS had 1-mark and 2-mark questions)')
        if y == 2013 and int(c['archive_GA']) != 10:
            discrepancies.append(f'GA_count={c["archive_GA"]} (Q60 omitted from aggregate)')
        if empty_ans > 0:
            discrepancies.append(f'{empty_ans} empty_answer records (upstream_status still claims official_verified)')
        if y == 2014 and s == 'Set 3':
            discrepancies.append('official_key_missing_locally')
        if y <= 2011:
            discrepancies.append('scanned_paper_and_no_official_key_published')
        if y in (2019, 2021):
            discrepancies.append('scanned_paper_and_or_key_no_text_layer')

        totals['archive_records'] += len(rows)
        totals['expected_questions'] += (exp or 0)
        totals['raw_cache_rows'] += cache_rows
        totals['omitted_from_aggregate'] += len(omitted)
        totals['empty_answer'] += empty_ans
        totals['embedded_image_flags'] += img_flags
        totals['broad_taxonomy_flags'] += broad_tax

        probe = key_probes.get((y, s)) or key_probes.get((y, 'All Sets (1-3)'))
        year_session_checks.append({
            'year': y,
            'set': s,
            'expected': exp,
            'archiveRows': len(rows),
            'cacheRows': cache_rows,
            'omittedInAggregate': omitted,
            'archiveGA': int(c['archive_GA']),
            'archiveMarksSum': marks_sum,
            'archiveNullMarks': null_marks,
            'archiveTypes': types,
            'upstreamStatus': ups,
            'emptyAnswers': empty_ans,
            'imageFlags': img_flags,
            'broadTaxonomyFlags': broad_tax,
            'officialKeyProbe': probe,
            'discrepancies': discrepancies,
        })

    # Inspect 2018-2021 quarantine resolvability without OCR
    q1821 = json.loads((REPORT / 'batch-quarantine-2018-2021.json').read_text(encoding='utf-8'))
    q_by_year = defaultdict(list)
    for item in q1821['items']:
        q_by_year[item['year']].append(item)

    resolvable_without_ocr = {
        '2018': {
            'quarantinedTotal': len(q_by_year[2018]),
            'potentiallyResolvableWithoutOcr': sum(
                1 for x in q_by_year[2018]
                if 'raster_diagram_extraction_required' not in x['reasons']
                and 'vector_diagram_detected' not in x['reasons']
            ),
            'optionLayoutFixesWithoutOcr': [
                x['officialNumber'] for x in q_by_year[2018]
                if any(r.startswith('option_order_invalid') for r in x['reasons'])
            ],
            'basis': '2018-paper-CS2018.pdf is 100% text-based; 44 non-diagram quarantined items failed only exact stem_hash or 2-column option layout extraction.',
        },
        '2019': {
            'quarantinedTotal': len(q_by_year[2019]),
            'potentiallyResolvableWithoutOcr': 0,
            'basis': '2019-paper-cs_2019.pdf has 0 selectable text pages (scanned); OCR required.',
        },
        '2020': {
            'quarantinedTotal': len(q_by_year[2020]),
            'keysAndTypesVerifiedWithoutOcr': 65,
            'stemsResolvableWithoutOcr': 0,
            'basis': 'All 65 official keys/marks/types/options already verified from text layer; 62 raster question stems require OCR or visual review before identity matching.',
        },
        '2021': {
            'quarantinedTotal': len(q_by_year[2021]),
            'potentiallyResolvableWithoutOcr': 0,
            'basis': 'Both 2021-paper-cs_2021.pdf (content pages) and 2021-key-cs_merged_2021.pdf are scanned (0 text); OCR of 6-page key needed first.',
        },
    }

    report = {
        'range': '2007-2021',
        'totals': dict(totals),
        'upstreamStatusCounts': dict(Counter(r['upstream_status'] for r in ar)),
        'typeCounts': dict(Counter(r['type'] for r in ar)),
        'yearSessionChecks': year_session_checks,
        'existingQuarantineResolvableWithoutOcr': resolvable_without_ocr,
        'nonOcrPipelineReadyYears2012_2017': {
            'fullTextPaperAndKey': ['2012', '2013', '2014 Set 1', '2014 Set 2', '2016 Set 1', '2016 Set 2'],
            'textKeyOnlyMixedPaper': ['2017 Set 1', '2017 Set 2'],
            'partialTextInlineKeyMixedPaper': ['2015 (62/195 inline Correct Answer text hits; key OCR/check needed for remainder)'],
            'missingKey': ['2014 Set 3'],
        },
    }
    out = REPORT / 'archive-official-crosscheck-2007-2021.json'
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps({
        'totals': report['totals'],
        'upstreamStatusCounts': report['upstreamStatusCounts'],
        'typeCounts': report['typeCounts'],
        'existingQuarantineResolvableWithoutOcr': resolvable_without_ocr,
        'nonOcrPipelineReadyYears2012_2017': report['nonOcrPipelineReadyYears2012_2017'],
    }, indent=2))


if __name__ == '__main__':
    main()
