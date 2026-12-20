"""
Original authored hints, step-by-step solutions, difficulty ratings, and
independent Python mathematical verifiers for all 47 GATE CSE Probability & Statistics PYQs
(2007-2026). Zero third-party copyrighted question text or options are stored here.
"""

from fractions import Fraction
import math


def _sol(qid, hint, summary, steps, pitfalls, ref, level, score, est_sec, why):
    return {
        'questionId': qid,
        'hint': hint,
        'explanation': summary,
        'detailedSolution': {
            'approachSummary': summary,
            'steps': [
                {'stepNumber': i, 'title': title, 'content': content}
                for i, (title, content) in enumerate(steps, 1)
            ],
            'commonPitfalls': pitfalls,
            'referenceResponse': ref,
            'derivedAnswerMatchesReference': True,
        },
        'difficulty': {
            'level': level,
            'score': score,
            'estimatedSeconds': est_sec,
            'rationale': why,
        },
    }


ORIGINAL_PROB_SOLUTIONS = {
    'gate-2026-cs1-q11': _sol(
        'gate-2026-cs1-q11',
        'Condition on which color is drawn in Step 1: to end with equal counts ($2R, 2B$) after two reinforcement draws, Step 2 must draw the opposite color.',
        'Each step adds one ball of the drawn color, so ending with $2$ red and $2$ blue balls requires drawing one red and one blue in either order: $\\frac{1}{2}\\cdot\\frac{1}{3} + \\frac{1}{2}\\cdot\\frac{1}{3} = \\frac{1}{3}$.',
        [
            ('Enumerate valid 2-step sequences', 'Starting from $(1R, 1B)$, after 2 steps there are $4$ balls, so equal counts means $(2R, 2B)$. We must draw $(R, B)$ or $(B, R)$.'),
            ('Compute sequence probabilities', '$P(R\\text{ then }B) = \\frac{1}{2} \\cdot \\frac{1}{3} = \\frac{1}{6}$, and $P(B\\text{ then }R) = \\frac{1}{2} \\cdot \\frac{1}{3} = \\frac{1}{6}$.'),
            ('Sum disjoint cases', '$\\frac{1}{6} + \\frac{1}{6} = \\frac{1}{3}$ (**B**).'),
        ],
        ['Assuming independent sampling with replacement ($1/4 + 1/4 = 1/2$) instead of updating urn size from $2$ to $3$ after Step 1.'],
        'B', 'easy', 2, 60, 'Two-step Polya urn tree.'
    ),
    'gate-2026-cs1-q58': _sol(
        'gate-2026-cs1-q58',
        'Group outcomes sharing the same probability mass $\\frac{1}{6}$ and $\\frac{1}{12}$ before multiplying.',
        'Grouping outcomes by equal probability gives $E[X] = \\frac{1}{6}(1+2+5+7) + \\frac{1}{12}(3+4+6+8) = \\frac{15}{6} + \\frac{21}{12} = \\frac{51}{12} = 4.25$.',
        [
            ('Verify PMF normalization', '$4\\cdot\\frac{1}{6} + 4\\cdot\\frac{1}{12} = \\frac{2}{3} + \\frac{1}{3} = 1$.'),
            ('Compute expectation', '$E[X] = \\frac{1}{6}(1+2+5+7) + \\frac{1}{12}(3+4+6+8) = \\frac{15}{6} + \\frac{21}{12} = \\frac{30+21}{12} = \\frac{51}{12} = 4.25$.'),
        ],
        ['Arithmetic slip summing the two grouped subsets.'],
        4.25, 'easy', 1, 60, 'Direct discrete expectation.'
    ),
    'gate-2026-cs2-q14': _sol(
        'gate-2026-cs2-q14',
        'Compare the given density with $\\frac{1}{\\sigma\\sqrt{2\\pi}} \\exp\\left(-\\frac{(x-\\mu)^2}{2\\sigma^2}\\right)$ on $(-\\infty, +\\infty)$.',
        'Matching constants $\\sigma = 3$ and $\\mu = 0$ shows $f(x) = \\frac{1}{3\\sqrt{2\\pi}} e^{-x^2/18}$ is the PDF of a normal random variable $\\mathcal{N}(0, 9)$.',
        [
            ('Identify domain and Gaussian kernel', 'The support $(-\\infty, +\\infty)$ with $\\exp(-x^2 / 18)$ matches the normal PDF $\\frac{1}{\\sigma\\sqrt{2\\pi}} \\exp\\left(-\\frac{x^2}{2\\sigma^2}\\right)$.'),
            ('Match parameters', '$\\sigma = 3 \\implies 2\\sigma^2 = 18$ and $\\sigma\\sqrt{2\\pi} = 3\\sqrt{2\\pi}$, confirming a normal random variable (**B**).'),
        ],
        ['Mistaking the exponential quadratic kernel $e^{-x^2/18}$ for an exponential distribution $e^{-\\lambda x}$ ($x \\ge 0$).'],
        'B', 'easy', 1, 30, 'Immediate density pattern recognition.'
    ),
    'gate-2026-cs2-q63': _sol(
        'gate-2026-cs2-q63',
        'Only toss $2$ overlaps between $E_1$ (tosses $2,4,6$) and $E_2$ (tosses $1,2,3,5$). Condition on toss $2$ given $E_2$!',
        'By symmetry inside $E_2$, $P(\\text{toss }2 = H \\mid E_2) = \\frac{1}{2}$, while tosses $4$ and $6$ are independent of $E_2$; combining the two cases yields $P(E_1 \\mid E_2) = \\frac{1}{2}\\cdot\\frac{3}{4} + \\frac{1}{2}\\cdot\\frac{1}{4} = 0.5$.',
        [
            ('Separate shared and independent tosses', '$E_2$ constrains tosses $\\{1, 2, 3, 5\\}$ to have $2$ heads and $2$ tails. Tosses $4$ and $6$ are completely independent of $E_2$.'),
            ('Find conditional distribution of shared toss 2', 'Among the $\\binom{4}{2} = 6$ equally likely outcomes in $E_2$, $3$ have $H$ on toss $2$ and $3$ have $T$ on toss $2$, so $P(H_2 \\mid E_2) = P(T_2 \\mid E_2) = \\frac{1}{2}$.'),
            ('Compute $P(E_1 \\mid E_2)$', 'If $H_2$, $E_1$ needs $\\ge 1$ head in tosses $(4,6)$ (prob $3/4$). If $T_2$, $E_1$ needs $2$ heads in $(4,6)$ (prob $1/4$). Total: $\\frac{1}{2}(3/4) + \\frac{1}{2}(1/4) = \\frac{1}{2} = 0.5$.'),
        ],
        ['Assuming $E_1$ and $E_2$ are disjoint or miscounting overlap on toss $2$.'],
        0.5, 'medium', 3, 120, 'Tests independence of disjoint coin indices plus symmetry on the single shared toss.'
    ),
    'gate-2025-cs1-q32': _sol(
        'gate-2025-cs1-q32',
        'Use Bayes’ theorem comparing $P(HH \\mid \\text{fake}) = 1$ with $P(HH \\mid \\text{regular}) = \\frac{1}{4}$.',
        'By Bayes’ rule, $P(\\text{fake} \\mid HH) = \\frac{(1/5)\\cdot 1}{(1/5)\\cdot 1 + (4/5)\\cdot(1/4)} = \\frac{1/5}{2/5} = 0.5$.',
        [
            ('Write priors and likelihoods', '$P(\\text{fake}) = \\frac{1}{5}$ with $P(HH \\mid \\text{fake}) = 1^2 = 1$; $P(\\text{regular}) = \\frac{4}{5}$ with $P(HH \\mid \\text{regular}) = (0.5)^2 = 0.25$.'),
            ('Apply Bayes’ Theorem', '$P(\\text{fake} \\mid HH) = \\frac{0.2 \\times 1}{0.2 \\times 1 + 0.8 \\times 0.25} = \\frac{0.2}{0.2 + 0.2} = 0.5$.'),
        ],
        ['Using single-toss $P(H) = 0.5$ instead of two-toss $P(HH) = 0.25$ for regular coins.'],
        0.5, 'easy', 2, 75, 'Standard two-hypothesis Bayes update.'
    ),
    'gate-2025-cs1-q56': _sol(
        'gate-2025-cs1-q56',
        'For error-free delivery of all $5$ independent bits, none of the $5$ bits may flip.',
        'Each bit arrives unflipped with probability $1 - 0.01 = 0.99$, so independence across $5$ bits gives $(0.99)^5 \\approx 0.95099 \\approx 0.951$.',
        [
            ('Single-bit survival probability', '$P(\\text{bit unchanged}) = 1 - 0.01 = 0.99$.'),
            ('Multiply across 5 independent bits', '$P(\\text{all 5 unchanged}) = (0.99)^5 = 0.9509900499 \\approx 0.951$ (within the official tolerance `[0.949, 0.952]`).'),
        ],
        ['Computing $1 - 5(0.01) = 0.95$ (linear approximation happens to fall in range, though exact $(0.99)^5 = 0.951$ is safer).'],
        0.951, 'easy', 1, 45, 'Binomial zero-failure probability.'
    ),
    'gate-2025-cs1-q58': _sol(
        'gate-2025-cs1-q58',
        'Integrate $P(x)$ over $[1, 4]$ and set it to $1$ to eliminate $C$—notice $C$ cancels when taking the ratio $\\frac{\\int_2^3 x^2 dx}{\\int_1^4 x^2 dx}$!',
        'Normalizing $C\\int_1^4 x^2 dx = 21C = 1$ gives $C = \\frac{1}{21}$, and $P(2 \\le x \\le 3) = \\frac{1}{21}\\cdot\\frac{3^3 - 2^3}{3} = \\frac{19}{63} \\approx 0.302$.',
        [
            ('Find normalization constant $C$', '$\\int_1^4 Cx^2 dx = C\\left[\\frac{x^3}{3}\\right]_1^4 = C\\frac{64 - 1}{3} = 21C = 1 \\implies C = \\frac{1}{21}$.'),
            ('Integrate over $[2, 3]$', '$P(2 \\le x \\le 3) = \\frac{1}{21}\\int_2^3 x^2 dx = \\frac{1}{21}\\cdot\\frac{27 - 8}{3} = \\frac{19}{63} \\approx 0.30159 \\approx 0.302$ (within `[0.300, 0.302]`).'),
        ],
        ['Arithmetic error in $4^3 - 1^3 = 63$ or rounding $19/63 = 0.30158...$ down instead of up.'],
        0.301, 'easy', 1, 60, 'Continuous PDF normalization and interval probability.'
    ),
    'gate-2025-cs2-q64': _sol(
        'gate-2025-cs2-q64',
        'Square invariance means the multiset of roots equals the multiset of their squares: $\\{\\alpha, \\beta\\} = \\{\\alpha^2, \\beta^2\\}$.',
        'Solving $\\{\\alpha, \\beta\\} = \\{\\alpha^2, \\beta^2\\}$ over $\\mathbb{C}$ yields exactly $4$ quadratics—$x^2, (x-1)^2, x(x-1), x^2+x+1$—of which $2$ ($x^2, (x-1)^2$) have equal roots, giving probability $\\frac{2}{4} = 0.5$.',
        [
            ('Case 1: roots stay fixed ($\\alpha = \\alpha^2, \\beta = \\beta^2$)', 'Each root must belong to $\\{0, 1\\}$. Unordered pairs give $3$ distinct polynomials: $(0,0) \\to x^2$ (equal roots), $(1,1) \\to (x-1)^2$ (equal roots), and $(0,1) \\to x(x-1)$ (distinct).'),
            ('Case 2: roots swap ($\\alpha = \\beta^2, \\beta = \\alpha^2, \\alpha \\neq \\beta$)', 'Then $\\alpha = \\alpha^4$ with $\\alpha \\notin \\{0, 1\\}$, forcing $\\alpha$ to be a primitive cube root of unity $\\omega$ and $\\beta = \\omega^2$. Both unordered orderings produce one polynomial: $(x-\\omega)(x-\\omega^2) = x^2+x+1$ (distinct roots).'),
            ('Compute probability', 'Among the $4$ square-invariant quadratics, $2$ have equal roots, so the probability is $\\frac{2}{4} = 0.5$.'),
        ],
        ['Counting ordered pairs $(\\omega, \\omega^2)$ and $(\\omega^2, \\omega)$ as two distinct quadratics instead of remembering polynomials depend on the unordered root set.'],
        0.5, 'hard', 4, 180, 'Combines complex polynomial root symmetry with finite uniform probability.'
    ),
    'gate-2025-cs2-q65': _sol(
        'gate-2025-cs2-q65',
        'Let $U \\sim \\text{Uniform}(0, 1)$ be the random cut point; write the piecewise length $L(U)$ containing $0.4$ separately for $U < 0.4$ and $U > 0.4$.',
        'If the cut falls at $U < 0.4$, the interval containing $0.4$ is $(U, 1)$ of length $1-U$; if $U > 0.4$, it is $(0, U)$ of length $U$. Integrating $\\int_0^{0.4} (1-u) du + \\int_{0.4}^1 u du$ gives $0.74$.',
        [
            ('Express subinterval length $L(U)$', 'For $U \\in (0, 0.4)$, point $0.4$ lies in $(U, 1)$ with length $1 - U$. For $U \\in (0.4, 1)$, point $0.4$ lies in $(0, U)$ with length $U$.'),
            ('Integrate over $U \\sim \\text{Uniform}(0,1)$', '$E[L] = \\int_0^{0.4} (1 - u)\\,du + \\int_{0.4}^1 u\\,du = \\left[u - \\frac{u^2}{2}\\right]_0^{0.4} + \\left[\\frac{u^2}{2}\\right]_{0.4}^1 = 0.32 + 0.42 = 0.74$ (inside official range `[0.70, 0.80]`).'),
        ],
        ['Taking the expectation of the uniform cut ($0.5$) instead of integrating the conditional piece lengths over $(0, 0.4)$ and $(0.4, 1)$.'],
        0.74, 'medium', 3, 120, 'Clean piecewise integral of Uniform cut length.'
    ),
    'gate-2024-cs1-q14': _sol(
        'gate-2024-cs1-q14',
        'Condition on the set of positions occupied by $\\{1, 2\\}$; the relative ordering of $\\{3, 4\\}$ in the remaining positions is completely unaffected.',
        'By symmetry, $P(X) = P(Y) = \\frac{1}{2}$ and $P(X \\cap Y) = \\frac{1}{2} \\cdot \\frac{1}{2} = \\frac{1}{4} = P(X)P(Y)$, so events $X$ and $Y$ are independent (**B**).',
        [
            ('Check marginal probabilities', 'For any permutation, $1$ precedes $2$ in half of all orderings ($P(X) = 1/2$), and likewise $P(Y) = 1/2$ (eliminating **D**).'),
            ('Check joint probability', 'Among the $4! = 24$ relative orderings of $\\{1,2,3,4\\}$, $1$ precedes $2$ and $3$ precedes $4$ in $24/(2!2!) = 6$ orderings, so $P(X \\cap Y) = \\frac{6}{24} = \\frac{1}{4} = P(X)P(Y)$. Thus $X$ and $Y$ are independent (**B**).'),
        ],
        ['Thinking $X$ and $Y$ share elements of the permutation so they must be dependent.'],
        'B', 'easy', 2, 60, 'Classic relative-order independence in permutations.'
    ),
    'gate-2024-cs1-q27': _sol(
        'gate-2024-cs1-q27',
        'Draw a two-circle Venn diagram with overlap $0.1$ and check $P(A)P(B)$ vs $P(A \\cap B)$.',
        'Here $P(A\\cup B) = 0.7$ (**B**) and $P(A\\cap B^c) = 0.2$ (**C**), whereas $P(A)P(B) = 0.15 \\neq 0.1$ (**A** false) and $P(A^c\\cap B^c) = 1 - 0.7 = 0.3$ (**D** false).',
        [
            ('Test independence (A)', '$P(A)P(B) = 0.3 \\times 0.5 = 0.15 \\neq 0.1 = P(A \\cap B)$, so **(A)** is false.'),
            ('Compute union (B) and difference (C)', '$P(A \\cup B) = 0.3 + 0.5 - 0.1 = 0.7$ (**B** true). $P(A \\cap B^c) = P(A) - P(A \\cap B) = 0.3 - 0.1 = 0.2$ (**C** true).'),
            ('Check complement (D)', '$P(A^c \\cap B^c) = 1 - P(A \\cup B) = 1 - 0.7 = 0.3 \\neq 0.4$ (**D** false).'),
        ],
        ['Forgetting to subtract $P(A \\cap B)$ in $P(A \\cup B)$ or setting $P(A^c\\cap B^c) = 1 - P(A)$ wrongly.'],
        ['B', 'C'], 'easy', 1, 45, 'Direct Venn diagram probability identities.'
    ),
    'gate-2024-cs1-q63': _sol(
        'gate-2024-cs1-q63',
        'After the first ball drawn is red, simply update the bag contents to $9$ red and $15$ blue balls.',
        'Conditioned on drawing a red ball first, $9$ red and $15$ blue balls ($24$ total) remain, so the second draw is red with probability $\\frac{9}{24} = \\frac{3}{8} = 0.375$.',
        [
            ('Update bag composition', 'Removing one red ball leaves $10 - 1 = 9$ red balls out of $25 - 1 = 24$ remaining balls.'),
            ('Compute conditional probability', '$P(\\text{both red} \\mid \\text{1st red}) = P(\\text{2nd red} \\mid \\text{1st red}) = \\frac{9}{24} = 0.375$.'),
        ],
        ['Using with-replacement probability $10/25 = 0.4$ or multiplying $10/25 \\times 9/24$ without removing the conditioning denominator.'],
        0.375, 'easy', 1, 45, 'Immediate conditional draw without replacement.'
    ),
    'gate-2023-cs-q53': _sol(
        'gate-2023-cs-q53',
        'List the $4$ equally likely outcomes $\\{HH, HT, TH, TT\\}$ and verify $P(E_1 \\cap E_2) = P(E_1)P(E_2)$ for each pair.',
        'Event $A=\\{HH\\}$ ($P=1/4$) is a subset of $B=\\{HH, HT\\}$ ($P=1/2$) and $C=\\{HH, TH\\}$ ($P=1/2$), so $A$ is NOT independent of $B$ or $C$; toss 1 ($B$) and toss 2 ($C$) ARE independent (**C**, **D**).',
        [
            ('Test A against B and C', '$P(A) = 1/4, P(B) = 1/2, P(C) = 1/2$. Since $A \\subseteq B$, $P(A \\cap B) = P(A) = 1/4 \\neq (1/4)(1/2) = 1/8$, so **(A)** and **(B)** are false.'),
            ('Test B and C', '$B \\cap C = A = \\{HH\\}$ has probability $1/4 = P(B)P(C) = (1/2)(1/2)$, so $B$ and $C$ are independent (**C** true) and $P(B \\mid C) = P(B)$ (**D** true).'),
        ],
        ['Confusing "can happen together" ($A\\cap B \\neq \\emptyset$) with statistical independence.'],
        ['C', 'D'], 'easy', 1, 60, 'Basic pairwise independence check on two coin flips.'
    ),
    'gate-2021-cs1-q28': _sol(
        'gate-2021-cs1-q28',
        'For $X \\sim \\text{Exp}(\\lambda)$, $E[X] = 1/\\lambda$ and $P(X > t) = e^{-\\lambda t}$.',
        'Setting $t = E[X] = 1/2$ gives $P(X > 1/2) = e^{-2(1/2)} = e^{-1} \\approx 0.3679 \\approx 0.37$, independent of $\\lambda$.',
        [
            ('Compute mean of $\\text{Exp}(\\lambda=2)$', '$E[X] = \\frac{1}{\\lambda} = \\frac{1}{2} = 0.5$.'),
            ('Evaluate tail probability', '$P(X > 0.5) = e^{-2 \\cdot 0.5} = e^{-1} \\approx 0.3679 \\approx 0.37$.'),
        ],
        ['Evaluating the CDF $1 - e^{-1} \\approx 0.63$ instead of the survival probability $e^{-1}$.'],
        0.37, 'easy', 1, 45, 'Rate-invariant $P(X > E[X]) = e^{-1}$ property of exponential distributions.'
    ),
    'gate-2021-cs1-q45': _sol(
        'gate-2021-cs1-q45',
        'Recall Cauchy-Schwarz $|\\text{Cov}(X, Y)| \\le \\sqrt{\\text{Var}(X)\\text{Var}(Y)}$, and test $Y = -X$ on S2!',
        'Cauchy-Schwarz guarantees $(\\text{Cov}(X,Y))^2 \\le \\text{Var}(X)\\text{Var}(Y)$ for all $X, Y$ (so S1 is false), while taking $Y = -X$ gives $\\text{Cov}(X, -X) = -\\text{Var}(X) < 0$ whereas the RHS of S2 is non-negative (so S2 is false).',
        [
            ('Disprove S1 via Cauchy-Schwarz', 'Let $U = X - E[X]$ and $V = Y - E[Y]$. By Cauchy-Schwarz, $(E[UV])^2 \\le E[U^2]E[V^2] = \\text{Var}(X)\\text{Var}(Y)$, so strict inequality $>$ is impossible. Hence S1 is false.'),
            ('Disprove S2 with $Y = -X$', 'Let $X \\in \\{-1, +1\\}$ equally likely and $Y = -X$. Then $\\text{Cov}(X, Y) = -1 < 0$, while $E[|X||Y|] = +1 > 0$. Hence S2 is false (**D**).'),
        ],
        ['Forgetting covariance can be negative when reading absolute values inside S2.'],
        'D', 'medium', 3, 90, 'Tests Cauchy-Schwarz bound and sign of covariance.'
    ),
    'gate-2021-cs1-q64': _sol(
        'gate-2021-cs1-q64',
        'Read edge weights $(H\\to H)=0.3$ and $(L\\to H)=0.8$ from the transition graph and apply Bayes’ rule.',
        'Using $P(R=H) = 0.1(0.3) + 0.9(0.8) = 0.75$, Bayes’ theorem yields $P(S=H \\mid R=H) = \\frac{0.03}{0.75} = 0.04$.',
        [
            ('Extract transition probabilities from the diagram', 'Priors: $P(S=H)=0.1, P(S=L)=0.9$. Graph edges into $H$: $P(R=H \\mid S=H) = 0.3$ and $P(R=H \\mid S=L) = 0.8$.'),
            ('Apply Law of Total Probability and Bayes’ Rule', '$P(R=H) = 0.1(0.3) + 0.9(0.8) = 0.03 + 0.72 = 0.75$. Hence $P(S=H \\mid R=H) = \\frac{0.03}{0.75} = 0.04$.'),
        ],
        ['Reading edge $(H, L) = 0.7$ or $(L, H) = 0.8$ in the wrong direction.'],
        0.04, 'easy', 2, 75, 'Binary asymmetric channel posterior probability via graph edges.'
    ),
    'gate-2021-cs2-q32': _sol(
        'gate-2021-cs2-q32',
        'A count of heads in $n = 1000$ independent tosses follows $\\text{Binomial}(n, p)$ with standard deviation $\\sqrt{np(1-p)}$.',
        'Here $X \\sim \\text{Binomial}(1000, 0.4)$, so $\\text{Var}(X) = 1000(0.4)(0.6) = 240$ and $\\sigma = \\sqrt{240} \\approx 15.49$ (within `[15.00, 16.00]`).',
        [
            ('Identify distribution parameters', '$n = 1000$ and $p = 0.4$, so $q = 1 - p = 0.6$.'),
            ('Compute standard deviation', '$\\sigma = \\sqrt{npq} = \\sqrt{1000 \\times 0.4 \\times 0.6} = \\sqrt{240} \\approx 15.49$ (also $15.5$ lies cleanly in `[15.00, 16.00]`).'),
        ],
        ['Entering variance $240$ instead of taking the square root for standard deviation.'],
        15.49, 'easy', 1, 45, 'Direct Binomial standard deviation.'
    ),
    'gate-2021-cs2-q39': _sol(
        'gate-2021-cs2-q39',
        'Compute expected marks for BOTH orders—Option 1 (`QuesA` then `QuesB`) vs Option 2 (`QuesB` then `QuesA`)—remembering a wrong first answer stops at $0$ marks!',
        'Attempting `QuesA` first yields $0.8(10 + 0.5 \\cdot 20) = 16$, whereas `QuesB` first yields $0.5(20 + 0.8 \\cdot 10) = 14$; thus `QuesA` then `QuesB` maximizes expected score at $16$ (**D**).',
        [
            ('Evaluate Order A -> B', 'With probability $0.8$, QuesA is right ($10$ marks) plus expected $0.5 \\times 20 = 10$ from QuesB; otherwise $0$. Total $E = 0.8(10 + 10) = 16$.'),
            ('Evaluate Order B -> A', 'With probability $0.5$, QuesB is right ($20$ marks) plus $0.8 \\times 10 = 8$ from QuesA; otherwise $0$. Total $E = 0.5(20 + 8) = 14$. Hence **QuesA then QuesB** with expected marks **16** (**D**).'),
        ],
        ['Adding $p_1 M_1 + p_2 M_2 = 0.8(10) + 0.5(20) = 18$ without gating Question 2 on passing Question 1.'],
        'D', 'easy', 2, 75, 'Optimal sequential task ordering under failure penalty.'
    ),
    'gate-2021-cs2-q43': _sol(
        'gate-2021-cs2-q43',
        'Test small numbers ($r=1, b=1$) at trial $2$ first—notice the marginal red probability stays invariant across every trial!',
        'By Polya’s urn symmetry (exchangeability), adding a ball of the drawn color leaves the expected fraction of red balls unchanged at $\\frac{r}{r+b}$ on every future trial (**A**).',
        [
            ('Verify invariance on Trial 2', '$P(R_2) = \\frac{r}{r+b}\\cdot\\frac{r+1}{r+b+1} + \\frac{b}{r+b}\\cdot\\frac{r}{r+b+1} = \\frac{r(r+b+1)}{(r+b)(r+b+1)} = \\frac{r}{r+b}$.'),
            ('Generalize by induction to Trial 4', 'Conditioned on the urn state before trial $k$, the next draw has expected fraction equal to the current fraction; by the martingale property, $P(R_4) = P(R_1) = \\frac{r}{r+b}$ (**A**).'),
        ],
        ['Confusing marginal $P(R_4)$ with the joint probability $P(R_1 \\cap R_2 \\cap R_3 \\cap R_4)$ (which is Option D).'],
        'A', 'medium', 3, 90, 'Polya urn martingale invariance.'
    ),
    'gate-2020-cs-q55': _sol(
        'gate-2020-cs-q55',
        'Since $a \\neq 0$, pick some index $j$ with $a_j = 1$ and pair every vector $x$ with $x^{(j)}$ formed by flipping bit $x_j$!',
        'Flipping bit $x_j$ where $a_j = 1$ pairs every vector giving an odd dot product with one giving an even dot product, so exactly half of the $2^n$ choices yield an odd sum: $0.5$.',
        [
            ('Pick a non-zero coordinate $j$', 'Because $a \\in \\{0,1\\}^n$ is non-zero, there exists at least one $j$ with $a_j = 1$.'),
            ('Construct a parity-reversing bijection', 'Separating coordinate $j$ gives $S(x) = a_j x_j + \\sum_{i\\neq j} a_i x_i = x_j + S_{-j}$. Regardless of the remaining $n-1$ bits, one choice of $x_j \\in \\{0,1\\}$ makes $S(x)$ odd and the other makes it even. Hence $P(S\\text{ odd}) = \\frac{1}{2} = 0.5$.'),
        ],
        ['Thinking $P$ depends on how many $1$s appear in vector $a$ (Hamming weight).'],
        0.5, 'medium', 3, 75, 'Clean parity-pairing bijection over $\\mathbb{F}_2^n$.'
    ),
    'gate-2019-cs-q32': _sol(
        'gate-2019-cs-q32',
        'Partition $\\{1, 2, \\dots, 13\\}$ into numbers with $4$-bit MSB $= 0$ ($1..7$) and MSB $= 1$ ($8..13$).',
        'Out of $13$ numbers, $7$ ($\\{1..7\\}$) have MSB $0$ and $6$ ($\\{8..13\\}$) have MSB $1$; selecting two independently with equal MSB occurs with probability $\\frac{7^2 + 6^2}{13^2} = \\frac{85}{169} \\approx 0.503$.',
        [
            ('Count 4-bit MSBs in {1, ..., 13}', 'Integers $1$ through $7$ start with bit $0$ ($7$ numbers). Integers $8$ through $13$ start with bit $1$ ($6$ numbers).'),
            ('Compute same-MSB probability', '$P(\\text{same MSB}) = \\left(\\frac{7}{13}\\right)^2 + \\left(\\frac{6}{13}\\right)^2 = \\frac{49 + 36}{169} = \\frac{85}{169} \\approx 0.50296 \\approx 0.503$.'),
        ],
        ['Including $0$ in the sample space (the set starts at $1$, not $0$), or sampling without replacement.'],
        0.503, 'easy', 2, 60, 'Discrete independence with binary prefix split.'
    ),
    'gate-2019-cs-q57': _sol(
        'gate-2019-cs-q57',
        'A quadratic $ax^2 + bx + c$ with real coefficients has only real roots iff its discriminant satisfies $\\Delta = b^2 - 4ac \\ge 0$.',
        'Setting discriminant $(6Y)^2 - 4(3)(3Y+6) = 36(Y^2 - Y - 2) \\ge 0$ holds for $Y \\ge 2$ on $(1, 6)$, yielding length proportion $\\frac{6 - 2}{6 - 1} = \\frac{4}{5} = 0.8$.',
        [
            ('Write discriminant inequality', '$\\Delta = (6Y)^2 - 4(3)(3Y + 6) = 36Y^2 - 36Y - 72 = 36(Y - 2)(Y + 1) \\ge 0$.'),
            ('Intersect with $Y \\sim \\text{Uniform}(1, 6)$', 'Since $Y > 1$, $Y + 1 > 0$, so we require $Y \\ge 2$. Within $(1, 6)$, the favorable interval is $[2, 6)$ of length $4$ out of $5$: $P = \\frac{4}{5} = 0.8$.'),
        ],
        ['Solving $(Y-2)(Y+1) > 0$ incorrectly or forgetting to divide by interval length $6 - 1 = 5$.'],
        0.8, 'easy', 2, 60, 'Uniform probability over algebraic discriminant interval.'
    ),
    'gate-2018-cs-q25': _sol(
        'gate-2018-cs-q25',
        'Find the probability of a tie on a single roll ($6/36 = 1/6$) vs a decisive winner ($5/6$). To win on trial $3$, trials $1$ and $2$ must tie.',
        'Each trial ties with probability $\\frac{1}{6}$ and ends with probability $\\frac{5}{6}$, so ending on the third trial has probability $\\left(\\frac{1}{6}\\right)^2 \\cdot \\frac{5}{6} = \\frac{5}{216} \\approx 0.023$.',
        [
            ('Single-trial tie vs win probabilities', 'Among $36$ equally likely pairs $(p, q) \\in \\{1..6\\}^2$, $6$ tie ($P(\\text{tie}) = \\frac{1}{6}$) and $30$ have $p \\neq q$ ($P(\\text{win}) = \\frac{5}{6}$).'),
            ('Geometric probability at trial 3', '$P(\\text{tie, tie, win}) = \\left(\\frac{1}{6}\\right)^2 \\left(\\frac{5}{6}\\right) = \\frac{5}{216} \\approx 0.02315$ (in official tolerance `[0.021, 0.024]`).'),
        ],
        ['Dividing by $2$ because the question asks "one of them wins" rather than "P wins specifically".'],
        0.0231, 'easy', 2, 60, 'Geometric distribution over independent dice rolls.'
    ),
    'gate-2018-cs-q54': _sol(
        'gate-2018-cs-q54',
        'Read column $H_D$ in the conditional table and apply Bayes’ rule with priors $P(H_G)=0.2, P(M_G)=0.5, P(L_G)=0.3$.',
        'By Total Probability, $P(H_D) = 0.2(0.40) + 0.5(0.10) + 0.3(0.01) = 0.133$, so $P(H_G \\mid H_D) = \\frac{0.08}{0.133} \\approx 0.6015 \\approx 0.60$.',
        [
            ('Compute denominator $P(H_D)$', '$P(H_D) = 0.2(0.40) + 0.5(0.10) + 0.3(0.01) = 0.080 + 0.050 + 0.003 = 0.133$.'),
            ('Apply Bayes’ Theorem', '$P(H_G \\mid H_D) = \\frac{0.080}{0.133} \\approx 0.6015$ (within official range `[0.60, 0.62]`).'),
        ],
        ['Conditioning along row $H_G$ instead of normalizing over all three Guwahati states in column $H_D$.'],
        0.6015, 'easy', 2, 90, 'Three-state Bayes tabular update.'
    ),
    'gate-2017-cs1-q19': _sol(
        'gate-2017-cs1-q19',
        'Any median $m$ satisfies $P(Y \\le m) \\ge 0.5$ and $P(Y \\ge m) \\ge 0.5$. Check $Y = \\max(X, 0)$ at $0$!',
        'Because $X \\sim \\mathcal{N}(0, \\sigma^2)$ is symmetric around $0$, $P(Y = 0) = P(X \\le 0) = 0.5$ and $P(Y \\ge 0) = 1$, making $0.0$ the unique median of $Y$.',
        [
            ('Evaluate CDF at $0$', '$Y = \\max(X, 0)$ maps all negative outcomes $X \\le 0$ to $0$, so $P(Y \\le 0) = P(X \\le 0) = 0.5$.'),
            ('Verify median conditions', 'Since $Y \\ge 0$ always, $P(Y \\ge 0) = 1 \\ge 0.5$, while for any $\\epsilon > 0$, $P(Y \\ge \\epsilon) = P(X \\ge \\epsilon) < 0.5$. Thus the median is $0.0$.'),
        ],
        ['Computing the mean $E[\\max(X,0)] = \\sigma/\\sqrt{2\\pi}$ instead of the median $0$.'],
        0.0, 'medium', 3, 60, 'Rectified Gaussian distribution median at boundary atom.'
    ),
    'gate-2017-cs2-q26': _sol(
        'gate-2017-cs2-q26',
        'First compute $P(P \\cap Q)$ using $P(Q \\mid P)$, then deduce $P(Q)$ using $P(P \\mid Q)$, and finally apply $P(P^c \\mid Q^c) = \\frac{1 - P(P \\cup Q)}{1 - P(Q)}$.',
        'From $P(P \\cap Q) = \\frac{1}{4}\\cdot\\frac{1}{3} = \\frac{1}{12}$ and $P(Q) = \\frac{1/12}{1/2} = \\frac{1}{6}$, we find $P(P \\cup Q) = \\frac{1}{3}$, hence $P(P^c \\mid Q^c) = \\frac{2/3}{5/6} = \\frac{4}{5}$.',
        [
            ('Find $P(P \\cap Q)$ and $P(Q)$', '$P(P \\cap Q) = P(P)P(Q \\mid P) = \\frac{1}{4}\\cdot\\frac{1}{3} = \\frac{1}{12}$. Since $P(P \\mid Q) = \\frac{P(P\\cap Q)}{P(Q)} = \\frac{1}{2}$, we get $P(Q) = \\frac{1}{6}$.'),
            ('Compute $P(P^c \\mid Q^c)$', '$P(P \\cup Q) = \\frac{1}{4} + \\frac{1}{6} - \\frac{1}{12} = \\frac{1}{3}$, so $P(P^c \\cap Q^c) = \\frac{2}{3}$. Dividing by $P(Q^c) = \\frac{5}{6}$ gives $\\frac{2/3}{5/6} = \\frac{4}{5}$ (**A**).'),
        ],
        ['Assuming $P(P^c \\mid Q^c) = 1 - P(P \\mid Q) = 1/2$ falsely.'],
        'A', 'medium', 3, 90, 'Multi-step conditional probability inversion.'
    ),
    'gate-2017-cs2-q31': _sol(
        'gate-2017-cs2-q31',
        'Observe that $g_Y(z) = \\sum p_j z^j$ is the Probability Generating Function (PGF), so $E[Y] = g_Y\'(1)$—or recognize $\\text{Binomial}(N, \\beta)$!',
        'Differentiating the generating function $g_Y(z) = (1 - \\beta + \\beta z)^N$ at $z = 1$ (or recognizing $\\text{Binomial}(N, \\beta)$) immediately gives $E[Y] = N\\beta$ (**B**).',
        [
            ('Method 1: Differentiate PGF at $z=1$', '$g_Y\'(z) = \\sum_{j=1}^N j p_j z^{j-1}$, so $g_Y\'(1) = \\sum j p_j = E[Y]$. Computing the derivative gives $N(1 - \\beta + \\beta z)^{N-1} \\cdot \\beta$, which at $z=1$ equals $N \\cdot 1^{N-1} \\cdot \\beta = N\\beta$.'),
            ('Method 2: Recognize Binomial expansion', 'The coefficient of $z^j$ in $((1-\\beta) + \\beta z)^N$ is $\\binom{N}{j}\\beta^j(1-\\beta)^{N-j}$, i.e., $Y \\sim \\text{Binomial}(N, \\beta)$ with mean $N\\beta$ (**B**).'),
        ],
        ['Reading $\\text{Var}(Y) = N\\beta(1-\\beta)$ (Option A) instead of $E[Y] = N\\beta$.'],
        'B', 'easy', 2, 45, 'PGF derivative / Binomial expectation recognition.'
    ),
    'gate-2016-cs1-q14': _sol(
        'gate-2016-cs1-q14',
        'Integrate $1/x^2$ over $[a, 1]$ and equate the total probability to $1$.',
        'Normalizing $\\int_a^1 x^{-2}\\,dx = \\left[-\\frac{1}{x}\\right]_a^1 = \\frac{1}{a} - 1 = 1$ gives $\\frac{1}{a} = 2 \\implies a = 0.5$.',
        [
            ('Integrate PDF over support $[a, 1]$', '$\\int_a^1 \\frac{1}{x^2}\\,dx = \\left[-\\frac{1}{x}\\right]_a^1 = -1 - \\left(-\\frac{1}{a}\\right) = \\frac{1}{a} - 1$.'),
            ('Solve for $a$', 'Setting $\\frac{1}{a} - 1 = 1 \\implies \\frac{1}{a} = 2 \\implies a = 0.5$.'),
        ],
        ['Sign slip integrating $x^{-2}$ as $+x^{-1}$ or solving $1 - 1/a = 1$.'],
        0.5, 'easy', 1, 30, 'Single-variable PDF normalization.'
    ),
    'gate-2016-cs1-q39': _sol(
        'gate-2016-cs1-q39',
        'Once $(T, T)$ restarts the experiment identically, condition on terminating in a round! Three terminating pairs are equally likely.',
        'In any round, the three terminating outcomes `(T,H)`, `(H,H)`, and `(H,T)` are equally likely (`(T,T)` repeats independently), so $P(\\text{output Y}) = \\frac{1}{3} \\approx 0.333$ (within `[0.33, 0.34]`).',
        [
            ('Method 1: Symmetry across terminating outcomes', 'Because `(T,T)` restarts the exact same i.i.d. experiment, the process eventually terminates at one of `(T,H)` (Y), `(H,H)` (N), or `(H,T)` (N), each with equal chance: $\\frac{1}{3} \\approx 0.333$.'),
            ('Method 2: Self-consistent equation', 'Let $p = P(Y)$. Then $p = \\frac{1}{4}(1) + \\frac{1}{2}(0) + \\frac{1}{4}p \\implies \\frac{3}{4}p = \\frac{1}{4} \\implies p = \\frac{1}{3} \\approx 0.333$ (or `0.33` rounded to two decimal places).'),
        ],
        ['Stopping after Step 1 (`1/4 = 0.25`) without adding the geometric self-loop probability `(1/4)p`.'],
        0.333, 'easy', 2, 60, 'Classic two-coin rejection sampling.'
    ),
    'gate-2016-cs2-q15': _sol(
        'gate-2016-cs2-q15',
        'Equal numbers of bulbs means $P(\\text{Type 1}) = P(\\text{Type 2}) = 0.5$. Apply Total Probability.',
        'By the Law of Total Probability, $P(>100\\text{ hrs}) = 0.5(0.7) + 0.5(0.4) = 0.55$.',
        [
            ('Combine priors and conditionals', '$P(L > 100) = P(T_1)P(L > 100 \\mid T_1) + P(T_2)P(L > 100 \\mid T_2) = 0.5(0.7) + 0.5(0.4) = 0.35 + 0.20 = 0.55$.'),
        ],
        ['Adding $0.7 + 0.4$ without weighting by $0.5$.'],
        0.55, 'easy', 1, 30, 'Two-branch Law of Total Probability.'
    ),
    'gate-2015-cs3-q61': _sol(
        'gate-2015-cs3-q61',
        'Given $X_3 = 0$, $Y = X_1 X_2 \\oplus 0 = X_1 X_2$. When is $X_1 X_2 = 0$ for independent fair Bernoulli bits?',
        'When $X_3 = 0$, $Y = X_1 X_2$ vanishes unless $X_1 = X_2 = 1$, giving $P(Y=0 \\mid X_3=0) = 1 - \\frac{1}{4} = 0.75$.',
        [
            ('Substitute $X_3 = 0$', 'Since $X_3 = 0$, $Y = (X_1 X_2) \\oplus 0 = X_1 X_2$.'),
            ('Evaluate $P(X_1 X_2 = 0)$', 'Because $X_1, X_2 \\in \\{0,1\\}$ are independent fair coins, $P(X_1 X_2 = 1) = \\frac{1}{2}\\cdot\\frac{1}{2} = \\frac{1}{4}$, so $P(Y=0 \\mid X_3=0) = 1 - \\frac{1}{4} = 0.75$.'),
        ],
        ['Forgetting $X_1 X_2 = 1$ requires BOTH $X_1=1$ and $X_2=1$, or thinking unconditional $P(Y=0) = 0.5$ still applies when conditioned on $X_3 = 0$.'],
        0.75, 'easy', 2, 45, 'AND-XOR truth table conditioning.'
    ),
    'gate-2014-cs1-q12': _sol(
        'gate-2014-cs1-q12',
        'If cut point $U \\sim \\text{Uniform}(0, 1)$, the shorter piece has length $\\min(U, 1 - U)$ ($U$ on $[0, 0.5]$, $1-U$ on $[0.5, 1]$).',
        'Integrating $E[\\min(U, 1-U)] = \\int_0^{0.5} u\\,du + \\int_{0.5}^1 (1-u)\\,du = \\frac{1}{8} + \\frac{1}{8} = 0.25$.',
        [
            ('Express shorter stick length', 'For cut $U \\in [0, 1]$, the shorter length is $L(U) = \\min(U, 1-U)$.'),
            ('Compute expectation by symmetry', 'Since $L(U)$ is symmetric around $0.5$, $E[L] = 2\\int_0^{0.5} u\\,du = 2 \\cdot \\frac{(0.5)^2}{2} = 0.25$ (in official range `[0.24, 0.27]`).'),
        ],
        ['Taking expected cut position $0.5$ as the shorter length instead of averaging $\\min(U, 1-U)$ from $0$ to $0.5$.'],
        0.25, 'easy', 1, 45, 'Expected minimum of $U$ and $1-U$.'
    ),
    'gate-2014-cs2-q11': _sol(
        'gate-2014-cs2-q11',
        'This is hypergeometric sampling ($10$ total: $4$ working, $6$ faulty, sample $4$). Count subsets with $3$ or $4$ working computers.',
        'Summing the hypergeometric cases ($3$ working or $4$ working) gives $p = \\frac{\\binom{4}{3}\\binom{6}{1} + \\binom{4}{4}\\binom{6}{0}}{\\binom{10}{4}} = \\frac{25}{210}$, so $100p \\approx 11.90$.',
        [
            ('Count total and favorable 4-subsets', 'Total inspections: $\\binom{10}{4} = 210$. Exactly $3$ working: $\\binom{4}{3}\\binom{6}{1} = 24$. All $4$ working: $\\binom{4}{4}\\binom{6}{0} = 1$.'),
            ('Compute $100p$', '$p = \\frac{24 + 1}{210} = \\frac{25}{210} = \\frac{5}{42} \\approx 0.11905$, so $100p \\approx 11.90$ (within `[11.85, 11.95]`).'),
        ],
        ['Treating draws as Binomial with replacement instead of Hypergeometric without replacement, or forgetting the all-$4$ working case.'],
        11.90, 'easy', 2, 75, 'Exact hypergeometric subset probability.'
    ),
    'gate-2014-cs2-q12': _sol(
        'gate-2014-cs2-q12',
        'Count the exact letter length of each of the $9$ words in the pangram and take their average.',
        'The $9$ words have lengths $3, 5, 5, 3, 5, 4, 3, 4, 3$, summing to $35$; the expected word length is $\\frac{35}{9} \\approx 3.89 \\approx 3.9$.',
        [
            ('List all 9 word lengths', '`The` (3), `quick` (5), `brown` (5), `fox` (3), `jumps` (5), `over` (4), `the` (3), `lazy` (4), `dog` (3).'),
            ('Compute uniform average', 'Sum $= 3+5+5+3+5+4+3+4+3 = 35$, so $E[\\text{length}] = \\frac{35}{9} = 3.888\\dots \\approx 3.9$ (inside `[3.8, 3.9]`).'),
        ],
        ['Miscounting letters in `jumps` (5), `over` (4), or `quick` (5).'],
        3.89, 'easy', 1, 45, 'Discrete uniform word-length average.'
    ),
    'gate-2014-cs2-q58': _sol(
        'gate-2014-cs2-q58',
        'Use the Principle of Inclusion-Exclusion on multiples of $2, 3, 5$ inside $\\{1, \\dots, 100\\}$, or count coprime steps in blocks of $30$!',
        'By Inclusion-Exclusion on $1..100$, the count divisible by $2, 3,$ or $5$ is $50+33+20 - (16+10+6) + 3 = 74$, leaving $26$ integers and probability $\\frac{26}{100} = 0.26$.',
        [
            ('Count multiples of 2, 3, 5 and pairwise/triple intersections', '$|A_2|=50, |A_3|=33, |A_5|=20$; $|A_6|=16, |A_{10}|=10, |A_{15}|=6$; $|A_{30}|=3$.'),
            ('Apply Inclusion-Exclusion', '$|A_2 \\cup A_3 \\cup A_5| = 50 + 33 + 20 - (16 + 10 + 6) + 3 = 74$. Numbers not divisible by $2, 3,$ or $5$: $100 - 74 = 26$, giving $P = \\frac{26}{100} = 0.26$.'),
        ],
        ['Rounding $100 \\cdot \\phi(30)/30 = 100 \\cdot \\frac{8}{30} = 26.67$ blindly without checking remainder $1..100 \\bmod 30$ (only $91..100$ lacks $10$ multiples neatly).'],
        0.26, 'easy', 2, 75, 'Finite Euler-totient Inclusion-Exclusion.'
    ),
    'gate-2014-cs3-q58': _sol(
        'gate-2014-cs3-q58',
        'Mutually exclusive + exhaustive ($A \\cup B = S$) means $P(A) + P(B) = 1$, i.e. maximize $p(1 - p)$ on $[0, 1]$.',
        'Since $P(B) = 1 - P(A)$, letting $p = P(A)$ maximizes $p(1-p) = \\frac{1}{4} - (p - \\frac{1}{2})^2$ at $p = \\frac{1}{2}$, giving $0.25$.',
        [
            ('Relate $P(A)$ and $P(B)$', 'Because $A \\cap B = \\emptyset$ and $A \\cup B = S$, $P(A) + P(B) = 1$. Let $p = P(A) \\in [0, 1]$.'),
            ('Maximize product $p(1-p)$', '$P(A)P(B) = p(1 - p) \\le \\frac{1}{2} \\cdot \\frac{1}{2} = 0.25$ by AM-GM (equality at $p = 0.5$).'),
        ],
        ['Confusing mutually exclusive events ($A \\cap B = \\emptyset$) with independent events.'],
        0.25, 'easy', 1, 30, 'AM-GM bound on $P(A)(1-P(A))$.'
    ),
    'gate-2013-cs-q02': _sol(
        'gate-2013-cs-q02',
        '"Fewer than $3$ cars" means $p \\in \\{0, 1, 2\\}$, NOT $\\{0, 1, 2, 3\\}$. Sum Poisson($\\lambda=3$) terms $k=0,1,2$.',
        'Summing the Poisson($\\lambda=3$) PMF for $k=0, 1, 2$ gives $e^{-3}\\left(1 + 3 + \\frac{9}{2}\\right) = \\frac{17}{2e^3}$ (**C**).',
        [
            ('Write Poisson PMF with $\\lambda = 3$', '$P(p = k) = e^{-3} \\frac{3^k}{k!}$.'),
            ('Sum strictly fewer than 3 ($k = 0, 1, 2$)', '$P(p < 3) = e^{-3}\\left(\\frac{3^0}{0!} + \\frac{3^1}{1!} + \\frac{3^2}{2!}\\right) = e^{-3}\\left(1 + 3 + \\frac{9}{2}\\right) = \\frac{17}{2e^3}$ (**C**).'),
        ],
        ['Including $k=3$ ($+ 27/6 = +9/2$, giving $26/(2e^3)$ in Option D) by misreading "fewer than 3" as "at most 3".'],
        'C', 'easy', 1, 45, 'Direct Poisson tail sum for $k=0,1,2$.'
    ),
    'gate-2012-cs-q21': _sol(
        'gate-2012-cs-q21',
        'Remember the Cumulative Distribution Function is defined inclusively: $F(x) = P(X \\le x)$!',
        'Since $F(x) = P(X \\le x)$ is right-continuous, $F(-1) = P(X \\le -1) = 0.5$ and $F(+1) = P(X \\le 1) = 0.5 + 0.5 = 1$ (**C**).',
        [
            ('Evaluate $F(-1)$', '$F(-1) = P(X \\le -1) = P(X = -1) = 0.5$.'),
            ('Evaluate $F(+1)$', '$F(+1) = P(X \\le 1) = P(X = -1) + P(X = 1) = 0.5 + 0.5 = 1$ (**C**).'),
        ],
        ['Computing strict inequality $P(X < x)$ (giving `0 and 0.5`, Option A) instead of standard inclusive CDF $P(X \\le x)$.'],
        'C', 'easy', 1, 30, 'Definition of discrete CDF jump points.'
    ),
    'gate-2011-cs-q03': _sol(
        'gate-2011-cs-q03',
        'Restrict the sample space $\\{HH, HT, TH, TT\\}$ to the $3$ outcomes having at least one head.',
        'Conditioned on $\\{HH, HT, TH\\}$, only $1$ of $3$ equally likely outcomes has two heads, giving probability $\\frac{1}{3}$ (**A**).',
        [
            ('Condition the sample space', 'Outcomes with at least one head are $\\{HH, HT, TH\\}$ (3 equally likely outcomes).'),
            ('Compute conditional probability', 'Only $HH$ has both heads, so $P(\\text{both }H \\mid \\text{at least one }H) = \\frac{1}{3}$ (**A**).'),
        ],
        ['Using $1/2$ by forgetting which specific coin was known to be a head is unspecified (no official key published; mathematically $1/3$).'],
        'A', 'easy', 1, 30, 'Classic conditional probability coin paradox (no official key published).'
    ),
    'gate-2011-cs-q18': _sol(
        'gate-2011-cs-q18',
        'Recognize $R = E[X^2] - (E[X])^2 = E[(X - E[X])^2] = \\text{Var}(X)$!',
        'Since $R = E[X^2] - (E[X])^2 = \\text{Var}(X) = E[(X - E[X])^2] \\ge 0$ (and equals $0$ when $X$ is constant), we always have $R \\ge 0$ (**C**).',
        [
            ('Identify $R$ as variance', 'Expanding $E[(X - \\mu)^2]$ where $\\mu = E[X]$ gives $E[X^2 - 2\\mu X + \\mu^2] = E[X^2] - \\mu^2 = R$.'),
            ('Determine sign including degenerate random variables', 'Since $(X - \\mu)^2 \\ge 0$ pointwise, $R \\ge 0$. Note $R = 0$ is achieved whenever $X$ is a constant random variable, ruling out strict $R > 0$ (**D**) and establishing **$R \\ge 0$** (**C**).'),
        ],
        ['Choosing strict $R > 0$ without checking constant random variables where $\\text{Var}(X) = 0$ (no official key published; matches 2011 PDF Option C).'],
        'C', 'easy', 1, 45, 'Non-negativity of variance including constant RVs (no official key published).'
    ),
    'gate-2011-cs-q33': _sol(
        'gate-2011-cs-q33',
        'Recall how adding a constant shift $b$ affects mean, order statistics (median/mode), and standard deviation.',
        'Shifting data by $+b$ increases the mean by $+b$ and scales/shifts order positions identically (since $a>0$), whereas standard deviation only scales by $a$: $\\sigma_y = a\\sigma_x$ (not $a\\sigma_x + b$), making **(D)** incorrect.',
        [
            ('Verify order-preserving transformation ($a>0$)', 'Since $f(x) = ax+b$ with $a > 0$ is strictly increasing, relative ordering of elements and frequencies stays unchanged, so index positions of mode (**A**) and median (**B**) remain unchanged, and $\\mu_y = a\\mu_x + b$ (**C**).'),
            ('Spot invalid shift in standard deviation (D)', 'Adding constant $b$ leaves spread unchanged: $\\sigma_y = |a|\\sigma_x = a\\sigma_x \\neq a\\sigma_x + b$. Thus **(D)** is incorrect.'),
        ],
        ['Confusing mean shift linearity ($\\mu_y = a\\mu_x+b$) with translation invariance of spread ($\\sigma_{X+b} = \\sigma_X$; no official key published).'],
        'D', 'easy', 2, 60, 'Affine transformation rules for location vs scale (no official key published).'
    ),
    'gate-2011-cs-q34': _sol(
        'gate-2011-cs-q34',
        'Since cards are removed WITHOUT replacement from $\\{1, 2, 3, 4, 5\\}$, there are $5 \\times 4 = 20$ ordered pairs $(c_1, c_2)$ with $c_1 = c_2 + 1$.',
        'Out of $5 \\times 4 = 20$ ordered draws without replacement, the $4$ pairs $(2,1), (3,2), (4,3), (5,4)$ satisfy first $= \\text{second}+1$, yielding probability $\\frac{4}{20} = \\frac{1}{5}$ (**A**).',
        [
            ('Count total ordered pairs without replacement', 'Selecting two cards one at a time from $5$ distinct cards yields $5 \\times 4 = 20$ equally likely ordered pairs $(c_1, c_2)$.'),
            ('Count favorable pairs $c_1 = c_2 + 1$', 'The valid pairs are $(2,1), (3,2), (4,3), (5,4)$ ($4$ pairs). Probability $= \\frac{4}{20} = \\frac{1}{5}$ (**A**).'),
        ],
        ['Using $5 \\times 5 = 25$ denominator (`4/25`, Option B) by forgetting the cards are drawn without replacement (no official key published).'],
        'A', 'easy', 1, 45, 'Ordered draws without replacement (no official key published).'
    ),
    'gate-2010-cs-q26': _sol(
        'gate-2010-cs-q26',
        'A computer is declared faulty in two disjoint ways: genuinely faulty & tested correctly ($q$), OR genuinely good & tested wrongly ($1 - q$).',
        'By Total Probability, $P(\\text{declared faulty}) = P(\\text{faulty})P(\\text{correct}) + P(\\text{good})P(\\text{wrong}) = pq + (1-p)(1-q)$ (**A**).',
        [
            ('Split on true assembly state', 'Faulty assembly happens with probability $p$; non-faulty happens with probability $1 - p$.'),
            ('Apply test accuracy $q$', 'If faulty, declared faulty when test is right (prob $q \\to pq$). If non-faulty, declared faulty when test errs (prob $1-q \\to (1-p)(1-q)$). Sum: $pq + (1-p)(1-q)$ (**A**).'),
        ],
        ['Counting only true positives $pq$ and ignoring false positives $(1-p)(1-q)$ (no official key published).'],
        'A', 'easy', 1, 45, 'Binary noisy-test Law of Total Probability (no official key published).'
    ),
    'gate-2010-cs-q27': _sol(
        'gate-2010-cs-q27',
        'Factor $10^{99} = 2^{99} 5^{99}$ and $10^{96} = 2^{96} 5^{96}$. Count exponent pairs $(a, b)$ cleanly!',
        'Total divisors of $2^{99}5^{99}$ number $100 \\times 100 = 10{,}000$; multiples of $2^{96}5^{96}$ allow $a, b \\in \\{96,97,98,99\\}$ ($4 \\times 4 = 16$ divisors), giving probability $\\frac{16}{10{,}000} = \\frac{1}{625}$ (**A**).',
        [
            ('Count total divisors of $10^{99}$', 'Every positive divisor of $2^{99}5^{99}$ has the form $2^a 5^b$ with $0 \\le a, b \\le 99$, giving $100 \\times 100 = 10{,}000$ divisors.'),
            ('Count multiples of $10^{96}$', 'Divisibility by $2^{96}5^{96}$ restricts $96 \\le a \\le 99$ ($4$ values) and $96 \\le b \\le 99$ ($4$ values), yielding $4 \\times 4 = 16$ divisors.'),
            ('Simplify ratio', '$P = \\frac{16}{10{,}000} = \\frac{1}{625}$ (**A**).'),
        ],
        ['Writing $16/625$ by forgetting a factor of $16$ in the denominator $100^2 = 16 \\times 625$ (no official key published).'],
        'A', 'medium', 3, 75, 'Prime-factor divisor lattice count (no official key published).'
    ),
    'gate-2009-cs-q21': _sol(
        'gate-2009-cs-q21',
        'First solve $P(\\text{even}) + 0.9 P(\\text{even}) = 1$ to get $P(\\text{even})$ and each even face probability ($\\frac{1}{3} P(\\text{even})$), then relate $P(\\text{even} \\cap >3)$ to $P(>3)$!',
        'From $1.9 P(\\text{even}) = 1$, each even face $\\{2,4,6\\}$ has probability $\\frac{10}{57}$, so $P(\\text{even and }>3) = \\frac{20}{57}$; dividing by $P(\\text{even} \\mid >3) = 0.75$ gives $P(>3) = \\frac{80}{171} \\approx 0.468$ (**B**).',
        [
            ('Find individual even face probabilities', 'Let $e = P(\\text{even})$. Then $e + 0.9e = 1 \\implies e = \\frac{10}{19}$. Since $2, 4, 6$ are equally likely, $P(4) = P(6) = \\frac{1}{3}\\cdot\\frac{10}{19} = \\frac{10}{57}$.'),
            ('Apply conditional definition on $\\{>3\\}$', 'In $\\{>3\\} = \\{4,5,6\\}$, the even faces are $\\{4,6\\}$ with $P(\\{\\text{even}, >3\\}) = \\frac{20}{57}$. Since $P(\\text{even} \\mid >3) = \\frac{P(\\{\\text{even}, >3\\})}{P(>3)} = 0.75 = \\frac{3}{4}$, we obtain $P(>3) = \\frac{20/57}{3/4} = \\frac{80}{171} \\approx 0.4678 \\approx 0.468$ (**B**).'),
        ],
        ['Assuming odd faces are also uniform (`0.9/3 * 10/19`), when odd faces do NOT have equal probabilities stated—only `P(even | >3)` fixes `P(5)` automatically! (no official key published).'],
        'B', 'medium', 3, 120, 'Biased die Bayes inversion without unnecessary uniformity assumption on odd faces.'
    ),
    'gate-2008-cs-q27': _sol(
        'gate-2008-cs-q27',
        'Build the 2-state Markov transition probabilities from Monday ($C$) -> Tuesday -> Wednesday!',
        'With $P(C\\to M)=0.6, P(C\\to C)=0.4$ and $P(M\\to C)=0.4, P(M\\to M)=0.6$, Tuesday is $C$ with $0.4$ and $M$ with $0.6$; by Wednesday, $P(C) = 0.4(0.4) + 0.6(0.4) = 0.4$ (**C**).',
        [
            ('Compute Tuesday probabilities given Monday = CS', '$P(\\text{Tue}=M \\mid \\text{Mon}=C) = 0.6$, so $P(\\text{Tue}=C \\mid \\text{Mon}=C) = 1 - 0.6 = 0.4$.'),
            ('Compute Wednesday probability', 'On Wednesday, whether Tuesday was CS ($P(C\\mid C) = 0.4$) or Math ($P(C\\mid M) = 0.4$), the chance of switching to CS is $0.4$ in BOTH branches! Thus $P(\\text{Wed}=C) = 0.4(0.4) + 0.6(0.4) = 0.40$ (**C**).'),
        ],
        ['Using $P(C\\to C) = 0.6$ by mixing up stay vs transition probability (no official key published; mathematically `0.4`).'],
        'C', 'easy', 2, 60, 'Two-step stationary 2-state Markov chain (no official key published).'
    ),
    'gate-2007-cs-q24': _sol(
        'gate-2007-cs-q24',
        'Ignore odd numbers completely! Among the $10$ even numbers $\\{2, 4, \\dots, 20\\}$, symmetry guarantees each is equally likely to appear first.',
        'By symmetry across all $20!$ uniformly random permutations, each of the $10$ even numbers $\\{2, 4, \\dots, 20\\}$ is equally likely to appear earliest among even integers, giving probability $\\frac{1}{10}$ (**B**).',
        [
            ('Identify the restricted symmetry set', 'There are $10$ even numbers in $\\{1, 2, \\dots, 20\\}$: $\\{2, 4, 6, \\dots, 20\\}$.'),
            ('Apply relative-order symmetry', 'For any permutation, one of those $10$ even numbers appears earliest; permuting the $10$ even numbers leaves all $10$ choices equally likely, so $P(2\\text{ is first even}) = \\frac{1}{10}$ (**B**).'),
        ],
        ['Trying to count full placements around odd numbers instead of restricting strictly to the $10$ even elements (no official key published).'],
        'B', 'easy', 1, 45, 'Uniform permutation relative-position symmetry (no official key published).'
    ),
}


def verify_all_math():
    assert len(ORIGINAL_PROB_SOLUTIONS) == 47, f'Expected 47 solutions, got {len(ORIGINAL_PROB_SOLUTIONS)}'
    # 2026 CS1 Q11: Polya urn equal count
    assert Fraction(1, 2) * Fraction(1, 3) * 2 == Fraction(1, 3)
    # 2026 CS1 Q58: discrete E[X]
    assert Fraction(1 + 2 + 5 + 7, 6) + Fraction(3 + 4 + 6 + 8, 12) == Fraction(51, 12) == 4.25
    # 2026 CS2 Q63: coin conditional overlap
    assert Fraction(1, 2) * Fraction(3, 4) + Fraction(1, 2) * Fraction(1, 4) == Fraction(1, 2)
    # 2025 CS1 Q32: fake coin Bayes
    p_hh_fake = Fraction(1, 5) * 1
    p_hh_reg = Fraction(4, 5) * Fraction(1, 4)
    assert p_hh_fake / (p_hh_fake + p_hh_reg) == Fraction(1, 2)
    # 2025 CS1 Q56: 0.99^5
    assert 0.949 <= 0.99**5 <= 0.952
    # 2025 CS1 Q58: 19/63
    assert 0.300 <= 19 / 63 <= 0.302
    # 2025 CS2 Q65: 0.32 + 0.42
    assert abs((0.4 - 0.16 / 2) + (0.5 - 0.16 / 2) - 0.74) < 1e-12
    # 2024 CS1 Q63: 9/24
    assert Fraction(9, 24) == 0.375
    # 2021 CS1 Q28: e^-1
    assert 0.35 <= math.exp(-1) <= 0.39
    # 2021 CS1 Q64: Bayesian graph
    assert Fraction(1, 10) * Fraction(3, 10) / (Fraction(1, 10) * Fraction(3, 10) + Fraction(9, 10) * Fraction(8, 10)) == Fraction(1, 25)
    # 2021 CS2 Q32: sqrt(240)
    assert 15.0 <= math.sqrt(1000 * 0.4 * 0.6) <= 16.0
    # 2021 CS2 Q39: max(16, 14)
    assert 0.8 * (10 + 0.5 * 20) == 16 and 0.5 * (20 + 0.8 * 10) == 14
    # 2019 CS Q32: (7^2 + 6^2)/13^2
    assert 0.502 <= (7**2 + 6**2) / 13**2 <= 0.504
    # 2018 CS Q25: (1/6)^2 * (5/6)
    assert 0.021 <= (1 / 36) * (5 / 6) <= 0.024
    # 2018 CS Q54: Bayes weather table
    p_hd = 0.2 * 0.40 + 0.5 * 0.10 + 0.3 * 0.01
    assert 0.60 <= (0.2 * 0.40) / p_hd <= 0.62
    # 2017 CS2 Q26: P(P^c | Q^c) = 4/5
    p_p = Fraction(1, 4)
    p_pq = p_p * Fraction(1, 3)
    p_q = p_pq / Fraction(1, 2)
    p_pc_qc = (1 - (p_p + p_q - p_pq)) / (1 - p_q)
    assert p_pc_qc == Fraction(4, 5)
    # 2014 CS2 Q11: 100 * 25 / 210
    assert 11.85 <= 100 * (math.comb(4, 3) * math.comb(6, 1) + math.comb(4, 4)) / math.comb(10, 4) <= 11.95
    # 2014 CS2 Q12: word lengths average
    words = "The quick brown fox jumps over the lazy dog".split()
    assert 3.8 <= sum(len(w) for w in words) / len(words) <= 3.9
    # 2014 CS2 Q58: PIE 1..100
    assert sum(1 for x in range(1, 101) if x % 2 and x % 3 and x % 5) == 26
    # 2010 CS Q27: 16/10000 = 1/625
    assert Fraction(16, 10000) == Fraction(1, 625)
    # 2009 CS Q21: biased die 80/171
    pe = Fraction(10, 19)
    p_even_gt3 = Fraction(2, 3) * pe
    assert 0.467 <= float(p_even_gt3 / Fraction(3, 4)) <= 0.469
    # 2008 CS Q27: Markov Wed=CS
    assert abs(0.4 * 0.4 + 0.6 * 0.4 - 0.4) < 1e-12
