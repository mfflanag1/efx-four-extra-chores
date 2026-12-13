# Verification Supplement — EFX through Four Chores Beyond Twice the Population

This directory contains the complete, self-contained finite certificates, independent verifiers, C++17 certificate generators, and polynomial-time reference allocators for Theorem P and Proposition Q.

## Files

- `projection.cert`, `lifts.cert` — Finite small-complement certificates (341,975 affirmative projection witnesses and 15,920 full lifted allocations covering $r \ge 2$).
- `project.cpp`, `lifts.cpp` — C++17 generators that rebuild both certificate files byte for byte.
- `verify.py` — Independent exact Python verifier (standard library only; checks 20,199,026 directed comparisons across exact rational endpoints and the limiting ray).
- `challenge.py` — Second independent exact Python verifier using explicit empty-mask multisets, affine $(r-1)$ slopes/intercepts, and independent extension reconstruction (reaches the same 15,920 exceptional profiles across 105,988 interval tests).
- `construct.py` — Polynomial-time reference allocator for Theorem P (requires NetworkX; uses an iterative frame stack for linear-depth reductions).
- `variable.py` — Polynomial-time reference allocator for Proposition Q (requires NetworkX).
- `audit.py`, `generate.py`, `examples.jsonl`, `hard.jsonl` — Stored 2,347-example exercise (3,434 price intervals, 698,046 directed comparisons, 51,052 deletion bounds). `audit.py` imports no allocator and uses only the Python standard library.
- `qcheck.py` — Structural checker for 411 Proposition Q instances (205 with $s > 4$, up to $s = 22$).
- `replay.py` — End-to-end replay driver.
- `verify.log`, `challenge.log`, `audit.log`, `qcheck.log` — Reference verification outputs.

## Commands

Run from the repository root:

```sh
# Standard library only (Python 3.10+): verify certificates, dual checkers, negative controls, stored examples
python3 -B supplement/replay.py

# Also regenerate all 2,347 examples, Proposition Q checks, worked example, and n=510,800 stack checks (needs NetworkX)
python3 -B supplement/replay.py --examples

# Full replay: also recompile project.cpp and lifts.cpp (C++17) and regenerate both certificates byte-for-byte
python3 -B supplement/replay.py --all
```
