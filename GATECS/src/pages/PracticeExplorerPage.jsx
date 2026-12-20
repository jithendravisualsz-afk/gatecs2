import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import {
  SlidersHorizontal,
  CheckCircle2,
  XCircle,
  Circle,
  Bookmark,
  X,
  PanelLeft,
  List,
  FileCheck2,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { dataService } from '../services/dataService';
import { QuestionEngine } from '../components/QuestionEngine';
import { EmptyState } from '../components/StateViews';

export function PracticeExplorerPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const {
    state,
    privateLaOverlays,
    allowPrivateStudyActive,
  } = useApp();

  const subjects = dataService.getSubjects();
  const runtimeOpts = useMemo(
    () => ({ privateOverlays: privateLaOverlays, allowPrivateStudy: allowPrivateStudyActive }),
    [privateLaOverlays, allowPrivateStudyActive]
  );

  const [subjectId, setSubjectId] = useState(searchParams.get('subject') || '');
  const [chapterId, setChapterId] = useState(searchParams.get('chapter') || '');
  const [topicId, setTopicId] = useState(searchParams.get('topic') || '');
  const [year, setYear] = useState(searchParams.get('year') || '');
  const [qType, setQType] = useState('');
  const [marks, setMarks] = useState('');
  const [difficulty, setDifficulty] = useState('');
  const [availability, setAvailability] = useState('all');
  const [statusFilter, setStatusFilter] = useState('all');

  const [moreFiltersOpen, setMoreFiltersOpen] = useState(false);
  const [desktopShowList, setDesktopShowList] = useState(true);
  const [mobileDrawerOpen, setMobileDrawerOpen] = useState(false);
  const moreRef = useRef(null);

  const selectedId = searchParams.get('q') || '';

  useEffect(() => {
    function handleOutside(e) {
      if (moreRef.current && !moreRef.current.contains(e.target)) {
        setMoreFiltersOpen(false);
      }
    }
    if (moreFiltersOpen) {
      document.addEventListener('mousedown', handleOutside);
      return () => document.removeEventListener('mousedown', handleOutside);
    }
  }, [moreFiltersOpen]);

  const activeSubject = useMemo(
    () => (subjectId ? dataService.getSubjectById(subjectId) : null),
    [subjectId]
  );

  const availableChapters = activeSubject ? activeSubject.chapters : [];
  const availableTopics = useMemo(() => {
    if (chapterId && activeSubject) {
      return activeSubject.chapters.find((c) => c.id === chapterId)?.topics || [];
    }
    if (activeSubject) {
      return activeSubject.chapters.flatMap((c) => c.topics);
    }
    return [];
  }, [activeSubject, chapterId]);

  const verifiedYears = useMemo(() => dataService.getCatalogYears(), []);

  const filteredQuestions = useMemo(() => {
    const base = dataService.getPracticeCatalog(
      {
        subjectId: subjectId || undefined,
        chapterId: chapterId || undefined,
        topicId: topicId || undefined,
        year: year || undefined,
        type: qType || undefined,
        marks: marks || undefined,
        difficulty: difficulty || undefined,
        availability: availability !== 'all' ? availability : undefined,
      },
      runtimeOpts
    );
    return base.filter((q) => {
      const attempt = state.questionAttempts[q.id];
      const isSolved = Boolean(attempt?.attempted);
      const isIncorrect = Boolean(attempt?.attempted && !attempt?.isCorrect);
      const isBookmarked = state.bookmarks.questions.includes(q.id);

      if (statusFilter === 'solved' && !isSolved) return false;
      if (statusFilter === 'unsolved' && (isSolved || q.playable === false)) return false;
      if (statusFilter === 'bookmarked' && !isBookmarked) return false;
      if (statusFilter === 'incorrect' && !isIncorrect) return false;

      return true;
    });
  }, [
    subjectId,
    chapterId,
    topicId,
    year,
    qType,
    marks,
    difficulty,
    availability,
    statusFilter,
    runtimeOpts,
    state.questionAttempts,
    state.bookmarks.questions,
  ]);

  const counts = useMemo(
    () => dataService.getPilotSummaryCounts(filteredQuestions),
    [filteredQuestions]
  );

  const activeIndex = useMemo(() => {
    if (filteredQuestions.length === 0) return -1;
    const found = filteredQuestions.findIndex((q) => q.id === selectedId);
    return found >= 0 ? found : 0;
  }, [filteredQuestions, selectedId]);

  const activeQuestion = activeIndex >= 0 ? filteredQuestions[activeIndex] : null;

  // Keep selected question synchronized with URL (?q=...) so refresh preserves it
  function selectQuestion(qId) {
    const next = new URLSearchParams(searchParams);
    next.set('q', qId);
    setSearchParams(next, { replace: true });
    setMobileDrawerOpen(false);
  }

  useEffect(() => {
    if (activeQuestion && searchParams.get('q') !== activeQuestion.id) {
      const next = new URLSearchParams(searchParams);
      next.set('q', activeQuestion.id);
      setSearchParams(next, { replace: true });
    }
  }, [activeQuestion, searchParams, setSearchParams]);

  // Removable active filter chips
  const activeChips = [];
  if (chapterId) {
    const ch = availableChapters.find((c) => c.id === chapterId);
    if (ch) activeChips.push({ key: 'chapter', label: ch.title, clear: () => setChapterId('') });
  }
  if (year) {
    activeChips.push({
      key: 'year',
      label:
        year === 'sample'
          ? 'Sample Practice'
          : year === 'demo'
          ? 'Original Demos'
          : `GATE ${year}`,
      clear: () => setYear(''),
    });
  }
  if (difficulty) {
    activeChips.push({
      key: 'difficulty',
      label: `Difficulty: ${difficulty}`,
      clear: () => setDifficulty(''),
    });
  }
  if (availability !== 'all') {
    activeChips.push({
      key: 'availability',
      label: availability === 'playable' ? 'Playable Only' : 'PYQ Metadata Only',
      clear: () => setAvailability('all'),
    });
  }
  if (marks) {
    activeChips.push({ key: 'marks', label: `${marks} Mark${marks === '2' ? 's' : ''}`, clear: () => setMarks('') });
  }
  if (statusFilter !== 'all') {
    const labels = {
      unsolved: 'Unsolved',
      solved: 'Solved',
      bookmarked: 'Bookmarked',
      incorrect: 'Incorrect',
    };
    activeChips.push({
      key: 'status',
      label: labels[statusFilter],
      clear: () => setStatusFilter('all'),
    });
  }

  const advancedFilterCount = activeChips.length;

  function resetAll() {
    setSubjectId('');
    setChapterId('');
    setTopicId('');
    setYear('');
    setQType('');
    setMarks('');
    setDifficulty('');
    setAvailability('all');
    setStatusFilter('all');
    setSearchParams({});
  }

  const QuestionListContent = (
    <div className="divide-y divide-[#E2E8F0]/70 dark:divide-[#1F2937]">
      {filteredQuestions.map((q, idx) => {
        const isActive = activeQuestion?.id === q.id;
        const attempt = state.questionAttempts[q.id];
        const bookmarked = state.bookmarks.questions.includes(q.id);
        const sub = dataService.getSubjectById(q.subjectId);
        const isMetaOnly = q.playable === false || q.recordKind === 'pyq_metadata_only';
        const isDemo = q.recordKind === 'original_demo';
        const isPriv = q.recordKind === 'pyq_private_local';

        return (
          <button
            key={q.id}
            type="button"
            onClick={() => selectQuestion(q.id)}
            className={`w-full text-left px-4 py-3 transition-colors flex items-start justify-between gap-2.5 ${
              isActive
                ? 'bg-[#F1F5F9] dark:bg-[#1A2234] border-l-2 border-[#4F46E5] dark:border-[#818CF8]'
                : 'hover:bg-[#F8F9FC] dark:hover:bg-[#1A2234]/40'
            }`}
          >
            <div className="flex items-start gap-2.5 min-w-0">
              <span className="mt-0.5 shrink-0">
                {attempt?.attempted ? (
                  attempt.isCorrect ? (
                    <CheckCircle2 className="w-4 h-4 text-[#10B981]" />
                  ) : (
                    <XCircle className="w-4 h-4 text-[#EF4444]" />
                  )
                ) : (
                  <Circle className={`w-4 h-4 ${isMetaOnly ? 'text-amber-400/70 dark:text-amber-500/60' : 'text-slate-300 dark:text-slate-600'}`} />
                )}
              </span>
              <div className="min-w-0">
                <div className="text-xs font-medium text-[#0F172A] dark:text-[#F1F5F9] truncate">
                  {idx + 1}. {q.title}
                </div>
                <div className="flex flex-wrap items-center gap-1.5 mt-1 text-[11px] text-[#64748B] dark:text-[#94A3B8]">
                  <span className="font-semibold text-[#4F46E5] dark:text-[#818CF8]">
                    {q.type || q.official?.declaredType}
                  </span>
                  <span>·</span>
                  <span>{q.marks || q.official?.declaredMarks}M</span>
                  <span>·</span>
                  <span
                    className={
                      isDemo
                        ? 'text-[#4F46E5] dark:text-[#818CF8] font-medium'
                        : isPriv
                        ? q.verification?.keyVerified
                          ? 'text-emerald-600 dark:text-emerald-400 font-medium'
                          : 'text-[#64748B] dark:text-[#94A3B8] font-medium'
                        : isMetaOnly
                        ? q.verification?.keyVerified
                          ? 'text-emerald-600 dark:text-emerald-400 font-medium'
                          : 'text-amber-600 dark:text-amber-400 font-medium'
                        : ''
                    }
                  >
                    {isDemo
                      ? 'Demo'
                      : isPriv
                      ? `GATE ${q.year}`
                      : isMetaOnly
                      ? q.verification?.keyVerified
                        ? 'Meta · Keyed'
                        : 'Meta · Unkeyed'
                      : sub?.shortName}
                  </span>
                </div>
              </div>
            </div>
            {bookmarked && (
              <Bookmark className="w-3.5 h-3.5 text-[#4F46E5] dark:text-[#818CF8] fill-current shrink-0 mt-0.5" />
            )}
          </button>
        );
      })}
    </div>
  );

  return (
    <div className="space-y-5">
      {/* Breadcrumb back to Subject Practice Landing */}
      <nav aria-label="Breadcrumb" className="flex flex-wrap items-center gap-1.5 text-xs text-[#64748B] dark:text-[#94A3B8]">
        <Link to="/practice" className="hover:text-[#0F172A] dark:hover:text-[#F1F5F9] font-medium transition-colors">
          Practice
        </Link>
        <span>→</span>
        <span className="font-semibold text-[#0F172A] dark:text-[#F1F5F9]">Question Explorer</span>
      </nav>

      {/* Compact Top Toolbar */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2">
          <select
            value={subjectId}
            onChange={(e) => {
              const val = e.target.value;
              setSubjectId(val);
              setChapterId('');
              setTopicId('');
              const next = new URLSearchParams(searchParams);
              if (val) next.set('subject', val);
              else next.delete('subject');
              setSearchParams(next, { replace: true });
            }}
            aria-label="Filter by subject"
            className="px-3 py-1.5 text-xs font-medium rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#0F172A] dark:text-[#F1F5F9] focus:outline-none focus:ring-2 focus:ring-[#4F46E5]"
          >
            <option value="">All Subjects</option>
            {subjects.map((s) => (
              <option key={s.id} value={s.id}>
                {s.shortName}
              </option>
            ))}
          </select>

          <select
            value={topicId}
            disabled={!activeSubject}
            onChange={(e) => setTopicId(e.target.value)}
            aria-label="Filter by topic"
            className="px-3 py-1.5 text-xs font-medium rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#0F172A] dark:text-[#F1F5F9] disabled:opacity-45 focus:outline-none focus:ring-2 focus:ring-[#4F46E5] max-w-[200px]"
          >
            <option value="">All Topics</option>
            {availableTopics.map((t) => (
              <option key={t.id} value={t.id}>
                {t.title}
              </option>
            ))}
          </select>

          <select
            value={qType}
            onChange={(e) => setQType(e.target.value)}
            aria-label="Filter by question type"
            className="px-3 py-1.5 text-xs font-medium rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#0F172A] dark:text-[#F1F5F9] focus:outline-none focus:ring-2 focus:ring-[#4F46E5]"
          >
            <option value="">All Types</option>
            <option value="MCQ">MCQ</option>
            <option value="MSQ">MSQ</option>
            <option value="NAT">NAT</option>
          </select>

          {/* More Filters Popover */}
          <div className="relative" ref={moreRef}>
            <button
              type="button"
              onClick={() => setMoreFiltersOpen((v) => !v)}
              className={`inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium rounded-lg border transition-colors ${
                moreFiltersOpen || advancedFilterCount > 0
                  ? 'border-[#4F46E5] dark:border-[#818CF8] bg-[#F1F5F9] dark:bg-[#1A2234] text-[#4F46E5] dark:text-[#818CF8]'
                  : 'border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]'
              }`}
            >
              <SlidersHorizontal className="w-3.5 h-3.5" />
              <span>More Filters</span>
              {advancedFilterCount > 0 && (
                <span className="px-1.5 py-0.2 rounded-full bg-[#4F46E5] text-white text-[10px]">
                  {advancedFilterCount}
                </span>
              )}
            </button>

            {moreFiltersOpen && (
              <div className="absolute left-0 mt-2 w-72 rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] shadow-xl p-4 space-y-3 z-30">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                    Additional Filters
                  </span>
                  <button
                    type="button"
                    onClick={resetAll}
                    className="text-[11px] text-[#4F46E5] dark:text-[#818CF8] hover:underline"
                  >
                    Reset all
                  </button>
                </div>

                <div>
                  <label className="block text-[11px] font-medium text-[#64748B] dark:text-[#94A3B8] mb-1">
                    Chapter
                  </label>
                  <select
                    value={chapterId}
                    disabled={!activeSubject}
                    onChange={(e) => {
                      setChapterId(e.target.value);
                      setTopicId('');
                    }}
                    className="w-full px-2.5 py-1.5 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9] disabled:opacity-45"
                  >
                    <option value="">All Chapters</option>
                    {availableChapters.map((c) => (
                      <option key={c.id} value={c.id}>
                        {c.title}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="grid grid-cols-2 gap-2">
                  <div>
                    <label className="block text-[11px] font-medium text-[#64748B] dark:text-[#94A3B8] mb-1">
                      Source / Year
                    </label>
                    <select
                      value={year}
                      onChange={(e) => setYear(e.target.value)}
                      className="w-full px-2.5 py-1.5 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9]"
                    >
                      <option value="">All Sources</option>
                      <option value="sample">Sample Practice</option>
                      <option value="demo">Original Demos</option>
                      {verifiedYears.map((y) => (
                        <option key={y} value={y}>
                          GATE {y} (Meta)
                        </option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <label className="block text-[11px] font-medium text-[#64748B] dark:text-[#94A3B8] mb-1">
                      Marks
                    </label>
                    <select
                      value={marks}
                      onChange={(e) => setMarks(e.target.value)}
                      className="w-full px-2.5 py-1.5 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9]"
                    >
                      <option value="">Any</option>
                      <option value="1">1 Mark</option>
                      <option value="2">2 Marks</option>
                    </select>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-2">
                  <div>
                    <label className="block text-[11px] font-medium text-[#64748B] dark:text-[#94A3B8] mb-1">
                      Difficulty
                    </label>
                    <select
                      value={difficulty}
                      onChange={(e) => setDifficulty(e.target.value)}
                      className="w-full px-2.5 py-1.5 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9]"
                    >
                      <option value="">Any</option>
                      <option value="easy">Easy</option>
                      <option value="medium">Medium</option>
                      <option value="hard">Hard</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-[11px] font-medium text-[#64748B] dark:text-[#94A3B8] mb-1">
                      Record Kind
                    </label>
                    <select
                      value={availability}
                      onChange={(e) => setAvailability(e.target.value)}
                      className="w-full px-2.5 py-1.5 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9]"
                    >
                      <option value="all">All Records</option>
                      <option value="playable">Playable Only</option>
                      <option value="metadata_only">PYQ Metadata</option>
                    </select>
                  </div>
                </div>

                <div>
                  <label className="block text-[11px] font-medium text-[#64748B] dark:text-[#94A3B8] mb-1">
                    Status
                  </label>
                  <select
                    value={statusFilter}
                    onChange={(e) => setStatusFilter(e.target.value)}
                    className="w-full px-2.5 py-1.5 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9]"
                  >
                    <option value="all">All Questions</option>
                    <option value="unsolved">Unsolved</option>
                    <option value="solved">Solved</option>
                    <option value="bookmarked">Bookmarked</option>
                    <option value="incorrect">Incorrectly Answered</option>
                  </select>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Right: Mobile List Drawer Trigger + Desktop Split/Focus Toggle */}
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => setMobileDrawerOpen(true)}
            className="lg:hidden inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#0F172A] dark:text-[#F1F5F9]"
          >
            <List className="w-3.5 h-3.5" />
            <span>Questions ({filteredQuestions.length})</span>
          </button>

          <button
            type="button"
            onClick={() => setDesktopShowList((v) => !v)}
            className="hidden lg:inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9] transition-colors"
          >
            <PanelLeft className="w-3.5 h-3.5" />
            <span>{desktopShowList ? 'Focused Mode' : `Show List (${filteredQuestions.length})`}</span>
          </button>
        </div>
      </div>

      {/* Removable Active Filter Chips (only shown when needed) */}
      {activeChips.length > 0 && (
        <div className="flex flex-wrap items-center gap-2">
          {activeChips.map((chip) => (
            <button
              key={chip.key}
              type="button"
              onClick={chip.clear}
              className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-[#F1F5F9] dark:bg-[#1A2234] text-[#0F172A] dark:text-[#F1F5F9] hover:bg-slate-200 dark:hover:bg-slate-800 transition-colors"
            >
              <span>{chip.label}</span>
              <X className="w-3 h-3 text-[#64748B]" />
            </button>
          ))}
        </div>
      )}

      {/* Accurate Playable vs Metadata-Only Count Summary */}
      {(counts.metadataOnlyCount > 0 || counts.privatePyqCount > 0) && (
        <div className="rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] px-4 py-2.5 text-xs flex flex-wrap items-center justify-between gap-2 text-[#64748B] dark:text-[#94A3B8]">
          <div>
            <span className="font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
              {counts.playableCount} Playable Questions
            </span>{' '}
            ({counts.privatePyqCount > 0 ? `${counts.privatePyqCount} PYQs · ` : ''}
            {counts.sampleCount} Sample Practice · {counts.demoCount} Original Demos)
            {counts.metadataOnlyCount > 0 && (
              <>
                <span className="mx-2 text-[#CBD5E1] dark:text-slate-700">|</span>
                <span className="font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                  {counts.metadataOnlyCount} Official PYQ Metadata Records
                </span>{' '}
                ({counts.keyVerifiedPyqCount} Key Verified · {counts.unkeyedPyqCount} Community/Unkeyed)
              </>
            )}
          </div>
          {counts.diagramQuarantinedCount > 0 && (
            <span className="text-[11px] text-amber-700 dark:text-amber-300">
              {counts.diagramQuarantinedCount} flagged for diagram review
            </span>
          )}
        </div>
      )}

      {/* Main Content */}
      {filteredQuestions.length === 0 ? (
        <EmptyState
          icon={FileCheck2}
          title="No questions match these filters"
          description="Adjust your subject, type, or status filters to see questions."
          action={
            <button
              type="button"
              onClick={resetAll}
              className="px-4 py-2 rounded-lg text-xs font-medium bg-[#4F46E5] text-white"
            >
              Reset Filters
            </button>
          }
        />
      ) : (
        <div className={desktopShowList ? 'grid grid-cols-1 lg:grid-cols-12 gap-6 items-start' : 'max-w-3xl mx-auto'}>
          {/* Desktop Collapsible Question List */}
          {desktopShowList && (
            <aside className="hidden lg:flex lg:col-span-4 flex-col rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] overflow-hidden max-h-[calc(100vh-11rem)]">
              <div className="px-4 py-3 border-b border-[#E2E8F0] dark:border-[#1F2937] text-xs font-semibold text-[#64748B] dark:text-[#94A3B8]">
                Questions ({filteredQuestions.length})
              </div>
              <div className="overflow-y-auto">{QuestionListContent}</div>
            </aside>
          )}

          {/* Active Question */}
          <div className={desktopShowList ? 'lg:col-span-8' : 'w-full'}>
            {activeQuestion && (
              <QuestionEngine
                question={activeQuestion}
                index={activeIndex}
                total={filteredQuestions.length}
                hasPrev={activeIndex > 0}
                hasNext={activeIndex < filteredQuestions.length - 1}
                onSelectQuestion={selectQuestion}
                onPrev={() => {
                  const prevQ = filteredQuestions[activeIndex - 1];
                  if (prevQ) selectQuestion(prevQ.id);
                }}
                onNext={() => {
                  const nextQ = filteredQuestions[activeIndex + 1];
                  if (nextQ) selectQuestion(nextQ.id);
                }}
              />
            )}
          </div>
        </div>
      )}

      {/* Mobile Question List Drawer */}
      {mobileDrawerOpen && (
        <div
          className="fixed inset-0 z-50 lg:hidden bg-slate-950/50 flex justify-end"
          onClick={() => setMobileDrawerOpen(false)}
        >
          <div
            className="w-80 max-w-[85vw] h-full bg-white dark:bg-[#111827] border-l border-[#E2E8F0] dark:border-[#1F2937] flex flex-col"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="px-4 py-3.5 border-b border-[#E2E8F0] dark:border-[#1F2937] flex items-center justify-between">
              <span className="text-sm font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                Questions ({filteredQuestions.length})
              </span>
              <button
                type="button"
                onClick={() => setMobileDrawerOpen(false)}
                className="p-1 rounded-md text-[#64748B]"
                aria-label="Close question list"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="flex-1 overflow-y-auto">{QuestionListContent}</div>
          </div>
        </div>
      )}
    </div>
  );
}
