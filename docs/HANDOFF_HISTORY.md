# HANDOFF history (moved out of HANDOFF.md, 2026-11-16)

Older status sections, the 2026-10-02..11-02 session logs and the verification-toolkit details that used to be in HANDOFF.md. HANDOFF.md now holds only the current entry point. The byte-matching reference (compiler, build loop, NEARMISS, idioms) moved to fanout/MATCHING_REFERENCE.md. Content below is unedited; counts may be stale.

**Current as of 2026-10-27 (Claude: matching wave, one subagent per NEARMISS function: 134 byte-matched in eleven batches, MATCHING_GUIDE "Matching wave 2026-10-27", gate below; decomp2 lane round 4, call arities on the first-level set: func_0020E460 byte-matched through a TU-static callee with a jump table (tu_static.py extended), anim_matrix_dispatch / func_0016C6A0 / func_00195130 bodies corrected, gate below; decomp2 lane round 3, argument registers compared per call on the first-level NEARMISS set: 8 byte-matched including the camera-aim actions and the sight switch func_001999C0, three wrong bodies corrected, gate below; decomp2 lane round 1, callee prototypes fixed from the original: func_00214020 and func_001E7570 byte-matched, func_002044F0's body corrected, gate below; decomp lane round 8, declaration reconciliation and call-argument fixes: 5 byte-matched, 3 NEARMISS bodies corrected, gate below; round 7: same-TU static callees via `// TU_STATIC:`, 5 byte-matched; round 6: idiom-32 swept per address on the on-route NEARMISS set, 10 byte-matched; round 5: call-site checks, 3 byte-matched, 16 NEARMISS improved; round 4: 12 DMA-list functions byte-matched; the cut-content and character census branch and the func_001BA8E0 / func_001BA580 matches reviewed and merged; 2026-10-19: Codex's `levels` branch reviewed and merged into port main 789b4b4, and the levels 2-4 state toward the drawbridge, below; earlier: the lossless comparison master demo_level_1019 and the comparison-only IOP tick phase, below; the Discord video re-run demo_level_1018; the timing follow-ups of demo_level_1017; the Discord comparison video demo_level_1017 on port main f8616f9; earlier: the frame-timing findings and the port's fixes, the comparison video's field phase, the PCSX2 fork migration, census 1.69).** This is the short cross-repo entry point.
Below the "MATCHING-WORKFLOW REFERENCE" line is the older byte-matching reference
(compiler, build loop, NEARMISS, idioms, next matching tasks).

Working directory: `/Users/abe/Developer/Extermination/extermination-decomp` (port:
`../extermination-recomp`). **Never** the iCloud copy at `~/Documents/Extermination` —
that is a different, stale tree.

## Moved from HANDOFF.md on 2026-12-05 (doc audit): state as written 2026-11-17..2026-11-20

HANDOFF.md had grown to 21.9 KB with one 6,852-character line, against its own rule
("keeps only the current position, so REPLACE it, never append"). The text below was moved
here unedited; HANDOFF.md keeps a short summary of it. Two parts: the progress log that sat
under "Goal and rules" item 3 (dated 2026-11-20), then the section headed "Current state
(2026-11-17)" (its facts run to 2026-11-20) with its "Standing facts" list.

### Progress log under "Goal and rules" item 3 (2026-11-20)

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

### "Current state (2026-11-17)" and "Standing facts" as they stood

The user asked (2026-11-02) to port every remaining area and to record Claude's own guided run
of the whole game on the original as one continuous chain (docs/FULL_RUN_PLAN.md;
tools/record_guided_run.py; kept chain build/guided_play/; headless; nothing from the user's
takes; story scenes play out, never START; the run ends once the clear save is written after
the credits). Done in the port: the six areas' static exports, overlay state and shared boot
code; AREA00 sub 2; AREA14 (port 382282c5); 2026-11-17 the overlay owners of AREA16, 17, 18, 20 and 21
(port merges e4d97c25, b494313e, 2f33a892, 02210b96; oracle tests test-areaNN-overlay-reference), and
continuous guided-run playback in the port (`tools/guided_chain.py`, port main 0a295759, 2026-11-18): chain g18 (card g41) AREA14 -> AREA18 -> AREA14 twice, g42..g48 on the row (g48 fault-stops at the AREA11 entry-3 load, 450A20DC); chain g17 (card g45) g46..g58 on the row but one disc-timing frame in g56; chain g16 (card g59) g59..g66, g67 3 frames off, g68 diverges; chain g20 (card g73) AREA20 live, g73..g75 on the row to g76 and into g77 (far light, grid background, Use classifier ported). The guided chain from the title (`watch_takes.py --check --root ../extermination-decomp/build/guided_play g01_title_newgame`, recorded drive replay on by default as a comparison aid, `--no-drive-replay` off; tables in build/drive_replay_guided/ from port `tools/record_drive_replay_guided.py --all`, never delete) plays the WHOLE run exact since port 07c15609 (2026-11-18): all 1464 segments g01..g80, 654,303 of 654,303 ticks, no fault, ~50 min (AREA11's static bank bound where the load put it; main-loop step K 001D7410's count clear). Step K's GS Z read-back is modelled from the GS frame model since port 34416d10 (the AREA21 far-light flare decided on the original's frames: g75 all 1251 transfers equal; original records decomp build/fork_refs/far_light_readback/, software renderer 13 is the reference, never Metal); save-card chains since port 949c3e72 (recorded drive + loader reads by default, chains started in the recording's field bank): g16 all on the row, g18 g42..g58 no fault, g17 g46..g58, g11 all, g20 g74..g80; only each card's first take differs (the card's LOAD GAME restarts music / AREA14 effect timers that the continuous take carried; a comparison-start artefact, not area code). Title chain 674,917/674,917 since port ace33664 (all takes' loader + bank answers recorded). Area loads' sound-bank SIF DMA / IOP-ack answers replayed from recordings since port 7349be0d (`--bank`; g73's AREA20 load 348 frames as the original's; g20 no bank flips; comparison only), recorded for every guided take g01..g80 since port ace33664 (loader + bank tables; title chain with them all exact on 1464 segments, 674,917/674,917 ticks; the per-load frame count against the original is still open: watch_takes writes no trace, use guided_chain's), (g77's flare decisions all equal since port 905e0e95: AREA21's sea grid list +0x1E8 was built but never drawn; now drawn in the GS frame, its colour not yet compared with a capture, the GPU renderer still skips it; since port 3d463013 the weather node +0x2520 (AREA15 sub 0, AREA18, AREA21 entries 1/3/5: built, never drawn) is drawn after it in the chain-page call, the main list's 8 links all drawn, port docs/DRAW_LIST_AUDIT.md). Second-half pictures compared with the original's GS fields since port 5fc2ea0f (lane gspics; port `EM_GS_DUMP_AT` via `guided_chain.py / watch_takes.py --gs-dump TAKE:ROW`, original fields by `tools/capture_gs_original.py` on the fork's software renderer, `tools/compare_gs_frame.py`, test_gs_second_half_reference; captures in decomp build/gspics/orig, kept): AREA21 sea colour verified (g77 max diff 1-3), AREA21 snow fixed (001E67C0's reversed rows for area 0x1500) and within 1, AREA18 weather within 2 from g42 row 2600, the 2D gauge/Gatling sight/letterbox/glyphs exact; since port a50fbce5 (lane gspics2): AREA18 hair fixed (an area load resends the costume texture packet at frame state 0 after 001B07C0 sets the new costume, 0015C1F0), g73 alpha fixed (walk shadows drawn at their call's place among the units, not after them), AREA15 sub 0 (g12/g13, 5 points) and g79 sights verified within 4; full reference test EM_TEST_FULL=1 13 points ~17 min; title chain still 674,917/674,917; open: 17 px g73:3500, a patch at g42:1500 (max 55), g73:2700 shadow edge 18 px, AREA18 GS pages 0x1CC..0x1E3 zero in the port (unsampled), the radar in no kept take) Second-half SOUND against the original since port 86f097a4 (lane sndpics; port docs/SOUND_SECOND_HALF.md): boundary = the EE sound state + each field's RPC 0x64 exchange tick by tick (port `EM_SOUND_DUMP_AT` via `--snd-dump TAKE:R0-R1`, original `tools/capture_sound_original.py`, `tools/compare_sound_ticks.py`, test_sound_second_half_reference; captures decomp build/sndpics/orig, kept); fixed: the distance listener is the player record's +0xB0 (was the pose hip: every step a few % quiet/off-centre, first level too), a just-loaded bank re-sends its voices' volumes (00116DB8), every positional gain through the exact 001FBF50 (em_sfx_request_words); AREA11/15/14/20 arrival exchanges equal; since port 8f13bcdd (lane sfxphase): ONE IOP driver timer for the SFX and the stream commands (SNDN2DRV.IRX's single driver thread, one hard timer; a port inconsistency, fixed by default in every profile: the SFX side ticks on the stream backend's grid); the fork's own driver tick is 127.998 half-lines, so its phase against the field drifts a whole period every ~14,500 fields (emulator timing, not the game): comparison-only `EM_IOP_TICK_ALIGN` (port tools/iop_tick_align.py, `--iop-align`; off by default, never a launcher option), original wake/RPC/vsync tables `capture_sound_original.py --iop-ticks` in decomp build/sndpics/orig/<take>/iop_r* (kept); test_area11_sfx_runtime fixed (stale test seams) and in the sweep; gate after the merge: test1, g20, g18, g16 on the row, sweep 404/404, title chain all 1464 segments exact. Open (port docs/SOUND_SECOND_HALF.md 5.x): AREA18 0x7E6 reset late + two voices of the key-on at 420286 refused, and AREA17 0x411 on track 0, are NOT the tick phase (unchanged at -48..+48 half-lines): measure on the fork when a non-looping sample's end frees its voice (5.8); music refill read phase (5.2, same timer, not settled); 5.7 `EM_SOUND_DUMP` runs fault with a GIF packet fault at 006673BC near g60 row ~1584 (without the dump g16 is on the row), blocking the AREA16 / AREA21 / credits sound windows; stale D_00281F30 slot 1 (5.3); bank handle 0 vs 0xFFFF harmless on the route (5.4)., 8 recorded drive reads in g03 (two stream lanes in the other order) go untaken; no tick differs. Chain g20 is on the row through g77, g78 and g79 (all three AREA21 boss phases, all 24 of g79's hits) since port 1010e4c4 and reaches g80, stopping at row 331 (0015C750's pool-record store; lane a21ending3). From card g80 (chain g21) the ending plays to the title since port fdfa724c: credits, both pictures, the clear save (card files equal the original's but the frame counter, a card-start aid artefact). Port main still needs `export_module_loader.py` (module 0x37) once the frontier check finishes. Watch from a chapter: port `watch_takes.py --chapters / --from / --at` (fast-forward ~164 ticks/s). g80 (ending) from card g80 (chain g21) reaches row 407 with 001AD740 ported (lanes a21g79, a21ending2). First-level smoke passes on main. Pipeline: docs/PIPELINE_PERF.md; the orchestrator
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

## Latest (2026-11-04): paused at the user's request (CPU)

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
Open: test_area01_sfx_registry fails on port main (pre-existing, cause unknown);
the streak decision for the user (port LAUNCHER_OPTIONS.md).

## Latest (2026-11-02): run1 plays to its end in the port

The user records play on the original (`tools/record_original_play.py`, keep every
take; README.md) and `tools/watch_takes.py` in the port plays a chain of takes as one
run from the title and compares every tick (PCSX2_FORK.md "A person's play recorded on
the original"). Port main 88da6693 (local, not pushed): run1 (AREA11, 01, 00, 02, 04,
22, 06) plays to "recording used up", 170,833 of 170,833 compared ticks on the
recording; test1 17,212 of 17,212; the route smoke to a13_05 passes (85 live phases).
rand() and the world clock follow the take tick by tick; takes recorded from
2026-11-02 carry the clock (an older take needs the port's `tools/take_clock.py` once).
The fix loop of 2026-11-01..02 (three port lanes, merged): the barrel's burst
001E4CE0 in every area (the AREA11 spawn shot matches a scripted original run, 0
differences in 3,307 record-ticks), boot tables in every area, AREA02's turntable,
the pull up 0x0A and grip states 0x0D, 0x16, 0x17, the loader's region limit, AREA22's
camera action 12, the bar grab's index pool, the nested worker's 0x70003A20, the
water ripple 001E8B90, callback 00158130; the draw methods kinds 8, 9, 10, class 6 and
the infected menu glow (oracles only, no pixel comparison with the original); the
held faces of a04c_00; 00146AF0 / 00146F80; scene 27's ramp; AREA15 sub 1's snow.
ERCPR/ERLENG of zero: the streak and kind-2 programs drop that one primitive (the
orchestrator's choice under the user's "fix everything"; port AREA19_PORT.md item 1;
the user may veto). Open: a round on water in AREA11 (D_00275C20 0, fail-stop); the
AREA13 east-room VU1 fault (never reproduced); a replay drops a held key for one tick
about once per run (cause unknown; verify retries). Next: new takes (run2 on), then
the card-section stuck spots the user saw, where still relevant.

## Start here
1. Read both `CLAUDE.md` files (this repo and `../extermination-recomp`). They hold the
   legal hard rules (never commit or print disc-derived material), the fidelity rules
   ("a label is not evidence"; missing workers fault), the test policy (first-level
   scope, ~10 s default, `EM_TEST_FULL=1` exhaustive, headless) and the cleanup policy.
2. **Goal (user, 2026-09-22/23):** port the whole first snow level (AREA11) completely
   and faithfully, up to Roger, then continue into the next level. Nothing may be
   invented: every behavior is a translation of original code and is verified by an
   original-instruction oracle or an original capture. The decomp's C stays
   byte-identical (`tools/verify_all.py`).
3. **Two port profiles (user, 2026-09-23):** Original (the default, and the only thing
   fidelity work measures: the exact GS framebuffer at 4:3, no smoothing, no CRT) and
   Enhanced (switches over the same logic). See port `docs/PORT_PROFILES.md`.
4. The port roadmap lives in its docs:
   - `docs/FIRST_LEVEL_AUDIT.md`: H-items and WP-0..WP-18 with status.
   - `docs/SCENE_COORDINATOR_DESIGN.md`: S1..S13, lead decisions D2..D5.
   - `docs/ORIGINAL_FRAME_ORDER.md`.
   - `docs/FIRST_LEVEL_ROUTE.md`: the original route to Roger, captured in
     `build/s87/route/` (keep).
   - `docs/EE_FLOAT_MODEL.md`: measured EE/VU0 float rules.

## Verification toolkit
- Original-instruction oracles: port `tools/test_*_reference.py` run the ORIGINAL
  ELF/overlay code in a Python MIPS/VU oracle over captured RAM in
  `build/startup-reference/`. Floats follow port `tools/ee_float_model.py`; the
  recordings are in `build/startup-reference/ee_float/` and the recorders in
  `tools/ee_float/`.
- Original runtime: the agent-debug PCSX2 fork, **the default of every decomp tool
  since 4c563cd** (2026-10-09, the user's decision to retire v2.6.3):
  `tools/pcsx2_session.py` (`ForkSession`) runs it hidden, with exact one-frame
  steps, pad input, memory reads and snapshots, under the shared run lock
  `build/.pcsx2.lock`. States: `build/startup-reference/fork-states/`
  (`manifest.json`; `fork_state("04")`; phase generation by default). The v2.6.3
  app and its 12 slots are retired (macOS Trash, 2026-10-10); `--emulator legacy` no
  longer works, and the v2.6.3 captured data stays on disk.
- The fork itself: `../pcsx2-fork`, entry point `../pcsx2-fork/EXTERMINATION.md`;
  status, rules, the canonical capture chain and the retirement checklist are in
  `docs/PCSX2_FORK.md`. It offers run-to-condition, a per-frame store with
  verified rewind, memwatch logs, inline coverage probes and an emulated-time
  audio tap. Its MCP bridge is the registered server `pcsx2-agent`.
- Port live checks: `EM_STARTUP_TEST=newgame-control` (displacement 9.599849) and the
  level smoke `EM_STARTUP_TEST=newgame-level` + `tools/test_level_smoke.py`. Its phases
  are checked against the route captures.
- Decomp gate: run `tools/decomp/build.py build` fresh, then `tools/verify_all.py`.
  Latest (2026-10-28, matching wave + VU0 class + asm-word bodies decompiled, queue batch 52): 2762/2764
  units, matched_code 99.97%; boot ELF byte-identical; 19/19 overlays;
  audit_link_provenance clean (2309 ordinary-C routes). The wave byte-matched
  498 NEARMISS functions and replaced 51 asm bodies by C; per-batch levers are in
  MATCHING_GUIDE "Queue batch N" (2 to 44; batch 42 adds tools/decomp/rel_order.py,
  the relocation-order normaliser). Batch 44 also reconciled 82 files' callee
  signatures with how the original calls them (every file re-measured, scores
  unchanged; a few kept for matching are commented in place).
  What is left (182 NEARMISS in src/, 37 companions in src/readable/, 82 asm
  bodies with no C form). The 240 asm-only functions were all worked on
  2026-10-28 (MATCHING_GUIDE "Queue batch 49"-"Queue batch 52"): 169
  byte-matched, 18 NEARMISS, 34 with no C form, 12 data or padding (the data
  entries func_0025F0D4..func_0025F144 and func_00243BA8 are still typed as
  functions in config; reclassify them in a careful split change). A second
  port audit (port main 13c8b46) covered the 60 port-referenced ones: one fix
  (level-14 reach test 001AA2A0). The three live-path fail-stop stubs that
  gained byte-matched C were then translated and bound live (port main
  f9d555e, each with an original-instruction reference test): 00178390
  (ledge placement), 001837B0 (0015B530 state 1), 001A99E0 (carry on a
  spinning object). Left: the ledge path's probe fill still fail-stops for
  cell attribute 0x3D records (needs record +0x34); 001782A0 / 00178080 /
  001838B0 / 00183910 are untranslated; the port's census row and
  PLAYER_STAGE_WORKERS.md still call 00162DB0 / 00163B40 fail-stop although
  the closure binder binds them.
  - VU0 class (user approval 2026-10-28: inline VU0 macro asm, one instruction
    per asm statement, MATCHING_GUIDE "Queue batch 45"-"Queue batch 48"): 30
    matched (14 libvu0 helpers, 16 game functions); about 30 near-misses now at
    67-99.97%. The float-to-GPR move before a VU0 transfer is approved too
    (batch 48: 4 more matched, 8 more at 95-99.96%). Still blocked by the
    asm rules, each a user decision: (b) EE nop padding after
    clip-flag reads (func_001D5370, func_001D5C80); (c) a multi-instruction VU0
    asm statement (func_001CAAC0, func_001F15F0 reach 100 with the 14-
    instruction projection as one statement; rule [c] of the leak guard rejects
    it). Kept as asm bodies (hand-written, no C form): func_001026D0,
    func_00102A60, func_00102B08, func_00102BB0, func_001029E8,
    func_00102798, func_001027E0 (MMI), func_001CF970 (MMI, absolute jump).
  - Interrupt-masked (di / ei) and `sync` SDK functions (func_0010B160,
    func_0010C0C8..func_0010C3C8, func_0010E270, func_001095F0, func_00203BA0,
    func_00204140, func_002040E0, func_001006D8, func_001008C0): no C form.
  - newlib's EE string functions (memset / memcpy / memmove / strlen / strcpy /
    strcat / memchr): MMI quadword code with $zero operands, i.e. inline-asm
    macros in the original; memcpy / memmove were built by ee-gcc 2.95.3
    (tools/eegcc/ee-gcc2.95.3-136, no build.py mode yet; 86.70 / 81.23).
  - func_00125F48 (libgcc __muldi3): 100% only with longlong.h's MIPS
    umul_ppmm inline-asm macro (verbatim library source) — user decision.
  - The 57 "missing object" functions (func_0025F0DC..func_00261544,
    func_00230800, func_00240004, func_00243C20, func_0024C4C4, func_0024CCC8,
    func_00271DF8, func_001050E8) are .word bodies: VU microcode / DMA data in
    .text, no C form.
  - Parked near-misses whose residual survived several rounds (register colouring
    or scheduling only; each header says what was tried).
  Port audit (2026-10-28, port main 38b53e0): every function this wave
  byte-matched that the port references (405 of 581) was compared with the
  port's translation. 8 behaviour fixes landed (sound portamento mask 00116598,
  item sqrt edge cases 0011CB90, two host-math VU0 normalise copies 00102760,
  script runner re-test 001BA1F0, fountain callee arity 001BECC0, HUD digits
  through 001C5FB0, cinematic roll 001C7C00) plus two prototype fixes; all
  else already matched (the earlier syncs had fixed the old-C errors). Open
  port items, left for a port decision: em_area01_live.c (uncommitted user
  file) routes 001FB9F0 without the a1 == 0x1000 guard; small-font text
  (001CBA50 -> 001CBC20) is still a stand-in on the options / status pages;
  001CC8A0 tall glyphs leave columns 12..31 stale (needs a capture); legacy
  stand-ins em_enemy.c, the 00161020 idle copies, em_camera.c helpers; modules
  still on the double-then-truncate float helper for VU0 leaves; D_008106BF
  never stored; snow 001E67C0 covers AREA11 only; 0018CBD0 reads an
  uninitialised caller float (port uses 0, matches capture); first-control
  test reports displacement 9.599849 (port CLAUDE.md says 9.599989).
  Reproducibility gap: build/jtblrodata/*.s (each switch function's own jump
  table, needed by objdiff and the rodata pins) are generated by hand with
  tools/match/gen_jtbl_rodata.py; a fresh checkout must run it before build.py.
  Port state (2026-10-29, port main 897188c, not pushed): the drawbridge
  goal is reached. From New Game the native run is row-for-row exact against
  the fork recordings through AREA11, AREA01 (a01_00..a01_07), the AREA00
  arrival and a00_00..a00_09, and the revisit a01r_00 (1382/1382), a01r_01
  (8122/8122, Roger attacked by the bugs, the cinematic, the item page) and
  a01r_02 (1024/1024, the bridge lowered, control back). Known residue:
  a00_03/a00_04 lock_r54 z (60 rows; F1 holds the fix, commit pending) and
  a00_10 rows 715..1094 (the host-speed AREA01 area read; realigns after).
  Key causes fixed: rand() phase (comparison-only EM_RAND_REPLAY anchor per
  area entry, since the first level is navigated), the arrival's entry
  stance 0015C420, multi-pass slot-0xFFF chain page, loader reads on the
  drive replay, 001BB0E0's owner read, 001798D0 + bank word D_0028A580.
  Milestone verification on the merge (897188c): make
  test-level-smoke-full PASS (63 min, all side beats), AREA01 harness PASS,
  27 EM_TEST_FULL module sweeps PASS, test_status_gs_page --item PASS with
  the re-exported status_pages.emsp, newgame-control 9.599849; the AREA00 /
  a01r harness check stage still exits 1 on its a00_arrival "missing complete
  camera observation" checker gap (F1 fixing). Pre-existing failures:
  test-scene-no-shadow (em_area13_route.c:45),
  test-area01-player-view-reference, test-level14-player-frame-reference
  (-strict). Shared assets regenerated (effect_tables, player_hull, roger
  resources, movies E007/E008S4, status_pages).
  Port main 028af35 (2026-10-29, not pushed; fast-forward of drawbridge
  after the review). User's review answers: keep F1's commits after its
  firewall slip; a02_05 (exit into AREA04) not yet; headless speedups OK;
  build/ cleanup (46 GB) deferred. Contents beyond 897188c:
    - F2: test_level_smoke.py passes New Game through a02_00 (45 live
      phases); a01r_03 941/941, a02_00 1423/1423, every recorded side beat
      of the three levels PASS. Stops: a02_01 row 485 (D_00275480; R1's
      one descriptor window 319d4eb is now merged, re-run pending) and
      a02_s0 row 379 (owner 00159620, 00247F34, the bed).
    - R1: use descriptors in export_effect_tables (one window), start points
      a02_01..a02_05, export_area02_library.py, AREA02 roots and light list,
      00121A28 memset worker (no reference case yet), static-world run bound.
    - P1 (PERFORMANCE.md P18): headless runs skip the GS raster
      (EM_HEADLESS_RASTER) and run unpaced (EM_UNCAPPED); exact fast paths
      in the VU0 lane arithmetic, the AREA01 actor view, the muzzle scan.
      newgame-control 51 s -> 11 s wall. a02_03's "0.25 frames/s" was the
      pad clock: the player stops 4.2 units off the recorded path near row
      130 (a logic divergence, not located).
    - K1: cutscene skip in the later levels: inventory of every skippable
      scene to a02_00 (001AE6B0's rule; movies 002036E0), eight new fork
      skip captures, `make test-cutscene-skip` (5/5 quick, 14/14 full),
      seven more start points. No skip crash on current code; the user's
      crash came from a stale 2026-10-21 binary in the main checkout
      running against newer asset exports (rebuilt).
  Verified on 028af35: make -j4 zero warnings, test-level-smoke PASS
  (first level, after F1's iterations 28-29), the AREA00 / AREA01 / revisit
  harness contracts, test-start-at, test-cutscene-skip, newgame-control
  9.599849; start saves built in the main checkout. Not run: the full smoke.
  Next: re-run a02_01 past row 485; the a02_s0 bed; a02_03's divergence;
  a reference case for 00121A28.
  Cleanup (2026-10-29, user request): main's assets re-exported at 028af35
  (AREA02 level / textures / shadow receivers, effect tables, libraries,
  status pages, module loader, sfx registry); the lane worktrees
  port-drawbridge, port-revisit, extermination-port-platforms,
  extermination-port-codex2 and Extermination-buildaudit removed (merged
  branches drawbridge, revisit, pretrans-a00, build-audit deleted; the cited
  receipts build/frontier, rand_replay and the a01r/a02 drive tables moved
  into the port main checkout's build/). Unreferenced stale build/ scratch
  removed (~6 GB); original captures and cited folders kept.
  Branches resolved (2026-10-29, user request): `codex2` deleted, its content
  already on main as the squash 6c04534 (only its history, including the
  commit that used a Sony SDK manual, is gone; 2026-12-05: that rule is withdrawn and the
  commit is kept on the port's branch `archive/codex2-spu2-core-stage`); `platforms` merged as
  04e3aa9 (Linux headless CPU backend adapted to main's GS raster; Linux
  runtime and amd64 untested; GCC gives 154 warnings in shared code;
  export_movie_cache.py calls the system FFmpeg at export time only) plus
  docs ccd3810, then deleted. Port branches now: main only.
  Bug-kill fail-stop fixed (port main 7955b48, user report "a few seconds
  after I kill a bug"): the glow 001F6FB0 (death dissolve) bridge mapped its
  parent (+0x24) on every tick, but the original reads it only in states
  0/1; on the state-3 tick the parent has already freed itself, so the map
  faulted (hidden while firing, because an impact marker took the freed
  record). The kill was in AREA00 (start card a01_07, through the shaft
  door). 1b29d8a maps the parent only in states 0/1 and adds EM_GLOW_TRACE;
  7955b48 binds 001C2690 (creature hit reaction, a fail-stop when shooting
  a 0012A5D0 in AREA02, from the byte-matched decomp C). New original fork
  capture build/startup-reference/glow_dissolve/a00_04_kill.json: the
  0012A5D0 dissolve equals the original tick by tick (251 ticks);
  `make test-glow-dissolve` (~17 s). No kill reached in AREA01 / revisit /
  AREA02 yet (same shared code path). Verified on 7955b48: zero warnings,
  newgame-control, test-start-at, test-cutscene-skip 5/5,
  test-glow-dissolve, the three harness contracts, test-level-smoke.
  Gun lamp fail-stop fixed (port main 869b0e6, 2026-10-29, user report "when
  trying to reload"): the lamp on (Square while aiming) outside AREA11.
  00187780's quadword copy of the cell record at 0x700030D0 had no 16-byte
  view, and the cone shells 001D9530 (drawn wherever D_008106C8 lacks
  0x20000000: AREA01 / AREA00 / AREA02) were not composed. Now composed from
  the existing translations, with the chain-page kernels 00237180 / 00239C90.
  `make test-aim-fire-lamp-cone` (~16 s) checks the cone pages against the
  original VU1 microcode; no original capture shows the lamp on outside
  AREA11. Re-exported: effect_tables.emet, scene_snow/roger/resources.emrs.
  AREA02 (port main 0a145ea, 2026-10-30, user request "the supply room ...
  the train sequence that creates the hole in the wall"): from New Game,
  a02_s0 (the bed) 1008/1008, a02_00 1423/1423, a02_01 630/630, a02_02 (the
  car run; gate [38] freed) 1016/1016, a02_03 831/831, a02_04 1577/1577 rows
  row-exact (the a02_03 "4.2 units off" was an EM_START_AT discovery artefact).
  Bound or translated: the bed's scripts, HEALING kind 2 (page 8) with the
  0020CDC0 count-up, switch [31]'s lamps, movie E010 (selector 5) and music
  0x13, the car's workers and burst emitter, 001580C0 (battery panel),
  001EC820 (the wreck's fire), console [4]. Re-exported: effect_tables.emet,
  area01_boot_scripts/, streams/, movies/e010.mov. Open: a02_05 (door [25] into
  AREA04) not a harness phase yet; HEALING from the menu near the bed
  (00184D20's item 0x20 arm) still fail-stops; medicines 0x1E / 0x1F
  count-up health differs in the tick log; door [5], the save terminal, sub 2
  and the western nest not reached; the car's sound 0x8B4 silent.
  Verified on 0a145ea: zero warnings, newgame-control, test-start-at,
  test-cutscene-skip, test-glow-dissolve, test-aim-fire-lamp-cone, the three
  harness contracts, test-level-smoke, and the New Game route smoke through
  a02_04 (49 live phases) and a02_s0 (45). Lane worktrees and branches
  removed; port branches: main only (README table of EM_START_AT points
  bca133e).
  First-boss goal (user 2026-10-30, "keep working until we reach the first
  boss ... the enemy that comes down from the elevator once we have the correct
  access key"): the 0012E3A0 creature at AREA04's lift [51], spawned when
  reader [50] takes item 0x23 (a04b_03; port EIGHTH_LEVEL_ROUTE.md). Route:
  a02_05, AREA04 a04_00..05, AREA22, AREA01 upper floor, AREA06 keypad, back
  (a06b, a01v, a22b), a04b_00..03. No recording beats the boss yet.
  AREA04 arrival (port main 64e70c2, lane B1): a02_05 row-exact from New Game
  (1726/1726 rows; door [25], the loader's 19 states, the AREA04 arrival
  script, control; route smoke --until a02_05 = 50 live phases). Area 4 is in
  the shared composition (em_area04_state, src/game/em_area04_runtime_overlay.inc,
  001F6210's sprites, NPC [2]'s kind 0x2A shadow). Door [25]'s Use needs the
  player within 10 of its centre, facing within pi/4 of +z (001BB860 /
  00183EF0). Re-exported on main: modules.emml, sfx_registry, streams,
  resources.emrs (model 0x41); new assets area04_sub0_world_textures.emot,
  area04_sub0_shadow_receivers.emsr, npc2a_shadow.emdl. Also: door [5] and the
  save terminal's prompt play without a fault, but YES at the save prompt still
  fail-stops at 0020CDC0 (no phase-6 accepted-save step; needs a fork save on
  a formatted card file). Sub 2 is unreachable in play (CURIOSITIES 35). The
  original's walk west also stops on turntable [28]; how play turns it is open.
  AREA02 items (port main 75a6ccf, lane B2): HEALING from the status menu
  (00185420 / 00184D20 for every item id; oracle 7594 cases), the hub's
  HEALING hover layout 5 (status_hub.emhs, 12 layouts), the stale Use token
  after a crawling take, the medicines' count-up (D_00810858 counts while the
  scene word waits for 0015C700), and the car's sound 0x8B4 (B0 07 volume
  slides, 001181B0; also AREA00's 0x89E / 0x8A0; sfx reference pass V equal
  tick by tick). New side phases row-exact from New Game: a02_s1 (the cure at
  the bed), a01r_s2 (no device, banner 0x19), a01_s8 (the fire's burn, 0x1E);
  fork beats in decomp build/fork_refs/s87 (route_a02/a02_s1_menu_cure,
  route_a01r/a01r_s2_menu_cure_none, route_a01/a01_s8_fire_medicine), port
  tables build/drive_replay/route_heal_20261030 and
  build/rand_replay_sides/heal_20261030 (kept outside rand_replay/ on purpose).
  Open: the port's rand() state leaves a01_s5 different from the recording
  (7CF0999D vs 7B3898E6; a01_s8's run seeds the recording's state at row 0);
  0x1F from the menu not recorded; SPU2 audio output of AREA02 not compared.
  Mid route checkpoint (port main 40df03c, lane C1): AREA22 and AREA06 in the
  area runtime (AREA06's init 0x824290 translated, oracle 5102/5102), hook
  adapters src/game/em_mid_route_bridge.inc, 001E7440, MID_WINDOWS, 20 new
  EM_START_AT points (area22 .. a22b_01; 36 cards in all) and the switches
  EM_START_AT_RAND / EM_START_AT_MARKS (port tools/mid_route_beats.py). From
  their cards, 10 of 21 beats play to their end with the recorded progress
  block (a22_00..02, a01u_00..02, a01u_s0, a06_00, a01v_00, a22b_00); none is
  row-exact yet (no New Game path through AREA04). The GS frame fault at the
  AREA01 -> AREA22 and AREA22 -> AREA04 door arrivals is fixed (port main
  e676912, lanes D1 + G1: the parser ends a queued span at a recorder barrier
  just before the span-ending FRAME_1 write; the original's GS dumps show the
  same span end; CURIOSITIES 36); a01u_s1 and a22b_01 pass, a01v_02 differs
  only in end-block creature bits. Blockers left: the infected player models
  0x3E..0x40 (infection 100 in the
  chained a06_01); 00161020 at the keypad (a06_02/03), 001AAD00's close-out
  (a06_04, a06b_00), effect node 0021AE90 (a06_05), a streak NaN on a06_01's
  card (lane C1 continues).
  AREA04 (port main 13fd633, lane D1): a04_00..a04_05 row-exact from New Game
  (3615, 1818, 942, 1015, 553, 723 rows) to AREA22 control, route smoke
  --until a04_05 = 56 live phases, with --rand-replay
  build/rand_replay/route_a04_05_20261030/table.txt (the harness otherwise takes
  the newest table by mtime). a04_05's fork trace is not reproduced by a
  re-drive from a04_04's state (rows 1..163 of the walk differ; the port
  matches the trace), so its drive table is kept as .reads.diverged and named
  in tools/drive_replay.py DIVERGED_ACCEPTED. The second visit runs from start
  cards only (a04b_00..04, 47 cards in all): from the card the chain reaches
  the reader, event [3], the creature's spawn and the fight; aligned on the
  lock byte, a04b_03 matches 1321 rows (player, camera, locks, owners), the
  creature's end snapshot equals the recording's. The hits are qualitative
  (the creature's choices draw rand(), loaded bugs differ). With a scratch pad
  the lift ride reaches the AREA13 request; AREA13 has no module or host yet.
  The creature's node on the bed branch is 0x7C2660 (0x7BF180 was another
  branch's). Re-exported on main: resources.emrs (models 0x53..0x5D, bank
  0x3A), effect_tables.emet (108 windows), area01_boot_scripts (new lift.emsc,
  required), npc34_shadow.emdl. Open: "not the exported model" at 001CAA00
  when the player's +0x44 becomes 0x010991C0, reachable by ordinary play in
  AREA04 (lane C1, first item).
  New Game route through a06_00 (port main 4bfe2b0, lane E1): a22_00 626,
  a22_01 663, a22_02 683, a01u_00 235, a01u_01 1446, a01u_02 1064, a06_00 357
  rows, 0 differences, 63 live phases, ~13.5 min: `python3
  tools/test_level_smoke_area01r.py --run --until a06_00 --rand-replay
  build/rand_replay/route_a01u_02_20261030/table.txt`. No gameplay change was
  needed; C1's bindings held. New check_block_end: from AREA22 on the whole
  block D_00810700..D_00810D3F equals each beat's end RAM (only the frame count
  D_00810750..53 excluded; no negative test on a22_02 / a01u_02). Each such
  run writes a 2.8 GB ticks.jsonl. Not covered: kpad and owner rot rows, pixels,
  sound, and the host-speed path (comparison uses drive replay and rand anchors
  entry22, entry01.3, entry06). prefix_report pairs rows naively across a
  shortened load: after a later failure trust check.log's per-phase lines.
  AREA06 second pass (port main 30e067b, lane C1): the player's turned models
  0x3D..0x40 and texture packets for AREA00, 01, 02, 04, 06, 22 (the "not the
  exported model" fail-stop: +0x44 is written only by 001CA6E0 from 0015C1F0;
  001B07C0 re-copies D_00810707 at every area or card load, which fits the
  low-infection case by reading the code, not replayed), the keypad (0020CDC0's
  no-request route, 002072C0 / 00207350, modules 0x25 / 0x26; picture not
  compared), the cable 0x823B10 (+0x34 contact, oracle), 001BB310, 001E4CE0,
  001F8350, 0021AE90, node 0x80000048 outside AREA11, 001E7570. From cards 12
  of 21 beats pass; a06_01..05 play to the end, differing in creature-driven
  bytes (infection, health, a taken bit); a06b_00/01 miss the running jump and
  a01v_01 misses the gap jump in this chain. The streak operand fault on
  a06_01's card is not resolved: it stopped appearing, cause not found, still a
  fail-stop with no clamp. a22_s1 / a22_s2 not run. Slip: C1 ran
  export_status_pages.py with symlinked outputs and wrote through into main's
  ignored assets (superset content; the exporter now refuses a symlinked
  output; main's files regenerated at the merge, equal to the lane's except a
  path in the source json). Route smoke on 30e067b ran only through a02_04 in
  the lane; E1's first step re-runs it through a06_00.
  Boss fight, from the public GameRevolution walkthrough, unverified on the
  original: the room behind door [45] holds the Shotgun Unit, Zoom Scope and
  shells; fit via SWITCH / CUSTOMISE SPR4; the weak point is a green core in the
  creature's shoulder; a dog tag lies where it falls. The user confirms the
  shotgun attachment is the intended way to win.
  First boss fight (port main b0c94f4, then 00bcbd6; lane F1): recorded on the
  fork with pad input only (decomp build/fork_refs/boss_fight_20261030/s87:
  a04b_g0..g5, a04b_s5..s7, stores, per-tick tables) and row-exact against both
  chains with anchors: `make test-boss-fight`, shotgun 4444 rows (card `boss`),
  pistol 5194 rows (card a04b_03), 0 differing, lock row through AREA13's load.
  Anchors (EM_START_AT_RESTORE, RANDS, SYNC) are comparison only: a plain
  EM_START_AT=boss run plays the same code on other draws. Compared: position,
  heading, action, health, infection, creature, spawned bugs; not pixels or
  sound. Second stage answered: 00131B10 state 0 writes counter 0x12 = 1, 0x824930
  runs script 0x8286D0, flag 0x12 = 0xFF; 0x824A40 spawns the tag (item 0x2D),
  the veil and the pool. Not needed to progress. Shotgun: SHOTGUN UNIT g[4] at
  (416.1, 15, 102.2) behind door [45], 6 shells, fitted on the take's V.U.R.S.
  page (Cross, Cross, Left, Cross, then Triangle); the recorded route does not
  take it. Zoom scope g[2] at (434.1, 15, 79.8), not taken in any recording, its
  take untested in the port. Open: model 0x35 not exported (fitting it
  fail-stops, named); SPR4 through Start not verified; 001B3F10's new sight
  steps have no oracle. CURIOSITIES 37..40. test_start_saves now names the two
  same-source pairs (00bcbd6); it had been failing since lane C1's points.
  Slip to remember: F1's first route smoke failed at a01r_03 row 590 while it
  rebuilt and re-exported during the run; a clean rerun passed. Lanes must not
  re-export under a running smoke.
  New Game to the first boss (port main 5c1c179, lane E1): row-exact from New
  Game through a04b_03 (the reader, event [3], the creature), the pistol fight
  a04b_s5, the drop a04b_s6 and the lift to the row before AREA13's load (s7
  1764 of 2410 rows, a04b_04 1437 of 2083, ROW_LIMIT), 81 live phases:
  `python3 tools/test_level_smoke_area01r.py --run --until a04b_s7 --rand-replay
  build/rand_replay_bed/route_bed_20261030/route.txt`. Canonical line through
  a22b_01: 73 phases, --rand-replay
  build/rand_replay/route_a22b_01_20261030/table.txt. a04b exists only on the
  fork continuation levels-recordings-20261018-10, which leaves the canonical
  line at the bed (a02_s0): --until a04b_* plays a02_s0, then compares a02_00
  onward against that set, so a06_01..a22b_01 passed on both sets. Whole beats
  from AREA22 on also equal the full block D_00810700..D_00810D3F minus the frame
  count. Fixes: the spat hazard's infection (+0x220..+0x22F at their real storage
  in the aim/fire views; F1's pending-infection collect removed), the player's
  +0x1C infection node (00182D70), 0x70003B50 as 0015BCF0's tail publication
  (001BC560 turns from it). Bed-branch tables are build/drive_replay_bed and
  build/rand_replay_bed. Not covered: pixels, sound, the keypad picture, owner
  rot, the shotgun chain from New Game (card-only in test-boss-fight), host
  speed (comparison anchors). A bed run writes about 4 GB of ticks. Verified on
  port main 5c1c179 (README-only commit 3cd93a3 after it): zero warnings,
  newgame-control, test-start-at, test-cutscene-skip, test-glow-dissolve,
  test-aim-fire-lamp-cone, test-level-smoke, test-boss-fight, test-start-saves,
  the three harness contracts, and --until a04b_s7 = 81 live phases. Lanes all
  merged; port branches: main only. Next: AREA13 (the lift stops at its load);
  the save terminal's accepted save; model 0x35; the Zoom scope's take.
  AREA15 and AREA03 from cards (port main 35aeab4, lane K1, overnight 2026-10-30;
  port docs/AREA15_PORT.md): AREA15 subs 0 and 1 and AREA03 sub 0 run in the
  shared composition. `python3 tools/mid_route_beats.py a15a a15 a15b a03`: 6 of 8
  beats pass; a15_00 and a15b_04 stop at AREA19's load (the pack lacks its
  sectors) until the AREA19 lane merges. Row counts are card-only: a15a_00 9,402
  of 9,429; the a15b chain 11,024 of 18,881; a03_00 271 of 2,558 (first difference
  row 14, not investigated). The steered walks are not comparable before the New
  Game chain reaches them. a03_00 is the last recorded beat: AREA03's door [13],
  subs 1 and 2 and any fight with its six 0013D2D0 creatures are unrecorded. Shared
  fixes: SFX pan slide and B0 60 loop (first wait after the target is one tick
  short, pass V over 0x44E), 0022EC30's whole table for 38 scenes (0022EEF0's audio
  track not compared; scene 27's 3852..3960 ramp faults), 0022BBC0 on pool actors,
  generic shadow proxies 0x2A..0x34. Open: AREA15 sub 1 [3]'s class-6 draw
  (001CB2B0 -> 001D4440) is a logged stand-in that draws nothing; E46S4's feed_end
  725 is derived, not probed; test_area01_runtime_reference does not link
  (em_aim_fire_binding_bytes, from before this lane). Card `area15` needs
  build/fork_refs/area15_arrival_20261030/. Merged checks: zero warnings,
  newgame-control, test-start-at, test-cutscene-skip, test-glow-dissolve,
  test-aim-fire-lamp-cone, test-gs-world, test-level-smoke, test-boss-fight,
  test-start-saves, the three harness contracts, beat a03_00. The lane's route
  smoke reached a04_05 (56 phases); the full route is rerun with AREA13's merge.
  New Game through AREA13 (port main 7208a32, lane H1): row-exact from New Game to
  the row before AREA19's load, 85 live phases: `python3
  tools/test_level_smoke_area01r.py --run --until a13_05 --rand-replay
  build/rand_replay_bed/route_a13_20261030/route.txt`. a04b_04 2,083 rows (its
  ROW_LIMIT is gone), a13_00 7,063, a13_01 572, a13_02 1,098, a13_03 562, a13_04 812,
  a13_05 176 of 925 (ROW_LIMIT before AREA19's load). Side `--until a04b_s7
  --rand-replay build/rand_replay_bed/route_a13s_20261030/route.txt` also passes on
  the merged tree. Both verified on main with the quick set and the three harness
  contracts. Not compared: pixels (weather strips, sky, fade), sound. Every non-AREA11
  area now runs the weather state through the outdoor tick, so AREA15 sub 1's snow is
  reported once and not drawn (port docs/AREA15_PORT.md). Not bound: em_level9's
  001838B0. Reached from cards: door [8], button [15], door [17], the lift back,
  lobby bugs and crates, firing. Not reached: door [20], hatch [63], [44]'s event,
  [7]. Older reference tests that failed at 3cd93a3 and were not rerun:
  test_area01_sfx_registry, test_area01_runtime_reference, test_area01_door_live_reference,
  test_area02_runtime_reference, test_area01_revisit_runtime_reference,
  test_area11_interaction_host, test_camera_interaction_fixture.
  New recordings (lane L1, decomp 6662a66..39f5b84, port docs/SIXTEENTH_LEVEL_ROUTE.md):
  build/fork_refs/levels-recordings-20261030-1/, 45,007 frames from a03_00 through
  AREA03 subs 1 and 2, AREA08 subs 0, 2, 3, AREA04 sub 1 and AREA07 sub 0 (groups a03b,
  a08, a03c, a04c, a07), all pad input. It stops at a07_00, health 17, infection 100.
  User 2026-10-31: finish the areas in progress (AREA19, AREA13's later beats, AREA03's
  rest, AREA04 sub 1, AREA08, AREA07), start no new area, then pause for the user's
  playtest, fixing missing implementations up to the last ported area.
  AREA19 from cards (port main f2a2342, lane J1, port docs/AREA19_PORT.md): 19 of 34
  beats pass alone from cards, none compared row by row; 7 of 7 other lanes' beats
  through AREA19's load pass (a15_00, a15b_00..04, a13_05). Main verified: quick set,
  harness contracts, route --until a13_05 85 phases. Open: VU1 ERCPR/ERLENG of zero
  fail-stops (a player can hit it, room at (1056.25, 160, 920)); unbound 00130AB0,
  0021BF90 with 0017C370, 001F28D0; tendril and worm draws 001CB1F0/130/060.
  Second recording set (lane L1, port docs/SEVENTEENTH_LEVEL_ROUTE.md, decomp 1baab95,
  bbb0139): build/fork_refs/levels-recordings-20261031-1/, 29,294 frames, groups a03d,
  a04d, a07b, branched from a03c_01, finishes AREA07 (flag 0x25 = 0xFF) and ends at
  the AREA04 sub 1 landing, hp 55, infection 85. The two sets are separate lines with
  their own random draws; the way past chamber C is this branch. Next story step:
  AREA19 sub 1's [53]. Not entered: AREA14, 16, 17, 18, 20, 21. No rand tables or
  census for either set yet.
  AREA13's later beats (lane M1, port main 69f824a, port docs/AREA13_LATER.md): the
  second AREA13 load through hatch [63] into AREA19 entry 10 plays from cards; 19 of 23
  beats pass on the final tree, the a13d chain 8 of 8. All card-based, none row-exact
  from New Game. Not passing: a13b_05 misses the lift on the final steering; a13c_04
  ends 5.21 off and a13b_s0 9.70 off, blocks equal; a13b_00 timed out under load (passed
  at 136 s on the previous binary). Beasts' 00146F80, 0021BF90, 0021C040 are fail-stops
  free play can hit. An untraced VU1 translation fault (detail 2) followed long stays in
  the east room after a13c_01 missed door [17]. Sentries 0x824BB0 fire and reach their
  hit path natively; whether they are the attacker that hits for 5 is not proven.
  EM_START_AT_FINE and PATH_EDIT are test steering only. Main verified: quick set,
  harness contracts; the lane's route --until a13_05 was 85 phases on this source.
  AREA19 second pass (lane J1, port main 1f44660, port docs/AREA19_PORT.md): 19 of 34
  cards pass, no row counts. Bound: 00130AB0 with 00133CD0, 0021BF90 with 0017C370,
  001F28D0, the crawl node, 0019A440 and twins, 0021FB40, 0021FED0, 002208C0, 00220B50,
  [18]'s callbacks. Awaiting the user: ERCPR/ERLENG of zero stays a fail-stop in the
  streak rooms (a19b_01, a19c_01, a19d_15); the fork's measured values are the
  emulator's, not hardware. Scene 27's ramp and latch kinds 2..4 fail-stop if reached;
  tendril and worm draws are absent. a19c_03 (10.68 off) and the a19d chain's death at
  a19d_06 are not explained. Main verified: quick set, harness contracts, route
  --until a13_05 85 phases. tools/test_area01_collision_view_reference.py stops on its
  capture-folder count assertion, before any port code, on main too.
  AREA08 and AREA07 (lane P1, port main 30e9e8c, port docs/AREA08_PORT.md): 8 of 16
  beats pass from cards (a08_00, a08_05, a07b_01..06), none row-exact to its end and
  none from New Game; best openings a07b_06 1,786 and a07b_02 897 rows. Four more end
  in position with vitals differing (a08_01, a08_02, a07_00, a07b_00; a08_02 also
  D_00810707). a08_03 and a08_06 die from cards (restored bugs, health not the route's;
  not traced as gameplay), a08_04 misses the swing, a07b_07 stops at the lift's load
  until N1's pack is merged. Infected status screens no longer fail-stop in any area
  (models 0x3D, 0x3F, 0x40). Stand-ins: 001CB1F0 boxes and the infected menu player's
  glow w_001CD520 are not drawn. tests/status_models_test.c:243-244 still expect glyph
  0x6D to fault; make test-status-models fails those two. Main verified: quick set,
  harness contracts, a07b_01, a08_05, route --until a13_05 85 phases.
  AREA03 subs 1, 2 and AREA04 sub 1 (lane N1, port main f172709, port docs/AREA03X_PORT.md):
  load and play from cards, no beat row-compared, none from New Game. Bound: 0013D2D0 states,
  00147390 family, 001B3670, 001B3C30, 001C82A0, 00158430, 0021C040, AREA03 0x8235A0,
  0x823810, 0x825200, AREA04 0x824EF0, 0x825310, 001C81C0, 001C94B0. Stand-ins: tendrils
  001546C0 not drawn. Open: a04c_00's held face at infection 100 fail-stops at 001CB3C0;
  a03b_01's crawl overshoots; 0019DB50's no-span path returns -1; AREA03 sub 2 has 49
  silent sound ids.
  All lanes merged, main f172709 verified: quick set, harness contracts, area07, area08,
  level16, walker and status oracles, route --until a13_05 85 phases. Every beat from its own
  card: 86 of 141 pass (build/final_sweep, chains not re-run). a04b_* singles differ
  from cards but the route runs them row-exact. The sweep's real fail-stops:
  a04d_01 (the AREA04 sub 1 creature's grab, fixed below), a04c_00, and ERCPR on zero
  in a19b_01, a19c_01, a19d_15. The other non-passes are end-block differences or
  timeouts with no fault line; not classified one by one.
  Latch kinds 2, 3, 4 (port main 2525aa6, docs/AREA19_PORT.md): 00220D30, 00221060,
  00221630, 002217C0, 00221C70 translated, oracle 2,792 cases, every reachable word.
  The AREA04 sub 1 grab is hit +3 = 5, kind 4. Kind 4 has run live; kinds 2 and 3 rest on
  the oracle alone. a04d_01 no longer faults but still does not reach its end: the
  recording is never grabbed, the port is bitten and grabbed before row 400 and dies with
  no stick input; why it diverges is not established. Main verified at 2525aa6: quick set,
  status models, harness contracts, level12 oracle, a04d_02, a07b_01, route --until
  a13_05 85 phases, side a04b_s7 81 phases. The sweep ran before this commit.
  Paused for the user's playtest (their request 2026-10-31): no lanes running, no
  worktrees left, nothing pushed. Not started: AREA14, 16, 17, 18, 20, 21. Awaiting the
  user: the ERCPR decision.
  2026-11-01: tools/record_original_play.py records the user's own play on the original
  (docs/PCSX2_FORK.md "A person's play recorded on the original"). The user's 5-minute
  keyboard take test1 replays exact after a one-vsync shift for host pads. A controller is
  untested. Next: drive a take for traces and compare it in the port from New Game.
  Behaviour errors the wave found in the OLD readable C (any port code copied
  from these files needs the same fix; the byte-matched C is now right):
    - func_001A6440 (collision) old C had wrong logic: bounds = ANY-axis strict, edge test inverted, returned 0 on hit
    - func_00193EB0 old C had D_00810701 test inverted (0xD when 0) and A8<=900 band arms swapped — check port's copy
    - func_001F9CF0 old C had case-1 less-than arms swapped (ring size vs remaining blocks)
    - func_00194DB0 old C clamps wrong (no upper clamp, in-range snapped), level-3 yaw step not nested, +0x14 is -13.0 not -12.0
    - func_001FE070 (text layout) old C forgot to reset width accumulator on newline in trailing loop
    - func_0020F950 (menu) old C decrement wrap arms swapped (sel==0 -> 10)
    - func_0011A070 old C ran the 0x30-entry voice scan for index >= 0x30; original returns early
    - func_00169250 old C passed the state byte to func_00194240; original passes arg0
    - func_00219550 (light-rig pickup) old C: wrong first arg to func_001BA1A0 (self vs self+0x1F0), func_001C5570 args swapped, second height bound floor+6 not +12, rig +0x04 set 4 not 3
    - func_0018D910 old C stored arg0+0x14+200 into 0x70003A3C on a third-probe miss (room mode 0x12); original leaves it unchanged
    - func_001F77B0 (particles) old C: state 0 did not fall through into the animate pass
    - func_001A2AE0 (segment hit-scan) old C: pass-1 continue vs break on bit31 clear, kind gates inverted (<0x5A skipped), default prim dispatch, hit block wrote low-y local instead of 0x700031A4
    - func_001A1B80 (hit-scan) old C: pass-1 continue vs break, AABB order x,y,z vs x,z,y, default dispatch, hit block copied floor probe instead of re-splat+clear
    - func_001F1AA0 (effect spread) old C random value used unsigned >>16 without &0xFFFF (signed seed in original)
    - func_001A1390 same old-body errors as func_001A1B80 (pass-1 continue, AABB order, default dispatch, phantom floor clamp)
    - func_001A32C0 (hit-scan) old C: AABB order (y,x,z), kind gate >=0x1E after AABB in pass 2, 0x8000 in pass 2 calls func_001A44B0, hit block stores to 0x700031A4
    - func_001A3980 old C: pass-1 continue vs break, kind gate is [0x1E,0x5A), pass 2 has no actor-kind gate
    - func_001D2300 old C doubled the texture stride in one mode; original uses slot*0x60800 in both blocks
    - func_001A7280 (segment vs fixed mesh D_008102B0) old C: bounds test inverted, edge test break, copied plane point not normal, phantom back-face reject, missing early return 0
    - func_001FDB80 old C returned 0 for unknown states (original 1); tail reset/bump only when func_001FD950 != 0 and +0x50 == 0
    - func_001DD2F0 old C copied wrong template sizes (0x48/0x38 vs 0x50/0x28 float-pair tables)
    - func_001F7E40 (particles) old C: 7 random draws per particle (seed*37+11, read before advance), parity sign uses its own draw; old C advanced too rarely, reused values, extra advance at loop end
    - func_001FC280 (sound id) old C used logical shift for high half; original arithmetic (0xFFFF -> id -1)
    - func_001F1180 (glow) old C visibility test inverted: types 1,2,4 drawn only when dot <= 0, others always; hidden glow clears +0x0C
    - func_00161020 old C: state 1/2 guard failures broke into the shared per-frame tail; original returns; func_001607D0 got the state byte not the entity
    - func_00110508 (sceSifRebootIop-shape) old C returned 0; original returns func_00110368's result
    - func_001F4190 (particles) launch angle computed after the first draw and each velocity component stored right after its own draw; old C drew all three first (RNG order)
    - func_001BA1F0 (script runner) old C treated both fast-forward scans as identical; the stay-path scan clears the wait word before opcode 0x18 return and STOP records, the advance path does not
    - func_001DB9D0 (circle packet) old C swapped start vector components (x from cos, y from sin; original x = denom*sin0, y = denom*cos0)
    - func_00208750 (strip blend) old C: weight (float)i - t instead of 1 - t; t/step not reset per strip; header stores 0x10 too high
    - func_001DFA40 old C added an extra sign term to the row Y (x/15+0x790)*16
    - func_00107098 old C stored a bogus address (D_00240400) on the inverted condition; original adds 0x400 to D_00241538 when D_002411D4 set and D_002411D8 >= D_00241478, then always stores max into D_0024119C
    - func_001C5930 old C passed 0 as func_001CC1E0's 7th arg for the area-5 name draw; original passes D_00265520
    - func_001176E0 old C set the voice bit in both exact and partial masks when f06 matched; original exact only
    - func_00226070 state 1 old C returned func_002267A0's result for other values; original returns 0
    - dma_kick old C had the MADR test backwards (original sets MADR unless it is -1)
    - func_002267A0 old C: when the record is not 2, the -2/-3 paths only change the sub-state and leave the flag untouched
    - func_001172B8 (voice allocator) old C first-loop test inverted (original returns when f00==0 && f1A!=3)
    - func_00116598 (sound voice update) old C: ax restarts from f4E before the f1A==1 vibrato step, >= arms first, f48 slide arm order, in-place &= masks, unsigned counters/divides, volume level/0xFF+0x40 - f16
    - func_001CC3B0 (outlined text quad) old C: wrong constants (0x9400000000008001, 0x434343431, Z mask), flag is outline thickness added to x, case order
    - func_001E10A0 (water ripple) old C did splash rows in a different order and used a different impulse constant (orig 0.90000004f)
    - func_001FD790 old C tested the flags byte before calling func_001FD580 in the mode-0 path; original calls it unconditionally
    - func_00119EA0 old C bit-0x8000 test inverted (original sets +0x42 when a0 & 0x8000)
    - func_00112E28 (sif bind retry) old C cleared D_00241D2C after the loop and did not retry when the server word was zero
    - func_001E1AD0 old C used arg0 as the channel (it is arg1) and wrote an odd/even random fold by hand
    - func_001C1570 old C: second cos() arg misread; step (i+1)/5 not i/5; both LCG draws inside the loop
    - func_001ECE70 old C passed 1e-6 as the 4th float arg; original 0.1f
    - func_001EDAF0/func_001EDE40 old C passed 0 as func_001CFBE0's last arg; original 1
    - func_00146F80 a first move-probe hit always returns 1 (poly-type tests only set the +0x36 flag); angle threshold pi/4 not 1.2217; angle preset pi/2 before the 0x2000 test — old C returned 0 on other surfaces
    - func_0021A500 PRNG seed and packed draw colour are separate; old C overwrote the seed (second particle's random fraction wrong)
    - func_00205050 last chain call is func_00205E40(p,1,1,0,0,0,0); old C passed 0 second
  Before it (2026-10-21, fresh build after decomp2 lane round 4, MATCHING_GUIDE
  "Decomp2 lane round 4": func_0020E460 byte-matched, compiled_object_ordinary_c;
  anim_matrix_dispatch 99.55, func_0016C6A0 99.95, func_00195130 88.48 with
  their wrong bodies fixed): 2256/2260 units, matched_code 99.33%; boot ELF
  byte-identical; 19/19 overlays. FUNCTIONS.csv: 1924 readable, 682
  nearmiss. tu_static.py now takes callees with a jump table, so round 8's
  TU-static sweep should be re-run with jump-table callees included. Next
  also: func_001DFF70 (whether func_001DFE70 / func_001D2830 get the switch
  constant and the state byte; the registers hold them, the callees read
  neither), the rest of bulk.json's first-level files from func_0015DF10
  down, the func_001B12B0 argument pair shared by func_0016C6A0 /
  func_00162DB0, and anim_matrix_dispatch's loop back-edge delay slots.
  Before it (2026-10-21, fresh build after decomp2 lane round 3, MATCHING_GUIDE
  "Decomp2 lane round 3": func_001999C0, func_00197490, func_00198AF0,
  func_00198650, func_00198D90, func_001D1AE0, func_001B6BF0, func_00183910
  byte-matched; func_001999C0 / func_00197490 / func_00198AF0 bodies were
  wrong and are fixed): 2255/2259 units, matched_code 99.33%; boot ELF
  byte-identical; 19/19 overlays; all eight compiled_object_ordinary_c.
  FUNCTIONS.csv: 1923 readable, 683 nearmiss. Next: the remaining call
  differences of that comparison (build/decomp2-r3-diff/bulk.json,
  108 files; most are temporaries, check each in the target), the camera
  family's func_00198440 / func_00197870 / func_00198050 / func_00199C50 /
  func_00199DB0 / func_00199FA0 (the `break` / `+=` pack gave nothing).
  Before it (2026-10-20, fresh build after decomp2 lane round 1: callee
  prototypes fixed from the original, MATCHING_GUIDE "Decomp2 lane round 1";
  func_00214020 and func_001E7570 byte-matched, func_002044F0 body
  corrected): 2247/2251 units, matched_code 99.33% (99.3266); boot ELF
  byte-identical; 19/19 overlays; audit_link_provenance shows both as
  compiled_object_ordinary_c. Round 8 before it: 2245/2249, 99.3248.
  `// TU_STATIC:` (round 7) compiles same-TU callees as `static` copies that
  the guarded `tools/decomp/tu_static.py` removes again; the callee must be
  compiled at the caller's `-sdatathreshold` or the guard rejects the copy.
  `docs/FUNCTIONS.csv`'s status
  column is derived by `tools/decomp/reconcile_functions_csv.py` (rerun it
  with `--write` after a fresh build + match stage): 1915 readable, 691
  nearmiss, 334 word, 2 c_partial (func_00140F80 / func_0014AFA0: the
  D_700038A0 literal-vs-relocation expected-object case, NEARMISS.md), no
  c_asm_fallback left. Before diagnosing a NEARMISS, rebuild its expected
  object from the normalized `.s` (build.py
  refreshes only compiled units). Next matching targets: decomp2 round 1 fixed the six
  named callee prototypes (func_001DF9D0, func_00204080 / func_00204090,
  func_001D8130, func_00206B00 / func_00206B10, func_00213F30) and matched
  func_00214020 / func_001E7570; the rest of round 8's failing TU-static
  variants are unchecked (func_00154120, func_00159970, func_001764E0,
  func_0017C860, func_001809B0, func_00187780, func_00193EB0, func_001B3F10,
  func_001B6BF0, func_001C2770, func_001D1AE0, func_001E7D20, func_001F88C0,
  func_001FAFD0, func_002217C0, func_0022A460, func_0022BBC0 and others in
  build/decomp-lane-r8-diff/tusweep.json); new lever: a NEARMISS with a
  byte-matched structural twin matches in the twin's spelling (func_001E7570),
  so sweep twins first; the round-6 scratchpad partial gains
  (func_0019B6C0 / func_0019A910 / func_0019A570 / func_0019AA80,
  func_0015FDF0, func_00177030, func_001916C0). A declaration-order sweep over
  the 11 on-route register-choice-only residuals and permuter runs of up to 15
  minutes on nine of them found nothing.
- Lanes: each owns disjoint files, builds privately and gets an adversarial review. The
  lead commits after an isolated index build (`git checkout-index` into scratch, then
  `make all`) and a leak scan.

## 2026-10-19: toward the drawbridge (levels 2-4), current state
User goal (2026-10-19): before level 2 continues, finish AREA01 and AREA00
up to the AREA01 revisit's cutscene (Roger attacked by the bugs) and the
lowered bridge, every phase tick-exact against the fork recordings
(`build/fork_refs/s87/route_a01`, `route_a00`, `route_a01r`). **Not
reached.** On port main 789b4b4 (Codex's `levels` branch, reviewed
"merge_with_fixes", merged), headless:
- First level unchanged: newgame-control 9.599849, `make
  test-level-smoke-full` and `make test-level-smoke-ps2-drive` PASS.
- AREA01: a01_arrival, a01_00 (781 rows), a01_01 (306), a01_02 (591) exact
  at host speed and with the drive switch; a01_03 exact for rows f0..f956
  of 992 with the switch.
- a01_03 row 957 is the **disc drive's per-read seek time**, not the game
  code (the earlier "voice line ends a frame early" reading is
  superseded): the fork's far seeks to the AREA01 voice data take 6 or 7
  fields read by read (a01_03: 7 reads at 6, 9 at 7), the switch's model
  always serves 6. A private diagnostic build serving the fork's per-read
  values passes all 992 rows (never committed; receipts in the port's
  ignored `build/frontier_i1_20261019_063524/`). a01_04..a01_07 inherit
  the shift; a01_05 row 3836 very likely has the same cause.
- AREA00: arrival aligns, then fault-stops at frame 0 in `00156620`: the
  first-level file `em_area11_boxes.c` holds 32 owner views, the original
  AREA00 arrival needs at least 39 (proposed change in the port's
  LEVEL3_BINDING.md "Requests for main"). Zero AREA00 rows certified.
- The AREA01 revisit (a01r_00..a01r_02): not reached; its 17 owners are
  translated and oracle-checked but unwired (port AREA01_REVISIT.md); no
  revisit harness exists yet.

Left before the bridge, in order: the user's decision on the drive's seek
spread (port LAUNCHER_OPTIONS.md "Decisions for the user to review":
(a) a comparison-only per-read drive replay from fork tables, recommended;
(b) event alignment from the first voiced line; (c) another rule), then
a01_03..a01_07; the owner-view capacity (39+) with its first-level
regression proof; AREA00 arrival, neutral frames, a00_00..a00_10 and
a00_s0 (four unsampled ticks need fork boundary receipts first); a revisit
harness and the binding of the revisit owners; the one continuous run from
New Game to the bridge in both drive modes. Docs: port LEVEL2_BINDING.md /
LEVEL3_BINDING.md / AREA01_REVISIT.md "State (2026-10-19)",
LEVEL_READINESS.md "Native play state", LEVEL_SMOKE.md "Levels 2-4 toward
the drawbridge" (port 479f387). The stale empty run-lock file was renamed
to `build/.pcsx2.lock.stale-file-20261018` (no process held it; the user
is asked to confirm).

## 2026-10-17: the lossless master (demo_level_1019) and the IOP tick phase
User decisions 2026-10-17: a comparison-only port switch
`EM_IOP_TICK_PHASE=N` (port 17c5bf9; off by default, not a player or
launcher option; unset leaves the level smokes' tick logs byte-identical
and newgame-control 9.599849), and the video as **one lossless master**
(`compose --lossless`, decomp 0253d6a: libx264rgb `-qp 0` .mkv, PCM s16le),
the original's sound only, no compressed / Discord copies, no compose
`--subtitle` line (every other text and the game's own subtitles stay).
Made into the ignored `build/video_compare/demo_level_1019/`
(VIDEO_COMPARE.md "Demo run 2026-10-17 (demo_level_1019)"; demo_level_1018
is superseded): a new smoke recording at phase 104 (equal to
`demo_level_p104.rec`), the native playback at 68 (the playback's
equivalent), a new fork pass. **Segment 24 is now 219 / 219 and segments
4-27, the fan room included, are on the same half line** (MAD 0.258, was
0.692; the blades match). The master `demo_level_1019_master.mkv`:
2394x1040, 3,566 frames, 237.971 s, 1.65 GB, lossless check verified.
Open: the AREA01 arrival (segment 28's last frame, segments 29 and 31)
is still one half line apart: the E001 movie-entry field relation, not
the tick phase. A caption must say the port side ran with the disc-drive
switch and tick phase 68 (both off in the Original profile).

## 2026-10-16: the Discord video re-run (demo_level_1018)
Re-made exactly as demo_level_1017 on port main df0720c / decomp 85b1c46
into the ignored `build/video_compare/demo_level_1018/` (VIDEO_COMPARE.md
"Demo run 2026-10-16 (demo_level_1018)"). The smoke checker now PASSES
under the drive switch through a01_arrival (item B fixed). Everything else
is byte-identical to demo_level_1017: recording, both passes' frames and
sound, the full videos and the full-length Discord copy. **Segment 24 is
still 220 / 219 and segments 25-31 (the fan room) still on the other half
line**: item A waits on the user's sound-driver tick-phase decision (port
LAUNCHER_OPTIONS.md); nothing committed changes it. So the Discord excerpt's
third cut is segments 21-23 (160-182 s: the pipe flame, the crevice
cutscene, the jump), not the fan room. If the full-length copy is posted,
its caption must mention the fan-room half-line difference and that the
port side ran with the optional disc-drive switch (`EM_PS2_DISC_DRIVE_TIMING=1`,
off by default). The user's "fix the frame timing first" is therefore only
half met: tell them plainly before posting. demo_level_1017's frames and
audio were deleted; its reports stay (its videos were removed on 2026-10-20,
superseded by demo_level_1019).

## 2026-10-16: the timing follow-ups of demo_level_1017 (committed df0720c, 85b1c46)
Details: VIDEO_COMPARE.md "Timing follow-ups 2026-10-16 (after
demo_level_1017)". Port tools / Makefile / docs and the decomp's
`tools/video_compare/native.py`; the port binary is unchanged.
- **Lead (1), the E001 entry under the drive switch: fixed (a checker
  bug).** The port's `field_rule_port` gave the movie iteration the new
  relation; the tick log samples +0x98 / +0x9C in step E, before the movie
  and W, so that iteration keeps its loop top's (the original's, fork
  probes_1016 movie_end/canon counter 15418). The check now also asserts
  pair == loop top on every tick. `make test-level-smoke-ps2-drive` plays
  through a01_arrival (PASS).
- **Lead (3), native.py's phase check: movie-aware** (3,397 / 3,397 on the
  demo's native pass).
- **Lead (2), segment 24 (220 / 219): open, not a logic bug.** A lane-0
  music refill lands in the voice line's first field on the port and one
  field later on the fork, so the sequencer 001FA0D0 serves the refill
  first on the port and the cutscene ends a field later. The field follows
  the IOP sound driver's tick phase, which no capture records (port
  IOP_STREAM.md item 3). A user decision is listed in the port's
  LAUNCHER_OPTIONS.md (keep it, or a switch-on phase knob fitted to a
  recording). For the Discord re-run, segments 25-31 stay on the other
  half line at delay 0 unless the user decides; the third-cut alternative
  (segments 9-24) stands.

## 2026-10-16: the Discord comparison video (demo_level_1017)
The user's request (2026-10-15): the side-by-side video for the PS2Recomp
Discord after the frame-timing fixes. Made on port main f8616f9 and the
fork, delay 0, into the ignored `build/video_compare/demo_level_1017/`
(details, numbers and the file list: VIDEO_COMPARE.md "Demo run 2026-10-16
(demo_level_1017)").
- Recording from the level smoke's title route (menu tick 15 CROSS, drive
  timing on); the fixture's title inputs and movie START written into the
  pad column (`logs/make_demo_rec_1017.py`); playback bit-identical on all
  15,361 ticks; position and heading bit-exact on all 13,619 paired ticks;
  opening 1,321 / 1,321.
- Videos: two full-quality 1x videos (sound both / original only, 274 MB
  each, 237.9 s) and two Discord copies under 10 MB (46-s excerpt 9.46 MB,
  full length 9.42 MB).
- **Open leads (not fixed here):** (1) the smoke checker fails
  `check_render_context` at the E001 entry tick when the drive-timing
  switch makes the run enter E001 on D_00810E80 = 0 (passes with the
  switch off): the check or the port's field at that iteration; (2)
  segment 24 (east tower) is 220 port ticks against the fork's 219, which
  puts segments 25 to 31 (the fan room, Roger, AREA01) on the other half
  line and likely the fan blades' angle; on port 0eea8b5 (demo_level,
  2026-10-09) it was 218 against 219, so look at 0eea8b5..f8616f9
  (fc986dc's seek, SIFDMA, FIELD); the Discord excerpt's third cut (fan
  room) shows this difference, and a cut from segments 9-24 is offered to
  the user as an alternative; (3) native.py's phase check
  assumes one field relation per run (40 false reports after E001 entered
  on 0); (4) the port's sound is within one tick of the original's either
  way (mostly one tick later).

## 2026-10-16: frame timing in the comparison video (fork probes, port fixes)
The user's goal (2026-10-15) is to stop L1 optimisation and make the
side-by-side video for the PS2Recomp Discord, once the frame timing is
fixed; then L2. "Frame timing" covers every place where the port and the
original fall out of step in time in the video. Probes of the original on
the fork are in the ignored `build/fork_refs/probes_1016/` (PCSX2_FORK.md
"Field timing probes"). The code behaviour is in FINDINGS.md "The field
D_00810E88 across the main loop, movies and empty lists" and "The
sound-bank SIF DMA's first status query".

- **The field.** Outside movies the relation between the field and the
  frame index never changes. Every movie ends on field 1 at host speed, so
  the relation after it follows the frame index at its entry. The old rule
  "the departure FMV leaves frame index == field from every entry phase"
  was the emulator's late teardown RPC in the d4 chain, and is withdrawn
  (PCSX2_FORK.md, GS_DIFF 5.3a corrected).
- **Port FIELD (movies on the vblank clock): implemented in the port tree,
  re-applied on port ded1bcb (MINORS); committed as port f8616f9 (2026-10-16, step
  "Finish the code-exact field model and field-paced movies").** User
  decisions of 2026-10-16: keep the code-exact model and press New Game at
  title menu tick 15 (the New Game movie entered on D_00810E80 = 1 as in
  run d0); first_control's, 11's and 14_roger_encounter's fb2 floors reset
  to their measured exact counts (1,096, 11,225 and 105,947 pixels; 14
  "Yes, reset it": its 26 lost pixels are the port's snow, its rand()
  stream, on the other half line, port GS_EXACT.md 10.4). Done: the live field check from
  both entries (`tools/test_movie_field_live.py`), the d4 chain's 08 / 13 /
  14 on the new phase (`build/fork_refs/pixels/fb2_phase_d4b_1016`, PCSX2_FORK.md),
  the AREA01 title fixed (the message glyph strips drawn as the GS draws
  them: fb2 15 at 99.99 %), the START skip measured on the fork
  (`probes_1016/skip/d0_start_1016c`; FINDINGS.md) and matched, the offline
  audio carrying the movie's PCM, the iOS copies' picture counts. The
  New Game switch test's DWELL allowance for `_s_frame` is 2 words (was 1)
  for the new vblank count em_frame_vblanks (port STARTUP.md). The saved
  diff (on port ded1bcb / decomp a0e50dd): port
  `build/field_final_saved_20261016_184958/`; it supersedes the first
  implementation's `build/field3_saved_20261016_153328/` (on 92786d2), the
  set-aside copy `build/setaside_FIELD3_20261016_164438/` and
  `build/movie_fields_r2/final_054754/`. The decomp's part still to commit
  with it: `tools/fb2_phase_refs.py` (`manifest --root / --port-phase
  press15`) and this file; its FINDINGS / PCSX2_FORK / VIDEO_COMPARE text
  went in with a0e50dd.
- **Port NODRAW (72fee14), committed.** Iterations that draw nothing (the
  status-screen entry pair, the options close) now show what the original
  shows: the buffer's older picture again, or the background, where the
  port used to present black. Open: the old demo's other black frames
  (segment 6 offset 64, segment 12 offset 156) are not verified to be
  empty-list iterations; port GS_EXACT 11 lists the render-context
  follow-ups.
- **Port SIFDMA (92786d2), committed.** With the disc-drive switch on
  only (user decision Q2), the sound bank's first sceSifDmaStat answers
  pending: 9 001FB370 calls in the New Game load, as on the PS2. Open (a
  lead decision): whether to probe the 4 unmeasured 001FB370 calls of the
  level exit's AREA01 bank load on the fork.
- **The video tool** (ccb65ff, next section) reports the half line per
  segment. The 2026-10-09 demo predates port fc986dc and all three fixes
  (VIDEO_COMPARE.md). Segment 24's 218 port ticks against 219 is not
  traced.
- **Done:** FIELD committed (port f8616f9) and the Discord video recorded
  (the section above).

## 2026-10-16: the comparison video reports the field phase
`tools/video_compare/` now logs the half line each side drew every captured frame on
(port: `native/frames.json` `line`/`ofy`, checked against the rule line = 1 - (counter & 1);
fork: `ps2_extra.json` `frame.drawn` from the frame list's draw environments, cross-checked
at run time, `info.drawn_check`), and the drift report gives per-segment half-line agreement
and the frames where either side has no field or one colour. `--fork-title-delay auto` scans
title delays until the New Game movie is entered on the port's frame index; `ps2.py` and
`video_compare.py all` keep delay 0 by default. **Lead decision open:** on the 2026-10-16
test recording `auto` picks delay 1, which puts the whole opening on the other half line
(the fork's first load is 274 iterations, the port's 267); delay 0 agrees 331/331 in the
opening. Pass `--fork-title-delay 0` (the default) for the Discord video until the criterion
is decided. Details and receipts: `docs/VIDEO_COMPARE.md` "The field phase";
`build/video_compare/phase_test/` (keep: the drift reports and one clip).

## 2026-10-16: cut-content census (side task)
A fan-blog claim of a cut teenage-boy subplot and a reporter boss was
checked against the disc: neither was found (static census; limits in
FINDINGS "Cut-content census" sections 3, 8 and 9). The shipped plot does
speak of a son of Falken (AREA16, AREA21; FINDINGS section 2), not tied to
the blog's teenager. The disc does keep Japanese-only
cut audio, including an unused conversation with the journalist
(CURIOSITIES 29, 30, withdrawn-claims note; FINDINGS "Cut-content census";
`tools/cut_content_census.py`). Reviewed and merged into main 2026-10-20. Evidence lives in ignored
`build/cut_content/` of the main checkout.
Follow-up the same day: `tools/character_census.py` names every scripted
actor from the code (001BA8E0 face table, 001BA580 speaker-slot table) and
ties it to its mesh through the load sets; the static one- to four-node
meshes are adult corpses only (FINDINGS "Cut-content census" sections 7-9,
CURIOSITIES 31). The NEARMISS C of 001BA8E0 / 001BA580 was corrected,
and both now byte-match from C as sparse switches (PROGRESS.md 2026-10-16);
001BA8E0's head call order was fixed too (the port already had it right).

## 2026-10-16: func_002061B0 corrected (movie display gate)
The C now has the original's field-wait loop (repeat func_001009C8(0) while it equals
the argument; then the three flag stores) and byte-matches under mwcc 2.3.3 with the
two gp-relative flags volatile; it links from C (PROGRESS.md 2026-10-16). The port's
FIELD step translates it (the gate opens after a field-0 vblank); implemented in the
port tree, not committed yet (frame-timing section above).

## 2026-10-10: the fork migration (PCSX2 v2.6.3 retired)
User decisions of 2026-10-09: migrate everything to the fork, re-record the pixel
references in it with a deterministic field phase, use every slot. Details, receipts and
the retirement checklist: `docs/PCSX2_FORK.md`.
- **The fork is the default** of every decomp tool since 4c563cd (`--emulator legacy` /
  `EXTERMINATION_PCSX2=legacy` only when chosen; since 2026-10-10 also the
  `route_capture` library default).
- **The one-update correction.** All 12 v2.6.3 user slots were saved at the vsync wait
  (PC 0x1AAFF0), after the iteration's game logic; fork states sit at the loop top. The
  2026-10-09 phase states matched the slots' stored (mid-iteration) phase, so chains from
  them ran one game update ahead (`rand()` 20..56 calls ahead at route ends).
  `route_capture.slot_start` now starts every slot-sourced beat or point from the
  loop-top-equivalent state with the v2.6.3 lead-in minus 1, and `fork_states.py` locks
  the phase states to the loop-top phase and scores `rand()` and the player clock. The
  phase states 02/03/04/08/12/14/15 were regenerated (02/03/04/15 equal their slots in
  every compared byte).
- **One canonical chain:** `build/fork_refs/s87/route` (origin `slot04_first_control`,
  lead-in minus 1). Beats 00..14 equal v2.6.3 in every traced field and the end `rand()`
  state, 15 in everything but disc timing (AREA01 load 8 frames longer, arrival row 749).
- **Pad read dropouts, not host-timed stops** (2026-10-10 03:00..05:50). The game's pad
  read sometimes returns nothing for one frame, in both emulators on different frames;
  the fork's are not repeatable. Beat 13's "host-timed stop at f133" was a v2.6.3
  dropout at f130; the "v2.6.3 pad latency" of aim 05/06/07/09, dmg 01 and br 09 was
  the fork's own dropouts (gone on a re-run); level beats' v2.6.3 first inputs often
  came 1..5 frames late. `route_capture.V263_PAD_CORRECTIONS` replays the 12 cases a
  v2.6.3 recording proves (13, c7, br_11, a00_04 dropouts; 8 late first inputs);
  `route_lanes.py` retries a beat with a fork dropout. The phase-correction frame is
  now opt-in (it put beats a tick off after an odd-length load).
- **Route groups** (`tools/route_lanes.py`): first level (64 beats) 36 equal v2.6.3 in
  every field, the end `rand()` state equal in all 64; the rest is disc timing (loader
  read gate, load lengths), the pad driver's bytes after a load, the memory-card record
  (zero on the fork); nothing unexplained (dmg 04's flag is the NEW GAME load's 5-row shift). Level chain: 78 of 161 beats; 37 on
  the v2.6.3 path (`a01`, `a00`, `a01r`, part of `a02`); disc timing (a sub-area's
  objects 7 frames late) takes it off at `a02_02` row 552; the fork's own playthrough
  then runs to `a22b_01` and is blocked at `a04b_00` (Use at door 45 not taken).
- **Pixel references** (`build/fork_refs/pixels/`): fb2 16 of 19 displayed fields
  bit-exact (13..15 re-captured from the corrected chain; the three others are v2.6.3
  post-load hitches), GS conformance 906 of 906 bit-exact plus the new half-pixel
  scissor set `b16/gscap9` (45 tests; v2.6.3 differs exactly where the fork's rule
  says), the elevator refusal message frame (`messages/elevator_refusal`, for
  test_message_capture), the route end frames decoded. Same-phase fb2 points for the
  port (`pixels/fb2_phase`, `tools/fb2_phase_refs.py`; PCSX2_FORK.md "fb2 points on the
  port's field phase"): first_control, 10, 11, 12 on the port's buffer and half line,
  rows and `rand()` equal to the primary points; 15_level_exit on the port's half line
  in the other buffer. The port's exact phase never occurred on the fork. The 2026-10-16
  probes show why: the departure movie ends on field 1 at host speed, and the d4 chain
  left it one field late through the emulator's teardown RPC (section above).
- **2.6.3 retired (2026-10-10).** The port switch is done (port 0faaee4, d11045a, the
  review fixes 750b40f, the fb2 phase references 8b68485): every port test reads the
  fork's recordings by default (`tools/reference_root.py`, `EM_REFERENCE=fork`;
  `EM_REFERENCE=v263` still reads the old data). After a review found no default-mode
  test broken, the lead moved `build/startup-reference/PCSX2.app` and the 12 user slots
  to the macOS Trash. The legacy paths (`--emulator legacy`, `EXTERMINATION_PCSX2=legacy`,
  `c7cap_capture.py lane3 --from boot`, the legacy `ps2.py` options) no longer work; all
  v2.6.3 captured data stays on disk. Checklist: `docs/PCSX2_FORK.md` "Retiring the 2.6.3
  app".
- **What remained:** port side, 15_level_exit's field phase: closed by the FIELD step
  (section above; port GS_EXACT.md 10.4). Fork runs still to make: the full census, sfx_request_probe,
  c7cap stream/rng/lane3 (from the title), fb/h7, load_wait beat 03, EE float vectors,
  the level chain from `a04b_00` (needs policy work on the fork's own playthrough, or a
  way past `a02_02`'s disc timing). The fork's closed loop is not always repeatable (its
  pad read dropouts, finding 1): compare a re-recorded set with its v2.6.3 trace before
  relying on it.

## 2026-10-09: the PCSX2 agent-debug fork, the demos, presentation, coverage
- **The fork** (`../pcsx2-fork`, branch `extermination-mcp`, local only, never pushed):
  upstream PCSX2 `v2.9.114` (`aa7ab4306e26`) plus our DebugServer 0.2.2 and AgentDebug
  engine: run to N vsyncs / ticks / the Nth hit of a PC in one request (about 200
  closed-loop ticks/s, 280 free vsyncs/s), a per-frame store with verified rewind and a
  divergence finder, memwatch logs, inline count/log probes (coverage with no observer
  effect), watch tables, an emulated-time SPU2 tap, GS field / VRAM reads, exact save
  states. x86_64 under Rosetta; Metal Toolchain installed and the fork rebuilt with Metal
  (`36f3e3a50`); unsigned. MCP bridge `pcsx2-agent` registered (local scope, both repos;
  the old Node bridge is no longer registered). Entry point `../pcsx2-fork/EXTERMINATION.md`; decomp
  side `docs/PCSX2_FORK.md`. Clean room: readers of emulator source never write in the
  port or `src/`.
- **Fork fixes today:** `1e22fdc0c` (the launcher passes real paths, so `-elf` boots from
  `$TMPDIR` scratch); `5a3048e8e` = 0.2.2 (presentation off no longer leaks GPU memory and
  aborts; shutdown about 0.5 s instead of 20 s + kill); decomp `184f6f1` (`ForkSession`
  `step(n)` is exactly n frames with `align` False or True). Suites on 0.2.2: 70/70,
  82/82, 21/21, 38/38.
- **Fork states** (decomp `640fac0`): `tools/fork_states.py` regenerated the tools' 24
  states from a cold boot in the fork, matched by game state, in ignored
  `build/startup-reference/fork-states/` (`manifest.json`). Use
  `ForkSession(fork_state("04"))`, `pcsx2_session.py 04`, `route_capture.py run`
  (the fork is the default since 4c563cd; 2026-10-10 section above for the
  corrected phase states). The checklist for retiring the 2.6.3 app is in
  `docs/PCSX2_FORK.md`.
- **GS diff explained** (`docs/PCSX2_FORK_GS_DIFF.md`, 0d0ad2d / bacc01e): fork fields
  differed from v2.6.3 because of the game's frame index D_00810E80 and field phase
  D_00810E88 after a longer load, not the renderer; with the phase matched 1,152 of
  1,173 v2.6.3 captures reproduce bit for bit (the rest: the load-length fade, and
  upstream `4fa2b8e45`'s half-pixel scissor culling, 8 captures). The port roadmap now
  treats the fork as the frame pixel reference (port 94c02a9).
- **Demos** (`docs/VIDEO_COMPARE.md`; ignored `build/video_compare/`): demo_hill (New
  Game to the hill, 4,345 of 4,346 ticks bit-exact; re-rendered after the presentation
  merge and the overlay fix) and demo_level (the whole first level, 14,102 ticks, 13,619
  of 13,620 bit-exact). With the original's sound (decomp `8f9362f`: `ps2.py --emulator
  fork` / `ps2_fork.py`, about 6 min per pass against 44.7 min on v2.6.3):
  `demo_level_sound.mp4` (original left, port right) and `demo_level_original_sound.mp4`.
  The loud sound 14 ticks early in the port is the area music resuming after status
  pages (disc seek timing, port a345d9a, which also fixed the replay WAV's one-field
  stream lag). (The demo_hill, demo_level, demo_level_1017 and demo_level_1018 MP4s
  and the superseded runs' frames were removed on 2026-10-20; demo_level_1019_master.mkv
  is the current video.)
- **Port presentation** (user, "(a) for both"): fields line-doubled to 448 lines with the
  half-line field one line lower, the picture moved by SCREEN ADJUST (port merge 3d403ac);
  the overlay pass now follows the field's line on half-line fields (0eea8b5); the movie
  driver's display position is known (f1e589c).
- **Coverage:** 001755B0 / 0021E9C0 have byte-matched C (decomp bc49270) and are entered
  by side runs (port merge de2b1d4: dmg_fan, dmg_pit_fall; a fan-damage bug fixed);
  census 1.69, all 951 live rows entered by a run (details under "State" below).
- **Open user decisions:** (1) DONE 2026-10-10: the fork is signed with the stable local
  identity "Extermination PCSX2 Fork Local" after every build (fork faeded218); (2) DONE 2026-10-10: `build/startup-reference/PCSX2.app` and the 12 slots
  are in the macOS Trash, after the port switch (`docs/PCSX2_FORK.md` "Retiring the
  2.6.3 app"); (3) DECIDED 2026-10-09 and built (port fc986dc): the port's disc-drive timing
  switch models the first stream read after a module-loader read as a 17-field seek (one
  value fits every captured case; with the switch, first control lands on the original's
  frame, newgame-control locked_ticks 1322).

## Paused 2026-10-04 (the user's usage limit) — resume here
- **Level 2 (AREA01) on port main:** Codex's work taken over and merged (6a4ecfe, then
  e2e0d23..ad0ea07 by topic; worktree removed), then chain build/workflows/level2-playable.js
  committed FRAME (8b900b6), FRAME2, NEUTRAL (c377c5f: the AREA01 guard is open, the first
  60 frames match the recording), MOVE (578abc0: movement and collision) and CAMERA
  (8ce3067). Step DRAW (AREA01 drawn, branch level2-draw-wip d764eef) was reviewed
  (approved) and merged on 2026-10-07 (merge 6c9a688; follow-up 1563220: the smoke asserts
  the kind-6 near-fire program draws, first at a01_00 f405). Codex's AREA01 crash sweep
  (branch level2-crash) was merged on 2026-10-07 (merge bbc4a08; follow-ups 9deab55: make
  targets for nine suites, target-hit quick mode, stale counted-gap notes, STARTUP
  re-exports; 6b16556: SECOND_LEVEL_CENSUS §12, 56 live, a01_s3 / a01_s4 pass; 9d221f8);
  worktree and branch removed, receipts in port build/level2-crashes and build/crashmerge.
  **Level-2 check (2026-10-08, port 4207f43..f6922a3):** the full verification set ran
  once (every make test-*, test-level-smoke-full, -ps2-drive): all passed except
  test-area-load-reference (the model bank refused AREA11's relocated table; now seated at
  the loader's word) and four tests whose source lists the level-2 merges broke (repaired).
  Play-testing AREA01 (port docs/LEVEL2_CRASHES.md "Level-2 check") found and fixed five
  reachable faults: shots near a floor field (001A8CE0 translated), the shaft-landing
  stairs (surface 0x35: the EMCL grid axis now carried), Use at the locked shaft door
  (D_002821B0 served from the live message block), shimmying while hanging (001784E0 /
  0017E6E0 / 0017F1C0 / 0017F130 translated, the hang sound bound) and the level exit
  (AREA00 sub 0 in the module pack); also the camera seed's fourth lane (a01_s0's whole
  camera) and the harness's first-command latency (read per recording; so that one
  response's latency is no longer checked independently). Rows equal: a01_00, a01_01,
  a01_02 (stairs), a01_s0 (switch), a01_s3, a01_s4 (switch), a01_s6; a01_03 to f956 (a
  voice line then ends a frame early); census §13: 64 live. Fix round (port, after the
  review, c0f54d5): tools/rand_order.py names em_player_footstep_tick (00187350's wading ripple,
  first drawn at a01_02 f39); before it every run past that frame failed its RNG post-check.
  Exit 0 now: test_level_smoke_area01.py --until a01_00 / a01_01 / a01_02, --side a01_s3 /
  a01_s6, and --side a01_s0 / a01_s4 with EM_PS2_DISC_DRIVE_TIMING=1; --until a01_03 and
  later exit 1 at a01_03 row 957 (port docs/LEVEL_SMOKE.md "Which commands finish green"). The
  exploration fixture (31 cases incl. ledge, shaft, shimmy, crates) completes with no fault
  except a01_07, which stops at the AREA00 load's completion (level 3's assets). Still
  faulting: the save terminal's Yes (00225AC0, module 0x2A memory-card screens: needs a
  user decision on card storage). Next: the AREA00 arrival (level 3's EXIT-style step:
  world texture catalog, shadow receivers, binding), the voice-line end timing under the
  drive switch (a01_03 f957, a01_05 f3836), AREA01 page-load timings (a01_s1/s2/s5), a bug
  hit, then the chain's CHECK step (journal build/workflows/level2-playable.partial.json).
- **Disc repacker (Codex, finished 2026-10-08):** all rounds reviewed and merged
  (a7acd17, 25b390f, c930eeb, 5b6b392): lossless DATA.DAT/INDEX.IDX and ISO rebuild,
  size-changing edits, streams, models, shareable .emmod mod packs (deltas only; the
  builder refuses any 65+ byte run also found on the user's disc), logical title-texture
  upgrades; port integration design in docs/REPACK_PORT.md (not yet implemented). Run
  from this checkout (docs/REPACK.md, MODDING.md); the repack worktree is removed and
  its cited receipts are in build/repack (loose/ and streams/ regenerate via unpack-disc).
- **iOS:** merged into main (841fc99); build and run from the port root with
  tools/ios/build.sh run (docs/IOS.md); free-team signing expires every 7 days.
- **First level:** CAMERAS (c11-t3) merged on 2026-10-08 (port merge a1f7873, follow-up
  62255fa: the scratch-alias test calls the AREA01 forwarders by their merged names).
  Resolution: 0022EEF0's cue and event tracks are em_cinematic_playback_events, then the
  sampler and main's shared post-sample core (AREA11's script host keeps the timeline
  globals, now also D_00275C98); camera actions 9 / 10 / 11 / 14 are bound while the
  camera has no AREA01 worker, AREA01 keeps its forwarding of 001B0300 / 00198D90 /
  001D2830; census section 1.61 (the branch's 1.57) recounted from the rows: live 918 of
  956 (118,433 of 120,964 instructions), route through beat 15 740 of 766. Full
  verification once after it: all 336 other make test-* targets, test-level-smoke-full
  and -ps2-drive PASS (test-area01-scratch-alias after 62255fa); level-2 phases (a01_00..
  a01_02, a01_s3 / s6, a01_s0 / s4 with the drive switch) PASS; tools/ios/build.sh device
  builds. Worktree ../extermination-port-t3 and branch c11-t3 removed. GSFRAME merged
  next (below); then TAKEOVERS, GLUE, OPTIONS, AUDIO, ROUTE.

## State (2026-10-02)
- **First level:** after C9 (PIXELS, AREALOAD, PAGELOADS) and C10/C10b/C10c: EM_NEW_GAME=1
  (3e9af67), the Codex aim/fire branch audited and merged (c899c5c), the aim camera
  (fc46140) and aim/fire live with em_weapon's stand-ins retired (1e6c771). The parallel workflow C11
  (build/workflows/first-level-parallel-c11.js, generated by make_c11.py; journal copy
  first-level-parallel-c11.partial.json) was STOPPED on 2026-10-03 for the user's compute
  limit (tracks in ../extermination-port-t1..t4, branches c11-t1..t4).
  Integrated so far: T2 LIGHTING (d47991a); port c11-t4 77139f4 (merge d788997): no
  first-level asset reads a capture (interaction.emis / background.embg from the disc's
  executed first frame; player.emdl reproduced whole; light cone re-baked); T1 A11FIX
  (merge c1fe03f); T3 AIMCAP (merge 332b27d); T2 UNITS (merge e8031d7): FIRST_LEVEL_AUDIT
  1b item 5 done (the indicator children's 001CACB0 -> 001CABA0 units, the area-title
  node 001C5930 on its own record, the sky grid walked with the grid program's
  translation; re-export effect_tables.emet and area_title.emat); T4 EXIT (port merge
  5682b32, audit 1b item 17): the level exit is live through the AREA01 arrival (the fan
  crossing, Roger's departure 0x828A10 with the movie E001.PSS, 001B0C60(1, 0, 4), the
  AREA01 sub 0 load, 0x1AE040 state 0's rebuild, checked by the level smoke's `exit`
  phase); the first level ends on AREA01's arrival frame (exit_01 f306) and every later
  AREA01 frame fail-stops at 0x1AE040 (level 2). Re-export module_loader/modules.emml,
  sfx_registry.emsr, script_walk_clips.emwc, movies/e001.mov and the AREA01 exports.
  T1 DAMAGE (port c11-t1 64383b0, audit 1b item 13): damage, death, the game over and
  the title after a death are original and replayed against the DAMAGE lane (side runs
  dmg_flame / dmg_crevice_fall / dmg_pit_fall, make test-level-smoke-damage). Re-export
  collision_knockback.emrg (export_collision_contact.py), effect_tables.emet,
  page_textures.emot, module_loader/modules.emml (screen module 0x27) and
  startup/game_over.emui (export_game_over.py). The title's load screen (dmg_05) stays
  missing for the OPTIONS step; the fan's hit (dmg_08) is not replayed yet.
  T1 BRANCHES (merge 3d482f6, audit 1b item 16) is merged too.
- **GSFRAME (c11-t2) merged on 2026-10-08** (port merge be2f04d; follow-ups 5e8884b, eb7c548):
  the Original profile's world frames and the load veil draw through the CPU GS model into
  the 512x224 field (Metal = the Enhanced profile's GPU renderer, EM_GPU_RENDERER=1).
  Resolution: the area consumer also sends AREA01 sub 0's room upload (001FF590(0xAC, 1),
  state 8) to GS memory; fb2 harness keeps both the GS field and main's AREA01 point;
  census section 1.62 (the branch's second 1.58), no status change, totals recounted
  (live 918). Semantic conflict fixed in 5e8884b: the level exit's departure movie faulted
  ("a world frame was recorded but never kicked"); the original's 001D1C10 restarts the
  list after 00203350, so em_frame drops the recorded world draws (em_gfx_gs_world_drop).
  Proof: fb2 full at the merge, AREA11 points unchanged (14 87.18 %, 13 55.92 %, 10
  15.96 %), 15_level_exit 98.57 % (GPU 47.41 %; new GS floor); level-2 phases PASS with
  the GS frame (a01_00..a01_02, a01_s3 / s6, a01_s0 / s4 with the drive switch; an AREA01
  field captured at a01_arrival+420 shows the world). Frame cost (EM_FRAME_TIMING
  newgame-control, load 5..7): in-level wall mean 8.1 ms, p99 12.1, 4-6 of 2,997 steps
  over (start-up, area load, first ticks; GPU 5). AREA01 ticks: 13.6 ms main-thread CPU on
  both renderers, 65 of 840 over the period with the GS frame (GPU 0): level-2 work.
  Re-export: tools/export_gs_memory.py (gs_library.emgm, STARTUP row 69; the game does not
  start without it), export_effect_tables.py then export_area01_water_effects.py
  (D_002531D0). Full verification once after it (receipts port build/gsmerge): all 339 other make test-*
  targets PASS, test-level-smoke-full (with the side, AIM, DAMAGE and BRANCH runs) and
  -ps2-drive PASS, test-fb2-pixels(-area01) PASS, newgame-control 9.599849. tools/ios/build.sh device
  builds. Worktrees ../extermination-port-t1 / -t2 / -t4 and branches c11-t1 / t2 / t4
  removed (all merged). Open (review 2 minor): d3d12 / Vulkan need field presentation
  before the Original profile starts there (today only with EM_GPU_RENDERER=1).
- **The remaining first-level steps, on port main (2026-10-08):** TAKEOVERS (163b5e2:
  every takeover is the player stage's own), GLUE (62e3666: the pad read, 001AFCA0,
  001AB790, 0015CF90 / 001B1190 / 001FC280 on their originals), OPTIONS (903eba7: the
  options screen, the memory-card screen, the title's LOAD GAME; data/memcard/slotN),
  AUDIO (2e5fa30: the sound driver on the game's field clock, the level smoke's sound
  check against the decomp's audio beats). Then **ROUTE** (dd7d000): the full verification set at 2e5fa30 PASS (all 349 make
  test-* targets, test-level-smoke-full through a01_arrival with every side run,
  -ps2-drive, the default target, cutscene skip, fb2 full unchanged, newgame-control
  9.599849, the level-2 phases, tools/ios/build.sh device; receipts port
  build/route_step/full/); one test repaired (test-area11-interaction-host's module
  list lacked OPTIONS' modules since 903eba7); census 1.67 re-measured with the edge
  recorder over the whole route and every side run (44 instrumented runs: 946 of 948
  live rows confirmed by a run, 001755B0 / 0021E9C0 bound but entered by no run; no
  status change); port FIRST_LEVEL_AUDIT section 1b re-made (18 items; status update
  "chain step ROUTE"), LEVEL_SMOKE's relaxed table re-read (every row holds),
  FIDELITY_FEATURES and LAUNCHER_OPTIONS updated. **New finding:** 001FBF50 (with
  001B15D0), 001CB5B0 and 00199C50 run their translations live only in AREA01 after
  the arrival while AREA11 runs something else for the same original (audit 1b item 7:
  one owner each). **Next (no recording needed):** the GS frame's overlay pass, status
  frames, 001DDE10 and the field phase (1b item 2), 001CB480's one owner and the
  duplicate owners (6, 7), the pool's free list (5), the fan's hit dmg_08 as a side run
  (10). **User decisions (2026-10-09):** an audio recording from a visible PCSX2 session
  is allowed (1), and so is using a memory card in PCSX2 for the slot / load / save
  paths (9; use a separate card file, never the user's own cards). The
  field-presentation and screen-position choices (3) were decided later that day: (a)
  and (a), port merge 3d403ac.
- **2026-10-09 (workflow wf_7fa526cc-b06):** (1) demo video build/video_compare/demo_hill/
  (New Game to the hill slide, 4,734 ticks recorded from the level smoke with
  EM_NEW_GAME=1 + EM_PS2_DISC_DRIVE_TIMING=1; PCSX2 vs port 4,345 of 4,346 ticks
  bit-exact in position and heading; port sound only). The original's audio did not
  record: PCSX2's Media Capture fails "Failed to load FFmpeg" (it needs libavcodec 62 /
  libavformat 62 / libavutil 60 / libswscale 9 / libswresample 6 = Homebrew's ffmpeg 8,
  which it does not find), and its menu items report disabled from background control
  (the End hotkey reaches it); ps2.py --media-audio is ready (074d87b, 4b5ab49). The
  user stopped a full-screen takeover: background control only. (2) presentation
  preview port build/presentation_preview/ (README.txt): field choice (a) is NOT fully
  stable as LAUNCHER_OPTIONS.md says (edges flicker one line per field; only the whole-
  picture bob of (b) is gone), (c) weave is calm when still and combs on motion; SCREEN
  ADJUST is -20..+20 per axis (DX = 636 + 5x, DY = 50 + 2y; direction inferred, not seen).
  (3) 001755B0 / 0021E9C0 explained: 001755B0 is the gait-3 stick-vs-facing test at the
  fall start and the 14.5..104 landing (a 0 gives the running landing, no 5-point hit);
  the dmg_pit_fall side run releases the stick a tick before the recording's 3-row pad
  lag, so its fall start sees gait 0 and never asks it (holding the stick 1-2 more steps
  would enter it; the fall-start rows are in no compared window). 0021E9C0 is fan r2's
  hit reaction (sound 0x154, rumble, clip 0x20 knock-back, 60-frame protection); no run
  is hit by the fan (the exit beat avoids its fast arm): a dmg_fan side run over the
  existing dmg_08 capture would enter it (52 entries). Stale: port PLAYER_FALL.md:447
  and FIRST_LEVEL_AUDIT.md:77 still call test_001755B0 untranslated; the
  em_options_original.c:545 comment swaps the Left / Right pad bits. (4) Cleanup: port
  build/ 13.1 -> 4.6 GiB, decomp build/ 17.5 -> 17.0 GiB (the rest is cited PCSX2
  captures); branch level2-draw-wip deleted; backup-local-work-ac0487b kept (062683f,
  a port-vs-decomp cross-reference tool, is not on main).
- **2026-10-09, the coverage step (001755B0 / 0021E9C0 entered by a run):** decomp
  bc49270 gives both readable C (byte-matched) and fixes their callers' C (func_00175900
  now byte-matched; 0017C580 / 00162DB0 / 001756E0 at 99.94 / 99.95 / 99.74). Port merge
  de2b1d4 (branch cov-2fn): a new side run dmg_fan replays dmg_08 row for row (0021E9C0
  52 times, as recorded) and found a port bug: the fan binding stored the hit's pending
  damage +0x224 in the player record's image instead of g.pd_pend_hp, so the hit dealt
  no damage (fixed); dmg_pit_fall holds the stick through dmg_07's pad lag and compares
  the fall start on rows 309..315 (001755B0 asked at row 313, result 0). Port f8f8019:
  the review's minors (the six history words; the old policy's fall start measured
  with a scratch hook, no longer inferred). Census 1.69: all 951 live rows entered by
  a run, no status change. Still open: 001755B0's two landing sites in 0017C580 need a
  new PCSX2 recording of a full-stick running landing (drop -104..-14.5); the 18
  verified-unbound rows; the unverified 001CB480.
- **Census (port FIRST_LEVEL_CENSUS.md, section 1.69; counts from 1.68):** 951 live /
  18 verified-unbound / 1 unverified (001CB480) / 0 stand-in / 0 missing / 434 boundary
  of 1,404 functions (the route's 1,195 through beat 15, the AIM beats' 114, the DAMAGE
  recordings' 45, the BRANCH recordings' 36 and the OPTIONS recordings' 14); 99.2% of
  non-boundary instructions live (the route's own 768 non-boundary rows: 750 live,
  98.9%); AREA01's 62 functions after the arrival are level 2 (census 3.26).
- **Later levels: paused by the user (2026-10-02, "stop checking ahead").** Levels 2-15 are
  recorded through AREA03's arrival (port SECOND..FIFTEENTH_LEVEL_ROUTE.md, decomp
  WORLD_GRAPH.md), their new functions translated standalone (em_area0x_*, em_level8..14_*)
  and their assets exported; every overlay is in C apart from a few NEARMISS; nothing of
  them is bound. Each level needs its own binding chain later.
- **Decomp:** 2159/2214, boot ELF and 19/19 overlays byte-identical (58ff8de);
  docs/FIRST_LEVEL_DECOMP.md, docs/LEVELS_DECOMP.md.
- **Tools:** side-by-side video comparison (decomp tools/video_compare/, docs/VIDEO_COMPARE.md).
  The PS2 side has the original's sound only on the fork pass (`--emulator fork`); the
  v2.6.3 pass stays silent (PCSX2 2.6.3 records audio only from its UI,
  docs/CAPTURES_AUDIO.md).
- **Policy and registries (user, 2026-09-27):** the original code is the oracle;
  hardware timing is not reproduced by default (disc at host speed, no slowdown,
  no CRT); the recorded disc-drive timing (C7 VOICELAT) becomes an optional
  switch, off by default (built: EmSettings.ps2_disc_drive_timing). Port docs/FIDELITY_FEATURES.md lists what the
  port reproduces (evidence + status); port docs/LAUNCHER_OPTIONS.md lists every
  launcher option and the decisions the user still has to review (field
  presentation). Future goals: a launcher; a PS2 compile target for the port's
  game code (test it in the ELF under PCSX2).
- **Decision (user, 2026-09-26): do not integrate ran-j/PS2Recomp** (GPL-3.0 static
  recompiler). Evaluated read-only: host-IEEE EE/VU0 floats, no runtime-overlay support,
  non-GS-exact rasterizer, disc-derived output with per-instruction disassembly comments, and
  linking or copying it would make the port GPL. Do not link, vendor, copy or run it, and do
  not read its runtime sources while writing port hardware code (clean-room).
- **Guards:** tools/check_no_disassembly.py in both repos. The asm bodies stay by the
  user's decision. Never stage while a workflow chain's committer is running (the index
  is shared).
- **Level 2 (AREA01) on the side** (user, 2026-09-25; rules in memory
  `level2-side-track`: new files, decomp overlay sources, ignored build/ only, never the
  port's live files while a first-level chain runs):
  - Phase 1 done: original route recorded (`tools/route_capture.py` group `a01`,
    `build/s87/route_a01/`), census delta (`route_census.py a01-delta`: 154 new
    functions, 89 main line), overview (`tools/area_overview.py`), overlay matching
    (bdd40fb: 33 of 41 byte-identical C). Docs: port `docs/SECOND_LEVEL_ROUTE.md`,
    `docs/AREA01_OVERVIEW.md`; FINDINGS "AREA01 route capture" section.
  - Phase 2 wave 1 done (2026-09-26): port e21bd95 has 90 standalone translations of the
    main-line new functions (overlay 14, math 30, render 21, sys 25) and the AREA01 asset
    exports (assets/area01/), each oracle-tested, not bound; decomp 07c4e32/837d548 corrected
    9 NEARMISS bodies the lanes found wrong. Mutation sweeps were closed out on named
    survivors (they did not converge). Next: the 65 side/exit-only new functions.
  - 2026-09-28: AREA01 overlay at 37 of 41 functions linked from C (3 NEARMISS
    jump-table dispatchers: text and tables byte-identical, blocked only on
    tools/overlay/link_overlay.py placing compiled .rodata at link + 0x40; details
    docs/AREA01_OVERLAY_C.md). New AREA01 side beats a01_s4 (east room, save
    terminal), a01_s5 (control-room duct, healing pickup); the north room is
    unreachable on the first visit (its bridge lowers only on a return).
- **Level 3 = AREA00** (AREA01's shaft door exits to AREA00 sub 0 entry 0), 2026-09-28:
  overlay fully linked from C (33 byte-identical + the entry pad; 0 NEARMISS),
  AREA01's too (41/41; the overlay link now pins compiled jump tables,
  tools/overlay/jt_pin.py). The AREA00 route is recorded to its progression exit
  (a00_00..a00_10, port docs/THIRD_LEVEL_ROUTE.md): raised ferry deck, cab roof,
  container stack, crate tops, a one-way duct into the north-east room, its switch
  (D_0081075D), crates blocking door [51], then back through the shaft door, which
  returns to AREA01 with D_0081075E = 0xFF (the AREA01 bridge lowers: the north
  room and AREA02 lie beyond). Game order so far: AREA11 -> AREA01 -> AREA00 ->
  AREA01 (revisit) -> AREA02. Census: AREA00 runs 141 functions the first two
  levels never ran (76,048 bytes: 128 main line, 13 in the arrival back in
  AREA01); the AREA01 room beats add 20 (AREA01 total new: 174).
- **Level 4 = AREA01 revisit + AREA02** (2026-09-28): recorded to AREA02's exit into
  AREA04 (port docs/FOURTH_LEVEL_ROUTE.md: a01r_00..03, a02_00..05, side beats). The
  revisit plays a new ~6,900-frame cinematic (script 0x82AD90), gives item 0x20 and
  spawns six creatures; the lowered bridge leads to door [16] and AREA02 sub 1.
  AREA02: switch [31] starts a rail car (lethal if you stay on the rails), a ladder
  escape, a ledge climb with bug grabs, battery panel [24], door [25] to AREA04.
  Census: 111 functions new (a02_delta.json). AREA02 overlay: 15 of 17 functions
  link from C (008254E0 NEARMISS only because fill_overlay cannot absorb its
  trailing pad piece), docs/AREA02_OVERLAY.md. AREA00 phase 2 committed (port
  037e8b6). Next: AREA02/revisit phase 2 translations, AREA04 (level 5).
- **Level 5 = AREA04** (2026-09-28): recorded to its exit (port docs/FIFTH_LEVEL_ROUTE.md);
  overlay in C (31 of 32 match; all 31 non-pad functions link from C since the
  fill_overlay multi-.text fix). Level-4 phase 2 committed (port
  em_area02_*, em_area01_revisit*); AREA02 overlay 16/16 non-pad functions link from C.
  Possible next: AREA22 (door [37] path; FIFTH_LEVEL_ROUTE.md open items).
- **Level 6 = AREA22** (2026-09-28): a short connector (overlay = entry pad + one
  init; everything else is boot code); recorded to door [8] -> AREA01 entry 6, the upper
  floor (port docs/SIXTH_LEVEL_ROUTE.md); 11 new functions. Next: AREA01 upper floor ->
  door [19] -> AREA06 (to be established). Item 0x23 (AREA22's card reader key) comes
  from AREA04's NPC behind locked door [45] (not played).
- **Level 7 = AREA01 upper floor + AREA06** (2026-09-28, port docs/SEVENTH_LEVEL_ROUTE.md):
  a running jump crosses the upper-floor gap; door [19] -> AREA06. AREA06: beam, crate,
  room, keypad (sets AREA04 door [45]'s lock bit D_00810845 bit 5), beam collapse into
  the pit; exit door [3] (to AREA16) needs D_00810847 bit 2, whose only writer found is
  AREA15's overlay. Story order after AREA06 is open (AREA04 door [45] -> NPC [2] -> item
  0x23 -> AREA22 reader/door [10], or AREA15 first); no way out of the pit was found.
  AREA06 overlay: 9 of 10 functions link from C (00823B10 NEARMISS, a 12-byte copy).
  Census: a01u 7 new, a06 32 new. AREA22 phase 2 committed.
- **Level 8 = back through AREA06 -> AREA01 -> AREA22 -> AREA04 -> the lift -> AREA13**
  (2026-09-29, port docs/EIGHTH_LEVEL_ROUTE.md; the code-derived door/lock/flag map is
  decomp docs/WORLD_GRAPH.md, each edge marked played or inferred). AREA04's lift button
  [54] (001BC960, BM) also accepts counter 0x12 = 0x10 with D_008106C0 null, so the
  creature fight is not needed; beat a04b_04_lift rides to AREA13 entry 0 (recorded to
  arrival only). Census: a06b 5, a01v 3, a22b 0, a04b 45 new functions. AREA15 and
  AREA16 overlays in C (26/30 and 27/32 byte-identical; 7 NEARMISS in docs/NEARMISS.md);
  the D_00810847 bit-2 writer is AREA15's function at runtime 0x824B40. AREA06 phase 2
  done (port em_area06_port*: 39 rows, 27 translated + 12 reused; AREA06 exports). Three
  decomp C bodies corrected (00219870, 00169250 NEARMISS; 0021A440's prototype), FINDINGS
  "NEARMISS body corrections from the round-7 AREA06 lanes".
- **Cutscene skip crash fixed (port 898a7c2, 2026-09-29):** op18's landing stores -1 in
  player +0x20C and 0015BA50 then reads D_00248C98 row -1 (0.0 in the ELF); the port
  refused row -1. EMCR v2 exports rows -1..458; tools/test_cutscene_skip.py compares the
  opening / beats 0..2 / Roger skips with PCSX2 captures (traces kept in
  build/startup-reference/cutscene_skip/). Users must re-run
  tools/export_player_tables.py. After chain C9 finishes, apply
  build/workflows/skipfix_c9_files_for_lead.patch (Makefile target test-cutscene-skip
  and a FIDELITY_FEATURES entry; reword its beat-0 note: position identical, facing
  one turn step off). Open: the fade substate's 3->2 step is one frame late in the port;
  beat 0's promotion lands 11 frames after arming vs the original's 13.
- **Codex aim/fire work (2026-09-29):** its three commits were audited and brought onto
  port main file by file (c899c5c), then superseded by AIMLIVE (1e6c771); the branch
  codex/aim-fire and its worktree were deleted on 2026-10-09 (user decision).
- **Not started (planned round 8, held for the user's review):** the first level's own
  AREA11 overlay is still mostly assembly in the decomp (23 of 26 functions; the flame,
  the security gun, its cable, the fans) — decompile it and cross-check each function
  against its port translation; AREA13/AREA19 overlays in C; AREA13 capture from the
  lift to its exits; the eighth level's 53 translations. Script:
  build/workflows/levels-8-9-round8.js (not run).
- **Systemic extraction label shift (A22ASSETS finding):** tools/extract_data.py and the
  area exporters label nested-block files without the resident offset (+0x14), so some
  level-zone labels/splits are wrong (bytes are right); to fix across exporters.
    It does not affect the exports the AREA01 arrival reads (port chain C11 EXIT: those
    are byte-checked against the captures).
  - Port flags for binding: the em_actor_cells bit-29 blocker is resolved (port C11
    EXIT: the uid 0 word's bit 29 is the EE uncached RAM mirror, and em_actor_cells now
    accepts area01_cells.bin); em_coll_segment_walkers still returns -1 on 0019D770's
    no-span path (FINDINGS), which the arrival does not reach.
  - Phase 3 (after the first level is done): an AREA01 binding chain.
- **Next:** the Original profile (exact 512x448 GS framebuffer, 4:3) and the
  framebuffer-compare harness, EE-float harmonization of the older oracles.

---
MATCHING-WORKFLOW REFERENCE (§1-§13). Pre-s87 text kept as the reference for the
