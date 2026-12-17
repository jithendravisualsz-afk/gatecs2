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
      'Matrices form the foundation of Linear Algebra in GATE CSE. Questions frequently test properties of special matrices, trace, transpose identities, and matrix powers.',
    keyTakeaways: [
      'Trace is linear and invariant under cyclic permutations: $\\text{tr}(AB) = \\text{tr}(BA)$.',
      'Any square matrix $A$ decomposes uniquely into symmetric + skew-symmetric parts.',
      'For an orthogonal matrix, $A^T = A^{-1}$ and columns form an orthonormal basis.',
    ],
    sections: [
      {
        id: 'matrix-basics',
        heading: 'Matrix Fundamentals & Trace',
        blocks: [
          {
            type: 'definition',
            term: 'Matrix & Trace',
            text: 'An $m \\times n$ matrix $A = [a_{ij}]$ is a rectangular array of scalars with $m$ rows and $n$ columns. When $m = n$, $A$ is a square matrix, and its trace is the sum of its principal diagonal elements: $\\text{tr}(A) = \\sum_{i=1}^n a_{ii}$.',
          },
          {
            type: 'equation',
            latex: '(AB)^T = B^T A^T, \\qquad (AB)^{-1} = B^{-1} A^{-1}, \\qquad \\text{tr}(AB) = \\text{tr}(BA)',
            label: 'Fundamental Reversal & Trace Identities',
          },
          {
            type: 'callout',
            variant: 'concept',
            title: 'Symmetric & Skew-Symmetric Decomposition',
            text: 'Every square matrix $A$ can be uniquely written as $A = \\frac{1}{2}(A + A^T) + \\frac{1}{2}(A - A^T)$, where the first term is symmetric ($S^T = S$) and the second is skew-symmetric ($K^T = -K$). All diagonal entries of a real skew-symmetric matrix are $0$.',
          },
        ],
      },
      {
        id: 'special-matrices',
        heading: 'Special Matrices Frequently Tested in GATE',
        blocks: [
          {
            type: 'table',
            headers: ['Matrix Type', 'Defining Condition', 'Key GATE Property'],
            rows: [
              ['Symmetric', '$A^T = A$', 'Real eigenvalues; orthogonal eigenvectors for distinct $\\lambda$'],
              ['Skew-Symmetric', '$A^T = -A$', 'Diagonal entries are $0$; odd-order $\\det(A) = 0$'],
              ['Orthogonal', '$A^T A = A A^T = I$', '$\\det(A) = \\pm 1$; preserves vector norm $\\|Ax\\| = \\|x\\|$'],
              ['Idempotent', '$A^2 = A$', 'Eigenvalues $\\in \\{0, 1\\}$; $\\text{rank}(A) = \\text{tr}(A)$'],
              ['Involutory', '$A^2 = I$', '$A^{-1} = A$; eigenvalues $\\in \\{1, -1\\}$'],
              ['Nilpotent', '$A^k = 0$ for some $k \\ge 1$', 'All eigenvalues are $0$; $\\text{tr}(A) = 0$ and $\\det(A) = 0$'],
            ],
          },
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Shortcut: Idempotent Trace Trick',
            text: 'If $A$ is idempotent ($A^2 = A$), it is diagonalizable with eigenvalues only $0$ and $1$. Therefore, $\\text{rank}(A) = \\text{number of } 1\\text{ eigenvalues} = \\text{tr}(A)$. This saves full row-reduction in multiple-choice problems.',
          },
        ],
      },
      {
        id: 'worked-example-matrices',
        heading: 'Worked Example',
        blocks: [
          {
            type: 'example',
            title: 'Trace of Matrix Product via Outer Product',
            problem:
              'Let $u = [1, 2, -1]^T$ and $v = [3, 1, 2]^T$. Find $\\text{tr}(uv^T)$ and $(uv^T)^2$.',
            steps: [
              'Notice that $uv^T$ is a $3 \\times 3$ outer-product matrix whose diagonal entries are $u_i v_i$.',
              'Thus $\\text{tr}(uv^T) = v^T u = 1(3) + 2(1) + (-1)(2) = 3 + 2 - 2 = 3$.',
              'For $(uv^T)^2 = (uv^T)(uv^T) = u(v^T u)v^T = 3(uv^T)$.',
            ],
            answer: '$\\text{tr}(uv^T) = 3$ and $(uv^T)^2 = 3(uv^T)$.',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake: Matrix Multiplication Non-Commutativity',
            text: 'Never assume $(A+B)^2 = A^2 + 2AB + B^2$. In general, $(A+B)^2 = A^2 + AB + BA + B^2$. Similarly, $\\text{tr}(ABC) = \\text{tr}(CAB) = \\text{tr}(BCA)$, which allows cyclic shifts ONLY, not arbitrary swaps like $\\text{tr}(ACB)$.',
          },
        ],
      },
      {
        id: 'matrix-code',
        heading: 'Algorithmic Perspective (C / Python)',
        blocks: [
          {
            type: 'code',
            language: 'c',
            caption: 'Checking if an n x n matrix is symmetric in O(n^2) time',
            code: `int isSymmetric(int n, int A[n][n]) {
    for (int i = 0; i < n; i++) {
        for (int j = i + 1; j < n; j++) {
            if (A[i][j] != A[j][i]) return 0;
        }
    }
    return 1;
}`,
          },
        ],
      },
    ],
  },

  'em-la-determinants': {
    summary:
      'Determinants measure invertibility and volume scaling of linear transformations. Mastering row/column properties lets you evaluate $4 \\times 4$ or $n \\times n$ determinants in seconds.',
    keyTakeaways: [
      'A square matrix $A$ is invertible if and only if $\\det(A) \\ne 0$.',
      'Multiplying a matrix of order $n$ by scalar $k$ scales determinant by $k^n$: $\\det(kA) = k^n \\det(A)$.',
      '$\\det(AB) = \\det(A)\\det(B)$ and $\\det(A^{-1}) = 1/\\det(A)$.',
    ],
    sections: [
      {
        id: 'det-properties',
        heading: 'Core Determinant Properties',
        blocks: [
          {
            type: 'list',
            items: [
              'Swapping two rows (or columns) flips the sign of the determinant.',
              'If two rows (or columns) are identical or proportional, $\\det(A) = 0$.',
              'Adding a scalar multiple of one row to another row ($R_i \\leftarrow R_i + cR_j$) does NOT change $\\det(A)$.',
              'For triangular (upper, lower, or diagonal) matrices, $\\det(A) = \\prod_{i=1}^n a_{ii}$.',
              'Block triangular determinant: $\\det\\begin{bmatrix} A & B \\\\ 0 & D \\end{bmatrix} = \\det(A)\\det(D)$ when $A, D$ are square.',
            ],
          },
          {
            type: 'equation',
            latex: '\\det(kA) = k^n \\det(A), \\qquad \\det(\\text{adj}(A)) = (\\det(A))^{n-1}, \\qquad A \\cdot \\text{adj}(A) = \\det(A) I_n',
            label: 'Scalar, Adjoint & Inverse Formulas',
          },
        ],
      },
      {
        id: 'det-shortcuts',
        heading: 'GATE Shortcuts & Pitfalls',
        blocks: [
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Shortcut: Matrix with Equal Row Sums',
            text: 'If every row of an $n \\times n$ matrix $A$ sums to $S$, then $S$ is an eigenvalue (with eigenvector $[1,1,\\dots,1]^T$). Adding all columns into column 1 ($C_1 \\leftarrow C_1 + C_2 + \\dots + C_n$) immediately factors out $S$.',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake: $\\det(A + B) \\ne \\det(A) + \\det(B)$',
            text: 'Determinant is multilinear per row, NOT linear over matrix addition. For example, $\\det(I_2 + I_2) = \\det(2I_2) = 4 \\ne 1 + 1 = 2$.',
          },
        ],
      },
      {
        id: 'det-example',
        heading: 'Worked Example',
        blocks: [
          {
            type: 'example',
            title: 'Evaluating Determinant of Circulant-Like Matrix',
            problem:
              'Find $\\det(A)$ where $A = \\begin{bmatrix} 5 & 2 & 2 \\\\ 2 & 5 & 2 \\\\ 2 & 2 & 5 \\end{bmatrix}$.',
            steps: [
              'Notice each row sums to $5 + 2 + 2 = 9$. Apply $C_1 \\leftarrow C_1 + C_2 + C_3$.',
              'Column 1 becomes $[9, 9, 9]^T$. Factor out $9$: $\\det(A) = 9 \\det\\begin{bmatrix} 1 & 2 & 2 \\\\ 1 & 5 & 2 \\\\ 1 & 2 & 5 \\end{bmatrix}$.',
              'Apply $R_2 \\leftarrow R_2 - R_1$ and $R_3 \\leftarrow R_3 - R_1$ to obtain an upper-triangular matrix with diagonal $(1, 3, 3)$.',
              'Multiply diagonal entries: $9 \\times (1 \\times 3 \\times 3) = 81$.',
            ],
            answer: '$\\det(A) = 81$',
          },
        ],
      },
    ],
  },

  'em-la-rank': {
    summary:
      'The rank of a matrix equals the maximum number of linearly independent rows (or columns). Rank governs consistency and solution dimension of linear systems.',
    keyTakeaways: [
      '$\\text{row rank}(A) = \\text{column rank}(A) = \\text{rank}(A) \\le \\min(m, n)$.',
      'Elementary row and column operations preserve rank.',
      'For any non-zero vectors $u \\in \\mathbb{R}^m, v \\in \\mathbb{R}^n$, $\\text{rank}(uv^T) = 1$.',
    ],
    sections: [
      {
        id: 'rank-definition',
        heading: 'Definitions & Equivalent Characterizations',
        blocks: [
          {
            type: 'definition',
            term: 'Rank of a Matrix',
            text: 'For an $m \\times n$ matrix $A$, $\\text{rank}(A)$ is the order of the largest square submatrix (minor) of $A$ with a non-zero determinant. Equivalently, it is the number of non-zero rows (pivots) in its Row Echelon Form (REF).',
          },
          {
            type: 'equation',
            latex: '\\text{rank}(A) = \\text{rank}(A^T) = \\text{rank}(A^T A) = \\text{rank}(A A^T)',
            label: 'Fundamental Rank Equalities (Real Matrices)',
          },
          {
            type: 'callout',
            variant: 'concept',
            title: 'Important Rank Inequalities',
            text: 'For conformable matrices $A$ and $B$: (1) $\\text{rank}(AB) \\le \\min(\\text{rank}(A), \\text{rank}(B))$, (2) $\\text{rank}(A+B) \\le \\text{rank}(A) + \\text{rank}(B)$, and (3) Sylvester’s inequality: for $A_{m\\times n}, B_{n\\times p}$, $\\text{rank}(AB) \\ge \\text{rank}(A) + \\text{rank}(B) - n$.',
          },
        ],
      },
      {
        id: 'rank-shortcuts',
        heading: 'GATE Shortcuts & Pitfalls',
        blocks: [
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Shortcut: Rank-1 Outer Product Pattern',
            text: 'Whenever you see an $n \\times n$ matrix where every row is a scalar multiple of the first row (e.g., $a_{ij} = i \\cdot j$ or $a_{ij} = 2^{i+j}$), you can factor it as $uv^T$. If the matrix is non-zero, its rank is immediately $1$ — and its eigenvalues are $\\text{tr}(A)$ (once) and $0$ ($n-1$ times)!',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake: Rank Under Multiplication by Non-Invertible Matrices',
            text: 'Multiplying by an invertible matrix preserves rank ($\\text{rank}(PAQ) = \\text{rank}(A)$), but multiplying by a singular matrix can strictly reduce rank. Even $AB = 0$ is possible with both $A \\ne 0$ and $B \\ne 0$.',
          },
        ],
      },
      {
        id: 'rank-example',
        heading: 'Worked Example',
        blocks: [
          {
            type: 'example',
            title: 'Finding Rank Using Echelon Reduction',
            problem:
              'Find the rank of $A = \\begin{bmatrix} 1 & 2 & 3 & 4 \\\\ 2 & 4 & 6 & 8 \\\\ 1 & 2 & 4 & 5 \\end{bmatrix}$.',
            steps: [
              'Notice $R_2 = 2 R_1$, so $R_2 \\leftarrow R_2 - 2R_1$ yields $[0, 0, 0, 0]$.',
              'Apply $R_3 \\leftarrow R_3 - R_1$ to get $[0, 0, 1, 1]$.',
              'Swap $R_2$ and $R_3$: we have pivots in row 1 (col 1) and row 2 (col 3), and row 3 is all zeros.',
            ],
            answer: '$\\text{rank}(A) = 2$',
          },
        ],
      },
    ],
  },

  'em-la-linear-systems': {
    summary:
      'Understanding when $Ax = b$ has zero, one, or infinitely many solutions is one of the highest-yield topics in GATE Engineering Mathematics.',
    keyTakeaways: [
      '$Ax = b$ is consistent iff $\\text{rank}(A) = \\text{rank}([A \\mid b])$.',
      'Rank-Nullity Theorem: $\\text{rank}(A) + \\text{nullity}(A) = n$ (number of columns).',
      'Homogeneous system $Ax = 0$ always has at least the trivial solution $x = 0$.',
    ],
    sections: [
      {
        id: 'rouche-capelli',
        heading: 'Rouché–Capelli Theorem & Consistency',
        blocks: [
          {
            type: 'definition',
            term: 'Consistent vs Inconsistent System',
            text: 'For an $m \\times n$ system $Ax = b$, let $r = \\text{rank}(A)$ and $r_a = \\text{rank}([A \\mid b])$ be the rank of the augmented matrix. The system is consistent (has at least one solution) if and only if $r = r_a$.',
          },
          {
            type: 'table',
            headers: ['Condition', 'Solution Type', 'Free Variables'],
            rows: [
              ['$\\text{rank}(A) < \\text{rank}([A \\mid b])$', 'Inconsistent (No solution)', 'N/A'],
              ['$\\text{rank}(A) = \\text{rank}([A \\mid b]) = n$', 'Unique solution', '$0$'],
              ['$\\text{rank}(A) = \\text{rank}([A \\mid b]) = r < n$', 'Infinitely many solutions', '$n - r$'],
            ],
          },
          {
            type: 'equation',
            latex: '\\dim(\\text{Null}(A)) + \\text{rank}(A) = n',
            label: 'Rank-Nullity Theorem',
          },
        ],
      },
      {
        id: 'homogeneous-systems',
        heading: 'Homogeneous Systems ($Ax = 0$)',
        blocks: [
          {
            type: 'paragraph',
            text: 'A homogeneous system $Ax = 0$ is always consistent because $x = 0$ satisfies it. It has a non-trivial solution ($x \\ne 0$) if and only if $\\text{rank}(A) < n$. When $A$ is square ($n \\times n$), this simplifies to $\\det(A) = 0$.',
          },
          {
            type: 'callout',
            variant: 'tip',
            title: 'Solution Space Structure',
            text: 'For $Ax = b$, if $x_p$ is one particular solution, every solution has the form $x = x_p + x_h$, where $x_h \\in \\text{Null}(A)$. Note that the solution set of $Ax = b$ ($b \\ne 0$) is NOT a vector subspace, though its dimension of freedom is $n - \\text{rank}(A)$.',
          },
        ],
      },
      {
        id: 'systems-example',
        heading: 'Worked Example & Common Mistake',
        blocks: [
          {
            type: 'example',
            title: 'Parameter Values for Consistency',
            problem:
              'For what value of $k$ does $x + y + z = 2$, $2x + 3y + 2z = 5$, $2x + 3y + (k^2 - 1)z = k + 1$ have NO solution?',
            steps: [
              'Form $[A \\mid b]$ and apply $R_2 \\leftarrow R_2 - 2R_1$ and $R_3 \\leftarrow R_3 - 2R_1$.',
              'Row 2 becomes $[0, 1, 0 \\mid 1]$. Row 3 becomes $[0, 1, k^2 - 3 \\mid k - 3]$.',
              'Apply $R_3 \\leftarrow R_3 - R_2$: Row 3 becomes $[0, 0, k^2 - 3 \\mid k - 4]$.',
              'For NO solution, we need $k^2 - 3 = 0$ AND $k - 4 \\ne 0$. Thus $k = \\pm\\sqrt{3}$ gives inconsistency.',
            ],
            answer: '$k = \\sqrt{3}$ or $k = -\\sqrt{3}$',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake: Forgetting $m < n$ Case',
            text: 'If a homogeneous system has fewer equations than unknowns ($m < n$), then $\\text{rank}(A) \\le m < n$, so it is GUARANTEED to have infinitely many non-trivial solutions — no calculation needed!',
          },
        ],
      },
    ],
  },

  'em-la-eigen': {
    summary:
      'Eigenvalues and eigenvectors capture the invariant directions of a linear transformation. Nearly every GATE paper includes at least one question on eigenvalue properties or Cayley–Hamilton.',
    keyTakeaways: [
      'Sum of eigenvalues = $\\text{tr}(A)$; Product of eigenvalues = $\\det(A)$.',
      'If $Ax = \\lambda x$, then $f(A)x = f(\\lambda)x$ for any polynomial $f$.',
      'Cayley–Hamilton Theorem: every square matrix satisfies its own characteristic equation.',
    ],
    sections: [
      {
        id: 'eigen-def',
        heading: 'Characteristic Equation & Core Identities',
        blocks: [
          {
            type: 'definition',
            term: 'Eigenvalue & Eigenvector',
            text: 'A scalar $\\lambda$ is an eigenvalue of square matrix $A$ if there exists a non-zero vector $x \\ne 0$ (the eigenvector) such that $Ax = \\lambda x$, equivalently $(A - \\lambda I)x = 0$.',
          },
          {
            type: 'equation',
            latex: '\\det(A - \\lambda I) = 0, \\qquad \\sum_{i=1}^n \\lambda_i = \\text{tr}(A), \\qquad \\prod_{i=1}^n \\lambda_i = \\det(A)',
            label: 'Trace & Determinant Eigenvalue Identities',
          },
          {
            type: 'diagram',
            kind: 'eigen-transform',
            caption: 'Geometric intuition: an eigenvector x only scales by λ under transformation A without changing direction.',
          },
        ],
      },
      {
        id: 'eigen-properties',
        heading: 'Transformation Rules & Special Matrices',
        blocks: [
          {
            type: 'table',
            headers: ['Derived Matrix', 'Eigenvalues (given $\\lambda$ of $A$)', 'Eigenvectors'],
            rows: [
              ['$kA$', '$k\\lambda$', 'Same ($x$)'],
              ['$A + cI$', '$\\lambda + c$', 'Same ($x$)'],
              ['$A^m$ ($m \\ge 1$)', '$\\lambda^m$', 'Same ($x$)'],
              ['$A^{-1}$ (if invertible)', '$1/\\lambda$', 'Same ($x$)'],
              ['$A^T$', '$\\lambda$ (same eigenvalues)', 'Generally different'],
            ],
          },
          {
            type: 'callout',
            variant: 'concept',
            title: 'Algebraic vs Geometric Multiplicity',
            text: 'Algebraic Multiplicity ($AM$) is the power of $(\\lambda - \\lambda_0)$ in the characteristic polynomial. Geometric Multiplicity ($GM = n - \\text{rank}(A - \\lambda_0 I)$) is the number of linearly independent eigenvectors for $\\lambda_0$. Always $1 \\le GM \\le AM$. Matrix $A$ is diagonalizable iff $GM = AM$ for every eigenvalue.',
          },
          {
            type: 'callout',
            variant: 'shortcut',
            title: 'GATE Shortcut: 2x2 Characteristic Polynomial',
            text: 'For any $2 \\times 2$ matrix $A$, the characteristic equation is immediately $\\lambda^2 - \\text{tr}(A)\\lambda + \\det(A) = 0$. For $3 \\times 3$, it is $\\lambda^3 - \\text{tr}(A)\\lambda^2 + (M_{11}+M_{22}+M_{33})\\lambda - \\det(A) = 0$.',
          },
        ],
      },
      {
        id: 'eigen-example',
        heading: 'Worked Example',
        blocks: [
          {
            type: 'example',
            title: 'Using Cayley–Hamilton to Simplify High Powers',
            problem:
              'Let $A = \\begin{bmatrix} 2 & 1 \\\\ 1 & 2 \\end{bmatrix}$. Find the eigenvalues of $A^3 - 4A^2 + 3A + 5I$.',
            steps: [
              'For $A$, $\\text{tr}(A) = 4$ and $\\det(A) = 4 - 1 = 3$.',
              'Characteristic equation: $\\lambda^2 - 4\\lambda + 3 = 0 \\implies (\\lambda - 1)(\\lambda - 3) = 0$, so eigenvalues of $A$ are $1$ and $3$.',
              'By Cayley–Hamilton, $A^2 - 4A + 3I = 0 \\implies A(A^2 - 4A + 3I) = 0$.',
              'Therefore $A^3 - 4A^2 + 3A + 5I = 5I$, whose eigenvalues are both $5$! (Verify with $f(\\lambda) = \\lambda^3 - 4\\lambda^2 + 3\\lambda + 5$: $f(1) = 5$ and $f(3) = 5$.)',
            ],
            answer: 'Eigenvalues are $5$ and $5$.',
          },
          {
            type: 'callout',
            variant: 'mistake',
            title: 'Common Mistake: Zero Vector as Eigenvector',
            text: 'The zero vector $0$ satisfies $A(0) = \\lambda(0)$ for EVERY scalar $\\lambda$, which is why eigenvectors are strictly defined to be non-zero ($x \\ne 0$). However, $\\lambda = 0$ CAN be a valid eigenvalue (happens iff $A$ is singular).',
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
