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

## Current state (2026-11-17)
The user asked (2026-11-02) to port every remaining area and to record Claude's own guided run
of the whole game on the original as one continuous chain (docs/FULL_RUN_PLAN.md;
tools/record_guided_run.py; kept chain build/guided_play/; headless; nothing from the user's
takes; story scenes play out, never START; the run ends once the clear save is written after
the credits). Done in the port: the six areas' static exports, overlay state and shared boot
code; AREA00 sub 2; AREA14 (port 382282c5). Pipeline: docs/PIPELINE_PERF.md; the orchestrator
playbook is `.claude/skills/orchestrator/SKILL.md`.

Guided run: chain at g78 (77 takes, ~3:05, every take verify-exact, canonical blocks), all 15
dog tags and Roger's knife held; g78 ends after phase 2 of the AREA21 fight (24 / 100, latched). The knife alone
cannot kill the double (FULL_RUN_PLAN 60), so the run forks back at g69 for the six-shot grenade launcher.
Both new segments are registered and pass straight from g69's end with no checkpoints (FULL_RUN_PLAN 62):
- `s37x_area04_area19` (GUIDED-61) runs from AREA04 sub 1 entry 1 to AREA19 entry 0, 7,932 ticks, 80 / 17. Its line:
  the east balcony to the pillar top, a running jump west onto the alcove machine, a jump past the strip's box onto the
  lift [36]'s pillar top, S20's crate / boxes / jump / door [44], AREA03 sub 1 to door [25], sub 0, and the lift. The
  lift beat rocks a leaper's hold; `_g58_lift` waited one out to death in a scout.
- `s37b2_area19_tag11_gl` (GUIDED-60) runs from there to AREA13 entry 7, 8,297 ticks, ending 80 / 29 with tags 14,
  grenades 6 and napalm 5.

PLAN rows now read g70 -> s37x, g71 -> s37b2; g72..g78 unchanged. Next (recording lanes): FULL_RUN_PLAN 62.4's
commands, in order:
1. `fork g69_area01_area04`;
2. g70, then g71, each dry first;
3. re-record g72..g78, with s39a adding the boxed grenades g[3] and the phase waits re-searched;
4. then phase 3 with grenades.

Nothing forked, no take recorded.
This paragraph keeps only the current position, so REPLACE it, never append.
Timeline: `record_guided_run.py timeline gNN` / `chapters`.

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
- Open bugs: AREA13 east-room VU1 fault (never reproduced); a round on water in AREA11
  (D_00275C20 0, fail-stop); a replay drops a held key for one tick about once per run.

## Open user decisions
- Streak and kind-2 programs with ERCPR/ERLENG of zero drop one primitive (orchestrator's
  choice, not original): the user may veto (port AREA19_PORT.md item 1, LAUNCHER_OPTIONS.md).
- Asm-rule decisions blocking VU0-class matches: EE nop padding after clip-flag reads
  (func_001D5370, func_001D5C80); multi-instruction VU0 asm statements (func_001CAAC0,
  func_001F15F0; leak-guard rule [c] rejects them).
- Every launcher option and pending decision: port `docs/LAUNCHER_OPTIONS.md`.

## How to start (toolkit pointers)
- Decomp gate: `tools/decomp/build.py build` (incremental: seconds after a unit change,
  ~2 min cold, `--force` rebuilds all), then `.venv/bin/python tools/verify_all.py` (~1 min;
  its match stage reads whatever is in build/obj).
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
