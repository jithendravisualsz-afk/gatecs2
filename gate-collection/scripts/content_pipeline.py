"""Resumable Stage-2 content preparation, formatting, independent answer verification, and clearance gating."""
import argparse
import hashlib
import json
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import jsonschema

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from content_formatting import (
    extract_math_spans,
    has_unbalanced_math_delimiters,
    normalize_math_markdown,
    validate_katex_batch,
    validate_svg_markup,
)

ROOT = SCRIPT_DIR.parents[0]
REPO_ROOT = ROOT.parent
META = ROOT / 'metadata'
GATECS_DIR = REPO_ROOT / 'GATECS'


def sha256_obj(obj):
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()


def load_checkpoint(cp_path):
    records = {}
    if cp_path.exists():
        for line in cp_path.read_text(encoding='utf-8').splitlines():
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            records[row['questionId']] = row
    return records


def append_checkpoint(cp_path, row):
    cp_path.parent.mkdir(parents=True, exist_ok=True)
    with cp_path.open('a', encoding='utf-8') as f:
        f.write(json.dumps(row, ensure_ascii=False) + '\n')


def infer_default_difficulty(canon):
    """Deterministic pedagogical difficulty estimate from canonical metadata (no protected text needed)."""
    marks = canon.get('marks') or canon.get('official', {}).get('declaredMarks') or 1
    qtype = canon.get('type') or canon.get('official', {}).get('declaredType') or 'MCQ'
    diag = bool(canon.get('assets', {}).get('diagramExtractionRequired'))
    rule_kind = (canon.get('official', {}).get('answerRule') or {}).get('kind')
    score = 2 if marks == 1 else 3
    reasons = [f'{marks}-mark {qtype}']
    if qtype in ('MSQ', 'NAT'):
        score = min(5, score + 1)
        reasons.append(f'{qtype} format eliminates guessing')
    if diag:
        score = min(5, score + 1)
        reasons.append('requires visual diagram interpretation')
    if rule_kind == 'marks_to_all':
        reasons.append('official Marks-to-All ambiguity edge case')
    if score <= 2:
        level, est = 'easy', 90
    elif score == 3:
        level, est = 'medium', 150
    else:
        level, est = 'hard', 210
    return {
        'level': level,
        'score': score,
        'estimatedSeconds': est,
        'rationale': '; '.join(reasons) + '.',
    }


def enrich_overlay_record(raw_item, canon):
    """Normalize math formatting, apply deterministic metadata alignment, and separate official vs community state."""
    item = json.loads(json.dumps(raw_item))
    item.setdefault('overlayVersion', '1.0.0')

    # Normalize markdown + math delimiters cleanly
    item['statement']['markdown'] = normalize_math_markdown(item['statement']['markdown'])
    for opt in item.get('options', []):
        opt['text'] = normalize_math_markdown(opt['text'])
    item['hint'] = normalize_math_markdown(item['hint'])
    item['explanation'] = normalize_math_markdown(item['explanation'])
    for st in item.get('detailedSolution', {}).get('steps', []):
        st['content'] = normalize_math_markdown(st['content'])

    item['katexValidation'] = {
        'engine': 'katex',
        'delimitersNormalized': True,
        'errorCount': 0,
        'validatedAt': datetime.now(timezone.utc).isoformat(),
    }

    if not item.get('difficulty'):
        item['difficulty'] = infer_default_difficulty(canon)

    # Bind official vs community answer separation strictly to canonical metadata
    key_verified = bool(canon['verification']['keyVerified'])
    key_source = canon['verification'].get('keySource', 'none_published')
    comm_used = (not key_verified) and bool(canon['verification'].get('communitySupport'))
    item['answerSeparation'] = {
        'officialKeyVerified': key_verified,
        'officialKeySource': key_source,
        'communitySupportUsed': comm_used,
        'eligibleForOfficialScore': key_verified,
        'displayBadge': (
            'Official GATE Answer Key'
            if key_verified
            else 'Community Verified (No Official Key Published)'
        ),
    }

    # Gate production approval strictly on canonical redistribution status
    perm = canon['redistribution']['permissionStatus']
    src_mode = item['statement']['sourceMode']
    diag_basis = item['diagram']['copyrightBasis']
    if perm == 'permitted':
        item['clearanceGate']['permissionStatus'] = 'official_written_permission'
        item['clearanceGate']['approvedForProductionMerge'] = True
    elif src_mode == 'original_rewritten_problem' and diag_basis in ('none', 'original_redrawn_svg'):
        item['clearanceGate']['permissionStatus'] = 'non_infringing_original_recreation'
        # Keep mock / staging batches gated off from PYQ production merge by default
        item['clearanceGate']['approvedForProductionMerge'] = bool(
            item['clearanceGate'].get('approvedForProductionMerge', False)
        )
    else:
        item['clearanceGate']['permissionStatus'] = 'pending_official_grant'
        item['clearanceGate']['approvedForProductionMerge'] = False

    return item


def validate_scoring_and_keys(pairs):
    """Independently verify detailedSolution.referenceResponse against GATECS gateScoring.js."""
    if not pairs:
        return {}
    payload = []
    for item, canon in pairs:
        payload.append({
            'canonical': canon,
            'overlay': item,
            'referenceResponse': item['detailedSolution'].get('referenceResponse'),
        })

    node_js = """
import fs from 'fs';
import {
  evaluateQuestionResponse,
  getHistoricalScoringRule,
  isMarksToAll,
  resolveAnswerRule,
} from './src/utils/gateScoring.js';

const rows = JSON.parse(fs.readFileSync(0, 'utf8'));
const results = {};
for (const { canonical, overlay, referenceResponse } of rows) {
  const q = {
    ...canonical,
    statement: overlay.statement.markdown,
    options: overlay.options,
    diagram: overlay.diagram?.inlineSvg ? overlay.diagram : null,
    hint: overlay.hint,
    explanation: overlay.explanation,
  };
  const resolved = resolveAnswerRule(q);
  const hist = getHistoricalScoringRule(q);

  if (!overlay.answerSeparation.officialKeyVerified) {
    // 2007-2011 unkeyed records MUST evaluate as unscored with 0 marks
    const ev = evaluateQuestionResponse(q, referenceResponse ?? 'A');
    const ok = Boolean(ev && ev.unscored === true && ev.score === 0 && !overlay.answerSeparation.eligibleForOfficialScore);
    results[q.id] = {
      passed: ok,
      mode: 'unkeyed_community_separated',
      eval: ev,
      historicalRule: hist,
      error: ok ? null : 'Unkeyed record must remain unscored and ineligible for official scoring',
    };
    continue;
  }

  const opts = hist.requiresPrerequisiteCorrect
    ? { prerequisiteEvaluation: { isCorrect: true } }
    : undefined;
  const ev = evaluateQuestionResponse(q, referenceResponse, opts);
  const passedRef = Boolean(ev && ev.isCorrect === true && ev.score === q.marks);

  let linkedGuardOk = true;
  if (hist.requiresPrerequisiteCorrect) {
    const blockedEv = evaluateQuestionResponse(q, referenceResponse, { prerequisiteEvaluation: { isCorrect: false } });
    linkedGuardOk = Boolean(blockedEv && blockedEv.skippedByLinkedRule === true && blockedEv.score === 0);
  }

  let mtaBlankOk = true;
  if (isMarksToAll(q)) {
    const blankEv = evaluateQuestionResponse(q, '');
    mtaBlankOk = Boolean(blankEv && blankEv.marksToAll === true && blankEv.score === q.marks);
  }

  const ok = passedRef && linkedGuardOk && mtaBlankOk;
  results[q.id] = {
    passed: ok,
    mode: resolved.kind,
    score: ev?.score,
    maxMarks: q.marks,
    historicalRule: hist,
    linkedGuardOk,
    mtaBlankOk,
    error: ok ? null : `Key check failed: score=${ev?.score}, expected=${q.marks}, linked=${linkedGuardOk}, mta=${mtaBlankOk}`,
  };
}
console.log(JSON.stringify(results));
"""
    res = subprocess.run(
        ['node', '--input-type=module', '-e', node_js],
        cwd=GATECS_DIR,
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(res.stdout)


def run_pipeline(
    input_path,
    output_dir,
    checkpoint_path,
    mode='local_dev',
    batch_size=25,
    limit=None,
    force=False,
):
    canonical_list = json.loads((META / 'canonical-2007-2026.json').read_text(encoding='utf-8'))
    canon_by_id = {r['id']: r for r in canonical_list}
    overlay_schema = json.loads((META / 'content-overlay-schema.json').read_text(encoding='utf-8'))
    validator = jsonschema.Draft202012Validator(overlay_schema)

    raw_text = Path(input_path).read_text(encoding='utf-8').strip()
    if input_path.suffix == '.jsonl':
        raw_items = [json.loads(ln) for ln in raw_text.splitlines() if ln.strip()]
    else:
        raw_items = json.loads(raw_text)

    cp = load_checkpoint(checkpoint_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    staged_path = output_dir / 'staged-overlays.json'
    existing_staged = {}
    if staged_path.exists() and not force:
        for obj in json.loads(staged_path.read_text(encoding='utf-8')):
            existing_staged[obj['questionId']] = obj

    to_process = []
    skipped_from_checkpoint = []
    for raw in raw_items:
        qid = raw['questionId']
        h = sha256_obj({'raw': raw, 'mode': mode})
        prev = cp.get(qid)
        if not force and prev and prev.get('status') == 'passed' and prev.get('inputSha256') == h and qid in existing_staged:
            skipped_from_checkpoint.append(qid)
        else:
            to_process.append((raw, h))

    if limit is not None:
        to_process = to_process[:limit]

    stats = Counter()
    errors = []
    processed_ids = []

    for start in range(0, len(to_process), batch_size):
        chunk = to_process[start:start + batch_size]
        enriched_chunk = []
        katex_queue = []

        for raw, h in chunk:
            qid = raw['questionId']
            canon = canon_by_id.get(qid)
            if not canon:
                errors.append({'questionId': qid, 'stage': 'canonical_lookup', 'error': 'Unknown canonical questionId'})
                continue

            # Enforce publication clearance barrier in cleared_production mode
            if mode == 'cleared_production' and canon['redistribution']['permissionStatus'] != 'permitted':
                errors.append({
                    'questionId': qid,
                    'stage': 'clearance_gate',
                    'error': f"Blocked in cleared_production: canonical permissionStatus={canon['redistribution']['permissionStatus']}",
                })
                append_checkpoint(checkpoint_path, {
                    'questionId': qid,
                    'inputSha256': h,
                    'status': 'blocked_clearance',
                    'mode': mode,
                    'updatedAt': datetime.now(timezone.utc).isoformat(),
                })
                stats['blocked_clearance'] += 1
                continue

            item = enrich_overlay_record(raw, canon)

            # Option count alignment check against canonical question type (verified keyed years)
            qtype = canon.get('type') or canon.get('official', {}).get('declaredType')
            if qtype in ('MCQ', 'MSQ') and [o['id'] for o in item['options']] != ['A', 'B', 'C', 'D']:
                errors.append({'questionId': qid, 'stage': 'option_order', 'error': 'MCQ/MSQ must have ordered A..D options'})
                continue
            if qtype == 'NAT' and len(item['options']) != 0:
                errors.append({'questionId': qid, 'stage': 'option_order', 'error': 'NAT must have 0 options'})
                continue

            # SVG validation if diagram required or inlineSvg supplied
            diag = item['diagram']
            if diag.get('inlineSvg'):
                ok_svg, svg_err = validate_svg_markup(diag['inlineSvg'])
                if not ok_svg:
                    errors.append({'questionId': qid, 'stage': 'svg_validation', 'error': svg_err})
                    continue

            # Collect math expressions & check delimiter balance
            fields = [
                ('statement.markdown', item['statement']['markdown']),
                ('hint', item['hint']),
                ('explanation', item['explanation']),
            ]
            for oi, o in enumerate(item['options']):
                fields.append((f'options[{oi}].text', o['text']))
            for si, st in enumerate(item['detailedSolution']['steps']):
                fields.append((f'detailedSolution.steps[{si}].content', st['content']))

            unbal = [fname for fname, fval in fields if has_unbalanced_math_delimiters(fval)]
            if unbal:
                errors.append({'questionId': qid, 'stage': 'math_delimiters', 'error': f'Unbalanced $ delimiters in {unbal}'})
                continue

            for fname, fval in fields:
                for expr, disp in extract_math_spans(fval):
                    katex_queue.append({'id': qid, 'field': fname, 'latex': expr, 'displayMode': disp})

            schema_errs = [e.message for e in validator.iter_errors(item)]
            if schema_errs:
                errors.append({'questionId': qid, 'stage': 'schema', 'error': '; '.join(schema_errs)})
                continue

            enriched_chunk.append((item, canon, h))

        # Batched KaTeX validation via GATECS node_modules/katex
        katex_errors = validate_katex_batch(katex_queue)
        bad_katex_ids = {e['id'] for e in katex_errors}
        for e in katex_errors:
            errors.append({'questionId': e['id'], 'stage': 'katex', 'error': f"{e['field']}: {e['error']} [{e['latex']}]"})

        # Independent scoring verification via GATECS gateScoring.js
        scoring_candidates = [(it, cn) for it, cn, _ in enriched_chunk if it['questionId'] not in bad_katex_ids]
        scoring_res = validate_scoring_and_keys(scoring_candidates)

        for item, canon, h in enriched_chunk:
            qid = item['questionId']
            if qid in bad_katex_ids:
                continue
            sr = scoring_res.get(qid, {'passed': False, 'error': 'Missing scoring result'})
            if not sr['passed']:
                errors.append({'questionId': qid, 'stage': 'independent_scoring', 'error': sr['error']})
                append_checkpoint(checkpoint_path, {
                    'questionId': qid,
                    'inputSha256': h,
                    'status': 'failed_scoring',
                    'mode': mode,
                    'updatedAt': datetime.now(timezone.utc).isoformat(),
                })
                stats['failed_scoring'] += 1
                continue

            existing_staged[qid] = item
            processed_ids.append(qid)
            stats['passed'] += 1
            append_checkpoint(checkpoint_path, {
                'questionId': qid,
                'inputSha256': h,
                'status': 'passed',
                'mode': mode,
                'scoreMode': sr['mode'],
                'updatedAt': datetime.now(timezone.utc).isoformat(),
            })

    staged_list = [existing_staged[k] for k in sorted(existing_staged.keys())]
    staged_path.write_text(json.dumps(staged_list, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')

    report = {
        'mode': mode,
        'inputCount': len(raw_items),
        'skippedFromCheckpoint': len(skipped_from_checkpoint),
        'skippedIds': skipped_from_checkpoint,
        'processedInRun': len(processed_ids),
        'processedIds': processed_ids,
        'totalStaged': len(staged_list),
        'stats': dict(stats),
        'errors': errors,
    }
    (output_dir / 'pipeline-validation-report.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8'
    )
    return report


def main():
    p = argparse.ArgumentParser(description='GATEOS Stage-2 Resumable Content Pipeline')
    p.add_argument('--input', required=True, type=Path)
    p.add_argument('--output-dir', default=ROOT / 'content-staging', type=Path)
    p.add_argument('--checkpoint', default=ROOT / 'content-staging' / 'checkpoint.jsonl', type=Path)
    p.add_argument('--mode', choices=('local_dev', 'cleared_production'), default='local_dev')
    p.add_argument('--batch-size', type=int, default=25)
    p.add_argument('--limit', type=int, default=None)
    p.add_argument('--force', action='store_true')
    args = p.parse_args()

    rep = run_pipeline(
        args.input,
        args.output_dir,
        args.checkpoint,
        mode=args.mode,
        batch_size=args.batch_size,
        limit=args.limit,
        force=args.force,
    )
    print(json.dumps(rep, indent=2))
    if rep['errors'] and args.mode == 'cleared_production':
        sys.exit(2)


if __name__ == '__main__':
    main()
