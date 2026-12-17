import React, { useMemo, useState } from 'react';
import {
  Bookmark,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Layers,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { dataService } from '../services/dataService';
import { InlineMathText, MathText } from '../components/MathText';
import { EmptyState } from '../components/StateViews';

export function RevisionPage() {
  const { state, toggleBookmark, toggleCardRevised } = useApp();
  const subjects = dataService.getSubjects();

  const [subjectId, setSubjectId] = useState('');
  const [topicId, setTopicId] = useState('');
  const [viewMode, setViewMode] = useState('sheet'); // sheet | flashcards
  const [expandedIds, setExpandedIds] = useState({});

  const activeSubject = useMemo(
    () => (subjectId ? dataService.getSubjectById(subjectId) : null),
    [subjectId]
  );

  const subjectTopics = useMemo(() => {
    if (!activeSubject) return [];
    return activeSubject.chapters.flatMap((c) => c.topics);
  }, [activeSubject]);

  const cards = useMemo(
    () =>
      dataService.getRevisionCards({
        subjectId: subjectId || undefined,
        topicId: topicId || undefined,
      }),
    [subjectId, topicId]
  );

  // Group cards cleanly by subject for Formula Sheet view
  const groupedBySubject = useMemo(() => {
    const groups = new Map();
    for (const card of cards) {
      if (!groups.has(card.subjectId)) {
        groups.set(card.subjectId, []);
      }
      groups.get(card.subjectId).push(card);
    }
    return Array.from(groups.entries()).map(([sId, items]) => ({
      subject: dataService.getSubjectById(sId),
      items,
    }));
  }, [cards]);

  function toggleCard(id) {
    setExpandedIds((prev) => ({ ...prev, [id]: !prev[id] }));
  }

  return (
    <div className="max-w-4xl mx-auto space-y-7">
      {/* Header */}
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-semibold tracking-tight text-[#0F172A] dark:text-[#F1F5F9]">
            Revision
          </h1>
          <p className="text-sm text-[#64748B] dark:text-[#94A3B8] mt-1">
            Organized formula sheets, key concepts, shortcuts, common mistakes, and active-recall flashcards.
          </p>
        </div>

        <div className="inline-flex rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] p-0.5 self-start">
          <button
            type="button"
            onClick={() => setViewMode('sheet')}
            className={`px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
              viewMode === 'sheet'
                ? 'bg-[#4F46E5] dark:bg-[#6366F1] text-white'
                : 'text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]'
            }`}
          >
            Formula Sheet
          </button>
          <button
            type="button"
            onClick={() => setViewMode('flashcards')}
            className={`px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
              viewMode === 'flashcards'
                ? 'bg-[#4F46E5] dark:bg-[#6366F1] text-white'
                : 'text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]'
            }`}
          >
            Flashcards
          </button>
        </div>
      </header>

      {/* Simple Subject + Topic Filter Bar */}
      <div className="flex flex-wrap items-center gap-3">
        <select
          value={subjectId}
          onChange={(e) => {
            setSubjectId(e.target.value);
            setTopicId('');
          }}
          aria-label="Filter revision by subject"
          className="px-3 py-2 text-xs font-medium rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#0F172A] dark:text-[#F1F5F9] focus:outline-none focus:ring-2 focus:ring-[#4F46E5]"
        >
          <option value="">All Subjects</option>
          {subjects.map((s) => (
            <option key={s.id} value={s.id}>
              {s.name}
            </option>
          ))}
        </select>

        {activeSubject && (
          <select
            value={topicId}
            onChange={(e) => setTopicId(e.target.value)}
            aria-label="Filter revision by topic"
            className="px-3 py-2 text-xs font-medium rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#0F172A] dark:text-[#F1F5F9] focus:outline-none focus:ring-2 focus:ring-[#4F46E5]"
          >
            <option value="">All Topics</option>
            {subjectTopics.map((t) => (
              <option key={t.id} value={t.id}>
                {t.title}
              </option>
            ))}
          </select>
        )}

        <span className="text-xs text-[#64748B] dark:text-[#94A3B8] ml-auto">
          {(state.revisedCards || []).length}/{cards.length} revised
        </span>
      </div>

      {/* Content */}
      {cards.length === 0 ? (
        <EmptyState
          icon={Layers}
          title="No revision notes match this selection"
          description="Choose All Subjects or select another topic."
          action={
            <button
              type="button"
              onClick={() => {
                setSubjectId('');
                setTopicId('');
              }}
              className="px-4 py-2 rounded-lg text-xs font-medium bg-[#4F46E5] text-white"
            >
              Show All Notes
            </button>
          }
        />
      ) : viewMode === 'sheet' ? (
        <div className="space-y-8">
          {groupedBySubject.map(({ subject, items }) => (
            <section key={subject?.id || 'misc'} className="space-y-3">
              <h2 className="text-lg font-semibold text-[#0F172A] dark:text-[#F1F5F9] pb-2 border-b border-[#E2E8F0] dark:border-[#1F2937]">
                {subject?.name}
              </h2>

              <div className="divide-y divide-[#E2E8F0] dark:divide-[#1F2937] rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827]">
                {items.map((card) => {
                  const revised = (state.revisedCards || []).includes(card.id);
                  const bookmarked = state.bookmarks.revision.includes(card.id);
                  const topicCtx = dataService.getTopicContext(card.topicId);

                  return (
                    <div key={card.id} className="p-5 sm:p-6 space-y-3">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div className="space-y-0.5">
                          <div className="text-xs font-medium text-[#4F46E5] dark:text-[#818CF8]">
                            {card.category}
                            {topicCtx ? ` · ${topicCtx.current.title}` : ''}
                          </div>
                          <h3 className="text-base font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                            {card.title}
                          </h3>
                        </div>

                        <div className="flex items-center gap-2">
                          <button
                            type="button"
                            onClick={() => toggleCardRevised(card.id)}
                            className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-medium transition-colors ${
                              revised
                                ? 'bg-emerald-50 dark:bg-emerald-950/40 text-[#10B981]'
                                : 'bg-[#F1F5F9] dark:bg-[#1A2234] text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]'
                            }`}
                          >
                            <CheckCircle2 className="w-3.5 h-3.5" />
                            <span>{revised ? 'Revised' : 'Mark revised'}</span>
                          </button>
                          <button
                            type="button"
                            onClick={() => toggleBookmark('revision', card.id)}
                            className={`p-1.5 rounded-md transition-colors ${
                              bookmarked
                                ? 'text-[#4F46E5] dark:text-[#818CF8]'
                                : 'text-[#64748B] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]'
                            }`}
                            aria-label="Bookmark revision note"
                          >
                            <Bookmark className={`w-3.5 h-3.5 ${bookmarked ? 'fill-current' : ''}`} />
                          </button>
                        </div>
                      </div>

                      <div className="text-[15px] leading-relaxed text-[#0F172A]/90 dark:text-[#F1F5F9]/90">
                        <MathText text={card.back} />
                      </div>

                      {(card.shortcut || card.mistake) && (
                        <div className="pt-2 space-y-1.5 text-xs text-[#64748B] dark:text-[#94A3B8]">
                          {card.shortcut && (
                            <div>
                              <span className="font-semibold text-[#10B981]">Shortcut: </span>
                              <InlineMathText text={card.shortcut} />
                            </div>
                          )}
                          {card.mistake && (
                            <div>
                              <span className="font-semibold text-[#EF4444]">Common mistake: </span>
                              <InlineMathText text={card.mistake} />
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </section>
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {cards.map((card) => {
            const isOpen = Boolean(expandedIds[card.id]);
            const revised = (state.revisedCards || []).includes(card.id);
            const bookmarked = state.bookmarks.revision.includes(card.id);
            const sub = dataService.getSubjectById(card.subjectId);

            return (
              <div
                key={card.id}
                className="rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] p-5 flex flex-col justify-between gap-4"
              >
                <div className="space-y-3">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-medium text-[#4F46E5] dark:text-[#818CF8]">
                      {sub?.shortName} · {card.category}
                    </span>
                    <div className="flex items-center gap-1">
                      <button
                        type="button"
                        onClick={() => toggleCardRevised(card.id)}
                        className={`p-1 rounded ${revised ? 'text-[#10B981]' : 'text-[#64748B]'}`}
                        title={revised ? 'Revised' : 'Mark as revised'}
                        aria-label="Mark card as revised"
                      >
                        <CheckCircle2 className="w-4 h-4" />
                      </button>
                      <button
                        type="button"
                        onClick={() => toggleBookmark('revision', card.id)}
                        className={`p-1 rounded ${
                          bookmarked ? 'text-[#4F46E5] dark:text-[#818CF8]' : 'text-[#64748B]'
                        }`}
                        aria-label="Bookmark flashcard"
                      >
                        <Bookmark className={`w-3.5 h-3.5 ${bookmarked ? 'fill-current' : ''}`} />
                      </button>
                    </div>
                  </div>

                  <div className="text-[15px] font-medium text-[#0F172A] dark:text-[#F1F5F9] leading-relaxed">
                    <InlineMathText text={card.front} />
                  </div>

                  {isOpen && (
                    <div className="pt-3 border-t border-[#E2E8F0] dark:border-[#1F2937] space-y-2.5 text-sm text-[#0F172A]/90 dark:text-[#F1F5F9]/90 leading-relaxed">
                      <MathText text={card.back} />
                      {card.shortcut && (
                        <div className="text-xs text-[#10B981]">
                          <strong>Shortcut:</strong> <InlineMathText text={card.shortcut} />
                        </div>
                      )}
                      {card.mistake && (
                        <div className="text-xs text-[#EF4444]">
                          <strong>Mistake:</strong> <InlineMathText text={card.mistake} />
                        </div>
                      )}
                    </div>
                  )}
                </div>

                <button
                  type="button"
                  onClick={() => toggleCard(card.id)}
                  className="inline-flex items-center justify-center gap-1.5 w-full py-2 rounded-lg text-xs font-medium bg-[#F1F5F9] dark:bg-[#1A2234] text-[#0F172A] dark:text-[#F1F5F9] hover:opacity-90 transition-opacity"
                >
                  {isOpen ? (
                    <>
                      <ChevronUp className="w-3.5 h-3.5" />
                      <span>Hide</span>
                    </>
                  ) : (
                    <>
                      <ChevronDown className="w-3.5 h-3.5" />
                      <span>Reveal</span>
                    </>
                  )}
                </button>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
