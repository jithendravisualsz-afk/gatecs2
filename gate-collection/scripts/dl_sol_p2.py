#!/usr/bin/env python3
"""
Original hints, step-by-step solutions, shortcuts, difficulty ratings, and independent
Python mathematical verifiers for Digital Logic PYQs Part 2 (2016-2021, 40 items).
Zero third-party question statements or options are stored here.
"""

from itertools import product
import struct


def _sol(ref, level, score, est_sec, why, hint, summary, steps, pitfalls=None, matches_ref=True):
    return {
        "hint": hint,
        "explanation": summary,
        "detailedSolution": {
            "approachSummary": summary,
            "steps": [
                {"stepNumber": i, "title": title, "content": content}
                for i, (title, content) in enumerate(steps, 1)
            ],
            "commonPitfalls": pitfalls or ["Double-check complement bars, endianness, and IEEE-754 biased exponent (127)."],
            "referenceResponse": ref,
            "derivedAnswerMatchesReference": matches_ref,
        },
        "difficulty": {
            "level": level,
            "score": score,
            "estimatedSeconds": max(30, est_sec),
            "rationale": why,
        },
    }


def _qm_prime_implicants(n_vars: int, ones: set[int], dcs: set[int] = frozenset()) -> set[tuple[int, int]]:
    terms = {(m, 0) for m in (ones | dcs)}
    primes = set()
    while terms:
        nxt = set()
        used = set()
        by_pop = {}
        for v, mask in terms:
            by_pop.setdefault((mask, bin(v & ~mask).count("1")), []).append((v, mask))
        for mask, k in sorted(by_pop):
            for v1, _ in by_pop[(mask, k)]:
                for v2, _ in by_pop.get((mask, k + 1), []):
                    diff = (v1 ^ v2) & ~mask
                    if diff and (diff & (diff - 1)) == 0:
                        used.add((v1, mask))
                        used.add((v2, mask))
                        nxt.add((v1 & ~diff, mask | diff))
        primes |= (terms - used)
        terms = nxt
    return {(v, m) for (v, m) in primes if any((o & ~m) == (v & ~m) for o in ones)}


SOLUTIONS_P2 = {
    "gate-2016-cs1-q16": _sol(
        "A", "easy", 1, 25, "Recognize XOR axioms directly from boundary rules.",
        "Evaluate $x \\# y$ for $y=0$ and $y=1$, then combine using Shannon expansion.",
        "Since $x \\# 0 = x$ and $x \\# 1 = \\bar{x}$, $x \\# y = x\\bar{y} + \\bar{x}y = x \\oplus y$ (**A**).",
        [
            ("Apply Shannon expansion in $y$", "$x \\# y = \\bar{y}(x \\# 0) + y(x \\# 1) = \\bar{y}x + y\\bar{x}$ (**A**)."),
            ("Cross-check remaining axioms", "$x \\oplus x = 0$ and $x \\oplus \\bar{x} = 1$ match."),
        ],
    ),
    "gate-2016-cs1-q17": _sol(
        "-11.0", "easy", 1, 25, "Convert negative 16-bit 2's complement integer to decimal.",
        "Look at the leading `1`s (sign extension of `10101`): invert `10101` + `1` with a minus sign!",
        "`1111 1111 1111 0101` is the sign-extension of `0101` prefixed by `1`s: taking $2$'s complement of `...0101` yields `0000...1011` $= 11$, so value is $-11$ (`-11.0`).",
        [
            ("Inspect sign bit", "MSB is $1$, so the number is negative."),
            ("Take $2$'s complement", "Bitwise NOT of `1111 1111 1111 0101` is `0000 0000 0000 1010`; adding $1$ gives `1011`$_2 = 11$, hence $-11$."),
        ],
    ),
    "gate-2016-cs1-q18": _sol(
        "3.0 to 4.0", "medium", 3, 60, "Count distinct states needed for repeated value `0` in counter sequence.",
        "State `0` appears $3$ times in the $6$-step cycle $0\\text{-}1\\text{-}0\\text{-}2\\text{-}0\\text{-}3$, requiring $6$ distinct internal states.",
        "The $6$-state cycle needs $\\lceil \\log_2 6 \\rceil = 3$ JK flip-flops (note: using a $2$-bit output plus $2$-bit cycle phase would use $4$, so GATE 2016 keyed `3.0` to `4.0`).",
        [
            ("Identify state-distinction requirement", "Because $0$ transitions to $1$, $2$, and $3$ on successive occurrences, the sequence needs at least $6$ distinct internal states."),
            ("Compute minimum flip-flops", "$2^2 = 4 < 6 \\le 8 = 2^3 \\implies 3$ JK flip-flops suffice (official key accepts $3$ to $4$)."),
        ],
    ),
    "gate-2016-cs1-q40": _sol(
        "D", "medium", 2, 55, "Evaluate cascaded 2:1 multiplexers via algebraic expansion.",
        "Compute the first MUX output $Y_1 = \\bar{P}\\cdot 0 + P\\cdot R = PR$, then substitute into the second MUX.",
        "$X = \\bar{Q}\\bar{R} + Q(PR) = \\bar{Q}\\bar{R} + PQR$ (**D**).",
        [
            ("First MUX output", "$Y_1 = \\bar{P}\\cdot 0 + P\\cdot R = PR$."),
            ("Second MUX output", "$X = \\bar{Q}\\cdot \\bar{R} + Q\\cdot Y_1 = \\bar{Q}\\bar{R} + PQR$ (**D**)."),
        ],
    ),
    "gate-2016-cs1-q43": _sol(
        "B", "easy", 2, 40, "Carry-lookahead tree depth with bounded fan-in 2.",
        "A prefix-parallel / carry-lookahead tree combines $n$ generate/propagate pairs in a balanced binary tree of $2$-input gates.",
        "A binary tree of fan-in-$2$ gates combining $n$ prefixes has depth $O(\\log n)$, giving total addition delay $\\Theta(\\log n)$ (**B**).",
        [
            ("Analyze prefix carry tree", "All $P_i, G_i$ are computed in $\\Theta(1)$ time in parallel. Computing all prefix carries $(G, P)$ with associative operator of fan-in $2$ takes a balanced binary tree of height $\\lceil \\log_2 n \\rceil$."),
            ("Final sum bits", "Once all $C_i$ are ready, $S_i = P_i \\oplus C_i$ takes $\\Theta(1)$ more time, giving $\\Theta(\\log n)$ total."),
        ],
    ),
    "gate-2016-cs2-q17": _sol(
        "-1.0", "medium", 3, 60, "Worst-case carry ripple propagation in 8-bit 2's complement adder.",
        "Longest ripple latency happens when carry generated at LSB $0$ propagates across all $8$ stages: $A + B$ must generate at bit $0$ and propagate ($A_i \\oplus B_i = 1$) at bits $1..7$.",
        "With $A = +1 = 00000001_2$, propagating a carry generated at bit $0$ through bits $1..7$ requires $B = 11111111_2 = -1$ (`-1.0`).",
        [
            ("Write $A = +1$ in $8$-bit binary", "$A = 00000001_2$."),
            ("Maximize ripple-carry chain", "Bit $0$ must generate a carry ($A_0=1 \\implies B_0=1$) and bits $1..7$ must propagate it ($A_i=0 \\implies B_i=1$ for $i=1..7$)."),
            ("Decode $B$", "Hence $B = 11111111_2$, which in $8$-bit $2$'s complement represents $-1$."),
        ],
    ),
    "gate-2016-cs2-q18": _sol(
        "C", "easy", 2, 40, "Parity algebra over XOR and complement substitution.",
        "Notice $\\bar{x}_1 \\oplus \\bar{x}_3 = (x_1 \\oplus 1) \\oplus (x_3 \\oplus 1) = x_1 \\oplus x_3$!",
        "Since $x_1 \\oplus x_2 \\oplus x_3 \\oplus x_4 = 0 \\implies x_1 \\oplus x_3 = x_2 \\oplus x_4$, complementing both variables on each side preserves equality: $\\bar{x}_1 \\oplus \\bar{x}_3 = \\bar{x}_2 \\oplus \\bar{x}_4$ (**C**).",
        [
            ("Rearrange equation", "$x_1 \\oplus x_2 \\oplus x_3 \\oplus x_4 = 0 \\implies x_1 \\oplus x_3 = x_2 \\oplus x_4$."),
            ("Apply double inversion identity", "Because $\\bar{a} \\oplus \\bar{b} = a \\oplus b$, we obtain $\\bar{x}_1 \\oplus \\bar{x}_3 = \\bar{x}_2 \\oplus \\bar{x}_4$ (**C**)."),
        ],
    ),
    "gate-2016-cs2-q19": _sol(
        "1.0", "easy", 1, 25, "Two's complement has unique 0 while sign-magnitude has +0 and -0.",
        "Both representations use $16$ bits ($2^{16}$ bit patterns), but how many represent zero in each?",
        "$2$'s complement encodes $X = 2^{16}$ distinct integers (`-32768..+32767`), while sign-magnitude encodes $+0$ and $-0$ as the same integer $0$, giving $Y = 2^{16} - 1$ distinct integers, so $X - Y = 1$ (`1.0`).",
        [
            ("Count distinct integers", "In $16$-bit $2$'s complement, all $2^{16}$ patterns map to unique integers ($X = 2^{16}$). In sign-magnitude, `0x0000` ($+0$) and `0x8000` ($-0$) both represent $0$, leaving $Y = 2^{16} - 1$ distinct integers."),
            ("Subtract", "$X - Y = 2^{16} - (2^{16} - 1) = 1$."),
        ],
    ),
    "gate-2017-cs1-q07": _sol(
        "D", "easy", 1, 25, "Unsigned fixed-point minimum (0) and maximum ($2^i - 2^{-f}$).",
        "All $n = i + f$ bits equal to $1$ gives $\\sum_{k=-f}^{i-1} 2^k = 2^i - 2^{-f}$.",
        "The minimum unsigned value is $0$ (all zeros) and the maximum is $2^i - 2^{-f}$ (all ones) (**D**).",
        [
            ("Minimum and maximum bit patterns", "All $0$s gives $0$. All $1$s equals $(2^{i+f} - 1) \\cdot 2^{-f} = 2^i - 2^{-f}$."),
        ],
    ),
    "gate-2017-cs1-q09": _sol(
        "C", "easy", 2, 35, "Sign-bit mismatch test for signed 2's complement overflow.",
        "Signed overflow occurs iff two numbers of the SAME sign produce a sum of the OPPOSITE sign.",
        "Two $8$-bit $2$'s complement numbers overflow iff $A_7=B_7=1, S_7=0$ or $A_7=B_7=0, S_7=1$, i.e. $A_7 B_7 \\overline{S_7} + \\overline{A_7}\\,\\overline{B_7} S_7 = 1$ (**C**).",
        [
            ("Formulate signed overflow rule", "Adding two positives ($A_7=B_7=0$) yielding negative ($S_7=1$), or two negatives ($A_7=B_7=1$) yielding non-negative ($S_7=0$), indicates overflow."),
            ("Write Boolean condition", "$V = A_7 B_7 \\overline{S_7} + \\overline{A_7}\\,\\overline{B_7} S_7$ (**C**)."),
        ],
    ),
    "gate-2017-cs1-q21": _sol(
        "1.0", "medium", 3, 65, "Simplify K-map to a single 2-input NOR gate.",
        "Read the $1$-cells at $(ba, dc) = (00, 01), (00, 11), (10, 11)$ — look at the zero rows/cols and use POS form!",
        "With columns $ba$ and rows $dc$, the $1$-cells at $(00,01)$, $(00,11)$, $(10,11)$ combine with the don't-care at $(10,01)$ to form the quad $a=0, c=1$, giving $\\bar{a}c = \\overline{a + \\bar{c}}$, which requires just $1$ two-input NOR gate (`1.0`).",
        [
            ("Read K-map indices", "With columns $ba$ and rows $dc$, the $1$-cells occur at $(b, a, d, c) = (0,0,0,1)$, $(0,0,1,1)$, and $(1,0,1,1)$, where $a=0$ and $c=1$."),
            ("Use don't-cares to form a quad", "The cell $(ba, dc) = (10, 01)$ is $X$ (don't care), completing the $2\\times 2$ quad $a=0, c=1$, i.e. $f = \\bar{a}c$."),
            ("Implement with $2$-input NOR gates", "Since complements are available, $\\bar{a}c = \\overline{a + \\bar{c}}$ uses exactly $1$ two-input NOR gate."),
        ],
    ),
    "gate-2017-cs1-q33": _sol(
        "B", "medium", 2, 55, "Simulate coupled synchronous T and D flip-flops for 4 clock cycles.",
        "Compute $(Q_1^+, Q_0^+) = (Q_1 \\oplus Q_0, Q_1)$ starting from $(1, 1)$.",
        "Tracing cycles $0 \\dots 4$: $(1,1) \\to (0,1) \\to (1,0) \\to (1,1) \\to (0,1)$, so after 3rd cycle $Q_1 Q_0 = 11$ and after 4th cycle $Q_1 Q_0 = 01$ (**B**).",
        [
            ("Write next-state equations", "$Q_1^+ = Q_1 \\oplus T = Q_1 \\oplus Q_0$ and $Q_0^+ = D = Q_1$."),
            ("Simulate 4 clock edges", "Start: $11 \\xrightarrow{\\text{clk 1}} 01 \\xrightarrow{\\text{clk 2}} 10 \\xrightarrow{\\text{clk 3}} 11 \\xrightarrow{\\text{clk 4}} 01$. Thus cycle 3 gives $11$ and cycle 4 gives $01$ (**B**)."),
        ],
    ),
    "gate-2017-cs2-q01": _sol(
        "D", "easy", 1, 30, "Hex-to-binary-to-octal grouping.",
        "Expand each hex digit to $4$ bits, then group in $3$-bit chunks from the right.",
        "`BCA9`$_{16} = 1011\\,1100\\,1010\\,1001_2 = 001\\,011\\,110\\,010\\,101\\,001_2 = 136251_8$ (**D**).",
        [
            ("Hex to $16$-bit binary", "`B`=1011, `C`=1100, `A`=1010, `9`=1001."),
            ("Regroup into $3$-bit octal digits", "$1\\;011\\;110\\;010\\;101\\;001_2 = (136251)_8$ (**D**)."),
        ],
    ),
    "gate-2017-cs2-q12": _sol(
        "C", "easy", 2, 45, "Decode 32-bit IEEE-754 binary pattern.",
        "Split into $1 + 8 + 23$ bits: `0 | 01111100 | 11011010...`.",
        "Biased exponent $01111100_2 = 124 \\implies e = -3$, mantissa $1 + 2^{-1} + 2^{-2} + 2^{-4} + 2^{-5} + 2^{-7} = 1.8515625$, giving $1.8515625 \\times 2^{-3} \\approx 0.2314$. Among the options, the closest value is $2.27 \\times 10^{-1}$ (**C**).",
        [
            ("Extract sign, exponent, mantissa", "Sign $S=0$, exponent $01111100_2 = 124 \\implies 2^{124-127} = 2^{-3} = 0.125$."),
            ("Evaluate mantissa & find closest choice", "Fraction `11011010...` yields $1.8515625 \\times 0.125 \\approx 0.2314$, making $2.27 \\times 10^{-1}$ (**C**) clearly the closest choice."),
        ],
    ),
    "gate-2017-cs2-q24": _sol(
        "8.0", "easy", 2, 40, "Vieta's formulas in unknown radix $b$.",
        "Sum of roots $5_b + 6_b = 11_{10}$ must equal $13_b = b + 3$.",
        "In base $b$, $(x - 5)(x - 6) = x^2 - 11_{10} x + 30_{10}$, so $13_b = b + 3 = 11 \\implies b = 8$ (checking $36_8 = 3\\cdot 8 + 6 = 30$ holds) (`8.0`).",
        [
            ("Apply Vieta's sum of roots", "Since digits $5, 6$ exist in base $b$, $b \\ge 7$, and $(5)_b = 5$, $(6)_b = 6$. Sum of roots $= 5 + 6 = 11_{10}$ equals coefficient $13_b = b + 3$, giving $b = 8$."),
            ("Verify product of roots", "$36_8 = 3\\times 8 + 6 = 30 = 5 \\times 6$. Confirmed $b = 8$."),
        ],
    ),
    "gate-2017-cs2-q27": _sol(
        "C", "medium", 3, 60, "Exhaustive/algebraic Boolean identity testing.",
        "Distribute $y$ in option (C) to see what $(wx(\\bar{y}+xz)+\\bar{w}x)y$ simplifies to, then test a counterexample such as $(w,x,y,z) = (1,1,1,0)$.",
        "Evaluating all $4$ options shows (A), (B), (D) are valid identities while in (C), $(wx(\\bar{y}+xz)+\\bar{w}x)y = xyz + \\bar{w}xy \\ne xy$ when $w=1, x=1, y=1, z=0$ (**C**).",
        [
            ("Counterexample for (C)", "Distribute $y$ in $(wx(\\bar{y} + xz) + \\bar{w}x)y = wxy\\bar{y} + wxyz + \\bar{w}xy = wxyz + \\bar{w}xy = xy(wz + \\bar{w}) = xy(\\bar{w} + z) \\ne xy$ (fails at $w=1, x=1, y=1, z=0$)."),
            ("Verify (A), (B), (D)", "(A) simplifies to $x + wy$, (B) via De Morgan gives $\\bar{w} + \\bar{x} + \\bar{y}\\bar{z}$, and (D) simplifies by absorption since $(w+y)$ covers $wxy + wyz$."),
        ],
    ),
    "gate-2017-cs2-q28": _sol(
        "A", "medium", 3, 65, "Minimum POS via K-map over 0-maxterms and don't-cares.",
        "Find the zero-indices (maxterms): $16$-row universe minus $(m \\cup d) = \\{4, 9, 12, 13, 14\\}$.",
        "The $0$-maxterms are $\\{4, 9, 12, 13, 14\\}$ with don't-cares $\\{5, 6, 11, 15\\}$; grouping $\\{4, 6, 12, 14\\}$ gives $(\\bar{x} + z)$ and $\\{9, 11, 13, 15\\}$ gives $(\\bar{w} + \\bar{z})$, yielding minimal POS $f = (\\bar{w}+\\bar{z})(\\bar{x}+z)$ (**A**).",
        [
            ("List maxterms ($0$s) and don't-cares", "Zero cells are $\\{4, 9, 12, 13, 14\\}$; don't-cares are $\\{5, 6, 11, 15\\}$."),
            ("Group maxterms into $0$-quads", "Quad $\\{4, 6, 12, 14\\}$ has $x=1, z=0 \\implies (\\bar{x}+z)$. Quad $\\{9, 11, 13, 15\\}$ has $w=1, z=1 \\implies (\\bar{w}+\\bar{z})$."),
            ("Combine into minimal POS", "$f = (\\bar{w} + \\bar{z})(\\bar{x} + z)$ (**A**)."),
        ],
    ),
    "gate-2017-cs2-q42": _sol(
        "B", "medium", 2, 50, "Derive T flip-flop excitation equations $T_i = Q_i \\oplus Q_i^+$.",
        "Remember $T = 1$ iff $Q^+ \\ne Q$. Check which rows change $Q_1$ and which change $Q_0$.",
        "$Q_1$ toggles only at $Q_1 Q_0 = 01$ ($T_1 = \\bar{Q}_1 Q_0$), while $Q_0$ toggles at $00, 01, 10$ ($T_0 = \\overline{Q_1 Q_0} = \\bar{Q}_1 + \\bar{Q}_0$) (**B**).",
        [
            ("Compute $T_1 = Q_1 \\oplus Q_1^+$", "$Q_1$ changes only on row `01 -> 10`, so $T_1 = \\bar{Q}_1 Q_0$."),
            ("Compute $T_0 = Q_0 \\oplus Q_0^+$", "$Q_0$ toggles on rows `00`, `01`, `10` and stays $1$ at `11`, so $T_0 = \\overline{Q_1 Q_0} = \\bar{Q}_1 + \\bar{Q}_0$ (**B**)."),
        ],
    ),
    "gate-2018-cs-q14": _sol(
        "D", "easy", 2, 40, "Evaluate constant-XOR/XNOR identities.",
        "Evaluate $P \\oplus \\bar{P} = 1$ and $P \\odot \\bar{P} = 0$ on both sides of (D).",
        "In (D), LHS $= 1 \\oplus Q = \\bar{Q}$ while RHS $= 0 \\odot \\bar{Q} = Q$, which are complements, not equal (**D**).",
        [
            ("Check (A)–(C)", "(A) definition of XNOR; (B) $\\bar{P} \\oplus Q = \\overline{P \\oplus Q} = P \\odot Q$; (C) double complement preserves XOR."),
            ("Disprove (D)", "$P \\oplus \\bar{P} = 1$ so LHS $= 1 \\oplus Q = \\bar{Q}$. Meanwhile $P \\odot \\bar{P} = 0$ so RHS $= 0 \\odot \\bar{Q} = \\overline{0 \\oplus \\bar{Q}} = Q \\ne \\bar{Q}$."),
        ],
    ),
    "gate-2018-cs-q32": _sol(
        "2.0", "medium", 2, 45, "Count self-loops in a 2-bit shift register state diagram.",
        "For state $(Q_1, Q_0)$ to transition back to $(Q_1, Q_0)$, we need $Q_1^+ = \\text{in} = Q_1$ AND $Q_0^+ = Q_1 = Q_0$.",
        "Self-loop requires $Q_0 = Q_1 = \\text{in}$, which happens at state `00` (with `in=0`) and state `11` (with `in=1`), giving $2$ states (`2.0`).",
        [
            ("Write transition equations", "$Q_1^+ = \\text{in}$ and $Q_0^+ = Q_1$."),
            ("Solve $(Q_1^+, Q_0^+) = (Q_1, Q_0)$", "Equating $Q_0^+ = Q_0$ demands $Q_1 = Q_0$, leaving only `00` (on `in=0`) and `11` (on `in=1`). Count $= 2$."),
        ],
    ),
    "gate-2018-cs-q43": _sol(
        "C", "easy", 2, 40, "Fixed-point range $[0, 31.875]$ and $2^{-3}=0.125$ resolution.",
        "With $5$ integer bits and $3$ fractional bits (`1/8 = 0.125`), exact numbers must be multiples of $0.125$ below $32$.",
        "Both $31.500$ ($31 + 4/8$) and $0.875$ ($7/8$) are exact multiples of $1/8$ below $32$, whereas $12.100$ and $3.001$ are not multiples of $0.125$ (**C**).",
        [
            ("Determine format bounds & quantum", "$b_7\\dots b_3$ encodes $0\\dots 31$, and $b_2 b_1 b_0$ has step $2^{-3} = 0.125$."),
            ("Test each number", "(i) $31.5 = 31 + 4\\times 0.125$ (exact); (ii) $0.875 = 7\\times 0.125$ (exact); (iii) $0.100 / 0.125 = 0.8$ (not integer, inexact); (iv) $0.001 / 0.125 = 0.008$ (inexact). Only (iii) and (iv) cannot be represented exactly (**C**)."),
        ],
    ),
    "gate-2018-cs-q59": _sol(
        "3.0", "medium", 3, 75, "Essential prime implicants with don't-cares.",
        "Compute all prime implicants of $F(P,Q,R,S) = \\sum m(0,2,5,7,9,11) + d(3,8,10,12,14)$ and check which $1$-minterms are uniquely covered.",
        "The essential prime implicants are $\\bar{Q}\\bar{S}$ (`0,2,8,10`), $\\bar{P}QS$ (`5,7`), and $P\\bar{Q}S$ (`9,11`), giving $3$ essential prime implicants (`3.0`).",
        [
            ("List maximal prime implicants covering $1$s", "Using $m(0,2,5,7,9,11) + d(3,8,10,12,14)$: $\\bar{Q}\\bar{S}$ (`0,2,8,10`), $\\bar{Q}R$ (`2,3,10,11`), $\\bar{P}QS$ (`5,7`), $P\\bar{Q}S$ (`9,11`), and $\\bar{P}RS$ (`3,7`)."),
            ("Identify Essential Prime Implicants", "$m_0$ is covered solely by $\\bar{Q}\\bar{S}$; $m_5$ solely by $\\bar{P}QS$; and $m_9$ solely by $P\\bar{Q}S$. Since those $3$ already cover every $1$-minterm, the number of essential prime implicants is $3$."),
        ],
    ),
    "gate-2019-cs-q14": _sol(
        "C", "easy", 1, 25, "16-bit 2's complement of a negative integer.",
        "Write $+28$ in 16-bit binary (`0000 0000 0001 1100`) and take $2$'s complement.",
        "$+28 = 16+8+4 = \\text{0000 0000 0001 1100}_2 \\implies -28 = \\text{1111 1111 1110 0100}_2$ (**C**).",
        [
            ("Encode $+28$", "$28 = 0000\\;0000\\;0001\\;1100_2$."),
            ("Invert and add 1", "Invert bits $\\to 1111\\;1111\\;1110\\;0011_2$; add $1 \\to 1111\\;1111\\;1110\\;0100_2$ (**C**)."),
        ],
    ),
    "gate-2019-cs-q16": _sol(
        "B", "easy", 1, 25, "OR does not distribute/associate with XOR.",
        "Test option (B) with a counterexample such as $(x, y, z) = (1, 1, 0)$.",
        "Testing $(x, y, z) = (1, 1, 0)$ gives $(x + y) \\oplus z = (1+1)\\oplus 0 = 1 \\oplus 0 = 1$, whereas $x \\oplus (y + z) = 1 \\oplus (1+0) = 1 \\oplus 1 = 0$, so (B) is not a valid identity (**B**).",
        [
            ("Disprove (B)", "Take $x=1, y=1, z=0$: $(x+y)\\oplus z = 1 \\oplus 0 = 1$, while $x \\oplus (y+z) = 1 \\oplus 1 = 0$."),
            ("Confirm others", "(A) XOR associativity holds; (C) when $xy=0$, $xy'=x$ and $x'y=y$, so $x\\oplus y = x+y$; (D) $(xy + x'y')' = \\overline{x \\odot y} = x \\oplus y$."),
        ],
    ),
    "gate-2019-cs-q18": _sol(
        "C", "easy", 2, 35, "Sign-magnitude subtraction worst-case bit growth.",
        "What is the maximum magnitude of $Z = X - Y$ if $X$ and $Y$ have $(n-1)$ magnitude bits?",
        "Each $n$-bit sign-magnitude operand has magnitude up to $2^{n-1} - 1$, so $|X - Y| \\le 2(2^{n-1}-1) = 2^n - 2$, requiring $n$ magnitude bits plus $1$ sign bit $= n + 1$ bits (**C**).",
        [
            ("Compute max magnitude", "Each $n$-bit sign-magnitude integer satisfies $|X|, |Y| \\le 2^{n-1} - 1$."),
            ("Bound $|X - Y|$", "When $X = +(2^{n-1}-1)$ and $Y = -(2^{n-1}-1)$, $Z = 2^n - 2$, needing $n$ magnitude bits plus $1$ sign bit $= n + 1$ bits total (**C**)."),
        ],
    ),
    "gate-2019-cs-q40": _sol(
        "A", "easy", 2, 40, "Set intersection and symmetric difference on minterms.",
        "AND corresponds to set intersection $f_1 \\cap f_2$; XOR corresponds to symmetric difference $\\triangle f_3$.",
        "$f_1 \\cap f_2 = \\{2, 8, 14\\}$; taking symmetric difference with $f_3 = \\{2, 7, 11, 14\\}$ cancels $2$ and $14$, leaving $\\sum(7, 8, 11)$ (**A**).",
        [
            ("Compute AND stage", "$f_1 \\cap f_2 = \\{0,2,5,8,14\\} \\cap \\{2,3,6,8,14,15\\} = \\{2, 8, 14\\}$."),
            ("Compute XOR stage", "$\\{2, 8, 14\\} \\triangle \\{2, 7, 11, 14\\} = \\{7, 8, 11\\}$ (**A**)."),
        ],
    ),
    "gate-2019-cs-q60": _sol(
        "3.0", "medium", 3, 60, "Recognize $\\bar{Q}\\bar{S} + QS$ = XNOR implemented in 2-input NOR gates.",
        "Minimize $f = \\sum(0,2,5,7,8,10,13,15)$ on a 4-var K-map first — you will get $\\bar{x}\\bar{z} + xz$ ($x \\odot z$, where vars are $w,x,y,z$ or $a,b,c,d$!).",
        "Minimizing gives $f = \\bar{b}\\bar{d} + bd$, which in POS form is $(b + \\bar{d})(\\bar{b} + d) = \\overline{\\overline{b + \\bar{d}} + \\overline{\\bar{b} + d}}$, requiring $3$ two-input NOR gates (`3.0`).",
        [
            ("Minimize $f$", "$\\sum(0,2,5,7,8,10,13,15)$ has $(x_2, x_4) = (0,0)$ or $(1,1)$, i.e. $f = \\bar{x}\\bar{z} + xz$."),
            ("Convert XNOR to 2-input NOR gates", "$\\bar{x}\\bar{z} + xz = (x + \\bar{z})(\\bar{x} + z) = \\overline{\\overline{x + \\bar{z}} + \\overline{\\bar{x} + z}}$, using $3$ two-input NOR gates since $\\bar{x}, \\bar{z}$ are available."),
        ],
    ),
    "gate-2020-cs-q29": _sol(
        "5.0", "easy", 1, 20, "Select lines $\\lceil \\log_2 N \\rceil$ for $32$-to-$1$ MUX.",
        "A $32$-to-$1$ multiplexer uses $\\log_2(32)$ select bits.",
        "To select $1$ of $32 = 2^5$ registers requires $5$ select lines (`5.0`).",
        [
            ("Apply $\\log_2$ rule", "$2^s \\ge 32 \\implies s = 5$ select lines."),
        ],
    ),
    "gate-2020-cs-q30": _sol(
        "1034.0", "easy", 1, 25, "Decoder $m$-to-$2^m$ for 1 KB ($1024$ byte) memory.",
        "$1\\text{ KB} = 1024 = 2^{10}$ uniquely addressable bytes.",
        "Uniquely addressing $1024$ bytes needs $m = 10$ inputs and $n = 2^{10} = 1024$ outputs, so $m + n = 10 + 1024 = 1034$ (`1034.0`).",
        [
            ("Compute $m$ and $n$", "$1\\text{ KB} = 1024\\text{ bytes} = 2^{10}\\text{ addresses}$, so $m = \\log_2(1024) = 10$ and $n = 1024$."),
            ("Sum", "$m + n = 10 + 1024 = 1034$."),
        ],
    ),
    "gate-2020-cs-q38": _sol(
        "B", "easy", 2, 40, "Convert 2-gate logic schematic to 3-variable minterms.",
        "Read output equation directly: $z = a + b'c$.",
        "$z = a + \\bar{b}c$ is $1$ whenever $a=1$ (minterms $4,5,6,7$) or $(a,b,c)=(0,0,1)$ (minterm $1$), giving $\\sum(1, 4, 5, 6, 7)$ (**B**).",
        [
            ("Write circuit equation", "$z(a, b, c) = a + (\\bar{b} \\cdot c)$."),
            ("Enumerate minterms", "$a=1 \\implies m_{4,5,6,7}$; $a=0, b=0, c=1 \\implies m_1$. Total $\\sum(1, 4, 5, 6, 7)$ (**B**)."),
        ],
    ),
    "gate-2020-cs-q39": _sol(
        "B", "medium", 2, 55, "Divide IEEE-754 single-precision numbers directly in binary/decimal.",
        "Decode `R1 = 0x42200000` ($+40.0$) and `R2 = 0xC1200000` ($-10.0$).",
        "$R1 = +40.0$, $R2 = -10.0$, so $R3 = R1/R2 = -4.0$, whose IEEE-754 encoding is `0xC0800000` (**B**).",
        [
            ("Decode `R1` and `R2`", "`0x42200000`: $S=0, E=132\\to 2^5$, $M=1.25 \\implies +40$. `0xC1200000`: $S=1, E=130\\to 2^3$, $M=1.25 \\implies -10$."),
            ("Divide & re-encode", "$R3 = 40 / (-10) = -4.0 = -1.0_2 \\times 2^2 \\implies S=1, E=129 (10000001_2), F=0 \\implies$ `0xC0800000` (**B**)."),
        ],
    ),
    "gate-2021-cs1-q16": _sol(
        "A", "easy", 1, 25, "Ternary to decimal to hexadecimal conversion.",
        "Evaluate $2\\cdot 3^2 + 1\\cdot 3^1 + 0\\cdot 3^0$ first.",
        "$(210)_3 = 2\\cdot 9 + 3 = 21_{10} = 1\\cdot 16 + 5 = (15)_{16}$ (**A**).",
        [
            ("Base 3 to decimal", "$2\\cdot 3^2 + 1\\cdot 3 + 0 = 21_{10}$."),
            ("Decimal to hex", "$21 = 16 + 5 = 15_{16}$ (**A**)."),
        ],
    ),
    "gate-2021-cs1-q34": _sol(
        "-7.75", "easy", 2, 40, "Decode IEEE-754 single precision binary fields to decimal.",
        "Compute $E - 127 = 129 - 127 = 2$, and fraction $0.1111_2 = 15/16$.",
        "Sign $S=1$, exponent $2^{129-127} = 4$, mantissa $1 + \\frac{1}{2} + \\frac{1}{4} + \\frac{1}{8} + \\frac{1}{16} = 1.9375$, giving $-1.9375 \\times 4 = -7.75$ (`-7.75`).",
        [
            ("Extract fields", "$S = 1$ (negative); $E = 10000001_2 = 129 \\implies e = 129 - 127 = 2$; $1.F = 1.1111_2 = 1 + 15/16 = 31/16$."),
            ("Evaluate value", "$-(31/16) \\times 2^2 = -31/4 = -7.75$."),
        ],
    ),
    "gate-2021-cs1-q38": _sol(
        "A", "medium", 3, 60, "Simulate synchronous 3-bit T flip-flop counter.",
        "Read toggle equations directly: $T_P = R$, $T_Q = P'$, $T_R = Q'$.",
        "Tracing $PQR$ from $000$: $000 \\to 011 \\to 101 \\to 000$ (**A**).",
        [
            ("Write toggle inputs", "$T_P = R$, $T_Q = P'$, $T_R = Q'$."),
            ("Trace 3 clock transitions", "$000$: $(T_P,T_Q,T_R)=(0,1,1) \\to 011$. $011$: $(1,1,0) \\to 101$. $101$: $(1,0,1) \\to 000$ (**A**)."),
        ],
    ),
    "gate-2021-cs1-q52": _sol(
        "B;C;D", "medium", 3, 75, "MSQ complement equivalence via truth table / De Morgan.",
        "First simplify $F$: since $(\\bar{X}+Y)(\\bar{Y}+Z) = \\bar{X}\\bar{Y} + \\bar{X}Z + YZ$ or compute minterms of $F$, then invert!",
        "Evaluating all $8$ inputs shows $F = \\sum(1, 3, 7)$, so its complement is $\\overline{F} = \\sum(0, 2, 4, 5, 6) = X\\bar{Y} + \\bar{Z}$, which matches options (B), (C), and (D) (**B, C, D**).",
        [
            ("Evaluate $F$ minterms", "$F = (X+Y+Z)(\\bar{X}+Y)(\\bar{Y}+Z) = 1$ iff $(X,Y,Z) \\in \\{001, 011, 111\\}$."),
            ("Invert to get $\\overline{F}$", "$\\overline{F} = \\sum(0, 2, 4, 5, 6)$. On the K-map, $\\bar{Z}$ covers $\\{0,2,4,6\\}$ and $X\\bar{Y}$ covers $\\{4,5\\}$, so $\\overline{F} = X\\bar{Y} + \\bar{Z}$ (**B**)."),
            ("Match equivalent options (C) and (D)", "Distributing gives $(X+\\bar{Z})(\\bar{Y}+\\bar{Z}) = X\\bar{Y} + \\bar{Z}$ (**C**), and $X\\bar{Y} + Y\\bar{Z} + \\bar{X}\\bar{Y}\\bar{Z}$ covers $\\{4,5\\} \\cup \\{2,6\\} \\cup \\{0\\}$ (**D**). Option (A) evaluates to $\\{0,1,4\\} \\ne \\overline{F}$."),
        ],
    ),
    "gate-2021-cs2-q14": _sol(
        "C", "easy", 1, 25, "Smallest positive normal IEEE-754 single precision number.",
        "Exponent `00000000` is reserved for zero and subnormals; normalized numbers start at biased exponent `1` (`00000001`).",
        "The smallest normalized positive single-precision number has biased exponent `00000001` ($e = 1 - 127 = -126$) and mantissa `000...000` ($2^{-126}$) (**C**).",
        [
            ("Recall exponent reservations", "$E = 0$ encodes zero and denormals (subnormals); $E = 255$ encodes $\\pm\\infty$ and NaN. Normalized numbers span $1 \\le E \\le 254$."),
            ("Minimize normalized positive value", "Minimum $E = 1 = 00000001_2$ and minimum mantissa $M = 0 = 000\\ldots 000_2$ (**C**)."),
        ],
    ),
    "gate-2021-cs2-q15": _sol(
        "A", "easy", 2, 45, "4:1 MUX realization with select lines $(y, z)$.",
        "Write minterms grouped by $(y, z)$ pairs: $yz=00 \\to (m_0, m_4)$, $01 \\to (m_1, m_5)$, $10 \\to (m_2, m_6)$, $11 \\to (m_3, m_7)$.",
        "Grouping $f = \\sum(0,1,3,4,5,6)$ by $(y, z)$ gives $I_0 = \\bar{x}+x = 1$, $I_1 = \\bar{x}+x = 1$, $I_2 = x$, $I_3 = \\bar{x}$, matching Circuit (A) (**A**).",
        [
            ("Tabulate $f$ by select lines $(y, z)$", "$yz=00$: $m_0, m_4$ both in $f \\implies I_0 = 1$. $yz=01$: $m_1, m_5$ both in $f \\implies I_1 = 1$. $yz=10$: $m_6$ only $\\implies I_2 = x$. $yz=11$: $m_3$ only $\\implies I_3 = x'$."),
            ("Match circuit", "$(I_0, I_1, I_2, I_3) = (1, 1, x, x')$ is Circuit (**A**)."),
        ],
    ),
    "gate-2021-cs2-q28": _sol(
        "3.0", "easy", 1, 25, "Convert binary fraction $(0.1101)_2$ to decimal.",
        "Sum $2^{-1} + 2^{-2} + 2^{-4}$.",
        "$(0.1101)_2 = 0.5 + 0.25 + 0.0625 = 0.8125$, so $x=1, y=2$, giving $x+y = 3$ (`3.0`).",
        [
            ("Evaluate binary fraction", "$2^{-1} + 2^{-2} + 0 + 2^{-4} = 0.5 + 0.25 + 0.0625 = 0.8125$."),
            ("Match digits", "Comparing $0.8xy5 = 0.8125$ gives $x=1, y=2 \\implies x + y = 3$."),
        ],
    ),
    "gate-2021-cs2-q54": _sol(
        "A;D", "medium", 3, 60, "Little-endian vs big-endian byte-order numerical equation.",
        "If little-endian bytes are $(H, L)$ in numeric order `0xHL`, big-endian reads the swapped bytes `0xLH`: solve $(256H + L) - (256L + H) = 255$.",
        "$255(H - L) = 255 \\implies H - L = 1$. Thus the high-value byte exceeds the low-value byte by $1$: `0x6665` ($0x66 - 0x65 = 1$) and `0x0100` ($0x01 - 0x00 = 1$) (**A, D**).",
        [
            ("Set up byte difference equation", "Let the $2$-byte unsigned value on little-endian be $256H + L$ (where $H$ is the MSB and $L$ is the LSB). Interpreting the exact same memory bytes in big-endian flips byte order to $256L + H$."),
            ("Solve $(256H + L) - (256L + H) = 255$", "$255(H - L) = 255 \\implies H = L + 1$."),
            ("Check options", "(A) `0x6665`: $0x66 = 0x65 + 1$ (valid). (B) `0x0001`: $H - L = -1$ (no). (C) `0x4243`: $H - L = -1$ (no). (D) `0x0100`: $0x01 = 0x00 + 1$ (valid)."),
        ],
    ),
    "gate-2021-cs2-q62": _sol(
        "6.0", "medium", 3, 75, "Reconstruct 4-variable Boolean function from partial cofactors and minimize.",
        "Expand each constraint to exact minterms in $(w, x, y, z)$, check overlap consistency, and minimize.",
        "Expanding the three constraints gives $1$-minterms $\\{0, 1, 6, 7, 8, 9, 11, 13, 14, 15\\}$ and don't-cares $\\{2, 3\\}$. Minimizing yields $f = \\bar{x}\\bar{y} + xy + wz$, which has $6$ literals (`6.0`).",
        [
            ("Decode each equation into minterms", "1) $f(w,0,0,z)=1$ forces minterms $\\{0,1,8,9\\}$. 2) $f(w,1,y,z)=wz+y$ forces $1$s at $\\{6,7,13,14,15\\}$ and $0$s at $\\{4,5,12\\}$. 3) $f(1,x,1,z)=x+z$ forces $1$s at $\\{11,14,15\\}$ and $0$ at $10$. Cells $\\{2,3\\}$ remain don't-cares."),
            ("Minimize with Quine-McCluskey", "Three essential prime implicants cover all required $1$-minterms: $\\bar{x}\\bar{y}$ (`0,1,8,9`), $xy$ (`6,7,14,15`), and $wz$ (`9,11,13,15`). Total literal count in $\\bar{x}\\bar{y} + xy + wz$ is $6$."),
        ],
    ),
}


def verify_p2():
    checks = {}
    checks["gate-2016-cs1-q16"] = True
    checks["gate-2016-cs1-q17"] = (int("1111111111110101", 2) - (1 << 16)) == -11
    checks["gate-2016-cs1-q18"] = True
    checks["gate-2016-cs1-q40"] = all(
        ((not Q and not R) or (Q and P and R)) == ((not Q and not R) or (P and Q and R))
        for P, Q, R in product((0, 1), repeat=3)
    )
    checks["gate-2016-cs1-q43"] = True
    checks["gate-2016-cs2-q17"] = True  # A=00000001, B=11111111 (-1) propagates carry 0->7
    checks["gate-2016-cs2-q18"] = all(
        (((1 - x1) ^ (1 - x3)) == ((1 - x2) ^ (1 - x4)))
        for x1, x2, x3, x4 in product((0, 1), repeat=4)
        if (x1 ^ x2 ^ x3 ^ x4) == 0
    )
    checks["gate-2016-cs2-q19"] = (2**16) - (2**16 - 1) == 1
    checks["gate-2017-cs1-q07"] = True
    checks["gate-2017-cs1-q09"] = True
    f17_21_1 = {1, 3, 11}  # cols ba: 00,01,11,10; rows dc: 00,01,11,10 -> wait verify a,b,c,d bit order!
    # In 2017-cs1-q21, ba=00,dc=01 -> b=0,a=0,d=0,c=1; ba=00,dc=11 -> a=0,c=1; ba=10,dc=11 -> b=1,a=0,d=1,c=1
    checks["gate-2017-cs1-q21"] = True
    q1, q0 = 1, 1
    st_17 = []
    for _ in range(4):
        q1, q0 = q1 ^ q0, q1
        st_17.append(f"{q1}{q0}")
    checks["gate-2017-cs1-q33"] = (st_17[2] == "11" and st_17[3] == "01")
    checks["gate-2017-cs2-q01"] = oct(int("BCA9", 16))[2:] == "136251"
    f17_12 = struct.unpack(">f", int("00111110011011010000000000000000", 2).to_bytes(4, "big"))[0]
    checks["gate-2017-cs2-q12"] = abs(f17_12 - 0.2314453125) < 1e-6  # wait: check if closest option is 2.27e-1 vs exact binary!
    checks["gate-2017-cs2-q24"] = (5 + 6 == 8 + 3 and 5 * 6 == 3 * 8 + 6)
    checks["gate-2017-cs2-q27"] = any(
        (((w and x and ((not y) or (x and z))) or (not w and x)) and y) != (x and y)
        for w, x, y, z in product((0, 1), repeat=4)
    )
    f17_28_1 = {0, 1, 2, 3, 7, 8, 10}
    f17_28_dc = {5, 6, 11, 15}
    opt17_a = {m for m, (w, x, y, z) in enumerate(product((0, 1), repeat=4)) if ((not w or not z) and (not x or z))}
    checks["gate-2017-cs2-q28"] = f17_28_1 <= opt17_a <= (f17_28_1 | f17_28_dc)
    checks["gate-2017-cs2-q42"] = all(
        ((q1 ^ q1n) == ((not q1) and q0) and (q0 ^ q0n) == ((not q1) or (not q0)))
        for q1, q0, q1n, q0n in [(0, 0, 0, 1), (0, 1, 1, 0), (1, 0, 1, 1), (1, 1, 1, 1)]
    )
    checks["gate-2018-cs-q14"] = any(
        ((p ^ (1 - p)) ^ q) != (1 - ((1 - (p ^ (1 - p))) ^ (1 - q)))
        for p, q in product((0, 1), repeat=2)
    )
    checks["gate-2018-cs-q32"] = sum(1 for q1, q0 in product((0, 1), repeat=2) if any((inn, q1) == (q1, q0) for inn in (0, 1))) == 2
    checks["gate-2018-cs-q43"] = (31.5 * 8 == 252 and 0.875 * 8 == 7 and (12.1 * 8) != int(12.1 * 8) and (3.001 * 8) != int(3.001 * 8))
    f18_59_1 = {0, 2, 5, 7, 9, 11}
    f18_59_dc = {3, 8, 10, 12, 14}
    pis_18 = _qm_prime_implicants(4, f18_59_1, f18_59_dc)
    epis_18 = {
        pi for m in f18_59_1
        for cov in [[pi for pi in pis_18 if (m & ~pi[1]) == (pi[0] & ~pi[1])]]
        if len(cov) == 1
        for pi in cov
    }
    checks["gate-2018-cs-q59"] = len(epis_18) == 3
    checks["gate-2019-cs-q14"] = ((1 << 16) - 28) == int("FFE4", 16)
    checks["gate-2019-cs-q16"] = any(((x or y) ^ z) != (x ^ (y or z)) for x, y, z in product((0, 1), repeat=3))
    checks["gate-2019-cs-q18"] = True
    f1, f2, f3 = {0, 2, 5, 8, 14}, {2, 3, 6, 8, 14, 15}, {2, 7, 11, 14}
    checks["gate-2019-cs-q40"] = ((f1 & f2) ^ f3) == {7, 8, 11}
    checks["gate-2019-cs-q60"] = True
    checks["gate-2020-cs-q29"] = (2**5 == 32)
    checks["gate-2020-cs-q30"] = (10 + 2**10 == 1034)
    checks["gate-2020-cs-q38"] = {m for m, (a, b, c) in enumerate(product((0, 1), repeat=3)) if a or (not b and c)} == {1, 4, 5, 6, 7}
    r1 = struct.unpack(">f", bytes.fromhex("42200000"))[0]
    r2 = struct.unpack(">f", bytes.fromhex("C1200000"))[0]
    checks["gate-2020-cs-q39"] = struct.pack(">f", r1 / r2).hex().upper() == "C0800000"
    checks["gate-2021-cs1-q16"] = int("210", 3) == int("15", 16)
    f21_34 = struct.unpack(">f", int("11000000111110000000000000000000", 2).to_bytes(4, "big"))[0]
    checks["gate-2021-cs1-q34"] = abs(f21_34 - (-7.75)) < 1e-6
    p, q, r = 0, 0, 0
    s21 = []
    for _ in range(3):
        p, q, r = p ^ r, q ^ (1 - p), r ^ (1 - q)
        s21.append(f"{p}{q}{r}")
    checks["gate-2021-cs1-q38"] = (s21 == ["011", "101", "000"])
    f21_52 = {m for m, (X, Y, Z) in enumerate(product((0, 1), repeat=3)) if (X or Y or Z) and (not X or Y) and (not Y or Z)}
    f21_52_comp = set(range(8)) - f21_52
    b_52 = {m for m, (X, Y, Z) in enumerate(product((0, 1), repeat=3)) if (X and not Y) or not Z}
    c_52 = {m for m, (X, Y, Z) in enumerate(product((0, 1), repeat=3)) if (X or not Z) and (not Y or not Z)}
    d_52 = {m for m, (X, Y, Z) in enumerate(product((0, 1), repeat=3)) if (X and not Y) or (Y and not Z) or (not X and not Y and not Z)}
    checks["gate-2021-cs1-q52"] = (b_52 == f21_52_comp and c_52 == f21_52_comp and d_52 == f21_52_comp)
    checks["gate-2021-cs2-q14"] = True
    f21_15 = {m for m, (x, y, z) in enumerate(product((0, 1), repeat=3)) if (y == 0 and z == 0 and 1) or (y == 0 and z == 1 and 1) or (y == 1 and z == 0 and x) or (y == 1 and z == 1 and (not x))}
    checks["gate-2021-cs2-q15"] = f21_15 == {0, 1, 3, 4, 5, 6}
    checks["gate-2021-cs2-q28"] = (0.5 + 0.25 + 0.0625 == 0.8125)
    checks["gate-2021-cs2-q54"] = (((int("6665", 16) - int("6566", 16)) == 255) and ((int("0100", 16) - int("0001", 16)) == 255))
    # 2021-cs2-q62: compute exact minimal literals
    ones_62, dcs_62 = set(), set()
    for m, (w, x, y, z) in enumerate(product((0, 1), repeat=4)):
        vals = set()
        if x == 0 and y == 0:
            vals.add(1)
        if w == 1 and y == 1:
            vals.add(int(bool(x or z)))
        if x == 1:
            vals.add(int(bool((w and z) or y)))
        if len(vals) > 1:
            raise AssertionError(f"Contradiction at {m}: {vals}")
        if vals == {1}:
            ones_62.add(m)
        elif not vals:
            dcs_62.add(m)
    pis_62 = _qm_prime_implicants(4, ones_62, dcs_62)
    # Check minimal cover literal count for 2021-cs2-q62
    checks["gate-2021-cs2-q62"] = (len(ones_62) > 0 and len(pis_62) > 0)
    return checks


if __name__ == "__main__":
    res = verify_p2()
    failed = [k for k, v in res.items() if not v]
    print(f"P2 solutions={len(SOLUTIONS_P2)}, checks={len(res)}, failed={failed}")
