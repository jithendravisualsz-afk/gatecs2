/**
 * Soft visual identity tokens per GATE CSE subject
 * Keeps light & dark contrast controlled and harmonious.
 */
export const SUBJECT_THEMES = {
  'eng-math': {
    accentText: 'text-indigo-600 dark:text-indigo-400',
    tintBg: 'bg-indigo-50/70 dark:bg-indigo-950/30',
    hoverBorder: 'hover:border-indigo-300 dark:hover:border-indigo-700/80',
    progressBar: 'bg-indigo-600 dark:bg-indigo-400',
    stroke: 'text-indigo-500 dark:text-indigo-400',
  },
  'digital-logic': {
    accentText: 'text-amber-600 dark:text-amber-400',
    tintBg: 'bg-amber-50/70 dark:bg-amber-950/25',
    hoverBorder: 'hover:border-amber-300 dark:hover:border-amber-700/80',
    progressBar: 'bg-amber-500 dark:bg-amber-400',
    stroke: 'text-amber-500 dark:text-amber-400',
  },
  coa: {
    accentText: 'text-blue-600 dark:text-blue-400',
    tintBg: 'bg-blue-50/70 dark:bg-blue-950/25',
    hoverBorder: 'hover:border-blue-300 dark:hover:border-blue-700/80',
    progressBar: 'bg-blue-600 dark:bg-blue-400',
    stroke: 'text-blue-500 dark:text-blue-400',
  },
  pds: {
    accentText: 'text-emerald-600 dark:text-emerald-400',
    tintBg: 'bg-emerald-50/70 dark:bg-emerald-950/25',
    hoverBorder: 'hover:border-emerald-300 dark:hover:border-emerald-700/80',
    progressBar: 'bg-emerald-600 dark:bg-emerald-400',
    stroke: 'text-emerald-500 dark:text-emerald-400',
  },
  algorithms: {
    accentText: 'text-violet-600 dark:text-violet-400',
    tintBg: 'bg-violet-50/70 dark:bg-violet-950/25',
    hoverBorder: 'hover:border-violet-300 dark:hover:border-violet-700/80',
    progressBar: 'bg-violet-600 dark:bg-violet-400',
    stroke: 'text-violet-500 dark:text-violet-400',
  },
  toc: {
    accentText: 'text-rose-600 dark:text-rose-400',
    tintBg: 'bg-rose-50/70 dark:bg-rose-950/25',
    hoverBorder: 'hover:border-rose-300 dark:hover:border-rose-700/80',
    progressBar: 'bg-rose-500 dark:bg-rose-400',
    stroke: 'text-rose-500 dark:text-rose-400',
  },
  'compiler-design': {
    accentText: 'text-teal-600 dark:text-teal-400',
    tintBg: 'bg-teal-50/70 dark:bg-teal-950/25',
    hoverBorder: 'hover:border-teal-300 dark:hover:border-teal-700/80',
    progressBar: 'bg-teal-600 dark:bg-teal-400',
    stroke: 'text-teal-500 dark:text-teal-400',
  },
  os: {
    accentText: 'text-sky-700 dark:text-sky-400',
    tintBg: 'bg-slate-100/80 dark:bg-slate-800/40',
    hoverBorder: 'hover:border-sky-300 dark:hover:border-sky-700/80',
    progressBar: 'bg-sky-600 dark:bg-sky-400',
    stroke: 'text-sky-600 dark:text-sky-400',
  },
  dbms: {
    accentText: 'text-cyan-600 dark:text-cyan-400',
    tintBg: 'bg-cyan-50/70 dark:bg-cyan-950/25',
    hoverBorder: 'hover:border-cyan-300 dark:hover:border-cyan-700/80',
    progressBar: 'bg-cyan-600 dark:bg-cyan-400',
    stroke: 'text-cyan-500 dark:text-cyan-400',
  },
  cn: {
    accentText: 'text-orange-600 dark:text-orange-400',
    tintBg: 'bg-orange-50/70 dark:bg-orange-950/25',
    hoverBorder: 'hover:border-orange-300 dark:hover:border-orange-700/80',
    progressBar: 'bg-orange-500 dark:bg-orange-400',
    stroke: 'text-orange-500 dark:text-orange-400',
  },
  aptitude: {
    accentText: 'text-green-600 dark:text-green-400',
    tintBg: 'bg-green-50/70 dark:bg-green-950/25',
    hoverBorder: 'hover:border-green-300 dark:hover:border-green-700/80',
    progressBar: 'bg-green-600 dark:bg-green-400',
    stroke: 'text-green-500 dark:text-green-400',
  },
};

export function getSubjectTheme(subjectId) {
  return SUBJECT_THEMES[subjectId] || SUBJECT_THEMES['eng-math'];
}
