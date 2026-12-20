import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { describe, it } from 'node:test';
import { fileURLToPath } from 'node:url';

import { SUBJECTS } from '../src/data/subjects.js';
import { QUESTIONS } from '../src/data/questions.js';
import LA_PYQ_RECORDS from '../src/data/linearAlgebraPyqPilot.json' with { type: 'json' };
import PS_PYQ_RECORDS from '../src/data/probabilityStatsPyqPilot.json' with { type: 'json' };
import CALC_PYQ_RECORDS from '../src/data/calculusPyqPilot.json' with { type: 'json' };
import DM_PYQ_RECORDS from '../src/data/discreteMathPyqPilot.json' with { type: 'json' };
import DL_PYQ_RECORDS from '../src/data/digitalLogicPyqPilot.json' with { type: 'json' };
import LA_DEMO_QUESTIONS from '../src/data/linearAlgebraDemoQuestions.json' with { type: 'json' };
import { resolveCanonicalCatalog } from '../src/utils/contentOverlayResolver.js';
import {
  buildPracticeSessionQueue,
  computeSessionSummary,
  formatCompletionPct,
  getChapterPracticeStats,
  getSubjectChapterBreakdown,
  getSubjectPracticeStats,
  getTopicPracticeStats,
  resolveScopeTopicIds,
} from '../src/utils/practiceSession.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PRIVATE_LA = path.resolve(__dirname, '../../private-study/overlays/linear-algebra-private.json');
const PRIVATE_PS = path.resolve(__dirname, '../../private-study/overlays/probability-stats-private.json');
const PRIVATE_CALC = path.resolve(__dirname, '../../private-study/overlays/calculus-private.json');
const PRIVATE_DM = path.resolve(__dirname, '../../private-study/overlays/discrete-math-private.json');
const PRIVATE_DL = path.resolve(__dirname, '../../private-study/overlays/digital-logic-private.json');

function buildTestCatalog({ withPrivateBundles = false } = {}) {
  const sampleCatalog = QUESTIONS.map((q) => ({
    ...q,
    recordKind: 'original_practice',
    playable: true,
    difficulty: q.difficulty || (q.marks === 1 ? 'easy' : 'medium'),
  }));
  const canonical = [...LA_PYQ_RECORDS, ...PS_PYQ_RECORDS, ...CALC_PYQ_RECORDS, ...DM_PYQ_RECORDS, ...DL_PYQ_RECORDS];
  let overlays = [];
  if (withPrivateBundles) {
    for (const p of [PRIVATE_LA, PRIVATE_PS, PRIVATE_CALC, PRIVATE_DM, PRIVATE_DL]) {
      if (fs.existsSync(p)) {
        const list = JSON.parse(fs.readFileSync(p, 'utf8')).overlays || [];
        overlays.push(...list);
      }
    }
  }
  const pyqs = resolveCanonicalCatalog(canonical, overlays, {
    allowPrivateStudy: withPrivateBundles,
  }).records;

  return [...sampleCatalog, ...LA_DEMO_QUESTIONS, ...pyqs];
}

describe('Redesigned GATEOS Practice Experience — Scopes, Configuration & Session Summary', () => {
  it('computes accurate 11-subject, chapter, and topic stats keeping PYQs and Practice strictly separated', () => {
    assert.equal(SUBJECTS.length, 11);
    const publicCatalog = buildTestCatalog({ withPrivateBundles: false });
    const engMath = SUBJECTS.find((s) => s.id === 'eng-math');
    const os = SUBJECTS.find((s) => s.id === 'os');

    // In public production build mode, unresolved PYQs yield 0 playable PYQs
    const pubEmStats = getSubjectPracticeStats(engMath, publicCatalog, {});
    assert.equal(pubEmStats.pyqCount, 0);
    assert.equal(pubEmStats.pyqMetadataTotal, 320);
    assert.ok(pubEmStats.practiceCount > 0);

    // Original Practice count matches sample+demo questions without conflating PYQs
    const osStats = getSubjectPracticeStats(os, publicCatalog, {});
    assert.equal(osStats.pyqCount, 0);
    assert.equal(osStats.practiceCount, QUESTIONS.filter((q) => q.subjectId === 'os').length);

    if (fs.existsSync(PRIVATE_LA) && fs.existsSync(PRIVATE_PS) && fs.existsSync(PRIVATE_CALC) && fs.existsSync(PRIVATE_DM)) {
      const localCatalog = buildTestCatalog({ withPrivateBundles: true });
      const localEmStats = getSubjectPracticeStats(engMath, localCatalog, {});
      assert.equal(localEmStats.pyqCount, 320); // 54 LA + 55 Prob + 49 Calc + 162 DM

      const laChapter = engMath.chapters.find((c) => c.id === 'em-linear-algebra');
      const psChapter = engMath.chapters.find((c) => c.id === 'em-probability');
      const calcChapter = engMath.chapters.find((c) => c.id === 'em-calculus');
      const dmChapter = engMath.chapters.find((c) => c.id === 'em-discrete');

      assert.equal(getChapterPracticeStats(laChapter, localCatalog, {}).pyqCount, 54);
      assert.equal(getChapterPracticeStats(psChapter, localCatalog, {}).pyqCount, 55);
      assert.equal(getChapterPracticeStats(calcChapter, localCatalog, {}).pyqCount, 49);
      assert.equal(getChapterPracticeStats(dmChapter, localCatalog, {}).pyqCount, 162);
      assert.equal(getTopicPracticeStats('em-la-rank', localCatalog, {}).pyqCount, 8);
      assert.equal(getTopicPracticeStats('em-prob-bayes', localCatalog, {}).pyqCount, 32);
      assert.equal(getTopicPracticeStats('em-calc-integration', localCatalog, {}).pyqCount, 13);
      assert.equal(getTopicPracticeStats('em-dm-graphs', localCatalog, {}).pyqCount, 52);
    }
  });

  it('builds deduplicated queues across subject-wide, chapter-wise, topic-wise, and custom scopes with filters & ordering', () => {
    const usePrivate = fs.existsSync(PRIVATE_LA) && fs.existsSync(PRIVATE_PS);
    const catalog = buildTestCatalog({ withPrivateBundles: usePrivate });

    // Custom deduplication when duplicate topic IDs are supplied
    const resolvedTopics = resolveScopeTopicIds({
      subjects: SUBJECTS,
      scope: 'custom',
      subjectId: 'eng-math',
      selectedTopicIds: ['em-la-rank', 'em-la-matrices', 'em-la-rank', 'unknown-topic'],
    });
    assert.deepEqual(resolvedTopics, ['em-la-rank', 'em-la-matrices']);

    // Practice exercises across subject-wide vs chapter-wise
    const subjectPractice = buildPracticeSessionQueue({
      catalog,
      subjects: SUBJECTS,
      scope: 'subject',
      subjectId: 'eng-math',
      source: 'practice',
    });
    const laPractice = buildPracticeSessionQueue({
      catalog,
      subjects: SUBJECTS,
      scope: 'chapter',
      subjectId: 'eng-math',
      chapterId: 'em-linear-algebra',
      source: 'practice',
    });
    assert.ok(subjectPractice.length >= laPractice.length && laPractice.length > 0);

    // Status, bookmark, and ordering checks using Practice exercises
    const firstId = laPractice[0].id;
    const secondId = laPractice[1].id;
    const attempts = {
      [firstId]: { attempted: true, isCorrect: true, score: 1 },
      [secondId]: { attempted: true, isCorrect: false, score: -1 / 3 },
    };

    const incorrectOnly = buildPracticeSessionQueue({
      catalog,
      subjects: SUBJECTS,
      scope: 'chapter',
      subjectId: 'eng-math',
      chapterId: 'em-linear-algebra',
      source: 'practice',
      status: 'incorrect',
      questionAttempts: attempts,
    });
    assert.deepEqual(
      incorrectOnly.map((q) => q.id),
      [secondId]
    );

    const bookmarkedOnly = buildPracticeSessionQueue({
      catalog,
      subjects: SUBJECTS,
      scope: 'chapter',
      subjectId: 'eng-math',
      chapterId: 'em-linear-algebra',
      source: 'practice',
      status: 'bookmarked',
      bookmarks: [firstId],
    });
    assert.deepEqual(
      bookmarkedOnly.map((q) => q.id),
      [firstId]
    );

    if (usePrivate) {
      // Combined custom PYQs across Rank (8) + Bayes (32) = 40 unique PYQs
      const customPyq = buildPracticeSessionQueue({
        catalog,
        subjects: SUBJECTS,
        scope: 'custom',
        subjectId: 'eng-math',
        selectedTopicIds: ['em-la-rank', 'em-prob-bayes', 'em-la-rank'],
        source: 'pyq',
        order: 'newest',
      });
      assert.equal(customPyq.length, 40);
      assert.equal(new Set(customPyq.map((q) => q.id)).size, 40);
      for (let i = 1; i < customPyq.length; i++) {
        assert.ok(customPyq[i - 1].year >= customPyq[i].year);
      }

      // Oldest-first ordering
      const oldestPyq = buildPracticeSessionQueue({
        catalog,
        subjects: SUBJECTS,
        scope: 'topic',
        subjectId: 'eng-math',
        chapterId: 'em-probability',
        topicId: 'em-prob-bayes',
        source: 'pyq',
        order: 'oldest',
      });
      assert.equal(oldestPyq.length, 32);
      for (let i = 1; i < oldestPyq.length; i++) {
        assert.ok(oldestPyq[i - 1].year <= oldestPyq[i].year);
      }
    }
  });

  it('computes accurate session summary and topic breakdown without duplicating global achievement credit', () => {
    const q1 = { id: 'q-1', topicId: 'em-la-matrices', marks: 1, verifiedPyq: true };
    const q2 = { id: 'q-2', topicId: 'em-la-matrices', marks: 2, verifiedPyq: true };
    const q3 = { id: 'q-3', topicId: 'em-la-eigen', marks: null, verifiedPyq: false };
    const q4 = { id: 'q-4', topicId: 'em-la-eigen', marks: 2, verifiedPyq: true };

    const queue = [q1, q2, q3, q4];
    const sessionResults = {
      'q-1': { attempted: true, isCorrect: true, score: 1, solvedIndependently: true },
      'q-2': { attempted: true, isCorrect: false, score: -2 / 3, hintUsed: true, solvedIndependently: false },
      'q-3': { attempted: true, unscored: true, isCorrect: false, score: 0, solutionViewedBeforeSubmit: true },
    };

    const summary = computeSessionSummary({ queue, sessionResults, subjects: SUBJECTS });
    assert.equal(summary.total, 4);
    assert.equal(summary.attempted, 3);
    assert.equal(summary.unattempted, 1);
    assert.equal(summary.correct, 1);
    assert.equal(summary.incorrect, 1);
    assert.equal(summary.unscoredAttempted, 1);
    assert.equal(summary.solvedIndependently, 1);
    assert.equal(summary.hintAssisted, 1);
    assert.equal(summary.solutionViewedFirst, 1);
    assert.equal(summary.accuracy, 50); // 1 correct out of 2 scored attempted
    assert.ok(Math.abs(summary.marksObtained - 0.33) < 0.02);
    assert.equal(summary.maxScoredMarks, 5);
    assert.deepEqual(summary.incorrectIds, ['q-2']);
    assert.deepEqual(summary.unattemptedIds, ['q-4']);
    assert.equal(summary.chapterBreakdown.length, 1);
    assert.equal(summary.chapterBreakdown[0].chapterId, 'em-linear-algebra');
    assert.equal(summary.progressPct, 25); // 1 correctly solved out of 4 total questions
  });

  it('computes exact completion percentage (1/54 = 1.85%), chapter breakdown, and excludes unscored from accuracy', () => {
    const usePrivate = fs.existsSync(PRIVATE_LA) && fs.existsSync(PRIVATE_PS);
    if (!usePrivate) return;

    const catalog = buildTestCatalog({ withPrivateBundles: true });
    const engMath = SUBJECTS.find((s) => s.id === 'eng-math');
    const laChapter = engMath.chapters.find((c) => c.id === 'em-linear-algebra');

    // Solve exactly 1 Linear Algebra PYQ correctly -> 1 / 54 * 100 = 1.85%, even though accuracy is 100%
    const attemptsOneRight = {
      'gate-2026-cs1-q12': {
        attempted: true,
        isCorrect: true,
        score: 1,
        hintUsed: false,
        solutionViewedBeforeSubmit: false,
        solvedIndependently: true,
      },
    };
    const chOne = getChapterPracticeStats(laChapter, catalog, attemptsOneRight);
    assert.equal(chOne.pyqCount, 54);
    assert.equal(chOne.pyqSolved, 1);
    assert.equal(chOne.pyqProgressPct, 1.85);
    assert.equal(formatCompletionPct(chOne.pyqProgressPct), '1.85%');
    assert.equal(chOne.accuracyPct, 100);
    assert.notEqual(chOne.pyqProgressPct, chOne.accuracyPct);

    // Add 1 incorrect scored PYQ + 1 unscored 2007 PYQ -> solved stays 1 (1.85%), accuracy becomes 50% (unscored excluded)
    const attemptsMixed = {
      ...attemptsOneRight,
      'gate-2026-cs1-q13': { attempted: true, isCorrect: false, score: -1 / 3, hintUsed: true },
      'gate-2007-cs-q25': { attempted: true, unscored: true, isCorrect: false, score: 0 },
    };
    const breakdown = getSubjectChapterBreakdown(engMath, catalog, attemptsMixed);
    assert.equal(breakdown.length, 4); // Linear Algebra, Calculus, Probability & Statistics, Discrete Mathematics
    const laRow = breakdown.find((c) => c.chapterId === 'em-linear-algebra');
    const calcRow = breakdown.find((c) => c.chapterId === 'em-calculus');
    const dmRow = breakdown.find((c) => c.chapterId === 'em-discrete');
    assert.equal(laRow.pyqSolved, 1);
    assert.equal(laRow.pyqProgressPct, 1.85);
    assert.equal(laRow.accuracyPct, 50); // unscored excluded
    assert.equal(calcRow.pyqCount, 49);
    assert.equal(dmRow.pyqCount, 162);

    // Digital Logic chapter counts when private bundle is loaded, and remaining subjects display "Not available yet"
    const dlSubject = SUBJECTS.find((s) => s.id === 'digital-logic');
    if (fs.existsSync(PRIVATE_DL)) {
      const dlStats = getSubjectPracticeStats(dlSubject, catalog, attemptsMixed);
      assert.equal(dlStats.pyqCount, 129);
      const dlBreakdown = getSubjectChapterBreakdown(dlSubject, catalog, attemptsMixed);
      assert.deepEqual(
        dlBreakdown.map((c) => [c.chapterId, c.pyqCount]),
        [['dl-boolean', 65], ['dl-combinational', 44], ['dl-sequential', 20]]
      );
    }

    const cdSubject = SUBJECTS.find((s) => s.id === 'compiler-design');
    const cdBreakdown = getSubjectChapterBreakdown(cdSubject, catalog, attemptsMixed);
    assert.equal(cdBreakdown[0].pyqCount, 0);
    assert.equal(cdBreakdown[0].pyqProgressPct, null);
    assert.equal(formatCompletionPct(cdBreakdown[0].pyqProgressPct), 'Not available yet');

    // Verify Chapter-wise replacement & no subtopic progress bars in UI source
    const sessionSrc = fs.readFileSync(path.resolve(__dirname, '../src/pages/PracticeSessionPage.jsx'), 'utf8');
    assert.ok(sessionSrc.includes('Chapter-wise Progress'));
    assert.equal(sessionSrc.includes('Topic-wise Progress'), false);
    const subjSrc = fs.readFileSync(path.resolve(__dirname, '../src/pages/PracticeSubjectPage.jsx'), 'utf8');
    assert.ok(subjSrc.includes('Not available yet'));
  });

  it('keeps hints & solutions non-blocking, tracks assistance separately, and removes Finish Session locks', () => {
    const qeSrc = fs.readFileSync(path.resolve(__dirname, '../src/components/QuestionEngine.jsx'), 'utf8');
    assert.ok(qeSrc.includes('hintUsed'));
    assert.ok(qeSrc.includes('solutionViewedBeforeSubmit'));
    assert.ok(qeSrc.includes('solvedIndependently'));
    assert.ok(qeSrc.includes('onDraftChange'));

    const sessionSrc = fs.readFileSync(path.resolve(__dirname, '../src/pages/PracticeSessionPage.jsx'), 'utf8');
    assert.equal(sessionSrc.includes('Finish Session'), false);
    assert.ok(sessionSrc.includes('hasNext={activeIndex < queue.length - 1}'));
    assert.ok(sessionSrc.includes('writePracticeResume'));
    assert.ok(sessionSrc.includes('Progress Overview'));
  });

  it('routes Practice landing page to PracticeSubjectsPage and exposes Advanced Explorer cleanly', () => {
    const appSrc = fs.readFileSync(path.resolve(__dirname, '../src/App.jsx'), 'utf8');
    assert.ok(appSrc.includes('PracticeSubjectsPage'));
    assert.ok(appSrc.includes('/practice/explorer'));
    assert.ok(appSrc.includes('/practice/:subjectId'));
    assert.ok(appSrc.includes('/practice/:subjectId/session'));
  });
});
