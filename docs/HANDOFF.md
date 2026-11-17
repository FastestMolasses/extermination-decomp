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

## Current state (2026-11-16, resumed)
The user asked (2026-11-02) to port every remaining area and to record Claude's own
guided run of the whole game on the original as one continuous chain
(docs/FULL_RUN_PLAN.md; tools/record_guided_run.py; kept chain build/guided_play/;
headless allowed since 2026-11-16; nothing from the user's takes). Done: the six areas'
static exports, overlay state and shared boot code; AREA00 sub 2; AREA14 (port 382282c5:
em_area14_overlay, beats k01_02..k01_05 pass from their cards; k01_01 fails on vitals
only, rand-dependent); the guided run's g01..g20 (exact, title to CP20: AREA03 sub 1 entry 0 through door [44];
dog tags 5, 4, 1, 12, 3; FULL_RUN_PLAN sections 12..16). The plane (AREA18) and
AREA17 are not recorded. Pipeline (docs/PIPELINE_PERF.md): decomp build 8 jobs (~3 min),
verify_all ~1.5 min, port `make -j8 INC=1`, `tools/worktree_link.py`; this HANDOFF and
docs/INDEX.md slimmed; the orchestrator playbook is the skill
`.claude/skills/orchestrator/SKILL.md`. Guided chain at g62 (GUIDED-41, FULL_RUN_PLAN section 43: AREA16 sub 1 mapped, nothing registered: the bed room by the west stairs and door [3], the recharger 0 -> 48; [11] is the hydraulic booth east of the tank (walking onto its 0x50 floor at (391, 243) starts the event; with charge 0 it stalls after the ride up, so retry with charge 48); the vaccine platform is not reached (the 0x3B ladder tops out at y 163); next: the booth with charge 48, then out by sub 0 [7]); GUIDED-40 ( FULL_RUN_PLAN section 42: g61_area16_water kept (2,788 ticks, exact); S35 (2) registered and recorded as s35b_area16_sub1 / g62 (4,517 ticks, exact): the panel [2] Used from x 455 with one press (the tendril pair by the slider [3] lashes a player who lingers about 20.4 away; the worm pad's box holds g61's end, so the walk leaves it at once), the whole charge 48 -> 0, recovery B in the launcher room, the corridors west, the slider [1]: AREA16 sub 1 entry 0 at 50 / 44; missile launcher C is out of reach (the machine's skirt stops the player 13.1..13.4 from it on every side), left; next S35 (3) in sub 1: the grid first, the vaccine g[7], the bed, the recharger, [11]'s event, then back by sub 0 [7] to AREA06 entry 3); GUIDED-39 (FULL_RUN_PLAN section 41: AREA16's water barrier read from the overlay C (counter 0x33: the pipe cut by the light melee in the current, the cooling unit's Use, one melee on the ice) and solved; registered s35a_area16_water / g61 (the barrier, three curtains, the pod: 2,788 ticks, AREA16 sub 0 (446, 200, 229.7) at 55 / 44, straight-scouted; record g61 next, then S35 (2): the panel [2] walked guarded, launcher C, recovery B, sub 1 and [11]'s event, back by [7]); GUIDED-38 kept g60_area06_area16: 1,763 ticks, exact, AREA16 sub 0 entry 0 at 65 / 44, 59 takes, 150 chapters over 2:31:43; GUIDED-37's g60 mismatches were an outside write to the controller during the live tries (a held stick read as released for a tick, not in input.log), not the route: guided sessions now unbind [Pad1] and a `pad.now` tripwire ends a try on any such write, FULL_RUN_PLAN section 40; GUIDED-37 kept g59_area01_area06: 1,754 ticks, exact); GUIDED-36 (FULL_RUN_PLAN section 40) solved B5 from the code: the fallen beam (cell hull uid 0x24, record [30]) lies across AREA06 sub 1's pit and its east end meets the east slope, so a slide off the NE pad's west edge lands on its top; along it, down into the pit, round the box, the slider [1]: registered s34b_area06_area16 / g60 (1,763 ticks, AREA16 sub 0 entry 0 (305, 175, 515.9) at 65 / 44, one hit on the beam and recovery A spent; straight-scouted; record g59 then g60 next, then AREA16). Before it GUIDED-35 (FULL_RUN_PLAN section 39) registered s34a_area01_area06 / g59 (the gap jump, the catwalk, door [15]: AREA06 **sub 1** entry 0 at 50 / 44, 1,754 ticks, straight-scouted; record it next) and found B5: AREA06 sub 1 has no beam, the north pit is a trap (rubble, arcs), the slider [1] to AREA16 is reached only from the west floor (how is open). Before it (GUIDED-34 recorded g56 8,715 ticks, g57 6,552 ticks and g58 6,178 ticks, all exact on try 1: AREA01 sub 1 entry 6 at 50 / 44, tags 13, shells 7; 57 takes, 148 chapters over 2:30:44; next S34); before it GUIDED-33 (FULL_RUN_PLAN section 38) found the GUIDED-31 scout mismatch was `scout --save`'s take-boundary procedure (run to the vsync: the next input lands a vsync late), not the fork; `scout --save-exact` now saves beat boundaries that continue exactly; it registered S33, three segments straight-scouted end to end: s33a_area15_cindy / g56 (the tower, door [50], Cindy takes the disk, door [14]: AREA19 sub 1 entry 4 at 55 / 20, 8,715 ticks), s33b_area19_area04 / g57 (the tower down, door [25], AREA03 by the lift, doors [13] / [24]: AREA04 sub 1 entry 2 at 50 / 20, 6,552 ticks), s33c_area04_area01 / g58 (the two jumps, door [43], AREA22, door [8]: AREA01 sub 1 entry 6 at 50 / 44, 6,178 ticks); dog tag 11 deferred to the S34 pass by AREA04's lift [57] (AREA13's hatch [63] is the only way in); next: record g56..g58, then AREA06 -> AREA16. Before it (GUIDED-32 kept g53_area03_tag7 5,360 ticks, g54_area03_tag10 3,322 ticks and g55_area03_area19 2,642 ticks, all exact on try 1: AREA19 entry 0 at 55 / 20, tags 13, shells 7; FULL_RUN_PLAN section 37; next tag 11, AREA15, tag 8). Before it GUIDED-31 (FULL_RUN_PLAN section 37) registered S32, three segments straight-scouted end to end: s32a_area03_tag7 / g53 (the passage, the duct, door [26], the corridor's and the block's leapers shot asleep / on approach with no hit, the box, dog tag 7, the curtains, the slider [29]: AREA03 sub 2 entry 0 at 65 / 20, shells 7, 5,360 ticks), s32b_area03_tag10 / g54 (round the block for dog tag 10, the slider [5], the corridor west, door [25]: AREA03 sub 0 entry 0 at 60 / 20, tags 13, 3,322 ticks), s32c_area03_area19 / g55 (Section D, the car boarded through its doorway ahead of three leapers, the ride: AREA19 entry 0 at 55 / 20, 2,642 ticks); next: record g53..g55, then tag 11 and AREA15. Before it (GUIDED-30 kept g51_area02_area04, 6,113 ticks, and g52_area04_area03, 2,897 ticks, both exact, no hit; AREA03 sub 1 entry 0 at 85 / 0; FULL_RUN_PLAN section 36). GUIDED-29 (FULL_RUN_PLAN section 36) registered S31 (3) s31c_area02_area04 / g51 (the vaccine solved: one Cross from (93.8, -270.1) facing -x, the old refusal was the clip-0 wait; the bed 100 / 0; the duct, over the car, door [25]: AREA04 entry 0 at 85 / 0, 6,113 ticks) and S31 (4) s31d_area04_area03 / g52 (B1 still up from g20: the lift, the pillar, the balconies, the jump, door [44]: AREA03 sub 1 entry 0 at 85 / 0, 2,897 ticks), both straight-scouted; next: record g51 / g52, then tag 7 and tag 10 in AREA03. GUIDED-28 (FULL_RUN_PLAN section 35) kept g49_area11_area01 (5,181 ticks, exact, AREA01 sub 1 entry 4, 55 / 46) and g50_area01_area02 (1,237 ticks, exact, AREA02 sub 1 the supply room at (78.1, 0, -225), 55 / 46, tags 11), both SCENES-labelled. GUIDED-27 (section 35) had registered S31 (1) and (2) (the pipe climb, the crevice jump, the east tower, the tower jump, the exit fan; then the bridge north and entry 3's east door); open: the vaccine g[1] in the store behind door [9] (Use refused from the east), then the bed. Before it GUIDED-26 (FULL_RUN_PLAN section 34: g48_area17_cable kept, 26,830 ticks, verify exact, AREA11 entry 3 at 55 / 46, tags 11, shells 14, napalm 4, program disk and harness held, SCENES labelled; next S31 from AREA11 entry 3: tags 7, 10, 11, then tag 8 before AREA20 [32]). Before it GUIDED-25: S30 (3) scouted and registered as s30c_area17_cable / g48_area17_cable. The outer ring lies outside the roof's 0x51 boundary wall. The way east is the Major's bridge: step onto the disc's east panel, then [34]'s scene, the bomb, the console [36] in the booth (recovery A g[5] there), the harness, dog tag 15, and the cable pad (510, 204.5) to AREA11 entry 3. That cable press is the point of no return. Next: dry run, take, SCENES labels, then S31. Before it GUIDED-24, FULL_RUN_PLAN section 33: g47_area17_roger kills Roger with six searched shells (five x5) fired from the disc as he charges in after each knockdown, one missile hit, then his knife and dog tag 14: 55 / 46, shells 14, rifle 120, no recovery item, tags 10; next S30 (3): the outer ring walkway east (the disc reaches the east ring only by 3-wide beams), tag 15, recovery A g[5], [34], the harness, the cable ride, [38] (verify the knife and tags 14 / 15 first). Before it GUIDED-23, FULL_RUN_PLAN section 32: the fork-back to g42 kept as g43_area14_area18, g44_area18_area14 (rifle refill 120, shells 20) and g45_area14_area17 (S29 with a 150-tick cabin wait), then g46_area17_ramp (S30 (1): the intro skipped, the ring, the ramp, one recovery A): 35 / 46, shells 20, rifle 120, recovery A 1, Roger 1,000. The x5 shell is solved (pre-aim hull record 1 from 30, search record x extra aimed ticks: 3 of 3 shells took 175); the fight dies on the ramp (missile knockback off the edge, Roger 475): next make the OUT phase safe, more health (g[5] / g[0]), bake `_g48_fight` (section 32's plan). Before it GUIDED-22, FULL_RUN_PLAN section 31: the ammunition fork-back from g42 scouted end to end, no take kept: the way back into the plane costs one beast hit (wait 200), AREA18's refill 00159970 fills the rifle to 120 (Left, Cross at its prompt), shells g[4] and recovery A g[2] are in boxes; the line reaches AREA14 at 35 / 46 with shells 20, rifle 120; next: scout S29 from there, register the segments, fork to g42 and record g43..g45, then S30 (`_g46_skip` / `_g46_ring` written, untested). Before it GUIDED-21, FULL_RUN_PLAN section 30: Roger scouted from g43, no take kept: START skips the intro; the disc is reached only by two ledge climbs, the north arc and a ramp; the rifle has 80 rounds in all; shells at 50 never count x5 (35), but from 18..26 R2 shells at the high cores (bones 25 / 15) took 210 while the bite also landed (-25, aimed 8 ticks late); shells + rifle without x5 stay under 1,000; next: aim at a high core before his windup ends (lead 1), then the flamethrower or a fork back for ammunition. Before it GUIDED-20, FULL_RUN_PLAN section 28: S28 (2) and S29 kept as g42_area18_area14 and g43_area14_area17 (AREA17 entry 0 at 70 / 46). g42: the dash takes item 0x28 with a second Use, gunner [5] is passed, the way back walks off the north deck into the trench and climbs in again, and the crate jumps start where each landed; AREA14 at 70 / 46 with Gary's bomb; g43: [6]'s Use point reached along z 1210 (an object the EMCL lacks stops the walk at x 260); g43 ends on [6] before AREA17's load; the intro runs ~3,650 ticks, then Roger attacks at once (idle: dead in ~2,700 ticks); next S30, Roger: read 00133E30's states and hit intake first, section 28). Before it GUIDED-19 (FULL_RUN_PLAN section 27: six AREA18 scouts from the old g40 (100 / 66) all reached the infection latch past item 0x28 (the bulkhead jump never clears it; the bugs at 5 units took no damage from the shotgun or the melee), so the chain forked back to g39: g40_area14_booster slides the ramp east of the plateau onto booster A g[8]'s ledge (steered due west from the chute's top) and uses it (100 / 36), then the valley, the climbs and the face again; g41_area14_area18 is S28 (1) replayed with a new plane wait (200): AREA18 entry 0 at 100 / 36; the old g40 was deleted after its replacement was verified; next S28 (2) from g41 (section 27 lists the fixes). Before it GUIDED-18 (no take kept: AREA18 read from its live grid and scouted, FULL_RUN_PLAN section 26: the slide, gunner [6] by the shotgun with no hit, the crate and the south deck, the jump north and the way out by the crates up the ramp all work; the open blocker is the north deck's east part, where gunner [5] and three bugs drove infection to 96..100 in every try; next: the jump over the bulkhead (section 26 lead 1); AREA14's CC3 key items are not needed. Before it GUIDED-17: S27 (2), (3) and S28 (1) kept as g38..g40: dog tag 2 by one Cross where the walk stops (the old tries timed out waiting for idle clip 0; outdoors the player plays the cold clip 20), the face, booster A g[2] used (100 / 66), recovery A g[4] / g[6], then the plane: the pit is fenced by 0x53 walls and the panel 1531 is 0x50 (never solid), but the hull walls (0x51) stop at the cabin floor (y 705), a 15-unit ledge from the ground, so a ledge climb into the cabin and the cargo ramp reach 00190F20's XZ quad: AREA18 entry 0 at 100 / 66, FULL_RUN_PLAN section 25; next S28 (2): item 0x28 in AREA18 (Gunners, bugs; survey in section 25), back to AREA14 entry 1, S29; GUIDED-16 / -15: sections 24 / 23); the byte-matching model trial
(build/match_ab/: haiku 0 of 15 matched; sonnet and fable pending).
Guided-run timeline (lane TIMELINE, FULL_RUN_PLAN 8.8): every take writes `timeline.json` (beats with
ticks and a plain objective each, events: places, pickups, movies, scenes, fights) for the video's
captions and chapters; g01..g40 backfilled (38 exact re-runs, g08 derived);
`record_guided_run.py timeline gNN` / `chapters`.
Next: AREA18/17 once recorded; fork batched step (PIPELINE_PERF P2); quiet tool output;
take checks without the render path.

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
