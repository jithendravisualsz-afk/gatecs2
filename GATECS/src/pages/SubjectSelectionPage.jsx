import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { dataService } from '../services/dataService';
import { getSubjectTheme } from '../data/subjectThemes';
import { SubjectIllustration } from '../components/SubjectIllustration';

export function SubjectSelectionPage() {
  const { state } = useApp();
  const subjects = dataService.getSubjects();

  return (
    <div className="space-y-8">
      {/* Page Header */}
      <header className="max-w-2xl">
        <h1 className="text-3xl sm:text-4xl font-semibold tracking-tight text-[#0F172A] dark:text-[#F1F5F9]">
          Explore Subjects
        </h1>
        <p className="mt-2 text-base text-[#64748B] dark:text-[#94A3B8] leading-relaxed">
          Select a GATE CSE subject to browse its chapters, read structured notes, and practice questions.
        </p>
      </header>

      {/* Spacious 11-Subject Digital Library Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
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
              className={`group relative rounded-2xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] ${theme.hoverBorder} min-h-[208px] p-6 flex flex-col justify-between overflow-hidden transition-all duration-200 hover:-translate-y-0.5 hover:shadow-sm focus:outline-none focus:ring-2 focus:ring-[#4F46E5] dark:focus:ring-[#818CF8]`}
            >
              {/* Top Row: Subject Title + Dedicated Tinted Illustration Zone */}
              <div className="flex items-start justify-between gap-4">
                <div className="min-w-0 flex-1 pr-2">
                  <div className={`text-xs font-medium mb-1.5 ${theme.accentText}`}>
                    {subject.chapters.length} {subject.chapters.length === 1 ? 'chapter' : 'chapters'} · {topics.length} topics
                  </div>
                  <h2 className="text-xl font-semibold tracking-tight text-[#0F172A] dark:text-[#F1F5F9] leading-snug break-words">
                    {subject.name}
                  </h2>
                </div>

                {/* Soft tinted illustration container kept clear of text */}
                <div
                  className={`shrink-0 rounded-xl p-2 ${theme.tintBg} transition-transform duration-200 group-hover:translate-x-0.5 group-hover:-translate-y-0.5`}
                >
                  <SubjectIllustration subjectId={subject.id} className="w-20 h-16 sm:w-24 sm:h-20" />
                </div>
              </div>

              {/* Bottom Row: Subtle Progress (only when > 0) + Arrow */}
              <div className="mt-6 pt-4 border-t border-[#E2E8F0]/70 dark:border-[#1F2937]/80 flex items-center justify-between gap-4">
                {completed > 0 ? (
                  <div className="flex items-center gap-3 flex-1 min-w-0">
                    <div className="flex-1 max-w-[140px] h-1.5 rounded-full bg-[#F1F5F9] dark:bg-[#1A2234] overflow-hidden">
                      <div
                        className={`h-full rounded-full ${theme.progressBar} transition-all duration-300`}
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                    <span className="text-xs font-medium text-[#64748B] dark:text-[#94A3B8] whitespace-nowrap">
                      {completed}/{topics.length} completed
                    </span>
                  </div>
                ) : (
                  <span className="text-xs text-[#64748B] dark:text-[#94A3B8]">
                    Open syllabus
                  </span>
                )}

                <span
                  className={`inline-flex items-center justify-center w-7 h-7 rounded-full bg-[#F1F5F9] dark:bg-[#1A2234] text-[#64748B] dark:text-[#94A3B8] group-hover:text-[#0F172A] dark:group-hover:text-[#F1F5F9] transition-all duration-200 group-hover:translate-x-0.5 shrink-0`}
                >
                  <ArrowRight className="w-3.5 h-3.5" />
                </span>
              </div>
            </Link>
          );
        })}
      </div>
    </div>
  );
}
