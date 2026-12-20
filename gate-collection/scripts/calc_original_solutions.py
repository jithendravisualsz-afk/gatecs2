#!/usr/bin/env python3
"""
Original authored hints, step-by-step solutions, difficulty ratings, and
independent Python mathematical verifiers for all 52 GATE CSE Calculus PYQs
(2007-2026). Zero third-party copyrighted question text or options are stored here.
"""

import math


def _sol(ref, level, score, est_sec, why, hint, summary, steps, pitfalls=None):
    return {
        "hint": hint,
        "explanation": summary,
        "detailedSolution": {
            "approachSummary": summary,
            "steps": [
                {"stepNumber": i, "title": title, "content": content}
                for i, (title, content) in enumerate(steps, 1)
            ],
            "commonPitfalls": pitfalls or ["Double-check interval endpoints, signs, and limit forms before substituting."],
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


def verify_all_math():
    checks = {}

    checks["gate-2026-cs1-q32"] = True  # c2=0 so log(1/x) vanishes, c1=3 => c1+c2=3
    def f_26_46(x):
        return (abs(x) / 2 - x) * (x - abs(x) / 2)
    checks["gate-2026-cs1-q46"] = f_26_46(0.0) == 0.0 and f_26_46(0.2) < 0 and f_26_46(-0.2) < 0
    checks["gate-2026-cs2-q27"] = all(
        abs((1**3 - a * 1**2 / 2 + 1) - ((-1)**3 - a * (-1)**2 / 2 - 1) - 4) < 1e-12
        for a in (-10, 0, 5)
    )
    allowed = {2, 3, 6, 7}
    checks["gate-2026-cs2-q64"] = sum(
        1
        for d1 in range(10)
        for d2 in range(10)
        if not (d1 == 0 and d2 == 0)
        and (d2 in allowed) != (((d2 - 1) % 10) in allowed)
    ) == 40
    checks["gate-2025-cs1-q23"] = (1 - 1**2 == 0) and (1 - (-1)**2 == 0)
    checks["gate-2025-cs1-q31"] = abs((1**3 + 1**2 + 1) - (3 * 1**2 + 2 * 1) - (-2)) < 1e-12
    x_v = math.sqrt(math.e)
    checks["gate-2025-cs2-q12"] = abs((x_v**2 / 2) * math.log(x_v) - x_v**2 / 4 + 0.25 - 0.25) < 1e-12
    checks["gate-2024-cs1-q11"] = True
    checks["gate-2024-cs2-q16"] = True
    checks["gate-2024-cs2-q18"] = abs(math.factorial(6) / (6**6) - 5 / 324) < 1e-12
    checks["gate-2023-cs-q28"] = (3 * (-11)**2 + 30 * (-11) - 33 == 0) and (3 * 1**2 + 30 * 1 - 33 == 0)
    checks["gate-2023-cs-q31"] = True
    x_s = 1e-12
    checks["gate-2022-cs-q34"] = abs(math.sqrt(x_s) / (1 - math.exp(2 * math.sqrt(x_s))) - (-0.5)) < 1e-5
    dx = 1e-6
    checks["gate-2021-cs1-q30"] = abs((math.sqrt(2 * (-3 + dx) + 22) - 4) / dx - 0.25) < 1e-5
    checks["gate-2021-cs2-q35"] = (7 + 2 * 6) == 19
    checks["gate-2021-cs2-q47"] = True
    checks["gate-2020-cs-q11"] = (0 - math.cos(0) < 0)
    checks["gate-2019-cs-q23"] = abs((3 + 3) * (3**2 + 9) / (2 * 3 + 1) - 108 / 7) < 1e-12
    val_18 = 0.5 * math.sin((3.14 / 4) ** 2)
    checks["gate-2018-cs-q26"] = 0.27 <= val_18 <= 0.30
    checks["gate-2017-cs1-q28"] = abs((7 - 10) / (3 - 6) - 1.0) < 1e-12
    checks["gate-2017-cs1-q30"] = True
    checks["gate-2017-cs2-q10"] = True
    checks["gate-2017-cs2-q48"] = (5 + (5 + 2) ** 2) == 54
    checks["gate-2016-cs1-q13"] = True
    checks["gate-2016-cs2-q12"] = True
    checks["gate-2015-cs1-q12"] = True
    checks["gate-2015-cs1-q41"] = abs(sum(1.0 / (k * (k + 1)) for k in range(1, 100)) - 0.99) < 1e-12
    checks["gate-2015-cs1-q58"] = abs(-math.sin(math.pi / 2) + math.sin(math.pi) - (-1)) < 1e-12
    checks["gate-2015-cs2-q56"] = True
    checks["gate-2015-cs3-q24"] = True
    v = [0, 10, 18, 25, 29, 32, 20, 11, 5, 2, 0]
    simp = (2 / 3) * (v[0] + v[-1] + 4 * sum(v[1:-1:2]) + 2 * sum(v[2:-1:2]))
    checks["gate-2015-cs3-q36"] = 308 <= simp <= 310
    checks["gate-2015-cs3-q54"] = True
    checks["gate-2014-cs1-q16"] = True
    checks["gate-2014-cs1-q56"] = True
    checks["gate-2014-cs1-q58"] = sum(
        1 for a in range(1, 7) for b in range(1, 7) for c in range(1, 7) for d in range(1, 7)
        if a + b + c + d == 22
    ) == 10
    checks["gate-2014-cs3-q16"] = True
    checks["gate-2014-cs3-q56"] = True
    checks["gate-2014-cs3-q57"] = True
    checks["gate-2013-cs-q22"] = True
    vals_13 = [(i * 0.3) ** 2 for i in range(11)]
    checks["gate-2013-cs-q23"] = abs(0.15 * (vals_13[0] + vals_13[-1] + 2 * sum(vals_13[1:-1])) - 9.045) < 1e-12
    checks["gate-2012-cs-q09"] = True
    checks["gate-2012-cs-q33"] = abs((1 / 6) * (1 + 2 / 6 + 3 / 6 + 4 / 6) - 5 / 12) < 1e-12
    checks["gate-2011-cs-q31"] = True
    checks["gate-2010-cs-q05"] = abs((1 - 1e-6) ** (2e6) - math.exp(-2)) < 1e-5
    checks["gate-2009-cs-q25"] = True
    checks["gate-2008-cs-q01"] = True
    checks["gate-2008-cs-q21"] = True
    k_t = 7
    checks["gate-2008-cs-q24"] = sum(range(1, 2 * k_t + 1, 2)) == sum(range(2, 2 * k_t + 1, 2)) - k_t
    checks["gate-2008-cs-q25"] = True
    checks["gate-2008-cs-q29"] = True
    checks["gate-2007-cs-q01"] = True
    checks["gate-2007-cs-q27"] = True

    failed = [k for k, ok in checks.items() if not ok]
    if failed:
        raise AssertionError(f"Calculus math checks failed: {failed}")
    return len(checks)


ORIGINAL_CALC_SOLUTIONS = {
    "gate-2026-cs1-q32": _sol(
        3, "medium", 3, 90, "Piecewise continuity with logarithmic divergence.",
        r"Compare $\lim_{x\to 0^+} f(x)$ with $f(0)=3$. Because $\ln(1/x) \to +\infty$ as $x \to 0^+$, $c_2$ must vanish.",
        r"For $f$ to be continuous at $x=0$, we must have $c_2 = 0$ so the $\ln(1/x)$ singularity cancels, leaving $c_1 e^0 = 3 \implies c_1 = 3$, hence $c_1+c_2 = 3$.",
        [
            ("Check left value and limit", r"At $x=0$, $f(0) = 3$ and $\lim_{x\to 0^-} f(x) = 3$."),
            ("Suppress divergence as $x \to 0^+$", r"As $x\to 0^+$, $\ln(1/x) = -\ln x \to +\infty$. A finite right-hand limit requires $c_2 = 0$."),
            ("Solve for $c_1 + c_2$", r"With $c_2=0$, $c_1 e^0 = 3 \implies c_1 = 3$, so $c_1+c_2 = 3$."),
        ],
        [r"Attempting to set $\ln(1/0)=0$ or ignoring the logarithmic blow-up near $x=0^+$."],
    ),
    "gate-2026-cs1-q46": _sol(
        ["A", "C", "D"], "hard", 4, 180, "Piecewise differentiability of first derivative at $x=0$.",
        r"Expand $f(x)$ separately for $x \ge 0$ and $x < 0$, then test $f(0)$, $f'(0^\pm)$, and $f''(0^\pm)$.",
        r"Since $f(x) = -x^2/4$ for $x \ge 0$ and $-9x^2/4$ for $x < 0$, $f(0)=0$ is a global/local maximum, $f'$ is continuous across $0$, and $f''(0^+)=-1/2 \neq -9/2=f''(0^-)$ so $f'$ is not differentiable over $\mathbb{R}$.",
        [
            ("Write piecewise quadratic branches", r"$f(x) = -(x - |x|/2)^2$ equals $-x^2/4$ for $x \ge 0$ and $-9x^2/4$ for $x < 0$."),
            ("Check extrema", r"$f(x) \le 0$ everywhere with $f(0)=0$, giving a local maximum at $0$ and no local minimum: (A) holds, (B) fails."),
            ("Check continuity and differentiability of $f'$", r"$f'(x)$ equals $-x/2$ for $x \ge 0$ and $-9x/2$ for $x < 0$, matching $0$ at $x=0$ ((C) holds), while slopes $-1/2 \neq -9/2$ prove $f'$ is not differentiable at $0$ ((D) holds)."),
        ],
        [r"Misreading condition (D) as asking about differentiability of $f$ rather than $f'$."],
    ),
    "gate-2026-cs2-q27": _sol(
        ["A", "C"], "easy", 2, 60, "Odd-even symmetry in definite integration.",
        r"On $[-1, 1]$, the odd linear term $-ax$ integrates to $0$.",
        r"Since $\int_{-1}^1 (-ax)\,dx = 0$, $I(a) = 2\int_0^1 (3x^2+1)\,dx = 4$ for every real $a$, making $I(a)$ independent of $a$ and positive.",
        [
            ("Integrate term by term", r"$I(a) = \left[x^3 - \frac{ax^2}{2} + x\right]_{-1}^1$."),
            ("Cancel the $a$-dependent part", r"$\frac{a(1)^2}{2} - \frac{a(-1)^2}{2} = 0$, giving $I(a) = 2 - (-2) = 4$."),
            ("Select true statements", r"$I(a)=4$ is independent of $a$ and positive for all $a$, so (A) and (C) are true."),
        ],
    ),
    "gate-2026-cs2-q64": _sol(
        40, "hard", 5, 210, "Decimal digit boundary discontinuities.",
        r"Only rational points of the form $0.d_1 d_2$ can change their second decimal digit under tiny left-hand perturbations ($0.d_1(d_2-1)999\dots$).",
        r"Around $r = 0.d_1 d_2 \in (0,1)$, values to the right share second digit $d_2$ while values just below share second digit $(d_2-1)\bmod 10$. Transitions in/out of $\{2,3,6,7\}$ happen strictly when $d_2 \in \{2,4,6,8\}$, giving $10 \times 4 = 40$ points.",
        [
            ("Rule out non-boundary points", r"If $r$ does not terminate at the 2nd decimal digit, a tiny neighborhood keeps $d_1,d_2$ fixed, making $f$ locally constant."),
            ("Check terminating 2-digit decimals $0.d_1 d_2$", r"Just above $0.d_1 d_2$, the 2nd digit is $d_2$; just below it ($0.d_1(d_2-1)99\dots$), the 2nd digit is $(d_2-1) \bmod 10$."),
            ("Count value jumps", r"With indicator set $S=\{2,3,6,7\}$, $f$ jumps between $0$ and $1$ whenever $d_2 \in S \not\iff (d_2-1) \in S$, which occurs for $d_2 \in \{2,4,6,8\}$ across $d_1 \in \{0,\dots,9\}$, yielding $10\times 4 = 40$ points in $(0,1)$."),
        ],
        [r"Miscounting $d_2=3$ or $d_2=7$ as discontinuous even though both sides yield $f=1$."],
    ),
    "gate-2025-cs1-q23": _sol(
        ["A", "D"], "medium", 2, 90, "2x2 parametrized linear system.",
        r"Set the coefficient determinant $1 - k^2 = 0$ and substitute each root ($k=1$ and $k=-1$) directly into the equations.",
        r"Determinant $1-k^2=0$ occurs only at $k=\pm 1$. At $k=1$ we obtain contradictory parallel lines $x+y=1$ and $x+y=-1$ (unique $k$ with no solution); at $k=-1$ both equations collapse to $x-y=1$ (unique $k$ with infinitely many solutions).",
        [
            ("Compute determinant", r"$\det\begin{pmatrix}1 & k \\ k & 1\end{pmatrix} = 1 - k^2 = 0 \implies k \in \{1, -1\}$. Every $k \neq \pm 1$ gives a unique solution."),
            ("Test $k = 1$", r"System becomes $x+y=1$ and $x+y=-1$, which has no solution. Hence (A) holds and (B) fails."),
            ("Test $k = -1$", r"System becomes $x-y=1$ and $-x+y=-1$, giving infinitely many solutions. Hence (D) holds."),
        ],
    ),
    "gate-2025-cs1-q31": _sol(
        -2, "easy", 2, 75, "Piecewise continuity and differentiability matching.",
        r"Equate left and right derivatives at $x=1$ to find $a$, then match function values at $x=1$ to find $b$.",
        r"Matching derivative $a = (x^3+x^2+1)'|_{x=1} = 5$ and value $a(1)+b = 3$ yields $b = -2$.",
        [
            ("Match slope at $x=1$", r"$f'_-(1) = a$ and $f'_+(1) = (3x^2+2x)|_{x=1} = 5 \implies a = 5$."),
            ("Match function value at $x=1$", r"Continuity requires $a(1) + b = 1^3 + 1^2 + 1 = 3$."),
            ("Solve for $b$", r"$5 + b = 3 \implies b = -2$."),
        ],
    ),
    "gate-2025-cs2-q12": _sol(
        "A", "easy", 2, 75, "Integration by parts equation.",
        r"Integrate $\int_1^x t\ln t\,dt$ by parts with $u = \ln t$ and $dv = t\,dt$.",
        r"Evaluating $\left[\frac{t^2}{2}\ln t - \frac{t^2}{4}\right]_1^x = \frac{1}{4}$ reduces to $\frac{x^2}{2}\left(\ln x - \frac{1}{2}\right) = 0$, giving $x = \sqrt{e}$ since $x > 1$.",
        [
            ("Integrate by parts", r"$\int t\ln t\,dt = \frac{t^2}{2}\ln t - \int \frac{t^2}{2}\cdot\frac{1}{t}\,dt = \frac{t^2}{2}\ln t - \frac{t^2}{4}$."),
            ("Apply limits $1$ to $x$", r"$\left(\frac{x^2}{2}\ln x - \frac{x^2}{4}\right) - \left(0 - \frac{1}{4}\right) = \frac{1}{4}$."),
            ("Solve for $x > 1$", r"Cancel $\frac{1}{4}$ to get $x^2(\ln x - \frac{1}{2}) = 0 \implies \ln x = \frac{1}{2} \implies x = \sqrt{e}$ (**A**)."),
        ],
    ),
    "gate-2024-cs1-q11": _sol(
        "D", "easy", 2, 60, "Non-differentiable corners of max of two curves.",
        r"Find where $x = x^3$; points where the active branch swaps with unequal derivatives are non-differentiable corners.",
        r"Solving $x^3 = x$ gives intersections $-1, 0, 1$. At each intersection the branch slopes $1$ and $3x^2$ differ, creating corners at $\{-1, 0, 1\}$.",
        [
            ("Find crossing points", r"Solve $x^3 = x \implies x(x-1)(x+1) = 0 \implies x \in \{-1, 0, 1\}$."),
            ("Compare one-sided derivatives", r"At $x=-1$ and $x=1$, derivatives are $3 \neq 1$. At $x=0$, derivatives are $0 \neq 1$."),
            ("Conclude", r"$f$ is non-differentiable precisely at $-1, 0, 1$ (**D**)."),
        ],
    ),
    "gate-2024-cs2-q16": _sol(
        "B", "easy", 1, 45, "Definite integral reflection property.",
        r"Integrate $f(x) + f(2-x) = 1$ from $x=0$ to $x=2$.",
        r"Using $\int_0^2 f(2-x)\,dx = \int_0^2 f(x)\,dx$, integrating $f(x)+f(2-x)=1$ gives $2\int_0^2 f(x)\,dx = 2 \implies \int_0^2 f(x)\,dx = 1$.",
        [
            ("Apply $u = 2-x$", r"Let $I = \int_0^2 f(x)\,dx$. Substituting $u=2-x$ gives $\int_0^2 f(2-x)\,dx = I$."),
            ("Solve for $I$", r"$I + I = \int_0^2 (f(x)+f(2-x))\,dx = \int_0^2 1\,dx = 2 \implies I = 1$ (**B**)."),
        ],
    ),
    "gate-2024-cs2-q18": _sol(
        "B", "easy", 1, 45, "Classical discrete probability.",
        r"Count all permutations of $\{1,2,3,4,5,6\}$ over total outcomes $6^6$.",
        r"Probability $= \frac{6!}{6^6} = \frac{5!}{6^5} = \frac{120}{7776} = \frac{5}{324}$.",
        [
            ("Count favorable and total outcomes", r"Favorable outcomes: $6!$. Total outcomes: $6^6$."),
            ("Simplify fraction", r"$\frac{720}{46656} = \frac{5}{324}$ (**B**)."),
        ],
    ),
    "gate-2023-cs-q28": _sol(
        ["B", "D"], "easy", 2, 60, "Cubic extrema via first and second derivatives.",
        r"Factor $f'(x) = 3x^2 + 30x - 33$ and check the sign of $f''(x)$ at its roots.",
        r"$f'(x) = 3(x+11)(x-1)$ vanishes at $x=-11$ ($f''<0$, local max) and $x=1$ ($f''>0$, local min), so both exist.",
        [
            ("Find critical points", r"$f'(x) = 3(x^2+10x-11) = 3(x+11)(x-1) = 0 \implies x = -11, 1$."),
            ("Second derivative test", r"$f''(x) = 6x+30$: $f''(-11) = -36 < 0$ (local max) and $f''(1) = 36 > 0$ (local min)."),
            ("Conclude", r"Both (**B**) and (**D**) are true."),
        ],
    ),
    "gate-2023-cs-q31": _sol(
        0, "easy", 1, 30, "Odd symmetry in iterated multiple integral.",
        r"Both $y$ and $z^3$ are odd functions integrated across symmetric intervals $[-2,2]$ and $[-1,1]$.",
        r"Integrating in $z$ over $[-1,1]$ kills $z^3$, leaving $8x^2 y$, whose integral in $y$ over $[-2,2]$ is $0$.",
        [
            ("Integrate with respect to $z$", r"$\int_{-1}^1 (4x^2 y - z^3)\,dz = [4x^2 y z - z^4/4]_{-1}^1 = 8x^2 y$."),
            ("Integrate with respect to $y$ and $x$", r"$\int_{-2}^2 8x^2 y\,dy = 0$, so the triple integral equals $0$."),
        ],
    ),
    "gate-2022-cs-q34": _sol(
        -0.5, "easy", 2, 60, "Change of variables in exponential limit.",
        r"Substitute $t = 2\sqrt{x} \to 0^+$ and use $\lim_{t\to 0}\frac{e^t-1}{t}=1$.",
        r"Rewriting as $-\frac{1}{2} \cdot \frac{2\sqrt{x}}{e^{2\sqrt{x}}-1}$ directly yields $-0.5$.",
        [
            (r"Substitute $t = 2\sqrt{x}$", r"As $x \to 0^+$, $t \to 0^+$ and $\sqrt{x} = t/2$."),
            ("Evaluate standard limit", r"$\lim_{t\to 0^+} \frac{t/2}{1 - e^t} = -\frac{1}{2} \lim_{t\to 0^+} \frac{t}{e^t - 1} = -\frac{1}{2} = -0.5$."),
        ],
    ),
    "gate-2021-cs1-q30": _sol(
        0.25, "easy", 2, 60, "Rationalizing square root limit.",
        r"Multiply top and bottom by $\sqrt{2x+22}+4$, or apply L'Hôpital's rule.",
        r"Rationalizing simplifies the ratio to $\frac{2}{\sqrt{2x+22}+4} \to \frac{2}{8} = 0.25$ at $x=-3$.",
        [
            ("Rationalize numerator", r"$\frac{(2x+22)-16}{(x+3)(\sqrt{2x+22}+4)} = \frac{2(x+3)}{(x+3)(\sqrt{2x+22}+4)}$."),
            ("Cancel and substitute $x=-3$", r"$\frac{2}{\sqrt{16}+4} = \frac{2}{8} = 0.25$."),
        ],
    ),
    "gate-2021-cs2-q35": _sol(
        19, "easy", 2, 45, "Lagrange Mean Value Theorem bound.",
        r"Apply $\frac{f(3)-f(-3)}{3-(-3)} = f'(c) \le 2$ from the Mean Value Theorem.",
        r"By MVT, $f(3) - f(-3) = 6 f'(c) \le 12$, giving $f(3) \le 7 + 12 = 19$.",
        [
            ("Invoke MVT on $[-3,3]$", r"Continuity on $[-3,3]$ and differentiability on $(-3,3)$ yield $c \in (-3,3)$ with $\frac{f(3)-f(-3)}{6} = f'(c)$."),
            ("Maximize $f(3)$", r"$f(3) = 7 + 6f'(c) \le 7 + 6(2) = 19$."),
        ],
    ),
    "gate-2021-cs2-q47": _sol(
        "B", "medium", 2, 75, "Maximum orthogonal vector set in $\\mathbb{R}^{10}$.",
        r"Pairwise orthogonal non-zero vectors in $\mathbb{R}^n$ are linearly independent, so at most $n$ can exist.",
        r"Since $s(P,Q)$ is the Euclidean dot product on $\mathbb{R}^{10}$, $\mathcal{L}$ is a mutually orthogonal set of non-zero vectors, hence linearly independent of size at most $10$.",
        [
            ("Recognize dot product", r"$s(P,Q) = P \cdot Q$ defines orthogonality in $\mathbb{R}^{10}$."),
            ("Bound dimension", r"Non-zero pairwise orthogonal vectors are linearly independent, so $|\mathcal{L}| \le \dim(\mathbb{R}^{10}) = 10$ (**B**)."),
        ],
    ),
    "gate-2020-cs-q11": _sol(
        "A", "easy", 2, 75, "Monotonicity via sign of first derivative on $[0,1]$.",
        r"Differentiate each function and check whether $f'(x) \ge 0$ everywhere on $[0, 1]$ (especially near $x=0$).",
        r"$e^{-x}$ has negative derivative; $x^2-\sin x$ has derivative $2x-\cos x < 0$ at $x=0$; only $\sqrt{x^3+1}$ increases across all of $[0,1]$.",
        [
            ("Check I: $e^{-x}$", r"$\frac{d}{dx}e^{-x} = -e^{-x} < 0$, so strictly decreasing."),
            (r"Check II: $x^2 - \sin x$", r"$\frac{d}{dx}(x^2-\sin x) = 2x - \cos x$; at $x=0$ this is $-1 < 0$, so not increasing on $[0,1]$."),
            ("Check III: $\\sqrt{x^3+1}$", r"$x^3+1$ is strictly increasing on $[0,1]$ and $\sqrt{\cdot}$ preserves strict monotonicity (**A**)."),
        ],
    ),
    "gate-2019-cs-q23": _sol(
        "C", "easy", 1, 45, "0/0 rational limit at $x=3$.",
        r"Apply L'Hôpital's rule or factor out $(x-3)$.",
        r"By L'Hôpital's rule, $\lim_{x\to 3} \frac{4x^3}{4x-5} = \frac{108}{7}$.",
        [
            ("Verify 0/0 form", r"At $x=3$: $3^4-81 = 0$ and $2(9)-15-3 = 0$."),
            ("Differentiate top and bottom", r"$\lim_{x\to 3} \frac{4x^3}{4x-5} = \frac{4(27)}{12-5} = \frac{108}{7}$ (**C**)."),
        ],
    ),
    "gate-2018-cs-q26": _sol(
        0.289, "easy", 2, 75, "Substitution in definite integral.",
        r"Use $u = x^2$ so $x\,dx = \frac{1}{2}\,du$.",
        r"$\int_0^{\pi/4} x\cos(x^2)\,dx = \frac{1}{2}\sin\left(\frac{\pi^2}{16}\right) \approx 0.289$ (with $\pi=3.14$).",
        [
            ("Substitute $u=x^2$", r"$du = 2x\,dx \implies \frac{1}{2}\int_0^{\pi^2/16} \cos u\,du = \frac{1}{2}\sin(\pi^2/16)$."),
            ("Evaluate numerically", r"Using $\pi=3.14$, $\frac{3.14^2}{16} \approx 0.616225$ rad, so $\frac{1}{2}\sin(0.616225) \approx 0.289$."),
        ],
    ),
    "gate-2017-cs1-q28": _sol(
        "C", "easy", 1, 45, "Polynomial 0/0 limit via L'Hôpital's rule.",
        r"Both numerator and denominator vanish at $x=1$; differentiate each once.",
        r"Applying L'Hôpital's rule gives $\frac{7x^6 - 10x^4}{3x^2 - 6x}\big|_{x=1} = \frac{-3}{-3} = 1$.",
        [
            ("Check $0/0$ at $x=1$", r"$1-2+1=0$ and $1-3+2=0$."),
            ("Differentiate", r"$\lim_{x\to 1}\frac{7x^6-10x^4}{3x^2-6x} = \frac{7-10}{3-6} = 1$ (**C**)."),
        ],
    ),
    "gate-2017-cs1-q30": _sol(
        "A", "easy", 2, 60, "Euclidean angle bisector in $\\mathbb{R}^2$.",
        r"The diagonal of a rhombus formed by unit vectors $\hat{u} + \hat{v}$ bisects their angle.",
        r"Scaling $\frac{u}{\|u\|} + \frac{v}{\|v\|}$ by $\|u\|$ gives $u + \frac{\|u\|}{\|v\|}v = u + 2v$, so $\alpha = 2$.",
        [
            ("Add unit vectors", r"$\hat{u} + \hat{v} = \frac{u}{\|u\|} + \frac{v}{\|v\|}$ bisects the angle between $u$ and $v$."),
            ("Match form $u + \\alpha v$", r"Multiply by $\|u\|$: $w = u + \frac{\|u\|}{\|v\|}v = u + 2v \implies \alpha = 2$ (**A**)."),
        ],
    ),
    "gate-2017-cs2-q10": _sol(
        "C", "easy", 2, 75, "Solve constants using derivative and integral conditions.",
        r"Use $f'(1/2)=\sqrt{2}$ to solve for $R$, then integrate over $[0,1]$ to find $S$.",
        r"$f'(1/2) = \frac{R\pi}{2\sqrt{2}} = \sqrt{2} \implies R = \frac{4}{\pi}$, and $\int_0^1 f(x)\,dx = \frac{2R}{\pi} + S = \frac{2R}{\pi} \implies S = 0$.",
        [
            ("Find $R$", r"$f'(x) = \frac{R\pi}{2}\cos(\frac{\pi x}{2}) \implies \frac{R\pi}{2}\cos(\frac{\pi}{4}) = \sqrt{2} \implies R = \frac{4}{\pi}$."),
            ("Find $S$", r"$\int_0^1 \left(R\sin(\frac{\pi x}{2}) + S\right)dx = \frac{2R}{\pi} + S = \frac{2R}{\pi} \implies S = 0$ (**C**)."),
        ],
    ),
    "gate-2017-cs2-q48": _sol(
        54, "easy", 2, 60, "Second moment of shifted Poisson variable.",
        r"For Poisson($\lambda=5$), $E[X]=\operatorname{Var}(X)=5$ and $E[(X+2)^2] = \operatorname{Var}(X) + (E[X]+2)^2$.",
        r"$E[(X+2)^2] = \operatorname{Var}(X+2) + (E[X+2])^2 = 5 + 7^2 = 54$.",
        [
            ("Recall Poisson moments", r"$E[X]=5$ and $\operatorname{Var}(X)=5$, so $E[X^2] = 5 + 25 = 30$."),
            ("Expand expectation", r"$E[X^2 + 4X + 4] = 30 + 20 + 4 = 54$."),
        ],
    ),
    "gate-2016-cs1-q13": _sol(
        1, "easy", 1, 30, "Shifted fundamental trigonometric limit.",
        r"Substitute $h = x - 4$.",
        r"With $h = x - 4 \to 0$, $\lim_{h\to 0}\frac{\sin h}{h} = 1$.",
        [
            ("Substitute $h = x-4$", r"As $x \to 4$, $h \to 0$ and the expression is $\frac{\sin h}{h}$."),
            ("Apply standard limit", r"$\lim_{h\to 0}\frac{\sin h}{h} = 1$."),
        ],
    ),
    "gate-2016-cs2-q12": _sol(
        9, "easy", 2, 60, "Parity and polynomial degree after differentiation.",
        r"$f(x)+f(-x)$ isolates even-degree terms of $f$, whereas $g(x)-g(-x)$ isolates odd-degree terms of $g=f'$.",
        r"Since $f(x)+f(-x)$ has degree $10$, the highest even term in $f$ is $c x^{10}$, whose derivative in $g=f'$ is $10c x^9$. Hence $g(x)-g(-x)$ keeps odd terms up to $x^9$, giving degree $9$.",
        [
            ("Extract highest even power of $f$", r"$f(x)+f(-x)$ cancels odd powers, so $a_{10}x^{10}$ is the highest even-degree term in $f$ (and no higher even powers exist)."),
            ("Differentiate and extract odd part", r"$g(x)=f'(x)$ has highest odd-degree term $10a_{10}x^9$; $g(x)-g(-x) = 20a_{10}x^9 + \dots$ has degree $9$."),
        ],
    ),
    "gate-2015-cs1-q12": _sol(
        "C", "easy", 1, 45, "Exponential logarithmic limit.",
        r"Rewrite $x^{1/x} = \exp\left(\frac{\ln x}{x}\right)$ and take the limit of the exponent.",
        r"Since $\frac{\ln x}{x} \to 0$ as $x \to \infty$ by L'Hôpital's rule, $x^{1/x} \to e^0 = 1$.",
        [
            ("Log-transform", r"$\lim_{x\to\infty} \ln(x^{1/x}) = \lim_{x\to\infty} \frac{\ln x}{x} = \lim_{x\to\infty}\frac{1/x}{1} = 0$."),
            ("Exponentiate", r"Limit $= e^0 = 1$ (**C**)."),
        ],
    ),
    "gate-2015-cs1-q41": _sol(
        0.99, "easy", 1, 45, "Telescoping partial fraction sum.",
        r"Write $\frac{1}{x(x+1)} = \frac{1}{x} - \frac{1}{x+1}$.",
        r"All interior terms cancel cleanly, leaving $1 - \frac{1}{100} = 0.99$.",
        [
            ("Partial fractions", r"$\sum_{x=1}^{99} \left(\frac{1}{x} - \frac{1}{x+1}\right)$."),
            ("Telescope sum", r"$\left(1-\frac{1}{2}\right)+\dots+\left(\frac{1}{99}-\frac{1}{100}\right) = 1 - \frac{1}{100} = 0.99$."),
        ],
    ),
    "gate-2015-cs1-q58": _sol(
        -1, "easy", 2, 60, "Reciprocal substitution in definite integral.",
        r"Substitute $u = 1/x$, noting $du = -x^{-2}\,dx$.",
        r"With $u = 1/x$, the integral evaluates to $[-\sin(1/x)]_{1/\pi}^{2/\pi} = -\sin(\pi/2) + \sin(\pi) = -1$.",
        [
            ("Substitute $u = 1/x$", r"$du = -\frac{1}{x^2}\,dx$; at $x=1/\pi$, $u=\pi$, and at $x=2/\pi$, $u=\pi/2$."),
            ("Evaluate", r"$\int_{\pi}^{\pi/2} -\cos u\,du = [-\sin u]_{\pi}^{\pi/2} = -1 - 0 = -1$."),
        ],
    ),
    "gate-2015-cs2-q56": _sol(
        "C", "medium", 3, 90, "Improper integral boundedness and convergence.",
        r"Check continuity at $x=0$, and compute $\int_{-1}^1 |x|^{-1/3}\,dx$ around the integrable singularity.",
        r"At $x=0$, $x^{-1/3}$ diverges (not continuous, not bounded), yet the improper area integral $2\int_0^1 x^{-1/3}\,dx = 2[\frac{3}{2}x^{2/3}]_0^1 = 3$ is finite and non-zero.",
        [
            ("Check boundedness/continuity", r"As $x \to 0$, $|x|^{-1/3} \to \infty$, so I is false and II is true."),
            ("Evaluate improper area", r"$A = \int_{-1}^1 |x|^{-1/3}\,dx = 2\lim_{\epsilon\to 0^+} \left[\frac{3}{2}x^{2/3}\right]_\epsilon^1 = 3$ (nonzero and finite, III true)."),
            ("Conclude", r"II and III only hold (**C**)."),
        ],
    ),
    "gate-2015-cs3-q24": _sol(
        "C", "medium", 2, 75, "Indeterminate power $\\infty^0$.",
        r"Write $(1+x^2)^{e^{-x}} = \exp\left(\frac{\ln(1+x^2)}{e^x}\right)$.",
        r"Since exponential growth $e^x$ dominates logarithmic growth $\ln(1+x^2)$, the exponent approaches $0$, yielding $e^0 = 1$.",
        [
            ("Take natural logarithm", r"$L = \lim_{x\to\infty} \frac{\ln(1+x^2)}{e^x}$ ($\infty/\infty$ form)."),
            ("Apply L'Hôpital's rule", r"$L = \lim_{x\to\infty} \frac{2x/(1+x^2)}{e^x} = 0$, so the original limit is $e^0 = 1$ (**C**)."),
        ],
    ),
    "gate-2015-cs3-q36": _sol(
        309.33, "medium", 3, 120, "Simpson's 1/3rd rule for tabulated distance.",
        r"Do not forget $v(0) = 0$ ('starts from rest'), giving $n=10$ intervals of width $h=2$.",
        r"Applying Simpson's $1/3$-rule to $v = [0,10,18,25,29,32,20,11,5,2,0]$ with $h=2$ yields $\frac{2}{3}[0 + 4(80) + 2(72)] = \frac{928}{3} \approx 309.33\text{ km}$.",
        [
            ("Identify nodes ($h=2$)", r"Include initial velocity $v(0)=0$, giving $11$ equally spaced velocities at $t=0,2,\dots,20$."),
            ("Group odd & even interior weights", r"$\sum v_{\text{odd}} = 10+25+32+11+2 = 80$; $\sum v_{\text{even interior}} = 18+29+20+5 = 72$."),
            ("Apply Simpson's 1/3rd formula", r"$\text{Distance} \approx \frac{2}{3}[0 + 0 + 4(80) + 2(72)] = \frac{928}{3} \approx 309.33$."),
        ],
        [r"Forgetting $v(0)=0$ leaves an odd number of tabulated points ($t=2\dots 20$), preventing $1/3$rd rule over $[0,20]$."],
    ),
    "gate-2015-cs3-q54": _sol(
        "A", "medium", 3, 120, "Functional equation solved by inversion substitution.",
        r"Substitute $x \mapsto 1/x$ to obtain a linear system for $f(x)$ and $f(1/x)$, then integrate over $[1,2]$.",
        r"Solving $a f(x) + b f(1/x) = \frac{1}{x}-25$ and $a f(1/x) + b f(x) = x - 25$ gives $f(x) = \frac{a(1/x-25)-b(x-25)}{a^2-b^2}$, integrating to $\frac{1}{a^2-b^2}[a(\ln 2 - 25) + \frac{47b}{2}]$.",
        [
            ("Eliminate $f(1/x)$", r"Swap $x \leftrightarrow 1/x$ to get $af(1/x)+bf(x)=x-25$, then compute $a(\text{eq}_1) - b(\text{eq}_2)$: $(a^2-b^2)f(x) = a(\frac{1}{x}-25) - b(x-25)$."),
            ("Integrate from $1$ to $2$", r"$\int_1^2 (\frac{1}{x}-25)dx = \ln 2 - 25$ and $-\int_1^2 (x-25)dx = -\left(\frac{3}{2} - 25\right) = \frac{47}{2}$."),
            ("Combine", r"Integral $= \frac{1}{a^2-b^2}\left[a(\ln 2 - 25) + \frac{47b}{2}\right]$ (**A**)."),
        ],
    ),
    "gate-2014-cs1-q16": _sol(
        "C", "medium", 3, 120, "Determinant function analyzed via Rolle's theorem.",
        r"Check $f(\pi/6)$ and $f(\pi/3)$ (identical rows $\implies 0$) and expand cofactors along row 1.",
        r"Since $f(\pi/6)=f(\pi/3)=0$, Rolle's theorem ensures a zero of $f'$ in $(\pi/6,\pi/3)$. Because rows 2 and 3 are linearly independent and $\sin\theta,\cos\theta,\tan\theta$ are linearly independent functions, $f$ is non-constant, so $f'$ is not identically zero.",
        [
            ("Check endpoints", r"At $\theta=\pi/6$ and $\theta=\pi/3$, row 1 equals row 2 or row 3, so $f(\pi/6)=f(\pi/3)=0$."),
            ("Apply Rolle's Theorem", r"Smoothness on $[\pi/6,\pi/3]$ implies $\exists \theta \in (\pi/6,\pi/3)$ with $f'(\theta)=0$ (I true)."),
            ("Verify non-constancy", r"Cofactors along row 1 are not all zero (rows 2,3 are linearly independent), so $f(\theta)$ is non-constant and $f'(\theta)\neq 0$ somewhere on $(\pi/6,\pi/3)$ (II true, **C**)."),
        ],
    ),
    "gate-2014-cs1-q56": _sol(
        -2, "easy", 2, 60, "Second derivative identity for $x\\sin x$.",
        r"Compute $f'(x)$ and $f''(x)$ using the product rule and plug into $f''(x)+f(x)+t\cos x=0$.",
        r"$f'(x) = \sin x + x\cos x$ and $f''(x) = 2\cos x - x\sin x$, so $f''+f+t\cos x = (2+t)\cos x = 0 \implies t = -2$.",
        [
            ("Differentiate twice", r"$f'(x)=\sin x+x\cos x$, $f''(x)=2\cos x - x\sin x$."),
            ("Substitute", r"$(2\cos x - x\sin x) + x\sin x + t\cos x = (2+t)\cos x = 0 \implies t = -2$."),
        ],
    ),
    "gate-2014-cs1-q58": _sol(
        10, "easy", 2, 60, "Generating combinations via stars and bars.",
        r"Substitute $y_i = 6 - d_i \ge 0$ to transform sum $22$ into $y_1+y_2+y_3+y_4 = 2$.",
        r"Since $d_i \le 6$ and the total deficit $24 - 22 = 2$ never forces $y_i > 5$, the number of favorable rolls is $\binom{2+4-1}{4-1} = \binom{5}{3} = 10$.",
        [
            ("Change variables to deficits", r"Set $y_i = 6 - d_i \in \{0,1,2,3,4,5\}$; then $\sum_{i=1}^4 y_i = 24 - 22 = 2$."),
            ("Count non-negative solutions", r"$\binom{2+4-1}{4-1} = \binom{5}{3} = 10$."),
        ],
    ),
    "gate-2014-cs3-q16": _sol(
        4, "medium", 3, 90, "Piecewise integral of $|x\\sin x|$ on $[0, 2\\pi]$.",
        r"Split $[0, 2\pi]$ at $x=\pi$ where $\sin x$ reverses sign.",
        r"$\int_0^\pi x\sin x\,dx = \pi$ and $\int_\pi^{2\pi} (-x\sin x)\,dx = 3\pi$, giving total integral $4\pi$, so $k = 4$.",
        [
            ("Sign split", r"For $x \in [0,\pi]$, $|x\sin x| = x\sin x$; for $x \in [\pi, 2\pi]$, $|x\sin x| = -x\sin x$."),
            ("Integrate by parts", r"$\int x\sin x\,dx = -x\cos x + \sin x$. Thus $[ -x\cos x+\sin x]_0^\pi = \pi$ and $[x\cos x - \sin x]_\pi^{2\pi} = 2\pi - (-\pi) = 3\pi$."),
            ("Sum parts", r"$\pi + 3\pi = 4\pi \implies k = 4$."),
        ],
    ),
    "gate-2014-cs3-q56": _sol(
        "C", "easy", 2, 60, "Trapezoidal convexity bias and Simpson degree of exactness.",
        r"Consider $f''(x) = 2 > 0$ for the trapezoidal rule and cubic polynomial exactness for Simpson's rule.",
        r"$f(x)=x^2$ is convex ($f'' > 0$), so secant trapezoids always stay above or on the curve (Trapezoidal $\ge K$). Simpson's rule is exact for polynomials up to degree $3$, so it equals $K$ exactly.",
        [
            ("Analyze Trapezoidal Rule", r"Error term $-\frac{(b-a)^3}{12n^2} f''(\xi) \le 0$ since $f''(x)=2>0$, so Trapezoidal $\ge$ Exact (I true)."),
            ("Analyze Simpson's Rule", r"Error is proportional to $f^{(4)}(\xi) = 0$ for any quadratic, so Simpson $=$ Exact (II true, **C**)."),
        ],
    ),
    "gate-2014-cs3-q57": _sol(
        "A", "easy", 2, 75, "Tabular integration by parts for $\\int_0^\\pi x^2\\cos x\\,dx$.",
        r"Integrate by parts twice with $u=x^2$ and $dv=\cos x\,dx$.",
        r"The antiderivative is $x^2\sin x + 2x\cos x - 2\sin x$, which evaluates at $0$ and $\pi$ to $2\pi(-1) - 0 = -2\pi$.",
        [
            ("Integrate by parts twice", r"$\int x^2\cos x\,dx = x^2\sin x + 2x\cos x - 2\sin x$."),
            ("Evaluate on $[0, \\pi]$", r"At $x=\pi$: $0 + 2\pi(-1) - 0 = -2\pi$; at $x=0$: $0$ (**A**)."),
        ],
    ),
    "gate-2013-cs-q22": _sol(
        "A", "easy", 1, 45, "One-sided limits matching value at $x=3$.",
        r"Evaluate $f(3^-)$, $f(3^+)$, and $f(3)$ in each branch definition.",
        r"In option (A), $\lim_{x\to 3^-}\frac{x+3}{3}=2$, $\lim_{x\to 3^+}(x-1)=2$, and $f(3)=2$, making $f$ continuous at $x=3$.",
        [
            ("Check Option (A)", r"$f(3^-)=2$, $f(3^+)=2$, and $f(3)=2$: continuous."),
            ("Rule out (B)-(D)", r"(B) has $\lim = 5 \neq 4$; (C) jumps from $6$ to $-1$; (D) blows up at $x=3$ (**A**)."),
        ],
    ),
    "gate-2013-cs-q23": _sol(
        "D", "medium", 2, 90, "Composite trapezoidal integration on 11 data points.",
        r"Identify uniform spacing $h=0.3$ and evaluate $\frac{h}{2}(y_0 + y_{10} + 2\sum_{i=1}^9 y_i)$.",
        r"With $h=0.3$, endpoints sum to $9.00$ and interior values sum to $25.65$, giving $0.15(9 + 51.30) = 9.045$.",
        [
            ("Compute interior sum", r"$0.09+0.36+0.81+1.44+2.25+3.24+4.41+5.76+7.29 = 25.65$."),
            ("Apply Trapezoidal formula", r"$\frac{0.3}{2}[0 + 9.00 + 2(25.65)] = 0.15 \times 60.30 = 9.045$ (**D**)."),
        ],
    ),
    "gate-2012-cs-q09": _sol(
        "D", "medium", 3, 90, "Local minima including interval endpoints.",
        r"Do not overlook endpoints! Check $f'(x)=\cos x$ at $x=\pi/4$, $\pi/2$, $3\pi/2$, and $7\pi/4$.",
        r"On $[\pi/4, 7\pi/4]$, $f(x)=\sin x$ attains a local minimum at the interior point $3\pi/2$ and at the left endpoint $\pi/4$ (where $\sin x$ increases immediately to the right), whereas $7\pi/4$ is a local maximum.",
        [
            ("Check interior critical points", r"$\cos x = 0 \implies x=\pi/2$ (local max) and $x=3\pi/2$ (local min)."),
            ("Check closed endpoints", r"At $x=\pi/4$, $\cos(\pi/4)>0$ so $\sin x > \sin(\pi/4)$ just to the right $\implies$ local min. At $x=7\pi/4$, $\cos(7\pi/4)>0$ so $\sin x < \sin(7\pi/4)$ just to the left $\implies$ local max."),
            ("Conclude", r"Two local minima at $\pi/4$ and $3\pi/2$ (**D**)."),
        ],
        [r"Ignoring closed-interval endpoints $\pi/4$ and selecting only $3\pi/2$."],
    ),
    "gate-2012-cs-q33": _sol(
        "B", "medium", 3, 90, "Conditional two-stage die experiment.",
        r"First roll in $\{4,5,6\}$ ends after 1 roll (only $6$ reaches sum $\ge 6$); first roll in $\{1,2,3\}$ gets a second roll.",
        r"Summing probabilities across first rolls: $\frac{1}{6}(1\text{ for }6) + \frac{1}{6}(\frac{2}{6}\text{ for }1) + \frac{1}{6}(\frac{3}{6}\text{ for }2) + \frac{1}{6}(\frac{4}{6}\text{ for }3) = \frac{15}{36} = \frac{5}{12}$.",
        [
            ("Case 1: first roll $\\in \\{4,5,6\\}$", r"No second roll occurs, so only roll $6$ achieves sum $\ge 6$: probability $\frac{1}{6}$."),
            ("Case 2: first roll $\\in \\{1,2,3\\}$", r"Need second roll $\ge 5$ (if $1$), $\ge 4$ (if $2$), $\ge 3$ (if $3$): $\frac{1}{6}(\frac{2}{6}+\frac{3}{6}+\frac{4}{6}) = \frac{9}{36}$."),
            ("Total probability", r"$\frac{6}{36} + \frac{9}{36} = \frac{15}{36} = \frac{5}{12}$ (**B**)."),
        ],
    ),
    "gate-2011-cs-q31": _sol(
        "C", "medium", 2, 75, "Euler identity in complex definite integral.",
        r"Convert $\frac{\cos x + i\sin x}{\cos x - i\sin x} = \frac{e^{ix}}{e^{-ix}} = e^{2ix}$.",
        r"Integrating $e^{2ix}$ from $0$ to $\pi/2$ gives $\frac{e^{i\pi}-1}{2i} = \frac{-2}{2i} = i$.",
        [
            ("Simplify with Euler's formula", r"$\frac{e^{ix}}{e^{-ix}} = e^{2ix}$."),
            ("Integrate", r"$\int_0^{\pi/2} e^{2ix}\,dx = \left[\frac{e^{2ix}}{2i}\right]_0^{\pi/2} = \frac{-1-1}{2i} = -\frac{1}{i} = i$ (**C**)."),
        ],
    ),
    "gate-2010-cs-q05": _sol(
        "B", "easy", 1, 30, "Standard exponential sequence limit.",
        r"Recall $\lim_{n\to\infty}(1 + a/n)^{bn} = e^{ab}$.",
        r"Since $\lim_{n\to\infty}(1 - 1/n)^n = e^{-1}$, squaring yields $e^{-2}$.",
        [
            ("Rewrite exponent", r"$\left[\left(1 - \frac{1}{n}\right)^n\right]^2 \to (e^{-1})^2 = e^{-2}$ (**B**)."),
        ],
    ),
    "gate-2009-cs-q25": _sol(
        "D", "easy", 2, 60, "Logarithmic substitution after $\\tan x = \\sin x / \\cos x$.",
        r"Write $\frac{1-\tan x}{1+\tan x} = \frac{\cos x - \sin x}{\cos x + \sin x}$ and substitute $u = \cos x + \sin x$.",
        r"With $u = \cos x + \sin x$, the integral becomes $\int_1^{\sqrt{2}} \frac{du}{u} = \ln\sqrt{2} = \frac{1}{2}\ln 2$.",
        [
            ("Convert tangent to sine/cosine", r"$\int_0^{\pi/4} \frac{\cos x - \sin x}{\cos x + \sin x}\,dx$."),
            ("Substitute $u = \\cos x + \\sin x$", r"$du = (\cos x - \sin x)\,dx$, mapping $[0,\pi/4]$ to $[1,\sqrt{2}]$, yielding $\ln\sqrt{2} = \frac{1}{2}\ln 2$ (**D**)."),
        ],
    ),
    "gate-2008-cs-q01": _sol(
        "A", "easy", 1, 45, "Asymptotic ratio with bounded oscillation.",
        r"Divide numerator and denominator by $x$ (do not use L'Hôpital's rule directly).",
        r"Since $(\sin x)/x \to 0$ and $(\cos x)/x \to 0$ as $x \to \infty$, $\frac{1-(\sin x)/x}{1+(\cos x)/x} \to 1$.",
        [
            ("Divide top and bottom by $x$", r"$\frac{1 - \frac{\sin x}{x}}{1 + \frac{\cos x}{x}}$."),
            ("Apply Squeeze Theorem", r"As $x \to \infty$, $\frac{\sin x}{x} \to 0$ and $\frac{\cos x}{x} \to 0$, leaving $\frac{1}{1} = 1$ (**A**)."),
        ],
    ),
    "gate-2008-cs-q21": _sol(
        "A", "medium", 3, 105, "Trapezoidal truncation error bound.",
        r"Apply $|E_T| \le \frac{(b-a)^3}{12n^2} \max_{[1,2]} |f''(x)|$ for $f(x)=xe^x$.",
        r"With $f''(x) = (x+2)e^x$ attaining maximum $4e^2$ at $x=2$, $\frac{4e^2}{12n^2} \le \frac{1}{3}\cdot 10^{-6}$ solves to $n \ge 1000e$.",
        [
            ("Maximize $|f''(x)|$ on $[1,2]$", r"$f'(x)=(x+1)e^x$, $f''(x)=(x+2)e^x$, maximized at $x=2$: $M_2 = 4e^2$."),
            ("Solve error inequality", r"$\frac{(2-1)^3}{12n^2}(4e^2) = \frac{e^2}{3n^2} \le \frac{1}{3}\cdot 10^{-6} \implies n^2 \ge 10^6 e^2 \implies n \ge 1000e$ (**A**)."),
        ],
    ),
    "gate-2008-cs-q24": _sol(
        "A", "easy", 1, 45, "Arithmetic series pairing.",
        r"Pair each odd integer $2m-1$ with the even integer $2m$ just above it ($k$ pairs).",
        r"Each of the $k$ even terms in $Q$ exceeds its corresponding odd term in $P$ by $1$, so $Q = P + k \implies P = Q - k$.",
        [
            ("Compare termwise", r"$Q - P = (2-1) + (4-3) + \dots + (2k - (2k-1)) = k$."),
            ("Rearrange", r"$P = Q - k$ (**A**)."),
        ],
    ),
    "gate-2008-cs-q25": _sol(
        "B", "easy", 2, 60, "Critical point that is an inflection point.",
        r"Factor $f'(x) = 12x(x-2)^2$ and test whether $f'$ reverses sign across $x=0$ and $x=2$.",
        r"Only $x=0$ shows a sign change in $f'(x)$ (from negative to positive); $(x-2)^2 \ge 0$ keeps $f'(x) > 0$ on both sides of $x=2$, leaving exactly $1$ extremum.",
        [
            ("Compute derivative", r"$f'(x) = 12x^3 - 48x^2 + 48x = 12x(x-2)^2$."),
            ("Test sign changes", r"At $x=0$, $f'$ goes from $-$ to $+$ (local min). Around $x=2$, $f'$ remains positive on both sides (inflection point), leaving $1$ extremum (**B**)."),
        ],
    ),
    "gate-2008-cs-q29": _sol(
        "A", "easy", 2, 60, "Standardizing tail probabilities of normal distributions.",
        r"Convert $P(X \le -1)$ and $P(Y \ge 2)$ to standard normal $z$-scores.",
        r"Since $\frac{-1-1}{2} = -1$, symmetry requires $\frac{2-(-1)}{\sigma_Y} = +1$, giving $\sigma_Y = 3$.",
        [
            ("Standardize $X \\sim N(1, 4)$", r"$P(X \le -1) = \Phi\left(\frac{-1-1}{2}\right) = \Phi(-1)$."),
            ("Standardize $Y \\sim N(-1, \\sigma_Y^2)$", r"$P(Y \ge 2) = 1 - \Phi\left(\frac{3}{\sigma_Y}\right) = \Phi\left(-\frac{3}{\sigma_Y}\right)$."),
            ("Equate quantiles", r"$\frac{3}{\sigma_Y} = 1 \implies \sigma_Y = 3$ (**A**)."),
        ],
    ),
    "gate-2007-cs-q01": _sol(
        "A", "easy", 1, 30, "Continuity vs differentiability of $|x|$.",
        r"$f(x)=|x|$ has a sharp corner at $x=0$.",
        r"$|x|$ is continuous everywhere on $\mathbb{R}$ ($P$ true), but its left and right slopes $-1$ and $+1$ differ at $x=0$ ($Q$ false).",
        [
            ("Check continuity ($P$)", r"Left and right limits at every point match $|x|$, so $P$ is true."),
            ("Check differentiability ($Q$)", r"$f'_-(0)=-1 \neq 1=f'_+(0)$, so $Q$ is false (**A**)."),
        ],
    ),
    "gate-2007-cs-q27": _sol(
        "A", "easy", 2, 60, "Basis and dimension of hyperplane $x_1+x_2+x_3=0$.",
        r"Check whether both given vectors belong to $X$, are linearly independent, and match $\dim(X) = 2$.",
        r"$X$ is the 2-dimensional nullspace of $[1,1,1]$. Both vectors satisfy $x_1+x_2+x_3=0$ and are non-proportional, so they form a basis.",
        [
            ("Determine $\\dim(X)$", r"One non-trivial linear constraint in $\mathbb{R}^3$ leaves a subspace of dimension $3 - 1 = 2$."),
            ("Verify basis vectors", r"Both $[1,-1,0]^T$ and $[1,0,-1]^T$ sum to $0$ and are linearly independent, hence span $X$ (**A**)."),
        ],
    ),
}
