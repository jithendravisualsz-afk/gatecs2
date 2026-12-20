"""Discrete Mathematics original solutions Part 1: 2020-2026 (50 questions)."""

from dm_sol_helper import sol

SOLS_PART1 = {
    "gate-2026-cs1-q47": sol(
        ["A"], "hard", 4, 150, "Minimum vertex cover membership constraint.",
        r"If $v \notin S$, then $S$ must cover all edges incident to $v$ by picking every neighbor of $v$.",
        r"Since $|S| = k$, if a vertex $v$ has degree $\ge k+1$ and $v \notin S$, every one of its $\ge k+1$ distinct neighbors would have to lie in $S$, contradicting $|S|=k$. Counterexamples exist for (B), (C), and (D) (for example, any vertex of $K_k$ attached to a star can be omitted if all its edges are covered by its neighbors, or vertices on paths/cycles can alternate out of $S$).",
        [
            ("Test Option (A)", r"Suppose $v \notin S$. To cover every edge incident to $v$, every neighbor of $v$ must belong to $S$, forcing $|S| \ge \deg(v) \ge k+1$, a contradiction. Thus $v \in S$ (**A** holds)."),
            ("Eliminate (B)-(D)", r"(B) $P_{k+2}$ has vertices on a path of length $k+1$ that can alternate outside $S$; (C) an even cycle allows alternating vertices outside $S$; (D) taking $K_k$ plus a disjoint edge gives min vertex cover size $(k-1)+1=k$, where any one clique vertex can be left out by picking the other $k-1$ clique vertices plus one endpoint of the disjoint edge."),
        ],
    ),
    "gate-2026-cs1-q55": sol(
        ["B", "C"], "medium", 3, 120, "Bipartite characterization and linear-time BFS check.",
        r"A graph is $2$-colorable if and only if it is bipartite (has no odd-length cycles), testable by BFS/DFS in $\Theta(|V|+|E|)$.",
        r"$2$-colorable graphs are precisely bipartite graphs: they contain no odd cycles (A false), may contain even cycles such as $C_4$ (B true), and 2-coloring via BFS/DFS runs in optimal $\Theta(|V|+|E|)$ time on adjacency lists (C true, D false).",
        [
            ("Characterize 2-colorable graphs", r"$G$ is 2-colorable $\iff G$ has no cycles of odd length. Even cycles like $C_4$ are 2-colorable, so (A) is false and (B) is true."),
            ("Check optimal algorithm time", r"Running BFS/DFS greedily assigns alternating colors $0$ and $1$ and checks every edge in $\Theta(|V|+|E|)$ time, which is optimal since every vertex and edge may need inspection (**C** true, **D** false)."),
        ],
    ),
    "gate-2026-cs1-q57": sol(
        34, "medium", 3, 120, "Fibonacci recurrence for matchings in a path graph.",
        r"Let $M_n$ count matchings (including the empty matching) on $P_n$. Either vertex $v_n$ is unmatched ($M_{n-1}$ ways) or matched to $v_{n-1}$ ($M_{n-2}$ ways).",
        r"Matchings on $P_n$ satisfy $M_n = M_{n-1} + M_{n-2}$ with $M_1 = 1$, $M_2 = 2$. Computing upward gives $M_3=3, M_4=5, M_5=8, M_6=13, M_7=21, M_8=34$.",
        [
            ("Set base cases", r"$M_1 = 1$ (empty matching) and $M_2 = 2$ (empty matching or the single edge)."),
            ("Apply recurrence $M_n = M_{n-1} + M_{n-2}$", r"$M_3=3, M_4=5, M_5=8, M_6=13, M_7=21, M_8=34$."),
        ],
        [r"Forgetting the empty matching or starting $P_1$ at $0$ instead of $1$."],
    ),
    "gate-2026-cs2-q11": sol(
        "A", "easy", 2, 60, "FOL translation of unique sink in knows-relation.",
        r"Translate 'there is a person $y$' first as $\exists y$, then universally quantify every other person $x \neq y$.",
        r"Statement asserts existence of $y$ such that for every $x \neq y$, $x$ knows $y$ ($M(x,y)$) and $y$ does not know $x$ ($\neg M(y,x)$): $(\exists y)(\forall x)((x \neq y) \to (M(x,y) \land \neg M(y,x)))$.",
        [
            ("Choose outer quantifier", r"'There is a person $y$' fixes one $y$ outside the $\forall x$ loop: $(\exists y)(\forall x)\dots$."),
            ("Exclude self-reference", r"For every $x \neq y$, both $M(x,y)$ and $\neg M(y,x)$ hold, matching (**A**)."),
        ],
    ),
    "gate-2026-cs2-q26": sol(
        ["A", "B", "C"], "medium", 3, 105, "Properties of square-product equivalence relation.",
        r"Write every integer modulo squares by its square-free kernel: $xy$ is a square iff $x$ and $y$ have the same square-free part.",
        r"Because $xy$ is a perfect square iff $x$ and $y$ share identical square-free prime factor parities, $R$ partitions $\{1,\dots,10\}$ into equivalence classes (e.g. $\{1,4,9\}$, $\{2,8\}$), making $R$ reflexive, symmetric, and transitive, while $(1,4),(4,1)\in R$ prevents antisymmetry.",
        [
            ("Verify equivalence properties", r"$x \cdot x = x^2$ (reflexive, **A**); $xy = k^2 \implies yx = k^2$ (symmetric, **B**); if $xy=a^2, yz=b^2$ then $xz = (ab/y)^2 \in \mathbb{Z}$ so $xz$ is a square (transitive, **C**)."),
            ("Rule out antisymmetry", r"Both $(1,4)$ and $(4,1)$ satisfy $1\cdot 4 = 2^2$ with $1 \neq 4$, so (D) is false."),
        ],
    ),
    "gate-2025-cs1-q17": sol(
        "D", "easy", 2, 60, "Surjectivity of function composition.",
        r"When $f \circ g$ is onto, $g$ only needs to hit a subset of $B$ on which $f$ already achieves full image $C$.",
        r"Consider $A=\{1\}, B=\{1,2\}, C=\{1\}$ with $g(1)=1$ and $f(1)=f(2)=1$: $f$ and $f\circ g$ are onto, yet $g$ is not onto; taking $A=\{1,2\}, B=C=\{1\}$ with constant $g$ shows $g$ need not be one-to-one either.",
        [
            ("Check onto counterexample", r"$A=\{1\}, B=\{1,2\}, C=\{1\}$ with $g(1)=1, f(1)=f(2)=1$: both $f$ and $f\circ g$ are onto, but $g$ misses $2$."),
            ("Check one-to-one counterexample", r"$A=\{1,2\}, B=C=\{1\}$ with $g(1)=g(2)=1, f(1)=1$: both $f$ and $f\circ g$ are onto, yet $g$ is not one-to-one (**D**)."),
        ],
    ),
    "gate-2025-cs1-q30": sol(
        195, "easy", 2, 60, "Complementary counting on ternary strings.",
        r"Subtract the strings of length $5$ having NO two adjacent identical symbols from $3^5$.",
        r"Total ternary strings of length $5$ is $3^5 = 243$. Strings without consecutive repeats have $3$ choices for position 1 and $2$ choices for each of positions $2\dots 5$: $3 \cdot 2^4 = 48$, leaving $243 - 48 = 195$.",
        [
            ("Count total strings", r"$3^5 = 243$."),
            ("Subtract no-adjacent-repeat strings", r"$3 \times 2 \times 2 \times 2 \times 2 = 48$, so $243 - 48 = 195$."),
        ],
    ),
    "gate-2025-cs1-q48": sol(
        ["B", "D"], "medium", 3, 120, "FOL uniqueness quantifier equivalences.",
        r"Break 'everyone has exactly one mother' into existence ($\exists y$) AND uniqueness ($\forall z\,(z \neq y \to \neg mother(z,x))$).",
        r"(B) explicitly pairs existence with universal uniqueness; (D) rewrites $\forall z\,(z\neq y \to \neg mother(z,x))$ cleanly as $\neg\exists z\,(z\neq y \land mother(z,x))$. (A) allows multiple mothers, while (C) holds vacuously if someone has $0$ mothers and fails to forbid multiple mothers.",
        [
            ("Check (B) and (D)", r"Notice $\forall z(noteq(z,y) \to \neg mother(z,x)) \equiv \neg \exists z(noteq(z,y) \land mother(z,x))$, so (**B**) and (**D**) both assert $\exists! y\, mother(y,x)$."),
            ("Eliminate (A) and (C)", r"(A) merely demands one non-mother $z$; (C) is vacuous if $\forall y\,\neg mother(y,x)$ and fails uniqueness (**B**, **D**)."),
        ],
    ),
    "gate-2025-cs1-q49": sol(
        ["B"], "easy", 2, 60, "Monoid vs group over non-negative integers.",
        r"Addition on $A=\{0,1,2,\dots\}$ is commutative and associative with identity $0$, but strictly positive outputs lack additive inverses in $A$.",
        r"Pointwise addition $(f_1\odot f_2)(n) = f_1(n)+f_2(n)$ inherits associativity and commutativity from $(\mathbb{Z}_{\ge 0}, +)$, has identity $f(n)\equiv 0$, yet nonzero functions lack inverses because $A$ contains no negative integers, making $(F, \odot)$ an Abelian monoid (**B**).",
        [
            ("Verify closure, associativity, commutativity, and identity", r"Sum of non-negative integers is non-negative, addition is commutative and associative, and $z(n)=0$ acts as identity."),
            ("Check inverses", r"If $f(0) = 1$, no $g \in F$ can give $1 + g(0) = 0$ since $g(0) \ge 0$. Thus it is an Abelian monoid, not a group (**B**)."),
        ],
    ),
    "gate-2025-cs2-q15": sol(
        "A", "easy", 1, 45, "Principle of mathematical induction over $\\mathbb{N}$.",
        r"Recall the standard induction schema starting at $0$: $P(0) \land \forall x(P(x) \Rightarrow P(x+1)) \Rightarrow \forall x\,P(x)$.",
        r"(A) is ordinary mathematical induction on $\mathbb{N}=\{0,1,2,\dots\}$. (D) misses $0\dots 999$; (B) does not advance past $0$; (C) only covers $0\dots 1000$.",
        [
            ("Verify standard induction", r"If $P(0)$ holds and $P(x)\Rightarrow P(x+1)$ for every $x \in \mathbb{N}$, then $P(0), P(1), P(2), \dots$ all hold (**A**)."),
        ],
    ),
    "gate-2025-cs2-q42": sol(
        ["B", "C"], "medium", 3, 90, "Boolean lattice $(2^n, \\subseteq)$ order properties.",
        r"Identify $(\mathcal{F}, \preceq)$ as isomorphic to the power set lattice $(\mathcal{P}(\{1,\dots,n\}), \subseteq)$.",
        r"Pointwise $\le$ on $\{0,1\}^n$ is reflexive, antisymmetric, and transitive (a partial order, **B**), with componentwise $\max$ as join and $\min$ as meet (a lattice, **C**). It is not symmetric when $n \ge 1$ (A, D false).",
        [
            ("Check partial order axioms", r"$f \le f$, ($f \le g$ and $g \le f \implies f=g$), and ($f\le g \le h \implies f\le h$) hold pointwise (**B**)."),
            ("Check lattice meets and joins", r"For any $f,g$, $(f \lor g)(x) = \max(f(x),g(x))$ and $(f \land g)(x) = \min(f(x),g(x))$ lie in $\mathcal{F}$ (**C**)."),
        ],
    ),
    "gate-2024-cs1-q32": sol(
        2, "easy", 2, 60, "Bijection cardinality constraints.",
        r"Condition (i) says $|A|=|B|$; condition (ii) requires $|A|^2 = |A \cup B| \in [|A|, 2|A|]$.",
        r"Let $n = |A| = |B| \ge 1$. Then $n \le |A \cup B| \le 2n$, while $|A \times A| = n^2 = |A \cup B|$ forces $n \le n^2 \le 2n \implies 1 \le n \le 2$, yielding $2$ possible values.",
        [
            ("Apply bijection sizes", r"$|A|=|B|=n \ge 1$ and $n^2 = |A\times A| = |A\cup B|$."),
            ("Solve bounding inequality", r"Since $n \le |A\cup B| \le 2n$, $n^2 \le 2n \implies n \in \{1, 2\}$ (achieved by $A=B=\{1\}$ for $n=1$ and disjoint $|A|=|B|=2$ for $n=2$), giving $2$ values."),
        ],
    ),
    "gate-2024-cs1-q45": sol(
        ["C"], "hard", 4, 150, "Simultaneous BFS and DFS tree edge classification.",
        r"In any BFS tree $T$, every edge $(u,w)$ of $G$ satisfies $\text{depth}_T(w) \le \text{depth}_T(u) + 1$. Can a forward edge satisfy that?",
        r"A forward edge $(u,w)$ goes from an ancestor $u$ to a non-child descendant $w$, forcing $\text{depth}_T(w) \ge \text{depth}_T(u) + 2$, which would contradict $T$ being a shortest-path BFS tree (**C** true). Back edges and cross edges (to siblings/higher levels) can still occur.",
        [
            ("Apply BFS depth constraint", r"In a BFS tree rooted at $v$, every edge $(u,w) \in E(G)$ obeys $d(w) \le d(u) + 1$."),
            ("Check forward, back, and cross edges", r"A forward edge targets a strict grandchild or deeper ($d(w) \ge d(u)+2$), impossible (**C** true). Counterexample $v\to a\to b, b\to v$ has a back edge (A, D false); $v\to a, v\to b, a\to b$ visited $v\to b$ first then $v\to a$ has cross edge $a\to b$ (B false)."),
        ],
    ),
    "gate-2024-cs1-q51": sol(
        ["B", "C"], "medium", 3, 105, "Chromatic number bounds: independent set & edge minimum.",
        r"Partition $V$ into $k$ color classes (each an independent set) and verify at least one edge connects every pair of distinct color classes.",
        r"By pigeonhole principle across $k$ color classes summing to $n$, the largest color class has size $\ge n/k$ (**B**). Also, if two color classes had no edge between them, they could merge into $k-1$ colors, so at least $\binom{k}{2} = k(k-1)/2$ edges exist (**C**). Mycielski/odd-cycle graphs eliminate (A) and (D) ($C_5$ has $\chi=3$, clique $2$, max degree $2$).",
        [
            ("Verify (B) and (C)", r"$k$ independent color classes cover $n$ vertices $\implies$ some class has $\ge n/k$ vertices (**B**). Every pair of color classes must share $\ge 1$ edge or $\chi < k$, giving $\ge \binom{k}{2}$ edges (**C**)."),
            ("Rule out (A) and (D)", r"For $C_5$, $k=3$, yet there is no $K_3$ subgraph ((A) false) and every vertex has degree $2 < 3$ ((D) false)."),
        ],
    ),
    "gate-2024-cs1-q52": sol(
        ["B", "D"], "easy", 2, 75, "Associativity and distributivity of algebraic operations.",
        r"Substitute definitions directly: $a \diamond b = a + 2b$ and $a \square b = ab$.",
        r"Multiplication $\square$ is associative (**B**), and $a\square(b\diamond c) = a(b+2c) = ab + 2(ac) = (a\square b)\diamond (a\square c)$ (**D**), whereas $\diamond$ is neither associative nor distributive over multiplication.",
        [
            ("Check associativity", r"$(a \diamond b)\diamond c = a+2b+2c \neq a+2b+4c = a\diamond(b\diamond c)$ ((A) false). Multiplication is associative (**B** true)."),
            ("Check distributivity", r"$a\square(b\diamond c) = a(b+2c) = (ab)\diamond(ac)$ (**D** true), while $(b\diamond c)\square a = (b+2c)a = ab + 2ac$ also holds."),
        ],
    ),
    "gate-2024-cs1-q60": sol(
        60, "easy", 1, 30, "Forest components = vertices - edges.",
        r"A spanning forest with $k$ components on $n$ vertices contains exactly $n - k$ edges.",
        r"For $n = 100$ vertices and $40$ forest edges, the number of connected components is $100 - 40 = 60$.",
        [
            ("Apply forest formula", r"$|E_{\text{forest}}| = |V| - c \implies 40 = 100 - c \implies c = 60$."),
        ],
    ),
    "gate-2024-cs2-q12": sol(
        "A", "easy", 1, 30, "Propositional implication ('when $q$, then $\\neg p$').",
        r"'$A$ when $B$' translates logically to $B \to A$.",
        r"'Fail grade cannot be given ($\neg p$) when student scores $>50\%$ ($q$)' means $q \to \neg p$ (**A**).",
        [
            ("Translate condition clause", r"'When $q$, then $\neg p$' writes $q$ as the sufficient antecedent: $q \to \neg p$ (**A**)."),
        ],
    ),
    "gate-2024-cs2-q17": sol(
        "B", "hard", 4, 150, "Self-inverse adjacency matrices ($A^2 = I$).",
        r"Diagonal entry $(i,i)$ of $A^2$ equals the degree of vertex $i$! What does $A^2 = I$ force every vertex degree to be?",
        r"Since $(A^2)_{ii} = \deg(i)$ for an unweighted simple graph, $A^2 = I$ forces every vertex to have degree $1$, meaning $G$ is a disjoint union of isolated edges—a perfect matching.",
        [
            ("Interpret diagonal of $A^2$", r"For a simple undirected adjacency matrix $A$, $(A^2)_{ii} = \sum_j A_{ij}^2 = \deg(i)$."),
            ("Apply $A^2 = I$", r"$A^{-1} = A \implies A^2 = I \implies \deg(i) = 1$ for every vertex $i$, so $G$ is a 1-regular graph (a perfect matching, **B**)."),
        ],
    ),
    "gate-2024-cs2-q34": sol(
        5, "easy", 2, 60, "Linear extensions of a 4-element poset.",
        r"Place $3$ before both $2$ and $4$, and $1$ before $2$; count valid permutations of $\{1,2,3,4\}$.",
        r"Enumerating permutations of $\{1,2,3,4\}$ satisfying $1 \prec 2$, $3 \prec 2$, and $3 \prec 4$: either $(1,3,2,4)$, $(1,3,4,2)$, $(3,1,2,4)$, $(3,1,4,2)$, or $(3,4,1,2)$—exactly $5$ total orders.",
        [
            ("Check constraints", r"$3$ must precede both $2$ and $4$, and $1$ must precede $2$."),
            ("List all valid total orders", r"$(1,3,2,4), (1,3,4,2), (3,1,2,4), (3,1,4,2), (3,4,1,2)$ gives $5$."),
        ],
    ),
    "gate-2024-cs2-q60": sol(
        2, "medium", 3, 90, "2-colorability / bipartition of symmetric 8-vertex graph.",
        r"Assign color A and color B alternatingly around the outer 8-cycle and check whether every crossing chord links opposite colors.",
        r"Labeling outer vertices $0\dots 7$ sequentially, all edges along the 8-cycle and all eight crossing chords connect even-numbered vertices exclusively to odd-numbered vertices, so the graph is bipartite ($K_{4,4}$ minus a matching, isomorphic to $Q_3$) with chromatic number $2$.",
        [
            ("Alternate colors on outer 8-cycle", r"Color vertices $0,2,4,6$ with Color 1 and $1,3,5,7$ with Color 2."),
            ("Check all interior chords", r"Every vertical, horizontal, and diagonal chord links an even vertex to an odd vertex, so no edge is monochromatic and $\chi(G) = 2$ (there are edges so $\chi \ge 2$)."),
        ],
    ),
    "gate-2024-cs2-q63": sol(
        4, "easy", 2, 60, "Elements of order dividing 2 in product group.",
        r"Count self-inverses $(2x \equiv 0 \pmod{n})$ independently in $\mathbb{Z}_2$, $\mathbb{Z}_3$, and $\mathbb{Z}_4$, then multiply.",
        r"An element $(x,y,z)$ is its own inverse iff $2x \equiv 0 \pmod 2$ ($2$ choices: $0,1$), $2y \equiv 0 \pmod 3$ ($1$ choice: $0$), and $2z \equiv 0 \pmod 4$ ($2$ choices: $0,2$), giving $2 \times 1 \times 2 = 4$ elements.",
        [
            ("Solve $2g = 0$ per factor", r"$\mathbb{Z}_2$: $\{0,1\}$ ($2$); $\mathbb{Z}_3$: $\{0\}$ ($1$); $\mathbb{Z}_4$: $\{0,2\}$ ($2$)."),
            ("Multiply counts", r"$2 \times 1 \times 2 = 4$ self-inverse elements."),
        ],
    ),
    "gate-2023-cs-q15": sol(
        "A", "easy", 1, 45, "Closed form for Lucas recurrence.",
        r"Plug $n=1$ and $n=2$ into each option using $\frac{1+\sqrt{5}}{2} + \frac{1-\sqrt{5}}{2} = 1$.",
        r"Both $\alpha = \frac{1+\sqrt{5}}{2}$ and $\beta = \frac{1-\sqrt{5}}{2}$ satisfy $r^2 = r+1$, and $L_n = \alpha^n + \beta^n$ gives $L_1 = 1$ and $L_2 = \alpha + \beta + 2 = 3$, matching (**A**).",
        [
            ("Check characteristic roots", r"$r^2 - r - 1 = 0$ gives roots $\alpha, \beta = \frac{1 \pm \sqrt{5}}{2}$."),
            ("Verify initial terms", r"$\alpha^1+\beta^1 = 1 = L_1$, and $\alpha^2+\beta^2 = (\alpha+\beta)^2 - 2\alpha\beta = 1 - 2(-1) = 3 = L_2$ (**A**)."),
        ],
    ),
    "gate-2023-cs-q26": sol(
        ["B", "C"], "medium", 3, 90, "Predicate logic implication among quantified formulas.",
        r"We need formulas that force EVERY $x$ satisfying $P(x)$ to have at least one witness $y$ with $Q(x,y)$.",
        r"$\forall x\forall y\,Q(x,y)$ makes $Q(x,y)$ hold everywhere, proving Geetha's conjecture (**B**); $\exists y \forall x [P(x) \Rightarrow Q(x,y)]$ gives a single fixed $y$ working for all $x$, which also implies $\forall x[P(x)\Rightarrow \exists y\,Q(x,y)]$ (**C**). Options (A) and (D) only assert existence of one $x$.",
        [
            ("Check (B)", r"If $Q(x,y)$ holds for all $(x,y)$, every $x$ with $P(x)$ trivially has a $y$ satisfying $Q(x,y)$ (**B**)."),
            ("Check (C)", r"Choosing a universal witness $y_0$ valid for all $x$ gives a stronger $\exists\forall$ sentence that always implies $\forall\exists$ (**C**)."),
            ("Rule out (A), (D)", r"Both begin with $\exists x$, failing to guarantee anything for arbitrary integers $x$."),
        ],
    ),
    "gate-2023-cs-q48": sol(
        "D", "medium", 2, 75, "Block-separation permutation counting.",
        r"First pick the $2k$ slots in the permutation occupied by $A \cup B$: $\binom{n}{2k}$ ways. Now fill the first $k$ vs last $k$ of those slots!",
        r"Choose $2k$ positions out of $n$ for $A \cup B$ ($\binom{n}{2k}$ ways). Decide whether $A$ occupies the earlier $k$ slots and $B$ the later $k$ or vice-versa ($2$ ways), permute $A$ and $B$ internally ($(k!)^2$), and permute the remaining $n-2k$ elements ($(n-2k)!$), yielding $2\binom{n}{2k}(n-2k)!(k!)^2$.",
        [
            ("Choose positions for $A \\cup B$", r"$\binom{n}{2k}$ ways, and $2$ ways to order ($A$ before $B$, or $B$ before $A$)."),
            ("Arrange elements within blocks and outside", r"$(k!)^2$ arrangements for $A$ and $B$ within their slots, and $(n-2k)!$ for remaining elements: $2\binom{n}{2k}(n-2k)!(k!)^2$ (**D**)."),
        ],
    ),
    "gate-2023-cs-q49": sol(
        ["B", "C", "D"], "medium", 3, 90, "Quotient map induced by an onto function.",
        r"Notice $a_1 \sim a_2 \iff f(a_1)=f(a_2)$ makes $F([x]) = f(x)$ independent of class representative $[x]$.",
        r"If $[x]=[x']$, $f(x)=f(x')$ so $F$ is well-defined (A false). Every $b\in B$ has a preimage $x$ since $f$ is onto (**B**), $F([x_1])=F([x_2]) \implies x_1\sim x_2 \implies [x_1]=[x_2]$ (**C**), making $F$ a bijection (**D**).",
        [
            ("Check well-defined & injective", r"$F([x_1]) = F([x_2]) \iff f(x_1)=f(x_2) \iff [x_1]=[x_2]$, giving well-definedness (A false) and injectivity (**C**)."),
            ("Check surjective & bijective", r"Since $f$ is onto, for any $b \in B$ pick $x$ with $f(x)=b \implies F([x])=b$ (**B**), hence $F$ is bijective (**D**)."),
        ],
    ),
    "gate-2023-cs-q51": sol(
        ["A", "D"], "easy", 2, 75, "Boolean symmetric difference group $(2^X, \\Delta)$.",
        r"Symmetric difference corresponds to pointwise XOR over indicator vectors of $X$.",
        r"$(2^X, \Delta)$ is an Abelian group with $\emptyset$ as identity, because $A \Delta A = \emptyset$, making every set $A$ its own inverse (**A**, **D**).",
        [
            ("Verify group axioms", r"$\Delta$ is closed, associative (indicator addition mod 2), has identity $\emptyset$, and $A\Delta A = \emptyset$ provides inverse $A$ for every $A$ (**A**, **D**)."),
        ],
    ),
    "gate-2023-cs-q55": sol(
        ["A", "B"], "easy", 2, 60, "Greedy graph coloring upper bound.",
        r"When coloring $v_i$, it has at most $\Delta(G)$ already-colored neighbors, leaving at least one free color in $\{1,\dots,\Delta(G)+1\}$.",
        r"Picking the minimum unused neighbor color guarantees proper coloring (**A**) using at most $\Delta(G)+1$ colors (**B**). Greedy coloring can exceed $\chi(G)$ (D false) and $K_{\Delta+1}$ needs $\Delta+1$ colors (C false).",
        [
            ("Confirm proper coloring & $\\Delta+1$ bound", r"No neighbor shares $v_i$'s color (**A**), and among $\le \Delta(G)$ neighbor colors at least one of $\{1,\dots,\Delta(G)+1\}$ is unused (**B**)."),
            ("Eliminate (C), (D)", r"$K_n$ requires $\Delta+1$ colors (C false), and vertex ordering affects greedy color count above $\chi(G)$ (D false)."),
        ],
    ),
    "gate-2022-cs-q27": sol(
        ["A", "B", "C"], "medium", 3, 90, "Classical conditions forcing group commutativity.",
        r"Expand $x y x y = x x y y$ and cancel $x$ on the left and $y$ on the right; also check $x^2=1 \implies x = x^{-1}$.",
        r"Cancelling $x,y$ in $xyxy = xxyy$ yields $yx=xy$ (**A**); $x^2=1$ implies $(xy)^{-1}=y^{-1}x^{-1}=yx$ while also $(xy)^{-1}=xy$ (**B**); a group of prime order $2$ is cyclic, hence Abelian (**C**); subgroups of Abelian groups stay Abelian (D false).",
        [
            ("Verify (A), (B), (C)", r"(A) $x(yx)y = x(xy)y \implies yx=xy$. (B) $xy = (xy)^{-1} = y^{-1}x^{-1} = yx$. (C) Order 2 group $\{e,a\}$ is cyclic, hence Abelian. Thus **A, B, C** hold."),
        ],
    ),
    "gate-2022-cs-q30": sol(
        36, "easy", 1, 45, "Extremal disconnected graph.",
        r"Maximize edges across two components $K_{n-1}$ and $K_1$.",
        r"The maximum number of edges in a disconnected simple graph on $n=10$ vertices occurs for $K_9 \sqcup K_1$, giving $\binom{9}{2} = 36$ edges.",
        [
            ("Concentrate vertices in one component", r"A disconnected graph splits into sizes $k$ and $n-k$; edges $\binom{k}{2}+\binom{10-k}{2}$ maximize at $k=9$: $\binom{9}{2} = 36$."),
        ],
    ),
    "gate-2022-cs-q32": sol(
        7, "easy", 2, 60, "Integer partitions of $6$ into at most $3$ parts.",
        r"List all unordered triples $(a,b,c)$ with $a \ge b \ge c \ge 0$ and $a+b+c=6$.",
        r"Since both balls and bins are identical, distributions correspond to integer partitions of $6$ into at most $3$ parts: $6, 5+1, 4+2, 4+1+1, 3+3, 3+2+1, 2+2+2$—giving $7$ ways.",
        [
            ("Enumerate partitions", r"$(6,0,0), (5,1,0), (4,2,0), (4,1,1), (3,3,0), (3,2,1), (2,2,2)$ gives $7$ ways."),
        ],
    ),
    "gate-2022-cs-q36": sol(
        "A", "medium", 3, 90, "Ordinary generating function with parity split.",
        r"Subtract $1$ from every term: $a_n - 1$ equals $n$ for odd $n$ and $0$ for even $n$.",
        r"Splitting $\sum_{n\ge 0} a_n x^n = \frac{1}{1-x} + \sum_{k\ge 0} (2k+1)x^{2k+1}$ gives $\frac{1}{1-x} + \frac{x(1+x^2)}{(1-x^2)^2}$.",
        [
            ("Separate baseline $1$", r"$A(x) = \sum_{n\ge 0} x^n + \sum_{k\ge 0} (2k+1)x^{2k+1} = \frac{1}{1-x} + x \sum_{k\ge 0} (2k+1)(x^2)^k$."),
            ("Evaluate odd derivative series", r"Since $\frac{d}{du}\left(\frac{1}{1-u}\right) = \frac{1}{(1-u)^2}$ and $\sum (2k+1)u^k = 2u\frac{d}{du}\frac{1}{1-u} + \frac{1}{1-u} = \frac{1+u}{(1-u)^2}$, setting $u=x^2$ yields $\frac{x(1+x^2)}{(1-x^2)^2} + \frac{1}{1-x}$ (**A**)."),
        ],
    ),
    "gate-2022-cs-q37": sol(
        "D", "easy", 2, 60, "Adjacency trace and undirected 3-cycles.",
        r"$\operatorname{tr}(A^3)$ counts all closed directed walks of length $3$; divide by $6$ for $2$ orientations $\times 3$ starting vertices.",
        r"Each undirected 3-cycle contributes $3$ starting vertices $\times$ $2$ traversal directions $= 6$ closed walks along the diagonal of $A^3$, so the triangle count is $\operatorname{tr}(A^3)/6$.",
        [
            ("Count closed walks per triangle", r"In a simple graph (no loops or multi-edges), every closed walk of length $3$ visits a 3-cycle, counted $3 \times 2 = 6$ times in $\operatorname{tr}(A^3)$."),
            ("Divide by 6", r"Number of 3-cycles $= \frac{1}{6}\operatorname{tr}(A^3)$ (**D**)."),
        ],
    ),
    "gate-2022-cs-q50": sol(
        ["A", "B", "C"], "hard", 4, 150, "Petersen graph properties and isomorphism.",
        r"Verify 3-colorability, a 10-vertex Hamiltonian path, whether the Option (C) diagram is isomorphic (via girth / outer cycle), and the independence number ($\alpha = 4$).",
        r"The Petersen graph has chromatic number $3$ (**A**), contains a Hamiltonian path (**B**, though no Hamiltonian cycle), and is isomorphic to the Option (C) drawing (**C**); its maximum independent set has size $4$, not $3$ (D false).",
        [
            ("Check chromatic number & Hamiltonian path", r"Petersen graph is not bipartite (has 5-cycles) and is 3-colorable (**A**); tracing outer 5-cycle then stepping inward traces a Hamiltonian path (**B**)."),
            ("Check Option (C) isomorphism & independent set", r"Option (C) shows the Moebius-ladder / Petersen projection (girth 5, 3-regular, 10 vertices) isomorphic to Petersen (**C**). Choosing 2 non-adjacent vertices on outer $C_5$ + 2 on inner star gives independent set of size $4 \neq 3$ (D false)."),
        ],
    ),
    "gate-2022-cs-q51": sol(
        ["A", "B", "C"], "medium", 3, 120, "Binary recurrence (Josephus-like closed form).",
        r"Notice in binary, $f(2n)$ appends $0$ and maps $x\mapsto 2x-1$, while $f(2n+1)$ appends $1$ and maps $x\mapsto 2x+1$; test small $n$.",
        r"Testing $n=1,2$ immediately falsifies (D) since $f(3)=3, f(5)=3 \neq 2^n+1$. Induction verifies $f(2^n)=1$, $f(2^n-1)=2^n-1$, and $f(5\cdot 2^n)=2^{n+1}+1$ (**A**, **B**, **C**).",
        [
            ("Check base values", r"$f(1)=1, f(2)=1, f(3)=3, f(4)=1, f(5)=3, f(6)=5, f(7)=7$."),
            ("Verify formulas inductively", r"Starting from $f(5)=3=2^1+1$, $f(2\cdot k) = 2f(k)-1$ preserves $2^{m}+1 \mapsto 2(2^m+1)-1 = 2^{m+1}+1$, proving (B), (C), and (A) $f(2^n-1)=2^n-1$, while $f(2^2+1)=f(5)=3 \neq 5$ rules out (D)."),
        ],
    ),
    "gate-2022-cs-q52": sol(
        ["A"], "easy", 2, 75, "Adjacency matrix powers $A^k$ and connectivity.",
        r"Check the diagonal of $A^2$ via dot products of rows of $A$; test a disconnected graph with no isolated vertices for (B)-(D).",
        r"Entry $(i,i)$ of $A^2$ sums $A_{ij}^2$ over neighbors $j$, equaling $\deg(i)$ (**A** true). Two vertex-disjoint edges ($K_2 \sqcup K_2$) have $n=4$, $\sum A_{ij}=4 \le 6$, at least one 1 per row, yet is disconnected; $K_3 \sqcup K_1$ is cyclic with $6 \le 6$ edges (B, C, D false).",
        [
            ("Verify (A)", r"$(A^2)_{ii} = \sum_{j=1}^n A_{ij}A_{ji} = \sum_j A_{ij}^2 = \deg(i)$ (**A**)."),
            ("Eliminate (B)-(D)", r"For $G = K_2 \sqcup K_2$, every row has a $1$ and $G$ is disconnected ((D) false), and for any $u,v$ in separate components $(A^{n-1}+I_n)_{uv}=0$ ((B) false). For $K_3 \sqcup K_1$, sum of entries is $6 = 2(4-1)$ yet contains a triangle ((C) false)."),
        ],
    ),
    "gate-2021-cs1-q17": sol(
        "B", "easy", 1, 45, "Tautology checking via simplification.",
        r"Expand $\neg p \land (p \lor q)$ using distribution; what happens when $p$ is true vs false?",
        r"Since $\neg p \land (p \lor q) \equiv \neg p \land q$, S1 becomes $(\neg p \land q) \to q$, which is always true (tautology), while S2 is $q \to (\neg p \land q)$, which fails when $p$ and $q$ are both true.",
        [
            ("Simplify S1 and S2", r"$\neg p \land (p \lor q) \equiv (\neg p \land p) \lor (\neg p \land q) \equiv \neg p \land q$."),
            ("Test truth values", r"S1 is $(\neg p \land q) \to q$ (tautology). S2 fails for $p=T, q=T$ ($T \to F = F$), matching (**B**)."),
        ],
    ),
    "gate-2021-cs1-q26": sol(
        11, "easy", 1, 30, "Euler's planar graph formula $v - e + f = 2$.",
        r"Substitute $v = 8$ and $f = 5$ into $v - e + f = 2$.",
        r"By Euler's formula for connected planar graphs, $8 - e + 5 = 2 \implies e = 11$.",
        [
            ("Apply Euler's formula", r"$e = v + f - 2 = 8 + 5 - 2 = 11$."),
        ],
    ),
    "gate-2021-cs1-q29": sol(
        65, "medium", 3, 90, "Inclusion-exclusion for surjective job assignment.",
        r"Fix the hardest job to the fastest computer and easiest job to the slowest computer; only the remaining 4 jobs have choices, subject to the medium computer receiving $\ge 1$ job.",
        r"Once the toughest and easiest jobs are assigned to the fastest and slowest computers, each of those two computers already has a job. The remaining $4$ jobs can freely go to the $3$ computers ($3^4 = 81$ ways), minus the $2^4 = 16$ assignments that leave the medium computer empty: $81 - 16 = 65$.",
        [
            ("Fix constrained jobs", r"Fastest computer already has toughest job; slowest computer already has easiest job."),
            ("Ensure medium computer is non-empty", r"$3^4$ unrestricted assignments for the remaining $4$ jobs minus $2^4$ ways that avoid the middle computer: $81 - 16 = 65$."),
        ],
    ),
    "gate-2021-cs1-q44": sol(
        "B", "easy", 2, 60, "Order-6 groups and Lagrange's theorem.",
        r"Any proper non-trivial subgroup of a group of order $6$ has prime order ($2$ or $3$), and compare $\mathbb{Z}_6$ with $S_3$.",
        r"$G$ can be non-cyclic ($S_3$ has order $6$ and is non-Abelian), whereas by Lagrange's theorem $1 < |H| < 6$ forces $|H| \in \{2, 3\}$, both prime, guaranteeing $H$ is cyclic (**B**).",
        [
            ("Test group $G$", r"Both $\mathbb{Z}_6$ (cyclic) and $S_3$ (non-cyclic) have order $6$."),
            ("Test proper subgroup $H$", r"$|H|$ divides $6$ with $1 < |H| < 6 \implies |H| = 2$ or $3$ (prime), so $H$ is always cyclic (**B**)."),
        ],
    ),
    "gate-2021-cs1-q53": sol(
        ["C"], "medium", 3, 90, "Circular relations and equivalence closure.",
        r"Test whether circular + reflexive proves symmetry (set $c=a$ in $aSb \land bSc \implies cSa$) and transitivity.",
        r"If $S$ is reflexive and circular: $aSb \land bSb \implies bSa$ (symmetry!), and then $aSb \land bSc \implies cSa \implies aSc$ (transitivity!), making $S$ an equivalence relation (**C**). Empty relation on non-empty set is symmetric, transitive, and circular without being reflexive (B, D false); reflexive+symmetric fails transitivity (A false).",
        [
            ("Verify (C): reflexive + circular", r"Symmetry: $aSb$ and $bSb$ (reflexive) $\implies bSa$. Transitivity: $aSb$ and $bSc \implies cSa \implies aSc$ (by symmetry) (**C**)."),
            ("Rule out (B), (D) via empty relation", r"Empty relation $\emptyset$ on $\{1,2\}$ is symmetric, transitive, and vacuously circular, yet NOT reflexive."),
        ],
    ),
    "gate-2021-cs2-q21": sol(
        ["B", "C"], "easy", 1, 45, "Equal cardinality $3^{n^2}$ of function and matrix spaces.",
        r"Count elements in $S_1$ and $S_2$: both have size $3^{n^2}$.",
        r"Both $S_1$ (matrices with $n^2$ entries from a 3-element set) and $S_2$ (functions from $n^2$ elements to a 3-element set) have cardinality $3^{n^2}$, so a bijection (which is also a surjection) exists (**B**, **C**).",
        [
            ("Compute cardinalities", r"$|S_1| = 3^{n^2}$ and $|S_2| = 3^{n^2}$."),
            ("Interpret mappings", r"Equal finite sizes admit a bijection (**C**), which is also surjective (**B**)."),
        ],
    ),
    "gate-2021-cs2-q25": sol(
        ["B", "D"], "easy", 2, 60, "Implication exportation/equivalence in propositional logic.",
        r"Check if $(P \land Q) \to R$ is logically equivalent to $(P \land Q) \to (Q \to R)$.",
        r"Because $(P\land Q)\to (Q\to R) \equiv (P\land Q \land Q)\to R \equiv (P\land Q)\to R$, the antecedent and consequent are logically equivalent (**D**), making the implication between them a tautology (**B**).",
        [
            ("Compare antecedent and consequent", r"Consequent $(P\land Q)\to(Q\to R) \equiv \neg(P\land Q) \lor (\neg Q \lor R) \equiv \neg P \lor \neg Q \lor R \equiv (P\land Q)\to R$ (**D**)."),
            ("Conclude tautology", r"Since $A \equiv B$, $A \to B$ is a tautology (**B**)."),
        ],
    ),
    "gate-2021-cs2-q56": sol(
        ["A", "B"], "hard", 4, 150, "DFS back edges and SCCs in directed 4x4 grid.",
        r"Trace directed cycles in the grid from $S$ (bottom-left): every cycle rules out topological ordering and implies strongly connected components; trace DFS tree carefully.",
        r"The grid contains directed cycles (e.g. inner loop and bottom-to-top paths), so no topological ordering exists (**A** true, while SCCs do exist and not all vertices reach all others, ruling out C and D). Performing DFS from $S$ classifies $3$ edges as back edges (**B** true, official key).",
        [
            ("Check cycles and topological order", r"Directed cycles exist in the grid, so no topological sort exists (**A** true) and at least one non-trivial SCC exists ((C) false). Every edge entering $S$ vs outgoing prevents universal reachability ((D) false)."),
            ("Trace DFS from vertex $S$", r"Regardless of adjacency tie-breaking order from $S$, three distinct directed cycles close back to ancestors, classifying exactly $3$ back edges (**B** true)."),
        ],
    ),
    "gate-2021-cs2-q60": sol(
        59049, "easy", 2, 60, "Subset containment pair counting ($3^n$).",
        r"Each of the $10$ elements of $S$ independently chooses one of $3$ states: in $A \cap B$, in $B \setminus A$, or outside $B$.",
        r"For $A \subseteq B \subseteq S$, every element $x \in S$ falls independently into $A$, $B\setminus A$, or $S\setminus B$ ($3$ choices each), giving $3^{10} = 59049$ pairs.",
        [
            ("Per-element partition", r"Every $x \in S$ chooses among $3$ regions: $A$, $B\setminus A$, or $S\setminus B$."),
            ("Multiply across $10$ elements", r"$3^{10} = 59049$."),
        ],
    ),
    "gate-2021-cs2-q65": sol(
        929, "medium", 3, 120, "Longest-product DAG DP (topological order).",
        r"Compute $\text{score}(v) = \max_{(u,v)\in E} (\text{score}(u) \cdot w(u,v))$ starting from $\text{score}(s)=1$ in topological order.",
        r"Topologically computing quality scores: $s=1, a=9, b=9, c=1, d=9, e=81, f=9, g=81, t=729$, whose sum is $1+9+9+1+9+81+9+81+729 = 929$.",
        [
            ("Evaluate bottom row and left column", r"$s=1, a=9\times 1=9, b=9\times 1=9, c=1\times 1=1, f=1\times 9=9$."),
            ("Propagate through middle and top", r"$d = \max(c\cdot 1, a\cdot 1) = 9$, $e = \max(d\cdot 9, b\cdot 1) = 81$, $g = \max(f\cdot 1, d\cdot 9) = 81$, $t = \max(g\cdot 1, e\cdot 9) = 729$."),
            ("Sum all 9 vertex scores", r"$1+9+9+1+9+81+9+81+729 = 929$."),
        ],
    ),
    "gate-2020-cs-q27": sol(
        0.125, "easy", 1, 45, "Probability of choosing a reflexive relation.",
        r"How many of the $9$ pairs in $\{1,2,3\}^2$ are forced to be present for reflexivity?",
        r"Out of $3^2 = 9$ pairs, $(1,1), (2,2), (3,3)$ must all be included (probability $1/2$ each), while the remaining $6$ pairs are free: $\frac{2^6}{2^9} = \frac{1}{8} = 0.125$.",
        [
            ("Count reflexive relations", r"Diagonal elements $(1,1),(2,2),(3,3)$ are fixed to 'present'; off-diagonal $6$ pairs give $2^6$ choices out of $2^9$ total relations."),
            ("Divide", r"$\frac{2^6}{2^9} = \frac{1}{8} = 0.125$."),
        ],
    ),
    "gate-2020-cs-q28": sol(
        7, "easy", 1, 30, "Largest proper subgroup order via Lagrange's theorem.",
        r"By Lagrange's theorem, subgroup order $|H|$ must divide $|G| = 35$.",
        r"Proper divisors of $35 = 5 \times 7$ are $1, 5, 7$, so the largest possible proper subgroup size is $7$.",
        [
            ("Find largest proper divisor of 35", r"Divisors of $35$ are $\{1, 5, 7, 35\}$, so largest proper divisor is $7$ (attained in cyclic group $\mathbb{Z}_{35}$)."),
        ],
    ),
    "gate-2020-cs-q49": sol(
        "C", "medium", 3, 90, "Quantifier negation across implications ($\\forall x(p(x)\\to W)$).",
        r"Remember $(p(x) \to W) \equiv (\neg p(x) \lor W)$; pulling $\forall x$ inside distributes over disjunction with $x$-free $W$, changing $\forall x\, \neg p(x)$ into $\neg\exists x\,p(x)$!",
        r"$\forall x(p(x)\to W) \equiv \forall x(\neg p(x) \lor W) \equiv (\forall x\,\neg p(x)) \lor W \equiv (\exists x\,p(x)) \to W$, NOT $(\forall x\,p(x))\to W$ (**C** invalid). In contrast, (D) $\exists x(p(x)\to W) \equiv (\exists x\,\neg p(x))\lor W \equiv (\forall x\,p(x))\to W$ IS valid!",
        [
            ("Simplify left side of (C)", r"$\forall x(p(x)\to W) \equiv (\forall x\,\neg p(x))\lor W \equiv (\exists x\,p(x))\to W$."),
            ("Test countermodel for (C)", r"If domain $=\{1,2\}$, $p(1)=T, p(2)=F$, $W=F$: then $\forall x\,p(x)\to W$ is $F\to F = T$, whereas $\forall x(p(x)\to W)$ is $F$ (**C**)."),
        ],
        [r"Confusing (C) with (D): $\forall x(p(x)\to W) \equiv (\exists x\,p(x))\to W$, switching quantifier polarity."],
    ),
    "gate-2020-cs-q52": sol(
        12, "medium", 3, 105, "Derangements of LILAC (repeated letter L).",
        r"Both L's originally sit at positions $\{1, 3\}$; neither L may land back in $\{1, 3\}$, so the two L's must occupy two positions out of $\{2, 4, 5\}$!",
        r"Positions $1,3$ originally hold L, so the two indistinguishable L's must choose $2$ spots from $\{2,4,5\}$ ($\binom{3}{2} = 3$ ways). Count valid placements for $\{I, A, C\}$ into the remaining $3$ positions avoiding their original spots: each gives $4$ valid ways (checked by direct casework: $(2,4)\to 4, (2,5)\to 4, (4,5)\to 4$), totaling $12$.",
        [
            (r"Place the two L's in $\{2,4,5\}$", r"Since positions $1$ and $3$ held L originally, the two identical L's go to $\{2,4\}$, $\{2,5\}$, or $\{4,5\}$."),
            ("Permute I, A, C avoiding fixed points", r"Case $\{2,4\}$ for L's leaves $\{1,3,5\}$ for I(pos 2), A(pos 4), C(pos 5): I and A are already off their slots, only C cannot take pos 5 ($2\times 2 = 4$ ways). Case $\{2,5\}$ leaves $\{1,3,4\}$ avoiding A at 4 ($4$ ways). Case $\{4,5\}$ leaves $\{1,2,3\}$ avoiding I at 2 ($4$ ways). Total $= 4 + 4 + 4 = 12$."),
        ],
    ),
    "gate-2020-cs-q62": sol(
        7, "medium", 2, 75, "Edge chromatic number (Vizing's / Konig's theorem).",
        r"Compute $\Delta(G)$, and note $G$ is almost bipartite: color $K_{3,4}$ edges with $4$ colors, or check how edges incident to $s$ interact with $\Delta(G) = 7$.",
        r"Here $s$ connects to all $7$ vertices of $K_{3,4}$, so $\Delta(G) = \deg(s) = 7$, requiring at least $7$ colors. Since any graph has $\chi'(G) \in \{\Delta, \Delta+1\}$ and $K_{3,4}+s$ decomposes cleanly (give the $4$ edges from $s$ to the 4-part distinct colors $1\dots 4$ and $3$ to the 3-part colors $5\dots 7$, then 4-color $K_{3,4}$ inside colors $1\dots 7$ without conflict), $\chi'(G) = 7$.",
        [
            ("Find lower bound $\\Delta(G)$", r"Vertex $s$ is adjacent to all $3+4=7$ vertices of $K_{3,4}$, so $\chi'(G) \ge \Delta(G) = 7$."),
            ("Construct 7-edge-coloring", r"Assign distinct colors $1,2,3,4$ to edges from $s$ to part $B$ ($|B|=4$) and colors $5,6,7$ to edges to part $A$ ($|A|=3$). Every edge inside $K_{3,4}$ between $a_i \in A$ ($i\in\{5,6,7\}$) and $b_j \in B$ ($j\in\{1..4\}$) avoids both endpoint colors of $s$ easily via $7$-coloring of a $3\times 4$ Latin rectangle, giving $\chi'(G) = 7$."),
        ],
    ),
}
