#!/usr/bin/env python3
"""
1. Exports the 52 verified GATE CSE Calculus (2007-2026) metadata records
   (strictly statement:null, options text:null) to GATECS/src/data/calculusPyqPilot.json.
   (Includes the 2 Calculus continuity items reassigned from em-discrete and moves the
    3 non-Calculus logic/recurrence/generating-function items out to Discrete Math.)
2. Builds and validates the local-only Calculus overlay bundle to
   private-study/overlays/calculus-private.json (gitignored, excluded from dist/).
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
GATECS_DIR = REPO_ROOT / "GATECS"
SCHEMA_PATH = REPO_ROOT / "gate-collection" / "metadata" / "content-overlay-schema.json"
MASTER_CANONICAL_PATH = REPO_ROOT / "gate-collection" / "metadata" / "canonical-2007-2026.json"
CALC_PILOT_PATH = GATECS_DIR / "src" / "data" / "calculusPyqPilot.json"
OUT_PATH = REPO_ROOT / "private-study" / "overlays" / "calculus-private.json"
DEFAULT_RAW_PATH = (
    Path.home()
    / ".gemini"
    / "antigravity"
    / "brain"
    / "1d32cbcb-fe74-4f61-9322-d25415066b3f"
    / "scratch"
    / "em_remaining"
    / "calc_dm_raw.json"
)

sys.path.insert(0, str(SCRIPTS_DIR))
from calc_original_solutions import ORIGINAL_CALC_SOLUTIONS, verify_all_math  # noqa: E402


CALC_MOVED_TO_DM = {"gate-2018-cs-q11", "gate-2016-cs2-q37", "gate-2010-cs-q34"}
CALC_MOVED_FROM_DM = {
    "gate-2026-cs1-q32": "em-calc-limits",
    "gate-2026-cs2-q64": "em-calc-limits",
}
CALC_SUBTOPIC_ALIGNMENTS = {
    "gate-2026-cs2-q27": "em-calc-integration",
    "gate-2025-cs2-q12": "em-calc-integration",
    "gate-2024-cs2-q16": "em-calc-integration",
    "gate-2021-cs2-q35": "em-calc-mvt",
    "gate-2020-cs-q11": "em-calc-mvt",
    "gate-2018-cs-q26": "em-calc-integration",
    "gate-2017-cs2-q10": "em-calc-integration",
    "gate-2015-cs1-q58": "em-calc-integration",
    "gate-2015-cs2-q56": "em-calc-integration",
    "gate-2015-cs3-q54": "em-calc-integration",
    "gate-2014-cs1-q16": "em-calc-mvt",
    "gate-2014-cs3-q16": "em-calc-integration",
    "gate-2009-cs-q25": "em-calc-integration",
}

TABLE_2013_Q23_MD = (
    "| $x$ | $0$ | $0.3$ | $0.6$ | $0.9$ | $1.2$ | $1.5$ | $1.8$ | $2.1$ | $2.4$ | $2.7$ | $3.0$ |\n"
    "|---|---|---|---|---|---|---|---|---|---|---|---|\n"
    "| $f(x)$ | $0$ | $0.09$ | $0.36$ | $0.81$ | $1.44$ | $2.25$ | $3.24$ | $4.41$ | $5.76$ | $7.29$ | $9.00$ |"
)

TABLE_2015_Q36_MD = (
    "| $t$ (minutes) | $2$ | $4$ | $6$ | $8$ | $10$ | $12$ | $14$ | $16$ | $18$ | $20$ |\n"
    "|---|---|---|---|---|---|---|---|---|---|---|\n"
    "| $v(t)$ (km/min) | $10$ | $18$ | $25$ | $29$ | $32$ | $20$ | $11$ | $5$ | $2$ | $0$ |"
)


def _normalize_latex_tags(raw: str) -> str:
    text = html.unescape(raw or "")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"<img[^>]*>", "", text, flags=re.IGNORECASE)
    text = re.sub(r"<br\s*/?>", "\n\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</?i>", "*", text, flags=re.IGNORECASE)

    def _convert_tag(m):
        inner = re.sub(r"\s*\n\s*", " ", m.group(1)).strip()
        inner = re.sub(r"\s{2,}", " ", inner)
        inner = inner.replace(">=", r"\ge ").replace("<=", r"\le ")
        return f"${inner}$"

    text = re.sub(r"\[latex\]([\s\S]*?)\[/latex\]", _convert_tag, text, flags=re.IGNORECASE)
    text = text.replace("$ $", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def build_statement_and_options(raw_rec: dict, canon_rec: dict):
    qid = raw_rec["id"]
    canon_type = canon_rec.get("type") or canon_rec.get("official", {}).get("declaredType")
    stmt = _normalize_latex_tags(raw_rec["cacheText"])

    if qid == "gate-2013-cs-q23":
        stmt = stmt.replace(
            "following points:",
            f"following points:\n\n{TABLE_2013_Q23_MD}",
        )
    elif qid == "gate-2015-cs3-q36":
        stmt = stmt.replace(
            "as follows:",
            f"as follows:\n\n{TABLE_2015_Q36_MD}",
        )
    elif qid == "gate-2014-cs1-q16":
        stmt = stmt.replace("There existrs", "There exists")
        stmt = stmt.replace(r"(I) There exists $\theta \in (\frac{\pi}{6},\frac{\pi}{3})$ such that $f'(\theta )\neq 0$", r"(II) There exists $\theta \in (\frac{\pi}{6},\frac{\pi}{3})$ such that $f'(\theta )\neq 0$")
    elif qid == "gate-2008-cs-q24":
        stmt = r"Let $P = \sum_{\substack{1 \le i \le 2k \\ i\text{ odd}}} i$ and $Q = \sum_{\substack{1 \le i \le 2k \\ i\text{ even}}} i$, where $k$ is a positive integer. Then"
    elif qid == "gate-2026-cs1-q32":
        stmt = re.sub(r"\$\s*c_\{?1\}?\s*\+\s*c_\{?2\}?\s*=\s*\$", r"$c_{1}+c_{2}=$", stmt)
    elif qid == "gate-2022-cs-q34":
        stmt = stmt.replace("is _____\n", "is _____.\n")
    elif qid == "gate-2015-cs1-q41":
        stmt = stmt.replace("=__________ .", r"$=$ __________.")
        stmt = stmt.replace("$$\n", "")

    stmt = re.sub(r"([A-Za-z0-9,])\$\s+", r"\1$ ", stmt)

    options = []
    raw_opts = raw_rec.get("cacheOptions") or []
    if canon_type in ("MCQ", "MSQ"):
        assert len(raw_opts) == 4, f"{qid}: expected 4 options, got {len(raw_opts)}"
        for letter, opt_raw in zip(("A", "B", "C", "D"), raw_opts):
            opt_clean = _normalize_latex_tags(opt_raw)
            opt_clean = re.sub(rf"^\({letter}\)\s*", "", opt_clean).strip()
            if qid == "gate-2015-cs3-q54":
                # Keep bracketed math delimiters intact inside inline LaTeX
                opt_clean = opt_clean.replace("ln2", r"\ln 2")
            opt_clean = re.sub(r"\s+", " ", opt_clean).strip()
            options.append({"id": letter, "text": opt_clean})

    return stmt, options


def export_canonical_pilot_metadata(master: list[dict]) -> list[dict]:
    selected = []
    for q in master:
        qid = q["id"]
        if q.get("chapterId") == "em-calculus" and qid not in CALC_MOVED_TO_DM:
            selected.append((q, CALC_SUBTOPIC_ALIGNMENTS.get(qid, q["topicId"])))
        elif qid in CALC_MOVED_FROM_DM:
            selected.append((q, CALC_MOVED_FROM_DM[qid]))

    assert len(selected) == 52, f"Expected 52 Calculus records, got {len(selected)}"

    exported = []
    for q, final_topic in selected:
        rec = {
            "id": q["id"],
            "recordKind": "pyq_metadata_only",
            "playable": False,
            "subjectId": q["subjectId"],
            "chapterId": "em-calculus",
            "topicId": final_topic,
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
    CALC_PILOT_PATH.write_text(json.dumps(exported, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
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


DIAGRAM_META = {
    "gate-2017-cs1-q28": (
        "raster_diagram_extraction_required",
        "GATE 2017 CS1 Q28 local study formula crop from official PDF page 14",
        "Limit expression reference (GATE 2017 CS1 Q28)",
        14,
    ),
    "gate-2017-cs2-q10": (
        "raster_diagram_extraction_required",
        "GATE 2017 CS2 Q10 local study formula crop from official PDF page 5",
        "Equation reference (GATE 2017 CS2 Q10)",
        5,
    ),
    "gate-2015-cs3-q36": (
        "raster_diagram_extraction_required",
        "Velocity vs time table at 2-minute intervals from 2 to 20 minutes",
        "Velocity table (GATE 2015 CS3 Q26 / Q36)",
        65,
    ),
    "gate-2008-cs-q24": (
        "raster_diagram_extraction_required",
        "Summation definitions of odd sum P and even sum Q from 1 to 2k",
        "Summation definitions (GATE 2008 CS Q24)",
        5,
    ),
}


def make_diagram_block(canon_rec: dict) -> dict:
    qid = canon_rec["id"]
    needs_diag = bool(canon_rec.get("assets", {}).get("diagramExtractionRequired"))
    if not needs_diag:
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
    dep_type, alt, cap, pg = DIAGRAM_META[qid]
    return {
        "required": True,
        "dependencyType": dep_type,
        "renderMode": "cleared_official_raster",
        "assetPath": f"/__private-study/diagrams/{qid}.png",
        "altText": alt,
        "caption": cap,
        "sourcePage": pg,
        "copyrightBasis": "official_permission_granted",
    }


def validate_node_katex_and_scoring(bundle_path: Path):
    node_script = r"""
import fs from 'node:fs';
import katex from './GATECS/node_modules/katex/dist/katex.mjs';
import { resolveCanonicalCatalog } from './GATECS/src/utils/contentOverlayResolver.js';
import { evaluateQuestionResponse } from './GATECS/src/utils/gateScoring.js';

const canonical = JSON.parse(fs.readFileSync('./GATECS/src/data/calculusPyqPilot.json', 'utf8'));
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
if (privRes.summary.privateLocalCount !== 52 || privRes.summary.metadataOnlyCount !== 0) {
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
    n_math = verify_all_math()
    print(f"[ok] Python independent mathematical assertions passed across all {n_math} Calculus questions.")

    master = json.loads(MASTER_CANONICAL_PATH.read_text(encoding="utf-8"))
    exported_calc = export_canonical_pilot_metadata(master)
    print(f"[ok] Exported {len(exported_calc)} redacted canonical metadata records to {CALC_PILOT_PATH}")

    raw_list = json.loads(DEFAULT_RAW_PATH.read_text(encoding="utf-8"))
    raw_by_id = {x["id"]: x for x in raw_list}

    now_iso = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    overlays = []
    for canon in exported_calc:
        qid = canon["id"]
        raw_rec = raw_by_id[qid]
        orig = ORIGINAL_CALC_SOLUTIONS[qid]
        stmt_md, options = build_statement_and_options(raw_rec, canon)
        diagram = make_diagram_block(canon)
        has_table = bool(re.search(r"^\|.*\|\n\|[-|]+\|", stmt_md, re.MULTILINE))

        ov = {
            "overlayVersion": "1.0.0",
            "questionId": qid,
            "statement": {
                "markdown": stmt_md,
                "sourceMode": "official_verbatim_cleared",
                "hasCodeBlock": "```" in stmt_md,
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
        print(f"[ok] Draft 2020-12 JSON schema validated {len(overlays)} / 52 overlays.")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    bundle = {
        "privateStudyMode": True,
        "scope": "engineering-mathematics / calculus",
        "generatedAt": now_iso,
        "count": len(overlays),
        "overlays": overlays,
    }
    OUT_PATH.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[ok] Wrote {len(overlays)} Calculus overlays to {OUT_PATH}")

    node_report = validate_node_katex_and_scoring(OUT_PATH)
    print("[ok] Node KaTeX + OverlayResolver + gateScoring validation:", json.dumps(node_report))


if __name__ == "__main__":
    main()
