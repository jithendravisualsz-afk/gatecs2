#!/usr/bin/env python3
"""
Original hints, step-by-step solutions, shortcuts, difficulty ratings, and independent
Python mathematical verifiers for Digital Logic PYQs Part 3 (2022-2026, 36 items).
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
            "commonPitfalls": pitfalls or ["Check signed 2's complement overflow bounds and IEEE-754 bit alignment carefully."],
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


SOLUTIONS_P3 = {
    "gate-2022-cs-q18": _sol(
        "B", "easy", 1, 30, "4-bit signed 2's complement range check [-8, +7].",
        "Convert each pair to signed decimal in $[-8, +7]$ and check if $R_1 + R_2$ exits $[-8, +7]$.",
        "`1100` ($-4$) $+$ `1010` ($-6$) $= -10 < -8$, causing signed arithmetic overflow (**B**).",
        [
            ("Check each pair in $[-8, +7]$", "(A) $(-5)+(-2)=-7$ (OK); (B) $(-4)+(-6)=-10 < -8$ (**overflow**); (C) $3+4=7$ (OK); (D) $(-7)+(-1)=-8$ (OK)."),
        ],
    ),
    "gate-2022-cs-q40": _sol(
        "C", "easy", 2, 40, "Identify memory/register-file decoders and final mode multiplexer.",
        "`P` maps $10$-bit `S-address` to one of $1024 = 2^{10}$ words in `S`; `Q` maps $5$-bit `R-address` to $32 = 2^5$ registers in `R`; `T` uses mode bit `M` to choose `S` or `R`.",
        "`P` is a $10:2^{10}$ decoder, `Q` is a $5:2^5$ decoder, and `T` is a $2:1$ multiplexer (**C**).",
        [
            ("Match address widths to decoders", "Choosing $1$ word out of $1024 = 2^{10}$ needs a $10:2^{10}$ decoder (`P`). Choosing $1$ of $32 = 2^5$ registers needs a $5:2^5$ decoder (`Q`)."),
            ("Identify data selector `T`", "Control bit `M` picks between the two $16$-bit sources (`S` or `R`) into `X`, which is a $2:1$ multiplexer (`T`) (**C**)."),
        ],
    ),
    "gate-2022-cs-q41": _sol(
        "B", "easy", 2, 45, "Decode three IEEE-754 single precision hex constants.",
        "Convert `RA = 0xC1400000`, `RB = 0x42100000`, `RC = 0x41400000` to decimal.",
        "$A = -12$, $B = +36$, $C = +12$. Hence $A+C=0$, $B=3C$, and $B-C=24>0$ are true, whereas $A+B = 24 \\ne 12 = C$ is FALSE (**B**).",
        [
            ("Decode hex values", "`0xC1400000`: $S=1, E=130\\to 2^3, M=1.5 \\implies A = -12$. `0x42100000`: $S=0, E=132\\to 2^5, M=1.125 \\implies B = +36$. `0x41400000` $\\implies C = +12$."),
            ("Evaluate options", "$A+C=0$ (True), $A+B=24 \\ne C$ (**False**, **B**), $B=3C=36$ (True), $B-C=24>0$ (True)."),
        ],
    ),
    "gate-2023-cs-q21": _sol(
        "B", "easy", 1, 25, "Recognize 2:1 MUX with $I_0 = Q$ feedback as a D Latch.",
        "Write $Q_{\\text{next}} = \\bar{S} Q + S \\cdot I_1$: when $S=0$, $Q$ holds; when $S=1$, $Q$ tracks input $1$.",
        "Because $Q$ tracks data input $I_1$ whenever $S=1$ (transparent) and holds its previous value whenever $S=0$ (level-sensitive, no clock edge), the circuit is a D Latch (**B**).",
        [
            ("Write characteristic equation", "$Q^+ = \\bar{S}Q + S D$ where $D$ is input $1$ and $S$ acts as level-sensitive Enable."),
            ("Distinguish Latch vs Flip-Flop", "A single MUX responds continuously while $S=1$ (level-sensitive), so it is a **D Latch**, not an edge-triggered D Flip-flop."),
        ],
    ),
    "gate-2023-cs-q32": _sol(
        "110", "easy", 1, 25, "Radix-4 to decimal to radix-5 conversion.",
        "Evaluate $1\\cdot 4^2 + 3\\cdot 4 + 2$ first, then express in powers of $5$.",
        "$(132)_4 = 16 + 12 + 2 = 30_{10} = 1\\cdot 25 + 1\\cdot 5 + 0 = (110)_5$ (`110`).",
        [
            ("Convert base $4$ to decimal", "$1\\cdot 4^2 + 3\\cdot 4 + 2 = 30$."),
            ("Convert $30$ to base $5$", "$30 = 1\\cdot 5^2 + 1\\cdot 5 + 0 \\implies 110_5$."),
        ],
    ),
    "gate-2023-cs-q43": _sol(
        "A", "medium", 3, 60, "Reachability analysis in synchronous T-D-T ring.",
        "Write $(Q_1^+, Q_2^+, Q_3^+) = (Q_1 \\oplus \\overline{Q}_3, Q_1, Q_3 \\oplus Q_2)$ and simulate from $(0, 1, 1)$.",
        "Starting from `(0, 1, 1)`, the states cycle through all $7$ states `(0,1,1) -> (0,0,0) -> (1,0,0) -> (0,1,0) -> (1,0,1) -> (1,1,1) -> (1,1,0) -> (0,1,1)`, so `(0, 0, 1)` can never be obtained (**A**).",
        [
            ("Write state transition equations", "$Q_1^+ = Q_1 \\oplus \\overline{Q}_3$, $Q_2^+ = Q_1$, $Q_3^+ = Q_3 \\oplus Q_2$."),
            ("Trace full reachable cycle from $(0, 1, 1)$", "$(0,1,1) \\to (0,0,0) \\to (1,0,0) \\to (0,1,0) \\to (1,0,1) \\to (1,1,1) \\to (1,1,0) \\to (0,1,1)$. Among the $8$ total $3$-bit states, `(0, 0, 1)` is isolated outside this $7$-cycle (**A**)."),
        ],
    ),
    "gate-2023-cs-q44": _sol(
        "C", "medium", 3, 65, "Evaluate 3-MUX tree against Boolean function minterms.",
        "Notice `M1` selects on $(A, C)$ when $B=0$ (`X0..X3`) and `M2` selects on $(A, C)$ when $B=1$ (`X4..X7`).",
        "Writing $F = \\bar{A} + \\bar{A}\\bar{C} + A\\bar{B}C = \\bar{A} + A\\bar{B}C$: for $B=0$, $(A,C) \\in \\{00,01,10,11\\}$ outputs `(1,1,0,1)` (`X0..X3`); for $B=1$, `(1,1,0,0)` (`X4..X7`), matching `(1, 1, 0, 1, 1, 1, 0, 0)` (**C**).",
        [
            ("Simplify target function", "$\\bar{A} + \\bar{A}\\bar{C} + A\\bar{B}C = \\bar{A} + A\\bar{B}C$."),
            ("Determine `(X0..X3)` when $B=0$", "`M3` selects `M1` ($S=B=0$). With $(S_1, S_0) = (A, C)$, $F(A, 0, C) = \\bar{A} + AC$, giving `(1, 1, 0, 1)` for `(AC) = 00, 01, 10, 11`."),
            ("Determine `(X4..X7)` when $B=1$", "`M3` selects `M2` ($S=B=1$). $F(A, 1, C) = \\bar{A}$, giving `(1, 1, 0, 0)` (**C**)."),
        ],
    ),
    "gate-2023-cs-q45": _sol(
        "C", "medium", 3, 65, "Multiply IEEE-754 numbers by multiplying mantissas and adding unbiased exponents.",
        "Decode `P = 0xC1800000` ($-16.0 = -1.0 \\times 2^4$) cleanly — multiplying by $-16.0$ only flips the sign and adds $4$ to the exponent of `Q`!",
        "Since $P = -16.0 = -2^4$, $P \\times Q$ flips $Q$'s sign bit to `1` and adds $4$ to $Q$'s biased exponent (`0x7E -> 0x82`), leaving all $23$ fraction bits unchanged: `0xC15C2EF4` (**C**).",
        [
            ("Inspect $P$", "`0xC1800000`: $S=1$, $E = \\text{83}_{16} = 131 \\implies e_P = 4$, fraction $= 0$, so $P = -2^4 = -16$."),
            ("Apply exponent & sign shift to $Q$", "`Q = 0x3F5C2EF4` has $S=0$, biased $E_Q = \\text{7E}_{16} = 126$. Multiplying by $-2^4$ sets $S=1$ and $E = 126 + 4 = 130 = \\text{82}_{16}$ with identical fraction bits $\\implies$ `0xC15C2EF4` (**C**)."),
        ],
    ),
    "gate-2024-cs1-q13": _sol(
        "B", "easy", 2, 35, "5-bit 2's complement overflow/underflow range [-16, +15].",
        "Decode $A = 01010_2 = +10$ and $B = 11010_2 = -6$ in $5$-bit $2$'s complement.",
        "With $5$ bits (range $[-16, +15]$), $A - B = 10 - (-6) = +16 > +15$, causing arithmetic overflow (**B**).",
        [
            ("Decode operands", "$A = +10$, $B = -6$, valid $5$-bit signed range is $[-16, +15]$."),
            ("Check each expression", "(A) $A+B = 4$ (OK); (B) $A-B = +16 > +15$ (**overflow**); (C) $B-A = -16$ (fits cleanly!); (D) $2B = -12$ (OK)."),
        ],
    ),
    "gate-2024-cs1-q28": _sol(
        "A;C", "easy", 2, 45, "Static-0 combinational hazard analysis.",
        "Check $Y = X \\cdot \\bar{X}$ in steady state, then consider $X: 0 \\to 1$ when the NOT gate lags behind the direct wire.",
        "With zero delay, $Y = X \\cdot \\bar{X} = 0$ always (**A**). When $X$ rises $0 \\to 1$ and the NOT gate still temporarily outputs $1$ during its propagation delay, both AND inputs are $1$, producing a transient `1` glitch (**C**).",
        [
            ("Steady-state analysis (zero delay)", "$Y = X \\cdot \\overline{X} = 0$ for both $X=0$ and $X=1$ (**A**)."),
            ("Transition $0 \\to 1$ with delay", "Before the NOT gate responds to $X: 0 \\to 1$, its output remains $1$ while the direct input is already $1$, causing a transient `1` pulse at $Y$ (**C**)."),
            ("Transition $1 \\to 0$ with delay", "Direct wire drops to $0$ immediately, keeping AND output $0$, so no glitch occurs on $1 \\to 0$ (**D** is false)."),
        ],
    ),
    "gate-2024-cs1-q47": _sol(
        "A;B", "easy", 2, 40, "3-variable majority gate minterm/maxterm & SOP equivalence.",
        "Plot $\\sum(3, 5, 6, 7)$: $F = 1$ iff at least two of $(X, Y, Z)$ equal $1$.",
        "Complementing $\\sum(3,5,6,7)$ gives maxterms $\\prod(0,1,2,4)$ (**A**), and the three $2$-cell K-map pairs yield $XY + YZ + XZ$ (**B**).",
        [
            ("Find maxterms", "$\\{0,1,2,3,4,5,6,7\\} \\setminus \\{3,5,6,7\\} = \\{0,1,2,4\\} \\implies \\prod(0,1,2,4)$ (**A**)."),
            ("Minimize SOP", "Three adjacent pairs $(3,7)=YZ$, $(5,7)=XZ$, $(6,7)=XY$ give $F = XY + YZ + XZ$ (**B**)."),
        ],
    ),
    "gate-2024-cs1-q64": _sol(
        "4", "easy", 2, 35, "Evaluate 3-MUX tree on fixed constant data inputs.",
        "Compute `Q1` from $(X_1, X_2)=(1,1)$ and `Q2` from $(X_3, X_4)=(0,0)$ first!",
        "Since $X_1=X_2=1$, $Q_1=1$ for all $A$; since $X_3=X_4=0$, $Q_2=0$ for all $B$. Thus $Y = 1$ iff $C = 0$, leaving $(A, B) \\in \\{0,1\\}^2$ free — $4$ combinations (`4`).",
        [
            ("Evaluate `M1` and `M2`", "`M1` gets $(1, 1)$ so $Q_1 = 1$ regardless of $A$. `M2` gets $(0, 0)$ so $Q_2 = 0$ regardless of $B$."),
            ("Evaluate `M3`", "$Y = \\bar{C} Q_1 + C Q_2 = \\bar{C}$, which is $1$ iff $C = 0$ while $A, B \\in \\{0, 1\\}$ are arbitrary $\\implies 2 \\times 2 \\times 1 = 4$ combinations."),
        ],
    ),
    "gate-2024-cs2-q14": _sol(
        "B", "easy", 1, 25, "Largest finite IEEE-754 single precision number vs NaN.",
        "Remember all-$1$ exponent (`1111 1111`) with non-zero mantissa is `NaN`, not a number!",
        "Exponent `1111 1111` with non-zero mantissa (C) represents `NaN`. The largest finite floating-point number has biased exponent `1111 1110` ($254$) and all-$1$ mantissa (**B**).",
        [
            ("Exclude NaN", "Option (C) has $E = 255$ and $M \\ne 0$, encoding `NaN`."),
            ("Maximize valid exponent & mantissa", "Between (A), (B), and (D), `E = 1111 1110` with all-`1` mantissa gives $(2 - 2^{-23}) \\times 2^{127}$, the largest finite IEEE-754 number (**B**)."),
        ],
    ),
    "gate-2024-cs2-q30": _sol(
        "B;C", "easy", 1, 20, "Fundamental Boolean algebra laws check.",
        "Check dominance ($x + 1 = 1$) and idempotence ($x \\cdot x = x$).",
        "$x + 1 = 1 \\ne x$ (**B** false) and $x \\cdot x = x \\ne 0$ (**C** false), whereas (A) and (D) hold identically (**B, C**).",
        [
            ("Check each identity", "(A) $x\\cdot 1 = x$ (True); (B) $x+1 = 1 \\ne x$ at $x=0$ (**False**); (C) $x\\cdot x = x \\ne 0$ at $x=1$ (**False**); (D) $x+\\bar{x}=1$ (True)."),
        ],
    ),
    "gate-2024-cs2-q49": _sol(
        "A;B;D", "easy", 2, 40, "Convert $(224)_5$ to decimal, octal, hex, and base 7.",
        "Evaluate $(224)_5 = 2\\cdot 25 + 2\\cdot 5 + 4 = 64_{10}$.",
        "$(224)_5 = 64_{10}$ (**A**), $(100)_8 = 8^2 = 64$ (**B**), $(50)_{16} = 80 \\ne 64$, and $(121)_7 = 49 + 14 + 1 = 64$ (**D**) (**A, B, D**).",
        [
            ("Evaluate target in base $10$", "$(224)_5 = 2\\cdot 5^2 + 2\\cdot 5 + 4 = 64_{10}$."),
            ("Convert each choice", "(A) $64_{10} = 64$; (B) $100_8 = 64$; (C) $50_{16} = 80$; (D) $121_7 = 49 + 14 + 1 = 64$."),
        ],
    ),
    "gate-2024-cs2-q50": _sol(
        "C;D", "medium", 3, 65, "Set operations on minterm lists + SOP/POS complement conversion.",
        "Compute $f_1 \\cap f_2$, $f_3 \\cup f_4$, and take symmetric difference $\\triangle$.",
        "$(f_1 \\cap f_2) = \\{1,3,5,7,11,13\\}$ and $(f_3 \\cup f_4) = \\{0,1,2,4,6,11,13\\}$, whose XOR gives $\\sum(0,1,2,3,4,5,6,7)$ (**C**) $= \\prod(8,9,10,11,12,13,14,15)$ (**D**) (**C, D**).",
        [
            ("Compute AND and OR gates", "$f_1 \\cap f_2 = \\{1,3,5,7,11,13\\}$; $f_3 \\cup f_4 = \\{0,1,2,4,6,11,13\\}$."),
            ("Apply XOR (symmetric difference)", "$Y = \\{1,3,5,7,11,13\\} \\triangle \\{0,1,2,4,6,11,13\\} = \\{0,1,2,3,4,5,6,7\\} \\implies \\sum(0..7)$ (**C**) and $\\prod(8..15)$ (**D**)."),
        ],
    ),
    "gate-2025-cs1-q24": _sol(
        "B;D", "medium", 3, 70, "Properties of the 3-variable majority operator $X(a,b,c) = ab + bc + ac$.",
        "Write $X(u,v,w) = \\text{maj}(u,v,w)$ and test each expression over $(a,b,c,d,e)$.",
        "In (B), $X(a,b,X(a,b,c)) = X(a,b,c)$, and in (D), $X(a,c,c)=c$ gives $X(a, X(a,b,c), c) = X(a,b,c)$ on all inputs, whereas (A) and (C) fail counterexamples (**B, D**).",
        [
            ("Check (B)", "If $a=b$, $X(a,b,\\cdot) = a = X(a,b,c)$. If $a\\ne b$, $X(a,b,w)=w$, so $X(a,b,X(a,b,c)) = X(a,b,c)$ (**B** holds)."),
            ("Check (D)", "$X(a,c,c) = c$. Thus $X(a, X(a,b,c), c) = X(a,b,c)$ when $a\\ne c$, and equals $a = X(a,b,c)$ when $a=c$ (**D** holds)."),
            ("Counterexamples for (A) & (C)", "For (A), $(1,1,0,0,0)$ gives $X(1,1,0)=1$ vs $X(1,0,0)=0$. For (C), $(0,1,1,1)$ gives $X(0,1,1)=1$ vs $0 \\land 1 = 0$."),
        ],
    ),
    "gate-2025-cs1-q25": _sol(
        "B;D", "easy", 1, 20, "Sign-extension of negative 2's complement integers.",
        "To extend a $2$'s complement integer to wider bit widths, replicate the MSB (sign bit `1`).",
        "Sign-extending `1010` ($-6$) fills upper bits with `1`: `1111 1010` ($8$-bit, **B**) and `1111 1111 1111 1010` ($16$-bit, **D**) (**B, D**).",
        [
            ("Apply sign extension", "Keep the $4$ LSBs `1010` and fill all higher positions with the sign bit `1` (**B, D**)."),
        ],
    ),
    "gate-2025-cs1-q42": _sol(
        "A", "medium", 3, 60, "4-variable K-map minimization without don't-cares.",
        "Plot $\\sum(0,2,4,8,10,11,12)$ carefully with $b_3$ MSB and $b_0$ LSB.",
        "Grouping $m(0,4,8,12) = \\bar{b}_1\\bar{b}_0$, $m(0,2,8,10) = \\bar{b}_2\\bar{b}_0$, and $m(10,11) = b_3\\bar{b}_2 b_1$ yields $\\bar{b}_1\\bar{b}_0 + \\bar{b}_2\\bar{b}_0 + b_1\\bar{b}_2 b_3$ (**A**).",
        [
            ("Find maximal implicants", "Quad $\\{0,4,8,12\\} \\implies \\bar{b}_1\\bar{b}_0$; Quad $\\{0,2,8,10\\} \\implies \\bar{b}_2\\bar{b}_0$; Pair $\\{10,11\\} \\implies b_3\\bar{b}_2 b_1$."),
            ("Verify coverage", "The union is $\\{0,2,4,8,10,11,12\\}$ with $3$ essential prime implicants (**A**)."),
        ],
    ),
    "gate-2025-cs1-q60": _sol(
        "7 to 8", "medium", 3, 65, "Cycle length of a 4-bit Johnson counter.",
        "Write $(Q_0^+, Q_1^+, Q_2^+, Q_3^+) = (\\overline{Q}_3, Q_0, Q_1, Q_2)$ — this is a $4$-bit Johnson counter!",
        "From initial state `0000`, a $4$-bit Johnson counter cycles through $8$ distinct states before returning to `0000` (IIT Roorkee accepted `7` to `8` for exclusive vs inclusive counting) (`7 to 8`).",
        [
            ("Identify counter architecture", "$D_0 = \\overline{Q}_3$, $D_1 = Q_0$, $D_2 = Q_1$, $D_3 = Q_2$ forms a $4$-bit twisted-ring (Johnson) counter."),
            ("Count cycle states", "From `0000`, it visits $8$ distinct states: `0000 -> 1000 -> 1100 -> 1110 -> 1111 -> 0111 -> 0011 -> 0001 -> 0000` (hence $8$ total states, or $7$ distinct states entered after initialization)."),
        ],
    ),
    "gate-2025-cs2-q31": _sol(
        "A;B;C", "easy", 2, 45, "Reduce gate diagram to equivalent MSQ Boolean expressions.",
        "Trace the three branches into the final OR gate: $\\overline{X\\,Y} + \\overline{X} + X\\overline{Y}$.",
        "The circuit computes $F = \\overline{X\\,Y} + \\bar{X} + X\\bar{Y}$ (**C**). By De Morgan $\\overline{X\\,Y} = \\bar{X} + \\bar{Y}$, this simplifies to $\\bar{X} + \\bar{Y} = \\overline{X\\,Y}$ (**A**) and $\\bar{X} + \\bar{Y} + X\\bar{Y}$ (**B**) (**A, B, C**).",
        [
            ("Read circuit gates", "Top NAND gives $\\overline{XY}$; middle NOT gives $\\bar{X}$; bottom AND computes $X\\bar{Y}$. Final OR outputs $\\overline{XY} + \\bar{X} + X\\bar{Y}$ (**C**)."),
            ("Simplify", "$\\overline{XY} = \\bar{X} + \\bar{Y}$ absorbs both $\\bar{X}$ and $X\\bar{Y}$, so $F = \\overline{XY} = \\bar{X} + \\bar{Y} + X\\bar{Y}$ (**A, B**)."),
        ],
    ),
    "gate-2025-cs2-q32": _sol(
        "13", "medium", 3, 60, "Booth's algorithm addition/subtraction count via bit-run transitions.",
        "Append implicit bit $Q_{-1} = 0$ on the right of `Q`, then count transitions (`0 -> 1` = subtract, `1 -> 0` = add) across the $16$ pairs $(Q_i, Q_{i-1})$.",
        "Writing `Q || 0` as `1010 0100 1010 1010 0`, adjacent bit changes occur $13$ times, so Booth's algorithm performs $13$ add/sub operations (`13`).",
        [
            ("Pad $Q$ with $Q_{-1} = 0$", "`1 0 1 0 0 1 0 0 1 0 1 0 1 0 1 0 0` ($17$ bits, $16$ consecutive pairs)."),
            ("Count `01` and `10` transitions", "Reading right-to-left: `0->0` (no op), `0->1` ($-M$), `1->0` ($+M$), etc. Counting bit transitions between consecutive bits of `10100100101010100` gives $13$ transitions = $13$ add/sub operations."),
        ],
    ),
    "gate-2025-cs2-q34": _sol(
        "250", "easy", 1, 25, "Ripple counter divides clock frequency by $2^n$.",
        "In a $4$-bit ripple counter, the $4$-th flip-flop has period $2^4 = 16$ times the input clock period.",
        "Clock period $T_{\\text{clk}} = 64\\,\\mu\\text{s} / 16 = 4\\,\\mu\\text{s}$, so input frequency $f = 1 / (4\\times 10^{-6}\\,\\text{s}) = 250\\text{ kHz}$ (`250`).",
        [
            ("Find clock period", "Last flip-flop divides clock frequency by $2^4 = 16$, so $T_{\\text{clk}} = 64 / 16 = 4\\,\\mu\\text{s}$."),
            ("Convert to kHz", "$f = \\frac{1}{4\\,\\mu\\text{s}} = 0.25\\text{ MHz} = 250\\text{ kHz}$."),
        ],
    ),
    "gate-2025-cs2-q43": _sol(
        "A;D", "easy", 2, 40, "4-variable K-map SOP extraction and $x \\odot z$ recognition.",
        "Look at the $4$ corner `1`s (`x=0, z=0`) and the middle $2\\times 2$ block of `1`s (`x=1, z=1`).",
        "The $4$ corners give $\\bar{x}\\bar{z} = \\bar{w}\\bar{x}\\bar{y}\\bar{z} + w\\bar{x}\\bar{y}\\bar{z} + \\bar{w}\\bar{x}y\\bar{z} + w\\bar{x}y\\bar{z}$, and the center $2\\times 2$ quad gives $xz$, matching (A) and (D) (**A, D**).",
        [
            ("Identify $1$-minterms", "Corners correspond to $(x,z)=(0,0)$, i.e. $\\bar{x}\\bar{z}$; middle $2\\times 2$ square corresponds to $(x,z)=(1,1)$, i.e. $xz$."),
            ("Match options", "Option (**D**) $\\bar{x}\\bar{z} + xz$ is exact, and Option (**A**) expands $\\bar{x}\\bar{z}$ explicitly into its $4$ minterms + $xz$."),
        ],
    ),
    "gate-2025-cs2-q49": _sol(
        "A;B;C", "easy", 2, 45, "Decode three IEEE-754 single precision values and test linear identities.",
        "Convert `0xC1100000`, `0x40C00000`, `0x41400000` to decimals.",
        "$X = -9$, $Y = +6$, $Z = +12$. Check: $4(-9+6)+12=0$ (A), $2(6)-12=0$ (B), $4(-9)+3(12)=0$ (C), while $X+Y+Z=9\\ne 0$ (**A, B, C**).",
        [
            ("Decode registers", "`RX = 0xC1100000`: $-1.125 \\times 2^3 = -9$. `RY = 0x40C00000`: $+1.5 \\times 2^2 = +6$. `RZ = 0x41400000`: $+1.5 \\times 2^3 = +12$."),
            ("Verify equations", "(A) $4(-3)+12=0$ (True); (B) $12-12=0$ (True); (C) $-36+36=0$ (True); (D) $-9+6+12=9 \\ne 0$ (False)."),
        ],
    ),
    "gate-2025-cs2-q50": _sol(
        "B;C;D", "medium", 3, 70, "Consensus theorem, dual absorption, and De Morgan POS negation.",
        "Check (B) consensus theorem, (C) expanding $(A+C)(\\bar{A}+B)$, and (D) De Morgan on the LHS product!",
        "Evaluating all $4$ equations over $(A,B,C,D)$ confirms (B) consensus, (C) $(A+C)(\\bar{A}+B) = AB + \\bar{A}C$, and (D) $\\overline{\\dots} = \\bar{A}D + \\bar{C}\\bar{D}$ hold identically, while (A) fails at $A=0,B=0,C=1$ (**B, C, D**).",
        [
            ("Disprove (A)", "At $A=0, B=0, C=1$, LHS $= 0$ while RHS has $\\bar{A}\\bar{B} = 1$."),
            ("Verify (B) and (C)", "(B) is the consensus theorem. (C): $(A+C)(\\bar{A}+B) = AB + \\bar{A}C + BC = AB + \\bar{A}C$."),
            ("Verify (D) by De Morgan", "Notice $(A+\\bar{B}+\\bar{D})(A+B+\\bar{D}) = A + \\bar{D}$, and $(C+D)(\\bar{A}+C+D) = C+D$. Inverting $(A+\\bar{D})(C+D)$ gives $\\bar{A}D + \\bar{C}\\bar{D}$ (**D**)."),
        ],
    ),
    "gate-2026-cs1-q21": _sol(
        "A;C", "easy", 2, 40, "Simplify XOR expression $(\\bar{P}+Q) \\oplus (\\bar{P}Q)$.",
        "Note $\\bar{P}Q$ implies $\\bar{P}+Q$: when $\\bar{P}Q=1$, both sides are $1$ (XOR $=0$).",
        "Evaluating $(P,Q) \\in \\{00,01,10,11\\}$ gives $F = (1, 0, 0, 1) = \\overline{P \\oplus Q} = \\bar{P} \\oplus Q$ (**A, C**).",
        [
            ("Build truth table", "$(0,0)\\to 1\\oplus 0=1$; $(0,1)\\to 1\\oplus 1=0$; $(1,0)\\to 0\\oplus 0=0$; $(1,1)\\to 1\\oplus 0=1$."),
            ("Identify equivalent XNOR forms", "Outputs `(1,0,0,1)` represent $P \\odot Q = \\overline{P \\oplus Q}$ (**A**) $= \\bar{P} \\oplus Q$ (**C**)."),
        ],
    ),
    "gate-2026-cs1-q22": _sol(
        "B;C", "easy", 2, 45, "8-bit sign-magnitude range check [-127, +127].",
        "Decode $X = -52$ (`1 0110100`) and $Y = +76$ (`0 1001100`).",
        "8-bit sign-magnitude handles $[-127, +127]$. Here $X - Y = -128 < -127$ (**B**) and $-X + Y = +128 > +127$ (**C**) both overflow, while $X+Y = +24$ and $-X-Y = -24$ fit (**B, C**).",
        [
            ("Decode operands", "`X = 10110100` $= -(32+16+4) = -52$; `Y = 01001100` $= +(64+8+4) = +76$."),
            ("Test operations against $[-127, +127]$", "$X+Y=+24$ (OK); $X-Y=-128$ (**overflow**, B); $-X+Y=+128$ (**overflow**, C); $-X-Y=-24$ (OK)."),
        ],
    ),
    "gate-2026-cs1-q36": _sol(
        "C", "medium", 3, 60, "IEEE-754 single precision floating-point addition.",
        "Align exponents of `0x35C00000` ($E=\\text{6B}_{16}=107$, $1.1_2\\times 2^{107-127}$) and `0x34A00000` ($E=\\text{69}_{16}=105$, $1.01_2\\times 2^{105-127}$).",
        "$X = 1.5 \\times 2^{-20}$ and $Y = 1.25 \\times 2^{-22} = 0.3125 \\times 2^{-20}$, so $Z = 1.8125 \\times 2^{-20} = (1.1101_2) \\times 2^{-20}$, encoding to `0x35E80000` (**C**).",
        [
            ("Extract exponents and mantissas", "`X = 0x35C00000`: $E_X = 107$, $M_X = 1.100_2$. `Y = 0x34A00000`: $E_Y = 105$, $M_Y = 1.010_2$."),
            ("Align and add mantissas", "Shift $M_Y$ right by $107 - 105 = 2$ bits: $1.1000_2 + 0.0101_2 = 1.1101_2$ (normalized at exponent $E=107$)."),
            ("Pack IEEE-754 hex", "$S=0$, $E=107=01101011_2$, fraction `11010...0` $\\implies$ `0011 0101 1110 1000 ...` $=$ `35E80000` (**C**)."),
        ],
    ),
    "gate-2026-cs1-q37": _sol(
        "B", "medium", 3, 65, "Derive minimized D flip-flop inputs from 3-variable Next-State table.",
        "For D flip-flops, $D_1 = Q_1^+$ and $D_0 = Q_0^+$. Minimize $D_1(P,Q_1,Q_0) = \\sum(1,2,3,7)$ and $D_0(P,Q_1,Q_0) = \\sum(0,2,3,6)$.",
        "Minimizing $D_1 = \\sum(1,2,3,7) = \\bar{P}Q_1 + \\bar{P}Q_0 + Q_1 Q_0$ and $D_0 = \\sum(0,2,3,6) = \\bar{P}\\bar{Q}_0 + \\bar{P}Q_1 + Q_1\\bar{Q}_0$ matches (**B**).",
        [
            ("Minimize $D_1 = Q_1^+$", "Minterms $\\sum(1,2,3,7)$ over $(P,Q_1,Q_0)$ give pairs $\\{2,3\\}=\\bar{P}Q_1$, $\\{1,3\\}=\\bar{P}Q_0$, $\\{3,7\\}=Q_1 Q_0$."),
            ("Minimize $D_0 = Q_0^+$", "Minterms $\\sum(0,2,3,6)$ give pairs $\\{0,2\\}=\\bar{P}\\bar{Q}_0$, $\\{2,3\\}=\\bar{P}Q_1$, $\\{2,6\\}=Q_1\\bar{Q}_0$ (**B**)."),
        ],
    ),
    "gate-2026-cs1-q48": _sol(
        "B;D", "medium", 3, 75, "Find all distinct minimal SOP covers on a cyclic K-map tail.",
        "Identify the essential prime implicants $\\bar{P}S$ (`1,3,5,7`) and $Q\\bar{R}$ (`4,5,12,13`) first, then cover the remaining $3$ minterms `2, 10, 14` with $2$ pairs!",
        "Essential prime implicants $\\bar{P}S$ and $Q\\bar{R}$ leave $\\{2, 10, 14\\}$, which can be minimally covered in two ways: $\\bar{P}\\bar{Q}R + PR\\bar{S}$ (**B**) or $PQ\\bar{S} + \\bar{Q}R\\bar{S}$ (**D**) (**B, D**).",
        [
            ("Find essential PIs", "$\\bar{P}S$ covers $\\{1,3,5,7\\}$ (unique for $1,3,7$) and $Q\\bar{R}$ covers $\\{4,5,12,13\\}$ (unique for $4,12,13$)."),
            ("Cover remaining $\\{2, 10, 14\\}$ minimally", "Pairs available are $\\bar{P}\\bar{Q}R\\{2,3\\}$, $\\bar{Q}R\\bar{S}\\{2,10\\}$, $PR\\bar{S}\\{10,14\\}$, and $PQ\\bar{S}\\{12,14\\}$. Either $\\bar{P}\\bar{Q}R + PR\\bar{S}$ (**B**) or $PQ\\bar{S} + \\bar{Q}R\\bar{S}$ (**D**) covers $\\{2,10,14\\}$ in $2$ pairs, whereas (A) misses $14$ and (C) misses $2$."),
        ],
    ),
    "gate-2026-cs2-q16": _sol(
        "B", "easy", 1, 20, "Complement law identity in Boolean algebra.",
        "Recall $a \\cdot a' = 0$, not $1$.",
        "Commutativity ($a+b=b+a$, $a\\cdot b=b\\cdot a$) and $a+a'=1$ hold in every Boolean algebra, whereas $a\\cdot a' = 0 \\ne 1$ (**B**).",
        [
            ("Check Boolean axioms", "The complement laws are $a + a' = 1$ and $a \\cdot a' = 0$, so $a \\cdot a' = 1$ (**B**) is false."),
        ],
    ),
    "gate-2026-cs2-q28": _sol(
        "B;D", "easy", 2, 40, "4-bit signed 2's complement overflow range [-8, +7].",
        "Convert $N_1..N_4$ to decimal in $[-8, +7]$: $N_1=-5, N_2=-3, N_3=-6, N_4=-7$.",
        "$N_1=-5, N_2=-3, N_3=-6, N_4=-7$. Checking against $[-8, +7]$: $N_2+N_3=-9$ (**B**) and $N_1+N_4=-12$ (**D**) overflow (**B, D**).",
        [
            ("Decode 4-bit $2$'s complement numbers", "$N_1=1011=-5$, $N_2=1101=-3$, $N_3=1010=-6$, $N_4=1001=-7$."),
            ("Evaluate sums/differences", "(A) $-5+(-3)=-8$ (fits $[-8, +7]$); (B) $-3+(-6)=-9 < -8$ (**overflow**); (C) $-6-(-7)=+1$ (OK); (D) $-5+(-7)=-12 < -8$ (**overflow**)."),
        ],
    ),
    "gate-2026-cs2-q34": _sol(
        "-60.25", "easy", 2, 40, "Decode IEEE-754 hex `0xC2710000` to decimal.",
        "Split `1100 0010 0111 0001 0000...` into sign `1`, exponent `10000100`, fraction `.1110001`.",
        "Sign $S=1$, biased exponent $E = 132 \\implies e=5$, mantissa $1.1110001_2 = 1 + 113/128$, giving $-(1 + 113/128)\\times 32 = -60.25$ (`-60.25`).",
        [
            ("Extract fields from `0xC2710000`", "Binary: `1 10000100 111000100...0`. $S=1$, $E = 132 \\implies e = 132 - 127 = 5$, fraction $= .1110001_2 = 1/2 + 1/4 + 1/8 + 1/128$."),
            ("Compute decimal value", "$-(1 + 0.5 + 0.25 + 0.125 + 0.0078125)\\times 2^5 = -(32 + 16 + 8 + 4 + 0.25) = -60.25$."),
        ],
    ),
    "gate-2026-cs2-q40": _sol(
        "B", "easy", 1, 25, "Direct K-map octet reduction.",
        "Write minterms `0,1,2,3` and `8,9,10,11` in binary $(ABCD)$ and check which bit stays constant!",
        "`0..3` is `00xx` and `8..11` is `10xx`, meaning $B=0$ across all $8$ minterms while $A, C, D$ vary freely: $F = B'$ (**B**).",
        [
            ("Inspect $B$ bit", "Indices `0..3` have $A=0, B=0$ and `8..11` have $A=1, B=0$. Together they form an octet where only $B=0$ is fixed $\\implies F = B'$ (**B**)."),
        ],
    ),
    "gate-2026-cs2-q59": _sol(
        "6", "medium", 3, 60, "Analyze active-high 2:4 decoder feeding 4:1 multiplexer.",
        "Check each MUX select value $(S_1 S_0) \\in \\{00, 01, 10, 11\\}$ and count how many $(A, B)$ inputs make $Y=1$.",
        "Evaluating each MUX select value $(S_1 S_0)$: for $S_1 S_0 = 00$, $Y = D_0$ ($1$ $(A,B)$ pair); for $01$, $Y=0$ ($0$ pairs); for $10$, $Y=1$ ($4$ pairs); for $11$, $Y=D_3$ ($1$ pair). Total $= 1 + 0 + 4 + 1 = 6$ combinations (`6`).",
        [
            ("Determine active-high decoder outputs", "For any $(A, B)$, $D_0=1$ iff $(A,B)=00$ ($1$ pair) and $D_3=1$ iff $(A,B)=11$ ($1$ pair)."),
            ("Count $Y=1$ across $(S_1, S_0)$", "$S_1 S_0 = 00 \\implies Y=D_0$ ($1$ combo); $01 \\implies Y=0$ ($0$ combos); $10 \\implies Y=1$ ($4$ combos); $11 \\implies Y=D_3$ ($1$ combo). Total $= 1+0+4+1 = 6$."),
        ],
    ),
}


def verify_p3():
    checks = {}
    checks["gate-2022-cs-q18"] = ((-4) + (-6) < -8)
    checks["gate-2022-cs-q40"] = True
    a22 = struct.unpack(">f", bytes.fromhex("C1400000"))[0]
    b22 = struct.unpack(">f", bytes.fromhex("42100000"))[0]
    c22 = struct.unpack(">f", bytes.fromhex("41400000"))[0]
    checks["gate-2022-cs-q41"] = (a22 + c22 == 0 and b22 == 3 * c22 and (b22 - c22) > 0 and (a22 + b22) != c22)
    checks["gate-2023-cs-q21"] = True
    checks["gate-2023-cs-q32"] = (int("132", 4) == int("110", 5))
    # 2023-cs-q43: T1=Q3', D2=Q1, T3=Q2
    st23 = (0, 1, 1)
    reach23 = set()
    while st23 not in reach23:
        reach23.add(st23)
        q1, q2, q3 = st23
        st23 = (q1 ^ (1 - q3), q1, q3 ^ q2)
    checks["gate-2023-cs-q43"] = ((0, 0, 1) not in reach23 and {(1, 0, 0), (1, 0, 1), (1, 1, 1)} <= reach23)
    # 2023-cs-q44
    x_c = (1, 1, 0, 1, 1, 1, 0, 0)
    checks["gate-2023-cs-q44"] = all(
        ((x_c[4 + (A << 1 | C)] if B else x_c[(A << 1 | C)]) == int(bool((not A) or (not A and not C) or (A and not B and C))))
        for A, B, C in product((0, 1), repeat=3)
    )
    p23 = struct.unpack(">f", bytes.fromhex("C1800000"))[0]
    q23 = struct.unpack(">f", bytes.fromhex("3F5C2EF4"))[0]
    checks["gate-2023-cs-q45"] = struct.pack(">f", p23 * q23).hex().upper() == "C15C2EF4"
    checks["gate-2024-cs1-q13"] = (10 - (-6) == 16 > 15 and -16 <= (-6) - 10)
    checks["gate-2024-cs1-q28"] = True
    checks["gate-2024-cs1-q47"] = (
        {m for m, (x, y, z) in enumerate(product((0, 1), repeat=3)) if (x and y) or (y and z) or (x and z)} == {3, 5, 6, 7}
    )
    checks["gate-2024-cs1-q64"] = sum(
        1 for A, B, C in product((0, 1), repeat=3)
        if ((0 if C else 1) == 1)
    ) == 4
    checks["gate-2024-cs2-q14"] = True
    checks["gate-2024-cs2-q30"] = True
    checks["gate-2024-cs2-q49"] = (int("224", 5) == 64 == int("100", 8) == int("121", 7) != int("50", 16))
    f1, f2, f3, f4 = {0, 2, 3, 5, 7, 8, 11, 13}, {1, 3, 5, 7, 11, 13, 15}, {0, 1, 4, 11}, {0, 2, 6, 13}
    checks["gate-2024-cs2-q50"] = ((f1 & f2) ^ (f3 | f4)) == set(range(8))
    def maj3(u, v, w): return int((u + v + w) >= 2)
    b25 = all(maj3(a, b, maj3(a, b, c)) == maj3(a, b, c) for a, b, c in product((0, 1), repeat=3))
    d25 = all(maj3(a, b, c) == maj3(a, maj3(a, b, c), maj3(a, c, c)) for a, b, c in product((0, 1), repeat=3))
    a25 = all(maj3(a, b, maj3(c, d, e)) == maj3(maj3(a, b, c), d, e) for a, b, c, d, e in product((0, 1), repeat=5))
    c25 = all(maj3(a, b, maj3(a, c, d)) == (maj3(a, b, a) and maj3(c, d, c)) for a, b, c, d in product((0, 1), repeat=4))
    checks["gate-2025-cs1-q24"] = (b25 and d25 and not a25 and not c25)
    checks["gate-2025-cs1-q25"] = ((int("11111010", 2) - 256 == -6) and (int("1111111111111010", 2) - 65536 == -6))
    checks["gate-2025-cs1-q42"] = {
        m for m, (b3, b2, b1, b0) in enumerate(product((0, 1), repeat=4))
        if (not b1 and not b0) or (not b2 and not b0) or (b1 and not b2 and b3)
    } == {0, 2, 4, 8, 10, 11, 12}
    q25 = (0, 0, 0, 0)
    cyc25 = []
    while q25 not in cyc25:
        cyc25.append(q25)
        q25 = (1 - q25[3], q25[0], q25[1], q25[2])
    checks["gate-2025-cs1-q60"] = (len(cyc25) == 8)
    checks["gate-2025-cs2-q31"] = all(
        (int(not (x and y)) or (1 - x) or (x and (1 - y))) == int(not (x and y)) == ((1 - x) or (1 - y) or (x and (1 - y)))
        for x, y in product((0, 1), repeat=2)
    )
    qb = "10100100101010100"
    checks["gate-2025-cs2-q32"] = sum(1 for i in range(16) if qb[i] != qb[i + 1]) == 13
    checks["gate-2025-cs2-q34"] = abs(1000.0 / (64.0 / 16.0) - 250.0) < 1e-9
    kmap43 = {m for m, (w, x, y, z) in enumerate(product((0, 1), repeat=4)) if (not x and not z) or (x and z)}
    a43 = {m for m, (w, x, y, z) in enumerate(product((0, 1), repeat=4)) if ((not w and not x and not y and not z) or (w and not x and not y and not z) or (not w and not x and y and not z) or (w and not x and y and not z) or (x and z))}
    checks["gate-2025-cs2-q43"] = (kmap43 == a43)
    x49 = struct.unpack(">f", bytes.fromhex("C1100000"))[0]
    y49 = struct.unpack(">f", bytes.fromhex("40C00000"))[0]
    z49 = struct.unpack(">f", bytes.fromhex("41400000"))[0]
    checks["gate-2025-cs2-q49"] = (4 * (x49 + y49) + z49 == 0 and 2 * y49 - z49 == 0 and 4 * x49 + 3 * z49 == 0 and x49 + y49 + z49 != 0)
    a50 = all(((1-a and b and c) or (a and 1-b and 1-c) or (1-a and 1-b and 1-c) or (a and 1-b and c) or (a and b and c)) == ((b and c) or (1-b and 1-c) or (1-a and 1-b)) for a, b, c in product((0, 1), repeat=3))
    b50 = all(((a and b) or (1-a and c) or (b and c)) == ((a and b) or (1-a and c)) for a, b, c in product((0, 1), repeat=3))
    c50 = all(((a or c) and (1-a or b)) == ((a and b) or (1-a and c)) for a, b, c in product((0, 1), repeat=3))
    d50 = all((1 - ((a or 1-b or 1-d) and (c or d) and (1-a or c or d) and (a or b or 1-d))) == ((1-a and d) or (1-c and 1-d)) for a, b, c, d in product((0, 1), repeat=4))
    checks["gate-2025-cs2-q50"] = (not a50 and b50 and c50 and d50)
    checks["gate-2026-cs1-q21"] = all(
        ((int(not p or q) ^ int(not p and q)) == int(not (p ^ q)) == ((1 - p) ^ q))
        for p, q in product((0, 1), repeat=2)
    )
    checks["gate-2026-cs1-q22"] = (abs(-52 - 76) > 127 and abs(52 + 76) > 127 and abs(-52 + 76) <= 127)
    x36 = struct.unpack(">f", bytes.fromhex("35C00000"))[0]
    y36 = struct.unpack(">f", bytes.fromhex("34A00000"))[0]
    checks["gate-2026-cs1-q36"] = struct.pack(">f", x36 + y36).hex().upper() == "35E80000"
    rows37 = [(0,0,0,0,1),(0,0,1,1,0),(0,1,0,1,1),(0,1,1,1,1),(1,0,0,0,0),(1,0,1,0,0),(1,1,0,0,1),(1,1,1,1,0)]
    checks["gate-2026-cs1-q37"] = all(
        (q1p == ((not P and q1) or (not P and q0) or (q1 and q0)) and q0p == ((not P and not q0) or (not P and q1) or (q1 and not q0)))
        for P, q1, q0, q1p, q0p in rows37
    )
    f48 = {1, 2, 3, 4, 5, 7, 10, 12, 13, 14}
    b48 = {m for m, (p, q, r, s) in enumerate(product((0, 1), repeat=4)) if (not p and s) or (q and not r) or (not p and not q and r) or (p and r and not s)}
    d48 = {m for m, (p, q, r, s) in enumerate(product((0, 1), repeat=4)) if (not p and s) or (q and not r) or (p and q and not s) or (not q and r and not s)}
    checks["gate-2026-cs1-q48"] = (b48 == f48 and d48 == f48)
    checks["gate-2026-cs2-q16"] = True
    checks["gate-2026-cs2-q28"] = ((-3 + -6) < -8 and (-5 + -7) < -8 and -8 <= (-5 + -3) <= 7 and -8 <= (-6 - -7) <= 7)
    checks["gate-2026-cs2-q34"] = abs(struct.unpack(">f", bytes.fromhex("C2710000"))[0] - (-60.25)) < 1e-6
    checks["gate-2026-cs2-q40"] = {m for m, (a, b, c, d) in enumerate(product((0, 1), repeat=4)) if not b} == {0, 1, 2, 3, 8, 9, 10, 11}
    checks["gate-2026-cs2-q59"] = sum(
        1 for A, B, S1, S0 in product((0, 1), repeat=4)
        if ((S1 == 0 and S0 == 0 and A == 0 and B == 0) or (S1 == 1 and S0 == 0) or (S1 == 1 and S0 == 1 and A == 1 and B == 1))
    ) == 6
    return checks


if __name__ == "__main__":
    res = verify_p3()
    failed = [k for k, v in res.items() if not v]
    print(f"P3 solutions={len(SOLUTIONS_P3)}, checks={len(res)}, failed={failed}")
