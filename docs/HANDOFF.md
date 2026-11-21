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
3. **Finish line (user 2026-11-19):** "take this project to the finish line (besides other
   platforms and the launcher)". Then the user records a thorough run, both runs (theirs and
   the guided run) play through the port with nothing missing and no fault, and only then
   performance work. The remaining-work list is the port's `docs/FINISH_LINE.md` (lane
   PORT-FINISH). Lanes started 2026-11-19: PORT-FINISH, PORT-BUGS (known faults),
   PORT-GPU-GS (Fable: an exact GS model on the GPU as an experiment/demo, pixel-identical,
   behind an off-by-default switch; port `docs/GS_GPU_DESIGN.md`).
   The finish line also includes a fresh disc rebuild from source (`python -m tools.repack
   build-disc --require-original`, docs/REPACK.md "One-command build from source"; last proven
   SHA-256-equal 2026-10-08): the user's target is building the whole project back into an ISO
   identical to the original (user 2026-11-19). Port-only optimizations (SIMD, GPU GS) never
   touch the decomp, so they cannot affect it.
   Progress 2026-11-20: GPU GS demo merged (port 213fe171, `EM_GS_GPU=1`, off by default):
   82/82 frames byte-identical to the CPU model, test1 exact with it on, CPU time per frame
   5-7x lower, GPU busy 7.5-8.8 ms, wall 13-17 ms (slower than 6 CPU workers on the M1 Pro);
   energy not measured (gate open; port docs/GS_GPU_DESIGN.md section 18; frame dumps in
   port build/gpugs/, needed by `make test-gs-gpu`). FIN-B merged (port 00709bf3: no faults;
   infection drain/death, blasts, kill plane proven by constructed captures in decomp
   build/fork_refs/finb/). Port 6d4e26b6: one test sweep at a time across worktrees.
   FIN-A + FIN-A2 merged (port 7974030f): fixes for the slide death after a load and the New Game+
   clear-save load; death, game over, LOAD GAME, options Load/Quit and NG+ equal to original captures
   (decomp build/fork_refs/fina2/); open: C03 terminal saves, a one-frame-early player-active flag
   after LOAD GAME. FIN-B2 merged (port a4b84574): heal no longer re-sets the infected flag.
   FIN-D merged (port 87ec6317): no faults; creature grabs kinds 2/3/4 equal to played captures
   (decomp build/fork_refs/find/); rare boss/enemy states not reached headless (need the user's
   run or played captures). FIN-A3 merged (port 98e7efb6): saving at all 12 terminals passes;
   K2 card files byte-identical to the original's (build/fork_refs/fina3/); the +0/+4 one-frame
   difference fixed (set at 0015C420 like the original). FIN-F merged (port 138f2123): scene
   skips clean on all cards. PORT-BUGS + FIN-H merged (port d2366e50, decomp 1b399475; gate on
   merged main: test1 17212/17212, g20/g16/g18 at reference, sweep 404/404, 0 stale): AREA16
   water chain drawn as a pass (picture-on fault), replays with [Pad1] unbound, the fountain
   emitter 001C1500/001C1570 translated + oracle-proved (capture K12 open), AREA13 empty
   contact 0x828F30; game_census no longer counts shims/bare tokens/unbuilt files (new census
   in build/census_all; old kept as build/census_all_pre_finh). The 201 real start cards: no
   fail-stop. Merged later 2026-11-20 (port 7df1fb6f): FIN-E (door sweep of 176 destinations;
   001F6E80 fixed; 78 rooms unproven = K13; ending handoff 66 frames short = L13), FIN-C (AREA11
   radar/DELTA, AREA11 grenade round, lock marks), FLYER (001399F0 is the flyer's dodge; two
   played captures equal), SLOTS (no reachable unfilled slot; tools/unfilled_slots.py), MISSILE
   (0018B3E0 translated, oracle, two played captures bit-equal). Census list (B) empty (port
   489903b1), but a constant-only "bound" can still hide a gap (the missile read as ported).
   Chains drawn (EM_PICTURE_DUMP=1): g11, g16, g18, g20 on the row; g17's card stretch g45 is
   667/1819 drawn and not. Then merged (port 42e28622): GSSTRIP (C12: a barrier inside a GS
   span breaks it as a chain, pixel-proven), AIMVIEW (L16/L17 were capture-timing artefacts),
   FIN-G (R04/R06/R07 unreachable), PAGEWALK (L15: AREA17 haze drawn as a pass; headless
   fail-stops exit; drawn sweep of 201 cards + arsenal cards clean), ENDING (L13: labels + module
   0x37's reads, now in the drive table; g80 reference 28169/28169; R13 unreachable), CREATURES
   (flyer death equal 8999 ticks; D_0081050C is the player's gait, decomp 08fd50c5; K17-K19).
   Gate on main (dfc976e1): test1 exact, g20/g16/g18 at reference, sweep 406/406.
   TITLEFIX merged (port 202faba8): the title chain regression was fina's AREA11 opening request
   firing on every return visit (it held START off until g60); the request now hooks the script
   start worker; stale-opening fail-stop + `make test-area11-return`. Title chain exact again
   (1464/1464, 674,917 ticks). CREATURES2, BOSSES, HEAVY merged (port 2026-11-20): the large
   creature's grab/throw/state 9 (throw root fix), Section A states 1/2, Roger's beam/state 3/lunge,
   Origin's second form state 2, the Gatling overheat: all played and equal; 0012F980 unreachable
   (CURIOSITIES 53). ISO rebuilt from source 2026-11-20: SHA-256 equal to the original (decomp
   a7b4b5b3; two repack tool fixes). Left for the user's run: captures K4, K5, K12, K13, K15..K20,
   K23 (FINISH_LINE section 7); sound/GS residuals (L09/L10) after the runs.

## Current state (2026-11-17)
The user asked (2026-11-02) to port every remaining area and to record Claude's own guided run
of the whole game on the original as one continuous chain (docs/FULL_RUN_PLAN.md;
tools/record_guided_run.py; kept chain build/guided_play/; headless; nothing from the user's
takes; story scenes play out, never START; the run ends once the clear save is written after
the credits). Done in the port: the six areas' static exports, overlay state and shared boot
code; AREA00 sub 2; AREA14 (port 382282c5); 2026-11-17 the overlay owners of AREA16, 17, 18, 20 and 21
(port merges e4d97c25, b494313e, 2f33a892, 02210b96; oracle tests test-areaNN-overlay-reference), and
continuous guided-run playback in the port (`tools/guided_chain.py`, port main 0a295759, 2026-11-18): chain g18 (card g41) AREA14 -> AREA18 -> AREA14 twice, g42..g48 on the row (g48 fault-stops at the AREA11 entry-3 load, 450A20DC); chain g17 (card g45) g46..g58 on the row but one disc-timing frame in g56; chain g16 (card g59) g59..g66, g67 3 frames off, g68 diverges; chain g20 (card g73) AREA20 live, g73..g75 on the row to g76 and into g77 (far light, grid background, Use classifier ported). The guided chain from the title (`watch_takes.py --check --root ../Extermination/build/guided_play g01_title_newgame`, recorded drive replay on by default as a comparison aid, `--no-drive-replay` off; tables in build/drive_replay_guided/ from port `tools/record_drive_replay_guided.py --all`, never delete) plays the WHOLE run exact since port 07c15609 (2026-11-18): all 1464 segments g01..g80, 654,303 of 654,303 ticks, no fault, ~50 min (AREA11's static bank bound where the load put it; main-loop step K 001D7410's count clear). Step K's GS Z read-back is modelled from the GS frame model since port 34416d10 (the AREA21 far-light flare decided on the original's frames: g75 all 1251 transfers equal; original records decomp build/fork_refs/far_light_readback/, software renderer 13 is the reference, never Metal); save-card chains since port 949c3e72 (recorded drive + loader reads by default, chains started in the recording's field bank): g16 all on the row, g18 g42..g58 no fault, g17 g46..g58, g11 all, g20 g74..g80; only each card's first take differs (the card's LOAD GAME restarts music / AREA14 effect timers that the continuous take carried; a comparison-start artefact, not area code). Title chain 674,917/674,917 since port ace33664 (all takes' loader + bank answers recorded). Area loads' sound-bank SIF DMA / IOP-ack answers replayed from recordings since port 7349be0d (`--bank`; g73's AREA20 load 348 frames as the original's; g20 no bank flips; comparison only), recorded for every guided take g01..g80 since port ace33664 (loader + bank tables; title chain with them all exact on 1464 segments, 674,917/674,917 ticks; the per-load frame count against the original is still open: watch_takes writes no trace, use guided_chain's), (g77's flare decisions all equal since port 905e0e95: AREA21's sea grid list +0x1E8 was built but never drawn; now drawn in the GS frame, its colour not yet compared with a capture, the GPU renderer still skips it; since port 3d463013 the weather node +0x2520 (AREA15 sub 0, AREA18, AREA21 entries 1/3/5: built, never drawn) is drawn after it in the chain-page call, the main list's 8 links all drawn, port docs/DRAW_LIST_AUDIT.md). Second-half pictures compared with the original's GS fields since port 5fc2ea0f (lane gspics; port `EM_GS_DUMP_AT` via `guided_chain.py / watch_takes.py --gs-dump TAKE:ROW`, original fields by `tools/capture_gs_original.py` on the fork's software renderer, `tools/compare_gs_frame.py`, test_gs_second_half_reference; captures in decomp build/gspics/orig, kept): AREA21 sea colour verified (g77 max diff 1-3), AREA21 snow fixed (001E67C0's reversed rows for area 0x1500) and within 1, AREA18 weather within 2 from g42 row 2600, the 2D gauge/Gatling sight/letterbox/glyphs exact; since port a50fbce5 (lane gspics2): AREA18 hair fixed (an area load resends the costume texture packet at frame state 0 after 001B07C0 sets the new costume, 0015C1F0), g73 alpha fixed (walk shadows drawn at their call's place among the units, not after them), AREA15 sub 0 (g12/g13, 5 points) and g79 sights verified within 4; full reference test EM_TEST_FULL=1 13 points ~17 min; title chain still 674,917/674,917; open: 17 px g73:3500, a patch at g42:1500 (max 55), g73:2700 shadow edge 18 px, AREA18 GS pages 0x1CC..0x1E3 zero in the port (unsampled), the radar in no kept take) Second-half SOUND against the original since port 86f097a4 (lane sndpics; port docs/SOUND_SECOND_HALF.md): boundary = the EE sound state + each field's RPC 0x64 exchange tick by tick (port `EM_SOUND_DUMP_AT` via `--snd-dump TAKE:R0-R1`, original `tools/capture_sound_original.py`, `tools/compare_sound_ticks.py`, test_sound_second_half_reference; captures decomp build/sndpics/orig, kept); fixed: the distance listener is the player record's +0xB0 (was the pose hip: every step a few % quiet/off-centre, first level too), a just-loaded bank re-sends its voices' volumes (00116DB8), every positional gain through the exact 001FBF50 (em_sfx_request_words); AREA11/15/14/20 arrival exchanges equal; since port 8f13bcdd (lane sfxphase): ONE IOP driver timer for the SFX and the stream commands (SNDN2DRV.IRX's single driver thread, one hard timer; a port inconsistency, fixed by default in every profile: the SFX side ticks on the stream backend's grid); the fork's own driver tick is 127.998 half-lines, so its phase against the field drifts a whole period every ~14,500 fields (emulator timing, not the game): comparison-only `EM_IOP_TICK_ALIGN` (port tools/iop_tick_align.py, `--iop-align`; off by default, never a launcher option), original wake/RPC/vsync tables `capture_sound_original.py --iop-ticks` in decomp build/sndpics/orig/<take>/iop_r* (kept); test_area11_sfx_runtime fixed (stale test seams) and in the sweep; gate after the merge: test1, g20, g18, g16 on the row, sweep 404/404, title chain all 1464 segments exact. Open (port docs/SOUND_SECOND_HALF.md 5.x): AREA18 0x7E6 reset late + two voices of the key-on at 420286 refused, and AREA17 0x411 on track 0, are NOT the tick phase (unchanged at -48..+48 half-lines): measure on the fork when a non-looping sample's end frees its voice (5.8); music refill read phase (5.2, same timer, not settled); 5.7 `EM_SOUND_DUMP` runs fault with a GIF packet fault at 006673BC near g60 row ~1584 (without the dump g16 is on the row), blocking the AREA16 / AREA21 / credits sound windows; stale D_00281F30 slot 1 (5.3); bank handle 0 vs 0xFFFF harmless on the route (5.4)., 8 recorded drive reads in g03 (two stream lanes in the other order) go untaken; no tick differs. Chain g20 is on the row through g77, g78 and g79 (all three AREA21 boss phases, all 24 of g79's hits) since port 1010e4c4 and reaches g80, stopping at row 331 (0015C750's pool-record store; lane a21ending3). From card g80 (chain g21) the ending plays to the title since port fdfa724c: credits, both pictures, the clear save (card files equal the original's but the frame counter, a card-start aid artefact). Port main still needs `export_module_loader.py` (module 0x37) once the frontier check finishes. Watch from a chapter: port `watch_takes.py --chapters / --from / --at` (fast-forward ~164 ticks/s). g80 (ending) from card g80 (chain g21) reaches row 407 with 001AD740 ported (lanes a21g79, a21ending2). First-level smoke passes on main. Pipeline: docs/PIPELINE_PERF.md; the orchestrator
playbook is `.claude/skills/orchestrator/SKILL.md`.

Guided run (GUIDED-71): **COMPLETE.** 79 takes g01..g80_area21_ending, every one verify-exact (g80 canonical
blocks, DebugServer 0.5.0), 3:14:33 at 59.94 Hz, 181 chapters (`record_guided_run.py chapters`). It ends at the clear
save's done message after the credits (no NG+ recording, user 2026-11-16).
- **The save** (FULL_RUN_PLAN 70 / 71): the chain's card check answered "same card, unformatted" because upstream's
  card change test misses an unwritten card across state loads. g80 re-seats the slot-1 card on the card screen
  (fork `card_reseat`, docs/PCSX2_FORK.md), then port 1, slot 0, Left = Yes, Cross; the input log marks the re-seat
  and every replay re-schedules it (`record_original_play.schedule_card_events`).
- **The user's NG+ card:** `build/guided_play/g80_area21_ending/card_end.ps2` (Mcd001.ps2 format; EX_DATA.00 clear
  counter 1, the knife and all-tags bonuses). The user copies it into their own PCSX2 memcards folder or points slot 1
  at a copy (FULL_RUN_PLAN 71.3). Never delete it; never touch the user's PCSX2 folders.
- **Next:** the YouTube commentary video from the kept chain (user 2026-11-16). The 2-minute sample clip is on its second look (lane VIDEO-LOOK, the user's layout of 2026-11-20: the picture fills the height of a 2560x1440 canvas, the captions sit in the two side bars in the game's own font and menu art, read from the port's assets at render time; g09, chain 0:35:43..0:37:43: `build/youtube_video/clip_g09_storage_boss.mkv`, FFV1 + PCM, 2.35 GB, stills in `build/youtube_video/stills/`); its exact native archive (`fields.py pack`, 383 MB) is `build/youtube_video/native/`. Tools in `tools/youtube_video/`; layout, measured sizes and the full video's costs in FULL_RUN_PLAN 8.9. The full video waits for the user's verdict on the clip. The old g78 in
  `_tries/g78_area21_phase2/abandoned` stays (recordings are never deleted).
This paragraph keeps only the current position, so REPLACE it, never append.
Whole-game census (2026-11-18, port docs/WHOLE_GAME_CENSUS.md + WHOLE_GAME_LEDGER.md, decomp tools/game_census.py; 81 recordings replayed exact), port 54b65d7a: P 2486, C 549, D 366, A 0, B 0 -- every reachable original function is ported, replaced on purpose, or proven unreachable. Since the census: title OPTIONS + its background, all three attract demos 3600/3600, the five weapon sights (oracle + zoom-scope packets exact) and the whole slot-1 2D layer (sights, Gatling gauge, text, area title, letterbox, fade) drawn in the exact GS field since port 51b88ae2 (fb2 alpha equal at the camera-exact points; open fail-stops 001DD170 lock reticle, 0022E7F0/0022E630), flamethrower burst, AREA00 boss cutscene exact (arena camera 00194DB0 next, lane a00arena); port logic ~20% faster. Test health: `python3 tools/test_sweep.py` (393 oracles, baseline tests/sweep_baseline.json); 396/396 PASS with an empty baseline; asset freshness audit running (AREA15 background never loaded: lane assetfresh); segments 454, 940 and g56 exact with the recorded drive replay (port ab9e80ca).
Watch it: `record_guided_run.py show gNN --through` (gNN to the end in one window; `--at H:MM:SS` from a `chapters` time; FULL_RUN_PLAN 8.7 "Watching the run").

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
- Open bugs (lane PORT-BUGS, 2026-11-19, port branch `bugs`, decomp branch `bugs`): the AREA13
  east-room VU1 fault (never reproduced; seen 2026-10-31, before EM_NO_RENDER existed, so in a
  run that drew the picture). Closed: a round on water in AREA11 is unreachable (port
  `tools/water_surface_census.py`: every 0x5B surface lies in AREA00/01/04/06/19, whose inits set
  D_00275C20, or AREA16/21, which 001E8B90 skips); the replay's one-tick key release was the
  host input layer clearing [Pad1]'s keyboard binds (GUIDED-38): record_original_play's replays
  and the port's capture_*_original.py now run with [Pad1] unbound; the EM_SOUND_DUMP fault in
  AREA16 was a picture-path fault (a "DUMP" variable refuses EM_NO_RENDER): the AREA16 water
  chain's render-to-texture environment, now drawn as a pass (port bf3c14a8; the water picture
  not yet compared with a capture). Comparison runs use EM_NO_RENDER, so they cannot see
  picture-path faults: run each chain once with drawing on (any EM_ variable naming DUMP, e.g.
  `guided_chain.py ... --set EM_PICTURE_DUMP=1`); g16 does so on the row, the others not yet.
  Open from the lane's list: the Enhanced (GPU) renderer still skips AREA21's +0x1E8 / +0x2520
  lists and now the AREA16 water pass.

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
