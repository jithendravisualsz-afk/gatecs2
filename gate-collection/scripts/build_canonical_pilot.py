"""Build canonical GATEOS-compatible pilot dataset for GATE 2026 CS1.

Reuses official PDFs, key tables, crosswalks, manual review reports, and
GATEOS taxonomy without copying restricted third-party question text, images,
or solutions.
"""
import csv
import json
import re
from collections import Counter
from pathlib import Path

from pdf_utils import extract_key_rows, extract_question_blocks

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / 'metadata'
REPORT = ROOT / 'reports'


def dump(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def parse_key(raw, typ):
    """Parse official answer key text using the same rules as reconcile.parse_key."""
    if re.search(r'MTA|marks to all', raw, re.I):
        return {'kind': 'marks_to_all'}
    if re.search(r'withdraw|cancel|drop', raw, re.I):
        return {'kind': 'withdrawn'}
    alts = re.split(r'\s+or\s+', raw, flags=re.I)
    if typ == 'NAT':
        vals = [re.fullmatch(r'(-?[\d.]+)\s+to\s+(-?[\d.]+)', v, re.I) for v in alts]
        if all(vals):
            return {'kind': 'accepted_ranges', 'ranges': [[m[1], m[2]] for m in vals]}
    elif all(re.fullmatch(r'[A-D ,;]+', v) for v in alts):
        return {'kind': 'accepted_choices', 'alternatives': [re.findall('[A-D]', v) for v in alts]}
    return {'kind': 'manual_review'}

# Deterministic mapping from archive (subject, chapter, topic) to GATEOS taxonomy IDs.
ARCHIVE_TO_GATEOS = {
    ('Algorithms', 'Asymptotic Analysis', 'Recurrence Relations Analysis'): ('algorithms', 'algo-complexity', 'algo-comp-asymptotic'),
    ('Algorithms', 'Graph Algorithms', 'BFS and DFS Traversals'): ('algorithms', 'algo-graphs', 'algo-gr-traversal'),
    ('Algorithms', 'Graph Algorithms', 'Minimum Spanning Trees (Prim, Kruskal)'): ('algorithms', 'algo-graphs', 'algo-gr-sp'),
    ('Algorithms', 'Graph Algorithms', 'Shortest Paths (Dijkstra, Bellman-Ford, Floyd-Warshall)'): ('algorithms', 'algo-graphs', 'algo-gr-sp'),
    ('Compiler Design', 'Intermediate Code Generation', 'Three-Address Code'): ('compiler-design', 'cd-translation', 'cd-tr-opt'),
    ('Compiler Design', 'Syntax Analysis', 'Top-Down Parsing (LL(1))'): ('compiler-design', 'cd-parsing', 'cd-parse-topdown'),
    ('Compiler Design', 'Syntax-Directed Translation', 'Syntax Trees and Translation Schemes'): ('compiler-design', 'cd-translation', 'cd-tr-sdt'),
    ('Computer Networks', 'Data Link Layer', 'MAC Protocols (CSMA/CD, Pure/Slotted ALOHA)'): ('cn', 'cn-link', 'cn-lnk-mac'),
    ('Computer Networks', 'Network Fundamentals & Physical Layer', 'Data Transmission and Delays'): ('cn', 'cn-link', 'cn-lnk-flow'),
    ('Computer Organization and Architecture', 'Instruction Pipelining', 'Pipeline Hazards (Structural, Data, Control)'): ('coa', 'coa-pipelining', 'coa-pipe-hazards'),
    ('Computer Organization and Architecture', 'Machine Instructions and Addressing Modes', 'Addressing Modes'): ('coa', 'coa-isa', 'coa-isa-addressing'),
    ('Computer Organization and Architecture', 'Machine Instructions and Addressing Modes', 'Instruction Formats'): ('coa', 'coa-isa', 'coa-isa-addressing'),
    ('Computer Organization and Architecture', 'Memory Hierarchy', 'Cache Memory (Direct, Associative, Set-Associative)'): ('coa', 'coa-memory', 'coa-mem-cache'),
    ('Computer Organization and Architecture', 'Memory Hierarchy', 'Main Memory and Secondary Storage'): ('coa', 'coa-memory', 'coa-mem-io'),
    ('Database Management Systems', 'Database Design and Normalization', 'Normal Forms (1NF, 2NF, 3NF, BCNF)'): ('dbms', 'dbms-design', 'dbms-des-norm'),
    ('Database Management Systems', 'ER Model and Relational Model', 'Relational Model Constraints'): ('dbms', 'dbms-design', 'dbms-des-er'),
    ('Database Management Systems', 'Relational Algebra and Calculus', 'Tuple Relational Calculus'): ('dbms', 'dbms-design', 'dbms-des-sql'),
    ('Digital Logic', 'Boolean Algebra', 'Boolean Functions'): ('digital-logic', 'dl-boolean', 'dl-gates'),
    ('Digital Logic', 'Core Concepts', 'Number System'): ('digital-logic', 'dl-boolean', 'dl-num-systems'),
    ('Digital Logic', 'Core Concepts', 'Sequential Circuit'): ('digital-logic', 'dl-sequential', 'dl-seq-counters'),
    # Syllabus-mapping alignment: Probability belongs under Engineering Mathematics.
    ('Discrete Mathematics', 'Core Concepts', 'Probability Theory'): ('eng-math', 'em-probability', 'em-prob-rv'),
    ('Discrete Mathematics', 'Graph Theory', 'Planarity and Euler Graphs'): ('eng-math', 'em-discrete', 'em-dm-graphs'),
    ('Discrete Mathematics', 'Sets, Relations, Functions', 'Functions and Bijections'): ('eng-math', 'em-discrete', 'em-dm-sets'),
    ('Engineering Mathematics', 'Linear Algebra', 'Matrix Algebra'): ('eng-math', 'em-linear-algebra', 'em-la-matrices'),
    ('General Aptitude', 'Quantitative Aptitude', 'Probability'): ('aptitude', 'ga-quant', 'ga-q-counting'),
    ('General Aptitude', 'Verbal Aptitude', 'Verbal Deductions'): ('aptitude', 'ga-verbal', 'ga-v-rc'),
    ('Operating Systems', 'Core Concepts', 'System Call'): ('os', 'os-processes', 'os-proc-sched'),
    ('Operating Systems', 'Deadlocks', 'Deadlock Necessary Conditions'): ('os', 'os-processes', 'os-proc-deadlock'),
    ('Operating Systems', 'Memory Management', 'Virtual Memory and Demand Paging'): ('os', 'os-memory', 'os-mem-paging'),
    ('Operating Systems', 'Process Management', 'CPU Scheduling Algorithms (FCFS, SJF, SRTF, Round Robin, Priority)'): ('os', 'os-processes', 'os-proc-sched'),
    ('Programming and Data Structures', 'Core Concepts', 'Hashing'): ('pds', 'pds-linear', 'pds-lin-hashing'),
    ('Programming and Data Structures', 'Linear Data Structures', 'Linked Lists (Singly, Doubly, Circular)'): ('pds', 'pds-linear', 'pds-lin-lists'),
    ('Programming and Data Structures', 'Non-linear Data Structures', 'Binary Trees and Traversals'): ('pds', 'pds-trees', 'pds-tr-bst'),
    ('Programming and Data Structures', 'Programming in C', 'Functions and Parameter Passing'): ('pds', 'pds-c', 'pds-c-recursion'),
    ('Theory of Computation', 'Context-Free Languages and Pushdown Automata', 'Context-Free Grammars'): ('toc', 'toc-cfg', 'toc-cfg-grammars'),
    ('Theory of Computation', 'Regular Languages and Automata', 'Finite Automata (DFA, NFA, epsilon-NFA)'): ('toc', 'toc-regular', 'toc-reg-dfa'),
    ('Theory of Computation', 'Regular Languages and Automata', 'Regular Expressions'): ('toc', 'toc-regular', 'toc-reg-dfa'),
}

# Targeted syllabus-mapping / missing-record overrides documented in reports/syllabus-mapping.md and PDF review.
TAXONOMY_OVERRIDES = {
    1: ('aptitude', 'ga-verbal', 'ga-v-grammar', 'antonym item classified under verbal grammar/vocabulary per syllabus-mapping.md'),
    8: ('aptitude', 'ga-quant', 'ga-q-numbers', 'function maximization in GA mislabeled Probability in archive per syllabus-mapping.md'),
    11: ('eng-math', 'em-probability', 'em-prob-bayes', 'probability experiment in CS-1 mislabeled Discrete Math in archive per syllabus-mapping.md'),
    28: ('compiler-design', 'cd-parsing', 'cd-parse-topdown', 'verified directly from PDF p.21 (LL(1) parser properties); missing from aggregate questions.json'),
}


def _valid_taxonomy_triples():
    tax = json.loads((META / 'gateos-taxonomy.json').read_text(encoding='utf-8'))
    return {
        (s['id'], c['id'], t['id'])
        for s in tax
        for c in s['chapters']
        for t in c['topics']
    }


def _num(val_str):
    f = float(val_str)
    return int(f) if f.is_integer() and '.' not in val_str else f


def _build_answer_fields(typ, answer_rule):
    kind = answer_rule['kind']
    if typ == 'MCQ':
        assert kind == 'accepted_choices' and len(answer_rule['alternatives']) == 1 and len(answer_rule['alternatives'][0]) == 1
        return answer_rule['alternatives'][0][0], None, None, None
    if typ == 'MSQ':
        assert kind == 'accepted_choices' and len(answer_rule['alternatives']) == 1 and len(answer_rule['alternatives'][0]) >= 1
        return sorted(answer_rule['alternatives'][0]), None, None, None
    if typ == 'NAT':
        assert kind == 'accepted_ranges' and len(answer_rule['ranges']) == 1
        lo_s, hi_s = answer_rule['ranges'][0]
        lo, hi = _num(lo_s), _num(hi_s)
        assert lo <= hi, f'Invalid NAT range {lo} > {hi}'
        mid = lo if lo == hi else round((lo + hi) / 2, 6)
        tol = 0 if lo == hi else None
        return mid, lo, hi, tol
    raise ValueError(f'Unsupported type: {typ}')


def build_pilot():
    valid_triples = _valid_taxonomy_triples()
    docs = json.loads((META / 'official-documents.json').read_text(encoding='utf-8'))
    paper_doc = next(d for d in docs if d['id'] == '2026-paper-CS1.pdf')
    key_doc = next(d for d in docs if d['id'] == '2026-key-CS1_Keys.pdf')

    oq_by_num = {
        x['number']: x
        for x in json.loads((META / 'official-questions.json').read_text(encoding='utf-8'))
        if x['year'] == 2026 and x['paper'] == 'CS1'
    }
    pc_by_num = {
        x['official_number']: x
        for x in json.loads((META / 'pilot-crosswalk.json').read_text(encoding='utf-8'))
        if x['year'] == 2026 and x['paper'] == 'CS1'
    }
    ar_by_label = {
        r['original_label']: r
        for r in json.loads((META / 'archive-records.json').read_text(encoding='utf-8'))
        if r['exam'] == 'GATE' and r['branch'] == 'CS' and r['year'] == 2026 and r['set'] == 'Set 1'
    }
    mr_by_num = {
        int(r['official_number']): r
        for r in csv.DictReader((REPORT / 'manual-review.csv').open(encoding='utf-8'))
        if r['year'] == '2026' and r['paper'] == 'CS1'
    }

    pdf_keys = extract_key_rows(ROOT / key_doc['path'])
    pdf_blocks = extract_question_blocks(ROOT / paper_doc['path'], total_questions=65)
    assert set(pdf_keys) == set(range(1, 66))
    assert set(pdf_blocks) == set(range(1, 66))

    canonical = []
    summary = Counter()
    unresolved_ids = []
    type_discrepancies = []
    diagram_items = []
    manual_review_items = []
    missing_archive_items = []

    for n in range(1, 66):
        k = pdf_keys[n]
        b = pdf_blocks[n]
        o = oq_by_num[n]
        p = pc_by_num[n]
        mr = mr_by_num[n]

        # Deterministic validation against official-questions.json
        assert k['type'] == o['type'], (n, k['type'], o['type'])
        assert k['marks'] == o['marks'], (n, k['marks'], o['marks'])
        assert k['section'] == o['section'], (n, k['section'], o['section'])
        assert k['official_key_raw'] == o['official_key_raw'], (n, k['official_key_raw'], o['official_key_raw'])
        assert k['key_page'] == o['key_page'], (n, k['key_page'], o['key_page'])
        assert b['paper_page'] == o['paper_page'], (n, b['paper_page'], o['paper_page'])

        answer_rule = parse_key(k['official_key_raw'], k['type'])
        correct_ans, min_ans, max_ans, tol = _build_answer_fields(k['type'], answer_rule)

        # Reconcile archive record using crosswalk offset: (n - 11) % 65 + 1
        arch_num = p['cache_number']
        assert arch_num == (n - 11) % 65 + 1
        arch_rec = ar_by_label.get(f'Q{arch_num}')
        if arch_rec is None:
            missing_archive_items.append({'officialNumber': n, 'expectedArchiveNumber': arch_num, 'cacheId': p['cache_id']})

        # Taxonomy mapping
        taxonomy_notes = []
        if n in TAXONOMY_OVERRIDES:
            sid, cid, tid, note = TAXONOMY_OVERRIDES[n]
            taxonomy_notes.append(note)
        else:
            combo = (arch_rec['subject'], arch_rec['chapter'], arch_rec['topic'])
            sid, cid, tid = ARCHIVE_TO_GATEOS[combo]
        assert (sid, cid, tid) in valid_triples, f'Invalid GATEOS taxonomy {(sid, cid, tid)} for Q{n}'

        # Option validation
        if k['type'] in ('MCQ', 'MSQ'):
            option_order_ok = b['option_sequence'] == ['A', 'B', 'C', 'D']
            assert option_order_ok, f'Q{n} unexpected option sequence: {b["option_sequence"]}'
            opt_hashes = arch_rec['ordered_option_hashes'] if arch_rec else [None, None, None, None]
            options = [
                {'id': lbl, 'text': None, 'archiveOrderedHash': opt_hashes[idx] if idx < len(opt_hashes) else None}
                for idx, lbl in enumerate(['A', 'B', 'C', 'D'])
            ]
            nat_ok = None
        else:
            options = []
            option_order_ok = None
            nat_ok = (min_ans is not None and max_ans is not None and min_ans <= max_ans)

        # Discrepancies & manual review tracking
        discrepancies = []
        manual_reasons = []
        if o['candidate_status'] == 'unresolved':
            identity_method = 'deterministic_offset_and_pilot_crosswalk_verified_against_pdf'
            discrepancies.append(
                f"official-questions.json TF-IDF unresolved (sim={o['similarity']}, guessed={o['archive_candidate']}); reconciled to archive Q{arch_num}"
            )
            unresolved_ids.append(n)
        else:
            identity_method = 'reciprocal_tfidf_and_offset_verified'

        if arch_rec is None:
            discrepancies.append(f'missing_from_aggregate_archive (cache#{arch_num} present in upstream paper cache only)')
            manual_reasons.append('missing_from_aggregate_transcribe_from_official_pdf')
        else:
            if arch_rec['type'] != k['type']:
                discrepancies.append(f"type_differs: official={k['type']} vs archive={arch_rec['type']}")
                type_discrepancies.append({'officialNumber': n, 'archiveLabel': f'Q{arch_num}', 'officialType': k['type'], 'archiveType': arch_rec['type'], 'officialKey': k['official_key_raw']})
            assert arch_rec['marks'] == k['marks'], f'Marks differ on Q{n}'

        if 'blank_archive_answer' in p['issues']:
            discrepancies.append('blank_archive_answer_filled_from_official_key')
        if taxonomy_notes:
            discrepancies.extend(taxonomy_notes)

        has_raster = len(b['raster_images']) > 0
        if has_raster:
            manual_reasons.append('raster_diagram_extraction_required')
            diagram_items.append({
                'officialNumber': n,
                'paperPage': b['paper_page'],
                'rasterImages': b['raster_images'],
                'thirdPartyImageRefs': arch_rec['image_references'] if arch_rec else [],
            })
        if b['table_cue']:
            manual_reasons.append('structured_table_formatting_review')
        if 'compare_original_page_manually' in mr['issues']:
            manual_reasons.append('content_and_math_transcription_review_pending')
        elif not manual_reasons:
            manual_reasons.append('content_redacted_pending_redistribution_clearance')

        manual_review_required = has_raster or b['table_cue'] or (arch_rec is None) or (o['candidate_status'] == 'unresolved')
        if manual_review_required:
            manual_review_items.append({
                'officialNumber': n,
                'paperPage': b['paper_page'],
                'reasons': manual_reasons,
            })

        summary['total'] += 1
        summary[f"type_{k['type']}"] += 1
        summary[f"section_{k['section']}"] += 1
        if o['candidate_status'] == 'strong text candidate':
            summary['tfidf_strong'] += 1
        else:
            summary['tfidf_unresolved_reconciled'] += 1

        record = {
            'schemaVersion': '1.0.0',
            'id': f'gate-2026-cs1-q{n:02d}',
            'subjectId': sid,
            'chapterId': cid,
            'topicId': tid,
            'type': k['type'],
            'marks': k['marks'],
            'year': 2026,
            'session': 'CS1',
            'verifiedPyq': False,
            'isSample': False,
            'sourceLabel': 'GATE 2026 CS-1',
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
                'paper': 'CS1',
                'setLabel': 'Set 1',
                'section': k['section'],
                'officialNumber': n,
                'archiveNumber': arch_num,
                'archiveId': arch_rec['archive_id'] if arch_rec else None,
                'cacheFile': p['cache_file'],
                'cacheId': p['cache_id'],
                'officialKeyRaw': k['official_key_raw'],
                'answerRule': answer_rule,
            },
            'source': {
                'paperId': paper_doc['id'],
                'paperUrl': paper_doc['url'],
                'paperPath': paper_doc['path'],
                'paperSha256': paper_doc['sha256'],
                'paperPage': b['paper_page'],
                'paperPages': b['paper_pages'],
                'contentLocator': f"{paper_doc['path']}#page={b['paper_page']}",
                'keyId': key_doc['id'],
                'keyUrl': key_doc['url'],
                'keyPath': key_doc['path'],
                'keySha256': key_doc['sha256'],
                'keyPage': k['key_page'],
                'officialSessionNumber': k['session'],
            },
            'assets': {
                'hasRasterDiagram': has_raster,
                'rasterImageCount': len(b['raster_images']),
                'rasterImageNames': b['raster_images'],
                'hasFigureCue': b['figure_cue'],
                'diagramExtractionRequired': has_raster,
                'thirdPartyImageRefs': arch_rec['image_references'] if arch_rec else [],
            },
            'verification': {
                'status': 'manual_review_required' if manual_review_required else 'key_and_identity_verified_pending_content_review',
                'keyVerified': True,
                'identityMatched': True,
                'identityMethod': identity_method,
                'typeValidated': True,
                'marksValidated': True,
                'optionOrderValidated': option_order_ok,
                'natRangeValidated': nat_ok,
                'diagramStatus': 'extraction_required' if has_raster else 'none',
                'manualReviewRequired': manual_review_required,
                'manualReviewReasons': manual_reasons,
                'discrepancies': discrepancies,
            },
            'redistribution': {
                'permissionStatus': 'unresolved',
                'canPublishText': False,
                'canPublishDiagrams': False,
                'canPublishThirdPartySolutions': False,
                'basis': 'Official IIT Guwahati PDFs lack an explicit open republication license; third-party archive has no LICENSE file (see reports/licensing.md).',
                'notes': 'Question statement, options text, diagrams, hints, and solutions intentionally omitted/null until licensing is cleared.',
            },
        }
        canonical.append(record)

    dump(META / 'canonical-2026-cs1.json', canonical)

    report = {
        'paper': 'GATE 2026 CS1',
        'totalOfficialQuestions': len(canonical),
        'summary': dict(summary),
        'all65KeysVerifiedFromPdf': True,
        'all65PaperPagesVerifiedFromPdf': True,
        'all52McqMsqOptionOrdersValidated': True,
        'all13NatRangesValidated': True,
        'missingFromAggregate': missing_archive_items,
        'unresolvedInPreviousTfidfReconciled': unresolved_ids,
        'typeDiscrepanciesOfficialVsArchive': type_discrepancies,
        'diagramExtractionRequired': diagram_items,
        'manualReviewCount': len(manual_review_items),
        'manualReviewItems': manual_review_items,
        'redistributionPermissionStatus': 'unresolved',
    }
    dump(REPORT / 'pilot-2026-cs1-reconciliation.json', report)
    print(json.dumps({k: v for k, v in report.items() if k != 'manualReviewItems'}, indent=2))


if __name__ == '__main__':
    build_pilot()
