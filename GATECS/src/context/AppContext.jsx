import React, { createContext, useContext, useEffect, useMemo, useState, useCallback } from 'react';
import { dataService } from '../services/dataService';

const STORAGE_KEY = 'gateos_state_v2';
const LEGACY_STORAGE_KEY = 'gateos_state_v1';

// Genuine empty initial state — no fabricated default progress or activity
const DEFAULT_STATE = {
  theme: 'light',
  profile: {
    name: 'Aspirant',
    targetExam: 'GATE CSE',
  },
  completedTopics: [],
  revisionFlaggedTopics: [],
  revisedCards: [],
  recentTopics: [],
  bookmarks: {
    topics: [],
    questions: [],
    resources: [],
    revision: [],
  },
  questionAttempts: {},
  mistakes: {},
  reportedIssues: [],
};

function loadInitialState() {
  try {
    const rawV2 = localStorage.getItem(STORAGE_KEY);
    if (rawV2) {
      const parsed = JSON.parse(rawV2);
      return {
        ...DEFAULT_STATE,
        ...parsed,
        profile: { ...DEFAULT_STATE.profile, ...(parsed.profile || {}) },
        bookmarks: { ...DEFAULT_STATE.bookmarks, ...(parsed.bookmarks || {}) },
      };
    }

    // Migrate existing user progress from v1 if present
    const rawV1 = localStorage.getItem(LEGACY_STORAGE_KEY);
    if (rawV1) {
      const parsed = JSON.parse(rawV1);
      return {
        ...DEFAULT_STATE,
        theme: parsed.theme || 'light',
        profile: {
          name: parsed.profile?.name || DEFAULT_STATE.profile.name,
          targetExam: parsed.profile?.targetExam || DEFAULT_STATE.profile.targetExam,
        },
        completedTopics: Array.isArray(parsed.completedTopics) ? parsed.completedTopics : [],
        revisionFlaggedTopics: Array.isArray(parsed.revisionFlaggedTopics)
          ? parsed.revisionFlaggedTopics
          : [],
        revisedCards: Array.isArray(parsed.revisedCards) ? parsed.revisedCards : [],
        recentTopics: Array.isArray(parsed.recentTopics) ? parsed.recentTopics : [],
        bookmarks: { ...DEFAULT_STATE.bookmarks, ...(parsed.bookmarks || {}) },
        questionAttempts: parsed.questionAttempts || {},
        mistakes: parsed.mistakes || {},
        reportedIssues: Array.isArray(parsed.reportedIssues) ? parsed.reportedIssues : [],
      };
    }

    return DEFAULT_STATE;
  } catch {
    return DEFAULT_STATE;
  }
}

const AppContext = createContext(null);

export function AppProvider({ children }) {
  const [state, setState] = useState(loadInitialState);
  const [searchOpen, setSearchOpen] = useState(false);
  const [privateLaOverlays, setPrivateLaOverlays] = useState([]);
  const [privateStudyAvailable, setPrivateStudyAvailable] = useState(false);

  // Load local study overlays in Vite dev server ONLY (excluded from production builds)
  useEffect(() => {
    if (!import.meta.env.DEV || typeof window === 'undefined') return;
    const host = String(window.location?.hostname || '').toLowerCase();
    if (host !== 'localhost' && host !== '127.0.0.1' && host !== '::1' && host !== '[::1]') {
      return;
    }
    let cancelled = false;
    const endpoints = [
      '/__private-study/linear-algebra.json',
      '/__private-study/probability-stats.json',
      '/__private-study/calculus.json',
      '/__private-study/discrete-math.json',
      '/__private-study/digital-logic.json',
    ];
    Promise.all(
      endpoints.map((ep) =>
        fetch(ep, { cache: 'no-store' })
          .then((res) => (res.ok ? res.json() : null))
          .catch(() => null)
      )
    ).then((payloads) => {
      if (cancelled) return;
      const merged = payloads.flatMap((p) => (p && Array.isArray(p.overlays) ? p.overlays : []));
      if (merged.length > 0) {
        setPrivateLaOverlays(merged);
        setPrivateStudyAvailable(true);
      }
    });
    return () => {
      cancelled = true;
    };
  }, []);

  // Sync theme class on <html>
  useEffect(() => {
    const root = document.documentElement;
    if (state.theme === 'dark') {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
  }, [state.theme]);

  // Persist to LocalStorage
  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch {
      // Ignore storage quota errors gracefully
    }
  }, [state]);

  // Global Ctrl+K / Cmd+K search shortcut
  useEffect(() => {
    function handleKeyDown(e) {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setSearchOpen((prev) => !prev);
      }
    }
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  const toggleTheme = useCallback(() => {
    setState((prev) => ({
      ...prev,
      theme: prev.theme === 'dark' ? 'light' : 'dark',
    }));
  }, []);

  const setTheme = useCallback((theme) => {
    setState((prev) => ({ ...prev, theme }));
  }, []);

  const toggleTopicCompleted = useCallback((topicId) => {
    setState((prev) => {
      const exists = prev.completedTopics.includes(topicId);
      return {
        ...prev,
        completedTopics: exists
          ? prev.completedTopics.filter((id) => id !== topicId)
          : [...prev.completedTopics, topicId],
      };
    });
  }, []);

  const markTopicCompleted = useCallback((topicId) => {
    setState((prev) => {
      if (prev.completedTopics.includes(topicId)) return prev;
      return {
        ...prev,
        completedTopics: [...prev.completedTopics, topicId],
      };
    });
  }, []);

  const toggleTopicRevisionFlag = useCallback((topicId) => {
    setState((prev) => {
      const exists = prev.revisionFlaggedTopics.includes(topicId);
      return {
        ...prev,
        revisionFlaggedTopics: exists
          ? prev.revisionFlaggedTopics.filter((id) => id !== topicId)
          : [...prev.revisionFlaggedTopics, topicId],
      };
    });
  }, []);

  const toggleCardRevised = useCallback((cardId) => {
    setState((prev) => {
      const list = prev.revisedCards || [];
      const exists = list.includes(cardId);
      return {
        ...prev,
        revisedCards: exists ? list.filter((id) => id !== cardId) : [...list, cardId],
      };
    });
  }, []);

  const recordTopicVisit = useCallback((topicId) => {
    setState((prev) => {
      const filtered = prev.recentTopics.filter((item) => item.topicId !== topicId);
      return {
        ...prev,
        recentTopics: [{ topicId, visitedAt: Date.now() }, ...filtered].slice(0, 8),
      };
    });
  }, []);

  const toggleBookmark = useCallback((kind, id) => {
    setState((prev) => {
      const currentList = prev.bookmarks[kind] || [];
      const exists = currentList.includes(id);
      return {
        ...prev,
        bookmarks: {
          ...prev.bookmarks,
          [kind]: exists
            ? currentList.filter((item) => item !== id)
            : [...currentList, id],
        },
      };
    });
  }, []);

  const recordQuestionAttempt = useCallback((questionId, attempt) => {
    setState((prev) => {
      const nextAttempts = {
        ...prev.questionAttempts,
        [questionId]: {
          ...attempt,
          attemptedAt: Date.now(),
        },
      };

      const nextMistakes = { ...prev.mistakes };
      if (attempt.attempted && !attempt.isCorrect) {
        nextMistakes[questionId] = {
          questionId,
          addedAt: nextMistakes[questionId]?.addedAt || Date.now(),
          revised: false,
          note: nextMistakes[questionId]?.note || '',
        };
      }

      return {
        ...prev,
        questionAttempts: nextAttempts,
        mistakes: nextMistakes,
      };
    });
  }, []);

  const clearQuestionAttempt = useCallback((questionId) => {
    setState((prev) => {
      const nextAttempts = { ...prev.questionAttempts };
      delete nextAttempts[questionId];
      return { ...prev, questionAttempts: nextAttempts };
    });
  }, []);

  const toggleMistakeRevised = useCallback((questionId) => {
    setState((prev) => {
      const existing = prev.mistakes[questionId];
      if (!existing) return prev;
      return {
        ...prev,
        mistakes: {
          ...prev.mistakes,
          [questionId]: { ...existing, revised: !existing.revised },
        },
      };
    });
  }, []);

  const updateMistakeNote = useCallback((questionId, note) => {
    setState((prev) => {
      const existing = prev.mistakes[questionId];
      if (!existing) return prev;
      return {
        ...prev,
        mistakes: {
          ...prev.mistakes,
          [questionId]: { ...existing, note },
        },
      };
    });
  }, []);

  const removeMistake = useCallback((questionId) => {
    setState((prev) => {
      const next = { ...prev.mistakes };
      delete next[questionId];
      return { ...prev, mistakes: next };
    });
  }, []);

  const reportQuestionIssue = useCallback((questionId, reason) => {
    setState((prev) => ({
      ...prev,
      reportedIssues: [
        ...prev.reportedIssues,
        { questionId, reason, reportedAt: Date.now() },
      ],
    }));
  }, []);

  const updateProfile = useCallback((patch) => {
    setState((prev) => ({
      ...prev,
      profile: { ...prev.profile, ...patch },
    }));
  }, []);

  const resetAllProgress = useCallback(() => {
    setState((prev) => ({
      ...DEFAULT_STATE,
      theme: prev.theme,
      profile: prev.profile,
    }));
  }, []);

  const stats = useMemo(() => {
    const allTopics = dataService.getAllTopics();
    const allQuestions = dataService.getQuestions();
    const completedCount = state.completedTopics.filter((id) =>
      allTopics.some((t) => t.id === id)
    ).length;

    const attemptedEntries = Object.values(state.questionAttempts).filter(
      (a) => a && a.attempted
    );
    const scoredEntries = attemptedEntries.filter((a) => !a.unscored);
    const solvedCount = attemptedEntries.length;
    const correctCount = scoredEntries.filter((a) => a.isCorrect).length;
    const independentlySolvedCount = scoredEntries.filter(
      (a) => a.isCorrect && a.solvedIndependently !== false && !a.hintUsed && !a.solutionViewedBeforeSubmit
    ).length;
    const hintAssistedCount = attemptedEntries.filter((a) => a.hintUsed).length;
    const accuracy = scoredEntries.length > 0 ? Math.round((correctCount / scoredEntries.length) * 100) : 0;

    const totalMarksEarned = attemptedEntries.reduce(
      (sum, a) => sum + (typeof a.score === 'number' ? a.score : 0),
      0
    );

    const topicProgress = allTopics.length
      ? Math.round((completedCount / allTopics.length) * 100)
      : 0;

    return {
      totalTopics: allTopics.length,
      completedTopicsCount: completedCount,
      topicProgress,
      totalQuestions: allQuestions.length,
      solvedQuestionsCount: solvedCount,
      correctCount,
      independentlySolvedCount,
      hintAssistedCount,
      accuracy,
      totalMarksEarned,
      mistakeCount: Object.keys(state.mistakes).length,
      unrevisedMistakesCount: Object.values(state.mistakes).filter((m) => !m.revised).length,
      revisedCardsCount: (state.revisedCards || []).length,
      totalBookmarksCount:
        (state.bookmarks.topics?.length || 0) +
        (state.bookmarks.questions?.length || 0) +
        (state.bookmarks.resources?.length || 0) +
        (state.bookmarks.revision?.length || 0),
    };
  }, [state.completedTopics, state.questionAttempts, state.mistakes, state.bookmarks, state.revisedCards]);

  const allowPrivateStudyActive = Boolean(import.meta.env.DEV) && privateStudyAvailable;

  const value = {
    state,
    stats,
    privateLaOverlays,
    allowPrivateStudyActive,
    searchOpen,
    setSearchOpen,
    toggleTheme,
    setTheme,
    toggleTopicCompleted,
    markTopicCompleted,
    toggleTopicRevisionFlag,
    toggleCardRevised,
    recordTopicVisit,
    toggleBookmark,
    recordQuestionAttempt,
    clearQuestionAttempt,
    toggleMistakeRevised,
    updateMistakeNote,
    removeMistake,
    reportQuestionIssue,
    updateProfile,
    resetAllProgress,
  };

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be used inside AppProvider');
  return ctx;
}
