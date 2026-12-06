#!/usr/bin/env python3
"""Integrate fan-out matches into the canonical build, verifying each at true objdiff 100%.

Input: a JSON file [{"func": "func_XXXX", "c_source": "..."}, ...] (matched candidates).
For each: write src/<func>.c, compile via build.py --single-file, objdiff vs build/expected.
ACCEPT only at exactly 100.0 (leave real C in src/). REJECT otherwise -> git checkout restores
the original committed stub. Prints an ACCEPT/REJECT ledger. Run verify_all + commit afterwards.

RETIRED (kept as history; running it exits with a pointer to the supported path).
Superseded by tools/match/integrate_nearmiss.py, because this version:
  - assembles the RAW splat .s for the expected object, and only when the object
    is missing (ensure_expected): it skips build.py's normalization (VU0 and
    invented-symbol fixups, the function's own jump-table rodata) and trusts a
    stale object, the pattern identified as the source of false near-misses;
  - has no .text size guard (objdiff reads 100% on an oversized compile);
  - throws a reject away instead of keeping it as a documented near-miss.
"""
import json, os, subprocess, sys

RETIRED = ("tools/match/integrate.py is retired: its expected objects are assembled from "
           "the raw disassembly behind an only-if-missing guard (false near-misses) and it "
           "has no .text size guard.\n"
           "Use tools/match/integrate_nearmiss.py <workflow_output.json> "
           "(--score-only to measure only); tools/match/verify_batch.py <listfile> "
           "re-checks a list.")
if __name__ == "__main__":
    sys.exit(RETIRED)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the repo (this file is tools/match/<name>.py)
os.chdir(ROOT)

def objdiff_pct(func):
    o1, o2 = f"build/expected/{func}.o", f"build/obj/{func}.o"
    if not (os.path.exists(o1) and os.path.exists(o2)):
        return None
    r = subprocess.run(["tools/bin/objdiff-cli", "diff", "-1", o1, "-2", o2, func,
                        "-o", "-", "--format", "json"], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
        for s in d["left"]["symbols"]:
            if s["name"] == func:
                return s["match_percent"]
    except Exception:
        return None
    return None

A = "build/asm/matchings/main/code"

def ensure_expected(funcs):
    """Assemble canonical build/expected/<f>.o for any missing (one container call)."""
    need = [f for f in funcs if not os.path.exists(f"build/expected/{f}.o")]
    if not need:
        return
    cmds = " ".join(
        f"mipsel-linux-gnu-as -march=r5900 config/asm_prelude.inc build/macro.inc "
        f"{A}/{f}.s -o build/expected/{f}.o 2>/dev/null;" for f in need)
    subprocess.run(["container", "run", "--rm", "-v", f"{ROOT}:/work", "-w", "/work",
                    "exterm-toolchain", "sh", "-c", "mkdir -p build/expected; " + cmds],
                   capture_output=True, text=True)

def integrate(func, c_source):
    src = f"src/{func}.c"
    # write candidate C
    with open(src, "w") as f:
        f.write(c_source if c_source.endswith("\n") else c_source + "\n")
    # compile one unit into canonical build/obj (+ inject relocs)
    r = subprocess.run([".venv/bin/python", "tools/decomp/build.py", "--single-file",
                        f"build/obj/{func}.o"], capture_output=True, text=True)
    pct = objdiff_pct(func)
    if pct is not None and abs(pct - 100.0) < 1e-6:
        return ("ACCEPT", pct)
    # restore committed original (stub)
    subprocess.run(["git", "checkout", "--", src], capture_output=True, text=True)
    return ("REJECT", pct)

def main():
    data = json.load(open(sys.argv[1]))
    ensure_expected([item["func"] for item in data])
    accepted, rejected = [], []
    for item in data:
        func, c = item["func"], item.get("c_source", "")
        if not c.strip():
            rejected.append((func, "no source")); continue
        status, pct = integrate(func, c)
        print(f"  {status:7s} {func}  pct={pct}")
        (accepted if status == "ACCEPT" else rejected).append((func, pct))
    print(f"\n==== integrate: {len(accepted)} ACCEPTED / {len(data)} ====")
    for f, p in accepted:
        print("  ACCEPT", f)
    # write accepted list for the commit step
    with open("build/match/accepted.txt", "w") as fh:
        fh.write("\n".join(f for f, _ in accepted) + ("\n" if accepted else ""))

if __name__ == "__main__":
    main()
