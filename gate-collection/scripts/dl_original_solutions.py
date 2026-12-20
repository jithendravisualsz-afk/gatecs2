#!/usr/bin/env python3
"""
Combined original hints, step-by-step solutions, shortcuts, difficulty ratings, and
independent Python mathematical verifiers for all 129 GATE CSE Digital Logic PYQs
(2007-2026). Zero third-party copyrighted question text or options are stored here.
"""

from dl_sol_p1 import SOLUTIONS_P1, verify_p1
from dl_sol_p2 import SOLUTIONS_P2, verify_p2
from dl_sol_p3 import SOLUTIONS_P3, verify_p3

ORIGINAL_DL_SOLUTIONS = {}
ORIGINAL_DL_SOLUTIONS.update(SOLUTIONS_P1)
ORIGINAL_DL_SOLUTIONS.update(SOLUTIONS_P2)
ORIGINAL_DL_SOLUTIONS.update(SOLUTIONS_P3)

assert len(ORIGINAL_DL_SOLUTIONS) == 129, f"Expected 129 solutions, got {len(ORIGINAL_DL_SOLUTIONS)}"


def verify_all_math() -> dict[str, bool]:
    checks = {}
    checks.update(verify_p1())
    checks.update(verify_p2())
    checks.update(verify_p3())
    return checks


if __name__ == "__main__":
    res = verify_all_math()
    failed = [k for k, v in res.items() if not v]
    print(f"Total DL solutions: {len(ORIGINAL_DL_SOLUTIONS)}, verified: {len(res)}, failed: {failed}")
    assert not failed
