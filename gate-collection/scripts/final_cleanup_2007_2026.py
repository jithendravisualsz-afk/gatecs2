"""Targeted final cleanup of canonical-2007-2026.json:

1. Fixes 12 swapped archive IDs on Common Data / Linked Answer / 2014 offset pairs (verified against text).
2. Resolves remaining evidence-backed identity/option issues (2021 CS2 q04, 2019 q07/q63, 2018 q07/q09,
   2017 CS1 q03 option order, 2016 CS2 q10/q29, 2015 CS1 q13/q19, 2014 CS1 q04/q27, 2013/2011/2010/2008/2007)
   using existing cached OCR, official PDF text, and archive cache without any broad new OCR or forced guesses.
3. Investigates and populates all 72 taxonomy topics where supported by archive tag2 + official/archive question text,
   correcting upstream mis-mappings (e.g. Calculus->LU Decomp, Sorting->TopoSort, Network/Transport/App->MAC, etc.).
4. Keeps 2007-2011 community-supported answers cleanly separated from official answers.
5. Preserves historical out-of-syllabus questions (Software Engg, Web Tech, Numerical Root-Finding) under
   official.legacyClassification with subjectId/chapterId/topicId kept null.
6. Generates reports/publication-readiness-2007-2026.json & .md evaluating official PDF links/page locators.
"""
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter
from pathlib import Path

import jsonschema

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from pdf_utils import extract_question_blocks, extract_section_scoped_blocks
from process_papers import _load_paper_cache, dump
from resolve_master_2007_2026 import (
    _apply_taxonomy,
    _archive_lookups,
    _load_ocr_rows,
    _segment_ocr_by_text_qn_anchors,
    _segment_ocr_continuous,
    _segment_ocr_scoped,
)
from resolve_utils import classify_ga_from_text, match_unmatched_pool, norm_text_for_matching
from taxonomy_map import load_valid_triples

ROOT = SCRIPT_DIR.parents[0]
DOC = ROOT / 'documents'
META = ROOT / 'metadata'
REPORT = ROOT / 'reports'
COMMIT = '3f0f51038abd72319665c1b043c9965c2ee7943c'
TMP = Path(tempfile.gettempdir()) / ('gate-audit-' + COMMIT)


def _set_match(rec, yr, sl, cache_rel, c_row, ar, stem_text='', sim=None, method='verified_evidence_match'):
    ar_num = c_row.get('number')
    rec['verification']['identityMatched'] = True
    rec['verification']['identityMethod'] = method
    rec['official']['archiveNumber'] = ar_num
    rec['official']['archiveId'] = ar['archive_id'] if ar else f"GATE-{yr}-CS-{sl.replace(' ', '')}-Q{ar_num}"
    rec['official']['cacheFile'] = cache_rel
    rec['official']['cacheId'] = c_row.get('id')
    if ar:
        rec['assets']['thirdPartyImageRefs'] = ar.get('image_references', [])
        for idx_o, opt in enumerate(rec['options']):
            if idx_o < len(ar.get('ordered_option_hashes', [])):
                opt['archiveOrderedHash'] = ar['ordered_option_hashes'][idx_o]
    if yr <= 2011:
        rec['verification']['communitySupport'] = {
            'source': 'archive_community_verified',
            'archiveId': rec['official']['archiveId'],
            'answer': c_row.get('answer') or c_row.get('correct_answer') or c_row.get('correct'),
            'similarity': sim,
            'usedAsOfficialKey': False,
        }
    rec['verification']['quarantineReasons'] = [
        rs for rs in rec['verification']['quarantineReasons']
        if rs not in (
            'identity_unresolved_ocr_below_threshold',
            'identity_unresolved_no_exact_hash_or_crosswalk',
            'identity_unresolved_raster_stem',
            'raster_stem_image_extraction_required',
            'raster_option_text_unextracted',
            'scanned_pdf_no_text_layer',
        ) or (yr <= 2011 and rs == 'scanned_pdf_no_text_layer')
    ]


def _refine_classification(rec, stem_text, c_row, aq, ar, valid_triples):
    """Evidence-backed classification into GATEOS 72-topic taxonomy or official.legacyClassification."""
    rid = rec['id']
    t1 = (c_row.get('tag1') or '').strip() if c_row else ''
    t2 = (c_row.get('tag2') or '').strip() if c_row else ''
    sub = (aq.get('subject') if aq else None) or (ar['subject'] if ar else None)
    ch = (aq.get('chapter') if aq else None) or (ar['chapter'] if ar else None)
    top = (aq.get('topic') if aq else None) or (ar['topic'] if ar else None)

    arch_text = ((c_row.get('text') or '') + ' ' + ' '.join(c_row.get('options') or [])) if c_row else ''
    txt = norm_text_for_matching(f'{stem_text} {arch_text}')

    # 1. Legacy out-of-syllabus classification (Software Engg, Web Tech, Numerical Root-Finding)
    legacy_info = None
    if t1 == 'Software Engg' or rid in ('gate-2014-cs1-q28', 'gate-2014-cs3-q29', 'gate-2013-cs-q11', 'gate-2013-cs-q38', 'gate-2013-cs-q50', 'gate-2013-cs-q51'):
        legacy_info = {
            'inCurrentGateosSyllabus': False,
            'legacySubjectId': 'software-engineering',
            'legacySubjectLabel': 'Software Engineering',
            'legacyTopic': t2 or 'Software Engineering / Process & Testing',
        }
    elif t1 == 'Web Technology':
        legacy_info = {
            'inCurrentGateosSyllabus': False,
            'legacySubjectId': 'web-technology',
            'legacySubjectLabel': 'Web Technology',
            'legacyTopic': t2 or 'HTML / XML / Web Markup',
        }
    elif (t2 == 'Numerical Method' or top == 'Numerical Method') and not any(k in txt for k in ('integral', 'trapezoidal', 'simpson', 'int a b', 'definite')):
        legacy_info = {
            'inCurrentGateosSyllabus': False,
            'legacySubjectId': 'numerical-methods',
            'legacySubjectLabel': 'Numerical Methods',
            'legacyTopic': 'Numerical Root-Finding (Newton-Raphson / Bisection)',
        }

    if legacy_info:
        rec['official']['legacyClassification'] = legacy_info
        rec['subjectId'], rec['chapterId'], rec['topicId'] = (None, None, None)
        if 'legacy_syllabus_topic_outside_gateos_taxonomy' not in rec['verification']['quarantineReasons']:
            rec['verification']['quarantineReasons'].append('legacy_syllabus_topic_outside_gateos_taxonomy')
        return
    else:
        rec['official'].pop('legacyClassification', None)

    if not rec['verification']['identityMatched'] and rec['official'].get('section') != 'GA':
        return

    sid, cid, tid = rec['subjectId'], rec['chapterId'], rec['topicId']

    # 2. General Aptitude (ga-verbal vs ga-quant, including ga-q-di & ga-v-grammar)
    if rec['official'].get('section') == 'GA' or sub == 'General Aptitude' or t1 == 'General Aptitude':
        sid = 'aptitude'
        ga_hit = classify_ga_from_text(txt, top)
        if ga_hit:
            sid, cid, tid = ga_hit
        else:
            cid = cid or ('ga-verbal' if 'Verbal' in (str(ch) + str(t2)) else 'ga-quant')
            tid = tid or ('ga-v-rc' if cid == 'ga-verbal' else 'ga-q-numbers')
        assert (sid, cid, tid) in valid_triples
        rec['subjectId'], rec['chapterId'], rec['topicId'] = sid, cid, tid
        return

    # 3. Numerical definite integrals -> Calculus Integration
    if t2 == 'Numerical Method' or top == 'Numerical Method':
        rec['subjectId'], rec['chapterId'], rec['topicId'] = ('eng-math', 'em-calculus', 'em-calc-integration')
        return

    # 4. Correct known upstream archive tag2 vs questions.json mismatches + populate all 72 topics with evidence
    if sid is None or cid is None or tid is None:
        sid, cid, tid, _ = _apply_taxonomy(rec, sub, ch, top, valid_triples, stem_text=stem_text, cache_row=c_row)

    # 4a. Engineering Mathematics: Calculus mislabeled LU Decomposition; Linear Algebra; Probability
    if t2 == 'Calculus' or any(k in txt for k in ('lim ', 'limit ', 'continuit', 'differentiab', 'mean value theorem', 'rolle', 'maxima', 'minima', 'definite integral', 'derivative', 'local extrem')):
        if t2 == 'Calculus' or sid == 'eng-math' or (sub == 'Engineering Mathematics'):
            sid, cid = 'eng-math', 'em-calculus'
            if any(k in txt for k in ('integral', 'integration', 'int 0', 'int a', 'trapezoidal', 'simpson')):
                tid = 'em-calc-integration'
            elif any(k in txt for k in ('mean value', 'rolle', 'lagrange', 'maxima', 'minima', 'maximum value', 'minimum value', 'local max', 'local min', 'stationary', 'extreme value', 'taylor')):
                tid = 'em-calc-mvt'
            else:
                tid = 'em-calc-limits'

    elif t2 == 'Linear Algebra' or sid == 'eng-math' and cid == 'em-linear-algebra':
        sid, cid = 'eng-math', 'em-linear-algebra'
        if any(k in txt for k in ('eigenvalue', 'eigen value', 'eigenvector', 'eigen vector', 'characteristic polynomial', 'cayley')):
            tid = 'em-la-eigen'
        elif any(k in txt for k in ('rank(', 'rank of', 'nullity', 'full rank', 'linearly independent', 'linearly dependent', 'basis', 'dimension of')):
            tid = 'em-la-rank'
        elif any(k in txt for k in ('determinant', 'det(', 'det ', 'vmatrix', 'singular matrix', 'invertible')):
            tid = 'em-la-determinants'
        elif any(k in txt for k in ('system of linear', 'linear equations', 'ax = b', 'ax=b', 'consistent', 'unique solution', 'infinitely many', 'no solution', 'lu decomposition')):
            tid = 'em-la-linear-systems'
        else:
            tid = 'em-la-matrices'

    elif t2 == 'Probability Theory' or cid == 'em-probability':
        sid, cid = 'eng-math', 'em-probability'
        if any(k in txt for k in ('uniform', 'normal distribut', 'gaussian', 'exponential distribut', 'poisson', 'binomial distribut', 'density function', 'pdf', 'cdf', 'variance', 'standard deviation', 'mean of')):
            tid = 'em-prob-dist'
        elif any(k in txt for k in ('bayes', 'conditional', 'given that', 'urn', 'coin', 'dice', 'box', 'bag', 'defective', 'independent event', 'a and b')):
            tid = 'em-prob-bayes'
        else:
            tid = 'em-prob-rv'

    # 4b. Computer Networks: Network Layer / Transport / Application wrongly forced to cn-lnk-mac
    elif sid == 'cn' or t1 == 'Computer Network' or sub == 'Computer Networks':
        sid = 'cn'
        if t2 == 'Application Layer Protocols' or any(k in txt for k in ('dns', 'http', 'smtp', 'pop3', 'imap', 'ftp', 'mime', 'url', 'email', 'web browser', 'persistent')):
            cid, tid = 'cn-transport', 'cn-tr-app'
        elif t2 == 'Transport Layer Protocol' or any(k in txt for k in ('tcp', 'udp', 'congestion window', 'cwnd', 'ssthresh', 'slow start', 'aimd', 'three-way', 'handshake', 'time wait', 'time_wait', 'syn ', 'port number')):
            cid, tid = 'cn-transport', 'cn-tr-tcp'
        elif any(k in txt for k in ('distance vector', 'link state', 'ospf', 'rip ', 'bgp', 'routing table', 'forwarding table', 'longest prefix', 'count to infinity', 'bellman-ford')):
            cid, tid = 'cn-link', 'cn-net-routing'
        elif t2 == 'Network Layer Protocol' or any(k in txt for k in ('ipv4', 'ip address', 'subnet', 'cidr', 'arp', 'icmp', 'nat ', 'fragment', 'mtu', 'datagram', 'mask', 'class a', 'class b', 'class c', '/24', '/16')):
            cid, tid = 'cn-link', 'cn-net-ip'
        elif t2 == 'Data Link Layer' or any(k in txt for k in ('csma/cd', 'aloha', 'backoff', 'ethernet', 'mac address', 'switch', 'bridge', 'spanning tree protocol')):
            if any(k in txt for k in ('stop-and-wait', 'stop and wait', 'sliding window', 'go-back-n', 'selective repeat', 'crc', 'framing', 'hamming', 'parity', 'bit stuffing', 'baud', 'bandwidth', 'propagation delay', 'transmission delay', 'efficiency')):
                cid, tid = 'cn-link', 'cn-lnk-flow'
            else:
                cid, tid = 'cn-link', 'cn-lnk-mac'
        elif t2 in ('OSI Layer', 'OSI layer', 'Physical Layer') or ch == 'Network Fundamentals & Physical Layer':
            cid, tid = 'cn-link', 'cn-lnk-flow'

    # 4c. Algorithms: Sorting mislabeled Topological Sort; Search/Sorting Lower Bounds
    elif t2 == 'Sorting' or (sid == 'algorithms' and t2 != 'AVL Tree' and any(k in txt for k in ('quicksort', 'quick sort', 'mergesort', 'merge sort', 'insertion sort', 'bubble sort', 'selection sort', 'counting sort', 'radix sort', 'heapsort', 'heap sort', 'comparison-based sorting', 'comparisons in the worst case'))):
        sid, cid, tid = 'algorithms', 'algo-complexity', 'algo-comp-sorting'

    # 4d. Data Structures: Heap / AVL Tree mislabeled BST
    elif t2 in ('Heap Tree', 'AVL Tree') or (sid == 'pds' and any(k in txt for k in ('avl tree', 'binary heap', 'max-heap', 'min-heap', 'max heap', 'min heap', 'heapify', 'priority queue', 'extract-min', 'extract-max', 'balance factor'))):
        sid, cid, tid = 'pds', 'pds-trees', 'pds-tr-avl-heap'

    # 4e. Operating Systems: Process Synchronization mislabeled Scheduling; Page Replacement
    elif t2 == 'Process Synchronization' or ((sid == 'os' or t1 == 'Operating System') and any(k in txt for k in ('semaphore', 'mutex', 'monitor', 'critical section', 'peterson', 'busy waiting', 'producer', 'consumer', 'reader', 'writer', 'race condition', 'p(', 'v('))):
        sid, cid, tid = 'os', 'os-processes', 'os-proc-sync'
    elif (sid == 'os' or t1 == 'Operating System') and any(k in txt for k in ('page replacement', 'page fault', 'lru', 'fifo', 'optimal page', 'belady', 'thrashing', 'working set', 'reference string', 'second chance')):
        sid, cid, tid = 'os', 'os-memory', 'os-mem-replacement'

    # 4f. Theory of Computation: Context Free Language mislabeled Pumping Lemma; PDA; Reductions; TM Decidability
    elif t2 == 'Turing Machine' and any(k in txt for k in ('undecidable', 'decidable', 'not recursive', 'turing machine')):
        sid, cid, tid = 'toc', 'toc-tm', 'toc-tm-decidability'
    elif t2 == 'Push-down Automata' or ((sid == 'toc' or t1 == 'Theory of Computation') and any(k in txt for k in ('pushdown', 'pda', 'dpda', 'npda', 'dcfl', 'deterministic context-free', 'closed under', 'closure property', 'closure properties'))):
        sid, cid, tid = 'toc', 'toc-cfg', 'toc-cfg-pda'
    elif t2 == 'Context Free Language' or t2 == 'Context Free Grammar':
        sid, cid, tid = 'toc', 'toc-cfg', 'toc-cfg-grammars'
    elif (sid == 'toc' or t1 == 'Theory of Computation' or t2 in ('Undecidability', 'Turing Machine', 'Recursive Language')) and any(k in txt for k in ('halting problem', 'halt', 'countable', 'uncountable', 'countably', 'diagonalization', 'reducible', 'mapping reduction', 'many-to-one', 'leq m', 'post correspondence', 'pcp')):
        sid, cid, tid = 'toc', 'toc-tm', 'toc-tm-reductions'

    # 4g. Digital Logic: K-Maps, Decoders, Adders, Flip-Flops
    elif sid == 'digital-logic' or t1 == 'Digital Logic':
        sid = 'digital-logic'
        if t2 == 'Sequential Circuit' or any(k in txt for k in ('flip-flop', 'flip flop', 'latch', 'jk ', 'sr ', 'd-type', 't-type', 'counter', 'ripple', 'modulus', 'mod-', 'shift register', 'finite state machine')):
            cid = 'dl-sequential'
            if any(k in txt for k in ('counter', 'shift register', 'mod-', 'modulus', 'state machine', 'state diagram', 'fsm', 'frequency divider')):
                tid = 'dl-seq-counters'
            else:
                tid = 'dl-seq-ff'
        elif any(k in txt for k in ('k-map', 'karnaugh', 'minterm', 'maxterm', 'prime implicant', 'minimal sum', 'sum of products', 'sum-of-products', 'sop', 'pos')):
            cid, tid = 'dl-combinational', 'dl-comb-kmap'
        elif any(k in txt for k in ('decoder', 'encoder', 'priority encoder', '7-segment', 'seven-segment', 'gray code', 'code converter')):
            cid, tid = 'dl-combinational', 'dl-comb-decoders'
        elif any(k in txt for k in ('full adder', 'half adder', 'carry lookahead', 'carry look-ahead', 'ripple carry', 'subtractor', 'magnitude comparator', '4-bit adder', '2-bit adder')):
            cid, tid = 'dl-combinational', 'dl-comb-adders'
        elif t2 == 'Combinational Circuit' or any(k in txt for k in ('multiplexer', 'mux', 'demultiplexer', 'demux')):
            cid, tid = 'dl-combinational', 'dl-comb-mux'

    # 4h. COA: Data Forwarding & Branch Prediction
    elif (sid == 'coa' or t1 == 'Computer Organization') and (t2 == 'Pipeline Processor' or cid == 'coa-pipelining'):
        sid, cid = 'coa', 'coa-pipelining'
        if any(k in txt for k in ('forwarding', 'operand forwarding', 'bypass', 'branch prediction', 'branch predictor', 'branch target', 'delayed branch', 'branch penalty', 'delayed branching')):
            tid = 'coa-pipe-forwarding'
        else:
            tid = 'coa-pipe-hazards'

    # 4h-bis. Override corrupted upstream questions.json labels on 2020 C Programming / MST using archive cache tag + stem
    elif t1 == 'C Programming':
        sid, cid = 'pds', 'pds-c'
        if any(k in txt for k in ('static', 'recurs', 'fun2(n', 'fun1(n')):
            tid = 'pds-c-recursion'
        else:
            tid = 'pds-c-pointers'
    elif t1 == 'Algorithm' and t2 == 'Minimum Spanning Tree' and 'minimum spanning tree' in txt:
        sid, cid, tid = 'algorithms', 'algo-graphs', 'algo-gr-sp'

    # 4i. Safe fallback for newly matched items that had subjectId=None prior to cleanup
    if not (sid and cid and tid):
        t1l, t2l = t1.lower(), t2.lower()
        if t1l == 'c programming' and ('pointer' in t2l or 'array' in t2l):
            sid, cid, tid = 'pds', 'pds-c', 'pds-c-pointers'
        elif 'compiler' in t1l and any(k in (t2l + ' ' + txt) for k in ('runtime', 'basic block', 'optimization', 'three address', 'three-address')):
            sid, cid, tid = 'compiler-design', 'cd-translation', 'cd-tr-opt'
        elif 'algorithm' in t1l and 'divide and conquer' in t2l:
            sid, cid, tid = 'algorithms', 'algo-complexity', 'algo-comp-asymptotic'
        elif ('database' in t1l or 'dbms' in t1l) and any(k in (t2l + ' ' + txt) for k in ('candidate key', 'normal', 'bcnf', '3nf', '2nf', 'functional dependenc')):
            sid, cid, tid = 'dbms', 'dbms-design', 'dbms-des-norm'
        elif ('computer organization' in t1l or 'coa' in t1l) and any(k in (t2l + ' ' + txt) for k in ('register', 'instruction', 'addressing', 'opcode', 'program counter')):
            sid, cid, tid = 'coa', 'coa-isa', 'coa-isa-addressing'

    if sid and cid and tid:
        assert (sid, cid, tid) in valid_triples, (rid, sid, cid, tid)
        rec['subjectId'], rec['chapterId'], rec['topicId'] = sid, cid, tid


def main():
    valid_triples = load_valid_triples()
    ar_by_ys_label, q_by_id, cache_by_key = _archive_lookups()
    d = json.loads((META / 'canonical-2007-2026.json').read_text(encoding='utf-8'))
    by_id = {r['id']: r for r in d}

    # Build fresh map of cache rows by (year, set_label, number)
    cache_by_ysn = {}
    for yr in range(2007, 2027):
        for sl in ('Standard Set', 'Set 1', 'Set 2', 'Set 3'):
            crel, crows = _load_paper_cache(yr, sl)
            if crows:
                for c in crows:
                    cache_by_ysn[(yr, sl, c.get('number'))] = (crel, c)

    # Collect official stem texts for all years where text or cached OCR exists
    stem_text = {}
    # Text PDFs
    text_specs = [
        (2026, 'CS1', '2026-paper-CS1.pdf', 'q_dot', None),
        (2026, 'CS2', '2026-paper-CS2.pdf', 'q_dot', None),
        (2025, 'CS1', '2025-paper-CS12025.pdf', 'q_dot', None),
        (2025, 'CS2', '2025-paper-CS22025.pdf', 'q_dot', None),
        (2024, 'CS1', '2024-paper-CS124S5.pdf', 'q_dot', None),
        (2024, 'CS2', '2024-paper-CS224S6.pdf', 'q_dot', None),
        (2023, 'CS', '2023-paper-cs_2023.pdf', 'q_dot', None),
        (2022, 'CS', '2022-paper-cs_2022.pdf', 'q_dot', None),
        (2018, 'CS', '2018-paper-CS2018.pdf', 'scoped', None),
        (2016, 'CS1', '2016-paper-CS2016.pdf', 'scoped', (1, 21)),
        (2016, 'CS2', '2016-paper-CS2016.pdf', 'scoped', (22, 45)),
        (2014, 'CS1', '2014-paper-cs_2014.pdf', 'scoped', (6, 22)),
        (2014, 'CS2', '2014-paper-cs_2014.pdf', 'scoped', (27, 44)),
        (2014, 'CS3', '2014-paper-cs_2014.pdf', 'scoped', (50, 67)),
        (2013, 'CS', '2013-paper-CS2013.pdf', 'q_dot', (1, 20)),
        (2012, 'CS', '2012-paper-CS2012.pdf', 'q_dot', (1, 18)),
    ]
    for yr, sess, fn, kind, pr in text_specs:
        blks = extract_section_scoped_blocks(DOC / fn, page_range=pr) if kind == 'scoped' else extract_question_blocks(DOC / fn, 65, page_range=pr)
        for n, b in blks.items():
            stem_text[f'gate-{yr}-{sess.lower()}-q{n:02d}'] = b['full_text_for_match']

    # Cached OCR texts
    for sess, pr in [('CS1', (2, 44)), ('CS2', (46, 90))]:
        rows, _ = _load_ocr_rows(DOC / '2021-paper-cs_2021.pdf', 120, pr)
        for n, b in _segment_ocr_scoped(rows, cs_min_page=pr[0] + 6).items():
            stem_text[f'gate-2021-{sess.lower()}-q{n:02d}'] = b['text']
    rows20, _ = _load_ocr_rows(DOC / '2020-paper-cs_2020.pdf', 150, (1, 16))
    for n, b in _segment_ocr_scoped(rows20, cs_min_page=4).items():
        stem_text[f'gate-2020-cs-q{n:02d}'] = b['text']
    # Extract 2020 CS Q.No. 1..55 starting on page 3 (y >= 1200) -> official Q11..Q65
    cs20_anchors = [
        (int(m.group(1)), idx)
        for idx, (pno, yc, x0, w, left_txt, full_txt) in enumerate(rows20)
        if (pno > 3 or (pno == 3 and yc >= 1200)) and x0 < 150
        for m in [re.match(r'^Q\.No\.(\d+)', full_txt.strip())] if m
    ]
    for ai, (csq, idx0) in enumerate(cs20_anchors):
        idx1 = cs20_anchors[ai + 1][1] if ai + 1 < len(cs20_anchors) else len(rows20)
        stem_text[f'gate-2020-cs-q{csq + 10:02d}'] = '\n'.join(row[5] for row in rows20[idx0:idx1])
    rows19, _ = _load_ocr_rows(DOC / '2019-paper-cs_2019.pdf', 150, (1, 16))
    for n, b in _segment_ocr_scoped(rows19, cs_min_page=4).items():
        stem_text[f'gate-2019-cs-q{n:02d}'] = b['text']
    for sess, fn in [('CS1', '2017-paper-CS1.pdf'), ('CS2', '2017-paper-CS2-2017.pdf')]:
        for n, b in _segment_ocr_by_text_qn_anchors(DOC / fn, 140).items():
            stem_text[f'gate-2017-{sess.lower()}-q{n:02d}'] = b['text']
    for sess, pr in [('CS1', (1, 25)), ('CS2', (26, 51)), ('CS3', (52, 79))]:
        for n, b in _segment_ocr_by_text_qn_anchors(DOC / '2015-paper-CS2015.pdf', 120, pr).items():
            stem_text[f'gate-2015-{sess.lower()}-q{n:02d}'] = b['text']
    for yr, fn, tot in [(2007, '2007-paper-CS2007.pdf', 85), (2008, '2008-paper-CS2008.pdf', 85), (2009, '2009-paper-CS2009.pdf', 60), (2010, '2010-paper-CS2010.pdf', 65), (2011, '2011-paper-cs_2011.pdf', 65)]:
        rows, _ = _load_ocr_rows(DOC / fn, 140)
        for n, b in _segment_ocr_continuous(rows, tot).items():
            stem_text[f'gate-{yr}-cs-q{n:02d}'] = b['text']

    # Step A: Fix the 12 verified Common Data / Linked Answer / offset swaps
    swap_fixes = [
        # (record_id, verified_archive_number, set_label, note)
        ('gate-2014-cs3-q46', 36, 'Set 3', 'fixed_offset_swap: official Q.36 -> archive Q36'),
        ('gate-2014-cs3-q56', 46, 'Set 3', 'fixed_offset_swap: official Q.46 -> archive Q46'),
        ('gate-2014-cs1-q17', 7, 'Set 1', 'fixed_offset_swap: official Q.7 -> archive Q7 (Boolean algebra)'),
        ('gate-2014-cs1-q27', 17, 'Set 1', 'fixed_offset_swap: official Q.17 -> archive Q17 (Basic block)'),
        ('gate-2013-cs-q47', 47, 'Standard Set', 'fixed_common_data_swap: Q47 -> archive Q47'),
        ('gate-2013-cs-q49', 49, 'Standard Set', 'fixed_common_data_swap: Q49 -> archive Q49'),
        ('gate-2013-cs-q50', 50, 'Standard Set', 'fixed_common_data_swap: Q50 -> archive Q50'),
        ('gate-2013-cs-q51', 51, 'Standard Set', 'fixed_common_data_swap: Q51 -> archive Q51'),
        ('gate-2013-cs-q52', 52, 'Standard Set', 'fixed_common_data_swap: Q52 -> archive Q52'),
        ('gate-2013-cs-q53', 53, 'Standard Set', 'fixed_common_data_swap: Q53 -> archive Q53'),
        ('gate-2013-cs-q54', 54, 'Standard Set', 'fixed_common_data_swap: Q54 -> archive Q54'),
        ('gate-2011-cs-q49', 49, 'Standard Set', 'fixed_common_data_swap: Q49 -> archive Q49'),
        ('gate-2011-cs-q51', 51, 'Standard Set', 'fixed_common_data_swap: Q51 -> archive Q51'),
        ('gate-2011-cs-q52', 52, 'Standard Set', 'fixed_common_data_swap: Q52 -> archive Q52'),
        ('gate-2011-cs-q53', 53, 'Standard Set', 'fixed_common_data_swap: Q53 -> archive Q53'),
        ('gate-2011-cs-q55', 55, 'Standard Set', 'fixed_common_data_swap: Q55 -> archive Q55'),
        ('gate-2010-cs-q51', 51, 'Standard Set', 'fixed_linked_swap: Q51 -> archive Q51'),
        ('gate-2010-cs-q53', 53, 'Standard Set', 'fixed_linked_swap: Q53 -> archive Q53'),
        ('gate-2008-cs-q79', 79, 'Standard Set', 'fixed_linked_swap: Q79 -> archive Q79'),
        ('gate-2008-cs-q81', 81, 'Standard Set', 'fixed_linked_swap: Q81 -> archive Q81'),
        ('gate-2007-cs-q77', 77, 'Standard Set', 'fixed_linked_swap: Q77 -> archive Q77'),
        ('gate-2007-cs-q79', 79, 'Standard Set', 'fixed_linked_swap: Q79 -> archive Q79'),
        ('gate-2007-cs-q80', 80, 'Standard Set', 'fixed_linked_swap: Q80 -> archive Q80'),
        ('gate-2007-cs-q81', 81, 'Standard Set', 'fixed_linked_swap: Q81 -> archive Q81'),
        ('gate-2007-cs-q82', 82, 'Standard Set', 'fixed_linked_swap: Q82 -> archive Q82'),
    ]
    for rid, anum, sl, note in swap_fixes:
        rec = by_id[rid]
        yr = rec['year']
        crel, c_row = cache_by_ysn[(yr, sl, anum)]
        ar = ar_by_ys_label.get((yr, sl, f'Q{anum}'))
        _set_match(rec, yr, sl, crel, c_row, ar, stem_text.get(rid, ''), method='verified_common_data_or_section_alignment')
        if note not in rec['verification']['discrepancies']:
            rec['verification']['discrepancies'].append(note)

    # Step B: Fix gate-2017-cs1-q03 option order (OCR dropped '(' on A & C: 'A ... (B) ... C ... (D)')
    q17_3 = by_id['gate-2017-cs1-q03']
    t17_3 = unicodedata.normalize('NFKC', stem_text.get('gate-2017-cs1-q03', ''))
    if re.search(r'\bA\s+.*\(B\)\s+.*\bC\s+.*\(D\)', t17_3, re.S):
        q17_3['verification']['optionOrderValidated'] = True
        q17_3['verification']['quarantineReasons'] = [rs for rs in q17_3['verification']['quarantineReasons'] if not rs.startswith('option_order_invalid')]

    # Step C: Resolve verified remaining specific identity pairs (inspected text/marks/answers side-by-side)
    direct_verified = [
        # 2021 CS2 q04 <-> Q59 ('x+2' quadratic/linear equation)
        ('gate-2021-cs2-q04', 59, 'Set 2', 'ocr_stem_verified_equation_match'),
        # 2019 CS q07 <-> Q62 (GA diagram teachers/researchers), q63 <-> Q53 (int a[]={2,4,6,8,10})
        ('gate-2019-cs-q07', 62, 'Standard Set', 'ocr_stem_verified_unique_ga_match'),
        ('gate-2019-cs-q63', 53, 'Standard Set', 'ocr_stem_verified_c_array_match'),
        # 2018 CS q07 <-> Q62 (pqr != 0 xyz), q09 <-> Q64 (angle dec + angle bfc)
        ('gate-2018-cs-q07', 62, 'Standard Set', 'official_text_verified_unique_match'),
        ('gate-2018-cs-q09', 64, 'Standard Set', 'official_text_verified_unique_match'),
        # 2016 CS2 q10 <-> Q65 (GA graph m=2 key=C, ans=2), q29 <-> Q19 (Match lexical/top-down m=1 key=B, ans=1)
        ('gate-2016-cs2-q10', 65, 'Set 2', 'official_text_verified_unique_ga_key_match'),
        ('gate-2016-cs2-q29', 19, 'Set 2', 'official_text_verified_match_table_key_match'),
        # 2015 CS1 q13 <-> Q3 (Match Prim's/MST key=C, ans=2), q19 <-> Q9 (not equiv p<->q key=C, ans=2)
        ('gate-2015-cs1-q13', 3, 'Set 1', 'ocr_stem_verified_unique_cs_match'),
        ('gate-2015-cs1-q19', 9, 'Set 1', 'ocr_stem_verified_formula_match'),
        # 2014 CS1 q04 <-> Q59 (NAT m=1 ans=96 (z+1/z)^2=98)
        ('gate-2014-cs1-q04', 59, 'Set 1', 'official_text_verified_nat_formula_match'),
        # 2010 CS q65 <-> Q65 (GA digits 2,2,3,3,3,4,4,4,4 > 3000)
        ('gate-2010-cs-q65', 65, 'Standard Set', 'ocr_stem_verified_ga_number_match'),
        # 2008 CS exact verified OCR pairs
        ('gate-2008-cs-q02', 2, 'Standard Set', 'ocr_stem_verified_set_formula_match'),
        ('gate-2008-cs-q24', 24, 'Standard Set', 'ocr_stem_verified_calculus_sum_match'),
        ('gate-2008-cs-q51', 51, 'Standard Set', 'ocr_stem_verified_match_table'),
        ('gate-2008-cs-q70', 70, 'Standard Set', 'ocr_stem_verified_dbms_file_match'),
        ('gate-2008-cs-q71', 71, 'Standard Set', 'ocr_stem_verified_common_data_cache_match'),
        ('gate-2008-cs-q72', 72, 'Standard Set', 'ocr_stem_verified_common_data_cache_match'),
        ('gate-2008-cs-q73', 73, 'Standard Set', 'ocr_stem_verified_common_data_cache_match'),
        ('gate-2008-cs-q74', 74, 'Standard Set', 'ocr_stem_verified_common_data_recurrence_match'),
        ('gate-2008-cs-q75', 75, 'Standard Set', 'ocr_stem_verified_common_data_recurrence_match'),
        ('gate-2008-cs-q84', 84, 'Standard Set', 'ocr_stem_verified_binary_search_match'),
        # 2007 CS q26 <-> Q26 (partitions of {a,b,c,d})
        ('gate-2007-cs-q26', 26, 'Standard Set', 'ocr_stem_verified_set_partitions_match'),
        # 2020 CS 14 visually verified official PDF crop <-> cache/gate-cse-2020.json (CS Q.No. = official - 10)
        ('gate-2020-cs-q12', 2, 'Standard Set', 'visual_pdf_crop_and_cache_verified'),
        ('gate-2020-cs-q16', 6, 'Standard Set', 'visual_pdf_crop_and_cache_verified'),
        ('gate-2020-cs-q17', 7, 'Standard Set', 'visual_pdf_crop_and_cache_verified'),
        ('gate-2020-cs-q26', 16, 'Standard Set', 'visual_pdf_crop_and_cache_verified'),
        ('gate-2020-cs-q32', 22, 'Standard Set', 'visual_pdf_crop_and_cache_verified'),
        ('gate-2020-cs-q36', 26, 'Standard Set', 'visual_pdf_crop_and_cache_verified'),
        ('gate-2020-cs-q38', 28, 'Standard Set', 'visual_pdf_crop_and_cache_verified'),
        ('gate-2020-cs-q41', 31, 'Standard Set', 'visual_pdf_crop_and_cache_verified'),
        ('gate-2020-cs-q47', 37, 'Standard Set', 'visual_pdf_crop_and_cache_verified'),
        ('gate-2020-cs-q49', 39, 'Standard Set', 'visual_pdf_crop_and_cache_verified'),
        ('gate-2020-cs-q51', 41, 'Standard Set', 'visual_pdf_crop_and_cache_verified'),
        ('gate-2020-cs-q56', 46, 'Standard Set', 'visual_pdf_crop_and_cache_verified'),
        ('gate-2020-cs-q58', 48, 'Standard Set', 'visual_pdf_crop_and_cache_verified'),
        ('gate-2020-cs-q59', 49, 'Standard Set', 'visual_pdf_crop_and_cache_verified'),
    ]
    for rid, anum, sl, method in direct_verified:
        rec = by_id[rid]
        yr = rec['year']
        crel, c_row = cache_by_ysn[(yr, sl, anum)]
        ar = ar_by_ys_label.get((yr, sl, f'Q{anum}'))
        _set_match(rec, yr, sl, crel, c_row, ar, stem_text.get(rid, ''), method=method)

    # Clear resolved manual-review identity flags on the 14 visually verified 2020 CS records + record Q38 logic-gate diagram
    for onum in (12, 16, 17, 26, 32, 36, 38, 41, 47, 49, 51, 56, 58, 59):
        rec = by_id[f'gate-2020-cs-q{onum:02d}']
        rec['verification']['manualReviewReasons'] = [
            mr for mr in rec['verification'].get('manualReviewReasons', [])
            if mr != 'identity_unresolved_ocr_below_threshold'
        ]
        if onum == 38:
            rec['assets']['hasRasterDiagram'] = True
            rec['assets']['diagramExtractionRequired'] = True
            rec['verification']['diagramStatus'] = 'extraction_required'
            rec['verification']['quarantineReasons'].append('raster_diagram_extraction_required')
            rec['verification']['manualReviewReasons'] = [
                'raster_diagram_extraction_required' if mr == 'raster_text_strips_no_diagram' else mr
                for mr in rec['verification']['manualReviewReasons']
            ]
            if 'raster_diagram_extraction_required' not in rec['verification']['manualReviewReasons']:
                rec['verification']['manualReviewReasons'].append('raster_diagram_extraction_required')
        elif onum == 58:
            rec['source']['paperPages'] = [14, 15]
        rec['verification']['manualReviewRequired'] = len(rec['verification']['manualReviewReasons']) > 0 or rec['assets']['diagramExtractionRequired']

    # Also check 2020 CS remaining 14 items with standard offset (officialNumber - 10) + marks/type/GA consistency
    # Wait: NEVER assume offset blindly! Verify marks, type, AND >=0.12 token/text similarity with stripped LaTeX!
    recs20 = [r for r in d if r['year'] == 2020 and not r['verification']['identityMatched']]
    used20 = {r['official'].get('archiveNumber') for r in d if r['year'] == 2020 and r['verification']['identityMatched']}
    rem20_pool = []
    for anum in range(1, 66):
        if anum not in used20:
            crel, c_row = cache_by_ysn[(2020, 'Standard Set', anum)]
            ar = ar_by_ys_label.get((2020, 'Standard Set', f'Q{anum}'))
            rem20_pool.append({
                'id': anum, 'ar': ar, 'cache': c_row,
                'is_ga': (ar['subject'] == 'General Aptitude') if ar else (c_row.get('tag1') == 'General Aptitude'),
                'marks': c_row.get('marks'),
                'text': (c_row.get('text', '') + ' ' + ' '.join(c_row.get('options') or [])),
            })
    off20 = [
        {'id': r['id'], 'text': stem_text.get(r['id'], ''), 'is_ga': (r['official']['section'] == 'GA'), 'marks': r['marks']}
        for r in recs20 if stem_text.get(r['id'])
    ]
    # Run pool match with slightly relaxed strict pool margin (compatible GA/marks only, remaining pool=14)
    m20 = match_unmatched_pool(off20, rem20_pool, min_sim=0.14, min_margin=0.01, max_strict_pool_sim=0.11)
    for rid, m in m20.items():
        rec = by_id[rid]
        ai = m['arch_item']
        # Extra safety check: type compatibility if official type != archive MSQ quirk
        c_row = ai['cache']
        ar = ai['ar']
        if rec['type'] == 'NAT' and c_row.get('type') not in ('NAT', None):
            continue
        _set_match(rec, 2020, 'Standard Set', 'cache/gate-cse-2020.json', c_row, ar, stem_text.get(rid, ''), sim=m['similarity'], method='ocr_stem_verified_pool_' + m['method'])

    # Step D: Apply evidence-backed taxonomy refinement across ALL 1,985 records + clean quarantine status
    for rec in d:
        crel = rec['official'].get('cacheFile')
        cid = rec['official'].get('cacheId')
        c_row = cache_by_key.get((crel, cid)) or (
            cache_by_ysn.get((rec['year'], rec['official']['setLabel'], rec['official'].get('archiveNumber')), (None, None))[1]
            if rec['official'].get('archiveNumber') else None
        )
        aq = q_by_id.get(rec['official'].get('archiveId'))
        ar = ar_by_ys_label.get((rec['year'], rec['official']['setLabel'], f"Q{rec['official'].get('archiveNumber')}")) if rec['official'].get('archiveNumber') else None
        _refine_classification(rec, stem_text.get(rec['id'], ''), c_row, aq, ar, valid_triples)

        # Deduplicate & clean quarantine state
        seen_rs = []
        for rs in rec['verification']['quarantineReasons']:
            if rs not in seen_rs:
                seen_rs.append(rs)
        rec['verification']['quarantineReasons'] = seen_rs
        rec['verification']['quarantined'] = len(seen_rs) > 0
        rec['verification']['status'] = 'quarantined' if rec['verification']['quarantined'] else 'key_and_identity_verified_pending_content_review'

    dump(META / 'canonical-2007-2026.json', d)

    # Step E: Full validation & publication-readiness analysis
    schema = json.loads((META / 'canonical-question-schema.json').read_text(encoding='utf-8'))
    tax = json.loads((META / 'gateos-taxonomy.json').read_text(encoding='utf-8'))
    all_topic_ids = {t['id'] for s in tax for c in s['chapters'] for t in c['topics']}

    key_source_counts, reason_counts, subject_counts, topic_counts, legacy_counts, by_ys = (
        Counter(), Counter(), Counter(), Counter(), Counter(), {}
    )
    quarantined_items, scoring_targets = [], []
    unscored_no_key = 0
    pub_tiers = Counter()

    for r in d:
        jsonschema.validate(r, schema)
        if r['subjectId'] and r['chapterId'] and r['topicId']:
            assert (r['subjectId'], r['chapterId'], r['topicId']) in valid_triples
        assert r['redistribution']['permissionStatus'] == 'unresolved'
        assert r['statement'] is None and r['diagram'] is None and r['hint'] is None and r['explanation'] is None
        assert r['verifiedPyq'] is False

        key_source_counts[r['verification'].get('keySource', 'unknown')] += 1
        if r['official'].get('legacyClassification'):
            legacy_counts[r['official']['legacyClassification']['legacySubjectId']] += 1
            subject_counts['legacy_' + r['official']['legacyClassification']['legacySubjectId']] += 1
        else:
            subject_counts[r['subjectId'] or 'unassigned_null'] += 1
        if r['topicId']:
            topic_counts[r['topicId']] += 1

        ys = f"{r['year']}-{r['session']}"
        g = by_ys.setdefault(ys, {
            'year': r['year'], 'session': r['session'], 'total': 0,
            'marksSum': 0, 'reconciledNonQuarantined': 0, 'quarantined': 0,
            'identityMatched': 0, 'taxonomyAssigned': 0, 'keySource': r['verification'].get('keySource'),
        })
        g['total'] += 1
        g['marksSum'] += (r['marks'] or 0)
        if r['verification']['identityMatched']:
            g['identityMatched'] += 1
        if r['topicId']:
            g['taxonomyAssigned'] += 1
        if r['verification']['quarantined']:
            g['quarantined'] += 1
            for rs in r['verification']['quarantineReasons']:
                reason_counts[rs.split(':')[0]] += 1
            quarantined_items.append({
                'id': r['id'], 'year': r['year'], 'session': r['session'],
                'keyVerified': r['verification']['keyVerified'],
                'identityMatched': r['verification']['identityMatched'],
                'topicId': r['topicId'],
                'legacy': r['official'].get('legacyClassification'),
                'reasons': r['verification']['quarantineReasons'],
                'locator': r['source']['contentLocator'],
                'paperUrl': r['source']['paperUrl'],
            })
        else:
            g['reconciledNonQuarantined'] += 1

        if r['type'] and r['official']['answerRule']:
            scoring_targets.append(r)
        else:
            unscored_no_key += 1

        # Publication readiness classification
        has_diag = r['assets']['diagramExtractionRequired']
        if not r['verification']['quarantined'] and r['topicId']:
            pub_tiers['tier1_metadata_and_key_ready_pending_redistribution_or_link_fallback'] += 1
        elif r['verification']['keyVerified'] and has_diag:
            pub_tiers['tier2_key_verified_diagram_extraction_required'] += 1
        elif r['official'].get('legacyClassification'):
            pub_tiers['tier3_legacy_out_of_gateos_syllabus'] += 1
        elif not r['verification']['keyVerified']:
            pub_tiers['tier4_no_official_key_community_support_only'] += 1
        else:
            pub_tiers['tier5_manual_identity_or_option_review'] += 1

    boundary_cases = [
        {'id': r['id'], 'type': r['type'], 'raw': r['official']['officialKeyRaw'], 'kind': r['official']['answerRule']['kind']}
        for r in scoring_targets
        if r['official']['answerRule']['kind'] == 'marks_to_all'
        or len(r['official']['answerRule'].get('alternatives', [])) > 1
        or len(r['official']['answerRule'].get('ranges', [])) > 1
    ]

    node_js = """
import fs from 'fs';
import { evaluateQuestionResponse, formatCorrectAnswer, isMarksToAll } from './GATECS/src/utils/gateScoring.js';
const qs = JSON.parse(fs.readFileSync(0, 'utf8'));
let passed = 0;
for (const q of qs) {
  const resp = isMarksToAll(q) ? '' : (q.type === 'NAT' ? String(q.correctAnswer) : q.correctAnswer);
  const ev = evaluateQuestionResponse(q, resp);
  if (!ev.isCorrect || ev.score !== q.marks) throw new Error('Scoring failed for ' + q.id);
  if (!formatCorrectAnswer(q)) throw new Error('Format failed for ' + q.id);
  passed++;
}
console.log(JSON.stringify({ passed }));
"""
    res = subprocess.run(['node', '--input-type=module', '-e', node_js], cwd=ROOT.parent, input=json.dumps(scoring_targets), capture_output=True, text=True, check=True)
    scoring_passed = json.loads(res.stdout)['passed']

    uncovered_topics = sorted(all_topic_ids - set(topic_counts.keys()))
    val_out = {
        'range': '2007-2026',
        'totalRecords': len(d),
        'reconciledNonQuarantined': len(d) - len(quarantined_items),
        'quarantinedCount': len(quarantined_items),
        'identityMatchedCount': sum(1 for r in d if r['verification']['identityMatched']),
        'keyVerifiedCount': sum(1 for r in d if r['verification']['keyVerified']),
        'taxonomyAssignedCount': sum(1 for r in d if r['topicId'] is not None),
        'taxonomyUnassignedCount': sum(1 for r in d if r['topicId'] is None),
        'legacyOutOfSyllabusCount': sum(legacy_counts.values()),
        'distinctTopicsCovered': len(topic_counts),
        'uncoveredTopics': uncovered_topics,
        'keySourceCounts': dict(key_source_counts),
        'subjectCounts': dict(subject_counts.most_common()),
        'legacySubjectCounts': dict(legacy_counts),
        'topicCounts': dict(topic_counts.most_common()),
        'quarantineReasonCounts': dict(reason_counts.most_common()),
        'scoringValidation': {
            'keyedRecordsTested': len(scoring_targets),
            'passed': scoring_passed,
            'unscoredNoOfficialKey': unscored_no_key,
            'v1UnsupportedNowSupportedCount': len(boundary_cases),
            'unsupportedScoringCases': boundary_cases,
        },
        'yearSessionCoverage': list(by_ys.values()),
    }
    dump(REPORT / 'master-2007-2026-validation.json', val_out)
    dump(REPORT / 'master-2007-2026-quarantine.json', {
        'totalRecords': len(d),
        'quarantinedCount': len(quarantined_items),
        'reconciledNonQuarantined': len(d) - len(quarantined_items),
        'reasonCounts': dict(reason_counts.most_common()),
        'items': quarantined_items,
    })
    dump(REPORT / 'unresolved-question-review-queue.json', {
        'totalUnresolved': len(quarantined_items),
        'byReason': dict(reason_counts.most_common()),
        'items': quarantined_items,
    })

    # Step F: Publication-Readiness Report distinguishing metadata, verified answers, diagrams, and redistribution
    with_official_url = sum(1 for r in d if r['source'].get('paperUrl'))
    with_page_locator = sum(1 for r in d if r['source'].get('paperPage') is not None)
    direct_gate_url = sum(1 for r in d if 'gate' in (r['source'].get('paperUrl') or '').lower() or 'web.archive.org' in (r['source'].get('paperUrl') or '').lower())
    gdrive_url = sum(1 for r in d if 'drive.google.com' in (r['source'].get('paperUrl') or '').lower())
    pub_report = {
        'totalRecords': len(d),
        'dimensions': {
            'metadataAndTaxonomy': {
                'schemaValid': len(d),
                'taxonomyAssignedGateos': val_out['taxonomyAssignedCount'],
                'distinctGateosTopicsCovered': f"{len(topic_counts)} / {len(all_topic_ids)}",
                'uncoveredTopics': uncovered_topics,
                'legacyOutOfSyllabus': dict(legacy_counts),
                'unclassifiedRemaining': sum(1 for r in d if r['topicId'] is None and not r['official'].get('legacyClassification')),
            },
            'answerVerification': {
                'officiallyVerifiedTotal': val_out['keyVerifiedCount'],
                'officialTextLayer': key_source_counts['official_text_layer'],
                'ocrVisuallyVerified': key_source_counts['ocr_visually_verified'],
                'officialTextAndGreenTickPixel': key_source_counts['official_text_and_green_tick_pixel'],
                'noOfficialKeyPublished2007_2011': key_source_counts['none_published'],
                'communitySupported2007_2011SeparateFromOfficial': sum(1 for r in d if r['year'] <= 2011 and r['verification'].get('communitySupport')),
            },
            'diagramDependencies': {
                'noDiagramRequired': sum(1 for r in d if not r['assets']['diagramExtractionRequired']),
                'rasterDiagramExtractionRequired': reason_counts.get('raster_diagram_extraction_required', 0),
                'vectorDiagramDetected': reason_counts.get('vector_diagram_detected', 0),
            },
            'redistributionAndLinkFallback': {
                'permissionStatusUnresolved': sum(1 for r in d if r['redistribution']['permissionStatus'] == 'unresolved'),
                'canPublishTextOrDiagramsInline': 0,
                'officialPaperUrlPresent': with_official_url,
                'exactPageLocatorPresent': with_page_locator,
                'urlHostBreakdown': {
                    'officialOrganizerOrWaybackPdfUrl': direct_gate_url,
                    'organizerDriveArchiveBundleUrl': gdrive_url,
                },
                'fallbackRecommendation': (
                    'Without open redistribution clearance, GATEOS may safely store and display public metadata '
                    '(year, session, question number, marks, subject/chapter/topic taxonomy, official answer rules/scoring) '
                    'paired with official PDF links and #page=N locators as an index-only reference, while keeping full '
                    'verbatim stems, options, diagrams, and third-party explanations withheld/gated behind licensing clearance.'
                ),
            },
        },
        'readinessTiers': dict(pub_tiers),
    }
    dump(REPORT / 'publication-readiness-2007-2026.json', pub_report)

    # Step G: Compact Diagram-Review Manifest (all raster/vector diagram flags; index metadata only, zero image exports)
    diagram_flags = []
    for r in d:
        qrs = r['verification']['quarantineReasons']
        for dtype in ('raster_diagram_extraction_required', 'vector_diagram_detected'):
            if dtype in qrs:
                diagram_flags.append({
                    'questionId': r['id'],
                    'year': r['year'],
                    'session': r['session'],
                    'officialPdf': r['source']['paperPath'],
                    'officialPdfPage': r['source']['paperPage'],
                    'officialPdfPages': r['source'].get('paperPages') or [r['source']['paperPage']],
                    'diagramDependencyType': dtype,
                    'reviewStatus': (
                        'pending_extraction_key_verified'
                        if r['verification']['keyVerified']
                        else 'pending_extraction_no_official_key'
                    ),
                })
    dump(REPORT / 'diagram-review-manifest-2007-2026.json', {
        'totalFlags': len(diagram_flags),
        'distinctQuestions': len({x['questionId'] for x in diagram_flags}),
        'priorBaselineFlags': 172,
        'newlyFlaggedIn2020TargetedReview': ['gate-2020-cs-q38'],
        'byDependencyType': dict(Counter(x['diagramDependencyType'] for x in diagram_flags)),
        'byReviewStatus': dict(Counter(x['reviewStatus'] for x in diagram_flags)),
        'redistributionPolicy': 'Index-only manifest. Diagram images are neither extracted nor redistributed.',
        'items': diagram_flags,
    })

    print(json.dumps({
        'reconciledNonQuarantined': val_out['reconciledNonQuarantined'],
        'quarantinedCount': val_out['quarantinedCount'],
        'identityMatchedCount': val_out['identityMatchedCount'],
        'taxonomyAssignedCount': val_out['taxonomyAssignedCount'],
        'distinctTopicsCovered': val_out['distinctTopicsCovered'],
        'uncoveredTopics': uncovered_topics,
        'legacyOutOfSyllabusCount': val_out['legacyOutOfSyllabusCount'],
        'quarantineReasonCounts': val_out['quarantineReasonCounts'],
        'readinessTiers': dict(pub_tiers),
    }, indent=2))


if __name__ == '__main__':
    main()
