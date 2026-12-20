/**
 * Centralized GATE CSE Syllabus Structure
 * Designed for direct replacement with Supabase table queries (subjects, chapters, topics).
 */

export const SUBJECTS = [
  {
    id: 'eng-math',
    code: 'EM',
    name: 'Engineering Mathematics',
    shortName: 'Engg. Math',
    icon: 'Sigma',
    approxWeightage: '13–15 Marks',
    description: 'Linear Algebra, Calculus, Probability & Statistics, and Discrete Mathematics.',
    chapters: [
      {
        id: 'em-linear-algebra',
        title: 'Linear Algebra',
        topics: [
          { id: 'em-la-matrices', title: 'Matrices', estMinutes: 25, difficulty: 'Core' },
          { id: 'em-la-determinants', title: 'Determinants', estMinutes: 20, difficulty: 'Core' },
          { id: 'em-la-rank', title: 'Rank, Nullity & Vector Spaces', estMinutes: 25, difficulty: 'High Yield' },
          { id: 'em-la-linear-systems', title: 'Systems of Linear Equations & LU Decomposition', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'em-la-eigen', title: 'Eigenvalues and Eigenvectors', estMinutes: 35, difficulty: 'High Yield' },
        ],
      },
      {
        id: 'em-calculus',
        title: 'Calculus',
        topics: [
          { id: 'em-calc-limits', title: 'Limits, Continuity & Differentiability', estMinutes: 25, difficulty: 'Core' },
          { id: 'em-calc-mvt', title: 'Mean Value Theorems & Maxima/Minima', estMinutes: 25, difficulty: 'High Yield' },
          { id: 'em-calc-integration', title: 'Definite Integrals & Evaluation', estMinutes: 20, difficulty: 'Core' },
          { id: 'em-calc-numerical', title: 'Numerical Methods (Legacy)', estMinutes: 25, difficulty: 'Legacy' },
        ],
      },
      {
        id: 'em-probability',
        title: 'Probability and Statistics',
        topics: [
          { id: 'em-prob-bayes', title: 'Classical, Conditional Probability & Bayes Theorem', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'em-prob-rv', title: 'Random Variables & Expectation', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'em-prob-stats', title: 'Mean, Median, Mode, Variance & Standard Deviation', estMinutes: 25, difficulty: 'Core' },
          { id: 'em-prob-dist', title: 'Uniform, Binomial, Normal, Exponential & Poisson Distributions', estMinutes: 35, difficulty: 'Core' },
        ],
      },
      {
        id: 'em-discrete',
        title: 'Discrete Mathematics',
        topics: [
          { id: 'em-dm-logic', title: 'Propositional & First-Order Logic', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'em-dm-sets', title: 'Sets, Relations, Functions, Posets & Lattices', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'em-dm-groups', title: 'Monoids, Groups & Algebraic Structures', estMinutes: 25, difficulty: 'Core' },
          { id: 'em-dm-graphs', title: 'Graph Theory: Connectivity, Matching & Coloring', estMinutes: 35, difficulty: 'High Yield' },
          { id: 'em-dm-combinatorics', title: 'Combinatorics, Recurrence Relations & Generating Functions', estMinutes: 35, difficulty: 'High Yield' },
        ],
      },
    ],
  },
  {
    id: 'digital-logic',
    code: 'DL',
    name: 'Digital Logic',
    shortName: 'Digital Logic',
    icon: 'Cpu',
    approxWeightage: '5–6 Marks',
    description: 'Boolean algebra, combinational and sequential circuits, minimization, and number representation.',
    chapters: [
      {
        id: 'dl-boolean',
        title: 'Boolean Algebra & Number Systems',
        topics: [
          { id: 'dl-gates', title: 'Boolean Algebra & Logic Gates', estMinutes: 25, difficulty: 'Core' },
          { id: 'dl-num-systems', title: 'Number Systems, Conversions & Complements', estMinutes: 25, difficulty: 'High Yield' },
          { id: 'dl-float-rep', title: 'Fixed-Point & IEEE 754 Floating-Point Representation', estMinutes: 25, difficulty: 'High Yield' },
        ],
      },
      {
        id: 'dl-combinational',
        title: 'Combinational Circuits',
        topics: [
          { id: 'dl-comb-kmap', title: 'Boolean Minimization & Karnaugh Maps', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'dl-comb-mux', title: 'Multiplexers & Demultiplexers', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'dl-comb-decoders', title: 'Decoders, Encoders & Code Converters', estMinutes: 25, difficulty: 'Core' },
          { id: 'dl-comb-adders', title: 'Computer Arithmetic, Adders & Comparators', estMinutes: 30, difficulty: 'High Yield' },
        ],
      },
      {
        id: 'dl-sequential',
        title: 'Sequential Circuits',
        topics: [
          { id: 'dl-seq-ff', title: 'Latches & Flip-Flops (SR, JK, D, T)', estMinutes: 25, difficulty: 'Core' },
          { id: 'dl-seq-counters', title: 'Counters, Shift Registers & FSMs', estMinutes: 35, difficulty: 'High Yield' },
        ],
      },
    ],
  },
  {
    id: 'coa',
    code: 'COA',
    name: 'Computer Organization and Architecture',
    shortName: 'COA',
    icon: 'HardDrive',
    approxWeightage: '8–10 Marks',
    description: 'Machine instructions, addressing modes, ALU, pipelining, memory hierarchy, and I/O interface.',
    chapters: [
      {
        id: 'coa-isa',
        title: 'Machine Instructions & Control Unit',
        topics: [
          { id: 'coa-isa-addressing', title: 'Instruction Formats & Addressing Modes', estMinutes: 25, difficulty: 'High Yield' },
          { id: 'coa-isa-control', title: 'Hardwired & Microprogrammed Control', estMinutes: 20, difficulty: 'Core' },
        ],
      },
      {
        id: 'coa-pipelining',
        title: 'Instruction Pipelining',
        topics: [
          { id: 'coa-pipe-hazards', title: 'Pipeline Stages, Speedup & Hazards', estMinutes: 35, difficulty: 'High Yield' },
          { id: 'coa-pipe-forwarding', title: 'Data Forwarding & Branch Prediction', estMinutes: 25, difficulty: 'Core' },
        ],
      },
      {
        id: 'coa-memory',
        title: 'Memory Hierarchy & I/O',
        topics: [
          { id: 'coa-mem-cache', title: 'Cache Mapping, Replacement & AMAT', estMinutes: 35, difficulty: 'High Yield' },
          { id: 'coa-mem-io', title: 'Interrupts, DMA & Secondary Storage', estMinutes: 20, difficulty: 'Core' },
        ],
      },
    ],
  },
  {
    id: 'pds',
    code: 'PDS',
    name: 'Programming and Data Structures',
    shortName: 'Prog. & DS',
    icon: 'Code2',
    approxWeightage: '10–12 Marks',
    description: 'C programming, recursion, pointers, stacks, queues, linked lists, trees, and heaps.',
    chapters: [
      {
        id: 'pds-c',
        title: 'C Programming & Recursion',
        topics: [
          { id: 'pds-c-pointers', title: 'Pointers, Arrays & Parameter Passing', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'pds-c-recursion', title: 'Recursion, Storage Classes & Scope', estMinutes: 25, difficulty: 'High Yield' },
        ],
      },
      {
        id: 'pds-linear',
        title: 'Linear Data Structures',
        topics: [
          { id: 'pds-lin-lists', title: 'Linked Lists, Stacks & Queues', estMinutes: 25, difficulty: 'Core' },
          { id: 'pds-lin-hashing', title: 'Hash Tables & Collision Resolution', estMinutes: 25, difficulty: 'High Yield' },
        ],
      },
      {
        id: 'pds-trees',
        title: 'Trees & Heaps',
        topics: [
          { id: 'pds-tr-bst', title: 'Binary Trees, Traversals & BST', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'pds-tr-avl-heap', title: 'AVL Trees & Binary Heaps', estMinutes: 30, difficulty: 'High Yield' },
        ],
      },
    ],
  },
  {
    id: 'algorithms',
    code: 'ALGO',
    name: 'Algorithms',
    shortName: 'Algorithms',
    icon: 'GitBranch',
    approxWeightage: '8–10 Marks',
    description: 'Asymptotic analysis, sorting, divide & conquer, greedy, dynamic programming, and graph algorithms.',
    chapters: [
      {
        id: 'algo-complexity',
        title: 'Asymptotic Analysis & Recurrences',
        topics: [
          { id: 'algo-comp-asymptotic', title: 'Asymptotic Notations & Master Theorem', estMinutes: 25, difficulty: 'High Yield' },
          { id: 'algo-comp-sorting', title: 'Searching & Sorting Lower Bounds', estMinutes: 25, difficulty: 'Core' },
        ],
      },
      {
        id: 'algo-paradigms',
        title: 'Algorithm Design Paradigms',
        topics: [
          { id: 'algo-par-greedy', title: 'Greedy Algorithms (Huffman, MST)', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'algo-par-dp', title: 'Dynamic Programming (LCS, Matrix Chain, Knapsack)', estMinutes: 35, difficulty: 'High Yield' },
        ],
      },
      {
        id: 'algo-graphs',
        title: 'Graph Algorithms',
        topics: [
          { id: 'algo-gr-traversal', title: 'BFS, DFS & Topological Sort', estMinutes: 25, difficulty: 'High Yield' },
          { id: 'algo-gr-sp', title: 'Shortest Paths (Dijkstra, Bellman-Ford, Floyd-Warshall)', estMinutes: 30, difficulty: 'High Yield' },
        ],
      },
    ],
  },
  {
    id: 'toc',
    code: 'TOC',
    name: 'Theory of Computation',
    shortName: 'TOC',
    icon: 'Workflow',
    approxWeightage: '7–9 Marks',
    description: 'Regular languages, finite automata, context-free grammars, PDA, Turing machines, and decidability.',
    chapters: [
      {
        id: 'toc-regular',
        title: 'Regular Languages & Finite Automata',
        topics: [
          { id: 'toc-reg-dfa', title: 'DFA, NFA & Regular Expressions', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'toc-reg-pumping', title: 'Myhill-Nerode & Pumping Lemma', estMinutes: 25, difficulty: 'Core' },
        ],
      },
      {
        id: 'toc-cfg',
        title: 'Context-Free Languages & PDA',
        topics: [
          { id: 'toc-cfg-grammars', title: 'CFGs, Ambiguity & Normal Forms', estMinutes: 25, difficulty: 'Core' },
          { id: 'toc-cfg-pda', title: 'Pushdown Automata & Closure Properties', estMinutes: 25, difficulty: 'High Yield' },
        ],
      },
      {
        id: 'toc-tm',
        title: 'Turing Machines & Undecidability',
        topics: [
          { id: 'toc-tm-decidability', title: 'Decidable vs Recognizable Languages & Rice Theorem', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'toc-tm-reductions', title: 'Halting Problem & Countability', estMinutes: 25, difficulty: 'Core' },
        ],
      },
    ],
  },
  {
    id: 'compiler-design',
    code: 'CD',
    name: 'Compiler Design',
    shortName: 'Compilers',
    icon: 'FileCode2',
    approxWeightage: '4–5 Marks',
    description: 'Lexical analysis, parsing (LL, LR), syntax-directed translation, intermediate code, and optimization.',
    chapters: [
      {
        id: 'cd-parsing',
        title: 'Lexical Analysis & Parsing',
        topics: [
          { id: 'cd-parse-topdown', title: 'FIRST, FOLLOW & LL(1) Parsing', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'cd-parse-bottomup', title: 'LR(0), SLR(1), LALR(1) & CLR(1) Parsers', estMinutes: 35, difficulty: 'High Yield' },
        ],
      },
      {
        id: 'cd-translation',
        title: 'Translation & Optimization',
        topics: [
          { id: 'cd-tr-sdt', title: 'Syntax-Directed Translation (S & L-Attributed)', estMinutes: 25, difficulty: 'High Yield' },
          { id: 'cd-tr-opt', title: 'Three-Address Code, DAG & Liveness Analysis', estMinutes: 25, difficulty: 'Core' },
        ],
      },
    ],
  },
  {
    id: 'os',
    code: 'OS',
    name: 'Operating Systems',
    shortName: 'OS',
    icon: 'Layers',
    approxWeightage: '8–10 Marks',
    description: 'Processes, threads, CPU scheduling, synchronization, deadlocks, memory management, and file systems.',
    chapters: [
      {
        id: 'os-processes',
        title: 'Processes, Threads & Scheduling',
        topics: [
          { id: 'os-proc-sched', title: 'CPU Scheduling Algorithms (FCFS, SJF, RR, SRTF)', estMinutes: 25, difficulty: 'High Yield' },
          { id: 'os-proc-sync', title: 'Process Synchronization, Semaphores & Monitors', estMinutes: 35, difficulty: 'High Yield' },
          { id: 'os-proc-deadlock', title: 'Deadlocks & Banker Algorithm', estMinutes: 25, difficulty: 'Core' },
        ],
      },
      {
        id: 'os-memory',
        title: 'Virtual Memory & Storage',
        topics: [
          { id: 'os-mem-paging', title: 'Paging, Multi-level Page Tables & TLB', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'os-mem-replacement', title: 'Page Replacement & Thrashing', estMinutes: 25, difficulty: 'Core' },
          { id: 'os-mem-disk', title: 'File Systems, Inodes & Disk Scheduling', estMinutes: 25, difficulty: 'Core' },
        ],
      },
    ],
  },
  {
    id: 'dbms',
    code: 'DBMS',
    name: 'Database Management Systems',
    shortName: 'DBMS',
    icon: 'Database',
    approxWeightage: '7–9 Marks',
    description: 'ER model, relational algebra, SQL, normalization, transactions, concurrency control, and indexing.',
    chapters: [
      {
        id: 'dbms-design',
        title: 'Relational Model & Normalization',
        topics: [
          { id: 'dbms-des-er', title: 'ER Diagrams & Relational Algebra / Tuple Calculus', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'dbms-des-norm', title: 'Functional Dependencies & Normal Forms (1NF–BCNF)', estMinutes: 35, difficulty: 'High Yield' },
          { id: 'dbms-des-sql', title: 'SQL Queries, Joins & Nested Subqueries', estMinutes: 30, difficulty: 'High Yield' },
        ],
      },
      {
        id: 'dbms-txn',
        title: 'Transactions & Indexing',
        topics: [
          { id: 'dbms-txn-serial', title: 'Conflict Serializability & 2PL / Timestamp Protocols', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'dbms-txn-btree', title: 'B-Trees & B+ Trees Indexing', estMinutes: 25, difficulty: 'High Yield' },
        ],
      },
    ],
  },
  {
    id: 'cn',
    code: 'CN',
    name: 'Computer Networks',
    shortName: 'Comp. Networks',
    icon: 'Network',
    approxWeightage: '7–9 Marks',
    description: 'OSI/TCP-IP layers, data link protocols, IPv4/CIDR, routing, TCP congestion control, and application protocols.',
    chapters: [
      {
        id: 'cn-link',
        title: 'Data Link & Network Layer',
        topics: [
          { id: 'cn-lnk-flow', title: 'Framing, CRC, Stop-and-Wait & Sliding Window', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'cn-lnk-mac', title: 'CSMA/CD, Ethernet & Switching', estMinutes: 25, difficulty: 'Core' },
          { id: 'cn-net-ip', title: 'IPv4 Addressing, Subnetting & CIDR', estMinutes: 30, difficulty: 'High Yield' },
          { id: 'cn-net-routing', title: 'Distance Vector & Link State Routing', estMinutes: 25, difficulty: 'Core' },
        ],
      },
      {
        id: 'cn-transport',
        title: 'Transport & Application Layer',
        topics: [
          { id: 'cn-tr-tcp', title: 'TCP State Machine, Flow & Congestion Control', estMinutes: 35, difficulty: 'High Yield' },
          { id: 'cn-tr-app', title: 'DNS, HTTP, SMTP & Socket Basics', estMinutes: 20, difficulty: 'Core' },
        ],
      },
    ],
  },
  {
    id: 'aptitude',
    code: 'GA',
    name: 'General Aptitude',
    shortName: 'Gen. Aptitude',
    icon: 'Sparkles',
    approxWeightage: '15 Marks',
    description: 'Verbal aptitude, quantitative aptitude, analytical reasoning, and spatial aptitude.',
    chapters: [
      {
        id: 'ga-quant',
        title: 'Quantitative & Analytical Aptitude',
        topics: [
          { id: 'ga-q-numbers', title: 'Number Properties, Percentages & Ratios', estMinutes: 25, difficulty: 'High Yield' },
          { id: 'ga-q-counting', title: 'Permutations, Combinations & Work/Time', estMinutes: 25, difficulty: 'High Yield' },
          { id: 'ga-q-di', title: 'Data Interpretation & Spatial Reasoning', estMinutes: 25, difficulty: 'Core' },
        ],
      },
      {
        id: 'ga-verbal',
        title: 'Verbal Aptitude',
        topics: [
          { id: 'ga-v-grammar', title: 'Grammar, Sentence Completion & Vocabulary', estMinutes: 20, difficulty: 'Core' },
          { id: 'ga-v-rc', title: 'Reading Comprehension & Logical Deduction', estMinutes: 20, difficulty: 'Core' },
        ],
      },
    ],
  },
];

/**
 * Helper selectors (mirrors future Supabase query functions)
 */
export function getAllTopicsFlat() {
  const list = [];
  for (const subject of SUBJECTS) {
    for (const chapter of subject.chapters) {
      for (const topic of chapter.topics) {
        list.push({
          ...topic,
          subjectId: subject.id,
          subjectName: subject.name,
          subjectShort: subject.shortName,
          chapterId: chapter.id,
          chapterTitle: chapter.title,
        });
      }
    }
  }
  return list;
}

export function getSubjectById(subjectId) {
  return SUBJECTS.find((s) => s.id === subjectId) || null;
}

export function getTopicContext(topicId) {
  const flat = getAllTopicsFlat();
  const idx = flat.findIndex((t) => t.id === topicId);
  if (idx === -1) return null;
  const current = flat[idx];
  const prev = idx > 0 ? flat[idx - 1] : null;
  const next = idx < flat.length - 1 ? flat[idx + 1] : null;
  const subject = getSubjectById(current.subjectId);
  return { current, prev, next, subject };
}
