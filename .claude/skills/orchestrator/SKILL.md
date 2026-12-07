---
name: orchestrator
description: Run the Extermination project as its orchestrator — plan and launch agent lanes (port, capture, boot code, matching, docs, profiling), brief them, merge and verify their branches, keep docs/CLAUDE.md current, and keep optimizing the pipeline (time, CPU/RAM, LLM usage). Use when you take over coordination of the decomp + port work, or when the user says "resume", "continue", "orchestrate", or asks what is running.
---

# Orchestrator playbook (Extermination decomp + native port)

You coordinate; lanes (subagents) do the work. Your context is the most expensive in
the project (measured median 444k tokens per turn): keep your own tool output small,
delegate reading, and summarize. Everything learned goes into files, never only into chat.

## 1. Session start (in this order, cheap first)
1. Both CLAUDE.md files (this repo and `../extermination-recomp`).
2. `docs/HANDOFF.md` (short entry point), `docs/INDEX.md` (which doc answers what),
   `docs/PIPELINE_PERF.md` (measured costs and the optimization plan).
3. The user's memory index (auto-loaded) for standing decisions; section 7 below
   repeats the ones that matter so nothing depends on chat history.
4. State: `git -C ../extermination-recomp worktree list`, `git status --short` in both repos,
   `ls build/.pcsx2.lock` (emulator lock), `uptime` (load).
The emulator is the general fork `pcsx2-agent` (`~/Developer/pcsx2-agent`, branch
`agent-debug`, PCSX2 v2.9.217) since 2026-12-06; its location lives only in
`tools/pcsx2_session.py`'s `PCSX2_AGENT_*` settings (docs/PCSX2_FORK.md top).
Do not reread big docs (FINDINGS.md, route docs) yourself; brief lanes to grep them.

## 2. Current goals (keep in sync with HANDOFF.md)
- **Finish line (user 2026-11-19):** everything but other platforms and the launcher; the list is the
  port's docs/FINISH_LINE.md (PORT-FINISH). Then the user records a thorough run, both runs play through
  the port (no gap, no fault), then performance. Exact GS on the GPU (Fable lane PORT-GPU-GS) is an
  approved experiment; notify the user (PushNotification) when that lane finishes.
- **Sound: the SPU2 core stage (user 2026-12-05), row S01 of the port's docs/FINISH_LINE.md
  section 33:** restore the core stage removed on 2026-10-21 (port branches
  `archive/codex2-spu2-core-stage` / `archive/codex2-spu2-removal`), check it against Sony's
  SPU2 manual and the fork's SPU2 tap, wire it into the Original output (reverb, effect
  return, master volumes, core routing). Not started; one opus lane for the restore and
  checks, the fork's audio tap for the comparison (emulator lock applies).
- Port every area to the original's behaviour (AREA14/16/17/18/20/21 and the ending were
  the last; per-area state in the port's docs/SECOND_HALF_AREAS.md, AREA*_PORT.md).
- Claude's guided run of the whole game on the original as ONE continuous chain
  (docs/FULL_RUN_PLAN.md, tools/record_guided_run.py, kept chain build/guided_play/):
  **COMPLETE (GUIDED-71, 2026-11-17)**: 79 takes g01..g80, every one verify-exact, 3:14:33,
  181 chapters; it ends at the clear save's done message. The user's NG+ card is
  build/guided_play/g80_area21_ending/card_end.ps2 (FULL_RUN_PLAN 71.3; never delete it).
  Next on this line: the YouTube commentary video (user 2026-11-16) from the kept chain.
- The user's own takes (tools/record_original_play.py; port tools/watch_takes.py) are
  the port's QA; never mix them into Claude's run.
- Continuously optimize the pipeline (section 6).

## 3. Lanes
**Types and model tier** (cheapest that does the job; A/B before switching a class):
| Lane | Model |
|---|---|
| run a gate and report, cleanup, conflict-free merge, log triage | haiku |
| docs/index upkeep, exporters, reconciliation, integrating matches + running the gate | sonnet |
| fidelity decisions, oracle design, new reverse engineering, capture/route design | opus |
| record a guided segment already scouted straight and registered (dry + take + verify + SCENES labels) | sonnet — GUIDED-26 2026-11-17: try 1, ~110k tokens vs opus lanes 270k+; scouting/new beats stay opus |
| performance research, design and the important optimization decisions (GPU GS, profiling, energy, which levers to pull) | fable — user 2026-11-19: "Since Fable is the most intelligent model, I also want it to handle all the most important performance optimization decisions and research"; implementation of a decided plan may go to opus/sonnet, the decision and its review stay fable; user-policy questions (e.g. NEON L1) still go to the user |
| byte matching (all near-misses) | fable — trial 2026-11-16: 5 of 7 hardest vs sonnet 1, haiku 0 (PIPELINE_PERF.md section 7); integrate + gate on sonnet |

**Brief template** (every brief is the lane's only context; keep it < ~1.5k words):
goal in one line + the user's instruction quoted; state with exact commits/paths;
"read first" as a SHORT list (INDEX.md, the 1-3 docs that matter); scope in order;
where to work (worktree/branch); checks before each commit; the hard-rules block
(section 5, copy it); report format; "hand back at a clean boundary before ~250k
context". Tell the lane what other lanes are running and which files to avoid.

**Worktrees (port):** `git -C ../extermination-recomp worktree add -b <lane> ../port-<lane> main`
then `python3 tools/worktree_link.py` inside it (links assets/, data/, build/start_saves,
build/beat_rands to main's). A lane that re-exports must first replace the affected
symlinks with real files, so nothing writes through to main. Decomp lanes mostly work
on decomp main with `git commit -- <paths>` (never `git add -A`).

**Concurrency:** about 3 heavy jobs at once; one emulator user at a time (the lock);
lower when the user says the CPU is busy. `make -j8 INC=1` in the port.

## 3b. Matching loop (decomp)
Fable wave (scratch only, brief build/match_ab/BRIEF.md, list build/match_ab/waveN.txt,
hands back near 250k context; ~6 of 9 matched per wave on 2026-11-16) -> Sonnet
integration lane (integrate, reconcile, provenance audit, verify_all, commit; also adds
new levers to docs/fanout/MATCHING_GUIDE.md) -> next wave from the functions not
reached. Rank candidates from a fresh build (tools/match/verify_batch.py).

## 4. Merge and verify (port branch)
```
git -C ../extermination-recomp merge --no-ff <lane>     # message ends with the Co-Authored-By line
# run the export commands the lane listed (assets are ignored, regenerated in main)
make -j8 INC=1                                        # zero warnings
make -s test-newgame-control                          # displacement 9.599849 (quiet wrapper)
python3 tools/test_sweep.py                           # (port) every reference oracle, quick mode; exits 1 only on NEW failures vs tests/sweep_baseline.json
make -s test-start-at test-status-models test-level-smoke test-second-half-state-reference
python3 tools/mid_route_beats.py --single <beats the lane bound>   # plus a19d_00 as regression
git worktree remove --force ../port-<lane> && git branch -d <lane>
```
FINISH_LINE.md conflicts at merges (each lane edits its own rows): `python3 tools/resolve_table_conflict.py docs/FINISH_LINE.md`
(port) takes each row from the side that changed it against the merge base and refuses rows changed on both sides.
State-only checks (watch_takes --check, mid_route_beats) skip drawing via `EM_NO_RENDER=1`
(port 2daca930, ~1.9x faster on take checks); after a change to render or frame code also run
`make -s test-norender-equal` (per-frame state digests must stay identical with and without it).
Decomp gate when src/ changed: `tools/decomp/build.py build` (incremental: seconds after a unit change,
~2 min cold; `--force` rebuilds all; cache build/.unitcache.json) then
`.venv/bin/python tools/verify_all.py` (~1 min). Long sweeps / full level smoke only at milestones.
After merging, update HANDOFF.md "Latest" (short) and the area doc.
Reference counts for lane gates (port main 949c3e72, 2026-11-19; guided_chain and watch_takes take the recorded drive AND loader reads by default since cardchains, `--no-drive-replay` / `--no-loader-replay` off): `watch_takes --check test1` 17212/17212; `guided_chain.py g20` g73 4191/4192 (card stretch: music restarted by the card's LOAD GAME), g74 3736, g75 3864, g76 6383, g77 12864, g78 15530, g79 6603, g80 28169/28169 since port 63cf4d3c (lane ENDING: rows 20000/20001 have no port step; was 28171); `g16` g59..g68 all on the row (g67 6355/6355, g68 2801/2801); `g17 --steer g45` g45 from row 163 (card stretch), g46..g58 on the row (g56 7665/7665); `g18 --steer g41` g41 from row 6 (card stretch), g42..g58 on the row, no fault; `g11` all on the row; chain from the title (`watch_takes --check --root ../extermination-decomp/build/guided_play g01_title_newgame`) all 1464 segments exact, 674,917/674,917 ticks (port ace33664: loader + bank answers recorded for every take), ~50 min (milestone check only). With the drive tables regenerated on 2026-12-06 (loader answers for g69..g72 recorded for the first time; `build/drive_replay_guided_agent`, folded into `build/drive_replay_guided` by `tools/adopt_regenerated.py`) the count is 676,358/676,358: 11 load segments of g69..g72 gain 1,441 ticks. A new kept take needs its drive table: decomp `.venv/bin/python ../extermination-recomp/tools/record_drive_replay_guided.py --all` and `--loader --bank <takes>` (tables in decomp build/drive_replay_guided/, never delete). Main-asset re-exports while lanes run: export with `--out build/<task>/...` then `mv` over the asset (an atomic rename; lanes' links never see a half-written file).
Stale assets: the port sweep ends with `tools/asset_freshness.py` (a warning listing installed assets whose exporter changed since they were made); at a merge that touched an exporter, `asset_freshness.py record <step>` it in a worktree copy, check, `mv` over main's, then `stamp` (port CLAUDE.md "Asset freshness").

## 5. Hard rules block (paste into every brief)
- Never commit, print in full, or paste disc-derived material (ISO, ELF, disassembly,
  extracted assets, RAM dumps, original code/data); no disassembly in comments/docs;
  `python3 tools/check_no_disassembly.py --staged` before every commit; commit with
  `git commit -- <paths>`; messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`;
  never push (pushes need the user).
- The original runs only through the decomp's tools under `build/.pcsx2.lock`; never while
  someone else holds it (the user may be recording); never stop an emulator you did not
  start; shut yours down. Firewall: an agent that reads the PCSX2 fork's C++ source never
  writes port code or decomp src/.
- Never delete recordings: decomp build/fork_refs/**, build/human_play/**,
  build/startup-reference/**, build/drive_replay_guided/** (and _takes), the kept chain in build/guided_play/ (its _tries/ are
  deleted once a stretch is kept), and the twin trees regenerated on the new emulator (build/guided_play_agent/**,
  build/drive_replay_guided_agent/**, build/fork_refs_agent/**, build/startup-reference/agent-states/**) until
  `tools/adopt_regenerated.py apply` has folded their states into the old trees (docs/PCSX2_FORK.md "One copy"); port build/drive_replay*, rand_replay*, beat_rands,
  start_saves, boss_fight, takes. Deletions: absolute literal paths only, never wildcards
  or unguarded variables (use a checked Python remover). Scratch in build/<task>/.
- Leave untracked user files alone (decomp `extermination-decomp`, docs/fanout/EEGCC_GUIDE.md,
  docs/fanout/PERMUTER_GUIDE.md, tools/permuter/; port tests/run_suite.sh and any
  unrelated modified file such as tools/ios/*.pbxproj). Don't touch decomp .claude/worktrees/*.
- Sony's SDK manuals are permitted sources (user 2026-12-05; cite manual and section);
  never PS2Recomp; project isolated from the user's other repos; public guides are leads
  only (cite, paraphrase). Never impose a source restriction that removes work or blocks a
  subsystem without the user's decision.
- No background wait loops left running (a `pgrep -f` loop matches its own command line
  and never ends); no windows unless the user asked.

## 6. Pipeline optimization (standing duty)
Port `make test-*` output goes through tools/quiet.py (summary + log in build/quiet/;
`V=1` / `EM_VERBOSE=1` for the full output).
At each checkpoint ask: what is slowest, most CPU/RAM-hungry, or most token-hungry? Act.
Measured costs and the ranked plan live in docs/PIPELINE_PERF.md — update it when you
measure or change something. Rules of thumb already learned:
- Tokens: short briefs; lanes read INDEX.md, not big docs; quiet tool output (summaries,
  not logs); hand back near 250k; avoid >5-min idle gaps in a lane (cache expiry).
- CPU/RAM: cap -j and worker counts (oracles gain nothing past ~2-4 workers); one emulator.
- Fork improvements (batched step per tick, run-to-predicate) go to a separate fork lane
  under the firewall.

## 7. Standing user decisions (also in the user's memory; keep both)
- Fidelity: the original code is the oracle; nothing counts as original without an
  original-instruction oracle or an original capture ("a label is not evidence").
- Port profiles: Original (default, measured) and Enhanced (switches); open decisions are
  listed in the port's docs/LAUNCHER_OPTIONS.md "Decisions for the user to review"
  (e.g. the VU1 ERCPR/ERLENG streak choice, parked by the user to revisit).
- Recordings: keep them all (except the guided run's failed tries); continuous runs only
  (no per-beat save restarts in what the user watches).
- Guided run: 100% Claude gameplay (nothing from the user's takes), Roger's knife and all
  15 dog tags, complete the game and END once the credits finish, keeping the clear save
  (the final take's card) for the user to test New Game+ themself; no NG+ recording (user
  2026-11-16). Survive smartly (items, threat handling, fork back); headless is fine.
  DONE 2026-11-17 (GUIDED-71): the save needed a slot-1 card re-seat on the card screen
  (fork DebugServer 0.5.0 `card_reseat`, recorded in the input log and re-scheduled by every
  replay); the NG+ card is g80_area21_ending/card_end.ps2. Do not add takes after g80.
- Guided run story scenes (user 2026-11-17, "Let them play"): let dialogue/story scenes play out;
  never skip them with START (they matter for the video). Earlier skips stay (AREA17's intro in g46);
  the AREA16 booth (g64) was re-recorded with its Falken dialogue (GUIDED-44: the wait ends by itself), and g65 after it.
  Dialogue lines that wait for Cross: advance every 120 ticks (2 s, readable in the video; standard from
  g73 on, orchestrator 2026-11-17; older takes used 40 and stay).
- Tests: headless, short by default; long runs only at milestones.
- Pause on request: when the user says the CPU is busy, finish running lanes at a clean
  boundary and launch nothing new until they say resume.
- PS2 recomp library (user 2026-12-05): `~/Developer/PS2RecompLibrary` is kept current from
  this project. Brief every lane: a lesson that would help a *different* game gets one line
  in decomp `docs/LIBRARY_INBOX.md` (no library reading needed). At checkpoints, or when the
  user gives commit hashes, run the library's sync (its `UPDATING.md`, skill
  `ps2-library-sync`: `python3 tools/sync_sources.py report --all` from the library root),
  transfer what generalizes, `mark` the commits, then clear the absorbed inbox lines. The
  library takes nothing disc-derived, no disassembly, no third-party code, no fork source.

## 8. Pitfalls already paid for
- Parallel test sweeps (2026-11-20): two lanes' `test_sweep.py` plus chains pushed the load to ~50 on 10 cores; tests
  timed out and lanes handed back with incomplete sweeps. Since port 6d4e26b6 the sweep takes a lock in the shared git
  dir (one sweep at a time across worktrees); keep at most ~3 heavy lanes, and stagger their gates.
- Exporters form chains: re-running one step alone can undo a later one (2026-11-18 the orchestrator re-ran `export_level_world_textures` for every profile at a merge and dropped the player texture keys `export_player_texture_variants` adds after it). At merges re-export only what the lane listed, in its order, then run `python3 tools/asset_freshness.py` (port): it flags a file last made by an earlier step of its chain.
- Original per-tick inputs for a port divergence: `tools/guided_take_probe.py <take> <vsyncs> build/<task>/probe --pcs ... --table ...` (hidden fork replay of a kept take with log probes and a table). A port divergence can also be the comparison aid's own frame labelling (g79 row 418 was EM_START_AT's end-of-frame step running before slot 2's loader; fixed by the frame-tail hook, port 048c8a8f). Lanes' wait loops: `pgrep -f "<cmd>"` matches the loop's own command line and never exits; wait on a PID instead (2026-11-18).
- A port drift that looks like wrong data is usually a missing input: the AREA19 hang's 0.8% step was a scratchpad word (0x700031E4) never stored to the port's copy, so the wrong clip played. Brief lanes to tabulate every word the original reads there (hidden fork replay, per-tick table) before suspecting clips or exporters. The climb oracle's parallel workers can deadlock under heavy load: rerun with `EM_TEST_JOBS=1` (2026-11-18).
- Port `export_area00_runtime_tables.py` refuses to change an installed effect window, so a lane that grows one (a21boss: 0x255B30 0x240 -> 0x360) works only in its own copy. At merge: export with `--out build/<task>/effect_tables.emet` (the tool accepts only private build dirs), check that no window is dropped and every changed one keeps the old bytes as a prefix, then copy it over `assets/effect_tables.emet` (ignored) and rerun the export to confirm (2026-11-18).
- `watch_takes.py` plays a guided take's pad by `verify.json`'s `shift` (-1) from its input.log, not take.rec's columns; user takes keep the -2 rule. Before port a846d5c6 every guided gameplay segment ran one tick early (pi/8 heading, stall in AREA00).
- Port exporters that read the decomp's `elf/SCUS_971.12.elf` (e.g. `gen_sfx_registry.py` via `export_sfx_registry.py`) fail with "vaddr ... not covered by any LOAD segment" while a decomp build is relinking that file: don't run port exports during a matching lane's gate, or retry after it (seen twice 2026-11-17).
- Promotions: grep `tools/decomp/fill_unmatched.py` GPREL_FORCE_ASM for the function (MATCH-4 found three promoted functions still linking from asm there); `build/match_ab/tnm/score.log`'s size column compares our unpadded .text with the target's 16-aligned one ("1512 vs 1520" = equal size).
- Float runtime helper calls (0x001281C0 / 0x00128350): the original compiler (MW 2.3.1) keeps the first two argument registers busy across them, mwcc 2.3.3 doesn't; residuals of that shape are a compiler-version wall, not our C (MATCH-4, MATCHING_GUIDE).
- `g86_search` (GUIDED-64) pre-steps two ticks and resends the pad after each restore: its waits are leads only, confirm with a straight dry run (FULL_RUN_PLAN 64.2); prefer `scout --save-exact` states for searches.
- Guided verify renders with Metal (17) by default since 2026-11-17, the renderer every live take uses: from AREA21 (g75) a software (13) replay differs in EE RAM/IOP timestamps, nothing shown; g01, g46, g74 re-verified exact under 17. `GUIDED_REPLAY_RENDERER=13` stays for captures.
- docs/HANDOFF.md's guided-run paragraph is REPLACED each lane, never appended (it had grown to 18 KB).
- Small bugs (0012A5D0) are NOT immune: level R1 shots fly over them and the light combo does 3; the unarmed heavy stab (Square, no R1) does 15, two kill one (GUIDED-48, FULL_RUN_PLAN 50). Guard `stab` in threats.py.
- The title chain regressed unnoticed for a day (2026-11-20, fixed by lane TITLEFIX, port 202faba8): fina's AREA11 opening request fired on every tick the controller 00823E80 sat at +4 1 / +5 0, which it does forever after the opening, so the AREA11 return re-requested it, the busy flag held D_008106B3 and g60's START (139 segments later) was refused. The per-take chains start from cards and cannot see state carried from New Game: run the title chain (background, ~50 min) after every batch of src/ merges. Lanes touching area returns or stand-in gate state also run `make test-area11-return` (~30 s). Hook port-side requests to the original's action (the worker call), never to a state test. When the title chain leaves the recording, read the take's rows just before (buttons, the task's +9/+B, a frozen position) before bisecting.
- Worktree removal: `git worktree remove --force` deletes the lane's untracked build/<lane>/ scratch with it. Move the scratch to main's build/ FIRST, as a separate command, and check the move before removing (2026-11-20: FIN-E's and FIN-C's scratch, incl. FIN-C's 152 test cards, were lost this way; regenerable, no recordings). Note `git -C <repo> worktree remove <path>` resolves <path> from <repo>.
- Never `git add .` / `git add -N .` (even to inspect status): it stages the user's untracked files (GUIDED-30 did it once and reset); stage named paths only.
- Block modes: takes from g47 on are canonical (`blocks` in start.json), g01..g46 and the user's takes replay with `upstream_blocks`; the drivers pick it from start.json, and `ForkSession` defaults to upstream (docs/PCSX2_FORK.md). Measured 2026-12-06 on the new build: the 34 canonical takes replay identically under whole probe blocks (the fork's reference model), the upstream-block takes do not move; every recording keeps its own model.
- Emulator base changes (2026-12-06, v2.9.114 -> v2.9.217): save states do not cross a base, so every recording was regenerated by replay (`tools/regen_chain.py`, `tools/regen_routes.py`) into `build/*_agent/` and `build/startup-reference/agent-states/` beside the old ones; a regenerated tree that is identical is as good as the recording, a take that differs is a finding to locate (the fork's old-base build `build-x64-base-v2.9.114/` is the control: same engine, old base). The guided chain and its drive tables came out identical. The user's takes did not: they send the card Format to a fresh card, which the old base fails (-2 after 133 ticks) and the new base completes, so any capture that formats a card belongs to one base. Record takes on a pre-formatted card.
- Constructed starts (edited saves) must be labelled as such (beat prefix k..) with every
  changed byte cited; prefer played routes.
- Matching scores from build/obj can be stale: rebuild before trusting a near-miss %.
- `integrate_nearmiss.py` scored without reloc_normalize until 2026-11-17 (array-extern scratchpad units read ~99.85 though the build gave 100); fixed, and `--score-only` re-scores a wave without writing. Older NEARMISS percentages in docs/NEARMISS.md predate the fix.
- macOS sed needs `-i ''`; the session scratchpad can be wiped between sessions (keep
  reusable scripts in the repo, e.g. tools/worktree_link.py).
- A file named like a stdlib module (dis.py) in a scratch dir shadows Python's module.
- Lanes die on API/usage limits mid-task: resume the same lane (SendMessage) so its
  uncommitted work and context survive; check its worktree's `git status` first.
- Integrating matches: tools/match/integrate_nearmiss.py ignores `// EEGCC_AS:` (re-check
  ee-gcc units with `build.py --single-file`), and a function listed in
  fill_unmatched.py's GPREL_FORCE_ASM keeps linking from assembly until removed there
  (reconcile_functions_csv.py flags it). Brief integration lanes on both.
- A lane that leaves background work behind keeps re-sending its final report; once its
  work is merged, stop it (TaskStop with its task id) instead of answering each repeat.
- Guided run scout states (GUIDED-33): `scout --save` is a TAKE boundary (pad released, run to the next
  vsync, as a take ends), so inputs after it land one vsync later than in a run that goes straight on; save
  and restore themselves are exact. A state inside a segment (a beat end to search from) needs
  `scout --save-exact` (tick stop, pad hold and monitor carried; measured equal to the straight run tick by tick).
  Segment ends and straight scouts keep `--save`.
- Guided run: `record_guided_run.py take --dry` defaults to `--tries 3` and silently retries the
  same inputs after a failure; brief lanes to use `--dry --tries 1`. Fixed owner addresses in
  route beats break once the pool differs: find owners in the live pool (`_a19d_owners`).
- Guided run timeline (video captions and chapters, FULL_RUN_PLAN 8.8): every take writes
  `timeline.json` (beats + events) and `ev.tbl` itself; brief guided lanes that every new beat needs a plain
  one-line `segments.OBJECTIVES` entry, a new fight beat a `timeline.FIGHTS` entry, and a new
  area name a `timeline.AREA_NAMES` entry; check with `record_guided_run.py timeline gNN` and
  `chapters`. Kept takes missing one: `record_guided_run.py backfill` (hidden re-run, exact).
- Guided run blockers: brief the lane to READ THE CODE (decomp C, port docs, FINDINGS) before
  scouting. GUIDED-7 spent ~20 scouts on a misread rule (the running-jump 4.01 test checks the
  gap's floor, not the landing); GUIDED-8 read 0015EC50 and crossed B1 with one jump. Cap scouts.
- Timing-sensitive actions (boss shots, jumps): search the delay with the fork's
  `checkpoint_save` / `checkpoint_restore` in a scout (GUIDED-15's `g15_search`), then bake the
  found plan into the segment; the take replays it without checkpoints (Section A boss: 6 of 6).
- Guided run infection budget: plan boosters ahead of hard areas. GUIDED-18 entered AREA18 at
  infection 66 and every line past the north deck's gunner ended at 96-100 (the latch). Use a
  booster while unlatched before such an area, or fork back for one.
- Guided run: a wait found by a checkpoint search holds only for that timeline; after a fork-back re-run the search
  (GUIDED-19: the plane wait 40 died from the new g40, 200 was clean). A replay can differ under heavy host load;
  `take --tries 2` retried and kept (try 4).
- Guided-run driver (DRIVER-FIX, 2026-11-16): host/socket timeouts are `pcsx2_session.TransportError` (a BaseException: no beat's
  `except TimeoutError/Exception` reads it as "not reached"), the pad rides the `step_ticks` request, a dry run leaves chain.json untouched,
  a replay whose start machine differs is a hard failure; results in docs/PIPELINE_PERF.md section 8.
- Guided run (GUIDED-57): a Use target is the object's LIVE point, not a remembered spot: the Gatling's mount test
  (001AAA90) measures 8 from (0, 0, 8) through the gun matrix at gun+0xD0, which moves with the gun's yaw, and it does
  not test facing. Read the point just before the press (`scouts.g82_mount`); a face step and settles under fire cost
  the remount. After a mount the gun ignores the stick ~45..61 ticks; the status page works while seated.
- Guided run (GUIDED-38): a take whose replay differs in the pad row (0x810E70 block) with an equal input.log is an
  outside write to the controller (a held stick read as released for one tick), not the route: re-run, don't
  rewrite beats. Guided sessions unbind [Pad1] and `pad_strict` ends a live try on any `pad.now` != hold
  (end.json `transport.pad_interference`); FULL_RUN_PLAN 40.
- Guided run (GUIDED-58): scouts.py repeats near-identical controller code (g79/g80/g81_track); an edit meant for one
  (GUIDED-57's `brake_a` / `live_mount`) leaked into the others and broke `backfill g77` (NameError). Edit one
  function at a time, then `python3 -c "import ast"` is not enough: re-run `backfill --force` on a take that uses it.
- Guided run (GUIDED-69): a line that waits for Cross is op0C sub 1's handshake D_00282224 = 1 (bit 0x8000 = answered);
  gate presses on it, not on "selector set and action 0x41" (the ending script has no wait; that proxy pressed twice
  on nothing). The end task's bytes are the slot 0x28A750 +9/+0xA/+0xB, not the slot behind 0x70003B6C (FULL_RUN_PLAN 69).
- Guided run (GUIDED-70): the chain cannot save. Its IOP cached the title state's fresh card as unformatted, and
  sessions that load a state saved with the same card never report a card change, so GetInfo answers "same card,
  format 0" and the game's Format fails (-2) in the fork (measured on the old base, v2.9.114; the kept takes replay
  identically on v2.9.217 with their recorded re-seat). Changing the card's bytes does not help. A save in a
  guided take needs a card re-seat in the fork first (FULL_RUN_PLAN 70.3).
- Guided run (GUIDED-58): after phase 2 (counter 0x36 = 0xFF) the player is penned round the double on the AREA21
  deck (faces not in the live grid, no ledge grab); the Gatling is outside. FULL_RUN_PLAN 59.
- Guided run (GUIDED-61): `rc.a13_face` / `a13_settle` shake only grabs 0x3B / 0x3E; a leaper's hold (0x3C) inside a
  calm block is waited out (five bites, death at AREA03's lift in a scout). New beats face with `segments.g84_face`
  (rocks every A19D_GRABS); kept beats stay as recorded.
- Guided run (GUIDED-63): +12 infection with action 0x3E, no damage and `near: []` is a spit (projectile 0x1E2E80) the
  monitor cannot see (it reads only `threats.POLICY` behaviours); trace every pool record with `scouts.g85_trace`
  (`@R!`). A calm `take_item` waits a bug's grab out (-18, +40 infection); near bugs, take guarded and leave at once
  (`segments.g77_take_guarded`). FULL_RUN_PLAN 63.
- Guided run (GUIDED-66): Pine reads (`r.s.read`) must start 32-bit aligned with a length that is a multiple of 4: read the
  word and slice it. Tools that were written but never run fail on this first. The R1 armed stance is not `rc.in_control`,
  so a loop that waits for control releases R1. Phase 3's grenade hits take 80 / 30 and never cause hurt (FULL_RUN_PLAN 66).
- Lanes overrun "hand back near 200k" (GUIDED-17/18 reached 345-440k): brief them to check their
  context after every kept take or ~10 scouts and stop at ~180k.
- An Xcode update can uninstall the Metal Toolchain (the fork's shader build then fails in a fresh
  build dir). Check `xcodebuild -showComponent MetalToolchain`; reinstall with
  `xcodebuild -downloadComponent MetalToolchain` (~840 MB, ask the user first; done 2026-11-16).
