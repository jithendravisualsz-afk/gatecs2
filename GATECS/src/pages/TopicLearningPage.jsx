import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import {
  Bookmark,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  PanelLeft,
  List,
  Lightbulb,
  Zap,
  AlertTriangle,
  Sparkles,
  ExternalLink,
  FileCheck2,
  BookOpen,
  Info,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { dataService } from '../services/dataService';
import { MathBlock, MathText, InlineMathText } from '../components/MathText';
import { TopicDiagram } from '../components/TopicDiagram';
import { QuestionEngine } from '../components/QuestionEngine';
import { EmptyState } from '../components/StateViews';

export function TopicLearningPage() {
  const { topicId } = useParams();
  const navigate = useNavigate();
  const {
    state,
    privateLaOverlays,
    allowPrivateStudyActive,
    toggleTopicCompleted,
    markTopicCompleted,
    toggleBookmark,
    toggleCardRevised,
    recordTopicVisit,
  } = useApp();
  const runtimeOpts = useMemo(
    () => ({ privateOverlays: privateLaOverlays, allowPrivateStudy: allowPrivateStudyActive }),
    [privateLaOverlays, allowPrivateStudyActive]
  );

  const ctx = useMemo(() => dataService.getTopicContext(topicId), [topicId]);
  const [activeTab, setActiveTab] = useState('learn'); // learn | practice | revise | resources
  const [syllabusOpen, setSyllabusOpen] = useState(false); // optional collapsible panel
  const [contentsOpen, setContentsOpen] = useState(false); // hidden by default
  const [qIndex, setQIndex] = useState(0);
  const [pYear, setPYear] = useState('');
  const [pType, setPType] = useState('');
  const [pMarks, setPMarks] = useState('');
  const [pDiff, setPDiff] = useState('');
  const [pAvail, setPAvail] = useState('all');
  const contentsRef = useRef(null);

  useEffect(() => {
    if (ctx?.current?.id) {
      recordTopicVisit(ctx.current.id);
      setQIndex(0);
      setPYear('');
      setPType('');
      setPMarks('');
      setPDiff('');
      setPAvail('all');
      setActiveTab('learn');
      setContentsOpen(false);
    }
  }, [ctx?.current?.id, recordTopicVisit]);

  useEffect(() => {
    function handleOutside(e) {
      if (contentsRef.current && !contentsRef.current.contains(e.target)) {
        setContentsOpen(false);
      }
    }
    if (contentsOpen) {
      document.addEventListener('mousedown', handleOutside);
      return () => document.removeEventListener('mousedown', handleOutside);
    }
  }, [contentsOpen]);

  if (!ctx) {
    return (
      <EmptyState
        icon={BookOpen}
        title="Topic not found"
        description="The requested topic does not exist in the syllabus."
        action={
          <Link
            to="/subjects"
            className="px-4 py-2 rounded-lg text-xs font-medium bg-[#4F46E5] text-white"
          >
            Explore Subjects
          </Link>
        }
      />
    );
  }

  const { current, prev, next, subject } = ctx;
  const content = dataService.getTopicLearnContent(current, subject);

  // Strictly match practice + canonical PYQ pilot records for THIS topic
  const topicCatalogAll = useMemo(
    () => dataService.getPracticeCatalog({ topicId: current.id }, runtimeOpts),
    [current.id, runtimeOpts]
  );
  const topicCatalogCounts = useMemo(
    () => dataService.getPilotSummaryCounts(topicCatalogAll),
    [topicCatalogAll]
  );
  const topicYears = useMemo(
    () =>
      Array.from(
        new Set(
          topicCatalogAll
            .filter(
              (q) =>
                (q.recordKind === 'pyq_metadata_only' || q.recordKind === 'pyq_private_local') &&
                q.year
            )
            .map((q) => q.year)
        )
      ).sort((a, b) => b - a),
    [topicCatalogAll]
  );
  const topicQuestions = useMemo(
    () =>
      dataService.getPracticeCatalog(
        {
          topicId: current.id,
          year: pYear || undefined,
          type: pType || undefined,
          marks: pMarks || undefined,
          difficulty: pDiff || undefined,
          availability: pAvail !== 'all' ? pAvail : undefined,
        },
        runtimeOpts
      ),
    [current.id, pYear, pType, pMarks, pDiff, pAvail, runtimeOpts]
  );

  // Revision cards mapped to this topic (or subject only if topic has none, labeled clearly)
  const topicRevision = useMemo(
    () => dataService.getRevisionCards({ topicId: current.id }),
    [current.id]
  );

  // Resources for this topic or subject
  const topicResources = useMemo(
    () => dataService.getResources({ subjectId: subject.id }),
    [subject.id]
  );
  const externalProviders = dataService.getExternalSearchProviders();

  const isCompleted = state.completedTopics.includes(current.id);
  const isBookmarked = state.bookmarks.topics.includes(current.id);

  function scrollToSection(sectionId) {
    setContentsOpen(false);
    const el = document.getElementById(sectionId);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  function handleCompleteAndContinue() {
    markTopicCompleted(current.id);
    if (next) {
      navigate(`/learn/${next.id}`);
    }
  }

  return (
    <div className="flex items-start gap-8 justify-center">
      {/* Single Optional Collapsible Syllabus Navigation Panel */}
      {syllabusOpen && (
        <aside className="hidden lg:block w-64 shrink-0 sticky top-20 rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] p-3.5 max-h-[calc(100vh-6.5rem)] overflow-y-auto">
          <div className="px-2 pb-2.5 mb-2.5 border-b border-[#E2E8F0] dark:border-[#1F2937] flex items-center justify-between">
            <Link
              to={`/subjects/${subject.id}`}
              className="text-xs font-semibold text-[#4F46E5] dark:text-[#818CF8] hover:underline truncate"
            >
              {subject.name}
            </Link>
          </div>

          <div className="space-y-4">
            {subject.chapters.map((chapter) => (
              <div key={chapter.id}>
                <div className="px-2 py-1 text-[11px] font-semibold uppercase tracking-wider text-[#64748B] dark:text-[#94A3B8]">
                  {chapter.title}
                </div>
                <div className="space-y-0.5 mt-0.5">
                  {chapter.topics.map((t) => {
                    const active = t.id === current.id;
                    const done = state.completedTopics.includes(t.id);
                    return (
                      <Link
                        key={t.id}
                        to={`/learn/${t.id}`}
                        className={`flex items-center justify-between gap-2 px-2 py-1.5 rounded-lg text-xs transition-colors ${
                          active
                            ? 'bg-[#F1F5F9] dark:bg-[#1A2234] text-[#4F46E5] dark:text-[#818CF8] font-semibold'
                            : 'text-[#64748B] dark:text-[#94A3B8] hover:bg-[#F1F5F9]/60 dark:hover:bg-[#1A2234]/50 hover:text-[#0F172A] dark:hover:text-[#F1F5F9]'
                        }`}
                      >
                        <span className="truncate">{t.title}</span>
                        {done && <CheckCircle2 className="w-3.5 h-3.5 text-[#10B981] shrink-0" />}
                      </Link>
                    );
                  })}
                </div>
              </div>
            ))}
          </div>
        </aside>
      )}

      {/* Spacious Central Textbook Reading Column (760-900px) */}
      <article className="w-full max-w-[820px] min-w-0">
        {/* Topic Breadcrumb & Integrated Header */}
        <header className="space-y-4 pb-6 border-b border-[#E2E8F0] dark:border-[#1F2937]">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <nav aria-label="Breadcrumb" className="flex items-center gap-1.5 text-xs text-[#64748B] dark:text-[#94A3B8]">
              <Link to="/subjects" className="hover:text-[#0F172A] dark:hover:text-[#F1F5F9]">
                Subjects
              </Link>
              <span>/</span>
              <Link to={`/subjects/${subject.id}`} className="hover:text-[#0F172A] dark:hover:text-[#F1F5F9]">
                {subject.shortName}
              </Link>
              <span>/</span>
              <span className="text-[#0F172A] dark:text-[#F1F5F9] font-medium">
                {current.chapterTitle}
              </span>
            </nav>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setSyllabusOpen((v) => !v)}
                className={`hidden lg:inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-medium transition-colors ${
                  syllabusOpen
                    ? 'bg-[#F1F5F9] dark:bg-[#1A2234] text-[#0F172A] dark:text-[#F1F5F9]'
                    : 'text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]'
                }`}
              >
                <PanelLeft className="w-3.5 h-3.5" />
                <span>Syllabus</span>
              </button>

              {activeTab === 'learn' && content.sections.length > 0 && (
                <div className="relative" ref={contentsRef}>
                  <button
                    type="button"
                    onClick={() => setContentsOpen((v) => !v)}
                    className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-medium transition-colors ${
                      contentsOpen
                        ? 'bg-[#F1F5F9] dark:bg-[#1A2234] text-[#0F172A] dark:text-[#F1F5F9]'
                        : 'text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]'
                    }`}
                  >
                    <List className="w-3.5 h-3.5" />
                    <span>Contents</span>
                  </button>

                  {contentsOpen && (
                    <div className="absolute right-0 mt-2 w-60 rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] shadow-lg p-2 z-30">
                      <div className="px-2.5 py-1 text-[11px] font-semibold uppercase tracking-wider text-[#64748B] dark:text-[#94A3B8]">
                        On this page
                      </div>
                      <div className="mt-1 space-y-0.5">
                        {content.sections.map((sec) => (
                          <button
                            key={sec.id}
                            type="button"
                            onClick={() => scrollToSection(sec.id)}
                            className="block w-full text-left px-2.5 py-1.5 rounded-lg text-xs text-[#0F172A] dark:text-[#F1F5F9] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234] transition-colors"
                          >
                            {sec.heading}
                          </button>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

              <button
                type="button"
                onClick={() => toggleBookmark('topics', current.id)}
                className={`p-1.5 rounded-md transition-colors ${
                  isBookmarked
                    ? 'text-[#4F46E5] dark:text-[#818CF8]'
                    : 'text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]'
                }`}
                title={isBookmarked ? 'Remove bookmark' : 'Bookmark topic'}
                aria-label={isBookmarked ? 'Remove bookmark' : 'Bookmark topic'}
              >
                <Bookmark className={`w-4 h-4 ${isBookmarked ? 'fill-current' : ''}`} />
              </button>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <h1 className="text-2xl sm:text-3xl md:text-[34px] font-semibold tracking-tight text-[#0F172A] dark:text-[#F1F5F9] leading-tight">
              {current.title}
            </h1>
            {isCompleted && (
              <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-emerald-50 dark:bg-emerald-950/50 text-[#10B981]">
                <CheckCircle2 className="w-3.5 h-3.5" />
                <span>Completed</span>
              </span>
            )}
          </div>

          <p className="text-base text-[#64748B] dark:text-[#94A3B8] leading-relaxed">
            <InlineMathText text={content.summary} />
          </p>

          {/* Four Clear Learning Tabs */}
          <div className="flex items-center gap-1 pt-2 overflow-x-auto" role="tablist">
            {[
              { id: 'learn', label: 'Learn' },
              { id: 'practice', label: `Practice${topicQuestions.length ? ` (${topicQuestions.length})` : ''}` },
              { id: 'revise', label: 'Revise' },
              { id: 'resources', label: 'Resources' },
            ].map((tab) => {
              const active = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  role="tab"
                  aria-selected={active}
                  onClick={() => setActiveTab(tab.id)}
                  className={`px-3.5 py-2 text-sm font-medium rounded-lg transition-colors shrink-0 ${
                    active
                      ? 'bg-white dark:bg-[#111827] text-[#4F46E5] dark:text-[#818CF8] border border-[#E2E8F0] dark:border-[#1F2937] shadow-2xs'
                      : 'text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]'
                  }`}
                >
                  {tab.label}
                </button>
              );
            })}
          </div>
        </header>

        {/* Tab Body */}
        <div className="py-8">
          {activeTab === 'learn' && (
            <div className="space-y-9">
              {/* Honest Notice for Incomplete / Starter Topic Notes */}
              {!content.hasFullContent && (
                <div className="flex items-start gap-2.5 rounded-lg border border-amber-200 dark:border-amber-900/60 bg-amber-50/60 dark:bg-amber-950/20 px-4 py-3 text-xs sm:text-sm text-amber-900 dark:text-amber-200">
                  <Info className="w-4 h-4 text-[#F59E0B] shrink-0 mt-0.5" />
                  <div>
                    <span className="font-semibold">Starter outline only:</span> Full interactive notes for this topic have not been authored yet. Use the Resources tab for curated lectures and reference guides.
                  </div>
                </div>
              )}

              {/* Key Takeaways (clean typographic summary, no heavy card) */}
              <div className="pl-4 border-l-2 border-[#4F46E5] dark:border-[#818CF8] space-y-2">
                <div className="text-xs font-semibold uppercase tracking-wider text-[#4F46E5] dark:text-[#818CF8]">
                  Key Takeaways
                </div>
                <ul className="space-y-1.5 text-[15.5px] leading-relaxed text-[#0F172A] dark:text-[#F1F5F9]">
                  {content.keyTakeaways.map((point, idx) => (
                    <li key={idx}>
                      <InlineMathText text={point} />
                    </li>
                  ))}
                </ul>
              </div>

              {/* Main Textbook Sections */}
              {content.sections.map((section) => (
                <section
                  key={section.id}
                  id={section.id}
                  className="scroll-mt-20 space-y-5 pt-4 border-t border-[#E2E8F0]/70 dark:border-[#1F2937]/80 first:border-t-0 first:pt-0"
                >
                  <h2 className="text-xl sm:text-2xl font-semibold tracking-tight text-[#0F172A] dark:text-[#F1F5F9]">
                    {section.heading}
                  </h2>
                  {section.blocks.map((block, bIdx) => (
                    <ContentBlock key={bIdx} block={block} />
                  ))}
                </section>
              ))}
            </div>
          )}

          {activeTab === 'practice' && (
            <div className="space-y-4">
              {(topicCatalogCounts.metadataOnlyCount > 0 || topicCatalogCounts.privatePyqCount > 0) && (
                <div className="rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] p-3.5 space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-[#64748B] dark:text-[#94A3B8]">
                    <div>
                      <span className="font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                        {topicCatalogCounts.playableCount} Playable
                      </span>{' '}
                      ({topicCatalogCounts.privatePyqCount > 0 ? `${topicCatalogCounts.privatePyqCount} PYQs · ` : ''}
                      {topicCatalogCounts.sampleCount} Sample · {topicCatalogCounts.demoCount} Original Demo)
                      {topicCatalogCounts.metadataOnlyCount > 0 && (
                        <>
                          <span className="mx-2 text-[#CBD5E1] dark:text-slate-700">|</span>
                          <span className="font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                            {topicCatalogCounts.metadataOnlyCount} PYQ Metadata
                          </span>{' '}
                          ({topicCatalogCounts.keyVerifiedPyqCount} Key Verified · {topicCatalogCounts.unkeyedPyqCount} Unkeyed)
                        </>
                      )}
                    </div>
                  </div>

                  <div className="flex flex-wrap items-center gap-2">
                    <select
                      value={pAvail}
                      onChange={(e) => { setPAvail(e.target.value); setQIndex(0); }}
                      aria-label="Filter by availability"
                      className="px-2.5 py-1 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9]"
                    >
                      <option value="all">All ({topicCatalogAll.length})</option>
                      <option value="playable">Playable ({topicCatalogCounts.playableCount})</option>
                      <option value="metadata_only">PYQ Metadata ({topicCatalogCounts.metadataOnlyCount})</option>
                    </select>

                    <select
                      value={pYear}
                      onChange={(e) => { setPYear(e.target.value); setQIndex(0); }}
                      aria-label="Filter by year or source"
                      className="px-2.5 py-1 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9]"
                    >
                      <option value="">All Years/Sources</option>
                      <option value="sample">Sample Practice</option>
                      <option value="demo">Original Demo</option>
                      {topicYears.map((y) => (
                        <option key={y} value={y}>GATE {y}</option>
                      ))}
                    </select>

                    <select
                      value={pType}
                      onChange={(e) => { setPType(e.target.value); setQIndex(0); }}
                      aria-label="Filter by type"
                      className="px-2.5 py-1 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9]"
                    >
                      <option value="">All Types</option>
                      <option value="MCQ">MCQ</option>
                      <option value="MSQ">MSQ</option>
                      <option value="NAT">NAT</option>
                    </select>

                    <select
                      value={pMarks}
                      onChange={(e) => { setPMarks(e.target.value); setQIndex(0); }}
                      aria-label="Filter by marks"
                      className="px-2.5 py-1 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9]"
                    >
                      <option value="">Any Marks</option>
                      <option value="1">1 Mark</option>
                      <option value="2">2 Marks</option>
                    </select>

                    <select
                      value={pDiff}
                      onChange={(e) => { setPDiff(e.target.value); setQIndex(0); }}
                      aria-label="Filter by difficulty"
                      className="px-2.5 py-1 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9]"
                    >
                      <option value="">Any Difficulty</option>
                      <option value="easy">Easy</option>
                      <option value="medium">Medium</option>
                      <option value="hard">Hard</option>
                    </select>
                  </div>
                </div>
              )}

              {topicQuestions.length === 0 ? (
                <EmptyState
                  icon={FileCheck2}
                  title="No matching questions in this topic view."
                  description="Adjust filters above or browse all questions in Practice Explorer."
                  action={
                    topicCatalogAll.length > 0 ? (
                      <button
                        type="button"
                        onClick={() => {
                          setPYear(''); setPType(''); setPMarks(''); setPDiff(''); setPAvail('all'); setQIndex(0);
                        }}
                        className="px-4 py-2 rounded-lg text-xs font-medium bg-[#4F46E5] text-white"
                      >
                        Reset Topic Filters
                      </button>
                    ) : (
                      <Link
                        to={`/practice?subject=${subject.id}`}
                        className="px-4 py-2 rounded-lg text-xs font-medium border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#0F172A] dark:text-[#F1F5F9] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234] transition-colors"
                      >
                        Browse {subject.shortName} Questions
                      </Link>
                    )
                  }
                />
              ) : (
                <QuestionEngine
                  question={topicQuestions[qIndex] || topicQuestions[0]}
                  index={Math.min(qIndex, topicQuestions.length - 1)}
                  total={topicQuestions.length}
                  hasPrev={qIndex > 0}
                  hasNext={qIndex < topicQuestions.length - 1}
                  onSelectQuestion={(targetId) => {
                    const idx = topicQuestions.findIndex((x) => x.id === targetId);
                    if (idx >= 0) {
                      setQIndex(idx);
                    } else {
                      setPAvail('all');
                      setPYear('');
                      setPType('');
                      setPMarks('');
                      setPDiff('');
                      const allIdx = topicCatalogAll.findIndex((x) => x.id === targetId);
                      if (allIdx >= 0) setQIndex(allIdx);
                    }
                  }}
                  onPrev={() => setQIndex((i) => Math.max(0, i - 1))}
                  onNext={() =>
                    setQIndex((i) => Math.min(topicQuestions.length - 1, i + 1))
                  }
                />
              )}
            </div>
          )}

          {activeTab === 'revise' && (
            <div className="space-y-4">
              {topicRevision.length === 0 ? (
                <EmptyState
                  title="No quick revision cards for this topic yet"
                  description="Browse the full Revision library for subject-wide formula sheets and flashcards."
                  action={
                    <Link
                      to="/revision"
                      className="px-4 py-2 rounded-lg text-xs font-medium bg-[#4F46E5] text-white"
                    >
                      Open Revision
                    </Link>
                  }
                />
              ) : (
                topicRevision.map((card) => {
                  const revised = (state.revisedCards || []).includes(card.id);
                  return (
                    <div
                      key={card.id}
                      className="rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] p-5 space-y-3"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-xs font-semibold text-[#4F46E5] dark:text-[#818CF8]">
                          {card.category} · {card.title}
                        </span>
                        <button
                          type="button"
                          onClick={() => toggleCardRevised(card.id)}
                          className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-medium transition-colors ${
                            revised
                              ? 'bg-emerald-50 dark:bg-emerald-950/40 text-[#10B981]'
                              : 'bg-[#F1F5F9] dark:bg-[#1A2234] text-[#64748B] dark:text-[#94A3B8]'
                          }`}
                        >
                          <CheckCircle2 className="w-3.5 h-3.5" />
                          <span>{revised ? 'Revised' : 'Mark revised'}</span>
                        </button>
                      </div>
                      <div className="text-[15px] font-medium text-[#0F172A] dark:text-[#F1F5F9]">
                        <InlineMathText text={card.front} />
                      </div>
                      <div className="text-sm text-[#64748B] dark:text-[#94A3B8] leading-relaxed pt-2 border-t border-[#E2E8F0]/60 dark:border-[#1F2937]">
                        <MathText text={card.back} />
                      </div>
                    </div>
                  );
                })
              )}
            </div>
          )}

          {activeTab === 'resources' && (
            <div className="space-y-8">
              <section className="space-y-3">
                <h3 className="text-sm font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                  Curated {subject.shortName} Resources
                </h3>
                {topicResources.length === 0 ? (
                  <p className="text-sm text-[#64748B] dark:text-[#94A3B8]">
                    No curated links for this subject yet. Use the external search links below.
                  </p>
                ) : (
                  <div className="divide-y divide-[#E2E8F0] dark:divide-[#1F2937] rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827]">
                    {topicResources.map((res) => (
                      <a
                        key={res.id}
                        href={res.url}
                        target="_blank"
                        rel="noreferrer"
                        className="flex items-center justify-between gap-4 px-5 py-3.5 hover:bg-[#F8F9FC] dark:hover:bg-[#1A2234]/50 transition-colors"
                      >
                        <div className="min-w-0">
                          <div className="text-sm font-medium text-[#0F172A] dark:text-[#F1F5F9] truncate">
                            {res.title}
                          </div>
                          <div className="text-xs text-[#64748B] dark:text-[#94A3B8] mt-0.5">
                            {res.type} · {res.provider}
                          </div>
                        </div>
                        <ExternalLink className="w-4 h-4 text-[#64748B] shrink-0" />
                      </a>
                    ))}
                  </div>
                )}
              </section>

              <section className="space-y-2.5">
                <h3 className="text-xs font-semibold uppercase tracking-wider text-[#64748B] dark:text-[#94A3B8]">
                  Search “{current.title}” externally
                </h3>
                <div className="flex flex-wrap gap-2">
                  {externalProviders.map((prov) => (
                    <a
                      key={prov.id}
                      href={prov.buildUrl(current.title)}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-xs font-medium text-[#0F172A] dark:text-[#F1F5F9] hover:border-[#4F46E5] dark:hover:border-[#818CF8] transition-colors"
                    >
                      <span>{prov.name}</span>
                      <ExternalLink className="w-3 h-3 text-[#64748B]" />
                    </a>
                  ))}
                </div>
              </section>
            </div>
          )}
        </div>

        {/* Topic Completion & Previous / Next Footer */}
        <footer className="pt-6 border-t border-[#E2E8F0] dark:border-[#1F2937] flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3">
          <div className="flex items-center">
            {prev ? (
              <Link
                to={`/learn/${prev.id}`}
                className="inline-flex items-center gap-1.5 text-xs font-medium text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9] py-2"
              >
                <ChevronLeft className="w-4 h-4" />
                <span className="truncate max-w-[180px]">{prev.title}</span>
              </Link>
            ) : (
              <span />
            )}
          </div>

          <div className="flex items-center justify-center gap-2">
            {next ? (
              <button
                type="button"
                onClick={handleCompleteAndContinue}
                className="inline-flex items-center justify-center gap-2 px-5 py-2.5 rounded-lg text-xs sm:text-sm font-semibold bg-[#4F46E5] hover:bg-[#4338CA] dark:bg-[#6366F1] dark:hover:bg-[#818CF8] text-white transition-colors"
              >
                <CheckCircle2 className="w-4 h-4" />
                <span>{isCompleted ? 'Continue to Next Topic' : 'Mark Complete & Continue'}</span>
              </button>
            ) : (
              <button
                type="button"
                onClick={() => toggleTopicCompleted(current.id)}
                className={`inline-flex items-center justify-center gap-2 px-5 py-2.5 rounded-lg text-xs sm:text-sm font-semibold transition-colors ${
                  isCompleted
                    ? 'bg-emerald-50 dark:bg-emerald-950/40 text-[#10B981] border border-emerald-200 dark:border-emerald-800'
                    : 'bg-[#4F46E5] hover:bg-[#4338CA] text-white'
                }`}
              >
                <CheckCircle2 className="w-4 h-4" />
                <span>{isCompleted ? 'Completed' : 'Mark Topic Complete'}</span>
              </button>
            )}
          </div>

          <div className="flex items-center justify-end">
            {next ? (
              <Link
                to={`/learn/${next.id}`}
                className="inline-flex items-center gap-1.5 text-xs font-medium text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9] py-2"
              >
                <span className="truncate max-w-[180px]">{next.title}</span>
                <ChevronRight className="w-4 h-4" />
              </Link>
            ) : (
              <span />
            )}
          </div>
        </footer>
      </article>
    </div>
  );
}

function ContentBlock({ block }) {
  switch (block.type) {
    case 'paragraph':
      return (
        <div className="text-[16px] sm:text-[17px] leading-[1.75] text-[#0F172A]/90 dark:text-[#F1F5F9]/90">
          <MathText text={block.text} />
        </div>
      );

    case 'definition':
      return (
        <div className="rounded-lg border-l-[3px] border-[#4F46E5] dark:border-[#818CF8] bg-white dark:bg-[#111827] px-5 py-4 border border-[#E2E8F0] dark:border-[#1F2937]">
          <div className="text-xs font-semibold uppercase tracking-wider text-[#4F46E5] dark:text-[#818CF8] mb-1.5">
            Definition · {block.term}
          </div>
          <div className="text-[15.5px] leading-relaxed text-[#0F172A] dark:text-[#F1F5F9]">
            <InlineMathText text={block.text} />
          </div>
        </div>
      );

    case 'equation':
      return <MathBlock latex={block.latex} label={block.label} />;

    case 'list': {
      const Tag = block.ordered ? 'ol' : 'ul';
      return (
        <Tag
          className={`space-y-2.5 text-[16px] leading-[1.7] text-[#0F172A]/90 dark:text-[#F1F5F9]/90 pl-5 ${
            block.ordered ? 'list-decimal' : 'list-disc'
          }`}
        >
          {block.items.map((item, idx) => (
            <li key={idx}>
              <InlineMathText text={item} />
            </li>
          ))}
        </Tag>
      );
    }

    case 'callout': {
      const variants = {
        concept: {
          box: 'border-indigo-200/80 dark:border-indigo-900/60 bg-indigo-50/40 dark:bg-indigo-950/20',
          title: 'text-indigo-700 dark:text-indigo-300',
          Icon: Sparkles,
        },
        shortcut: {
          box: 'border-emerald-200/80 dark:border-emerald-900/60 bg-emerald-50/40 dark:bg-emerald-950/20',
          title: 'text-emerald-700 dark:text-emerald-300',
          Icon: Zap,
        },
        mistake: {
          box: 'border-red-200/80 dark:border-red-900/60 bg-red-50/40 dark:bg-red-950/20',
          title: 'text-red-700 dark:text-red-300',
          Icon: AlertTriangle,
        },
        tip: {
          box: 'border-amber-200/80 dark:border-amber-900/60 bg-amber-50/40 dark:bg-amber-950/20',
          title: 'text-amber-700 dark:text-amber-300',
          Icon: Lightbulb,
        },
      };
      const style = variants[block.variant] || variants.concept;
      const Icon = style.Icon;
      return (
        <div className={`rounded-lg border px-4 py-3.5 ${style.box}`}>
          <div className={`flex items-center gap-1.5 text-xs font-semibold mb-1 ${style.title}`}>
            <Icon className="w-3.5 h-3.5" />
            <span>{block.title}</span>
          </div>
          <div className="text-[15px] leading-relaxed text-[#0F172A]/90 dark:text-[#F1F5F9]/90">
            <InlineMathText text={block.text} />
          </div>
        </div>
      );
    }

    case 'example':
      return (
        <div className="rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] overflow-hidden">
          <div className="px-4 py-2.5 bg-[#F8F9FC] dark:bg-[#1A2234]/60 border-b border-[#E2E8F0] dark:border-[#1F2937] text-xs font-semibold text-[#64748B] dark:text-[#94A3B8]">
            Worked Example · {block.title}
          </div>
          <div className="p-5 space-y-3 text-[15px]">
            <div className="font-medium text-[#0F172A] dark:text-[#F1F5F9] leading-relaxed">
              <InlineMathText text={block.problem} />
            </div>
            <ol className="list-decimal pl-5 space-y-1.5 text-[#64748B] dark:text-[#94A3B8] leading-relaxed">
              {block.steps.map((s, idx) => (
                <li key={idx}>
                  <InlineMathText text={s} />
                </li>
              ))}
            </ol>
            <div className="pt-2.5 border-t border-[#E2E8F0]/70 dark:border-[#1F2937] text-sm font-semibold text-[#10B981]">
              Answer: <InlineMathText text={block.answer} />
            </div>
          </div>
        </div>
      );

    case 'table':
      return (
        <div className="overflow-x-auto rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827]">
          <table className="w-full text-left border-collapse text-sm">
            <thead>
              <tr className="bg-[#F8F9FC] dark:bg-[#1A2234]/70 border-b border-[#E2E8F0] dark:border-[#1F2937]">
                {block.headers.map((h, i) => (
                  <th
                    key={i}
                    className="px-4 py-2.5 text-xs font-semibold text-[#64748B] dark:text-[#94A3B8]"
                  >
                    <InlineMathText text={h} />
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E2E8F0]/70 dark:divide-[#1F2937]">
              {block.rows.map((row, rIdx) => (
                <tr key={rIdx}>
                  {row.map((cell, cIdx) => (
                    <td
                      key={cIdx}
                      className="px-4 py-2.5 text-[#0F172A]/90 dark:text-[#F1F5F9]/90"
                    >
                      <InlineMathText text={cell} />
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      );

    case 'code':
      return (
        <div className="rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-[#0B0F17] text-[#F1F5F9] overflow-hidden">
          {block.caption && (
            <div className="px-4 py-2 text-[11px] font-mono text-[#94A3B8] bg-[#111827] border-b border-[#1F2937] flex items-center justify-between">
              <span>{block.caption}</span>
              <span className="uppercase">{block.language}</span>
            </div>
          )}
          <pre className="p-4 text-xs sm:text-sm font-mono overflow-x-auto leading-relaxed">
            <code>{block.code}</code>
          </pre>
        </div>
      );

    case 'diagram':
      return <TopicDiagram kind={block.kind} caption={block.caption} />;

    default:
      return null;
  }
}
