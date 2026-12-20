import React, { useEffect, useMemo, useState } from 'react';
import { Link, useLocation, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import {
  ArrowLeft,
  BarChart3,
  CheckCircle2,
  LayoutGrid,
  ListChecks,
  RotateCcw,
  SlidersHorizontal,
  X,
  XCircle,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { dataService } from '../services/dataService';
import { QuestionEngine } from '../components/QuestionEngine';
import { EmptyState } from '../components/StateViews';
import {
  buildPracticeSessionQueue,
  computeSessionSummary,
  formatCompletionPct,
  getSubjectChapterBreakdown,
  getSubjectPracticeStats,
  readPracticeResume,
  writePracticeResume,
} from '../utils/practiceSession';

const DRAFTS_KEY = 'gateos_practice_drafts_v1';

function loadSavedDrafts() {
  try {
    const raw = window.localStorage.getItem(DRAFTS_KEY);
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}

export function PracticeSessionPage() {
  const { subjectId } = useParams();
  const location = useLocation();
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();
  const { state, privateLaOverlays, allowPrivateStudyActive } = useApp();

  const subjects = useMemo(() => dataService.getSubjects(), []);
  const subject = useMemo(
    () => subjects.find((s) => s.id === subjectId) || null,
    [subjects, subjectId]
  );

  const runtimeOpts = useMemo(
    () => ({ privateOverlays: privateLaOverlays, allowPrivateStudy: allowPrivateStudyActive }),
    [privateLaOverlays, allowPrivateStudyActive]
  );

  const scope = searchParams.get('scope') || 'subject';
  const chapterId = searchParams.get('chapter') || '';
  const topicId = searchParams.get('topic') || '';
  const topicsParam = searchParams.get('topics') || '';
  const source = searchParams.get('source') || 'pyq';
  const status = searchParams.get('status') || 'all';
  const order = searchParams.get('order') || 'newest';
  const seed = Number(searchParams.get('seed') || 1);
  const year = searchParams.get('year') || '';
  const difficulty = searchParams.get('diff') || '';
  const marks = searchParams.get('marks') || '';
  const qType = searchParams.get('type') || '';
  const idsParam = searchParams.get('ids') || '';
  const selectedQid = searchParams.get('q') || '';
  const showSummary = searchParams.get('summary') === '1' || searchParams.get('completed') === '1';
  const isRetryFlow = searchParams.get('retry') === '1' || status === 'incorrect';

  const selectedTopicIds = useMemo(
    () => (topicsParam ? topicsParam.split(',').filter(Boolean) : []),
    [topicsParam]
  );
  const explicitIds = useMemo(
    () => (idsParam ? idsParam.split(',').filter(Boolean) : null),
    [idsParam]
  );

  const fullCatalog = useMemo(
    () => dataService.getPracticeCatalog({ subjectId }, runtimeOpts),
    [subjectId, runtimeOpts]
  );

  const queue = useMemo(() => {
    if (!subject) return [];
    return buildPracticeSessionQueue({
      catalog: fullCatalog,
      subjects,
      scope,
      subjectId: subject.id,
      chapterId,
      topicId,
      selectedTopicIds,
      source,
      status: explicitIds ? 'all' : status,
      order,
      seed,
      year,
      difficulty,
      marks,
      type: qType,
      explicitIds,
      questionAttempts: state.questionAttempts,
      bookmarks: state.bookmarks.questions,
    });
  }, [
    subject,
    fullCatalog,
    subjects,
    scope,
    chapterId,
    topicId,
    selectedTopicIds,
    source,
    status,
    order,
    seed,
    year,
    difficulty,
    marks,
    qType,
    explicitIds,
    state.questionAttempts,
    state.bookmarks.questions,
  ]);

  const scopeSignature = useMemo(() => {
    const p = new URLSearchParams(searchParams);
    p.delete('q');
    p.delete('summary');
    p.delete('completed');
    return `${subjectId}::${p.toString()}`;
  }, [subjectId, searchParams]);

  // Saved draft selections for unsubmitted questions + per-retry overrides
  const [draftResponses, setDraftResponses] = useState(loadSavedDrafts);
  const [retryOverrides, setRetryOverrides] = useState({});
  const [paletteOpen, setPaletteOpen] = useState(true);
  const [mobilePaletteOpen, setMobilePaletteOpen] = useState(false);

  // Merge saved global practice progress with retry overrides so students can leave & resume anytime
  const effectiveResults = useMemo(() => {
    const out = {};
    for (const q of queue) {
      if (isRetryFlow) {
        if (retryOverrides[q.id]?.attempted) out[q.id] = retryOverrides[q.id];
      } else if (state.questionAttempts[q.id]?.attempted) {
        out[q.id] = state.questionAttempts[q.id];
      }
    }
    return out;
  }, [queue, isRetryFlow, retryOverrides, state.questionAttempts]);

  const activeIndex = useMemo(() => {
    if (!queue.length) return 0;
    if (selectedQid) {
      const idx = queue.findIndex((q) => q.id === selectedQid);
      if (idx >= 0) return idx;
    }
    // Resume from saved position for this scope when returning without explicit ?q=
    const savedPos = readPracticeResume().byScope?.[scopeSignature]?.currentQuestionId;
    if (savedPos && !isRetryFlow) {
      const savedIdx = queue.findIndex((q) => q.id === savedPos);
      if (savedIdx >= 0) return savedIdx;
    }
    return 0;
  }, [queue, selectedQid, scopeSignature, isRetryFlow]);

  const activeQuestion = queue[activeIndex] || null;

  const chapterObj = subject?.chapters.find((c) => c.id === chapterId) || null;
  const topicObj =
    chapterObj?.topics.find((t) => t.id === topicId) ||
    subject?.chapters.flatMap((c) => c.topics).find((t) => t.id === topicId) ||
    null;
  const modeLabel = source === 'practice' ? 'Practice Questions' : 'PYQs';

  // Auto-save practice resume checkpoint whenever question or location changes
  useEffect(() => {
    if (!subject || !activeQuestion || isRetryFlow) return;
    const label = `${topicObj?.title || chapterObj?.title || subject.name} · ${modeLabel}`;
    const p = new URLSearchParams(searchParams);
    p.set('q', activeQuestion.id);
    p.delete('summary');
    p.delete('completed');
    writePracticeResume(scopeSignature, {
      url: `${location.pathname}?${p.toString()}`,
      subjectId: subject.id,
      subjectName: subject.name,
      label,
      currentQuestionId: activeQuestion.id,
      index: activeIndex,
      total: queue.length,
      updatedAt: Date.now(),
    });
  }, [
    subject,
    activeQuestion,
    activeIndex,
    queue.length,
    scopeSignature,
    location.pathname,
    searchParams,
    chapterObj?.title,
    topicObj?.title,
    modeLabel,
    isRetryFlow,
  ]);

  function handleDraftChange(qid, val) {
    setDraftResponses((prev) => {
      const next = { ...prev };
      if (val === undefined || val === '' || (Array.isArray(val) && val.length === 0)) {
        delete next[qid];
      } else {
        next[qid] = val;
      }
      try {
        window.localStorage.setItem(DRAFTS_KEY, JSON.stringify(next));
      } catch {
        // Ignore quota errors
      }
      return next;
    });
  }

  function handleAttemptEvaluated(qid, payload) {
    if (isRetryFlow) {
      setRetryOverrides((prev) => {
        const next = { ...prev };
        if (!payload) delete next[qid];
        else next[qid] = payload;
        return next;
      });
    }
  }

  const summary = useMemo(
    () => computeSessionSummary({ queue, sessionResults: effectiveResults, subjects }),
    [queue, effectiveResults, subjects]
  );

  // Persistent chapter-wide progress across the whole subject (never inflated by repeat attempts)
  const persistentSubjectStats = useMemo(
    () => getSubjectPracticeStats(subject, fullCatalog, state.questionAttempts),
    [subject, fullCatalog, state.questionAttempts]
  );

  const persistentChapterBreakdown = useMemo(
    () => getSubjectChapterBreakdown(subject, fullCatalog, state.questionAttempts),
    [subject, fullCatalog, state.questionAttempts]
  );

  const backToConfigUrl = useMemo(() => {
    const p = new URLSearchParams();
    p.set('scope', scope);
    if (chapterId) p.set('chapter', chapterId);
    if (topicId) p.set('topic', topicId);
    if (topicsParam) p.set('topics', topicsParam);
    p.set('source', source);
    if (status !== 'all') p.set('status', status);
    if (order !== 'newest') p.set('order', order);
    if (year) p.set('year', year);
    if (difficulty) p.set('diff', difficulty);
    if (marks) p.set('marks', marks);
    if (qType) p.set('type', qType);
    return `/practice/${subjectId}?${p.toString()}`;
  }, [subjectId, scope, chapterId, topicId, topicsParam, source, status, order, year, difficulty, marks, qType]);

  function selectQuestion(qid) {
    const next = new URLSearchParams(searchParams);
    next.set('q', qid);
    next.delete('summary');
    next.delete('completed');
    setSearchParams(next);
    setMobilePaletteOpen(false);
  }

  function toggleSummaryView(open) {
    const next = new URLSearchParams(searchParams);
    if (open) next.set('summary', '1');
    else {
      next.delete('summary');
      next.delete('completed');
    }
    setSearchParams(next);
  }

  function launchFilteredFollowUp(idList, { retry = false } = {}) {
    if (!idList.length) return;
    const p = new URLSearchParams();
    p.set('scope', scope);
    if (chapterId) p.set('chapter', chapterId);
    if (topicId) p.set('topic', topicId);
    if (topicsParam) p.set('topics', topicsParam);
    p.set('source', source);
    p.set('order', order);
    p.set('ids', idList.join(','));
    if (retry) p.set('retry', '1');
    navigate(`/practice/${subjectId}/session?${p.toString()}`);
  }

  if (!subject) {
    return (
      <EmptyState
        title="Subject not found"
        description="Return to the Practice section to choose a GATE CSE subject."
        action={
          <Link to="/practice" className="px-4 py-2 rounded-lg text-xs font-medium bg-[#4F46E5] text-white">
            Back to Subjects
          </Link>
        }
      />
    );
  }

  if (queue.length === 0) {
    return (
      <div className="max-w-3xl mx-auto space-y-6">
        <nav aria-label="Breadcrumb" className="flex flex-wrap items-center gap-1.5 text-xs text-[#64748B] dark:text-[#94A3B8]">
          <Link to="/practice" className="hover:text-[#0F172A] dark:hover:text-[#F1F5F9]">Practice</Link>
          <span>→</span>
          <Link to={backToConfigUrl} className="hover:text-[#0F172A] dark:hover:text-[#F1F5F9]">{subject.name}</Link>
          <span>→</span>
          <span className="text-[#0F172A] dark:text-[#F1F5F9] font-medium">{modeLabel}</span>
        </nav>

        <EmptyState
          title="No questions in this selection"
          description="Either questions for these topics are not yet available or your active status/filters matched 0 questions."
          action={
            <Link
              to={backToConfigUrl}
              className="px-4 py-2 rounded-lg text-xs font-semibold bg-[#4F46E5] text-white"
            >
              Change Practice Scope & Filters
            </Link>
          }
        />
      </div>
    );
  }

  // Optional Progress Overview Screen (never mandatory to complete practice)
  if (showSummary) {
    return (
      <div className="max-w-4xl mx-auto space-y-6">
        <nav aria-label="Breadcrumb" className="flex flex-wrap items-center gap-1.5 text-xs text-[#64748B] dark:text-[#94A3B8]">
          <Link to="/practice" className="hover:text-[#0F172A] dark:hover:text-[#F1F5F9]">Practice</Link>
          <span>→</span>
          <Link to={backToConfigUrl} className="hover:text-[#0F172A] dark:hover:text-[#F1F5F9]">{subject.name}</Link>
          {chapterObj && (
            <>
              <span>→</span>
              <span>{chapterObj.title}</span>
            </>
          )}
          {topicObj && (
            <>
              <span>→</span>
              <span>{topicObj.title}</span>
            </>
          )}
          <span>→</span>
          <span className="font-semibold text-[#0F172A] dark:text-[#F1F5F9]">Progress Summary</span>
        </nav>

        <div className="rounded-2xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] p-6 sm:p-8 space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-5 border-b border-[#E2E8F0] dark:border-[#1F2937]">
            <div>
              <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#4F46E5] dark:text-[#818CF8] mb-1">
                <BarChart3 className="w-4 h-4" />
                <span>Practice Progress Summary</span>
              </div>
              <h1 className="text-2xl font-semibold tracking-tight text-[#0F172A] dark:text-[#F1F5F9]">
                {topicObj?.title || chapterObj?.title || subject.name} · {modeLabel}
              </h1>
            </div>

            <button
              type="button"
              onClick={() => toggleSummaryView(false)}
              className="self-start inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[#4F46E5] hover:bg-[#4338CA] text-xs font-semibold text-white transition-colors"
            >
              <ArrowLeft className="w-3.5 h-3.5" />
              <span>Continue Practicing</span>
            </button>
          </div>

          {/* Primary Persistent Progress vs Scored Accuracy Cards */}
          <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-3">
            {[
              {
                label: 'Solved / Total',
                value: `${persistentSubjectStats.solvedTotal}/${persistentSubjectStats.totalPlayable}`,
              },
              {
                label: 'Completion',
                value: formatCompletionPct(persistentSubjectStats.progressPct),
                tone: 'text-[#4F46E5] dark:text-[#818CF8]',
              },
              {
                label: 'PYQs Solved',
                value:
                  persistentSubjectStats.pyqCount > 0
                    ? `${persistentSubjectStats.pyqSolved}/${persistentSubjectStats.pyqCount}`
                    : '—',
              },
              {
                label: 'Practice Solved',
                value:
                  persistentSubjectStats.practiceCount > 0
                    ? `${persistentSubjectStats.practiceSolved}/${persistentSubjectStats.practiceCount}`
                    : '—',
              },
              {
                label: 'Independent',
                value: persistentSubjectStats.independentSolvedTotal,
                tone: 'text-emerald-600 dark:text-emerald-400',
              },
              {
                label: 'Hint-Assisted',
                value: persistentSubjectStats.hintAssistedTotal,
                tone: 'text-amber-600 dark:text-amber-400',
              },
              {
                label: 'Accuracy (Scored)',
                value:
                  persistentSubjectStats.accuracyPct !== null
                    ? formatCompletionPct(persistentSubjectStats.accuracyPct)
                    : '—',
                tone: 'text-[#10B981]',
              },
            ].map((item) => (
              <div
                key={item.label}
                className="rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] p-3.5"
              >
                <div className="text-[11px] font-medium text-[#64748B] dark:text-[#94A3B8]">
                  {item.label}
                </div>
                <div className={`mt-1 text-lg sm:text-xl font-semibold font-mono ${item.tone || 'text-[#0F172A] dark:text-[#F1F5F9]'}`}>
                  {item.value}
                </div>
              </div>
            ))}
          </div>

          {persistentChapterBreakdown.length > 0 && (
            <div className="space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 className="text-xs font-semibold uppercase tracking-wider text-[#64748B] dark:text-[#94A3B8]">
                  Chapter-wise Progress ({subject.name})
                </h2>
                <span className="text-[11px] text-[#64748B] dark:text-[#94A3B8]">
                  Unique correctly solved / total playable · Unscored excluded from accuracy
                </span>
              </div>
              <div className="divide-y divide-[#E2E8F0]/70 dark:divide-[#1F2937] rounded-xl border border-[#E2E8F0] dark:border-[#1F2937]">
                {persistentChapterBreakdown.map((ch) => (
                  <div key={ch.chapterId} className="px-4 py-3.5 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs">
                    <div className="space-y-1 min-w-0">
                      <div className="font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                        {ch.chapterTitle}
                      </div>
                      {ch.totalPlayable > 0 ? (
                        <div className="text-[11px] text-[#64748B] dark:text-[#94A3B8] flex flex-wrap items-center gap-x-2.5 gap-y-0.5">
                          <span>
                            PYQs:{' '}
                            <strong className="text-[#0F172A] dark:text-[#F1F5F9]">
                              {ch.pyqCount > 0
                                ? `${ch.pyqSolved}/${ch.pyqCount} (${formatCompletionPct(ch.pyqProgressPct)})`
                                : 'Not available yet'}
                            </strong>
                          </span>
                          <span>·</span>
                          <span>
                            Practice:{' '}
                            <strong className="text-[#0F172A] dark:text-[#F1F5F9]">
                              {ch.practiceCount > 0
                                ? `${ch.practiceSolved}/${ch.practiceCount} (${formatCompletionPct(ch.practiceProgressPct)})`
                                : 'Not available yet'}
                            </strong>
                          </span>
                          <span>·</span>
                          <span>
                            Independent: {ch.independentSolvedTotal} · Hint-assisted: {ch.hintAssistedTotal}
                          </span>
                          {ch.accuracyPct !== null && (
                            <>
                              <span>·</span>
                              <span>Accuracy: {formatCompletionPct(ch.accuracyPct)}</span>
                            </>
                          )}
                        </div>
                      ) : (
                        <div className="text-[11px] text-[#64748B] dark:text-[#94A3B8]">
                          Not available yet
                        </div>
                      )}
                    </div>

                    {ch.totalPlayable > 0 ? (
                      <div className="flex items-center gap-3 shrink-0">
                        <div className="w-28 h-1.5 rounded-full bg-[#F1F5F9] dark:bg-[#1A2234] overflow-hidden">
                          <div
                            className="h-full rounded-full bg-[#4F46E5] dark:bg-[#818CF8] transition-all duration-300"
                            style={{ width: `${ch.progressPct ?? 0}%` }}
                          />
                        </div>
                        <span className="font-mono font-semibold text-right text-[#0F172A] dark:text-[#F1F5F9] whitespace-nowrap">
                          {ch.solvedTotal}/{ch.totalPlayable} · {formatCompletionPct(ch.progressPct)}
                        </span>
                      </div>
                    ) : (
                      <span className="text-[11px] font-medium text-[#64748B] dark:text-[#94A3B8] shrink-0">
                        Not available yet
                      </span>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="flex flex-wrap items-center gap-3 pt-2">
            {summary.incorrectIds.length > 0 && (
              <button
                type="button"
                onClick={() => launchFilteredFollowUp(summary.incorrectIds, { retry: true })}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-[#EF4444] hover:bg-red-600 text-white transition-colors"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                <span>Retry Incorrect ({summary.incorrectIds.length})</span>
              </button>
            )}

            {summary.unattemptedIds.length > 0 && (
              <button
                type="button"
                onClick={() => launchFilteredFollowUp(summary.unattemptedIds)}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold border border-[#4F46E5] text-[#4F46E5] dark:text-[#818CF8] hover:bg-indigo-50/60 dark:hover:bg-indigo-950/30 transition-colors"
              >
                <ListChecks className="w-3.5 h-3.5" />
                <span>Practice Unsolved ({summary.unattemptedIds.length})</span>
              </button>
            )}

            <Link
              to={backToConfigUrl}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-medium border border-[#E2E8F0] dark:border-[#1F2937] text-[#0F172A] dark:text-[#F1F5F9] hover:bg-[#F8F9FC] dark:hover:bg-[#1A2234]"
            >
              <SlidersHorizontal className="w-3.5 h-3.5" />
              <span>Change Practice Scope</span>
            </Link>

            <Link
              to="/practice"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-medium text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]"
            >
              <span>All Subjects</span>
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const solvedPct = summary.progressPct ?? 0;

  const PaletteGrid = (
    <div className="space-y-3">
      <div className="grid grid-cols-5 gap-2">
        {queue.map((q, idx) => {
          const res = effectiveResults[q.id];
          const isCurrent = q.id === activeQuestion.id;
          const isBookmarked = state.bookmarks.questions.includes(q.id);
          const hasDraft = !res?.attempted && draftResponses[q.id] !== undefined;

          let cls =
            'border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#64748B] dark:text-[#94A3B8] hover:border-[#4F46E5]/60';
          if (res?.attempted) {
            if (res.unscored) {
              cls = 'border-amber-300 dark:border-amber-800 bg-amber-50 dark:bg-amber-950/30 text-amber-800 dark:text-amber-300';
            } else if (res.isCorrect) {
              cls = 'border-emerald-300 dark:border-emerald-800 bg-emerald-50 dark:bg-emerald-950/30 text-emerald-700 dark:text-emerald-300';
            } else {
              cls = 'border-red-300 dark:border-red-800 bg-red-50 dark:bg-red-950/30 text-red-700 dark:text-red-300';
            }
          } else if (hasDraft) {
            cls = 'border-indigo-300 dark:border-indigo-800 bg-indigo-50/40 dark:bg-indigo-950/20 text-[#4F46E5] dark:text-[#818CF8]';
          }

          return (
            <button
              key={q.id}
              type="button"
              onClick={() => selectQuestion(q.id)}
              title={`Q${idx + 1} · ${q.title}`}
              className={`relative h-9 rounded-lg border text-xs font-mono font-semibold flex items-center justify-center transition-all ${cls} ${
                isCurrent ? 'ring-2 ring-[#4F46E5] dark:ring-[#818CF8]' : ''
              }`}
            >
              <span>{idx + 1}</span>
              {isBookmarked && (
                <span className="absolute top-1 right-1 w-1.5 h-1.5 rounded-full bg-[#4F46E5] dark:bg-[#818CF8]" />
              )}
            </button>
          );
        })}
      </div>

      <div className="pt-2 border-t border-[#E2E8F0]/70 dark:border-[#1F2937] grid grid-cols-2 gap-1.5 text-[11px] text-[#64748B] dark:text-[#94A3B8]">
        <span className="inline-flex items-center gap-1.5">
          <CheckCircle2 className="w-3 h-3 text-[#10B981]" /> Correct ({summary.correct})
        </span>
        <span className="inline-flex items-center gap-1.5">
          <XCircle className="w-3 h-3 text-[#EF4444]" /> Incorrect ({summary.incorrect})
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-xs bg-amber-300 dark:bg-amber-700 inline-block" /> Practiced ({summary.unscoredAttempted})
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-xs border border-[#CBD5E1] dark:border-slate-700 inline-block" /> Unsolved ({summary.unattempted})
        </span>
      </div>
    </div>
  );

  return (
    <div className="space-y-5">
      {/* Breadcrumbs & Unrestricted Navigation Actions */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <nav aria-label="Breadcrumb" className="flex flex-wrap items-center gap-1.5 text-xs text-[#64748B] dark:text-[#94A3B8]">
          <Link to="/practice" className="hover:text-[#0F172A] dark:hover:text-[#F1F5F9] font-medium">
            Practice
          </Link>
          <span>→</span>
          <Link to={`/practice/${subject.id}`} className="hover:text-[#0F172A] dark:hover:text-[#F1F5F9]">
            {subject.name}
          </Link>
          {chapterObj && (
            <>
              <span>→</span>
              <Link
                to={`/practice/${subject.id}?scope=chapter&chapter=${chapterObj.id}&source=${source}`}
                className="hover:text-[#0F172A] dark:hover:text-[#F1F5F9]"
              >
                {chapterObj.title}
              </Link>
            </>
          )}
          {topicObj && (
            <>
              <span>→</span>
              <Link to={backToConfigUrl} className="hover:text-[#0F172A] dark:hover:text-[#F1F5F9]">
                {topicObj.title}
              </Link>
            </>
          )}
          <span>→</span>
          <span className="font-semibold text-[#0F172A] dark:text-[#F1F5F9]">{modeLabel}</span>
        </nav>

        <div className="flex flex-wrap items-center gap-2">
          <Link
            to={backToConfigUrl}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-xs font-medium text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Back to Topics</span>
          </Link>

          <Link
            to={`/practice/${subject.id}`}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-xs font-medium text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]"
          >
            <SlidersHorizontal className="w-3.5 h-3.5" />
            <span>Change Scope</span>
          </Link>

          <button
            type="button"
            onClick={() => setPaletteOpen((v) => !v)}
            className="hidden lg:inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-xs font-medium text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]"
          >
            <LayoutGrid className="w-3.5 h-3.5" />
            <span>{paletteOpen ? 'Hide Palette' : 'Question Palette'}</span>
          </button>

          <button
            type="button"
            onClick={() => setMobilePaletteOpen(true)}
            className="lg:hidden inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-xs font-medium text-[#0F172A] dark:text-[#F1F5F9]"
          >
            <LayoutGrid className="w-3.5 h-3.5" />
            <span>Questions ({activeIndex + 1}/{queue.length})</span>
          </button>

          <button
            type="button"
            onClick={() => toggleSummaryView(true)}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-xs font-medium text-[#0F172A] dark:text-[#F1F5F9] hover:border-[#4F46E5] dark:hover:border-[#818CF8] transition-colors"
          >
            <BarChart3 className="w-3.5 h-3.5 text-[#4F46E5] dark:text-[#818CF8]" />
            <span>Progress Overview</span>
          </button>
        </div>
      </div>

      {/* Calm Auto-Saved Practice Progress Bar */}
      <div className="rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] px-4 py-2.5 flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex flex-wrap items-center gap-3 text-[#64748B] dark:text-[#94A3B8]">
          <span className="font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
            Question {activeIndex + 1} of {queue.length}
          </span>
          <span>·</span>
          <span>
            {summary.correct} / {queue.length} solved ({formatCompletionPct(summary.progressPct)})
          </span>
        </div>
        <div className="flex items-center gap-2.5">
          <div className="w-28 h-1.5 rounded-full bg-[#F1F5F9] dark:bg-[#1A2234] overflow-hidden">
            <div
              className="h-full rounded-full bg-[#10B981] transition-all duration-300"
              style={{ width: `${solvedPct}%` }}
            />
          </div>
          <span className="font-mono font-medium text-[#0F172A] dark:text-[#F1F5F9]">
            {formatCompletionPct(summary.progressPct)}
          </span>
        </div>
      </div>

      {/* Workspace: Optional Question Palette + Unrestricted QuestionEngine */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
        {paletteOpen && (
          <aside className="hidden lg:block lg:col-span-3 lg:sticky lg:top-20 rounded-2xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] p-4 space-y-3">
            <div className="text-xs font-semibold text-[#0F172A] dark:text-[#F1F5F9] flex items-center justify-between">
              <span>Questions</span>
              <span className="text-[11px] font-mono text-[#64748B]">{queue.length} total</span>
            </div>
            {PaletteGrid}
          </aside>
        )}

        <div className={paletteOpen ? 'lg:col-span-9 min-w-0' : 'lg:col-span-12 max-w-4xl mx-auto w-full min-w-0'}>
          <QuestionEngine
            question={activeQuestion}
            index={activeIndex}
            total={queue.length}
            retryMode={isRetryFlow && !retryOverrides[activeQuestion.id]}
            sessionAttemptOverride={isRetryFlow ? retryOverrides[activeQuestion.id] || null : null}
            draftResponse={draftResponses[activeQuestion.id]}
            onDraftChange={handleDraftChange}
            onAttemptEvaluated={handleAttemptEvaluated}
            onPrev={activeIndex > 0 ? () => selectQuestion(queue[activeIndex - 1].id) : undefined}
            onNext={activeIndex < queue.length - 1 ? () => selectQuestion(queue[activeIndex + 1].id) : undefined}
            hasPrev={activeIndex > 0}
            hasNext={activeIndex < queue.length - 1}
          />
        </div>
      </div>

      {/* Mobile Palette Drawer */}
      {mobilePaletteOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex justify-end">
          <div
            className="fixed inset-0 bg-slate-950/50 backdrop-blur-xs"
            onClick={() => setMobilePaletteOpen(false)}
          />
          <div className="relative w-full max-w-xs h-full bg-white dark:bg-[#111827] border-l border-[#E2E8F0] dark:border-[#1F2937] p-4 flex flex-col">
            <div className="flex items-center justify-between pb-3 mb-3 border-b border-[#E2E8F0] dark:border-[#1F2937]">
              <span className="text-sm font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                Questions ({queue.length})
              </span>
              <button
                type="button"
                onClick={() => setMobilePaletteOpen(false)}
                className="p-1 text-[#64748B] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="overflow-y-auto flex-1">{PaletteGrid}</div>
          </div>
        </div>
      )}
    </div>
  );
}
