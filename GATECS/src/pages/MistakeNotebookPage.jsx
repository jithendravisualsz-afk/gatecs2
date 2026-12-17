import React, { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  NotebookPen,
  CheckCircle2,
  RotateCcw,
  Trash2,
  X,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { dataService } from '../services/dataService';
import { QuestionEngine } from '../components/QuestionEngine';
import { EmptyState } from '../components/StateViews';

export function MistakeNotebookPage() {
  const {
    state,
    toggleMistakeRevised,
    updateMistakeNote,
    removeMistake,
    clearQuestionAttempt,
  } = useApp();

  const [filter, setFilter] = useState('all'); // all | unrevised | revised
  const [retryQuestionId, setRetryQuestionId] = useState(null);

  const mistakeEntries = useMemo(() => {
    return Object.values(state.mistakes)
      .map((entry) => {
        const question = dataService.getQuestionById(entry.questionId);
        if (!question) return null;
        return { ...entry, question };
      })
      .filter(Boolean)
      .filter((item) => {
        if (filter === 'unrevised') return !item.revised;
        if (filter === 'revised') return item.revised;
        return true;
      })
      .sort((a, b) => b.addedAt - a.addedAt);
  }, [state.mistakes, filter]);

  const retryQuestion = retryQuestionId
    ? dataService.getQuestionById(retryQuestionId)
    : null;

  function handleStartRetry(questionId) {
    clearQuestionAttempt(questionId);
    setRetryQuestionId(questionId);
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-lg font-semibold text-slate-900 dark:text-white">
            Mistake Notebook
          </h1>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Incorrectly answered questions are automatically logged here for targeted retry and revision.
          </p>
        </div>

        <div className="flex items-center gap-1.5">
          {[
            { id: 'all', label: 'All' },
            { id: 'unrevised', label: 'Needs Review' },
            { id: 'revised', label: 'Revised' },
          ].map((f) => (
            <button
              key={f.id}
              onClick={() => setFilter(f.id)}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium border transition-colors ${
                filter === f.id
                  ? 'border-indigo-200 dark:border-indigo-800 bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300'
                  : 'border-slate-200 dark:border-slate-800 bg-white dark:bg-[#111827] text-slate-600 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800'
              }`}
            >
              {f.label}
            </button>
          ))}
        </div>
      </div>

      {/* Inline Retry Panel */}
      {retryQuestion && (
        <div className="space-y-2">
          <div className="flex items-center justify-between px-1">
            <span className="text-xs font-semibold text-indigo-600 dark:text-indigo-400">
              Retrying Mistake Entry
            </span>
            <button
              onClick={() => setRetryQuestionId(null)}
              className="inline-flex items-center gap-1 text-xs text-slate-500 hover:text-slate-800 dark:hover:text-slate-200"
            >
              <X className="w-3.5 h-3.5" />
              <span>Close Retry</span>
            </button>
          </div>
          <QuestionEngine question={retryQuestion} index={0} total={1} />
        </div>
      )}

      {mistakeEntries.length === 0 ? (
        <EmptyState
          icon={NotebookPen}
          title={
            Object.keys(state.mistakes).length === 0
              ? 'Your Mistake Notebook is clean'
              : 'No mistakes match this filter'
          }
          description={
            Object.keys(state.mistakes).length === 0
              ? 'Any incorrect submission in PYQ Practice is automatically captured here with retry and reflection notes.'
              : 'Switch the filter above to see your other logged mistakes.'
          }
          action={
            <Link
              to="/practice"
              className="px-3.5 py-2 rounded-lg text-xs font-medium bg-[#4F46E5] text-white"
            >
              Go to PYQ Practice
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
                className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#111827] p-4 sm:p-5 space-y-3"
              >
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="px-2 py-0.5 text-[10px] font-semibold rounded bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300">
                        {question.type}
                      </span>
                      <span className="text-xs font-medium text-slate-500 dark:text-slate-400">
                        {sub?.shortName} · {topicCtx?.current.title}
                      </span>
                      <span
                        className={`px-2 py-0.5 text-[10px] font-semibold rounded ${
                          revised
                            ? 'bg-emerald-50 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300'
                            : 'bg-amber-50 text-amber-700 dark:bg-amber-950/60 dark:text-amber-300'
                        }`}
                      >
                        {revised ? 'Revised' : 'Needs Review'}
                      </span>
                    </div>
                    <h2 className="mt-1.5 text-sm font-semibold text-slate-900 dark:text-white">
                      {question.title}
                    </h2>
                  </div>

                  <div className="flex flex-wrap items-center gap-2">
                    <button
                      type="button"
                      onClick={() => handleStartRetry(question.id)}
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-[#4F46E5] text-white hover:bg-[#4338CA] transition-colors"
                    >
                      <RotateCcw className="w-3.5 h-3.5" />
                      <span>Retry</span>
                    </button>

                    <button
                      type="button"
                      onClick={() => toggleMistakeRevised(question.id)}
                      className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium border transition-colors ${
                        revised
                          ? 'border-emerald-300 dark:border-emerald-800 bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-300'
                          : 'border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800'
                      }`}
                    >
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      <span>{revised ? 'Revised' : 'Mark as Revised'}</span>
                    </button>

                    <button
                      type="button"
                      onClick={() => removeMistake(question.id)}
                      className="p-1.5 rounded-lg text-slate-400 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-950/30"
                      aria-label="Remove from mistake notebook"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>

                {/* Personal Reflection / Pitfall Note */}
                <div>
                  <label className="block text-[11px] font-medium text-slate-500 dark:text-slate-400 mb-1">
                    Why did I miss this? (saved automatically)
                  </label>
                  <input
                    type="text"
                    value={note || ''}
                    onChange={(e) => updateMistakeNote(question.id, e.target.value)}
                    placeholder="e.g., Forgot Sylvester's inequality lower bound, or misread MSB select line..."
                    className="w-full px-3 py-2 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50/70 dark:bg-slate-900 text-slate-800 dark:text-slate-200 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  />
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
