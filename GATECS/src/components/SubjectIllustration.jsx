import React from 'react';
import { getSubjectTheme } from '../data/subjectThemes';

/**
 * Original lightweight SVG illustrations tailored to each of the 11 GATE CSE subjects.
 */
export function SubjectIllustration({ subjectId, className = 'w-24 h-20' }) {
  const theme = getSubjectTheme(subjectId);

  return (
    <svg
      viewBox="0 0 120 96"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={`${className} ${theme.stroke}`}
      aria-hidden="true"
    >
      {subjectId === 'eng-math' && (
        <g stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
          {/* Coordinate axes */}
          <line x1="16" y1="76" x2="104" y2="76" opacity="0.35" />
          <line x1="28" y1="16" x2="28" y2="84" opacity="0.35" />
          {/* Integral / smooth curve */}
          <path d="M 28 72 C 42 70, 48 30, 66 26 C 82 22, 90 48, 102 34" />
          {/* Area under curve tint */}
          <path
            d="M 44 60 C 50 40, 56 28, 66 26 L 66 76 L 44 76 Z"
            fill="currentColor"
            opacity="0.12"
            stroke="none"
          />
          {/* Matrix brackets & lattice */}
          <path d="M 76 50 L 72 50 L 72 70 L 76 70" opacity="0.7" />
          <path d="M 98 50 L 102 50 L 102 70 L 98 70" opacity="0.7" />
          <circle cx="81" cy="56" r="1.5" fill="currentColor" stroke="none" />
          <circle cx="93" cy="56" r="1.5" fill="currentColor" stroke="none" />
          <circle cx="81" cy="64" r="1.5" fill="currentColor" stroke="none" />
          <circle cx="93" cy="64" r="1.5" fill="currentColor" stroke="none" />
        </g>
      )}

      {subjectId === 'digital-logic' && (
        <g stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
          {/* AND gate */}
          <line x1="16" y1="30" x2="32" y2="30" opacity="0.6" />
          <line x1="16" y1="44" x2="32" y2="44" opacity="0.6" />
          <path d="M 32 24 L 46 24 A 13 13 0 0 1 46 50 L 32 50 Z" fill="currentColor" fillOpacity="0.1" />
          <line x1="59" y1="37" x2="74" y2="37" />
          {/* Circuit node */}
          <circle cx="74" cy="37" r="2.2" fill="currentColor" />
          <line x1="74" y1="37" x2="96" y2="37" opacity="0.6" />
          {/* Digital square waveform */}
          <path d="M 18 74 L 30 74 L 30 60 L 48 60 L 48 74 L 66 74 L 66 60 L 84 60 L 84 74 L 102 74" />
        </g>
      )}

      {subjectId === 'coa' && (
        <g stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
          {/* Chip body */}
          <rect x="34" y="22" width="52" height="52" rx="6" fill="currentColor" fillOpacity="0.08" />
          <rect x="44" y="32" width="32" height="32" rx="3" opacity="0.8" />
          {/* Registers inside */}
          <line x1="50" y1="42" x2="70" y2="42" opacity="0.6" />
          <line x1="50" y1="48" x2="64" y2="48" opacity="0.6" />
          <line x1="50" y1="54" x2="70" y2="54" opacity="0.6" />
          {/* Pins */}
          <line x1="22" y1="36" x2="34" y2="36" opacity="0.55" />
          <line x1="22" y1="48" x2="34" y2="48" opacity="0.55" />
          <line x1="22" y1="60" x2="34" y2="60" opacity="0.55" />
          <line x1="86" y1="36" x2="98" y2="36" opacity="0.55" />
          <line x1="86" y1="48" x2="98" y2="48" opacity="0.55" />
          <line x1="86" y1="60" x2="98" y2="60" opacity="0.55" />
          <line x1="48" y1="12" x2="48" y2="22" opacity="0.55" />
          <line x1="60" y1="12" x2="60" y2="22" opacity="0.55" />
          <line x1="72" y1="12" x2="72" y2="22" opacity="0.55" />
        </g>
      )}

      {subjectId === 'pds' && (
        <g stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
          {/* Binary Tree */}
          <line x1="60" y1="26" x2="38" y2="48" opacity="0.65" />
          <line x1="60" y1="26" x2="82" y2="48" opacity="0.65" />
          <line x1="38" y1="48" x2="26" y2="70" opacity="0.55" />
          <line x1="38" y1="48" x2="50" y2="70" opacity="0.55" />
          <line x1="82" y1="48" x2="94" y2="70" opacity="0.55" />
          <circle cx="60" cy="24" r="6" fill="currentColor" fillOpacity="0.16" />
          <circle cx="38" cy="48" r="5.5" fill="currentColor" fillOpacity="0.12" />
          <circle cx="82" cy="48" r="5.5" fill="currentColor" fillOpacity="0.12" />
          <circle cx="26" cy="70" r="4.5" fill="currentColor" fillOpacity="0.1" />
          <circle cx="50" cy="70" r="4.5" fill="currentColor" fillOpacity="0.1" />
          <circle cx="94" cy="70" r="4.5" fill="currentColor" fillOpacity="0.1" />
          {/* Subtle curly braces */}
          <path d="M 18 22 C 14 22, 14 30, 12 31 C 14 32, 14 40, 18 40" opacity="0.4" />
          <path d="M 102 22 C 106 22, 106 30, 108 31 C 106 32, 106 40, 102 40" opacity="0.4" />
        </g>
      )}

      {subjectId === 'algorithms' && (
        <g stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
          {/* Graph edges */}
          <line x1="26" y1="64" x2="48" y2="28" opacity="0.35" />
          <line x1="26" y1="64" x2="66" y2="68" strokeWidth="2.1" />
          <line x1="48" y1="28" x2="88" y2="30" opacity="0.35" />
          <line x1="48" y1="28" x2="66" y2="68" opacity="0.35" />
          <line x1="66" y1="68" x2="94" y2="54" strokeWidth="2.1" />
          <line x1="88" y1="30" x2="94" y2="54" opacity="0.35" />
          {/* Nodes */}
          <circle cx="26" cy="64" r="6" fill="currentColor" fillOpacity="0.2" />
          <circle cx="48" cy="28" r="5.5" fill="currentColor" fillOpacity="0.1" />
          <circle cx="66" cy="68" r="6" fill="currentColor" fillOpacity="0.2" />
          <circle cx="88" cy="30" r="5.5" fill="currentColor" fillOpacity="0.1" />
          <circle cx="94" cy="54" r="6" fill="currentColor" fillOpacity="0.2" />
        </g>
      )}

      {subjectId === 'toc' && (
        <g stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
          {/* Start arrow */}
          <line x1="12" y1="54" x2="26" y2="54" opacity="0.65" />
          <polyline points="22,50 26,54 22,58" opacity="0.65" />
          {/* State q0 */}
          <circle cx="38" cy="54" r="11" fill="currentColor" fillOpacity="0.1" />
          {/* Transition arc q0 -> q1 */}
          <path d="M 46 44 C 56 32, 68 32, 76 44" />
          <polyline points="72,44 77,45 77,40" />
          {/* Self loop on q1 */}
          <path d="M 80 39 C 78 22, 96 22, 92 40" opacity="0.65" />
          {/* Accepting state q1 (double circle) */}
          <circle cx="86" cy="54" r="12" fill="currentColor" fillOpacity="0.12" />
          <circle cx="86" cy="54" r="8.5" />
          {/* Return transition */}
          <path d="M 76 64 C 66 74, 54 74, 46 64" opacity="0.45" />
        </g>
      )}

      {subjectId === 'compiler-design' && (
        <g stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
          {/* Syntax / AST tree */}
          <rect x="48" y="16" width="24" height="14" rx="4" fill="currentColor" fillOpacity="0.14" />
          <line x1="54" y1="30" x2="36" y2="46" opacity="0.65" />
          <line x1="66" y1="30" x2="84" y2="46" opacity="0.65" />
          <rect x="24" y="46" width="22" height="13" rx="3.5" fill="currentColor" fillOpacity="0.08" />
          <rect x="74" y="46" width="22" height="13" rx="3.5" fill="currentColor" fillOpacity="0.12" />
          <line x1="80" y1="59" x2="70" y2="73" opacity="0.6" />
          <line x1="90" y1="59" x2="98" y2="73" opacity="0.6" />
          <circle cx="68" cy="76" r="4.5" fill="currentColor" fillOpacity="0.15" />
          <circle cx="100" cy="76" r="4.5" fill="currentColor" fillOpacity="0.15" />
        </g>
      )}

      {subjectId === 'os' && (
        <g stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
          {/* Memory / Process blocks */}
          <rect x="20" y="20" width="80" height="13" rx="3" fill="currentColor" fillOpacity="0.14" />
          <rect x="20" y="38" width="46" height="13" rx="3" fill="currentColor" fillOpacity="0.08" />
          <rect x="71" y="38" width="29" height="13" rx="3" fill="currentColor" fillOpacity="0.18" />
          {/* Scheduling timeline */}
          <line x1="20" y1="68" x2="100" y2="68" opacity="0.45" />
          <rect x="22" y="60" width="20" height="8" rx="2" fill="currentColor" fillOpacity="0.25" stroke="none" />
          <rect x="46" y="60" width="28" height="8" rx="2" fill="currentColor" fillOpacity="0.15" stroke="none" />
          <rect x="78" y="60" width="16" height="8" rx="2" fill="currentColor" fillOpacity="0.25" stroke="none" />
        </g>
      )}

      {subjectId === 'dbms' && (
        <g stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
          {/* Table 1 */}
          <rect x="18" y="22" width="38" height="44" rx="4" fill="currentColor" fillOpacity="0.08" />
          <line x1="18" y1="34" x2="56" y2="34" />
          <line x1="18" y1="45" x2="56" y2="45" opacity="0.45" />
          <line x1="18" y1="56" x2="56" y2="56" opacity="0.45" />
          {/* Relation link */}
          <path d="M 56 40 L 66 40 L 66 56 L 74 56" opacity="0.75" />
          <circle cx="56" cy="40" r="2" fill="currentColor" />
          {/* Table 2 */}
          <rect x="74" y="34" width="32" height="40" rx="4" fill="currentColor" fillOpacity="0.12" />
          <line x1="74" y1="46" x2="106" y2="46" />
          <line x1="74" y1="58" x2="106" y2="58" opacity="0.45" />
        </g>
      )}

      {subjectId === 'cn' && (
        <g stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
          {/* Topology links */}
          <line x1="30" y1="32" x2="60" y2="24" opacity="0.45" />
          <line x1="60" y1="24" x2="92" y2="36" opacity="0.45" />
          <line x1="30" y1="32" x2="46" y2="68" opacity="0.45" />
          <line x1="46" y1="68" x2="86" y2="68" opacity="0.45" />
          <line x1="92" y1="36" x2="86" y2="68" opacity="0.45" />
          <line x1="30" y1="32" x2="86" y2="68" strokeDasharray="3 3" opacity="0.7" />
          <line x1="60" y1="24" x2="46" y2="68" opacity="0.35" />
          {/* Nodes */}
          <circle cx="30" cy="32" r="5" fill="currentColor" fillOpacity="0.18" />
          <circle cx="60" cy="24" r="5" fill="currentColor" fillOpacity="0.12" />
          <circle cx="92" cy="36" r="5" fill="currentColor" fillOpacity="0.12" />
          <circle cx="46" cy="68" r="5" fill="currentColor" fillOpacity="0.12" />
          <circle cx="86" cy="68" r="5" fill="currentColor" fillOpacity="0.18" />
        </g>
      )}

      {subjectId === 'aptitude' && (
        <g stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
          {/* Geometric harmony */}
          <polygon points="38,24 56,56 20,56" fill="currentColor" fillOpacity="0.1" />
          <circle cx="72" cy="38" r="14" fill="currentColor" fillOpacity="0.12" />
          <rect x="64" y="56" width="32" height="20" rx="4" fill="currentColor" fillOpacity="0.08" />
          {/* Pattern bars */}
          <line x1="24" y1="74" x2="52" y2="74" opacity="0.5" />
          <line x1="24" y1="67" x2="44" y2="67" opacity="0.5" />
        </g>
      )}
    </svg>
  );
}
