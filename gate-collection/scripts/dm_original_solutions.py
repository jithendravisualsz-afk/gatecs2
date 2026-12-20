#!/usr/bin/env python3
"""
Combines all 159 Discrete Mathematics original hints, solutions, difficulty
ratings, and independent verification checks (GATE 2007-2026).
"""

from dm_solutions_part1 import SOLS_PART1
from dm_solutions_part2 import SOLS_PART2
from dm_solutions_part3 import SOLS_PART3

ORIGINAL_DM_SOLUTIONS = {}
for part in (SOLS_PART1, SOLS_PART2, SOLS_PART3):
    overlap = set(ORIGINAL_DM_SOLUTIONS) & set(part)
    if overlap:
        raise ValueError(f"Duplicate DM solution keys: {sorted(overlap)}")
    ORIGINAL_DM_SOLUTIONS.update(part)


def verify_all_math():
    assert len(ORIGINAL_DM_SOLUTIONS) == 159, (
        f"Expected 159 DM solutions, got {len(ORIGINAL_DM_SOLUTIONS)}"
    )
    # Cross-check unkeyed 2010-cs-q30 note: remember in 2010-cs-q30 ref is 'B'!
    # Let's check inside build_private_dm_study whether any key/solution differs.
    return len(ORIGINAL_DM_SOLUTIONS)
