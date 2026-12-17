# Proposed syllabus crosswalk — GATE 2026 CS and GA

Baseline: the two official IIT Guwahati syllabus PDFs in documents/. The comparison is against the 72 topic titles under the 29 chapters of GATEOS at b6234f0 (metadata/gateos-taxonomy.json). “Gap” means a concept lacks an explicit topic title or needs its scope checked. A navigation title does not establish instructional coverage. Existing slugs are proposed destinations, not changes. Cross-listing can preserve an existing route when the official section differs.

| Official area | Existing chapter IDs | Proposed treatment and uncovered details |
|---|---|---|
| Discrete mathematics | em-discrete | Keep logic, sets and graph topics. Expand the graph/combinatorics mapping to distinguish matching, coloring, counting, recurrences and generating functions. Check lattices, monoids and groups explicitly. |
| Linear algebra | em-linear-algebra | Retain matrices, determinants, systems, rank and eigen topics. Add LU decomposition under the existing chapter. |
| Calculus | em-calculus | The three current topics cover the named headings. Audit the content of extrema, mean-value theorems and integration individually. |
| Probability and statistics | em-probability | Use em-prob-bayes for conditional probability and em-prob-rv for random variables. Include binomial distribution and descriptive statistics explicitly. |
| Digital logic | dl-boolean, dl-combinational, dl-sequential | Retain gates, minimization, major combinational blocks and sequential topics. Check fixed-point arithmetic and arithmetic overflow beyond the named floating-point topic. |
| Organization | coa-isa, coa-pipelining, coa-memory | Good homes for addressing, control, pipelines, cache and I/O. Map ALU and datapath explicitly, distinguish main memory from cache and secondary storage. |
| C and data structures | pds-c, pds-linear, pds-trees | Keep arrays, recursion, lists, stacks, queues, BSTs and heaps. Cross-link graph representation with algo-graphs. Hashing can retain pds-lin-hashing with an Algorithms cross-reference. |
| Algorithms | algo-complexity, algo-paradigms, algo-graphs | Keep traversal, shortest paths, MST, greedy and dynamic programming. Distinguish search/sort algorithms from lower bounds. Add explicit divide-and-conquer and worst-case space complexity coverage. |
| Computation theory | toc-regular, toc-cfg, toc-tm | Keep machines, expressions, grammars, PDA and decidability. Check pumping arguments for both regular and context-free languages and explicit Turing-machine models. |
| Compilers | cd-parsing, cd-translation | Retain parsing, syntax-directed translation and intermediate code. Add explicit lexical analysis and runtime environments. Cover local optimization, constant propagation and common-subexpression elimination as well as liveness. |
| Operating systems | os-processes, os-memory | Retain scheduling, synchronization, deadlock, paging and file systems. Provide explicit system calls, process/thread semantics and IPC. Check I/O scheduling beyond disk examples. |
| Databases | dbms-design, dbms-txn | Keep relational operations, tuple calculus, SQL, normal forms, B/B+ trees and transactions. Add explicit integrity constraints and file organization. The existing indexing route can stay stable. |
| Networks | cn-link, cn-transport | Preserve cn-net-ip and cn-net-routing even though they sit under cn-link. Explicitly map OSI/TCP-IP layers, packet/circuit/virtual-circuit switching, bridging, flooding, fragmentation, ARP, DHCP, ICMP, NAT, UDP, FTP and email. Audit which already occur inside broader lessons. |
| Verbal GA | ga-verbal | Keep grammar, vocabulary and comprehension routes. Map contextual idioms and narrative sequencing. |
| Quantitative GA | ga-quant | Keep percentages, ratios, combinatorics and data interpretation. Check powers/logs, series, estimation, geometry, mensuration, descriptive statistics and probability. |
| Analytical GA | ga-verbal, ga-quant | Logical deduction currently sits with reading comprehension. Cross-link induction, analogies and number relations explicitly. |
| Spatial GA | ga-quant | ga-q-di names spatial reasoning. Distinguish transformations, folding/cutting and 2D/3D assembly; a broad title is insufficient evidence of coverage. |

## Record-level classification findings

* 2026 CS1 official Q11 (archive Set1-Q1) is a probability experiment. The archive puts it under Discrete Mathematics. The official syllabus distinguishes Probability and Statistics inside Engineering Mathematics. Propose em-probability, with em-prob-bayes as a possible secondary target; the exact topic warrants review.
* 2026 CS1 official Q1 (archive Set1-Q56) tests an antonym. The archive topic is Verbal Deductions. Propose ga-v-grammar, whose current title includes vocabulary. This is a vocabulary item within GA.
* 2026 CS1 official Q8 (archive Set1-Q63) asks about maximizing an expression involving a given function. Its archive topic is Probability. Retain GA as the official section and review the quantitative/functions classification.
* GATE assigns CS or GA in these keys. Finer topic labels are editorial judgments. The archive has 80 distinct topic labels and uses broad fallback categories. Do not use those labels as evidence of official classification.
