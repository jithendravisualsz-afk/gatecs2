/**
 * Standard GATE CSE Evaluation & Marking Rules
 * - MCQ: +marks for correct, -marks/3 for incorrect (full precision kept internally)
 * - MSQ: +marks for exact complete match, 0 otherwise (no partial, no negative)
 * - NAT: +marks if within accepted min/max range or tolerance, 0 otherwise (no negative)
 * - Unattempted: 0
 */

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

export function evaluateQuestionResponse(question, userResponse) {
  if (!question) return null;

  if (question.type === 'MCQ') {
    if (!userResponse) {
      return { attempted: false, isCorrect: false, score: 0, maxMarks: question.marks };
    }
    const isCorrect = userResponse === question.correctAnswer;
    const score = isCorrect ? question.marks : -(question.marks / 3);
    return {
      attempted: true,
      isCorrect,
      score,
      maxMarks: question.marks,
    };
  }

  if (question.type === 'MSQ') {
    const selected = Array.isArray(userResponse) ? [...userResponse].sort() : [];
    if (selected.length === 0) {
      return { attempted: false, isCorrect: false, score: 0, maxMarks: question.marks };
    }
    const expected = [...question.correctAnswer].sort();
    const isCorrect =
      selected.length === expected.length &&
      selected.every((val, idx) => val === expected[idx]);
    return {
      attempted: true,
      isCorrect,
      score: isCorrect ? question.marks : 0,
      maxMarks: question.marks,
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
      };
    }

    const numeric = validation.value;
    let isCorrect = false;
    if (typeof question.minAnswer === 'number' && typeof question.maxAnswer === 'number') {
      isCorrect = numeric >= question.minAnswer && numeric <= question.maxAnswer;
    } else {
      const tol = typeof question.tolerance === 'number' ? question.tolerance : 0;
      isCorrect = Math.abs(numeric - question.correctAnswer) <= tol;
    }

    return {
      attempted: true,
      isCorrect,
      score: isCorrect ? question.marks : 0,
      maxMarks: question.marks,
    };
  }

  return { attempted: false, isCorrect: false, score: 0, maxMarks: question.marks };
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
  if (question.type === 'MSQ') {
    return Array.isArray(question.correctAnswer) ? question.correctAnswer.join(', ') : '';
  }
  if (question.type === 'NAT') {
    if (typeof question.minAnswer === 'number' && typeof question.maxAnswer === 'number') {
      return `${question.correctAnswer} (accepted: ${question.minAnswer} to ${question.maxAnswer})`;
    }
    if (question.tolerance > 0) {
      const low = Number((question.correctAnswer - question.tolerance).toFixed(2));
      const high = Number((question.correctAnswer + question.tolerance).toFixed(2));
      return `${question.correctAnswer} (accepted: ${low} to ${high})`;
    }
  }
  return String(question.correctAnswer);
}
