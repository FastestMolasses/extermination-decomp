# Pipeline performance: where the time, memory and tokens go

Lane PIPE-1, 2026-11-16. M1 Pro (8 performance + 2 efficiency cores, 32 GB).
Every figure below is measured unless it says "estimate". The host was busy
during all runs (load average 8-17: the GUIDED-2 emulator lane, the P14c port
lane, fileproviderd), so wall times are upper bounds. Scratch receipts were
in `build/pipe1/` (removed at the end of the lane).

## 1. Measured, per stage

| Stage | Representative run | Wall | CPU (user+sys) | Peak memory | Output |
|---|---|---|---|---|---|
| Decomp build | `tools/decomp/build.py build`, 2,765 units, before | 625 s | in the container VM (one core busy) | VM ~0.8 GB | 6,894 lines, 297 KB |
| | after (8 jobs, quiet) | **140-184 s** | VM, 8 cores | VM ~0.8 GB | **1,146 lines, 47 KB** |
| Decomp gate | `tools/verify_all.py`, before | 155 s (boot-elf stage 146 s) | | 90 MB host | 18 lines |
| | after (fill 8 jobs) | **91 s** (boot-elf 82 s: fill ~32 s, `link.py` ~50 s by difference) | | | |
| Port build | `make all`, clean, before | 73 s, one core (one clang command for ~450 files) | 67 s | | |
| | `make -j8 INC=1 all` clean / one `.c` edited / one header | **14-23 s / 0.3-0.5 s / 3.7 s** | 98 s / - / 11 s | | |
| Oracle (quick run) | `test_level10_port_reference.py` | 3.5-4.6 s | 8.8 s | 1.1 GB per process; 4.7 GB summed over its workers | 28 lines |
| | `test_level14_port_reference.py` | 6.3-10 s | 16 s | 3.9-6.1 GB summed (8 jobs) | 70 lines |
| | `test_level13_port_reference.py` | 4.0 s | 11 s | 0.9 GB per process | 40 lines |
| | `test_player_slide_reference.py` | 5-7 s | 23 s | 5.3 GB summed (8 jobs) | 2 lines |
| | `test_player_fall_reference.py` | 2.0 s | 3.8 s | 0.2 GB | 2 lines |
| Port checks | `EM_STARTUP_TEST=newgame-control` | 11 s | 12 s | 0.74 GB | 59 lines |
| | `make test-level-smoke` (default, to battery) | 72 s | 127 s | 0.82 GB | 52 lines |
| | `tools/watch_takes.py --check test1` (17,212 ticks) | 108 s = 159 ticks/s | 132 s | 0.83 GB | 86 lines |
| | `watch_takes --check run1` (170,833 ticks) | ~18 min (estimate from test1's rate) | | | |
| Captures | fork closed loop as the guided run drives it | ~91 ticks/s hidden, ~26 visible, 12.9 with the frame limiter (lane measurements) | ~1 core | | |
| | the fork's own ceiling (fork `extermination/docs/PERFORMANCE.md`) | 212 ticks/s `run {ticks:1}` only; 197 with one read; 279 vsyncs/s free run | | | |
| Lane setup | `tools/worktree_link.py` (port, new) | 0.2 s for 1,281 links (was by hand) | | | |

Notes:
- The oracle quick runs are seconds, not minutes: the 19-minute figure quoted
  for `test_level10_port_reference` does not reproduce on port main 13479d8d
  (598 cases 2.4 s serial, hook contract 167 sites 4 s serial, whole default
  run 3.5-4.6 s). Long oracle times are `EM_TEST_FULL=1` and mutation sweeps.
- "Summed" memory adds every worker's RSS, which counts copy-on-write pages
  shared with the parent once per process: an upper bound.
- `watch_takes`' run is one core bound: a `sample` of the port during test1
  shows the main thread busy 100 % of the time, about 49 % of it under the
  render path `em_render_001D1EA0` (VU1 programs, VIF, GIF packet building)
  although the headless raster skip is on; the GS workers are idle.
- The Python oracle (`test_player_slide_reference`, serial, cProfile): 44 % of
  self time in `ee_float_model.py` (`vu_lane` and its helpers: 26M `_exp`,
  10M `_is_nan` calls), 44 % in the interpreter (`execute`, `run`, `load`,
  `branch`, `_where`), 9 % builtins.

## 2. Bottlenecks, ranked by time saved x how often it runs

1. **LLM context, not CPU, is the largest cost** (section 5). Every lane turn
   re-reads its whole context; 86 % of the input-side tokens were spent in
   turns above 200k tokens.
2. **Port build on every edit (73 s, one core).** Every port lane rebuilds
   after each change, dozens of times a day. Done: `INC=1` (opt-in in the
   Makefile, and the standard command in the instructions; status under P1).
3. **Closed-loop captures (91 of the fork's ~200 ticks/s).** The guided run
   and route captures step one tick per request and add 3-5 round trips per
   tick (section 3).
4. **Take checks (`watch_takes --check run1`, ~18 min).** Main-thread bound,
   about half in rendering that a position check does not look at.
5. **Decomp build + gate (10.4 + 2.6 min).** Done: 2.3-3.1 + 1.5 min;
   incremental compile is next.

Lower: oracle quick runs (seconds; the Python core matters only for
`EM_TEST_FULL=1` and mutation sweeps), lane setup (done).

## 3. Plans

**P1. Port build default: adopted as the standard command; the Makefile default is unchanged.**
(Status corrected 2026-12-05. This entry used to end "Owner: the orchestrator with the user's
OK", as if nothing had happened. What is true now: the port's CLAUDE.md says "Build with
`make -j8 INC=1`" with the private-build recipe proposed below, and the orchestrator skill
and docs/HANDOFF.md give the same command, so every lane already builds per object. What did
not change: in the port Makefile `INC=1` is still an opt-in switch, so a bare `make` is the
one-command build. Flipping the Makefile default is the only part still left to a user
decision. The original proposal follows.)
`make -j8 INC=1 all` gives the
same executable (cmp) in 0.3-0.5 s after an edit. Making it the default
changes the port CLAUDE.md private-build recipe
(`make -n -B all | grep -- '-o build/extermination'`), which with per-object
rules would print a link line over objects a lane did not build; lanes in
their own worktrees no longer need that recipe. Proposed CLAUDE.md text:
"Build with `make -j8 INC=1 all`; a private build in a shared checkout:
`make -j8 INC=1 BIN=build/<lane>/extermination MAC_OBJ_DIR=build/<lane>/obj all`;
a new worktree: `python3 tools/worktree_link.py`." Owner: the orchestrator with
the user's OK. Risk: none to the output (byte-identical); lanes must use `-j8`.

**P2. Fork: one request per tick (fork lane, firewall applies).** Today a
step is `pad_set` (when the pad changes) + a PINE read of the frame counter +
`run {until:{ticks:1}}` + a second counter read + the sampler's PINE read +
the threat monitor's PINE read: 4-6 round trips, ~11 ms a tick. Features, in
order of gain per effort:
- `step` = {pad?, run ticks N, reads [[addr, len]...]} returning the stop and
  the blobs (the roadmap's F3 `batch` would also do): ~91 -> ~190 ticks/s
  (the fork's 197/212 ceiling), 2x on every closed-loop capture.
- a held-pad run to a memory predicate (the memwatch/probe machinery plus a
  pad schedule): the guided run's `until(pred)` and idle stretches at near
  free-run speed (279 vsyncs/s), ~3x on those stretches.
- shared-memory reads (an mmap of EE RAM): reads at memcpy cost.
Decomp side meanwhile (a capture-tools lane, after GUIDED-2 stops):
`pcsx2_session.ForkSession.step` reads the counter before and after every
tick; reading it once (after) and comparing with the previous tick saves one
round trip, ~10-15 % (estimate), behaviour unchanged.

**P3. Take checks without the render path (port lane, medium risk).** A
check-mode switch that skips the VU1 render programs and packet building when
nothing reads the picture, as the headless raster skip already does for the
raster. It must first be proven that no game-read state comes from that path:
equal full-state digests per tick over test1, run1 and the level smoke with
and without the switch, as an oracle-style test. Gain: up to ~1.9x on
`watch_takes --check` (run1 ~18 -> ~10 min, estimate). Independent takes can
also run side by side (one core and ~0.83 GB each).

*P3 status (2026-11-16, port lane NORENDER, branch `norender`; not merged):* built as
the developer switch `EM_NO_RENDER=1` (port `src/game/em_norender.h`; honoured only
headless, with no picture or digest variable and no tick log). It skips the world
flush's picture-only work (the VU1 object kernels, the static-world, background and
chain-page packet walks, the shadow passes' draws) and keeps every consume/reset a
draw does; the render context's own packet building (001C1D00, ~60 % of the
remaining main thread: it owns the scratch matrices and the chain cursors) still
runs, so the gain is largest where drawing dominates (test1) and ~1.4x on short beats. Proof
(`tools/test_norender_equal.py`): per-frame digests of the render-context storage,
scene state, actor pool and AREA01 actor view, rand(), player and camera, plus the
take's input/position log or the beat's start-at trace, identical switch off and on:
test1 18,875 frames and 18,881 log rows; newgame 2,999 frames; beats a19d_00, k01_02,
a01u_00. `tools/watch_takes.py --check test1` (no trace, same machine, loaded):
102 s wall / 127 CPU-s -> 55 s / 57 CPU-s (1.86x, 17,212 of 17,212 ticks on the
recording both ways); `mid_route_beats --single a19d_00`: 8.8 s -> 6.2 s wall,
10.3 -> 6.2 CPU-s. A draw fault is not detected under the switch.

**P4. Decomp incremental build (DONE 2026-11-16).** `tools/decomp/build.py build`
now rebuilds only the units whose inputs changed; `build --force` rebuilds all
(deleting `build/.unitcache.json` does the same). The per-unit key (sha256) covers
the source file and every file it `#include`s, transitively (the TU_STATIC
includes); the `// COMPILER:`, `// CFLAGS:`, `// EEGCC_AS:`, `// TU_STATIC:`
directives and `// SPAD:` (through the source bytes); the compiler install (the
whole `tools/mwccps2*` or ee-gcc tree, `wibo32`, `ee-compile.sh`) and the container
image digest; the code of `build.py`, `inject_relocs.py`, `reloc_normalize.py`,
`rel_order.py` (plus `tu_static.py`, `rodata_pin.py` and the boot ELF for TU_STATIC
units); and the expected side: the splat `.s`, `build/jtblrodata/<n>.s`,
`macro.inc`, `asm_prelude.inc`, and for a TU_STATIC unit each callee's same inputs
and source. A unit is also rebuilt when its three outputs (`build/obj/<n>.o`,
`build/expected/<n>.o`, `build/.asmnorm/<n>.s`) no longer hash to what the cache
recorded (something else rewrote or deleted them). The cache stores the post-processed
bytes' hashes. A dirty unit's pipeline is the full one (normalize, assemble,
delete the old object, compile, `inject_relocs <names>`, renormalize, `rel_order`);
a TU_STATIC unit's callees get their expected object rebuilt from scratch too, since
`tu_static.py` reads it before it is respelled. `compile` and `expected` stay full
runs. Units that left `units()` (stubs, NEARMISS) no longer keep old objects around:
the first cold build dropped 128 stale `build/obj` and 178 stale `build/expected`
files, and every file still present is byte-identical to the previous full build.

Measured (machine load average 60-90 from other lanes, so wall numbers are
inflated; `/usr/bin/time -l`):

| Build of 2,777 units | wall | CPU (user+sys) |
|---|---|---|
| cold (empty cache = `--force`) | 118.7 s | 5.5 s host (the work is in the container VM) |
| no-op | 1.5 s | 1.5 s |
| one unit touched | 4.6 s | 1.7 s |
| one shared included file touched (4 units) | 4 s | |

Cache key caveat (2026-12-05): `tools/decomp/build.py` hashes itself (and `inject_relocs.py`,
`reloc_normalize.py`, `rel_order.py`) into every unit's key, so ANY edit to build.py, a
comment included, invalidates the whole unit cache and the next build is a full rebuild.

Equality: after the cold build, a one-unit touch, and a touch of an included file
(plus the reverts), `diff -rq` of `build/obj`, `build/expected`, `build/.asmnorm`
against the cold build was empty each time and `objdiff.json` was byte-identical;
`tools/verify_all.py` (venv Python) passes all six stages (boot ELF byte-identical,
19/19 overlays, matched_code 99.97% = 2775/2777).

`link.py` / the boot-elf stage (55.7 s of verify_all's 63 s): `fill_unmatched.py
--clean` ~26 s (8 jobs, re-assembles every filler object by design: the gate's clean
proof), `link.py` ~29 s of which `mwldmips` under qemu is ~22 s (single threaded, no
safe speedup) and the Python part ~7 s: 4.7 s is `read_text` of 17.9k files, 3.8 s
of that in `_load_abs_syms` (scans every splat and `.asmnorm` `.s` plus all `src/*.c`
for address-named symbols). Findings, not implemented: a content-keyed cache of that
scan would save ~3 s of ~63 s; dropping `--clean` from the gate would save most of the
26 s but trades the clean-fill proof for an mtime test (`_needs_rebuild`) that does
not see edits to fill_unmatched's own force lists, so it is only suitable for a
local quick check, not for the gate.

**P5. Python oracle core (oracle tools lane, low risk, for full sweeps).**
- A C version of `ee_float_model` behind the same functions, checked bit for
  bit against the Python model over every unary input and random plus edge
  pairs: the float half becomes ~20x cheaper, ~1.7x overall (estimate).
- A decode cache in `EE.run` (per (pc, word): a pre-decoded tuple or a bound
  handler instead of re-splitting fields every step): ~1.5-2x on the other
  half (estimate). Together ~3x.
- PyPy: not recommended (the harnesses drive native modules through ctypes
  callbacks).
- Shared images: the EE copies the 32 MiB capture per instance
  (`bytearray(ram)`); an `mmap` of the capture with `ACCESS_COPY` shares the
  page cache and saves the copy (~32 MiB and 5-10 ms per case).

## 4. Resources: CPU and memory per job

- **Oracle workers over-parallelize.** `reference_mode.parallel_map` defaults
  to 8 forked workers whatever the test or the load. Measured on the loaded
  host: `test_level14` 2 jobs 9.4 s / 2.3 GB, 8 jobs 10.2 s / 6.1 GB;
  `test_player_slide` 2 / 4 / 8 jobs 12.8 / 10.6 / 7.2 s and 1.9 / 3.2 / 5.3 GB.
  Proposals: lanes running beside other lanes set `EM_TEST_JOBS=4`; tests
  whose cases are short (level10/13/14) cap their own jobs (no wall loss,
  -2 to -4 GB); `reference_mode` caps jobs by `os.getloadavg()` (a later
  change in a lane that owns the oracle harness; results do not depend on the
  job count, they come back in case order). **Done 2026-12-07** (port lane
  macos-complete-2, merged in port main): `reference_mode.default_jobs()` caps
  the default by the idle cores from `os.getloadavg()`, never below 2;
  `EM_TEST_JOBS` still overrides.
- **Per-case images.** level10's `Images` keeps four 32 MiB images per worker
  and its parent holds every captured beat (1.1 GB in one process). An mmap
  of the capture files (read-only, copy-on-write) would share them between
  workers and lanes.
- **Containers.** The decomp build now asks for `--cpus 8 --memory 2g` for
  the length of the build only; the container service was off before this
  lane and is stopped again after it.
- **Emulator.** One fork instance uses about one core hidden; visible runs
  cost ~3.5x the ticks per second.
- Not measured here: the 211 MB module pack exporter, the emulator's RSS.

## 5. LLM compute per unit of work

Measured from the local Claude Code transcripts of the last 14 days (356
transcripts, 59,666 assistant turns):

| Measure | Value |
|---|---|
| Input-side tokens | 20.9 B (97 % cache reads, 605 M cache writes, 0.1 M uncached) |
| Output tokens | 48.9 M |
| Weighted cost share (cache read 0.1, cache write 1.25, output 5 x input) | cache reads 67 %, cache writes 25 %, output 8 % |
| Model | 99.6 % of turns on Opus |
| Context per turn | median 271k, p90 753k, p99 940k tokens; main sessions median 444k, subagents 224k |
| Turns above 200k context | 61 % of turns, 86 % of input-side tokens |
| Cache rewrites | 1,010 turns wrote >50k tokens each (a cache that expired during a long wait, or a resumed session): 77 % of all cache writes, ~19 % of total cost |
| Tool output into context | Bash 69 M characters (sed 25 M, grep 14 M, cat 13 M, python 6 M); `route_capture.py`, level smokes, `mid_route_beats.py` ~1 M characters each |
| Always-loaded context | the two CLAUDE.md files + MEMORY.md, ~11k tokens on every turn |

Doc sizes (tokens ~ bytes / 4): decomp FINDINGS.md 262k, PROGRESS.md 132k,
FUNCTIONS.csv 37k, HANDOFF.md 31k, PCSX2_FORK.md 27k, FULL_RUN_PLAN.md 19k;
port FIRST_LEVEL_CENSUS.md 158k, LEVEL_READINESS.md 91k, FIRST_LEVEL_AUDIT.md
67k, PERFORMANCE.md 58k. A brief that says "read HANDOFF, PCSX2_FORK and
PERFORMANCE" can put ~115k tokens into a lane before it starts, and every one
of them is paid again on each later turn.

What to change, by expected saving:
1. **Short lanes, fresh context.** Cost per turn grows with context; a lane
   that hands off at ~250k with a 2-3k-token digest and continues fresh pays
   roughly 40 % less than one that runs on to 600k+ (estimate from the
   distribution). The orchestrator (median 444k) delegates reading and keeps
   only conclusions.
2. **No waits longer than the 5-minute cache life on a large context.** A
   wait on a 10-minute build re-writes the whole context afterwards; the
   faster builds above remove most of these. Long waits go to a small
   subagent that reports one line.
3. **Quiet tools.** Tools print a verdict and a path to the full log. Done:
   the decomp build log 6,894 -> 1,146 lines. Next: `route_capture.py`,
   `mid_route_beats.py`, the level smokes (print failing rows only); lanes
   use `| tail -n 20`, `grep -c`, `wc -l` instead of `cat`.
4. **Digests instead of whole docs.** A `docs/INDEX.md` per repo (one line per
   doc: what question it answers, its size, the sections worth reading); a
   HANDOFF capped at ~3k tokens (only the current state; history moves to
   PROGRESS); MEMORY.md's index trimmed from 13.8 KB; briefs that name the
   section to read (`grep -n '^## ' doc`, then `sed -n` that range).
5. **Model tiers.** Today everything runs on Opus.
   - haiku: running a test or gate and reporting the verdict lines, worktree
     setup and cleanup, conflict-free merges, log triage, doc index refresh.
   - sonnet: the one-function matching agents (scored by objdiff, a
     self-contained brief) — **reversed by the trial in section 7 (2026-11-16):
     matching goes to fable (0 / 1 / 5 byte-identical on the same seven functions
     for haiku / sonnet / fable); sonnet keeps integration and the gate, haiku is
     not used for matching** —, exporter runs, census and FUNCTIONS.csv
     reconciliation, doc edits from given findings.
   - opus: fidelity decisions, oracle design, new reverse engineering, route
     planning, the orchestrator.
   Measure the tiers on a known batch (e.g. ten matched functions re-done from
   their NEARMISS state) before switching a lane type.

## 6. Done in this lane

| Change | Where | Evidence of equal output |
|---|---|---|
| Decomp build runs units 8 at a time in one container (`EXTERM_BUILD_JOBS=1` restores serial); empty `MWCIncludes`; one `__mips` define in `ee-compile.sh` | `tools/decomp/build.py`, `tools/eegcc/ee-compile.sh` | `diff -r` of `build/obj` and `build/expected` against the serial build: all 2,765 units identical; 625 s -> 140-184 s; log 6,894 -> 1,146 lines |
| Gate fill with 8 jobs (`VERIFY_FILL_JOBS=1` restores one); the old `--jobs 1` guarded an EDEADLK caused by iCloud-evicted files, gone since the move to `.nosync` | `tools/verify_all.py` | `build/filler` identical (3,011 objects); all six stages PASS (boot ELF byte-identical, 19/19 overlays, 2,763/2,765 functions); 155 s -> 91 s |
| Opt-in incremental port build `INC=1` | port `Makefile`, branch `pipe1` | `cmp` of `build/extermination`: identical |
| `tools/worktree_link.py` | port, branch `pipe1` | the same 1,279 asset links as port-p14c's hand-made mirror |

Quiet output (port branch `quiet`, commit 9007a0e0, 2026-11-16): `make test-*` runs
each recipe line through `tools/quiet.py` (one PASS/FAIL line per check cut to 130
characters, warnings, a footer with the log path `build/quiet/<name>.log`, on a
failure the first failing detail and the last 12 lines); `EM_VERBOSE=1` / `V=1`
prints everything as before; exit codes and checks unchanged. Measured before ->
after: `make test-level-smoke` 18,028 -> 4,252 bytes (41 -> 35 lines);
`test-start-at` 2,261 -> 373; `test-status-models` 364 -> 235;
newgame-control (new `make test-newgame-control`) 5,650 -> 277. Already small
and unchanged in size: `mid_route_beats.py --single` PASS (~165 bytes; a FAIL
now shows 3 problems), the `test-*-reference` targets (190-300 bytes). The
`test-level-smoke-full` run (40 min) printed ~60 KB in the half that ran with the
new Makefile; the ~1 M character figure above came from runs that were not
re-measured here. Pass/fail identical on every command; a forced failure shows
the traceback tail and the log keeps all of it.

Recommended next lanes, in order: P1 (a user decision, minutes), a quiet-output
pass on the capture and smoke tools, P2 (fork lane), P3 (port lane), P5 (P4 done).

## 7. Model-tier trial for byte matching (2026-11-16)

Same brief (build/match_ab/BRIEF.md), 25 compiles per function, scratch only, on a
stratified random set of 15 NEARMISS functions (build/match_ab/set.txt; seed 20261116).

| Arm | Functions | Byte-identical | Tokens (subagent total) | Tokens per match |
|---|---|---|---|---|
| haiku | 15 | 0 | 146k | - |
| sonnet | 15 | 1 (func_0010A400; func_001D1C50 96.6 -> 99.93) | 185k | 185k |
| fable | the 7 hardest (< 95%) | 5 (0019F1A0, 0010A400, 00158810, 00107648, 00189EC0) | 393k | 79k |

On the same 7 functions: haiku 0, sonnet 1, fable 5. Decision: matching waves go to
fable (scratch-only, one compile per probe, multi-variant probe files); integration
and the gate go to a sonnet lane. Haiku is not used for matching. Lessons from the
arms: build/obj is often stale (rebuild before ranking); `// SPAD:` files must be
scored against the SPAD-symbolized expected object; objdiff-cli can under-report
mismatched rows, so confirm a 100% with a reloc-masked word compare and size check.

Waves after the trial (fable, scratch only, ~250k context each): wave 1 (the 9 highest
remaining near-misses, 98-99.6%) 6 byte-identical + 2 improved, 339k tokens; wave 2
(the next 7 reached) 1 byte-identical + 3 improved, ~330k tokens. Yield falls as the
easier residuals are used up: the rest are mostly register colouring and unit-order
effects. Matching waves continue only when no porting work is waiting.

## 8. Guided-run determinism under host load (review 2026-11-16; fixed by DRIVER-FIX, same day)

Symptom: GUIDED-19 saw two replays of one scripted segment differ at load average 22-30, and
a wait search's answer change after a fork-back (each retry costs a take). A read-only review
of our driver (not the fork's source) ranked the wall-clock dependences:

1. **Pad on a second connection, unconfirmed.** `pad()` (tools/pcsx2_session.py, ForkV1Debug ->
   `DebugServer.call`) opens a new TCP connection per pad change; `_run_tick` runs on the
   persistent `_client`. Nothing checks the VM is paused or the pad applied before the next run,
   and the fork applies a mutation "at the next vsync while it runs". input.log logs the pad per
   vsync, so a pad one vsync early or late leaves the same log (GUIDED-2's signature: equal logs,
   position differs at the first moving tick). Fix: send the pad on `_client` (an
   `input_timeline` entry at offset 0); at least assert paused + `ee_cycle == last stop` and
   check `input_status`.
2. **Host timeouts read as "condition not reached".** `socket.timeout` is `TimeoutError`, which
   beats catch as a game condition (segments.py, many sites); wait searches catch `Exception`;
   `Route.set_pad` (tools/route_capture.py) records the pad before sending; a late Pine reply is
   read as the next answer. Fix: wrap transport timeouts in their own exception that fails the
   try; set pad state only after a send; reconnect Pine after a timeout.
3. **Replay start mismatch only printed** (record_guided_run.py) — make it a hard failure in
   verify.json.

Setup differences: takes run renderer 17, replays 13 (DETERMINISM.md's evidence covers 13);
the `ev` table is armed only in takes. Wait searches `checkpoint_restore` before candidates
k >= 1 but not k = 0, and a restore clears code caches, so a found wait is only a hint until a
dry run confirms it (restore before every candidate).

Tests once the emulator is free (from a kept take's end.p2s): (a) dry run 3x idle and 3x under
`yes > /dev/null` x10, compare input.log / rows.tbl bytes; (b) replay a kept take 3x under load
with renderer 17 and 13 (differences there = emulator, not driver); (c) repeat (a) with fix 1.
Pass: six byte-identical runs, every replay exact. Kept takes must still replay exact after
the fix. Scheduled between guided stretches (the fix touches the driver the run uses).

**Update (FORK-STEP, fork dd58aad0c, DebugServer 0.3.0):** the fork gained `step_ticks` (pad +
N ticks + reads + hashes in one request on the caller's connection; refuses unless paused;
docs/PCSX2_FORK.md). Its proof (600 ticks from `slot04_first_control`, 3 runs idle + 3 under
10x `yes`, plus pad_set-on-a-new-connection + run idle and loaded) gave 8 identical runs: the
old pad path is exact WHILE the VM is paused, so suspect 1 is unlikely; the remaining suspects
are 2 (timeouts read as conditions), 3 (start mismatch only printed) and the wait searches'
uneven restores / renderer 17 vs 13. Speed: 74.9 -> 83.4 ticks/s on a loaded host (emulation
dominates at ~12 ms/tick; client overhead 1.5 -> 0.14 ms), not the 2x P2 hoped for.
Upstream (v2.9.181, 144 commits): no merge now (no arm64 recompilers, savestate 0x9A59 -> 0x9A5C
would invalidate every state, VU timing fixes could shift replays). Upstream 82cac38b2 (MFC0
Count writes 8 bytes) is irrelevant here: the game's code reads only COP0 Status ($12), never
Count; not cherry-picked.

**DRIVER-FIX result (2026-11-16): fixed, yes.** What changed (tools/pcsx2_session.py, route_capture.py,
record_guided_run.py, guided_run/segments.py + scouts.py):

- Transport timeouts are `TransportError`, a BaseException: no beat's `except TimeoutError / RuntimeError / Exception`
  reads it as "not reached"; `record_try` records it as a failed try, `verify` retries the replay. `Pine.request`
  closes and reopens its socket after a timeout (the late reply is never the next answer); `GuardedClient` does the
  same for the DebugServer connection; the `run` stop reasons other than a stop (the host's wall clock) raise it too.
- `Route.set_pad` records the pad only after `pad()` returned. A replay whose start machine differs is a hard failure
  (`exact: false`, `reason: start machine mismatch`, both machines in verify.json). A `--dry` run no longer writes
  chain.json (it used to append a try record; chain.json is byte-identical before and after the proof runs).
- Wait searches restore before EVERY candidate (11 sites; the three restore-after-failure searches in scouts.py,
  g16/g15 go and checkpoints, keep their shape).
- `step_ticks` is the default tick (`EXTERMINATION_STEP_TICKS=0` = the earlier path): the pad is held in the session and
  rides the step request (no second connection); the frame counter is read inside the step and served to the
  `u32` before/after reads by `PrefetchPine` (any command that may change memory drops the cache). Reading the
  sampler's and monitor's ~1000 scattered words in the step too (`EXTERMINATION_PREFETCH=all`) was SLOWER
  (68-84 ticks/s vs 91): the server pays per read run, so only the counter is folded.

Proof (g43 `g43_area14_area17`, `take --dry --tries 1 --compare-with`, from g42's end, host load average 25-100):
input.log byte-identical (1450 records) in 2 idle runs (load 26), 2 runs under 10x `yes` (load 83 and 100,
ticks/s halved to 38), and 8 more A/B runs; `pad.now` confirmed every pad (pad_unconfirmed 0); the prefetch cache
equalled live PINE reads for all 5800 hits in a `EXTERMINATION_READ_CHECK=1` run. Verify on the new code:
g01, g20, g41, g42, g43 all replay EXACT, and each replay's machine equals the one stored before.
Speed (g43, interleaved A/B on a loaded host, load 21-25): 91.2 ticks/s (earlier path) -> 94.6 (step_ticks).
Renderer / ev table (item 6): replaying g43 on renderer 13 and 17, with and without the ev table: four EXACT
replays with the same ee_ram hash and EE cycle; a g43 take stepped tick by tick on 13 also gave the identical
input.log. So neither changes a replay here; takes stay on 17 (GUIDED-2's low-bit difference was another beat) and
nothing was made to match. Still suspect: GUIDED-2's renderer-13 take difference is not reproduced on this segment;
the three restore-after-failure searches; a pad that lands one vsync off would still show only as equal logs.

## 9. Port game-logic speed (lane PORT-PERF, 2026-11-18; port a2f58c0b on branch perf)

The port's fast-forward and take checks are bound by one core: the game logic. Port
branch `perf` (docs/PERFORMANCE.md P19 there) profiled three stretches with macOS
`sample` (the guided chain from the title to AREA13, test1, chain g20) and made
exact speed-ups: the VU0 lane path forced inline (it was 22-47 % of the main thread,
not inlined, its form looked up at run time), 001D5370's eight clip corners sharing
their partial products, the module loader's region lookups bounded by a packed count,
the AREA01 actor view's begin/commit visiting only touched records (a bitmap), and
the equipment and world-owner box scans bounded by high-water marks (plus a checked
per-actor hint). Every check was identical between the old and new binary: the
title chain to 120,000 ticks (115,599 of 115,599, all 257 segment lines), test1
17,212 of 17,212, chain g20's per-take lines (g80 28,171 of 28,171), g16, g17
--steer, g11, and EM_STATE_TRACE digests over newgame-control and beat a19d_00.

| Stretch (no render, uncapped, muted; machine at load 13-25) | Before | After |
|---|---|---|
| guided chain from the title, 120,000 ticks | 697 s (172 ticks/s) | 571 s (210 ticks/s) |
| `watch_takes.py --check test1` | 57.4 s (300 ticks/s) | 47.9 s (359 ticks/s) |
| `guided_chain.py g20` (AREA20, AREA21 boss, ending; 82,580 frames) | 507 s | 398 s |
| paced 59.94 Hz with the raster drawn (test1 150-210 s, all threads) | 168 % of a core | 158 % |

Left: the AREA01 composition's memory map (em_area01_live_bytes) is still a chain of
~60 region tests per guest access (42 % inclusive in AREA01/02, mostly 001E7D20's
water grid); a cache over it needs every earlier branch's claim set proven disjoint
at run time. The collision view's begin/commit still read all 256 pool records'
lifetime words (a lifetime counter would skip it, but tests poke records directly
to prove that guard).

