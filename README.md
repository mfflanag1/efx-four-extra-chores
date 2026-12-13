# EFX through Four Chores Beyond Twice the Population

**Author:** Maxwell Flanagan (Independent researcher, Brooklyn, NY, USA)  
**ORCID:** [0009-0004-0602-1440](https://orcid.org/0009-0004-0602-1440)  
**Manuscript:** [`efx-four-extra-chores.pdf`](efx-four-extra-chores.pdf) (24 pages) · [`manuscript.tex`](manuscript.tex) · [`supplement/README.md`](supplement/README.md)

**Status.** Preprint 1, 13 December 2026. This is an AI-assisted, computer-assisted proof proposal. No human specialist has refereed it, and no priority is claimed.

## Overview

Kobayashi, Mahara, and Sakamoto (2025, [arXiv:2305.04168](https://arxiv.org/abs/2305.04168)) proved that exact EFX allocations of chores always exist when $m \le 2n$ under general additive costs. He and Tao (2026, [arXiv:2606.08872v3](https://arxiv.org/abs/2606.08872v3)) showed that three positive cost levels can preclude EFX already for $n \ge 4$ agents, established common-pair bi-valued EFX for $n = 4$, and left arbitrary-population common-pair bi-valued EFX open. This paper pushes the arbitrary-population guarantee to $m \le 2n + 4$ for common positive bi-valued costs without structural restrictions:

1. **Arbitrary-population existence through $2n + 4$ chores (Theorem P):** For every population $n \ge 4$ and every inventory of $m \le 2n + 4$ indivisible chores with additive costs drawn from a common positive pair $\{\alpha, \beta\}$ ($0 < \alpha \le \beta$), a complete EFX allocation exists and can be computed in polynomial time for explicit chores and rational costs. There is no restriction on the number of distinct agent cost rows, on cheap-observer mask frequencies, or on cheap-neighborhood expansion.
2. **Self-contained finite certificate (§2):** Arbitrary deficiencies reduce to a bounded-deletion induction ($c_i(P_i \setminus \{e\}) \le r + 1$) handled via Tutte–Berge matching obstructions, pair compression, and overlapping low-surplus counting, paired with a self-contained finite certificate at complements of size $k \in \{2, 3\}$ (341,975 affirmative projection witnesses and 15,920 lifted profiles covering all $r \ge 2$). No earlier five-agent or six-agent census is used.
3. **Larger starting inventories (§15):** Applying minimum insertion of chores cheap to at least $n - 1$ agents and removing full rounds of $n$ universally expensive chores while above $2n + 4$ extends complete EFX whenever the reduced inventory reaches Theorem P (in particular, covering six agents whenever at most $16$ chores remain after deferring chores cheap to at least five agents, without requiring a separate six-agent census).
4. **Variable-excess construction (Proposition Q, §15):** For $m = 2n + s$ with $2 \le s \le n$ and $s \le u \le 2s$ spare visible items, if every agent belongs to a group of surplus at most $2$ and $f(A) \ge \max(0, s - n + |A|)$ for all $A \subseteq [n]$ (weakening to $f \ge 0$ at $u \in \{2s - 1, 2s\}$), a bounded complete EFX allocation exists and is computable in polynomial time via ordinary bipartite matching even when $s$ grows with $n$.

**Scope.** Theorem P covers common positive bi-valued cost pairs for $n \ge 4$ and $m \le 2n + 4$ (plus inventories reducible to it by deferral and empty rounds). Unrestricted arbitrary-population common-pair EFX (arbitrary $m$), unrestricted six-agent existence, personalized cost pairs, and Pareto optimality remain open here.

## Where a referee can start

1. **Induction and internal caps (§1–§2).** Check the base cases ($n = 4$ from He–Tao, $m \le 2n$ from KMS, $r \le 2$ picking, deferral of $\ge (n-1)$-cheap items, empty rounds at $u \le s$), the internal caps (1), the three $k = 1, s = 4$ removal branches, and the exact correspondence between §2 and the dual certificate verifiers (`supplement/verify.py` and `supplement/challenge.py`).
2. **Deficiency lift and Tutte–Berge formulas (§3–§8).** Removing the largest surplus minimizer $S$ reduces arbitrary deficiency (including zero) to the strict bounded-deletion lemma ($c_i(P_i \setminus \{e\}) \le r + 1$). Check the ordinary and prescribed bonus formulas in §4 and the component-filling condition (4) in §5.
3. **Pair compression and overlapping low-surplus counting (§9–§13).** Check the Cut Lemma in §12 (bounding disjoint unobserved pairs across $X_0, Y$ via low-surplus witness budgets), the three-omission light-triple counting inequality, and the final two-reservation argument in §13.
4. **Polynomial-time allocator and Proposition Q (§14–§15).** Inspect `supplement/construct.py` (iterative frame stack, min-cut minimizer, slot matchings) and `supplement/variable.py`.

## Repository Layout

- `efx-four-extra-chores.pdf` — Compiled 24-page preprint.
- `manuscript.tex` — Self-contained LaTeX source.
- `build.sh` — Reproducible pdfLaTeX build script (checks log for warnings and bad boxes).
- `VERIFICATION.md` — Summary of independent adversarial audit fixes and replayed checks.
- `supplement/` — Complete finite certificates (`projection.cert`, `lifts.cert`), C++17 generators (`project.cpp`, `lifts.cpp`), two independent exact Python verifiers (`verify.py`, `challenge.py`), iterative polynomial-time allocator (`construct.py`), Proposition Q allocator (`variable.py`), stored 2,347-example exercise (`audit.py`, `generate.py`, `examples.jsonl`, `hard.jsonl`), Proposition Q checker (`qcheck.py`), reference logs, and replay driver (`replay.py`). See [`supplement/README.md`](supplement/README.md).
- `SHA256SUMS` — SHA-256 checksums for all repository files.
- `LICENSE` — MIT License.

## Reproduce

### Verify checksums, both certificate checkers, negative controls, and stored examples (Python 3.10+ standard library only)
```sh
shasum -a 256 -c SHA256SUMS
python3 -B supplement/replay.py
```
On Linux, replace `shasum -a 256 -c` with `sha256sum -c`.

### Full replay: regenerate 2,347 examples, Proposition Q checks, large-n stack checks, and rebuild both certificates from C++17 source
Requires Python 3.10+, NetworkX, and a C++17 compiler (`c++`):
```sh
python3 -B supplement/replay.py --all
```
Full regeneration and verification run in under a minute on a recent laptop.

### Use the allocators directly
From `supplement/` with NetworkX installed:
```python
from construct import allocate
x = [3, 6, 12, 24, 17, 7, 14, 28, 25, 19, 1, 0, 0, 0]
piles = allocate(5, x, "7/2")

from variable import variable
other = variable(4, [3] * 4 + [12] * 4 + [0, 0], 3)
```

### Build the PDF
Requires TeX Live with New TX fonts (`newtxtext`, `newtxmath`) and `microtype`:
```sh
sh build.sh
```

## Authorship, AI use and review

OpenAI Codex was used to develop the mathematical arguments, algorithms, C++17 generators, Python verifiers, and initial research note. A separate read-only Codex session performed an independent adversarial referee review of all fifteen proof sections, re-derived the Tutte–Berge and counting inequalities, independently reconstructed all 341,975 projection witnesses and 15,920 lifted profiles in memory, and identified local corrections incorporated in Preprint 1 (see [`VERIFICATION.md`](VERIFICATION.md)). Google Gemini (Antigravity) assisted with publication preparation, literature cross-checks, the iterative-stack update to `construct.py`, and reproducibility verification. The author takes full responsibility for the content.

No human specialist has refereed this proof, and no priority is claimed. Corrections and specific objections are welcome via [GitHub issues](https://github.com/mfflanag1/efx-four-extra-chores/issues).

## Related repositories

- Main EFX research repository and research map: [mfflanag1/efx-for-chores](https://github.com/mfflanag1/efx-for-chores)
- Personalized four-agent EFX preprint: [mfflanag1/four-agent-efx](https://github.com/mfflanag1/four-agent-efx)
- Unrestricted five-agent common-pair EFX preprint: [mfflanag1/five-agent-efx](https://github.com/mfflanag1/five-agent-efx)

## License

Code and supplementary verification materials are released under the [MIT License](LICENSE).
