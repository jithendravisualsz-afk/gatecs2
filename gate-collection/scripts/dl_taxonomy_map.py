#!/usr/bin/env python3
"""
Verified Digital Logic (2007-2026) classification map across 9 syllabus subtopics:
- dl-boolean: dl-gates, dl-num-systems, dl-float-rep
- dl-combinational: dl-comb-kmap, dl-comb-mux, dl-comb-decoders, dl-comb-adders
- dl-sequential: dl-seq-ff, dl-seq-counters

Cross-subject audit moves:
- Removed from Digital Logic (1):
  * gate-2011-cs-q49 -> pds / pds-c / pds-c-recursion (C recursive function foo(513, 2))
- Moved into Digital Logic (3):
  * gate-2014-cs1-q17 (from compiler-design/cd-tr-opt -> dl-combinational/dl-comb-kmap)
  * gate-2016-cs1-q43 (from algorithms/algo-comp-asymptotic -> dl-combinational/dl-comb-adders)
  * gate-2022-cs-q40 (from coa/coa-isa-addressing -> dl-combinational/dl-comb-decoders)
"""

DL_TOPIC_TO_CHAPTER = {
    "dl-gates": "dl-boolean",
    "dl-num-systems": "dl-boolean",
    "dl-float-rep": "dl-boolean",
    "dl-comb-kmap": "dl-combinational",
    "dl-comb-mux": "dl-combinational",
    "dl-comb-decoders": "dl-combinational",
    "dl-comb-adders": "dl-combinational",
    "dl-seq-ff": "dl-sequential",
    "dl-seq-counters": "dl-sequential",
}

DL_REMOVED_TO_OTHER = {
    "gate-2011-cs-q49": ("pds", "pds-c", "pds-c-recursion", "Recursive C function foo(513, 2), mistakenly tagged under counters"),
}

DL_MOVED_FROM_OTHER = {
    "gate-2014-cs1-q17": ("dl-comb-kmap", "from compiler-design/cd-tr-opt: minimal SOP of 4-variable Boolean expression"),
    "gate-2016-cs1-q43": ("dl-comb-adders", "from algorithms/algo-comp-asymptotic: carry-lookahead adder depth with fan-in <= 2 gates"),
    "gate-2022-cs-q40": ("dl-comb-decoders", "from coa/coa-isa-addressing: digital display system decoder and multiplexer identification"),
}

# Exact topic assignment for all 129 Digital Logic PYQs
DL_CLASSIFICATION = {
    # 2007 (8 items)
    "gate-2007-cs-q03": "dl-gates",
    "gate-2007-cs-q08": "dl-comb-decoders",
    "gate-2007-cs-q09": "dl-comb-kmap",
    "gate-2007-cs-q32": "dl-comb-kmap",
    "gate-2007-cs-q33": "dl-gates",
    "gate-2007-cs-q34": "dl-comb-mux",
    "gate-2007-cs-q35": "dl-comb-adders",
    "gate-2007-cs-q36": "dl-seq-counters",
    # 2008 (5 items)
    "gate-2008-cs-q04": "dl-float-rep",
    "gate-2008-cs-q05": "dl-comb-kmap",
    "gate-2008-cs-q06": "dl-num-systems",
    "gate-2008-cs-q08": "dl-gates",
    "gate-2008-cs-q26": "dl-gates",
    # 2009 (3 items)
    "gate-2009-cs-q05": "dl-num-systems",
    "gate-2009-cs-q06": "dl-gates",
    "gate-2009-cs-q24": "dl-gates",
    # 2010 (5 items)
    "gate-2010-cs-q06": "dl-comb-kmap",
    "gate-2010-cs-q08": "dl-num-systems",
    "gate-2010-cs-q09": "dl-comb-mux",
    "gate-2010-cs-q31": "dl-gates",
    "gate-2010-cs-q32": "dl-seq-counters",
    # 2011 (5 items; q49 removed)
    "gate-2011-cs-q13": "dl-gates",
    "gate-2011-cs-q14": "dl-comb-kmap",
    "gate-2011-cs-q15": "dl-seq-counters",
    "gate-2011-cs-q50": "dl-seq-counters",
    "gate-2011-cs-q51": "dl-seq-counters",
    # 2012 (3 items)
    "gate-2012-cs-q06": "dl-gates",
    "gate-2012-cs-q07": "dl-float-rep",
    "gate-2012-cs-q30": "dl-comb-kmap",
    # 2013 (3 items)
    "gate-2013-cs-q04": "dl-num-systems",
    "gate-2013-cs-q05": "dl-comb-decoders",
    "gate-2013-cs-q21": "dl-gates",
    # 2014 (10 items; includes +1 cs1-q17)
    "gate-2014-cs1-q17": "dl-comb-kmap",
    "gate-2014-cs1-q18": "dl-num-systems",
    "gate-2014-cs1-q55": "dl-comb-mux",
    "gate-2014-cs2-q16": "dl-gates",
    "gate-2014-cs2-q17": "dl-seq-counters",
    "gate-2014-cs2-q18": "dl-num-systems",
    "gate-2014-cs2-q55": "dl-float-rep",
    "gate-2014-cs3-q17": "dl-comb-kmap",
    "gate-2014-cs3-q18": "dl-comb-mux",
    "gate-2014-cs3-q55": "dl-seq-ff",
    "gate-2014-cs3-q65": "dl-gates",
    # 2015 (10 items)
    "gate-2015-cs1-q21": "dl-seq-counters",
    "gate-2015-cs1-q43": "dl-gates",
    "gate-2015-cs1-q53": "dl-seq-ff",
    "gate-2015-cs2-q17": "dl-seq-counters",
    "gate-2015-cs2-q55": "dl-comb-kmap",
    "gate-2015-cs2-q65": "dl-comb-adders",
    "gate-2015-cs3-q16": "dl-gates",
    "gate-2015-cs3-q40": "dl-gates",
    "gate-2015-cs3-q59": "dl-num-systems",
    "gate-2015-cs3-q62": "dl-comb-kmap",
    # 2016 (8 items; includes +1 cs1-q43)
    "gate-2016-cs1-q16": "dl-gates",
    "gate-2016-cs1-q17": "dl-num-systems",
    "gate-2016-cs1-q18": "dl-seq-counters",
    "gate-2016-cs1-q40": "dl-comb-mux",
    "gate-2016-cs1-q43": "dl-comb-adders",
    "gate-2016-cs2-q17": "dl-comb-adders",
    "gate-2016-cs2-q18": "dl-gates",
    "gate-2016-cs2-q19": "dl-num-systems",
    # 2017 (10 items)
    "gate-2017-cs1-q07": "dl-float-rep",
    "gate-2017-cs1-q09": "dl-comb-adders",
    "gate-2017-cs1-q21": "dl-comb-kmap",
    "gate-2017-cs1-q33": "dl-seq-ff",
    "gate-2017-cs2-q01": "dl-num-systems",
    "gate-2017-cs2-q12": "dl-float-rep",
    "gate-2017-cs2-q24": "dl-num-systems",
    "gate-2017-cs2-q27": "dl-gates",
    "gate-2017-cs2-q28": "dl-comb-kmap",
    "gate-2017-cs2-q42": "dl-seq-counters",
    # 2018 (4 items)
    "gate-2018-cs-q14": "dl-gates",
    "gate-2018-cs-q32": "dl-seq-ff",
    "gate-2018-cs-q43": "dl-float-rep",
    "gate-2018-cs-q59": "dl-comb-kmap",
    # 2019 (5 items)
    "gate-2019-cs-q14": "dl-num-systems",
    "gate-2019-cs-q16": "dl-gates",
    "gate-2019-cs-q18": "dl-comb-adders",
    "gate-2019-cs-q40": "dl-gates",
    "gate-2019-cs-q60": "dl-comb-kmap",
    # 2020 (4 items)
    "gate-2020-cs-q29": "dl-comb-mux",
    "gate-2020-cs-q30": "dl-comb-decoders",
    "gate-2020-cs-q38": "dl-gates",
    "gate-2020-cs-q39": "dl-float-rep",
    # 2021 (9 items)
    "gate-2021-cs1-q16": "dl-num-systems",
    "gate-2021-cs1-q34": "dl-float-rep",
    "gate-2021-cs1-q38": "dl-seq-counters",
    "gate-2021-cs1-q52": "dl-gates",
    "gate-2021-cs2-q14": "dl-float-rep",
    "gate-2021-cs2-q15": "dl-comb-mux",
    "gate-2021-cs2-q28": "dl-num-systems",
    "gate-2021-cs2-q54": "dl-num-systems",
    "gate-2021-cs2-q62": "dl-comb-kmap",
    # 2022 (3 items; includes +1 cs-q40)
    "gate-2022-cs-q18": "dl-comb-adders",
    "gate-2022-cs-q40": "dl-comb-decoders",
    "gate-2022-cs-q41": "dl-float-rep",
    # 2023 (5 items)
    "gate-2023-cs-q21": "dl-seq-ff",
    "gate-2023-cs-q32": "dl-num-systems",
    "gate-2023-cs-q43": "dl-seq-ff",
    "gate-2023-cs-q44": "dl-comb-mux",
    "gate-2023-cs-q45": "dl-float-rep",
    # 2024 (8 items)
    "gate-2024-cs1-q13": "dl-comb-adders",
    "gate-2024-cs1-q28": "dl-gates",
    "gate-2024-cs1-q47": "dl-gates",
    "gate-2024-cs1-q64": "dl-comb-mux",
    "gate-2024-cs2-q14": "dl-float-rep",
    "gate-2024-cs2-q30": "dl-gates",
    "gate-2024-cs2-q49": "dl-num-systems",
    "gate-2024-cs2-q50": "dl-gates",
    # 2025 (10 items)
    "gate-2025-cs1-q24": "dl-gates",
    "gate-2025-cs1-q25": "dl-num-systems",
    "gate-2025-cs1-q42": "dl-comb-kmap",
    "gate-2025-cs1-q60": "dl-seq-counters",
    "gate-2025-cs2-q31": "dl-gates",
    "gate-2025-cs2-q32": "dl-comb-adders",
    "gate-2025-cs2-q34": "dl-seq-counters",
    "gate-2025-cs2-q43": "dl-comb-kmap",
    "gate-2025-cs2-q49": "dl-float-rep",
    "gate-2025-cs2-q50": "dl-gates",
    # 2026 (9 items)
    "gate-2026-cs1-q21": "dl-gates",
    "gate-2026-cs1-q22": "dl-comb-adders",
    "gate-2026-cs1-q36": "dl-float-rep",
    "gate-2026-cs1-q37": "dl-seq-counters",
    "gate-2026-cs1-q48": "dl-comb-kmap",
    "gate-2026-cs2-q16": "dl-gates",
    "gate-2026-cs2-q28": "dl-comb-adders",
    "gate-2026-cs2-q34": "dl-float-rep",
    "gate-2026-cs2-q40": "dl-comb-kmap",
    "gate-2026-cs2-q59": "dl-comb-mux",
}

assert len(DL_CLASSIFICATION) == 129, f"Expected 129 items, got {len(DL_CLASSIFICATION)}"
assert all(t in DL_TOPIC_TO_CHAPTER for t in DL_CLASSIFICATION.values())
