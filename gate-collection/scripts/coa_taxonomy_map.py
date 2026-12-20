#!/usr/bin/env python3
"""
Verified COA (2007-2026) classification map across 7 syllabus subtopics:
- coa-isa:
  * coa-isa-addressing : Instruction Formats & Addressing Modes
  * coa-isa-control    : ALU, Datapath & Control Unit
- coa-pipelining:
  * coa-pipe-hazards   : Pipeline Stages, Speedup & Hazards
  * coa-pipe-forwarding: Data Forwarding & Branch Prediction
- coa-memory:
  * coa-mem-cache      : Cache Mapping, Replacement & AMAT
  * coa-mem-main       : Main Memory, DRAM & Secondary Storage
  * coa-mem-io         : I/O Interfaces, Interrupts & DMA

Cross-subject audit moves:
- Removed from COA (1):
  * gate-2007-cs-q79 -> toc / toc-cfg / toc-cfg-grammars (CFG derivation trees for Q.78)
- Moved into COA (1):
  * gate-2007-cs-q81 -> coa / coa-memory / coa-mem-cache (linked part 3 of cache miss/replacement Q.80-Q.81, previously in os/os-mem-replacement)
"""

COA_TOPIC_TO_CHAPTER = {
    "coa-isa-addressing": "coa-isa",
    "coa-isa-control": "coa-isa",
    "coa-pipe-hazards": "coa-pipelining",
    "coa-pipe-forwarding": "coa-pipelining",
    "coa-mem-cache": "coa-memory",
    "coa-mem-main": "coa-memory",
    "coa-mem-io": "coa-memory",
}

COA_REMOVED_TO_OTHER = {
    "gate-2007-cs-q79": ("toc", "toc-cfg", "toc-cfg-grammars", "CFG derivation trees for grammar Q.78, mistakenly tagged under COA"),
}

COA_MOVED_FROM_OTHER = {
    "gate-2007-cs-q81": ("coa-mem-cache", "from os/os-mem-replacement: linked cache block replacement lines for 2D array traversal"),
}

COA_CLASSIFICATION = {
    # 2026 (12 items)
    "gate-2026-cs1-q14": "coa-isa-addressing",
    "gate-2026-cs1-q15": "coa-isa-addressing",
    "gate-2026-cs1-q16": "coa-pipe-hazards",
    "gate-2026-cs1-q38": "coa-mem-cache",
    "gate-2026-cs1-q59": "coa-mem-main",       # Disk RPM, seek, sector transfer
    "gate-2026-cs1-q60": "coa-pipe-hazards",
    "gate-2026-cs2-q18": "coa-mem-io",         # Vectored vs non-vectored & daisy-chain interrupts
    "gate-2026-cs2-q44": "coa-isa-addressing",
    "gate-2026-cs2-q52": "coa-mem-cache",
    "gate-2026-cs2-q53": "coa-mem-main",       # Secondary storage free-block linked list
    "gate-2026-cs2-q56": "coa-mem-cache",
    "gate-2026-cs2-q57": "coa-pipe-hazards",
    # 2025 (10 items)
    "gate-2025-cs1-q11": "coa-mem-io",
    "gate-2025-cs1-q27": "coa-isa-control",    # Partial datapath Mux_A/Mux_B/ALU
    "gate-2025-cs1-q36": "coa-mem-cache",
    "gate-2025-cs1-q37": "coa-isa-addressing",
    "gate-2025-cs1-q53": "coa-mem-cache",
    "gate-2025-cs2-q28": "coa-isa-addressing",
    "gate-2025-cs2-q39": "coa-mem-cache",
    "gate-2025-cs2-q55": "coa-mem-cache",
    "gate-2025-cs2-q56": "coa-pipe-hazards",
    "gate-2025-cs2-q61": "coa-isa-addressing", # CPI & clock cycle time
    # 2024 (12 items)
    "gate-2024-cs1-q15": "coa-mem-io",
    "gate-2024-cs1-q30": "coa-pipe-forwarding",
    "gate-2024-cs1-q53": "coa-mem-cache",
    "gate-2024-cs1-q54": "coa-mem-main",       # 512 GB hard disk cylinders
    "gate-2024-cs1-q55": "coa-pipe-hazards",   # Multicore speedup/overhead
    "gate-2024-cs1-q56": "coa-mem-cache",
    "gate-2024-cs2-q11": "coa-mem-io",         # DMA cycle-stealing transfer rate
    "gate-2024-cs2-q31": "coa-pipe-hazards",
    "gate-2024-cs2-q53": "coa-mem-main",       # Disk RPM, seek time, sector reads
    "gate-2024-cs2-q57": "coa-isa-addressing",
    "gate-2024-cs2-q58": "coa-pipe-hazards",
    "gate-2024-cs2-q61": "coa-isa-addressing",
    # 2023 (5 items)
    "gate-2023-cs-q33": "coa-pipe-hazards",
    "gate-2023-cs-q34": "coa-mem-io",          # Polling vs interrupt CPU time ratio
    "gate-2023-cs-q41": "coa-isa-addressing",
    "gate-2023-cs-q42": "coa-mem-main",        # 4KB byte-addressable memory using 1KB blocks + CS decoder
    "gate-2023-cs-q64": "coa-mem-cache",
    # 2022 (5 items)
    "gate-2022-cs-q17": "coa-mem-io",          # DMA bulk transfer throughput
    "gate-2022-cs-q24": "coa-mem-cache",
    "gate-2022-cs-q33": "coa-mem-cache",
    "gate-2022-cs-q54": "coa-mem-cache",
    "gate-2022-cs-q61": "coa-pipe-forwarding",
    # 2021 (7 items)
    "gate-2021-cs1-q32": "coa-mem-cache",
    "gate-2021-cs1-q63": "coa-pipe-hazards",
    "gate-2021-cs1-q65": "coa-isa-addressing",
    "gate-2021-cs2-q29": "coa-mem-cache",
    "gate-2021-cs2-q30": "coa-mem-io",         # DMA cycle-stealing rate
    "gate-2021-cs2-q37": "coa-mem-cache",
    "gate-2021-cs2-q63": "coa-pipe-forwarding",
    # 2020 (6 items)
    "gate-2020-cs-q13": "coa-mem-io",
    "gate-2020-cs-q14": "coa-isa-control",     # Single-bus datapath micro-operations
    "gate-2020-cs-q31": "coa-mem-cache",
    "gate-2020-cs-q40": "coa-mem-cache",
    "gate-2020-cs-q53": "coa-pipe-hazards",
    "gate-2020-cs-q54": "coa-isa-addressing",
    # 2019 (3 items)
    "gate-2019-cs-q11": "coa-mem-cache",
    "gate-2019-cs-q12": "coa-mem-main",        # DRAM chip select logic
    "gate-2019-cs-q55": "coa-mem-cache",
    # 2018 (6 items)
    "gate-2018-cs-q15": "coa-isa-control",     # RISC characteristics & hardwired control
    "gate-2018-cs-q19": "coa-mem-io",
    "gate-2018-cs-q33": "coa-mem-main",        # DRAM refresh cycle availability
    "gate-2018-cs-q44": "coa-mem-cache",
    "gate-2018-cs-q60": "coa-pipe-hazards",
    "gate-2018-cs-q61": "coa-isa-addressing",
    # 2017 (9 items)
    "gate-2017-cs1-q11": "coa-isa-addressing",
    "gate-2017-cs1-q25": "coa-mem-cache",
    "gate-2017-cs1-q49": "coa-isa-addressing",
    "gate-2017-cs1-q50": "coa-pipe-hazards",
    "gate-2017-cs1-q51": "coa-mem-cache",
    "gate-2017-cs1-q54": "coa-mem-cache",
    "gate-2017-cs2-q29": "coa-mem-cache",
    "gate-2017-cs2-q45": "coa-mem-cache",
    "gate-2017-cs2-q53": "coa-mem-cache",
    # 2016 (8 items)
    "gate-2016-cs1-q41": "coa-mem-io",         # DMA 16-bit data count register transfers
    "gate-2016-cs1-q42": "coa-pipe-hazards",
    "gate-2016-cs2-q20": "coa-isa-addressing",
    "gate-2016-cs2-q40": "coa-pipe-hazards",
    "gate-2016-cs2-q41": "coa-isa-addressing",
    "gate-2016-cs2-q42": "coa-mem-cache",
    "gate-2016-cs2-q43": "coa-pipe-hazards",
    "gate-2016-cs2-q60": "coa-mem-cache",
    # 2015 (10 items)
    "gate-2015-cs1-q22": "coa-isa-addressing",
    "gate-2015-cs1-q54": "coa-mem-main",       # Disk seek + rotational latency
    "gate-2015-cs1-q55": "coa-pipe-hazards",
    "gate-2015-cs2-q18": "coa-mem-cache",
    "gate-2015-cs2-q42": "coa-mem-main",       # Disk read/write sector time
    "gate-2015-cs2-q53": "coa-pipe-forwarding",
    "gate-2015-cs2-q54": "coa-isa-addressing",
    "gate-2015-cs3-q34": "coa-mem-cache",
    "gate-2015-cs3-q48": "coa-pipe-hazards",
    "gate-2015-cs3-q49": "coa-pipe-hazards",
    # 2014 (11 items)
    "gate-2014-cs1-q19": "coa-isa-addressing",
    "gate-2014-cs1-q53": "coa-pipe-hazards",
    "gate-2014-cs1-q54": "coa-mem-cache",
    "gate-2014-cs1-q65": "coa-isa-addressing", # Processor CPI & clock frequency
    "gate-2014-cs2-q19": "coa-mem-cache",
    "gate-2014-cs2-q53": "coa-mem-cache",
    "gate-2014-cs2-q54": "coa-mem-cache",
    "gate-2014-cs2-q65": "coa-mem-main",       # Interleaved 8-module main memory bus
    "gate-2014-cs3-q19": "coa-pipe-hazards",
    "gate-2014-cs3-q53": "coa-pipe-hazards",
    "gate-2014-cs3-q54": "coa-mem-cache",
    # 2013 (5 items)
    "gate-2013-cs-q20": "coa-mem-cache",
    "gate-2013-cs-q28": "coa-mem-io",          # Interrupt service micro-ops MBR<-PC, MAR<-X, PC<-Y
    "gate-2013-cs-q29": "coa-mem-main",        # Disk cylinder/surface/sector addressing
    "gate-2013-cs-q45": "coa-pipe-forwarding",
    "gate-2013-cs-q46": "coa-mem-main",        # 16Kx16 RAM from 1Kx8 chips + decoders
    # 2012 (4 items)
    "gate-2012-cs-q19": "coa-mem-main",        # ROM size for 4-bit multiplier
    "gate-2012-cs-q20": "coa-pipe-hazards",
    "gate-2012-cs-q54": "coa-mem-cache",
    "gate-2012-cs-q55": "coa-mem-cache",
    # 2011 (6 items)
    "gate-2011-cs-q11": "coa-mem-io",
    "gate-2011-cs-q21": "coa-isa-addressing",
    "gate-2011-cs-q28": "coa-mem-io",          # DMA vs interrupt-driven I/O speedup
    "gate-2011-cs-q41": "coa-pipe-hazards",
    "gate-2011-cs-q43": "coa-mem-cache",
    "gate-2011-cs-q44": "coa-mem-main",        # Disk startup library seeks
    # 2010 (4 items)
    "gate-2010-cs-q07": "coa-mem-main",        # 4MB DRAM refresh cycles
    "gate-2010-cs-q33": "coa-pipe-forwarding",
    "gate-2010-cs-q48": "coa-mem-cache",
    "gate-2010-cs-q49": "coa-mem-cache",
    # 2009 (6 items)
    "gate-2009-cs-q07": "coa-mem-main",        # 256KB from 32Kx1 RAM chips
    "gate-2009-cs-q08": "coa-mem-io",
    "gate-2009-cs-q28": "coa-pipe-hazards",
    "gate-2009-cs-q29": "coa-mem-cache",
    "gate-2009-cs-q51": "coa-mem-main",        # Disk sector layout (linked Q.51/Q.52)
    "gate-2009-cs-q52": "coa-mem-main",        # Disk address of sector 1039
    # 2008 (13 items)
    "gate-2008-cs-q32": "coa-mem-main",        # Disk seek latency vs inertia
    "gate-2008-cs-q33": "coa-isa-addressing",
    "gate-2008-cs-q34": "coa-isa-control",     # RFE Return from Exception privileged/trap
    "gate-2008-cs-q35": "coa-mem-cache",
    "gate-2008-cs-q36": "coa-pipe-forwarding",
    "gate-2008-cs-q37": "coa-isa-addressing",
    "gate-2008-cs-q38": "coa-mem-cache",       # Earliest data TLB lookup in pipeline
    "gate-2008-cs-q64": "coa-mem-io",          # Synchronous vs asynchronous I/O ISR
    "gate-2008-cs-q71": "coa-mem-cache",
    "gate-2008-cs-q72": "coa-mem-cache",
    "gate-2008-cs-q73": "coa-mem-cache",
    "gate-2008-cs-q76": "coa-pipe-forwarding",
    "gate-2008-cs-q77": "coa-pipe-forwarding",
    # 2007 (8 items: 8 - q79 + q81)
    "gate-2007-cs-q10": "coa-mem-cache",
    "gate-2007-cs-q11": "coa-mem-main",        # Disk pack capacity & sector address bits
    "gate-2007-cs-q37": "coa-pipe-forwarding",
    "gate-2007-cs-q71": "coa-isa-addressing",
    "gate-2007-cs-q72": "coa-isa-addressing",
    "gate-2007-cs-q73": "coa-isa-addressing",
    "gate-2007-cs-q80": "coa-mem-cache",
    "gate-2007-cs-q81": "coa-mem-cache",       # Moved from os/os-mem-replacement
}

assert len(COA_CLASSIFICATION) == 150, f"Expected 150 COA items, got {len(COA_CLASSIFICATION)}"
for qid, tid in COA_CLASSIFICATION.items():
    assert tid in COA_TOPIC_TO_CHAPTER, f"Unknown topic {tid} for {qid}"
