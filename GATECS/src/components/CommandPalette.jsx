import React, { useEffect, useMemo, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Search,
  BookOpen,
  FolderKanban,
  FileText,
  HelpCircle,
  ExternalLink,
  X,
  CornerDownLeft,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { dataService } from '../services/dataService';

export function CommandPalette() {
  const { searchOpen, setSearchOpen } = useApp();
  const [query, setQuery] = useState('');
  const [activeIndex, setActiveIndex] = useState(0);
  const inputRef = useRef(null);
  const navigate = useNavigate();

  useEffect(() => {
    if (searchOpen) {
      setQuery('');
      setActiveIndex(0);
      setTimeout(() => inputRef.current?.focus(), 20);
    }
  }, [searchOpen]);

  const groupedResults = useMemo(() => {
    const q = query.trim().toLowerCase();
    const subjects = dataService.getSubjects();
    const topics = dataService.getAllTopics();
    const questions = dataService.getQuestions();
    const resources = dataService.getResources();

    const matchedSubjects = subjects
      .filter((s) => !q || s.name.toLowerCase().includes(q) || s.code.toLowerCase().includes(q))
      .slice(0, q ? 5 : 3)
      .map((s) => ({
        id: `sub-${s.id}`,
        category: 'Subjects',
        title: s.name,
        subtitle: `${s.chapters.length} chapters`,
        route: `/subjects/${s.id}`,
        icon: BookOpen,
      }));

    const matchedChapters = [];
    for (const s of subjects) {
      for (const ch of s.chapters) {
        if (!q || ch.title.toLowerCase().includes(q) || s.name.toLowerCase().includes(q)) {
          matchedChapters.push({
            id: `ch-${ch.id}`,
            category: 'Chapters',
            title: ch.title,
            subtitle: `${s.shortName} · ${ch.topics.length} topics`,
            route: `/subjects/${s.id}?chapter=${ch.id}`,
            icon: FolderKanban,
          });
        }
      }
    }

    const matchedTopics = topics
      .filter(
        (t) =>
          !q ||
          t.title.toLowerCase().includes(q) ||
          t.chapterTitle.toLowerCase().includes(q) ||
          t.subjectName.toLowerCase().includes(q)
      )
      .slice(0, q ? 7 : 4)
      .map((t) => ({
        id: `top-${t.id}`,
        category: 'Topics',
        title: t.title,
        subtitle: `${t.subjectShort} · ${t.chapterTitle}`,
        route: `/learn/${t.id}`,
        icon: FileText,
      }));

    const matchedQuestions = questions
      .filter(
        (item) =>
          !q ||
          item.title.toLowerCase().includes(q) ||
          item.statement.toLowerCase().includes(q) ||
          item.type.toLowerCase().includes(q)
      )
      .slice(0, q ? 6 : 3)
      .map((item) => ({
        id: `que-${item.id}`,
        category: 'Questions',
        title: item.title,
        subtitle: `${item.type} · ${item.marks}M · ${item.sourceLabel}`,
        route: `/practice?q=${item.id}`,
        icon: HelpCircle,
      }));

    const matchedResources = resources
      .filter(
        (r) =>
          !q ||
          r.title.toLowerCase().includes(q) ||
          r.provider.toLowerCase().includes(q) ||
          r.type.toLowerCase().includes(q)
      )
      .slice(0, q ? 4 : 2)
      .map((r) => ({
        id: `res-${r.id}`,
        category: 'Resources',
        title: r.title,
        subtitle: `${r.type} · ${r.provider}`,
        route: `/resources?q=${encodeURIComponent(r.title)}`,
        icon: ExternalLink,
      }));

    return [
      { label: 'Subjects', items: matchedSubjects },
      { label: 'Chapters', items: matchedChapters.slice(0, q ? 5 : 2) },
      { label: 'Topics', items: matchedTopics },
      { label: 'Questions', items: matchedQuestions },
      { label: 'Resources', items: matchedResources },
    ].filter((g) => g.items.length > 0);
  }, [query]);

  const flatItems = useMemo(
    () => groupedResults.flatMap((g) => g.items),
    [groupedResults]
  );

  useEffect(() => {
    setActiveIndex(0);
  }, [query]);

  if (!searchOpen) return null;

  function handleSelect(item) {
    setSearchOpen(false);
    navigate(item.route);
  }

  function handleKeyDown(e) {
    if (e.key === 'Escape') {
      e.preventDefault();
      setSearchOpen(false);
    } else if (e.key === 'ArrowDown') {
      e.preventDefault();
      setActiveIndex((prev) => (flatItems.length ? (prev + 1) % flatItems.length : 0));
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setActiveIndex((prev) =>
        flatItems.length ? (prev - 1 + flatItems.length) % flatItems.length : 0
      );
    } else if (e.key === 'Enter' && flatItems[activeIndex]) {
      e.preventDefault();
      handleSelect(flatItems[activeIndex]);
    }
  }

  let runningIndex = -1;

  return (
    <div
      className="fixed inset-0 z-50 flex items-start justify-center pt-[12vh] px-4 bg-slate-950/45 backdrop-blur-[2px]"
      onClick={() => setSearchOpen(false)}
      role="dialog"
      aria-modal="true"
      aria-label="Global search"
    >
      <div
        className="w-full max-w-xl rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] shadow-2xl overflow-hidden"
        onClick={(e) => e.stopPropagation()}
        onKeyDown={handleKeyDown}
      >
        <div className="flex items-center gap-3 px-4 py-3 border-b border-[#E2E8F0] dark:border-[#1F2937]">
          <Search className="w-4 h-4 text-[#64748B] dark:text-[#94A3B8] shrink-0" />
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search subjects, chapters, topics, questions, resources..."
            className="w-full bg-transparent text-sm text-[#0F172A] dark:text-[#F1F5F9] placeholder:text-[#64748B] focus:outline-none"
          />
          {query && (
            <button
              onClick={() => setQuery('')}
              className="p-1 text-[#64748B] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]"
              aria-label="Clear search"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          )}
          <kbd className="hidden sm:inline-flex items-center px-1.5 py-0.5 text-[10px] font-mono text-[#64748B] dark:text-[#94A3B8] bg-[#F1F5F9] dark:bg-[#1A2234] rounded border border-[#E2E8F0] dark:border-[#1F2937]">
            ESC
          </kbd>
        </div>

        <div className="max-h-[58vh] overflow-y-auto p-2">
          {groupedResults.length === 0 ? (
            <div className="py-10 text-center text-sm text-[#64748B] dark:text-[#94A3B8]">
              No results matched “{query}”.
            </div>
          ) : (
            groupedResults.map((group) => (
              <div key={group.label} className="mb-3 last:mb-0">
                <div className="px-2.5 py-1 text-[11px] font-semibold uppercase tracking-wider text-[#64748B] dark:text-[#94A3B8]">
                  {group.label}
                </div>
                <div className="space-y-0.5">
                  {group.items.map((item) => {
                    runningIndex += 1;
                    const idx = runningIndex;
                    const isActive = idx === activeIndex;
                    const Icon = item.icon;
                    return (
                      <button
                        key={item.id}
                        onMouseEnter={() => setActiveIndex(idx)}
                        onClick={() => handleSelect(item)}
                        className={`w-full flex items-center justify-between gap-3 px-3 py-2 rounded-lg text-left transition-colors ${
                          isActive
                            ? 'bg-[#F1F5F9] dark:bg-[#1A2234] text-[#4F46E5] dark:text-[#818CF8]'
                            : 'text-[#0F172A] dark:text-[#F1F5F9] hover:bg-[#F1F5F9]/60 dark:hover:bg-[#1A2234]/60'
                        }`}
                      >
                        <div className="flex items-center gap-2.5 min-w-0">
                          <Icon
                            className={`w-4 h-4 shrink-0 ${
                              isActive
                                ? 'text-[#4F46E5] dark:text-[#818CF8]'
                                : 'text-[#64748B] dark:text-[#94A3B8]'
                            }`}
                          />
                          <div className="min-w-0">
                            <div className="text-sm font-medium truncate">{item.title}</div>
                            <div className="text-xs text-[#64748B] dark:text-[#94A3B8] truncate">
                              {item.subtitle}
                            </div>
                          </div>
                        </div>
                        {isActive && (
                          <CornerDownLeft className="w-3.5 h-3.5 text-[#4F46E5] dark:text-[#818CF8] shrink-0" />
                        )}
                      </button>
                    );
                  })}
                </div>
              </div>
            ))
          )}
        </div>

        <div className="flex items-center justify-between px-4 py-2 border-t border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[11px] text-[#64748B] dark:text-[#94A3B8]">
          <div className="flex items-center gap-3">
            <span>↑↓ Navigate</span>
            <span>↵ Open</span>
          </div>
          <span>GATEOS Search</span>
        </div>
      </div>
    </div>
  );
}
