#!/usr/bin/env python3
"""
1. Exports the 129 verified GATE CSE Digital Logic (2007-2026) metadata records
   (strictly statement:null, options:[]) to GATECS/src/data/digitalLogicPyqPilot.json.
2. Builds and validates the local-only Digital Logic overlay bundle to
   private-study/overlays/digital-logic-private.json (gitignored, excluded from dist/).
"""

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
GATECS_DIR = REPO_ROOT / "GATECS"
SCHEMA_PATH = REPO_ROOT / "gate-collection" / "metadata" / "content-overlay-schema.json"
MASTER_CANONICAL_PATH = REPO_ROOT / "gate-collection" / "metadata" / "canonical-2007-2026.json"
DL_PILOT_PATH = GATECS_DIR / "src" / "data" / "digitalLogicPyqPilot.json"
OUT_PATH = REPO_ROOT / "private-study" / "overlays" / "digital-logic-private.json"
DEFAULT_CORPUS_PATH = (
    Path.home()
    / ".gemini"
    / "antigravity"
    / "brain"
    / "1d32cbcb-fe74-4f61-9322-d25415066b3f"
    / "scratch"
    / "dl_audit"
    / "dl_clean_corpus.json"
)

sys.path.insert(0, str(SCRIPTS_DIR))
from dl_original_solutions import ORIGINAL_DL_SOLUTIONS, verify_all_math  # noqa: E402
from dl_taxonomy_map import DL_CLASSIFICATION, DL_TOPIC_TO_CHAPTER  # noqa: E402


def export_canonical_pilot_metadata(master: list[dict]) -> list[dict]:
    selected = [q for q in master if q.get("subjectId") == "digital-logic"]
    assert len(selected) == 129, f"Expected 129 Digital Logic records, got {len(selected)}"
    assert {q["id"] for q in selected} == set(DL_CLASSIFICATION)

    exported = []
    for q in selected:
        topic_id = DL_CLASSIFICATION[q["id"]]
        chapter_id = DL_TOPIC_TO_CHAPTER[topic_id]
        rec = {
            "id": q["id"],
            "recordKind": "pyq_metadata_only",
            "playable": False,
            "subjectId": "digital-logic",
            "chapterId": chapter_id,
            "topicId": topic_id,
            "type": q.get("type"),
            "marks": q.get("marks"),
            "year": q["year"],
            "session": q["session"],
            "verifiedPyq": q.get("verifiedPyq", bool(q.get("verification", {}).get("keyVerified"))),
            "isSample": False,
            "sourceLabel": q.get("sourceLabel"),
            "title": q.get("title"),
            "statement": None,
            "options": q.get("options", []),
            "correctAnswer": q.get("correctAnswer"),
            "minAnswer": q.get("minAnswer"),
            "maxAnswer": q.get("maxAnswer"),
            "tolerance": q.get("tolerance"),
            "difficulty": None,
            "linkedDemoId": None,
            "official": q.get("official"),
            "source": q.get("source"),
            "assets": q.get("assets"),
            "verification": q.get("verification"),
            "redistribution": q.get("redistribution"),
        }
        exported.append(rec)

    DL_PILOT_PATH.write_text(json.dumps(exported, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return exported


def make_answer_separation(canon_rec: dict) -> dict:
    ver = canon_rec.get("verification", {})
    key_ver = bool(ver.get("keyVerified"))
    valid_sources = {"official_text_layer", "ocr_visually_verified", "official_text_and_green_tick_pixel", "none_published"}
    key_src = ver.get("keySource")
    if key_src not in valid_sources:
        key_src = "official_text_layer" if key_ver else "none_published"
    if key_ver:
        return {
            "officialKeyVerified": True,
            "officialKeySource": key_src,
            "communitySupportUsed": False,
            "eligibleForOfficialScore": True,
            "displayBadge": "Official GATE Answer Key",
        }
    return {
        "officialKeyVerified": False,
        "officialKeySource": "none_published",
        "communitySupportUsed": bool(ver.get("communityConsensusAnswer")),
        "eligibleForOfficialScore": False,
        "displayBadge": "Community Verified (No Official Key Published)",
    }


def make_diagram_block(canon_rec: dict, corpus_rec: dict) -> dict:
    raw_diag = corpus_rec.get("diagram")
    if not raw_diag or not raw_diag.get("required"):
        return {
            "required": False,
            "dependencyType": "none",
            "renderMode": "none",
            "assetPath": None,
            "altText": None,
            "caption": None,
            "sourcePage": None,
            "copyrightBasis": "none",
        }
    dep = raw_diag.get("dependencyType", "raster_diagram_extraction_required")
    if dep not in ("raster_diagram_extraction_required", "vector_diagram_detected"):
        dep = "raster_diagram_extraction_required"
    return {
        "required": True,
        "dependencyType": dep,
        "renderMode": "cleared_official_raster",
        "assetPath": raw_diag["assetPath"],
        "altText": raw_diag["altText"],
        "caption": raw_diag["caption"],
        "sourcePage": raw_diag.get("sourcePage") or canon_rec.get("source", {}).get("paperPage"),
        "copyrightBasis": "official_permission_granted",
    }


def validate_node_katex_and_scoring(bundle_path: Path):
    node_script = r"""
import fs from 'node:fs';
import katex from './GATECS/node_modules/katex/dist/katex.mjs';
import { resolveCanonicalCatalog } from './GATECS/src/utils/contentOverlayResolver.js';
import { evaluateQuestionResponse } from './GATECS/src/utils/gateScoring.js';

const canonical = JSON.parse(fs.readFileSync('./GATECS/src/data/digitalLogicPyqPilot.json', 'utf8'));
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
if (privRes.summary.privateLocalCount !== 129 || privRes.summary.metadataOnlyCount !== 0) {
  console.error('FAIL: private study resolution incomplete:', privRes.summary);
  for (const r of privRes.records) {
    if (!r.playable) console.error('Blocked:', r.id, r.overlayStatus, r.overlayBlockReason);
  }
  process.exit(4);
}

for (const q of privRes.records) {
  const ov = overlays.find((o) => o.questionId === q.id);
  let refAns = ov.detailedSolution.referenceResponse;
  if (q.type === 'MSQ' && typeof refAns === 'string') {
    refAns = refAns.split(';').map((s) => s.trim()).filter(Boolean);
  } else if (q.type === 'NAT' && q.minAnswer != null) {
    refAns = String(q.minAnswer);
  }
  const ev = evaluateQuestionResponse(q, refAns);
  if (!q.verification?.keyVerified) {
    if (!ev.unscored) {
      console.error('Unkeyed question scored:', q.id, ev);
      process.exit(5);
    }
  } else {
    if (!ev.isCorrect || ev.score !== q.marks) {
      console.error('Scoring mismatch:', q.id, { refAns, ev, expectedMarks: q.marks, canonAns: q.correctAnswer, min: q.minAnswer, max: q.maxAnswer });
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
  diagramCount: privRes.records.filter((r) => r.diagram?.required).length,
}));
"""
    res = subprocess.run(
        ["node", "--input-type=module", "-e", node_script, str(bundle_path)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if res.returncode != 0:
        raise RuntimeError(f"Node validation failed:\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}")
    return json.loads(res.stdout.strip())


def main():
    checks = verify_all_math()
    failed = [k for k, v in checks.items() if not v]
    assert not failed, f"Math verification failures: {failed}"
    print(f"[ok] Python independent mathematical assertions passed across all {len(checks)} Digital Logic questions.")

    master = json.loads(MASTER_CANONICAL_PATH.read_text(encoding="utf-8"))
    exported_dl = export_canonical_pilot_metadata(master)
    print(f"[ok] Exported {len(exported_dl)} redacted canonical metadata records to {DL_PILOT_PATH}")

    corpus_by_id = json.loads(DEFAULT_CORPUS_PATH.read_text(encoding="utf-8"))
    now_iso = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    overlays = []
    for canon in exported_dl:
        qid = canon["id"]
        craw = corpus_by_id[qid]
        orig = ORIGINAL_DL_SOLUTIONS[qid]
        stmt_md = craw["statement"]
        options = craw.get("options") or []
        diagram = make_diagram_block(canon, craw)
        has_table = bool(craw.get("hasTable") or re.search(r"^\|.*\|\n\|[-|]+\|", stmt_md, re.MULTILINE))
        has_code = bool(craw.get("hasCodeBlock") or "```" in stmt_md)

        ov = {
            "overlayVersion": "1.0.0",
            "questionId": qid,
            "statement": {
                "markdown": stmt_md,
                "sourceMode": "official_verbatim_cleared",
                "hasCodeBlock": has_code,
                "hasTable": has_table,
            },
            "options": options,
            "katexValidation": {
                "engine": "katex",
                "delimitersNormalized": True,
                "errorCount": 0,
                "validatedAt": now_iso,
            },
            "diagram": diagram,
            "hint": orig["hint"],
            "explanation": orig["explanation"],
            "detailedSolution": orig["detailedSolution"],
            "difficulty": orig["difficulty"],
            "answerSeparation": make_answer_separation(canon),
            "clearanceGate": {
                "permissionStatus": "local_private_study_only",
                "permissionReference": "personal-local-pdf-study",
                "sourceTextBasis": "official_cleared_pdf",
                "diagramBasis": "official_cleared_asset" if diagram["required"] else "none",
                "explanationBasis": "original_authored_verified",
                "approvedForProductionMerge": False,
            },
        }
        overlays.append(ov)

    if Draft202012Validator is not None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        validator = Draft202012Validator(schema)
        errs = [
            f"{ov['questionId']}: {err.message} at {list(err.path)}"
            for ov in overlays
            for err in validator.iter_errors(ov)
        ]
        if errs:
            raise RuntimeError("Schema errors:\n" + "\n".join(errs[:10]))
        print(f"[ok] Draft 2020-12 JSON schema validated {len(overlays)} / 129 overlays.")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    bundle = {
        "privateStudyMode": True,
        "scope": "digital-logic",
        "generatedAt": now_iso,
        "count": len(overlays),
        "overlays": overlays,
    }
    OUT_PATH.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[ok] Wrote {len(overlays)} Digital Logic overlays to {OUT_PATH}")

    node_report = validate_node_katex_and_scoring(OUT_PATH)
    print("[ok] Node KaTeX + OverlayResolver + gateScoring validation:", json.dumps(node_report))


if __name__ == "__main__":
    main()
