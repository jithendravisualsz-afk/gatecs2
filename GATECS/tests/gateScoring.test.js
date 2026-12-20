import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import {
  evaluateQuestionResponse,
  evaluatePaperResponses,
  formatCorrectAnswer,
  formatScore,
  getHistoricalScoringRule,
  isMarksToAll,
  isOptionCorrect,
  validateNatInput,
} from '../src/utils/gateScoring.js';
import { QUESTIONS } from '../src/data/questions.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '../..');
const CANONICAL_PATH = path.join(ROOT, 'gate-collection/metadata/canonical-2007-2026.json');
const VALIDATION_PATH = path.join(ROOT, 'gate-collection/reports/master-2007-2026-validation.json');

const canonical = JSON.parse(fs.readFileSync(CANONICAL_PATH, 'utf8'));
const validation = JSON.parse(fs.readFileSync(VALIDATION_PATH, 'utf8'));
const canonicalById = new Map(canonical.map((r) => [r.id, r]));

const UNSUPPORTED_CASES = validation.scoringValidation.unsupportedScoringCases;
const UNSUPPORTED_IDS = new Set(UNSUPPORTED_CASES.map((c) => c.id));
const KEYED_RECORDS = canonical.filter((r) => r.type !== null);
const PREVIOUSLY_SUPPORTED_RECORDS = KEYED_RECORDS.filter((r) => !UNSUPPORTED_IDS.has(r.id));
const UNKEYED_RECORDS = canonical.filter((r) => r.type === null);

function expectedPositiveNatInputs(record) {
  const ranges = record.official?.answerRule?.ranges;
  if (Array.isArray(ranges) && ranges.length > 0) {
    return ranges.flatMap(([lo, hi]) => [Number(lo), (Number(lo) + Number(hi)) / 2, Number(hi)]);
  }
  return [record.minAnswer, record.correctAnswer, record.maxAnswer].filter((n) => typeof n === 'number');
}

describe('GATEOS Scoring Engine — 17 Previously Unsupported Official Cases', () => {
  it('loads all 1,985 canonical records and identifies the exact 17 cases', () => {
    assert.equal(canonical.length, 1985);
    assert.equal(UNSUPPORTED_CASES.length, 17);
    assert.equal(PREVIOUSLY_SUPPORTED_RECORDS.length, 1608);
    assert.equal(UNKEYED_RECORDS.length, 360);
  });

  it('supports all 10 Marks to All (MTA) questions regardless of attempt', () => {
    const mtaIds = UNSUPPORTED_CASES.filter((c) => c.kind === 'marks_to_all').map((c) => c.id);
    assert.equal(mtaIds.length, 10);

    for (const id of mtaIds) {
      const q = canonicalById.get(id);
      assert.ok(q, `Missing ${id}`);
      assert.equal(isMarksToAll(q), true);
      assert.equal(formatCorrectAnswer(q), 'Marks to All (MTA)');

      const evEmpty = evaluateQuestionResponse(q, '');
      assert.equal(evEmpty.attempted, false);
      assert.equal(evEmpty.isCorrect, true);
      assert.equal(evEmpty.marksToAll, true);
      assert.equal(evEmpty.score, q.marks);

      for (const opt of ['A', 'B', 'C', 'D']) {
        const ev = evaluateQuestionResponse(q, opt);
        assert.equal(ev.attempted, true);
        assert.equal(ev.isCorrect, true);
        assert.equal(ev.marksToAll, true);
        assert.equal(ev.score, q.marks);
        assert.equal(isOptionCorrect(q, opt), false);
      }
    }
  });

  it('supports multiple accepted MCQ alternatives (2021 CS1 Q9 and 2019 CS Q22)', () => {
    const mcqIds = ['gate-2021-cs1-q09', 'gate-2019-cs-q22'];
    for (const id of mcqIds) {
      const q = canonicalById.get(id);
      assert.ok(q);
      assert.equal(formatCorrectAnswer(q), 'C or D');
      assert.equal(isOptionCorrect(q, 'C'), true);
      assert.equal(isOptionCorrect(q, 'D'), true);
      assert.equal(isOptionCorrect(q, 'A'), false);
      assert.equal(isOptionCorrect(q, 'B'), false);

      for (const rightOpt of ['C', 'D']) {
        const ev = evaluateQuestionResponse(q, rightOpt);
        assert.equal(ev.isCorrect, true);
        assert.equal(ev.score, q.marks);
      }

      for (const wrongOpt of ['A', 'B']) {
        const ev = evaluateQuestionResponse(q, wrongOpt);
        assert.equal(ev.isCorrect, false);
        assert.ok(Math.abs(ev.score - -(q.marks / 3)) < 1e-9);
      }

      const evUnattempted = evaluateQuestionResponse(q, '');
      assert.equal(evUnattempted.attempted, false);
      assert.equal(evUnattempted.score, 0);
    }
  });

  it('supports multiple accepted MSQ answer sets (2023 CS Q27: A, C, D or C, D)', () => {
    const q = canonicalById.get('gate-2023-cs-q27');
    assert.ok(q);
    assert.equal(formatCorrectAnswer(q), 'A, C, D or C, D');

    for (const validSet of [['A', 'C', 'D'], ['D', 'C', 'A'], ['C', 'D'], ['D', 'C']]) {
      const ev = evaluateQuestionResponse(q, validSet);
      assert.equal(ev.attempted, true);
      assert.equal(ev.isCorrect, true);
      assert.equal(ev.score, q.marks);
    }

    for (const invalidSet of [['A'], ['C'], ['A', 'C'], ['A', 'B', 'C', 'D'], ['B', 'C', 'D']]) {
      const ev = evaluateQuestionResponse(q, invalidSet);
      assert.equal(ev.attempted, true);
      assert.equal(ev.isCorrect, false);
      assert.equal(ev.score, 0);
    }

    const evEmpty = evaluateQuestionResponse(q, []);
    assert.equal(evEmpty.attempted, false);
    assert.equal(evEmpty.score, 0);
  });

  it('supports all 4 multiple disjoint NAT ranges and rejects values inside gaps', () => {
    const natExpectations = [
      {
        id: 'gate-2023-cs-q30',
        valid: ['2', '4', '2.0', '4.0'],
        invalidGapOrOutside: ['1', '1.99', '2.01', '3', '3.99', '4.01', '5'],
      },
      {
        id: 'gate-2021-cs1-q33',
        valid: ['205', '819', '819.5', '820'],
        invalidGapOrOutside: ['204.99', '205.01', '500', '818.99', '820.01'],
      },
      {
        id: 'gate-2020-cs-q31',
        valid: ['13.3', '13.5'],
        invalidGapOrOutside: ['13.29', '13.31', '13.4', '13.49', '13.51'],
      },
      {
        id: 'gate-2019-cs-q52',
        valid: ['3.7', '3.75', '3.8', '4.0', '4.05', '4.1'],
        invalidGapOrOutside: ['3.69', '3.81', '3.9', '3.99', '4.11'],
      },
    ];

    for (const item of natExpectations) {
      const q = canonicalById.get(item.id);
      assert.ok(q);
      assert.ok(formatCorrectAnswer(q).includes('OR'));

      for (const val of item.valid) {
        const ev = evaluateQuestionResponse(q, val);
        assert.equal(ev.attempted, true, `${item.id} value ${val}`);
        assert.equal(ev.isCorrect, true, `${item.id} value ${val}`);
        assert.equal(ev.score, q.marks, `${item.id} value ${val}`);
      }

      for (const bad of item.invalidGapOrOutside) {
        const ev = evaluateQuestionResponse(q, bad);
        assert.equal(ev.attempted, true, `${item.id} bad ${bad}`);
        assert.equal(ev.isCorrect, false, `${item.id} bad ${bad}`);
        assert.equal(ev.score, 0, `${item.id} bad ${bad}`);
      }
    }
  });
});

describe('GATEOS Scoring Engine — Historical Scoring Rules (2007–2026)', () => {
  it('enforces 2012 and 2013 linked-answer pair rules on real canonical records', () => {
    for (const year of [2012, 2013]) {
      for (const [firstNo, secondNo] of [[52, 53], [54, 55]]) {
        const q1 = canonicalById.get(`gate-${year}-cs-q${firstNo}`);
        const q2 = canonicalById.get(`gate-${year}-cs-q${secondNo}`);
        assert.ok(q1 && q2);

        const r1 = getHistoricalScoringRule(q1);
        const r2 = getHistoricalScoringRule(q2);
        assert.equal(r1.requiresPrerequisiteCorrect, false);
        assert.ok(Math.abs(r1.wrongPenalty - 2 / 3) < 1e-9);
        assert.equal(r2.requiresPrerequisiteCorrect, true);
        assert.equal(r2.linkedToOfficialNumber, firstNo);
        assert.equal(r2.wrongPenalty, 0);

        const wrongChoice2 = ['A', 'B', 'C', 'D'].find((c) => c !== q2.correctAnswer);
        const evWrong2 = evaluateQuestionResponse(q2, wrongChoice2);
        assert.equal(evWrong2.isCorrect, false);
        assert.equal(evWrong2.score, 0, `${year} Q${secondNo} wrong answer carries 0 negative marks`);

        const wrongChoice1 = ['A', 'B', 'C', 'D'].find((c) => c !== q1.correctAnswer);

        // Pair: q1 wrong + q2 matches key => q2 not evaluated (0 marks), total -2/3
        const failPair = evaluatePaperResponses([q1, q2], {
          [q1.id]: wrongChoice1,
          [q2.id]: q2.correctAnswer,
        });
        assert.equal(failPair.resultsById[q2.id].evaluated, false);
        assert.equal(failPair.resultsById[q2.id].skippedByLinkedRule, true);
        assert.equal(failPair.resultsById[q2.id].score, 0);
        assert.ok(Math.abs(failPair.totalScore - -(2 / 3)) < 1e-9);

        // Pair: q1 unattempted + q2 matches key => q2 not evaluated (0 marks)
        const skipPair = evaluatePaperResponses([q1, q2], {
          [q2.id]: q2.correctAnswer,
        });
        assert.equal(skipPair.resultsById[q2.id].skippedByLinkedRule, true);
        assert.equal(skipPair.totalScore, 0);

        // Pair: q1 right + q2 wrong => +2 + 0 = +2
        const halfPair = evaluatePaperResponses([q1, q2], {
          [q1.id]: q1.correctAnswer,
          [q2.id]: wrongChoice2,
        });
        assert.equal(halfPair.totalScore, 2);

        // Pair: q1 right + q2 right => +2 + 2 = +4
        const fullPair = evaluatePaperResponses([q1, q2], {
          [q1.id]: q1.correctAnswer,
          [q2.id]: q2.correctAnswer,
        });
        assert.equal(fullPair.totalScore, 4);
      }

      // Common data questions (Q48–Q51) still carry standard -2/3 penalty when wrong
      for (const commonNo of [48, 49, 50, 51]) {
        const q = canonicalById.get(`gate-${year}-cs-q${commonNo}`);
        const wrong = ['A', 'B', 'C', 'D'].find((c) => c !== q.correctAnswer);
        const ev = evaluateQuestionResponse(q, wrong);
        assert.ok(Math.abs(ev.score - -(2 / 3)) < 1e-9);
      }
    }
  });

  it('enforces 2007, 2008, 2009, 2010–2011 cover-page historical marking schemes', () => {
    // 2007: -0.25 (1m), -0.5 (2m std), 0 penalty on Q77/79/81/83/85 (independent per 2007 instructions)
    const y07_1m = { id: 'y07-q1', year: 2007, type: 'MCQ', marks: 1, official: { officialNumber: 1 }, correctAnswer: 'A' };
    const y07_2m = { id: 'y07-q76', year: 2007, type: 'MCQ', marks: 2, official: { officialNumber: 76 }, correctAnswer: 'B' };
    const y07_2m_follow = { id: 'y07-q77', year: 2007, type: 'MCQ', marks: 2, official: { officialNumber: 77 }, correctAnswer: 'C' };
    assert.equal(evaluateQuestionResponse(y07_1m, 'D').score, -0.25);
    assert.equal(evaluateQuestionResponse(y07_2m, 'D').score, -0.5);
    assert.equal(evaluateQuestionResponse(y07_2m_follow, 'D').score, 0);
    assert.equal(
      evaluatePaperResponses([y07_2m, y07_2m_follow], { 'y07-q76': 'D', 'y07-q77': 'C' }).totalScore,
      1.5
    );

    // 2008: -0.25 / -0.5 + dependent linked pairs (76->77, ..., 84->85)
    const y08_1m = { id: 'y08-q10', year: 2008, type: 'MCQ', marks: 1, official: { officialNumber: 10 }, correctAnswer: 'A' };
    const y08_76 = { id: 'y08-q76', year: 2008, type: 'MCQ', marks: 2, official: { officialNumber: 76 }, correctAnswer: 'B' };
    const y08_77 = { id: 'y08-q77', year: 2008, type: 'MCQ', marks: 2, official: { officialNumber: 77 }, correctAnswer: 'C' };
    assert.equal(evaluateQuestionResponse(y08_1m, 'B').score, -0.25);
    assert.equal(evaluateQuestionResponse(y08_76, 'A').score, -0.5);
    assert.equal(evaluateQuestionResponse(y08_77, 'A').score, 0);
    const y08Fail = evaluatePaperResponses([y08_76, y08_77], { 'y08-q76': 'A', 'y08-q77': 'C' });
    assert.equal(y08Fail.resultsById['y08-q77'].skippedByLinkedRule, true);
    assert.equal(y08Fail.totalScore, -0.5);

    // 2009: 1/3 penalty + linked pairs (57->58, 59->60)
    const y09_57 = { id: 'y09-q57', year: 2009, type: 'MCQ', marks: 2, official: { officialNumber: 57 }, correctAnswer: 'A' };
    const y09_58 = { id: 'y09-q58', year: 2009, type: 'MCQ', marks: 2, official: { officialNumber: 58 }, correctAnswer: 'D' };
    assert.ok(Math.abs(evaluateQuestionResponse(y09_57, 'B').score - -(2 / 3)) < 1e-9);
    assert.equal(evaluateQuestionResponse(y09_58, 'B').score, 0);
    assert.equal(
      evaluatePaperResponses([y09_57, y09_58], { 'y09-q57': 'A', 'y09-q58': 'D' }).totalScore,
      4
    );

    // 2010–2011: 1/3 penalty + linked pairs (52->53, 54->55)
    for (const yr of [2010, 2011]) {
      const q52 = { id: `y${yr}-52`, year: yr, type: 'MCQ', marks: 2, official: { officialNumber: 52 }, correctAnswer: 'A' };
      const q53 = { id: `y${yr}-53`, year: yr, type: 'MCQ', marks: 2, official: { officialNumber: 53 }, correctAnswer: 'B' };
      assert.equal(evaluateQuestionResponse(q53, 'C').score, 0);
      assert.equal(
        evaluatePaperResponses([q52, q53], { [q52.id]: 'D', [q53.id]: 'B' }).resultsById[q53.id].skippedByLinkedRule,
        true
      );
    }
  });
});

describe('GATEOS Scoring Engine — Full 1,608 Record Regression & Safety Guarantees', () => {
  it('regression-tests all 1,608 previously supported canonical records without regressions', () => {
    let passed = 0;

    for (const q of PREVIOUSLY_SUPPORTED_RECORDS) {
      const rightResp = q.type === 'NAT' ? String(q.correctAnswer) : q.correctAnswer;
      const evRight = evaluateQuestionResponse(q, rightResp);
      assert.equal(evRight.isCorrect, true, `Expected correct for ${q.id}`);
      assert.equal(evRight.score, q.marks, `Expected +marks for ${q.id}`);
      assert.ok(formatCorrectAnswer(q).length > 0, `Expected non-empty answer display for ${q.id}`);

      if (q.type === 'NAT') {
        for (const v of expectedPositiveNatInputs(q)) {
          assert.equal(evaluateQuestionResponse(q, String(v)).isCorrect, true, `${q.id} inside ${v}`);
        }
        assert.equal(
          evaluateQuestionResponse(q, String(Number(q.minAnswer) - 0.01)).isCorrect,
          false,
          `${q.id} below min`
        );
        assert.equal(
          evaluateQuestionResponse(q, String(Number(q.maxAnswer) + 0.01)).isCorrect,
          false,
          `${q.id} above max`
        );
      } else if (q.type === 'MCQ') {
        const wrongChoice = ['A', 'B', 'C', 'D'].find((c) => c !== q.correctAnswer);
        const evWrong = evaluateQuestionResponse(q, wrongChoice);
        const expectedPenalty = getHistoricalScoringRule(q).wrongPenalty;
        assert.equal(evWrong.isCorrect, false, `${q.id} wrong MCQ`);
        assert.ok(Math.abs(evWrong.score - (expectedPenalty > 0 ? -expectedPenalty : 0)) < 1e-9, `${q.id} wrong score`);
      } else if (q.type === 'MSQ') {
        const incomplete = q.correctAnswer.length > 1 ? q.correctAnswer.slice(0, 1) : ['A', 'B', 'C', 'D'];
        const evWrong = evaluateQuestionResponse(q, incomplete);
        assert.equal(evWrong.isCorrect, false, `${q.id} incomplete MSQ`);
        assert.equal(evWrong.score, 0, `${q.id} zero partial/negative MSQ`);
      }

      passed++;
    }

    assert.equal(passed, 1608);
  });

  it('safely marks all 360 unkeyed 2007–2011 records as unscored with 0 marks', () => {
    for (const q of UNKEYED_RECORDS) {
      const ev = evaluateQuestionResponse(q, 'A');
      assert.equal(ev.unscored, true);
      assert.equal(ev.isCorrect, false);
      assert.equal(ev.score, 0);
      assert.equal(formatCorrectAnswer(q), '');
    }
  });

  it('keeps public practice QUESTIONS strictly sample-only (verifiedPyq: false) and passing scoring', () => {
    assert.ok(QUESTIONS.length > 0);
    for (const q of QUESTIONS) {
      assert.equal(q.verifiedPyq, false, `${q.id} must remain unverified sample`);
      assert.equal(q.isSample, true, `${q.id} must remain isSample`);
      const resp = q.type === 'NAT' ? String(q.correctAnswer) : q.correctAnswer;
      const ev = evaluateQuestionResponse(q, resp);
      assert.equal(ev.isCorrect, true);
      assert.equal(ev.score, q.marks);
    }
  });

  it('validates NAT input and score formatting helpers', () => {
    assert.equal(validateNatInput('').valid, false);
    assert.equal(validateNatInput('abc').valid, false);
    assert.deepEqual(validateNatInput(' -3.5 '), { valid: true, value: -3.5, error: null });
    assert.equal(formatScore(2), '+2');
    assert.equal(formatScore(-2 / 3), '-0.67');
    assert.equal(formatScore(0), '0');
  });

  it('accepts exact IEEE 754 float tolerance boundaries on NAT questions', () => {
    const qGa1 = QUESTIONS.find((q) => q.id === 'q-ga-1');
    assert.ok(qGa1);
    assert.equal(evaluateQuestionResponse(qGa1, '1').isCorrect, true);
    assert.equal(evaluateQuestionResponse(qGa1, '0.99').isCorrect, true);
    assert.equal(evaluateQuestionResponse(qGa1, '1.01').isCorrect, true);
    assert.equal(evaluateQuestionResponse(qGa1, '0.989').isCorrect, false);
    assert.equal(evaluateQuestionResponse(qGa1, '1.011').isCorrect, false);
  });

  it('checks all accepted option sets in isOptionCorrect for multi-set MSQs', () => {
    const q = {
      id: 'test-multiset-msq',
      type: 'MSQ',
      marks: 2,
      official: {
        answerRule: {
          kind: 'accepted_choices',
          alternatives: [['A', 'B'], ['C', 'D']],
        },
      },
    };
    assert.equal(isOptionCorrect(q, 'A'), true);
    assert.equal(isOptionCorrect(q, 'B'), true);
    assert.equal(isOptionCorrect(q, 'C'), true);
    assert.equal(isOptionCorrect(q, 'D'), true);
    assert.equal(evaluateQuestionResponse(q, ['A', 'B']).isCorrect, true);
    assert.equal(evaluateQuestionResponse(q, ['C', 'D']).isCorrect, true);
    assert.equal(evaluateQuestionResponse(q, ['A', 'C']).isCorrect, false);
  });

  it('formats exact single-point NAT answers concisely and keeps unkeyed records unscored', () => {
    const qExact = QUESTIONS.find((q) => q.id === 'q-em-la-2');
    assert.equal(formatCorrectAnswer(qExact), '128');

    const unkeyed = canonicalById.get('gate-2010-cs-q29');
    assert.ok(unkeyed);
    const ev = evaluateQuestionResponse(unkeyed, 'D');
    assert.equal(ev.unscored, true);
    assert.equal(ev.isCorrect, false);
    assert.equal(ev.score, 0);
    assert.equal(isOptionCorrect(unkeyed, 'D'), false);
    assert.equal(formatCorrectAnswer(unkeyed), '');
  });
});
