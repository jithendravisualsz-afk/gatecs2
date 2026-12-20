/**
 * Pure deterministic helpers for GATEOS Practice landing stats, scope selection,
 * queue building, deduplication, ordering, and session completion summaries.
 * Strictly separates authentic PYQs from Original Practice / Demo exercises.
 */

export function isCanonicalPyq(q) {
  return (
    q?.recordKind === 'pyq_metadata_only' ||
    q?.recordKind === 'pyq_interactive' ||
    q?.recordKind === 'pyq_private_local'
  );
}

export function isPlayablePyq(q) {
  return (
    q?.playable === true &&
    (q?.recordKind === 'pyq_interactive' || q?.recordKind === 'pyq_private_local')
  );
}

export function isOriginalPracticeQuestion(q) {
  return (
    q?.playable !== false &&
    (q?.recordKind === 'original_practice' || q?.recordKind === 'original_demo' || !isCanonicalPyq(q))
  );
}

export function isQuestionCorrectlySolved(attempt) {
  return Boolean(attempt?.attempted && !attempt?.unscored && attempt?.isCorrect);
}

export function isQuestionSolved(attempt) {
  return isQuestionCorrectlySolved(attempt);
}

export function computeCompletionPct(solved, total) {
  if (!total || total <= 0) return null;
  return Math.round((solved / total) * 10000) / 100;
}

export function formatCompletionPct(pct) {
  if (pct === null || pct === undefined) return 'Not available yet';
  return Number.isInteger(pct) ? `${pct}%` : `${pct.toFixed(2).replace(/\.?0+$/, '')}%`;
}

function getDiffLabel(q) {
  const raw = typeof q?.difficulty === 'string' ? q.difficulty : q?.difficulty?.level;
  return raw ? String(raw).toLowerCase() : '';
}

function isIndependentCorrect(attempt) {
  return (
    isQuestionCorrectlySolved(attempt) &&
    !attempt?.hintUsed &&
    !attempt?.solutionViewedBeforeSubmit &&
    attempt?.solvedIndependently !== false
  );
}

function summarizeBucket(items, questionAttempts = {}) {
  const uniqueItems = [];
  const seen = new Set();
  for (const q of items) {
    if (q?.id && !seen.has(q.id)) {
      seen.add(q.id);
      uniqueItems.push(q);
    }
  }

  const pyqPlayable = uniqueItems.filter(isPlayablePyq);
  const pyqMetadataTotal = uniqueItems.filter(isCanonicalPyq).length;
  const practiceItems = uniqueItems.filter(isOriginalPracticeQuestion);

  const allPlayable = [...pyqPlayable, ...practiceItems];
  const solvedTotal = allPlayable.filter((q) => isQuestionCorrectlySolved(questionAttempts[q.id])).length;
  const pyqSolved = pyqPlayable.filter((q) => isQuestionCorrectlySolved(questionAttempts[q.id])).length;
  const practiceSolved = practiceItems.filter((q) => isQuestionCorrectlySolved(questionAttempts[q.id])).length;

  const pyqIndependentSolved = pyqPlayable.filter((q) => isIndependentCorrect(questionAttempts[q.id])).length;
  const pyqHintAssisted = pyqPlayable.filter(
    (q) => Boolean(questionAttempts[q.id]?.attempted && questionAttempts[q.id]?.hintUsed)
  ).length;
  const practiceIndependentSolved = practiceItems.filter((q) => isIndependentCorrect(questionAttempts[q.id])).length;
  const practiceHintAssisted = practiceItems.filter(
    (q) => Boolean(questionAttempts[q.id]?.attempted && questionAttempts[q.id]?.hintUsed)
  ).length;

  const scoredAttemptedItems = allPlayable.filter(
    (q) => questionAttempts[q.id]?.attempted && !questionAttempts[q.id]?.unscored
  );
  const scoredCorrect = scoredAttemptedItems.filter((q) => questionAttempts[q.id]?.isCorrect).length;
  const scoredIncorrect = scoredAttemptedItems.length - scoredCorrect;
  const unscoredAttempted = allPlayable.filter(
    (q) => questionAttempts[q.id]?.attempted && questionAttempts[q.id]?.unscored
  ).length;
  const accuracyPct =
    scoredAttemptedItems.length > 0
      ? Math.round((scoredCorrect / scoredAttemptedItems.length) * 10000) / 100
      : null;

  return {
    pyqCount: pyqPlayable.length,
    pyqMetadataTotal,
    pyqSolved,
    pyqIndependentSolved,
    pyqHintAssisted,
    pyqProgressPct: computeCompletionPct(pyqSolved, pyqPlayable.length),
    practiceCount: practiceItems.length,
    practiceSolved,
    practiceIndependentSolved,
    practiceHintAssisted,
    practiceProgressPct: computeCompletionPct(practiceSolved, practiceItems.length),
    totalPlayable: allPlayable.length,
    solvedTotal,
    independentSolvedTotal: pyqIndependentSolved + practiceIndependentSolved,
    hintAssistedTotal: pyqHintAssisted + practiceHintAssisted,
    scoredAttempted: scoredAttemptedItems.length,
    scoredCorrect,
    scoredIncorrect,
    unscoredAttempted,
    accuracyPct,
    progressPct: computeCompletionPct(solvedTotal, allPlayable.length),
  };
}

export function getSubjectChapterBreakdown(subject, catalog = [], questionAttempts = {}) {
  if (!subject) return [];
  return (subject.chapters || []).map((chapter) => ({
    chapterId: chapter.id,
    chapterTitle: chapter.title,
    ...getChapterPracticeStats(chapter, catalog, questionAttempts),
  }));
}

export function getSubjectPracticeStats(subject, catalog = [], questionAttempts = {}) {
  if (!subject) return summarizeBucket([], questionAttempts);
  const items = catalog.filter((q) => q.subjectId === subject.id);
  return summarizeBucket(items, questionAttempts);
}

export function getChapterPracticeStats(chapter, catalog = [], questionAttempts = {}) {
  if (!chapter) return summarizeBucket([], questionAttempts);
  const topicIds = new Set((chapter.topics || []).map((t) => t.id));
  const items = catalog.filter((q) => q.chapterId === chapter.id || topicIds.has(q.topicId));
  return summarizeBucket(items, questionAttempts);
}

export function getTopicPracticeStats(topicId, catalog = [], questionAttempts = {}) {
  if (!topicId) return summarizeBucket([], questionAttempts);
  const items = catalog.filter((q) => q.topicId === topicId);
  return summarizeBucket(items, questionAttempts);
}

function mulberry32(seed) {
  let t = seed >>> 0;
  return function rand() {
    t += 0x6d2b79f5;
    let x = Math.imul(t ^ (t >>> 15), 1 | t);
    x ^= x + Math.imul(x ^ (x >>> 7), 61 | x);
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * Resolves the deduplicated list of topic IDs covered by the selected practice scope.
 */
export function resolveScopeTopicIds({
  subjects = [],
  scope = 'subject',
  subjectId = '',
  chapterId = '',
  topicId = '',
  selectedTopicIds = [],
}) {
  const subject = subjects.find((s) => s.id === subjectId) || null;
  if (!subject) return [];

  const allSubjectTopics = subject.chapters.flatMap((c) => c.topics.map((t) => t.id));

  if (scope === 'topic' && topicId) {
    return allSubjectTopics.includes(topicId) ? [topicId] : [];
  }
  if (scope === 'chapter' && chapterId) {
    const ch = subject.chapters.find((c) => c.id === chapterId);
    return ch ? ch.topics.map((t) => t.id) : [];
  }
  if (scope === 'custom') {
    const allowed = new Set(allSubjectTopics);
    const seen = new Set();
    const out = [];
    for (const id of selectedTopicIds) {
      if (allowed.has(id) && !seen.has(id)) {
        seen.add(id);
        out.push(id);
      }
    }
    return out;
  }

  return allSubjectTopics;
}

/**
 * Builds the ordered, deduplicated question list for a practice session.
 */
export function buildPracticeSessionQueue({
  catalog = [],
  subjects = [],
  scope = 'subject',
  subjectId = '',
  chapterId = '',
  topicId = '',
  selectedTopicIds = [],
  source = 'pyq', // 'pyq' | 'practice'
  status = 'all', // 'all' | 'unsolved' | 'incorrect' | 'bookmarked'
  order = 'newest', // 'newest' | 'oldest' | 'random' | 'topic'
  seed = 1,
  year = '',
  difficulty = '',
  marks = '',
  type = '',
  explicitIds = null,
  questionAttempts = {},
  bookmarks = [],
}) {
  const scopeTopics = resolveScopeTopicIds({
    subjects,
    scope,
    subjectId,
    chapterId,
    topicId,
    selectedTopicIds,
  });
  const topicOrderIndex = new Map(scopeTopics.map((tid, idx) => [tid, idx]));
  const topicSet = new Set(scopeTopics);
  const bookmarkSet = new Set(bookmarks || []);
  const explicitSet = Array.isArray(explicitIds) && explicitIds.length > 0 ? new Set(explicitIds) : null;

  // 1. Filter by source, scope, playable guard, and deduplicate by canonical id
  const deduped = [];
  const seenIds = new Set();

  for (const q of catalog) {
    if (!q || !q.id || seenIds.has(q.id)) continue;
    if (subjectId && q.subjectId !== subjectId) continue;

    // Scope match: match topicId when topics exist, or chapter/subject match
    const inTopicScope = topicSet.has(q.topicId);
    const inChapterFallback = scope === 'chapter' && chapterId && q.chapterId === chapterId;
    const inSubjectFallback = scope === 'subject' && subjectId && q.subjectId === subjectId;
    if (!inTopicScope && !inChapterFallback && !inSubjectFallback) continue;

    if (source === 'pyq') {
      if (!isPlayablePyq(q)) continue;
    } else if (source === 'practice') {
      if (!isOriginalPracticeQuestion(q)) continue;
    } else {
      if (q.playable === false) continue;
    }

    if (explicitSet && !explicitSet.has(q.id)) continue;

    seenIds.add(q.id);
    deduped.push(q);
  }

  // 2. Apply status + optional advanced filters
  const filtered = deduped.filter((q) => {
    const att = questionAttempts[q.id];
    const solved = isQuestionSolved(att);
    const incorrect = Boolean(att?.attempted && !att?.unscored && !att?.isCorrect);

    if (status === 'unsolved' && solved) return false;
    if (status === 'incorrect' && !incorrect) return false;
    if (status === 'bookmarked' && !bookmarkSet.has(q.id)) return false;

    if (year && Number(q.year) !== Number(year)) return false;
    if (difficulty && getDiffLabel(q) !== String(difficulty).toLowerCase()) return false;
    const qMarks = q.marks ?? q.official?.declaredMarks;
    if (marks && Number(qMarks) !== Number(marks)) return false;
    const qType = q.type || q.official?.declaredType;
    if (type && qType !== type) return false;

    return true;
  });

  // 3. Deterministic ordering
  const sorted = [...filtered];
  if (order === 'oldest') {
    sorted.sort((a, b) => {
      const ya = Number(a.year || 0);
      const yb = Number(b.year || 0);
      if (ya !== yb) return ya - yb;
      return String(a.id).localeCompare(String(b.id));
    });
  } else if (order === 'topic') {
    sorted.sort((a, b) => {
      const ta = topicOrderIndex.has(a.topicId) ? topicOrderIndex.get(a.topicId) : 9999;
      const tb = topicOrderIndex.has(b.topicId) ? topicOrderIndex.get(b.topicId) : 9999;
      if (ta !== tb) return ta - tb;
      const yb = Number(b.year || 0);
      const ya = Number(a.year || 0);
      if (yb !== ya) return yb - ya;
      return String(a.id).localeCompare(String(b.id));
    });
  } else if (order === 'random') {
    const rng = mulberry32(Number(seed) || 1);
    for (let i = sorted.length - 1; i > 0; i--) {
      const j = Math.floor(rng() * (i + 1));
      [sorted[i], sorted[j]] = [sorted[j], sorted[i]];
    }
  } else {
    // 'newest' (default)
    sorted.sort((a, b) => {
      const ya = Number(a.year || 0);
      const yb = Number(b.year || 0);
      if (yb !== ya) return yb - ya;
      return String(a.id).localeCompare(String(b.id));
    });
  }

  return sorted;
}

/**
 * Computes accurate session / practice summary statistics excluding unscored
 * questions from accuracy, separating PYQ vs Practice, and breaking down by chapter.
 */
export function computeSessionSummary({ queue = [], sessionResults = {}, subjects = [] }) {
  const chapterMetaByTopic = new Map();
  const chapterMetaById = new Map();
  for (const s of subjects) {
    for (const c of s.chapters || []) {
      chapterMetaById.set(c.id, { chapterId: c.id, chapterTitle: c.title });
      for (const t of c.topics || []) {
        chapterMetaByTopic.set(t.id, { chapterId: c.id, chapterTitle: c.title });
      }
    }
  }

  let attempted = 0;
  let unattempted = 0;
  let correct = 0;
  let incorrect = 0;
  let unscoredAttempted = 0;
  let solvedIndependently = 0;
  let hintAssisted = 0;
  let solutionViewedFirst = 0;
  let marksObtained = 0;
  let maxScoredMarks = 0;
  let scoredSupportedCount = 0;

  const incorrectIds = [];
  const unattemptedIds = [];
  const chapterMap = new Map();

  for (const q of queue) {
    const chInfo =
      chapterMetaById.get(q.chapterId) ||
      chapterMetaByTopic.get(q.topicId) || { chapterId: q.chapterId || 'general', chapterTitle: q.chapterId || 'General' };

    if (!chapterMap.has(chInfo.chapterId)) {
      chapterMap.set(chInfo.chapterId, {
        chapterId: chInfo.chapterId,
        chapterTitle: chInfo.chapterTitle,
        total: 0,
        attempted: 0,
        correct: 0,
        incorrect: 0,
        unscored: 0,
        solvedIndependently: 0,
        hintAssisted: 0,
      });
    }
    const cb = chapterMap.get(chInfo.chapterId);
    cb.total++;

    const res = sessionResults[q.id];
    const qHasKey = q.verifiedPyq !== false && typeof q.marks === 'number';
    if (qHasKey) {
      scoredSupportedCount++;
      maxScoredMarks += q.marks;
    }

    if (res?.attempted) {
      attempted++;
      cb.attempted++;
      if (res.hintUsed) {
        hintAssisted++;
        cb.hintAssisted++;
      }
      if (res.solutionViewedBeforeSubmit) {
        solutionViewedFirst++;
      }
      if (res.unscored) {
        unscoredAttempted++;
        cb.unscored++;
      } else if (res.isCorrect) {
        correct++;
        cb.correct++;
        if (!res.hintUsed && !res.solutionViewedBeforeSubmit && res.solvedIndependently !== false) {
          solvedIndependently++;
          cb.solvedIndependently++;
        }
        marksObtained += typeof res.score === 'number' ? res.score : 0;
      } else {
        incorrect++;
        cb.incorrect++;
        incorrectIds.push(q.id);
        marksObtained += typeof res.score === 'number' ? res.score : 0;
      }
    } else {
      unattempted++;
      unattemptedIds.push(q.id);
    }
  }

  const scoredAttempted = correct + incorrect;
  const accuracy = scoredAttempted > 0 ? Math.round((correct / scoredAttempted) * 10000) / 100 : null;
  const progressPct = computeCompletionPct(correct, queue.length);

  const chapterBreakdown = Array.from(chapterMap.values()).map((cb) => {
    const denom = cb.correct + cb.incorrect;
    return {
      ...cb,
      progressPct: computeCompletionPct(cb.correct, cb.total),
      accuracyPct: denom > 0 ? Math.round((cb.correct / denom) * 10000) / 100 : null,
    };
  });

  return {
    total: queue.length,
    attempted,
    unattempted,
    correct,
    incorrect,
    unscoredAttempted,
    solvedIndependently,
    hintAssisted,
    solutionViewedFirst,
    accuracy: accuracy ?? 0,
    accuracyPct: accuracy,
    progressPct,
    marksObtained: Math.round(marksObtained * 100) / 100,
    maxScoredMarks,
    scoredSupportedCount,
    chapterBreakdown,
    incorrectIds,
    unattemptedIds,
  };
}

const RESUME_KEY = 'gateos_practice_resume_v1';

export function readPracticeResume() {
  if (typeof window === 'undefined' || !window.localStorage) return { last: null, byScope: {} };
  try {
    const raw = window.localStorage.getItem(RESUME_KEY);
    const parsed = raw ? JSON.parse(raw) : null;
    return {
      last: parsed?.last || null,
      byScope: parsed?.byScope && typeof parsed.byScope === 'object' ? parsed.byScope : {},
    };
  } catch {
    return { last: null, byScope: {} };
  }
}

export function writePracticeResume(scopeKey, entry) {
  if (typeof window === 'undefined' || !window.localStorage || !scopeKey || !entry) return;
  try {
    const prev = readPracticeResume();
    const next = {
      last: entry,
      byScope: {
        ...prev.byScope,
        [scopeKey]: entry,
      },
    };
    window.localStorage.setItem(RESUME_KEY, JSON.stringify(next));
  } catch {
    // Ignore storage quota issues
  }
}
