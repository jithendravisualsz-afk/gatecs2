import React from 'react';
import { sanitizeSvgMarkup } from '../utils/svgSanitizer';

export function TopicDiagram({ kind, diagram, caption }) {
  const effectiveKind = kind || (typeof diagram === 'string' && !diagram.trim().startsWith('<svg') ? diagram : diagram?.kind);
  const rawInlineSvg =
    (typeof diagram === 'string' && diagram.trim().startsWith('<svg') ? diagram : null) ||
    diagram?.inlineSvg ||
    diagram?.svg ||
    null;
  const assetUrl = typeof diagram === 'object' ? diagram?.assetUrl || diagram?.assetPath || null : null;
  const effectiveCaption = caption || (typeof diagram === 'object' ? diagram?.caption : undefined);
  const altText = (typeof diagram === 'object' ? diagram?.altText : undefined) || effectiveCaption || 'Question diagram';

  const sanitized = rawInlineSvg ? sanitizeSvgMarkup(rawInlineSvg) : null;

  return (
    <figure className="my-5 rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/70 p-4">
      <div className="flex justify-center overflow-x-auto">
        {assetUrl ? (
          <img
            src={assetUrl}
            alt={altText}
            className="max-w-full max-h-96 h-auto rounded border border-slate-200 dark:border-slate-700 bg-white p-2 object-contain"
          />
        ) : rawInlineSvg ? (
          sanitized?.valid ? (
            <div
              role="img"
              aria-label={altText}
              className="w-full max-w-md [&>svg]:w-full [&>svg]:h-auto text-slate-800 dark:text-slate-100"
              dangerouslySetInnerHTML={{ __html: sanitized.svg }}
            />
          ) : (
            <div className="text-xs text-amber-700 dark:text-amber-300 px-3 py-2 rounded border border-amber-200 dark:border-amber-900/60">
              Diagram unavailable ({sanitized?.error || 'invalid SVG'}).
            </div>
          )
        ) : (
          <>
            {effectiveKind === 'mux-4to1' && <Mux4To1Svg />}
            {effectiveKind === 'decoder-2to4' && <Decoder2To4Svg />}
            {effectiveKind === 'full-adder' && <FullAdderSvg />}
            {effectiveKind === 'kmap-3var' && <Kmap3VarSvg />}
            {effectiveKind === 'eigen-transform' && <EigenTransformSvg />}
          </>
        )}
      </div>
      {effectiveCaption && (
        <figcaption className="mt-3 text-center text-xs text-slate-500 dark:text-slate-400">
          {effectiveCaption}
        </figcaption>
      )}
    </figure>
  );
}

function Mux4To1Svg() {
  return (
    <svg viewBox="0 0 360 200" className="w-full max-w-sm h-auto text-slate-700 dark:text-slate-200">
      {/* Trapezoid */}
      <polygon
        points="120,25 230,55 230,145 120,175"
        fill="none"
        stroke="currentColor"
        strokeWidth="2"
        className="text-indigo-600 dark:text-indigo-400"
      />
      <text x="175" y="104" textAnchor="middle" className="fill-current text-xs font-semibold">
        4:1 MUX
      </text>
      {/* Data inputs I0..I3 */}
      {[
        { y: 45, label: 'I₀' },
        { y: 80, label: 'I₁' },
        { y: 120, label: 'I₂' },
        { y: 155, label: 'I₃' },
      ].map((item) => (
        <g key={item.label}>
          <line x1="60" y1={item.y} x2="120" y2={item.y} stroke="currentColor" strokeWidth="1.5" />
          <text x="48" y={item.y + 4} textAnchor="end" className="fill-current text-xs font-mono">
            {item.label}
          </text>
        </g>
      ))}
      {/* Output Y */}
      <line x1="230" y1="100" x2="300" y2="100" stroke="currentColor" strokeWidth="1.5" />
      <text x="310" y="104" className="fill-current text-xs font-mono font-semibold">
        Y
      </text>
      {/* Select lines S1, S0 */}
      <line x1="155" y1="165" x2="155" y2="190" stroke="currentColor" strokeWidth="1.5" />
      <text x="155" y="198" textAnchor="middle" className="fill-current text-[11px] font-mono">
        S₁
      </text>
      <line x1="195" y1="155" x2="195" y2="190" stroke="currentColor" strokeWidth="1.5" />
      <text x="195" y="198" textAnchor="middle" className="fill-current text-[11px] font-mono">
        S₀
      </text>
    </svg>
  );
}

function Decoder2To4Svg() {
  return (
    <svg viewBox="0 0 360 190" className="w-full max-w-sm h-auto text-slate-700 dark:text-slate-200">
      <rect
        x="115"
        y="25"
        width="120"
        height="135"
        rx="6"
        fill="none"
        stroke="currentColor"
        strokeWidth="2"
        className="text-indigo-600 dark:text-indigo-400"
      />
      <text x="175" y="88" textAnchor="middle" className="fill-current text-xs font-semibold">
        2:4
      </text>
      <text x="175" y="105" textAnchor="middle" className="fill-current text-[11px]">
        Decoder
      </text>
      {/* Inputs */}
      <line x1="60" y1="65" x2="115" y2="65" stroke="currentColor" strokeWidth="1.5" />
      <text x="50" y="69" textAnchor="end" className="fill-current text-xs font-mono">
        A₁
      </text>
      <line x1="60" y1="115" x2="115" y2="115" stroke="currentColor" strokeWidth="1.5" />
      <text x="50" y="119" textAnchor="end" className="fill-current text-xs font-mono">
        A₀
      </text>
      {/* Enable */}
      <line x1="175" y1="160" x2="175" y2="182" stroke="currentColor" strokeWidth="1.5" />
      <text x="175" y="188" textAnchor="middle" className="fill-current text-[11px] font-mono">
        Enable (E)
      </text>
      {/* Outputs D0..D3 */}
      {[
        { y: 45, label: 'D₀ = Ā₁Ā₀' },
        { y: 75, label: 'D₁ = Ā₁A₀' },
        { y: 105, label: 'D₂ = A₁Ā₀' },
        { y: 135, label: 'D₃ = A₁A₀' },
      ].map((out) => (
        <g key={out.label}>
          <line x1="235" y1={out.y} x2="285" y2={out.y} stroke="currentColor" strokeWidth="1.5" />
          <text x="292" y={out.y + 4} className="fill-current text-[11px] font-mono">
            {out.label}
          </text>
        </g>
      ))}
    </svg>
  );
}

function FullAdderSvg() {
  return (
    <svg viewBox="0 0 420 175" className="w-full max-w-md h-auto text-slate-700 dark:text-slate-200">
      {/* HA 1 */}
      <rect x="65" y="25" width="90" height="65" rx="5" fill="none" stroke="currentColor" strokeWidth="1.8" className="text-indigo-600 dark:text-indigo-400" />
      <text x="110" y="62" textAnchor="middle" className="fill-current text-xs font-semibold">Half Adder 1</text>
      <line x1="25" y1="42" x2="65" y2="42" stroke="currentColor" strokeWidth="1.5" />
      <text x="18" y="46" textAnchor="end" className="fill-current text-xs font-mono">A</text>
      <line x1="25" y1="72" x2="65" y2="72" stroke="currentColor" strokeWidth="1.5" />
      <text x="18" y="76" textAnchor="end" className="fill-current text-xs font-mono">B</text>

      {/* HA 2 */}
      <rect x="200" y="25" width="90" height="65" rx="5" fill="none" stroke="currentColor" strokeWidth="1.8" className="text-indigo-600 dark:text-indigo-400" />
      <text x="245" y="62" textAnchor="middle" className="fill-current text-xs font-semibold">Half Adder 2</text>

      {/* HA1 S -> HA2 */}
      <line x1="155" y1="42" x2="200" y2="42" stroke="currentColor" strokeWidth="1.5" />
      {/* Cin -> HA2 */}
      <polyline points="25,115 178,115 178,72 200,72" fill="none" stroke="currentColor" strokeWidth="1.5" />
      <text x="18" y="119" textAnchor="end" className="fill-current text-xs font-mono">Cᵢₙ</text>

      {/* Sum output */}
      <line x1="290" y1="42" x2="380" y2="42" stroke="currentColor" strokeWidth="1.5" />
      <text x="386" y="46" className="fill-current text-xs font-mono font-semibold">S</text>

      {/* OR gate box for Cout */}
      <rect x="315" y="110" width="52" height="40" rx="14" fill="none" stroke="currentColor" strokeWidth="1.8" className="text-emerald-600 dark:text-emerald-400" />
      <text x="341" y="134" textAnchor="middle" className="fill-current text-xs font-semibold">OR</text>

      {/* HA1 C -> OR */}
      <polyline points="155,75 166,75 166,140 315,140" fill="none" stroke="currentColor" strokeWidth="1.4" />
      {/* HA2 C -> OR */}
      <polyline points="290,72 302,72 302,122 315,122" fill="none" stroke="currentColor" strokeWidth="1.4" />
      {/* Cout */}
      <line x1="367" y1="130" x2="395" y2="130" stroke="currentColor" strokeWidth="1.5" />
      <text x="400" y="134" className="fill-current text-xs font-mono font-semibold">Cₒᵤₜ</text>
    </svg>
  );
}

function Kmap3VarSvg() {
  const cols = ['00', '01', '11', '10'];
  const row0 = ['m₀', 'm₁', 'm₃', 'm₂'];
  const row1 = ['m₄', 'm₅', 'm₇', 'm₆'];
  return (
    <svg viewBox="0 0 340 165" className="w-full max-w-sm h-auto text-slate-700 dark:text-slate-200">
      <line x1="40" y1="15" x2="80" y2="45" stroke="currentColor" strokeWidth="1.3" />
      <text x="68" y="25" className="fill-current text-[11px] font-mono">BC</text>
      <text x="42" y="42" className="fill-current text-[11px] font-mono">A</text>
      {cols.map((c, i) => (
        <text key={c} x={108 + i * 55} y="32" textAnchor="middle" className="fill-current text-xs font-mono font-semibold">
          {c}
        </text>
      ))}
      <text x="62" y="75" textAnchor="middle" className="fill-current text-xs font-mono font-semibold">0</text>
      <text x="62" y="125" textAnchor="middle" className="fill-current text-xs font-mono font-semibold">1</text>
      {/* Grid */}
      <rect x="80" y="45" width="220" height="100" fill="none" stroke="currentColor" strokeWidth="1.8" />
      <line x1="80" y1="95" x2="300" y2="95" stroke="currentColor" strokeWidth="1.2" />
      {[1, 2, 3].map((i) => (
        <line key={i} x1={80 + i * 55} y1="45" x2={80 + i * 55} y2="145" stroke="currentColor" strokeWidth="1.2" />
      ))}
      {/* Highlight Gray wrap-around quad example */}
      <rect x="84" y="49" width="47" height="92" rx="4" fill="none" stroke="#4F46E5" strokeWidth="1.6" strokeDasharray="4 2" />
      {row0.map((m, i) => (
        <text key={m} x={108 + i * 55} y="74" textAnchor="middle" className="fill-current text-xs font-mono">
          {m}
        </text>
      ))}
      {row1.map((m, i) => (
        <text key={m} x={108 + i * 55} y="124" textAnchor="middle" className="fill-current text-xs font-mono">
          {m}
        </text>
      ))}
    </svg>
  );
}

function EigenTransformSvg() {
  return (
    <svg viewBox="0 0 360 170" className="w-full max-w-sm h-auto text-slate-700 dark:text-slate-200">
      <defs>
        <marker id="arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
          <path d="M0,0 L0,6 L7,3 z" fill="currentColor" />
        </marker>
      </defs>
      {/* Axes */}
      <line x1="30" y1="140" x2="330" y2="140" stroke="currentColor" strokeWidth="1" opacity="0.35" />
      <line x1="60" y1="155" x2="60" y2="15" stroke="currentColor" strokeWidth="1" opacity="0.35" />
      {/* Non-eigenvector v -> Av */}
      <line x1="60" y1="140" x2="135" y2="85" stroke="#64748B" strokeWidth="2" markerEnd="url(#arrow)" />
      <text x="115" y="80" className="fill-slate-500 text-xs font-mono">v</text>
      <line x1="60" y1="140" x2="170" y2="35" stroke="#94A3B8" strokeWidth="1.8" strokeDasharray="4 3" markerEnd="url(#arrow)" />
      <text x="176" y="36" className="fill-slate-500 text-xs font-mono">Av (rotated)</text>
      {/* Eigenvector x -> Ax = lambda x */}
      <line x1="60" y1="140" x2="275" y2="95" stroke="#4F46E5" strokeWidth="2.5" markerEnd="url(#arrow)" />
      <line x1="60" y1="140" x2="175" y2="116" stroke="#10B981" strokeWidth="2.8" markerEnd="url(#arrow)" />
      <text x="165" y="132" className="fill-emerald-600 dark:fill-emerald-400 text-xs font-mono font-semibold">x</text>
      <text x="278" y="92" className="fill-indigo-600 dark:fill-indigo-400 text-xs font-mono font-semibold">Ax = λx</text>
    </svg>
  );
}
