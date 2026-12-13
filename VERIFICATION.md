# Verification and Release Notes — Preprint 1 (13 December 2026)

This document records the independent adversarial audit findings incorporated into Preprint 1 (`v1.0`) of *EFX through Four Chores Beyond Twice the Population* and the exact verification checks replayed for this release.

## Edits incorporated from the independent adversarial review

A separate read-only Codex session audited all fifteen sections of the proof (Theorem P and Proposition Q), both C++17 certificate generators, both exact Python certificate checkers, and both polynomial-time allocators. It found no substantive mathematical gap in Theorem P or Proposition Q and independently reconstructed all 341,975 projection witnesses and 15,920 lifted profiles in memory. Based on its findings, Preprint 1 incorporates four concrete repairs relative to the initial local draft:

1. **Section 9 (reservation count in two-agent saturated groups):** Replaced the incorrect instruction "one reservation per agent in each other two-agent group" with "one reservation per remaining two-agent group" (yielding the exact totals $2+1=3$ for $(3,4)$, $2+2=4$ for $(4,5)$, and $2+2=4$ for $(4,6)$).
2. **Section 9 ($n = s = 4$ unobserved-pair phrasing):** Clarified that one unobserved pair has been *selected for marking* (rather than asserting uniqueness of the unobserved pair in the instance).
3. **Reference allocator (`supplement/construct.py`):** Replaced linear-depth recursion in `bounded` and `solve`/`remove` with explicit iterative frame stacks so valid large-population inputs (such as $n = 510$ or $n = 800$ with two private cheap items per agent and one empty item) execute without hitting Python's default recursion limit. Verified byte-identical output on all 2,347 stored examples and added $n = 510, 800$ regression tests to `supplement/replay.py`.
4. **Section 15 (Proposition Q matching complexity and larger starting inventories):** Added the elementary two-stage bipartite matching justification for Proposition Q's maximum-degree-two selection (max matching on degree-2 rows first, then augment to size $s$), and made the $n \ge 4$ population hypothesis explicit when reducing larger starting inventories to Theorem P.

## Checks replayed on 13 December 2026

- **Dual certificate verification (`supplement/verify.py` and `supplement/challenge.py`):** Passed. 341,975 affirmative projection witnesses across 8 price bands (343,448 records total), 15,920 distinct full lifted profiles (418 at 13 items, 15,502 at 14 items), 20,199,026 directed comparisons, and independent explicit-multiset affine verification (105,988 interval tests).
- **Negative controls:** Confirmed both checkers reject damaged partitions and invalid EFX allocations.
- **Byte-identical C++17 certificate regeneration (`project.cpp`, `lifts.cpp`):** Recompiled with `c++ -std=c++17 -O3` and matched `projection.cert` and `lifts.cert` byte for byte.
- **Allocator and example checks (`audit.py`, `generate.py`, `qcheck.py`):** Regenerated all 2,347 stored examples byte for byte (3,434 price intervals, 698,046 directed comparisons, 51,052 deletion bounds), verified 411 Proposition Q instances (205 with $s > 4$, up to $s = 22$), checked the 7-agent deficiency-lift worked example, and passed the $n = 510$ and $n = 800$ iterative-stack regressions.
- **Additional independent checks (Codex audit):** Independent third in-memory certificate traversal, 653 exhaustive small-population ($n \in \{2, 3\}$) Proposition Q profiles, 825 direct Tutte–Berge matching comparisons against optimization, and numerical checks of the Section 12 counting polynomial through $g = 1000$.
- **PDF build (`sh build.sh`):** Compiled cleanly on TeX Live 2026 (24 pages, zero LaTeX warnings, zero overfull/underfull boxes, deterministic rebuild verified byte for byte).

## Scope of verification

Computational verification certifies the finite small-complement lemma, negative controls, and sampled allocator tests. Independent adversarial AI review inspects the mathematical reductions and code alignment. Neither constitutes human peer review or formal proof-assistant verification.
