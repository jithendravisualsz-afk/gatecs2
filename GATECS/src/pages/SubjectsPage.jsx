import React, { useEffect, useMemo, useState } from 'react';
import { Link, useParams, useSearchParams } from 'react-router-dom';
import {
  ArrowLeft,
  ArrowRight,
  Bookmark,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  Circle,
  Search,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { dataService } from '../services/dataService';
import { getSubjectTheme } from '../data/subjectThemes';
import { SubjectIllustration } from '../components/SubjectIllustration';
import { EmptyState } from '../components/StateViews';

export function SubjectsPage() {
  const { subjectId } = useParams();
  const [searchParams] = useSearchParams();
  const { state, toggleTopicCompleted, toggleBookmark } = useApp();

  const subject = useMemo(
    () => dataService.getSubjectById(subjectId),
    [subjectId]
  );

  const [topicQuery, setTopicQuery] = useState('');
  const [expandedChapters, setExpandedChapters] = useState({});

  useEffect(() => {
    if (!subject) return;
    const targetChapter = searchParams.get('chapter');
    const initial = {};
    subject.chapters.forEach((ch, idx) => {
      initial[ch.id] = targetChapter ? ch.id === targetChapter : idx < 2 || subject.chapters.length <= 4;
    });
    setExpandedChapters(initial);
    setTopicQuery('');
  }, [subject, searchParams]);

  const allQuestions = dataService.getQuestions();

  if (!subject) {
    return (
      <EmptyState
        title="Subject not found"
        description="Please choose a subject from the GATE CSE library."
        action={
          <Link
            to="/subjects"
            className="px-4 py-2 rounded-lg text-xs font-medium bg-[#4F46E5] text-white"
          >
            Back to All Subjects
          </Link>
        }
      />
    );
  }

  const theme = getSubjectTheme(subject.id);
  const subjectTopics = subject.chapters.flatMap((c) => c.topics);
  const completedCount = subjectTopics.filter((t) =>
    state.completedTopics.includes(t.id)
  ).length;
  const progressPct = subjectTopics.length
    ? Math.round((completedCount / subjectTopics.length) * 100)
    : 0;

  const q = topicQuery.trim().toLowerCase();
  const filteredChapters = subject.chapters
    .map((ch) => ({
      ...ch,
      topics: q
        ? ch.topics.filter(
            (t) =>
              t.title.toLowerCase().includes(q) ||
              ch.title.toLowerCase().includes(q)
          )
        : ch.topics,
    }))
    .filter((ch) => ch.topics.length > 0);

  function toggleChapter(chId) {
    setExpandedChapters((prev) => ({ ...prev, [chId]: !prev[chId] }));
  }

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      {/* Back Navigation */}
      <div>
        <Link
          to="/subjects"
          className="inline-flex items-center gap-1.5 text-xs font-medium text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9] transition-colors"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to All Subjects</span>
        </Link>
      </div>

      {/* Focused Subject Header */}
      <header className="flex flex-col sm:flex-row sm:items-center justify-between gap-6 pb-6 border-b border-[#E2E8F0] dark:border-[#1F2937]">
        <div className="space-y-2.5 max-w-xl">
          <h1 className="text-2xl sm:text-3xl font-semibold tracking-tight text-[#0F172A] dark:text-[#F1F5F9]">
            {subject.name}
          </h1>
          <p className="text-[15px] text-[#64748B] dark:text-[#94A3B8] leading-relaxed">
            {subject.description}
          </p>
          <div className="flex items-center gap-3 pt-1">
            <div className="w-32 h-1.5 rounded-full bg-[#F1F5F9] dark:bg-[#1A2234] overflow-hidden">
              <div
                className={`h-full rounded-full ${theme.progressBar} transition-all duration-300`}
                style={{ width: `${progressPct}%` }}
              />
            </div>
            <span className="text-xs font-medium text-[#64748B] dark:text-[#94A3B8]">
              {completedCount} of {subjectTopics.length} topics completed
            </span>
          </div>
        </div>

        <div className={`self-start sm:self-center shrink-0 rounded-2xl p-3 ${theme.tintBg}`}>
          <SubjectIllustration subjectId={subject.id} className="w-24 h-20" />
        </div>
      </header>

      {/* Subtle Integrated Topic Search */}
      <div className="flex items-center justify-between gap-4">
        <div className="relative flex-1 max-w-sm">
          <Search className="w-4 h-4 text-[#64748B] dark:text-[#94A3B8] absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={topicQuery}
            onChange={(e) => setTopicQuery(e.target.value)}
            placeholder="Filter topics in this subject..."
            className="w-full pl-9 pr-3 py-2 text-sm rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#0F172A] dark:text-[#F1F5F9] placeholder:text-[#64748B] focus:outline-none focus:ring-2 focus:ring-[#4F46E5] dark:focus:ring-[#818CF8]"
          />
        </div>
        <span className="text-xs text-[#64748B] dark:text-[#94A3B8]">
          {subject.chapters.length} {subject.chapters.length === 1 ? 'chapter' : 'chapters'}
        </span>
      </div>

      {/* Chapter Accordions */}
      {filteredChapters.length === 0 ? (
        <EmptyState
          title="No matching topics"
          description="Try a different keyword or clear the search input."
          action={
            <button
              type="button"
              onClick={() => setTopicQuery('')}
              className="px-3.5 py-2 rounded-lg text-xs font-medium bg-[#4F46E5] text-white"
            >
              Clear Search
            </button>
          }
        />
      ) : (
        <div className="space-y-4">
          {filteredChapters.map((chapter, idx) => {
            const isOpen = q ? true : expandedChapters[chapter.id] ?? true;
            const chDone = chapter.topics.filter((t) =>
              state.completedTopics.includes(t.id)
            ).length;
            const chapterNum = String(idx + 1).padStart(2, '0');
            const summaryNames = chapter.topics
              .slice(0, 3)
              .map((t) => t.title)
              .join(', ');

            return (
              <section
                key={chapter.id}
                className="rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] overflow-hidden"
              >
                <button
                  type="button"
                  onClick={() => toggleChapter(chapter.id)}
                  aria-expanded={isOpen}
                  className="w-full flex items-center justify-between gap-4 px-5 py-4 text-left hover:bg-[#F8F9FC] dark:hover:bg-[#1A2234]/50 transition-colors"
                >
                  <div className="min-w-0">
                    <div className="flex items-center gap-2.5">
                      <span className={`text-xs font-mono font-semibold ${theme.accentText}`}>
                        {chapterNum}
                      </span>
                      <span className="text-[#E2E8F0] dark:text-[#1F2937]">—</span>
                      <h2 className="text-base sm:text-lg font-semibold text-[#0F172A] dark:text-[#F1F5F9] truncate">
                        {chapter.title}
                      </h2>
                    </div>
                    {!isOpen && summaryNames && (
                      <p className="mt-1 text-xs text-[#64748B] dark:text-[#94A3B8] truncate pl-8">
                        {summaryNames}
                      </p>
                    )}
                  </div>

                  <div className="flex items-center gap-3 shrink-0">
                    <span className="text-xs text-[#64748B] dark:text-[#94A3B8]">
                      {chDone}/{chapter.topics.length}
                    </span>
                    {isOpen ? (
                      <ChevronDown className="w-4 h-4 text-[#64748B]" />
                    ) : (
                      <ChevronRight className="w-4 h-4 text-[#64748B]" />
                    )}
                  </div>
                </button>

                {isOpen && (
                  <div className="border-t border-[#E2E8F0] dark:border-[#1F2937] divide-y divide-[#E2E8F0]/70 dark:divide-[#1F2937]/80">
                    {chapter.topics.map((topic) => {
                      const completed = state.completedTopics.includes(topic.id);
                      const bookmarked = state.bookmarks.topics.includes(topic.id);
                      const qCount = allQuestions.filter((item) => item.topicId === topic.id).length;

                      return (
                        <div
                          key={topic.id}
                          className="group flex items-center justify-between gap-3 px-5 py-3.5 hover:bg-[#F8F9FC] dark:hover:bg-[#1A2234]/45 transition-colors"
                        >
                          <button
                            type="button"
                            onClick={() => toggleTopicCompleted(topic.id)}
                            className="p-1 -ml-1 text-[#64748B] hover:text-[#10B981] transition-colors shrink-0"
                            title={completed ? 'Mark as incomplete' : 'Mark as completed'}
                            aria-label={completed ? `Mark ${topic.title} incomplete` : `Mark ${topic.title} completed`}
                          >
                            {completed ? (
                              <CheckCircle2 className="w-4 h-4 text-[#10B981]" />
                            ) : (
                              <Circle className="w-4 h-4 text-slate-300 dark:text-slate-600" />
                            )}
                          </button>

                          <Link
                            to={`/learn/${topic.id}`}
                            className="flex-1 min-w-0 flex items-center justify-between gap-4 py-0.5 focus:outline-none"
                          >
                            <span
                              className={`text-[15px] font-medium truncate transition-colors ${
                                completed
                                  ? 'text-[#64748B] dark:text-[#94A3B8]'
                                  : 'text-[#0F172A] dark:text-[#F1F5F9] group-hover:text-[#4F46E5] dark:group-hover:text-[#818CF8]'
                              }`}
                            >
                              {topic.title}
                            </span>

                            <div className="flex items-center gap-3 shrink-0">
                              {qCount > 0 && (
                                <span className="text-xs text-[#64748B] dark:text-[#94A3B8]">
                                  {qCount} {qCount === 1 ? 'question' : 'questions'}
                                </span>
                              )}
                              <ArrowRight className="w-4 h-4 text-[#64748B] dark:text-[#94A3B8] opacity-60 group-hover:opacity-100 group-hover:translate-x-0.5 transition-all" />
                            </div>
                          </Link>

                          <button
                            type="button"
                            onClick={() => toggleBookmark('topics', topic.id)}
                            className={`p-1.5 rounded-md transition-opacity shrink-0 ${
                              bookmarked
                                ? 'text-[#4F46E5] dark:text-[#818CF8] opacity-100'
                                : 'text-[#64748B] opacity-0 group-hover:opacity-100 focus:opacity-100 hover:text-[#0F172A] dark:hover:text-[#F1F5F9]'
                            }`}
                            title={bookmarked ? 'Remove bookmark' : 'Bookmark topic'}
                            aria-label={`Bookmark ${topic.title}`}
                          >
                            <Bookmark className={`w-3.5 h-3.5 ${bookmarked ? 'fill-current' : ''}`} />
                          </button>
                        </div>
                      );
                    })}
                  </div>
                )}
              </section>
            );
          })}
        </div>
      )}
    </div>
  );
}
