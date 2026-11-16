# HANDOFF — Extermination (PS2) decomp + native port

**Orchestrating?** Load the project skill `orchestrator` (`.claude/skills/orchestrator/SKILL.md`).

Short, current entry point. Which doc answers what: `docs/INDEX.md`. Older status and
the verification-toolkit detail: `docs/HANDOFF_HISTORY.md`. Byte-matching reference:
`docs/fanout/MATCHING_REFERENCE.md` and `docs/fanout/MATCHING_GUIDE.md`. Measured
pipeline costs and the plan to cut them: `docs/PIPELINE_PERF.md`. The guided full run:
`docs/FULL_RUN_PLAN.md`.

Working directory: `/Users/abe/Documents/Extermination.nosync/Extermination` (port:
`../extermination-port`). **Never** the iCloud copy at `~/Documents/Extermination`
(a different, stale tree).

## Goal and rules
1. Read both `CLAUDE.md` files first: legal hard rules (never commit or print
   disc-derived material, no disassembly in docs), fidelity rules ("a label is not
   evidence"), test policy (first-level scope, ~10 s default, `EM_TEST_FULL=1`
   exhaustive, headless), cleanup policy.
2. Goal: the native port plays the whole game exactly like the original (first level
   done; later areas in progress), while the decomp's C stays byte-identical. Nothing is
   invented: every behavior is a translation of original code, verified by an
   original-instruction oracle or an original capture. Two port profiles (Original is the
   default and the only fidelity measure; Enhanced is switches): port `docs/PORT_PROFILES.md`.

## Current state (2026-11-04, paused at the user's request for CPU)
The user asked (2026-11-02) to port every remaining area and to record Claude's own
guided run of the whole game on the original, as one continuous, visible play
(docs/FULL_RUN_PLAN.md; tools/record_guided_run.py; kept chain in build/guided_play/,
never deleted; failed tries deleted once a stretch is kept; nothing from the user's
takes). Done: the six areas' static exports, overlay state and shared boot code (port
de13ac0f, 4818e8c4); AREA00 sub 2 and the AREA14 arrival (82732a01); the guided run's
g01 (title to first control) and g02 (AREA11 to AREA01), both exact. Constructed starts
(k00/k01, port EIGHTEENTH_LEVEL_ROUTE.md 7c) reached AREA14's plateau; the plane
(AREA18) is not reached. Unmerged: port branch p14b (worktree ../port-p14b, 75a39ee2:
AREA14 0x823FC0 bound; k01_02 now stops at 0x8238E0) - merge and run the quick set on
resume. Next on resume: B1 re-scout from a healthier start (console [37] raises lift
[36]; FULL_RUN_PLAN 10), B2-B4, the threat monitor, then the visible run from g03; the
AREA14 owners 0x8238E0, 0x823760, 0x823B30, 0x823E30, 0x825FD0, 0x823580.

Standing facts (still true):
- User takes: the user records play on the original (`tools/record_original_play.py`,
  keep every take) and port `tools/watch_takes.py` plays a chain of takes as one run from
  the title, comparing every tick (PCSX2_FORK.md "A person's play recorded on the
  original"). Port main 88da6693 (2026-11-02, local): run1 (AREA11, 01, 00, 02, 04, 22,
  06) plays to its end, 170,833 of 170,833 ticks; test1 17,212 of 17,212; the route
  smoke to a13_05 passes. Takes from 2026-11-02 carry the world clock (older: port
  `tools/take_clock.py` once).
- Decomp gate (last fresh, 2026-10-28): 2762/2764 units, matched_code 99.97%, boot ELF
  byte-identical, 19/19 overlays, audit_link_provenance clean. Left: NEARMISS in src/,
  asm bodies with no C form, VU0/MMI/di-ei classes; history in HANDOFF_HISTORY.md and
  MATCHING_GUIDE "Queue batch N".
- Open bugs: test_area01_sfx_registry fails on port main (pre-existing, cause unknown);
  AREA13 east-room VU1 fault (never reproduced); a round on water in AREA11
  (D_00275C20 0, fail-stop); a replay drops a held key for one tick about once per run.

## Open user decisions
- Streak and kind-2 programs with ERCPR/ERLENG of zero drop one primitive (orchestrator's
  choice, not original): the user may veto (port AREA19_PORT.md item 1, LAUNCHER_OPTIONS.md).
- Asm-rule decisions blocking VU0-class matches: EE nop padding after clip-flag reads
  (func_001D5370, func_001D5C80); multi-instruction VU0 asm statements (func_001CAAC0,
  func_001F15F0; leak-guard rule [c] rejects them).
- Every launcher option and pending decision: port `docs/LAUNCHER_OPTIONS.md`.

## How to start (toolkit pointers)
- Decomp gate: `tools/decomp/build.py build` (~7 min; parallel since 4c64258), then
  `tools/verify_all.py` (its match stage reads whatever is in build/obj).
- Original runtime: the debugging PCSX2 fork (`../pcsx2-fork`, MCP server `pcsx2-agent`),
  driven by `tools/pcsx2_session.py` (`ForkSession`, hidden, exact one-frame steps, run
  lock `build/.pcsx2.lock`; start only your own, stop only your own). States:
  `build/startup-reference/fork-states/` (`manifest.json`). Read `docs/PCSX2_FORK.md`
  first, then `../pcsx2-fork/EXTERMINATION.md`.
- Oracles: port `tools/test_*_reference.py` run original code over captured RAM; floats
  per port `tools/ee_float_model.py` and `docs/EE_FLOAT_MODEL.md`.
- Pipeline costs and agent token budgets: `docs/PIPELINE_PERF.md`.
- Port fast build (opt-in incremental): `make -j8 INC=1` in `../extermination-port`.
- New worktrees: run the port's `tools/worktree_link.py` (links the ignored build/ inputs).
- Port roadmap docs: FIRST_LEVEL_AUDIT.md, SECOND_HALF_AREAS.md, SCENE_COORDINATOR_DESIGN.md,
  ORIGINAL_FRAME_ORDER.md, the *_LEVEL_ROUTE.md set (port `docs/`).
- Lanes own disjoint files; commit with `git commit -- <paths>` and a leak scan
  (`python3 tools/check_no_disassembly.py --staged`); never stage while another lane
  commits in the same repo.
- At session end: clean scratch, stop your emulator, update this file.
