# HANDOFF — Extermination (PS2) decomp + native port

**Orchestrating?** Load the project skill `orchestrator` (`.claude/skills/orchestrator/SKILL.md`).

Short, current entry point. Which doc answers what: `docs/INDEX.md`. Older status and
the verification-toolkit detail: `docs/HANDOFF_HISTORY.md`. Byte-matching reference:
`docs/fanout/MATCHING_REFERENCE.md`; the idiom catalogue: `docs/fanout/MATCHING_IDIOMS.md`;
wave and lane levers: `docs/fanout/MATCHING_GUIDE.md`. Measured
pipeline costs and the plan to cut them: `docs/PIPELINE_PERF.md`. The guided full run:
`docs/FULL_RUN_PLAN.md`.

Working directory: the decomp repository's root (the port is its sibling folder
`../extermination-recomp`; tools find each other by that relation, not by an absolute path). **Never** the iCloud copy at `~/Documents/Extermination`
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
3. **Finish line (user 2026-11-19):** "take this project to the finish line (besides other
   platforms and the launcher)". Then the user records a thorough run, both runs (theirs and
   the guided run) play through the port with nothing missing and no fault, and only then
   performance work. The remaining-work list is the port's `docs/FINISH_LINE.md` (lane
   PORT-FINISH). Lanes started 2026-11-19: PORT-FINISH, PORT-BUGS (known faults),
   PORT-GPU-GS (Fable: an exact GS model on the GPU as an experiment/demo, pixel-identical,
   behind an off-by-default switch; port `docs/GS_GPU_DESIGN.md`).
   The finish line also includes a fresh disc rebuild from source (`python -m tools.repack
   build-disc --require-original`, docs/REPACK.md "One-command build from source"; proven
   SHA-256-equal 2026-10-08 and again 2026-11-20): the user's target is building the whole project back into an ISO
   identical to the original (user 2026-11-19). Port-only optimizations (SIMD, GPU GS) never
   touch the decomp, so they cannot affect it.
   Progress since (the lanes merged 2026-11-20): "Current state" below; the full log is in
   `docs/HANDOFF_HISTORY.md` ("Moved from HANDOFF.md on 2026-12-05").

## Current state (last updated 2026-11-20; the run-video work continues in FULL_RUN_PLAN 8.9)
This section keeps only the current position: REPLACE it, never append. When a line gets
long or is superseded, move it to `docs/HANDOFF_HISTORY.md` under a dated heading. The
evidence, commit ids and per-lane detail behind every line below are there, under "Moved
from HANDOFF.md on 2026-12-05".

- **Guided run: COMPLETE** (GUIDED-71). 79 takes g01..g80_area21_ending, every one
  verify-exact (g80 canonical blocks, DebugServer 0.5.0), 3:14:33 at 59.94 Hz, 181 chapters
  (`record_guided_run.py chapters`). It ends at the clear save's done message after the
  credits (no NG+ recording, user 2026-11-16). Kept chain: `build/guided_play/` (never
  delete). The user's NG+ card: `build/guided_play/g80_area21_ending/card_end.ps2` (never
  delete it; never touch the user's PCSX2 folders; FULL_RUN_PLAN 70 / 71). Watch it:
  `record_guided_run.py show gNN --through` (FULL_RUN_PLAN 8.7).
- **Port plays the whole guided run exact** from the title since port 07c15609 (2026-11-18):
  all 1464 segments g01..g80, no fault, ~50 min; with every take's recorded loader and bank
  answers 674,917 of 674,917 ticks since port ace33664
  (`watch_takes.py --check --root ../extermination-decomp/build/guided_play g01_title_newgame`;
  drive-replay tables in the port's build/drive_replay_guided/, never delete). The user's
  takes run1 (170,833 ticks) and test1 (17,212) play to their ends.
- **Whole-game census** (2026-11-18, port docs/WHOLE_GAME_CENSUS.md, decomp
  tools/game_census.py), port 54b65d7a: P 2486, C 549, D 366, A 0, B 0: every reachable
  original function is ported, replaced on purpose, or proven unreachable. Census list (B) is
  empty (port 489903b1), but a constant-only "bound" can still hide a gap.
- **Finish-line lanes merged 2026-11-20** (PORT-FINISH, PORT-BUGS, FIN-A..FIN-H, GSSTRIP,
  AIMVIEW, PAGEWALK, ENDING, CREATURES, CREATURES2, BOSSES, HEAVY, TITLEFIX and others).
  Gate on port main (dfc976e1): test1 exact, g20/g16/g18 at reference, sweep 406/406; the
  title chain is exact again after TITLEFIX (port 202faba8). GPU GS demo merged (port
  213fe171, `EM_GS_GPU=1`, off by default): 82/82 frames byte-identical to the CPU model.
- **ISO rebuilt from source 2026-11-20**: SHA-256 equal to the original (decomp a7b4b5b3).
- **Decomp gate**: last fresh gate written here was 2026-10-28 (2762/2764 units,
  matched_code 99.97%, boot ELF byte-identical, 19/19 overlays, provenance clean); the latest
  recorded one is 2816/2818 units on 2026-11-17 (commit 55fd86fa, lane MATCH-9). These are
  compiled-unit ratios, not a share of the game: docs/FUNCTIONS.csv (derived) reads 2731
  readable, 127 nearmiss, 82 word, 9 undecompiled of 2,957 rows. Left: NEARMISS in src/, asm
  bodies with no C form, VU0/MMI/di-ei classes (fanout/NEARMISS_CENSUS.md; history in
  HANDOFF_HISTORY.md and MATCHING_GUIDE "Queue batch N").
- **Run video** (user 2026-11-16, "Claude plays Extermination"): tools in
  `tools/youtube_video/`; layout, sizes, the sample clips and, since 2026-12-05, the recording
  made from the native port are in FULL_RUN_PLAN 8.9. DONE 2026-12-05: the whole run recorded
  from the port, 79 takes, 3:14:07, 38.6 GB in `build/youtube_video/port_native/` (MANIFEST.json,
  joins proven), with the movie framing fix (port merge of opening-frame). Where it differs from
  the original, in video time: `tools/youtube_video/diffmap.py all` ->
  `build/youtube_video/diffmap/DIFFERENCES.md`. The old g78 in `_tries/g78_area21_phase2/abandoned` stays.

## Next steps and open items
- **Emulator: the project runs on the general fork `~/Developer/pcsx2-agent`, branch
  `agent-debug` (PCSX2 v2.9.217), since 2026-12-06.** Every tool in both repositories takes
  it from `tools/pcsx2_session.py`'s `PCSX2_AGENT_*` settings; the MCP server is registered
  by `tools/register_pcsx2_agent_mcp.sh` (run it again after the repositories move). The
  guided run (79 takes), its drive tables and the title state were regenerated on the new
  build and are identical; of the 328 route items (slots, `s87`, `c10`, `aimfire`, level
  beats, boss fight) 280 are identical in rows and EE memory (5 of them differ in a few
  bytes of IOP memory), 2 do not reproduce on either base and 36 are blocked behind them. Results, commands and the two findings (the card Format, the timing models):
  `docs/PCSX2_FORK.md` "The move to pcsx2-agent". Old state names load their regenerated
  twins automatically (`pcsx2_session.state_for_build`). **Done 2026-12-06 (user's word):**
  `tools/adopt_regenerated.py apply --yes` put the 362 proven regenerated states in the old
  files' places and the four twin trees (`build/*_agent`, `agent-states`) were removed: one
  copy, old names. `../pcsx2-fork`, `PCSX2-MCP` and the fork's old-base build were deleted;
  both repositories moved to `~/Developer/Extermination/` (`extermination-decomp`,
  `extermination-recomp`) and the MCP server was registered again there. Re-checked from the
  new location: the six-stage gate, the port's quick sweep and the hidden power-on smoke. The user's takes `test1` / `run1`
  cannot be regenerated by replay (the newer PCSX2 formats a fresh card where the old one
  failed, so the recorded inputs meet another game state); they stay as recordings the port
  plays exactly (decided 2026-12-06: no fork switch to imitate the old failure), and the
  user's planned thorough run is recorded on the new build. **Open:** the 36 blocked route
  beats (`s87` `route_a22*`, `a06*`, `a01u`, `a01v`; 9 level beats) have no state on the new
  build; re-record them from regenerated states if a tool needs to load them (the port's
  tests read their captures only). `../pcsx2-fork` is named by no tool and is ready to
  retire on the user's word; old-format states (save version 0x9A59) load only in it or in
  the fork's old-base build.
- **Sound: restore the SPU2 core stage (user 2026-12-05; port `docs/FINISH_LINE.md` section
  33, row S01).** The Original output has no reverb, effect return, core master volumes or
  core routing. The first version, removed 2026-10-21 under a source rule the user has
  withdrawn, is on the port's branches `archive/codex2-spu2-core-stage` /
  `archive/codex2-spu2-removal`. Sony's SDK manuals are permitted sources now (CLAUDE.md
  "Sources").
- Left for the user's run: captures K4, K5, K12, K13, K15..K20, K23 (port
  `docs/FINISH_LINE.md` section 7; 78 rooms behind doors unproven = K13); sound / GS residuals
  (L09 / L10) after the runs. Then both runs through the port, then performance work.
- GPU GS: energy not measured (gate open, port docs/GS_GPU_DESIGN.md section 18); the Enhanced
  (GPU) renderer still skips AREA21's +0x1E8 / +0x2520 lists and the AREA16 water pass.
- Open bug: the AREA13 east-room VU1 fault (never reproduced; seen 2026-10-31 in a run that
  drew the picture). Comparison runs use EM_NO_RENDER and cannot see picture-path faults: run
  each chain once with drawing on (`guided_chain.py ... --set EM_PICTURE_DUMP=1`). Drawn so
  far: g11, g16, g18, g20 on the row; g17's card stretch g45 is 667/1819 drawn and not. The
  AREA16 water picture is not yet compared with a capture.
- Second-half pictures, open (2026-11-18): 17 px at g73:3500, a patch at g42:1500 (max 55),
  g73:2700 shadow edge 18 px, AREA18 GS pages 0x1CC..0x1E3 zero in the port (unsampled), the
  radar in no kept take.
- Second-half sound, open: port docs/SOUND_SECOND_HALF.md section 5 (AREA18 0x7E6 reset late
  and two refused voices, AREA17 0x411 on track 0: measure on the fork when a non-looping
  sample's end frees its voice, 5.8; music refill read phase 5.2; stale D_00281F30 slot 1,
  5.3; bank handle 0 vs 0xFFFF, 5.4).
- The per-load frame count against the original is still open (watch_takes writes no trace;
  use guided_chain's). 8 recorded drive reads in g03 go untaken (no tick differs).
- Carried from 2026-11-18 and not re-checked since (verify before relying): open fail-stops
  001DD170 (lock reticle) and 0022E7F0 / 0022E630; arena camera 00194DB0 (lane a00arena); the
  asset freshness audit (AREA15 background never loaded, lane assetfresh); port main needing
  `export_module_loader.py` (module 0x37).
- Never re-measured on the fork (open, recorded 2026-12-05): the player-facing disc-drive
  model (`EM_PS2_DISC_DRIVE_TIMING`, off by default) and the EE float model were both
  recorded on PCSX2 v2.6.3; no fork re-measurement is on record (port docs/IOP_STREAM.md
  "Drive model", docs/EE_FLOAT_MODEL.md; lead in docs/PCSX2_FORK.md "Disc timing at loads").
- Lost evidence (open, recorded 2026-12-05): the probe scripts that settled the UV-sprite
  row / column GS rules existed only in ignored build/ scratch and are gone; the rules and
  their evidence are in the port's docs/GS_EXACT.md. Re-create a probe before changing them.

## Open user decisions
- Streak and kind-2 programs with ERCPR/ERLENG of zero drop one primitive (orchestrator's
  choice, not original): the user may veto (port AREA19_PORT.md item 1, LAUNCHER_OPTIONS.md).
- Asm-rule decisions blocking VU0-class matches: EE nop padding after clip-flag reads
  (func_001D5370, func_001D5C80); multi-instruction VU0 asm statements (func_001CAAC0,
  func_001F15F0; leak-guard rule [c] rejects them).
- Every launcher option and pending decision: port `docs/LAUNCHER_OPTIONS.md`.
- - Matching (2026-11-17, MATCH-4/9; census docs/fanout/NEARMISS_CENSUS.md): look for the original
  compiler MW 2.3.1? About 17 (up to ~37) NEARMISS units sit behind its float-helper register wall.
  And func_00101CD0 byte-matches only with the SDK's read-then-overwrite spelling (parked under the
  honesty rule): accept it or not.

## How to start (toolkit pointers)
- Decomp gate: `tools/decomp/build.py build` (incremental: seconds after a unit change,
  ~2 min cold, `--force` rebuilds all), then `.venv/bin/python tools/verify_all.py` (~1 min;
  its match stage reads whatever is in build/obj).
- Original runtime: the debugging PCSX2 fork `pcsx2-agent` (`~/Developer/pcsx2-agent`, MCP
  server `pcsx2-agent`), driven by `tools/pcsx2_session.py` (`ForkSession`, hidden, exact
  one-frame steps, run lock `build/.pcsx2.lock`; start only your own, stop only your own).
  States: the new build's in `build/startup-reference/agent-states/` and beside each
  regenerated take (`build/guided_play_agent/`); the old base's
  (`build/startup-reference/fork-states/`, `manifest.json`) load only in the fork's
  old-base build. Read `docs/PCSX2_FORK.md` first, then the fork's `AGENTS.md`.
- Oracles: port `tools/test_*_reference.py` run original code over captured RAM; floats
  per port `tools/ee_float_model.py` and `docs/EE_FLOAT_MODEL.md`.
- Pipeline costs and agent token budgets: `docs/PIPELINE_PERF.md`.
- Port build: `make -j8 INC=1` in `../extermination-recomp` (per-object, incremental; the
  standard command in the port's CLAUDE.md and the orchestrator skill; the Makefile's
  default without `INC=1` is still the one-command build).
- Takes: the user records play on the original with `tools/record_original_play.py` (keep
  every take); port `tools/watch_takes.py` plays a chain of takes as one run from the title,
  comparing every tick (`--chapters / --from / --at` to start at a chapter; PCSX2_FORK.md "A
  person's play recorded on the original"); port `tools/guided_chain.py` plays the guided
  chains from their save cards.
- New worktrees: run the port's `tools/worktree_link.py` (links the ignored build/ inputs).
- Port roadmap docs: FIRST_LEVEL_AUDIT.md, SECOND_HALF_AREAS.md, SCENE_COORDINATOR_DESIGN.md,
  ORIGINAL_FRAME_ORDER.md, the *_LEVEL_ROUTE.md set (port `docs/`).
- Lanes own disjoint files; commit with `git commit -- <paths>` and a leak scan
  (`python3 tools/check_no_disassembly.py --staged`); never stage while another lane
  commits in the same repo.
- At session end: clean scratch, stop your emulator, update this file.
