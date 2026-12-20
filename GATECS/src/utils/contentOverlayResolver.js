import { sanitizeSvgMarkup } from './svgSanitizer.js';

/**
 * Validates and merges an authorized content overlay onto a canonical PYQ metadata record.
 * Fail-closed: official wording, options, diagrams, hints, and solutions stay blocked whenever
 * canonical redistribution clearance or overlay schema/KaTeX/SVG invariants are unmet.
 */

export function validateOverlayAuthorization(canonicalRecord, overlay, options = {}) {
  const { allowTestFixtures = false, allowPrivateStudy = false } = options;

  if (!canonicalRecord || !canonicalRecord.id) {
    return { authorized: false, mode: 'rejected', reason: 'missing_canonical_record' };
  }
  if (!overlay || typeof overlay !== 'object') {
    return { authorized: false, mode: 'missing', reason: 'no_overlay_present' };
  }
  if (overlay.questionId !== canonicalRecord.id) {
    return { authorized: false, mode: 'rejected', reason: 'question_id_mismatch' };
  }
  if (overlay.overlayVersion !== '1.0.0') {
    return { authorized: false, mode: 'rejected', reason: 'unsupported_overlay_version' };
  }

  // Validate required textual & KaTeX fields
  const statementMd = overlay.statement?.markdown;
  if (typeof statementMd !== 'string' || !statementMd.trim()) {
    return { authorized: false, mode: 'rejected', reason: 'missing_statement_markdown' };
  }
  if (
    overlay.katexValidation?.delimitersNormalized !== true ||
    overlay.katexValidation?.errorCount !== 0
  ) {
    return { authorized: false, mode: 'rejected', reason: 'katex_validation_incomplete' };
  }
  if (typeof overlay.hint !== 'string' || !overlay.hint.trim()) {
    return { authorized: false, mode: 'rejected', reason: 'missing_hint' };
  }
  if (typeof overlay.explanation !== 'string' || !overlay.explanation.trim()) {
    return { authorized: false, mode: 'rejected', reason: 'missing_explanation' };
  }
  if (!Array.isArray(overlay.detailedSolution?.steps) || overlay.detailedSolution.steps.length === 0) {
    return { authorized: false, mode: 'rejected', reason: 'missing_detailed_solution_steps' };
  }

  // Validate option ordering and count against canonical question type
  const canonType = canonicalRecord.type || canonicalRecord.official?.declaredType || null;
  const ovOpts = Array.isArray(overlay.options) ? overlay.options : [];
  if (canonType === 'MCQ' || canonType === 'MSQ') {
    const ids = ovOpts.map((o) => o?.id);
    if (
      ids.length !== 4 ||
      ids.join(',') !== 'A,B,C,D' ||
      ovOpts.some((o) => typeof o?.text !== 'string' || !o.text.trim())
    ) {
      return { authorized: false, mode: 'rejected', reason: 'invalid_option_set_or_order' };
    }
  } else if (canonType === 'NAT' && ovOpts.length !== 0) {
    return { authorized: false, mode: 'rejected', reason: 'nat_must_have_empty_options' };
  }

  // Validate diagram requirements, local asset URLs, and SVG safety
  const canonNeedsDiagram = Boolean(canonicalRecord.assets?.diagramExtractionRequired);
  const ovDiagram = overlay.diagram || null;
  if (canonNeedsDiagram && !ovDiagram?.required) {
    return { authorized: false, mode: 'rejected', reason: 'missing_required_diagram' };
  }
  const assetLoc = ovDiagram?.assetUrl || ovDiagram?.assetPath || null;
  if (ovDiagram?.inlineSvg) {
    const svgCheck = sanitizeSvgMarkup(ovDiagram.inlineSvg);
    if (!svgCheck.valid) {
      return { authorized: false, mode: 'rejected', reason: `unsafe_svg:${svgCheck.error}` };
    }
  } else if (assetLoc) {
    if (typeof assetLoc !== 'string' || !/^\/__private-study\/diagrams\/[a-z0-9-]+\.png$/i.test(assetLoc)) {
      return { authorized: false, mode: 'rejected', reason: 'invalid_diagram_asset_path' };
    }
  } else if (ovDiagram?.required) {
    return { authorized: false, mode: 'rejected', reason: 'missing_diagram_asset' };
  }

  // Clearance & redistribution gates (strictly separated from test fixtures and local private study)
  const canonPerm = canonicalRecord.redistribution?.permissionStatus || 'unresolved';
  const gate = overlay.clearanceGate || {};
  const isOfficialCleared =
    canonPerm === 'permitted' &&
    gate.approvedForProductionMerge === true &&
    ['official_written_permission', 'non_infringing_original_recreation'].includes(gate.permissionStatus);

  if (isOfficialCleared) {
    return { authorized: true, mode: 'authorized_pyq', reason: null };
  }

  const isPrivateLocal =
    allowPrivateStudy === true &&
    overlay.isTestFixture !== true &&
    gate.permissionStatus === 'local_private_study_only' &&
    gate.approvedForProductionMerge === false &&
    gate.sourceTextBasis === 'official_cleared_pdf' &&
    overlay.statement?.sourceMode === 'official_verbatim_cleared';

  if (isPrivateLocal) {
    return { authorized: true, mode: 'private_local_pyq', reason: null };
  }

  const isValidTestFixture =
    allowTestFixtures === true &&
    overlay.isTestFixture === true &&
    gate.permissionStatus === 'non_infringing_original_recreation' &&
    gate.sourceTextBasis === 'original_authored' &&
    overlay.statement?.sourceMode === 'original_rewritten_problem';

  if (isValidTestFixture) {
    return { authorized: true, mode: 'test_fixture', reason: null };
  }

  return {
    authorized: false,
    mode: 'blocked_redistribution',
    reason: canonPerm !== 'permitted' ? `canonical_permission_${canonPerm}` : 'overlay_not_approved_for_merge',
  };
}

export function resolveCanonicalWithOverlay(canonicalRecord, overlay, options = {}) {
  const auth = validateOverlayAuthorization(canonicalRecord, overlay, options);
  if (!auth.authorized) {
    return {
      ...canonicalRecord,
      playable: false,
      recordKind: 'pyq_metadata_only',
      overlayStatus: auth.mode,
      overlayBlockReason: auth.reason,
    };
  }

  const mergedOptions = Array.isArray(overlay.options)
    ? overlay.options.map((ovOpt) => {
        const canonOpt = (canonicalRecord.options || []).find((c) => c.id === ovOpt.id);
        return {
          ...(canonOpt || {}),
          id: ovOpt.id,
          text: ovOpt.text,
        };
      })
    : [];

  const difficultyVal =
    typeof overlay.difficulty === 'string'
      ? overlay.difficulty
      : overlay.difficulty?.level || canonicalRecord.difficulty || null;

  const isFixture = auth.mode === 'test_fixture';
  const isPrivateLocal = auth.mode === 'private_local_pyq';

  const isKeyVerified = Boolean(canonicalRecord.verification?.keyVerified);

  return {
    ...canonicalRecord,
    // Immutable canonical provenance, taxonomy, keys, and historical scoring preserved intact
    // Keep unkeyed (2007-2011) top-level type/marks null so gateScoring evaluates unscored=true
    id: canonicalRecord.id,
    subjectId: canonicalRecord.subjectId,
    chapterId: canonicalRecord.chapterId,
    topicId: canonicalRecord.topicId,
    type: isKeyVerified ? (canonicalRecord.type || canonicalRecord.official?.declaredType || null) : null,
    marks: isKeyVerified ? (canonicalRecord.marks || canonicalRecord.official?.declaredMarks || null) : null,
    year: canonicalRecord.year,
    session: canonicalRecord.session,
    correctAnswer: canonicalRecord.correctAnswer,
    minAnswer: canonicalRecord.minAnswer,
    maxAnswer: canonicalRecord.maxAnswer,
    tolerance: canonicalRecord.tolerance,
    official: canonicalRecord.official,
    source: canonicalRecord.source,
    verification: canonicalRecord.verification,
    redistribution: canonicalRecord.redistribution,

    // Overlay content fields
    title: overlay.title || canonicalRecord.title,
    statement: overlay.statement.markdown,
    options: mergedOptions,
    diagram: overlay.diagram?.required ? overlay.diagram : null,
    hint: overlay.hint,
    explanation: overlay.explanation,
    detailedSolution: overlay.detailedSolution,
    difficulty: difficultyVal,
    difficultyDetail: typeof overlay.difficulty === 'object' ? overlay.difficulty : null,
    answerSeparation: overlay.answerSeparation || null,
    clearanceGate: overlay.clearanceGate,

    // Strict separation between public cleared PYQ, local private study, and test fixtures
    playable: true,
    overlayStatus: auth.mode,
    overlayBlockReason: null,
    recordKind: isFixture
      ? 'original_test_fixture'
      : isPrivateLocal
      ? 'pyq_private_local'
      : 'pyq_interactive',
    isTestFixture: isFixture,
    privateStudyMode: isPrivateLocal,
    isSample: isFixture ? true : false,
    verifiedPyq: isFixture ? false : Boolean(canonicalRecord.verification?.keyVerified),
    sourceLabel: isFixture
      ? `Original Test Fixture · Format of ${canonicalRecord.sourceLabel}`
      : canonicalRecord.sourceLabel,
  };
}

export function resolveCanonicalCatalog(canonicalRecords, overlayList = [], options = {}) {
  const overlayByQid = new Map();
  if (overlayList instanceof Map) {
    for (const [k, v] of overlayList.entries()) overlayByQid.set(k, v);
  } else if (Array.isArray(overlayList)) {
    for (const ov of overlayList) {
      if (ov?.questionId) overlayByQid.set(ov.questionId, ov);
    }
  }

  const missingFields = {
    redistributionUnresolved: 0,
    statement: 0,
    optionsTextChoiceQuestions: 0,
    diagramRequired: 0,
    hint: 0,
    explanation: 0,
    detailedSolution: 0,
    difficulty: 0,
  };

  let authorizedInteractiveCount = 0;
  let privateLocalCount = 0;
  let fixtureInteractiveCount = 0;
  let metadataOnlyCount = 0;

  const records = canonicalRecords.map((canon) => {
    const resolved = resolveCanonicalWithOverlay(canon, overlayByQid.get(canon.id) || null, options);
    if (resolved.playable) {
      if (resolved.overlayStatus === 'test_fixture') fixtureInteractiveCount++;
      else if (resolved.overlayStatus === 'private_local_pyq') privateLocalCount++;
      else authorizedInteractiveCount++;
    } else {
      metadataOnlyCount++;
      if (canon.redistribution?.permissionStatus !== 'permitted') {
        missingFields.redistributionUnresolved++;
      }
      if (!resolved.statement) missingFields.statement++;
      const t = resolved.type || canon.official?.declaredType;
      if (
        (t === 'MCQ' || t === 'MSQ') &&
        (!Array.isArray(resolved.options) ||
          resolved.options.length === 0 ||
          resolved.options.some((o) => !o?.text))
      ) {
        missingFields.optionsTextChoiceQuestions++;
      }
      if (canon.assets?.diagramExtractionRequired && !resolved.diagram) {
        missingFields.diagramRequired++;
      }
      if (!resolved.hint) missingFields.hint++;
      if (!resolved.explanation) missingFields.explanation++;
      if (!resolved.detailedSolution) missingFields.detailedSolution++;
      if (!resolved.difficulty) missingFields.difficulty++;
    }
    return resolved;
  });

  return {
    records,
    summary: {
      totalCanonical: canonicalRecords.length,
      authorizedInteractiveCount,
      privateLocalCount,
      fixtureInteractiveCount,
      metadataOnlyCount,
      missingFields,
    },
  };
}
