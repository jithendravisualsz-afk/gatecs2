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
      if (filters.type && q.type !== filters.type) return false;
      if (filters.marks && q.marks !== Number(filters.marks)) return false;
      if (filters.year && q.year !== Number(filters.year)) return false;
      return true;
    });
  },

  getQuestionById(questionId) {
    return QUESTIONS.find((q) => q.id === questionId) || null;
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
