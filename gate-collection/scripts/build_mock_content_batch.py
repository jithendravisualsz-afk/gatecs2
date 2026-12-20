"""Generate 10 100%-original mock content drafts (no official/third-party text) to exercise every Stage-2 pipeline path."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / 'content-staging'

MOCK_SVG_CIRCUIT = """<svg viewBox="0 0 360 150" xmlns="http://www.w3.org/2000/svg">
  <text x="16" y="34" font-size="13" font-family="monospace" fill="currentColor">x</text>
  <text x="16" y="74" font-size="13" font-family="monospace" fill="currentColor">y</text>
  <text x="16" y="116" font-size="13" font-family="monospace" fill="currentColor">z</text>
  <line x1="32" y1="30" x2="180" y2="30" stroke="currentColor" stroke-width="2" />
  <line x1="32" y1="70" x2="80" y2="70" stroke="currentColor" stroke-width="2" />
  <polygon points="80,54 80,86 112,70" fill="none" stroke="currentColor" stroke-width="2" />
  <circle cx="117" cy="70" r="4" fill="none" stroke="currentColor" stroke-width="2" />
  <line x1="121" y1="70" x2="180" y2="70" stroke="currentColor" stroke-width="2" />
  <line x1="32" y1="112" x2="180" y2="112" stroke="currentColor" stroke-width="2" />
  <rect x="180" y="60" width="54" height="64" rx="8" fill="none" stroke="#4F46E5" stroke-width="2" />
  <text x="207" y="96" text-anchor="middle" font-size="12" font-family="monospace" fill="currentColor">AND</text>
  <line x1="234" y1="92" x2="262" y2="92" stroke="currentColor" stroke-width="2" />
  <line x1="180" y1="30" x2="262" y2="52" stroke="currentColor" stroke-width="2" />
  <rect x="262" y="42" width="52" height="62" rx="14" fill="none" stroke="#10B981" stroke-width="2" />
  <text x="288" y="77" text-anchor="middle" font-size="12" font-family="monospace" fill="currentColor">OR</text>
  <line x1="314" y1="73" x2="340" y2="73" stroke="currentColor" stroke-width="2" />
  <text x="344" y="77" font-size="13" font-family="monospace" fill="currentColor">F</text>
</svg>"""


def make_item(
    question_id,
    statement_md,
    options,
    hint,
    explanation,
    steps,
    pitfalls,
    reference_response,
    difficulty=None,
    diagram=None,
    has_code=False,
    has_table=False,
):
    return {
        'overlayVersion': '1.0.0',
        'questionId': question_id,
        'statement': {
            'markdown': statement_md,
            'sourceMode': 'original_rewritten_problem',
            'hasCodeBlock': has_code,
            'hasTable': has_table,
        },
        'options': options,
        'katexValidation': {
            'engine': 'katex',
            'delimitersNormalized': True,
            'errorCount': 0,
            'validatedAt': None,
        },
        'diagram': diagram or {
            'required': False,
            'dependencyType': 'none',
            'renderMode': 'none',
            'assetPath': None,
            'inlineSvg': None,
            'altText': None,
            'caption': None,
            'sourcePage': None,
            'copyrightBasis': 'none',
        },
        'hint': hint,
        'explanation': explanation,
        'detailedSolution': {
            'approachSummary': explanation,
            'steps': steps,
            'commonPitfalls': pitfalls,
            'referenceResponse': reference_response,
            'derivedAnswerMatchesReference': True,
        },
        'difficulty': difficulty,
        'answerSeparation': {
            'officialKeyVerified': False,
            'officialKeySource': 'none_published',
            'communitySupportUsed': False,
            'eligibleForOfficialScore': False,
        },
        'clearanceGate': {
            'permissionStatus': 'non_infringing_original_recreation',
            'permissionReference': 'local-mock-pipeline-fixture-v1',
            'sourceTextBasis': 'original_authored',
            'diagramBasis': 'original_redrawn_svg' if (diagram and diagram.get('inlineSvg')) else 'none',
            'explanationBasis': 'original_authored_verified',
            'approvedForProductionMerge': False,
        },
    }


def build_batch():
    items = [
        # 1. Standard 1-mark MCQ + [latex] delimiter normalization
        make_item(
            'gate-2026-cs1-q01',
            'Mock Problem (1-Mark MCQ): Choose the grammatically consistent completion: "Neither the cache controller nor the prefetch buffers _____ reset during [latex]t = 0[/latex]."',
            [
                {'id': 'A', 'text': 'was'},
                {'id': 'B', 'text': 'were'},
                {'id': 'C', 'text': 'has been'},
                {'id': 'D', 'text': 'is being'},
            ],
            'In `neither X nor Y`, the verb agrees with the closer noun phrase `buffers`.',
            'Because the nearer subject `buffers` is plural, the plural past auxiliary `were` is required.',
            [
                {'stepNumber': 1, 'title': 'Identify agreement rule', 'content': 'With correlative `neither ... nor`, verb number matches the closer subject.'},
                {'stepNumber': 2, 'title': 'Select verb form', 'content': 'The closer noun `buffers` is plural, giving option **B** (`were`).'},
            ],
            ['Matching the verb to the singular first noun (`controller`) instead of the closer plural noun.'],
            'B',
        ),
        # 2. Standard 1-mark MSQ
        make_item(
            'gate-2025-cs1-q22',
            'Mock Problem (MSQ): For a TCP sender using AIMD with congestion window [latex]W[/latex] segments and slow-start threshold $\\text{ssthresh}$, which statements hold under standard Reno recovery?',
            [
                {'id': 'A', 'text': 'On an RTO timeout, $\\text{ssthresh}$ increases to $2W$.'},
                {'id': 'B', 'text': 'During congestion avoidance, $W$ grows roughly by $1$ MSS per RTT.'},
                {'id': 'C', 'text': 'Three duplicate ACKs reset $W$ to $1$ MSS immediately.'},
                {'id': 'D', 'text': 'On fast retransmit after 3 duplicate ACKs, $\\text{ssthresh}$ is set to $\\lfloor W/2 \\rfloor$.'},
            ],
            'Distinguish RTO timeout behavior from 3-duplicate-ACK fast recovery in TCP Reno.',
            'In TCP Reno congestion avoidance, $W$ grows additively by about $1$ MSS per RTT (B), and 3 duplicate ACKs halve $\\text{ssthresh}$ to $\\lfloor W/2 \\rfloor$ before fast recovery (D).',
            [
                {'stepNumber': 1, 'title': 'Congestion avoidance growth', 'content': 'Each ACK increments $W$ by $1/W$, yielding $\\approx 1$ MSS per RTT (B true).'},
                {'stepNumber': 2, 'title': 'Fast retransmit response', 'content': 'Upon 3 duplicate ACKs, TCP Reno sets $\\text{ssthresh} = \\lfloor W/2 \\rfloor$ rather than resetting $W=1$ (D true, C false).'},
            ],
            ['Confusing Tahoe (`cwnd = 1` on triple dup ACK) with Reno fast recovery.'],
            ['B', 'D'],
        ),
        # 3. Standard 1-mark NAT with fenced code block check
        make_item(
            'gate-2025-cs1-q29',
            'Mock Problem (NAT): Suppose three jobs $J_1, J_2, J_3$ arrive at $t=0$ with bursts $3, 7, 11$ and run non-preemptively in order. What is the completion time of $J_3$?\n\n```text\nOrder: J1 (3) -> J2 (7) -> J3 (11)\n```',
            [],
            'Add all three consecutive CPU bursts from $t = 0$.',
            'Without idle gaps, the completion time of $J_3$ is $3 + 7 + 11 = 21$.',
            [
                {'stepNumber': 1, 'title': 'Compute prefix sum', 'content': '$$C_3 = 3 + 7 + 11 = 21$$'},
            ],
            ['Returning waiting time ($10$) instead of completion time ($21$).'],
            21,
            has_code=True,
        ),
        # 4. MTA (Marks to All)
        make_item(
            'gate-2023-cs-q02',
            'Mock Problem (MTA Boundary): Consider a question withdrawn from official evaluation (`Marks to All`) involving $\\sum_{i=1}^{n} i = \\frac{n(n+1)}{2}$.',
            [
                {'id': 'A', 'text': 'Choice 1'},
                {'id': 'B', 'text': 'Choice 2'},
                {'id': 'C', 'text': 'Choice 3'},
                {'id': 'D', 'text': 'Choice 4'},
            ],
            'This slot tests the official `marks_to_all` scoring path.',
            'Per official GATE MTA rules, full marks are credited regardless of option selected or left unattempted.',
            [
                {'stepNumber': 1, 'title': 'Apply MTA rule', 'content': 'Full credit ($1$ mark) is awarded unconditionally.'},
            ],
            ['Treating MTA items as `0` marks when no option is selected.'],
            '',
        ),
        # 5. Multiple accepted MCQ alternatives (C OR D -> test secondary 'D')
        make_item(
            'gate-2021-cs1-q09',
            'Mock Problem (Multi-Choice MCQ): Two valid interpretations exist in a reading prompt where either $x \\ge 2$ or $x > 2$ satisfies the stated premise.',
            [
                {'id': 'A', 'text': 'Premise holds only for $x < 0$'},
                {'id': 'B', 'text': 'Premise holds only for $x = 0$'},
                {'id': 'C', 'text': 'Interpretation 1 ($x \\ge 2$)'},
                {'id': 'D', 'text': 'Interpretation 2 ($x > 2$)'},
            ],
            'Official multi-key MCQs accept every key listed in `official.answerRule.alternatives`.',
            'Both **C** and **D** are accepted by the official rule; choosing secondary valid key `D` must score full $2$ marks.',
            [
                {'stepNumber': 1, 'title': 'Verify multi-key rule', 'content': 'Check secondary alternative `D` against `[["C"], ["D"]]`.'},
            ],
            ['Hardcoding only `alternatives[0]` instead of checking all accepted choices.'],
            'D',
        ),
        # 6. Multiple accepted MSQ sets (['A','C','D'] OR ['C','D'] -> test ['C','D'])
        make_item(
            'gate-2023-cs-q27',
            'Mock Problem (Multi-Set MSQ): Under scheduling tie-breaking conventions, evaluate which properties of priority scheduling hold without aging.',
            [
                {'id': 'A', 'text': 'Ambiguous tie-breaker statement'},
                {'id': 'B', 'text': 'Starvation is impossible'},
                {'id': 'C', 'text': 'Low-priority processes may starve'},
                {'id': 'D', 'text': 'Aging prevents indefinite blocking'},
            ],
            'Check both exact accepted MSQ sets permitted by the official key.',
            'Both `{A, C, D}` and `{C, D}` receive full credit under the official key.',
            [
                {'stepNumber': 1, 'title': 'Verify secondary MSQ set', 'content': 'Selecting `{C, D}` matches the second accepted alternative set cleanly.'},
            ],
            ['Grading only against the primary `correctAnswer` array and rejecting valid secondary sets.'],
            ['C', 'D'],
        ),
        # 7. Disjoint NAT ranges (819..820 OR 205..205 -> test 205)
        make_item(
            'gate-2021-cs1-q33',
            'Mock Problem (Disjoint NAT Ranges): For a relational schema query count admitting either tuple count $205$ or interval $[819, 820]$, compute an accepted integer value.',
            [],
            'Verify whether the independent solution lands in `[819, 820]` or `[205, 205]`.',
            'Evaluating $205$ satisfies the second disjoint interval `[205, 205]` in `official.answerRule.ranges`.',
            [
                {'stepNumber': 1, 'title': 'Check disjoint range', 'content': 'Value $205 \\in [205, 205]$, while gap value $500$ is rejected.'},
            ],
            ['Collapsing disjoint `[a, b]` OR `[c, d]` ranges into a single bounding interval `[205, 820]`.'],
            205,
        ),
        # 8. Diagram-dependent Tier 2 MCQ with safe inline SVG
        make_item(
            'gate-2020-cs-q38',
            'Mock Diagram Problem (Boolean Circuit): Consider the Boolean function $F(x, y, z) = x + \\overline{y}z$ implemented by the SVG gate diagram below. Which minterm sum equals $F$?',
            [
                {'id': 'A', 'text': '$\\sum(0, 1, 2, 3)$'},
                {'id': 'B', 'text': '$\\sum(1, 4, 5, 6, 7)$'},
                {'id': 'C', 'text': '$\\sum(2, 4, 5, 6)$'},
                {'id': 'D', 'text': '$\\sum(0, 3, 5)$'},
            ],
            'Write $x = \\sum(4, 5, 6, 7)$ and add minterms where $y = 0, z = 1$.',
            'Expanding $x + \\overline{y}z$ gives minterms $m_1$ ($001_2$) plus $m_4, m_5, m_6, m_7$ (where $x=1$), i.e. $\\sum(1, 4, 5, 6, 7)$ (Option **B**).',
            [
                {'stepNumber': 1, 'title': 'Read gate netlist', 'content': 'Inverter produces $\\overline{y}$, `AND` forms $\\overline{y}z$, and `OR` yields $F = x + \\overline{y}z$.'},
                {'stepNumber': 2, 'title': 'Enumerate minterms', 'content': '$x=1 \\implies \\{4,5,6,7\\}$ and $(x,y,z)=(0,0,1) \\implies 1$, giving $\\sum(1,4,5,6,7)$.'},
            ],
            ['Forgetting minterm $m_5$ is already counted or inverting $z$ instead of $y$.'],
            'B',
            diagram={
                'required': True,
                'dependencyType': 'raster_diagram_extraction_required',
                'renderMode': 'recreated_original_svg',
                'assetPath': None,
                'inlineSvg': MOCK_SVG_CIRCUIT,
                'altText': 'Original mock 3-input Boolean gate diagram computing F = x + y-bar z',
                'caption': 'Mock SVG Logic Circuit for F(x, y, z) = x + y\'z',
                'sourcePage': 10,
                'copyrightBasis': 'original_redrawn_svg',
            },
        ),
        # 9. Historical 2013 Linked-Pair Follow-Up (Q53 linked to Q52)
        make_item(
            'gate-2013-cs-q53',
            'Mock Problem (2013 Linked Pair Follow-Up): Using the schema relation from the predecessor question ($Q52$), determine which normal form constraint is preserved (**C**).',
            [
                {'id': 'A', 'text': 'Only 1NF'},
                {'id': 'B', 'text': 'Fails 2NF'},
                {'id': 'C', 'text': 'In 3NF and lossless'},
                {'id': 'D', 'text': 'Lossy decomposition'},
            ],
            'Remember linked follow-up questions (`2013 Q53`) award marks only when prerequisite `Q52` is answered correctly.',
            'Under the 2010–2013 GATE linked-pair scheme, `Q53` earns $2$ marks for **C** with $0$ negative penalty, gated on `Q52` being correct.',
            [
                {'stepNumber': 1, 'title': 'Apply historical linked rule', 'content': 'When prerequisite `Q52` holds, option **C** scores $2$; otherwise `Q53` is skipped with $0$ marks.'},
            ],
            ['Applying negative marking `-2/3` on follow-up linked questions (`wrongPenalty` is `0`).'],
            'C',
        ),
        # 10. Historical 2007-2011 Unkeyed Community-Supported Record
        make_item(
            'gate-2011-cs-q49',
            'Mock Problem (2007–2011 Unkeyed Boundary): Evaluate an operating-systems scheduling policy where no official GATE 2011 answer key was published (`officialKeyVerified: false`).',
            [
                {'id': 'A', 'text': 'Policy A'},
                {'id': 'B', 'text': 'Policy B'},
                {'id': 'C', 'text': 'Policy C'},
                {'id': 'D', 'text': 'Policy D (community answer reference)'},
            ],
            'Verify that pre-2012 records remain excluded from official scoring.',
            'Because IIT Madras did not publish an official answer key for GATE 2011, `gateScoring.js` leaves official evaluation unscored (`0` marks) while displaying community consensus (`D`) separately.',
            [
                {'stepNumber': 1, 'title': 'Enforce answer separation', 'content': '`eligibleForOfficialScore` stays `false` regardless of community support.'},
            ],
            ['Promoting `communitySupport.answer` into `correctAnswer` for `2007–2011` records.'],
            'D',
        ),
    ]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_file = OUT_DIR / 'mock-overlay-batch.json'
    out_file.write_text(json.dumps(items, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'Wrote {len(items)} mock overlay items to {out_file}')


if __name__ == '__main__':
    build_batch()
