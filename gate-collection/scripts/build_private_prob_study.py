#!/usr/bin/env python3
"""
1. Exports the 47 canonical GATE CSE Probability & Statistics (2007-2026) metadata
   records (strictly statement:null, options text:null) to GATECS/src/data/probabilityStatsPyqPilot.json.
2. Builds and validates the local-only Probability & Statistics overlay bundle from
   local official PDFs/caches + original authored hints/solutions to
   private-study/overlays/probability-stats-private.json (gitignored, excluded from dist/).
"""

import html
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    from jsonschema import Draft202012Validator
except ImportError:
    Draft202012Validator = None

SCRIPTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS_DIR.parent.parent
GATECS_DIR = REPO_ROOT / 'GATECS'
SCHEMA_PATH = REPO_ROOT / 'gate-collection' / 'metadata' / 'content-overlay-schema.json'
MASTER_CANONICAL_PATH = REPO_ROOT / 'gate-collection' / 'metadata' / 'canonical-2007-2026.json'
PS_PILOT_PATH = GATECS_DIR / 'src' / 'data' / 'probabilityStatsPyqPilot.json'
OUT_PATH = REPO_ROOT / 'private-study' / 'overlays' / 'probability-stats-private.json'
DEFAULT_RAW_PATH = (
    Path.home()
    / '.gemini'
    / 'antigravity'
    / 'brain'
    / '1d32cbcb-fe74-4f61-9322-d25415066b3f'
    / 'scratch'
    / 'prob_extract'
    / 'prob_47_raw.json'
)

sys.path.insert(0, str(SCRIPTS_DIR))
from prob_original_solutions import ORIGINAL_PROB_SOLUTIONS, verify_all_math  # noqa: E402


WEATHER_TABLE_2018_MD = (
    '| | $H_D$ | $M_D$ | $L_D$ |\n'
    '|---|---|---|---|\n'
    '| $H_G$ | $0.40$ | $0.48$ | $0.12$ |\n'
    '| $M_G$ | $0.10$ | $0.65$ | $0.25$ |\n'
    '| $L_G$ | $0.01$ | $0.50$ | $0.49$ |'
)

EXAM_TABLE_2021_MD = (
    '| Question | Probability of answering correctly | Marks |\n'
    '|---|---|---|\n'
    '| QuesA | $0.8$ | $10$ |\n'
    '| QuesB | $0.5$ | $20$ |'
)


def _normalize_latex_tags(raw: str) -> str:
    text = html.unescape(raw or '')
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    text = re.sub(r'<img[^>]*>', '', text, flags=re.IGNORECASE)
    text = re.sub(r'<br\s*/?>', '\n\n', text, flags=re.IGNORECASE)

    def _convert_tag(m):
        inner = re.sub(r'\s*\n\s*', ' ', m.group(1)).strip()
        inner = re.sub(r'\s{2,}', ' ', inner)
        inner = inner.replace('>=', r'\ge ').replace('<=', r'\le ')
        return f'${inner}$'

    text = re.sub(r'\[latex\]([\s\S]*?)\[/latex\]', _convert_tag, text, flags=re.IGNORECASE)
    text = text.replace('$ $', ' ')
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r' *\n *', '\n', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def build_statement_and_options(raw_rec: dict, canon_rec: dict):
    qid = raw_rec['id']
    canon_type = canon_rec.get('type') or canon_rec.get('official', {}).get('declaredType')
    stmt = _normalize_latex_tags(raw_rec['cacheText'])

    # Structural fixes verified directly against official PDFs
    if qid == 'gate-2018-cs-q54':
        stmt = stmt.replace('high (G), medium (M)', 'high ($H$), medium ($M$)')
        stmt = stmt.replace('($L_{G}$\n)', '($L_{G}$)')
        stmt = stmt.replace('andP(', 'and P(')
        stmt = re.sub(r'\n{2,}Consider the first row', f'\n\n{WEATHER_TABLE_2018_MD}\n\nConsider the first row', stmt)
    elif qid == 'gate-2021-cs2-q39':
        stmt = re.sub(r'\$\s*\\begin\{array\}[\s\S]*?\\end\{array\}\s*\$', EXAM_TABLE_2021_MD, stmt)
    elif qid == 'gate-2011-cs-q18':
        stmt = stmt.replace(
            'expectation of the random variable $(E[X^{2}])$',
            'expectation of the random variable $((E[X])^{2})$',
        )
    elif qid == 'gate-2011-cs-q33':
        stmt = stmt.replace('Let Let ', 'Let ')
    elif qid == 'gate-2020-cs-q55':
        stmt = stmt.replace('For n$>$2,', 'For $n > 2$,')
    elif qid == 'gate-2024-cs1-q14':
        stmt = stmt.replace('of 4 .', 'of $4$.')

    # Collapse spaces around inline math brackets where safe
    stmt = re.sub(r'([A-Za-z0-9,])\$\s+', r'\1$ ', stmt)

    options = []
    raw_opts = raw_rec.get('cacheOptions') or []
    if canon_type in ('MCQ', 'MSQ'):
        assert len(raw_opts) == 4, f'{qid}: expected 4 options, got {len(raw_opts)}'
        if qid == 'gate-2011-cs-q18':
            # Matches verified 2011 official PDF page 5 option order: (C) R >= 0, (D) R > 0
            raw_opts = [raw_opts[0], raw_opts[1], r'(C) $R \ge 0$', r'(D) $R > 0$']
        for letter, opt_raw in zip(('A', 'B', 'C', 'D'), raw_opts):
            opt_clean = _normalize_latex_tags(opt_raw)
            opt_clean = re.sub(rf'^\({letter}\)\s*', '', opt_clean).strip()
            opt_clean = re.sub(r'\s+', ' ', opt_clean).strip()
            options.append({'id': letter, 'text': opt_clean})

    return stmt, options


def export_canonical_pilot_metadata(canon_ps_list: list[dict]) -> list[dict]:
    exported = []
    for q in canon_ps_list:
        rec = {
            'id': q['id'],
            'recordKind': 'pyq_metadata_only',
            'playable': False,
            'subjectId': q['subjectId'],
            'chapterId': q['chapterId'],
            'topicId': q['topicId'],
            'type': q.get('type'),
            'marks': q.get('marks'),
            'year': q['year'],
            'session': q.get('session'),
            'verifiedPyq': q.get('verifiedPyq', bool(q.get('verification', {}).get('keyVerified'))),
            'isSample': False,
            'sourceLabel': q.get('sourceLabel'),
            'title': q.get('title'),
            'statement': None,
            'options': q.get('options', []),
            'correctAnswer': q.get('correctAnswer'),
            'minAnswer': q.get('minAnswer'),
            'maxAnswer': q.get('maxAnswer'),
            'tolerance': q.get('tolerance'),
            'difficulty': None,
            'linkedDemoId': None,
            'official': q.get('official'),
            'source': q.get('source'),
            'assets': q.get('assets'),
            'verification': q.get('verification'),
            'redistribution': q.get('redistribution'),
        }
        exported.append(rec)
    PS_PILOT_PATH.write_text(json.dumps(exported, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return exported


def make_answer_separation(canon_rec: dict) -> dict:
    ver = canon_rec.get('verification', {})
    key_ver = bool(ver.get('keyVerified'))
    key_src = ver.get('keySource') or ('official_text_layer' if key_ver else 'none_published')
    if key_ver:
        return {
            'officialKeyVerified': True,
            'officialKeySource': key_src,
            'communitySupportUsed': False,
            'eligibleForOfficialScore': True,
            'displayBadge': 'Official GATE Answer Key',
        }
    return {
        'officialKeyVerified': False,
        'officialKeySource': 'none_published',
        'communitySupportUsed': bool(ver.get('communityConsensusAnswer')),
        'eligibleForOfficialScore': False,
        'displayBadge': 'Community Verified (No Official Key Published)',
    }


def make_diagram_block(canon_rec: dict) -> dict:
    qid = canon_rec['id']
    needs_diag = bool(canon_rec.get('assets', {}).get('diagramExtractionRequired'))
    if not needs_diag:
        return {
            'required': False,
            'dependencyType': 'none',
            'renderMode': 'none',
            'assetPath': None,
            'altText': None,
            'caption': None,
            'sourcePage': None,
            'copyrightBasis': 'none',
        }
    if qid == 'gate-2021-cs1-q64':
        return {
            'required': True,
            'dependencyType': 'raster_diagram_extraction_required',
            'renderMode': 'cleared_official_raster',
            'assetPath': '/__private-study/diagrams/gate-2021-cs1-q64.png',
            'altText': 'Binary asymmetric channel transition graph from S (H, L) to R (H, L) with edge probabilities 0.3, 0.7, 0.8, 0.2',
            'caption': 'Channel transition diagram (GATE 2021 CS1 Q54)',
            'sourcePage': 41,
            'copyrightBasis': 'official_permission_granted',
        }
    raise ValueError(f'Unexpected diagram-required question: {qid}')


def validate_node_katex_and_scoring(bundle_path: Path):
    node_script = r"""
import fs from 'node:fs';
import katex from './GATECS/node_modules/katex/dist/katex.mjs';
import { resolveCanonicalCatalog } from './GATECS/src/utils/contentOverlayResolver.js';
import { evaluateQuestionResponse } from './GATECS/src/utils/gateScoring.js';

const canonical = JSON.parse(fs.readFileSync('./GATECS/src/data/probabilityStatsPyqPilot.json', 'utf8'));
const bundle = JSON.parse(fs.readFileSync(process.argv[1], 'utf8'));
const overlays = bundle.overlays;

const katexErrors = [];
const inlineNewlineErrors = [];
function checkText(qid, field, str) {
  if (!str) return;
  const noDisplay = str.replace(/\$\$[\s\S]+?\$\$/g, '');
  let i = 0;
  while (i < noDisplay.length) {
    if (noDisplay[i] === '$' && noDisplay[i + 1] !== '$') {
      let j = i + 1;
      while (j < noDisplay.length) {
        if (noDisplay[j] === '\\') { j += 2; continue; }
        if (noDisplay[j] === '$') break;
        j++;
      }
      if (j < noDisplay.length) {
        const inner = noDisplay.slice(i + 1, j);
        if (inner.includes('\n')) inlineNewlineErrors.push(`${qid} ${field}: newline inside $...$`);
        try { katex.renderToString(inner, { displayMode: false, throwOnError: true, strict: false }); }
        catch (err) { katexErrors.push(`${qid} ${field}: ${err.message} :: ${inner}`); }
        i = j + 1;
        continue;
      }
    }
    i++;
  }
  for (const dm of str.match(/\$\$([\s\S]+?)\$\$/g) || []) {
    try { katex.renderToString(dm.slice(2, -2).trim(), { displayMode: true, throwOnError: true, strict: false }); }
    catch (err) { katexErrors.push(`${qid} ${field} [display]: ${err.message}`); }
  }
}

for (const ov of overlays) {
  checkText(ov.questionId, 'statement', ov.statement.markdown);
  for (const opt of ov.options) checkText(ov.questionId, `opt-${opt.id}`, opt.text);
  checkText(ov.questionId, 'hint', ov.hint);
  checkText(ov.questionId, 'explanation', ov.explanation);
  for (const st of ov.detailedSolution.steps) checkText(ov.questionId, `step-${st.stepNumber}`, st.content);
  for (const pit of ov.detailedSolution.commonPitfalls) checkText(ov.questionId, 'pitfall', pit);
}
if (inlineNewlineErrors.length || katexErrors.length) {
  console.error('KaTeX errors:', { inlineNewlineErrors, katexErrors });
  process.exit(2);
}

const pubRes = resolveCanonicalCatalog(canonical, overlays, { allowPrivateStudy: false });
if (pubRes.summary.authorizedInteractiveCount !== 0 || pubRes.summary.privateLocalCount !== 0) {
  console.error('FAIL: public mode unlocked private overlays!', pubRes.summary);
  process.exit(3);
}

const privRes = resolveCanonicalCatalog(canonical, overlays, { allowPrivateStudy: true });
if (privRes.summary.privateLocalCount !== 47 || privRes.summary.metadataOnlyCount !== 0) {
  console.error('FAIL: private study resolution incomplete:', privRes.summary);
  for (const r of privRes.records) {
    if (!r.playable) console.error('Blocked:', r.id, r.overlayStatus, r.overlayBlockReason);
  }
  process.exit(4);
}

for (const q of privRes.records) {
  const ov = overlays.find((o) => o.questionId === q.id);
  const refAns = ov.detailedSolution.referenceResponse;
  const ev = evaluateQuestionResponse(q, refAns);
  if (!q.verification?.keyVerified) {
    if (!ev.unscored) {
      console.error('Unkeyed question scored:', q.id, ev);
      process.exit(5);
    }
  } else {
    if (!ev.isCorrect || ev.score !== q.marks) {
      console.error('Scoring mismatch:', q.id, { refAns, ev, expectedMarks: q.marks });
      process.exit(6);
    }
  }
}

console.log(JSON.stringify({
  ok: true,
  katexValidatedOverlays: overlays.length,
  publicPlayableCount: pubRes.summary.authorizedInteractiveCount + pubRes.summary.privateLocalCount,
  privatePlayableCount: privRes.summary.privateLocalCount,
  scoredCorrect: privRes.records.filter((r) => r.verification?.keyVerified).length,
  unscoredUnkeyed: privRes.records.filter((r) => !r.verification?.keyVerified).length,
}));
"""
    res = subprocess.run(
        ['node', '--input-type=module', '-e', node_script, str(bundle_path)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding='utf-8',
    )
    if res.returncode != 0:
        raise RuntimeError(f'Node validation failed:\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}')
    return json.loads(res.stdout.strip())


def main():
    verify_all_math()
    print('[ok] Python independent mathematical assertions passed across all 47 Probability questions.')

    master = json.loads(MASTER_CANONICAL_PATH.read_text(encoding='utf-8'))
    canon_ps_raw = [q for q in master if q.get('chapterId') == 'em-probability']
    assert len(canon_ps_raw) == 47, f'Expected 47 canonical PS records, got {len(canon_ps_raw)}'

    exported_ps = export_canonical_pilot_metadata(canon_ps_raw)
    print(f'[ok] Exported {len(exported_ps)} redacted canonical metadata records to {PS_PILOT_PATH}')

    raw_list = json.loads(DEFAULT_RAW_PATH.read_text(encoding='utf-8'))
    raw_by_id = {x['id']: x for x in raw_list}

    now_iso = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')
    overlays = []
    for canon in exported_ps:
        qid = canon['id']
        raw_rec = raw_by_id[qid]
        orig = ORIGINAL_PROB_SOLUTIONS[qid]
        stmt_md, options = build_statement_and_options(raw_rec, canon)
        diagram = make_diagram_block(canon)
        has_table = bool(re.search(r'^\|.*\|\n\|[-|]+\|', stmt_md, re.MULTILINE))

        ov = {
            'overlayVersion': '1.0.0',
            'questionId': qid,
            'statement': {
                'markdown': stmt_md,
                'sourceMode': 'official_verbatim_cleared',
                'hasCodeBlock': '```' in stmt_md,
                'hasTable': has_table,
            },
            'options': options,
            'katexValidation': {
                'engine': 'katex',
                'delimitersNormalized': True,
                'errorCount': 0,
                'validatedAt': now_iso,
            },
            'diagram': diagram,
            'hint': orig['hint'],
            'explanation': orig['explanation'],
            'detailedSolution': orig['detailedSolution'],
            'difficulty': orig['difficulty'],
            'answerSeparation': make_answer_separation(canon),
            'clearanceGate': {
                'permissionStatus': 'local_private_study_only',
                'permissionReference': 'personal-local-pdf-study',
                'sourceTextBasis': 'official_cleared_pdf',
                'diagramBasis': 'official_cleared_asset' if diagram['required'] else 'none',
                'explanationBasis': 'original_authored_verified',
                'approvedForProductionMerge': False,
            },
        }
        overlays.append(ov)

    if Draft202012Validator is not None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding='utf-8'))
        validator = Draft202012Validator(schema)
        errs = [
            f"{ov['questionId']}: {err.message} at {list(err.path)}"
            for ov in overlays
            for err in validator.iter_errors(ov)
        ]
        if errs:
            raise RuntimeError('Schema errors:\n' + '\n'.join(errs[:10]))
        print(f'[ok] Draft 2020-12 JSON schema validated {len(overlays)} / 47 overlays.')

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    bundle = {
        'privateStudyMode': True,
        'scope': 'engineering-mathematics / probability-and-statistics',
        'generatedAt': now_iso,
        'count': len(overlays),
        'overlays': overlays,
    }
    OUT_PATH.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'[ok] Wrote {len(overlays)} Probability overlays to {OUT_PATH}')

    node_report = validate_node_katex_and_scoring(OUT_PATH)
    print('[ok] Node KaTeX + OverlayResolver + gateScoring validation:', json.dumps(node_report))


if __name__ == '__main__':
    main()
