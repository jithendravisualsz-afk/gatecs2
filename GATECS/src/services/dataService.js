/**
 * Data Service Abstraction Layer
 * Currently backed by centralized mock data.
 * In Phase 2, replace implementations with Supabase client queries.
 */

import { SUBJECTS, getAllTopicsFlat, getSubjectById, getTopicContext } from '../data/subjects';
import { getTopicContent } from '../data/topicContent';
import { QUESTIONS } from '../data/questions';
import { REVISION_CARDS } from '../data/revision';
import { RESOURCES, EXTERNAL_SEARCH_PROVIDERS } from '../data/resources';
import LA_PYQ_RECORDS from '../data/linearAlgebraPyqPilot.json';
import PS_PYQ_RECORDS from '../data/probabilityStatsPyqPilot.json';
import CALC_PYQ_RECORDS from '../data/calculusPyqPilot.json';
import DM_PYQ_RECORDS from '../data/discreteMathPyqPilot.json';
import DL_PYQ_RECORDS from '../data/digitalLogicPyqPilot.json';
import LA_DEMO_QUESTIONS from '../data/linearAlgebraDemoQuestions.json';
import LA_AUTHORIZED_OVERLAYS from '../data/linearAlgebraAuthorizedOverlays.json';
import { resolveCanonicalCatalog } from '../utils/contentOverlayResolver';

function normalizeDifficulty(q) {
  const raw = typeof q?.difficulty === 'string' ? q.difficulty : q?.difficulty?.level;
  return raw ? String(raw).toLowerCase() : null;
}

const CANONICAL_EM_PYQS = [
  ...LA_PYQ_RECORDS,
  ...PS_PYQ_RECORDS,
  ...CALC_PYQ_RECORDS,
  ...DM_PYQ_RECORDS,
  ...DL_PYQ_RECORDS,
];

const { records: RESOLVED_EM_PYQS, summary: LA_OVERLAY_SUMMARY } = resolveCanonicalCatalog(
  CANONICAL_EM_PYQS,
  LA_AUTHORIZED_OVERLAYS,
  { allowTestFixtures: false }
);

const SAMPLE_CATALOG = QUESTIONS.map((q) => ({
  ...q,
  recordKind: 'original_practice',
  playable: true,
  difficulty: q.difficulty || (q.marks === 1 ? 'easy' : 'medium'),
}));

const ALL_PRACTICE_CATALOG = [...SAMPLE_CATALOG, ...LA_DEMO_QUESTIONS, ...RESOLVED_EM_PYQS];

export const dataService = {
  getSubjects() {
    return SUBJECTS;
  },

  getSubjectById(subjectId) {
    return getSubjectById(subjectId);
  },

  getAllTopics() {
    return getAllTopicsFlat();
  },

  getTopicContext(topicId) {
    return getTopicContext(topicId);
  },

  getTopicLearnContent(topic, subject) {
    return getTopicContent(topic, subject);
  },

  getQuestions(filters = {}) {
    return QUESTIONS.filter((q) => {
      if (filters.subjectId && q.subjectId !== filters.subjectId) return false;
      if (filters.chapterId && q.chapterId !== filters.chapterId) return false;
      if (filters.topicId && q.topicId !== filters.topicId) return false;
      if (filters.type && (q.type || q.official?.declaredType) !== filters.type) return false;
      if (filters.marks && (q.marks || q.official?.declaredMarks) !== Number(filters.marks)) return false;
      if (filters.year && q.year !== Number(filters.year)) return false;
      return true;
    });
  },

  getPracticeCatalog(filters = {}, runtime = {}) {
    const { privateOverlays = [], allowPrivateStudy = false } = runtime || {};
    const pyqSource =
      allowPrivateStudy && Array.isArray(privateOverlays) && privateOverlays.length > 0
        ? resolveCanonicalCatalog(CANONICAL_EM_PYQS, privateOverlays, { allowPrivateStudy: true }).records
        : RESOLVED_EM_PYQS;

    const fullCatalog = [...SAMPLE_CATALOG, ...LA_DEMO_QUESTIONS, ...pyqSource];

    return fullCatalog.filter((q) => {
      if (filters.subjectId && q.subjectId !== filters.subjectId) return false;
      if (filters.chapterId && q.chapterId !== filters.chapterId) return false;
      if (filters.topicId && q.topicId !== filters.topicId) return false;
      if (filters.type && (q.type || q.official?.declaredType) !== filters.type) return false;
      if (filters.marks && (q.marks || q.official?.declaredMarks) !== Number(filters.marks)) return false;

      if (filters.availability === 'playable' && q.playable === false) return false;
      if (filters.availability === 'metadata_only' && q.playable !== false) return false;

      if (filters.difficulty) {
        const diff = normalizeDifficulty(q);
        if (diff !== String(filters.difficulty).toLowerCase()) return false;
      }

      if (filters.year === 'sample') {
        if (q.recordKind !== 'original_practice') return false;
      } else if (filters.year === 'demo') {
        if (q.recordKind !== 'original_demo') return false;
      } else if (filters.year) {
        // Strict authentic-year separation: never return Original Demo / mock under an official year filter
        const isOfficialPyq =
          q.recordKind === 'pyq_metadata_only' ||
          q.recordKind === 'pyq_interactive' ||
          q.recordKind === 'pyq_private_local';
        if (!isOfficialPyq || q.year !== Number(filters.year)) return false;
      }

      return true;
    });
  },

  getCatalogYears() {
    return Array.from(
      new Set(
        ALL_PRACTICE_CATALOG
          .filter(
            (q) =>
              (q.recordKind === 'pyq_metadata_only' ||
                q.recordKind === 'pyq_interactive' ||
                q.recordKind === 'pyq_private_local') &&
              q.year
          )
          .map((q) => q.year)
      )
    ).sort((a, b) => b - a);
  },

  getLinearAlgebraOverlayAudit() {
    return LA_OVERLAY_SUMMARY;
  },

  getPilotSummaryCounts(items = ALL_PRACTICE_CATALOG) {
    let playableCount = 0;
    let sampleCount = 0;
    let demoCount = 0;
    let privatePyqCount = 0;
    let metadataOnlyCount = 0;
    let keyVerifiedPyqCount = 0;
    let unkeyedPyqCount = 0;
    let diagramQuarantinedCount = 0;

    for (const q of items) {
      if (q.recordKind === 'pyq_metadata_only' || q.playable === false) {
        metadataOnlyCount++;
        if (q.verification?.keyVerified) keyVerifiedPyqCount++;
        else unkeyedPyqCount++;
        if (q.assets?.diagramExtractionRequired) diagramQuarantinedCount++;
      } else {
        playableCount++;
        if (q.recordKind === 'original_demo') demoCount++;
        else if (q.recordKind === 'pyq_private_local') privatePyqCount++;
        else sampleCount++;
      }
    }

    return {
      total: items.length,
      playableCount,
      sampleCount,
      demoCount,
      privatePyqCount,
      metadataOnlyCount,
      keyVerifiedPyqCount,
      unkeyedPyqCount,
      diagramQuarantinedCount,
    };
  },

  getQuestionById(questionId, runtime = {}) {
    const { privateOverlays = [], allowPrivateStudy = false } = runtime || {};
    if (allowPrivateStudy && privateOverlays.length > 0) {
      const hit = this.getPracticeCatalog({}, runtime).find((q) => q.id === questionId);
      if (hit) return hit;
    }
    return ALL_PRACTICE_CATALOG.find((q) => q.id === questionId) || null;
  },

  getRevisionCards(filters = {}) {
    return REVISION_CARDS.filter((card) => {
      if (filters.subjectId && card.subjectId !== filters.subjectId) return false;
      if (filters.topicId && card.topicId !== filters.topicId) return false;
      if (filters.category && card.category !== filters.category) return false;
      return true;
    });
  },

  getResources(filters = {}) {
    return RESOURCES.filter((res) => {
      if (filters.subjectId && res.subjectId !== filters.subjectId) return false;
      if (filters.type && res.type !== filters.type) return false;
      if (filters.query) {
        const q = filters.query.toLowerCase();
        const hit =
          res.title.toLowerCase().includes(q) ||
          res.description.toLowerCase().includes(q) ||
          res.provider.toLowerCase().includes(q);
        if (!hit) return false;
      }
      return true;
    });
  },

  getExternalSearchProviders() {
    return EXTERNAL_SEARCH_PROVIDERS;
  },
};
