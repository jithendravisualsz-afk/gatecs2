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
  ExternalLink,
  ShieldCheck,
  Lock,
  Sparkles,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { dataService } from '../services/dataService';
import {
  evaluateQuestionResponse,
  formatCorrectAnswer,
  formatScore,
  isMarksToAll,
  isOptionCorrect,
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
  onSelectQuestion,
  onAttemptEvaluated,
  onDraftChange,
  hasPrev = false,
  hasNext = false,
  retryMode = false,
  sessionAttemptOverride = null,
  draftResponse,
}) {
  const {
    state,
    toggleBookmark,
    recordQuestionAttempt,
    clearQuestionAttempt,
    reportQuestionIssue,
  } = useApp();

  const existingAttempt =
    retryMode
      ? sessionAttemptOverride || null
      : sessionAttemptOverride || state.questionAttempts[question.id];
  const isBookmarked = state.bookmarks.questions.includes(question.id);

  const interactiveType = question.type || question.official?.declaredType || 'MCQ';

  const [response, setResponse] = useState(() => {
    if (existingAttempt?.attempted) return existingAttempt.response;
    if (draftResponse !== undefined) return draftResponse;
    return interactiveType === 'MSQ' ? [] : '';
  });
  const [submittedEval, setSubmittedEval] = useState(() => {
    if (existingAttempt?.attempted) {
      return existingAttempt.unscored
        ? { attempted: false, unscored: true, isCorrect: false, score: 0, maxMarks: 0 }
        : evaluateQuestionResponse(question, existingAttempt.response);
    }
    return null;
  });
  const [validationError, setValidationError] = useState('');
  const [showHint, setShowHint] = useState(false);
  const [hintUsed, setHintUsed] = useState(() => Boolean(existingAttempt?.hintUsed));
  const [showSolution, setShowSolution] = useState(false);
  const [solutionViewedBeforeSubmit, setSolutionViewedBeforeSubmit] = useState(() =>
    Boolean(existingAttempt?.solutionViewedBeforeSubmit)
  );
  const [menuOpen, setMenuOpen] = useState(false);
  const [reportOpen, setReportOpen] = useState(false);
  const [reportReason, setReportReason] = useState('');
  const [reportSaved, setReportSaved] = useState(false);
  const menuRef = useRef(null);

  useEffect(() => {
    const attempt =
      retryMode
        ? sessionAttemptOverride || null
        : sessionAttemptOverride || state.questionAttempts[question.id];
    if (attempt?.attempted) {
      setResponse(attempt.response);
      setSubmittedEval(
        attempt.unscored
          ? { attempted: false, unscored: true, isCorrect: false, score: 0, maxMarks: 0 }
          : evaluateQuestionResponse(question, attempt.response)
      );
      setHintUsed(Boolean(attempt.hintUsed));
      setSolutionViewedBeforeSubmit(Boolean(attempt.solutionViewedBeforeSubmit));
    } else {
      setResponse(draftResponse !== undefined ? draftResponse : interactiveType === 'MSQ' ? [] : '');
      setSubmittedEval(null);
      setHintUsed(false);
      setSolutionViewedBeforeSubmit(false);
    }
    setValidationError('');
    setShowHint(false);
    setShowSolution(false);
    setMenuOpen(false);
    setReportOpen(false);
    setReportReason('');
    setReportSaved(false);
  }, [question.id, question.type, retryMode]);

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
  const isUnscoredQuestion = Boolean(
    submittedEval?.unscored ||
      question?.verification?.keyVerified === false ||
      question?.type == null ||
      question?.marks == null
  );
  const isMtaQuestion = Boolean(submittedEval?.marksToAll || isMarksToAll(question));

  function handleMcqSelect(optionId) {
    if (submittedEval) return;
    setValidationError('');
    setResponse(optionId);
    onDraftChange?.(question.id, optionId);
  }

  function handleMsqToggle(optionId) {
    if (submittedEval) return;
    setValidationError('');
    setResponse((prev) => {
      const arr = Array.isArray(prev) ? prev : [];
      const next = arr.includes(optionId)
        ? arr.filter((id) => id !== optionId)
        : [...arr, optionId];
      onDraftChange?.(question.id, next);
      return next;
    });
  }

  function handleToggleHint() {
    setShowHint((v) => {
      const next = !v;
      if (next && !submittedEval) {
        setHintUsed(true);
      }
      return next;
    });
  }

  function handleToggleSolution() {
    setShowSolution((v) => {
      const next = !v;
      if (next && !submittedEval) {
        setSolutionViewedBeforeSubmit(true);
      }
      return next;
    });
  }

  function handleSubmit(e) {
    e?.preventDefault();
    setValidationError('');

    if (interactiveType === 'NAT') {
      const check = validateNatInput(response);
      if (!check.valid) {
        setValidationError(check.error);
        return;
      }
    } else if (interactiveType === 'MSQ') {
      if (!Array.isArray(response) || response.length === 0) {
        setValidationError('Select at least one option before submitting.');
        return;
      }
    } else if (!response) {
      setValidationError('Select an option before submitting.');
      return;
    }

    const evaluation = evaluateQuestionResponse(question, response);
    if (evaluation?.unscored) {
      setSubmittedEval(evaluation);
      const attemptPayload = {
        response,
        attempted: true,
        unscored: true,
        isCorrect: false,
        score: 0,
        hintUsed,
        solutionViewedBeforeSubmit,
        solvedIndependently: false,
      };
      recordQuestionAttempt(question.id, attemptPayload);
      onAttemptEvaluated?.(question.id, attemptPayload);
      onDraftChange?.(question.id, undefined);
      return;
    }
    if (!evaluation?.attempted) {
      setValidationError(evaluation?.error || 'Please enter a valid response.');
      return;
    }

    const solvedIndependently = Boolean(
      evaluation.isCorrect && !hintUsed && !solutionViewedBeforeSubmit
    );
    setSubmittedEval(evaluation);
    const attemptPayload = {
      response,
      attempted: true,
      isCorrect: evaluation.isCorrect,
      score: evaluation.score,
      hintUsed,
      solutionViewedBeforeSubmit,
      solvedIndependently,
    };
    recordQuestionAttempt(question.id, attemptPayload);
    onAttemptEvaluated?.(question.id, attemptPayload);
    onDraftChange?.(question.id, undefined);
  }

  function handleClear() {
    const emptyVal = interactiveType === 'MSQ' ? [] : '';
    setResponse(emptyVal);
    setSubmittedEval(null);
    setValidationError('');
    setShowHint(false);
    setHintUsed(false);
    setShowSolution(false);
    setSolutionViewedBeforeSubmit(false);
    if (!retryMode) {
      clearQuestionAttempt(question.id);
    }
    onAttemptEvaluated?.(question.id, null);
    onDraftChange?.(question.id, undefined);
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
    interactiveType === 'MSQ'
      ? Array.isArray(response) && response.length > 0
      : String(response ?? '').trim().length > 0;

  const isMetadataOnly = question.playable === false || question.recordKind === 'pyq_metadata_only';
  const isDemoQuestion = Boolean(question.isDemoOverlay || question.recordKind === 'original_demo');
  const isTestFixture = Boolean(question.isTestFixture || question.recordKind === 'original_test_fixture');
  const isPrivateLocal = Boolean(question.privateStudyMode || question.recordKind === 'pyq_private_local');
  const isAuthorizedInteractivePyq = question.recordKind === 'pyq_interactive' && question.playable === true;
  const difficultyLabel =
    typeof question.difficulty === 'string'
      ? question.difficulty
      : question.difficulty?.level || null;

  const sourceText = isTestFixture
    ? `Original Test Fixture · Format of GATE ${question.year || ''}`.trim()
    : isDemoQuestion
    ? `Original Demo · Format of GATE ${question.year || ''}`.trim()
    : (isMetadataOnly || isAuthorizedInteractivePyq || isPrivateLocal) && question.year
    ? `GATE ${question.year}${question.session ? ` · ${question.session}` : ''} · Q${question.official?.officialNumber ?? '?'}`
    : question.verifiedPyq && question.year
    ? `GATE ${question.year}${question.session ? ` · ${question.session}` : ''}`
    : 'Sample Practice';

  const pyqVerified = Boolean(question.verification?.keyVerified);
  const pyqQuarantined = Boolean(question.verification?.quarantined);
  const [showOfficialKey, setShowOfficialKey] = useState(false);

  useEffect(() => {
    setShowOfficialKey(false);
  }, [question.id]);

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
            {question.type || question.official?.declaredType || 'MCQ'}
          </span>
          {(question.marks || question.official?.declaredMarks) && (
            <span className="text-[#64748B] dark:text-[#94A3B8]">
              {question.marks || question.official?.declaredMarks}{' '}
              {(question.marks || question.official?.declaredMarks) === 1 ? 'Mark' : 'Marks'}
            </span>
          )}
          {difficultyLabel && (
            <span className="px-2 py-0.5 rounded-md capitalize bg-slate-100 dark:bg-slate-800 text-[#64748B] dark:text-[#94A3B8]">
              {difficultyLabel}
            </span>
          )}
          <span className="text-[#CBD5E1] dark:text-slate-700">·</span>
          <span
            className={
              isTestFixture || isDemoQuestion
                ? 'px-2 py-0.5 rounded-md font-medium bg-indigo-50 dark:bg-indigo-950/40 text-[#4F46E5] dark:text-[#818CF8]'
                : isMetadataOnly || isAuthorizedInteractivePyq || isPrivateLocal
                ? 'font-semibold text-[#0F172A] dark:text-[#F1F5F9]'
                : 'text-[#64748B] dark:text-[#94A3B8]'
            }
          >
            {sourceText}
          </span>
          {(isMetadataOnly || isAuthorizedInteractivePyq || isPrivateLocal) && (
            <span
              className={`px-2 py-0.5 rounded-md font-medium ${
                pyqVerified && !pyqQuarantined
                  ? 'bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-300'
                  : pyqVerified
                  ? 'bg-amber-50 dark:bg-amber-950/40 text-amber-700 dark:text-amber-300'
                  : 'bg-slate-100 dark:bg-slate-800 text-[#64748B] dark:text-[#94A3B8]'
              }`}
            >
              {pyqVerified
                ? pyqQuarantined
                  ? 'Key Verified · Quarantined'
                  : isAuthorizedInteractivePyq
                  ? 'Authorized PYQ · Key Verified'
                  : 'Official Key Verified'
                : 'No Official Key (Community Ref)'}
            </span>
          )}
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

      {/* Question Body: Metadata-Only Official PYQ vs Interactive Playable Question */}
      {isMetadataOnly ? (
        <div className="p-5 sm:p-7 space-y-5">
          <div className="text-xs text-[#64748B] dark:text-[#94A3B8]">
            {subject?.shortName}
            {topicCtx ? ` · ${topicCtx.current.title}` : ''}
          </div>

          <div className="rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] p-4 sm:p-5 space-y-3">
            <div className="flex items-start gap-2.5">
              <Lock className="w-4 h-4 text-[#64748B] dark:text-[#94A3B8] shrink-0 mt-0.5" />
              <div className="space-y-1">
                <div className="text-sm font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                  Authentic PYQ Metadata Record (Not Playable Inline)
                </div>
                <p className="text-xs text-[#64748B] dark:text-[#94A3B8] leading-relaxed">
                  Official wording and diagrams from GATE {question.year} remain withheld pending organizer redistribution clearance. Original sample/demo questions are kept strictly separate and never substituted as official wording.
                </p>
              </div>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-2 text-xs border-t border-[#E2E8F0]/70 dark:border-[#1F2937]">
              <div>
                <div className="text-[#64748B] dark:text-[#94A3B8]">Exam & Paper</div>
                <div className="font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                  GATE {question.year} {question.session}
                </div>
              </div>
              <div>
                <div className="text-[#64748B] dark:text-[#94A3B8]">Official Q#</div>
                <div className="font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                  Q{question.official?.officialNumber ?? '—'} ({question.official?.section || 'CS'})
                </div>
              </div>
              <div>
                <div className="text-[#64748B] dark:text-[#94A3B8]">Key Provenance</div>
                <div className="font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                  {question.verification?.keySource || 'none_published'}
                </div>
              </div>
              <div>
                <div className="text-[#64748B] dark:text-[#94A3B8]">PDF Page</div>
                <div className="font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                  {question.source?.paperPage ? `Page ${question.source.paperPage}` : 'N/A'}
                </div>
              </div>
            </div>

            {question.verification?.quarantineReasons?.length > 0 && (
              <div className="text-[11px] text-amber-700 dark:text-amber-300 pt-1">
                Review flags: {question.verification.quarantineReasons.join(', ')}
              </div>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <button
              type="button"
              onClick={() => setShowOfficialKey((v) => !v)}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-semibold border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#0F172A] dark:text-[#F1F5F9] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234] transition-colors"
            >
              <ShieldCheck className="w-3.5 h-3.5 text-[#10B981]" />
              <span>{showOfficialKey ? 'Hide Answer Metadata' : 'Reveal Official Key Metadata'}</span>
            </button>

            {question.source?.paperUrl && (
              <a
                href={
                  question.source.paperPage && !question.source.paperUrl.includes('drive.google.com')
                    ? `${question.source.paperUrl}#page=${question.source.paperPage}`
                    : question.source.paperUrl
                }
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-medium border border-[#E2E8F0] dark:border-[#1F2937] text-[#4F46E5] dark:text-[#818CF8] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234] transition-colors"
              >
                <span>Open Official PDF{question.source.paperPage ? ` (p.${question.source.paperPage})` : ''}</span>
                <ExternalLink className="w-3.5 h-3.5" />
              </a>
            )}

            {question.linkedDemoId && onSelectQuestion && (
              <button
                type="button"
                onClick={() => onSelectQuestion(question.linkedDemoId)}
                className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-semibold bg-[#4F46E5] hover:bg-[#4338CA] text-white transition-colors"
              >
                <Sparkles className="w-3.5 h-3.5" />
                <span>Launch Linked Original Demo</span>
              </button>
            )}
          </div>

          {showOfficialKey && (
            <div className="rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] px-4 py-3 text-xs space-y-1.5">
              {pyqVerified ? (
                <div className="text-[#0F172A] dark:text-[#F1F5F9]">
                  <span className="font-semibold text-[#10B981] mr-1.5">Official Key:</span>
                  <span className="font-mono font-semibold">{formatCorrectAnswer(question) || question.official?.officialKeyRaw}</span>
                </div>
              ) : (
                <div className="space-y-1">
                  <div className="font-semibold text-amber-700 dark:text-amber-300">
                    No Official Answer Key Published (GATE {question.year})
                  </div>
                  <div className="text-[#64748B] dark:text-[#94A3B8]">
                    Excluded from official GATE scoring (`usedAsOfficialKey: false`).
                    {question.verification?.communitySupport?.answer != null && (
                      <span>
                        {' '}Community archive reference index: {String(question.verification.communitySupport.answer)} (not officially verified).
                      </span>
                    )}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      ) : (
      <form onSubmit={handleSubmit} className="p-5 sm:p-7 space-y-6">
        {isDemoQuestion && (
          <div className="rounded-lg border border-indigo-200 dark:border-indigo-900/60 bg-indigo-50/50 dark:bg-indigo-950/25 px-3.5 py-2 text-xs text-indigo-800 dark:text-indigo-200 flex items-center justify-between gap-2">
            <span>
              <strong>Original Interactive Demo:</strong> Authored cleanly to demonstrate the {question.linkedPyqLabel || `GATE ${question.year}`} format (`{question.type}`, `{question.marks}M`). Official PDF text remains withheld.
            </span>
          </div>
        )}
        {/* Subtle Topic Context */}
        <div className="text-xs text-[#64748B] dark:text-[#94A3B8]">
          {subject?.shortName}
          {topicCtx ? ` · ${topicCtx.current.title}` : ''}
        </div>

        {/* Prominent Question Statement */}
        <div className="text-[16px] sm:text-[17px] leading-[1.7] text-[#0F172A] dark:text-[#F1F5F9]">
          <MathText text={question.statement} />
        </div>

        {question.diagram && (
          <TopicDiagram
            diagram={question.diagram}
            kind={typeof question.diagram === 'string' ? question.diagram : question.diagram.kind}
            caption={typeof question.diagram === 'object' ? question.diagram.caption : undefined}
          />
        )}

        {/* MCQ Options */}
        {interactiveType === 'MCQ' && (
          <div className="space-y-2.5" role="radiogroup" aria-label="Multiple choice options">
            {question.options.map((opt) => {
              const isSelected = response === opt.id;
              const isCorrectOpt = !isUnscoredQuestion && isOptionCorrect(question, opt.id);

              let rowClass =
                'border-[#E2E8F0] dark:border-[#1F2937] hover:border-[#4F46E5]/50 dark:hover:border-[#818CF8]/50 hover:bg-[#F8F9FC] dark:hover:bg-[#1A2234]/40';
              if (isRevealed) {
                if (isUnscoredQuestion) {
                  rowClass = isSelected
                    ? 'border-[#4F46E5] dark:border-[#818CF8] bg-indigo-50/50 dark:bg-indigo-950/30'
                    : 'border-[#E2E8F0] dark:border-[#1F2937] opacity-75';
                } else if (isMtaQuestion) {
                  rowClass = isSelected
                    ? 'border-[#10B981] bg-emerald-50/60 dark:bg-emerald-950/25'
                    : 'border-emerald-200/80 dark:border-emerald-900/50 bg-emerald-50/20 dark:bg-emerald-950/10';
                } else if (isCorrectOpt) {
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
                  {isRevealed && isUnscoredQuestion && isSelected && (
                    <span className="text-[11px] font-medium px-2 py-0.5 rounded-md bg-amber-100/80 dark:bg-amber-900/40 text-amber-800 dark:text-amber-300 shrink-0">
                      Selected (Unscored)
                    </span>
                  )}
                  {isRevealed && isMtaQuestion && (
                    <CheckCircle2 className="w-4 h-4 text-[#10B981] shrink-0 mt-0.5" />
                  )}
                  {isRevealed && !isUnscoredQuestion && !isMtaQuestion && isCorrectOpt && (
                    <CheckCircle2 className="w-4 h-4 text-[#10B981] shrink-0 mt-0.5" />
                  )}
                  {isRevealed && !isUnscoredQuestion && !isMtaQuestion && isSelected && !isCorrectOpt && (
                    <XCircle className="w-4 h-4 text-[#EF4444] shrink-0 mt-0.5" />
                  )}
                </label>
              );
            })}
          </div>
        )}

        {/* MSQ Options */}
        {interactiveType === 'MSQ' && (
          <div className="space-y-2.5" role="group" aria-label="Multiple select options">
            <div className="text-xs text-[#64748B] dark:text-[#94A3B8]">
              More than one option may be correct · No partial marks
            </div>
            {question.options.map((opt) => {
              const selectedArr = Array.isArray(response) ? response : [];
              const isSelected = selectedArr.includes(opt.id);
              const isCorrectOpt = !isUnscoredQuestion && isOptionCorrect(question, opt.id);

              let rowClass =
                'border-[#E2E8F0] dark:border-[#1F2937] hover:border-[#4F46E5]/50 dark:hover:border-[#818CF8]/50 hover:bg-[#F8F9FC] dark:hover:bg-[#1A2234]/40';
              if (isRevealed) {
                if (isUnscoredQuestion) {
                  rowClass = isSelected
                    ? 'border-[#4F46E5] dark:border-[#818CF8] bg-indigo-50/50 dark:bg-indigo-950/30'
                    : 'border-[#E2E8F0] dark:border-[#1F2937] opacity-75';
                } else if (isMtaQuestion) {
                  rowClass = isSelected
                    ? 'border-[#10B981] bg-emerald-50/60 dark:bg-emerald-950/25'
                    : 'border-emerald-200/80 dark:border-emerald-900/50 bg-emerald-50/20 dark:bg-emerald-950/10';
                } else if (isCorrectOpt && isSelected) {
                  rowClass =
                    'border-[#10B981] bg-emerald-50/60 dark:bg-emerald-950/25';
                } else if (isCorrectOpt && !isSelected) {
                  rowClass =
                    'border-dashed border-[#10B981] bg-emerald-50/30 dark:bg-emerald-950/15';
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
                  {isRevealed && isUnscoredQuestion && isSelected && (
                    <span className="text-[11px] font-medium px-2 py-0.5 rounded-md bg-amber-100/80 dark:bg-amber-900/40 text-amber-800 dark:text-amber-300 shrink-0">
                      Selected (Unscored)
                    </span>
                  )}
                  {isRevealed && isMtaQuestion && (
                    <CheckCircle2 className="w-4 h-4 text-[#10B981] shrink-0 mt-0.5" />
                  )}
                  {isRevealed && !isUnscoredQuestion && !isMtaQuestion && isCorrectOpt && isSelected && (
                    <span className="inline-flex items-center gap-1 shrink-0 mt-0.5">
                      <span className="text-[11px] font-medium px-1.5 py-0.5 rounded bg-emerald-100/80 dark:bg-emerald-900/40 text-emerald-700 dark:text-emerald-300">
                        Correct
                      </span>
                      <CheckCircle2 className="w-4 h-4 text-[#10B981]" />
                    </span>
                  )}
                  {isRevealed && !isUnscoredQuestion && !isMtaQuestion && isCorrectOpt && !isSelected && (
                    <span className="inline-flex items-center gap-1 shrink-0 mt-0.5">
                      <span className="text-[11px] font-medium px-1.5 py-0.5 rounded bg-amber-100/80 dark:bg-amber-900/40 text-amber-800 dark:text-amber-300">
                        Missed
                      </span>
                      <CheckCircle2 className="w-4 h-4 text-[#10B981]" />
                    </span>
                  )}
                  {isRevealed && !isUnscoredQuestion && !isMtaQuestion && isSelected && !isCorrectOpt && (
                    <span className="inline-flex items-center gap-1 shrink-0 mt-0.5">
                      <span className="text-[11px] font-medium px-1.5 py-0.5 rounded bg-red-100/80 dark:bg-red-900/40 text-red-700 dark:text-red-300">
                        Incorrect
                      </span>
                      <XCircle className="w-4 h-4 text-[#EF4444]" />
                    </span>
                  )}
                </label>
              );
            })}
          </div>
        )}

        {/* NAT Input */}
        {interactiveType === 'NAT' && (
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
                const val = e.target.value;
                setValidationError('');
                setResponse(val);
                onDraftChange?.(question.id, val);
              }}
              placeholder="e.g., 42, -3.5, 0.6"
              className={`w-full px-4 py-2.5 text-sm font-mono rounded-xl border text-[#0F172A] dark:text-[#F1F5F9] focus:outline-none focus:ring-2 focus:ring-[#4F46E5] dark:focus:ring-[#818CF8] disabled:opacity-80 ${
                submittedEval
                  ? isUnscoredQuestion
                    ? 'border-amber-400 dark:border-amber-600 bg-amber-50/30 dark:bg-amber-950/20'
                    : submittedEval.isCorrect
                    ? 'border-[#10B981] bg-emerald-50/30 dark:bg-emerald-950/20'
                    : 'border-[#EF4444] bg-red-50/30 dark:bg-red-950/20'
                  : 'border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17]'
              }`}
            />
            {isRevealed && !isUnscoredQuestion && (
              <div className="text-xs text-[#64748B] dark:text-[#94A3B8]">
                Accepted Answer:{' '}
                <span className="font-mono font-semibold text-[#10B981]">
                  {formatCorrectAnswer(question)}
                </span>
              </div>
            )}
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
                onClick={handleToggleHint}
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
                onClick={handleToggleSolution}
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
              submittedEval.unscored ? (
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div className="text-xs text-amber-700 dark:text-amber-300 font-medium">
                    Unscored Practice (No Official GATE {question.year} Key Published)
                    {question.verification?.communitySupport?.answer != null && (
                      <span className="text-[#64748B] dark:text-[#94A3B8] font-normal ml-2">
                        · Community Reference: Option{' '}
                        <span className="font-mono font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                          {['A', 'B', 'C', 'D'][Number(question.verification.communitySupport.answer)] ||
                            String(question.verification.communitySupport.answer)}
                        </span>
                      </span>
                    )}
                  </div>
                  <span className="text-xs font-mono px-2.5 py-1 rounded-md bg-slate-100 dark:bg-slate-800 text-[#64748B] dark:text-[#94A3B8]">
                    0 marks (unscored)
                  </span>
                </div>
              ) : (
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
                      {submittedEval.marksToAll
                        ? 'Marks to All (MTA)'
                        : submittedEval.isCorrect
                        ? 'Correct'
                        : 'Incorrect'}
                    </span>
                    <span className="text-xs text-[#64748B] dark:text-[#94A3B8]">
                      {submittedEval.marksToAll ? (
                        '· Official GATE Rule: Full marks awarded to all candidates'
                      ) : (
                        <>
                          · Correct Answer:{' '}
                          <span className="font-mono font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                            {formatCorrectAnswer(question)}
                          </span>
                        </>
                      )}
                    </span>
                    {submittedEval.isCorrect && (
                      <span
                        className={`px-2 py-0.5 rounded-md text-[11px] font-medium ${
                          solutionViewedBeforeSubmit
                            ? 'bg-slate-100 dark:bg-slate-800 text-[#64748B] dark:text-[#94A3B8]'
                            : hintUsed
                            ? 'bg-amber-50 dark:bg-amber-950/40 text-amber-700 dark:text-amber-300'
                            : 'bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-300'
                        }`}
                      >
                        {solutionViewedBeforeSubmit
                          ? 'Solution viewed first'
                          : hintUsed
                          ? 'Hint-assisted'
                          : 'Solved independently'}
                      </span>
                    )}
                  </div>
                  <span className="text-xs font-mono font-semibold px-2.5 py-1 rounded-md bg-[#F1F5F9] dark:bg-[#1A2234] text-[#0F172A] dark:text-[#F1F5F9]">
                    {formatScore(submittedEval.score)} / {submittedEval.maxMarks} marks
                  </span>
                </div>
              )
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
              {question.detailedSolution?.steps?.length > 0 && (
                <div className="pt-3 mt-2 border-t border-[#E2E8F0]/70 dark:border-[#1F2937] space-y-2">
                  <div className="text-[11px] font-semibold uppercase tracking-wider text-[#4F46E5] dark:text-[#818CF8]">
                    Step-by-Step Solution
                  </div>
                  <ol className="space-y-2 text-sm text-[#0F172A]/90 dark:text-[#F1F5F9]/90">
                    {question.detailedSolution.steps.map((st) => (
                      <li key={st.stepNumber} className="space-y-0.5">
                        <div className="font-semibold text-xs text-[#0F172A] dark:text-[#F1F5F9]">
                          Step {st.stepNumber}: {st.title}
                        </div>
                        <div className="text-[13.5px] text-[#64748B] dark:text-[#94A3B8]">
                          <MathText text={st.content} />
                        </div>
                      </li>
                    ))}
                  </ol>
                </div>
              )}
            </div>
          </div>
        )}
      </form>
      )}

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
