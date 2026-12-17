import React, { useEffect, useRef, useState } from 'react';
import {
  Bookmark,
  CheckCircle2,
  XCircle,
  Lightbulb,
  Eye,
  ChevronLeft,
  ChevronRight,
  Flag,
  RotateCcw,
  MoreHorizontal,
  Check,
  AlertCircle,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { dataService } from '../services/dataService';
import {
  evaluateQuestionResponse,
  formatCorrectAnswer,
  formatScore,
  validateNatInput,
} from '../utils/gateScoring';
import { MathText, InlineMathText } from './MathText';
import { TopicDiagram } from './TopicDiagram';

export function QuestionEngine({
  question,
  index = 0,
  total = 1,
  onPrev,
  onNext,
  hasPrev = false,
  hasNext = false,
  retryMode = false,
}) {
  const {
    state,
    toggleBookmark,
    recordQuestionAttempt,
    clearQuestionAttempt,
    reportQuestionIssue,
  } = useApp();

  const existingAttempt = retryMode ? null : state.questionAttempts[question.id];
  const isBookmarked = state.bookmarks.questions.includes(question.id);

  const [response, setResponse] = useState(() => {
    if (existingAttempt?.attempted) return existingAttempt.response;
    return question.type === 'MSQ' ? [] : '';
  });
  const [submittedEval, setSubmittedEval] = useState(() => {
    if (existingAttempt?.attempted) {
      return evaluateQuestionResponse(question, existingAttempt.response);
    }
    return null;
  });
  const [validationError, setValidationError] = useState('');
  const [showHint, setShowHint] = useState(false);
  const [showSolution, setShowSolution] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);
  const [reportOpen, setReportOpen] = useState(false);
  const [reportReason, setReportReason] = useState('');
  const [reportSaved, setReportSaved] = useState(false);
  const menuRef = useRef(null);

  useEffect(() => {
    const attempt = retryMode ? null : state.questionAttempts[question.id];
    if (attempt?.attempted) {
      setResponse(attempt.response);
      setSubmittedEval(evaluateQuestionResponse(question, attempt.response));
    } else {
      setResponse(question.type === 'MSQ' ? [] : '');
      setSubmittedEval(null);
    }
    setValidationError('');
    setShowHint(false);
    setShowSolution(false);
    setMenuOpen(false);
    setReportOpen(false);
    setReportReason('');
    setReportSaved(false);
  }, [question.id, question.type, retryMode, state.questionAttempts]);

  useEffect(() => {
    function handleOutside(e) {
      if (menuRef.current && !menuRef.current.contains(e.target)) {
        setMenuOpen(false);
      }
    }
    if (menuOpen) {
      document.addEventListener('mousedown', handleOutside);
      return () => document.removeEventListener('mousedown', handleOutside);
    }
  }, [menuOpen]);

  const subject = dataService.getSubjectById(question.subjectId);
  const topicCtx = dataService.getTopicContext(question.topicId);
  const isRevealed = Boolean(submittedEval) || showSolution;

  function handleMcqSelect(optionId) {
    if (submittedEval) return;
    setValidationError('');
    setResponse(optionId);
  }

  function handleMsqToggle(optionId) {
    if (submittedEval) return;
    setValidationError('');
    setResponse((prev) => {
      const arr = Array.isArray(prev) ? prev : [];
      return arr.includes(optionId)
        ? arr.filter((id) => id !== optionId)
        : [...arr, optionId];
    });
  }

  function handleSubmit(e) {
    e?.preventDefault();
    setValidationError('');

    if (question.type === 'NAT') {
      const check = validateNatInput(response);
      if (!check.valid) {
        setValidationError(check.error);
        return;
      }
    } else if (question.type === 'MSQ') {
      if (!Array.isArray(response) || response.length === 0) {
        setValidationError('Select at least one option before submitting.');
        return;
      }
    } else if (!response) {
      setValidationError('Select an option before submitting.');
      return;
    }

    const evaluation = evaluateQuestionResponse(question, response);
    if (!evaluation?.attempted) {
      setValidationError(evaluation?.error || 'Please enter a valid response.');
      return;
    }

    setSubmittedEval(evaluation);
    recordQuestionAttempt(question.id, {
      response,
      attempted: true,
      isCorrect: evaluation.isCorrect,
      score: evaluation.score,
    });
  }

  function handleClear() {
    setResponse(question.type === 'MSQ' ? [] : '');
    setSubmittedEval(null);
    setValidationError('');
    setShowSolution(false);
    if (!retryMode) {
      clearQuestionAttempt(question.id);
    }
  }

  function handleSubmitReport(e) {
    e.preventDefault();
    if (!reportReason.trim()) return;
    reportQuestionIssue(question.id, reportReason.trim());
    setReportSaved(true);
    setReportReason('');
    setTimeout(() => {
      setReportOpen(false);
      setReportSaved(false);
    }, 1200);
  }

  const hasInput =
    question.type === 'MSQ'
      ? Array.isArray(response) && response.length > 0
      : String(response ?? '').trim().length > 0;

  const sourceText =
    question.verifiedPyq && question.year
      ? `GATE ${question.year}${question.session ? ` · ${question.session}` : ''}`
      : 'Sample Practice';

  return (
    <div className="rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] overflow-hidden">
      {/* Restrained Single-Row Question Header */}
      <div className="flex items-center justify-between gap-3 px-5 sm:px-6 py-3.5 border-b border-[#E2E8F0] dark:border-[#1F2937]">
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <span className="font-mono font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
            Q{index + 1}/{total}
          </span>
          <span className="text-[#CBD5E1] dark:text-slate-700">·</span>
          <span className="px-2 py-0.5 font-medium rounded-md bg-[#F1F5F9] dark:bg-[#1A2234] text-[#4F46E5] dark:text-[#818CF8]">
            {question.type}
          </span>
          <span className="text-[#64748B] dark:text-[#94A3B8]">
            {question.marks} {question.marks === 1 ? 'Mark' : 'Marks'}
          </span>
          <span className="text-[#CBD5E1] dark:text-slate-700">·</span>
          <span
            className={
              question.verifiedPyq
                ? 'font-medium text-[#0F172A] dark:text-[#F1F5F9]'
                : 'text-[#64748B] dark:text-[#94A3B8]'
            }
          >
            {sourceText}
          </span>
        </div>

        <div className="flex items-center gap-1 shrink-0">
          <button
            type="button"
            onClick={() => toggleBookmark('questions', question.id)}
            className={`p-1.5 rounded-lg transition-colors ${
              isBookmarked
                ? 'text-[#4F46E5] dark:text-[#818CF8]'
                : 'text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]'
            }`}
            aria-label={isBookmarked ? 'Remove bookmark' : 'Bookmark question'}
            title={isBookmarked ? 'Saved' : 'Bookmark question'}
          >
            <Bookmark className={`w-4 h-4 ${isBookmarked ? 'fill-current' : ''}`} />
          </button>

          <div className="relative" ref={menuRef}>
            <button
              type="button"
              onClick={() => setMenuOpen((v) => !v)}
              className="p-1.5 rounded-lg text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234] transition-colors"
              aria-label="More question actions"
            >
              <MoreHorizontal className="w-4 h-4" />
            </button>

            {menuOpen && (
              <div className="absolute right-0 mt-1.5 w-44 rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] shadow-lg py-1 z-30">
                {hasInput && (
                  <button
                    type="button"
                    onClick={() => {
                      handleClear();
                      setMenuOpen(false);
                    }}
                    className="w-full flex items-center gap-2 px-3.5 py-2 text-xs text-[#0F172A] dark:text-[#F1F5F9] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234]"
                  >
                    <RotateCcw className="w-3.5 h-3.5 text-[#64748B]" />
                    <span>Clear Response</span>
                  </button>
                )}
                <button
                  type="button"
                  onClick={() => {
                    setReportOpen((v) => !v);
                    setMenuOpen(false);
                  }}
                  className="w-full flex items-center gap-2 px-3.5 py-2 text-xs text-[#0F172A] dark:text-[#F1F5F9] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234]"
                >
                  <Flag className="w-3.5 h-3.5 text-[#64748B]" />
                  <span>Report Issue</span>
                </button>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Inline Issue Report Bar */}
      {reportOpen && (
        <form
          onSubmit={handleSubmitReport}
          className="px-5 sm:px-6 py-3 bg-[#F8F9FC] dark:bg-[#1A2234]/60 border-b border-[#E2E8F0] dark:border-[#1F2937] flex flex-col sm:flex-row gap-2"
        >
          <input
            type="text"
            value={reportReason}
            onChange={(e) => setReportReason(e.target.value)}
            placeholder="Describe a typo, math issue, or answer key concern..."
            className="flex-1 px-3 py-1.5 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#0F172A] dark:text-[#F1F5F9] focus:outline-none focus:ring-2 focus:ring-[#4F46E5]"
          />
          <button
            type="submit"
            className="px-3 py-1.5 text-xs font-medium rounded-lg bg-[#4F46E5] text-white hover:bg-[#4338CA]"
          >
            {reportSaved ? 'Reported' : 'Send Report'}
          </button>
        </form>
      )}

      {/* Question Body */}
      <form onSubmit={handleSubmit} className="p-5 sm:p-7 space-y-6">
        {/* Subtle Topic Context */}
        <div className="text-xs text-[#64748B] dark:text-[#94A3B8]">
          {subject?.shortName}
          {topicCtx ? ` · ${topicCtx.current.title}` : ''}
        </div>

        {/* Prominent Question Statement */}
        <div className="text-[16px] sm:text-[17px] leading-[1.7] text-[#0F172A] dark:text-[#F1F5F9]">
          <MathText text={question.statement} />
        </div>

        {question.diagram && <TopicDiagram kind={question.diagram} />}

        {/* MCQ Options */}
        {question.type === 'MCQ' && (
          <div className="space-y-2.5" role="radiogroup" aria-label="Multiple choice options">
            {question.options.map((opt) => {
              const isSelected = response === opt.id;
              const isCorrectOpt = opt.id === question.correctAnswer;

              let rowClass =
                'border-[#E2E8F0] dark:border-[#1F2937] hover:border-[#4F46E5]/50 dark:hover:border-[#818CF8]/50 hover:bg-[#F8F9FC] dark:hover:bg-[#1A2234]/40';
              if (isRevealed) {
                if (isCorrectOpt) {
                  rowClass =
                    'border-[#10B981] bg-emerald-50/60 dark:bg-emerald-950/25';
                } else if (isSelected && !isCorrectOpt) {
                  rowClass =
                    'border-[#EF4444] bg-red-50/60 dark:bg-red-950/25';
                } else {
                  rowClass = 'border-[#E2E8F0] dark:border-[#1F2937] opacity-70';
                }
              } else if (isSelected) {
                rowClass =
                  'border-[#4F46E5] dark:border-[#818CF8] bg-indigo-50/50 dark:bg-indigo-950/30';
              }

              return (
                <label
                  key={opt.id}
                  className={`flex items-start gap-3.5 p-4 rounded-xl border transition-colors ${
                    submittedEval ? 'cursor-default' : 'cursor-pointer'
                  } ${rowClass}`}
                >
                  <input
                    type="radio"
                    name={`mcq-${question.id}-${retryMode ? 'retry' : 'main'}`}
                    value={opt.id}
                    checked={isSelected}
                    disabled={Boolean(submittedEval)}
                    onChange={() => handleMcqSelect(opt.id)}
                    className="mt-1 h-4 w-4 accent-[#4F46E5] dark:accent-[#818CF8]"
                  />
                  <span className="text-xs font-semibold text-[#64748B] dark:text-[#94A3B8] mt-0.5 w-4 shrink-0">
                    {opt.id}.
                  </span>
                  <div className="flex-1 text-[15px] leading-relaxed text-[#0F172A] dark:text-[#F1F5F9]">
                    <InlineMathText text={opt.text} />
                  </div>
                  {isRevealed && isCorrectOpt && (
                    <CheckCircle2 className="w-4 h-4 text-[#10B981] shrink-0 mt-0.5" />
                  )}
                  {isRevealed && isSelected && !isCorrectOpt && (
                    <XCircle className="w-4 h-4 text-[#EF4444] shrink-0 mt-0.5" />
                  )}
                </label>
              );
            })}
          </div>
        )}

        {/* MSQ Options */}
        {question.type === 'MSQ' && (
          <div className="space-y-2.5" role="group" aria-label="Multiple select options">
            <div className="text-xs text-[#64748B] dark:text-[#94A3B8]">
              More than one option may be correct · No partial marks
            </div>
            {question.options.map((opt) => {
              const selectedArr = Array.isArray(response) ? response : [];
              const isSelected = selectedArr.includes(opt.id);
              const isCorrectOpt = question.correctAnswer.includes(opt.id);

              let rowClass =
                'border-[#E2E8F0] dark:border-[#1F2937] hover:border-[#4F46E5]/50 dark:hover:border-[#818CF8]/50 hover:bg-[#F8F9FC] dark:hover:bg-[#1A2234]/40';
              if (isRevealed) {
                if (isCorrectOpt) {
                  rowClass =
                    'border-[#10B981] bg-emerald-50/60 dark:bg-emerald-950/25';
                } else if (isSelected && !isCorrectOpt) {
                  rowClass =
                    'border-[#EF4444] bg-red-50/60 dark:bg-red-950/25';
                } else {
                  rowClass = 'border-[#E2E8F0] dark:border-[#1F2937] opacity-70';
                }
              } else if (isSelected) {
                rowClass =
                  'border-[#4F46E5] dark:border-[#818CF8] bg-indigo-50/50 dark:bg-indigo-950/30';
              }

              return (
                <label
                  key={opt.id}
                  className={`flex items-start gap-3.5 p-4 rounded-xl border transition-colors ${
                    submittedEval ? 'cursor-default' : 'cursor-pointer'
                  } ${rowClass}`}
                >
                  <input
                    type="checkbox"
                    checked={isSelected}
                    disabled={Boolean(submittedEval)}
                    onChange={() => handleMsqToggle(opt.id)}
                    className="mt-1 h-4 w-4 rounded accent-[#4F46E5] dark:accent-[#818CF8]"
                  />
                  <span className="text-xs font-semibold text-[#64748B] dark:text-[#94A3B8] mt-0.5 w-4 shrink-0">
                    {opt.id}.
                  </span>
                  <div className="flex-1 text-[15px] leading-relaxed text-[#0F172A] dark:text-[#F1F5F9]">
                    <InlineMathText text={opt.text} />
                  </div>
                  {isRevealed && isCorrectOpt && (
                    <CheckCircle2 className="w-4 h-4 text-[#10B981] shrink-0 mt-0.5" />
                  )}
                  {isRevealed && isSelected && !isCorrectOpt && (
                    <XCircle className="w-4 h-4 text-[#EF4444] shrink-0 mt-0.5" />
                  )}
                </label>
              );
            })}
          </div>
        )}

        {/* NAT Input */}
        {question.type === 'NAT' && (
          <div className="max-w-sm space-y-2">
            <label
              htmlFor={`nat-${question.id}-${retryMode ? 'retry' : 'main'}`}
              className="block text-xs font-medium text-[#64748B] dark:text-[#94A3B8]"
            >
              Numerical Answer (integers, decimals, or negative values)
            </label>
            <input
              id={`nat-${question.id}-${retryMode ? 'retry' : 'main'}`}
              type="text"
              inputMode="decimal"
              value={response}
              disabled={Boolean(submittedEval)}
              onChange={(e) => {
                setValidationError('');
                setResponse(e.target.value);
              }}
              placeholder="e.g., 42, -3.5, 0.6"
              className="w-full px-4 py-2.5 text-sm font-mono rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9] focus:outline-none focus:ring-2 focus:ring-[#4F46E5] dark:focus:ring-[#818CF8] disabled:opacity-70"
            />
          </div>
        )}

        {/* Validation Message */}
        {validationError && (
          <div className="flex items-center gap-2 text-xs text-[#EF4444]">
            <AlertCircle className="w-3.5 h-3.5 shrink-0" />
            <span>{validationError}</span>
          </div>
        )}

        {/* Main Actions Row */}
        <div className="flex flex-wrap items-center justify-between gap-3 pt-2">
          <div className="flex flex-wrap items-center gap-3">
            {!submittedEval ? (
              <button
                type="submit"
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg text-xs sm:text-sm font-semibold bg-[#4F46E5] hover:bg-[#4338CA] dark:bg-[#6366F1] dark:hover:bg-[#818CF8] text-white transition-colors"
              >
                <Check className="w-4 h-4" />
                <span>Submit Answer</span>
              </button>
            ) : (
              <button
                type="button"
                onClick={handleClear}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg text-xs sm:text-sm font-medium border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#0F172A] dark:text-[#F1F5F9] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234] transition-colors"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                <span>Try Again</span>
              </button>
            )}

            {!submittedEval && hasInput && (
              <button
                type="button"
                onClick={handleClear}
                className="text-xs font-medium text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]"
              >
                Clear response
              </button>
            )}
          </div>

          <div className="flex items-center gap-2">
            {question.hint && (
              <button
                type="button"
                onClick={() => setShowHint((v) => !v)}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium border transition-colors ${
                  showHint
                    ? 'border-amber-300 dark:border-amber-800 bg-amber-50/70 dark:bg-amber-950/30 text-amber-800 dark:text-amber-300'
                    : 'border-[#E2E8F0] dark:border-[#1F2937] text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]'
                }`}
              >
                <Lightbulb className="w-3.5 h-3.5" />
                <span>Hint</span>
              </button>
            )}

            {!submittedEval && (
              <button
                type="button"
                onClick={() => setShowSolution((v) => !v)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium border border-[#E2E8F0] dark:border-[#1F2937] text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9] transition-colors"
              >
                <Eye className="w-3.5 h-3.5" />
                <span>{showSolution ? 'Hide Solution' : 'View Solution'}</span>
              </button>
            )}
          </div>
        </div>

        {/* Hint Box */}
        {showHint && question.hint && (
          <div className="rounded-lg border border-amber-200 dark:border-amber-900/50 bg-amber-50/60 dark:bg-amber-950/20 px-4 py-3 text-sm text-[#0F172A] dark:text-[#F1F5F9]">
            <span className="font-semibold text-amber-700 dark:text-amber-300 mr-1.5">Hint:</span>
            <InlineMathText text={question.hint} />
          </div>
        )}

        {/* Calm Answer Feedback & Step-by-Step Solution */}
        {isRevealed && (
          <div className="space-y-4 pt-2 border-t border-[#E2E8F0] dark:border-[#1F2937]">
            {submittedEval && (
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-2.5">
                  {submittedEval.isCorrect ? (
                    <CheckCircle2 className="w-5 h-5 text-[#10B981] shrink-0" />
                  ) : (
                    <XCircle className="w-5 h-5 text-[#EF4444] shrink-0" />
                  )}
                  <span
                    className={`text-sm font-semibold ${
                      submittedEval.isCorrect ? 'text-[#10B981]' : 'text-[#EF4444]'
                    }`}
                  >
                    {submittedEval.isCorrect ? 'Correct' : 'Incorrect'}
                  </span>
                  <span className="text-xs text-[#64748B] dark:text-[#94A3B8]">
                    · Correct Answer:{' '}
                    <span className="font-mono font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                      {formatCorrectAnswer(question)}
                    </span>
                  </span>
                </div>
                <span className="text-xs font-mono font-semibold px-2.5 py-1 rounded-md bg-[#F1F5F9] dark:bg-[#1A2234] text-[#0F172A] dark:text-[#F1F5F9]">
                  {formatScore(submittedEval.score)} / {submittedEval.maxMarks} marks
                </span>
              </div>
            )}

            <div className="rounded-xl bg-[#F8F9FC] dark:bg-[#0B0F17] border border-[#E2E8F0] dark:border-[#1F2937] p-4 sm:p-5 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold uppercase tracking-wider text-[#64748B] dark:text-[#94A3B8]">
                  Explanation
                </span>
                {!submittedEval && (
                  <span className="text-xs font-mono font-semibold text-[#4F46E5] dark:text-[#818CF8]">
                    Answer: {formatCorrectAnswer(question)}
                  </span>
                )}
              </div>
              <div className="text-[15px] leading-relaxed text-[#0F172A]/90 dark:text-[#F1F5F9]/90">
                <MathText text={question.explanation} />
              </div>
            </div>
          </div>
        )}
      </form>

      {/* Previous / Next Footer */}
      {(onPrev || onNext) && (
        <div className="flex items-center justify-between px-5 sm:px-6 py-3 border-t border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC]/60 dark:bg-[#0B0F17]/50">
          <button
            type="button"
            onClick={onPrev}
            disabled={!hasPrev}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9] disabled:opacity-35 disabled:cursor-not-allowed transition-colors"
          >
            <ChevronLeft className="w-4 h-4" />
            <span>Previous</span>
          </button>
          <button
            type="button"
            onClick={onNext}
            disabled={!hasNext}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9] disabled:opacity-35 disabled:cursor-not-allowed transition-colors"
          >
            <span>Next</span>
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      )}
    </div>
  );
}
