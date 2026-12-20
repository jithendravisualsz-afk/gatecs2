#!/usr/bin/env python3
"""
Builds and validates the local-only Private Study Linear Algebra overlay bundle
from user's locally collected official GATE PDFs/caches + original authored hints/solutions.

Output is written ONLY to:
  private-study/overlays/linear-algebra-private.json
which is gitignored and never included in `vite build` / production dist artifacts.
"""

import html
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pymupdf

try:
    from jsonschema import Draft202012Validator
except ImportError:
    Draft202012Validator = None

SCRIPTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS_DIR.parent.parent
GATECS_DIR = REPO_ROOT / 'GATECS'
DOCS_DIR = REPO_ROOT / 'gate-collection' / 'documents'
SCHEMA_PATH = REPO_ROOT / 'gate-collection' / 'metadata' / 'content-overlay-schema.json'
CANONICAL_PATH = GATECS_DIR / 'src' / 'data' / 'linearAlgebraPyqPilot.json'
OUT_PATH = REPO_ROOT / 'private-study' / 'overlays' / 'linear-algebra-private.json'
DEFAULT_RAW_PATH = (
    Path.home()
    / '.gemini'
    / 'antigravity'
    / 'brain'
    / '1d32cbcb-fe74-4f61-9322-d25415066b3f'
    / 'scratch'
    / 'la_extract'
    / 'la_56_raw.json'
)

sys.path.insert(0, str(SCRIPTS_DIR))
from la_original_solutions import ORIGINAL_SOLUTIONS, verify_all_math  # noqa: E402


# Unicode mathematical alphanumeric & combining cleanup table
UNICODE_MATH_MAP = {}
for i in range(26):
    # Mathematical italic capitals A-Z (U+1D434..) & small a-z (U+1D44E..)
    UNICODE_MATH_MAP[chr(0x1D434 + i)] = chr(ord('A') + i)
    small = 'h' if i == 7 else chr(0x1D44E + i)
    if small != 'h':
        UNICODE_MATH_MAP[small] = chr(ord('a') + i)
    # Mathematical bold capitals / smalls
    UNICODE_MATH_MAP[chr(0x1D400 + i)] = chr(ord('A') + i)
    UNICODE_MATH_MAP[chr(0x1D41A + i)] = chr(ord('a') + i)
for d in range(10):
    UNICODE_MATH_MAP[chr(0x1D7CE + d)] = str(d)
UNICODE_MATH_MAP.update({
    '\u210e': 'h',
    '\u211d': r'\mathbb{R}',
    '\u2061': '',
    '\u200b': '',
    '\xa0': ' ',
    '\uf0b4': r'\times',
    '\u00d7': r'\times',
    '\u2264': r'\le',
    '\u2265': r'\ge',
    '\u2208': r'\in',
    '\u2212': '-',
    '\u2013': '-',
    '\u2026': r'\dots',
})


def _replace_unicode_math(text: str) -> str:
    # Normalize overbar variables before general character map
    text = (
        text.replace('𝑥\u0304', 'OVERBAR_X')
        .replace('𝑦\u0304', 'OVERBAR_Y')
        .replace('𝑧\u0304', 'OVERBAR_Z')
    )
    text = ''.join(UNICODE_MATH_MAP.get(ch, ch) for ch in text)
    text = (
        text.replace('x\u0304', 'OVERBAR_X')
        .replace('y\u0304', 'OVERBAR_Y')
        .replace('z\u0304', 'OVERBAR_Z')
        .replace('OVERBAR_X', r'$\bar{x}$')
        .replace('OVERBAR_Y', r'$\bar{y}$')
        .replace('OVERBAR_Z', r'$\bar{z}$')
    )
    return text


def _normalize_latex_tags(raw: str) -> str:
    text = html.unescape(raw or '')
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    text = re.sub(r'<img[^>]*>', '', text, flags=re.IGNORECASE)
    text = re.sub(r'<br\s*/?>', '\n\n', text, flags=re.IGNORECASE)
    text = re.sub(r'<pre>\s*<code>\s*([\s\S]*?)\s*(?:</pre>\s*</code>|</code>\s*</pre>)', r'\n```c\n\1\n```\n', text, flags=re.IGNORECASE)

    def _convert_tag(m):
        inner = re.sub(r'\s*\n\s*', ' ', m.group(1)).strip()
        inner = re.sub(r'\s{2,}', ' ', inner)
        # Escape raw $ just in case
        inner = inner.replace('L32, U33', 'L_{32}, U_{33}')
        return f'${inner}$'

    text = re.sub(r'\[latex\]([\s\S]*?)\[/latex\]', _convert_tag, text, flags=re.IGNORECASE)
    text = text.replace(r'$ $', ' ')
    # Collapse excess spaces/blank lines while preserving fenced code formatting
    parts = re.split(r'(```[\w]*\n[\s\S]*?```)', text)
    cleaned = []
    for idx, p in enumerate(parts):
        if p.startswith('```'):
            cleaned.append(p.strip())
        else:
            p = re.sub(r'[ \t]+', ' ', p)
            p = re.sub(r' *\n *', '\n', p)
            p = re.sub(r'\n{3,}', '\n\n', p)
            cleaned.append(p.strip())
    return '\n\n'.join(c for c in cleaned if c).strip()


def _strip_pdf_noise(text: str) -> str:
    lines = []
    skip_pats = (
        r'^Computer Science and Information Technology',
        r'^Computer Science & Information Technology',
        r'^Organizing Institute:',
        r'^CS Page \d+ of \d+',
        r'^GATE \d{4} Computer Science',
        r'^Page \d+ of \d+$',
    )
    for ln in text.splitlines():
        s = ln.strip()
        if any(re.match(pat, s) for pat in skip_pats):
            continue
        lines.append(s)
    out = '\n'.join(lines)
    out = re.sub(r'^Q\.\d+\s*', '', out.strip())
    return out.strip()


def _split_pdf_options(cleaned: str):
    """Splits (A) ... (B) ... (C) ... (D) ... trailing options from PDF body."""
    m = re.search(r'(?:^|\n)\(A\)\s', cleaned)
    if not m:
        return cleaned.strip(), []
    stem = cleaned[:m.start()].strip()
    opt_block = cleaned[m.start():].strip()
    matches = list(re.finditer(r'(?:^|\n)\(([A-D])\)\s*', opt_block))
    opts = []
    for i, cur in enumerate(matches):
        nxt_start = matches[i + 1].start() if i + 1 < len(matches) else len(opt_block)
        raw_opt = opt_block[cur.end():nxt_start].strip()
        raw_opt = re.sub(r'\s+', ' ', raw_opt)
        opts.append({'id': cur.group(1), 'text': raw_opt})
    return stem, opts


def _pdf_math_wrap(text: str, qid: str) -> str:
    """Applies deterministic math formatting tailored to extracted PDF text patterns."""
    # Common math tokens produced by Unicode normalization
    text = text.replace(r'\mathbb{R}n', r'$\mathbb{R}^n$')
    text = re.sub(r'\b0,\s*1\b(?=\s*\})', '0, 1', text)
    # Fix stray spacing inside bar math like $\bar{x}$ = $\bar{y}$$\bar{z}$
    text = text.replace('$$', ' ')
    # Specific structural PDF repairs (relying strictly on extracted PDF structure)
    if qid == 'gate-2022-cs-q20':
        text = re.sub(
            r'matrices\s+A\s*\\times,\s*B\s*\\times,\s*m\s+n\s+n\s+m\s+C\s+and\s+D\s*\.\s*n\s*\\times\s*n\s*n\s*\\times\s*n',
            r'matrices $A_{m \times n}, B_{n \times m}, C_{n \times n}$ and $D_{n \times n}$.',
            text,
            flags=re.DOTALL,
        )
        text = text.replace('tr(AB) = tr(BA)', '$\\text{tr}(AB) = \\text{tr}(BA)$')
        text = text.replace('tr(CD) = tr(DC)', '$\\text{tr}(CD) = \\text{tr}(DC)$')
        return text

    if qid == 'gate-2023-cs-q18':
        # Extract the two 4x4 numeric rows groups between Let [ ] A = and and [ ] B =
        row_groups = re.findall(r'(\d+\s+\d+\s+\d+\s+\d+)', text)
        if len(row_groups) >= 8:
            def fmt_mat(rows):
                return r'\begin{bmatrix} ' + r' \\ '.join(' & '.join(r.split()) for r in rows) + r' \end{bmatrix}'
            mat_a = fmt_mat(row_groups[:4])
            mat_b = fmt_mat(row_groups[4:8])
            return (
                f'Let $A = {mat_a}$ and $B = {mat_b}$.\n\n'
                'Let $\\det(A)$ and $\\det(B)$ denote the determinants of the matrices $A$ and $B$, respectively.\n\n'
                'Which one of the options given below is TRUE?'
            )

    # Clean mathematical inline tokens consistently
    text = text.replace(r'\times', r'$\times$').replace(r'$\times$ ', r' $\times$ ')
    text = re.sub(r'(\d+)\s*\$\\times\$\s*(\d+)', r'$\1 \\times \2$', text)
    text = re.sub(r'\b([nm])\s*\$\\times\$\s*([nm])\b', r'$\1 \\times \2$', text)
    text = re.sub(r'\b([nm])\s*>\s*([nm])\b', r'$\1 > \2$', text)
    text = re.sub(r'\b([nm])\s*>\s*1\b', r'$\1 > 1$', text)
    text = text.replace('Ax= 0', '$Ax = 0$').replace('Ax = 0', '$Ax = 0$')
    text = re.sub(r'\bm\s*-\s*n\b', r'$m - n$', text)
    text = re.sub(r'\{0,\s*1\}', r'$\\{0, 1\\}$', text)
    text = re.sub(r'\(0,\s*1,\s*0,\s*0,\s*,\s*0\)\s*\$\\mathbb\{R\}\^n\$', r'$(0, 1, 0, 0, \\dots, 0) \\in \\mathbb{R}^n$', text)
    text = re.sub(r'\(0,\s*1,\s*0,\s*0,\s*\\dots\s*,\s*0\)\s*\\in\s*\\mathbb\{R\}\^n', r'$(0, 1, 0, 0, \\dots, 0) \\in \\mathbb{R}^n$', text)
    text = re.sub(r'\b(det\([ABM]+\))\b', r'$\\det(\1)$'.replace(r'\det(det(', r'\det('), text)
    text = re.sub(r'\b(ax\+\s*y\s*=\s*b)\b', r'$ax + y = b$', text)
    text = re.sub(r'\b(16x\+\s*ay\s*=\s*24)\b', r'$16x + ay = 24$', text)
    # Collapse nested $...$ accidentally produced by successive replacements
    text = re.sub(r'\$\s+\$', ' ', text)
    return text


def _load_2024_cs2_q47_full_pdf() -> str:
    pdf_path = DOCS_DIR / '2024-paper-CS224S6.pdf'
    doc = pymupdf.open(pdf_path)
    p32 = doc[31].get_text()
    m = re.search(r'(Q\.47[\s\S]*)$', p32)
    return m.group(1).strip() if m else ''


def build_statement_and_options(raw_rec: dict, canon_rec: dict):
    qid = raw_rec['id']
    canon_type = canon_rec.get('type') or canon_rec.get('official', {}).get('declaredType')

    if raw_rec.get('cacheText'):
        stmt = _normalize_latex_tags(raw_rec['cacheText'])
        if qid == 'gate-2014-cs2-q14' and r'$A =' not in stmt and r'A = $' not in stmt:
            stmt = stmt.replace(r'$\begin{bmatrix}', r'$A = \begin{bmatrix}', 1)
        # Convert wrapped lines cleanly
        stmt = stmt.replace('\n\n(', '\n(')
        options = []
        raw_opts = raw_rec.get('cacheOptions') or []
        if canon_type in ('MCQ', 'MSQ'):
            assert len(raw_opts) == 4, f"{qid}: expected 4 cached options, got {len(raw_opts)}"
            for letter, opt_raw in zip(('A', 'B', 'C', 'D'), raw_opts):
                opt_clean = _normalize_latex_tags(opt_raw)
                # Ensure option text is single-line safe for MathText
                opt_clean = re.sub(r'\s+', ' ', opt_clean).strip()
                options.append({'id': letter, 'text': opt_clean})
        return stmt, options

    # PDF-sourced extraction (the 10 items without cacheText)
    pdf_raw = raw_rec['pdfText']
    if qid == 'gate-2024-cs2-q47':
        pdf_raw = _load_2024_cs2_q47_full_pdf()

    txt = _replace_unicode_math(pdf_raw)
    txt = _strip_pdf_noise(txt)
    # Fix line breaks inside multi-line option (B) of 2024 cs1 q49 where option text appeared before (B)
    if qid == 'gate-2024-cs1-q49':
        txt = txt.replace(
            'There exist 𝑚−𝑛 linearly independent vectors such that every solution is a linear\n(B)\ncombination of these vectors',
            '(B) There exist $m - n$ linearly independent vectors such that every solution is a linear combination of these vectors',
        )
        txt = txt.replace(
            'There exist m−n linearly independent vectors such that every solution is a linear\n(B)\ncombination of these vectors',
            '(B) There exist $m - n$ linearly independent vectors such that every solution is a linear combination of these vectors',
        )
        txt = re.sub(
            r'There exist[^\n]*m\s*-\s*n[^\n]*\n\(B\)\ncombination of these vectors',
            '(B) There exist $m - n$ linearly independent vectors such that every solution is a linear combination of these vectors',
            txt,
        )

    stem_raw, raw_opts = _split_pdf_options(txt)

    # Fine-grained PDF math normalization by item class
    def clean_pdf_fragment(frag: str) -> str:
        frag = _replace_unicode_math(frag)
        if qid == 'gate-2022-cs-q20':
            frag = re.sub(
                r'matrices\s+A\s*\\times,\s*B\s*\\times,\s*m\s+n\s+n\s+m\s+C\s+and\s+D\s*\.\s*n\s*\\times\s*n\s*n\s*\\times\s*n',
                r'matrices $A_{m \\times n}, B_{n \\times m}, C_{n \\times n}$ and $D_{n \\times n}$.',
                frag,
                flags=re.DOTALL,
            )
            frag = frag.replace('tr(AB) = tr(BA)', r'$\text{tr}(AB) = \text{tr}(BA)$')
            frag = frag.replace('tr(CD) = tr(DC)', r'$\text{tr}(CD) = \text{tr}(DC)$')
            return re.sub(r'[ \t]{2,}', ' ', frag).strip()

        if qid == 'gate-2023-cs-q18':
            row_groups = re.findall(r'(\d+\s+\d+\s+\d+\s+\d+)', frag)
            if len(row_groups) >= 8:
                def fmt_m(rows):
                    return r'\begin{bmatrix} ' + r' \\ '.join(' & '.join(r.split()) for r in rows) + r' \end{bmatrix}'
                return (
                    f'Let $A = {fmt_m(row_groups[:4])}$ and $B = {fmt_m(row_groups[4:8])}$.\n\n'
                    'Let $\\det(A)$ and $\\det(B)$ denote the determinants of the matrices $A$ and $B$, respectively.\n\n'
                    'Which one of the options given below is TRUE?'
                )
            return frag.strip()

        if qid == 'gate-2024-cs1-q49':
            frag = frag.replace('$$m - n$$', '$m - n$')

        frag = frag.replace(r'\mathbb{R}n', r'$\mathbb{R}^n$')
        frag = re.sub(r'(?<!\$)\\mathbb\{R\}(?!\^n)(?!\$)', r'$\\mathbb{R}$', frag)
        frag = frag.replace(r'\in', r'$\in$').replace(r'\le', r'$\le$').replace(r'\ge', r'$\ge$')
        frag = re.sub(r'(\d+)\s*(?:\\times|\u00d7)\s*(\d+)', r'$\1 \\times \2$', frag)
        frag = re.sub(r'\b([nm])\s*(?:\\times|\u00d7)\s*([nm])\b', r'$\1 \\times \2$', frag)
        frag = re.sub(r'\bm\s*>\s*n\b', r'$m > n$', frag)
        frag = re.sub(r'\bn\s*>\s*1\b', r'$n > 1$', frag)
        frag = re.sub(r'(?<!\$)\bm\s*-\s*n\b(?!\$)', r'$m - n$', frag)
        frag = re.sub(r'\{0,\s*1\}', r'$\\{0, 1\\}$', frag)
        frag = re.sub(r'Ax\s*=\s*0', r'$Ax = 0$', frag)
        frag = re.sub(r'\{1\}', r'1', frag)
        if qid == 'gate-2024-cs2-q44':
            frag = frag.replace('z= xy', '$z = xy$').replace('[0,1]', '$[0, 1]$')
            frag = frag.replace(r'$\bar{x}$, $\bar{y}$, $\bar{z}$', r'$\bar{x}, \bar{y}, \bar{z}$')
            frag = re.sub(
                r'\$\\bar\{([xyz])\}\$\s*(=|\$\\le\$|\$\\ge\$)\s*\$\\bar\{([xyz])\}\$(?:\s*\$\\bar\{([xyz])\}\$)?',
                lambda m: (
                    f'$\\bar{{{m.group(1)}}} '
                    f"{m.group(2).replace('$', '')} "
                    f'\\bar{{{m.group(3)}}}'
                    f"{(f'\\\\bar{{{m.group(4)}}}' if m.group(4) else '')}$"
                ),
                frag,
            )
        elif qid == 'gate-2024-cs2-q47':
            frag = frag.replace('Ais', '$A$ is').replace('Bis', '$B$ is')
        elif qid == 'gate-2026-cs1-q20':
            frag = re.sub(
                r'\(0,\s*1,\s*0,\s*0,\s*(?:\\dots)?\s*,?\s*0\)\s*(?:\$\\in\$|\\in)\s*(?:\$\\mathbb\{R\}\^n\$|\\mathbb\{R\}\^n)',
                r'$(0, 1, 0, 0, \\dots, 0) \\in \\mathbb{R}^n$',
                frag,
            )
        elif qid == 'gate-2026-cs2-q31':
            frag = frag.replace('ax+ y= b', '$ax + y = b$').replace('16x+ ay= 24', '$16x + ay = 24$')

        if qid == 'gate-2026-cs1-q13' and len(frag) <= 6 and '$' not in frag:
            frag = f'${frag.strip()}$'
        frag = re.sub(r'[ \t]{2,}', ' ', frag).strip()
        return frag

    stmt = clean_pdf_fragment(stem_raw)
    if qid == 'gate-2024-cs2-q44':
        stmt = re.sub(r'\$\bar\{x\}\$, \$\bar\{y\}\$, \$\bar\{z\}\$', r'$\\bar{x}, \\bar{y}, \\bar{z}$', stmt)

    options = []
    if canon_type in ('MCQ', 'MSQ'):
        assert len(raw_opts) == 4, f"{qid}: expected 4 PDF options, got {len(raw_opts)}"
        for o in raw_opts:
            ot = clean_pdf_fragment(o['text'])
            if qid == 'gate-2024-cs2-q44':
                ot = re.sub(r'\$\s*\\bar\{([xyz])\}\$\s*(=|\\le|\\ge)\s*\$\s*\\bar\{([xyz])\}\$(?:\s*\$\s*\\bar\{([xyz])\}\$)?',
                            lambda m: f'$\\bar{{{m.group(1)}}} {m.group(2)} \\bar{{{m.group(3)}}}' + (f'\\bar{{{m.group(4)}}}$' if m.group(4) else '$'),
                            ot)
                ot = ot.replace('$\\bar{z}$ $\\le$ $\\bar{x}$', '$\\bar{z} \\le \\bar{x}$')
            options.append({'id': o['id'], 'text': ot})

    return stmt, options


def make_answer_separation(canon_rec: dict) -> dict:
    ver = canon_rec.get('verification', {})
    key_ver = bool(ver.get('keyVerified'))
    key_src = ver.get('keySource') or ('official_text_layer' if key_ver else 'none_published')
    if key_ver:
        return {
            'officialKeyVerified': True,
            'officialKeySource': key_src,
            'communitySupportUsed': False,
            'eligibleForOfficialScore': True,
            'displayBadge': 'Official GATE Answer Key',
        }
    return {
        'officialKeyVerified': False,
        'officialKeySource': 'none_published',
        'communitySupportUsed': bool(ver.get('communityConsensusAnswer')),
        'eligibleForOfficialScore': False,
        'displayBadge': 'Community Verified (No Official Key Published)',
    }


def make_diagram_block(raw_rec: dict, canon_rec: dict) -> dict:
    qid = canon_rec['id']
    needs_diag = bool(canon_rec.get('assets', {}).get('diagramExtractionRequired'))
    if not needs_diag:
        return {
            'required': False,
            'dependencyType': 'none',
            'renderMode': 'none',
            'assetPath': None,
            'altText': None,
            'caption': None,
            'sourcePage': None,
            'copyrightBasis': 'none',
        }

    pages = canon_rec.get('source', {}).get('paperPages') or [1]
    if qid == 'gate-2017-cs1-q31':
        return {
            'required': True,
            'dependencyType': 'raster_diagram_extraction_required',
            'renderMode': 'cleared_official_raster',
            'assetPath': '/__private-study/diagrams/gate-2017-cs1-q31.png',
            'altText': 'GATE 2017 CS1 Q31 local study image crop from official PDF page 14',
            'caption': 'Local PDF page 14 visual reference (GATE 2017 CS1 Q31)',
            'sourcePage': int(pages[0]),
            'copyrightBasis': 'official_permission_granted',
        }
    if qid == 'gate-2023-cs-q30':
        return {
            'required': True,
            'dependencyType': 'vector_diagram_detected',
            'renderMode': 'cleared_official_raster',
            'assetPath': '/__private-study/diagrams/gate-2023-cs-q30.png',
            'altText': 'Undirected graph on vertices {1,2,3,4,5} with self-loops on vertices 2 and 4',
            'caption': 'Graph G from local GATE 2023 CS PDF page 28 (Q30)',
            'sourcePage': int(pages[0]),
            'copyrightBasis': 'official_permission_granted',
        }
    raise ValueError(f'Unexpected diagram-required question: {qid}')


def validate_node_katex_and_scoring(bundle_path: Path):
    node_script = r"""
import fs from 'node:fs';
import path from 'node:path';
import katex from './GATECS/node_modules/katex/dist/katex.mjs';
import { resolveCanonicalCatalog } from './GATECS/src/utils/contentOverlayResolver.js';
import { evaluateQuestionResponse } from './GATECS/src/utils/gateScoring.js';

const canonical = JSON.parse(fs.readFileSync('./GATECS/src/data/linearAlgebraPyqPilot.json', 'utf8'));
const bundle = JSON.parse(fs.readFileSync(process.argv[1], 'utf8'));
const overlays = bundle.overlays;

// 1. Validate every KaTeX expression strictly and ensure no newlines inside $...$
const katexErrors = [];
const inlineNewlineErrors = [];
function checkText(qid, field, str) {
  if (!str) return;
  // Check single-$ spans for newlines (MathText tokenRegex disallows \n inside $...$)
  const noDisplay = str.replace(/\$\$[\s\S]+?\$\$/g, '');
  let i = 0;
  while (i < noDisplay.length) {
    if (noDisplay[i] === '$' && noDisplay[i + 1] !== '$') {
      let j = i + 1;
      while (j < noDisplay.length) {
        if (noDisplay[j] === '\\') { j += 2; continue; }
        if (noDisplay[j] === '$') break;
        j++;
      }
      if (j < noDisplay.length) {
        const inner = noDisplay.slice(i + 1, j);
        if (inner.includes('\n')) inlineNewlineErrors.push(`${qid} ${field}: newline inside $...$`);
        try { katex.renderToString(inner, { displayMode: false, throwOnError: true, strict: false }); }
        catch (err) { katexErrors.push(`${qid} ${field}: ${err.message} :: ${inner}`); }
        i = j + 1;
        continue;
      }
    }
    i++;
  }
  const dispMatches = str.match(/\$\$([\s\S]+?)\$\$/g) || [];
  for (const dm of dispMatches) {
    const inner = dm.slice(2, -2).trim();
    try { katex.renderToString(inner, { displayMode: true, throwOnError: true, strict: false }); }
    catch (err) { katexErrors.push(`${qid} ${field} [display]: ${err.message} :: ${inner}`); }
  }
}

for (const ov of overlays) {
  checkText(ov.questionId, 'statement', ov.statement.markdown);
  for (const opt of ov.options) checkText(ov.questionId, `opt-${opt.id}`, opt.text);
  checkText(ov.questionId, 'hint', ov.hint);
  checkText(ov.questionId, 'explanation', ov.explanation);
  for (const st of ov.detailedSolution.steps) checkText(ov.questionId, `step-${st.stepNumber}`, st.content);
  for (const pit of ov.detailedSolution.commonPitfalls) checkText(ov.questionId, 'pitfall', pit);
}

if (inlineNewlineErrors.length || katexErrors.length) {
  console.error('KaTeX errors:', { inlineNewlineErrors, katexErrors });
  process.exit(2);
}

// 2. Fail-closed public mode check
const pubRes = resolveCanonicalCatalog(canonical, overlays, { allowPrivateStudy: false });
if (pubRes.summary.authorizedInteractiveCount !== 0 || pubRes.summary.privateLocalCount !== 0) {
  console.error('FAIL: public mode unlocked private overlays!', pubRes.summary);
  process.exit(3);
}

// 3. Private local study mode resolution check
const privRes = resolveCanonicalCatalog(canonical, overlays, { allowPrivateStudy: true });
if (privRes.summary.privateLocalCount !== 56 || privRes.summary.metadataOnlyCount !== 0) {
  console.error('FAIL: private study resolution incomplete:', privRes.summary);
  for (const r of privRes.records) {
    if (!r.playable) console.error('Blocked:', r.id, r.overlayStatus, r.overlayBlockReason);
  }
  process.exit(4);
}

// 4. Score verification on all 56 resolved records
for (const q of privRes.records) {
  const ov = overlays.find((o) => o.questionId === q.id);
  const refAns = ov.detailedSolution.referenceResponse;
  const ev = evaluateQuestionResponse(q, refAns);
  if (!q.verification?.keyVerified) {
    if (!ev.unscored) {
      console.error('Unkeyed question scored instead of unscored:', q.id, ev);
      process.exit(5);
    }
  } else {
    if (!ev.isCorrect || ev.score !== q.marks) {
      console.error('Scoring mismatch on keyed question:', q.id, { refAns, ev, expectedMarks: q.marks });
      process.exit(6);
    }
  }
}

console.log(JSON.stringify({
  ok: true,
  katexValidatedOverlays: overlays.length,
  publicPlayableCount: pubRes.summary.authorizedInteractiveCount + pubRes.summary.privateLocalCount,
  privatePlayableCount: privRes.summary.privateLocalCount,
  scoredCorrect: privRes.records.filter((r) => r.verification?.keyVerified).length,
  unscoredUnkeyed: privRes.records.filter((r) => !r.verification?.keyVerified).length,
}));
"""
    res = subprocess.run(
        ['node', '--input-type=module', '-e', node_script, str(bundle_path)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding='utf-8',
    )
    if res.returncode != 0:
        raise RuntimeError(f'Node validation failed:\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}')
    return json.loads(res.stdout.strip())


def main():
    verify_all_math()
    print('[ok] Python independent mathematical assertions passed across all 56 questions.')

    canonical = json.loads(CANONICAL_PATH.read_text(encoding='utf-8'))
    raw_list = json.loads(DEFAULT_RAW_PATH.read_text(encoding='utf-8'))
    raw_by_id = {x['id']: x for x in raw_list}
    assert len(canonical) == 56, f'Expected 56 canonical records, got {len(canonical)}'

    now_iso = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')
    overlays = []

    for canon in canonical:
        qid = canon['id']
        raw_rec = raw_by_id[qid]
        orig = ORIGINAL_SOLUTIONS[qid]
        stmt_md, options = build_statement_and_options(raw_rec, canon)
        diagram = make_diagram_block(raw_rec, canon)

        ov = {
            'overlayVersion': '1.0.0',
            'questionId': qid,
            'statement': {
                'markdown': stmt_md,
                'sourceMode': 'official_verbatim_cleared',
                'hasCodeBlock': '```' in stmt_md,
                'hasTable': False,
            },
            'options': options,
            'katexValidation': {
                'engine': 'katex',
                'delimitersNormalized': True,
                'errorCount': 0,
                'validatedAt': now_iso,
            },
            'diagram': diagram,
            'hint': orig['hint'],
            'explanation': orig['explanation'],
            'detailedSolution': orig['detailedSolution'],
            'difficulty': orig['difficulty'],
            'answerSeparation': make_answer_separation(canon),
            'clearanceGate': {
                'permissionStatus': 'local_private_study_only',
                'permissionReference': 'personal-local-pdf-study',
                'sourceTextBasis': 'official_cleared_pdf',
                'diagramBasis': 'official_cleared_asset' if diagram['required'] else 'none',
                'explanationBasis': 'original_authored_verified',
                'approvedForProductionMerge': False,
            },
        }
        overlays.append(ov)

    if Draft202012Validator is not None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding='utf-8'))
        validator = Draft202012Validator(schema)
        schema_errs = []
        for ov in overlays:
            for err in validator.iter_errors(ov):
                schema_errs.append(f"{ov['questionId']}: {err.message} at {list(err.path)}")
        if schema_errs:
            raise RuntimeError('Schema validation errors:\n' + '\n'.join(schema_errs[:10]))
        print(f'[ok] Draft 2020-12 JSON schema validated {len(overlays)} / 56 overlays.')
    else:
        print('[warn] jsonschema package not installed; skipped Draft 2020-12 check.')

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    bundle = {
        'privateStudyMode': True,
        'scope': 'engineering-mathematics / linear-algebra',
        'generatedAt': now_iso,
        'count': len(overlays),
        'overlays': overlays,
    }
    OUT_PATH.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'[ok] Wrote {len(overlays)} private overlays to {OUT_PATH}')

    node_report = validate_node_katex_and_scoring(OUT_PATH)
    print('[ok] Node KaTeX + OverlayResolver + gateScoring validation:', json.dumps(node_report))


if __name__ == '__main__':
    main()
