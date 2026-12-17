import React from 'react';
import katex from 'katex';

function renderKatex(latex, displayMode = false) {
  try {
    return katex.renderToString(latex, {
      displayMode,
      throwOnError: false,
      strict: false,
    });
  } catch {
    return latex;
  }
}

/**
 * Renders a single line/paragraph containing inline $...$, **bold**, and `code`.
 */
function renderInlineSegments(text, keyPrefix = 'seg') {
  if (!text) return null;
  // Split by $$...$$, $...$, `...`, or **...**
  const tokenRegex = /(\$\$[\s\S]+?\$\$|\$(?:\\.|[^$\n])+?\$|`[^`\n]+?`|\*\*[^*\n]+?\*\*)/g;
  const parts = text.split(tokenRegex);

  return parts.map((part, idx) => {
    const key = `${keyPrefix}-${idx}`;
    if (!part) return null;

    if (part.startsWith('$$') && part.endsWith('$$') && part.length > 4) {
      const html = renderKatex(part.slice(2, -2).trim(), true);
      return (
        <span
          key={key}
          className="block my-2 overflow-x-auto"
          dangerouslySetInnerHTML={{ __html: html }}
        />
      );
    }

    if (part.startsWith('$') && part.endsWith('$') && part.length > 2) {
      const html = renderKatex(part.slice(1, -1), false);
      return (
        <span
          key={key}
          className="inline-block align-baseline"
          dangerouslySetInnerHTML={{ __html: html }}
        />
      );
    }

    if (part.startsWith('`') && part.endsWith('`') && part.length > 2) {
      return (
        <code
          key={key}
          className="px-1.5 py-0.5 mx-0.5 text-[0.875em] font-mono rounded bg-slate-100 dark:bg-slate-800 text-slate-800 dark:text-slate-200 border border-slate-200 dark:border-slate-700"
        >
          {part.slice(1, -1)}
        </code>
      );
    }

    if (part.startsWith('**') && part.endsWith('**') && part.length > 4) {
      return (
        <strong key={key} className="font-semibold text-slate-900 dark:text-slate-100">
          {part.slice(2, -2)}
        </strong>
      );
    }

    return <React.Fragment key={key}>{part}</React.Fragment>;
  });
}

export function MathBlock({ latex, label }) {
  const html = renderKatex(latex, true);
  return (
    <div className="my-4 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-900/60 px-4 py-3">
      {label && (
        <div className="text-[11px] font-medium uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">
          {label}
        </div>
      )}
      <div
        className="overflow-x-auto text-slate-900 dark:text-slate-100"
        dangerouslySetInnerHTML={{ __html: html }}
      />
    </div>
  );
}

export function MathText({ text, className = '' }) {
  if (!text) return null;

  // Support fenced code blocks ```lang\n...\n``` inside multi-line text
  const blockRegex = /(```[\w]*\n[\s\S]*?```)/g;
  const segments = String(text).split(blockRegex);

  return (
    <div className={className}>
      {segments.map((segment, sIdx) => {
        if (segment.startsWith('```') && segment.endsWith('```')) {
          const firstNewline = segment.indexOf('\n');
          const lang = segment.slice(3, firstNewline).trim();
          const code = segment.slice(firstNewline + 1, -3).trimEnd();
          return (
            <div
              key={`code-${sIdx}`}
              className="my-3 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-950 text-slate-100 overflow-hidden"
            >
              {lang && (
                <div className="px-3 py-1 text-[11px] font-mono uppercase tracking-wider bg-slate-900 text-slate-400 border-b border-slate-800">
                  {lang}
                </div>
              )}
              <pre className="p-3 text-xs sm:text-sm font-mono overflow-x-auto leading-relaxed">
                <code>{code}</code>
              </pre>
            </div>
          );
        }

        const lines = segment.split('\n').filter((l, idx, arr) => !(l === '' && arr.length === 1));
        return lines.map((line, lIdx) => (
          <p
            key={`line-${sIdx}-${lIdx}`}
            className={lIdx > 0 ? 'mt-2' : undefined}
          >
            {renderInlineSegments(line, `${sIdx}-${lIdx}`)}
          </p>
        ));
      })}
    </div>
  );
}

export function InlineMathText({ text, className = '' }) {
  return <span className={className}>{renderInlineSegments(text, 'inline')}</span>;
}
