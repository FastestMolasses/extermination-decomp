# Matching workflow reference (moved out of HANDOFF.md, 2026-11-16)

The pre-s87 byte-matching reference (sections 1-13: compiler, build loop, NEARMISS, idioms, next matching tasks). Counts refreshed 2026-09-27; re-check against tools/verify_all.py and docs/PROGRESS.md before relying on them. The idiom catalogue (idioms 12 to 35, the scheduler model) is fanout/MATCHING_IDIOMS.md (restored from history 2026-12-05); later wave and lane levers are in fanout/MATCHING_GUIDE.md.

**Corrected 2026-12-05 (doc audit).** This file is a 2026-09-27 snapshot. Its counts (2150/2211, matched_code 98.60%, 727 NEARMISS, 15 stubs) are of that date; the latest recorded fresh gate is 2816/2818 units on 2026-11-17 (commit 55fd86fa), and docs/FUNCTIONS.csv (derived, 2,957 rows) reads 2731 readable, 127 nearmiss, 82 word, 9 undecompiled, 6 merged, 2 c_local_data. Neither ratio is a share of the whole game. Three verdicts it gave were overturned and are corrected where they stand: the two "genuine walls" of section 9(a) are byte-matched, more than 50 VU0 functions byte-match with inline VU0 statements (section 10), and section 9(d)'s stub list is stale.

## 1. What this project is, in one paragraph

A matching decompilation of **Extermination** (PS2, 2001), target **SCUS-97112**. "Matching"
means the C we write must compile to **byte-identical** machine code. The original was built
with **Metrowerks CodeWarrior for PS2** (`MW MIPS C Compiler 2.3.1.01` per `.comment`), with
some Sony SDK objects built by **ee-gcc**. The boot ELF is stripped — no DWARF, no symbol
names — so this is blind matching. 2,953 functions total.

Which population each count in circulation is (added 2026-12-05): **2,953** = the boot ELF's `src/` units when this was written (compiled + NEARMISS + INCLUDE_ASM stubs, the table below); **2,957** = the rows of the derived `docs/FUNCTIONS.csv` (it also carries the merged split tails and the data stubs); **~3,014** = the per-function `.s` objects splat auto-detects in the boot ELF (the link's object count, false positives included); **3,401** = the port's whole-game census (boot ELF plus the 19 overlays, classes P 2486 + C 549 + D 366, port `docs/WHOLE_GAME_CENSUS.md`, 2026-11-18).

**Standing as of 2026-09-27, not current (see the correction note at the top; source counts from `src/`, object counts from the latest
fresh gate in `docs/PROGRESS.md` — re-run `tools/decomp/build.py build` +
`tools/verify_all.py` for live numbers):**

| | count | of 2953 |
|---|---|---|
| compiled units (objdiff units; includes inline-assembly wrappers) | **2211** | 74.9% |
| ...of which objdiff 100% | 2150 (97.2% of units; matched_code 98.60%) | |
| `// NEARMISS` (readable C, original assembly linked) | 727 | 24.6% |
| `// INCLUDE_ASM` stubs (no readable C at all) | 15 | 0.5% |

Ordinary compiled C actually linked is a separate, smaller number (about 1516 slots at
the 2149/2210 checkpoint); `tools/decomp/audit_link_provenance.py` gives the current
figure. Two separate goals, do not conflate them: readable semantic C and compiled-C byte
matching. Object matching is not proof of readable C, and a 100% object is not proof of
a linked compiled-C slot.

---

## 2. THE COMPILER — read this section twice

The period-correct compiler is a **32-bit Windows PE** that cannot run natively on the user's
Apple Silicon Mac. The chain is:

```
Apple `container` (Linux VM, arm64)
  └─ qemu-i386            (x86 emulation)
       └─ wibo32          (minimal Win32 PE loader)
            └─ mwccps2.exe (CodeWarrior MIPS compiler)
```

The MIPS **assembler** and **linker** are arm64-native inside the same container; only the
compiler needs qemu+wibo. `objdiff-cli` runs natively on the host.

### 2.1 Start the container service first

```bash
container system start
```

**Known wart, do not be alarmed:** `container images list` fails with
`Error: Plugin 'container-images' not found` — the CLI (0.12.3) and the installed plugins
(`/usr/local/libexec/container/plugins/`, which provides `container-core-images`) disagree on
a plugin name. **`container run` works fine**, and that is all the build uses. Verify with:

```bash
container run --rm exterm-permuter sh -c 'echo CONTAINER_OK'
```

If the whole daemon is down, `verify_all.py` reports `boot-elf FAIL — link produced no verify
line`. That is a stopped daemon, **not** a broken build. Start the service and re-run.

### 2.2 The image

`IMAGE = "exterm-permuter"` (set in `tools/decomp/build.py`). It is a superset of the older
`exterm-toolchain` image: adds i386 libs for ee-gcc plus decomp-permuter dependencies.
Both are arm64 images; the x86 tools run in them under qemu user mode. `exterm-toolchain` is
the base image (`docker/Dockerfile`); the build and the gate use `exterm-permuter`. Since
2026-12-05 the Dockerfile no longer bakes in a wibo download (the prebuilt 64-bit release
could not run the 32-bit compiler under qemu and nothing used it); the 32-bit
`tools/bin/wibo32` comes from `docker/build-wibo.sh`.
Recipe at `docker/Dockerfile`. Every container call is:

```bash
container run --rm -v <REPO_ROOT>:/work -w /work exterm-permuter sh -c '<script>'
```

### 2.3 The actual compile commands

CodeWarrior (the game code, default):
```bash
qemu-i386 tools/bin/wibo32 tools/mwccps2-233/mwccps2.exe -c <FLAGS> -o build/obj/<name>.o src/<name>.c
```
ee-gcc (Sony SDK functions):
```bash
tools/eegcc/ee-compile.sh src/<name>.c build/obj/<name>.o <FLAGS>
```

### 2.4 Which CodeWarrior builds actually exist

`tools/mwccps2*/` are **user-supplied and gitignored**. Only **three** are installed:

| directive | path | notes |
|---|---|---|
| `mwcc` (default) | `tools/mwccps2/mwccmips.exe` | 2.3, build 991202 |
| `mwcc233` | `tools/mwccps2-233/mwccps2.exe` | 2.3.3 (000906) — **the workhorse**; cracks the idiom-13 delay-slot family |
| `mwcc24` | `tools/mwccps2-24/mwccps2.exe` | 2.4 |

`build.py` also knows `mwcc30` / `mwcc301`, but **those are NOT installed.** Any sweep that
reports them is reporting `n/a`. Do not plan around them.

Matching a function with a *later* CodeWarrior build than 2.3.1 is legitimate — byte-identity
of the loadable region is the only criterion, and `.comment` is not in that region.

### 2.5 Per-file compiler routing

A file selects its own compiler and flags via directives in the **leading comment block**:

```c
// COMPILER: mwcc233
// CFLAGS: -O4,p -sdatathreshold 4
```

Defaults are `mwcc` and `-O4,p`. `-sdatathreshold` (0 / 4 / 8) matters a lot and is
per-file — getting it wrong silently costs ~0.5%; one function this session measured
99.44 / 99.96 / 99.57 across the three values.

**Historical bug worth knowing:** `file_cflags()` used to stop scanning at the first
non-directive comment line, which silently discarded the declared flags for all 628 near-miss
files (whose first line is the `// NEARMISS` banner). Fixed. If you touch that parser, re-measure.

---

## 3. The build loop

```bash
cd /Users/abe/Documents/Extermination.nosync/Extermination
source .venv/bin/activate          # splat, objdiff bindings, pygltflib live here

python3 tools/decomp/build.py setup   # splat split + asm_fixup + regenerate objdiff.json
python3 tools/decomp/build.py build   # assemble expected/*.o + compile obj/*.o  [container]
python3 tools/verify_all.py           # THE GATE
```

`setup` is only needed when the set of translation units changes (a file flips between
stub/NEARMISS/compiled). `build` alone suffices after editing an existing compiled unit.
A full `setup && build && verify_all` is roughly 4–6 minutes, dominated by the ~130 s link.

`verify_all.py` must print **all six PASS** (example output of 2026-09-27; the counts are higher today):

```
boot-elf   PASS  boot ELF byte-identical (0x175b00 loadable bytes)
overlays   PASS  19/19 overlays passed
match      PASS  matched_code 98.60% (floor 95.0), functions 2150/2211
gltf / selftest / gs-offset  PASS
```

**Do not commit unless `boot-elf` says byte-identical.** That is the project's whole point.

Since 2026-12-05 (decomp 0183ab84): `tools/verify_all.py --strict` (opt-in; the default is
unchanged) counts every stage that would be skipped as a failure, and its match stage first
requires both `build/expected/<unit>.o` and `build/obj/<unit>.o` for every unit; use it for
any run quoted as "the gate passed". `tools/decomp/link.py` now fails a short link, and a
longer one whose extra bytes are not zero (the usual zero padding still passes).

### Beware the `matched_code` percentage

`matched_code 98.60%` (the 2026-09-27 value) counts matched over **compiled** units, so
near-misses are excluded from the denominator by construction. That excluded denominator is
the trap: demoting a 99% unit to NEARMISS *raises* the percentage, and it approaches 100%
while hundreds of functions remain unmatched. (Corrected 2026-12-05: this paragraph used to
say that promoting correct functions lowers it. A promotion to a 100% compiled unit does not;
only adding a compiled unit that is not yet 100% does.) It is a regression floor, not the
progress metric. The whole-game object-matching number is **2150 / 2953 = 72.8%**;
`docs/PROGRESS.md` also records the assembly-fallback qualification above.

---

## 4. The `// NEARMISS` mechanism

(Marker rule, 2026-12-05: write the marker on line 1, nothing above it. The four tools that
test it, `build.py`, `fill_unmatched.py`, `audit_link_provenance.py` and
`tools/overlay/compile_overlay_src.py`, all read the first non-empty line since that date.)
A `src/<f>.c` whose **first line** starts with `// NEARMISS` is excluded from the
ordinary matched-unit selection. Matching tools can compile and measure it;
the marker alone is not a claim that it never compiles. The linked filler uses
original assembly for these slots. Verify actual link provenance whenever
promoting a candidate; a passing boot ELF alone can hide assembly substitution.

This lets us commit *body-correct readable C* that is not byte-exact — valuable as ground
truth for the native port — without weakening the byte-identity guarantee. Every near-miss
header must record the real re-measured objdiff %, the compiler, and the precise divergence.
Registry: `docs/NEARMISS.md`. Promote one by making it byte-exact and deleting the
marker, so it becomes a normal compiled unit.

---

## 5. THE MOST IMPORTANT LESSON: objdiff 100% is NOT a sound promotion gate

Late in the last session, all 792 near-misses were re-measured through the **canonical**
pipeline (trial-promoted so `build.py`'s `expected` path, including `inject_relocs.py`,
applied — not the scratch harness the sweeps use). Five scored 100.0%. **Only one was real:**

```
KEPT     func_001152D8   boot ELF byte-identical
REVERTED func_0012CAA0   first diff 0x0012cccc  0xc9 vs 0x8e
REVERTED func_00169730   first diff 0x0016987a  0x24 vs 0x25
REVERTED func_0016AE40   first diff 0x0016af4e  0x24 vs 0x25
REVERTED func_001EA240   first diff 0x001ea954  0x80 vs 0xa0
```

**Four false positives out of five**, every one caught only by linking and comparing the ELF.
The failing bytes matched the parked wall descriptions exactly (`0x24` vs `0x25` is the
a0-vs-a1 register colouring; `0x80` vs `0xa0` is the `0x3f80`/`0x41a0` FP-constant ordering).

**Gate every promotion on the boot ELF, bisecting when a batch fails.** Commit `9ac388a` has
the original write-up. Also verify `fill_unmatched.py` actually selects the candidate's
compiled object: GPREL_FORCE_ASM, SIZE_DRIFT_FORCE_ASM, local data, and size drift can
silently replace it with assembly. A passing ELF then says nothing about that C.
This continuation removed a stale force-assembly entry for func_00180850 and kept
func_00135D00 parked on its local jump-table placement blocker. The new source fixes
for func_0012CAA0 and func_001EA240 now pass the actual compiled-C ELF gate.

Corollary: **an agent's reported percentage is not evidence.** Four agent 100%-claims failed
integration across three batches last session. Always re-measure with
`tools/match/integrate_nearmiss.py`, which does its own canonical measurement.

---

## 6. Tooling map

```
tools/decomp/build.py              setup / build / --single-file (objdiff's custom-make hook)
tools/decomp/asm_fixup.py          re-applies VU/endlabel fixups after splat regenerates .s
tools/decomp/inject_relocs.py      relocation injection on the expected-object path
tools/decomp/fill_unmatched.py     linker fill from splat .s; LOCALDATA_FORCED + drift guards
tools/verify_all.py                the six-check gate
tools/match/integrate_nearmiss.py  THE integrator: <wave.json> [MIN%]; re-measures, writes
                                   src/, updates docs/NEARMISS.md. Pass 0 to keep low-% C.
tools/match/clean_registry.py      drops stale/duplicate NEARMISS.md rows after promotions
tools/match/baseline.py            measure named functions through the canonical harness
tools/match/permute.py             drive decomp-permuter (tools/permuter/)
tools/match/*_wave.js              Workflow fan-out scripts (Claude-specific; see §8)
docs/fanout/MATCHING_IDIOMS.md     the compiler-idiom catalogue (idioms 12-35, scheduler model; restored
                                   from history) — read before any matching work
docs/fanout/MATCHING_GUIDE.md      wave-batch and lane levers since 2026-10-27
docs/NEARMISS.md                   near-miss registry (committed)
docs/PROGRESS.md                   standing + roadmap
```

The `docs/*.md` are committed (`docs/STARTUP.md` and `docs/OPENING_ACTORS.md`
since 2026-10-09, reviewed first, by user decision). The `docs/fanout/*_GUIDE.md`
working references except MATCHING_GUIDE stay untracked on purpose. Check
`git status` and run the no-disassembly guard before staging.

---

## 7. Compiler idioms — read `docs/fanout/MATCHING_IDIOMS.md`

Corrected 2026-12-05: this section used to send readers to MATCHING_GUIDE.md for "31
documented idioms". That guide was cut to a batch log on 2026-10-27 (commit d5cfbd61) and
no longer holds them. The catalogue (idioms 12 to 35 and the scheduler model) is restored in
`docs/fanout/MATCHING_IDIOMS.md`; idioms #1 to #20 of the older numbering are in
`docs/PROGRESS.md` under "CodeWarrior 2.3.1 matching idioms — CRACKED" (the two numberings
collide); levers found since are in `docs/fanout/MATCHING_GUIDE.md`.

When this was written (2026-09-22) the latest was **idiom-31**, nonzero integer-to-float staging:
20 staged through an int fixes func_001EA240; four degrees converted/scaled to the
identical float bits fixes func_0012CAA0. Correct callee prototypes also resolved
func_00180850 and the remaining object residual in func_00135D00.

Two useful earlier wins:

**idiom-29 (strength-reduced multiply: fresh vs in-place shift destination).** The original
allocates a **fresh** register for the final shift (`FRESH = src << k; FRESH >>= 15;
src = FRESH + B`); all three installed mwcc builds reuse the dying source register in place.
The fix is a **source spelling**, not a flag: make the multiply and the shift compound
assignments on the *same* variable.

```c
int x = func_00122BB8() >> 16;
x *= K;
x >>= 15;
... = x + B;              /* the + B must be a SEPARATE expression */
```

Folding the multiply into the initialiser (`int x = r * K; x >>= 15;`) does **not** work, nor
does splitting stages across variables. ~50 respellings were tried; do not re-derive them.
This took the whole 7-function family at once (`func_001549C0` went 64.14 → **100**).

**idiom-30.** Hoisting a call out of a float argument reproduces the target's delay-slot `nop`
in the `mtc1`/`mul.s` sequence.

**The generalizable rule from idiom-29:** when a wall has **no matched exemplar anywhere in
the corpus**, it is a *respelling* problem, not a *search* problem. The permuter did not crack
idiom-29 despite it being pure register colouring; a source-spelling sweep did, with corpus
mining supplying the model. Grep the matched corpus before recording any wall.

---

## 8. If you are Codex (or any non-Claude agent): the parallelism story

`tools/match/*_wave.js` are **Claude Code `Workflow` scripts** and will not run for you. They
are still worth reading as specifications — each encodes the prompt, the schema, and the
per-function attack plan that produced last session's results.

The underlying loop is plain and tool-agnostic:

1. Pick candidates (§9).
2. For each: read the splat `.s`, read the current near-miss C, diff against the expected
   object, form a hypothesis about the divergence, respell, re-measure.
3. Sweep the three installed mwcc builds and the `-sdatathreshold` values 0/4/8.
4. Collect results as JSON: `[{"func": ..., "c_source": ..., "wall": ...}, ...]`.
5. `python3 tools/match/integrate_nearmiss.py <that.json>` — it re-measures canonically and
   decides KEEP / NEARMISS / REVERT.
6. `build.py setup && build.py build && verify_all.py`, then commit.

**Run ONE container invocation at a time.** The Apple `container` daemon has wedged under
concurrent `container run` calls in past sessions. Parallelise your *reasoning*, serialise
your *builds*.

---

## 9. Concrete next tasks, highest value first

### (a) Sweep the ≥99% near-miss band — the reliable grind
Current source headers contain 4 functions in 99.9–100%, 14 in 99.5–99.9%, and
27 in 99.0–99.5%, plus func_00135D00 at 100% with the linker-table blocker.
Regenerate rankings from each near-miss header; percentages are object scores.
Historical yield varies. This continuation recovered four verified matches.

Remaining top targets:
```
func_0016AE40  99.98  mwcc233 -O4,p -sdatathreshold 8
func_001F3620  99.92  mwcc233 -O4,p -sdatathreshold 8
func_001796C0  99.91  mwcc233 -O4,p -sdatathreshold 0
func_0010E8A8  99.89  eegcc   -O2
func_001662D0  99.83  mwcc233 -O4,p -sdatathreshold 8
```

Do not repeat the just-tested modulo compound-assignment variants on func_001F3620
or float-local/union variants on func_001796C0: no new match (func_001796C0 was
byte-matched on 2026-10-20 with a `// TU_STATIC:` callee, MATCHING_GUIDE round 7). For func_0016AE40,
the missing actor argument after its pad-mask test is a real source concern, but
explicitly forwarding it adds a reload; same-TU leaf experiments did not solve it.
See docs/FINDINGS.md. Auditing the 212 stale/intentional explicit fallback entries
among objdiff-100% units is another useful lane; trial each through the ELF gate.

**Overturned (corrected 2026-12-05): `func_00169730` and `func_002134C0` are both byte-matched**
(`readable` in docs/FUNCTIONS.csv). This paragraph used to say to skip them as genuine walls
"confirmed by ~31.5k and ~25k permuter iterations". func_002134C0 fell on 2026-10-20 to the
spelling of two page compares (decomp lane round 5); func_00169730 fell on 2026-10-27 to a
`// TU_STATIC:` same-file callee and a corrected callee prototype (see each file's header).
Permuter iteration counts are not proof of a wall. Of the "remaining top targets" above,
func_0016AE40, func_001F3620, func_001796C0 and func_001662D0 are byte-matched too;
func_0010E8A8 is still a near-miss.

### (b) Family hunting — the step-change lever
idiom-29 produced seven improvements from one insight. Look for other idiom classes where
**every** user is a near-miss and **no** matched exemplar exists. That signature is the tell.
Mine `docs/NEARMISS.md` for repeated wall descriptions, then check the matched corpus.

### (c) The `lui`+`sw` scratchpad symbolization gap — diagnosed, NOT yet fixed
splat symbolizes `lui`+`addiu` pairs for `0x7000xxxx` scratchpad addresses but leaves
`lui`+`sw` pairs as raw constants, so the expected object cannot carry the relocation and
`func_001BF6B0` shows a permanent 4-row residual that is **not** a compiler wall — its linked
bytes are already correct.

**Caution, this has bitten twice.** A direct attempt to symbolize those pairs measured
99.9577 → **99.7531**, i.e. worse. The negative result is recorded in `build.py` beside
`_SPAD_SYMS`. Read that note before trying again, and measure the control through the same
harness.

### (d) The 15 remaining `INCLUDE_ASM` stubs — mostly not real

Stale (corrected 2026-12-05): of the five named below as "will never byte-match",
`func_001CE860`, `anim_eval_skeleton` and `sub__0000000000000000Inf` are byte-matched
(`readable` in docs/FUNCTIONS.csv) and `func_001F0A60` / `func_001F6FB0` are `nearmiss`
(readable C in src/, original bytes linked). FUNCTIONS.csv now lists 9 `undecompiled` rows (the eight data stubs and
`func_001000B0`). The text below is the 2026-09-27 state.

- **8** (`func_0025F0D4`…`func_0025F144`) are **data, not code** — a 36-byte-stride table whose
  words happen to decode as `bltzal`/`bgezal`, with zero references anywhere. splat false
  positives. Suppressing them means editing the segment config; not worth risking byte-identity
  for a counter.
- **`sub_D2_TADR_08x`** is an alias of the already-decompiled `0x00100A60`.
- **`func_001000B0`** is a genuine 2-instruction syscall thunk (it loads syscall number 0x23 and traps).
- **5** (`func_001CE860`, `anim_eval_skeleton`, `func_001F0A60`, `func_001F6FB0`,
  `sub__0000000000000000Inf`) were decoded to readable C last session, but that C **failed to
  compile** and the wave output has since been lost to temp cleanup. **These need re-deriving.**
  They are large VU0/COP2 functions; the C will never byte-match (see §10) — the goal is
  compiling, body-correct, documented C.

So exactly **one** genuinely undecoded function remains, and it is a kernel-call stub.

---

## 10. What can never byte-match, and why

**Corrected 2026-12-05.** The original paragraph here said VU0 macro mode (COP2), MMI 128-bit
SIMD and COP0 code "can never byte-match" and is "permanently near-miss". For VU0 that is
wrong since the user's approval of 2026-10-28: a function may carry the original's VU0
macro-mode instructions as inline asm statements, one instruction per statement, with
everything else in C. More than 50 functions byte-match that way (a count on 2026-12-05 of
`src/` files with VU0 asm statements and status `readable` in docs/FUNCTIONS.csv gives 51:
26 ee-gcc SDK vector helpers and 25 game functions; 15 more are near-misses whose residual is
register colouring, not the VU0 code; docs/HANDOFF_HISTORY.md "VU0 class", MATCHING_GUIDE
"Queue batch 45" to "Queue batch 48"). What still has no C form
and stays outside that approval: interrupt-masking and synchronising instructions, MMI
arithmetic, `__muldi3`, and hand-written routines; those stay asm bodies or documented
near-misses whose C states the behaviour.

Related: PS2 floats are **not IEEE-754** (flush-to-zero, saturation, mostly truncating
rounding; division rounds to nearest — measured rules in port `docs/EE_FLOAT_MODEL.md`).
Note the divergence; don't emulate it in the decomp.

One classification trap that cost a lot of time: **the EE byte-add of a register with zero is
mwcc's REGISTER MOVE idiom, not SIMD.** A classifier that reads it as SIMD will invent a "structural ceiling"
that does not exist. Stripping move idioms first collapsed "genuine SIMD" from 30 functions to 1.

---

## 11. Process rules that were learned the expensive way

1. **A label is not evidence — read the definition.** splat marks compiler output
   "handwritten"; thunk headers describe sound cues as "allocations"; twelve callers declare a
   no-argument function with arguments. Every significant win last session came from checking
   the definition against its description.
2. **Measure the control through the same harness before attributing anything.** One
   conversion read as "only 4 of 47 reached 100%" — a failure — until the baseline run showed 3
   of those 4 already matched *unconverted* and 12 others had improved. Same numbers, opposite
   conclusion.
3. **Validate a detector against a known positive before generalising.** A detector that finds
   nothing looks exactly like a clean codebase. One returned zero twice on the very function it
   was written for.
4. **Never size a class by raw pattern count** (20,019 bare `lui`s; 11 real sites).
5. **Run audits at least twice** — round 2 has caught regressions round 1 introduced.
6. **A wrong "fix" is worse than an honest unknown.** Mark port-side choices explicitly rather
   than dressing them as decoded.
7. **Watch for silent no-ops in your own tooling.** `integrate_nearmiss.py`'s REVERT path used
   to fail silently, leaving non-compiling C on disk — invisible downstream, because a
   near-miss is never compiled, so every check including the boot ELF still passed. It now
   verifies its own post-condition. Assume your other scripts have the same class of bug.

---

## 12. There is also a port repo

`/Users/abe/Documents/Extermination.nosync/extermination-port` — a native macOS/Windows/Linux
port (Cocoa+Metal / Win32+D3D12 / X11+Vulkan), clean-room, **zero third-party dependencies**,
no code from any emulator. It consumes this repo's readable C as ground truth.

(Stale since s87: the goal has moved on, see docs/HANDOFF.md "Goal and rules". Text of 2026-09:)
**Current user priority:** continue PS2 byte matching and readable native C together,
prioritizing a faithful first-level opening and player interaction. The later explicit
checkpoint expands the earlier PS2-only selection. Do not trust existing port behavior
or decomp comments without checking original instructions/runtime evidence.

If the port: `CLAUDE.md` there has a "Verified backlog" section with per-item blockers, and
`tools/xref_decomp.py` joins port annotations to decomp status.


## 13. Latest integration safeguards (2026-09-22 UTC)

Commit d80e74d hardens integrate_nearmiss.py: remove old outputs before compiling,
require command success and fresh objects, reject duplicate function entries,
restore exact original source bytes (including NEARMISS) on build/validation
failure or interruption, and accept the documented direct-list JSON input.
Run `.venv/bin/python3 tools/match/test_integrate_nearmiss.py` (14 synthetic tests).
GNU as pads reference .text sections: known nonzero compiled sizes may be smaller
than the reference section. Exact section-size equality wrongly rejected four real
matches; oversize remains rejected. The linked-ELF/provenance gate is still required.
