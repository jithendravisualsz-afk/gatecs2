import React, { useEffect, useRef, useState } from 'react';
import { Link, NavLink, useLocation } from 'react-router-dom';
import {
  Search,
  Sun,
  Moon,
  Menu,
  X,
  Settings,
  Bookmark,
  NotebookPen,
  Compass,
  ChevronDown,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { CommandPalette } from './CommandPalette';

const TOP_NAV = [
  { to: '/subjects', label: 'Subjects', matchPrefix: ['/subjects', '/learn'] },
  { to: '/practice', label: 'Practice', matchPrefix: ['/practice'] },
  { to: '/revision', label: 'Revision', matchPrefix: ['/revision'] },
  { to: '/library', label: 'My Library', matchPrefix: ['/library', '/bookmarks', '/mistakes', '/resources'] },
];

export function AppLayout({ children }) {
  const { state, stats, toggleTheme, setSearchOpen } = useApp();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const profileRef = useRef(null);
  const location = useLocation();

  useEffect(() => {
    setMobileMenuOpen(false);
    setProfileOpen(false);
  }, [location.pathname]);

  useEffect(() => {
    function handleOutsideClick(e) {
      if (profileRef.current && !profileRef.current.contains(e.target)) {
        setProfileOpen(false);
      }
    }
    if (profileOpen) {
      document.addEventListener('mousedown', handleOutsideClick);
      return () => document.removeEventListener('mousedown', handleOutsideClick);
    }
  }, [profileOpen]);

  const userInitial = (state.profile.name || 'A').charAt(0).toUpperCase();

  return (
    <div className="min-h-screen flex flex-col bg-[#F8F9FC] dark:bg-[#0B0F17] text-[#0F172A] dark:text-[#F1F5F9]">
      {/* Minimal Horizontal Top Navigation */}
      <header className="sticky top-0 z-30 h-14 border-b border-[#E2E8F0] dark:border-[#1F2937] bg-[#FFFFFF]/95 dark:bg-[#111827]/95 backdrop-blur-xs">
        <div className="h-full max-w-[1360px] mx-auto px-4 sm:px-6 lg:px-8 flex items-center justify-between gap-4">
          {/* Left: Logo + Primary Nav */}
          <div className="flex items-center gap-6 min-w-0">
            <Link
              to="/"
              className="flex items-center gap-2 shrink-0 group focus:outline-none"
              aria-label="GATEOS Home"
            >
              <span className="w-7 h-7 rounded-lg bg-[#4F46E5] dark:bg-[#6366F1] text-white flex items-center justify-center font-bold text-xs tracking-tight">
                G
              </span>
              <span className="text-[15px] font-semibold tracking-tight text-[#0F172A] dark:text-[#F1F5F9]">
                GATEOS
              </span>
            </Link>

            <nav className="hidden md:flex items-center gap-1" aria-label="Main navigation">
              {TOP_NAV.map((item) => {
                const isActive = item.matchPrefix.some((prefix) =>
                  location.pathname.startsWith(prefix)
                );
                return (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    className={`relative px-3 py-1.5 rounded-lg text-[13.5px] font-medium transition-colors ${
                      isActive
                        ? 'text-[#4F46E5] dark:text-[#818CF8] bg-[#F1F5F9] dark:bg-[#1A2234]'
                        : 'text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9] hover:bg-[#F1F5F9]/70 dark:hover:bg-[#1A2234]/60'
                    }`}
                  >
                    <span>{item.label}</span>
                    {item.to === '/library' && stats.unrevisedMistakesCount > 0 && (
                      <span
                        className="ml-1.5 inline-block w-1.5 h-1.5 rounded-full bg-[#F59E0B] align-middle"
                        title={`${stats.unrevisedMistakesCount} mistakes to review`}
                      />
                    )}
                  </NavLink>
                );
              })}
            </nav>
          </div>

          {/* Right: Search, Theme, Profile */}
          <div className="flex items-center gap-2 shrink-0">
            <button
              type="button"
              onClick={() => setSearchOpen(true)}
              className="flex items-center gap-2 px-2.5 sm:px-3 py-1.5 rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-[#F8F9FC] dark:bg-[#0B0F17] text-xs text-[#64748B] dark:text-[#94A3B8] hover:border-slate-300 dark:hover:border-slate-700 hover:text-[#0F172A] dark:hover:text-[#F1F5F9] transition-colors"
              aria-label="Global search"
            >
              <Search className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">Search...</span>
              <kbd className="hidden lg:inline-flex items-center px-1.5 py-0.5 text-[10px] font-mono bg-white dark:bg-[#111827] border border-[#E2E8F0] dark:border-[#1F2937] rounded">
                Ctrl+K
              </kbd>
            </button>

            <button
              type="button"
              onClick={toggleTheme}
              className="p-2 rounded-lg text-[#64748B] dark:text-[#94A3B8] hover:text-[#0F172A] dark:hover:text-[#F1F5F9] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234] transition-colors"
              title={state.theme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'}
              aria-label="Toggle theme"
            >
              {state.theme === 'dark' ? (
                <Sun className="w-4 h-4 text-amber-400" />
              ) : (
                <Moon className="w-4 h-4" />
              )}
            </button>

            {/* Profile Menu */}
            <div className="relative" ref={profileRef}>
              <button
                type="button"
                onClick={() => setProfileOpen((v) => !v)}
                className="flex items-center gap-1.5 p-1 pr-2 rounded-lg border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] hover:bg-[#F1F5F9]/70 dark:hover:bg-[#1A2234] transition-colors"
                aria-label="Open profile menu"
                aria-expanded={profileOpen}
              >
                <span className="w-6 h-6 rounded-md bg-[#4F46E5] dark:bg-[#6366F1] text-white text-xs font-semibold flex items-center justify-center">
                  {userInitial}
                </span>
                <ChevronDown className="w-3.5 h-3.5 text-[#64748B] dark:text-[#94A3B8] hidden sm:block" />
              </button>

              {profileOpen && (
                <div className="absolute right-0 mt-2 w-56 rounded-xl border border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] shadow-lg py-1.5 z-50">
                  <div className="px-3.5 py-2 border-b border-[#E2E8F0] dark:border-[#1F2937]">
                    <div className="text-xs font-semibold text-[#0F172A] dark:text-[#F1F5F9] truncate">
                      {state.profile.name}
                    </div>
                    <div className="text-[11px] text-[#64748B] dark:text-[#94A3B8]">
                      {state.profile.targetExam}
                    </div>
                  </div>
                  <div className="py-1">
                    <Link
                      to="/library?tab=bookmarks"
                      className="flex items-center gap-2.5 px-3.5 py-2 text-xs text-[#0F172A] dark:text-[#F1F5F9] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234]"
                    >
                      <Bookmark className="w-3.5 h-3.5 text-[#64748B]" />
                      <span>Bookmarks</span>
                    </Link>
                    <Link
                      to="/library?tab=mistakes"
                      className="flex items-center justify-between px-3.5 py-2 text-xs text-[#0F172A] dark:text-[#F1F5F9] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234]"
                    >
                      <span className="flex items-center gap-2.5">
                        <NotebookPen className="w-3.5 h-3.5 text-[#64748B]" />
                        <span>Mistake Notebook</span>
                      </span>
                      {stats.unrevisedMistakesCount > 0 && (
                        <span className="text-[11px] font-medium text-[#F59E0B]">
                          {stats.unrevisedMistakesCount}
                        </span>
                      )}
                    </Link>
                    <Link
                      to="/resources"
                      className="flex items-center gap-2.5 px-3.5 py-2 text-xs text-[#0F172A] dark:text-[#F1F5F9] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234]"
                    >
                      <Compass className="w-3.5 h-3.5 text-[#64748B]" />
                      <span>Resource Discovery</span>
                    </Link>
                  </div>
                  <div className="border-t border-[#E2E8F0] dark:border-[#1F2937] pt-1">
                    <Link
                      to="/settings"
                      className="flex items-center gap-2.5 px-3.5 py-2 text-xs text-[#0F172A] dark:text-[#F1F5F9] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234]"
                    >
                      <Settings className="w-3.5 h-3.5 text-[#64748B]" />
                      <span>Settings</span>
                    </Link>
                  </div>
                </div>
              )}
            </div>

            {/* Mobile Menu Toggle */}
            <button
              type="button"
              onClick={() => setMobileMenuOpen((v) => !v)}
              className="md:hidden p-2 rounded-lg text-[#64748B] dark:text-[#94A3B8] hover:bg-[#F1F5F9] dark:hover:bg-[#1A2234]"
              aria-label={mobileMenuOpen ? 'Close navigation menu' : 'Open navigation menu'}
            >
              {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>

        {/* Mobile Compact Menu */}
        {mobileMenuOpen && (
          <div className="md:hidden border-b border-[#E2E8F0] dark:border-[#1F2937] bg-white dark:bg-[#111827] px-4 py-3 space-y-1 shadow-md">
            {TOP_NAV.map((item) => {
              const isActive = item.matchPrefix.some((prefix) =>
                location.pathname.startsWith(prefix)
              );
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  className={`block px-3 py-2.5 rounded-lg text-sm font-medium ${
                    isActive
                      ? 'bg-[#F1F5F9] dark:bg-[#1A2234] text-[#4F46E5] dark:text-[#818CF8]'
                      : 'text-[#64748B] dark:text-[#94A3B8] hover:bg-[#F1F5F9]/60 dark:hover:bg-[#1A2234]/60'
                  }`}
                >
                  {item.label}
                </NavLink>
              );
            })}
            <NavLink
              to="/resources"
              className="block px-3 py-2.5 rounded-lg text-sm font-medium text-[#64748B] dark:text-[#94A3B8] hover:bg-[#F1F5F9]/60 dark:hover:bg-[#1A2234]/60"
            >
              Resources
            </NavLink>
            <NavLink
              to="/settings"
              className="block px-3 py-2.5 rounded-lg text-sm font-medium text-[#64748B] dark:text-[#94A3B8] hover:bg-[#F1F5F9]/60 dark:hover:bg-[#1A2234]/60"
            >
              Settings
            </NavLink>
          </div>
        )}
      </header>

      {/* Main Content */}
      <main className="flex-1 w-full max-w-[1360px] mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8">
        {children}
      </main>

      <CommandPalette />
    </div>
  );
}
