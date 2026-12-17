import React, { useEffect, useMemo, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Search, ExternalLink, Bookmark, Compass } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { dataService } from '../services/dataService';
import { EmptyState } from '../components/StateViews';

export function ResourcesPage() {
  const [searchParams] = useSearchParams();
  const { state, toggleBookmark } = useApp();
  const subjects = dataService.getSubjects();
  const externalProviders = dataService.getExternalSearchProviders();

  const [query, setQuery] = useState(searchParams.get('q') || '');
  const [subjectId, setSubjectId] = useState('');
  const [resourceType, setResourceType] = useState('');

  useEffect(() => {
    const qParam = searchParams.get('q');
    if (qParam) setQuery(qParam);
  }, [searchParams]);

  const resources = useMemo(
    () =>
      dataService.getResources({
        query: query.trim() || undefined,
        subjectId: subjectId || undefined,
        type: resourceType || undefined,
      }),
    [query, subjectId, resourceType]
  );

  const searchTerm =
    query.trim() ||
    (subjectId ? dataService.getSubjectById(subjectId)?.name : '') ||
    'GATE CSE';

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <header>
        <h1 className="text-3xl font-semibold tracking-tight text-[#0F172A] dark:text-[#F1F5F9]">
          Resources
        </h1>
        <p className="text-sm text-[#64748B] dark:text-[#94A3B8] mt-1">
          Curated video lectures, standard textbooks, official GATE papers, and reference articles.
        </p>
      </header>

      {/* Simple Search & Filter Bar */}
      <div className="flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-[#64748B] absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search curated resources..."
            className="w-full pl-9 pr-3 py-2 text-sm rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#0F172A] dark:text-[#F1F5F9] placeholder:text-[#64748B] focus:outline-none focus:ring-2 focus:ring-[#4F46E5]"
          />
        </div>

        <select
          value={subjectId}
          onChange={(e) => setSubjectId(e.target.value)}
          aria-label="Filter resources by subject"
          className="px-3 py-2 text-xs font-medium rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#0F172A] dark:text-[#F1F5F9]"
        >
          <option value="">All Subjects</option>
          {subjects.map((s) => (
            <option key={s.id} value={s.id}>
              {s.shortName}
            </option>
          ))}
        </select>

        <select
          value={resourceType}
          onChange={(e) => setResourceType(e.target.value)}
          aria-label="Filter resources by type"
          className="px-3 py-2 text-xs font-medium rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] text-[#0F172A] dark:text-[#F1F5F9]"
        >
          <option value="">All Formats</option>
          <option value="Video Lecture">Video Lectures</option>
          <option value="Article">Articles</option>
          <option value="Reference Material">Reference Material</option>
          <option value="Official Paper">Official GATE Papers</option>
          <option value="Recommended">Recommended</option>
        </select>
      </div>

      {/* Curated Resources List First */}
      <section className="space-y-3">
        <div className="text-xs font-semibold uppercase tracking-wider text-[#64748B] dark:text-[#94A3B8]">
          Curated Directory ({resources.length})
        </div>

        {resources.length === 0 ? (
          <EmptyState
            icon={Compass}
            title="No curated resources match"
            description="Clear your filters or use the external search shortcuts below."
            action={
              <button
                type="button"
                onClick={() => {
                  setQuery('');
                  setSubjectId('');
                  setResourceType('');
                }}
                className="px-4 py-2 rounded-lg text-xs font-medium bg-[#4F46E5] text-white"
              >
                Reset Filters
              </button>
            }
          />
        ) : (
          <div className="divide-y divide-[#E2E8F0] dark:divide-[#1F2937] rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827]">
            {resources.map((res) => {
              const isBookmarked = state.bookmarks.resources.includes(res.id);
              const sub = dataService.getSubjectById(res.subjectId);

              return (
                <div
                  key={res.id}
                  className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4"
                >
                  <div className="space-y-1 min-w-0">
                    <div className="flex flex-wrap items-center gap-2 text-xs text-[#64748B] dark:text-[#94A3B8]">
                      <span className="font-medium text-[#4F46E5] dark:text-[#818CF8]">
                        {res.type}
                      </span>
                      <span>·</span>
                      <span>{sub?.shortName}</span>
                      <span>·</span>
                      <span>{res.provider}</span>
                    </div>
                    <h2 className="text-base font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                      {res.title}
                    </h2>
                    <p className="text-sm text-[#64748B] dark:text-[#94A3B8] leading-relaxed">
                      {res.description}
                    </p>
                  </div>

                  <div className="flex items-center gap-2 shrink-0">
                    <button
                      type="button"
                      onClick={() => toggleBookmark('resources', res.id)}
                      className={`p-2 rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] transition-colors ${
                        isBookmarked
                          ? 'text-[#4F46E5] dark:text-[#818CF8] bg-[#F1F5F9] dark:bg-[#1A2234]'
                          : 'text-[#64748B] hover:text-[#0F172A] dark:hover:text-[#F1F5F9]'
                      }`}
                      aria-label="Save resource"
                    >
                      <Bookmark className={`w-4 h-4 ${isBookmarked ? 'fill-current' : ''}`} />
                    </button>
                    <a
                      href={res.url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-medium border border-[#E2E8F0] dark:border-[#1F2937] text-[#0F172A] dark:text-[#F1F5F9] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234] transition-colors"
                    >
                      <span>Open</span>
                      <ExternalLink className="w-3.5 h-3.5 text-[#64748B]" />
                    </a>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </section>

      {/* Compact External Search Shortcuts (Distinct from Curated Resources) */}
      <section className="pt-4 border-t border-[#E2E8F0] dark:border-[#1F2937] flex flex-wrap items-center justify-between gap-3">
        <span className="text-xs text-[#64748B] dark:text-[#94A3B8]">
          External search for <strong className="text-[#0F172A] dark:text-[#F1F5F9]">“{searchTerm}”</strong>:
        </span>
        <div className="flex flex-wrap items-center gap-2">
          {externalProviders.map((prov) => (
            <a
              key={prov.id}
              href={prov.buildUrl(searchTerm)}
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
  );
}
