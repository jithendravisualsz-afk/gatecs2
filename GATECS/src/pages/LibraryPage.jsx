import React, { useEffect, useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import {
  ArrowRight,
  Bookmark,
  CheckCircle2,
  Compass,
  ExternalLink,
  NotebookPen,
  RotateCcw,
  Trash2,
  X,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { dataService } from '../services/dataService';
import { QuestionEngine } from '../components/QuestionEngine';
import { EmptyState } from '../components/StateViews';

export function LibraryPage({ defaultTab = 'topics' }) {
  const [searchParams, setSearchParams] = useSearchParams();
  const {
    state,
    privateLaOverlays,
    allowPrivateStudyActive,
    toggleBookmark,
    toggleMistakeRevised,
    updateMistakeNote,
    removeMistake,
  } = useApp();
  const runtimeOpts = useMemo(
    () => ({ privateOverlays: privateLaOverlays, allowPrivateStudy: allowPrivateStudyActive }),
    [privateLaOverlays, allowPrivateStudyActive]
  );

  const urlTab = searchParams.get('tab');
  const [activeTab, setActiveTab] = useState(() => {
    if (urlTab === 'bookmarks') return 'topics';
    if (urlTab && ['topics', 'questions', 'mistakes', 'resources'].includes(urlTab)) {
      return urlTab;
    }
    return defaultTab;
  });

  const [mistakeFilter, setMistakeFilter] = useState('all'); // all | unrevised | revised
  const [retryQuestionId, setRetryQuestionId] = useState(null);

  useEffect(() => {
    if (urlTab && ['topics', 'questions', 'mistakes', 'resources'].includes(urlTab)) {
      setActiveTab(urlTab);
    }
  }, [urlTab]);

  function selectTab(tabId) {
    setActiveTab(tabId);
    setRetryQuestionId(null);
    const next = new URLSearchParams(searchParams);
    next.set('tab', tabId);
    setSearchParams(next, { replace: true });
  }

  const bookmarkedTopics = useMemo(
    () =>
      state.bookmarks.topics
        .map((id) => dataService.getTopicContext(id)?.current)
        .filter(Boolean),
    [state.bookmarks.topics]
  );

  const bookmarkedQuestions = useMemo(
    () =>
      state.bookmarks.questions
        .map((id) => dataService.getQuestionById(id, runtimeOpts))
        .filter(Boolean),
    [state.bookmarks.questions, runtimeOpts]
  );

  const savedResources = useMemo(
    () =>
      dataService
        .getResources()
        .filter((r) => state.bookmarks.resources.includes(r.id)),
    [state.bookmarks.resources]
  );

  const mistakeEntries = useMemo(() => {
    return Object.values(state.mistakes)
      .map((entry) => {
        const question = dataService.getQuestionById(entry.questionId, runtimeOpts);
        if (!question) return null;
        return { ...entry, question };
      })
      .filter(Boolean)
      .filter((item) => {
        if (mistakeFilter === 'unrevised') return !item.revised;
        if (mistakeFilter === 'revised') return item.revised;
        return true;
      })
      .sort((a, b) => b.addedAt - a.addedAt);
  }, [state.mistakes, mistakeFilter, runtimeOpts]);

  const retryQuestion = retryQuestionId
    ? dataService.getQuestionById(retryQuestionId, runtimeOpts)
    : null;

  const tabs = [
    { id: 'topics', label: 'Bookmarked Topics', count: bookmarkedTopics.length },
    { id: 'questions', label: 'Bookmarked Questions', count: bookmarkedQuestions.length },
    { id: 'mistakes', label: 'Mistake Notebook', count: Object.keys(state.mistakes).length },
    { id: 'resources', label: 'Saved Resources', count: savedResources.length },
  ];

  return (
    <div className="max-w-4xl mx-auto space-y-7">
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-semibold tracking-tight text-[#0F172A] dark:text-[#F1F5F9]">
            My Library
          </h1>
          <p className="text-sm text-[#64748B] dark:text-[#94A3B8] mt-1">
            Your saved topics, bookmarked questions, mistake notebook, and learning resources.
          </p>
        </div>

        <Link
          to="/resources"
          className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-medium border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#0F172A] dark:text-[#F1F5F9] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234] transition-colors self-start"
        >
          <Compass className="w-3.5 h-3.5 text-[#4F46E5] dark:text-[#818CF8]" />
          <span>Browse All Resources</span>
        </Link>
      </header>

      {/* Four Clean Sections Tabs */}
      <div className="flex items-center gap-1 border-b border-[#E2E8F0] dark:border-[#1F2937] overflow-x-auto">
        {tabs.map((t) => {
          const active = activeTab === t.id;
          return (
            <button
              key={t.id}
              type="button"
              onClick={() => selectTab(t.id)}
              className={`shrink-0 px-3.5 py-2.5 text-xs sm:text-sm font-medium border-b-2 transition-colors ${
                active
                  ? 'border-[#4F46E5] dark:border-[#818CF8] text-[#4F46E5] dark:text-[#818CF8]'
                  : 'border-transparent text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]'
              }`}
            >
              <span>{t.label}</span>
              <span className="ml-1.5 text-[11px] opacity-75">({t.count})</span>
            </button>
          );
        })}
      </div>

      {/* Bookmarked Topics */}
      {activeTab === 'topics' && (
        bookmarkedTopics.length === 0 ? (
          <EmptyState
            icon={Bookmark}
            title="No bookmarked topics yet"
            description="Bookmark any topic while studying to keep it close at hand."
            action={
              <Link
                to="/subjects"
                className="px-4 py-2 rounded-lg text-xs font-medium bg-[#4F46E5] text-white"
              >
                Explore Subjects
              </Link>
            }
          />
        ) : (
          <div className="divide-y divide-[#E2E8F0] dark:divide-[#1F2937] rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827]">
            {bookmarkedTopics.map((topic) => (
              <div
                key={topic.id}
                className="flex items-center justify-between gap-4 px-5 py-4"
              >
                <Link to={`/learn/${topic.id}`} className="min-w-0 flex-1 group">
                  <div className="text-sm font-semibold text-[#0F172A] dark:text-[#F1F5F9] group-hover:text-[#4F46E5] dark:group-hover:text-[#818CF8] truncate">
                    {topic.title}
                  </div>
                  <div className="text-xs text-[#64748B] dark:text-[#94A3B8] mt-0.5 truncate">
                    {topic.subjectName} · {topic.chapterTitle}
                  </div>
                </Link>
                <div className="flex items-center gap-2 shrink-0">
                  <Link
                    to={`/learn/${topic.id}`}
                    className="p-1.5 rounded-lg text-[#4F46E5] dark:text-[#818CF8] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234]"
                    aria-label="Open topic"
                  >
                    <ArrowRight className="w-4 h-4" />
                  </Link>
                  <button
                    type="button"
                    onClick={() => toggleBookmark('topics', topic.id)}
                    className="p-1.5 rounded-lg text-[#64748B] hover:text-[#EF4444]"
                    aria-label="Remove topic bookmark"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )
      )}

      {/* Bookmarked Questions */}
      {activeTab === 'questions' && (
        bookmarkedQuestions.length === 0 ? (
          <EmptyState
            icon={Bookmark}
            title="No bookmarked questions yet"
            description="Save tricky MCQ, MSQ, or NAT problems while practicing to revisit them here."
            action={
              <Link
                to="/practice"
                className="px-4 py-2 rounded-lg text-xs font-medium bg-[#4F46E5] text-white"
              >
                Open Practice
              </Link>
            }
          />
        ) : (
          <div className="divide-y divide-[#E2E8F0] dark:divide-[#1F2937] rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827]">
            {bookmarkedQuestions.map((q) => {
              const sub = dataService.getSubjectById(q.subjectId);
              return (
                <div
                  key={q.id}
                  className="flex items-center justify-between gap-4 px-5 py-4"
                >
                  <Link to={`/practice?q=${q.id}`} className="min-w-0 flex-1 group">
                    <div className="flex items-center gap-2 text-xs text-[#64748B] dark:text-[#94A3B8]">
                      <span className="font-semibold text-[#4F46E5] dark:text-[#818CF8]">
                        {q.type || q.official?.declaredType}
                      </span>
                      <span>·</span>
                      <span>{q.marks || q.official?.declaredMarks}M</span>
                      <span>·</span>
                      <span>{sub?.shortName}</span>
                    </div>
                    <div className="text-sm font-semibold text-[#0F172A] dark:text-[#F1F5F9] group-hover:text-[#4F46E5] dark:group-hover:text-[#818CF8] mt-1 truncate">
                      {q.title}
                    </div>
                  </Link>
                  <div className="flex items-center gap-2 shrink-0">
                    <Link
                      to={`/practice?q=${q.id}`}
                      className="p-1.5 rounded-lg text-[#4F46E5] dark:text-[#818CF8] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234]"
                      aria-label="Practice question"
                    >
                      <ArrowRight className="w-4 h-4" />
                    </Link>
                    <button
                      type="button"
                      onClick={() => toggleBookmark('questions', q.id)}
                      className="p-1.5 rounded-lg text-[#64748B] hover:text-[#EF4444]"
                      aria-label="Remove question bookmark"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        )
      )}

      {/* Mistake Notebook */}
      {activeTab === 'mistakes' && (
        <div className="space-y-5">
          {Object.keys(state.mistakes).length > 0 && (
            <div className="flex items-center gap-2">
              {[
                { id: 'all', label: 'All' },
                { id: 'unrevised', label: 'Needs Review' },
                { id: 'revised', label: 'Revised' },
              ].map((f) => (
                <button
                  key={f.id}
                  type="button"
                  onClick={() => setMistakeFilter(f.id)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-medium border transition-colors ${
                    mistakeFilter === f.id
                      ? 'border-[#4F46E5] dark:border-[#818CF8] bg-[#F1F5F9] dark:bg-[#1A2234] text-[#4F46E5] dark:text-[#818CF8]'
                      : 'border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#64748B] dark:text-[#94A3B8]'
                  }`}
                >
                  {f.label}
                </button>
              ))}
            </div>
          )}

          {/* Non-destructive Inline Retry (preserves historical attempt unless newly submitted) */}
          {retryQuestion && (
            <div className="space-y-2">
              <div className="flex items-center justify-between px-1">
                <span className="text-xs font-semibold text-[#4F46E5] dark:text-[#818CF8]">
                  Retry Mode · Previous attempt remains preserved until you submit
                </span>
                <button
                  type="button"
                  onClick={() => setRetryQuestionId(null)}
                  className="inline-flex items-center gap-1 text-xs text-[#64748B] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]"
                >
                  <X className="w-3.5 h-3.5" />
                  <span>Close Retry</span>
                </button>
              </div>
              <QuestionEngine question={retryQuestion} index={0} total={1} retryMode={true} />
            </div>
          )}

          {mistakeEntries.length === 0 ? (
            <EmptyState
              icon={NotebookPen}
              title={
                Object.keys(state.mistakes).length === 0
                  ? 'Your Mistake Notebook is empty'
                  : 'No mistakes match this filter'
              }
              description={
                Object.keys(state.mistakes).length === 0
                  ? 'Incorrectly answered questions are automatically logged here for targeted retry and personal notes.'
                  : 'Switch the filter above to view other entries.'
              }
              action={
                <Link
                  to="/practice"
                  className="px-4 py-2 rounded-lg text-xs font-medium bg-[#4F46E5] text-white"
                >
                  Practice Questions
                </Link>
              }
            />
          ) : (
            <div className="space-y-3">
              {mistakeEntries.map(({ question, revised, note }) => {
                const sub = dataService.getSubjectById(question.subjectId);
                const topicCtx = dataService.getTopicContext(question.topicId);

                return (
                  <div
                    key={question.id}
                    className="rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] p-5 space-y-3"
                  >
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div>
                        <div className="flex flex-wrap items-center gap-2 text-xs text-[#64748B] dark:text-[#94A3B8]">
                          <span className="font-semibold text-[#4F46E5] dark:text-[#818CF8]">
                            {question.type}
                          </span>
                          <span>·</span>
                          <span>{sub?.shortName}</span>
                          {topicCtx && (
                            <>
                              <span>·</span>
                              <span>{topicCtx.current.title}</span>
                            </>
                          )}
                        </div>
                        <h2 className="mt-1 text-base font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                          {question.title}
                        </h2>
                      </div>

                      <div className="flex flex-wrap items-center gap-2">
                        <button
                          type="button"
                          onClick={() => setRetryQuestionId(question.id)}
                          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-[#4F46E5] hover:bg-[#4338CA] text-white transition-colors"
                        >
                          <RotateCcw className="w-3.5 h-3.5" />
                          <span>Retry</span>
                        </button>

                        <button
                          type="button"
                          onClick={() => toggleMistakeRevised(question.id)}
                          className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium border transition-colors ${
                            revised
                              ? 'border-emerald-200 dark:border-emerald-800 bg-emerald-50 dark:bg-emerald-950/40 text-[#10B981]'
                              : 'border-[#E2E8F0] dark:border-[#1F2937] text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]'
                          }`}
                        >
                          <CheckCircle2 className="w-3.5 h-3.5" />
                          <span>{revised ? 'Revised' : 'Mark Revised'}</span>
                        </button>

                        <button
                          type="button"
                          onClick={() => removeMistake(question.id)}
                          className="p-1.5 rounded-lg text-[#64748B] hover:text-[#EF4444]"
                          aria-label="Remove mistake"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>

                    <div>
                      <input
                        type="text"
                        value={note || ''}
                        onChange={(e) => updateMistakeNote(question.id, e.target.value)}
                        placeholder="Add a personal takeaway note (auto-saved)..."
                        className="w-full px-3 py-2 text-xs rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9] placeholder:text-[#64748B] focus:outline-none focus:ring-2 focus:ring-[#4F46E5]"
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* Saved Resources */}
      {activeTab === 'resources' && (
        savedResources.length === 0 ? (
          <EmptyState
            icon={Compass}
            title="No saved resources yet"
            description="Bookmark helpful lectures, textbooks, or papers from Resource Discovery."
            action={
              <Link
                to="/resources"
                className="px-4 py-2 rounded-lg text-xs font-medium bg-[#4F46E5] text-white"
              >
                Discover Resources
              </Link>
            }
          />
        ) : (
          <div className="divide-y divide-[#E2E8F0] dark:divide-[#1F2937] rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827]">
            {savedResources.map((res) => (
              <div
                key={res.id}
                className="flex items-center justify-between gap-4 px-5 py-4"
              >
                <div className="min-w-0">
                  <div className="text-sm font-semibold text-[#0F172A] dark:text-[#F1F5F9] truncate">
                    {res.title}
                  </div>
                  <div className="text-xs text-[#64748B] dark:text-[#94A3B8] mt-0.5">
                    {res.type} · {res.provider}
                  </div>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <a
                    href={res.url}
                    target="_blank"
                    rel="noreferrer"
                    className="p-1.5 rounded-lg text-[#4F46E5] dark:text-[#818CF8] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234]"
                    aria-label="Open saved resource"
                  >
                    <ExternalLink className="w-4 h-4" />
                  </a>
                  <button
                    type="button"
                    onClick={() => toggleBookmark('resources', res.id)}
                    className="p-1.5 rounded-lg text-[#64748B] hover:text-[#EF4444]"
                    aria-label="Remove saved resource"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )
      )}
    </div>
  );
}
