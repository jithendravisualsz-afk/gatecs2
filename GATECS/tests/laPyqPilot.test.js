import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { describe, it } from 'node:test';
import { fileURLToPath } from 'node:url';

import { evaluateQuestionResponse } from '../src/utils/gateScoring.js';
import { sanitizeSvgMarkup } from '../src/utils/svgSanitizer.js';
import LA_PYQ_RECORDS from '../src/data/linearAlgebraPyqPilot.json' with { type: 'json' };
import LA_DEMO_QUESTIONS from '../src/data/linearAlgebraDemoQuestions.json' with { type: 'json' };
import { QUESTIONS } from '../src/data/questions.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const DATA_SERVICE_PATH = path.resolve(__dirname, '../src/services/dataService.js');

describe('Linear Algebra PYQ Integration Pilot', () => {
  it('connects all 54 canonical Linear Algebra PYQ metadata records without leaking restricted text', () => {
    assert.equal(LA_PYQ_RECORDS.length, 54);
    const byTopic = {};
    for (const r of LA_PYQ_RECORDS) {
      assert.equal(r.chapterId, 'em-linear-algebra');
      assert.equal(r.recordKind, 'pyq_metadata_only');
      assert.equal(r.playable, false);
      assert.equal(r.statement, null);
      assert.equal(r.redistribution.permissionStatus, 'unresolved');
      byTopic[r.topicId] = (byTopic[r.topicId] || 0) + 1;
    }
    assert.deepEqual(byTopic, {
      'em-la-matrices': 4,
      'em-la-determinants': 8,
      'em-la-rank': 8,
      'em-la-linear-systems': 10,
      'em-la-eigen': 24,
    });
  });

  it('keeps Original Demo questions strictly separated from authentic PYQs and validated for scoring & SVG', () => {
    assert.equal(LA_DEMO_QUESTIONS.length, 5);
    const topics = new Set();
    for (const demo of LA_DEMO_QUESTIONS) {
      topics.add(demo.topicId);
      assert.equal(demo.recordKind, 'original_demo');
      assert.equal(demo.verifiedPyq, false);
      assert.equal(demo.isSample, true);
      assert.equal(demo.isDemoOverlay, true);
      assert.equal(demo.playable, true);

      const ref = demo.detailedSolution.referenceResponse;
      const ev = evaluateQuestionResponse(demo, demo.type === 'NAT' ? String(ref) : ref);
      assert.equal(ev.isCorrect, true, `Demo ${demo.id} scoring failed`);
      assert.equal(ev.score, demo.marks);
    }
    assert.equal(topics.size, 5);

    // SVG diagram + disjoint multi-range NAT demo (gate-2023-cs-q30 slot: 2 OR 4)
    const eigenDemo = LA_DEMO_QUESTIONS.find((d) => d.id === 'demo-em-la-eigen');
    assert.ok(eigenDemo?.diagram?.inlineSvg);
    assert.equal(sanitizeSvgMarkup(eigenDemo.diagram.inlineSvg).valid, true);
    assert.equal(evaluateQuestionResponse(eigenDemo, '2').isCorrect, true);
    assert.equal(evaluateQuestionResponse(eigenDemo, '4').isCorrect, true);
    assert.equal(evaluateQuestionResponse(eigenDemo, '3').isCorrect, false);
  });

  it('enforces accurate playable vs metadata counts and preserves sample-only QUESTIONS count', () => {
    const laSample = QUESTIONS.filter((q) => q.chapterId === 'em-linear-algebra');
    assert.equal(laSample.length, 15);
    const totalLa = laSample.length + LA_DEMO_QUESTIONS.length + LA_PYQ_RECORDS.length;
    assert.equal(totalLa, 74);

    const dsSource = fs.readFileSync(DATA_SERVICE_PATH, 'utf8');
    assert.ok(dsSource.includes("q.recordKind === 'pyq_metadata_only' || q.playable === false"));
    assert.ok(dsSource.includes('pyq_private_local'));
    assert.ok(dsSource.includes('getPracticeCatalog'));
    assert.ok(dsSource.includes('getPilotSummaryCounts'));
  });
});
