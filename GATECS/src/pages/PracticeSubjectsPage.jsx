import React, { useMemo } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, BookOpenCheck, Compass, FileText, Play } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { dataService } from '../services/dataService';
import { getSubjectTheme } from '../data/subjectThemes';
import { SubjectIllustration } from '../components/SubjectIllustration';
import { formatCompletionPct, getSubjectPracticeStats, readPracticeResume } from '../utils/practiceSession';

export function PracticeSubjectsPage() {
  const { state, privateLaOverlays, allowPrivateStudyActive } = useApp();
  const subjects = dataService.getSubjects();

  const runtimeOpts = useMemo(
    () => ({ privateOverlays: privateLaOverlays, allowPrivateStudy: allowPrivateStudyActive }),
    [privateLaOverlays, allowPrivateStudyActive]
  );

  const fullCatalog = useMemo(
    () => dataService.getPracticeCatalog({}, runtimeOpts),
    [runtimeOpts]
  );

  const lastResume = useMemo(() => readPracticeResume().last, []);

  const totals = useMemo(() => {
    let pyqs = 0;
    let practice = 0;
    let solved = 0;
    for (const s of subjects) {
      const st = getSubjectPracticeStats(s, fullCatalog, state.questionAttempts);
      pyqs += st.pyqCount;
      practice += st.practiceCount;
      solved += st.solvedTotal;
    }
    return { pyqs, practice, solved };
  }, [subjects, fullCatalog, state.questionAttempts]);

  return (
    <div className="space-y-8">
      {/* Page Header */}
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div className="max-w-2xl">
          <h1 className="text-3xl sm:text-4xl font-semibold tracking-tight text-[#0F172A] dark:text-[#F1F5F9]">
            Practice Subjects
          </h1>
          <p className="mt-2 text-base text-[#64748B] dark:text-[#94A3B8] leading-relaxed">
            Choose a GATE CSE subject to practice chapter-wise, topic-wise, or custom question sets across PYQs and original exercises.
          </p>
          <div className="mt-3 flex flex-wrap items-center gap-3 text-xs text-[#64748B] dark:text-[#94A3B8]">
            <span>
              <strong className="text-[#0F172A] dark:text-[#F1F5F9]">{totals.pyqs}</strong> Playable PYQs
            </span>
            <span>·</span>
            <span>
              <strong className="text-[#0F172A] dark:text-[#F1F5F9]">{totals.practice}</strong> Practice Questions
            </span>
            <span>·</span>
            <span>
              <strong className="text-[#10B981]">{totals.solved}</strong> Solved
            </span>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2 shrink-0 self-start sm:self-auto">
          {lastResume?.url && (
            <Link
              to={lastResume.url}
              className="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl bg-indigo-50 dark:bg-indigo-950/40 border border-indigo-200 dark:border-indigo-900/60 text-xs font-semibold text-[#4F46E5] dark:text-[#818CF8] hover:bg-indigo-100/70 dark:hover:bg-indigo-950/60 transition-colors"
            >
              <Play className="w-3.5 h-3.5 fill-current" />
              <span>Resume: {lastResume.label} (Q{(lastResume.index ?? 0) + 1})</span>
            </Link>
          )}
          <Link
            to="/practice/explorer"
            className="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-xs font-medium text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9] hover:border-[#CBD5E1] dark:hover:border-slate-700 transition-colors shrink-0"
          >
            <Compass className="w-3.5 h-3.5" />
            <span>Question Explorer</span>
          </Link>
        </div>
      </header>

      {/* 11-Subject Cards Grid matching Learn Section */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {subjects.map((subject) => {
          const theme = getSubjectTheme(subject.id);
          const stats = getSubjectPracticeStats(subject, fullCatalog, state.questionAttempts);

          return (
            <Link
              key={subject.id}
              to={`/practice/${subject.id}`}
              className={`group relative rounded-2xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] ${theme.hoverBorder} min-h-[224px] p-6 flex flex-col justify-between overflow-hidden transition-all duration-200 hover:-translate-y-0.5 hover:shadow-sm focus:outline-none focus:ring-2 focus:ring-[#4F46E5] dark:focus:ring-[#818CF8]`}
            >
              {/* Top Row: Subject Title + Dedicated Tinted Illustration Zone */}
              <div className="flex items-start justify-between gap-4">
                <div className="min-w-0 flex-1 pr-2">
                  <div className={`text-xs font-medium mb-1.5 ${theme.accentText}`}>
                    {subject.chapters.length} {subject.chapters.length === 1 ? 'chapter' : 'chapters'}
                  </div>
                  <h2 className="text-xl font-semibold tracking-tight text-[#0F172A] dark:text-[#F1F5F9] leading-snug break-words">
                    {subject.name}
                  </h2>

                  {/* Clear PYQ vs Practice Counts & Separate Progress */}
                  <div className="mt-3 space-y-1.5 text-[11px]">
                    <div className="flex flex-wrap items-center gap-1.5">
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md font-medium bg-[#F1F5F9] dark:bg-[#1A2234] text-[#0F172A] dark:text-[#F1F5F9]">
                        <FileText className="w-3 h-3 text-[#4F46E5] dark:text-[#818CF8]" />
                        {stats.pyqCount > 0
                          ? `PYQs: ${stats.pyqSolved}/${stats.pyqCount} (${formatCompletionPct(stats.pyqProgressPct)})`
                          : 'PYQs: Not available yet'}
                      </span>
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md font-medium bg-[#F1F5F9] dark:bg-[#1A2234] text-[#64748B] dark:text-[#94A3B8]">
                        <BookOpenCheck className="w-3 h-3" />
                        {stats.practiceCount > 0
                          ? `Practice: ${stats.practiceSolved}/${stats.practiceCount} (${formatCompletionPct(stats.practiceProgressPct)})`
                          : 'Practice: Not available yet'}
                      </span>
                    </div>
                  </div>
                </div>

                <div
                  className={`shrink-0 rounded-xl p-2 ${theme.tintBg} transition-transform duration-200 group-hover:translate-x-0.5 group-hover:-translate-y-0.5`}
                >
                  <SubjectIllustration subjectId={subject.id} className="w-20 h-16 sm:w-24 sm:h-20" />
                </div>
              </div>

              {/* Bottom Row: Completion Progress + Progress Bar + Arrow */}
              <div className="mt-6 pt-4 border-t border-[#E2E8F0]/70 dark:border-[#1F2937]/80 flex items-center justify-between gap-4">
                <div className="flex items-center gap-3 flex-1 min-w-0">
                  <div className="flex-1 max-w-[140px] h-1.5 rounded-full bg-[#F1F5F9] dark:bg-[#1A2234] overflow-hidden">
                    <div
                      className={`h-full rounded-full ${theme.progressBar} transition-all duration-300`}
                      style={{ width: `${stats.progressPct ?? 0}%` }}
                    />
                  </div>
                  <span className="text-xs font-medium text-[#64748B] dark:text-[#94A3B8] whitespace-nowrap">
                    {stats.totalPlayable > 0
                      ? `${stats.solvedTotal}/${stats.totalPlayable} · ${formatCompletionPct(stats.progressPct)}`
                      : 'Not available yet'}
                  </span>
                </div>

                <span className="inline-flex items-center justify-center w-7 h-7 rounded-full bg-[#F1F5F9] dark:bg-[#1A2234] text-[#64748B] dark:text-[#94A3B8] group-hover:text-[#0F172A] dark:group-hover:text-[#F1F5F9] transition-all duration-200 group-hover:translate-x-0.5 shrink-0">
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
