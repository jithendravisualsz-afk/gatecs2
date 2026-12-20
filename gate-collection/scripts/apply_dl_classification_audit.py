#!/usr/bin/env python3
"""
Applies verified Digital Logic classification audit updates to canonical-2007-2026.json
and emits a detailed before-and-after classification change manifest.
"""

import json
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS_DIR.parent.parent
CANONICAL_PATH = REPO_ROOT / "gate-collection" / "metadata" / "canonical-2007-2026.json"
MANIFEST_PATH = (
    Path.home()
    / ".gemini"
    / "antigravity"
    / "brain"
    / "1d32cbcb-fe74-4f61-9322-d25415066b3f"
    / "scratch"
    / "dl_audit"
    / "dl_classification_manifest.json"
)

sys.path.insert(0, str(SCRIPTS_DIR))
from dl_taxonomy_map import (  # noqa: E402
    DL_CLASSIFICATION,
    DL_MOVED_FROM_OTHER,
    DL_REMOVED_TO_OTHER,
    DL_TOPIC_TO_CHAPTER,
)


def main():
    master = json.loads(CANONICAL_PATH.read_text(encoding="utf-8"))
    changes = []

    for q in master:
        qid = q["id"]
        prev = (q.get("subjectId"), q.get("chapterId"), q.get("topicId"))
        if qid in DL_CLASSIFICATION:
            new_topic = DL_CLASSIFICATION[qid]
            new_chap = DL_TOPIC_TO_CHAPTER[new_topic]
            nxt = ("digital-logic", new_chap, new_topic)
            if prev != nxt:
                q["subjectId"], q["chapterId"], q["topicId"] = nxt
                reason = (
                    DL_MOVED_FROM_OTHER[qid][1]
                    if qid in DL_MOVED_FROM_OTHER
                    else f"aligned to {new_topic} per verified concept and GATE CSE syllabus"
                )
                changes.append({
                    "id": qid,
                    "from": list(prev),
                    "to": list(nxt),
                    "reason": reason,
                })
        elif qid in DL_REMOVED_TO_OTHER:
            subj, chap, top, reason = DL_REMOVED_TO_OTHER[qid]
            nxt = (subj, chap, top)
            if prev != nxt:
                q["subjectId"], q["chapterId"], q["topicId"] = nxt
                changes.append({
                    "id": qid,
                    "from": list(prev),
                    "to": list(nxt),
                    "reason": reason,
                })

    dl_recs = [q for q in master if q.get("subjectId") == "digital-logic"]
    assert len(dl_recs) == 129, f"Expected 129 DL records in master, got {len(dl_recs)}"
    assert len(master) == 1985, f"Expected 1985 total records, got {len(master)}"
    assert len({q["id"] for q in master}) == 1985, "Duplicate canonical IDs detected"

    CANONICAL_PATH.write_text(json.dumps(master, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(
        json.dumps({"totalChanged": len(changes), "changes": changes}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"[ok] Updated canonical-2007-2026.json: {len(dl_recs)} DL records ({len(changes)} taxonomy changes recorded).")


if __name__ == "__main__":
    main()
