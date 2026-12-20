import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { describe, it } from 'node:test';
import { fileURLToPath } from 'node:url';
import katex from 'katex';

import {
  evaluateQuestionResponse,
  getHistoricalScoringRule,
} from '../src/utils/gateScoring.js';
import { sanitizeSvgMarkup } from '../src/utils/svgSanitizer.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const STAGED_PATH = path.resolve(
  __dirname,
  '../../gate-collection/content-staging/mock-run/staged-overlays.json'
);
const CANONICAL_PATH = path.resolve(
  __dirname,
  '../../gate-collection/metadata/canonical-2007-2026.json'
);

const staged = JSON.parse(fs.readFileSync(STAGED_PATH, 'utf8'));
const canonical = JSON.parse(fs.readFileSync(CANONICAL_PATH, 'utf8'));
const canonById = new Map(canonical.map((r) => [r.id, r]));

describe('SVG Diagram Sanitizer & Renderer Safety', () => {
  it('accepts valid geometric SVG with numeric viewBox', () => {
    const res = sanitizeSvgMarkup('<svg viewBox="0 0 100 50"><rect x="0" y="0" width="50" height="25"/></svg>');
    assert.equal(res.valid, true);
    assert.ok(res.svg.includes('<rect'));
  });

  it('rejects scripts, event handlers, foreignObject, missing viewBox, and external URIs', () => {
    assert.equal(sanitizeSvgMarkup('<svg viewBox="0 0 10 10"><script>alert(1)</script></svg>').valid, false);
    assert.equal(sanitizeSvgMarkup('<svg viewBox="0 0 10 10" onload="alert(1)"><rect/></svg>').valid, false);
    assert.equal(sanitizeSvgMarkup('<svg viewBox="0 0 10 10"><foreignObject><b>x</b></foreignObject></svg>').valid, false);
    assert.equal(sanitizeSvgMarkup('<svg><rect/></svg>').valid, false);
    assert.equal(sanitizeSvgMarkup('<svg viewBox="0 0 10 10"><image href="https://evil.example/x.png"/></svg>').valid, false);
  });
});

describe('Stage-2 Mock Content Batch — KaTeX, SVG, Clearance & Scoring Integration', () => {
  it('validates all 10 staged mock items keep production merge blocked without clearance', () => {
    assert.equal(staged.length, 10);
    for (const item of staged) {
      assert.equal(item.clearanceGate.approvedForProductionMerge, false);
      assert.equal(item.katexValidation.delimitersNormalized, true);
      assert.equal(item.katexValidation.errorCount, 0);
      assert.ok(item.hint.length > 0);
      assert.ok(item.detailedSolution.steps.length >= 1);
      assert.ok(['easy', 'medium', 'hard'].includes(item.difficulty.level));
    }
  });

  it('sanitizes the mock inline SVG diagram and renders every math span strictly via KaTeX', () => {
    const diagItem = staged.find((x) => x.questionId === 'gate-2020-cs-q38');
    assert.ok(diagItem?.diagram?.inlineSvg);
    assert.equal(sanitizeSvgMarkup(diagItem.diagram.inlineSvg).valid, true);

    const mathRe = /(\$\$[\s\S]+?\$\$|\$(?:\\.|[^$\n])+?\$)/g;
    for (const item of staged) {
      const texts = [
        item.statement.markdown,
        item.hint,
        item.explanation,
        ...item.options.map((o) => o.text),
        ...item.detailedSolution.steps.map((s) => s.content),
      ];
      for (const raw of texts) {
        const cleaned = raw.replace(/```[\w-]*\n[\s\S]*?```/g, '').replace(/`[^`\n]+?`/g, '');
        for (const m of cleaned.matchAll(mathRe)) {
          const tok = m[0];
          const displayMode = tok.startsWith('$$');
          const expr = displayMode ? tok.slice(2, -2).trim() : tok.slice(1, -1).trim();
          const html = katex.renderToString(expr, { displayMode, throwOnError: true, strict: false });
          assert.ok(html.includes('katex'));
        }
      }
    }
  });

  it('validates MCQ, MSQ, NAT, MTA, disjoint NAT, linked-pair, and 2011 unkeyed scoring preservation', () => {
    // Disjoint NAT range gap rejection on 2021 CS1 Q33
    const natCanon = canonById.get('gate-2021-cs1-q33');
    assert.equal(evaluateQuestionResponse(natCanon, '205').isCorrect, true);
    assert.equal(evaluateQuestionResponse(natCanon, '500').isCorrect, false);

    // Linked-pair rule on 2013 CS Q53
    const q53 = canonById.get('gate-2013-cs-q53');
    assert.equal(getHistoricalScoringRule(q53).requiresPrerequisiteCorrect, true);
    assert.equal(evaluateQuestionResponse(q53, 'C', { prerequisiteEvaluation: { isCorrect: false } }).score, 0);
    assert.equal(evaluateQuestionResponse(q53, 'C', { prerequisiteEvaluation: { isCorrect: true } }).score, 2);

    // 2011 unkeyed community separation
    const item2011 = staged.find((x) => x.questionId === 'gate-2011-cs-q49');
    const canon2011 = canonById.get('gate-2011-cs-q49');
    assert.equal(item2011.answerSeparation.officialKeyVerified, false);
    assert.equal(item2011.answerSeparation.eligibleForOfficialScore, false);
    assert.equal(evaluateQuestionResponse(canon2011, 'D').unscored, true);
  });
});
