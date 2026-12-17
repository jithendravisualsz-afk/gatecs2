import React, { useState } from 'react';
import { Sun, Moon, Trash2, Database, Check } from 'lucide-react';
import { useApp } from '../context/AppContext';

export function SettingsPage() {
  const { state, stats, setTheme, updateProfile, resetAllProgress } = useApp();
  const [name, setName] = useState(state.profile.name);
  const [targetExam, setTargetExam] = useState(state.profile.targetExam);
  const [savedToast, setSavedToast] = useState(false);
  const [confirmReset, setConfirmReset] = useState(false);

  function handleSaveProfile(e) {
    e.preventDefault();
    updateProfile({
      name: name.trim() || 'Aspirant',
      targetExam: targetExam.trim() || 'GATE CSE',
    });
    setSavedToast(true);
    setTimeout(() => setSavedToast(false), 1800);
  }

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <header>
        <h1 className="text-3xl font-semibold tracking-tight text-[#0F172A] dark:text-[#F1F5F9]">
          Settings
        </h1>
        <p className="text-sm text-[#64748B] dark:text-[#94A3B8] mt-1">
          Manage your study profile, appearance, and local browser storage.
        </p>
      </header>

      <form
        onSubmit={handleSaveProfile}
        className="rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] p-6 space-y-4"
      >
        <h2 className="text-base font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
          Profile
        </h2>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium text-[#64748B] dark:text-[#94A3B8] mb-1.5">
              Display Name
            </label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="w-full px-3 py-2 text-sm rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9] focus:outline-none focus:ring-2 focus:ring-[#4F46E5]"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-[#64748B] dark:text-[#94A3B8] mb-1.5">
              Target Exam
            </label>
            <input
              type="text"
              value={targetExam}
              onChange={(e) => setTargetExam(e.target.value)}
              className="w-full px-3 py-2 text-sm rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9] focus:outline-none focus:ring-2 focus:ring-[#4F46E5]"
            />
          </div>
        </div>

        <button
          type="submit"
          className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg text-xs font-semibold bg-[#4F46E5] hover:bg-[#4338CA] text-white transition-colors"
        >
          {savedToast && <Check className="w-3.5 h-3.5" />}
          <span>{savedToast ? 'Saved' : 'Save Profile'}</span>
        </button>
      </form>

      <div className="rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] p-6 space-y-3">
        <h2 className="text-base font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
          Theme
        </h2>
        <div className="grid grid-cols-2 gap-3 max-w-sm">
          <button
            type="button"
            onClick={() => setTheme('light')}
            className={`flex items-center gap-2.5 px-3.5 py-2.5 rounded-lg border text-xs font-medium transition-colors ${
              state.theme === 'light'
                ? 'border-[#4F46E5] bg-[#F1F5F9] text-[#4F46E5]'
                : 'border-[#E2E8F0] dark:border-[#1F2937] text-[#64748B] dark:text-[#94A3B8]'
            }`}
          >
            <Sun className="w-4 h-4" />
            <span>Light</span>
          </button>
          <button
            type="button"
            onClick={() => setTheme('dark')}
            className={`flex items-center gap-2.5 px-3.5 py-2.5 rounded-lg border text-xs font-medium transition-colors ${
              state.theme === 'dark'
                ? 'border-[#818CF8] bg-[#1A2234] text-[#818CF8]'
                : 'border-[#E2E8F0] dark:border-[#1F2937] text-[#64748B] dark:text-[#94A3B8]'
            }`}
          >
            <Moon className="w-4 h-4" />
            <span>Dark</span>
          </button>
        </div>
      </div>

      <div className="rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] p-6 space-y-4">
        <div className="flex items-start gap-3">
          <Database className="w-4 h-4 text-[#4F46E5] dark:text-[#818CF8] mt-0.5 shrink-0" />
          <div>
            <h2 className="text-base font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
              Local Data Persistence
            </h2>
            <p className="text-xs text-[#64748B] dark:text-[#94A3B8] mt-1 leading-relaxed">
              Stored locally in browser storage: {stats.completedTopicsCount} completed topics, {stats.solvedQuestionsCount} solved questions, {stats.totalBookmarksCount} bookmarks, and {stats.mistakeCount} mistake entries.
            </p>
          </div>
        </div>

        <div className="pt-2 border-t border-[#E2E8F0] dark:border-[#1F2937]">
          {!confirmReset ? (
            <button
              type="button"
              onClick={() => setConfirmReset(true)}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-medium border border-red-200 dark:border-red-900/60 text-[#EF4444] hover:bg-red-50 dark:hover:bg-red-950/30 transition-colors"
            >
              <Trash2 className="w-3.5 h-3.5" />
              <span>Reset Study Progress</span>
            </button>
          ) : (
            <div className="flex flex-wrap items-center gap-2.5">
              <span className="text-xs text-[#EF4444] font-medium">
                Clear all progress, bookmarks, and attempts?
              </span>
              <button
                type="button"
                onClick={() => {
                  resetAllProgress();
                  setConfirmReset(false);
                }}
                className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-[#EF4444] text-white"
              >
                Confirm Reset
              </button>
              <button
                type="button"
                onClick={() => setConfirmReset(false)}
                className="px-3 py-1.5 rounded-lg text-xs font-medium border border-[#E2E8F0] dark:border-[#1F2937] text-[#64748B]"
              >
                Cancel
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
