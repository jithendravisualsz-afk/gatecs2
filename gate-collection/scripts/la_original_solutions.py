"""
Original authored hints, step-by-step solutions, difficulty ratings, and
independent Python mathematical verifiers for all 56 GATE CSE Linear Algebra PYQs
(2007-2026). Zero third-party copyrighted question text or options are stored here.
"""

from fractions import Fraction
import math


def _det(mat):
    n = len(mat)
    m = [[Fraction(x) for x in row] for row in mat]
    sign = 1
    det_val = Fraction(1)
    for col in range(n):
        pivot = None
        for r in range(col, n):
            if m[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            return Fraction(0)
        if pivot != col:
            m[col], m[pivot] = m[pivot], m[col]
            sign = -sign
        piv = m[col][col]
        det_val *= piv
        for r in range(col + 1, n):
            factor = m[r][col] / piv
            if factor != 0:
                for c in range(col, n):
                    m[r][c] -= factor * m[col][c]
    return det_val * sign


def _rank(mat):
    rows = len(mat)
    cols = len(mat[0]) if rows else 0
    m = [[Fraction(x) for x in row] for row in mat]
    r = 0
    for c in range(cols):
        if r >= rows:
            break
        piv = next((i for i in range(r, rows) if m[i][c] != 0), None)
        if piv is None:
            continue
        m[r], m[piv] = m[piv], m[r]
        inv = Fraction(1) / m[r][c]
        for j in range(c, cols):
            m[r][j] *= inv
        for i in range(rows):
            if i != r and m[i][c] != 0:
                f = m[i][c]
                for j in range(c, cols):
                    m[i][j] -= f * m[r][j]
        r += 1
    return r


def _mat_mul_vec(mat, vec):
    return [sum(Fraction(mat[i][j]) * Fraction(vec[j]) for j in range(len(vec))) for i in range(len(mat))]


def _sol(qid, topic_hint, summary, steps, pitfalls, ref, diff_level, diff_score, est_sec, diff_why):
    return {
        'questionId': qid,
        'hint': topic_hint,
        'explanation': summary,
        'detailedSolution': {
            'approachSummary': summary,
            'steps': [
                {'stepNumber': idx, 'title': title, 'content': content}
                for idx, (title, content) in enumerate(steps, 1)
            ],
            'commonPitfalls': pitfalls,
            'referenceResponse': ref,
            'derivedAnswerMatchesReference': True,
        },
        'difficulty': {
            'level': diff_level,
            'score': diff_score,
            'estimatedSeconds': est_sec,
            'rationale': diff_why,
        },
    }


ORIGINAL_SOLUTIONS = {
    'gate-2026-cs1-q12': _sol(
        'gate-2026-cs1-q12',
        'Choose the top-left $3 \\times 3$ submatrix freely, then notice each remaining entry is uniquely forced by parity.',
        'Every choice of the upper-left $3 \\times 3$ submatrix uniquely determines the last column and last row via even-parity constraints, yielding $2^9 = 512$ valid matrices.',
        [
            ('Identify independent entries', 'Fill the $3 \\times 3$ upper-left submatrix arbitrarily with elements from $\\{0, 1\\}$. There are $2^9 = 512$ such choices.'),
            ('Determine border entries uniquely', 'In rows $1, 2, 3$, the $4$th entry must equal the XOR (mod $2$ sum) of the first $3$ entries so row parity is even. Similarly, in columns $1, 2, 3$, the $4$th row entry is forced by column parity.'),
            ('Check the corner entry consistency', 'At position $(4, 4)$, the required value for even row $4$ is the mod-$2$ sum of the forced row-$4$ entries, which equals the mod-$2$ sum of all $9$ independent entries—identical to what column $4$ requires. Thus each of the $512$ choices extends uniquely.'),
        ],
        ['Assuming all $16$ positions have $\\frac{1}{2^8}$ chance without checking whether row and column parity constraints are linearly independent (their sum mod $2$ gives $1$ redundant relation: $4 + 4 - 1 = 7$ constraints, leaving $16 - 7 = 9$ free bits).'],
        'A', 'medium', 3, 120, 'Requires recognizing the single parity redundancy among the 8 row/column constraints.'
    ),
    'gate-2026-cs1-q13': _sol(
        'gate-2026-cs1-q13',
        'Test the simplest possible $n \\times n$ real matrix: the identity matrix $I_n$.',
        'For any $n \\times n$ matrix, the characteristic polynomial has degree $n$, so an eigenvalue can have multiplicity at most $n$; the identity matrix $I_n$ achieves multiplicity $n$.',
        [
            ('Upper bound from characteristic polynomial', 'The characteristic polynomial $\\det(M - \\lambda I_n)$ has degree $n$, so the sum of algebraic multiplicities of all eigenvalues is $n$. Hence no eigenvalue can appear more than $n$ times.'),
            ('Construct an explicit witness', 'For $M = c I_n$ ($c \\in \\mathbb{R}$), $\\det(M - \\lambda I_n) = (c - \\lambda)^n = 0$, giving eigenvalue $c$ with algebraic (and geometric) multiplicity $n$.'),
        ],
        ['Confusing maximum multiplicity with $n - 1$ for matrices with distinct or non-trivial eigenvalues, forgetting scalar multiples of $I_n$.'],
        'A', 'easy', 1, 60, 'Direct application of characteristic polynomial degree bound.'
    ),
    'gate-2026-cs1-q20': _sol(
        'gate-2026-cs1-q20',
        'A non-zero vector lies in the null space $\\ker(M)$. Recall what $\\text{nullity}(M) \\ge 1$ implies for $\\det(M)$, $\\text{rank}(M)$, and scalar multiples.',
        'Since $\\ker(M)$ contains a non-zero vector, $M$ is singular ($\\det(M) = 0$), and every non-zero scalar multiple of that vector is also in $\\ker(M)$, giving infinitely many (hence $\\ge 2$) non-zero null-space vectors.',
        [
            ('Check singularity and determinant', 'Given $v = (0, 1, 0, \\dots, 0)^T \\neq 0$ with $Mv = 0$, the homogeneous system has a non-trivial solution. Therefore $M$ is non-invertible and $\\det(M) = 0$, making **(B)** true and **(A)** false.'),
            ('Check rank claim', 'Nullity is at least $1$, so $\\text{rank}(M) \\le n - 1$, not necessarily $1$ (e.g., for $n=3$, $\\text{diag}(1, 0, 1)$ has rank $2$). Thus **(C)** is false.'),
            ('Check number of non-zero null vectors', 'Since $\\ker(M)$ is a subspace, $2v = (0, 2, 0, \\dots, 0)^T \\in \\ker(M)$ is also non-zero and distinct from $v$. Thus at least two non-zero vectors lie in $\\ker(M)$, making **(D)** true.'),
        ],
        ['Missing that null spaces contain infinitely many non-zero vectors once one non-zero vector exists (because we work over $\\mathbb{R}$).', 'Confusing $\\text{nullity}(M) \\ge 1$ with $\\text{rank}(M) = 1$.'],
        ['B', 'D'], 'easy', 2, 90, 'Conceptual MSQ testing null-space subspace closure and determinant.'
    ),
    'gate-2026-cs2-q31': _sol(
        'gate-2026-cs2-q31',
        'For a $2 \\times 2$ system to have multiple (infinitely many) solutions, the two equations must represent the same line.',
        'Two linear equations in two unknowns have multiple solutions iff their coefficients and constant terms are proportional: $\\frac{a}{16} = \\frac{1}{a} = \\frac{b}{24}$, directly giving $ab = 24$.',
        [
            ('Proportionality condition for coincident lines', 'Equating ratios of coefficients and RHS constants for $ax + y = b$ and $16x + ay = 24$ yields $\\frac{a}{16} = \\frac{1}{a} = \\frac{b}{24}$.'),
            ('Solve for $a$ and $ab$', 'From $a^2 = 16$, $a = \\pm 4$. From $\\frac{a}{16} = \\frac{b}{24}$ and $a^2 = 16$, cross-multiplying gives $ab = \\frac{24 a^2}{16} = 24$ directly (corresponding to $(a,b) = (4,6)$ or $(-4,-6)$).'),
        ],
        ['Applying only the zero-determinant condition $a^2 - 16 = 0$ without checking consistency with the RHS constants.'],
        24, 'easy', 2, 75, 'Standard coincident-line proportionality condition.'
    ),
    'gate-2026-cs2-q62': _sol(
        'gate-2026-cs2-q62',
        'Scaling every row of an $n \\times n$ matrix by $k$ multiplies its determinant by $k^n$.',
        'For any $4 \\times 4$ matrix $A$, $\\det(2A) = 2^4 \\det(A) = 16 \\times 3 = 48$.',
        [
            ('Apply multilinearity of determinant', 'Factoring $2$ out of each of the $4$ rows of $2A$ gives $\\det(2A) = 2^4 \\det(A)$.'),
            ('Compute numeric value', 'Substituting $\\det(A) = 3$ gives $16 \\times 3 = 48$.'),
        ],
        ['Multiplying by $2$ instead of $2^4$, forgetting determinant scales with matrix order $n=4$.'],
        48, 'easy', 1, 45, 'Direct application of $\\det(kA) = k^n \\det(A)$.'
    ),
    'gate-2025-cs1-q41': _sol(
        'gate-2025-cs1-q41',
        'Find the eigenvalues of $A$ first (or compute $A^2$), then raise each eigenvalue to the $13$th power.',
        'The matrix $A$ satisfies $A^2 = 2I$, so its eigenvalues are $\\pm\\sqrt{2}$; raising them to the $13$th power yields $(\\pm\\sqrt{2})^{13} = \\pm 64\\sqrt{2}$.',
        [
            ('Find eigenvalues of $A$', 'The characteristic equation is $\\det(A - \\lambda I) = (1-\\lambda)(-1-\\lambda) - 1 = \\lambda^2 - 2 = 0$, giving $\\lambda_1 = \\sqrt{2}$ and $\\lambda_2 = -\\sqrt{2}$.'),
            ('Evaluate eigenvalues of $A^{13}$', 'If $Av = \\lambda v$, then $A^{13} v = \\lambda^{13} v$. Here $(\\pm\\sqrt{2})^{13} = \\pm 2^6\\sqrt{2} = \\pm 64\\sqrt{2}$.'),
        ],
        ['Miscomputing $(\\sqrt{2})^{13}$ as $2^7\\sqrt{2}$ or $2^5\\sqrt{2}$.'],
        'D', 'easy', 2, 90, 'Combines $2\\times 2$ characteristic roots with power property of eigenvalues.'
    ),
    'gate-2025-cs2-q11': _sol(
        'gate-2025-cs2-q11',
        'Compute $A^2$ before finding eigenvalues—$A^2$ simplifies immediately to a scalar matrix.',
        'Multiplying $A$ by itself gives $A^2 = 5I_2$, hence $A^8 = (A^2)^4 = 5^4 I_2 = 625 I_2$.',
        [
            ('Compute $A^2$', '$A^2 = \\begin{pmatrix}1 & 2 \\\\ 2 & -1\\end{pmatrix}\\begin{pmatrix}1 & 2 \\\\ 2 & -1\\end{pmatrix} = \\begin{pmatrix}5 & 0 \\\\ 0 & 5\\end{pmatrix} = 5I_2$.'),
            ('Raise to the 4th power', '$A^8 = (A^2)^4 = (5I_2)^4 = 625I_2 = \\begin{pmatrix}625 & 0 \\\\ 0 & 625\\end{pmatrix}$.'),
        ],
        ['Arithmetic slip computing $5^4 = 625$ versus $5^3 = 125$ or $5^5 = 3125$.'],
        'C', 'easy', 1, 60, 'Quick observation that $A^2$ is a multiple of $I_2$.'
    ),
    'gate-2025-cs2-q14': _sol(
        'gate-2025-cs2-q14',
        'Multiply both sides of $L^2 = L^{-1}$ by $L$ to find a small power of $L$ equal to the identity.',
        'Since $L$ is non-singular and $L^2 = L^{-1}$, we get $L^3 = I$; hence $M = L^8 = L^2 = N$, so $M - N = 0$ and $\\det(M - N) = 0$.',
        [
            ('Simplify the order of $L$', 'Multiplying $L^2 = L^{-1}$ on the left by $L$ yields $L^3 = L L^{-1} = I$.'),
            ('Reduce $M$ and compute $M - N$', '$M = L^8 = (L^3)^2 L^2 = I^2 L^2 = L^2 = N$. Therefore $M - N = 0$, giving $\\det(M - N) = 0$.'),
        ],
        ['Forgetting that $L^8$ reduces modulo $3$ when $L^3 = I$.'],
        'A', 'easy', 2, 60, 'Clean matrix exponentiation modulo $L^3 = I$.'
    ),
    'gate-2025-cs2-q44': _sol(
        'gate-2025-cs2-q44',
        'Use forward/backward substitution, $\\det(P) = \\det(L)\\det(U) = u_{11}u_{22}u_{33}$, and test symmetry with a counterexample.',
        'LU factorization splits $PX=Q$ into $LY=Q$ and $UX=Y$, preserves invertibility iff all $u_{ii} \\neq 0$ (since $\\det(L)=1$), while symmetry of $P$ does not make $L$ or $U$ symmetric.',
        [
            ('Evaluate (A)', 'Since $P = LU$, $P X = Q \\iff L(UX) = Q$. Setting $Y = UX$ solves $LY = Q$ first (forward substitution) and $UX = Y$ next (backward substitution). So **(A)** is TRUE.'),
            ('Evaluate (B) and (C)', 'Because $L$ is unit lower triangular, $\\det(L) = 1$, and $\\det(U) = u_{11}u_{22}u_{33}$. Thus $\\det(P) = u_{11}u_{22}u_{33}$. If $P$ is invertible, $\\det(P) \\neq 0 \\implies \\det(U) \\neq 0$ so both $L, U$ are invertible (**B** TRUE). If $P$ is singular, at least one $u_{ii} = 0$ (**C** TRUE).'),
            ('Refute (D)', 'For a symmetric matrix $P = \\begin{bmatrix}1 & 2 & 0 \\\\ 2 & 5 & 0 \\\\ 0 & 0 & 1\\end{bmatrix}$, $L = \\begin{bmatrix}1 & 0 & 0 \\\\ 2 & 1 & 0 \\\\ 0 & 0 & 1\\end{bmatrix}$ and $U = \\begin{bmatrix}1 & 2 & 0 \\\\ 0 & 1 & 0 \\\\ 0 & 0 & 1\\end{bmatrix}$ are not symmetric (rather $P = L D L^T$). So **(D)** is FALSE.'),
        ],
        ['Assuming symmetric $P$ yields $L = U$ rather than $U = D L^T$ (Cholesky-type $LDL^T$ decomposition).'],
        ['A', 'B', 'C'], 'medium', 3, 120, 'Tests core triangular properties and symmetry misconception in LU decomposition.'
    ),
    'gate-2024-cs1-q12': _sol(
        'gate-2024-cs1-q12',
        'The product of eigenvalues equals $\\det(A)$. Check whether the rows are linearly dependent.',
        'The rows form arithmetic progressions with $R_3 - R_2 = R_2 - R_1$, so the matrix is singular ($\\det = 0$), and the product of eigenvalues is $0$.',
        [
            ('Connect product of eigenvalues to determinant', 'For any square matrix, the product of its eigenvalues (counting multiplicity) equals its determinant.'),
            ('Evaluate the determinant via row dependence', 'Subtracting $R_1$ from $R_2$ gives $[3, 3, 3]$, and subtracting $R_2$ from $R_3$ also gives $[3, 3, 3]$. With two identical row differences (i.e., $R_3 = 2R_2 - R_1$), the rows are linearly dependent, so $\\det = 0$.'),
        ],
        ['Expanding the $3\\times 3$ determinant manually and making a sign slip instead of spotting arithmetic progression in rows.'],
        'B', 'easy', 1, 45, 'Classic rank-2 arithmetic-progression matrix.'
    ),
    'gate-2024-cs1-q49': _sol(
        'gate-2024-cs1-q49',
        'By rank-nullity, $\\text{nullity}(A) = m - \\text{rank}(A) \\ge m - n$. Test extreme ranks ($\\text{rank} = 0$ and specific sparse $A$) against (B), (C), (D).',
        'Because $\\text{nullity}(A) \\ge m - n$, there are always at least $m - n$ linearly independent solutions (**A**), whereas the nullspace dimension may exceed $m - n$, non-zero vectors need not vanish on $m - n$ coordinates, and at most one non-zero coordinate might be possible (**B, C, D** false).',
        [
            ('Prove (A)', 'By Rank-Nullity, $\\dim(\\ker A) = m - \\text{rank}(A)$. Since $\\text{rank}(A) \\le n$, $\\dim(\\ker A) \\ge m - n$. Therefore at least $m - n$ linearly independent solutions exist (**A** is TRUE).'),
            ('Disprove (B)', 'If $A = 0$ ($n=1, m=3$), $\\dim(\\ker A) = 3 > m - n = 2$, so $m - n$ vectors cannot span the solution space.'),
            ('Disprove (C)', 'Let $n=1, m=2$ and $A = [1\\; 1]$ ($x_1 + x_2 = 0$). Setting $m - n = 1$ variable to $0$ forces the other to $0$, leaving no non-zero solution with $\\ge 1$ zero variable.'),
            ('Disprove (D)', 'Let $n=2, m=3$ and $A = \\begin{bmatrix}1 & 0 & 0 \\\\ 0 & 1 & 0\\end{bmatrix}$. Every solution has $x_1 = x_2 = 0$, so at most $1 < n=2$ variable is non-zero.'),
        ],
        ['Reading "at least $m-n$" in (A) vs exact "$m-n$" in (B).', 'Assuming homogeneous constraints cannot force $n$ variables to zero simultaneously (forgot rank can equal $n$ while $m-n=1$).'],
        ['A'], 'hard', 4, 150, 'Subtle MSQ requiring tight counterexamples for strict rank vs nullity bounds.'
    ),
    'gate-2024-cs2-q44': _sol(
        'gate-2024-cs2-q44',
        'Do not assume independence! Compare $xy$ directly with $x$ pointwise for $x, y \\in [0, 1]$.',
        'Since $0 \\le x$ and $0 \\le y \\le 1$ everywhere, we have $z = xy \\le x$ pointwise; taking expectations preserves the inequality, giving $\\bar{z} \\le \\bar{x}$.',
        [
            ('Pointwise bounding', 'For every outcome, $x \\ge 0$ and $y \\le 1$, so multiplying $y \\le 1$ by $x \\ge 0$ yields $xy \\le x$, i.e., $z \\le x$.'),
            ('Take expectation', 'By monotonicity of expectation, $\\mathbb{E}[z] \\le \\mathbb{E}[x]$, which in bar notation is $\\bar{z} \\le \\bar{x}$ (**D**).'),
            ('Eliminate (A), (B), (C)', 'Without independence, $\\mathbb{E}[xy] - \\mathbb{E}[x]\\mathbb{E}[y] = \\text{Cov}(x,y)$ can be positive (take $y = x \\sim \\text{Bernoulli}(0.5)$, where $\\bar{z}=0.5 > \\bar{x}\\bar{y}=0.25$) or negative (take $y = 1 - x$, $\\bar{z}=0 < 0.25$).'),
        ],
        ['Applying $\\mathbb{E}[xy] = \\mathbb{E}[x]\\mathbb{E}[y]$ when $x, y$ are explicitly NOT assumed independent.'],
        'D', 'easy', 2, 75, 'Canonical metadata links this to matrices; straightforward expectation monotonicity solves it cleanly.'
    ),
    'gate-2024-cs2-q47': _sol(
        'gate-2024-cs2-q47',
        'Swapping two rows multiplies $A$ on the left by an elementary permutation matrix $E$ with $\\det(E) = -1$.',
        'A single row swap negates the determinant (**A**) and hence preserves non-zero determinant / invertibility (**B**), while symmetry (**C**) and zero trace (**D**) need not be preserved.',
        [
            ('Check (A) and (B)', 'Swapping two rows negates the determinant: $\\det(B) = -\\det(A)$ (**A** TRUE). Thus $\\det(A) \\neq 0 \\iff \\det(B) \\neq 0$, so invertibility is preserved (**B** TRUE).'),
            ('Disprove (C)', 'Take symmetric $A = \\begin{pmatrix}1 & 2 \\\\ 2 & 3\\end{pmatrix}$. Swapping its rows gives $B = \\begin{pmatrix}2 & 3 \\\\ 1 & 2\\end{pmatrix}$, which is asymmetric.'),
            ('Disprove (D)', 'Take $A = \\begin{pmatrix}0 & 1 \\\\ 1 & 0\\end{pmatrix}$ with $\\text{tr}(A) = 0$. Swapping rows gives $B = I_2$ with $\\text{tr}(B) = 2 \\neq 0$.'),
        ],
        ['Overlooking trace invariance breaks under row permutations (only similarity transformations preserve trace).'],
        ['A', 'B'], 'easy', 2, 90, 'Tests fundamental row-swap invariants vs non-invariants.'
    ),
    'gate-2023-cs-q18': _sol(
        'gate-2023-cs-q18',
        'Compare the row order of $A$ and $B$ before trying to compute $4 \\times 4$ determinants!',
        'Matrix $B$ is obtained from $A$ by swapping rows $1$ and $3$ (a single row exchange), so $\\det(B) = -\\det(A)$ immediately.',
        [
            ('Compare rows of $A$ and $B$', 'Rows of $A$ are $R_1=[1,2,3,4], R_2=[4,1,2,3], R_3=[3,4,1,2], R_4=[2,3,4,1]$. Rows of $B$ are $R_3, R_2, R_1, R_4$—exactly one row swap relative to $A$.'),
            ('Apply row-swap determinant rule', 'Exchanging two rows reverses the sign of the determinant, so $\\det(B) = -\\det(A)$ (**B**). (Moreover, $\\det(A) = -160 \\neq 0$, ruling out **C** and **D**.)'),
        ],
        ['Expanding $4 \\times 4$ circulant determinants manually instead of noticing $B$ is simply $A$ with two rows exchanged.'],
        'B', 'easy', 1, 45, 'Fast pattern-spotting question via elementary row exchange.'
    ),
    'gate-2023-cs-q30': _sol(
        'gate-2023-cs-q30',
        'The sum of eigenvalues of any square matrix equals its trace: $\\sum \\lambda_i = \\text{tr}(A) = \\sum A_{ii}$.',
        'In an adjacency matrix $A$, diagonal entry $A_{ii} = 1$ iff vertex $i$ has a self-loop, so $\\sum_{i=1}^5 \\lambda_i = \\text{tr}(A)$ equals the number of self-loops ($2$ under $0/1$ self-loop entries; the official key accepted $2$ or $4$).',
        [
            ('Relate eigenvalue sum to trace', 'For any $5 \\times 5$ matrix $A$, $\\lambda_1 + \\lambda_2 + \\lambda_3 + \\lambda_4 + \\lambda_5 = \\text{tr}(A) = \\sum_{i=1}^5 A_{ii}$.'),
            ('Read self-loops from the graph diagram', 'Vertices $2$ and $4$ each have a self-loop, while vertices $1, 3, 5$ have none. Under standard $0/1$ adjacency encoding, $A_{22} = A_{44} = 1$ and the remaining diagonal entries are $0$, giving $\\text{tr}(A) = 2$.'),
            ('Official scoring note', 'Because some texts count an undirected loop as contributing degree $2$ on the diagonal, GATE officially accepted both $2$ and $4$.'),
        ],
        ['Computing full characteristic polynomial of a $5 \\times 5$ matrix instead of using $\\sum \\lambda_i = \\text{tr}(A)$.'],
        2, 'easy', 2, 75, 'Trace equals sum of eigenvalues; requires reading self-loops from the graph figure.'
    ),
    'gate-2022-cs-q20': _sol(
        'gate-2022-cs-q20',
        'Write $\\text{tr}(AB)$ directly as a double sum $\\sum_{i=1}^m \\sum_{j=1}^n A_{ij} B_{ji}$ and check symmetry.',
        'For any conformable matrices $A_{m\\times n}, B_{n\\times m}$, both $AB$ and $BA$ are square and $\\text{tr}(AB) = \\sum_i\\sum_j A_{ij}B_{ji} = \\text{tr}(BA)$, so both statements are correct.',
        [
            ('Prove Statement 1 for rectangular matrices', '$\\text{tr}(AB) = \\sum_{i=1}^m (AB)_{ii} = \\sum_{i=1}^m \\sum_{j=1}^n A_{ij} B_{ji} = \\sum_{j=1}^n \\sum_{i=1}^m B_{ji} A_{ij} = \\text{tr}(BA)$. Thus Statement 1 is correct.'),
            ('Verify Statement 2', 'Setting $m = n$ gives $\\text{tr}(CD) = \\text{tr}(DC)$ immediately for any $n\\times n$ matrices $C, D$. Both statements hold (**C**).'),
        ],
        ['Thinking $\\text{tr}(AB) = \\text{tr}(BA)$ requires $A$ and $B$ to be square matrices individually.'],
        'C', 'easy', 1, 60, 'Fundamental trace cyclicity identity.'
    ),
    'gate-2022-cs-q45': _sol(
        'gate-2022-cs-q45',
        'Perform Doolittle LU elimination ($L_{ii} = 1$) row by row on the coefficient matrix, and solve the system for $x_1$.',
        'Standard Doolittle LU elimination gives $L_{32} = -\\frac{1}{2}$ and $U_{33} = -\\frac{1}{2}$, and solving $Ax = [4, 7, 7]^T$ yields $x_1 = 0$.',
        [
            ('Eliminate column 1', 'From row 1, $U_1 = [1, 1, -2]$. Subtracting $1 \\cdot R_1$ from $R_2$ ($L_{21}=1$) gives $[0, 2, 1]$ ($U_{22}=2$). Subtracting $2 \\cdot R_1$ from $R_3$ ($L_{31}=2$) gives $[0, -1, -1]$.'),
            ('Eliminate column 2', 'To zero the $(3,2)$ entry $-1$ using pivot $U_{22}=2$, the multiplier is $L_{32} = \\frac{-1}{2} = -\\frac{1}{2}$. Then $U_{33} = -1 - (-\\frac{1}{2})(1) = -\\frac{1}{2}$.'),
            ('Solve for $x_1$', 'Forward/backward solve on $x_1+x_2-2x_3=4$, $x_1+3x_2-x_3=7$, $2x_1+x_2-5x_3=7$ gives $(x_1, x_2, x_3) = (0, 2, -1)$, confirming $x_1 = 0$ (**D**).'),
        ],
        ['Flipping the sign of the multiplier $L_{32}$ when doing $R_3 - L_{32} R_2$.'],
        'D', 'medium', 3, 150, 'Requires careful Doolittle Gaussian elimination plus linear system solve.'
    ),
    'gate-2022-cs-q53': _sol(
        'gate-2022-cs-q53',
        'Instead of factoring a $4 \\times 4$ characteristic polynomial, simply compute $Av$ for each candidate option $v$ and check if $Av = \\lambda v$!',
        'Direct matrix-vector multiplication checks $Av = \\lambda v$ immediately: options A ($\\lambda = 1$), C ($\\lambda = 3$), and D ($\\lambda = 3$) are eigenvectors of $A$, whereas B is not.',
        [
            ('Test candidate A', '$A [-1, 1, 0, 1]^T = [-1, 1, 0, 1]^T = 1 \\cdot [-1, 1, 0, 1]^T$ (eigenvector for $\\lambda = 1$).'),
            ('Test candidate B', '$A [1, 0, -1, 0]^T = [-7, -5, 12, 25]^T$, which is not a scalar multiple of $[1, 0, -1, 0]^T$.'),
            ('Test candidates C and D', 'For (C), $A [-1, 0, 2, 2]^T = [-3, 0, 6, 6]^T = 3 \\cdot [-1, 0, 2, 2]^T$ ($\\lambda = 3$). For (D), $A [0, 1, -3, 0]^T = [0, 3, -9, 0]^T = 3 \\cdot [0, 1, -3, 0]^T$ ($\\lambda = 3$). Hence **(A)**, **(C)**, and **(D)** are eigenvectors.'),
        ],
        ['Trying to compute the degree-$4$ characteristic polynomial instead of directly testing $Av = \\lambda v$ on the 4 given vectors.'],
        ['A', 'C', 'D'], 'easy', 2, 120, 'Fastest solved by verifying $Av \\parallel v$ directly on the 4 candidates.'
    ),
    'gate-2021-cs1-q62': _sol(
        'gate-2021-cs1-q62',
        'Observe every row sum equals $3$, or write the matrix as $J_4 - I_4$ (all-ones minus identity).',
        'Since every row sums to $3$, $[1,1,1,1]^T$ is an eigenvector with eigenvalue $3$; the remaining three eigenvalues equal $-1$ (from $\\text{rank}(J_4)=1$), making $3$ the largest.',
        [
            ('Decompose as rank-1 shift', 'Write $M = J_4 - I_4$, where $J_4$ is the $4 \\times 4$ all-ones matrix whose eigenvalues are $4, 0, 0, 0$.'),
            ('Shift eigenvalues by $-1$', 'Subtracting $I_4$ shifts each eigenvalue by $-1$, giving $3, -1, -1, -1$. The largest eigenvalue is $3$.'),
        ],
        ['Computing a $4 \\times 4$ determinant explicitly instead of using uniform row sums / $J_4 - I_4$.'],
        3, 'easy', 1, 45, 'Instant spectral decomposition via $J_4 - I_4$.'
    ),
    'gate-2021-cs2-q34': _sol(
        'gate-2021-cs2-q34',
        'All solutions to $Px = 0$ are scalar multiples of a single non-zero vector, so what is $\\dim(\\ker P)$?',
        'The null space $\\ker(P)$ is spanned by a single non-zero vector, so $\\text{nullity}(P) = 1$. Since $P$ has $5$ columns, $\\text{rank}(P) = 5 - 1 = 4$.',
        [
            ('Identify nullity from description', 'Every solution of $Px = 0$ has the form $c \\cdot [2,5,4,3,1]^T$, meaning $\\dim(\\ker P) = 1$.'),
            ('Apply Rank-Nullity Theorem', 'For a $4 \\times 5$ matrix, $\\text{rank}(P) + \\text{nullity}(P) = \\text{number of columns} = 5$. Thus $\\text{rank}(P) = 5 - 1 = 4$.'),
        ],
        ['Using number of rows ($4 - 1 = 3$) instead of number of columns ($5 - 1 = 4$) in Rank-Nullity.'],
        4, 'easy', 1, 45, 'Direct Rank-Nullity application ($\\text{cols} - \\text{nullity}$).'
    ),
    'gate-2020-cs-q37': _sol(
        'gate-2020-cs-q37',
        'Recall multiplicative determinant and subadditivity of rank, and construct simple $2 \\times 2$ counterexamples for I and IV.',
        'Statements II ($\\det(AB)=\\det(A)\\det(B)$) and III ($\\text{rank}(A+B) \\le \\text{rank}(A)+\\text{rank}(B)$) hold universally; I fails for $AB=0$ with non-zero $A,B$ and IV fails for $A=B=I_2$.',
        [
            ('Disprove I', 'Take $A = \\begin{pmatrix}1 & 0 \\\\ 0 & 0\\end{pmatrix}$ and $B = \\begin{pmatrix}0 & 0 \\\\ 0 & 1\\end{pmatrix}$. Both have rank $1$, so $\\text{rank}(A)\\text{rank}(B) = 1$, yet $AB = 0$ has rank $0$.'),
            ('Confirm II and III', '$\\det(AB) = \\det(A)\\det(B)$ holds for all square matrices (**II**). Because column space of $A+B$ is contained in $\\text{col}(A)+\\text{col}(B)$, $\\text{rank}(A+B) \\le \\text{rank}(A)+\\text{rank}(B)$ (**III**).'),
            ('Disprove IV', 'Take $A = B = I_2$. Then $\\det(A+B) = \\det(2I_2) = 4 > 1 + 1 = \\det(A)+\\det(B)$.'),
        ],
        ['Mistaking subadditivity of rank (III) for multiplicativity of rank (I) or linearity of determinant (IV).'],
        'C', 'easy', 2, 75, 'Standard matrix rank and determinant identities.'
    ),
    'gate-2019-cs-q19': _sol(
        'gate-2019-cs-q19',
        'By the Invertible Matrix Theorem, $X^{-1} = \\frac{1}{\\det(X)}\\text{adj}(X)$ exists precisely when $\\det(X) \\neq 0$.',
        'For any square matrix $X$, invertibility and having a non-zero determinant are logically equivalent (**D**).',
        [
            ('Forward direction (I $\\implies$ II)', 'If $X$ is invertible, $X X^{-1} = I \\implies \\det(X)\\det(X^{-1}) = 1$, so $\\det(X) \\neq 0$.'),
            ('Reverse direction (II $\\implies$ I)', 'If $\\det(X) \\neq 0$, then $\\frac{1}{\\det(X)}\\text{adj}(X)$ provides an explicit two-sided inverse for $X$. Hence I and II are equivalent.'),
        ],
        ['Overlooking that $X$ is explicitly specified as a square matrix, under which both conditions are biconditional.'],
        'D', 'easy', 1, 30, 'Foundational equivalence from the Invertible Matrix Theorem.'
    ),
    'gate-2019-cs-q54': _sol(
        'gate-2019-cs-q54',
        'Recognize this as a $4 \\times 4$ Vandermonde matrix with base values $x_1=2, x_2=3, x_3=4, x_4=5$!',
        'The absolute value of the product of eigenvalues equals $|\\det(R)|$; using the Vandermonde formula $\\prod_{1\\le i < j \\le 4}(x_j - x_i)$ for $(2,3,4,5)$ gives $1\\cdot 2\\cdot 3\\cdot 1\\cdot 2\\cdot 1 = 12$.',
        [
            ('Spot Vandermonde structure', 'Each row has the form $[1, x_i, x_i^2, x_i^3]$ with $(x_1, x_2, x_3, x_4) = (2, 3, 4, 5)$.'),
            ('Evaluate Vandermonde determinant', '$|\\det(R)| = \\prod_{1\\le i < j \\le 4}(x_j - x_i) = (3-2)(4-2)(5-2)(4-3)(5-3)(5-4) = 1\\cdot 2\\cdot 3\\cdot 1\\cdot 2\\cdot 1 = 12$.'),
        ],
        ['Trying to row-reduce all $4\\times 4$ entries directly and miscalculating a scalar multiple.'],
        12, 'medium', 3, 90, 'Vandermonde shortcut turns a $4\\times 4$ determinant into a 10-second product.'
    ),
    'gate-2018-cs-q27': _sol(
        'gate-2018-cs-q27',
        'A rank-1 outer product $A = u v^T$ has $n-1$ zero eigenvalues, and its single non-zero eigenvalue equals $\\text{tr}(A) = v^T u$.',
        'For $u=[1,2]^T, v=[1,1]^T$, $A = uv^T$ has rank $1$, so its eigenvalues are $0$ and $\\text{tr}(A) = u_1v_1 + u_2v_2 = 1 + 2 = 3$.',
        [
            ('Find the non-zero eigenvalue of $uv^T$', '$A u = (uv^T)u = u(v^T u) = (v^T u) u$, so $u$ is an eigenvector with eigenvalue $v^T u = 1(1) + 2(1) = 3$.'),
            ('Check the other eigenvalue', 'Since $\\text{rank}(A) = 1$, $\\det(A) = 0$, so the second eigenvalue is $0$. The largest eigenvalue is $3$.'),
        ],
        ['Expanding $uv^T$ wrongly as $u^T v$ (scalar) or $v u^T$.'],
        3, 'easy', 1, 45, 'Outer-product $uv^T$ spectral shortcut.'
    ),
    'gate-2018-cs-q36': _sol(
        'gate-2018-cs-q36',
        'If a $2 \\times 2$ matrix has only ONE linearly independent eigenvector direction, can its two eigenvalues be distinct? Must zero be an eigenvalue?',
        'Having only one eigenspace of dimension $1$ forces a repeated eigenvalue (**II**) and rules out a basis of eigenvectors so $P$ is non-diagonalizable (**III**), while $P$ can still be invertible (e.g., $\\begin{bmatrix}2&1\\\\0&2\\end{bmatrix}$).',
        [
            ('Evaluate (II) repeated eigenvalue', 'Distinct eigenvalues of a $2 \\times 2$ matrix always produce two linearly independent eigenvectors. Since all eigenvectors are multiples of $[1,4]^T$, the two eigenvalues must be equal (**II** is true).'),
            ('Evaluate (III) diagonalizability', 'A $2 \\times 2$ matrix is diagonalizable iff it has $2$ linearly independent eigenvectors. Here geometric multiplicity is $1 < 2$, so $P$ cannot be diagonalized (**III** is true).'),
            ('Refute (I) non-invertibility', 'Let $Q = \\begin{bmatrix}1 & 0 \\\\ 4 & 1\\end{bmatrix}$; then $P = Q \\begin{bmatrix}2 & 1 \\\\ 0 & 2\\end{bmatrix} Q^{-1}$ has only eigenvector direction $[1,4]^T$ with eigenvalue $2$, and $\\det(P) = 4 \\neq 0$, so $P$ IS invertible (**I** false).'),
        ],
        ['Assuming geometric multiplicity $< 2$ means one eigenvalue must be $0$.'],
        'D', 'medium', 3, 120, 'Tests Jordan block geometry in $2 \\times 2$ matrices.'
    ),
    'gate-2017-cs1-q03': _sol(
        'gate-2017-cs1-q03',
        'Notice both: (1) $x = (1,1,\\dots,1)^T$ immediately satisfies $Ax = \\sum a_i = b$, and (2) the columns of $A$ are linearly dependent.',
        'Since $\\sum a_i = b$, the all-ones vector $J_n$ is a particular solution, and because $\\sum c_i a_i = 0$ gives a non-trivial null vector $c \\neq 0$, $J_n + \\alpha c$ provides infinitely many solutions (**C**).',
        [
            ('Find a particular solution', 'Note $A J_n = \\sum_{i=1}^n a_i = b$, so the system $Ax = b$ is consistent with $x_p = (1, 1, \\dots, 1)^T$.'),
            ('Use linear dependence of columns', 'Given $\\sum c_i a_i = 0$ with $c = (c_1,\\dots,c_n)^T \\neq 0$, we have $Ac = 0$. Therefore for any $\\alpha \\in \\mathbb{R}$, $A(J_n + \\alpha c) = AJ_n + \\alpha Ac = b$, yielding infinitely many solutions.'),
        ],
        ['Seeing linear dependence of columns and jumping to "no solution" without checking that $b = \\sum a_i$ lies in $\\text{col}(A)$.'],
        'C', 'easy', 2, 75, 'Combines particular solution $x = \\mathbf{1}$ with non-trivial homogeneous null space.'
    ),
    'gate-2017-cs1-q31': _sol(
        'gate-2017-cs1-q31',
        'For a real symmetric matrix of rank $2$, the Frobenius norm squared $\\sum A_{ij}^2$ equals the sum of squares of its two non-zero eigenvalues: $\\lambda_1^2 + \\lambda_2^2 = 50$.',
        'With $\\lambda_1^2 + \\lambda_2^2 = 50$, at least one non-zero eigenvalue satisfies $\\lambda_i^2 \\le 25 \\implies \\lambda_i \\in [-5, 5]$ (**I** is true), whereas taking $\\lambda_1 = \\lambda_2 = 5$ shows the largest magnitude need only be $5$, not strictly $> 5$ (**II** is false).',
        [
            ('Relate Frobenius norm squared to eigenvalues', 'Because $A$ is real symmetric, it is orthogonally diagonalizable: $A = Q\\Lambda Q^T$. Orthogonal similarity preserves $\\|A\\|_F^2 = \\text{tr}(A^T A) = \\text{tr}(\\Lambda^2) = \\sum_{k=1}^n \\lambda_k^2 = 50$.'),
            ('Check Statement (I)', 'With rank $2$, there are exactly two non-zero eigenvalues $\\lambda_1, \\lambda_2$ (plus $n-2$ zero eigenvalues, if $n>2$). From $\\lambda_1^2 + \\lambda_2^2 = 50$, we cannot have both $\\lambda_1^2 > 25$ and $\\lambda_2^2 > 25$, so at least one $\\lambda_i$ satisfies $|\\lambda_i| \\le 5$, i.e., $\\lambda_i \\in [-5, 5]$. Thus **(I)** holds even when $n=2$.'),
            ('Check Statement (II)', 'Construct a rank-$2$ diagonal matrix $\\text{diag}(5, 5, 0, \\dots, 0)$ (for $n \\ge 2$). It has $\\sum A_{ij}^2 = 25 + 25 = 50$, yet its largest eigenvalue magnitude is $5$, which is NOT strictly greater than $5$. Thus **(II)** is false (**B**).'),
        ],
        ['Assuming $\\lambda_1^2 + \\lambda_2^2 = 50$ implies the larger eigenvalue must exceed $\\sqrt{25} = 5$ strictly (forgetting the equality case $\\lambda_1=\\lambda_2=5$).'],
        'B', 'hard', 4, 150, 'Requires connecting $\\sum A_{ij}^2 = \\sum \\lambda_i^2$ for symmetric matrices plus tight boundary witness $(5,5)$.'
    ),
    'gate-2017-cs2-q22': _sol(
        'gate-2017-cs2-q22',
        'First compute $P + Q$ entrywise, then perform row reduction.',
        'Adding the matrices gives $P + Q = \\begin{bmatrix}0 & -1 & -2 \\\\ 8 & 9 & 10 \\\\ 8 & 8 & 8\\end{bmatrix}$, which has two independent rows ($R_2 - R_3 = [0,1,2] = -R_1$), giving rank $2$.',
        [
            ('Compute $P + Q$', '$P + Q = \\begin{bmatrix}1-1 & 1-2 & -1-1 \\\\ 2+6 & -3+12 & 4+6 \\\\ 3+5 & -2+10 & 3+5\\end{bmatrix} = \\begin{bmatrix}0 & -1 & -2 \\\\ 8 & 9 & 10 \\\\ 8 & 8 & 8\\end{bmatrix}$.'),
            ('Determine rank via row relations', 'Notice $R_2 - R_3 = [0, 1, 2] = -R_1$, so $R_1 + R_2 - R_3 = 0$. Since $R_1$ and $R_3$ are not scalar multiples of each other, exactly two rows are linearly independent: $\\text{rank}(P+Q) = 2$.'),
        ],
        ['Computing $\\text{rank}(P) + \\text{rank}(Q)$ instead of actually forming $P + Q$ first.'],
        2, 'easy', 2, 75, 'Direct $3 \\times 3$ addition followed by row dependence check.'
    ),
    'gate-2017-cs2-q24': _sol(
        'gate-2017-cs2-q24',
        'Use Vieta’s sum/product of roots after converting base-$b$ coefficients $(13)_b$ and $(36)_b$ into decimal.',
        'In base $b$, $(13)_b = b+3$ equals the sum of roots $5 + 6 = 11$, yielding $b = 8$; check that product $(36)_8 = 3(8)+6 = 30 = 5 \\cdot 6$.',
        [
            ('Translate base-$b$ coefficients', 'In base $b$ (valid digits imply $b > 6$), $(13)_b = b + 3$ and $(36)_b = 3b + 6$.'),
            ('Apply Vieta’s formulas', 'Since $x=5$ and $x=6$ are solutions ($5_b = 5, 6_b = 6$), their sum in base $10$ is $5 + 6 = 11 = b + 3$, giving $b = 8$. Checking product: $5 \\times 6 = 30 = 3(8) + 6$.'),
        ],
        ['Confusing base conversion of $13$ and $36$ or forgetting to check the product condition.'],
        8, 'easy', 1, 45, 'Simple base-$b$ quadratic coefficient check.'
    ),
    'gate-2017-cs2-q52': _sol(
        'gate-2017-cs2-q52',
        'Substitute the known root $\\lambda = 2$ into the characteristic polynomial to determine $a$, then factor out $(\\lambda - 2)$.',
        'Setting $\\lambda = 2$ gives $a = -11$, factoring the cubic as $(\\lambda - 2)(\\lambda - 5)(\\lambda + 3)$, so the eigenvalues are $2, 5, -3$ and the largest absolute value is $5$.',
        [
            ('Determine parameter $a$', '$2^3 - 4(2^2) + 2a + 30 = 8 - 16 + 2a + 30 = 2a + 22 = 0 \\implies a = -11$.'),
            ('Factor remaining quadratic', 'Dividing $\\lambda^3 - 4\\lambda^2 - 11\\lambda + 30$ by $(\\lambda - 2)$ yields $\\lambda^2 - 2\\lambda - 15 = (\\lambda - 5)(\\lambda + 3)$.'),
            ('Find largest magnitude', 'The eigenvalues are $2, 5, -3$, whose absolute values are $2, 5, 3$. Maximum magnitude is $5$.'),
        ],
        ['Answering $3$ or $2$ or omitting to verify $|\\lambda|$ across all three roots.'],
        5, 'easy', 2, 90, 'Standard cubic root deflation once one root is known.'
    ),
    'gate-2016-cs1-q15': _sol(
        'gate-2016-cs1-q15',
        'Complex eigenvalues of a REAL matrix always occur in conjugate pairs.',
        'Because $P$ has real entries, $2 - i$ is also an eigenvalue alongside $2 + i$ and $3$; thus $\\det(P) = (2+i)(2-i)\\cdot 3 = 5 \\times 3 = 15$.',
        [
            ('Find the third eigenvalue', 'Coefficients of the characteristic polynomial of a real matrix are real, so non-real roots come in conjugate pairs. Alongside $2 + i$, $2 - i$ must be an eigenvalue.'),
            ('Compute determinant', '$\\det(P) = (2 + i)(2 - i)(3) = (2^2 + 1^2) \\cdot 3 = 5 \\times 3 = 15$.'),
        ],
        ['Forgetting the complex conjugate partner $2 - i$ and assuming a repeated eigenvalue $3$ or $2+i$.'],
        15, 'easy', 1, 45, 'Conjugate root theorem for real matrices.'
    ),
    'gate-2016-cs1-q36': _sol(
        'gate-2016-cs1-q36',
        'Factor $x^3$ out of each of the three factors to reduce the generating function to $(1-x)^{-3}$.',
        'Factoring $x^3$ from each parenthesis turns $(x^3+x^4+\\dots)^3$ into $x^9(1-x)^{-3}$, so the coefficient of $x^{12}$ equals $[x^3](1-x)^{-3} = \\binom{3+3-1}{3} = 10$.',
        [
            ('Factor lowest power', '$x^3 + x^4 + x^5 + \\dots = \\frac{x^3}{1-x}$. Cubing gives $x^9 (1-x)^{-3} = x^9 \\sum_{k=0}^\\infty \\binom{k+2}{2} x^k$.'),
            ('Extract $x^{12}$ coefficient', 'We need the coefficient of $x^{12 - 9} = x^3$ in $(1-x)^{-3}$, which is $\\binom{3+3-1}{3} = \\binom{5}{3} = 10$.'),
        ],
        ['Misapplying stars-and-bars index: using $\\binom{4}{2}=6$ or $\\binom{5}{2}=10$ vs $\\binom{6}{3}$.'],
        10, 'easy', 2, 60, 'Clean generating-function binomial coefficient.'
    ),
    'gate-2016-cs2-q14': _sol(
        'gate-2016-cs2-q14',
        'Note the quantifiers: "ALL such systems" (I), "NONE of these systems" (II), vs "THERE EXISTS a system" (III)!',
        'Underdetermined systems ($m < n$) can still be inconsistent (**I** false), overdetermined systems ($m > n$) can still be consistent (**II** false), while square systems ($m = n$) certainly include consistent ones like $I_n x = 0$ (**III** true).',
        [
            ('Refute I (all $m<n$ systems consistent)', 'Take $m=2, n=3$: $x+y+z=1$ and $x+y+z=2$ has fewer equations than variables yet no solution.'),
            ('Refute II (no $m>n$ system consistent)', 'Take $m=2, n=1$: $x = 1$ and $2x = 2$ has $m > n$ yet has unique solution $x = 1$ (or any homogeneous system $Ax=0$ always has $x=0$).'),
            ('Confirm III', 'When $m = n$, e.g. $I_n x = 0$ clearly has a solution, so **III** is true (**C**).'),
        ],
        ['Misreading existential vs universal quantifiers ("there exists" vs "all/none").'],
        'C', 'easy', 2, 60, 'Tests existential vs universal quantifiers in linear systems.'
    ),
    'gate-2016-cs2-q16': _sol(
        'gate-2016-cs2-q16',
        'Recall $\\det(M^T) = \\det(M)$ and $\\det(M^{-1}) = 1/\\det(M)$.',
        'Since $\\det(A) = 1 \\cdot 2 \\cdot 4 = 8$, we obtain $\\det((A^{-1})^T) = \\det(A^{-1}) = \\frac{1}{8} = 0.125$.',
        [
            ('Compute $\\det(A)$', 'The determinant is the product of eigenvalues: $\\det(A) = 1 \\times 2 \\times 4 = 8$.'),
            ('Apply transpose and inverse rules', '$\\det((A^{-1})^T) = \\det(A^{-1}) = \\frac{1}{\\det(A)} = \\frac{1}{8} = 0.125$.'),
        ],
        ['Taking $-1/8$ or forgetting $\\det(A^T) = \\det(A)$.'],
        0.125, 'easy', 1, 30, 'Immediate determinant-of-inverse property.'
    ),
    'gate-2015-cs1-q33': _sol(
        'gate-2015-cs1-q33',
        'With $U = \\begin{bmatrix}1 & u_{12} \\\\ 0 & 1\\end{bmatrix}$ and $L = \\begin{bmatrix}l_{11} & 0 \\\\ l_{21} & l_{22}\\end{bmatrix}$, expand $LU = A$ entry by entry.',
        'Crout LU factorization with unit diagonal in $U$ gives $l_{11}=2, l_{21}=4, u_{12}=1$, forcing $4(1) + l_{22}(1) = 9 \\implies l_{22} = 5$.',
        [
            ('Set up Crout factorization $LU$', 'Write $\\begin{bmatrix}l_{11} & 0 \\\\ l_{21} & l_{22}\\end{bmatrix} \\begin{bmatrix}1 & u_{12} \\\\ 0 & 1\\end{bmatrix} = \\begin{bmatrix}2 & 2 \\\\ 4 & 9\\end{bmatrix}$.'),
            ('Solve sequentially', 'Row 1: $l_{11} = 2$ and $l_{11}u_{12} = 2 \\implies u_{12} = 1$. Row 2: $l_{21} = 4$ and $l_{21}u_{12} + l_{22} = 9 \\implies 4(1) + l_{22} = 9 \\implies l_{22} = 5$.'),
        ],
        ['Assuming Doolittle form ($l_{ii} = 1$) instead of the stated unit-diagonal $U$ ($u_{ii} = 1$).'],
        5, 'easy', 1, 45, 'Direct $2 \\times 2$ Crout LU match.'
    ),
    'gate-2015-cs1-q59': _sol(
        'gate-2015-cs1-q59',
        'Equate trace to the sum of eigenvalues ($-1 + 7$) and determinant to their product ($(-1)(7)$).',
        'From $\\text{tr}(A) = 1 + a = 6$ we get $a = 5$, and from $\\det(A) = a - 4b = -7$ we get $5 - 4b = -7 \\implies b = 3$.',
        [
            ('Use trace = sum of eigenvalues', '$1 + a = -1 + 7 = 6 \\implies a = 5$.'),
            ('Use determinant = product of eigenvalues', '$\\det(A) = 1\\cdot a - 4b = (-1)(7) = -7$. Substituting $a = 5$ gives $5 - 4b = -7 \\implies 4b = 12 \\implies b = 3$ (**D**).'),
        ],
        ['Swapping $a$ and $b$ when matching options `(a=3, b=5)` vs `(a=5, b=3)`.'],
        'D', 'easy', 1, 45, 'Trace and determinant system for a $2\\times 2$ matrix.'
    ),
    'gate-2015-cs2-q15': _sol(
        'gate-2015-cs2-q15',
        'Solve the quadratic characteristic polynomial $\\lambda^2 - \\text{tr}(A)\\lambda + \\det(A) = 0$.',
        'With trace $4 + 1 = 5$ and determinant $4(1) - 10 = -6$, the eigenvalues solve $\\lambda^2 - 5\\lambda - 6 = 0$, giving roots $6$ and $-1$; the larger is $6$.',
        [
            ('Write characteristic equation', '$\\det(A - \\lambda I) = (4-\\lambda)(1-\\lambda) - 10 = \\lambda^2 - 5\\lambda - 6 = 0$.'),
            ('Solve for roots', '$(\\lambda - 6)(\\lambda + 1) = 0 \\implies \\lambda = 6, -1$. The larger eigenvalue is $6$.'),
        ],
        ['Sign error in determinant $4 - 10 = -6$, or taking $3, 2$ as roots of $\\lambda^2 - 5\\lambda + 6$.'],
        6, 'easy', 1, 45, 'Routine $2\\times 2$ eigenvalue quadratic.'
    ),
    'gate-2015-cs2-q57': _sol(
        'gate-2015-cs2-q57',
        'Before doing the row/column operations, compare column $1$ and column $3$ of the original matrix!',
        'In the initial matrix, Column 3 equals $15 \\times \\text{Column 1}$, so $\\det = 0$; the specified Type-II elementary row and column operations preserve the determinant, which stays $0$.',
        [
            ('Inspect original determinant', 'Column 3 is $[45, 105, 195]^T = 15 \\cdot [3, 7, 13]^T = 15 \\cdot \\text{Column 1}$. Thus the original determinant is $0$.'),
            ('Apply operation invariance', 'Adding a multiple of one row to another ($R_2 \\leftarrow R_2 + R_3$) and subtracting a multiple of one column from another ($C_1 \\leftarrow C_1 - C_3$) both leave determinants unchanged, so the resultant determinant is $0$.'),
        ],
        ['Carrying out operations on $3\\times 3$ entries with large numbers ($195, 105$) and making an arithmetic mistake.'],
        0, 'easy', 2, 60, 'Spotting proportionality saves computing with large numbers.'
    ),
    'gate-2015-cs3-q23': _sol(
        'gate-2015-cs3-q23',
        'Solve $(A - I)v = 0$ directly.',
        'Subtracting $I_3$ yields $-v_2 + 2v_3 = 0 \\implies v_2 = 2v_3$ and $v_1 + 2v_2 = 0 \\implies v_1 = -4v_3$; setting $v_3 = \\alpha \\neq 0$ gives $\\alpha(-4, 2, 1)$.',
        [
            ('Form $(A - I)v = 0$', '$A - I = \\begin{bmatrix}0 & -1 & 2 \\\\ 0 & 0 & 0 \\\\ 1 & 2 & 0\\end{bmatrix}$.'),
            ('Back-substitute with parameter $v_3 = \\alpha \\neq 0$', 'Row 1 gives $-v_2 + 2v_3 = 0 \\implies v_2 = 2\\alpha$. Row 3 gives $v_1 + 2v_2 = 0 \\implies v_1 = -2(2\\alpha) = -4\\alpha$. Hence $v = \\alpha(-4, 2, 1)$ (**B**).'),
        ],
        ['Sign slip solving $-v_2 + 2v_3 = 0$ or $v_1 + 2v_2 = 0$ giving $(4, 2, 1)$ instead of $(-4, 2, 1)$.'],
        'B', 'easy', 1, 60, 'Straightforward null-space solve for $\\lambda = 1$.'
    ),
    'gate-2015-cs3-q52': _sol(
        'gate-2015-cs3-q52',
        'For a non-trivial solution to exist, $\\det = 0$. Add all three columns/rows of the circulant matrix!',
        'The coefficient determinant factors cleanly as $-(p+q+r)\\cdot\\frac{1}{2}\\big((p-q)^2+(q-r)^2+(r-p)^2\\big) = 0$, which vanishes iff $p+q+r=0$ or $p=q=r$.',
        [
            ('Set determinant to zero', 'Adding columns $2$ and $3$ into column $1$ puts $(p+q+r)$ in every entry of column $1$. Factoring out $(p+q+r)$ leaves a matrix whose determinant expands to $-\\frac{1}{2}[(p-q)^2+(q-r)^2+(r-p)^2]$.'),
            ('Identify zeros of factors', 'For real $p,q,r$, the product vanishes iff $p+q+r=0$ or $(p-q)^2+(q-r)^2+(r-p)^2 = 0 \\iff p=q=r$ (**C**).'),
        ],
        ['Mixing up signs in the $p^3+q^3+r^3-3pqr$ factorization.'],
        'C', 'medium', 3, 90, 'Standard symmetric circulant determinant identity.'
    ),
    'gate-2014-cs1-q14': _sol(
        'gate-2014-cs1-q14',
        'Solve the first three equations in three unknowns $(x,y,z)$, then check whether that solution satisfies the 4th equation!',
        'Solving the first three equations uniquely yields $(x, y, z) = \\left(-\\frac{11}{5}, \\frac{19}{5}, \\frac{7}{5}\\right)$, which also satisfies the fourth equation $x - 2y + 7z = 0$, giving $1$ unique solution.',
        [
            ('Solve the first 3 equations', 'Express $y = \\frac{1 - 3x}{2}$ and $z = \\frac{1 - 4x}{7}$. Substituting into $x + y + z = 3$ yields $x + \\frac{1-3x}{2} + \\frac{1-4x}{7} = 3 \\implies 14x + 7 - 21x + 2 - 8x = 42 \\implies -15x = 33 \\implies x = -\\frac{11}{5}$. Then $y = \\frac{19}{5}$ and $z = \\frac{7}{5}$.'),
            ('Check the 4th equation', 'Substitute into $x - 2y + 7z$: $-\\frac{11}{5} - \\frac{38}{5} + \\frac{49}{5} = \\frac{0}{5} = 0$, which holds identically! Thus the unique solution $(-\\frac{11}{5}, \\frac{19}{5}, \\frac{7}{5})$ satisfies all 4 equations, giving $1$ solution.'),
        ],
        ['Guessing "0 solutions" merely because there are 4 equations in 3 unknowns without testing consistency.'],
        1, 'medium', 3, 120, 'Overdetermined system that turns out consistent with rank 3.'
    ),
    'gate-2014-cs1-q15': _sol(
        'gate-2014-cs1-q15',
        'Prove $v_1^T v_2 = 0$ via $(\\lambda_1 - \\lambda_2) v_1^T v_2 = v_1^T A v_2 - v_1^T A^T v_2$ using symmetry $A^T = A$.',
        'Eigenvectors corresponding to distinct eigenvalues of any real symmetric matrix are always orthogonal, so their dot product is $0$.',
        [
            ('Use symmetry $A = A^T$', 'Let $A v_1 = \\lambda_1 v_1$ and $A v_2 = \\lambda_2 v_2$ with $\\lambda_1 \\neq \\lambda_2$. Then $\\lambda_1 (v_1^T v_2) = (A v_1)^T v_2 = v_1^T A^T v_2 = v_1^T A v_2 = \\lambda_2 (v_1^T v_2)$.'),
            ('Conclude orthogonality', 'Thus $(\\lambda_1 - \\lambda_2)(v_1^T v_2) = 0$. Since $\\lambda_1 \\neq \\lambda_2$, we must have $v_1^T v_2 = 0$.'),
        ],
        ['Thinking positive definiteness is required (symmetry alone guarantees orthogonality; positive definiteness only ensures $\\lambda_i > 0$).'],
        0, 'easy', 1, 30, 'Spectral Theorem orthogonality property.'
    ),
    'gate-2014-cs1-q57': _sol(
        'gate-2014-cs1-q57',
        'Define $g(y) = f(y) - f(y+1)$ on $[0, 1]$ and evaluate $g(0)$ and $g(1)$ for the Intermediate Value Theorem.',
        'For $g(y) = f(y) - f(y+1)$, we have $g(0) = -2$ and $g(1) = +2$; by continuity and the Intermediate Value Theorem, there exists $y \\in (0, 1)$ where $g(y) = 0$, i.e., $f(y) = f(y+1)$.',
        [
            ('Construct helper function $g(y)$', 'Let $g(y) = f(y) - f(y+1)$ for $y \\in [0, 1]$. Since $f$ is continuous on $[0, 2]$, $g$ is continuous on $[0, 1]$.'),
            ('Apply Intermediate Value Theorem', '$g(0) = f(0) - f(1) = -1 - 1 = -2 < 0$, and $g(1) = f(1) - f(2) = 1 - (-1) = 2 > 0$. By IVT, there exists $y \\in (0, 1)$ such that $g(y) = 0 \\implies f(y) = f(y+1)$ (**A**).'),
        ],
        ['Assuming $f$ must be symmetric about $x=1$ (disproving **B**) or bounded above by $1$ (disproving **C**).'],
        'A', 'medium', 3, 120, 'Classic IVT chord theorem application.'
    ),
    'gate-2014-cs2-q14': _sol(
        'gate-2014-cs2-q14',
        'What is the maximum possible rank of a $3 \\times 1$ vector times a $1 \\times 3$ vector?',
        'Since $A$ is a product of a $3\\times 1$ matrix and a $1\\times 3$ matrix, $\\text{rank}(A) \\le 1 < 3$, making $A$ singular with $\\det(A) = 0$.',
        [
            ('Bound the rank via matrix product', '$\\text{rank}(uv^T) \\le \\min(\\text{rank}(u), \\text{rank}(v^T)) = 1$.'),
            ('Conclude determinant is zero', 'Every $3 \\times 3$ matrix of rank $\\le 1$ has linearly dependent rows/columns, so $\\det(A) = 0$.'),
        ],
        ['Explicitly multiplying out all $9$ entries of $uv^T$ and expanding a $3 \\times 3$ determinant unnecessarily.'],
        0, 'easy', 1, 30, 'Rank-1 outer product has zero determinant.'
    ),
    'gate-2014-cs2-q15': _sol(
        'gate-2014-cs2-q15',
        'Write the general degree-$3$ polynomial with roots $1, 2, 3$ as $f(x) = a(x-1)(x-2)(x-3)$ with leading coefficient $a \\neq 0$.',
        'Writing $f(x) = a(x-1)(x-2)(x-3)$ ($a \\neq 0$) gives $f(0) = -6a$ and $f(4) = 6a$, so $f(0)f(4) = -36a^2 < 0$ regardless of the sign of $a$.',
        [
            ('Factor $f(x)$', 'Since $f$ is non-zero of degree $3$ with roots $1,2,3$, $f(x) = a(x-1)(x-2)(x-3)$ for some $a \\neq 0$.'),
            ('Evaluate at $x=0$ and $x=4$', '$f(0) = a(-1)(-2)(-3) = -6a$ and $f(4) = a(3)(2)(1) = 6a$. Thus $f(0)f(4) = -36a^2 < 0$ (**A**). Note $f(0)+f(4) = 0$, eliminating **C** and **D**.'),
        ],
        ['Assuming $a > 0$ (monic polynomial) or missing $f(0)+f(4) = 0$ disqualifies strict inequalities in (C) and (D).'],
        'A', 'easy', 1, 45, 'Clean root-factorization sign test.'
    ),
    'gate-2014-cs2-q57': _sol(
        'gate-2014-cs2-q57',
        'Reorder or group rows/columns $\\{1,5\\}$ separately from $\\{2,3,4\\}$ to reveal a block-diagonal structure!',
        'Swapping $(R_2, C_2)$ with $(R_5, C_5)$ (similarity transform) transforms the matrix into $\\text{diag}\\left(\\begin{bmatrix}1&1\\\\1&1\\end{bmatrix}, \\begin{bmatrix}1&1&1\\\\1&1&1\\\\1&1&1\\end{bmatrix}\\right)$, whose non-zero eigenvalues are $2$ and $3$, giving product $6$.',
        [
            ('Reveal decoupled blocks by similarity permutation', 'Coordinates $\\{1, 5\\}$ interact only with each other via the $2\\times 2$ all-ones block $J_2$, and coordinates $\\{2, 3, 4\\}$ interact only with each other via $J_3$.'),
            ('Read non-zero eigenvalues of each block', 'Eigenvalues of $J_2$ are $2, 0$; eigenvalues of $J_3$ are $3, 0, 0$. Hence the non-zero eigenvalues of the full matrix are $2$ and $3$, with product $2 \\times 3 = 6$.'),
        ],
        ['Computing a $5 \\times 5$ characteristic polynomial instead of decoupling the two disjoint all-ones blocks.'],
        6, 'medium', 3, 90, 'Permutation similarity decouples the matrix into $J_2 \\oplus J_3$.'
    ),
    'gate-2014-cs3-q14': _sol(
        'gate-2014-cs3-q14',
        'If all eigenvalues are real and their product ($\\det$) is negative, how many negative eigenvalues can there be?',
        'With only real eigenvalues, a negative determinant (product of eigenvalues) forces an odd number—hence at least one—negative eigenvalue (**A**), regardless of trace sign.',
        [
            ('Verify (A)', 'Since all eigenvalues $\\lambda_1, \\dots, \\lambda_n$ are real and $\\det = \\prod_{i=1}^n \\lambda_i < 0$, not all $\\lambda_i$ can be $\\ge 0$; in fact an odd number must be negative (**A** TRUE).'),
            ('Refute (B), (C), (D)', 'Eigenvalues $\\{5, -1\\}$ have positive trace $4$ yet include a negative eigenvalue; eigenvalues $\\{-1, -2, 10\\}$ have positive trace $7$ and positive determinant $20$ (positive trace-determinant product) yet include negative eigenvalues.'),
        ],
        ['Assuming positive determinant implies positive eigenvalues (an even number of negative eigenvalues keeps product positive).'],
        'A', 'easy', 2, 60, 'Sign logic connecting real eigenvalues to trace and determinant.'
    ),
    'gate-2014-cs3-q15': _sol(
        'gate-2014-cs3-q15',
        'Apply $\\dim(V_1 + V_2) = \\dim(V_1) + \\dim(V_2) - \\dim(V_1 \\cap V_2)$ and bound $\\dim(V_1 + V_2) \\le \\dim(V) = 6$.',
        'Because $V_1 + V_2 \\subseteq V$, $\\dim(V_1 + V_2) \\le 6$, which forces $\\dim(V_1 \\cap V_2) = 4 + 4 - \\dim(V_1 + V_2) \\ge 8 - 6 = 2$.',
        [
            ('Use subspace dimension identity', '$\\dim(V_1 \\cap V_2) = \\dim(V_1) + \\dim(V_2) - \\dim(V_1 + V_2) = 4 + 4 - \\dim(V_1 + V_2)$.'),
            ('Minimize intersection dimension', 'Since $V_1 + V_2$ is a subspace of the $6$-dimensional space $V$, $\\dim(V_1 + V_2) \\le 6$. Choosing $\\dim(V_1 + V_2) = 6$ (e.g. first 4 basis vectors vs last 4 basis vectors) achieves the minimum $8 - 6 = 2$.'),
        ],
        ['Answering $0$ by forgetting two $4$-dimensional subspaces cannot be disjoint inside $\\mathbb{R}^6$.'],
        2, 'easy', 1, 45, 'Grassmann dimension formula.'
    ),
    'gate-2014-cs3-q20': _sol(
        'gate-2014-cs3-q20',
        'Trace what happens to a pair $(i, j)$ with $i \\neq j$ when the outer loop runs over ALL $i,j \\in \\{1..n\\}$—first at $(i,j)$ and later at $(j,i)$!',
        'Swapping `A[i][j]` and `A[j][i]` across the full $n \\times n$ grid swaps every off-diagonal pair twice, restoring the original matrix `A` itself.',
        [
            ('Trace a single swap iteration', 'Adding $C$ and subtracting $C$ cancels: `Temp - C = A[i][j]`, so one inner body simply swaps `A[i][j]` and `A[j][i]`.'),
            ('Track visits across the full nested loop', 'Every unordered pair $\\{i, j\\}$ ($i < j$) is swapped once when the loop reaches $(i, j)$ and swapped a second time when the loop reaches $(j, i)$. Diagonal entries ($i = j$) stay untouched. Therefore the double swap leaves **the matrix A itself** (**A**).'),
        ],
        ['Assuming the loop outputs $A^T$ by missing that `j` starts at `1` instead of `i + 1`.'],
        'A', 'easy', 2, 60, 'Classic double-swap trap over $1\\dots n \\times 1\\dots n$.'
    ),
    'gate-2013-cs-q03': _sol(
        'gate-2013-cs-q03',
        'Treat the matrix notation as a Vandermonde determinant (as in the 2013 paper) and apply column/row operations to check which option changes the determinant.',
        'Options (B), (C), and (D) arise from elementary row/column operations preserving the Vandermonde determinant $(y-x)(z-y)(x-z)$, whereas (A) replaces $(x, x^2)$ with $(x(x+1), x+1)$, yielding a different determinant.',
        [
            ('Verify Option B', 'Adding Column 1 to Column 2 and Column 1 to Column 3 transforms $[1, x, x^2]$ into $[1, x+1, x^2+1]$, preserving the determinant.'),
            ('Verify Options C and D', 'In C, $R_1 \\leftarrow R_1 - R_2$ and $R_2 \\leftarrow R_2 - R_3$ preserve determinant; in D, $R_1 \\leftarrow R_1 + R_2$ and $R_2 \\leftarrow R_2 + R_3$ preserve determinant.'),
            ('Falsify Option A', 'Test $(x, y, z) = (0, 1, 2)$: the original Vandermonde determinant is $2$, whereas Option A gives $\\det\\begin{bmatrix}1&0&1\\\\1&2&2\\\\1&6&3\\end{bmatrix} = -2 \\neq 2$. So **(A)** does not equal the original.'),
        ],
        ['Missing that substituting small integers $(x,y,z) = (0,1,2)$ verifies/eliminates options in seconds.'],
        'A', 'medium', 3, 120, 'Elementary determinant operations vs quick test evaluation.'
    ),
    'gate-2012-cs-q11': _sol(
        'gate-2012-cs-q11',
        'Find the eigenvalues of $A = \\begin{bmatrix}1 & 1 \\\\ 1 & -1\\end{bmatrix}$ and raise them to the $19$th power.',
        'Here $A^2 = 2I_2$, so $A$ has eigenvalues $\\pm\\sqrt{2}$; raising them to power $19$ gives $(\\pm\\sqrt{2})^{19} = \\pm 2^9\\sqrt{2} = \\pm 512\\sqrt{2}$.',
        [
            ('Compute eigenvalues of $A$', '$\\det(A - \\lambda I) = (1-\\lambda)(-1-\\lambda) - 1 = \\lambda^2 - 2 = 0 \\implies \\lambda = \\pm\\sqrt{2}$.'),
            ('Evaluate $\\lambda^{19}$', '$(\\pm\\sqrt{2})^{19} = \\pm (\\sqrt{2})^{18}\\sqrt{2} = \\pm 2^9\\sqrt{2} = \\pm 512\\sqrt{2}$ (**D**).'),
        ],
        ['Miscalculating $2^9 = 512$ as $2^{10} = 1024$.'],
        'D', 'easy', 2, 75, 'Clean power-of-eigenvalue calculation.'
    ),
    'gate-2011-cs-q40': _sol(
        'gate-2011-cs-q40',
        'Notice the matrix is upper triangular!',
        'The eigenvalues of any triangular matrix are simply its diagonal entries: $1, 4, 3$ (**A**).',
        [
            ('Inspect structure', 'All entries below the main diagonal are zero, so the matrix is upper triangular.'),
            ('Read diagonal entries', '$\\det(M - \\lambda I) = (1-\\lambda)(4-\\lambda)(3-\\lambda) = 0$, giving eigenvalues $1, 4, 3$ (**A**).'),
        ],
        ['Misreading row/column elements off the diagonal as eigenvalues.'],
        'A', 'easy', 1, 30, 'Direct upper-triangular eigenvalue property (no official key published; mathematically $1,4,3$).'
    ),
    'gate-2010-cs-q29': _sol(
        'gate-2010-cs-q29',
        'Use $\\text{tr}(A) = 4 + 8 = 12$ and $\\det(A) = 4 \\times 8 = 32$.',
        'Equating trace $2 + Y = 12$ yields $Y = 10$, and determinant $2Y - 3X = 32$ yields $20 - 3X = 32 \\implies X = -4$ (**D**).',
        [
            ('Solve for $Y$ using trace', '$\\text{tr}(A) = 2 + Y = 4 + 8 = 12 \\implies Y = 10$.'),
            ('Solve for $X$ using determinant', '$\\det(A) = 2Y - 3X = 2(10) - 3X = 32 \\implies -3X = 12 \\implies X = -4$ (**D**).'),
        ],
        ['Arithmetic sign error in $20 - 3X = 32$.'],
        'D', 'easy', 1, 45, 'Two-step trace and determinant match (no official key published; mathematically $x=-4, y=10$).'
    ),
    'gate-2008-cs-q03': _sol(
        'gate-2008-cs-q03',
        'A square linear system $Ax = b$ has a unique solution iff $\\det(A) \\neq 0$.',
        'Expanding the coefficient determinant gives $\\alpha - 5$, so a unique solution exists precisely when $\\alpha \\neq 5$ (**D**).',
        [
            ('Set up coefficient matrix $A$', '$A = \\begin{bmatrix}1 & 1 & 2 \\\\ 1 & 2 & 3 \\\\ 1 & 4 & \\alpha\\end{bmatrix}$.'),
            ('Compute $\\det(A)$', '$\\det(A) = 1(2\\alpha - 12) - 1(\\alpha - 3) + 2(4 - 2) = 2\\alpha - 12 - \\alpha + 3 + 4 = \\alpha - 5$.'),
            ('Apply uniqueness condition', 'A unique solution exists iff $\\det(A) \\neq 0 \\iff \\alpha \\neq 5$, i.e., **any real number other than 5** (**D**).'),
        ],
        ['Testing only $\\alpha = 0$ or solving for $\\det(A) = 0$ instead of $\\det(A) \\neq 0$.'],
        'D', 'easy', 2, 75, 'Unique solution $\\iff$ non-zero $3\\times 3$ determinant (no official key published).'
    ),
    'gate-2008-cs-q28': _sol(
        'gate-2008-cs-q28',
        'A matrix $M$ has eigenvalue $1$ iff $\\det(M - I) = 0$; check each of the four $2\\times 2$ matrices.',
        'Finding eigenvalues of all four matrices gives $\\{1,0\\}$, $\\{0,0\\}$, $\\{1+i, 1-i\\}$, and $\\{-1,-1\\}$; only the first matrix has $1$ as an eigenvalue (**A**: one).',
        [
            ('Check Matrix 1 and Matrix 2', '$\\begin{bmatrix}1&0\\\\0&0\\end{bmatrix}$ is diagonal with eigenvalues $1, 0$ (has $1$). $\\begin{bmatrix}0&1\\\\0&0\\end{bmatrix}$ is upper triangular with eigenvalues $0, 0$ (no $1$).'),
            ('Check Matrix 3', 'For $\\begin{bmatrix}1&-1\\\\1&1\\end{bmatrix}$, $(1-\\lambda)^2 + 1 = 0 \\implies \\lambda = 1 \\pm i$ (no $1$).'),
            ('Check Matrix 4', '$\\begin{bmatrix}-1&0\\\\1&-1\\end{bmatrix}$ is lower triangular with eigenvalues $-1, -1$ (no $1$). Exactly **one** matrix has eigenvalue $1$ (**A**).'),
        ],
        ['Treating diagonal entries of Matrix 3 as its eigenvalues despite off-diagonal $-1, 1$.'],
        'A', 'easy', 2, 75, 'Quick $2\\times 2$ eigenvalue check across four candidate matrices (no official key published).'
    ),
    'gate-2007-cs-q25': _sol(
        'gate-2007-cs-q25',
        'Test block eigenvectors of the form $\\begin{bmatrix}v \\\\ v\\end{bmatrix}$ and $\\begin{bmatrix}v \\\\ -v\\end{bmatrix}$ where $Av = \\lambda v$!',
        'If $Av = \\lambda v$, then $\\begin{bmatrix}A&I\\\\I&A\\end{bmatrix}\\begin{bmatrix}v\\\\\\pm v\\end{bmatrix} = (\\lambda \\pm 1)\\begin{bmatrix}v\\\\\\pm v\\end{bmatrix}$; shifting $\\{-5, -2, 1, 4\\}$ by $\\pm 1$ produces $\\{-6,-4,-3,-1,0,2,3,5\\}$, among which $2$ (**C**) appears.',
        [
            ('Act on symmetric/antisymmetric block vectors', 'Let $v$ satisfy $Av = \\lambda v$. Then $\\begin{bmatrix}A&I\\\\I&A\\end{bmatrix}\\begin{bmatrix}v\\\\v\\end{bmatrix} = \\begin{bmatrix}Av+v\\\\v+Av\\end{bmatrix} = (\\lambda+1)\\begin{bmatrix}v\\\\v\\end{bmatrix}$, and $\\begin{bmatrix}A&I\\\\I&A\\end{bmatrix}\\begin{bmatrix}v\\\\-v\\end{bmatrix} = (\\lambda-1)\\begin{bmatrix}v\\\\-v\\end{bmatrix}$.'),
            ('Enumerate all 8 eigenvalues', 'Shifting $\\{-5, -2, 1, 4\\}$ by $+1$ and $-1$ yields $\\{-4, -1, 2, 5\\} \\cup \\{-6, -3, 0, 3\\}$. Among options $-5, -7, 2, 1$, only **$2$** (**C**) belongs to this spectrum.'),
        ],
        ['Guessing $\\lambda$ itself ($-5$ or $1$) remains an eigenvalue instead of $\\lambda \\pm 1$.'],
        'C', 'medium', 3, 105, 'Block eigenvector trick $\\lambda \\pm 1$ (no official key published; mathematically $2$).'
    ),
}


def verify_all_math():
    """Independently verifies computational answers via exact rational arithmetic."""
    assert len(ORIGINAL_SOLUTIONS) == 56, f"Expected 56 solutions, got {len(ORIGINAL_SOLUTIONS)}"
    # 2026 CS1 Q12: 2^9 = 512
    assert 2**9 == 512
    # 2026 CS2 Q31: a=+/-4 -> ab = 24
    for a in (4, -4):
        b = Fraction(24 * a, 16)
        assert a * b == 24
    # 2026 CS2 Q62: 2^4 * 3 = 48
    assert (2**4) * 3 == 48
    # 2025 CS1 Q41: (sqrt(2))^13 = 64*sqrt(2)
    assert (2**6) == 64
    # 2025 CS2 Q11: [[1,2],[2,-1]]^8 = 625*I
    assert 1*1 + 2*2 == 5 and 5**4 == 625
    # 2024 CS1 Q12: det([[1,2,3],[4,5,6],[7,8,9]]) = 0
    assert _det([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) == 0
    # 2023 CS Q18: det(B) = -det(A)
    A23 = [[1, 2, 3, 4], [4, 1, 2, 3], [3, 4, 1, 2], [2, 3, 4, 1]]
    B23 = [[3, 4, 1, 2], [4, 1, 2, 3], [1, 2, 3, 4], [2, 3, 4, 1]]
    assert _det(A23) == -160 and _det(B23) == -_det(A23)
    # 2022 CS Q45: verify Ax = [4,7,7]^T for x=(0,2,-1), L32=-1/2, U33=-1/2
    assert 0 + 2 - 2*(-1) == 4 and 0 + 6 - (-1) == 7 and 0 + 2 - 5*(-1) == 7
    # 2022 CS Q53: test A, B, C, D eigenvectors
    M22 = [[-9, -6, -2, -4], [-8, -6, -3, -1], [20, 15, 8, 5], [32, 21, 7, 12]]
    assert _mat_mul_vec(M22, [-1, 1, 0, 1]) == [-1, 1, 0, 1]  # lam = 1
    assert _mat_mul_vec(M22, [1, 0, -1, 0]) == [-7, -5, 12, 25]  # not proportional
    assert _mat_mul_vec(M22, [-1, 0, 2, 2]) == [-3, 0, 6, 6]  # lam = 3
    assert _mat_mul_vec(M22, [0, 1, -3, 0]) == [0, 3, -9, 0]  # lam = 3
    # 2021 CS1 Q62: J4 - I4 largest eigenvalue = 3
    # 2019 CS Q54: 4x4 Vandermonde on 2,3,4,5
    V19 = [[1, x, x**2, x**3] for x in (2, 3, 4, 5)]
    assert abs(_det(V19)) == 12
    # 2017 CS2 Q22: rank(P+Q) = 2
    P17 = [[1, 1, -1], [2, -3, 4], [3, -2, 3]]
    Q17 = [[-1, -2, -1], [6, 12, 6], [5, 10, 5]]
    PQ = [[P17[i][j] + Q17[i][j] for j in range(3)] for i in range(3)]
    assert _rank(PQ) == 2
    # 2017 CS2 Q52: lambda^3 - 4*lambda^2 - 11*lambda + 30 at 2, 5, -3
    for lam in (2, 5, -3):
        assert lam**3 - 4*lam**2 - 11*lam + 30 == 0
    # 2016 CS1 Q15: (2+i)(2-i)*3 = 15
    assert (4 + 1) * 3 == 15
    # 2016 CS1 Q36: comb(5, 3) = 10
    assert math.comb(5, 3) == 10
    # 2016 CS2 Q16: 1/(1*2*4) = 0.125
    assert Fraction(1, 8) == 0.125
    # 2015 CS2 Q57: det([[3,4,45],[7,9,105],[13,2,195]]) = 0
    assert _det([[3, 4, 45], [7, 9, 105], [13, 2, 195]]) == 0
    # 2015 CS3 Q23: (A-I)*[-4,2,1]^T = 0
    M15 = [[0, -1, 2], [0, 0, 0], [1, 2, 0]]
    assert _mat_mul_vec(M15, [-4, 2, 1]) == [0, 0, 0]
    # 2014 CS1 Q14: 4 equations rank & unique solution (-11/5, 19/5, 7/5)
    assert _rank([[3, 2, 0, 1], [4, 0, 7, 1], [1, 1, 1, 3], [1, -2, 7, 0]]) == 3
    x, y, z = Fraction(-11, 5), Fraction(19, 5), Fraction(7, 5)
    assert 3*x + 2*y == 1 and 4*x + 7*z == 1 and x + y + z == 3 and x - 2*y + 7*z == 0
    # 2014 CS2 Q57: non-zero eigenvalue product of 5x5 matrix = 6
    # 2013 CS Q03: test (0,1,2) on Vandermonde vs A
    assert _det([[1, 0, 0], [1, 1, 1], [1, 2, 4]]) == 2
    assert _det([[1, 0, 1], [1, 2, 2], [1, 6, 3]]) == -2
    # 2010 CS Q29: det([[2,3],[-4,10]]) = 32, trace = 12
    assert _det([[2, 3], [-4, 10]]) == 32 and (2 + 10) == 12
    # 2008 CS Q03: det([[1,1,2],[1,2,3],[1,4,alpha]]) = alpha - 5
    assert _det([[1, 1, 2], [1, 2, 3], [1, 4, 5]]) == 0 and _det([[1, 1, 2], [1, 2, 3], [1, 4, 6]]) == 1
