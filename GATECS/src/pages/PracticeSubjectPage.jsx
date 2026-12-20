import React, { useEffect, useMemo, useState } from 'react';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import {
  ArrowRight,
  BookOpenCheck,
  CheckSquare,
  ChevronDown,
  ChevronRight,
  Compass,
  FileText,
  Layers,
  Play,
  SlidersHorizontal,
  Square,
  MinusSquare,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { dataService } from '../services/dataService';
import { getSubjectTheme } from '../data/subjectThemes';
import { SubjectIllustration } from '../components/SubjectIllustration';
import { EmptyState } from '../components/StateViews';
import {
  buildPracticeSessionQueue,
  formatCompletionPct,
  getChapterPracticeStats,
  getSubjectPracticeStats,
  getTopicPracticeStats,
  readPracticeResume,
  resolveScopeTopicIds,
} from '../utils/practiceSession';

export function PracticeSubjectPage() {
  const { subjectId } = useParams();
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

  const fullCatalog = useMemo(
    () => dataService.getPracticeCatalog({ subjectId }, runtimeOpts),
    [subjectId, runtimeOpts]
  );

  const subjectStats = useMemo(
    () => getSubjectPracticeStats(subject, fullCatalog, state.questionAttempts),
    [subject, fullCatalog, state.questionAttempts]
  );

  // Derive controlled URL state (preserves browser back/forward navigation)
  const urlTopic = searchParams.get('topic') || '';
  const urlChapter = searchParams.get('chapter') || '';
  const urlTopicsParam = searchParams.get('topics') || '';
  const urlScope = searchParams.get('scope') || (urlTopic ? 'topic' : urlChapter ? 'chapter' : urlTopicsParam ? 'custom' : 'subject');

  const defaultSource = subjectStats.pyqCount > 0 ? 'pyq' : subjectStats.practiceCount > 0 ? 'practice' : 'pyq';
  const source = searchParams.get('source') || defaultSource;
  const status = searchParams.get('status') || 'all';
  const order = searchParams.get('order') || 'newest';
  const year = searchParams.get('year') || '';
  const difficulty = searchParams.get('diff') || '';
  const marks = searchParams.get('marks') || '';
  const qType = searchParams.get('type') || '';

  const allSubjectTopicIds = useMemo(
    () => (subject ? subject.chapters.flatMap((c) => c.topics.map((t) => t.id)) : []),
    [subject]
  );

  const selectedTopicIds = useMemo(() => {
    if (urlTopicsParam) {
      return urlTopicsParam.split(',').filter((id) => allSubjectTopicIds.includes(id));
    }
    return resolveScopeTopicIds({
      subjects,
      scope: urlScope,
      subjectId,
      chapterId: urlChapter,
      topicId: urlTopic,
      selectedTopicIds: [],
    });
  }, [urlTopicsParam, urlScope, subjects, subjectId, urlChapter, urlTopic, allSubjectTopicIds]);

  const [expandedChapters, setExpandedChapters] = useState({});
  const [advancedOpen, setAdvancedOpen] = useState(Boolean(year || difficulty || marks || qType));

  useEffect(() => {
    if (!subject) return;
    setExpandedChapters((prev) => {
      const next = { ...prev };
      subject.chapters.forEach((ch, idx) => {
        if (next[ch.id] === undefined) {
          const chStats = getChapterPracticeStats(ch, fullCatalog, state.questionAttempts);
          next[ch.id] =
            (urlChapter && ch.id === urlChapter) ||
            (urlTopic && ch.topics.some((t) => t.id === urlTopic)) ||
            chStats.totalPlayable > 0 ||
            idx === 0;
        }
      });
      return next;
    });
  }, [subject, urlChapter, urlTopic]);

  function updateParams(updates) {
    const next = new URLSearchParams(searchParams);
    for (const [k, v] of Object.entries(updates)) {
      if (v === null || v === undefined || v === '') next.delete(k);
      else next.set(k, String(v));
    }
    setSearchParams(next, { replace: true });
  }

  function setScopeSubject() {
    updateParams({ scope: 'subject', chapter: null, topic: null, topics: null });
  }

  function setScopeChapter(chId) {
    setExpandedChapters((prev) => ({ ...prev, [chId]: true }));
    updateParams({ scope: 'chapter', chapter: chId, topic: null, topics: null });
  }

  function setScopeTopic(chId, tId) {
    setExpandedChapters((prev) => ({ ...prev, [chId]: true }));
    updateParams({ scope: 'topic', chapter: chId, topic: tId, topics: null });
  }

  function toggleCustomTopic(tId) {
    const set = new Set(urlScope === 'custom' ? selectedTopicIds : selectedTopicIds);
    if (set.has(tId)) set.delete(tId);
    else set.add(tId);
    updateParams({
      scope: 'custom',
      chapter: null,
      topic: null,
      topics: Array.from(set).join(','),
    });
  }

  function toggleCustomChapter(ch) {
    const chTopicIds = ch.topics.map((t) => t.id);
    const curSet = new Set(urlScope === 'custom' ? selectedTopicIds : selectedTopicIds);
    const allChecked = chTopicIds.every((id) => curSet.has(id));
    if (allChecked) {
      chTopicIds.forEach((id) => curSet.delete(id));
    } else {
      chTopicIds.forEach((id) => curSet.add(id));
    }
    setExpandedChapters((prev) => ({ ...prev, [ch.id]: true }));
    updateParams({
      scope: 'custom',
      chapter: null,
      topic: null,
      topics: Array.from(curSet).join(','),
    });
  }

  function handleSelectAllTopics() {
    updateParams({
      scope: 'custom',
      chapter: null,
      topic: null,
      topics: allSubjectTopicIds.join(','),
    });
  }

  function handleDeselectAllTopics() {
    updateParams({
      scope: 'custom',
      chapter: null,
      topic: null,
      topics: '',
    });
  }

  // Live queues for PYQs and Practice Questions under currently configured scope + filters
  const pyqQueueForScope = useMemo(() => {
    if (!subject) return [];
    return buildPracticeSessionQueue({
      catalog: fullCatalog,
      subjects,
      scope: urlScope,
      subjectId: subject.id,
      chapterId: urlChapter,
      topicId: urlTopic,
      selectedTopicIds,
      source: 'pyq',
      status,
      order,
      year,
      difficulty,
      marks,
      type: qType,
      questionAttempts: state.questionAttempts,
      bookmarks: state.bookmarks.questions,
    });
  }, [
    subject,
    fullCatalog,
    subjects,
    urlScope,
    urlChapter,
    urlTopic,
    selectedTopicIds,
    status,
    order,
    year,
    difficulty,
    marks,
    qType,
    state.questionAttempts,
    state.bookmarks.questions,
  ]);

  const practiceQueueForScope = useMemo(() => {
    if (!subject) return [];
    return buildPracticeSessionQueue({
      catalog: fullCatalog,
      subjects,
      scope: urlScope,
      subjectId: subject.id,
      chapterId: urlChapter,
      topicId: urlTopic,
      selectedTopicIds,
      source: 'practice',
      status,
      order,
      year,
      difficulty,
      marks,
      type: qType,
      questionAttempts: state.questionAttempts,
      bookmarks: state.bookmarks.questions,
    });
  }, [
    subject,
    fullCatalog,
    subjects,
    urlScope,
    urlChapter,
    urlTopic,
    selectedTopicIds,
    status,
    order,
    year,
    difficulty,
    marks,
    qType,
    state.questionAttempts,
    state.bookmarks.questions,
  ]);

  const activeQueue = source === 'practice' ? practiceQueueForScope : pyqQueueForScope;

  // Unfiltered scope counts for each mode card
  const rawScopePyqCount = useMemo(() => {
    if (!subject) return 0;
    return buildPracticeSessionQueue({
      catalog: fullCatalog,
      subjects,
      scope: urlScope,
      subjectId: subject.id,
      chapterId: urlChapter,
      topicId: urlTopic,
      selectedTopicIds,
      source: 'pyq',
    }).length;
  }, [subject, fullCatalog, subjects, urlScope, urlChapter, urlTopic, selectedTopicIds]);

  const rawScopePracticeCount = useMemo(() => {
    if (!subject) return 0;
    return buildPracticeSessionQueue({
      catalog: fullCatalog,
      subjects,
      scope: urlScope,
      subjectId: subject.id,
      chapterId: urlChapter,
      topicId: urlTopic,
      selectedTopicIds,
      source: 'practice',
    }).length;
  }, [subject, fullCatalog, subjects, urlScope, urlChapter, urlTopic, selectedTopicIds]);

  const availableYears = useMemo(() => {
    const yrs = new Set();
    for (const q of fullCatalog) {
      if (q.year && q.playable !== false) yrs.add(q.year);
    }
    return Array.from(yrs).sort((a, b) => b - a);
  }, [fullCatalog]);

  function launchSession(overrides = {}) {
    const p = new URLSearchParams();
    const effScope = overrides.scope ?? urlScope;
    const effChapter = overrides.chapter !== undefined ? overrides.chapter : urlChapter;
    const effTopic = overrides.topic !== undefined ? overrides.topic : urlTopic;
    const effTopics = overrides.topics !== undefined ? overrides.topics : urlTopicsParam;
    const effSource = overrides.source ?? source;
    const effStatus = overrides.status ?? status;
    const effOrder = overrides.order ?? order;

    p.set('scope', effScope);
    if (effChapter) p.set('chapter', effChapter);
    if (effTopic) p.set('topic', effTopic);
    if (effScope === 'custom' && effTopics) p.set('topics', effTopics);
    p.set('source', effSource);
    if (effStatus !== 'all') p.set('status', effStatus);
    if (effOrder !== 'newest') p.set('order', effOrder);
    if (effOrder === 'random') p.set('seed', String(Date.now() % 100000));
    if (year) p.set('year', year);
    if (difficulty) p.set('diff', difficulty);
    if (marks) p.set('marks', marks);
    if (qType) p.set('type', qType);

    navigate(`/practice/${subject.id}/session?${p.toString()}`);
  }

  if (!subject) {
    return (
      <EmptyState
        title="Subject not found"
        description="Please select one of the 11 GATE CSE subjects to configure practice."
        action={
          <Link to="/practice" className="px-4 py-2 rounded-lg text-xs font-medium bg-[#4F46E5] text-white">
            Back to Practice Subjects
          </Link>
        }
      />
    );
  }

  const theme = getSubjectTheme(subject.id);

  // Build readable active scope label for configuration panel
  const activeChapterObj = subject.chapters.find((c) => c.id === urlChapter) || null;
  const activeTopicObj = activeChapterObj?.topics.find((t) => t.id === urlTopic) || null;
  const scopeLabel =
    urlScope === 'topic' && activeTopicObj
      ? `${activeChapterObj?.title} → ${activeTopicObj.title}`
      : urlScope === 'chapter' && activeChapterObj
      ? `${activeChapterObj.title} (Full Chapter)`
      : urlScope === 'custom'
      ? `Custom Selection (${selectedTopicIds.length} ${selectedTopicIds.length === 1 ? 'topic' : 'topics'})`
      : `${subject.name} (Entire Subject)`;

  const selectedSet = new Set(selectedTopicIds);

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Breadcrumbs */}
      <nav aria-label="Breadcrumb" className="flex flex-wrap items-center gap-1.5 text-xs text-[#64748B] dark:text-[#94A3B8]">
        <Link to="/practice" className="hover:text-[#0F172A] dark:hover:text-[#F1F5F9] font-medium transition-colors">
          Practice
        </Link>
        <span>→</span>
        <span className="font-semibold text-[#0F172A] dark:text-[#F1F5F9]">{subject.name}</span>
        {activeChapterObj && (urlScope === 'chapter' || urlScope === 'topic') && (
          <>
            <span>→</span>
            <button
              type="button"
              onClick={() => setScopeChapter(activeChapterObj.id)}
              className="hover:text-[#0F172A] dark:hover:text-[#F1F5F9] transition-colors"
            >
              {activeChapterObj.title}
            </button>
          </>
        )}
        {activeTopicObj && urlScope === 'topic' && (
          <>
            <span>→</span>
            <span className="text-[#4F46E5] dark:text-[#818CF8] font-medium">{activeTopicObj.title}</span>
          </>
        )}
      </nav>

      {/* Subject Overview Header + Quick Subject Actions */}
      <header className="rounded-2xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] p-5 sm:p-6 flex flex-col lg:flex-row lg:items-center justify-between gap-6">
        <div className="flex items-start gap-4 min-w-0">
          <div className={`shrink-0 rounded-2xl p-2.5 ${theme.tintBg} hidden sm:block`}>
            <SubjectIllustration subjectId={subject.id} className="w-20 h-16" />
          </div>
          <div className="space-y-2 min-w-0">
            <h1 className="text-2xl sm:text-3xl font-semibold tracking-tight text-[#0F172A] dark:text-[#F1F5F9]">
              {subject.name}
            </h1>
            <p className="text-sm text-[#64748B] dark:text-[#94A3B8] max-w-2xl">
              {subject.description}
            </p>
            <div className="flex flex-wrap items-center gap-3 pt-1 text-xs text-[#64748B] dark:text-[#94A3B8]">
              <span className="font-medium text-[#0F172A] dark:text-[#F1F5F9]">
                {subjectStats.pyqCount > 0
                  ? `${subjectStats.pyqSolved}/${subjectStats.pyqCount} PYQs (${formatCompletionPct(subjectStats.pyqProgressPct)})`
                  : 'PYQs: Not available yet'}
              </span>
              <span>·</span>
              <span className="font-medium text-[#0F172A] dark:text-[#F1F5F9]">
                {subjectStats.practiceCount > 0
                  ? `${subjectStats.practiceSolved}/${subjectStats.practiceCount} Practice (${formatCompletionPct(subjectStats.practiceProgressPct)})`
                  : 'Practice: Not available yet'}
              </span>
              <span>·</span>
              <div className="flex items-center gap-2">
                <div className="w-24 h-1.5 rounded-full bg-[#F1F5F9] dark:bg-[#1A2234] overflow-hidden">
                  <div
                    className={`h-full rounded-full ${theme.progressBar} transition-all duration-300`}
                    style={{ width: `${subjectStats.progressPct ?? 0}%` }}
                  />
                </div>
                <span>
                  {subjectStats.totalPlayable > 0
                    ? `${subjectStats.solvedTotal}/${subjectStats.totalPlayable} solved (${formatCompletionPct(subjectStats.progressPct)})`
                    : 'Not available yet'}
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Immediate Entire-Subject Quick Starts & Resume */}
        <div className="flex flex-wrap items-center gap-2.5 shrink-0">
          {(() => {
            const resume = readPracticeResume();
            const subjResume =
              resume.last?.subjectId === subject.id
                ? resume.last
                : Object.values(resume.byScope || {}).find((r) => r?.subjectId === subject.id) || null;
            return subjResume?.url ? (
              <Link
                to={subjResume.url}
                className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-indigo-50 dark:bg-indigo-950/40 border border-indigo-200 dark:border-indigo-900/60 text-xs font-semibold text-[#4F46E5] dark:text-[#818CF8] hover:bg-indigo-100/70 transition-colors"
              >
                <Play className="w-3.5 h-3.5 fill-current" />
                <span>Resume Q{(subjResume.index ?? 0) + 1}</span>
              </Link>
            ) : null;
          })()}
          {subjectStats.pyqCount > 0 && (
            <button
              type="button"
              onClick={() => launchSession({ scope: 'subject', chapter: null, topic: null, topics: null, source: 'pyq' })}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-[#4F46E5] hover:bg-[#4338CA] dark:bg-[#6366F1] dark:hover:bg-[#818CF8] text-white transition-colors"
            >
              <Play className="w-3.5 h-3.5 fill-current" />
              <span>Practice All PYQs ({subjectStats.pyqCount})</span>
            </button>
          )}
          {subjectStats.practiceCount > 0 && (
            <button
              type="button"
              onClick={() => launchSession({ scope: 'subject', chapter: null, topic: null, topics: null, source: 'practice' })}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9] hover:border-[#4F46E5] dark:hover:border-[#818CF8] transition-colors"
            >
              <BookOpenCheck className="w-3.5 h-3.5" />
              <span>Practice Exercises ({subjectStats.practiceCount})</span>
            </button>
          )}
          <Link
            to={`/practice/explorer?subject=${subject.id}`}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-medium text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9] transition-colors"
          >
            <Compass className="w-3.5 h-3.5" />
            <span>Explorer</span>
          </Link>
        </div>
      </header>

      {/* Main 2-Column Layout: Syllabus Hierarchy + Practice Configuration */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left: Scope Tabs + Chapter & Expandable Topic Tree */}
        <section className="lg:col-span-7 space-y-4">
          {/* Practice Scope Switcher */}
          <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] p-2">
            <div className="flex flex-wrap items-center gap-1.5">
              {[
                { id: 'subject', label: 'Entire Subject' },
                { id: 'chapter', label: 'Chapter-wise' },
                { id: 'topic', label: 'Topic-wise' },
                { id: 'custom', label: 'Custom Practice' },
              ].map((tab) => {
                const active = urlScope === tab.id;
                return (
                  <button
                    key={tab.id}
                    type="button"
                    onClick={() => {
                      if (tab.id === 'subject') setScopeSubject();
                      else if (tab.id === 'chapter') {
                        setScopeChapter(urlChapter || subject.chapters[0]?.id || '');
                      } else if (tab.id === 'topic') {
                        const firstCh = subject.chapters.find((c) => c.id === urlChapter) || subject.chapters[0];
                        const firstTopic = firstCh?.topics[0];
                        if (firstCh && firstTopic) setScopeTopic(firstCh.id, firstTopic.id);
                      } else {
                        updateParams({
                          scope: 'custom',
                          chapter: null,
                          topic: null,
                          topics: selectedTopicIds.join(','),
                        });
                      }
                    }}
                    className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
                      active
                        ? 'bg-[#4F46E5] dark:bg-[#6366F1] text-white'
                        : 'text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234]'
                    }`}
                  >
                    {tab.label}
                  </button>
                );
              })}
            </div>

            <div className="flex items-center gap-2 px-1">
              <button
                type="button"
                onClick={handleSelectAllTopics}
                className="text-[11px] font-medium text-[#4F46E5] dark:text-[#818CF8] hover:underline"
              >
                Select All
              </button>
              <span className="text-[#CBD5E1] dark:text-slate-700">|</span>
              <button
                type="button"
                onClick={handleDeselectAllTopics}
                className="text-[11px] font-medium text-[#64748B] dark:text-[#94A3B8] hover:underline"
              >
                Deselect All
              </button>
            </div>
          </div>

          {/* Syllabus Chapter & Expandable Topic Cards */}
          <div className="space-y-3">
            {subject.chapters.map((chapter) => {
              const chStats = getChapterPracticeStats(chapter, fullCatalog, state.questionAttempts);
              const isOpen = Boolean(expandedChapters[chapter.id]);
              const isSelectedChapter = urlScope === 'chapter' && urlChapter === chapter.id;
              const chTopicIds = chapter.topics.map((t) => t.id);
              const checkedCount = chTopicIds.filter((id) => selectedSet.has(id)).length;
              const allChChecked = chTopicIds.length > 0 && checkedCount === chTopicIds.length;
              const partialChChecked = checkedCount > 0 && checkedCount < chTopicIds.length;

              return (
                <div
                  key={chapter.id}
                  className={`rounded-2xl border bg-white dark:bg-[#111827] overflow-hidden transition-colors ${
                    isSelectedChapter
                      ? 'border-[#4F46E5] dark:border-[#818CF8]'
                      : 'border-[#E2E8F0] dark:border-[#1F2937]'
                  }`}
                >
                  {/* Chapter Row */}
                  <div className="px-4 sm:px-5 py-3.5 flex flex-wrap items-center justify-between gap-3">
                    <div className="flex items-center gap-2.5 min-w-0 flex-1">
                      <button
                        type="button"
                        onClick={() => toggleCustomChapter(chapter)}
                        aria-label={`Select all topics in ${chapter.title}`}
                        className="text-[#4F46E5] dark:text-[#818CF8] shrink-0"
                      >
                        {allChChecked ? (
                          <CheckSquare className="w-4 h-4" />
                        ) : partialChChecked ? (
                          <MinusSquare className="w-4 h-4 opacity-80" />
                        ) : (
                          <Square className="w-4 h-4 text-[#94A3B8]" />
                        )}
                      </button>

                      <button
                        type="button"
                        onClick={() =>
                          setExpandedChapters((prev) => ({ ...prev, [chapter.id]: !prev[chapter.id] }))
                        }
                        className="flex items-center gap-2 min-w-0 flex-1 text-left"
                      >
                        {isOpen ? (
                          <ChevronDown className="w-4 h-4 text-[#64748B] shrink-0" />
                        ) : (
                          <ChevronRight className="w-4 h-4 text-[#64748B] shrink-0" />
                        )}
                        <div className="min-w-0 flex-1 space-y-1.5">
                          <div className="text-sm font-semibold text-[#0F172A] dark:text-[#F1F5F9] truncate">
                            {chapter.title}
                          </div>
                          {chStats.totalPlayable > 0 ? (
                            <div className="space-y-1.5 max-w-md">
                              <div className="flex items-center gap-2.5 text-[11px]">
                                <span className="w-14 text-[#64748B] dark:text-[#94A3B8] shrink-0">Overall</span>
                                <div className="flex-1 h-1.5 rounded-full bg-[#F1F5F9] dark:bg-[#1A2234] overflow-hidden">
                                  <div
                                    className={`h-full rounded-full ${theme.progressBar} transition-all duration-300`}
                                    style={{ width: `${chStats.progressPct ?? 0}%` }}
                                  />
                                </div>
                                <span className="font-mono text-[#0F172A] dark:text-[#F1F5F9] whitespace-nowrap">
                                  {chStats.solvedTotal}/{chStats.totalPlayable} ({formatCompletionPct(chStats.progressPct)})
                                </span>
                              </div>
                              <div className="flex flex-wrap items-center gap-3 text-[11px] text-[#64748B] dark:text-[#94A3B8]">
                                <span>
                                  PYQs:{' '}
                                  <strong className="font-mono text-[#0F172A] dark:text-[#F1F5F9]">
                                    {chStats.pyqCount > 0
                                      ? `${chStats.pyqSolved}/${chStats.pyqCount} (${formatCompletionPct(chStats.pyqProgressPct)})`
                                      : 'Not available yet'}
                                  </strong>
                                </span>
                                <span>·</span>
                                <span>
                                  Practice:{' '}
                                  <strong className="font-mono text-[#0F172A] dark:text-[#F1F5F9]">
                                    {chStats.practiceCount > 0
                                      ? `${chStats.practiceSolved}/${chStats.practiceCount} (${formatCompletionPct(chStats.practiceProgressPct)})`
                                      : 'Not available yet'}
                                  </strong>
                                </span>
                              </div>
                            </div>
                          ) : (
                            <div className="text-[11px] text-[#64748B] dark:text-[#94A3B8]">
                              Not available yet
                            </div>
                          )}
                        </div>
                      </button>
                    </div>

                    <button
                      type="button"
                      onClick={() => {
                        if (chStats.totalPlayable === 0) {
                          setScopeChapter(chapter.id);
                          return;
                        }
                        const chSource = chStats.pyqCount > 0 ? 'pyq' : 'practice';
                        launchSession({
                          scope: 'chapter',
                          chapter: chapter.id,
                          topic: null,
                          topics: null,
                          source: chSource,
                        });
                      }}
                      className={`inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-[11px] font-medium transition-colors shrink-0 ${
                        isSelectedChapter
                          ? 'bg-indigo-50 dark:bg-indigo-950/40 text-[#4F46E5] dark:text-[#818CF8]'
                          : 'bg-[#F1F5F9] dark:bg-[#1A2234] text-[#0F172A] dark:text-[#F1F5F9] hover:bg-[#4F46E5] hover:text-white dark:hover:bg-[#6366F1]'
                      }`}
                    >
                      <Layers className="w-3 h-3" />
                      <span>Practice Chapter</span>
                    </button>
                  </div>

                  {/* Expandable Topics List */}
                  {isOpen && (
                    <div className="border-t border-[#E2E8F0]/70 dark:border-[#1F2937] divide-y divide-[#E2E8F0]/60 dark:divide-[#1F2937]/70 bg-[#F8F9FC]/60 dark:bg-[#0B0F17]/40">
                      {chapter.topics.map((topic) => {
                        const tStats = getTopicPracticeStats(topic.id, fullCatalog, state.questionAttempts);
                        const isChecked = selectedSet.has(topic.id);
                        const isSelectedTopic = urlScope === 'topic' && urlTopic === topic.id;

                        return (
                          <div
                            key={topic.id}
                            className={`px-4 sm:px-5 py-2.5 pl-9 flex flex-wrap items-center justify-between gap-2 transition-colors ${
                              isSelectedTopic ? 'bg-indigo-50/70 dark:bg-indigo-950/25' : 'hover:bg-[#F1F5F9]/60 dark:hover:bg-[#1A2234]/40'
                            }`}
                          >
                            <div className="flex items-center gap-2.5 min-w-0 flex-1">
                              <button
                                type="button"
                                onClick={() => toggleCustomTopic(topic.id)}
                                aria-label={`Include ${topic.title}`}
                                className="text-[#4F46E5] dark:text-[#818CF8] shrink-0"
                              >
                                {isChecked ? (
                                  <CheckSquare className="w-4 h-4" />
                                ) : (
                                  <Square className="w-4 h-4 text-[#94A3B8]" />
                                )}
                              </button>

                              <button
                                type="button"
                                onClick={() => setScopeTopic(chapter.id, topic.id)}
                                className="text-left min-w-0 flex-1"
                              >
                                <div className="text-xs sm:text-[13px] font-medium text-[#0F172A] dark:text-[#F1F5F9] truncate">
                                  {topic.title}
                                </div>
                                <div className="text-[11px] text-[#64748B] dark:text-[#94A3B8] flex flex-wrap items-center gap-2">
                                  <span>{tStats.pyqCount} PYQs</span>
                                  <span>·</span>
                                  <span>{tStats.practiceCount} Practice</span>
                                </div>
                              </button>
                            </div>

                            <button
                              type="button"
                              onClick={() => {
                                if (tStats.totalPlayable === 0) {
                                  setScopeTopic(chapter.id, topic.id);
                                  return;
                                }
                                launchSession({
                                  scope: 'topic',
                                  chapter: chapter.id,
                                  topic: topic.id,
                                  topics: null,
                                  source: tStats.pyqCount > 0 ? 'pyq' : 'practice',
                                });
                              }}
                              className="inline-flex items-center gap-1 px-2 py-1 rounded-md text-[11px] font-medium text-[#64748B] dark:text-[#94A3B8] hover:text-[#4F46E5] dark:hover:text-[#818CF8] hover:bg-white dark:hover:bg-[#111827] transition-colors shrink-0"
                            >
                              <span>Practice</span>
                              <ArrowRight className="w-3 h-3" />
                            </button>
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </section>

        {/* Right Sticky Panel: Practice Mode Cards + Optional Configuration */}
        <aside className="lg:col-span-5 lg:sticky lg:top-20 space-y-4">
          <div className="rounded-2xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] p-5 space-y-5">
            <div>
              <div className="text-[11px] font-semibold uppercase tracking-wider text-[#64748B] dark:text-[#94A3B8]">
                Selected Scope
              </div>
              <div className="mt-1 text-sm font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                {scopeLabel}
              </div>
            </div>

            {/* Two Visually Distinct Question Source Cards */}
            <div className="grid grid-cols-1 gap-3">
              <button
                type="button"
                onClick={() => updateParams({ source: 'pyq' })}
                className={`text-left rounded-xl border p-4 transition-all ${
                  source === 'pyq'
                    ? 'border-[#4F46E5] dark:border-[#818CF8] bg-indigo-50/50 dark:bg-indigo-950/25 ring-1 ring-[#4F46E5]/30'
                    : 'border-[#E2E8F0] dark:border-[#1F2937] hover:border-[#CBD5E1] dark:hover:border-slate-700'
                }`}
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-center gap-2.5">
                    <span className="w-8 h-8 rounded-lg bg-[#4F46E5]/10 text-[#4F46E5] dark:text-[#818CF8] flex items-center justify-center shrink-0">
                      <FileText className="w-4 h-4" />
                    </span>
                    <div>
                      <div className="text-sm font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                        Previous Year Questions (PYQs)
                      </div>
                      <p className="text-xs text-[#64748B] dark:text-[#94A3B8] mt-0.5">
                        Authentic GATE questions organized by year, chapter, and topic.
                      </p>
                    </div>
                  </div>
                  <span className="px-2 py-0.5 rounded-md text-xs font-mono font-semibold bg-[#F1F5F9] dark:bg-[#1A2234] text-[#0F172A] dark:text-[#F1F5F9] shrink-0">
                    {rawScopePyqCount}
                  </span>
                </div>
              </button>

              <button
                type="button"
                onClick={() => updateParams({ source: 'practice' })}
                className={`text-left rounded-xl border p-4 transition-all ${
                  source === 'practice'
                    ? 'border-[#4F46E5] dark:border-[#818CF8] bg-indigo-50/50 dark:bg-indigo-950/25 ring-1 ring-[#4F46E5]/30'
                    : 'border-[#E2E8F0] dark:border-[#1F2937] hover:border-[#CBD5E1] dark:hover:border-slate-700'
                }`}
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-center gap-2.5">
                    <span className="w-8 h-8 rounded-lg bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 flex items-center justify-center shrink-0">
                      <BookOpenCheck className="w-4 h-4" />
                    </span>
                    <div>
                      <div className="text-sm font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                        Practice Questions
                      </div>
                      <p className="text-xs text-[#64748B] dark:text-[#94A3B8] mt-0.5">
                        Original concept-based exercises for improving understanding.
                      </p>
                    </div>
                  </div>
                  <span className="px-2 py-0.5 rounded-md text-xs font-mono font-semibold bg-[#F1F5F9] dark:bg-[#1A2234] text-[#0F172A] dark:text-[#F1F5F9] shrink-0">
                    {rawScopePracticeCount}
                  </span>
                </div>
              </button>
            </div>

            {/* Concise Status & Order Controls */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1">
              <div>
                <label className="block text-[11px] font-medium text-[#64748B] dark:text-[#94A3B8] mb-1">
                  Question Status
                </label>
                <select
                  value={status}
                  onChange={(e) => updateParams({ status: e.target.value })}
                  aria-label="Question status"
                  className="w-full px-3 py-1.5 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9]"
                >
                  <option value="all">All Questions</option>
                  <option value="unsolved">Unsolved Only</option>
                  <option value="incorrect">Incorrect Only</option>
                  <option value="bookmarked">Bookmarked</option>
                </select>
              </div>

              <div>
                <label className="block text-[11px] font-medium text-[#64748B] dark:text-[#94A3B8] mb-1">
                  Question Order
                </label>
                <select
                  value={order}
                  onChange={(e) => updateParams({ order: e.target.value })}
                  aria-label="Question order"
                  className="w-full px-3 py-1.5 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9]"
                >
                  <option value="newest">Newest First</option>
                  <option value="oldest">Oldest First</option>
                  <option value="random">Random Order</option>
                  <option value="topic">Topic-wise</option>
                </select>
              </div>
            </div>

            {/* Collapsed-by-default Advanced Filters */}
            <div className="border-t border-[#E2E8F0]/70 dark:border-[#1F2937] pt-3">
              <button
                type="button"
                onClick={() => setAdvancedOpen((v) => !v)}
                className="flex items-center justify-between w-full text-xs font-medium text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]"
              >
                <span className="inline-flex items-center gap-1.5">
                  <SlidersHorizontal className="w-3.5 h-3.5" />
                  <span>Advanced Filters (Year, Difficulty, Marks, Type)</span>
                </span>
                <ChevronDown className={`w-3.5 h-3.5 transition-transform ${advancedOpen ? 'rotate-180' : ''}`} />
              </button>

              {advancedOpen && (
                <div className="grid grid-cols-2 gap-2.5 mt-3">
                  <select
                    value={year}
                    onChange={(e) => updateParams({ year: e.target.value })}
                    aria-label="Filter by year"
                    className="px-2.5 py-1.5 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9]"
                  >
                    <option value="">All Years</option>
                    {availableYears.map((yr) => (
                      <option key={yr} value={yr}>GATE {yr}</option>
                    ))}
                  </select>

                  <select
                    value={difficulty}
                    onChange={(e) => updateParams({ diff: e.target.value })}
                    aria-label="Filter by difficulty"
                    className="px-2.5 py-1.5 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9]"
                  >
                    <option value="">Any Difficulty</option>
                    <option value="easy">Easy</option>
                    <option value="medium">Medium</option>
                    <option value="hard">Hard</option>
                  </select>

                  <select
                    value={marks}
                    onChange={(e) => updateParams({ marks: e.target.value })}
                    aria-label="Filter by marks"
                    className="px-2.5 py-1.5 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9]"
                  >
                    <option value="">Any Marks</option>
                    <option value="1">1 Mark</option>
                    <option value="2">2 Marks</option>
                  </select>

                  <select
                    value={qType}
                    onChange={(e) => updateParams({ type: e.target.value })}
                    aria-label="Filter by question type"
                    className="px-2.5 py-1.5 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9]"
                  >
                    <option value="">All Types</option>
                    <option value="MCQ">MCQ</option>
                    <option value="MSQ">MSQ</option>
                    <option value="NAT">NAT</option>
                  </select>
                </div>
              )}
            </div>

            {/* Live Selected Question Count & Start Action */}
            <div className="pt-2 space-y-3">
              <div className="flex items-center justify-between text-xs">
                <span className="text-[#64748B] dark:text-[#94A3B8]">Matching questions ready</span>
                <span className="font-mono font-semibold text-sm text-[#0F172A] dark:text-[#F1F5F9]">
                  {activeQueue.length}
                </span>
              </div>

              {activeQueue.length > 0 ? (
                <button
                  type="button"
                  onClick={() => launchSession()}
                  className="w-full inline-flex items-center justify-center gap-2 px-5 py-3 rounded-xl text-sm font-semibold bg-[#4F46E5] hover:bg-[#4338CA] dark:bg-[#6366F1] dark:hover:bg-[#818CF8] text-white transition-colors"
                >
                  <Play className="w-4 h-4 fill-current" />
                  <span>
                    Start Practice ({activeQueue.length} {activeQueue.length === 1 ? 'Question' : 'Questions'})
                  </span>
                </button>
              ) : (
                <div className="rounded-xl border border-dashed border-[#CBD5E1] dark:border-[#334155] bg-[#F8F9FC] dark:bg-[#0B0F17] p-4 text-center space-y-2">
                  <div className="text-xs font-medium text-[#0F172A] dark:text-[#F1F5F9]">
                    No questions match your current selection
                  </div>
                  <p className="text-[11px] text-[#64748B] dark:text-[#94A3B8]">
                    {source === 'pyq' && rawScopePyqCount === 0
                      ? 'PYQs for this scope are not yet available. Try Practice Questions or choose Linear Algebra / Probability and Statistics.'
                      : 'Adjust status/filters or switch between PYQs and Practice Questions.'}
                  </p>
                </div>
              )}
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}
