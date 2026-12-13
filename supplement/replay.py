"""Recheck the finite proof, negative controls, and stored examples.

Default mode uses only the Python 3.10+ standard library.
Add --examples to also regenerate the 2,347 allocator examples, Proposition Q checks,
worked lift illustration, and large-population iterative stack checks (requires NetworkX).
Add --all (or --regenerate) to also recompile both C++17 generators and verify
byte-identical regeneration of projection.cert and lifts.cert.
"""
import argparse
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import os
import shutil
import subprocess as sp
import sys

base = Path(__file__).resolve().parent
root = base.parent
os.chdir(base)


def check_manifest():
    manifest = root / "SHA256SUMS"
    if not manifest.exists():
        return
    lines = manifest.read_text().splitlines()
    for row in lines:
        digest, path = row.split(None, 1)
        if sha256((root / path).read_bytes()).hexdigest() != digest:
            raise ValueError(f"digest mismatch: {path}")
    print(len(lines), "file digests matched", flush=True)


def run(script, out, *args):
    p = sp.run([sys.executable, "-B", script + ".py", *args], stdout=sp.PIPE, check=True)
    if out and Path(out).read_bytes() != p.stdout:
        raise ValueError(f"output mismatch: {script}")
    print(script, "matched" if out else "complete", flush=True)
    return p.stdout


def gen(name, inp=None):
    exe = Path("tmp") / name
    sp.run(["c++", "-std=c++17", "-O3", name + ".cpp", "-o", str(exe)], check=True)
    a = sp.run([str(exe)], input=inp, stdout=sp.PIPE, check=True)
    cert = "projection.cert" if name == "project" else "lifts.cert"
    if a.stdout != Path(cert).read_bytes():
        raise ValueError(f"certificate mismatch: {cert}")
    print(name, "regenerated", flush=True)


def illustration_and_large_n():
    from construct import valid, allocate

    x = [3, 6, 12, 24, 17, 7, 14, 28, 25, 19, 1, 0, 0, 0]
    p = [[10, 4, 5, 8], [1, 6, 9, 0], [11, 2], [12, 3], [13, 7]]
    r = Fraction(7, 2)
    if allocate(5, x, r) != p or not valid(7, x + [97, 0, 0, 0], r, p + [[14, 15], [16, 17]]):
        raise ValueError("worked example failed")
    print("worked example checked", flush=True)

    # Large-population iterative stack regression (exceeds default Python recursion limit if recursive).
    for n in (510, 800):
        masks = [1 << i for i in range(n) for _ in range(2)] + [0]
        piles = allocate(n, masks, 3)
        if len(piles) != n or not valid(n, masks, 3, piles):
            raise ValueError(f"large-n check failed at n={n}")
    print("large-n iterative stack checked (n=510, 800)", flush=True)


def negative():
    from verify import audit
    from challenge import test

    for x, p in [((0, 0, 0), (1, 5)), ((0, 0, 0, 0), (7, 8)), ((1, 1, 1, 1), (0, 15))]:
        for call in (lambda: audit(2, x, p, 0, False), lambda: test(x, p, 0, False)):
            try:
                call()
            except (ValueError, RuntimeError):
                continue
            raise ValueError("bad certificate accepted")
    print("damaged partitions and failed EFX rejected", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--examples", action="store_true")
    parser.add_argument("--regenerate", action="store_true")
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()

    check_manifest()
    run("verify", "verify.log")
    run("challenge", "challenge.log")
    negative()
    run("audit", "audit.log")

    if args.examples or args.all:
        run("generate", "examples.jsonl")
        run("qcheck", "qcheck.log")
        illustration_and_large_n()

    if args.regenerate or args.all:
        Path("tmp").mkdir(exist_ok=True)
        try:
            gen("project")
            gen("lifts", run("verify", None, "--emit"))
        finally:
            shutil.rmtree("tmp", ignore_errors=True)

    check_manifest()
    print("PASS")
