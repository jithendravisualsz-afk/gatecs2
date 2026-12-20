/**
 * Structured Topic Learning Content
 * Each section has an id and heading (used to auto-generate the Right-hand TOC)
 * and an array of typed blocks:
 *   - paragraph: { type: 'paragraph', text }
 *   - definition: { type: 'definition', term, text }
 *   - equation: { type: 'equation', latex, label? }
 *   - list: { type: 'list', ordered?, items: string[] }
 *   - callout: { type: 'callout', variant: 'concept'|'shortcut'|'mistake'|'tip', title, text }
 *   - example: { type: 'example', title, problem, steps: string[], answer }
 *   - table: { type: 'table', headers: string[], rows: string[][] }
 *   - code: { type: 'code', language, caption?, code }
 *   - diagram: { type: 'diagram', kind: string, caption }
 */

export const TOPIC_CONTENT = {
  'em-la-matrices': {
    summary:
      'Matrices encode linear transformations and structured numerical arrays. In GATE CSE, matrix questions focus on trace identities, transpose/inverse rules, outer-product powers, and eigenvalue-linked special matrix classes.',
    keyTakeaways: [
      'A matrix represents a linear map from $\\mathbb{R}^n$ to $\\mathbb{R}^m$; matrix multiplication corresponds to function composition.',
      'Trace is linear and invariant under cyclic permutations ONLY: $\\text{tr}(ABC) = \\text{tr}(CAB) = \\text{tr}(BCA)$.',
      'Every square matrix splits uniquely into symmetric ($\\frac{1}{2}(A+A^T)$) and skew-symmetric ($\\frac{1}{2}(A-A^T)$) parts.',
      'Idempotent ($A^2 = A$) implies $\\text{rank}(A) = \\text{tr}(A)$; orthogonal ($A^T A = I$) implies $\\det(A) = \\pm 1$.',
    ],
    sections: [
      {
        id: 'matrix-intuition',
        heading: 'Conceptual Intuition & Fundamentals',
        blocks: [
          {
            type: 'callout',
            variant: 'concept',
            title: 'Beginner Intuition: What Is a Matrix Doing?',
            text: 'Instead of viewing an $m \\times n$ matrix $A$ merely as a box of numbers, view it as a machine that transforms vectors $x \\in \\mathbb{R}^n$ into $Ax \\in \\mathbb{R}^m$. The $j$-th column of $A$ is simply where the $j$-th standard unit basis vector $e_j$ lands. Multiplying two matrices $AB$ means applying transformation $B$ first, followed by $A$ — which is why order matters ($AB \\ne BA$ in general).',
          },
          {
            type: 'definition',
            term: 'Matrix, Transpose & Trace',
            text: 'An $m \\times n$ matrix $A = [a_{ij}]$ has $m$ rows and $n$ columns. Its transpose $A^T = [a_{ji}]$ has size $n \\times m$. When $m = n$, $A$ is a square matrix of order $n$, and its trace is the sum of principal diagonal entries: $\\text{tr}(A) = \\sum_{i=1}^n a_{ii}$.',
          },
          {
            type: 'equation',
            latex: '(AB)^T = B^T A^T \\;\\;(\\text{conformable } A,B), \\qquad (AB)^{-1} = B^{-1} A^{-1} \\;\\;(\\text{both square and invertible}), \\qquad \\text{tr}(AB) = \\text{tr}(BA) \\;\\;(A_{m\\times n}, B_{n\\times m})',
            label: 'Core Matrix Identities & Applicability Conditions',
          },
          {
            type: 'paragraph',
            text: 'Applicability matters in GATE: $\\text{tr}(AB) = \\text{tr}(BA)$ does NOT require $A$ and $B$ to be square — it holds whenever $AB$ and $BA$ are both square (i.e., $A$ is $m \\times n$ and $B$ is $n \\times m$). Conversely, $(AB)^{-1} = B^{-1}A^{-1}$ requires both $A$ and $B$ individually to be square and invertible.',
          },
        ],
      },
      {
        id: 'special-matrices',
        heading: 'Special Matrices & Their GATE Properties',
        blocks: [
          {
            type: 'table',
            headers: ['Matrix Type', 'Defining Condition', 'Applicability & Key GATE Properties'],
            rows: [
              ['Symmetric', '$A^T = A$', 'Real square matrix; always has real eigenvalues and orthogonal eigenvectors for distinct $\\lambda$'],
              ['Skew-Symmetric', '$A^T = -A$', 'All diagonal entries $a_{ii} = 0$; $\\det(A) = 0$ whenever order $n$ is **odd**'],
              ['Orthogonal', '$A^T A = A A^T = I_n$', 'Square real matrix; $A^{-1} = A^T$, $\\det(A) = \\pm 1$, preserves norms ($\\|Ax\\|_2 = \\|x\\|_2$)'],
              ['Idempotent', '$A^2 = A$', 'Square; eigenvalues $\\in \\{0, 1\\}$, always diagonalizable, $\\text{rank}(A) = \\text{tr}(A)$'],
              ['Involutory', '$A^2 = I_n$', 'Square; $A^{-1} = A$, $\\det(A) = \\pm 1$, eigenvalues $\\in \\{1, -1\\}$'],
              ['Nilpotent', '$A^k = 0$ for some integer $k \\ge 1$', 'Square; all eigenvalues are $0$, $\\text{tr}(A) = 0$, $\\det(A) = 0$; non-zero nilpotents are NOT diagonalizable'],
            ],
          },
          {
            type: 'callout',
            variant: 'concept',
            title: 'Unique Symmetric + Skew-Symmetric Decomposition',
            text: 'Every real square matrix $A$ decomposes uniquely as $A = S + K$, where $S = \\frac{1}{2}(A + A^T)$ is symmetric ($S^T = S$) and $K = \\frac{1}{2}(A - A^T)$ is skew-symmetric ($K^T = -K$). Notice $\\text{tr}(A) = \\text{tr}(S)$ because $\\text{tr}(K) = 0$.',
          },
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Shortcut 1: Outer-Product Power Reduction ($uv^T$)',
            text: 'If $A = uv^T$ where $u, v \\in \\mathbb{R}^n$, regrouping parentheses via associativity yields $A^2 = (uv^T)(uv^T) = u(v^T u)v^T = (v^T u)A$. Repeating this inductively gives $A^k = (v^T u)^{k-1} A = (\\text{tr}(A))^{k-1} A$ for every integer $k \\ge 1$. You never need to multiply $n \\times n$ matrices directly.',
          },
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Shortcut 2: Idempotent Trace = Rank',
            text: 'Whenever $A^2 = A$, $A$ is diagonalizable over $\\mathbb{R}$ and every eigenvalue satisfies $\\lambda^2 - \\lambda = 0 \\implies \\lambda \\in \\{0, 1\\}$. Hence $\\text{rank}(A)$ equals the number of non-zero eigenvalues, which equals their sum $\\text{tr}(A)$.',
          },
        ],
      },
      {
        id: 'worked-example-matrices',
        heading: 'Step-by-Step Worked Examples',
        blocks: [
          {
            type: 'example',
            title: 'Worked Example 1: Trace and High Power of an Outer-Product Matrix',
            problem:
              'Let $u = [1, 2, -1]^T$ and $v = [3, 1, 2]^T$, and define $A = uv^T$. Find $\\text{tr}(A)$ and $\\text{tr}(A^4)$.',
            steps: [
              'Compute the inner product scalar $\\alpha = v^T u = 1(3) + 2(1) + (-1)(2) = 3 + 2 - 2 = 3$.',
              'The diagonal entries of $A = uv^T$ are $a_{ii} = u_i v_i$, so $\\text{tr}(A) = \\sum u_i v_i = v^T u = 3$.',
              'By associativity, $A^4 = (v^T u)^3 A = 3^3 A = 27 A$.',
              'Take trace using linearity: $\\text{tr}(A^4) = 27\\,\\text{tr}(A) = 27 \\times 3 = 81$.',
            ],
            answer: '$\\text{tr}(A) = 3$ and $\\text{tr}(A^4) = 81$.',
          },
          {
            type: 'example',
            title: 'Worked Example 2: Trace of Squared Symmetric Component',
            problem:
              'For $A = \\begin{bmatrix} 2 & 3 \\\\ 1 & 4 \\end{bmatrix}$, let $S = \\frac{1}{2}(A + A^T)$ be its symmetric part. Compute $\\text{tr}(S^2)$.',
            steps: [
              'Find $A^T = \\begin{bmatrix} 2 & 1 \\\\ 3 & 4 \\end{bmatrix}$.',
              'Compute $S = \\frac{1}{2}\\begin{bmatrix} 4 & 4 \\\\ 4 & 8 \\end{bmatrix} = \\begin{bmatrix} 2 & 2 \\\\ 2 & 4 \\end{bmatrix}$.',
              'Square $S$: $S^2 = \\begin{bmatrix} 2 & 2 \\\\ 2 & 4 \\end{bmatrix}\\begin{bmatrix} 2 & 2 \\\\ 2 & 4 \\end{bmatrix} = \\begin{bmatrix} 8 & 12 \\\\ 12 & 20 \\end{bmatrix}$.',
              'Sum diagonal entries (equivalently sum of squares of all entries of symmetric $S$): $\\text{tr}(S^2) = 8 + 20 = 28$ (check: $2^2 + 2^2 + 2^2 + 4^2 = 4 + 4 + 4 + 16 = 28$).',
            ],
            answer: '$\\text{tr}(S^2) = 28$.',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake 1: Non-Cyclic Trace Swaps & Non-Commutativity',
            text: 'In general, $(A + B)^2 = A^2 + AB + BA + B^2 \\ne A^2 + 2AB + B^2$, and $(AB)^T = B^T A^T$ reverses order. Likewise, $\\text{tr}(ABC) = \\text{tr}(BCA) = \\text{tr}(CAB)$ allows cyclic rotations only — in general $\\text{tr}(ABC) \\ne \\text{tr}(ACB)$.',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake 2: Assuming $AB = 0 \\implies A = 0$ or $B = 0$',
            text: 'Real matrices have non-zero zero-divisors when singular. For example, $\\begin{bmatrix} 1 & 0 \\\\ 0 & 0 \\end{bmatrix}\\begin{bmatrix} 0 & 0 \\\\ 0 & 1 \\end{bmatrix} = 0$, even though neither matrix is zero.',
          },
        ],
      },
      {
        id: 'matrix-code',
        heading: 'Algorithmic Perspective & Quick Revision',
        blocks: [
          {
            type: 'code',
            language: 'c',
            caption: 'Checking matrix symmetry in O(n^2) time without extra memory',
            code: `int isSymmetric(int n, int A[n][n]) {
    for (int i = 0; i < n; i++) {
        for (int j = i + 1; j < n; j++) {
            if (A[i][j] != A[j][i]) return 0;
        }
    }
    return 1;
}`,
          },
          {
            type: 'callout',
            variant: 'tip',
            title: 'Quick Revision Summary — Matrices',
            text: '• $(AB)^T = B^T A^T$; $(AB)^{-1} = B^{-1}A^{-1}$ (when invertible). • $\\text{tr}(cA+B)=c\\,\\text{tr}(A)+\\text{tr}(B)$; $\\text{tr}(AB)=\\text{tr}(BA)$ (cyclic only). • $(uv^T)^k = (v^T u)^{k-1}(uv^T)$. • Symmetric ($A^T=A$): $\\text{tr}(A^2) = \\sum_{i,j} a_{ij}^2$. • Skew-symmetric ($A^T=-A$): $a_{ii}=0$, odd order $\\implies \\det(A)=0$. • Idempotent ($A^2=A$): $\\text{rank}(A)=\\text{tr}(A)$.',
          },
        ],
      },
    ],
  },

  'em-la-determinants': {
    summary:
      'Determinants measure signed volume scaling and immediately test whether a square matrix is invertible. Row-reduction invariants and the Matrix Determinant Lemma solve high-order GATE problems in seconds.',
    keyTakeaways: [
      'Geometrically, $|\\det(A)|$ is the area/volume scaling factor of linear map $x \\mapsto Ax$; $\\det(A) = 0$ means space collapses onto a lower dimension.',
      'For an $n \\times n$ matrix $A$: $\\det(kA) = k^n \\det(A)$, $\\det(A^T) = \\det(A)$, and $\\det(\\text{adj}(A)) = (\\det(A))^{n-1}$.',
      '$\\det(AB) = \\det(A)\\det(B)$ holds for equal-order square matrices, whereas $\\det(A + B) \\ne \\det(A) + \\det(B)$ in general.',
    ],
    sections: [
      {
        id: 'det-intuition',
        heading: 'Conceptual Intuition, Definitions & Properties',
        blocks: [
          {
            type: 'callout',
            variant: 'concept',
            title: 'Beginner Intuition: Determinant as Volume Scaling',
            text: 'Think of the unit square in $\\mathbb{R}^2$ (or unit cube in $\\mathbb{R}^n$). Applying square matrix $A$ stretches, shears, or reflects that unit box into a parallelepiped whose signed volume is $\\det(A)$. If the output box gets squashed flat into a line or plane (volume $= 0$), information is lost and $A$ cannot be inverted — that is why invertible $\\iff \\det(A) \\ne 0$.',
          },
          {
            type: 'definition',
            term: 'Determinant, Minor, Cofactor & Adjoint',
            text: 'Defined ONLY for square matrices $A_{n\\times n}$, $\\det(A)$ is the alternating multilinear sum over permutations. Removing row $i$ and column $j$ gives minor $M_{ij}$; cofactor $C_{ij} = (-1)^{i+j} M_{ij}$. The adjugate (adjoint) matrix $\\text{adj}(A)$ is the transpose of the cofactor matrix: $(\\text{adj}(A))_{ij} = C_{ji}$.',
          },
          {
            type: 'list',
            items: [
              '**Row/Column Swap ($R_i \\leftrightarrow R_j$):** Negates $\\det(A)$ (multiplies by $-1$).',
              '**Proportional/Zero Row or Column:** Forces $\\det(A) = 0$.',
              '**Row Replacement ($R_i \\leftarrow R_i + cR_j$, $i \\ne j$):** Leaves $\\det(A)$ completely UNCHANGED.',
              '**Triangular Matrices:** For upper, lower, or diagonal matrices, $\\det(A) = \\prod_{i=1}^n a_{ii}$.',
              '**Block Triangular Determinant:** For square diagonal blocks $A, D$, $\\det\\begin{bmatrix} A & B \\\\ 0 & D \\end{bmatrix} = \\det(A)\\det(D)$.',
            ],
          },
          {
            type: 'equation',
            latex: '\\det(kA) = k^n \\det(A), \\qquad A\\cdot\\text{adj}(A) = \\det(A)I_n \\;(\\text{any square } A), \\qquad \\det(\\text{adj}(A)) = (\\det(A))^{n-1} \\;(\\text{for } n \\ge 1)',
            label: 'Scalar Scaling & Adjoint Identities with Conditions',
          },
          {
            type: 'paragraph',
            text: 'Applicability notes: $A\\cdot\\text{adj}(A) = \\det(A)I_n$ holds even when $A$ is singular ($\\det(A) = 0$), whereas $A^{-1} = \\frac{1}{\\det(A)}\\text{adj}(A)$ applies ONLY when $\\det(A) \\ne 0$. Similarly, $\\det(AB) = \\det(A)\\det(B)$ requires $A$ and $B$ to be square of the **same** order $n$ (if $A_{2\\times 3}$ and $B_{3\\times 2}$, $AB$ is $2\\times 2$ while $\\det(A)$ does not exist!).',
          },
        ],
      },
      {
        id: 'det-shortcuts',
        heading: 'GATE Shortcuts with Explanations',
        blocks: [
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Shortcut 1: Matrix Determinant Lemma $\\det(I_n + uv^T) = 1 + v^T u$',
            text: 'Why it works: the rank-1 matrix $uv^T$ has one eigenvalue equal to $v^T u$ and $(n-1)$ eigenvalues equal to $0$. Shifting by $I_n$ adds $1$ to each eigenvalue, so the eigenvalues of $I_n + uv^T$ are $(1 + v^T u), 1, 1, \\dots, 1$. Taking their product immediately gives $\\det(I_n + uv^T) = 1 + v^T u$ in $O(n)$ arithmetic!',
          },
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Shortcut 2: Equal Row-Sum or Column-Sum Matrix',
            text: 'If every row of an $n \\times n$ matrix $A$ sums to $S$, apply $C_1 \\leftarrow C_1 + C_2 + \\dots + C_n$ (row/col replacement preserves $\\det$). Column 1 becomes $[S, S, \\dots, S]^T$, letting you factor $S$ out and reduce the remaining entries by subtracting Row 1.',
          },
        ],
      },
      {
        id: 'det-examples',
        heading: 'Step-by-Step Worked Examples',
        blocks: [
          {
            type: 'example',
            title: 'Worked Example 1: Circulant-Like Symmetric Matrix',
            problem:
              'Find $\\det(A)$ where $A = \\begin{bmatrix} 5 & 2 & 2 \\\\ 2 & 5 & 2 \\\\ 2 & 2 & 5 \\end{bmatrix}$.',
            steps: [
              'Every row sums to $5 + 2 + 2 = 9$. Apply $C_1 \\leftarrow C_1 + C_2 + C_3$ (determinant unchanged).',
              'Factor $9$ out of column 1: $\\det(A) = 9 \\det\\begin{bmatrix} 1 & 2 & 2 \\\\ 1 & 5 & 2 \\\\ 1 & 2 & 5 \\end{bmatrix}$.',
              'Subtract Row 1 from Rows 2 and 3 ($R_2 \\leftarrow R_2 - R_1$, $R_3 \\leftarrow R_3 - R_1$) to obtain upper triangular $\\begin{bmatrix} 1 & 2 & 2 \\\\ 0 & 3 & 0 \\\\ 0 & 0 & 3 \\end{bmatrix}$.',
              'Multiply diagonal entries: $9 \\times (1 \\times 3 \\times 3) = 81$.',
            ],
            answer: '$\\det(A) = 81$',
          },
          {
            type: 'example',
            title: 'Worked Example 2: Determinant of $I_4 + uv^T$ Without Expanding $4 \\times 4$',
            problem:
              'Let $u = [1, 2, -1, 3]^T$ and $v = [2, -1, 1, 2]^T$. Compute $\\det(I_4 + uv^T)$.',
            steps: [
              'Compute $v^T u = 2(1) + (-1)(2) + 1(-1) + 2(3) = 2 - 2 - 1 + 6 = 5$.',
              'Eigenvalues of $uv^T$ are $5, 0, 0, 0$; therefore eigenvalues of $I_4 + uv^T$ are $1 + 5 = 6, 1, 1, 1$.',
              'Product of eigenvalues gives $\\det(I_4 + uv^T) = 6 \\times 1 \\times 1 \\times 1 = 6$.',
            ],
            answer: '$\\det(I_4 + uv^T) = 6$',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake 1: Assuming $\\det(A + B) = \\det(A) + \\det(B)$',
            text: 'Determinants do NOT distribute over addition. For $I_2$, $\\det(I_2 + I_2) = \\det(2I_2) = 2^2 \\det(I_2) = 4$, whereas $\\det(I_2) + \\det(I_2) = 1 + 1 = 2$.',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake 2: Missing Sign Flip in $\\det(-A)$',
            text: 'Because $-A = (-1)A$, $\\det(-A) = (-1)^n \\det(A)$. For odd $n$ (like $3 \\times 3$), $\\det(-A) = -\\det(A)$; for even $n$, $\\det(-A) = +\\det(A)$. That immediately proves any odd-order real skew-symmetric matrix ($A^T = -A$) satisfies $\\det(A) = \\det(A^T) = (-1)^n \\det(A) = -\\det(A) \\implies \\det(A) = 0$.',
          },
        ],
      },
      {
        id: 'det-revision',
        heading: 'Quick Revision Summary',
        blocks: [
          {
            type: 'callout',
            variant: 'tip',
            title: 'Quick Revision Summary — Determinants',
            text: '• Invertible $\\iff \\det(A) \\ne 0$. • $\\det(kA) = k^n \\det(A)$; $\\det(\\text{adj}(A)) = (\\det(A))^{n-1}$. • $\\det(A^{-1}) = 1/\\det(A)$ (when $\\det(A)\\ne 0$). • Row replacement preserves $\\det$; row swap negates $\\det$; triangular $\\det$ = diagonal product. • $\\det(I_n + uv^T) = 1 + v^T u$. • Skew-symmetric odd order $\\implies \\det(A) = 0$.',
          },
        ],
      },
    ],
  },

  'em-la-rank': {
    summary:
      'Matrix rank measures the true number of non-redundant rows or columns (dimension of row/column space). It connects linear independence, outer-product structure, and solution-space dimension.',
    keyTakeaways: [
      'Rank counts the true independent dimension of the image (column space) of transformation $A$: $\\text{row rank}(A) = \\text{column rank}(A) = \\text{rank}(A) \\le \\min(m, n)$.',
      'Elementary row and column operations preserve rank, as does multiplying by invertible matrices ($\\text{rank}(PAQ) = \\text{rank}(A)$).',
      'For any non-zero vectors $u \\in \\mathbb{R}^m, v \\in \\mathbb{R}^n$, $\\text{rank}(uv^T) = 1$.',
    ],
    sections: [
      {
        id: 'rank-intuition',
        heading: 'Conceptual Intuition, Definitions & Properties',
        blocks: [
          {
            type: 'callout',
            variant: 'concept',
            title: 'Beginner Intuition: Rank as Non-Redundant Information',
            text: 'Suppose a dataset or equation table has $5$ rows, but Row 2 is twice Row 1 and Row 3 is Row 1 plus Row 4. Only the genuinely independent rows carry new information. The **rank** of $A$ is that exact number of non-redundant directions — both across rows and across columns ($\\text{row rank} = \\text{column rank}$ always).',
          },
          {
            type: 'definition',
            term: 'Rank of a Matrix & Full Rank',
            text: 'For an $m \\times n$ matrix $A$, $\\text{rank}(A)$ is the order of the largest square submatrix (minor) with a non-zero determinant, equivalently the number of pivots in Row Echelon Form (REF). $A$ has **full row rank** if $\\text{rank}(A) = m$, and **full column rank** if $\\text{rank}(A) = n$.',
          },
          {
            type: 'equation',
            latex: '\\text{rank}(A) = \\text{rank}(A^T) = \\text{rank}(A^T A) = \\text{rank}(A A^T) \\;\\;(\\text{real } A)',
            label: 'Fundamental Real-Matrix Rank Equalities',
          },
          {
            type: 'equation',
            latex: '\\text{rank}(A) + \\text{rank}(B) - n \\le \\text{rank}(AB) \\le \\min(\\text{rank}(A), \\text{rank}(B)) \\;\\;(A_{m\\times n}, B_{n\\times p})',
            label: 'Product Bound & Sylvester Rank Inequality',
          },
          {
            type: 'paragraph',
            text: 'Applicability conditions: $\\text{rank}(A^T A) = \\text{rank}(A)$ holds for ALL real matrices (even rectangular!), because $Ax = 0 \\iff A^T Ax = 0$ over $\\mathbb{R}$. Over complex matrices $\\mathbb{C}$, replace $A^T$ with conjugate transpose $A^*$. Also remember the subadditivity inequality $\\text{rank}(A + B) \\le \\text{rank}(A) + \\text{rank}(B)$ for equal-size matrices.',
          },
        ],
      },
      {
        id: 'rank-shortcuts',
        heading: 'GATE Shortcuts with Explanations',
        blocks: [
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Shortcut 1: Factoring Outer Products $uv^T$ & $uv^T + vu^T$',
            text: 'Whenever entry $a_{ij}$ separates as $f(i)\\cdot g(j)$ (e.g., $a_{ij} = i\\cdot j$, $2^{i+j}$, or $\\cos(i)\\sin(j)$), every column is a multiple of one vector $u$, so $A = uv^T$ has rank $1$ (if non-zero). Even better: $u v^T + v u^T$ has rank $2$ whenever $u$ and $v$ are linearly independent, because every column lies in $\\text{span}\\{u, v\\}$!',
          },
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Shortcut 2: Invariance Under Invertible Multiplication',
            text: 'If $P_{m\\times m}$ and $Q_{n\\times n}$ are invertible, $\\text{rank}(PAQ) = \\text{rank}(A)$. Likewise, $A$ ($m \\times n$) has $\\text{rank}(A) = r$ iff it admits a full-rank factorization $A = C_{m\\times r} R_{r\\times n}$ where $\\text{rank}(C) = \\text{rank}(R) = r$.',
          },
        ],
      },
      {
        id: 'rank-examples',
        heading: 'Step-by-Step Worked Examples',
        blocks: [
          {
            type: 'example',
            title: 'Worked Example 1: Finding Rank via Echelon Reduction',
            problem:
              'Find the rank of $A = \\begin{bmatrix} 1 & 2 & 3 & 4 \\\\ 2 & 4 & 6 & 8 \\\\ 1 & 2 & 4 & 5 \\end{bmatrix}$.',
            steps: [
              'Notice $R_2 = 2 R_1$, so $R_2 \\leftarrow R_2 - 2R_1$ yields $[0, 0, 0, 0]$.',
              'Apply $R_3 \\leftarrow R_3 - R_1$ to get $[0, 0, 1, 1]$.',
              'Swap $R_2$ and $R_3$: pivots appear at Row 1 Col 1 ($1$) and Row 2 Col 3 ($1$), while Row 3 is zero.',
              'Number of pivots $= 2$, so $\\text{rank}(A) = 2$.',
            ],
            answer: '$\\text{rank}(A) = 2$',
          },
          {
            type: 'example',
            title: 'Worked Example 2: Rank of $A + A^T$ from Separable Entries',
            problem:
              'Let $A$ be the $4 \\times 4$ matrix with entries $a_{ij} = (i + 1)(2j - 1)$ for $1 \\le i, j \\le 4$. Find $\\text{rank}(A + A^T)$.',
            steps: [
              'Factor $A = uv^T$ with $u = [2, 3, 4, 5]^T$ and $v = [1, 3, 5, 7]^T$.',
              'Clearly $u$ and $v$ are NOT scalar multiples ($3/2 \\ne 3/1$), so $\\{u, v\\}$ is linearly independent.',
              'Every vector $(A + A^T)x = u(v^T x) + v(u^T x)$ lies in $\\text{span}\\{u, v\\}$, so $\\text{rank}(A + A^T) \\le 2$.',
              'Since $u$ and $v$ are independent and $v^T, u^T$ can be targeted independently (or checking top-left $2\\times 2$ minor of $A + A^T$: $\\begin{bmatrix} 4 & 9 \\\\ 9 & 18 \\end{bmatrix}$ has $\\det = 72 - 81 = -9 \\ne 0$), $\\text{rank}(A + A^T) = 2$.',
            ],
            answer: '$\\text{rank}(A + A^T) = 2$',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake 1: Assuming Rank Is Preserved by Singular Matrices',
            text: '$\\text{rank}(PAQ) = \\text{rank}(A)$ ONLY when $P$ and $Q$ are invertible. Multiplying by a singular matrix can drop rank strictly — even $AB = 0$ is possible with both $A \\ne 0$ and $B \\ne 0$.',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake 2: Using Rank Subadditivity as an Equality',
            text: '$\\text{rank}(A + B) \\le \\text{rank}(A) + \\text{rank}(B)$ is an upper bound ONLY; cancellation can reduce rank all the way to $0$ (e.g., $A + (-A) = 0$).',
          },
        ],
      },
      {
        id: 'rank-revision',
        heading: 'Quick Revision Summary',
        blocks: [
          {
            type: 'callout',
            variant: 'tip',
            title: 'Quick Revision Summary — Matrix Rank',
            text: '• $\\text{rank}(A) = \\text{pivots in REF} = \\text{largest non-zero minor order} \\le \\min(m, n)$. • $\\text{rank}(A) = \\text{rank}(A^T) = \\text{rank}(A^T A)$ (real $A$). • $\\text{rank}(uv^T) = 1$ ($u, v \\ne 0$). • $\\text{rank}(A)+\\text{rank}(B)-n \\le \\text{rank}(AB) \\le \\min(\\text{rank}(A), \\text{rank}(B))$. • Invertible scaling preserves rank.',
          },
        ],
      },
    ],
  },

  'em-la-linear-systems': {
    summary:
      'Understanding when $Ax = b$ has zero, one, or infinitely many solutions is one of the highest-yield topics in GATE Engineering Mathematics, driven directly by the Rouché–Capelli and Rank-Nullity theorems.',
    keyTakeaways: [
      '$Ax = b$ is consistent iff $b$ lies in the column space of $A$, equivalently $\\text{rank}(A) = \\text{rank}([A \\mid b])$.',
      'Rank-Nullity Theorem: for any $m \\times n$ matrix $A$, $\\text{rank}(A) + \\text{nullity}(A) = n$ (column count, NOT row count).',
      'A homogeneous system $Ax = 0$ is ALWAYS consistent and has non-trivial solutions iff $\\text{rank}(A) < n$ (automatic whenever $m < n$).',
    ],
    sections: [
      {
        id: 'rouche-capelli',
        heading: 'Conceptual Intuition, Consistency & Rank-Nullity',
        blocks: [
          {
            type: 'callout',
            variant: 'concept',
            title: 'Beginner Intuition: Column Space View of $Ax = b$',
            text: 'Think of $Ax = x_1 c_1 + x_2 c_2 + \\dots + x_n c_n = b$, where $c_j$ are the columns of $A$. Asking whether $Ax = b$ has a solution simply asks: *can we reach target vector $b$ by linearly combining the columns of $A$?* If adding $b$ as an extra column increases the rank ($\\text{rank}([A\\mid b]) > \\text{rank}(A)$), then $b$ sticks outside $\\text{Col}(A)$ and no solution exists!',
          },
          {
            type: 'definition',
            term: 'Consistent System, Augmented Matrix & Nullity',
            text: 'Given an $m \\times n$ linear system $Ax = b$, $[A \\mid b]$ is the $m \\times (n + 1)$ augmented matrix. The system is **consistent** if it admits at least one solution ($r = \\text{rank}(A) = \\text{rank}([A \\mid b])$) and **inconsistent** otherwise ($r < r_a$). The nullspace $\\text{Null}(A) = \\{x \\in \\mathbb{R}^n : Ax = 0\\}$ has dimension $\\text{nullity}(A) = n - r$.',
          },
          {
            type: 'table',
            headers: ['Rank Condition ($A$ is $m \\times n$)', 'Solution Behavior', 'Free Parameters'],
            rows: [
              ['$\\text{rank}(A) < \\text{rank}([A \\mid b])$', 'Inconsistent (0 solutions)', 'N/A'],
              ['$\\text{rank}(A) = \\text{rank}([A \\mid b]) = n$', 'Unique solution (columns linearly independent)', '$0$'],
              ['$\\text{rank}(A) = \\text{rank}([A \\mid b]) = r < n$', 'Infinitely many solutions', '$n - r$'],
            ],
          },
          {
            type: 'equation',
            latex: '\\text{rank}(A) + \\dim(\\text{Null}(A)) = n \\;\\;(\\text{all } A_{m\\times n}), \\qquad x_{\\text{unique}} = A^{-1}b \\;\\;(\\text{ONLY when } m = n \\text{ and } \\det(A) \\ne 0)',
            label: 'Rank-Nullity & Invertible System Formulas with Conditions',
          },
        ],
      },
      {
        id: 'homogeneous-and-shortcuts',
        heading: 'Homogeneous Systems & GATE Shortcuts',
        blocks: [
          {
            type: 'paragraph',
            text: 'For $Ax = 0$, $[A \\mid 0]$ always has the same rank as $A$, so $Ax = 0$ is never inconsistent ($x = 0$ always works). Non-trivial solutions ($x \\ne 0$) exist iff $\\text{rank}(A) < n$. For general consistent $Ax = b$, every solution has the affine form $x = x_p + x_h$, where $x_p$ is one particular solution and $x_h \\in \\text{Null}(A)$.',
          },
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Shortcut 1: Underdetermined Homogeneous Test ($m < n$)',
            text: 'If a homogeneous system $Ax = 0$ has strictly fewer equations than unknowns ($m < n$), then $\\text{rank}(A) \\le m < n$, guaranteeing $\\text{nullity}(A) = n - \\text{rank}(A) \\ge n - m \\ge 1$. Infinitely many non-zero solutions ALWAYS exist without computing a single pivot.',
          },
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Shortcut 2: Parameter Split via $3\\times 3$ Determinant + Echelon Last Row',
            text: 'When a $3\\times 3$ system $Ax = b$ has parameter $k$ asking for "unique vs no vs infinitely many solutions", check $\\det(A) \\ne 0$ first for **unique solution**. Only for those critical $k$ values where $\\det(A) = 0$ reduce $[A \\mid b]$ to echelon form: last row $[0,0,0 \\mid c \\ne 0]$ means NO solution, while $[0,0,0 \\mid 0]$ means infinitely many solutions.',
          },
        ],
      },
      {
        id: 'systems-examples',
        heading: 'Step-by-Step Worked Examples',
        blocks: [
          {
            type: 'example',
            title: 'Worked Example 1: Parameter Values Causing Inconsistency',
            problem:
              'For what value(s) of $k$ does $x + y + z = 2$, $2x + 3y + 2z = 5$, $2x + 3y + (k^2 - 1)z = k + 1$ have NO solution?',
            steps: [
              'Write $[A \\mid b]$ and apply $R_2 \\leftarrow R_2 - 2R_1$ and $R_3 \\leftarrow R_3 - 2R_1$.',
              'Row 2 becomes $[0, 1, 0 \\mid 1]$. Row 3 becomes $[0, 1, k^2 - 3 \\mid k - 3]$.',
              'Apply $R_3 \\leftarrow R_3 - R_2$: Row 3 becomes $[0, 0, k^2 - 3 \\mid k - 4]$.',
              'For no solution, $\\text{rank}(A) < \\text{rank}([A \\mid b])$, requiring $k^2 - 3 = 0$ AND $k - 4 \\ne 0$. Thus $k = \\sqrt{3}$ or $k = -\\sqrt{3}$.',
            ],
            answer: '$k = \\sqrt{3}$ or $k = -\\sqrt{3}$',
          },
          {
            type: 'example',
            title: 'Worked Example 2: Nullspace Basis Dimension of a Rectangular Matrix',
            problem:
              'Let $A = \\begin{bmatrix} 1 & 2 & -1 & 3 & 1 \\\\ 2 & 4 & -2 & 6 & 2 \\\\ 0 & 1 & 1 & 2 & -1 \\end{bmatrix}$. How many linearly independent vectors form a basis for the solution space of $Ax = 0$?',
            steps: [
              'Note $A$ has $m = 3$ rows and $n = 5$ columns.',
              'Row 2 equals $2 \\times \\text{Row 1}$, so $R_2 \\leftarrow R_2 - 2R_1$ gives $[0, 0, 0, 0, 0]$.',
              'Rows $1$ and $3$ have pivots in column $1$ ($1$) and column $2$ ($1$), so $\\text{rank}(A) = 2$.',
              'By Rank-Nullity, $\\dim(\\text{Null}(A)) = n - \\text{rank}(A) = 5 - 2 = 3$.',
            ],
            answer: '$3$ linearly independent basis vectors.',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake 1: Treating Non-Homogeneous Solution Sets as Subspaces',
            text: 'When $b \\ne 0$, the solution set of $Ax = b$ does NOT contain $0$, so it is an affine space (shifted subspace), NEVER a vector subspace. Always verify $x = 0$ passes before calling a set a subspace.',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake 2: Using Number of Rows $m$ in Rank-Nullity',
            text: 'Rank-Nullity is ALWAYS $\\text{rank}(A) + \\text{nullity}(A) = n$ (number of variables/columns), NEVER $m$ (number of equations/rows). Remember $x \\in \\mathbb{R}^n$.',
          },
        ],
      },
      {
        id: 'systems-revision',
        heading: 'Quick Revision Summary',
        blocks: [
          {
            type: 'callout',
            variant: 'tip',
            title: 'Quick Revision Summary — Linear Systems',
            text: '• Consistent $\\iff r = r_a$. • Unique $\\iff r = r_a = n$ (for square $n\\times n$: $\\det(A) \\ne 0$). • Infinite $\\iff r = r_a < n$ ($n-r$ free variables). • Rank-Nullity: $r + \\text{nullity}(A) = n$. • Homogeneous $Ax=0$: always consistent; $m < n \\implies$ guaranteed non-trivial solutions. • $Ax=b$ ($b \\ne 0$) solutions are affine ($x_p + \\text{Null}(A)$), not subspaces.',
          },
        ],
      },
    ],
  },

  'em-la-eigen': {
    summary:
      'Eigenvalues and eigenvectors capture invariant directions along which a linear transformation acts purely by scaling. Trace, determinant, rank-1 shifts, spectral symmetry, and Cayley–Hamilton appear in almost every GATE CS paper.',
    keyTakeaways: [
      'Sum of eigenvalues $= \\text{tr}(A)$ and product of eigenvalues $= \\det(A)$ (counted with algebraic multiplicity).',
      'If $Ax = \\lambda x$, then $f(A)x = f(\\lambda)x$ for any polynomial $f$, and $A^{-1}x = \\lambda^{-1}x$ when invertible ($\\lambda \\ne 0$).',
      'Cayley–Hamilton: every square matrix satisfies its own characteristic equation $p(A) = 0$.',
      'Real symmetric matrices always have real eigenvalues, orthogonal eigenvectors for distinct $\\lambda$, and $GM = AM$ (orthogonally diagonalizable).',
    ],
    sections: [
      {
        id: 'eigen-def',
        heading: 'Conceptual Intuition, Characteristic Equation & Core Identities',
        blocks: [
          {
            type: 'callout',
            variant: 'concept',
            title: 'Beginner Intuition: Invariant Directions Under $A$',
            text: 'Most vectors rotate to point in a completely new direction when multiplied by matrix $A$. Special non-zero vectors called **eigenvectors** keep their exact line of direction and simply get stretched or flipped by factor $\\lambda$ (the **eigenvalue**). Knowing the eigen-directions turns complex coupled matrix powers $A^{100}$ into simple scalar powers $\\lambda^{100}$.',
          },
          {
            type: 'definition',
            term: 'Eigenvalue, Eigenvector & Characteristic Polynomial',
            text: 'For an $n \\times n$ matrix $A$, scalar $\\lambda$ is an eigenvalue if $(A - \\lambda I_n)x = 0$ has a non-zero solution $x \\ne 0$, which occurs iff $\\det(A - \\lambda I_n) = 0$. The degree-$n$ polynomial $p(\\lambda) = \\det(A - \\lambda I_n)$ (or $\\det(\\lambda I_n - A)$) is the characteristic polynomial of $A$.',
          },
          {
            type: 'equation',
            latex: '\\det(A - \\lambda I) = 0, \\qquad \\sum_{i=1}^n \\lambda_i = \\text{tr}(A), \\qquad \\prod_{i=1}^n \\lambda_i = \\det(A) \\;\\;(\\text{square } n \\times n)',
            label: 'Characteristic Equation, Trace & Determinant Identities',
          },
          {
            type: 'diagram',
            kind: 'eigen-transform',
            caption: 'Geometric intuition: eigenvector x scales along its own span (Ax = λx), unlike a general vector v.',
          },
        ],
      },
      {
        id: 'eigen-properties',
        heading: 'Transformation Rules, Multiplicity & Spectral Theorem',
        blocks: [
          {
            type: 'table',
            headers: ['Derived Matrix', 'Eigenvalues (given $\\lambda$ of $A$)', 'Applicability & Eigenvectors'],
            rows: [
              ['$kA$', '$k\\lambda$', 'All square $A$; same eigenvector $x$'],
              ['$A + cI_n$', '$\\lambda + c$', 'All square $A$; same eigenvector $x$'],
              ['$f(A)$ (polynomial)', '$f(\\lambda)$', 'All square $A$; same eigenvector $x$'],
              ['$A^{-1}$', '$1/\\lambda$', 'ONLY when $A$ is invertible (all $\\lambda \\ne 0$); same $x$'],
              ['$A^T$', '$\\lambda$ (identical multiset)', 'All square $A$; eigenvectors are generally DIFFERENT'],
              ['$P^{-1} A P$ (similar)', '$\\lambda$ (identical multiset)', 'Invertible $P$; eigenvectors transform to $P^{-1}x$'],
            ],
          },
          {
            type: 'callout',
            variant: 'concept',
            title: 'Algebraic vs Geometric Multiplicity & Diagonalizability',
            text: 'Algebraic Multiplicity ($AM$) is the multiplicity of $\\lambda_0$ as a root of $\\det(A - \\lambda I) = 0$. Geometric Multiplicity ($GM = n - \\text{rank}(A - \\lambda_0 I)$) is the dimension of its eigenspace. Always $1 \\le GM \\le AM$. Matrix $A$ is diagonalizable over $\\mathbb{C}$ iff $GM = AM$ for every eigenvalue (sufficient but not necessary: $n$ distinct eigenvalues). Every **real symmetric** matrix ($A^T = A$) automatically has real eigenvalues, orthogonal eigenvectors for distinct $\\lambda$, and orthogonal diagonalization $A = Q\\Lambda Q^T$.',
          },
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Shortcut 1: Characteristic Equation for $2\\times 2$ and $3\\times 3$',
            text: 'For $2 \\times 2$: write $\\lambda^2 - \\text{tr}(A)\\lambda + \\det(A) = 0$ immediately. For $3 \\times 3$: write $\\lambda^3 - \\text{tr}(A)\\lambda^2 + (M_{11} + M_{22} + M_{33})\\lambda - \\det(A) = 0$, where $M_{ii}$ are the three principal $2 \\times 2$ cofactors.',
          },
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Shortcut 2: All-Ones Shifted Matrix $(a - b)I_n + b J_n$',
            text: 'A symmetric matrix with diagonal entries $a$ and all off-diagonal entries $b$ equals $(a - b)I_n + b\\mathbf{1}\\mathbf{1}^T$. Since the all-ones matrix $\\mathbf{1}\\mathbf{1}^T$ has rank $1$ (eigenvalues $n$ once and $0$ with multiplicity $n - 1$), adding $(a - b)I_n$ immediately yields eigenvalues $(a - b) + nb$ (once) and $a - b$ ($n - 1$ times)!',
          },
        ],
      },
      {
        id: 'eigen-examples',
        heading: 'Step-by-Step Worked Examples',
        blocks: [
          {
            type: 'example',
            title: 'Worked Example 1: Cayley–Hamilton Matrix Polynomial Trace Reduction',
            problem:
              'Let $A = \\begin{bmatrix} 3 & 1 \\\\ 0 & 2 \\end{bmatrix}$. Compute $\\text{tr}(A^4 - 5A^3 + 6A^2 + 3I_2)$.',
            steps: [
              'Because $A$ is upper triangular, its eigenvalues are the diagonal entries $\\lambda_1 = 3$ and $\\lambda_2 = 2$.',
              'Characteristic equation is $(\\lambda - 3)(\\lambda - 2) = \\lambda^2 - 5\\lambda + 6 = 0$.',
              'By the Cayley–Hamilton Theorem, $A^2 - 5A + 6I_2 = 0$, so $A^2(A^2 - 5A + 6I_2) = A^4 - 5A^3 + 6A^2 = 0$.',
              'Therefore the expression collapses to $0 + 3I_2 = 3I_2$, whose trace is $3 + 3 = 6$.',
            ],
            answer: '$6$',
          },
          {
            type: 'example',
            title: 'Worked Example 2: Eigenvalues of $B = A^2 - 3A + 2I$ Using Rank-1 Shift',
            problem:
              'Let $A = \\begin{bmatrix} 4 & 1 & 1 \\\\ 1 & 4 & 1 \\\\ 1 & 1 & 4 \\end{bmatrix}$. Find the eigenvalues and determinant of $B = A^2 - 3A + 2I_3$.',
            steps: [
              'Write $A = 3I_3 + \\mathbf{1}\\mathbf{1}^T$ (diagonal $a = 4$, off-diagonal $b = 1$, $a - b = 3$).',
              'Eigenvalues of $\\mathbf{1}\\mathbf{1}^T$ are $3, 0, 0$, so eigenvalues of $A$ are $3+3=6$, $3+0=3$, and $3+0=3$.',
              'Apply polynomial map $f(\\lambda) = \\lambda^2 - 3\\lambda + 2 = (\\lambda - 1)(\\lambda - 2)$ to each eigenvalue: $f(6) = 5 \\times 4 = 20$ and $f(3) = 2 \\times 1 = 2$ (twice).',
              'Thus eigenvalues of $B$ are $20, 2, 2$ and $\\det(B) = 20 \\times 2 \\times 2 = 80$.',
            ],
            answer: 'Eigenvalues of $B$ are $20, 2, 2$; $\\det(B) = 80$.',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake 1: Zero Vector vs Zero Eigenvalue',
            text: 'An eigenvector MUST be non-zero ($x \\ne 0$) because $A(0) = \\lambda(0)$ holds trivially for every $\\lambda$. However, $\\lambda = 0$ CAN be a genuine eigenvalue — in fact, $0$ is an eigenvalue of $A$ iff $A$ is singular ($\\det(A) = 0$).',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake 2: Assuming $A$ and $A^T$ Share Eigenvectors',
            text: '$A$ and $A^T$ share the exact same characteristic polynomial $\\det(A^T - \\lambda I) = \\det(A - \\lambda I)$, so they share eigenvalues — NOT eigenvectors in general (unless $A$ is symmetric or normal).',
          },
        ],
      },
      {
        id: 'eigen-revision',
        heading: 'Quick Revision Summary',
        blocks: [
          {
            type: 'callout',
            variant: 'tip',
            title: 'Quick Revision Summary — Eigenvalues & Eigenvectors',
            text: '• $\\sum \\lambda_i = \\text{tr}(A)$; $\\prod \\lambda_i = \\det(A)$. • $f(A)$ has eigenvalues $f(\\lambda_i)$ with same eigenvectors; $A^{-1}$ has $1/\\lambda_i$ ($\\lambda_i \\ne 0$). • $1 \\le GM = n - \\text{rank}(A - \\lambda I) \\le AM$; diagonalizable iff $GM = AM$ for all $\\lambda$. • Real symmetric ($A^T=A$): real $\\lambda$, orthogonal eigenvectors, $A = Q\\Lambda Q^T$. • Cayley–Hamilton: $p(A) = 0$.',
          },
        ],
      },
    ],
  },

  'dl-comb-kmap': {
    summary:
      'Karnaugh Maps (K-Maps) provide a visual method to minimize Boolean expressions into minimal Sum-of-Products (SOP) or Product-of-Sums (POS) forms.',
    keyTakeaways: [
      'Adjacent cells in a K-Map differ in exactly 1 bit (Gray code ordering: 00, 01, 11, 10).',
      'Essential Prime Implicants (EPIs) MUST appear in every minimal SOP expression.',
      'Don’t-care conditions ($d$) can be treated as $1$ or $0$ to form larger power-of-2 groups.',
    ],
    sections: [
      {
        id: 'kmap-structure',
        heading: 'K-Map Structure & Gray Code Ordering',
        blocks: [
          {
            type: 'definition',
            term: 'Prime Implicant vs Essential Prime Implicant',
            text: 'A Prime Implicant (PI) is a maximal power-of-2 group of $1$s (and optional $d$s) that cannot be enclosed in any larger valid group. An Essential Prime Implicant (EPI) is a PI that covers at least one minterm ($1$) not covered by any other PI.',
          },
          {
            type: 'diagram',
            kind: 'kmap-3var',
            caption: '3-variable K-Map layout showing Gray-code column ordering (00, 01, 11, 10) and wrap-around adjacency.',
          },
          {
            type: 'callout',
            variant: 'concept',
            title: 'Group Size & Variable Elimination',
            text: 'In an $n$-variable K-Map, a group of $2^k$ cells eliminates $k$ variables and yields a product term with $n - k$ literals. Valid group sizes are $1, 2, 4, 8, 16$.',
          },
        ],
      },
      {
        id: 'kmap-example',
        heading: 'Worked Example & Common Pitfalls',
        blocks: [
          {
            type: 'example',
            title: 'Minimal SOP with Don’t-Cares',
            problem:
              'Minimize $F(A, B, C, D) = \\sum m(1, 3, 7, 11, 15) + d(0, 2, 5)$.',
            steps: [
              'Plot minterms $1, 3, 7, 11, 15$ as $1$ and $0, 2, 5$ as $X$ (don’t-care).',
              'Minterms $11$ and $15$ can only pair with $3$ and $7$ to form the vertical quad $(3, 7, 11, 15) = CD$. Thus $CD$ is an EPI.',
              'Minterm $1$ is covered by quad $(0, 1, 2, 3) = \\bar{A}\\bar{B}$ (using $d(0,2)$) OR quad $(1, 3, 5, 7) = \\bar{A}D$ (using $d(5)$).',
              'Wait: notice $CD$ already covers $3$ and $7$, leaving ONLY minterm $1$ uncovered! Either $\\bar{A}\\bar{B}$ or $\\bar{A}D$ covers minterm $1$ with equal cost (2 literals).',
            ],
            answer: 'Minimal SOP: $F = CD + \\bar{A}\\bar{B}$ or $F = CD + \\bar{A}D$ (both minimal, 2 terms, 4 literals).',
          },
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Shortcut: Don’t-Cares Never Need Covering',
            text: 'Never form a group consisting solely of don’t-care ($X$) cells, and do NOT feel forced to include all $X$ cells. Include an $X$ only if it strictly enlarges a group containing at least one actual $1$.',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake: Standard Binary Column Order',
            text: 'A classic error is labeling columns $00, 01, 10, 11$ instead of Gray code $00, 01, 11, 10$. Always double-check minterm indices in columns 2 and 3!',
          },
        ],
      },
    ],
  },

  'dl-comb-mux': {
    summary:
      'A Multiplexer (MUX) is a combinational data selector that routes one of $2^n$ inputs to a single output using $n$ select lines. It is a universal building block for Boolean functions.',
    keyTakeaways: [
      'A $2^n:1$ MUX directly implements any $n$-variable Boolean function with no extra gates.',
      'A $2^{n-1}:1$ MUX can implement any $n$-variable Boolean function using 1 variable (and its complement) as data inputs.',
      'A $2:1$ MUX is a universal element: it can build NOT, AND, OR, XOR, and latches.',
    ],
    sections: [
      {
        id: 'mux-architecture',
        heading: 'MUX Operation & Characteristic Equation',
        blocks: [
          {
            type: 'definition',
            term: '2^n : 1 Multiplexer',
            text: 'A $2^n:1$ multiplexer has $2^n$ data inputs ($I_0, \\dots, I_{2^n-1}$), $n$ select lines ($S_{n-1}, \\dots, S_0$), an optional enable ($E$), and $1$ output $Y$.',
          },
          {
            type: 'equation',
            latex: 'Y = \\bar{S}_1 \\bar{S}_0 I_0 + \\bar{S}_1 S_0 I_1 + S_1 \\bar{S}_0 I_2 + S_1 S_0 I_3',
            label: '4:1 MUX Output Equation',
          },
          {
            type: 'diagram',
            kind: 'mux-4to1',
            caption: '4:1 Multiplexer block diagram with select lines S1, S0 and data inputs I0–I3.',
          },
        ],
      },
      {
        id: 'mux-implementation',
        heading: 'Implementing Boolean Functions & Cascading',
        blocks: [
          {
            type: 'table',
            headers: ['Target Function Size', 'MUX Used', 'Data Input Values Allowed'],
            rows: [
              ['$n$ variables', '$2^n : 1$ MUX', 'Constants $0, 1$ only (truth table directly)'],
              ['$n$ variables', '$2^{n-1} : 1$ MUX', '$0, 1, V, \\bar{V}$ (where $V$ is the remaining 1 variable)'],
              ['$n$ variables', '$2^{n-2} : 1$ MUX', 'Functions of the 2 remaining variables'],
            ],
          },
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Shortcut: Minimum 2:1 MUXes for a 2^n:1 MUX',
            text: 'To build a $2^n:1$ MUX using only $2:1$ MUXes, you always need exactly $2^n - 1$ units (a complete binary tree with $2^n$ leaves has $2^n - 1$ internal nodes). E.g., $16:1$ MUX requires $15$ $2:1$ MUXes.',
          },
          {
            type: 'example',
            title: 'Implementing 3-Variable Function with 4:1 MUX',
            problem:
              'Implement $F(A, B, C) = \\sum m(1, 3, 5, 6)$ using a $4:1$ MUX with $A, B$ connected to select lines $S_1, S_0$ respectively.',
            steps: [
              'Group minterms by $(A, B)$: for $AB=00$ ($m_0, m_1$): only $m_1$ is present $\\implies I_0 = C$.',
              'For $AB=01$ ($m_2, m_3$): only $m_3$ is present $\\implies I_1 = C$.',
              'For $AB=10$ ($m_4, m_5$): only $m_5$ is present $\\implies I_2 = C$.',
              'For $AB=11$ ($m_6, m_7$): only $m_6$ is present $\\implies I_3 = \\bar{C}$.',
            ],
            answer: '$I_0 = C, \\; I_1 = C, \\; I_2 = C, \\; I_3 = \\bar{C}$.',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake: Reversed Select Line MSB/LSB',
            text: 'Always check which input variable is MSB ($S_1$) vs LSB ($S_0$). Swapping $S_1$ and $S_0$ permutes inputs $I_1$ and $I_2$!',
          },
        ],
      },
    ],
  },

  'dl-comb-decoders': {
    summary:
      'Decoders convert $n$-bit binary codes into $2^n$ mutually exclusive minterm (or maxterm) outputs. Encoders perform the inverse operation.',
    keyTakeaways: [
      'An active-high $n:2^n$ decoder generates all $2^n$ minterms $m_0, \\dots, m_{2^n-1}$.',
      'An active-low decoder generates maxterm complements $\\bar{m}_i$, so it pairs with NAND gates to realize SOP.',
      'A Priority Encoder resolves simultaneous active inputs by outputting the highest-priority index.',
    ],
    sections: [
      {
        id: 'decoder-basics',
        heading: 'Decoders & Function Realization',
        blocks: [
          {
            type: 'definition',
            term: 'n-to-2^n Binary Decoder',
            text: 'A combinational circuit with $n$ inputs and up to $2^n$ outputs where, when enabled, exactly one output line corresponding to the binary input value is asserted.',
          },
          {
            type: 'diagram',
            kind: 'decoder-2to4',
            caption: 'Active-high 2:4 Decoder with Enable E generating minterms D0–D3.',
          },
          {
            type: 'callout',
            variant: 'concept',
            title: 'Realizing Arbitrary Logic with Decoders',
            text: 'With an active-high decoder + 1 OR gate, you can implement any SOP function by OR-ing its minterms. With an active-low (NAND-based) decoder + 1 NAND gate, $\\overline{\\prod \\bar{m}_i} = \\sum m_i$ also realizes SOP!',
          },
        ],
      },
      {
        id: 'encoders-converters',
        heading: 'Priority Encoders & Gray Code Converters',
        blocks: [
          {
            type: 'table',
            headers: ['Circuit', 'Inputs / Outputs', 'Key Formula / Rule'],
            rows: [
              ['$2^n:n$ Priority Encoder', '$2^n$ inputs, $n$ outputs + $V$ (Valid)', '$V = 1$ iff at least one input is $1$'],
              ['Binary to Gray ($B \\to G$)', '$n$-bit $B$, $n$-bit $G$', '$G_{n-1} = B_{n-1}$, $G_i = B_{i+1} \\oplus B_i$'],
              ['Gray to Binary ($G \\to B$)', '$n$-bit $G$, $n$-bit $B$', '$B_{n-1} = G_{n-1}$, $B_i = B_{i+1} \\oplus G_i$'],
            ],
          },
          {
            type: 'example',
            title: 'Building a 4:16 Decoder from 2:4 Decoders',
            problem: 'How many $2:4$ decoders with Enable inputs are required to construct a $4:16$ decoder without extra gates?',
            steps: [
              'Connect the 2 MSB address bits $(A_3, A_2)$ to one master $2:4$ decoder.',
              'Its 4 outputs drive the Enable ($E$) pins of 4 slave $2:4$ decoders.',
              'Connect $(A_1, A_0)$ in parallel to all 4 slave decoders. Total = $1 + 4 = 5$.',
            ],
            answer: '$5$ units of $2:4$ decoders.',
          },
        ],
      },
    ],
  },

  'dl-comb-adders': {
    summary:
      'Adders, subtractors, and comparators form the arithmetic core of the ALU. GATE questions often analyze propagation delay in Ripple Carry Adders vs Carry Look-Ahead Adders.',
    keyTakeaways: [
      'Full Adder: $S = A \\oplus B \\oplus C_{in}$ and $C_{out} = AB + C_{in}(A \\oplus B)$.',
      'An $n$-bit Ripple Carry Adder has $O(n)$ carry propagation delay.',
      'A Carry Look-Ahead Adder computes carries in parallel using $G_i = A_i B_i$ and $P_i = A_i \\oplus B_i$.',
    ],
    sections: [
      {
        id: 'half-full-adder',
        heading: 'Half Adder & Full Adder Equations',
        blocks: [
          {
            type: 'equation',
            latex: 'S = A \\oplus B \\oplus C_{in}, \\qquad C_{out} = AB + BC_{in} + AC_{in} = AB + C_{in}(A \\oplus B)',
            label: 'Full Adder Boolean Equations',
          },
          {
            type: 'diagram',
            kind: 'full-adder',
            caption: 'Full Adder built from two Half Adders and an OR gate.',
          },
          {
            type: 'callout',
            variant: 'concept',
            title: '2’s Complement Adder-Subtractor',
            text: 'By feeding $B_i \\oplus M$ to the second operand and setting $C_0 = M$, a single $n$-bit adder performs $A + B$ when $M=0$ and $A + \\bar{B} + 1 = A - B$ when $M=1$. Signed overflow occurs iff $C_{n} \\oplus C_{n-1} = 1$.',
          },
        ],
      },
      {
        id: 'cla-delay',
        heading: 'Ripple Carry vs Carry Look-Ahead (CLA)',
        blocks: [
          {
            type: 'equation',
            latex: 'G_i = A_i B_i, \\quad P_i = A_i \\oplus B_i \\implies C_{i+1} = G_i + P_i C_i',
            label: 'Carry Generate & Propagate Signals',
          },
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Shortcut: CLA Gate Delay',
            text: 'In a pure 2-level SOP Carry Look-Ahead circuit, every $C_i$ is computed in constant gate delay: $1$ XOR/AND delay for $G_i, P_i$, plus $2$ gate delays (AND-OR) for $C_i$, plus $1$ XOR delay for $S_i$ — independent of $n$ (though fan-in grows linearly with $n$).',
          },
          {
            type: 'example',
            title: 'Ripple Carry Adder Delay Calculation',
            problem:
              'Each Full Adder takes $10\\text{ ns}$ to compute $S_i$ and $6\\text{ ns}$ to compute $C_{out}$. What is the worst-case time to add two 8-bit numbers in a Ripple Carry Adder?',
            steps: [
              'Carry must ripple from stage 0 through stage 6 to reach stage 7: $7 \\times 6\\text{ ns} = 42\\text{ ns}$.',
              'Once $C_7$ arrives at stage 7, stage 7 needs $10\\text{ ns}$ to produce $S_7$ (and $6\\text{ ns}$ for $C_8$).',
              'Total worst-case delay = $\\max(42 + 10, 8 \\times 6) = 52\\text{ ns}$.',
            ],
            answer: '$52\\text{ ns}$',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake: Multiplying Sum Delay by n',
            text: 'Do NOT multiply the Sum delay by $n$. Only the Carry delay ripples through stages $0$ to $n-2$; the final stage then computes $S_{n-1}$ in parallel with $C_n$!',
          },
        ],
      },
    ],
  },

  'coa-pipe-hazards': {
    summary:
      'Instruction pipelining overlaps execution of multiple instructions to boost throughput (CPI approaches 1), limited by structural, data, and control hazards.',
    keyTakeaways: [
      'Speedup $S = \\frac{k \\cdot n}{k + n - 1}$ for $n$ instructions on a $k$-stage pipeline without stalls.',
      'Stage clock period $T_p = \\max(\\text{stage delays}) + \\text{latch/register delay}$.',
      'Data hazards (RAW, WAR, WAW) are mitigated using operand forwarding and compiler scheduling.',
    ],
    sections: [
      {
        id: 'pipe-speedup',
        heading: 'Pipeline Throughput & Speedup',
        blocks: [
          {
            type: 'equation',
            latex: 'T_{\\text{pipe}} = \\max_{1 \\le i \\le k}(d_i) + d_{\\text{latch}}, \\qquad \\text{Ideal Speedup} = \\frac{T_{\\text{non-pipe}}}{T_{\\text{pipe}}} \\cdot \\frac{1}{1 + \\text{Stall cycles per instr}}',
            label: 'Pipeline Clock & Actual Speedup',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake: Ignoring Non-Uniform Stage Delays',
            text: 'A 5-stage pipeline is NOT automatically $5\\times$ faster. If stage delays are $(10, 20, 15, 25, 10)\\text{ ns}$ with $2\\text{ ns}$ latch delay, non-pipelined time is $80\\text{ ns}$ while pipeline clock is $25 + 2 = 27\\text{ ns}$, giving ideal speedup $80/27 \\approx 2.96\\times$.',
          },
        ],
      },
      {
        id: 'pipe-hazards-table',
        heading: 'Pipeline Hazards Classification',
        blocks: [
          {
            type: 'table',
            headers: ['Hazard Type', 'Cause', 'Resolution'],
            rows: [
              ['Structural', 'Hardware resource conflict (e.g., unified memory)', 'Separate I-cache & D-cache, stall'],
              ['Data (RAW)', 'True dependency: read before prior write completes', 'Operand forwarding; 1-cycle stall for Load-Use'],
              ['Control', 'Branch/jump changes PC after fetch started', 'Branch prediction, delayed branch, flush'],
            ],
          },
        ],
      },
    ],
  },

  'os-proc-sched': {
    summary:
      'CPU scheduling selects which ready process runs next to optimize turnaround time, waiting time, response time, and CPU utilization.',
    keyTakeaways: [
      'Turnaround Time ($TAT$) = Completion Time $-$ Arrival Time.',
      'Waiting Time ($WT$) = Turnaround Time $-$ Burst Time.',
      'SJF / SRTF provably minimize average waiting time.',
    ],
    sections: [
      {
        id: 'sched-formulas',
        heading: 'Key Metrics & Algorithms',
        blocks: [
          {
            type: 'equation',
            latex: 'TAT = CT - AT, \\qquad WT = TAT - BT',
            label: 'Scheduling Time Relations',
          },
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Tip: Convoy Effect & Starvation',
            text: 'FCFS suffers from the Convoy Effect when a long CPU-bound process blocks short I/O-bound processes. SJF/SRTF and Priority scheduling can cause starvation of long/low-priority jobs — solved via Aging.',
          },
        ],
      },
    ],
  },

  'dbms-des-norm': {
    summary:
      'Normalization eliminates insertion, update, and deletion anomalies using functional dependencies (FDs) while preserving lossless join and dependency preservation.',
    keyTakeaways: [
      'A decomposition $(R_1, R_2)$ is lossless iff $(R_1 \\cap R_2) \\to R_1$ or $(R_1 \\cap R_2) \\to R_2$.',
      'Every relation can be decomposed into 3NF with BOTH lossless join and dependency preservation.',
      'BCNF guarantees lossless join, but dependency preservation is not always possible.',
    ],
    sections: [
      {
        id: 'norm-forms',
        heading: 'Normal Forms Hierarchy (1NF to BCNF)',
        blocks: [
          {
            type: 'table',
            headers: ['Normal Form', 'Formal Condition for $X \\to Y$ ($Y \\not\\subseteq X$)', 'Notes'],
            rows: [
              ['2NF', 'No partial dependency of non-prime attribute on any candidate key', 'Every single-attribute key relation is in 2NF'],
              ['3NF', '$X$ is a superkey OR $Y$ is a prime attribute', 'Always lossless & dependency preserving'],
              ['BCNF', '$X$ is a superkey for every non-trivial FD', 'Strictest FD normal form; zero FD redundancy'],
            ],
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake: Checking Only One Candidate Key',
            text: 'A non-prime attribute is one that belongs to NO candidate key. Always find ALL candidate keys first before testing 2NF or 3NF!',
          },
        ],
      },
    ],
  },

  'cn-net-ip': {
    summary:
      'IPv4 subnetting and CIDR (Classless Inter-Domain Routing) govern packet forwarding, longest-prefix matching, and address allocation.',
    keyTakeaways: [
      'A $/p$ subnet has $2^{32-p}$ total addresses and $2^{32-p} - 2$ usable host addresses (for $p \\le 30$).',
      'Route aggregation requires contiguous blocks of equal size aligned on block-size boundaries.',
    ],
    sections: [
      {
        id: 'cidr-rules',
        heading: 'CIDR Addressing & Aggregation Rules',
        blocks: [
          {
            type: 'equation',
            latex: '\\text{Total IPs} = 2^{32 - p}, \\qquad \\text{Usable Hosts} = 2^{32 - p} - 2 \\; (p \\le 30)',
            label: 'Subnet Size Formula',
          },
          {
            type: 'callout',
            variant: 'concept',
            title: 'Longest Prefix Match (LPM)',
            text: 'When a router’s forwarding table has multiple matching CIDR entries for a destination IP, the router always chooses the entry with the largest subnet mask length ($/p$).',
          },
        ],
      },
    ],
  },
};

/**
 * Retrieves structured content for any topic id.
 * Provides a structured baseline for syllabus topics without full custom notes yet.
 */
export function getTopicContent(topic, subject) {
  if (TOPIC_CONTENT[topic.id]) {
    return { ...TOPIC_CONTENT[topic.id], hasFullContent: true };
  }

  return {
    hasFullContent: false,
    summary: `${topic.title} is a ${topic.difficulty.toLowerCase()} topic under ${subject?.name || 'GATE CSE'}. Review the core definitions, standard GATE problem patterns, and formula checkpoints below.`,
    keyTakeaways: [
      `Focus on foundational definitions and boundary cases in ${topic.title}.`,
      'Solve mixed 1-mark conceptual and 2-mark numerical/multi-select problems.',
      'Note recurring pitfalls and time-saving identities in your revision sheet.',
    ],
    sections: [
      {
        id: 'overview-concept',
        heading: 'Core Concept Overview',
        blocks: [
          {
            type: 'paragraph',
            text: `In the GATE CSE syllabus, **${topic.title}** (estimated study time: ${topic.estMinutes} min) tests both conceptual clarity and analytical problem solving under exam constraints.`,
          },
          {
            type: 'callout',
            variant: 'concept',
            title: 'Study Approach',
            text: `Start by mastering the formal definitions and theorems in ${topic.title}, then test your understanding using the PYQ & Practice tab and add key identities to your Bookmarks for rapid revision.`,
          },
        ],
      },
      {
        id: 'exam-checklist',
        heading: 'GATE Preparation Checklist',
        blocks: [
          {
            type: 'list',
            ordered: true,
            items: [
              'Verify standard notation, edge cases, and necessary/sufficient conditions.',
              'Work through at least 5–10 mixed MCQ, MSQ, and NAT problems.',
              'Record any conceptual gaps directly in your Mistake Notebook.',
            ],
          },
        ],
      },
    ],
  };
}
