"""Math-font normalization, option sequence repair, deterministic matching, and evidence-backed classification."""
import html
import re
import unicodedata

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


def decode_math_fonts(text):
    """Decode MathType/Syriac/Oriya PDF glyph shifts (seen in 2014-2016 PDFs) + NFKC."""
    if not text:
        return ''
    out = []
    for ch in text:
        o = ord(ch)
        if 0x0723 <= o <= 0x073C:
            out.append(chr(o - 0x06E2))
        elif 0x073D <= o <= 0x0756:
            out.append(chr(o - 0x06DC))
        elif 0x0B34 <= o <= 0x0B3D:
            out.append(chr(o - 0x0B04))
        elif o == 0x07E8:
            out.append('pi')
        elif o == 0x07D1:
            out.append('Sigma')
        elif o == 0x0D2B:
            out.append('(')
        elif o == 0x0D2F:
            out.append(')')
        else:
            out.append(ch)
    s = unicodedata.normalize('NFKC', ''.join(out))
    return s


def norm_text_for_matching(text):
    """Normalize PDF, OCR, or HTML/LaTeX text into a comparable math-aware ASCII string."""
    s = decode_math_fonts(html.unescape(text or ''))
    s = re.sub(r'<[^>]*>|\[/?latex\]', ' ', s, flags=re.I)
    for src, dst in (
        ('\\leq', '<='), ('\\le', '<='), ('\\geq', '>='), ('\\ge', '>='),
        ('\\neq', '!='), ('\\ne', '!='), ('\\times', '*'), ('\\cdot', '*'),
        ('\\to', '->'), ('\\rightarrow', '->'), ('\\Rightarrow', '=>'),
        ('\\cup', ' union '), ('\\cap', ' intersect '), ('\\in', ' in '),
        ('\\phi', ' phi '), ('\\emptyset', ' empty '), ('\\Sigma', ' sigma '),
        ('\\infty', ' infinity '), ('\\log', ' log '), ('\\theta', ' theta '),
        ('\\Omega', ' omega '), ('\\omega', ' omega '), ('\\frac', ' '),
        ('\\text', ' '), ('\\mathrm', ' '), ('\\boldsymbol', ' '),
        ('≤', '<='), ('≥', '>='), ('≠', '!='), ('→', '->'), ('⟶', '->'),
        ('∈', ' in '), ('∗', '*'), ('−', '-'), ('–', '-'), ('—', '-'),
        ('Φ', ' phi '), ('Σ', ' sigma '),
    ):
        s = s.replace(src, dst)
    s = re.sub(r'[{}\\^_$]', ' ', s)
    return ' '.join(s.casefold().split())


def extract_clean_option_sequence(full_txt):
    """Extract option labels (A)-(D) while ignoring inline prose like 'computer (D)'."""
    decoded = decode_math_fonts(full_txt or '')
    # Prefer markers at line start, preceded by whitespace+option boundary, or spaced (A) ... (B)
    line_hits = re.findall(r'(?:^|\n)\s*\(([A-D])\)(?=\s|$)', decoded)
    uniq_line = []
    for lbl in line_hits:
        if lbl not in uniq_line:
            uniq_line.append(lbl)
    if uniq_line == ['A', 'B', 'C', 'D']:
        return uniq_line
    # Check ordered block in text (first index of each '(A)'..'(D)' at token boundary near end)
    m = re.search(r'\(A\)\s+.*?\(B\)\s+.*?\(C\)\s+.*?\(D\)\s*', decoded, re.S)
    if m:
        return ['A', 'B', 'C', 'D']
    return uniq_line


def match_unmatched_pool(off_items, arch_items, min_sim=0.30, min_margin=0.04, max_strict_pool_sim=0.22):
    """Match remaining unresolved official records to remaining unmatched archive records in same paper/set.

    Returns dict mapping off_item['id'] -> {
      'arch_row': ..., 'similarity': float, 'margin': float,
      'method': str, 'needs_review': bool
    }.
    """
    if not off_items or not arch_items:
        return {}

    off_texts = [norm_text_for_matching(it['text']) for it in off_items]
    arch_texts = [norm_text_for_matching(it['text']) for it in arch_items]

    vec_char = TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), sublinear_tf=True)
    m_c = vec_char.fit_transform(off_texts + arch_texts)
    n_off = len(off_items)
    sim_char = (m_c[:n_off] @ m_c[n_off:].T).toarray()

    vec_word = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    try:
        m_w = vec_word.fit_transform(off_texts + arch_texts)
        sim_word = (m_w[:n_off] @ m_w[n_off:].T).toarray()
    except ValueError:
        sim_word = np.zeros_like(sim_char)

    sim = 0.65 * sim_char + 0.35 * sim_word

    # Soft consistency masks: GA vs CS and marks must match where known
    compat = np.ones_like(sim, dtype=bool)
    for i, oi in enumerate(off_items):
        for j, ai in enumerate(arch_items):
            if oi.get('is_ga') is not None and ai.get('is_ga') is not None and oi['is_ga'] != ai['is_ga']:
                compat[i, j] = False
            if oi.get('marks') and ai.get('marks') and oi['marks'] != ai['marks']:
                compat[i, j] = False

    masked = np.where(compat, sim, -1.0)
    results = {}

    # Greedy reciprocal assignment on compatible masked matrix
    used_i, used_j = set(), set()
    candidates = []
    for i in range(n_off):
        row = masked[i]
        order = np.argsort(row)[::-1]
        best_j = int(order[0])
        best_s = float(row[best_j])
        if best_s < 0:
            continue
        second_s = float(row[order[1]]) if len(order) > 1 and row[order[1]] >= 0 else 0.0
        margin = best_s - second_s
        recip = int(masked[:, best_j].argmax()) == i
        candidates.append((best_s, margin, recip, i, best_j))

    candidates.sort(key=lambda x: (x[2], x[0], x[1]), reverse=True)
    for best_s, margin, recip, i, j in candidates:
        if i in used_i or j in used_j:
            continue
        if not recip:
            continue
        # High-confidence match criteria:
        # 1) Strong similarity >= min_sim and margin >= min_margin
        # 2) OR unique compatible/near-unique remaining pool with positive similarity >= max_strict_pool_sim and strong margin >= 0.08
        if (best_s >= min_sim and margin >= min_margin) or (best_s >= max_strict_pool_sim and margin >= 0.08):
            used_i.add(i)
            used_j.add(j)
            results[off_items[i]['id']] = {
                'arch_item': arch_items[j],
                'similarity': round(best_s, 4),
                'margin': round(margin, 4),
                'method': 'normalized_char_word_tfidf_unmatched_pool',
            }
    return results


def classify_ga_from_text(text, archive_topic=None):
    """Evidence-backed GA sub-classification into valid aptitude triples."""
    t = norm_text_for_matching(text)
    if any(k in t for k in ('antonym', 'synonym', 'opposite in meaning', 'closest in meaning',
                            'blank', 'grammatically', 'correctly spelt', 'meaning of the underlined',
                            'preposition', 'article', 'sentence', 'word ', 'words ')):
        return ('aptitude', 'ga-verbal', 'ga-v-grammar')
    if any(k in t for k in ('passage', 'author', 'inferred from', 'conclusion', 'argument',
                            'statement', 'assumptions', 'follows logically', 'strengthen',
                            'weaken', 'analogy', 'related to each other')):
        return ('aptitude', 'ga-verbal', 'ga-v-rc')
    if any(k in t for k in ('bar chart', 'pie chart', 'line graph', 'table below', 'folded',
                            'unfolded', 'mirror image', 'rotate', 'cube', 'transparent sheet',
                            'paper folding', 'shaded region', 'area of', 'perimeter', 'triangle',
                            'circle', 'cylinder', 'cone', 'sphere', 'rectangle', 'square', 'polygon', 'angle')):
        return ('aptitude', 'ga-quant', 'ga-q-di')
    if any(k in t for k in ('probability', 'ways', 'permute', 'permutation', 'combination',
                            'arrange', 'dice', 'coin', 'card', 'committee', 'letters of the word',
                            'work ', 'pipes', 'cistern', 'speed', 'train', 'boats', 'clock')):
        return ('aptitude', 'ga-quant', 'ga-q-counting')
    if any(k in t for k in ('percent', '%', 'ratio', 'proportion', 'average', 'profit', 'loss',
                            'interest', 'sum of', 'integer', 'divisible', 'remainder', 'digit',
                            'logarithm', 'log ', 'equation', 'root', 'x +', 'f(', 'series', 'sequence')):
        return ('aptitude', 'ga-quant', 'ga-q-numbers')
    if archive_topic == 'Verbal Deductions':
        return ('aptitude', 'ga-verbal', 'ga-v-rc')
    return None
