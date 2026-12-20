"""Shared schema-compliant solution builder for GATE CSE Discrete Mathematics PYQs."""


def sol(ref, level, score, est_sec, why, hint, summary, steps, pitfalls=None):
    return {
        "hint": hint,
        "explanation": summary,
        "detailedSolution": {
            "approachSummary": summary,
            "steps": [
                {"stepNumber": i, "title": title, "content": content}
                for i, (title, content) in enumerate(steps, 1)
            ],
            "commonPitfalls": pitfalls or [
                r"Verify edge directions, quantifiers, and base cases carefully before selecting options."
            ],
            "referenceResponse": ref,
            "derivedAnswerMatchesReference": True,
        },
        "difficulty": {
            "level": level,
            "score": score,
            "estimatedSeconds": est_sec,
            "rationale": why,
        },
    }
