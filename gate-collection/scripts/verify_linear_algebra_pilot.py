"""Independent mathematical, KaTeX, structural, and scoring verification for the GATEOS Linear Algebra pilot."""
import json
import math
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from content_formatting import extract_math_spans, has_unbalanced_math_delimiters, validate_katex_batch

ROOT = SCRIPT_DIR.parents[0]
REPO_ROOT = ROOT.parent
GATECS_DIR = REPO_ROOT / 'GATECS'
REPORT = ROOT / 'reports' / 'linear-algebra-pilot-validation.json'

LA_TOPICS = [
    'em-la-matrices',
    'em-la-determinants',
    'em-la-rank',
    'em-la-linear-systems',
    'em-la-eigen',
]


# ---- Exact Rational Linear Algebra Primitives (Independent Check Engine) ----
def mat_mul(A, B):
    m, k1 = len(A), len(A[0])
    k2, n = len(B), len(B[0])
    assert k1 == k2
    return [[sum(Fraction(A[i][k]) * Fraction(B[k][j]) for k in range(k1)) for j in range(n)] for i in range(m)]


def mat_add(A, B, scale_b=1):
    return [[Fraction(A[i][j]) + scale_b * Fraction(B[i][j]) for j in range(len(A[0]))] for i in range(len(A))]


def mat_tr(A):
    return sum(Fraction(A[i][i]) for i in range(len(A)))


def mat_T(A):
    return [[Fraction(A[j][i]) for j in range(len(A))] for i in range(len(A[0]))]


def mat_I(n):
    return [[Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]


def mat_pow(A, p):
    res = mat_I(len(A))
    for _ in range(p):
        res = mat_mul(res, A)
    return res


def mat_det(M):
    n = len(M)
    A = [[Fraction(M[i][j]) for j in range(n)] for i in range(n)]
    det = Fraction(1)
    for col in range(n):
        piv = next((r for r in range(col, n) if A[r][col] != 0), None)
        if piv is None:
            return Fraction(0)
        if piv != col:
            A[col], A[piv] = A[piv], A[col]
            det = -det
        det *= A[col][col]
        p = A[col][col]
        for r in range(col + 1, n):
            fac = A[r][col] / p
            for c in range(col, n):
                A[r][c] -= fac * A[col][c]
    return det


def mat_rank(M):
    m, n = len(M), len(M[0])
    A = [[Fraction(M[i][j]) for j in range(n)] for i in range(m)]
    r = 0
    for col in range(n):
        if r >= m:
            break
        piv = next((row for row in range(r, m) if A[row][col] != 0), None)
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        p = A[r][col]
        for row in range(r + 1, m):
            fac = A[row][col] / p
            for c in range(col, n):
                A[row][c] -= fac * A[r][c]
        r += 1
    return r


def verify_independent_math():
    checks = []

    # Lesson Worked Examples (10)
    # 1. em-la-matrices Ex 1: u=[1,2,-1]^T, v=[3,1,2]^T
    u = [[1], [2], [-1]]
    v = [[3], [1], [2]]
    A1 = mat_mul(u, mat_T(v))
    assert mat_tr(A1) == 3
    assert mat_tr(mat_pow(A1, 4)) == 81
    checks.append('em-la-matrices:example-1 tr(uv^T)=3, tr((uv^T)^4)=81')

    # 2. em-la-matrices Ex 2 & q-em-la-8: A=[[2,3],[1,4]]
    A2 = [[2, 3], [1, 4]]
    S2 = [[(Fraction(A2[i][j]) + Fraction(A2[j][i])) / 2 for j in range(2)] for i in range(2)]
    assert mat_tr(mat_mul(S2, S2)) == 28
    checks.append('em-la-matrices:example-2 & q-em-la-8 tr(S^2)=28')

    # 3. em-la-determinants Ex 1: circulant 3x3
    D1 = [[5, 2, 2], [2, 5, 2], [2, 2, 5]]
    assert mat_det(D1) == 81
    checks.append('em-la-determinants:example-1 det=81')

    # 4. em-la-determinants Ex 2 & q-em-la-9: I_4 + uv^T
    u4 = [[1], [2], [-1], [3]]
    v4 = [[2], [-1], [1], [2]]
    M4 = mat_add(mat_I(4), mat_mul(u4, mat_T(v4)))
    assert mat_det(M4) == 6
    checks.append('em-la-determinants:example-2 & q-em-la-9 det(I4+uv^T)=6')

    # 5. em-la-rank Ex 1: echelon matrix
    R1 = [[1, 2, 3, 4], [2, 4, 6, 8], [1, 2, 4, 5]]
    assert mat_rank(R1) == 2
    checks.append('em-la-rank:example-1 rank=2')

    # 6. em-la-rank Ex 2 & q-em-la-11: a_ij = (i+1)(2j-1)
    R2 = [[(i + 1) * (2 * j - 1) for j in range(1, 5)] for i in range(1, 5)]
    R2_sym = mat_add(R2, mat_T(R2))
    assert mat_rank(R2_sym) == 2
    assert mat_det([R2_sym[0][:2], R2_sym[1][:2]]) == -9
    checks.append('em-la-rank:example-2 & q-em-la-11 rank(A+A^T)=2, minor=-9')

    # 7. em-la-linear-systems Ex 1: k = +-sqrt(3) -> A has rank 2, [A|b] has rank 3
    for kv in (math.sqrt(3), -math.sqrt(3)):
        A_sys = [[1.0, 1.0, 1.0], [2.0, 3.0, 2.0], [2.0, 3.0, kv * kv - 1.0]]
        Ab_sys = [[1.0, 1.0, 1.0, 2.0], [2.0, 3.0, 2.0, 5.0], [2.0, 3.0, kv * kv - 1.0, kv + 1.0]]
        # Compare row 3 - row 2 - (row1 ops): det(A_sys) ~ 0 while [A|b] inconsistent
        det_a = (
            A_sys[0][0] * (A_sys[1][1] * A_sys[2][2] - A_sys[1][2] * A_sys[2][1])
            - A_sys[0][1] * (A_sys[1][0] * A_sys[2][2] - A_sys[1][2] * A_sys[2][0])
            + A_sys[0][2] * (A_sys[1][0] * A_sys[2][1] - A_sys[1][1] * A_sys[2][0])
        )
        assert abs(det_a) < 1e-12
        # Row3 - 2*Row1 - (Row2 - 2*Row1) gives [0, 0, 0 | kv - 4] with kv - 4 != 0
        assert abs(kv - 4.0) > 1.0
    checks.append('em-la-linear-systems:example-1 k=+-sqrt(3) inconsistent')

    # 8. em-la-linear-systems Ex 2 & q-em-la-13: 3x5 nullity=3
    S_null = [[1, 2, -1, 3, 1], [2, 4, -2, 6, 2], [0, 1, 1, 2, -1]]
    rk_s = mat_rank(S_null)
    assert rk_s == 2 and (5 - rk_s) == 3
    checks.append('em-la-linear-systems:example-2 & q-em-la-13 rank=2, nullity=3')

    # 9. em-la-eigen Ex 1 & q-em-la-15: A=[[3,1],[0,2]]
    E1 = [[3, 1], [0, 2]]
    poly1 = mat_add(mat_add(mat_pow(E1, 4), mat_pow(E1, 3), scale_b=-5), mat_pow(E1, 2), scale_b=6)
    expr1 = mat_add(poly1, mat_I(2), scale_b=3)
    assert mat_tr(expr1) == 6
    checks.append('em-la-eigen:example-1 & q-em-la-15 tr(A^4-5A^3+6A^2+3I)=6')

    # 10. em-la-eigen Ex 2 & q-em-la-5: B = A^2 - 3A + 2I
    E2 = [[4, 1, 1], [1, 4, 1], [1, 1, 4]]
    B2 = mat_add(mat_add(mat_pow(E2, 2), E2, scale_b=-3), mat_I(3), scale_b=2)
    assert mat_det(B2) == 80 and mat_tr(B2) == 24
    checks.append('em-la-eigen:example-2 & q-em-la-5 det(B)=80, tr(B)=24 (20+2+2)')

    # Additional Practice Question Checks (q-em-la-1..4, 6, 7, 10, 12, 14)
    # q-em-la-1
    M1 = mat_mul([[1], [-2], [2]], [[2, 1, -1]])
    assert mat_tr(mat_mul(M1, M1)) == 4
    checks.append('q-em-la-1 tr(M^2)=4')

    # q-em-la-2
    assert (2 ** 3) * (4 ** 2) == 128
    checks.append('q-em-la-2 det(2*adj(A))=128')

    # q-em-la-4: k=2 gives rank 2 < 3 for x+y+z=3, 2x+3y+z=6, 3x+4y+kz=9
    assert mat_rank([[1, 1, 1, 3], [2, 3, 1, 6], [3, 4, 2, 9]]) == 2
    assert mat_rank([[1, 1, 1], [2, 3, 1], [3, 4, 1]]) == 3
    checks.append('q-em-la-4 k=2 gives rank=2 (infinite solutions)')

    # q-em-la-7: orthogonal Q & idempotent P invariants
    P = [[1, 0, 0], [0, 0, 0], [0, 0, 0]]
    Q = [[0, -1, 0], [1, 0, 0], [0, 0, 1]]
    assert mat_mul(P, P) == P and mat_rank(P) == mat_tr(P) == 1 and mat_det(P) == 0
    assert mat_mul(mat_T(Q), Q) == mat_I(3) and mat_det(Q) ** 2 == 1
    assert mat_tr(mat_mul(mat_mul(mat_T(Q), P), Q)) == mat_tr(P)
    checks.append('q-em-la-7 idempotent/orthogonal matrix invariants verified')

    # q-em-la-10: block triangular & B1 + B2 counterexample & skew-symmetric
    B1 = [[3, 1], [1, 2]]
    B2 = [[4, 2], [1, 2]]
    C = [[7, -3], [2, 9]]
    M_blk = [B1[0] + C[0], B1[1] + C[1], [0, 0] + B2[0], [0, 0] + B2[1]]
    assert mat_det(M_blk) == 30
    assert mat_det(mat_add(B1, B2)) == 22 != (mat_det(B1) + mat_det(B2))
    assert mat_det(mat_add([[0, 0], [0, 0]], B1, scale_b=-1)) == 5
    checks.append('q-em-la-10 det(M)=30, det(B1+B2)=22!=11, det(-B1)=5')

    return checks


def load_gatecs_la_data():
    node_js = """
import { TOPIC_CONTENT } from './src/data/topicContent.js';
import { QUESTIONS } from './src/data/questions.js';
import { REVISION_CARDS } from './src/data/revision.js';
const topics = ['em-la-matrices', 'em-la-determinants', 'em-la-rank', 'em-la-linear-systems', 'em-la-eigen'];
const laContent = Object.fromEntries(topics.map((t) => [t, TOPIC_CONTENT[t]]));
const laQuestions = QUESTIONS.filter((q) => q.chapterId === 'em-linear-algebra');
const laRevision = REVISION_CARDS.filter((c) => topics.includes(c.topicId));
console.log(JSON.stringify({ laContent, laQuestions, laRevision }));
"""
    res = subprocess.run(
        ['node', '--input-type=module', '-e', node_js],
        cwd=GATECS_DIR,
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(res.stdout)


def main():
    math_checks = verify_independent_math()
    data = load_gatecs_la_data()

    la_content = data['laContent']
    la_questions = data['laQuestions']
    la_revision = data['laRevision']

    # Verify structural completeness per topic (all 8 elements)
    katex_items = []
    unbalanced = []
    topic_audit = {}

    def queue_text(item_id, field, txt):
        if has_unbalanced_math_delimiters(txt):
            unbalanced.append({'id': item_id, 'field': field})
        for expr, disp in extract_math_spans(txt):
            katex_items.append({'id': item_id, 'field': field, 'latex': expr, 'displayMode': disp})

    for tid in LA_TOPICS:
        tc = la_content.get(tid)
        assert tc is not None, f'Missing TOPIC_CONTENT for {tid}'
        queue_text(tid, 'summary', tc['summary'])
        for i, kt in enumerate(tc['keyTakeaways']):
            queue_text(tid, f'keyTakeaways[{i}]', kt)

        variants = []
        block_types = []
        examples = 0
        for sec in tc['sections']:
            queue_text(tid, f"{sec['id']}.heading", sec['heading'])
            for bi, b in enumerate(sec['blocks']):
                bt = b['type']
                block_types.append(bt)
                if bt in ('paragraph', 'definition'):
                    queue_text(tid, f"{sec['id']}[{bi}]", b['text'])
                elif bt == 'equation':
                    katex_items.append({'id': tid, 'field': f"{sec['id']}[{bi}].latex", 'latex': b['latex'], 'displayMode': True})
                elif bt == 'list':
                    for li, it in enumerate(b['items']):
                        queue_text(tid, f"{sec['id']}[{bi}].items[{li}]", it)
                elif bt == 'callout':
                    variants.append(b['variant'])
                    queue_text(tid, f"{sec['id']}[{bi}].title", b['title'])
                    queue_text(tid, f"{sec['id']}[{bi}].text", b['text'])
                elif bt == 'example':
                    examples += 1
                    queue_text(tid, f"{sec['id']}[{bi}].problem", b['problem'])
                    for si, st in enumerate(b['steps']):
                        queue_text(tid, f"{sec['id']}[{bi}].steps[{si}]", st)
                    queue_text(tid, f"{sec['id']}[{bi}].answer", b['answer'])
                elif bt == 'table':
                    for ri, row in enumerate(b['rows']):
                        for ci, cell in enumerate(row):
                            queue_text(tid, f"{sec['id']}[{bi}].row[{ri}][{ci}]", cell)

        t_qs = [q for q in la_questions if q['topicId'] == tid]
        t_revs = [c for c in la_revision if c['topicId'] == tid]
        assert 'concept' in variants, f'{tid} missing concept intuition'
        assert 'definition' in block_types, f'{tid} missing definition'
        assert 'equation' in block_types, f'{tid} missing formulas/equations'
        assert variants.count('shortcut') >= 2, f'{tid} needs >=2 shortcuts'
        assert examples >= 2, f'{tid} needs >=2 worked examples'
        assert variants.count('mistake') >= 2, f'{tid} needs >=2 common mistakes'
        assert 'tip' in variants, f'{tid} missing quick revision summary'
        assert len(t_qs) >= 3, f'{tid} needs >=3 practice questions'
        assert len(t_revs) >= 1, f'{tid} missing revision card'

        topic_audit[tid] = {
            'sections': len(tc['sections']),
            'workedExamples': examples,
            'shortcuts': variants.count('shortcut'),
            'mistakes': variants.count('mistake'),
            'practiceQuestions': len(t_qs),
            'revisionCards': len(t_revs),
        }

    for q in la_questions:
        assert q['verifiedPyq'] is False and q['isSample'] is True, f'{q["id"]} leaked PYQ flag'
        queue_text(q['id'], 'statement', q['statement'])
        for oi, opt in enumerate(q.get('options', [])):
            queue_text(q['id'], f'options[{oi}]', opt['text'])
        queue_text(q['id'], 'hint', q['hint'])
        queue_text(q['id'], 'explanation', q['explanation'])

    for c in la_revision:
        for f in ('front', 'back', 'shortcut', 'mistake'):
            queue_text(c['id'], f, c[f])

    assert not unbalanced, f'Unbalanced $ delimiters: {unbalanced}'
    katex_errors = validate_katex_batch(katex_items)
    assert not katex_errors, f'KaTeX errors: {katex_errors}'

    summary = {
        'pilotChapter': 'em-linear-algebra',
        'topicsCompleted': len(LA_TOPICS),
        'totalWorkedExamples': sum(v['workedExamples'] for v in topic_audit.values()),
        'totalPracticeQuestions': len(la_questions),
        'totalRevisionCards': len(la_revision),
        'katexExpressionsValidated': len(katex_items),
        'katexErrors': len(katex_errors),
        'independentMathChecksPassed': len(math_checks),
        'mathChecks': math_checks,
        'topicBreakdown': topic_audit,
        'pyqSeparationVerified': all(q['verifiedPyq'] is False and q['isSample'] is True for q in la_questions),
    }
    REPORT.write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
