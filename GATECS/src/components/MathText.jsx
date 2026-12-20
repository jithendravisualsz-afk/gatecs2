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

function parseMarkdownTableBlock(block) {
  const lines = block.trim().split('\n').map((l) => l.trim());
  if (lines.length < 3) return null;
  if (!lines[0].startsWith('|') || !/^\|[\s:|-]+\|?$/.test(lines[1])) return null;
  const splitRow = (line) =>
    line
      .replace(/^\|/, '')
      .replace(/\|$/, '')
      .split('|')
      .map((cell) => cell.trim());
  return {
    headers: splitRow(lines[0]),
    rows: lines.slice(2).filter((l) => l.includes('|')).map(splitRow),
  };
}

function splitParagraphAndTableSegments(text) {
  const lines = text.split('\n');
  const out = [];
  let i = 0;
  let buf = [];
  const flushBuf = () => {
    if (buf.length > 0) {
      out.push({ kind: 'text', value: buf.join('\n') });
      buf = [];
    }
  };
  while (i < lines.length) {
    if (
      i + 2 < lines.length &&
      lines[i].trim().startsWith('|') &&
      /^\|[\s:|-]+\|?$/.test(lines[i + 1].trim())
    ) {
      flushBuf();
      const tblLines = [lines[i], lines[i + 1]];
      i += 2;
      while (i < lines.length && lines[i].trim().startsWith('|')) {
        tblLines.push(lines[i]);
        i++;
      }
      const parsed = parseMarkdownTableBlock(tblLines.join('\n'));
      if (parsed) {
        out.push({ kind: 'table', ...parsed });
      } else {
        buf.push(...tblLines);
      }
      continue;
    }
    buf.push(lines[i]);
    i++;
  }
  flushBuf();
  return out;
}

export function MathText({ text, className = '' }) {
  if (!text) return null;

  // Support fenced code blocks ```lang\n...\n``` and Markdown pipe tables inside multi-line text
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

        return splitParagraphAndTableSegments(segment).map((part, pIdx) => {
          if (part.kind === 'table') {
            return (
              <div
                key={`tbl-${sIdx}-${pIdx}`}
                className="my-3 overflow-x-auto rounded-lg border border-[#E2E8F0] dark:border-[#1F2937]"
              >
                <table className="w-full text-left text-xs sm:text-sm border-collapse">
                  <thead className="bg-[#F8F9FC] dark:bg-[#0B0F17] border-b border-[#E2E8F0] dark:border-[#1F2937]">
                    <tr>
                      {part.headers.map((h, hi) => (
                        <th key={hi} className="px-3 py-2 font-semibold text-[#0F172A] dark:text-[#F1F5F9]">
                          {renderInlineSegments(h, `th-${sIdx}-${pIdx}-${hi}`)}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#E2E8F0]/70 dark:divide-[#1F2937]">
                    {part.rows.map((row, ri) => (
                      <tr key={ri}>
                        {row.map((cell, ci) => (
                          <td key={ci} className="px-3 py-2 text-[#0F172A]/90 dark:text-[#F1F5F9]/90">
                            {renderInlineSegments(cell, `td-${sIdx}-${pIdx}-${ri}-${ci}`)}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            );
          }

          const lines = part.value.split('\n').filter((l, idx, arr) => !(l === '' && arr.length === 1));
          return lines.map((line, lIdx) => (
            <p
              key={`line-${sIdx}-${pIdx}-${lIdx}`}
              className={lIdx > 0 ? 'mt-2' : undefined}
            >
              {renderInlineSegments(line, `${sIdx}-${pIdx}-${lIdx}`)}
            </p>
          ));
        });
      })}
    </div>
  );
}

export function InlineMathText({ text, className = '' }) {
  return <span className={className}>{renderInlineSegments(text, 'inline')}</span>;
}
