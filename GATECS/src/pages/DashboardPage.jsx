import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, BookOpen, CheckCircle2, Clock } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { dataService } from '../services/dataService';
import { getSubjectTheme } from '../data/subjectThemes';
import { SubjectIllustration } from '../components/SubjectIllustration';

export function DashboardPage() {
  const { state, stats } = useApp();
  const subjects = dataService.getSubjects();

  const lastVisited = state.recentTopics[0]?.topicId
    ? dataService.getTopicContext(state.recentTopics[0].topicId)
    : null;

  const recentTopicItems = state.recentTopics
    .map((entry) => {
      const ctx = dataService.getTopicContext(entry.topicId);
      return ctx ? ctx.current : null;
    })
    .filter(Boolean)
    .slice(0, 4);

  // Subtle subject progress for the active continued subject
  const continuedSubjectProgress = lastVisited
    ? (() => {
        const subTopics = lastVisited.subject.chapters.flatMap((c) => c.topics);
        const done = subTopics.filter((t) => state.completedTopics.includes(t.id)).length;
        return subTopics.length ? Math.round((done / subTopics.length) * 100) : 0;
      })()
    : 0;

  return (
    <div className="space-y-10">
      {/* Restrained Welcome + Compact Continuation */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
        <div className="lg:col-span-6 space-y-2">
          <h1 className="text-3xl sm:text-4xl font-semibold tracking-tight text-[#0F172A] dark:text-[#F1F5F9]">
            Your GATE journey starts here.
          </h1>
          <p className="text-base text-[#64748B] dark:text-[#94A3B8] leading-relaxed max-w-lg">
            Explore the GATE CSE syllabus, read distraction-free notes, and sharpen problem solving across MCQ, MSQ, and NAT formats.
          </p>
        </div>

        {/* Compact Continuation / First-Time Action Card */}
        <div className="lg:col-span-6">
          {lastVisited ? (
            <div className="rounded-2xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] p-5 sm:p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="min-w-0 space-y-1.5">
                <div className="text-xs font-medium text-[#4F46E5] dark:text-[#818CF8]">
                  Continue Learning · {lastVisited.subject.shortName}
                </div>
                <h2 className="text-lg font-semibold text-[#0F172A] dark:text-[#F1F5F9] truncate">
                  {lastVisited.current.title}
                </h2>
                <div className="flex items-center gap-3 text-xs text-[#64748B] dark:text-[#94A3B8]">
                  <span className="truncate">{lastVisited.current.chapterTitle}</span>
                  <span>·</span>
                  <span className="shrink-0">{continuedSubjectProgress}% subject done</span>
                </div>
              </div>

              <Link
                to={`/learn/${lastVisited.current.id}`}
                className="shrink-0 inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl text-xs sm:text-sm font-semibold bg-[#4F46E5] hover:bg-[#4338CA] dark:bg-[#6366F1] dark:hover:bg-[#818CF8] text-white transition-colors"
              >
                <span>Continue Learning</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
          ) : (
            <div className="rounded-2xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] p-5 sm:p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="space-y-1">
                <div className="text-xs font-medium text-[#4F46E5] dark:text-[#818CF8]">
                  Ready to begin
                </div>
                <h2 className="text-lg font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                  Pick a subject or start with Linear Algebra
                </h2>
                <p className="text-xs text-[#64748B] dark:text-[#94A3B8]">
                  Your completed topics and practice attempts save automatically.
                </p>
              </div>

              <Link
                to="/learn/em-la-matrices"
                className="shrink-0 inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl text-xs sm:text-sm font-semibold bg-[#4F46E5] hover:bg-[#4338CA] dark:bg-[#6366F1] dark:hover:bg-[#818CF8] text-white transition-colors"
              >
                <BookOpen className="w-4 h-4" />
                <span>Start Learning</span>
              </Link>
            </div>
          )}
        </div>
      </section>

      {/* Dominant Section: Explore Subjects */}
      <section className="space-y-5">
        <div className="flex items-end justify-between gap-4">
          <div>
            <h2 className="text-xl sm:text-2xl font-semibold tracking-tight text-[#0F172A] dark:text-[#F1F5F9]">
              Explore Subjects
            </h2>
            <p className="text-sm text-[#64748B] dark:text-[#94A3B8] mt-0.5">
              All 11 GATE CSE syllabus areas
            </p>
          </div>
          <Link
            to="/subjects"
            className="inline-flex items-center gap-1.5 text-sm font-medium text-[#4F46E5] dark:text-[#818CF8] hover:underline shrink-0"
          >
            <span>Open subject library</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {subjects.map((subject) => {
            const theme = getSubjectTheme(subject.id);
            const topics = subject.chapters.flatMap((c) => c.topics);
            const completed = topics.filter((t) =>
              state.completedTopics.includes(t.id)
            ).length;
            const pct = topics.length ? Math.round((completed / topics.length) * 100) : 0;

            return (
              <Link
                key={subject.id}
                to={`/subjects/${subject.id}`}
                className={`group rounded-2xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] ${theme.hoverBorder} p-5 flex items-center justify-between gap-4 min-h-[132px] transition-all duration-200 hover:-translate-y-0.5 hover:shadow-xs`}
              >
                <div className="min-w-0 flex-1 space-y-2">
                  <div className="text-xs font-medium text-[#64748B] dark:text-[#94A3B8]">
                    {subject.chapters.length} {subject.chapters.length === 1 ? 'chapter' : 'chapters'} · {topics.length} topics
                  </div>
                  <h3 className="text-base sm:text-lg font-semibold text-[#0F172A] dark:text-[#F1F5F9] leading-snug break-words">
                    {subject.name}
                  </h3>
                  {completed > 0 && (
                    <div className="flex items-center gap-2 pt-0.5">
                      <div className="w-20 h-1 rounded-full bg-[#F1F5F9] dark:bg-[#1A2234] overflow-hidden">
                        <div
                          className={`h-full rounded-full ${theme.progressBar}`}
                          style={{ width: `${pct}%` }}
                        />
                      </div>
                      <span className="text-[11px] text-[#64748B] dark:text-[#94A3B8]">
                        {completed}/{topics.length}
                      </span>
                    </div>
                  )}
                </div>

                <div
                  className={`shrink-0 rounded-xl p-1.5 ${theme.tintBg} transition-transform duration-200 group-hover:translate-x-0.5 group-hover:-translate-y-0.5`}
                >
                  <SubjectIllustration subjectId={subject.id} className="w-16 h-14 sm:w-20 sm:h-16" />
                </div>
              </Link>
            );
          })}
        </div>
      </section>

      {/* Secondary Compact Progress Summary + Recent Learning (only if history exists) */}
      <section className="pt-4 border-t border-[#E2E8F0] dark:border-[#1F2937] space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] px-5 py-3.5 text-sm">
          <span className="text-xs font-semibold uppercase tracking-wider text-[#64748B] dark:text-[#94A3B8]">
            Preparation Summary
          </span>
          <div className="flex flex-wrap items-center gap-x-6 gap-y-2 text-xs sm:text-sm">
            <div>
              <span className="font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                {stats.completedTopicsCount}/{stats.totalTopics}
              </span>{' '}
              <span className="text-[#64748B] dark:text-[#94A3B8]">topics completed</span>
            </div>
            <div>
              <span className="font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                {stats.solvedQuestionsCount}/{stats.totalQuestions}
              </span>{' '}
              <span className="text-[#64748B] dark:text-[#94A3B8]">questions solved</span>
            </div>
            <div>
              <span className="font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                {stats.solvedQuestionsCount > 0 ? `${stats.accuracy}%` : '—'}
              </span>{' '}
              <span className="text-[#64748B] dark:text-[#94A3B8]">accuracy</span>
            </div>
          </div>
        </div>

        {recentTopicItems.length > 0 && (
          <div className="space-y-3">
            <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#64748B] dark:text-[#94A3B8]">
              <Clock className="w-3.5 h-3.5" />
              <span>Recently Studied</span>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
              {recentTopicItems.map((topic) => {
                const done = state.completedTopics.includes(topic.id);
                return (
                  <Link
                    key={topic.id}
                    to={`/learn/${topic.id}`}
                    className="rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] px-4 py-3 hover:border-[#4F46E5]/50 dark:hover:border-[#818CF8]/50 transition-colors flex items-center justify-between gap-2"
                  >
                    <div className="min-w-0">
                      <div className="text-sm font-medium text-[#0F172A] dark:text-[#F1F5F9] truncate">
                        {topic.title}
                      </div>
                      <div className="text-xs text-[#64748B] dark:text-[#94A3B8] truncate">
                        {topic.subjectShort}
                      </div>
                    </div>
                    {done && <CheckCircle2 className="w-4 h-4 text-[#10B981] shrink-0" />}
                  </Link>
                );
              })}
            </div>
          </div>
        )}
      </section>
    </div>
  );
}
