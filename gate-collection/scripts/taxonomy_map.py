"""Generalized deterministic mapping from archive taxonomy to GATEOS IDs."""
import json
from pathlib import Path

META = Path(__file__).resolve().parents[1] / 'metadata'

# Specific (subject, chapter, topic) mappings refined beyond chapter defaults.
TOPIC_MAP = {
    ('Algorithms', 'Algorithm Design Techniques', 'Divide and Conquer'): ('algorithms', 'algo-complexity', 'algo-comp-asymptotic'),
    ('Algorithms', 'Algorithm Design Techniques', 'Dynamic Programming'): ('algorithms', 'algo-paradigms', 'algo-par-dp'),
    ('Algorithms', 'Algorithm Design Techniques', 'Greedy Algorithms'): ('algorithms', 'algo-paradigms', 'algo-par-greedy'),
    ('Algorithms', 'NP-Completeness', 'P and NP Classes'): ('toc', 'toc-tm', 'toc-tm-decidability'),
    ('Algorithms', 'Asymptotic Analysis', 'Big-O, Omega, Theta Notations'): ('algorithms', 'algo-complexity', 'algo-comp-asymptotic'),
    ('Algorithms', 'Asymptotic Analysis', 'Recurrence Relations Analysis'): ('algorithms', 'algo-complexity', 'algo-comp-asymptotic'),
    ('Algorithms', 'Graph Algorithms', 'BFS and DFS Traversals'): ('algorithms', 'algo-graphs', 'algo-gr-traversal'),
    ('Algorithms', 'Graph Algorithms', 'Topological Sort'): ('algorithms', 'algo-graphs', 'algo-gr-traversal'),
    ('Algorithms', 'Graph Algorithms', 'Minimum Spanning Trees (Prim, Kruskal)'): ('algorithms', 'algo-graphs', 'algo-gr-sp'),
    ('Algorithms', 'Graph Algorithms', 'Shortest Paths (Dijkstra, Bellman-Ford, Floyd-Warshall)'): ('algorithms', 'algo-graphs', 'algo-gr-sp'),
    ('Compiler Design', 'Code Optimization and Code Generation', 'Data Flow Analysis (Live Variables, Reaching Definitions)'): ('compiler-design', 'cd-translation', 'cd-tr-opt'),
    ('Compiler Design', 'Core Concepts', 'Runtime Environment'): ('compiler-design', 'cd-translation', 'cd-tr-opt'),
    ('Compiler Design', 'Intermediate Code Generation', 'Three-Address Code'): ('compiler-design', 'cd-translation', 'cd-tr-opt'),
    ('Compiler Design', 'Syntax Analysis', 'Top-Down Parsing (LL(1))'): ('compiler-design', 'cd-parsing', 'cd-parse-topdown'),
    ('Compiler Design', 'Syntax Analysis', 'Bottom-Up Parsing (LR, SLR, LALR)'): ('compiler-design', 'cd-parsing', 'cd-parse-bottomup'),
    ('Compiler Design', 'Syntax-Directed Translation', 'Syntax Trees and Translation Schemes'): ('compiler-design', 'cd-translation', 'cd-tr-sdt'),
    ('Computer Networks', 'Core Concepts', 'Physical Layer'): ('cn', 'cn-link', 'cn-lnk-flow'),
    ('Computer Networks', 'Data Link Layer', 'MAC Protocols (CSMA/CD, Pure/Slotted ALOHA)'): ('cn', 'cn-link', 'cn-lnk-mac'),
    ('Computer Networks', 'Network Fundamentals & Physical Layer', 'Data Transmission and Delays'): ('cn', 'cn-link', 'cn-lnk-flow'),
    ('Computer Networks', 'Network Fundamentals & Physical Layer', 'OSI and TCP/IP Reference Models'): ('cn', 'cn-link', 'cn-lnk-flow'),
    ('Computer Networks', 'Network Layer', 'Network Address Translation (NAT)'): ('cn', 'cn-link', 'cn-net-ip'),
    ('Computer Organization and Architecture', 'ALU, Data Path and Control Unit', 'Data Path Design'): ('coa', 'coa-isa', 'coa-isa-control'),
    ('Computer Organization and Architecture', 'I/O Organization', 'Interrupt Driven I/O'): ('coa', 'coa-memory', 'coa-mem-io'),
    ('Computer Organization and Architecture', 'Instruction Pipelining', 'Pipeline Hazards (Structural, Data, Control)'): ('coa', 'coa-pipelining', 'coa-pipe-hazards'),
    ('Computer Organization and Architecture', 'Machine Instructions and Addressing Modes', 'Addressing Modes'): ('coa', 'coa-isa', 'coa-isa-addressing'),
    ('Computer Organization and Architecture', 'Machine Instructions and Addressing Modes', 'Instruction Cycle and Flow'): ('coa', 'coa-isa', 'coa-isa-addressing'),
    ('Computer Organization and Architecture', 'Machine Instructions and Addressing Modes', 'Instruction Formats'): ('coa', 'coa-isa', 'coa-isa-addressing'),
    ('Computer Organization and Architecture', 'Memory Hierarchy', 'Cache Memory (Direct, Associative, Set-Associative)'): ('coa', 'coa-memory', 'coa-mem-cache'),
    ('Computer Organization and Architecture', 'Memory Hierarchy', 'Main Memory and Secondary Storage'): ('coa', 'coa-memory', 'coa-mem-io'),
    ('Database Management Systems', 'Core Concepts', 'SQL'): ('dbms', 'dbms-design', 'dbms-des-sql'),
    ('Database Management Systems', 'Core Concepts', 'Transaction'): ('dbms', 'dbms-txn', 'dbms-txn-serial'),
    ('Database Management Systems', 'Core Concepts', 'Transactions'): ('dbms', 'dbms-txn', 'dbms-txn-serial'),
    ('Database Management Systems', 'Database Design and Normalization', 'Normal Forms (1NF, 2NF, 3NF, BCNF)'): ('dbms', 'dbms-design', 'dbms-des-norm'),
    ('Database Management Systems', 'ER Model and Relational Model', 'Relational Model Constraints'): ('dbms', 'dbms-design', 'dbms-des-er'),
    ('Database Management Systems', 'File Organization and Indexing', 'File Structures (Heap, Sorted)'): ('dbms', 'dbms-txn', 'dbms-txn-btree'),
    ('Database Management Systems', 'Relational Algebra and Calculus', 'Tuple Relational Calculus'): ('dbms', 'dbms-design', 'dbms-des-sql'),
    ('Digital Logic', 'Boolean Algebra', 'Boolean Functions'): ('digital-logic', 'dl-boolean', 'dl-gates'),
    ('Digital Logic', 'Core Concepts', 'Number System'): ('digital-logic', 'dl-boolean', 'dl-num-systems'),
    ('Digital Logic', 'Core Concepts', 'Combinational Circuit'): ('digital-logic', 'dl-combinational', 'dl-comb-mux'),
    ('Digital Logic', 'Core Concepts', 'Sequential Circuit'): ('digital-logic', 'dl-sequential', 'dl-seq-counters'),
    # Syllabus-mapping alignment: Probability belongs under Engineering Mathematics.
    ('Discrete Mathematics', 'Combinatorics', 'Permutations and Combinations'): ('eng-math', 'em-discrete', 'em-dm-graphs'),
    ('Discrete Mathematics', 'Combinatorics', 'Recurrence Relations'): ('eng-math', 'em-discrete', 'em-dm-graphs'),
    ('Discrete Mathematics', 'Core Concepts', 'Group Theory'): ('eng-math', 'em-discrete', 'em-dm-sets'),
    ('Discrete Mathematics', 'Core Concepts', 'Probability Theory'): ('eng-math', 'em-probability', 'em-prob-rv'),
    ('Discrete Mathematics', 'Graph Theory', 'Planarity and Euler Graphs'): ('eng-math', 'em-discrete', 'em-dm-graphs'),
    ('Discrete Mathematics', 'Propositional and First Order Logic', 'Propositional Equivalences'): ('eng-math', 'em-discrete', 'em-dm-logic'),
    ('Discrete Mathematics', 'Sets, Relations, Functions', 'Equivalence Relations and Partitions'): ('eng-math', 'em-discrete', 'em-dm-sets'),
    ('Discrete Mathematics', 'Sets, Relations, Functions', 'Functions and Bijections'): ('eng-math', 'em-discrete', 'em-dm-sets'),
    ('Discrete Mathematics', 'Sets, Relations, Functions', 'Partial Orders and Lattices'): ('eng-math', 'em-discrete', 'em-dm-sets'),
    ('Discrete Mathematics', 'Sets, Relations, Functions', 'Set Operations'): ('eng-math', 'em-discrete', 'em-dm-sets'),
    ('Engineering Mathematics', 'Linear Algebra', 'LU Decomposition'): ('eng-math', 'em-linear-algebra', 'em-la-linear-systems'),
    ('Engineering Mathematics', 'Linear Algebra', 'Matrix Algebra'): ('eng-math', 'em-linear-algebra', 'em-la-matrices'),
    ('General Aptitude', 'Quantitative Aptitude', 'Probability'): ('aptitude', 'ga-quant', 'ga-q-counting'),
    ('General Aptitude', 'Verbal Aptitude', 'Verbal Deductions'): ('aptitude', 'ga-verbal', 'ga-v-rc'),
    ('Operating Systems', 'Core Concepts', 'System Call'): ('os', 'os-processes', 'os-proc-sched'),
    ('Operating Systems', 'Deadlocks', 'Deadlock Necessary Conditions'): ('os', 'os-processes', 'os-proc-deadlock'),
    ('Operating Systems', 'Memory Management', 'Virtual Memory and Demand Paging'): ('os', 'os-memory', 'os-mem-paging'),
    ('Operating Systems', 'Process Management', 'CPU Scheduling Algorithms (FCFS, SJF, SRTF, Round Robin, Priority)'): ('os', 'os-processes', 'os-proc-sched'),
    ('Operating Systems', 'Process Management', 'Process Lifecycle and State Transitions'): ('os', 'os-processes', 'os-proc-sched'),
    ('Operating Systems', 'Process Management', 'Threads and Multithreading'): ('os', 'os-processes', 'os-proc-sched'),
    ('Operating Systems', 'Storage and File Systems', 'File Allocation Methods (Contiguous, Linked, Indexed)'): ('os', 'os-memory', 'os-mem-disk'),
    ('Programming and Data Structures', 'Core Concepts', 'Hashing'): ('pds', 'pds-linear', 'pds-lin-hashing'),
    ('Programming and Data Structures', 'Core Concepts', 'Loop'): ('pds', 'pds-c', 'pds-c-pointers'),
    ('Programming and Data Structures', 'Linear Data Structures', 'Arrays and Matrices'): ('pds', 'pds-c', 'pds-c-pointers'),
    ('Programming and Data Structures', 'Linear Data Structures', 'Linked Lists (Singly, Doubly, Circular)'): ('pds', 'pds-linear', 'pds-lin-lists'),
    ('Programming and Data Structures', 'Linear Data Structures', 'Queues and Circular Queues'): ('pds', 'pds-linear', 'pds-lin-lists'),
    ('Programming and Data Structures', 'Linear Data Structures', 'Stacks and Applications'): ('pds', 'pds-linear', 'pds-lin-lists'),
    ('Programming and Data Structures', 'Non-linear Data Structures', 'Binary Trees and Traversals'): ('pds', 'pds-trees', 'pds-tr-bst'),
    ('Programming and Data Structures', 'Programming in C', 'Control Flow Statements'): ('pds', 'pds-c', 'pds-c-pointers'),
    ('Programming and Data Structures', 'Programming in C', 'Data Types and Operators'): ('pds', 'pds-c', 'pds-c-pointers'),
    ('Programming and Data Structures', 'Programming in C', 'Functions and Parameter Passing'): ('pds', 'pds-c', 'pds-c-recursion'),
    ('Programming and Data Structures', 'Programming in C', 'Pointers and Pointer Arithmetic'): ('pds', 'pds-c', 'pds-c-pointers'),
    ('Theory of Computation', 'Context-Free Languages and Pushdown Automata', 'Ambiguity in Grammars'): ('toc', 'toc-cfg', 'toc-cfg-grammars'),
    ('Theory of Computation', 'Context-Free Languages and Pushdown Automata', 'Context-Free Grammars'): ('toc', 'toc-cfg', 'toc-cfg-grammars'),
    ('Theory of Computation', 'Core Concepts', 'Undecidability'): ('toc', 'toc-tm', 'toc-tm-decidability'),
    ('Theory of Computation', 'Regular Languages and Automata', 'Finite Automata (DFA, NFA, epsilon-NFA)'): ('toc', 'toc-regular', 'toc-reg-dfa'),
    ('Theory of Computation', 'Regular Languages and Automata', 'Pumping Lemma for Regular Languages'): ('toc', 'toc-regular', 'toc-reg-pumping'),
    ('Theory of Computation', 'Regular Languages and Automata', 'Regular Expressions'): ('toc', 'toc-regular', 'toc-reg-dfa'),
}

# Chapter-level fallback mappings across archive CS categories.
CHAPTER_MAP = {
    ('Algorithms', 'Algorithm Design Techniques'): ('algorithms', 'algo-paradigms', 'algo-par-dp'),
    ('Algorithms', 'Asymptotic Analysis'): ('algorithms', 'algo-complexity', 'algo-comp-asymptotic'),
    ('Algorithms', 'Graph Algorithms'): ('algorithms', 'algo-graphs', 'algo-gr-traversal'),
    ('Algorithms', 'NP-Completeness'): ('toc', 'toc-tm', 'toc-tm-decidability'),
    ('Compiler Design', 'Code Optimization and Code Generation'): ('compiler-design', 'cd-translation', 'cd-tr-opt'),
    ('Compiler Design', 'Intermediate Code Generation'): ('compiler-design', 'cd-translation', 'cd-tr-opt'),
    ('Compiler Design', 'Syntax Analysis'): ('compiler-design', 'cd-parsing', 'cd-parse-topdown'),
    ('Compiler Design', 'Syntax-Directed Translation'): ('compiler-design', 'cd-translation', 'cd-tr-sdt'),
    ('Computer Networks', 'Data Link Layer'): ('cn', 'cn-link', 'cn-lnk-mac'),
    ('Computer Networks', 'Network Fundamentals & Physical Layer'): ('cn', 'cn-link', 'cn-lnk-flow'),
    ('Computer Networks', 'Network Layer'): ('cn', 'cn-link', 'cn-net-ip'),
    ('Computer Organization and Architecture', 'ALU, Data Path and Control Unit'): ('coa', 'coa-isa', 'coa-isa-control'),
    ('Computer Organization and Architecture', 'I/O Organization'): ('coa', 'coa-memory', 'coa-mem-io'),
    ('Computer Organization and Architecture', 'Instruction Pipelining'): ('coa', 'coa-pipelining', 'coa-pipe-hazards'),
    ('Computer Organization and Architecture', 'Machine Instructions and Addressing Modes'): ('coa', 'coa-isa', 'coa-isa-addressing'),
    ('Computer Organization and Architecture', 'Memory Hierarchy'): ('coa', 'coa-memory', 'coa-mem-cache'),
    ('Database Management Systems', 'Database Design and Normalization'): ('dbms', 'dbms-design', 'dbms-des-norm'),
    ('Database Management Systems', 'ER Model and Relational Model'): ('dbms', 'dbms-design', 'dbms-des-er'),
    ('Database Management Systems', 'File Organization and Indexing'): ('dbms', 'dbms-txn', 'dbms-txn-btree'),
    ('Database Management Systems', 'Relational Algebra and Calculus'): ('dbms', 'dbms-design', 'dbms-des-sql'),
    ('Digital Logic', 'Boolean Algebra'): ('digital-logic', 'dl-boolean', 'dl-gates'),
    ('Discrete Mathematics', 'Combinatorics'): ('eng-math', 'em-discrete', 'em-dm-sets'),
    ('Discrete Mathematics', 'Graph Theory'): ('eng-math', 'em-discrete', 'em-dm-graphs'),
    ('Discrete Mathematics', 'Propositional and First Order Logic'): ('eng-math', 'em-discrete', 'em-dm-logic'),
    ('Discrete Mathematics', 'Sets, Relations, Functions'): ('eng-math', 'em-discrete', 'em-dm-sets'),
    ('Engineering Mathematics', 'Linear Algebra'): ('eng-math', 'em-linear-algebra', 'em-la-matrices'),
    ('General Aptitude', 'Quantitative Aptitude'): ('aptitude', 'ga-quant', 'ga-q-numbers'),
    ('General Aptitude', 'Verbal Aptitude'): ('aptitude', 'ga-verbal', 'ga-v-rc'),
    ('Operating Systems', 'Deadlocks'): ('os', 'os-processes', 'os-proc-deadlock'),
    ('Operating Systems', 'Memory Management'): ('os', 'os-memory', 'os-mem-paging'),
    ('Operating Systems', 'Process Management'): ('os', 'os-processes', 'os-proc-sched'),
    ('Operating Systems', 'Storage and File Systems'): ('os', 'os-memory', 'os-mem-disk'),
    ('Programming and Data Structures', 'Linear Data Structures'): ('pds', 'pds-linear', 'pds-lin-lists'),
    ('Programming and Data Structures', 'Non-linear Data Structures'): ('pds', 'pds-trees', 'pds-tr-bst'),
    ('Programming and Data Structures', 'Programming in C'): ('pds', 'pds-c', 'pds-c-pointers'),
    ('Theory of Computation', 'Context-Free Languages and Pushdown Automata'): ('toc', 'toc-cfg', 'toc-cfg-grammars'),
    ('Theory of Computation', 'Regular Languages and Automata'): ('toc', 'toc-regular', 'toc-reg-dfa'),
}


def load_valid_triples():
    tax = json.loads((META / 'gateos-taxonomy.json').read_text(encoding='utf-8'))
    return {(s['id'], c['id'], t['id']) for s in tax for c in s['chapters'] for t in c['topics']}


def map_archive_taxonomy(subject, chapter, topic, valid_triples=None):
    """Map archive taxonomy to (subjectId, chapterId, topicId, notes, is_broad_or_fallback)."""
    if valid_triples is None:
        valid_triples = load_valid_triples()
    notes = []
    triple = TOPIC_MAP.get((subject, chapter, topic))
    if triple:
        assert triple in valid_triples, f'Invalid TOPIC_MAP triple: {triple}'
        return (*triple, notes, False)

    if subject == 'Computer Science Core' or chapter == 'Core Concepts':
        notes.append(f'broad_archive_taxonomy_requires_review: {subject} > {chapter} > {topic}')
        # Fall back to chapter map if only topic was unmapped, else return None.
        fb = CHAPTER_MAP.get((subject, chapter))
        if fb:
            assert fb in valid_triples
            return (*fb, notes, True)
        return (None, None, None, notes, True)

    fb = CHAPTER_MAP.get((subject, chapter))
    if fb:
        assert fb in valid_triples, f'Invalid CHAPTER_MAP triple: {fb}'
        notes.append(f'mapped_by_chapter_fallback: {subject} > {chapter} > {topic}')
        return (*fb, notes, True)

    notes.append(f'unmapped_archive_taxonomy: {subject} > {chapter} > {topic}')
    return (None, None, None, notes, True)
