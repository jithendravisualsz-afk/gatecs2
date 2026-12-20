"""Deterministic math formatting, SVG safety validation, and KaTeX verification."""
import json
import re
import subprocess
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent
GATECS_DIR = REPO_ROOT / 'GATECS'

FENCED_CODE_RE = re.compile(r'(```[\w-]*\n[\s\S]*?```)')
INLINE_CODE_RE = re.compile(r'(`[^`\n]+?`)')
LATEX_TAG_RE = re.compile(r'\[latex\]([\s\S]*?)\[/latex\]', re.I)
DISPLAY_PAREN_RE = re.compile(r'\\\[([\s\S]*?)\\\]')
INLINE_PAREN_RE = re.compile(r'\\\(([\s\S]*?)\\\)')
MATH_SPAN_RE = re.compile(r'(\$\$[\s\S]+?\$\$|\$(?:\\.|[^$\n])+?\$)')

FORBIDDEN_SVG_TAG_RE = re.compile(r'<\s*(?:script|foreignObject|iframe|object|embed|applet|meta|link)\b', re.I)
FORBIDDEN_SVG_ATTR_RE = re.compile(r'\b(?:on[a-z]+\s*=|formaction\s*=)', re.I)
FORBIDDEN_SVG_URI_RE = re.compile(r'(?:javascript:|vbscript:|data\s*:\s*text/html|(?:xlink:)?href\s*=\s*["\']\s*(?:https?:|//))', re.I)
SVG_ENVELOPE_RE = re.compile(r'<svg\b[^>]*>[\s\S]*</svg>', re.I)
VIEWBOX_RE = re.compile(r'\bviewBox\s*=\s*["\']\s*-?\d+(?:\.\d+)?\s+-?\d+(?:\.\d+)?\s+\d+(?:\.\d+)?\s+\d+(?:\.\d+)?\s*["\']', re.I)


def _normalize_text_segment(seg):
    """Convert [latex]...[/latex], \\(...\\), and \\[...\\] outside code spans into $...$ / $$...$$."""
    s = unicodedata.normalize('NFKC', seg)
    s = s.replace('\u00a0', ' ').replace('\u200b', '').replace('\ufeff', '')
    s = LATEX_TAG_RE.sub(lambda m: f'${m.group(1).strip()}$', s)
    s = DISPLAY_PAREN_RE.sub(lambda m: f'$${m.group(1).strip()}$$', s)
    s = INLINE_PAREN_RE.sub(lambda m: f'${m.group(1).strip()}$', s)
    return s


def normalize_math_markdown(text):
    """Normalize math delimiters and Unicode text while preserving fenced and inline code verbatim."""
    if not text:
        return ''
    out = []
    for block in FENCED_CODE_RE.split(str(text)):
        if block.startswith('```') and block.endswith('```'):
            out.append(block)
            continue
        subparts = INLINE_CODE_RE.split(block)
        for sub in subparts:
            if sub.startswith('`') and sub.endswith('`'):
                out.append(sub)
            else:
                out.append(_normalize_text_segment(sub))
    normalized = ''.join(out).strip()
    return re.sub(r'\n{3,}', '\n\n', normalized)


def extract_math_spans(text):
    """Return [(latex, display_mode), ...] outside fenced/inline code spans."""
    if not text:
        return []
    spans = []
    for block in FENCED_CODE_RE.split(str(text)):
        if block.startswith('```') and block.endswith('```'):
            continue
        for sub in INLINE_CODE_RE.split(block):
            if sub.startswith('`') and sub.endswith('`'):
                continue
            for m in MATH_SPAN_RE.finditer(sub):
                tok = m.group(0)
                if tok.startswith('$$') and tok.endswith('$$'):
                    spans.append((tok[2:-2].strip(), True))
                elif tok.startswith('$') and tok.endswith('$'):
                    spans.append((tok[1:-1].strip(), False))
    return spans


def has_unbalanced_math_delimiters(text):
    """Detect stray unescaped '$' markers outside code blocks/inline code."""
    if not text:
        return False
    for block in FENCED_CODE_RE.split(str(text)):
        if block.startswith('```') and block.endswith('```'):
            continue
        for sub in INLINE_CODE_RE.split(block):
            if sub.startswith('`') and sub.endswith('`'):
                continue
            stripped = MATH_SPAN_RE.sub('', sub)
            # Ignore escaped literal \$
            stripped = stripped.replace(r'\$', '')
            if '$' in stripped:
                return True
    return False


def validate_svg_markup(raw_svg):
    """Validate pure SVG structure matching GATECS svgSanitizer.js rules."""
    if not isinstance(raw_svg, str) or not raw_svg.strip():
        return False, 'SVG payload must be a non-empty string'
    trimmed = raw_svg.strip()
    m = SVG_ENVELOPE_RE.match(trimmed)
    if not m or m.end() != len(trimmed):
        return False, 'Diagram must be a single <svg>...</svg> element'
    if not VIEWBOX_RE.search(trimmed):
        return False, 'SVG root must define a numeric viewBox attribute'
    if FORBIDDEN_SVG_TAG_RE.search(trimmed):
        return False, 'Forbidden executable or embedded tag in SVG'
    if FORBIDDEN_SVG_ATTR_RE.search(trimmed):
        return False, 'Forbidden inline event handler in SVG'
    if FORBIDDEN_SVG_URI_RE.search(trimmed):
        return False, 'Forbidden external or executable URI in SVG'
    return True, None


def validate_katex_batch(items):
    """Run Node KaTeX throwOnError=true checks across a list of {'id', 'field', 'latex', 'displayMode'}."""
    if not items:
        return []
    node_js = """
import fs from 'fs';
import katex from 'katex';
const reqs = JSON.parse(fs.readFileSync(0, 'utf8'));
const errors = [];
for (const r of reqs) {
  try {
    katex.renderToString(r.latex, {
      displayMode: Boolean(r.displayMode),
      throwOnError: true,
      strict: false,
    });
  } catch (err) {
    errors.push({ id: r.id, field: r.field, latex: r.latex, error: String(err?.message || err) });
  }
}
console.log(JSON.stringify({ checked: reqs.length, errors }));
"""
    res = subprocess.run(
        ['node', '--input-type=module', '-e', node_js],
        cwd=GATECS_DIR,
        input=json.dumps(items),
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(res.stdout)['errors']
