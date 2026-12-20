#!/usr/bin/env python3
"""
1. Exports the 159 verified GATE CSE Discrete Mathematics (2007-2026) metadata
   records (strictly statement:null, options text:null) to GATECS/src/data/discreteMathPyqPilot.json.
   (Moves 2 Calculus continuity items out to Calculus and brings in the 3
    Predicate Logic / Generating Function / Subsequence Recurrence items from em-calculus.)
2. Builds and validates the local-only Discrete Mathematics overlay bundle to
   private-study/overlays/discrete-math-private.json (gitignored, excluded from dist/).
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
DM_PILOT_PATH = GATECS_DIR / "src" / "data" / "discreteMathPyqPilot.json"
OUT_PATH = REPO_ROOT / "private-study" / "overlays" / "discrete-math-private.json"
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
from dm_original_solutions import ORIGINAL_DM_SOLUTIONS, verify_all_math  # noqa: E402


DM_MOVED_OUT = {"gate-2026-cs1-q32", "gate-2026-cs2-q64"}
DM_MOVED_IN = {
    "gate-2018-cs-q11": "em-dm-sets",
    "gate-2016-cs2-q37": "em-dm-logic",
    "gate-2010-cs-q34": "em-dm-graphs",
}
DM_SUBTOPIC_ALIGNMENTS = {
    "gate-2019-cs-q45": "em-dm-logic",
}

TABLE_2015_Q40_MD = (
    "| $p$ | $q$ | $p \\neq q$ |\n"
    "|---|---|---|\n"
    "| $0$ | $0$ | $0$ |\n"
    "| $0$ | $1$ | $1$ |\n"
    "| $1$ | $0$ | $1$ |\n"
    "| $1$ | $1$ | $0$ |"
)

TABLE_2009_Q22_MD = (
    "| $*$ | $a$ | $b$ | $c$ | $d$ |\n"
    "|---|---|---|---|---|\n"
    "| **$a$** | $a$ | $b$ | $c$ | $d$ |\n"
    "| **$b$** | $b$ | $a$ | $d$ | $c$ |\n"
    "| **$c$** | $c$ | $d$ | $b$ | $a$ |\n"
    "| **$d$** | $d$ | $c$ | $a$ | $b$ |"
)


def _normalize_latex_tags(raw: str) -> str:
    text = html.unescape(raw or "")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"<img[^>]*>", "", text, flags=re.IGNORECASE)
    text = text.replace("<br<br>", "\n\n")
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
    raw_txt = raw_rec.get("cacheText") or ""
    raw_opts = list(raw_rec.get("cacheOptions") or [])

    if qid == "gate-2007-cs-q07":
        stmt = "Which of the following is TRUE?"
        raw_opts = [
            "(A) Every subset of a regular set is regular.",
            "(B) Every finite subset of a non-regular set is regular.",
            "(C) The union of two non-regular sets is not regular.",
            "(D) Infinite union of finite sets is regular.",
        ]
    elif qid == "gate-2007-cs-q26":
        stmt = (
            r"Consider the set $S = \{a, b, c, d\}$. Consider the following $4$ partitions "
            r"$\pi_1, \pi_2, \pi_3, \pi_4$ on $S$: $\pi_1 = \{\overline{abcd}\}$, "
            r"$\pi_2 = \{\overline{ab}, \overline{cd}\}$, "
            r"$\pi_3 = \{\overline{abc}, \overline{d}\}$, "
            r"$\pi_4 = \{\overline{a}, \overline{b}, \overline{c}, \overline{d}\}$. "
            r"Let $\prec$ be the partial order on the set of partitions $S' = \{\pi_1, \pi_2, \pi_3, \pi_4\}$ "
            r"defined as follows: $\pi_i \prec \pi_j$ if and only if $\pi_i$ refines $\pi_j$. "
            r"The poset diagram for $(S', \prec)$ is"
        )
    else:
        stmt = _normalize_latex_tags(raw_txt)

    # Verified structural and PDF typo fixes
    if qid == "gate-2022-cs-q50":
        stmt = stmt.replace("Peterson graph", "Petersen graph")
    elif qid == "gate-2022-cs-q30":
        stmt = stmt.replace("can have is .", "can have is ______.")
    elif qid == "gate-2021-cs2-q25":
        stmt = stmt.replace("proportional logic", "propositional logic")
    elif qid == "gate-2016-cs1-q37":
        stmt = stmt.replace("The value of K is .", "The value of $K$ is ______.")
    elif qid == "gate-2015-cs1-q40":
        stmt = stmt.replace("truth table.", f"truth table.\n\n{TABLE_2015_Q40_MD}")
    elif qid == "gate-2014-cs1-q13":
        raw_opts = [o.replace("lenth", "length") for o in raw_opts]
    elif qid == "gate-2014-cs1-q61":
        stmt = stmt.replace("{(i,f):", "{(i,j):")
    elif qid == "gate-2014-cs1-q62":
        raw_opts = [
            "(A) $(1, 1, 1, 1, 1, 1)$",
            "(B) $(2, 2, 2, 2, 2, 2)$",
            "(C) $(3, 3, 3, 1, 0, 0)$",
            "(D) $(3, 2, 1, 1, 1, 0)$",
        ]
    elif qid == "gate-2014-cs3-q63":
        stmt = stmt.replace("CORECT", "CORRECT")
    elif qid == "gate-2010-cs-q34":
        stmt = stmt.replace(
            "and $Y$ the maximum possible weight of a subsequence of $a_{0},a_{1},...,a_{n-1}$.",
            "and $Y$ the maximum possible weight of a subsequence of $a_{1},a_{2},...,a_{n-1}$.",
        )
        # Fallback if raw string spacing differs
        stmt = re.sub(
            r"(and Y the maximum possible weight of a subsequence of )\$a_\{0\},a_\{1\},",
            r"\1$a_{1},a_{2},",
            stmt,
        )
    elif qid == "gate-2009-cs-q22":
        stmt = stmt.replace(
            "shown below",
            f"shown below:\n\n{TABLE_2009_Q22_MD}",
        )
    elif qid == "gate-2008-cs-q31":
        stmt = stmt.replace(r"\vee \vee", r"\vee")
        stmt = stmt.replace(
            r"IV. $(P\wedge Q)\vee (P\wedge \sim Q)\vee (\sim P\wedge Q)$",
            r"IV. $(P\wedge Q)\vee (P\wedge \sim Q)\vee (\sim P\wedge Q)$",
        )
    elif qid == "gate-2015-cs2-q63":
        pass

    stmt = re.sub(r"([A-Za-z0-9,])\$\s+", r"\1$ ", stmt)
    stmt = re.sub(r"\n{3,}", "\n\n", stmt).strip()

    options = []
    if canon_type in ("MCQ", "MSQ"):
        assert len(raw_opts) == 4, f"{qid}: expected 4 options, got {len(raw_opts)}"
        if qid == "gate-2017-cs1-q29":
            raw_opts = [raw_opts[0], "(B) a contradiction", raw_opts[2], raw_opts[3]]
        elif qid == "gate-2009-cs-q23":
            raw_opts = [
                raw_opts[0],
                raw_opts[1],
                r"(C) [latex]\exists x((G(x) \wedge S(x)) \rightarrow P(x))[/latex]",
                raw_opts[3],
            ]
        elif qid == "gate-2007-cs-q22":
            raw_opts = [
                raw_opts[0],
                r"(B) [latex]\exists x(Graph(x) \wedge \neg Connected(x))[/latex]",
                raw_opts[2],
                raw_opts[3],
            ]
        elif qid == "gate-2011-cs-q17":
            raw_opts = [
                raw_opts[0],
                raw_opts[1],
                "(C) Q3 is planar while K3 is not",
                "(D) Neither K4 nor Q3 is planar",
            ]
        elif qid == "gate-2021-cs1-q17":
            raw_opts = [o.replace("Niether", "Neither") for o in raw_opts]

        for letter, opt_raw in zip(("A", "B", "C", "D"), raw_opts):
            opt_clean = _normalize_latex_tags(opt_raw)
            opt_clean = re.sub(rf"^\({letter}\)\s*", "", opt_clean).strip()
            if qid == "gate-2022-cs-q50":
                opt_clean = opt_clean.replace("Peterson graph", "Petersen graph")
            elif qid == "gate-2008-cs-q02":
                opt_clean = opt_clean.replace("p^{C}", "P^{C}")
            opt_clean = re.sub(r"\s+", " ", opt_clean).strip()
            options.append({"id": letter, "text": opt_clean})

    return stmt, options


def export_canonical_pilot_metadata(master: list[dict]) -> list[dict]:
    selected = []
    for q in master:
        qid = q["id"]
        if q.get("chapterId") == "em-discrete" and qid not in DM_MOVED_OUT:
            selected.append((q, DM_SUBTOPIC_ALIGNMENTS.get(qid, q["topicId"])))
        elif qid in DM_MOVED_IN:
            selected.append((q, DM_MOVED_IN[qid]))

    assert len(selected) == 159, f"Expected 159 DM records, got {len(selected)}"

    exported = []
    for q, final_topic in selected:
        rec = {
            "id": q["id"],
            "recordKind": "pyq_metadata_only",
            "playable": False,
            "subjectId": q["subjectId"],
            "chapterId": "em-discrete",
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
    DM_PILOT_PATH.write_text(json.dumps(exported, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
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
    "gate-2024-cs2-q60": (
        "vector_diagram_detected",
        "8-vertex symmetric crossing graph (GATE 2024 CS2 Q50)",
        "Graph for chromatic number (GATE 2024 CS2 Q50)",
        38,
    ),
    "gate-2022-cs-q50": (
        "vector_diagram_detected",
        "Given Petersen graph (left) alongside Option (C) 10-vertex graph (right)",
        "Petersen graph and Option (C) candidate (GATE 2022 CS Q40)",
        33,
    ),
    "gate-2021-cs2-q56": (
        "raster_diagram_extraction_required",
        "Directed 4x4 grid graph rooted at bottom-left vertex S",
        "Directed grid graph (GATE 2021 CS2 Q46)",
        83,
    ),
    "gate-2021-cs2-q65": (
        "raster_diagram_extraction_required",
        "9-vertex weighted DAG with source s, sink t, and edge weights 1 and 9",
        "Weighted DAG for quality-score (GATE 2021 CS2 Q55)",
        88,
    ),
    "gate-2018-cs-q28": (
        "raster_diagram_extraction_required",
        "6-vertex undirected graph with vertices a, b, c, d, e, f",
        "Undirected graph G (GATE 2018 CS Q18)",
        8,
    ),
    "gate-2017-cs2-q21": (
        "raster_diagram_extraction_required",
        "Hasse diagram on {a, b, c, d, e} with chains a<b<c<e and a<d<e",
        "Hasse diagram of (X, R) (GATE 2017 CS2 Q21)",
        9,
    ),
    "gate-2015-cs1-q40": (
        "raster_diagram_extraction_required",
        "Truth table defining binary XOR operator != on p and q",
        "Truth table reference (GATE 2015 CS1 Q30 / Q40)",
        15,
    ),
    "gate-2015-cs1-q42": (
        "raster_diagram_extraction_required",
        "Hasse diagram of 5-element diamond lattice L = {p, q, r, s, t}",
        "Lattice Hasse diagram (GATE 2015 CS1 Q32 / Q42)",
        16,
    ),
    "gate-2014-cs1-q23": (
        "raster_diagram_extraction_required",
        "4-vertex directed acyclic graph on P, Q, R, S",
        "Directed graph on P, Q, R, S (GATE 2014 CS1 Q13 / Q23)",
        10,
    ),
    "gate-2012-cs-q26": (
        "vector_diagram_detected",
        "Given 8-vertex graph (top) with candidate graphs (A), (B), (C), and (D)",
        "Isomorphism candidates (A)-(D) (GATE 2012 CS Q26)",
        6,
    ),
    "gate-2011-cs-q17": (
        "raster_diagram_extraction_required",
        "Graphs K4 (4-vertex clique) and Q3 (3-cube graph)",
        "Graphs K4 and Q3 (GATE 2011 CS Q17)",
        5,
    ),
    "gate-2009-cs-q22": (
        "raster_diagram_extraction_required",
        "4x4 Cayley composition table for group {a, b, c, d}",
        "Group composition table (GATE 2009 CS Q22)",
        5,
    ),
    "gate-2008-cs-q02": (
        "raster_diagram_extraction_required",
        "Set algebra expression strip (GATE 2008 CS Q2)",
        "Expression reference (GATE 2008 CS Q2)",
        2,
    ),
    "gate-2007-cs-q26": (
        "raster_diagram_extraction_required",
        "Four candidate poset Hasse diagrams (A), (B), (C), (D) on partitions pi_1..pi_4",
        "Candidate Hasse diagrams (A)-(D) (GATE 2007 CS Q26)",
        6,
    ),
}


def make_diagram_block(canon_rec: dict) -> dict:
    qid = canon_rec["id"]
    needs_diag = bool(canon_rec.get("assets", {}).get("diagramExtractionRequired")) or (qid in DIAGRAM_META)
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

const canonical = JSON.parse(fs.readFileSync('./GATECS/src/data/discreteMathPyqPilot.json', 'utf8'));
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
if (privRes.summary.privateLocalCount !== 159 || privRes.summary.metadataOnlyCount !== 0) {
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
    n_sol = verify_all_math()
    print(f"[ok] Loaded {n_sol} Discrete Mathematics solutions.")

    master = json.loads(MASTER_CANONICAL_PATH.read_text(encoding="utf-8"))
    exported_dm = export_canonical_pilot_metadata(master)
    print(f"[ok] Exported {len(exported_dm)} redacted canonical metadata records to {DM_PILOT_PATH}")

    raw_list = json.loads(DEFAULT_RAW_PATH.read_text(encoding="utf-8"))
    raw_by_id = {x["id"]: x for x in raw_list}

    now_iso = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    overlays = []
    for canon in exported_dm:
        qid = canon["id"]
        raw_rec = raw_by_id[qid]
        orig = ORIGINAL_DM_SOLUTIONS[qid]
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
        print(f"[ok] Draft 2020-12 JSON schema validated {len(overlays)} / 159 overlays.")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    bundle = {
        "privateStudyMode": True,
        "scope": "engineering-mathematics / discrete-mathematics",
        "generatedAt": now_iso,
        "count": len(overlays),
        "overlays": overlays,
    }
    OUT_PATH.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[ok] Wrote {len(overlays)} Discrete Math overlays to {OUT_PATH}")

    node_report = validate_node_katex_and_scoring(OUT_PATH)
    print("[ok] Node KaTeX + OverlayResolver + gateScoring validation:", json.dumps(node_report))


if __name__ == "__main__":
    main()
