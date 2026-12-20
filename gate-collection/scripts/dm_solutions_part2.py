"""Discrete Mathematics original solutions Part 2: 2015-2019 (50 questions)."""

from dm_sol_helper import sol

SOLS_PART2 = {
    "gate-2019-cs-q15": sol(
        "C", "easy", 2, 60, "Double counting element-subset incidences.",
        r"Count pairs $(x, X)$ with $x \in X \subseteq U$ both by fixing $x$ first (Statement I) and by fixing $|X|=k$ first (Statement II).",
        r"Fixing $x \in U$ ($n$ ways) leaves $2^{n-1}$ subsets $X \ni x$, giving $n 2^{n-1}$ (I true). Grouping subsets by size $k=|X|$ gives $\sum_{k=1}^n k\binom{n}{k}$ (II true).",
        [
            ("Verify I (fix $x$ first)", r"Each of the $n$ elements of $U$ lies in exactly half ($2^{n-1}$) of all subsets $X \subseteq U$, totaling $n 2^{n-1}$."),
            ("Verify II (fix $|X|=k$ first)", r"There are $\binom{n}{k}$ subsets of size $k$, each contributing $k$ pairs $(x, X)$, totaling $\sum_{k=1}^n k\binom{n}{k}$ (**C**)."),
        ],
    ),
    "gate-2019-cs-q20": sol(
        "B", "easy", 2, 60, "Conjugacy vs inversion relations in a group.",
        r"$R_1$ is conjugacy ($a = g^{-1}bg$); test reflexivity, symmetry, and transitivity on both $R_1$ and $R_2$.",
        r"Conjugacy $R_1$ is always an equivalence relation ($e^{-1}ae=a$; $gbg^{-1}=a$; $(gh)^{-1}c(gh)=a$). By contrast $R_2$ ($a=b^{-1}$) is not reflexive on elements of order $>2$ (so fails equivalence in arbitrary groups).",
        [
            ("Check $R_1$ (conjugacy)", r"Reflexive via $g=e$; symmetric via $g^{-1}$; transitive via $g_1 g_2$. Thus $R_1$ is an equivalence relation."),
            ("Check $R_2$ (inverse)", r"For $(a,a) \in R_2$ we need $a = a^{-1} \iff a^2 = e$, which fails e.g. in $\mathbb{Z}_3$ ($1 \neq 1^{-1}=2$), (**B**)."),
        ],
    ),
    "gate-2019-cs-q22": sol(
        "D", "easy", 1, 45, "Hamiltonian cycles in $K_n$ ($n>2$).",
        r"Fixing vertex $1$ gives $(n-1)!$ circular permutations; for an undirected graph, reversing direction gives the same cycle (hence $\frac{(n-1)!}{2}$), while GATE 2019 officially accepted both (C) and (D).",
        r"With labeled vertices on $K_n$ ($n>2$), a Hamiltonian cycle visits all $n$ vertices in cyclic order and ignores reversal, yielding $\frac{(n-1)!}{2}$ distinct cycles (**D**). (GATE 2019 also accepted **C** under an unlabeled isomorphism interpretation.)",
        [
            ("Count labeled cycles in $K_n$", r"Fix a start vertex to break cyclic shifts: $(n-1)!$ linear orders. Since $K_n$ is undirected and $n>2$, traversing clockwise vs counter-clockwise traces the same edge set, dividing by $2$: $\frac{(n-1)!}{2}$ (**D**, with **C** also accepted in the official 2019 key)."),
        ],
    ),
    "gate-2019-cs-q31": sol(
        2, "easy", 1, 30, "Modular exponentiation via Fermat / Euler.",
        r"Use $3^4 \equiv 1 \pmod 5$ (by Fermat's Little Theorem).",
        r"Since $3^4 \equiv 1 \pmod 5$, $3^{51} = (3^4)^{12} \cdot 3^3 \equiv 1 \cdot 27 \equiv 2 \pmod 5$.",
        [
            ("Reduce exponent mod 4", r"$51 = 4 \times 12 + 3$, and $\gcd(3,5)=1 \implies 3^4 \equiv 1 \pmod 5$."),
            ("Compute remainder", r"$3^{51} \equiv 3^3 = 27 \equiv 2 \pmod 5$."),
        ],
    ),
    "gate-2019-cs-q45": sol(
        "C", "medium", 3, 90, "FOL interpretation of infinite primes.",
        r"Read $\forall z\, z|x \Rightarrow (z=x \lor z=1)$ as '$x$ has only positive divisors $1$ and $x$' and check both positive and non-positive integers carefully.",
        r"Formula $\varphi$ states: every $x$ with only divisors $1$ and $x$ (which characterizes primes in $\mathbb{Z}^+$, plus units) is strictly less than some $w$ with only divisors $1$ and $w$. Over $S_1=\{1\dots 100\}$, $x=97$ has no larger prime inside $S_1$ ($S_1$ fails). Over both $S_2 = \mathbb{Z}^+$ and $S_3 = \mathbb{Z}$, Euclid's theorem gives infinitely many primes, so $\varphi$ holds (**C**).",
        [
            ("Decode predicate formula", r"Antecedent holds for primes (and $x=1$); consequent demands a strictly larger $w$ in the domain with only divisors $1, w$."),
            ("Evaluate on $S_1, S_2, S_3$", r"$S_1$ fails at $x=97$ (no prime $>97$ in $\{1\dots 100\}$). $S_2=\mathbb{Z}^+$ satisfies it via infinite primes. In $S_3=\mathbb{Z}$, every negative/0/1 integer either has extra divisors ($-2$ divides $0$ and $1,-1$ etc.) or has positive primes $> x$ (**C**)."),
        ],
    ),
    "gate-2018-cs-q11": sol(
        "D", "easy", 2, 60, "Generating function of arithmetic progression $2n+3$.",
        r"Split $\sum_{n\ge 0} (2n+3)x^n = 2\sum_{n\ge 0} n x^n + 3\sum_{n\ge 0} x^n$.",
        r"Using $\sum_{n\ge 0} n x^n = \frac{x}{(1-x)^2}$ and $\sum_{n\ge 0} x^n = \frac{1}{1-x}$, combining gives $\frac{2x + 3(1-x)}{(1-x)^2} = \frac{3-x}{(1-x)^2}$.",
        [
            ("Expand terms", r"$G(x) = 2\frac{x}{(1-x)^2} + \frac{3}{1-x} = \frac{2x + 3 - 3x}{(1-x)^2} = \frac{3-x}{(1-x)^2}$ (**D**)."),
        ],
    ),
    "gate-2018-cs-q28": sol(
        3, "easy", 2, 60, "Chromatic number via odd cycle + explicit 3-coloring.",
        r"Check if vertices $\{a, c, b\}$ form a triangle $K_3$, then try coloring the remaining vertices $\{d, e, f\}$ with colors $\{1, 2, 3\}$.",
        r"Triangle $a-b-c$ forces $\chi(G) \ge 3$. Assigning $c(a)=1, c(b)=2, c(c)=3$, then $c(d)=1, c(e)=2, c(f)=3$ leaves every edge with distinct endpoint colors, giving $\chi(G) = 3$.",
        [
            ("Establish lower bound $3$", r"Vertices $a, b, c$ form a triangle $K_3$, so $\chi(G) \ge 3$."),
            ("Construct valid 3-coloring", r"Set $a=1, b=2, c=3$. Then $e$ neighbors $a(1),c(3)\implies e=2$; $d$ neighbors $b(2),c(3)\implies d=1$; $f$ neighbors $b(2),d(1),e(2)\implies f=3$. All edges have distinct endpoint colors, so $\chi(G)=3$."),
        ],
    ),
    "gate-2018-cs-q29": sol(
        42, "easy", 1, 30, "Maximal proper divisor of $|G|=84$.",
        r"By Lagrange's theorem, the largest proper divisor of $84$ bounds the proper subgroup order.",
        r"The largest proper divisor of $84$ is $84 / 2 = 42$, realized in $\mathbb{Z}_{84}$.",
        [
            ("Find largest proper divisor", r"$84 = 2 \times 42$, so maximum proper subgroup order is $42$."),
        ],
    ),
    "gate-2018-cs-q37": sol(
        "D", "medium", 2, 75, "Countability of $\\mathbb{Q}$, $\\mathbb{N}^2$, finite subsets, and $2^\\mathbb{N}$.",
        r"A countable product of countable sets is countable, and finite subsets of $\mathbb{N}$ are countable; exponentiation with base $\ge 2$ and infinite exponent $\mathbb{N}$ is uncountable.",
        r"$P$ ($\mathbb{Q}$), $Q$ ($\mathbb{N}^{\{0,1\}} \cong \mathbb{N}\times\mathbb{N}$), and $S$ (finite subsets of $\mathbb{N}$) are countable, whereas $R$ ($\{0,1\}^\mathbb{N} \cong \mathcal{P}(\mathbb{N})$) is uncountable by Cantor's theorem.",
        [
            ("Check each set", r"$P=\mathbb{Q}$ is countable; $|Q|=|\mathbb{N}\times\mathbb{N}|=\aleph_0$; $|R|=2^{\aleph_0}$ (uncountable by Cantor); $|S|=\aleph_0$ (countable union of $\binom{\mathbb{N}}{k}$). Hence $P, Q, S$ (**D**)."),
        ],
    ),
    "gate-2018-cs-q38": sol(
        "A", "medium", 3, 120, r"Bernays-Schönfinkel ($\exists^* \forall^*$) finite model property.",
        r"Let $s,t,u$ be witnesses in the 7-element model $M$: what happens if you restrict the universe ONLY to the subset $\{s,t,u\} \subseteq M$?",
        r"With no function symbols, restricting $M$ to the sub-universe $M' = \{s,t,u\}$ of size $\le 3$ keeps the existential witnesses present and makes universal quantifiers $\forall v,w,x,y$ range over a smaller subset, so every quantifier-free condition $\varphi(s,t,u,v,w,x,y)$ remains true on $M'$ (**A**).",
        [
            ("Take existential witnesses in $M$", r"Pick $a,b,c \in M$ witnessing $\exists s\exists t\exists u$ such that $\forall v,w,x,y\in M,\,\varphi(a,b,c,v,w,x,y)$ holds."),
            ("Restrict universe to $M'=\\{a,b,c\\}$", r"Since there are no function symbols, $M'$ is closed under relations/equality with $|M'| \le 3$, and universal truth over $M$ inherits onto $M' \subseteq M$ (**A**)."),
        ],
    ),
    "gate-2018-cs-q53": sol(
        109, "medium", 3, 105, "Permutohedron degree and connectivity ($S_{100}$).",
        r"Count adjacent transpositions on a permutation of $100$ elements ($y$), and recall whether adjacent swaps generate the entire symmetric group ($z$).",
        r"Each of the $99$ adjacent pairs $(i, i+1)$ yields a distinct adjacent swap, so every vertex has degree $y = 99$. Because adjacent transpositions generate all permutations of $\{1,\dots,100\}$ (e.g., via bubble sort), the graph is connected ($z=1$), giving $y + 10z = 99 + 10(1) = 109$.",
        [
            ("Find degree $y$", r"There are $100 - 1 = 99$ adjacent pairs to swap, each yielding a unique neighbor: $y = 99$."),
            ("Find component count $z$", r"Adjacent swaps sort any permutation to any other, so $z = 1$, giving $99 + 10(1) = 109$."),
        ],
    ),
    "gate-2017-cs1-q01": sol(
        "D", "easy", 1, 45, "Contrapositive logical equivalences.",
        r"$\neg p \Rightarrow \neg q$ is the contrapositive of $q \Rightarrow p$.",
        r"$(\neg p) \Rightarrow (\neg q) \equiv q \Rightarrow p$ (II), which expands by conditional disjunction to $\neg q \lor p$ (III).",
        [
            ("Rewrite implication", r"$(\neg p \Rightarrow \neg q) \equiv (\neg(\neg p) \lor \neg q) \equiv p \lor \neg q \equiv \neg q \lor p$ (III) $\equiv (q \Rightarrow p)$ (II), (**D**)."),
        ],
    ),
    "gate-2017-cs1-q02": sol(
        "B", "medium", 2, 75, "First-order quantifier implication ($\\forall\\exists \\Rightarrow \\exists\\exists$).",
        r"On a non-empty domain, $\forall x\,P(x) \Rightarrow \exists x\,P(x)$, and recall $\neg\exists x\forall y\neg R \equiv \forall x\exists y\,R$.",
        r"Since the domain is non-empty, $\forall x(\exists y\,R(x,y)) \implies \exists x\exists y\,R(x,y) \equiv \exists y\exists x\,R(x,y)$ (I), while IV is literally equivalent to $F$ by De Morgan's law. Reversing quantifiers ($\exists y\forall x$, II) or swapping $x,y$ roles (III) fails.",
        [
            ("Verify I and IV", r"Non-empty domain ensures $\forall x(\exists y R) \implies \exists x\exists y R \equiv \text{I}$; pushing negation inside IV yields $\forall x\exists y\, R(x,y) = F$ (**B**)."),
            ("Reject II, III", r"On $\mathbb{Z}$ with $R(x,y) := (y > x)$, $F$ holds yet II and III fail."),
        ],
    ),
    "gate-2017-cs1-q20": sol(
        18, "easy", 1, 30, "Handshaking lemma on a 10-vertex tree.",
        r"A tree on $n$ vertices has $n-1$ edges, and sum of degrees equals $2|E|$.",
        r"With $n=10$, a tree has $9$ edges, so $\sum \deg(v) = 2(9) = 18$.",
        [
            ("Apply handshaking lemma", r"$|E|=10-1=9 \implies \sum_{v\in V}\deg(v) = 2|E| = 18$."),
        ],
    ),
    "gate-2017-cs1-q29": sol(
        "D", "medium", 2, 75, "Truth-value deduction from contradiction $(p\\to q)\\to r$.",
        r"When can an implication $A \to r$ be FALSE? Only when $A=T$ and $r=F$!",
        r"For $(p \to q) \to r$ to be false on a valuation, $r$ must be FALSE and $p \to q$ must be TRUE. When $r=F$, $(r \to p) \equiv (F \to p) \equiv T$, so $(r \to p) \to q \equiv T \to q \equiv q$. Whenever $q$ is TRUE, $(r\to p)\to q$ is guaranteed TRUE (**D**), whereas choosing $p=q=r=F$ shows it is neither a tautology nor always true when $p$ is FALSE.",
        [
            ("Analyze $(p\\to q)\\to r = F$", r"Requires $r = F$ and $p\to q = T$."),
            ("Evaluate $(r\\to p)\\to q$", r"When $r=F$, $r\to p$ is $T$, reducing $(r\to p)\to q$ to $T\to q \equiv q$. Thus $q=T$ makes the formula TRUE (**D**), while $p=q=r=F$ leaves it FALSE."),
        ],
    ),
    "gate-2017-cs1-q47": sol(
        271, "easy", 2, 60, "Three-set inclusion-exclusion on $1\\dots 500$.",
        r"Compute $|A_3|+|A_5|+|A_7| - |A_{15}| - |A_{21}| - |A_{35}| + |A_{105}|$ using $\lfloor 500 / k \rfloor$.",
        r"Multiples in $1\dots 500$: $166 + 100 + 71 - 33 - 23 - 14 + 4 = 271$.",
        [
            ("Apply PIE", r"$\lfloor 500/3\rfloor=166$, $\lfloor 500/5\rfloor=100$, $\lfloor 500/7\rfloor=71$, $\lfloor 500/15\rfloor=33$, $\lfloor 500/21\rfloor=23$, $\lfloor 500/35\rfloor=14$, $\lfloor 500/105\rfloor=4$."),
            ("Sum", r"$166+100+71 - 33 - 23 - 14 + 4 = 271$."),
        ],
    ),
    "gate-2017-cs2-q11": sol(
        "A", "easy", 1, 60, "Translating 'A only if B' ($A \\to B$).",
        r"Remember '$X$ only if $Y$' means $X \to Y$ (here $\neg r \to (p \land q)$).",
        r"'It is not raining ($\neg p$) and it is pleasant ($r$)' combines via $\land$ with 'not pleasant ($\neg r$) only if raining and cold ($p \land q$)', i.e. $\neg r \to (p \land q)$, giving $(\neg p \land r) \land (\neg r \to (p \land q))$ (**A**).",
        [
            ("Translate each clause", r"'Not raining and pleasant' $= (\neg p \land r)$; 'not pleasant only if raining and cold' $= \neg r \to (p \land q)$ (**A**)."),
        ],
    ),
    "gate-2017-cs2-q21": sol(
        0, "medium", 3, 90, "Checking whether a Hasse diagram is already a lattice.",
        r"Check every pair $(x,y)$ in $\{a,b,c,d,e\}$ for a least upper bound (join) and greatest lower bound (meet)!",
        r"Inspecting the Hasse diagram: $a$ is minimum, $e$ is maximum, $b < c$, and $d$ is incomparable to $b,c$. For $(b,d)$ and $(c,d)$, the unique upper bound is $e$ ($\text{lub}=e$) and unique lower bound is $a$ ($\text{glb}=a$). Every pair already has unique lub and glb, so $(X,R)$ is already a lattice requiring $0$ added pairs.",
        [
            ("Inspect incomparable pairs", r"Only incomparable pairs are $\{b, d\}$ and $\{c, d\}$."),
            ("Check lub and glb", r"$\text{lub}(b,d)=\text{lub}(c,d)=e$ and $\text{glb}(b,d)=\text{glb}(c,d)=a$. Hence $0$ ordered pairs need to be added."),
        ],
    ),
    "gate-2017-cs2-q23": sol(
        16, "easy", 1, 45, "Degree sum inequality $3n \\le 2|E|$.",
        r"Use $\sum_{v} \deg(v) = 2|E| = 50$ alongside $\deg(v) \ge 3$.",
        r"Since every vertex has degree $\ge 3$, $3n \le \sum \deg(v) = 2(25) = 50$, so $n \le \lfloor 50/3 \rfloor = 16$.",
        [
            ("Bound vertices using degree sum", r"$3n \le 2|E| = 50 \implies n \le 16$ (realizable by e.g. fourteen deg-3 vertices + two deg-4 vertices in a simple graph)."),
        ],
    ),
    "gate-2017-cs2-q47": sol(
        15, "easy", 2, 60, "Extracting coefficients of $(1+z)(1-z)^{-3}$.",
        r"Use $[z^n](1-z)^{-3} = \binom{n+2}{2}$, then expand $(1+z)\sum \binom{n+2}{2} z^n$.",
        r"$a_n = \binom{n+2}{2} + \binom{n+1}{2} = (n+1)^2$, giving $a_3 - a_0 = 16 - 1 = 15$.",
        [
            ("Compute $a_0$ and $a_3$", r"$[z^0]\frac{1+z}{(1-z)^3} = 1$; $[z^3]\frac{1+z}{(1-z)^3} = \binom{5}{2} + \binom{4}{2} = 10 + 6 = 16 \implies 16 - 1 = 15$."),
        ],
    ),
    "gate-2016-cs1-q11": sol(
        11, "easy", 2, 75, "De Morgan simplification of propositional number condition.",
        r"$\neg((p \Rightarrow q) \land (\neg r \lor \neg s))$ is TRUE iff EITHER $p \land \neg q$ is TRUE OR $r \land s$ is TRUE!",
        r"By De Morgan's law, the expression equals $(p \land \neg q) \lor (r \land s)$. No number $x \ge 2$ is simultaneously prime ($s$) and a perfect square ($r$), so $r\land s$ is always false. For $p \land \neg q$, we need $x \in \{8,9,10,11,12\}$ and NOT composite, uniquely picking $x = 11$.",
        [
            ("Simplify negated conjunction", r"$\neg((p\Rightarrow q)\land(\neg r\lor\neg s)) \equiv (p \land \neg q) \lor (r \land s)$."),
            ("Evaluate predicates", r"$r \land s$ is impossible (squares $\ge 4$ aren't prime). Non-composite in $\{8,9,10,11,12\}$ is $x = 11$."),
        ],
    ),
    "gate-2016-cs1-q12": sol(
        "B", "easy", 1, 45, "Fibonacci recurrence for bitstrings without consecutive 1s.",
        r"Split valid $n$-bit strings by last bit $0$ (any $(n-1)$-bit valid prefix) or ending in $01$ (any $(n-2)$-bit valid prefix).",
        r"Strings ending in $0$ give $a_{n-1}$ choices, and strings ending in $1$ must end in $01$, giving $a_{n-2}$ choices: $a_n = a_{n-1} + a_{n-2}$ (**B**).",
        [
            ("Partition by suffix", r"Suffix $0$: $a_{n-1}$; suffix $01$: $a_{n-2}$. Total $a_n = a_{n-1} + a_{n-2}$ (**B**)."),
        ],
    ),
    "gate-2016-cs1-q37": sol(
        198, "medium", 2, 75, "Telescoping polynomial recurrence $\\sum (6k^2+2k)$.",
        r"Unroll $a_{99} = a_1 + \sum_{k=2}^{99}(6k^2+2k) = 6\sum_{k=1}^{99}k^2 + 2\sum_{k=1}^{99}k$ (since $a_1 = 8 = 6(1)^2+2(1)$!).",
        r"Notice $a_1 = 8 = 6(1)^2 + 2(1)$, so $a_{99} = 6\frac{99\cdot 100\cdot 199}{6} + 2\frac{99\cdot 100}{2} = 99\cdot 100(199+1) = 198 \times 10^4$, giving $K = 198$.",
        [
            ("Recognize $a_1 = 6(1)^2+2(1)$", r"$a_{99} = \sum_{k=1}^{99}(6k^2+2k) = 99(100)(199) + 99(100) = 9900 \times 200 = 198 \times 10^4 \implies K = 198$."),
        ],
    ),
    "gate-2016-cs1-q38": sol(
        2, "medium", 3, 120, "Equivalence classes under $f(n)=f(n/2)$ and $f(n)=f(n+5)$.",
        r"Notice divisibility by $5$ is invariant under both $n \leftrightarrow n/2$ (even) and $n \leftrightarrow n+5$ (odd)!",
        r"Using $f(n)=f(2n)$ and $f(n)=f(n+5)$ for odd $n$: every non-multiple of $5$ connects in a chain back to $f(1)$ (e.g. $f(1)=f(6)=f(3)=f(8)=f(4)=f(2)=f(1)$, $f(7)=f(12)=f(6)$, etc.), while every multiple of $5$ connects to $f(5)$. Since no transition crosses between multiples and non-multiples of $5$, $f$ takes at most $2$ distinct values.",
        [
            ("Trace invariant mod 5", r"Halving an even $n$ preserves $5 \mid n$, and adding $5$ preserves $5 \mid n$, so multiples of $5$ never mix with non-multiples."),
            ("Show 2 classes collapse internally", r"Any multiple of $5$ reduces by $2$ until $5\cdot\text{odd}$, where $5k \to 5k+5$ (even) $\to \frac{5(k+1)}{2} \to \dots$ reaches $5$. Similarly every non-multiple reduces below $10$ into $f(1)$, allowing $|R| \le 2$."),
        ],
    ),
    "gate-2016-cs2-q11": sol(
        4, "easy", 1, 45, "Modus ponens implications count.",
        r"$P \land (P \Rightarrow Q)$ simplifies directly to $P \land Q$. Check which of (i)-(v) hold whenever BOTH $P$ and $Q$ are true.",
        r"Since $P \land (P \Rightarrow Q) \equiv P \land Q$, expressions (ii) $Q$, (iii) $\text{true}$, (iv) $P\lor Q$, and (v) $\neg Q \lor P$ are all necessarily true whenever $P \land Q$ is true—$4$ expressions.",
        [
            ("Reduce premise to $P \\land Q$", r"When $P=Q=T$: (i) $F$, (ii) $T$, (iii) $T$, (iv) $T$, (v) $T$: $4$ expressions are implied."),
        ],
    ),
    "gate-2016-cs2-q13": sol(
        4, "easy", 1, 30, "Four Color Theorem.",
        r"By the Four Color Theorem, how many colors suffice to properly vertex-color any planar graph?",
        r"Every loopless planar graph is 4-colorable (and $K_4$ requires $4$ colors), so the minimum sufficient number is $4$.",
        [
            ("Apply Four Color Theorem", r"Four colors always suffice and $K_4$ requires $4$."),
        ],
    ),
    "gate-2016-cs2-q36": sol(
        "B", "easy", 2, 60, "Coordinate-wise disjunction $(a\\le c \\lor b\\le d)$.",
        r"$(a,b)R(a,b)$ checks reflexivity; try $(3,1)R(2,2)R(1,3)$ vs $(3,1)R(1,3)$ for transitivity!",
        r"$a \le a$ holds everywhere, so $R$ is reflexive ($P$ true). However $(2,3)R(4,1)$ holds ($2\le 4$) and $(4,1)R(1,2)$ holds ($1\le 2$), yet $(2,3)R(1,2)$ fails ($2>1$ and $3>2$), so $Q$ is false (**B**).",
        [
            ("Check reflexivity ($P$)", r"$a \le a$ holds, so $(a,b)R(a,b)$ is always true."),
            ("Construct transitivity counterexample ($Q$)", r"$(2,3)R(4,1)$ (since $2\le 4$) and $(4,1)R(1,2)$ (since $1\le 2$), yet $(2,3) \not R (1,2)$ since $2 > 1$ and $3 > 2$ (**B**)."),
        ],
    ),
    "gate-2016-cs2-q37": sol(
        "D", "medium", 2, 75, "Quantifier distribution error ($\\forall(p\\lor q) \\not\\Rightarrow \\forall p \\lor \\forall q$).",
        r"Test $\forall x(p(x)\lor q(x)) \Rightarrow (\forall x p(x) \lor \forall x q(x))$ on integers with $p=$ 'even' and $q=$ 'odd'.",
        r"While every integer is even or odd ($\forall x(p(x)\lor q(x))$ true), it is false that all integers are even or all are odd, making (D) invalid.",
        [
            ("Countermodel for (D)", r"Over $\mathbb{Z}$, $p(x)=$ even, $q(x)=$ odd makes antecedent true and consequent false (**D**)."),
        ],
    ),
    "gate-2016-cs2-q38": sol(
        "B", "medium", 3, 90, "Handshaking parity on bipartite edges between $S$ and $U\\setminus S$.",
        r"Consider the induced subgraph on $S$ (size 9, odd!): can every vertex in $S$ have degree $3$ INSIDE $S$? No ($9 \times 3 = 27$ odd!), so an ODD number of edges cross between $S$ and $U\setminus S$!",
        r"Summing all reaction edges incident to the $9$ compounds in $S$ gives $9 \times 3 = 27$ (odd). Every internal edge inside $S$ contributes $2$ to this sum, so an odd number of reaction edges must cross into $U\setminus S$, forcing the sum of degrees in $U\setminus S$ to be odd—at least one compound in $U\setminus S$ must have odd degree (**II only**).",
        [
            ("Parity of crossing edges", r"$\sum_{u\in S}\deg(u) = 9\times 3 = 27 = 2|E(S)| + |E(S, U\setminus S)| \implies |E(S, U\setminus S)|$ is odd."),
            ("Parity of vertices in $U\\setminus S$", r"$\sum_{v\in U\setminus S}\deg(v) = 2|E(U\setminus S)| + |E(S, U\setminus S)|$ is odd, so at least one $v \in U\setminus S$ has odd degree (II always true, I and III need not hold, **B**)."),
        ],
    ),
    "gate-2016-cs2-q39": sol(
        4, "easy", 2, 60, "Fermat's Little Theorem mod 17.",
        r"Reduce $13^{99} = 13^{16\cdot 6 + 3} \equiv (-4)^3 \pmod{17}$ since $13^{16} \equiv 1 \pmod{17}$.",
        r"Since $17$ is prime, $13^{16} \equiv 1 \pmod{17}$. Hence $13^{99} \equiv 13^3 \equiv (-4)^3 = -64 \equiv 4 \pmod{17}$.",
        [
            ("Reduce exponent mod 16", r"$99 = 16 \times 6 + 3 \implies 13^{99} \equiv 13^3 \pmod{17}$."),
            ("Compute $(-4)^3 \\bmod 17$", r"$-64 = -4(17) + 4 \equiv 4 \pmod{17}$."),
        ],
    ),
    "gate-2015-cs1-q11": sol(
        "A", "easy", 2, 60, "Rational function algebra.",
        r"Substitute $g(x)=1-x$ and $h(x)=\frac{x}{x-1}$ directly into $g(h(x))$ and $h(g(x))$.",
        r"$g(h(x)) = 1 - \frac{x}{x-1} = \frac{-1}{x-1}$ and $h(g(x)) = \frac{1-x}{(1-x)-1} = \frac{1-x}{-x}$, whose ratio $\frac{-1/(x-1)}{(1-x)/(-x)} = \frac{-x}{(x-1)^2} = \frac{h(x)}{g(x)}$.",
        [
            ("Evaluate $g(h(x))$ and $h(g(x))$", r"$g(h(x)) = \frac{-1}{x-1}$ and $h(g(x)) = \frac{1-x}{-x} = \frac{x-1}{x}$."),
            ("Form ratio and compare options", r"$\frac{g(h(x))}{h(g(x))} = \frac{-x}{(x-1)^2} = \frac{x/(x-1)}{1-x} = \frac{h(x)}{g(x)}$ (**A**)."),
        ],
    ),
    "gate-2015-cs1-q19": sol(
        "C", "easy", 1, 45, "Biconditional equivalence.",
        r"Recall $(p \leftrightarrow q)$ is TRUE when $p$ and $q$ match, whereas (C) is XOR ($p \oplus q$).",
        r"(A), (B), and (D) are standard forms of $p \leftrightarrow q$ (XNOR), while (C) $(\neg p \land q) \lor (p \land \neg q)$ is exclusive-OR (XOR), the negation of $p \leftrightarrow q$ (**C**).",
        [
            ("Identify XOR expression", r"$(\neg p \land q) \lor (p \land \neg q)$ evaluates to TRUE when $p \neq q$, so it is NOT equivalent to $p \leftrightarrow q$ (**C**)."),
        ],
    ),
    "gate-2015-cs1-q20": sol(
        "C", "easy", 1, 45, "Elements vs subsets of power set $2^A$.",
        r"A subset $S \subseteq A$ is an ELEMENT ($\in$) of $2^A$, while the empty set $\emptyset$ is BOTH an element and a subset ($\subseteq$) of every power set.",
        r"$\emptyset \in 2^A$ (I true), $\emptyset \subseteq 2^A$ (II true, true for any set), $\{5,\{6\}\} \subseteq A \implies \{5,\{6\}\} \in 2^A$ (III true). However $\{5,\{6\}\}$ has elements $5$ and $\{6\}$, neither of which is a subset of $A$ (IV false), giving I, II, III (**C**).",
        [
            ("Test membership vs inclusion in $2^A$", r"Since $\{5,\{6\}\} \subseteq A$, it belongs as an element of $2^A$ (III true), NOT as a subset of $2^A$ because $5 \notin 2^A$ (IV false). Also $\emptyset \in 2^A$ and $\emptyset \subseteq 2^A$ (**C**)."),
        ],
    ),
    "gate-2015-cs1-q40": sol(
        "A", "easy", 1, 45, "Properties of XOR ($\\neq$ on $\\{0,1\\}$).",
        r"Identify $\neq$ on $\{0,1\}$ as addition mod 2 (XOR): $p \oplus q$.",
        r"XOR on $\{0,1\}$ is addition modulo $2$, which is both commutative and associative (**A**).",
        [
            ("Recognize XOR = mod-2 addition", r"$p \neq q$ matches $(p+q)\bmod 2$, inheriting both commutativity and associativity (**A**)."),
        ],
    ),
    "gate-2015-cs1-q42": sol(
        "D", "hard", 4, 150, "Distributivity failures inside non-distributive lattice $M_3$.",
        r"$M_3$ is NOT distributive ($q \lor (r \land s) = q \neq t = (q\lor r)\land(q\lor s)$), so $P_r < 1$; check $x \in \{p, t\}$ and identical pairs to bound $P_r > 1/5$!",
        r"Because $q \lor (r \land s) = q \lor p = q$ while $(q\lor r)\land(q\lor s) = t \land t = t$, distributivity fails ($P_r < 1$). Whenever $x = p$ ($25$ triples), $x = t$ ($25$ triples), or $y = z$ ($25$ triples), the identity holds trivially: at least $25+25=50 > 25 = 125/5$ triples satisfy it, proving $\frac{1}{5} < P_r < 1$ (**D**).",
        [
            ("Disprove $P_r = 1$", r"Taking $(x,y,z) = (q,r,s)$ gives $q \lor (r \land s) = q \lor p = q$ vs $(q\lor r)\land(q\lor s) = t \land t = t$, so $P_r < 1$."),
            ("Bound $P_r > 1/5$", r"All $25$ triples with $x=p$ satisfy $p \lor (y\land z) = y\land z = (p\lor y)\land(p\lor z)$, and all $25$ triples with $x=t$ give $t=t$, totaling $\ge 50/125 > 1/5$ (**D**). (Exact count is $119/125$.)"),
        ],
    ),
    "gate-2015-cs1-q44": sol(
        24, "easy", 2, 60, "Euler's formula on 3-regular face planar graph (triangulation).",
        r"Each face has $3$ edges, and every edge borders $2$ faces (counted across both sides), so $3f = 2e$. Combine with $v - e + f = 2$.",
        r"Using $3f = 2e$ ($f = \frac{2}{3}e$) in Euler's formula $10 - e + \frac{2}{3}e = 2$ gives $\frac{1}{3}e = 8 \implies e = 24$.",
        [
            ("Relate faces and edges", r"$3f = 2e \implies f = \frac{2}{3}e$."),
            ("Substitute in $v - e + f = 2$", r"$10 - e + \frac{2}{3}e = 2 \implies e = 24$."),
        ],
    ),
    "gate-2015-cs1-q45": sol(
        "A", "medium", 2, 75, "Recurrence for bitstrings containing '11'.",
        r"Split valid $n$-bit strings by starting bit ($0$: $a_{n-1}$ ways; $10$: $a_{n-2}$ ways; $11$: ALL $2^{n-2}$ continuations contain '11'!).",
        r"Prefix $0$ requires '11' in remaining $n-1$ bits ($a_{n-1}$); prefix $10$ requires '11' in remaining $n-2$ bits ($a_{n-2}$); prefix $11$ already contains consecutive $1$s regardless of the trailing $n-2$ bits ($2^{n-2}$): $a_n = a_{n-1} + a_{n-2} + 2^{n-2}$ (**A**).",
        [
            ("Partition by prefix", r"Case 0: $a_{n-1}$; Case 10: $a_{n-2}$; Case 11: $2^{n-2}$ (all completions qualify). Total $a_n = a_{n-2} + a_{n-1} + 2^{n-2}$ (**A**)."),
        ],
    ),
    "gate-2015-cs2-q11": sol(
        "C", "easy", 1, 45, "Hypothetical syllogism via contrapositive.",
        r"Take the contrapositive of S1 ($C \to \neg E$ gives $E \to \neg C$) and chain with S2 ($K \to E$).",
        r"From S2 ($K \to E$) and the contrapositive of S1 ($E \to \neg C$), chaining yields $K \to \neg C$: 'If a person is kind, he is not known to be corrupt' (**C**).",
        [
            ("Chain implications", r"S2: $K \to E$. S1 contrapositive: $E \to \neg C$. Combined: $K \to \neg C$ (**C**)."),
        ],
    ),
    "gate-2015-cs2-q12": sol(
        2048, "easy", 1, 30, "Power set cardinality $2^{11}$.",
        r"Count elements in $\{0, 1, \dots, 10\}$ first ($11$ elements, not $10$!).",
        r"The set $\{0,1,\dots,10\}$ contains $11$ elements, so its power set has cardinality $2^{11} = 2048$.",
        [
            ("Compute $2^{|S|}$", r"$|\{0,1,\dots,10\}| = 11 \implies |2^S| = 2^{11} = 2048$."),
        ],
    ),
    "gate-2015-cs2-q13": sol(
        "D", "easy", 1, 45, "Properties of distinct-coprime-complement relation.",
        r"Can $(a,a) \in R$ if $a$ and $b$ must be distinct? Check $(2, 6)$ and $(6, 3)$ vs $(2, 3)$ for transitivity.",
        r"Because $(a,b)\in R$ requires $a \neq b$, $R$ is irreflexive (not reflexive). $\gcd(a,b)>1$ is symmetric ($R$ is symmetric), while $(2,6),(6,3)\in R$ yet $(2,3)\notin R$ fails transitivity (**D**).",
        [
            ("Verify each axiom", r"Not reflexive ($a=b$ excluded); symmetric ($\gcd(a,b)=\gcd(b,a)$); not transitive ($2R6$ and $6R3$, yet $\gcd(2,3)=1$) (**D**)."),
        ],
    ),
    "gate-2015-cs2-q14": sol(
        36, "easy", 1, 45, "Number of positive divisors via prime factorization.",
        r"Factor $2100 = 21 \times 100 = 2^2 \cdot 3^1 \cdot 5^2 \cdot 7^1$.",
        r"The prime factorization $2100 = 2^2 \cdot 3^1 \cdot 5^2 \cdot 7^1$ yields $(2+1)(1+1)(2+1)(1+1) = 3 \times 2 \times 3 \times 2 = 36$ divisors.",
        [
            ("Factorize 2100", r"$2100 = 2^2 \cdot 3^1 \cdot 5^2 \cdot 7^1$."),
            ("Multiply $(e_i+1)$", r"$(2+1)(1+1)(2+1)(1+1) = 36$."),
        ],
    ),
    "gate-2015-cs2-q58": sol(
        36, "easy", 2, 60, "Counting surjective functions $S_4 \\to S_3$.",
        r"Use inclusion-exclusion: $3^4 - \binom{3}{1}2^4 + \binom{3}{2}1^4$.",
        r"Surjections from a 4-element set onto a 3-element set count $3^4 - 3(2^4) + 3(1^4) = 81 - 48 + 3 = 36$ (equivalently $3! \cdot S(4,3) = 6 \times 6 = 36$).",
        [
            ("Apply PIE for onto functions", r"$3^4 - \binom{3}{1}2^4 + \binom{3}{2}1^4 = 81 - 48 + 3 = 36$."),
        ],
    ),
    "gate-2015-cs2-q59": sol(
        0.95, "easy", 1, 45, "Probability a random map $2 \\to 20$ is injective.",
        r"There are $20 \times 19$ injective functions out of $20^2$ total functions.",
        r"Total functions $= 20^2 = 400$; injective functions $= 20 \times 19 = 380$; probability $= \frac{380}{400} = \frac{19}{20} = 0.95$.",
        [
            ("Compute ratio", r"$\frac{20 \times 19}{20 \times 20} = \frac{19}{20} = 0.95$."),
        ],
    ),
    "gate-2015-cs2-q61": sol(
        "D", "easy", 1, 45, "Vertex count congruence for self-complementary graphs.",
        r"For $G \cong \overline{G}$, $|E(G)|$ must equal half of $\binom{n}{2}$, forcing $4 \mid n(n-1)$.",
        r"Since $|E(G)| = |E(\overline{G})| = \frac{n(n-1)}{4}$ must be an integer and $\gcd(n, n-1)=1$, either $4 \mid n$ or $4 \mid (n-1)$, i.e. $n \equiv 0 \text{ or } 1 \pmod 4$ (**D**).",
        [
            ("Require integer edge count", r"$\frac{n(n-1)}{2}$ must be even $\implies 4 \mid n(n-1) \implies n \equiv 0 \pmod 4$ or $n \equiv 1 \pmod 4$ (**D**)."),
        ],
    ),
    "gate-2015-cs2-q62": sol(
        "B", "easy", 1, 45, "Characterization of cut edges (bridges).",
        r"Removing one edge from a simple cycle leaves its endpoints still connected via the remaining cycle path.",
        r"Every edge on a simple cycle cannot be a bridge because deleting it still leaves the rest of the cycle connecting its two endpoints (**B**).",
        [
            ("Check each option", r"(A) false (every edge of a tree is a bridge); (**B**) true; (C) false ($K_3$ has no bridges); (D) false (e.g. a triangle joined by a single bridge edge to a vertex)."),
        ],
    ),
    "gate-2015-cs2-q63": sol(
        "C", "medium", 2, 75, "Predicate calculus propositional equivalence inside quantifiers.",
        r"Notice $A \to B \equiv \neg A \lor B$; look at the top-level connective in (C) vs quantifier reversal in (A), (D).",
        r"In (C), rewriting $P(x,y) \to R(x,y)$ as $\neg P(x,y) \lor R(x,y)$ makes the two sides identical propositional equivalents (hence tautology, **C**). (A) fails $\forall\exists$ vs $\exists\forall$; (B) fails when $R(x,y)=F$ for all $y$; (D) mixes order of universal predicates ($x<y$).",
        [
            ("Compare all options", r"By $P \to R \equiv \neg P \lor R$, both sides of the biconditional in (**C**) evaluate identically across every interpretation (**C**)."),
        ],
    ),
    "gate-2015-cs3-q12": sol(
        "D", "easy", 2, 60, "De Morgan identity on set differences.",
        r"Check $X \setminus Y = X \cap Y'$ vs $Y' \setminus X' = Y' \cap (X')'$.",
        r"Because $(X')' = X$, $Y' \setminus X' = Y' \cap X = X \cap Y' = X \setminus Y$ holds identically for all subsets $X, Y \subseteq S$ (**D**).",
        [
            ("Expand set difference", r"$Y' \setminus X' = Y' \cap (X')' = Y' \cap X = X \setminus Y$ (**D**)."),
        ],
    ),
    "gate-2015-cs3-q25": sol(
        15, "easy", 1, 45, r"Non-decreasing 4-digit numbers from $\{1,2,3\}$.",
        r"Choosing $4$ digits with repetition from $3$ options (and then sorting them non-decreasingly) is $\binom{4+3-1}{4}$.",
        r"Each non-decreasing 4-tuple from $\{1,2,3\}$ corresponds uniquely to counts $(c_1, c_2, c_3) \ge 0$ summing to $4$, giving $\binom{4+3-1}{3-1} = \binom{6}{2} = 15$.",
        [
            ("Stars and bars", r"$\binom{4+3-1}{3-1} = \binom{6}{2} = 15$."),
        ],
    ),
    "gate-2015-cs3-q26": sol(
        "A", "medium", 2, 75, "Knights-and-knaves biconditional truth table.",
        r"Test both cases: Type 1 (truth-teller, so his reply is TRUE) and Type 2 (liar, so his reply is FALSE).",
        r"Let $H$ denote 'the result is head' and $T$ denote 'I am telling the truth' (Type 1). The claim is $H \leftrightarrow T$. If Type 1 ($T=1$), the claim must hold true, forcing $H=1$ (Head). If Type 2 ($T=0$), the claim must be false, so $H \leftrightarrow 0$ is false $\implies H=1$ (Head) as well (**A**).",
        [
            ("Case Type 1 ($T=\\text{True}$)", r"His statement $H \leftrightarrow T$ must be true, so $H = \text{True}$ (head)."),
            ("Case Type 2 ($T=\\text{False}$)", r"His statement $H \leftrightarrow F$ must be false, forcing $H \neq F$, i.e. $H = \text{True}$ (head) (**A**)."),
        ],
    ),
    "gate-2015-cs3-q60": sol(
        "C", "easy", 2, 60, "Ordered-pair relation $p-s = q-r$.",
        r"Check reflexivity $((p,q),(p,q))$ ($p-q = q-p$?) and symmetry ($p-s=q-r \iff r-q=s-p$?).",
        r"For reflexivity we need $p-q = q-p \iff p=q$, which fails for $(1,2)$ (not reflexive). For symmetry, if $p-s = q-r$, negating gives $s-p = r-q$, i.e. $r-q = s-p$, so $((r,s),(p,q)) \in R$ (symmetric, **C**).",
        [
            ("Test reflexive & symmetric", r"$((1,2),(1,2))\notin R$ since $1-2 \neq 2-1$ (not reflexive). Rearranging $p-s=q-r \iff r-q=s-p$ proves symmetry (**C**)."),
        ],
    ),
}
