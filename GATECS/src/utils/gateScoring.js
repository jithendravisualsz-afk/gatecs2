/**
 * GATE CSE Evaluation & Marking Rules (2007–2026)
 *
 * Current & Recent Eras (2014–2026):
 * - MCQ: +marks for any accepted choice, -marks/3 for incorrect (full precision kept internally)
 * - MSQ: +marks for exact match with any accepted answer set, 0 otherwise (no partial, no negative)
 * - NAT: +marks if within any accepted [min, max] range (or tolerance), 0 otherwise (no negative)
 * - MTA (Marks to All): +marks awarded regardless of response
 * - Unattempted: 0 (except MTA)
 *
 * Historical Eras (from official paper instructions 2007–2013):
 * - 2007 (150 marks, 85 MCQs): -0.25 (1-mark) / -0.5 (2-mark); Q77,79,81,83,85 have 0 negative marks
 * - 2008 (150 marks, 85 MCQs): -0.25 / -0.5; linked pairs (76->77, 78->79, 80->81, 82->83, 84->85)
 *   have 0 negative marks on the second question and require the first question to be correct
 * - 2009 (100 marks, 60 MCQs): -marks/3; linked pairs (57->58, 59->60)
 * - 2010–2013 (100 marks, 65 MCQs): -marks/3; linked pairs (52->53, 54->55)
 */

const GATE_2007_NO_NEG_QS = new Set([77, 79, 81, 83, 85]);
const GATE_2008_LINKED_SECOND_QS = new Set([77, 79, 81, 83, 85]);
const GATE_2009_LINKED_SECOND_QS = new Set([58, 60]);
const GATE_2010_2013_LINKED_SECOND_QS = new Set([53, 55]);

function normalizeChoiceList(choices) {
  if (!Array.isArray(choices)) return [];
  const seen = new Set();
  const out = [];
  for (const item of choices) {
    const val = String(item ?? '').trim();
    if (val && !seen.has(val)) {
      seen.add(val);
      out.push(val);
    }
  }
  return out;
}

function sortedUnique(arr) {
  return [...new Set((arr || []).map((v) => String(v ?? '').trim()).filter(Boolean))].sort();
}

function getOfficialNumber(question) {
  const n = question?.official?.officialNumber ?? question?.officialNumber;
  return typeof n === 'number' && Number.isFinite(n) ? n : null;
}

export function isMarksToAll(question) {
  if (!question) return false;
  const rule = question.official?.answerRule || question.answerRule;
  if (rule?.kind === 'marks_to_all' || question.marksToAll === true) return true;
  return String(question.official?.officialKeyRaw || '').trim().toUpperCase() === 'MTA';
}

export function getHistoricalScoringRule(question) {
  const marks = typeof question?.marks === 'number' ? question.marks : 0;
  const type = question?.type || null;
  const year = typeof question?.year === 'number' ? question.year : null;
  const qNo = getOfficialNumber(question);
  const section = question?.official?.section ?? null;

  const explicitNeg =
    question?.scoring?.negativeMarks ??
    question?.official?.negativeMarks ??
    question?.negativeMarks;

  if (typeof explicitNeg === 'number' && Number.isFinite(explicitNeg) && explicitNeg >= 0) {
    return {
      era: year && year <= 2008 ? '2007-2008' : year && year <= 2013 ? '2009-2013' : 'standard',
      wrongPenalty: explicitNeg,
      linkedPairSecond: Boolean(question?.scoring?.linkedToOfficialNumber),
      linkedToOfficialNumber: question?.scoring?.linkedToOfficialNumber ?? null,
      requiresPrerequisiteCorrect: Boolean(question?.scoring?.requiresPrerequisiteCorrect),
    };
  }

  if (isMarksToAll(question) || type === 'MSQ' || type === 'NAT') {
    return {
      era: year && year <= 2008 ? '2007-2008' : year && year <= 2013 ? '2009-2013' : 'standard',
      wrongPenalty: 0,
      linkedPairSecond: false,
      linkedToOfficialNumber: null,
      requiresPrerequisiteCorrect: false,
    };
  }

  // MCQ historical marking rules derived from official paper cover-page instructions
  if (year === 2007) {
    const isFollowUp = qNo !== null && GATE_2007_NO_NEG_QS.has(qNo);
    return {
      era: '2007',
      wrongPenalty: isFollowUp ? 0 : marks / 4,
      linkedPairSecond: isFollowUp,
      linkedToOfficialNumber: isFollowUp ? qNo - 1 : null,
      requiresPrerequisiteCorrect: false,
    };
  }

  if (year === 2008) {
    const isFollowUp = qNo !== null && GATE_2008_LINKED_SECOND_QS.has(qNo);
    return {
      era: '2008',
      wrongPenalty: isFollowUp ? 0 : marks / 4,
      linkedPairSecond: isFollowUp,
      linkedToOfficialNumber: isFollowUp ? qNo - 1 : null,
      requiresPrerequisiteCorrect: isFollowUp,
    };
  }

  if (year === 2009) {
    const isFollowUp = qNo !== null && GATE_2009_LINKED_SECOND_QS.has(qNo);
    return {
      era: '2009',
      wrongPenalty: isFollowUp ? 0 : marks / 3,
      linkedPairSecond: isFollowUp,
      linkedToOfficialNumber: isFollowUp ? qNo - 1 : null,
      requiresPrerequisiteCorrect: isFollowUp,
    };
  }

  if (year !== null && year >= 2010 && year <= 2013) {
    const inCsSection = section === null || section === 'CS';
    const isFollowUp = inCsSection && qNo !== null && GATE_2010_2013_LINKED_SECOND_QS.has(qNo);
    return {
      era: '2010-2013',
      wrongPenalty: isFollowUp ? 0 : marks / 3,
      linkedPairSecond: isFollowUp,
      linkedToOfficialNumber: isFollowUp ? qNo - 1 : null,
      requiresPrerequisiteCorrect: isFollowUp,
    };
  }

  return {
    era: 'standard',
    wrongPenalty: marks / 3,
    linkedPairSecond: false,
    linkedToOfficialNumber: null,
    requiresPrerequisiteCorrect: false,
  };
}

export function resolveAnswerRule(question) {
  if (!question || !question.type || typeof question.marks !== 'number') {
    return { kind: 'unscored' };
  }
  if (isMarksToAll(question)) {
    return { kind: 'marks_to_all' };
  }

  const rule = question.official?.answerRule || question.answerRule || null;

  if (question.type === 'MCQ') {
    if (rule?.kind === 'accepted_choices' && Array.isArray(rule.alternatives) && rule.alternatives.length > 0) {
      const choices = normalizeChoiceList(
        rule.alternatives.map((alt) => (Array.isArray(alt) ? alt[0] : alt))
      );
      return { kind: 'accepted_choices', choices };
    }
    if (Array.isArray(question.acceptedAnswers) && question.acceptedAnswers.length > 0) {
      return { kind: 'accepted_choices', choices: normalizeChoiceList(question.acceptedAnswers) };
    }
    if (Array.isArray(question.correctAnswer)) {
      return { kind: 'accepted_choices', choices: normalizeChoiceList(question.correctAnswer) };
    }
    return {
      kind: 'accepted_choices',
      choices: question.correctAnswer != null ? [String(question.correctAnswer)] : [],
    };
  }

  if (question.type === 'MSQ') {
    if (rule?.kind === 'accepted_choices' && Array.isArray(rule.alternatives) && rule.alternatives.length > 0) {
      const sets = rule.alternatives
        .map((alt) => (Array.isArray(alt) ? sortedUnique(alt) : sortedUnique([alt])))
        .filter((s) => s.length > 0);
      return { kind: 'accepted_msq_sets', sets };
    }
    if (Array.isArray(question.acceptedAnswerSets) && question.acceptedAnswerSets.length > 0) {
      return {
        kind: 'accepted_msq_sets',
        sets: question.acceptedAnswerSets.map((s) => sortedUnique(s)).filter((s) => s.length > 0),
      };
    }
    return {
      kind: 'accepted_msq_sets',
      sets: Array.isArray(question.correctAnswer) ? [sortedUnique(question.correctAnswer)] : [],
    };
  }

  if (question.type === 'NAT') {
    if (rule?.kind === 'accepted_ranges' && Array.isArray(rule.ranges) && rule.ranges.length > 0) {
      const ranges = rule.ranges
        .map((pair) => {
          const min = Number(Array.isArray(pair) ? pair[0] : pair?.min);
          const max = Number(Array.isArray(pair) ? pair[1] : pair?.max);
          return Number.isFinite(min) && Number.isFinite(max)
            ? { min, max, rawMin: Array.isArray(pair) ? pair[0] : pair?.min, rawMax: Array.isArray(pair) ? pair[1] : pair?.max }
            : null;
        })
        .filter(Boolean);
      return { kind: 'accepted_ranges', ranges };
    }
    if (Array.isArray(question.acceptedRanges) && question.acceptedRanges.length > 0) {
      const ranges = question.acceptedRanges
        .map((r) => {
          const min = Number(Array.isArray(r) ? r[0] : r?.min);
          const max = Number(Array.isArray(r) ? r[1] : r?.max);
          return Number.isFinite(min) && Number.isFinite(max) ? { min, max } : null;
        })
        .filter(Boolean);
      return { kind: 'accepted_ranges', ranges };
    }
    if (typeof question.minAnswer === 'number' && typeof question.maxAnswer === 'number') {
      return {
        kind: 'accepted_ranges',
        ranges: [{ min: question.minAnswer, max: question.maxAnswer }],
      };
    }
    if (typeof question.correctAnswer === 'number') {
      const tol = typeof question.tolerance === 'number' ? question.tolerance : 0;
      return {
        kind: 'accepted_ranges',
        ranges: [{ min: question.correctAnswer - tol, max: question.correctAnswer + tol, fromTolerance: true, tolerance: tol }],
      };
    }
    return { kind: 'accepted_ranges', ranges: [] };
  }

  return { kind: 'unscored' };
}

export function isOptionCorrect(question, optionId) {
  if (!question || !optionId) return false;
  if (isMarksToAll(question)) return false;
  const resolved = resolveAnswerRule(question);
  if (resolved.kind === 'accepted_choices') {
    return resolved.choices.includes(optionId);
  }
  if (resolved.kind === 'accepted_msq_sets') {
    return resolved.sets.some((set) => set.includes(optionId));
  }
  return false;
}

export function validateNatInput(rawValue) {
  const trimmed = String(rawValue ?? '').trim();
  if (!trimmed) {
    return { valid: false, error: 'Please enter a numerical value before submitting.' };
  }
  if (!/^[+-]?(\d+\.?\d*|\.\d+)$/.test(trimmed)) {
    return { valid: false, error: 'Enter a valid integer or decimal (e.g., 42, -3.5, 0.75).' };
  }
  const numeric = Number(trimmed);
  if (!Number.isFinite(numeric)) {
    return { valid: false, error: 'Number is out of range.' };
  }
  return { valid: true, value: numeric, error: null };
}

export function evaluateQuestionResponse(question, userResponse, options = {}) {
  if (!question) return null;

  const resolved = resolveAnswerRule(question);
  if (resolved.kind === 'unscored') {
    return {
      attempted: false,
      isCorrect: false,
      score: 0,
      maxMarks: typeof question.marks === 'number' ? question.marks : 0,
      negativeMarks: 0,
      unscored: true,
    };
  }

  const historicalRule = getHistoricalScoringRule(question);
  const hasAttempt =
    question.type === 'MSQ'
      ? Array.isArray(userResponse) && userResponse.length > 0
      : String(userResponse ?? '').trim().length > 0;

  if (resolved.kind === 'marks_to_all') {
    return {
      attempted: hasAttempt,
      isCorrect: true,
      marksToAll: true,
      score: question.marks,
      maxMarks: question.marks,
      negativeMarks: 0,
      historicalRule,
    };
  }

  if (historicalRule.requiresPrerequisiteCorrect && options?.prerequisiteEvaluation) {
    if (!options.prerequisiteEvaluation.isCorrect) {
      return {
        attempted: hasAttempt,
        evaluated: false,
        skippedByLinkedRule: true,
        isCorrect: false,
        score: 0,
        maxMarks: question.marks,
        negativeMarks: 0,
        historicalRule,
      };
    }
  }

  if (question.type === 'MCQ') {
    if (!userResponse) {
      return {
        attempted: false,
        isCorrect: false,
        score: 0,
        maxMarks: question.marks,
        negativeMarks: historicalRule.wrongPenalty,
        historicalRule,
      };
    }
    const isCorrect = resolved.choices.includes(userResponse);
    const wrongScore = historicalRule.wrongPenalty > 0 ? -historicalRule.wrongPenalty : 0;
    const score = isCorrect ? question.marks : wrongScore;
    return {
      attempted: true,
      isCorrect,
      score,
      maxMarks: question.marks,
      negativeMarks: historicalRule.wrongPenalty,
      historicalRule,
    };
  }

  if (question.type === 'MSQ') {
    const selected = sortedUnique(Array.isArray(userResponse) ? userResponse : []);
    if (selected.length === 0) {
      return {
        attempted: false,
        isCorrect: false,
        score: 0,
        maxMarks: question.marks,
        negativeMarks: 0,
        historicalRule,
      };
    }
    const isCorrect = resolved.sets.some(
      (expected) =>
        selected.length === expected.length &&
        selected.every((val, idx) => val === expected[idx])
    );
    return {
      attempted: true,
      isCorrect,
      score: isCorrect ? question.marks : 0,
      maxMarks: question.marks,
      negativeMarks: 0,
      historicalRule,
    };
  }

  if (question.type === 'NAT') {
    const validation = validateNatInput(userResponse);
    if (!validation.valid) {
      return {
        attempted: false,
        invalid: String(userResponse ?? '').trim().length > 0,
        error: validation.error,
        isCorrect: false,
        score: 0,
        maxMarks: question.marks,
        negativeMarks: 0,
        historicalRule,
      };
    }

    const numeric = validation.value;
    const isCorrect = resolved.ranges.some((r) => {
      if (r.fromTolerance && typeof question.correctAnswer === 'number') {
        return Math.abs(numeric - question.correctAnswer) <= r.tolerance + 1e-12;
      }
      return numeric >= r.min - 1e-12 && numeric <= r.max + 1e-12;
    });

    return {
      attempted: true,
      isCorrect,
      score: isCorrect ? question.marks : 0,
      maxMarks: question.marks,
      negativeMarks: 0,
      historicalRule,
    };
  }

  return {
    attempted: false,
    isCorrect: false,
    score: 0,
    maxMarks: question.marks,
    negativeMarks: 0,
    historicalRule,
  };
}

/**
 * Evaluates a collection of questions belonging to a paper/session, enforcing
 * historical linked-answer pair evaluation dependencies (GATE 2008–2013).
 */
export function evaluatePaperResponses(questions, responsesById = {}) {
  const ordered = [...(questions || [])].sort(
    (a, b) => (getOfficialNumber(a) ?? 0) - (getOfficialNumber(b) ?? 0)
  );
  const questionBySessionNum = new Map();
  for (const q of ordered) {
    const qNo = getOfficialNumber(q);
    if (qNo !== null) {
      questionBySessionNum.set(`${q.year ?? 'na'}::${q.session ?? 'na'}::${qNo}`, q);
    }
  }

  const resultsById = {};
  let totalScore = 0;
  let maxMarks = 0;
  let evaluatedCount = 0;
  let attemptedCount = 0;
  let correctCount = 0;
  let marksToAllCount = 0;
  let skippedByLinkedRuleCount = 0;

  for (const q of ordered) {
    const hist = getHistoricalScoringRule(q);
    let prereqEval = null;
    if (hist.requiresPrerequisiteCorrect && hist.linkedToOfficialNumber !== null) {
      const prereqQ = questionBySessionNum.get(
        `${q.year ?? 'na'}::${q.session ?? 'na'}::${hist.linkedToOfficialNumber}`
      );
      if (prereqQ) {
        prereqEval = resultsById[prereqQ.id] || evaluateQuestionResponse(prereqQ, responsesById[prereqQ.id]);
      }
    }

    const ev = evaluateQuestionResponse(q, responsesById[q.id], {
      prerequisiteEvaluation: prereqEval,
    });
    resultsById[q.id] = ev;

    if (!ev.unscored) {
      totalScore += ev.score;
      maxMarks += ev.maxMarks;
      if (ev.evaluated !== false) evaluatedCount++;
      if (ev.attempted) attemptedCount++;
      if (ev.isCorrect) correctCount++;
      if (ev.marksToAll) marksToAllCount++;
      if (ev.skippedByLinkedRule) skippedByLinkedRuleCount++;
    }
  }

  return {
    totalScore,
    maxMarks,
    evaluatedCount,
    attemptedCount,
    correctCount,
    marksToAllCount,
    skippedByLinkedRuleCount,
    resultsById,
  };
}

export function formatScore(score) {
  if (typeof score !== 'number' || Number.isNaN(score)) return '0';
  const rounded = Math.round(score * 100) / 100;
  if (rounded > 0) return `+${Number.isInteger(rounded) ? rounded : rounded.toFixed(2)}`;
  if (rounded < 0) return `${Number.isInteger(rounded) ? rounded : rounded.toFixed(2)}`;
  return '0';
}

export function formatCorrectAnswer(question) {
  if (!question) return '';
  const resolved = resolveAnswerRule(question);

  if (resolved.kind === 'unscored') return '';
  if (resolved.kind === 'marks_to_all') return 'Marks to All (MTA)';

  if (question.type === 'MCQ') {
    if (resolved.choices.length > 1) return resolved.choices.join(' or ');
    return resolved.choices[0] || String(question.correctAnswer ?? '');
  }

  if (question.type === 'MSQ') {
    if (resolved.sets.length > 1) {
      return resolved.sets.map((s) => s.join(', ')).join(' or ');
    }
    return resolved.sets[0]?.join(', ') || (Array.isArray(question.correctAnswer) ? question.correctAnswer.join(', ') : '');
  }

  if (question.type === 'NAT') {
    if (resolved.ranges.length > 1) {
      const rangeStr = resolved.ranges
        .map((r) => `${r.rawMin ?? r.min} to ${r.rawMax ?? r.max}`)
        .join(' OR ');
      return question.correctAnswer != null ? `${question.correctAnswer} (accepted: ${rangeStr})` : rangeStr;
    }
    if (typeof question.minAnswer === 'number' && typeof question.maxAnswer === 'number') {
      return `${question.correctAnswer} (accepted: ${question.minAnswer} to ${question.maxAnswer})`;
    }
    if (question.tolerance > 0) {
      const low = Number((question.correctAnswer - question.tolerance).toFixed(2));
      const high = Number((question.correctAnswer + question.tolerance).toFixed(2));
      return `${question.correctAnswer} (accepted: ${low} to ${high})`;
    }
    if (resolved.ranges.length === 1) {
      const r = resolved.ranges[0];
      if (r.min === r.max) return String(question.correctAnswer ?? r.min);
      return `${question.correctAnswer ?? r.min} (accepted: ${r.min} to ${r.max})`;
    }
  }

  return question.correctAnswer != null ? String(question.correctAnswer) : '';
}
