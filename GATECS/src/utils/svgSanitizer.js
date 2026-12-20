/**
 * Safe SVG markup sanitizer/validator for GATEOS Question Diagrams.
 * Preserves pure geometric SVG elements while rejecting scripts, event handlers,
 * foreignObject HTML embeddings, and external resource fetches.
 */

const FORBIDDEN_TAG_RE = /<\s*(?:script|foreignObject|iframe|object|embed|applet|meta|link)\b/i;
const FORBIDDEN_ATTR_RE = /\b(?:on[a-z]+\s*=|formaction\s*=)/i;
const FORBIDDEN_URI_RE = /(?:javascript:|vbscript:|data\s*:\s*text\/html|(?:xlink:)?href\s*=\s*["']\s*(?:https?:|\/\/))/i;
const SVG_ENVELOPE_RE = /<svg\b[^>]*>[\s\S]*<\/svg>/i;
const VIEWBOX_RE = /\bviewBox\s*=\s*["']\s*-?\d+(?:\.\d+)?\s+-?\d+(?:\.\d+)?\s+\d+(?:\.\d+)?\s+\d+(?:\.\d+)?\s*["']/i;

export function sanitizeSvgMarkup(rawSvg) {
  if (typeof rawSvg !== 'string') {
    return { valid: false, svg: null, error: 'SVG payload must be a string.' };
  }
  const trimmed = rawSvg.trim();
  const match = trimmed.match(SVG_ENVELOPE_RE);
  if (!match || match[0].length !== trimmed.length) {
    return { valid: false, svg: null, error: 'Diagram must be a single <svg>...</svg> element.' };
  }
  if (!VIEWBOX_RE.test(trimmed)) {
    return { valid: false, svg: null, error: 'SVG root must define a numeric viewBox attribute.' };
  }
  if (FORBIDDEN_TAG_RE.test(trimmed)) {
    return { valid: false, svg: null, error: 'Forbidden executable or embedded tag detected in SVG.' };
  }
  if (FORBIDDEN_ATTR_RE.test(trimmed)) {
    return { valid: false, svg: null, error: 'Forbidden inline event attribute detected in SVG.' };
  }
  if (FORBIDDEN_URI_RE.test(trimmed)) {
    return { valid: false, svg: null, error: 'Forbidden external or executable URI detected in SVG.' };
  }

  return { valid: true, svg: trimmed, error: null };
}
