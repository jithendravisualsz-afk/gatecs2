import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Bookmark,
  FileText,
  HelpCircle,
  Compass,
  Layers,
  Trash2,
  ArrowRight,
  ExternalLink,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { dataService } from '../services/dataService';
import { InlineMathText } from '../components/MathText';
import { EmptyState } from '../components/StateViews';

export function BookmarksPage() {
  const { state, stats, toggleBookmark } = useApp();
  const [tab, setTab] = useState('all'); // all | topics | questions | revision | resources

  const bookmarkedTopics = state.bookmarks.topics
    .map((id) => dataService.getTopicContext(id)?.current)
    .filter(Boolean);

  const bookmarkedQuestions = state.bookmarks.questions
    .map((id) => dataService.getQuestionById(id))
    .filter(Boolean);

  const bookmarkedRevision = dataService
    .getRevisionCards()
    .filter((c) => state.bookmarks.revision.includes(c.id));

  const bookmarkedResources = dataService
    .getResources()
    .filter((r) => state.bookmarks.resources.includes(r.id));

  const showTopics = tab === 'all' || tab === 'topics';
  const showQuestions = tab === 'all' || tab === 'questions';
  const showRevision = tab === 'all' || tab === 'revision';
  const showResources = tab === 'all' || tab === 'resources';

  const isCurrentEmpty =
    (tab === 'all' && stats.totalBookmarksCount === 0) ||
    (tab === 'topics' && bookmarkedTopics.length === 0) ||
    (tab === 'questions' && bookmarkedQuestions.length === 0) ||
    (tab === 'revision' && bookmarkedRevision.length === 0) ||
    (tab === 'resources' && bookmarkedResources.length === 0);

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-lg font-semibold text-slate-900 dark:text-white">Bookmarks</h1>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Quick access to saved topics, practice questions, revision notes, and resources.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-1.5">
          {[
            { id: 'all', label: `All (${stats.totalBookmarksCount})` },
            { id: 'topics', label: `Topics (${bookmarkedTopics.length})` },
            { id: 'questions', label: `Questions (${bookmarkedQuestions.length})` },
            { id: 'revision', label: `Revision (${bookmarkedRevision.length})` },
            { id: 'resources', label: `Resources (${bookmarkedResources.length})` },
          ].map((item) => (
            <button
              key={item.id}
              onClick={() => setTab(item.id)}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium border transition-colors ${
                tab === item.id
                  ? 'border-indigo-200 dark:border-indigo-800 bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300'
                  : 'border-slate-200 dark:border-slate-800 bg-white dark:bg-[#111827] text-slate-600 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800'
              }`}
            >
              {item.label}
            </button>
          ))}
        </div>
      </div>

      {isCurrentEmpty ? (
        <EmptyState
          icon={Bookmark}
          title="No bookmarks here yet"
          description="Use the bookmark icon on any topic, question, revision card, or resource to save it here."
          action={
            <Link
              to="/subjects"
              className="px-3.5 py-2 rounded-lg text-xs font-medium bg-[#4F46E5] text-white"
            >
              Explore Syllabus
            </Link>
          }
        />
      ) : (
        <div className="space-y-6">
          {/* Topics */}
          {showTopics && bookmarkedTopics.length > 0 && (
            <section className="space-y-2.5">
              <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-500 flex items-center gap-1.5">
                <FileText className="w-3.5 h-3.5" />
                <span>Saved Topics</span>
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {bookmarkedTopics.map((topic) => (
                  <div
                    key={topic.id}
                    className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#111827] p-4 flex items-center justify-between gap-3"
                  >
                    <Link to={`/learn/${topic.id}`} className="min-w-0 flex-1 group">
                      <div className="text-sm font-semibold text-slate-900 dark:text-white group-hover:text-indigo-600 dark:group-hover:text-indigo-400 truncate">
                        {topic.title}
                      </div>
                      <div className="text-xs text-slate-500 dark:text-slate-400 mt-0.5 truncate">
                        {topic.subjectName} · {topic.chapterTitle}
                      </div>
                    </Link>
                    <div className="flex items-center gap-2 shrink-0">
                      <Link
                        to={`/learn/${topic.id}`}
                        className="p-1.5 rounded-lg text-indigo-600 dark:text-indigo-400 hover:bg-indigo-50 dark:hover:bg-indigo-950/50"
                        title="Open topic"
                      >
                        <ArrowRight className="w-4 h-4" />
                      </Link>
                      <button
                        onClick={() => toggleBookmark('topics', topic.id)}
                        className="p-1.5 rounded-lg text-slate-400 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-950/30"
                        aria-label="Remove topic bookmark"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* Questions */}
          {showQuestions && bookmarkedQuestions.length > 0 && (
            <section className="space-y-2.5">
              <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-500 flex items-center gap-1.5">
                <HelpCircle className="w-3.5 h-3.5" />
                <span>Saved Questions</span>
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {bookmarkedQuestions.map((q) => {
                  const sub = dataService.getSubjectById(q.subjectId);
                  return (
                    <div
                      key={q.id}
                      className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#111827] p-4 flex items-center justify-between gap-3"
                    >
                      <Link to={`/practice?q=${q.id}`} className="min-w-0 flex-1 group">
                        <div className="flex items-center gap-2">
                          <span className="text-[10px] font-semibold px-1.5 py-0.5 rounded bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300">
                            {q.type}
                          </span>
                          <span className="text-xs text-slate-500">{q.marks}M</span>
                          <span className="text-xs text-slate-400">· {sub?.shortName}</span>
                        </div>
                        <div className="text-sm font-semibold text-slate-900 dark:text-white group-hover:text-indigo-600 dark:group-hover:text-indigo-400 mt-1 truncate">
                          {q.title}
                        </div>
                      </Link>
                      <div className="flex items-center gap-2 shrink-0">
                        <Link
                          to={`/practice?q=${q.id}`}
                          className="p-1.5 rounded-lg text-indigo-600 dark:text-indigo-400 hover:bg-indigo-50 dark:hover:bg-indigo-950/50"
                          title="Practice question"
                        >
                          <ArrowRight className="w-4 h-4" />
                        </Link>
                        <button
                          onClick={() => toggleBookmark('questions', q.id)}
                          className="p-1.5 rounded-lg text-slate-400 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-950/30"
                          aria-label="Remove question bookmark"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            </section>
          )}

          {/* Revision Cards */}
          {showRevision && bookmarkedRevision.length > 0 && (
            <section className="space-y-2.5">
              <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-500 flex items-center gap-1.5">
                <Layers className="w-3.5 h-3.5" />
                <span>Saved Revision Notes</span>
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {bookmarkedRevision.map((card) => (
                  <div
                    key={card.id}
                    className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#111827] p-4 flex items-start justify-between gap-3"
                  >
                    <div className="min-w-0">
                      <div className="text-xs font-semibold text-indigo-600 dark:text-indigo-400">
                        {card.category} · {card.title}
                      </div>
                      <div className="text-sm text-slate-800 dark:text-slate-200 mt-1">
                        <InlineMathText text={card.front} />
                      </div>
                    </div>
                    <button
                      onClick={() => toggleBookmark('revision', card.id)}
                      className="p-1.5 rounded-lg text-slate-400 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-950/30 shrink-0"
                      aria-label="Remove revision bookmark"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* Resources */}
          {showResources && bookmarkedResources.length > 0 && (
            <section className="space-y-2.5">
              <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-500 flex items-center gap-1.5">
                <Compass className="w-3.5 h-3.5" />
                <span>Saved Resources</span>
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {bookmarkedResources.map((res) => (
                  <div
                    key={res.id}
                    className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#111827] p-4 flex items-center justify-between gap-3"
                  >
                    <div className="min-w-0">
                      <div className="text-sm font-semibold text-slate-900 dark:text-white truncate">
                        {res.title}
                      </div>
                      <div className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                        {res.type} · {res.provider}
                      </div>
                    </div>
                    <div className="flex items-center gap-2 shrink-0">
                      <a
                        href={res.url}
                        target="_blank"
                        rel="noreferrer"
                        className="p-1.5 rounded-lg text-indigo-600 dark:text-indigo-400 hover:bg-indigo-50 dark:hover:bg-indigo-950/50"
                        title="Open resource"
                      >
                        <ExternalLink className="w-4 h-4" />
                      </a>
                      <button
                        onClick={() => toggleBookmark('resources', res.id)}
                        className="p-1.5 rounded-lg text-slate-400 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-950/30"
                        aria-label="Remove resource bookmark"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </section>
          )}
        </div>
      )}
    </div>
  );
}
