import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { describe, it } from 'node:test';
import { fileURLToPath } from 'node:url';

import LA_PYQ_RECORDS from '../src/data/linearAlgebraPyqPilot.json' with { type: 'json' };
import PS_PYQ_RECORDS from '../src/data/probabilityStatsPyqPilot.json' with { type: 'json' };
import CALC_PYQ_RECORDS from '../src/data/calculusPyqPilot.json' with { type: 'json' };
import DM_PYQ_RECORDS from '../src/data/discreteMathPyqPilot.json' with { type: 'json' };
import DL_PYQ_RECORDS from '../src/data/digitalLogicPyqPilot.json' with { type: 'json' };
import LA_AUTHORIZED_OVERLAYS from '../src/data/linearAlgebraAuthorizedOverlays.json' with { type: 'json' };
import {
  resolveCanonicalCatalog,
  resolveCanonicalWithOverlay,
  validateOverlayAuthorization,
} from '../src/utils/contentOverlayResolver.js';
import { evaluateQuestionResponse, getHistoricalScoringRule } from '../src/utils/gateScoring.js';

function makeOriginalFixture({
  questionId,
  title,
  statementMd,
  options = [],
  hint = 'Apply core Linear Algebra definitions.',
  explanation = 'Derived directly from matrix properties.',
  diagram = null,
  approvedForProductionMerge = false,
  permissionStatus = 'non_infringing_original_recreation',
  isTestFixture = true,
  katexErrorCount = 0,
}) {
  return {
    overlayVersion: '1.0.0',
    questionId,
    isTestFixture,
    title,
    statement: {
      markdown: statementMd,
      sourceMode: 'original_rewritten_problem',
      hasCodeBlock: statementMd.includes('```'),
      hasTable: statementMd.includes('|---|'),
    },
    options,
    katexValidation: {
      engine: 'katex',
      delimitersNormalized: true,
      errorCount: katexErrorCount,
    },
    diagram: diagram || {
      required: false,
      dependencyType: 'none',
      renderMode: 'none',
      inlineSvg: null,
      copyrightBasis: 'none',
    },
    hint,
    explanation,
    detailedSolution: {
      steps: [{ stepNumber: 1, title: 'Step 1', content: explanation }],
      commonPitfalls: ['Avoid sign or dimension mismatches.'],
      derivedAnswerMatchesReference: true,
    },
    difficulty: {
      level: 'medium',
      score: 3,
      estimatedSeconds: 120,
      rationale: 'Original fixture test payload.',
    },
    clearanceGate: {
      permissionStatus,
      sourceTextBasis: 'original_authored',
      diagramBasis: diagram?.inlineSvg ? 'original_redrawn_svg' : 'none',
      explanationBasis: 'original_authored_verified',
      approvedForProductionMerge,
    },
  };
}

const VALID_SVG =
  '<svg viewBox="0 0 200 100" xmlns="http://www.w3.org/2000/svg"><line x1="10" y1="80" x2="170" y2="20" stroke="#4F46E5" stroke-width="2"/></svg>';

describe('Final Content-Overlay Integration — Fail-Closed Safeguards & Complete Resolution', () => {
  it('leaves all 54 canonical Linear Algebra records non-playable when no authorized overlays exist', () => {
    const { records, summary } = resolveCanonicalCatalog(LA_PYQ_RECORDS, LA_AUTHORIZED_OVERLAYS);
    assert.equal(summary.totalCanonical, 54);
    assert.equal(summary.authorizedInteractiveCount, 0);
    assert.equal(summary.fixtureInteractiveCount, 0);
    assert.equal(summary.metadataOnlyCount, 54);
    assert.deepEqual(summary.missingFields, {
      redistributionUnresolved: 54,
      statement: 54,
      optionsTextChoiceQuestions: 35,
      diagramRequired: 2,
      hint: 54,
      explanation: 54,
      detailedSolution: 54,
      difficulty: 54,
    });
    for (const r of records) {
      assert.equal(r.playable, false);
      assert.equal(r.recordKind, 'pyq_metadata_only');
      assert.equal(r.statement, null);
    }
  });

  it('blocks overlays when canonical redistribution is unresolved or KaTeX/SVG/options fail validation', () => {
    const rec2026 = LA_PYQ_RECORDS.find((r) => r.id === 'gate-2026-cs1-q12');
    const recDiag = LA_PYQ_RECORDS.find((r) => r.id === 'gate-2023-cs-q30');

    // Even if overlay claims approvedForProductionMerge=true, canonical unresolved blocks production unlock
    const tamperedOverlay = makeOriginalFixture({
      questionId: rec2026.id,
      title: 'Unauthorized Override Test',
      statementMd: 'Test $A^2 = I$.',
      options: [
        { id: 'A', text: '$1$' },
        { id: 'B', text: '$2$' },
        { id: 'C', text: '$3$' },
        { id: 'D', text: '$4$' },
      ],
      approvedForProductionMerge: true,
      isTestFixture: false,
    });
    const blocked = resolveCanonicalWithOverlay(rec2026, tamperedOverlay, { allowTestFixtures: false });
    assert.equal(blocked.playable, false);
    assert.equal(blocked.overlayStatus, 'blocked_redistribution');
    assert.equal(blocked.statement, null);

    // Unsafe SVG rejected
    const clearedDiagCanon = {
      ...recDiag,
      redistribution: { ...recDiag.redistribution, permissionStatus: 'permitted' },
    };
    const badSvgOverlay = makeOriginalFixture({
      questionId: recDiag.id,
      title: 'Bad SVG Fixture',
      statementMd: 'Compute eigenvalue.',
      approvedForProductionMerge: true,
      diagram: {
        required: true,
        dependencyType: 'vector_diagram_detected',
        renderMode: 'recreated_original_svg',
        inlineSvg: '<svg viewBox="0 0 10 10"><script>alert(1)</script></svg>',
        copyrightBasis: 'original_redrawn_svg',
      },
    });
    const badSvgAuth = validateOverlayAuthorization(clearedDiagCanon, badSvgOverlay, { allowTestFixtures: true });
    assert.equal(badSvgAuth.authorized, false);
    assert.ok(badSvgAuth.reason.startsWith('unsafe_svg:'));

    // KaTeX error count > 0 rejected
    const badKatex = makeOriginalFixture({
      questionId: recDiag.id,
      title: 'Bad KaTeX Fixture',
      statementMd: 'Broken $\\frac{1$',
      katexErrorCount: 1,
      diagram: { required: true, renderMode: 'recreated_original_svg', inlineSvg: VALID_SVG, copyrightBasis: 'original_redrawn_svg' },
    });
    assert.equal(validateOverlayAuthorization(clearedDiagCanon, badKatex, { allowTestFixtures: true }).authorized, false);
  });

  it('unlocks complete interactive rendering in fixture mode cleanly separated from authentic PYQs', () => {
    const ids = ['gate-2026-cs1-q12', 'gate-2026-cs1-q20', 'gate-2023-cs-q30', 'gate-2012-cs-q11', 'gate-2008-cs-q03'];
    const subset = ids.map((id) => LA_PYQ_RECORDS.find((r) => r.id === id));

    const fixtures = [
      makeOriginalFixture({
        questionId: 'gate-2026-cs1-q12',
        title: 'Fixture MCQ',
        statementMd: 'Find $\\text{tr}(A)$ for identity $I_2$:\n\n```c\nint t = 1 + 1;\n```',
        options: [
          { id: 'A', text: '$2$' },
          { id: 'B', text: '$3$' },
          { id: 'C', text: '$4$' },
          { id: 'D', text: '$5$' },
        ],
      }),
      makeOriginalFixture({
        questionId: 'gate-2026-cs1-q20',
        title: 'Fixture MSQ',
        statementMd: '| Prop | Val |\n|---|---|\n| Rank | $3$ |',
        options: [
          { id: 'A', text: 'False 1' },
          { id: 'B', text: 'True 1' },
          { id: 'C', text: 'False 2' },
          { id: 'D', text: 'True 2' },
        ],
      }),
      makeOriginalFixture({
        questionId: 'gate-2023-cs-q30',
        title: 'Fixture Disjoint NAT + SVG',
        statementMd: 'Enter eigenvalue $\\lambda \\in \\{2, 4\\}$.',
        diagram: {
          required: true,
          dependencyType: 'vector_diagram_detected',
          renderMode: 'recreated_original_svg',
          inlineSvg: VALID_SVG,
          caption: 'Original vector scaling fixture',
          copyrightBasis: 'original_redrawn_svg',
        },
      }),
      makeOriginalFixture({
        questionId: 'gate-2012-cs-q11',
        title: 'Fixture Historical 2012 MCQ',
        statementMd: 'Historical 2012 era fixture.',
        options: [
          { id: 'A', text: '$1$' },
          { id: 'B', text: '$2$' },
          { id: 'C', text: '$3$' },
          { id: 'D', text: '$4$' },
        ],
      }),
      makeOriginalFixture({
        questionId: 'gate-2008-cs-q03',
        title: 'Fixture 2008 Unkeyed MCQ',
        statementMd: 'Unkeyed 2008 boundary fixture.',
        options: [
          { id: 'A', text: '$0$' },
          { id: 'B', text: '$1$' },
          { id: 'C', text: '$2$' },
          { id: 'D', text: '$3$' },
        ],
      }),
    ];

    const { records, summary } = resolveCanonicalCatalog(subset, fixtures, { allowTestFixtures: true });
    assert.equal(summary.fixtureInteractiveCount, 5);
    assert.equal(summary.authorizedInteractiveCount, 0);

    for (const r of records) {
      assert.equal(r.playable, true);
      assert.equal(r.recordKind, 'original_test_fixture');
      assert.equal(r.isTestFixture, true);
      assert.equal(r.isSample, true);
      assert.equal(r.verifiedPyq, false); // Fixtures never pose as verified official PYQs
      assert.ok(r.sourceLabel.startsWith('Original Test Fixture'));
    }

    // Scoring & historical rules preserved identically
    assert.equal(evaluateQuestionResponse(records[0], 'A').score, 1);
    assert.equal(evaluateQuestionResponse(records[1], ['B', 'D']).score, 1);
    assert.equal(evaluateQuestionResponse(records[2], '4').score, 1);
    assert.equal(evaluateQuestionResponse(records[2], '3').score, 0);
    assert.ok(Math.abs(getHistoricalScoringRule(records[3]).wrongPenalty - 1 / 3) < 1e-9);
    assert.equal(evaluateQuestionResponse(records[4], 'A').unscored, true);
  });

  it('automatically unlocks authorized pyq_interactive mode only when canonical permissionStatus is permitted', () => {
    const rec = LA_PYQ_RECORDS.find((r) => r.id === 'gate-2026-cs1-q12');
    const clearedCanon = {
      ...rec,
      redistribution: { ...rec.redistribution, permissionStatus: 'permitted' },
    };
    const approvedOverlay = makeOriginalFixture({
      questionId: rec.id,
      title: 'Cleared Official PYQ Simulation',
      statementMd: 'Authorized statement with $\\det(A) \\ne 0$.',
      options: [
        { id: 'A', text: 'Choice A' },
        { id: 'B', text: 'Choice B' },
        { id: 'C', text: 'Choice C' },
        { id: 'D', text: 'Choice D' },
      ],
      approvedForProductionMerge: true,
      permissionStatus: 'official_written_permission',
      isTestFixture: false,
    });

    const resolved = resolveCanonicalWithOverlay(clearedCanon, approvedOverlay, { allowTestFixtures: false });
    assert.equal(resolved.playable, true);
    assert.equal(resolved.recordKind, 'pyq_interactive');
    assert.equal(resolved.isTestFixture, false);
    assert.equal(resolved.isSample, false);
    assert.equal(resolved.verifiedPyq, true);
    assert.equal(resolved.topicId, rec.topicId);
    assert.equal(evaluateQuestionResponse(resolved, 'A').score, 1);
  });
});

describe('Private Study Mode — Local PDF Overlay Gate & Safeguards', () => {
  const testDir = path.dirname(fileURLToPath(import.meta.url));
  const localPrivateBundlePath = path.resolve(testDir, '../../private-study/overlays/linear-algebra-private.json');
  const localProbBundlePath = path.resolve(testDir, '../../private-study/overlays/probability-stats-private.json');
  const localCalcBundlePath = path.resolve(testDir, '../../private-study/overlays/calculus-private.json');
  const localDmBundlePath = path.resolve(testDir, '../../private-study/overlays/discrete-math-private.json');
  const localDlBundlePath = path.resolve(testDir, '../../private-study/overlays/digital-logic-private.json');

  function makePrivateOverlay(questionId, { options = [], diagram = null, assetPathOverride = null } = {}) {
    return {
      overlayVersion: '1.0.0',
      questionId,
      statement: {
        markdown: 'Local PDF study statement with $\\det(A) = 2$.',
        sourceMode: 'official_verbatim_cleared',
        hasCodeBlock: false,
        hasTable: false,
      },
      options,
      katexValidation: { engine: 'katex', delimitersNormalized: true, errorCount: 0 },
      diagram:
        diagram ||
        (assetPathOverride
          ? {
              required: true,
              dependencyType: 'vector_diagram_detected',
              renderMode: 'cleared_official_raster',
              assetPath: assetPathOverride,
              copyrightBasis: 'official_permission_granted',
            }
          : {
              required: false,
              dependencyType: 'none',
              renderMode: 'none',
              assetPath: null,
              copyrightBasis: 'none',
            }),
      hint: 'Check eigenvalues or trace directly.',
      explanation: 'Verified linear algebra derivation.',
      detailedSolution: {
        steps: [{ stepNumber: 1, title: 'Derive', content: 'Use trace/determinant identity.' }],
        commonPitfalls: ['Avoid sign slips.'],
        derivedAnswerMatchesReference: true,
      },
      difficulty: {
        level: 'easy',
        score: 2,
        estimatedSeconds: 60,
        rationale: 'Private study test fixture.',
      },
      clearanceGate: {
        permissionStatus: 'local_private_study_only',
        permissionReference: 'personal-local-pdf-study',
        sourceTextBasis: 'official_cleared_pdf',
        diagramBasis: diagram || assetPathOverride ? 'official_cleared_asset' : 'none',
        explanationBasis: 'original_authored_verified',
        approvedForProductionMerge: false,
      },
    };
  }

  it('blocks private overlays in public/production mode (allowPrivateStudy: false) and rejects unsafe diagram paths', () => {
    const rec2023Diag = LA_PYQ_RECORDS.find((r) => r.id === 'gate-2023-cs-q30');
    const validDiagOv = makePrivateOverlay(rec2023Diag.id, {
      assetPathOverride: '/__private-study/diagrams/gate-2023-cs-q30.png',
    });

    const publicBlocked = resolveCanonicalWithOverlay(rec2023Diag, validDiagOv, { allowPrivateStudy: false });
    assert.equal(publicBlocked.playable, false);
    assert.equal(publicBlocked.recordKind, 'pyq_metadata_only');
    assert.equal(publicBlocked.overlayStatus, 'blocked_redistribution');

    const badPathOv = makePrivateOverlay(rec2023Diag.id, {
      assetPathOverride: 'https://evil.example.com/payload.png',
    });
    const badPathAuth = validateOverlayAuthorization(rec2023Diag, badPathOv, { allowPrivateStudy: true });
    assert.equal(badPathAuth.authorized, false);
    assert.equal(badPathAuth.reason, 'invalid_diagram_asset_path');
  });

  it('unlocks pyq_private_local only when allowPrivateStudy is true and preserves historical scoring & bounds', () => {
    const rec2023 = LA_PYQ_RECORDS.find((r) => r.id === 'gate-2023-cs-q30');
    const rec2012 = LA_PYQ_RECORDS.find((r) => r.id === 'gate-2012-cs-q11');
    const rec2008 = LA_PYQ_RECORDS.find((r) => r.id === 'gate-2008-cs-q03');

    const subset = [rec2023, rec2012, rec2008];
    const overlays = [
      makePrivateOverlay(rec2023.id, { assetPathOverride: '/__private-study/diagrams/gate-2023-cs-q30.png' }),
      makePrivateOverlay(rec2012.id, {
        options: ['A', 'B', 'C', 'D'].map((id) => ({ id, text: `Opt ${id}` })),
      }),
      makePrivateOverlay(rec2008.id, {
        options: ['A', 'B', 'C', 'D'].map((id) => ({ id, text: `Opt ${id}` })),
      }),
    ];

    // Production/public resolution stays metadata-only
    const publicRes = resolveCanonicalCatalog(subset, overlays, { allowPrivateStudy: false });
    assert.equal(publicRes.summary.privateLocalCount, 0);
    assert.equal(publicRes.summary.metadataOnlyCount, 3);

    // Runtime private study resolution unlocks matching private items
    const privRes = resolveCanonicalCatalog(subset, overlays, { allowPrivateStudy: true });
    assert.equal(privRes.summary.privateLocalCount, 3);
    assert.equal(privRes.summary.metadataOnlyCount, 0);

    const unlocked2023 = privRes.records[0];
    const unlocked2012 = privRes.records[1];
    const unlocked2008 = privRes.records[2];

    assert.equal(unlocked2023.playable, true);
    assert.equal(unlocked2023.recordKind, 'pyq_private_local');
    assert.equal(unlocked2023.privateStudyMode, true);
    assert.equal(unlocked2023.verifiedPyq, true);
    assert.equal(unlocked2023.diagram?.assetPath, '/__private-study/diagrams/gate-2023-cs-q30.png');
    assert.equal(evaluateQuestionResponse(unlocked2023, '2').score, 1);
    assert.equal(evaluateQuestionResponse(unlocked2023, '4').score, 1);

    assert.ok(Math.abs(getHistoricalScoringRule(unlocked2012).wrongPenalty - 1 / 3) < 1e-9);

    assert.equal(unlocked2008.playable, true);
    assert.equal(unlocked2008.recordKind, 'pyq_private_local');
    assert.equal(unlocked2008.verifiedPyq, false);
    assert.equal(evaluateQuestionResponse(unlocked2008, 'D').unscored, true);
    assert.equal(unlocked2008.sourceLabel.includes('Private Study'), false);
  });

  it('connects all 55 canonical Probability & Statistics records under canonical topics without leaking text', () => {
    assert.equal(PS_PYQ_RECORDS.length, 55);
    const byTopic = {};
    for (const r of PS_PYQ_RECORDS) {
      assert.equal(r.chapterId, 'em-probability');
      assert.equal(r.recordKind, 'pyq_metadata_only');
      assert.equal(r.playable, false);
      assert.equal(r.statement, null);
      byTopic[r.topicId] = (byTopic[r.topicId] || 0) + 1;
    }
    assert.deepEqual(byTopic, {
      'em-prob-bayes': 32,
      'em-prob-dist': 10,
      'em-prob-rv': 9,
      'em-prob-stats': 4,
    });
  });

  it('keeps UI pages free of Private Study / Private PYQ user-facing labels and toggles', () => {
    const uiFiles = [
      '../src/components/QuestionEngine.jsx',
      '../src/pages/PracticeExplorerPage.jsx',
      '../src/pages/TopicLearningPage.jsx',
    ];
    for (const rel of uiFiles) {
      const src = fs.readFileSync(path.resolve(testDir, rel), 'utf8');
      assert.equal(src.includes('Private Study'), false, `${rel} still contains "Private Study"`);
      assert.equal(src.includes('Private PYQ'), false, `${rel} still contains "Private PYQ"`);
      assert.equal(src.includes('togglePrivateStudyMode'), false, `${rel} still exposes private toggle`);
    }
  });

  if (fs.existsSync(localPrivateBundlePath)) {
    it('validates all 54 real local Linear Algebra overlays end-to-end when private bundle is present', () => {
      const bundle = JSON.parse(fs.readFileSync(localPrivateBundlePath, 'utf8'));
      const pub = resolveCanonicalCatalog(LA_PYQ_RECORDS, bundle.overlays, { allowPrivateStudy: false });
      assert.equal(pub.summary.privateLocalCount, 0);
      assert.equal(pub.summary.metadataOnlyCount, 54);

      const priv = resolveCanonicalCatalog(LA_PYQ_RECORDS, bundle.overlays, { allowPrivateStudy: true });
      assert.equal(priv.summary.privateLocalCount, 54);
      assert.equal(priv.summary.metadataOnlyCount, 0);
      assert.equal(priv.records.filter((r) => r.diagram?.required).length, 2);
      assert.equal(priv.records.filter((r) => r.verifiedPyq).length, 48);
      assert.equal(priv.records.filter((r) => !r.verifiedPyq).length, 6);
    });
  }

  if (fs.existsSync(localProbBundlePath)) {
    it('validates all 55 real local Probability & Statistics overlays end-to-end when private bundle is present', () => {
      const bundle = JSON.parse(fs.readFileSync(localProbBundlePath, 'utf8'));
      const pub = resolveCanonicalCatalog(PS_PYQ_RECORDS, bundle.overlays, { allowPrivateStudy: false });
      assert.equal(pub.summary.privateLocalCount, 0);
      assert.equal(pub.summary.metadataOnlyCount, 55);

      const priv = resolveCanonicalCatalog(PS_PYQ_RECORDS, bundle.overlays, { allowPrivateStudy: true });
      assert.equal(priv.summary.privateLocalCount, 55);
      assert.equal(priv.summary.metadataOnlyCount, 0);
      assert.equal(priv.records.filter((r) => r.diagram?.required).length, 1);
      assert.equal(priv.records.filter((r) => r.verifiedPyq).length, 45);
      assert.equal(priv.records.filter((r) => !r.verifiedPyq).length, 10);
    });
  }

  it('connects all 49 Calculus and 162 Discrete Math records under verified topics without leaking text', () => {
    assert.equal(CALC_PYQ_RECORDS.length, 49);
    const calcByTopic = {};
    for (const r of CALC_PYQ_RECORDS) {
      assert.equal(r.chapterId, 'em-calculus');
      assert.equal(r.recordKind, 'pyq_metadata_only');
      assert.equal(r.playable, false);
      assert.equal(r.statement, null);
      calcByTopic[r.topicId] = (calcByTopic[r.topicId] || 0) + 1;
    }
    assert.deepEqual(calcByTopic, {
      'em-calc-limits': 17,
      'em-calc-mvt': 9,
      'em-calc-integration': 13,
      'em-calc-numerical': 10,
    });

    assert.equal(DM_PYQ_RECORDS.length, 162);
    const dmByTopic = {};
    for (const r of DM_PYQ_RECORDS) {
      assert.equal(r.chapterId, 'em-discrete');
      assert.equal(r.recordKind, 'pyq_metadata_only');
      assert.equal(r.playable, false);
      assert.equal(r.statement, null);
      dmByTopic[r.topicId] = (dmByTopic[r.topicId] || 0) + 1;
    }
    assert.deepEqual(dmByTopic, {
      'em-dm-logic': 38,
      'em-dm-sets': 33,
      'em-dm-groups': 15,
      'em-dm-graphs': 52,
      'em-dm-combinatorics': 24,
    });
  });

  if (fs.existsSync(localCalcBundlePath)) {
    it('validates all 49 real local Calculus overlays end-to-end when private bundle is present', () => {
      const bundle = JSON.parse(fs.readFileSync(localCalcBundlePath, 'utf8'));
      const pub = resolveCanonicalCatalog(CALC_PYQ_RECORDS, bundle.overlays, { allowPrivateStudy: false });
      assert.equal(pub.summary.privateLocalCount, 0);
      assert.equal(pub.summary.metadataOnlyCount, 49);

      const priv = resolveCanonicalCatalog(CALC_PYQ_RECORDS, bundle.overlays, { allowPrivateStudy: true });
      assert.equal(priv.summary.privateLocalCount, 49);
      assert.equal(priv.summary.metadataOnlyCount, 0);
      assert.equal(priv.records.filter((r) => r.diagram?.required).length, 4);
      assert.equal(priv.records.filter((r) => r.verifiedPyq).length, 39);
      assert.equal(priv.records.filter((r) => !r.verifiedPyq).length, 10);
    });
  }

  if (fs.existsSync(localDmBundlePath)) {
    it('validates all 162 real local Discrete Math overlays end-to-end when private bundle is present', () => {
      const bundle = JSON.parse(fs.readFileSync(localDmBundlePath, 'utf8'));
      const pub = resolveCanonicalCatalog(DM_PYQ_RECORDS, bundle.overlays, { allowPrivateStudy: false });
      assert.equal(pub.summary.privateLocalCount, 0);
      assert.equal(pub.summary.metadataOnlyCount, 162);

      const priv = resolveCanonicalCatalog(DM_PYQ_RECORDS, bundle.overlays, { allowPrivateStudy: true });
      assert.equal(priv.summary.privateLocalCount, 162);
      assert.equal(priv.summary.metadataOnlyCount, 0);
      assert.equal(priv.records.filter((r) => r.diagram?.required).length, 15);
      assert.equal(priv.records.filter((r) => r.verifiedPyq).length, 137);
      assert.equal(priv.records.filter((r) => !r.verifiedPyq).length, 25);
    });
  }

  it('connects all 129 Digital Logic records under verified topics without leaking text', () => {
    assert.equal(DL_PYQ_RECORDS.length, 129);
    const dlByTopic = {};
    for (const r of DL_PYQ_RECORDS) {
      assert.equal(r.subjectId, 'digital-logic');
      assert.equal(r.recordKind, 'pyq_metadata_only');
      assert.equal(r.playable, false);
      assert.equal(r.statement, null);
      dlByTopic[r.topicId] = (dlByTopic[r.topicId] || 0) + 1;
    }
    assert.deepEqual(dlByTopic, {
      'dl-gates': 32,
      'dl-num-systems': 18,
      'dl-float-rep': 15,
      'dl-comb-kmap': 19,
      'dl-comb-mux': 10,
      'dl-comb-decoders': 4,
      'dl-comb-adders': 11,
      'dl-seq-ff': 6,
      'dl-seq-counters': 14,
    });
  });

  if (fs.existsSync(localDlBundlePath)) {
    it('validates all 129 real local Digital Logic overlays end-to-end when private bundle is present', () => {
      const bundle = JSON.parse(fs.readFileSync(localDlBundlePath, 'utf8'));
      const pub = resolveCanonicalCatalog(DL_PYQ_RECORDS, bundle.overlays, { allowPrivateStudy: false });
      assert.equal(pub.summary.privateLocalCount, 0);
      assert.equal(pub.summary.metadataOnlyCount, 129);

      const priv = resolveCanonicalCatalog(DL_PYQ_RECORDS, bundle.overlays, { allowPrivateStudy: true });
      assert.equal(priv.summary.privateLocalCount, 129);
      assert.equal(priv.summary.metadataOnlyCount, 0);
      assert.equal(priv.records.filter((r) => r.diagram?.required).length, 32);
      assert.equal(priv.records.filter((r) => r.verifiedPyq).length, 103);
      assert.equal(priv.records.filter((r) => !r.verifiedPyq).length, 26);
    });
  }
});
