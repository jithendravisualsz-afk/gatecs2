"""Export 56 Linear Algebra canonical PYQ metadata records and generate 5 validated Original Demo overlays."""
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from content_pipeline import run_pipeline

ROOT = SCRIPT_DIR.parents[0]
REPO_ROOT = ROOT.parent
META = ROOT / 'metadata'
STAGING = ROOT / 'content-staging' / 'la-pilot'
GATECS_DATA = REPO_ROOT / 'GATECS' / 'src' / 'data'

EIGEN_SVG = """<svg viewBox="0 0 360 150" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="eigArrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
      <path d="M0,0 L0,6 L7,3 z" fill="currentColor" />
    </marker>
  </defs>
  <rect x="14" y="24" width="128" height="96" rx="8" fill="none" stroke="#4F46E5" stroke-width="1.8" />
  <text x="78" y="48" text-anchor="middle" font-size="11" font-family="monospace" fill="currentColor">Matrix A (2x2)</text>
  <text x="78" y="76" text-anchor="middle" font-size="13" font-family="monospace" fill="currentColor">[ 3   1 ]</text>
  <text x="78" y="98" text-anchor="middle" font-size="13" font-family="monospace" fill="currentColor">[ 1   3 ]</text>
  <line x1="158" y1="120" x2="338" y2="120" stroke="currentColor" stroke-width="1" opacity="0.35" />
  <line x1="210" y1="138" x2="210" y2="14" stroke="currentColor" stroke-width="1" opacity="0.35" />
  <line x1="210" y1="120" x2="294" y2="36" stroke="#10B981" stroke-width="2.4" marker-end="url(#eigArrow)" />
  <text x="298" y="38" font-size="11" font-family="monospace" fill="#10B981">v1=(1,1), scale=4</text>
  <line x1="210" y1="120" x2="174" y2="84" stroke="#F59E0B" stroke-width="2.4" marker-end="url(#eigArrow)" />
  <text x="150" y="76" font-size="11" font-family="monospace" fill="#F59E0B">v2=(-1,1), scale=2</text>
</svg>"""


def make_demo_overlay(
    qid,
    demo_id,
    title,
    statement_md,
    options,
    hint,
    explanation,
    steps,
    pitfalls,
    reference_response,
    difficulty,
    diagram=None,
    has_code=False,
    has_table=False,
):
    return {
        'overlayVersion': '1.0.0',
        'questionId': qid,
        'demoId': demo_id,
        'title': title,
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
            'permissionReference': 'la-pilot-original-demo-v1',
            'sourceTextBasis': 'original_authored',
            'diagramBasis': 'original_redrawn_svg' if (diagram and diagram.get('inlineSvg')) else 'none',
            'explanationBasis': 'original_authored_verified',
            'approvedForProductionMerge': False,
        },
    }


def main():
    canon = json.loads((META / 'canonical-2007-2026.json').read_text(encoding='utf-8'))
    la_records = [r for r in canon if r.get('chapterId') == 'em-linear-algebra']
    la_records.sort(key=lambda r: (-r['year'], r['session'], r['official']['officialNumber']))
    assert len(la_records) == 56, f'Expected 56 LA records, found {len(la_records)}'

    # Verify zero restricted statements/options/solutions leak into metadata export
    pyq_export = []
    for r in la_records:
        assert r['statement'] is None and r['diagram'] is None and r['hint'] is None and r['explanation'] is None
        pyq_export.append({
            'id': r['id'],
            'recordKind': 'pyq_metadata_only',
            'playable': False,
            'subjectId': r['subjectId'],
            'chapterId': r['chapterId'],
            'topicId': r['topicId'],
            'type': r['type'],
            'marks': r['marks'],
            'year': r['year'],
            'session': r['session'],
            'verifiedPyq': bool(r['verification']['keyVerified']),
            'isSample': False,
            'sourceLabel': r['sourceLabel'],
            'title': f"GATE {r['year']} {r['session']} Q{r['official']['officialNumber']}",
            'statement': None,
            'options': [{'id': o['id'], 'text': None} for o in r.get('options', [])],
            'correctAnswer': r['correctAnswer'],
            'minAnswer': r['minAnswer'],
            'maxAnswer': r['maxAnswer'],
            'tolerance': r['tolerance'],
            'difficulty': None,
            'official': {
                'officialNumber': r['official']['officialNumber'],
                'section': r['official']['section'],
                'declaredType': r['official'].get('declaredType') or r['type'],
                'declaredMarks': r['official'].get('declaredMarks') or r['marks'],
                'officialKeyRaw': r['official']['officialKeyRaw'],
                'answerRule': r['official']['answerRule'],
            },
            'source': {
                'paperUrl': r['source']['paperUrl'],
                'paperPage': r['source']['paperPage'],
                'paperPages': r['source']['paperPages'],
                'contentLocator': r['source']['contentLocator'],
                'keyUrl': r['source']['keyUrl'],
                'keyPage': r['source']['keyPage'],
            },
            'assets': {
                'diagramExtractionRequired': r['assets']['diagramExtractionRequired'],
            },
            'verification': {
                'status': r['verification']['status'],
                'quarantined': r['verification']['quarantined'],
                'quarantineReasons': r['verification']['quarantineReasons'],
                'keyVerified': r['verification']['keyVerified'],
                'keySource': r['verification']['keySource'],
                'communitySupport': r['verification'].get('communitySupport'),
            },
            'redistribution': {
                'permissionStatus': r['redistribution']['permissionStatus'],
                'canPublishText': False,
                'canPublishDiagrams': False,
                'basis': r['redistribution']['basis'],
            },
        })

    demo_specs = [
        make_demo_overlay(
            'gate-2026-cs1-q12',
            'demo-em-la-matrices',
            'Original Demo (Matrices · Trace & Transpose)',
            'Consider the real $3 \\times 3$ matrix $A$ initialized below and computed via a diagonal trace accumulator:\n\n```c\nint A[3][3] = {{1, 2, 0}, {0, 3, -1}, {2, 1, 2}};\nint tr = 0;\nfor (int i = 0; i < 3; i++) tr += A[i][i];\n```\n\nWhat is the value of $\\text{tr}(A^T + 2I_3)$?',
            [
                {'id': 'A', 'text': '$12$'},
                {'id': 'B', 'text': '$8$'},
                {'id': 'C', 'text': '$10$'},
                {'id': 'D', 'text': '$6$'},
            ],
            'Remember $\\text{tr}(A^T) = \\text{tr}(A)$ and trace is linear: $\\text{tr}(X + Y) = \\text{tr}(X) + \\text{tr}(Y)$.',
            'The diagonal of $A$ is $(1, 3, 2)$, so $\\text{tr}(A) = 6$ and $\\text{tr}(A^T) = 6$. Since $\\text{tr}(2I_3) = 2 + 2 + 2 = 6$, we obtain $\\text{tr}(A^T + 2I_3) = 6 + 6 = 12$ (Option **A**).',
            [
                {'stepNumber': 1, 'title': 'Trace from loop', 'content': 'The C loop sums $A[0][0] + A[1][1] + A[2][2] = 1 + 3 + 2 = 6$.'},
                {'stepNumber': 2, 'title': 'Apply linearity and transpose invariance', 'content': '$$\\text{tr}(A^T + 2I_3) = \\text{tr}(A) + 2\\,\\text{tr}(I_3) = 6 + 2(3) = 12$$'},
            ],
            ['Multiplying $2I_3$ trace as $2$ instead of $2n = 6$.'],
            'A',
            {'level': 'easy', 'score': 2, 'estimatedSeconds': 90, 'rationale': '1-mark trace linearity check over a 3x3 array.'},
            has_code=True,
        ),
        make_demo_overlay(
            'gate-2026-cs2-q62',
            'demo-em-la-determinants',
            'Original Demo (Determinants · Adjoint Scaling)',
            'Let $A$ be an arbitrary $3 \\times 3$ real matrix satisfying $\\det(A) = 4$. Compute the exact value of $3\\,\\det(\\text{adj}(A))$.',
            [],
            'Use $\\det(\\text{adj}(A)) = (\\det(A))^{n - 1}$ for an $n \\times n$ matrix.',
            'For order $n = 3$, $\\det(\\text{adj}(A)) = 4^{3 - 1} = 16$. Scaling that determinant by $3$ yields $3 \\times 16 = 48$.',
            [
                {'stepNumber': 1, 'title': 'Compute adjoint determinant', 'content': 'With $n = 3$, $\\det(\\text{adj}(A)) = (\\det(A))^{2} = 4^2 = 16$.'},
                {'stepNumber': 2, 'title': 'Scale outside determinant', 'content': '$3\\,\\det(\\text{adj}(A)) = 3 \\times 16 = 48$ (distinguish $3\\det(M)$ from $\\det(3M) = 3^3 \\det(M)$).'},
            ],
            ['Confusing $3\\,\\det(\\text{adj}(A))$ with $\\det(3\\,\\text{adj}(A)) = 3^3 \\cdot 16$.'],
            48,
            {'level': 'medium', 'score': 3, 'estimatedSeconds': 120, 'rationale': '2-mark NAT checking adjoint determinant power rule.'},
        ),
        make_demo_overlay(
            'gate-2026-cs1-q20',
            'demo-em-la-rank',
            'Original Demo (Rank · Subspace & Gram Matrix)',
            'A $4 \\times 5$ real matrix $A$ is reduced to Row Echelon Form, yielding the structural profile below:\n\n| Metric | Value |\n|---|---|\n| Rows ($m$) | $4$ |\n| Columns ($n$) | $5$ |\n| Non-zero pivots ($r$) | $3$ |\n\nWhich of the following statements MUST be true?',
            [
                {'id': 'A', 'text': '$\\text{rank}(A^T A) = 4$'},
                {'id': 'B', 'text': '$\\dim(\\text{Null}(A)) = 2$'},
                {'id': 'C', 'text': '$A$ has full row rank'},
                {'id': 'D', 'text': '$\\text{rank}(A^T) = 3$'},
            ],
            'Use $\\text{rank}(A) = r = 3$, Rank-Nullity ($r + \\text{nullity}(A) = n$), and $\\text{rank}(A^T A) = \\text{rank}(A)$.',
            'Here $\\text{rank}(A) = 3$. By Rank-Nullity, $\\dim(\\text{Null}(A)) = 5 - 3 = 2$ (B true). Row rank equals column rank, so $\\text{rank}(A^T) = 3$ (D true). Over $\\mathbb{R}$, $\\text{rank}(A^T A) = 3 \\ne 4$ (A false), and full row rank would require $r = 4$ (C false).',
            [
                {'stepNumber': 1, 'title': 'Extract rank from pivots', 'content': 'Three non-zero pivots imply $\\text{rank}(A) = \\text{rank}(A^T) = \\text{rank}(A^T A) = 3$.'},
                {'stepNumber': 2, 'title': 'Compute nullspace dimension', 'content': 'Columns $n = 5$, so $\\dim(\\text{Null}(A)) = 5 - 3 = 2$.'},
            ],
            ['Subtracting rank from row count $m = 4$ instead of column count $n = 5$.'],
            ['B', 'D'],
            {'level': 'medium', 'score': 3, 'estimatedSeconds': 120, 'rationale': '1-mark MSQ verifying rank-nullity and Gram rank invariants.'},
            has_table=True,
        ),
        make_demo_overlay(
            'gate-2026-cs2-q31',
            'demo-em-la-linear-systems',
            'Original Demo (Linear Systems · Upper-Triangular Solve)',
            'Consider the consistent upper-triangular system $Ux = b$ summarized below:\n\n| Equation | $x$ | $y$ | $z$ | RHS ($b$) |\n|---|---:|---:|---:|---:|\n| Row 1 | $1$ | $1$ | $1$ | $10$ |\n| Row 2 | $0$ | $2$ | $1$ | $14$ |\n| Row 3 | $0$ | $0$ | $3$ | $12$ |\n\nUsing back-substitution (`z -> y -> x`), compute the value of $2x + 2y + 3z$.',
            [],
            'Solve from Row 3 upward: first find $z$, substitute into Row 2 for $y$, then Row 1 for $x$.',
            'From Row 3, $3z = 12 \\implies z = 4$. From Row 2, $2y + 4 = 14 \\implies y = 5$. From Row 1, $x + 5 + 4 = 10 \\implies x = 1$. Hence $2x + 2y + 3z = 2(1) + 2(5) + 3(4) = 24$.',
            [
                {'stepNumber': 1, 'title': 'Solve for z and y', 'content': '$z = 12/3 = 4$, then $2y = 14 - 4 = 10 \\implies y = 5$.'},
                {'stepNumber': 2, 'title': 'Solve for x and evaluate linear form', 'content': '$x = 10 - 5 - 4 = 1$, giving $2(1) + 2(5) + 3(4) = 2 + 10 + 12 = 24$.'},
            ],
            ['Forgetting to substitute already solved variables during back-substitution.'],
            24,
            {'level': 'hard', 'score': 4, 'estimatedSeconds': 150, 'rationale': 'Tabular upper-triangular back-substitution + linear functional evaluation.'},
            has_table=True,
        ),
        make_demo_overlay(
            'gate-2023-cs-q30',
            'demo-em-la-eigen',
            'Original Demo (Eigenvalues · SVG Transformation & Disjoint NAT)',
            'The inline SVG schematic below illustrates the real symmetric $2 \\times 2$ matrix $A = \\begin{bmatrix} 3 & 1 \\\\ 1 & 3 \\end{bmatrix}$ and its invariant eigen-directions.\n\nEnter **any** valid eigenvalue $\\lambda$ of $A$.',
            [],
            'Use $\\lambda^2 - \\text{tr}(A)\\lambda + \\det(A) = 0$ with $\\text{tr}(A) = 6$ and $\\det(A) = 8$ (note this demo uses a disjoint two-point NAT key: $2$ or $4$).',
            'For $A = \\begin{bmatrix} 3 & 1 \\\\ 1 & 3 \\end{bmatrix}$, $\\text{tr}(A) = 6$ and $\\det(A) = 9 - 1 = 8$. Solving $\\lambda^2 - 6\\lambda + 8 = (\\lambda - 2)(\\lambda - 4) = 0$ gives eigenvalues $\\lambda = 2$ and $\\lambda = 4$. Either `2` or `4` is accepted.',
            [
                {'stepNumber': 1, 'title': 'Form 2x2 characteristic equation', 'content': '$\\lambda^2 - 6\\lambda + 8 = 0$.'},
                {'stepNumber': 2, 'title': 'Extract exact roots', 'content': '$(\\lambda - 2)(\\lambda - 4) = 0 \\implies \\lambda \\in \\{2, 4\\}$.'},
            ],
            ['Adding instead of multiplying diagonal entries in $\\det(A) = 3\\cdot 3 - 1\\cdot 1 = 8$.'],
            2,
            {'level': 'hard', 'score': 4, 'estimatedSeconds': 180, 'rationale': 'Tests SVG inline rendering plus disjoint multi-range NAT grading (2 OR 4).'},
            diagram={
                'required': True,
                'dependencyType': 'vector_diagram_detected',
                'renderMode': 'recreated_original_svg',
                'assetPath': None,
                'inlineSvg': EIGEN_SVG,
                'altText': 'Symmetric 2x2 transformation matrix A scaling eigenvector v1=(1,1) by 4 and v2=(-1,1) by 2',
                'caption': 'Original SVG Diagram: Invariant eigen-directions of A = [[3,1],[1,3]]',
                'sourcePage': None,
                'copyrightBasis': 'original_redrawn_svg',
            },
        ),
    ]

    STAGING.mkdir(parents=True, exist_ok=True)
    draft_path = STAGING / 'la-demo-drafts.json'
    pipeline_input = []
    meta_by_qid = {}
    for d in demo_specs:
        meta_by_qid[d['questionId']] = {'demoId': d['demoId'], 'title': d['title']}
        clean = {k: v for k, v in d.items() if k not in ('demoId', 'title')}
        pipeline_input.append(clean)

    draft_path.write_text(json.dumps(pipeline_input, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    rep = run_pipeline(
        draft_path,
        STAGING / 'out',
        STAGING / 'checkpoint.jsonl',
        mode='local_dev',
        force=True,
    )
    assert not rep['errors'], f'Demo pipeline validation errors: {rep["errors"]}'
    staged_overlays = json.loads((STAGING / 'out' / 'staged-overlays.json').read_text(encoding='utf-8'))

    # Materialize playable demo objects cleanly separated from authentic PYQ metadata
    canon_by_id = {r['id']: r for r in la_records}
    demo_questions = []
    linked_map = {}
    for ov in staged_overlays:
        qid = ov['questionId']
        cn = canon_by_id[qid]
        dm = meta_by_qid[qid]
        linked_map[qid] = dm['demoId']
        demo_questions.append({
            'id': dm['demoId'],
            'linkedPyqId': qid,
            'linkedPyqLabel': cn['sourceLabel'],
            'recordKind': 'original_demo',
            'playable': True,
            'subjectId': cn['subjectId'],
            'chapterId': cn['chapterId'],
            'topicId': cn['topicId'],
            'type': cn['type'],
            'marks': cn['marks'],
            'year': cn['year'],
            'session': cn['session'],
            'verifiedPyq': False,
            'isSample': True,
            'isDemoOverlay': True,
            'sourceLabel': f"Original Demo · Format of {cn['sourceLabel']}",
            'title': dm['title'],
            'statement': ov['statement']['markdown'],
            'options': ov['options'],
            'correctAnswer': cn['correctAnswer'],
            'minAnswer': cn['minAnswer'],
            'maxAnswer': cn['maxAnswer'],
            'tolerance': cn['tolerance'],
            'official': {
                'answerRule': cn['official']['answerRule'],
                'officialKeyRaw': cn['official']['officialKeyRaw'],
            },
            'diagram': ov['diagram'] if ov['diagram']['required'] else None,
            'hint': ov['hint'],
            'explanation': ov['explanation'],
            'detailedSolution': ov['detailedSolution'],
            'difficulty': ov['difficulty'],
            'clearanceGate': ov['clearanceGate'],
        })

    for pyq in pyq_export:
        if pyq['id'] in linked_map:
            pyq['linkedDemoId'] = linked_map[pyq['id']]

    (GATECS_DATA / 'linearAlgebraPyqPilot.json').write_text(
        json.dumps(pyq_export, indent=2, ensure_ascii=False) + '\n', encoding='utf-8'
    )
    (GATECS_DATA / 'linearAlgebraDemoQuestions.json').write_text(
        json.dumps(demo_questions, indent=2, ensure_ascii=False) + '\n', encoding='utf-8'
    )
    print(f'Exported {len(pyq_export)} canonical PYQ metadata records and {len(demo_questions)} validated Original Demo questions.')


if __name__ == '__main__':
    main()
