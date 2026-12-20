"""Discrete Mathematics original solutions Part 3: 2007-2014 (59 questions)."""

from dm_sol_helper import sol

SOLS_PART3 = {
    "gate-2014-cs1-q11": sol(
        "D", "easy", 1, 45, "Existential negation of universal conditional.",
        r"'Not all $A$ are $B$' negates $\forall x(A(x)\Rightarrow B(x))$ into $\exists x(A(x)\land \neg B(x))$.",
        r"Negating 'everything that glitters is gold' ($\forall x(glitters(x)\Rightarrow gold(x))$) gives $\exists x(glitters(x)\land \neg gold(x))$ (**D**).",
        [
            ("Negate universal implication", r"$\neg \forall x(glitters(x)\Rightarrow gold(x)) \equiv \exists x(glitters(x) \land \neg gold(x))$ (**D**)."),
        ],
    ),
    "gate-2014-cs1-q13": sol(
        "B", "easy", 2, 60, "SCC invariance under edge reversal ($G^T$).",
        r"Two vertices $u,v$ lie in the same SCC iff $u \rightsquigarrow v$ AND $v \rightsquigarrow u$. Reversing every edge preserves mutual reachability!",
        r"Reversing all directed edges maps $u \rightsquigarrow v$ in $G$ to $v \rightsquigarrow u$ in $G_2$, so mutual reachability ($u \rightsquigarrow v \land v \rightsquigarrow u$) is completely preserved—every SCC of $G$ equals an SCC of $G_2$ (**B**).",
        [
            ("Verify mutual reachability in $G_2$", r"$(u,v) \in E(G)$ iff $(v,u) \in E(G_2)$, so any cycle through $u,v$ reverses into a cycle through $u,v$ (**B**)."),
        ],
    ),
    "gate-2014-cs1-q23": sol(
        "C", "easy", 1, 45, "Topological orderings of 4-vertex DAG.",
        r"Read directed edges from the diagram: $P \to Q$, $P \to R$, $R \to Q$, $S \to Q$, and $S \to R$ (no edges between $P$ and $S$).",
        r"Since neither $P$ nor $S$ has incoming edges, either $P$ or $S$ can go first and the other second; then $R$ must precede $Q$ (edge $R \to Q$), leaving valid orders $PSRQ$ and $SPRQ$ (**C**).",
        [
            ("Extract precedence constraints", r"$P \to R \to Q$ and $S \to R \to Q$ force $R$ after both $P,S$, and $Q$ last."),
            ("Enumerate valid linearizations", r"Only $(P,S,R,Q)$ and $(S,P,R,Q)$ satisfy all arrows (**C**)."),
        ],
    ),
    "gate-2014-cs1-q47": sol(
        12, "easy", 2, 60, "Binary encoding of 11g vs 10g coin bags.",
        r"Subtract the baseline $10\text{ g} \times (1+2+4+8+16) = 310\text{ g}$ from $323\text{ g}$ and convert $13$ to binary!",
        r"The $31$ coins weigh $310\text{ g}$ if all were $10\text{ g}$, leaving excess $323 - 310 = 13\text{ g} = 1 + 4 + 8 = 2^0 + 2^2 + 2^3$. Thus bags $1, 3, 4$ hold $11\text{ g}$ coins, whose product is $1 \times 3 \times 4 = 12$.",
        [
            ("Compute weight excess", r"$1+2+4+8+16 = 31$ coins $\implies 323 - 310 = 13\text{ g}$ extra from $11\text{ g}$ bags."),
            ("Decompose $13$ in base 2", r"$13 = 1 + 4 + 8$ corresponds to bags $1, 3, 4$, product $1\times 3\times 4 = 12$."),
        ],
    ),
    "gate-2014-cs1-q59": sol(
        89, "easy", 2, 60, "Fibonacci count for ordered compositions of $1$ and $2$.",
        r"An $n$-pennant ends in $1$ (after an $(n-1)$-pennant) or $2$ (after an $(n-2)$-pennant), giving Fibonacci numbers.",
        r"With $a_1=1, a_2=2$ and $a_n = a_{n-1} + a_{n-2}$, computing $1,2,3,5,8,13,21,34,55,89$ yields $a_{10} = 89$.",
        [
            ("Solve recurrence", r"$a_1=1, a_2=2, a_3=3, a_4=5, a_5=8, a_6=13, a_7=21, a_8=34, a_9=55, a_{10}=89$."),
        ],
    ),
    "gate-2014-cs1-q60": sol(
        16, "easy", 2, 60, "Double exponential cardinality $|\\{0,1\\}^S|$.",
        r"Count $|S| = 2^{|\{0,1\}^4|} = 2^{16}$, then $N = 2^{|S|} = 2^{2^{16}}$, and apply $\log_2 \log_2 N$.",
        r"$|\{0,1\}^4| = 16$, so $|S| = 2^{16}$ functions into $\{0,1\}$. Then $N = 2^{|S|} = 2^{2^{16}}$, giving $\log_2(\log_2 N) = \log_2(2^{16}) = 16$.",
        [
            ("Compute cardinalities step by step", r"$|S| = 2^{16} \implies N = 2^{2^{16}} \implies \log_2 N = 2^{16} \implies \log_2\log_2 N = 16$."),
        ],
    ),
    "gate-2014-cs1-q61": sol(
        506, "medium", 2, 75, "Edge count of $12\\times 12$ King's graph.",
        r"Count horizontal edges ($12 \times 11$), vertical edges ($11 \times 12$), and both diagonal orientations ($2 \times 11 \times 11$).",
        r"Horizontal + vertical grid edges: $2 \times 12 \times 11 = 264$. Positive + negative diagonal edges across the $11 \times 11$ unit squares: $2 \times 11 \times 11 = 242$. Total edges $= 264 + 242 = 506$.",
        [
            ("Sum orthogonal and diagonal edges", r"Horizontal: $12\cdot 11 = 132$; vertical: $132$; diagonals inside $11^2$ squares: $2\cdot 121 = 242$. Total $= 506$."),
        ],
    ),
    "gate-2014-cs1-q62": sol(
        "C", "easy", 1, 45, "Havel-Hakimi graphic degree sequence check.",
        r"Apply Havel-Hakimi reduction to $(3, 3, 3, 1, 0, 0)$ by deleting the leading $3$ and decrementing the next $3$ entries.",
        r"Reducing $(3, 3, 3, 1, 0, 0)$ leaves $(2, 2, 0, 0, 0)$, which requires two vertices of degree $2$ to have edges outside each other—impossible since only two nonzero-degree vertices remain (**C**).",
        [
            ("Test $(3,3,3,1,0,0)$", r"Drop leading $3$, subtract $1$ from next three: $(2, 2, 0, 0, 0)$. Only two nonzero vertices remain, which can have degree at most $1$ (**C** not graphic)."),
        ],
    ),
    "gate-2014-cs1-q63": sol(
        "B", "easy", 2, 60, "Exactly-two-true Boolean formula construction.",
        r"When $r=T$, we need $(p \oplus q) = \neg(p \leftrightarrow q)$ so exactly one of $p, q$ is true; when $r=F$, we need $p \land q \land \neg r$.",
        r"Disjoining the two cases ($r=T$ with $p \neq q$, vs $r=F$ with $p=q=T$) gives $(\neg(p\leftrightarrow q) \land r) \lor (p \land q \land \neg r)$ (**B**).",
        [
            ("Decompose by $r$", r"If $r=T$, exactly one of $p,q$ is $T$: $\neg(p\leftrightarrow q)\land r$. If $r=F$, both $p,q$ must be $T$: $p\land q\land \neg r$. Combining with $\lor$ gives (**B**)."),
        ],
    ),
    "gate-2014-cs2-q13": sol(
        36, "easy", 1, 30, "Maximum edges in a bipartite graph $K_{a, 12-a}$.",
        r"Maximize $a(12-a)$ over integers $0 \le a \le 12$.",
        r"By AM-GM, $a(12-a)$ is maximized at balanced parts $a = b = 6$, yielding $6 \times 6 = 36$ edges in $K_{6,6}$.",
        [
            ("Maximize $a(12-a)$", r"$K_{6,6}$ achieves $6 \times 6 = 36$ edges."),
        ],
    ),
    "gate-2014-cs2-q59": sol(
        8, "easy", 1, 45, "Positive factors of $2014 = 2 \\times 19 \\times 53$.",
        r"Factor $2014$ completely into distinct primes.",
        r"Since $2014 = 2^1 \times 19^1 \times 53^1$ is a product of $3$ distinct primes, it has $2^3 = 8$ positive integral factors.",
        [
            ("Prime factorize", r"$2014 = 2 \times 1007 = 2 \times 19 \times 53 \implies (1+1)(1+1)(1+1) = 8$ factors."),
        ],
    ),
    "gate-2014-cs2-q60": sol(
        "A", "hard", 4, 150, "Extrema in the symmetric-difference minimum poset order.",
        r"Test $\emptyset$ and $S = \{1,\dots,2014\}$ against every other subset $U$: where does $\min(U \Delta \emptyset)$ or $\min(S \Delta U)$ live?",
        r"For every non-empty $U \subseteq S$, $\min(U \Delta \emptyset) = \min(U) \in U \implies U < \emptyset$, so $\emptyset$ is strictly greater than every other subset ($S_1$ true). Likewise for every $V \subsetneq S$, $\min(S \Delta V) = \min(S\setminus V) \in S \implies S < V$, so $S$ is strictly smaller than every other subset ($S_2$ true, **A**).",
        [
            ("Verify largest set $\\emptyset$", r"For any $U \neq \emptyset$, $\min(U \Delta \emptyset) = \min(U) \in U \implies U < \emptyset$ ($S_1$ true)."),
            ("Verify smallest set $S$", r"For any $V \neq S$, $\min(S \Delta V) = \min(S\setminus V) \in S \implies S < V$ ($S_2$ true, **A**)."),
        ],
    ),
    "gate-2014-cs2-q61": sol(
        5, "easy", 1, 45, "Self-complementary cycle $C_5$.",
        r"In $C_n$, $|E(C_n)| = n$ must equal $|E(\overline{C_n})| = \binom{n}{2} - n$.",
        r"Setting $n = \frac{n(n-1)}{2} - n \implies 2n = \frac{n(n-1)}{2} \implies n-1 = 4 \implies n = 5$ ($C_5 \cong \overline{C_5}$).",
        [
            ("Equate edge counts", r"$n = \binom{n}{2} - n \implies 4n = n(n-1) \implies n = 5$."),
        ],
    ),
    "gate-2014-cs2-q63": sol(
        "B", "easy", 1, 60, "Finding counterexample to non-tautology.",
        r"Evaluate (B) when $a=F$, $b=F$, and $c=F$: what is the left side vs right side?",
        r"(A), (C), and (D) are valid axioms/tautologies. In (B), choosing $a=F, b=F, c=F$ makes $a\to c$ TRUE ($F\to F$), $\neg b$ TRUE, and $a \land c$ FALSE, turning the consequent into $T \to F = F$ and falsifying (B) (**B**).",
        [
            ("Falsify Option (B)", r"At $(a,b,c) = (F,F,F)$: $(F\to F) = T$, while $(T \to (F\land F)) = F$, making (B) $T \to F = F$ (**B**)."),
        ],
    ),
    "gate-2014-cs3-q11": sol(
        "D", "easy", 1, 45, "Contrapositive equivalence of 'Good phones are not cheap'.",
        r"Formalize $P := \forall x(G(x) \to \neg C(x))$ and $Q := \forall x(C(x) \to \neg G(x))$.",
        r"$G(x) \to \neg C(x)$ and $C(x) \to \neg G(x)$ are contrapositives of one another, hence logically equivalent: $P \equiv Q$, so $L, M, N$ are all true (**D**).",
        [
            ("Compare $P$ and $Q$", r"Since $(G\to\neg C) \equiv (C\to\neg G)$, $P$ and $Q$ imply each other and are equivalent (**D**)."),
        ],
    ),
    "gate-2014-cs3-q12": sol(
        "D", "easy", 2, 60, "Preimage intersection identity vs image failures.",
        r"Preimages $f^{-1}$ commute strictly with both unions and intersections, whereas forward images only satisfy $f(A \cap B) \subseteq f(A) \cap f(B)$.",
        r"$x \in f^{-1}(S \cap T) \iff f(x) \in S \cap T \iff f(x)\in S \land f(x)\in T \iff x \in f^{-1}(S) \cap f^{-1}(T)$ holds for every function (**D**). Constant functions break (A)-(C).",
        [
            ("Prove (D)", r"$x \in f^{-1}(S\cap T) \iff f(x) \in S\cap T \iff x \in f^{-1}(S)\cap f^{-1}(T)$ (**D**)."),
        ],
    ),
    "gate-2014-cs3-q13": sol(
        5, "easy", 1, 30, "Subgroup order dividing $|G|=15$.",
        r"Use Lagrange's theorem on divisors of $15$ with $4 \le |L| < 15$.",
        r"Proper divisors of $15$ are $1, 3, 5$; the only one $\ge 4$ is $5$.",
        [
            ("Apply Lagrange's theorem", r"$|L|$ divides $15$, $|L| \neq 15$, and $|L| \ge 4 \implies |L| = 5$."),
        ],
    ),
    "gate-2014-cs3-q59": sol(
        "B", "medium", 2, 75, "Fixed points of involutions on an odd-size set ($2015$ elements).",
        r"$f(f(i))=i$ implies $f$ is bijective (hence onto, $R$ true!) and partitions $\{0,\dots,2014\}$ ($2015$ odd elements) into $2$-cycles and $1$-cycles (fixed points).",
        r"Since $f \circ f = \text{id}$, $f$ has an inverse so $f$ must be onto ($R$ true). Also elements with $f(i) \neq i$ pair into disjoint 2-cycles $\{i, f(i)\}$; because the domain size $2015$ is odd, at least one element must stay fixed ($f(i)=i$, $Q$ true). Transpositions exist so $P$ fails (**B**).",
        [
            ("Check $P, Q, R$", r"$f$ is self-inverse hence bijective ($R$ true); swapping $0\leftrightarrow 1$ leaves $P$ false; $2015$ is odd so $2$-cycles leave $\ge 1$ fixed point ($Q$ true, **B**)."),
        ],
    ),
    "gate-2014-cs3-q60": sol(
        4, "medium", 3, 90, "Maximal finite group presented by $x^2=y^2=(xy)^2=e$.",
        r"Notice $(xy)^2 = e \implies xy = (xy)^{-1} = y^{-1}x^{-1} = yx$, so $x$ and $y$ commute!",
        r"Because $x^2 = e$ and $y^2 = e$ make $x=x^{-1}, y=y^{-1}$, and $xyxy = e$ yields $xy = y^{-1}x^{-1} = yx$, $G$ is Abelian and every word reduces to $x^a y^b$ ($a,b \in \{0,1\}$), giving at most $4$ elements (realized by $\mathbb{Z}_2 \times \mathbb{Z}_2$).",
        [
            ("Deduce $xy = yx$", r"$xyxy=e$ left-multiplied by $x$ and right-multiplied by $y$ gives $yx = xy$."),
            ("Count reduced words", r"Every word simplifies to $\{e, x, y, xy\}$, so $|G| \le 4$ (achieved by $V_4 \cong \mathbb{Z}_2\times\mathbb{Z}_2$)."),
        ],
    ),
    "gate-2014-cs3-q61": sol(
        "C", "easy", 1, 30, "Edges in a $k$-component forest.",
        r"Each tree component $T_i$ has $|V_i| - 1$ edges; sum over $i=1\dots k$.",
        r"Summing $|V_i|-1$ over $k$ tree components gives $\sum |V_i| - k = n - k$ (**C**).",
        [
            ("Sum component edge counts", r"$|E| = \sum_{i=1}^k (|V_i|-1) = n - k$ (**C**)."),
        ],
    ),
    "gate-2014-cs3-q62": sol(
        "A", "medium", 3, 90, "Minimum face lower bound from $\\delta \\ge 3$ and Euler's formula.",
        r"Use handshaking $2e \ge \delta n \ge 3n$ inside Euler's planar formula $f = e - n + 1 + c \ge e - n + 2$.",
        r"With $\delta \ge 3$, $2e \ge 3n \implies e \ge \frac{3}{2}n$. For any planar graph with $c \ge 1$ components, Euler's formula gives $f = e - n + c + 1 \ge \frac{3}{2}n - n + 2 = \frac{n}{2} + 2$ (**A**).",
        [
            ("Apply $2e \\ge 3n$ in Euler's formula", r"$f \ge e - n + 2 \ge \frac{3n}{2} - n + 2 = \frac{n}{2} + 2$ (**A**)."),
        ],
    ),
    "gate-2014-cs3-q63": sol(
        "D", "easy", 1, 45, "Existential negation of 'all rainy days are cold'.",
        r"Negate $\forall d(Rainy(d) \to Cold(d))$ cleanly.",
        r"'Not all rainy days are cold' says there is at least one rainy day that is not cold: $\exists d(Rainy(d) \land \neg Cold(d))$ (**D**).",
        [
            ("Negate universal implication", r"$\neg \forall d(Rainy(d) \to Cold(d)) \equiv \exists d(Rainy(d) \land \neg Cold(d))$ (**D**)."),
        ],
    ),
    "gate-2013-cs-q01": sol(
        "A", "easy", 1, 30, "Commutative vs non-associative sum of squares.",
        r"Check $x^2+y^2 = y^2+x^2$ and test $(1 \oplus 2) \oplus 3$ vs $1 \oplus (2 \oplus 3)$.",
        r"$x\oplus y = x^2+y^2$ is commutative since addition is symmetric, yet $(1 \oplus 2)\oplus 3 = 5^2 + 3^2 = 34 \neq 1 + 13^2 = 170 = 1\oplus(2\oplus 3)$, so it is not associative (**A**).",
        [
            ("Test commutativity and associativity", r"$x^2+y^2 = y^2+x^2$ (commutative). $(1\oplus 2)\oplus 3 = 5^2+9=34 \neq 1+13^2 = 1\oplus(2\oplus 3)$ (not associative, **A**)."),
        ],
    ),
    "gate-2013-cs-q24": sol(
        "C", "easy", 2, 60, "Linearity of expectation for random $G(8, 1/2)$ triangles.",
        r"Count $\binom{8}{3}$ unordered triples of vertices and multiply by the probability $(1/2)^3$ that all three edges exist.",
        r"By linearity of expectation, $E[\text{triangles}] = \binom{8}{3} \cdot \left(\frac{1}{2}\right)^3 = 56 \times \frac{1}{8} = 7$ (**C**).",
        [
            ("Apply linearity of expectation", r"There are $\binom{8}{3}=56$ vertex triples, each forming a 3-cycle with probability $(1/2)^3 = 1/8$, giving $56/8 = 7$ (**C**)."),
        ],
    ),
    "gate-2013-cs-q25": sol(
        "C", "easy", 1, 30, "Handshaking theorem parity consequences.",
        r"Recall $\sum_{v\in V}\deg(v) = 2|E|$ is even, forcing the count of odd summands to be even.",
        r"Both $P$ (number of odd-degree vertices is even) and $Q$ (sum of degrees equals $2|E|$, which is even) are immediate consequences of the handshaking lemma (**C**).",
        [
            ("Verify $P$ and $Q$", r"$\sum \deg(v) = 2|E|$ ($Q$ true), and an even integer sum cannot have an odd number of odd summands ($P$ true, **C**)."),
        ],
    ),
    "gate-2013-cs-q26": sol(
        "A", "medium", 3, 90, "Line graph invariance on cycles vs cliques/trees/planar.",
        r"Test $L(C_n)$, $L(K_4)$, $L(K_{1,4})$, and $L(K_5$ minus edge / planar degree $\ge 5$ vertex) on statements (P)-(S)!",
        r"Each vertex in $C_n$ has degree $2$, so vertices and edges stay in bijection around an $n$-cycle: $L(C_n) \cong C_n$ (P true). By contrast, $L(K_4)$ is the octahedron (not $K_6$, Q false), $L(K_{1,5}) = K_5$ is non-planar even though $K_{1,5}$ is planar (R false), and $L(K_{1,3}) = K_3$ contains a cycle even though $K_{1,3}$ is a tree (S false). Only P holds (**A**).",
        [
            ("Verify P and falsify Q, R, S", r"P: $L(C_n) \cong C_n$ (true). Q: $L(K_4)$ has $6$ edges with non-incident edge pairs, not complete. R: $K_{1,5}$ is planar, $L(K_{1,5}) = K_5$ is non-planar. S: $K_{1,3}$ is a tree, $L(K_{1,3}) = K_3$ has a cycle (**A**)."),
        ],
    ),
    "gate-2013-cs-q27": sol(
        "D", "easy", 1, 45, "FOL translation of universal negation ('None of $F$ are $P$').",
        r"'No $F$ is $P$' equals $\neg\exists x(F(x) \land P(x))$ (equivalently $\forall x(F(x)\to\neg P(x))$).",
        r"'None of my friends are perfect' says there does not exist an $x$ who is both a friend and perfect: $\neg\exists x(F(x)\land P(x))$ (**D**).",
        [
            ("Translate universal exclusion", r"$\forall x(F(x)\to\neg P(x)) \equiv \neg\exists x(F(x)\land P(x))$ (**D**)."),
        ],
    ),
    "gate-2012-cs-q01": sol(
        "B", "easy", 1, 45, "Modus tollens ($I_1$) vs denying the antecedent fallacy ($I_2$).",
        r"Test $P \to \neg Q$ with observed $Q$ (valid modus tollens) vs $\neg P$ (invalid denying the antecedent).",
        r"$I_1$ infers $\neg P$ from $P \to \neg Q$ and $Q$, which is valid modus tollens. $I_2$ infers $\neg Q$ from $P \to \neg Q$ and $\neg P$, which commits the fallacy of denying the antecedent (**B**).",
        [
            ("Evaluate $I_1$ and $I_2$", r"$I_1$: $(R\to\neg M), M \vdash \neg R$ (valid contrapositive). $I_2$: $(R\to\neg M), \neg R \not\vdash \neg M$ (match could still be canceled for another reason, **B**)."),
        ],
    ),
    "gate-2012-cs-q13": sol(
        "C", "easy", 1, 30, "FOL translation of 'Some real numbers are rational'.",
        r"Existential statements of the form 'Some $A$ are $B$' always pair $\exists x$ with conjunction $\land$, NOT $\to$.",
        r"'Some real numbers are rational' asserts existence of an $x$ that is both real and rational: $\exists x(real(x) \land rational(x))$ (**C**).",
        [
            ("Avoid implication trap under $\\exists$", r"$\exists x(real(x)\to rational(x))$ would be trivially satisfied by any non-real object; 'Some $A$ are $B$' requires $\land$ (**C**)."),
        ],
    ),
    "gate-2012-cs-q17": sol(
        "D", "easy", 1, 30, "Bounded planar faces via Euler's formula.",
        r"Remember that Euler's formula $f = e - v + 2$ counts all regions in a planar embedding, including the single unbounded exterior face.",
        r"Euler's formula gives total faces $f = e - v + 2 = 15 - 10 + 2 = 7$. Subtracting the $1$ unbounded exterior face leaves $7 - 1 = 6$ bounded faces (**D**).",
        [
            ("Apply $v - e + f = 2$", r"$f_{\text{total}} = 15 - 10 + 2 = 7$. Bounded faces $= 7 - 1 = 6$ (**D**)."),
        ],
    ),
    "gate-2012-cs-q26": sol(
        "B", "medium", 3, 90, "Tree/graph isomorphism via degree sequence and neighborhood distances.",
        r"Count the vertices ($8$), edges ($8$), cycles, and distance between the two degree-3 vertices in the given graph.",
        r"The target graph has $8$ vertices, $8$ edges (unicyclic), degree sequence $(3,3,2,2,2,2,1,1)$ with two pendant paths attached around the cycle in the exact adjacency configuration shown in (**B**).",
        [
            ("Match degree sequence & cycle structure", r"Comparing degree-$3$ vertex adjacencies and leaf attachments uniquely identifies (**B**)."),
        ],
    ),
    "gate-2012-cs-q37": sol(
        "C", "easy", 1, 45, "Surjections onto a 2-element set.",
        r"Subtract the $2$ constant functions out of all $2^n$ total functions.",
        r"There are $2^n$ total functions from an $n$-element set to $\{0,1\}$; only the two constant functions fail to be onto, leaving $2^n - 2$ surjections (**C**).",
        [
            ("Complement constant functions", r"Total $2^n$ minus $2$ non-surjective constant maps $= 2^n - 2$ (**C**)."),
        ],
    ),
    "gate-2012-cs-q38": sol(
        "B", "medium", 2, 75, "4-cycles in $K_6$ (official MTA — Marks to All).",
        r"Count ways to pick $4$ vertices ($\binom{6}{4}=15$) and multiply by distinct undirected 4-cycles on $4$ vertices ($3!/2 = 3$), or $2\times$ if directed (official 2012 key awarded Marks to All).",
        r"Choosing $4$ vertices out of $6$ in $\binom{6}{4} = 15$ ways, each $K_4$ subgraph holds $\frac{(4-1)!}{2} = 3$ undirected $4$-cycles ($15 \times 3 = 45$, B), though due to ambiguity around directed cycle ordering GATE 2012 awarded Marks to All (MTA).",
        [
            ("Count undirected 4-cycles in $K_6$", r"$\binom{6}{4} \times \frac{3!}{2} = 15 \times 3 = 45$ (**B**; official GATE 2012 key: Marks to All)."),
        ],
    ),
    "gate-2011-cs-q17": sol(
        "B", "easy", 1, 45, "Planarity of $K_4$ and cube graph $Q_3$.",
        r"Can $K_4$ and the 3-cube $Q_3$ each be drawn on a plane with zero crossing edges?",
        r"Moving one diagonal edge of $K_4$ around the outside eliminates its crossing, and the 3D cube $Q_3$ projects cleanly as one square nested inside another, so both $K_4$ and $Q_3$ are planar (**B**).",
        [
            ("Check planar embeddings", r"$K_4$ is outer-triangular with one interior vertex; $Q_3$ embeds as nested squares joined corner-to-corner. Thus both are planar (**B**)."),
        ],
    ),
    "gate-2011-cs-q30": sol(
        "A", "easy", 2, 60, "FOL definition of primality.",
        r"Read $\neg(x=1)$ together with '$y$ divides $x \Rightarrow y=x \lor y=1$'.",
        r"For positive integers, $x \neq 1$ and every divisor $y$ of $x$ being $1$ or $x$ is literally the definition of a prime number (**A**).",
        [
            ("Decode divisibility clause", r"$\exists z(x=y\cdot z)$ states $y \mid x$; requiring all divisors to lie in $\{1, x\}$ while $x \neq 1$ defines primality (**A**)."),
        ],
    ),
    "gate-2010-cs-q01": sol(
        "C", "easy", 1, 45, "Degree sum $\\sum i_d d = 2|E|$ for trees.",
        r"Notice $\sum_d i_d \cdot d$ simply sums the degrees of all vertices in $G$!",
        r"By the handshaking lemma, $\xi(G) = \sum_{v \in V} \deg(v) = 2|E|$. For trees $S$ and $T$, $|E| = |V|-1$, so $\xi(S)=\xi(T) \implies 2(|S|-1) = 2(|T|-1) \implies |S| = |T|$ (**C**).",
        [
            ("Simplify $\\xi(G)$", r"$\xi(G) = 2|E(G)| = 2(|V(G)|-1)$, so $\xi(S)=\xi(T) \implies |S|=|T|$ (**C**)."),
        ],
    ),
    "gate-2010-cs-q03": sol(
        "C", "easy", 1, 30, "Number of reflexive relations on a 5-element set.",
        r"The $5$ diagonal pairs $(x,x)$ are mandatory, leaving $5^2 - 5 = 20$ free pairs.",
        r"Fixing all $5$ self-loops $(x,x)$ leaves $25 - 5 = 20$ off-diagonal pairs, each present or absent independently: $2^{20}$ reflexive relations (**C**).",
        [
            ("Count free pairs", r"$n^2 - n = 25 - 5 = 20 \implies 2^{20}$ (**C**)."),
        ],
    ),
    "gate-2010-cs-q04": sol(
        "A", "easy", 1, 45, "Cyclic group of cube roots of unity.",
        r"Verify closure, associativity, identity $1$, and inverses ($\omega^{-1} = \omega^2$) under a single binary operation $*$.",
        r"With one operation $*$, $(S, *)$ is the cyclic group of order $3$ ($1 \cdot x = x$, $\omega \cdot \omega^2 = \omega^3 = 1$) (**A**).",
        [
            ("Verify group axioms", r"Closure, associativity of $\mathbb{C}$-multiplication, identity $1$, and inverses $\omega^{-1}=\omega^2$ hold under the single operation $*$ (**A**)."),
        ],
    ),
    "gate-2010-cs-q28": sol(
        "D", "medium", 3, 90, "Graph degree sequence realization (Havel-Hakimi).",
        r"Check the maximum degree bound $\le 7$ in an 8-vertex simple graph first (eliminates IV!), then apply Havel-Hakimi to I, II, III.",
        r"Sequence IV contains degree $8$ on only $8$ vertices, impossible in a simple graph. Reducing II $(6,6,6,6,3,3,2,2)$ via Havel-Hakimi gives $(5,5,5,2,2,2,1) \to (4,4,1,1,1,1) \to (3,0,0,0,1)$, which fails since a degree-3 vertex cannot connect when only one other nonzero vertex remains. I and III are valid (**D**).",
        [
            ("Check max degree and Havel-Hakimi", r"IV has $8 \ge n=8$ (impossible). II reduces $(6,6,6,6,3,3,2,2) \to (5,5,5,2,2,2,1) \to (4,4,1,1,1,1) \to (3,0,0,0,1)$ (impossible). I and III succeed (**D**)."),
        ],
    ),
    "gate-2010-cs-q30": sol(
        "B", "easy", 2, 60, "English reading of $\\forall x\\exists y\\exists t(\\neg F(x,y,t))$.",
        r"Push negation inward in 'No one can fool everyone all the time' ($\neg\exists x\,\forall y\,\forall t\,F(x,y,t)$).",
        r"Applying De Morgan's quantifier laws gives $\neg\exists x\,\forall y\,\forall t\,F(x,y,t) \equiv \forall x\,\exists y\,\exists t\,\neg F(x,y,t)$, literally meaning 'No one can fool everyone all the time' (**B**). Option (C) 'Everyone cannot...' is a misleading English scope ambiguity.",
        [
            ("Negate 'Someone can fool everyone all the time'", r"$\neg\exists x\,\forall y\,\forall t\,F(x,y,t) \equiv \forall x\,\exists y\,\exists t\,\neg F(x,y,t)$, reading 'No one can fool everyone all the time' (**B**)."),
        ],
    ),
    "gate-2010-cs-q34": sol(
        "B", "medium", 3, 90, "Dynamic programming recurrence for exponentially weighted subsequence.",
        r"Whether $a_0$ is omitted or included in the optimal subsequence, notice every kept suffix element $a_k$ ($k \ge 1$) has its weight halved relative to its position starting at $a_1$!",
        r"If $a_0$ is skipped, the maximum weight equals $Y$ (from $a_1,\dots,a_{n-1}$). If $a_0$ is taken first, every subsequent selected element increases its index position by $1$, halving the suffix contribution from $Y$ to $Y/2$, giving $a_0 + Y/2$: $X = \max(Y, a_0 + Y/2)$ (**B**).",
        [
            ("Analyze include vs exclude $a_0$", r"Exclude $a_0$: best weight $= Y$. Include $a_0$: suffix weight halves to $Y/2$, total $= a_0 + Y/2$. Optimal $X = \max(Y, a_0 + Y/2)$ (**B**)."),
        ],
    ),
    "gate-2009-cs-q01": sol(
        "A", "easy", 1, 30, "Group axioms vs Abelian group.",
        r"Which axiom defines an Abelian group rather than a general group?",
        r"Closure, associativity, identity, and inverses define every group, whereas commutativity holds only in Abelian groups (not e.g. $S_3$) (**A**).",
        [
            ("Check axioms", r"Non-Abelian groups like $S_3$ satisfy (B)-(D) without commutativity (**A**)."),
        ],
    ),
    "gate-2009-cs-q02": sol(
        "A", "easy", 1, 30, "Bipartite (no odd cycles) chromatic number.",
        r"By König's theorem, a graph has no odd cycles iff it is bipartite ($2$-colorable), and $n \ge 2$ connected implies at least one edge.",
        r"No odd cycles $\iff$ bipartite $\implies \chi(G) \le 2$. Since $G$ is connected with $n \ge 2$ vertices, it has at least one edge, forcing $\chi(G) = 2$ (**A**).",
        [
            ("Apply bipartite theorem", r"Connected + $n \ge 2$ guarantees an edge ($\chi \ge 2$), and absence of odd cycles guarantees 2-colorability (**A**)."),
        ],
    ),
    "gate-2009-cs-q03": sol(
        "B", "easy", 2, 60, "Pigeonhole principle on vertex degrees ($1 \\dots n-1$).",
        r"Possible degrees in a simple connected graph on $n>2$ vertices range over $\{1, 2, \dots, n-1\}$—only $n-1$ values for $n$ vertices!",
        r"Since the graph is connected with $n > 2$, no vertex has degree $0$, leaving only $n-1$ possible degree values $\{1,2,\dots,n-1\}$ across $n$ vertices. By the pigeonhole principle, at least two vertices must share the same degree (**B**).",
        [
            ("Apply pigeonhole principle", r"$n$ vertices take degrees inside $\{1,\dots,n-1\}$ ($n-1$ values), forcing a collision (**B**)."),
        ],
    ),
    "gate-2009-cs-q04": sol(
        "D", "easy", 1, 45, "Symmetric vs antisymmetric on explicit pair list.",
        r"Look for $(x,y)$ without $(y,x)$ (breaks symmetry) and $(x,z),(z,x)$ with $x \neq z$ (breaks antisymmetry).",
        r"$(x,y) \in R$ yet $(y,x) \notin R$ makes $R$ NOT symmetric; both $(x,z)$ and $(z,x)$ lie in $R$ with $x \neq z$, making $R$ NOT antisymmetric (**D**).",
        [
            ("Find both counterexamples", r"Not symmetric: $(x,y)\in R, (y,x)\notin R$. Not antisymmetric: $(x,z),(z,x)\in R$ with $x \neq z$ (**D**)."),
        ],
    ),
    "gate-2009-cs-q22": sol(
        "C", "easy", 2, 60, "Generators of a 4-element cyclic group from its Cayley table.",
        r"Read off the identity element (row matching column header), then find elements $g$ whose powers $\{g, g^2, g^3, g^4\}$ generate all $4$ elements!",
        r"Row $a$ equals $(a,b,c,d)$, so $a$ is the identity! Then $b*b = a$ gives order $2$ (not a generator). Checking $c$: $c^1=c, c^2=b, c^3=d, c^4=a$ generates all $4$ elements, as does its inverse $d$ (**C**).",
        [
            ("Identify identity and element orders", r"Identity is $a$. Since $b^2=a$, $b$ has order 2. $c^2=b \neq a$ gives $c$ order 4, and $d=c^{-1}$ also has order 4 (**C**)."),
        ],
    ),
    "gate-2009-cs-q23": sol(
        "D", "medium", 2, 75, "FOL meaning of 'Gold and silver ornaments are precious'.",
        r"An ornament cannot simultaneously be BOTH gold and silver ($G(x)\land S(x)$)! 'Gold and silver ornaments' means anything that is gold OR silver ($G(x)\lor S(x)$).",
        r"'Gold and silver ornaments are precious' applies to any ornament that is gold OR silver, i.e. $\forall x((G(x)\lor S(x)) \to P(x))$ (**D**).",
        [
            ("Interpret natural-language 'and' across categories", r"An individual ornament $x$ is precious if it is gold ($G(x)$) or silver ($S(x)$): $\forall x((G(x)\lor S(x))\to P(x))$ (**D**)."),
        ],
    ),
    "gate-2009-cs-q26": sol(
        "B", "easy", 1, 30, "Negation of universal quantifier $\\neg\\forall x\\,P(x)$.",
        r"Apply quantifier negation: $\neg \forall x\, P(x) \equiv \exists x\, \neg P(x)$.",
        r"Statement I ($\neg\forall x\,P(x)$) and Statement IV ($\exists x\,\neg P(x)$) are directly equivalent by quantifier negation (**B**).",
        [
            ("Match quantifier negation", r"I $\equiv$ IV (**B**)."),
        ],
    ),
    "gate-2008-cs-q02": sol(
        "D", "easy", 1, 45, "Boolean set algebra identity.",
        r"Factor $(Q \cap R)$ out of the first two terms: $(P \cap Q \cap R) \cup (P^c \cap Q \cap R) = Q \cap R$.",
        r"Distributing gives $((P\cup P^c) \cap (Q\cap R)) \cup Q^c \cup R^c = (Q \cap R) \cup (Q \cap R)^c = U$ (**D**).",
        [
            ("Simplify via distributivity and De Morgan", r"$(P\cup P^c)\cap Q\cap R = Q\cap R$, and $(Q\cap R) \cup (Q^c \cup R^c) = (Q\cap R)\cup (Q\cap R)^c = U$ (**D**)."),
        ],
    ),
    "gate-2008-cs-q23": sol(
        "C", "hard", 4, 150, "Four Color Theorem vertex-cover upper bound ($3n/4$).",
        r"By the Four Color Theorem, every planar graph is 4-colorable; the largest color class (independent set) has size $\ge n/4$. What is the size of its complement (a vertex cover)?",
        r"Every planar graph can be properly 4-colored, so the largest independent color class $I$ has $|I| \ge n/4$. Its complement $V \setminus I$ is therefore a vertex cover of size at most $n - n/4 = 3n/4$ (**C**).",
        [
            ("Use 4-colorability to bound vertex cover", r"Four Color Theorem gives an independent set $I$ of size $\ge \lceil n/4 \rceil$, whose complement $V\setminus I$ covers all edges with $|V\setminus I| \le 3n/4$ (**C**). (Notice $K_4$ disproves $n/3$ independence in D.)"),
        ],
    ),
    "gate-2008-cs-q30": sol(
        "C", "medium", 3, 90, "FOL scope structure of 'Each FSA has an equivalent PDA'.",
        r"Check variable scoping in (A)-(D): (A) leaves $x$ unbound in the consequent, (D) swaps $x,y$, and GATE 2008 keyed (C) $\forall x\exists y(fsa(x)\land pda(y)\land equivalent(x,y))$ (though strictly $\to$ replaces the first $\land$).",
        r"Comparing the four printed choices, (A) binds $x$ inside the antecedent leaving $x$ free in the consequent, (B) misplaces negation, and (D) swaps predicates $fsa(y)$ and $pda(x)$, making (**C**) the standard consensus selection for GATE 2008 Q30 (noting formally $fsa(x)\to\dots$ is preferred over $\land$).",
        [
            ("Eliminate scoping and variable swaps", r"(A) closes $\forall x$ before $equivalent(x,y)$, (D) reverses $x,y$, and (B) adds spurious $\neg\forall y$, leaving (**C**) as the intended 2008 key (**C**)."),
        ],
    ),
    "gate-2008-cs-q31": sol(
        "B", "easy", 2, 60, "Disjunctive normal form equivalence.",
        r"Look at truth table of I ($P \lor \neg Q$): which single row $(P,Q)$ out of $4$ makes $P \lor \neg Q$ FALSE?",
        r"$P \lor \neg Q$ is FALSE solely at $(P,Q) = (F, T)$, and TRUE on the other $3$ rows: $(T,T), (T,F), (F,F)$. Statement II $\neg(\neg P \land Q) \equiv P \lor \neg Q$ and III $(P\land Q)\lor(P\land\neg Q)\lor(\neg P\land\neg Q)$ match those exact $3$ rows, while IV misses $(F,F)$ and includes $(F,T)$ (**B**).",
        [
            ("Compare minterms", r"I $\equiv P\lor\neg Q \equiv \neg(\neg P\land Q)$ (II) $= m_{00} \lor m_{10} \lor m_{11}$ (III), matching (**B**)."),
        ],
    ),
    "gate-2007-cs-q02": sol(
        "B", "easy", 1, 30, "Largest and smallest equivalence relations on $n$ elements.",
        r"The largest equivalence relation is $S \times S$; the smallest is the identity relation $\{(x,x) \mid x \in S\}$.",
        r"Full relation $S \times S$ has $n^2$ pairs and diagonal identity relation $\Delta_S$ has $n$ pairs (**B**).",
        [
            ("Count ordered pairs", r"$|S\times S| = n^2$ and $|\{(x,x):x\in S\}| = n$ (**B**)."),
        ],
    ),
    "gate-2007-cs-q04": sol(
        "B", "easy", 1, 45, "Minimal non-planar graph ($K_{3,3}$ vs $K_5$).",
        r"Compare Kuratowski's two forbidden minors: $K_5$ ($5$ vertices, $10$ edges) and $K_{3,3}$ ($6$ vertices, $9$ edges).",
        r"By Kuratowski's theorem, every non-planar graph contains a subdivision of $K_{3,3}$ ($6$ vertices, $9$ edges) or $K_5$ ($5$ vertices, $10$ edges), so the minimum-edge non-planar graph is $K_{3,3}$ with $9$ edges and $6$ vertices (**B**).",
        [
            ("Compare $K_{3,3}$ and $K_5$", r"$|E(K_{3,3})| = 9 < 10 = |E(K_5)|$, achieved on $6$ vertices (**B**)."),
        ],
    ),
    "gate-2007-cs-q07": sol(
        "B", "easy", 2, 60, "Closure properties of regular and finite languages.",
        r"Every finite language is regular — check what happens to finite subsets of ANY non-regular language!",
        r"Every finite set is accepted by a finite automaton (hence regular), regardless of whether it sits inside a non-regular language (**B** true). Counterexamples refute the rest: $\{a^n b^n\} \subset (a+b)^*$, $\{a^n b^n\} \cup \{a^m b^k : m\neq k\} = a^* b^*$, and $\bigcup_{n\ge 0}\{a^n b^n\}$ is non-regular.",
        [
            ("Check each option", r"(A) False ($a^n b^n \subset (a+b)^*$). (**B**) True (every finite language is regular). (C) False ($L \cup \overline{L} = \Sigma^*$ is regular). (D) False (any infinite non-regular language is an infinite union of its singleton finite subsets)."),
        ],
    ),
    "gate-2007-cs-q21": sol(
        "A", "easy", 1, 45, "Abelian groups of order $4$.",
        r"By classification of finite Abelian groups, $4 = 2^2$ has partitions $(2)$ and $(1+1)$.",
        r"Up to isomorphism, the only Abelian groups of order $4$ are $\mathbb{Z}_4$ and $\mathbb{Z}_2 \times \mathbb{Z}_2$—exactly $2$ groups (**A**).",
        [
            ("List groups of order 4", r"Cyclic group $\mathbb{Z}_4$ and Klein four-group $\mathbb{Z}_2\times\mathbb{Z}_2$ give $2$ non-isomorphic Abelian groups (**A**)."),
        ],
    ),
    "gate-2007-cs-q22": sol(
        "D", "easy", 1, 45, "FOL negation of 'Every graph is connected'.",
        r"Notice (A), (B), (C) all represent $\exists x(Graph(x) \land \neg Connected(x))$; which option asserts NO graph is connected?",
        r"(A) and (C) simplify to $\exists x(Graph(x)\land\neg Connected(x))$ (B), whereas (**D**) $\forall x(Graph(x)\Rightarrow \neg Connected(x))$ falsely claims ALL graphs are disconnected (**D**).",
        [
            ("Identify false translation", r"(D) claims every graph is disconnected rather than merely denying every graph is connected (**D**)."),
        ],
    ),
    "gate-2007-cs-q23": sol(
        "C", "easy", 2, 60, "Eulerian circuit conditions (connected + all even degrees).",
        r"Recall a finite connected graph is Eulerian iff every vertex has EVEN degree! Test degree parity in (A), (B), (C).",
        r"(A) fails if disconnected ($C_3 \sqcup C_3$); (B) $K_{90}$ is $89$-regular (odd degree!). In (C), $\overline{C_{25}}$ is $(25-1-2)=22$-regular (even!) and connected (complement of $C_{25}$ has diameter 2, since any two vertices share many non-neighbors on a 25-cycle), so $\overline{C_{25}}$ has an Eulerian circuit (**C**).",
        [
            ("Test Eulerian criteria", r"(A) can be disconnected; (B) $K_{90}$ has degree $89$ (odd); (**C**) $\overline{C_{25}}$ is $22$-regular (even) and connected, guaranteeing an Eulerian circuit (**C**)."),
        ],
    ),
    "gate-2007-cs-q26": sol(
        "C", "easy", 2, 60, "Refinement Hasse diagram of set partitions.",
        r"Read carefully: $\pi_i \prec \pi_j$ iff $\pi_i$ refines $\pi_j$ (finer partition is BELOW coarser partition): $\pi_4$ is finest (all singletons), $\pi_1$ is coarsest (one block), while neither $\pi_2=\{\overline{ab},\overline{cd}\}$ nor $\pi_3=\{\overline{abc},\overline{d}\}$ refines the other!",
        r"Singleton partition $\pi_4$ refines both $\pi_2$ and $\pi_3$, and both refine $\pi_1=\{\overline{abcd}\}$. Neither $\pi_2$ nor $\pi_3$ refines the other (since $d$ joins $c$ in $\pi_2$ but stays separate in $\pi_3$, while $c$ joins $ab$ in $\pi_3$), forming the diamond Hasse diagram in (**C**).",
        [
            ("Check refinement comparisons", r"$\pi_4 \prec \pi_2 \prec \pi_1$ and $\pi_4 \prec \pi_3 \prec \pi_1$, while $\pi_2$ and $\pi_3$ are incomparable, forming diamond (**C**)."),
        ],
    ),
}
