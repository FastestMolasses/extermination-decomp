# Full run plan: one continuous guided play, New Game to the end of the credits and the clear save

Lane PLAN, 2026-11-02. Target: SCUS-97112, boot ELF SHA-256
`ee052236783e7d3e865754d3ff9fee71290addeb7d146c86caa7ff2724d1e17a`.

**Status (2026-11-16, lane GUIDED-18: AREA18 read and scouted, no take kept; the way out of the plane found, the north deck is the open blocker, section 26; AREA14's CC3 key items are not needed. Before it lane GUIDED-17: S27 (2), (3) and S28 (1) kept as g38..g40: dog tag 2 by one Cross where the walk stops, the 0x33 face, booster A g[2] used (100 / 66), recovery A g[4] and g[6], then into the plane by a ledge climb onto its cabin floor and down the cargo ramp into 00190F20's quad: AREA18 entry 0, section 25; before it GUIDED-16: S26 (4) and S27 (1) as g36 / g37, section 24; GUIDED-15: S26 (1)..(3) as g33..g35, section 23; GUIDED-14: B3 and the boss read, section 22; GUIDED-13: S25 as g31 / g32, section 21): the chain holds g01..g26 and g28..g40 (title to AREA18 entry 0; exact, all hidden from g02 on; g27 was kept and then abandoned by a fork back to g26) at 100 / 66, charge 48, shells 20, napalm 4, recovery A 2 / B 0, boosters 0; items 0x19, 0x0F, battery 24 (C64 0x1D) and missile launcher B (C64 0x0D) held; dog tags 5, 4, 1, 12, 3, 13, 6, 9, 2; flag 0x2C = 1, CC3 0x15..0x17; next S28 (2): AREA18 (item 0x28 g[1] at (521.3, 153.1, 184.4) beside a Gunner 0x147390, section 25's survey), back at x <= 285 to AREA14 entry 1, then S29 ([6] -> AREA17). Dog tags 7, 11, 10 are deferred; B1..B4 and the plane are crossed. Lane GUIDED-1 (2026-11-04) built the driver (section 10).** Revised 2026-11-02 (same
day): survivability (section 3), deletion of unused recordings, pauses and hidden takes (8.7). A later lane records it
(the emulator was busy with a capture lane while this was written). This document is the route
from New Game to the ending credits as ONE continuous play on the original, what each stretch
needs, the code facts behind each gate, where our captures already walked it, the 15 dog tags
and the knife, the completion save (the run ends when the credits finish), and how the scripted run is
recorded so that it plays in the port exactly like the user's own takes.

In-game text is described, never quoted (the area names below are paraphrases of the title
cards). Positions are world units, yaw is the player's +0xC4 (X = sin, Z = cos). Actor indices
`[n]` are the registry indices of WORLD_GRAPH.md section 6; `g[n]` a deferred group's record.
Items: `C64 0xNN` is the inventory byte D_00810C64 + 0xNN (take family 0), `CC3 0xNN` the
key-item / document array D_00810CC3, `CB8` the maps (FINDINGS "ITEM PICKUP SYSTEM FULLY
DECODED" section 5).

## 0. Rules of the run (user decisions, 2026-11-02)

1. **One continuous play from New Game.** No restart from a save, no constructed start, no
   memory write. The earlier beat-by-beat route (each beat from its own start card) looked
   disjointed to the user. The run may *save* (the game's own save screens) but never loads.
2. **Two recordings.** The user records a full game with their own pathing
   (`tools/record_original_play.py`, `build/human_play/`). We record our own scripted, guided
   run (this plan) in a separate folder (section 8).
3. **The guided run is 100% Claude.** Nothing is taken from the user's recordings: no pad
   input, paths, timings or positions copied or derived from `build/human_play/**` (run1,
   test1 or any later take), nor from the port's playbacks of them (`build/takes/**`). Allowed
   sources: our own scripted route recordings (`build/fork_refs/**`), the route docs' measured
   paths, the beat functions and path constants of `tools/route_capture.py` /
   `record_level_routes.py`, our code reads, and public guides (as leads). Section 8.6 says how
   the driver enforces it.
4. **Visible play.** The user watches the run as it is played: a visible fork window at normal
   speed (59.94 Hz) with sound, the window's own keyboard and controller inputs off. This is an
   exception to the hidden-only launch rule granted by the user for this run, as
   `record_original_play.py` documents for the user's own takes. Only the exactness check (the
   hidden replay of each take) stays hidden and fast.
5. **Every dog tag and Roger's knife**, then the ending and the completion save on the run's own
   card; the run ends when the credits finish (user, 2026-11-16: no New Game+ stretch; the final
   take's card, its card_end.ps2 with the clear save, is the user's NG+ test save: never delete it).
6. **Deaths are not part of the kept run.** A death, a missed jump or a soft lock is a failed
   try of that segment; the segment is retried from the previous take's end state (section
   8.4), or the chain forks from an earlier kept take (section 3.6). The continuous chain only
   has to be continuous, not first-try. Recordings that do not end up in the chain (failed
   tries, abandoned branches) are deleted (section 8.3); only the kept chain stays.
7. **Survival first** (user, 2026-11-02): the earlier recordings took too much damage and did
   not answer threats; section 3 is the plan for that, and every stretch has a floor and a
   fallback (3.6).
8. **Pauses and headless takes** (user, 2026-11-02): the run pauses at take boundaries so the
   emulator can serve other lanes, and any take can be played hidden with the same gameplay
   (section 8.7).

Evidence marks per stretch: **played** (a route beat of the port's `*_LEVEL_ROUTE.md` walked
it; its paths are reusable as waypoints), **played: constructed** (walked only from a
constructed start; waypoints reusable, the state is not), **unplayed: code** (our C, the world
graph or a grid read covers it), **unplayed: guide** (only a public guide covers it; a lead,
not evidence). The guide used is the GameRevolution walkthrough,
<https://www.gamerevolution.com/?p=30320> (paraphrased briefly, never copied).

## 1. Area map: AREA number -> in-game place -> the guide's section

The title card draws D_002671C0[D_00289B40[area] + sub] (SCENE_COORDINATOR_DESIGN.md #30;
STATUS_UI_LEFTOVERS.md 2.6). Read from a fork snapshot's RAM (a07b's eeMemory.bin; the table is
the same in every area): D_00289B40[area] holds the base index in its low half. The strings
are paraphrased here.

| Area / sub | Title card (paraphrase, table index) | Guide section(s) | Our route |
|---|---|---|---|
| AREA11 | the base's rear entrance (26) | Rear of Compound; its second visit | FIRST |
| AREA01 s0 / s1 | the tunnel, area B (3, 4) | Section B; the drawbridge on the Underground Tunnel trip | SECOND, FOURTH, SEVENTH, EIGHTH, EIGHTEENTH |
| AREA00 s0 / s1 / s2 | the tunnel, area A (0..2) | Section A; s2 = Section A's boss and Security Room | THIRD; s2 constructed only |
| AREA02 s0 / s1 / s2 | the tunnel, area C (5); a supply room (6); area C (7) | Section C (s0 / s1); the Underground Tunnel trip (s2) | FOURTH, EIGHTEENTH |
| AREA04 s0 / s1 | storage and the level-1 lab's security (11, 12) | Underground Storage / LV1 Lab, its second and third visits | FIFTH, EIGHTH, SIXTEENTH .. EIGHTEENTH |
| AREA22 | the command centre's corridor (40) | (the way to the Control Tower) | SIXTH, EIGHTH |
| AREA06 s0 / s1 | the command centre (14, 15) | Control Tower; the drop to Maximum Security | SEVENTH, EIGHTH |
| AREA13 | the base's main compound (28) | Front of Compound | NINTH .. TWELFTH |
| AREA19 s0 | the water filtration plant (36) | Underground Water Filtration Plant | TENTH, TWELFTH .. FIFTEENTH |
| AREA19 s1 | the ground facility of building B (37) | the guide's "Residential Area" (B Wing's ground floor, the truck) | THIRTEENTH .. FIFTEENTH |
| AREA15 s0 / s1 | building B: infirmary and bar (30); roof (31) | B Wing, both visits | FOURTEENTH, FIFTEENTH |
| AREA03 s0 / s1 / s2 | the tunnel, area D (8); the level-2 lab's access way (9); its security (10) | Section D | FIFTEENTH .. SEVENTEENTH |
| AREA07 s0 / s2 / s3 | the level-1 lab: research labs, security corridor, restricted area (16, 18, 19) | part of the guide's Storage third visit (the first detonator) | SIXTEENTH, SEVENTEENTH |
| AREA08 s0 / s2 / s3 | the level-2 lab: the same three (20, 22, 23) | LV2 Lab (the second detonator) | SIXTEENTH |
| AREA14 | the power reactor area (29) | Power Plant | constructed only (k01_02 arrival) |
| AREA18 | the military transport plane (35) | Power Plant (the plane, Gary's bomb) | none |
| AREA17 | the power reactor building's roof (34) | Power Plant (Roger's fight, the cable) | none |
| AREA16 s0 / s1 | maximum security: corridor (32), lab (33) | Maximum Security Area | none |
| AREA20 | the secret dock (38) | Secret Naval Port | none |
| AREA21 | the hovercraft (39) | Hovercraft, Origin | none |

Every hypothesis of the brief holds except two refinements: the Control Tower is AREA06 (the
command centre; AREA22 is its corridor), and AREA00 sub 2 and AREA14 are confirmed, while the
guide's "Residential Area" is AREA19 sub 1 (building B's ground facility), not AREA15.
"Underground Tunnel" in the guide is the umbrella for AREA00..03 (the cards call them tunnel
areas A..D).

## 2. The route, stretch by stretch

Each stretch ends at a **checkpoint** (CP): the tick (main-loop counter 0x70003B64) at the end
of the take that closes it, with area bytes D_00810700..02, health, infection, charge and the
item bytes, recorded in the chain's `chain.json` (section 8.3). A checkpoint is a place in the
continuous run, never a load. Stretches S01..S19 reuse played paths; from S20 on the run is
unplayed.

### Part A: the first half, as recorded (S01..S19)

**S01 Title -> New Game -> first control (AREA11).** From the fork's title state
(`build/startup-reference/fork-states/slot01_title/state.p2s`, the start every take uses), New
Game, the opening and its movie, control. Played: the C10 pass `dmg_04_new_game` and the port's
`newgame-control` check cover this flow; the beats of S02 start from save state 04 (first
control), so S01 itself must be driven fresh from the title. CP01 first control.

**S02 AREA11, the rear entrance.** FIRST_LEVEL_ROUTE.md beats 00..15: the battery (item 0x1B,
the 6-gauge pack), the panel and the elevator, crates, the slide, the truck, the fence door,
the cage roof (Roger), the crevice, the east tower, Roger's encounter, the exit to AREA01 entry 4
(0x823C40). Take the pickups the BR pass (CAPTURES_C10.md) recorded: the ledge ammunition, the
map, the magazine, the cage key, the yard and tower ammunition (C64 0x10 g[5]; healing C64 0x1E
g[1], g[3], 0x1F g[2]). Played. CP02 AREA01 arrival.

**S03 AREA01 sub 0, tunnel B.** SECOND_LEVEL_ROUTE.md a01_00..a01_07 plus the side items
(a01_s0..s7: the NPC's talks, the control room's items, the duct). Played. Exit to AREA00 entry 0.

**S04 AREA00 subs 0 / 1, tunnel A.** THIRD_LEVEL_ROUTE.md a00_00..a00_10 (the padlock, the cage
terminal that moves the train, the ferry deck, the duct, the switch) back to AREA01. Played.

**S05 AREA01 -> AREA02, tunnel C and the supply room.** FOURTH_LEVEL_ROUTE.md a01r_00..03 (the
event gives C64 0x20; the bridge crossing sets flag 0x08), the bed a02_s0 (C64 0x20 used:
infection to 0), a02_00..05 (duct, switch, ladder escape, the wreck, the panel [24] with the
charge: D_00810843 bit 3), door [25] to AREA04 entry 0. **Dog tag 5** on the y-15 platform (section
4). Played except the tag. CP05 AREA04 arrival.

**S06 AREA04 sub 0, storage (first visit).** FIFTH_LEVEL_ROUTE.md a04_00..05 (door [40], the
console [69] that rolls the reel, back to the hall, the conveyor, door [37] to AREA22). Played.

**S07 AREA22 -> AREA01 upper floor -> AREA06.** SIXTH_LEVEL_ROUTE.md a22_00..02;
SEVENTH_LEVEL_ROUTE.md a01u_00..02 (the gap jump, the catwalk event, door [19]). Played.

**S08 AREA06, the command centre.** SEVENTH_LEVEL_ROUTE.md a06_00..03 (the beam, door [2], the
keypad: D_00810845 bit 5), then **not** the beam's collapse (a06_04: its pit's door [3] needs
D_00810847 bit 2, which comes only in Part C); back over the beam by the running jump
(EIGHTH_LEVEL_ROUTE.md a06b_00, a06b_01). **Dog tag 4.** Played except the tag.

**S09 AREA01 -> AREA22 -> AREA04 sub 0 (storage, second visit) -> AREA13.**
EIGHTH_LEVEL_ROUTE.md a01v_00..02, a22b_00..01, a04b_00..04: door [45] (bit 5), the room behind
it (the guide puts the Shotgun Unit, the Zoom Scope and shells there: fit them before the
fight), the NPC [2] (0x824490: C64 0x23, the Alpha card), the reader [50] (D_00810845 bit 7,
flag 0x12 = 1), the event [3] and its creature, the lift [51]. **Change from the recording:
kill the creature** (a04b_04 rode past it alive): **dog tag 1** appears only after flag 0x12 =
0xFF (section 4). The fight is recorded on the fork (`build/fork_refs/boss_fight_20261030/`,
a04b_g0..g5 with the shotgun, a04b_s5..s7 with the pistol; HANDOFF 2026-10-30; CURIOSITIES
entry 37: one shotgun shell lands one pellet's damage per tick, six shells kill it; the x5 spot
on bone 4; it cannot be hit until the player is at y >= 47 inside D_00245020). Played (the
boss fight from its own start card; reuse its tactics, re-steer live). CP09 AREA13 arrival.

**S10 AREA13, the main compound.** NINTH_LEVEL_ROUTE.md a13_00..a13_03 (door [8] and [3]'s
scene, the button [15], door [17] from the east: [4]'s scene gives C64 0x1A, the cold
protection; the pickup g[5]: C64 0x27, the crowbar). **Skip the hatch [62]** this time
(a13_04 / a13_05 and the tenth level's AREA19 entry-9 rooms and climb back, a13b_*, were a
detour: that side is the guide's B Wing second visit, S23). Then ELEVENTH_LEVEL_ROUTE.md
a13c_00..06 (the recharger [60], the battery machine [44] and its blast, the cure g[3] (C64
0x22), the boom and [7]'s area) and TWELFTH_LEVEL_ROUTE.md a13d_00..07 (the south roof: stair,
ladders, the running jump; door [20]; the hatch [63] with the crowbar). **Dog tag 12** on the
roof by the south-east roof ladder (a13b_s0 ended 6 units from it). Played; but a13c was played
from a13b_01, after the detour: the freed [3] / [4] shift later pool nodes (TENTH section
"Back to AREA13"), so steer by positions and re-find owners in the live table. The guide puts
a two-Predator fight (flamethrower) in this area; our captures met no such fight on this line
(guide-only, see D11). CP10 AREA19 entry 10.

**S11 AREA19 sub 0, the filtration plant.** TWELFTH a19b_00..02 (the arrival scripts, the east
ledge, the ladder at z 974: [6]'s first stage); THIRTEENTH a19c_00..07 (the bar and its swing,
the second bar into [7]'s room, [7]'s Use: D_00810854 bit 2, door [27], the ladder at z 859.5 to
sub 1 entry 7, door [52]: [34]'s scene). **Dog tag 11** by the y-190 platform near a19b_01.
Played except the tag.

**S12 AREA19 sub 1 -> sub 0 -> the stair tower -> AREA15.** FOURTEENTH a19d_01..20 (the valve
[37] raises the lift [36], the cage ladder down, sub 0's west part, the bars 858 / 1195, the
ladders 1016 and 694, the seal [48] broken from inside, door [50]). Played.

**S13 AREA15, building B.** FOURTEENTH a15_00..01, FIFTEENTH a15b_00..04: sub 0's [0] scene
(flag 0x22), door [51] to sub 1 (the roof), the mezzanine event (0x823C80: C64 0x06, the dog-tag
radar unit the guide names; D_00810730 rewritten for AREA00, 01, 02, 04, 06), the forced return,
sub 0's [1] / [2] (C64 0x25, the truck key), the bed [16] with C64 0x20 (health 100,
infection 0), door [14]. **Dog tag 9** on sub 1 (the roof, near (863, 290, 973)). Played except
the tag.

**S14 AREA19 sub 1 -> sub 0 -> AREA03.** FIFTEENTH a19e_00..07: the hall's two creatures, the
truck [46] opened with C64 0x25 from the EVENT page, its g[0] (C64 0x1C, the 18-gauge pack), the
deck's panel [24] (32 half-units: D_00810854 bit 1), door [25] to AREA03 entry 1. Played.

**S15 AREA03, tunnel D and the level-2 lab's access.** FIFTEENTH a03_00 (the lift), SIXTEENTH
a03b_00..06 (door [13]; the ducts; [22]'s room: flag 0x29, C64 0x2A, the metal plate; back;
the slider [29]; sub 2's lift [7] with C64 0x2A: D_00810844 bit 7). **Dog tags 6** (sub 0), **7,
3, 13** (sub 1) and **10** (sub 2). Played except the tags. (Order note D2.)

**S16 AREA08, the level-2 lab.** SIXTEENTH a08_00..06 (door [17], the magazine g[3], the switch
[21], the slider, the ceiling crossing of sub 2's live floor, sub 3's [13] / [2]: flag 0x18,
the lift back to AREA03 sub 2 entry 1). Played. Sub 0's door [6] (0x823870) and the flag 0x17
scenes behind it were not played (see D3).

**S17 AREA03 -> AREA04 sub 1.** SIXTEENTH a03c_00..01, then SEVENTEENTH's branch a03d_00..01
(the seal [23] broken while leaving the creature at once: infection stays 85; door [24] to
AREA04 entry 2 on the west balcony's south ledge; D_00810845 bit 2). Played.

**S18 AREA04 sub 1, storage (third visit).** SEVENTEENTH a04d_00..02 (down into the hall,
0x825040's polygon: flag 0x28, C64 0x29, the guide's meeting with Gary; the slider [73] to the
north room; the socket [61] and the lift [62] to AREA07). The guide names two Gunners here (snipe
them from the upper level with the Zoom Scope). Played.

**S19 AREA07, the level-1 lab.** SEVENTEENTH a07b_00..07 (switch [28], the side crawl in sub 2
with g[0], sub 3 door [11], [17]'s script 0x823C20: flags 0x15 and 0x25 = 0xFF, the lift [0]
back to AREA04 sub 1 entry 10). Played. CP19 AREA04 sub 1 north room, flag 0x25 set.

### Part B: from the storage hall to the power plant (S20..S27)

**S20 AREA04 sub 1: the hall to the upper level and door [44].** a04e_00 (the north room to the
hall, slider [51]) is played. Then the way onto the west balcony's south ledge (door [44] to
AREA03 entry 0, sub 1; WORLD_GRAPH section 6: open). **Unplayed: guide + code; the run's first
real blocker (B1).** The guide (storage, second and third visits, and the rear-of-compound second
visit) has the upper level reached by two switches: one raises a platform, the forklift's side
switch raises its crate, and the player climbs the crates and jumps. Code: the console [69]
(0x825510, C) raises the platform [68] (counter 0x65; played as side beat a04e_s0, not ridden);
the console [37] (0x825880, C: script 0x82C1F0) moves the lift [36] (0x825B00, C: counter 0x5C)
up 10 to y 24.9 beside the pillar (top 53.9, at the balcony's unfenced edge x 390..404); the box
stack (tops 28.9 / 42.9) meets the south ledge (y 55) under a fence of attribute 0x50 (EIGHTEENTH
sections 2 and 7b). Leads, in order: [37] then [36] as a step onto the pillar and the north strip;
the platform [68] up then a jump; the box stack and the fence (attribute 0x50: test whether it
is a ledge-climb face). Scout it from the chain's own CP19 state (section 9). CP20 AREA03 sub 1. **Recorded (GUIDED-8,
g20, section 16):** the consoles [69] then [37], the lift, the pillar, the forklift crate [39], the
north and west balconies (two boxes broken), the raised platform, a running jump south onto the
deck, door [44].

**S21 AREA03 -> AREA19 -> the tower: item 0x24.** AREA03 sub 1 door [25] to sub 0 (entry 0),
sub 0's slider [15] to AREA19 entry 0 (the y-265 deck), the ladder 694 to sub 1 entry 8 (the
tower; played as a19d_16 / a19e_s0), up to the y-450 landing: [53] (0x827550, C) with flag 0x25 =
0xFF and flag 0x26 clear, the player at y 445..460 inside the polygon 0x82F820, plays script
0x82D590 and gives C64 0x24 (the Beta card; the guide: from Sonia's body). Unplayed: code (the
ladder and the tower are played). **Dog tag 11** if not taken in S11. **Recorded (GUIDED-9, g21 + g22, section 17):**
sub 1 by the duct (tag 13) and the hatch over door [26]'s room, door [25], sub 0 (tag 6), the lift up, the slider
[15], the deck, the ladder 694, the flights: [53]'s script on the landing, C64 0x24. Tag 7 moved to S23; tag 11 still
deferred.

**S22 AREA15 sub 0: Cindy in the infirmary.** The guide's B Wing second visit. Code lead: AREA15
sub 0's 0x824E50 (owners [8] / [9]) sets counter 0x2C = 1 and its script 0x829330 sets flag 0x2C
= 1 and gives CC3 0x15; flag 0x2C is the flag that lays AREA01's drawbridge flat (0x826200, C;
EIGHTEENTH 7b item 5). Whether 1 is enough for the bridge, and what gates 0x824E50, is not read
(D6). The bed [16] again if infection is up. Unplayed: code. **Recorded (GUIDED-10, g23, section 18):** the gate is flag
0x26 = 0xFF (S21's [53]) with flag 0x2C clear, and the script starts at entry 1 (the slider [13]), not at
door [50]'s entry 0; flag 0x2C = 1 and CC3 0x15 after it; recovery A g[2], the vaccine g[4], sub 1 (dog tag 9,
shells, napalm, magazines), the bed: 100 / 0.

**S23 To AREA13 by the storage's upper level and lift; the tool-shed hatch [62] -> AREA19
entry 9 -> the 24-gauge pack.** The guide: back up to the storage's upper level, the lift to
the compound, the crowbar on the tool shed's hatch, a slope and a laser trap, the plant's
platform with the 24-slot battery parts. Code: AREA19 door [25] (bit 1 already set) to AREA03
entry 1 -> sub 0 lift -> door [13] -> sub 1 door [24] to AREA04 entry 2 (the south ledge) -> the
east balcony -> lift [57] (flag 0x14 already 0xFF) -> AREA13 entry 0 -> the hatch [62] (a13_04,
a13_05, played) -> AREA19 entry 9 -> the duct (a19_00, played) -> the room behind door [32]
(g[2], a19_01) -> the reader [21] with C64 0x24 (D_00810854 bit 0) -> door [22] (room move) ->
sub 0's g[4], C64 0x1D, the 24-gauge pack, at (877.2, 210, 976). Unplayed: code beyond a19_01;
the south ledge -> east balcony link is the same open question as S20 (the beam at z 376 is a
one-way way down into the hall).

**S24 Back to the storage's ground floor.** AREA19 entry 9's ladder -> AREA13 entry 6 (a13b_00)
-> door [17], button [15], door [8], the lift [10] (a13b_01..05) -> AREA04 entry 7 on the east
balcony -> down to the hall floor -> the slider [41] (a04e_01, played) -> AREA02 sub 2 entry 4.
Mostly played.

**S25 AREA02 sub 2 -> AREA01 sub 1 -> the drawbridge -> AREA00 sub 2.** a02c_00 (the seal [21]:
D_00810843 bit 0 and D_00810842 bit 1) and a02c_01 (door [22] to AREA01 entry 3), played. **Dog
tag 5** here if not taken in S05 (the same pickup id in subs 0 and 2). The guide adds an ICU and a
save. Then the bridge south to door [9] (AREA00 entry 0, sub 2). **Blocker B2:** played once
(a01w_s0_bridge) with flag 0x08 set and 0x2C clear: the south half stood raised and the walk fell
to its death. Unplayed: guide (crossable) vs code (D6). **Recorded (GUIDED-13, g31 + g32, section 21):** not from AREA02 sub 2's arrival (the chain stood on AREA01's upper floor): AREA22 and its door [10] room, AREA04's conveyor to the slider [41], the seal, door [22], the bridge flat, the tunnel, door [9].

**S26 AREA00 sub 2: Section A's boss, the Security Room, the train.** The guide: a tentacled
boss with a core (keep moving, shoot the exposed core, keep to the wall beside it, avoid the
wall's gas; a grenade launcher is picked up there), then the Beta card at the Security Room's
door, the Train Key, the train's red panel from the item menu. Code: the arrival corridor is
closed to the reader by player-only walls 1584..1586 and a hive mound (EIGHTEENTH 7c; **blocker
B3**: lead: sub 2's [30] 0x825E80 writes counter 0x2B = 3 and flag 0x2B is the only flag AREA00
tests, so the boss's end is the likely opener); the reader [19] at (-185, -45, -1499.1) facing -x
with C64 0x24 (001576E0, BM: D_00810841 bit 4), the slider [20], g[3] (C64 0x26) at (-214.3,
-48.9, -1477.9), [28] (0x826790) with C64 0x26 used from the EVENT page (00184D20: class 4 model
0x49 -> +0x0B = 5) at its Use point (33.9, -47, -1630.4), yaw about 1.92, script 0x82D070, AREA14
entry 0. Played: constructed (k01_01, k01_02: the slab, the ledge climb onto [23], the EVENT page
on its second entry; reusable waypoints only). CP26 AREA14 entry 0. **Scouted (GUIDED-14, section 22):** the strip by its east face, the trigger, the creature's reach and hull; the fight is next.

**S27 AREA14, the power reactor area.** Code (EIGHTEENTH 7c and section 8): entry 0's valley (y
390); C64 0x19 (the climbing spikes) is g[1] at (394.7, 448.5, 1375.5) on the bench (y 430..450),
**blocker B4**: the way up from the valley was not found (walls at x 484 / 522, pockets at y 410 /
425: ledge-climb leads; the guide: a box beside a sentry gun); the 0x33 climbing face (nodes
1465..1479, 1618) needs C64 0x19 held (0015D4C0, NM); its base is in [0]'s polygon (0x8238E0:
script 0x826C10, CC3 0x16); **dog tag 2** at (349.5, 431.9, 1283.6), 30 units from the climb's
base; at the top, [2] (0x823B30) gives C64 0x0F (the guide: full-auto parts from the Major).
Unplayed: code.

### Part C: the power plant to the ending (S28..S35)

**S28 AREA14 -> AREA18, the plane -> AREA14 entry 1.** 00190F20 sends the player to AREA18
inside the quad D_0024A4B0 ((754.1, 829.6), (767.6, 795.0), (809.8, 814.3), (791.2, 840.5));
AREA18's g[1] is C64 0x28 (the guide: Gary's bomb) at (521.3, 153.1, 184.4); its recharger [21];
back at x <= 285 to AREA14 entry 1, where [4] (0x823E30: flag 0x3F, CC3 0x18) plays. The guide:
Gunners in the cargo hold, crates to break, a jump to the opposite ledge. Scouted (section 26): the slide, the crate,
the jump north and the crates up the ramp work; the north deck (gunner [5] and three bugs) is open. GUIDED-19 (section 27): the chain now enters AREA18 at 100 / 36 after AREA14's second booster A g[8] (g40_area14_booster, g41_area14_area18). GUIDED-20 (section 28): kept as g42_area18_area14 (item 0x28, back by the trench and the crates; AREA14 at 70 / 46).

**S29 AREA14 [6] -> AREA17.** [6] (0x825FD0 at (229.5, 680, 1202.8)) is usable only while C64
0x28 is held; Use point (222.5, 680.1, 1185.1), r 7, h 20, yaw about -1.85; script 0x828120, its
callback 0x825C40 requests AREA17 entry 0. Played: g43_area14_area17 (section 28).

**S30 AREA17, the reactor roof: Roger.** [30] (0x823BA0, C) runs the fight's scripts and spawns
the boss group 0x8263C0 (00133E30 at (340.45, 220, 269)); the guide: grenade launcher, keep
moving, shoot the cores. At its death 0x824280 (C: the effects 0x8000005C and the purple pool
0x80000004, then group 0x826500) drops **Roger's knife, C64 0x2C**, at (340.0, 221.5, 269.0)
(the catalog's line 0x2C is Roger's knife; group 0x826500's record is a fixed point, the arena centre, not where the boss fell: section 29). **Dog tags 14 and 15** lie on the roof from the arrival (section 4). Then
[33] / [34] (the Major's lift; 0x824700 takes C64 0x28, gives C64 0x2B, the guide's program disk,
and CC3 0x19, and drops C64 0x18, the pulley harness, at (511.5, 220.3, 316.5)); the cable ride
(0016BC40, BM: state 22, entered with C64 0x18 on a floor of attribute 0x20 under a cable of
attribute 0x3C; it is the only writer of counter 0x5D); [38] (0x825470) -> AREA11 entry 3 (465.2,
270.5, 426.4). Unplayed: code.

**S31 AREA11 again -> AREA01 -> AREA02 -> AREA04 sub 1 -> AREA03 -> AREA19 -> AREA15: Cindy
takes the disk.** At AREA11 entry 3, [11] (0x823CE0: script 0x828C70) sets flag 0x30 = 0xFF.
AREA11's area exits are 0x823C40 / 0x827630 to AREA01 entry 4 (sub 1 now). The guide: the gaps,
the fan, a save room and the ICU, three Gunners in storage, the forklift crates and a jump to a
door, the stairs down to the filtration plant (optional harness zip lines there: the six-shot
grenade launcher and missiles), the ladder up to building B. Code: AREA01 sub 1 door [11]
(bit 1, from S25) to AREA02 e0 -> sub 2 [25] (bit 3) -> AREA04 entry 0, sub 1 -> the upper level
(as S20) -> door [44] -> AREA03 -> [15] -> AREA19 -> the tower -> AREA15: 0x824990 exists only
with flag 0x30 = 0xFF and until flag 0x2A; at entry 1 its 0x824B40 script takes C64 0x2B and
sets D_00810847 bit 2 (and CC3 0x1C). Unplayed: guide + code. **Scouted (GUIDED-27, section 35):** AREA11 entry 3 to
AREA01 sub 1 entry 4 (s31a) and on to AREA02 sub 1, the supply room (s31b), registered, not yet recorded; AREA01's east
door from entry 3's room leads to the supply room (not AREA02 entry 0).

**S32 To AREA06 and down into maximum security.** AREA15 -> AREA19 sub 1 -> ... -> AREA04 sub 1
(the east balcony) -> door [43] -> AREA22 -> [8] -> AREA01 entry 6 (upper floor) -> [15] ->
AREA06 -> now trigger the beam's collapse (a06_04, played) and fall into the pit -> door [3]
(sub 0) / [1] (sub 1) with bit 2 -> AREA16 entry 0. Partly played (a06_04, a06_05 locked). **Measured (GUIDED-35, section 39):** after the disk AREA06 loads as **sub 1**: no beam [11], the pit's
north end is a closed trap (rubble, the timed arcs). **Solved (GUIDED-36, section 40):** a slide off the NE pad lands on the fallen beam's top, which leads into the pit south of the rubble; the slider [1] gives AREA16 entry 0 (s34b).

**S33 AREA16, maximum security.** The guide: the water barrier (slash the pipe, freeze it with
the wall's cooling unit), the 24-slot battery door, the third launcher part, the tanks opened.
Code: sub 0's panel [2] (00158EC0, model 0x23: D_00810851 bit 1; its charge cost is +0x34 of that
model, not read; the guide says it needs the 24-gauge pack) opens the room move [3]; [1] reloads
sub 1 (the lab); sub 1's [11] (0x824690) runs flag 0x31's event; [7] -> AREA06 entry 3, where
0x825E20 (flag 0x31 set) plays script 0x8276C0: flag 0x2A, D_00810845 bit 4, CC3 0x1F. **Read and
partly played (GUIDED-39, section 41):** the barrier is counter 0x33 (the pipe by melee, the cooling unit, a hit on the
ice); s35a reaches the panel corridor at 55 / 44.

**S34 AREA06 -> AREA01 -> AREA22 -> AREA04 sub 1 door [48] -> AREA20, the secret dock.** Door
[48] needs bit 4 (the guide: the room right of the level-1 lab's entrance; recharge first).
AREA20: **dog tag 8** at (27.7, 90.8, 231.2); [32] (0x823B00 / 0x823BE0: counter 0x34, flag
0x34's script, then a quad) requests AREA21 entry 3 (the guide: approach the hovercraft).
Unplayed: code.

**S35 AREA21, the hovercraft: Origin.** The guide: tell Cindy to lock the doors; watch where the
creature is (rear: the truck's cannons; sides: the zip line to the walkway's Gatling gun, do not
overheat it, shoot the blobs); after several hits it boards (shoot its yellow core with the
Gatling or missiles); then a double (climb a crate, missiles or grenades from cover). Code:
0x826840 / 0x8268F0 / 0x8269A0 (counter 0x36 = 0x11, 0xFF, 0x10; flag 0x36's script 0x82C5C0);
the doors [27] / [33] (0x826E60) and [30] (0x826BB0, which writes the lock bytes indexed);
0x826310 (counter 0x35, D_00810856); [53] (0x827040) after flag 0x36's event plays script
0x82CBD0 (flag 0x37) and stores D_008106B8 = 1. Unplayed: code. CP35 the ending starts.

### Part D: the ending and the completion save (S36)

**S36** follows section 5: the end task, the ending pictures (skippable), the save screen on the
run's own card; the chain ends when the credits finish (no New Game+ stretch, user 2026-11-16; the
final take's card_end.ps2 keeps the clear save for the user's own NG+ test). Unplayed: code
(section 5 says which parts were read).

## 3. Survivability

The user watched our earlier route recordings: the player took a lot of damage, did not
respond to threats and often failed to run past enemies. Those beats were steered to a target
with no threat model. In this run survival is planned per stretch, the driver watches threats
every frame (section 8.2), and a stretch that ends weak is redone from an earlier take (3.5).

Evidence marks as elsewhere: **C** code (byte-matched / NEARMISS C, or a port translation
checked by an original-instruction oracle), **M** measured in a route capture, **s-era** an old
static decode not re-checked, **guide** the walkthrough (a lead), **L** a label or inference.
Damage is in health points (0..100).

### 3.1 The rules of engagement (every stretch)

1. **Never stand still near a threat.** The driver reads the live actor list every frame
   (D_00275BC0's chain over the pool at 0x7A5640, stride 0x2F0, as record_level_routes'
   `live_owners`), matches each actor's behaviour to table 3.2, and when one is inside its
   attack range and the player is not already doing something about it, it acts: run on, turn
   and fire, or melee. Waiting for a script or a door with an enemy in range is a planning bug.
2. **Run past by default; fight only what blocks the line or chases.** Most creatures need
   line of sight and a short range (0013D2D0 attacks only inside 20 and calms after the player is
   beyond 70 for 180 frames; 0012E3A0 inside 50 in a 45-degree cone): pass them at more than their
   attack range, never stop inside it, and use the 60 frames of protection after a hit (+0x20E,
   C) to keep moving rather than turn back.
3. **Aim modes** (C/M; CURIOSITIES 40, port AIM_FIRE.md): hold R1 to lock the nearest target in
   sight and fire with Circle (Square fires the shotgun in that stance); R2 is first person, for
   weak points (cores, x5 spots) with the zoom scope; light melee is Circle unarmed or holstered.
   Pistol 5 per round (25 on a x5 spot), range 260; shotgun 42 / 35 / 25 by distance (under 20,
   under 50, beyond) but one pellet per shell lands; knife 3 by its node (15 measured on the
   storage creature); grenades and missiles 20 per hit (s-era); flame 10 with the burn bit
   (s-era).
4. **Break grabs** by rocking the left stick (M: bugs on the back, flyers' holds).
5. **Infection is the slow killer.** Bites add +10 (bugs, the storage creature's spit), other
   attacks +15 (M). At 100 the infected latch caps health at 60 and starts a drain (2 per about
   240 frames measured in SIXTEENTH, 3 per about 170 in EIGHTH: the two disagree). Keep infection
   at or under 70 when a long stretch starts; cure at a bed (0x00159620 with an MTS vaccine:
   health 100 and infection 0, M) or with booster shot B (health 100, infection 0, M).
6. **Health floors.** Use a recovery unit when health is under 50 outside a fight, and at once
   at 35 or under (the heartbeat starts there, C). Enter a boss stretch at 100 with at least
   three healing items; enter any other combat stretch at 70 or more.
7. **Falls**: the code costs 5 only for drops of 50 or more (C), but a 15-unit drop in AREA02 cost
   10 on every try (M, not read): prefer ladders and ledge drops to jumps down where a beat
   measured a cost.

### 3.2 Enemies and hazards on the route

Names in quotes are the guide's, attached to our behaviours only as leads (L). HP is +0x34 at
the start; the clear byte D_0081070A (section 5) raises HP and damage in a second playthrough
(the values after the slash).

| Behaviour (where) | What it is | HP | Its attacks | Policy for the run |
|---|---|---|---|---|
| 0012A5D0, 00128C10 (crates, nests: AREA00..22) | small bugs (the guide's "Hydras"?, L) | 15 (30 after flag 0x30) (C, s-era) | bite +10 infection, no health; on the back -10 health (M); 00128C10 leaps (C) | the unarmed heavy stab (Square, 15 a hit: two kill a 30-HP bug; the light melee's 3 and level shots do not, section 50) when in front, else run on; never open crates for nothing (bugs come out); shake off grabs |
| 0013D2D0 (AREA03 x11, AREA16 x5, AREA06 x2, AREA04) | a leaping creature ("Watch Dog"?, L) | 60 (100 with bit 7; hard 100 / 200) (C) | leap -20 (C/M); second attack -10 and +15 infection (M); wakes on a hit or 90 frames of sight (180 ahead, 80 elsewhere, \|dy\| <= 18) (C) | pass at more than 20 without stopping; if it blocks a doorway: shotgun at under 20 (a 25 hit stuns it ~24 frames), or 12 pistol rounds from range; it respawns on a revisit (M) |
| 0012E3A0 (the storage boss; AREA07 x4, AREA08 x4, AREA16 x2, AREA19 x5) | a large creature (the storage boss is the guide's "mutant Human") | boss 200; AREA07 80, AREA19 100 / 180 (M) | bite inside 24: -20 / -25; spit +10 infection; attacks inside 50, 45-degree cone, line of sight (C) | outside the boss fight: run past (it did not follow into the hall, M); the boss: section 3.3 |
| 00147390 (AREA01, 02, 04, 06, 18, 20) | a ranged creature (the guide's "Gunner"?, L) | 180 (M) | a probe with reach 200: -15 (variant -10); bites 18..25 (C); measured -10 / -5 from a distance (M) | break line of sight; close in behind cover and use the shotgun at under 20; the guide: snipe from above with the zoom scope (storage) |
| 001383C0 (AREA01, 08, 19, 20) | a flyer ("Nightstalker"?, L) | 40 (M) | grab and bite -18, up to -36 at one place (M) | guns only (melee misses, M); R1 lock and fire; rock the stick when held |
| 00141D20 (AREA13 [7]'s group 0x82A230, AREA14 x2) | a heavy beast ("Predator", guide; L) | 200 (300 with bit 7; hard 350 / 500) (C) | grab / bite -20, heavy -30 (C); 95 -> 70 measured (M) | flamethrower (flame hits count double, C) or the core (x5); in AREA13 its spawn is [7]'s area on the boom (S10): cross that zone without stopping |
| 001BECC0 (AREA00, 02, 03, 04, 07, 16, 20) | a pod / steam hazard | - | -5 per strike in a zone of radius 17, height 2 (C/M) | keep more than 17 from it; the AREA04 sub 1 and AREA02 sub 2 lines of the eighteenth level crossed its zone and paid -5 each time |
| 0015A2C0 + 001546C0 (most areas) | generator pads with tendril fields, and worms 00153F10 (HP 10) ("egg sack" / "replicator"?, L) | - | worm -5, lunge -15 (s-era); -5 measured | keep moving past pads, never stop on one |
| 001E3D90 | flames | - | about -5 per 90 frames in AREA07's band (M) | take the crawl or the way round |
| 001BF6B0 + mate 001BFFD0 (AREA01 after bit 5, AREA08) | a hive mound that spawns bugs | 80, mate 100 (C) | bugs | kill the mate if the line passes it (its hits pass to the mound), else run |
| 001C06E0 (AREA19 and others) | a stationary striker | 80 (C) | a strike (argument 20) after about 60 frames in its zone (C) | do not linger in its zone |
| sentry guns (AREA03 0x823930, AREA07 0x823F80 x4, AREA13 0x824BB0, AREA14 0x823FC0, AREA11) | turrets with a power cable | - | -5 per shot (C; AREA13 -5 per ~110 frames, M); green lamp scanning, red aiming | melee the cable at its foot (rifle rounds missed it, M); AREA07's are dormant once flag 0x15 is set (C) |
| 00153950 (AREA15) | the roof's creature | not read | not read | absorbs hits while D_0081077B is 0 (s-era); the guide: shoot it from the water tank |
| 00133E30 (AREA17) | Roger, the roof boss | 1000 (2000) (C) | lunge bites -25 / -30, charge -30, beams reach 200 at -15 (C) | section 3.3 |
| 0014D260 (AREA00 sub 2, [30] 0x825E80's creature) | the Section A boss (L) | 1200 (2000) (C) | not read | section 3.3 |
| 00137830, 0014EC00, 00151590 (AREA21) | Origin and its double (L) | 2000 / 1000 / 2000 (C) | not read | section 3.3 |

Not covered by our code reads: the AREA02 security guns the guide names (AREA02 is not in the
gun scan), the attacks of the AREA21 creatures, 00153950's attacks.

### 3.3 Bosses

- **Storage creature (S09; 0012E3A0, 200 HP).** C/M: it refuses hits until the player is at y >=
  47 inside D_00245020 and in its state 9; the x5 spot is two hull records on bone 4 (the guide's
  green shoulder core, L). Shotgun (six shells killed it in five, M) from the upper floor's edge
  at under 20 when it closes, pistol in first person on the spot otherwise. Kill its bugs first
  with melee or a shell (guide). Our fork recordings (boss_fight_20261030, shotgun 4,444 rows and
  pistol 5,194 rows) are the tactics' source.
- **Section A boss (S26; 0014D260, 1200 HP; read and measured in section 22: x5 only on bone 28's two hull records, about 13 below the R1 lock point, so aim in R2; an x5 hit buys 255 ticks of immunity).** The grenade launcher unit (AREA00 sub 2
  g[9], cond 4) is picked up in the arena (guide); keep moving to dodge the tentacle, keep to the
  wall beside the core, avoid the wall's gas, fire at the core when it opens. 1200 HP at 20 per
  grenade is about 60 hits without a x5: plan the core (x5) and carry grenades (pools below).
- **Roger (S30; 00133E30, 1000 HP).** C: parts break at 400 / 300 / 150 / 50; a 25-damage hit in
  a window knocks it down (then 30 frames of grace). Guide: grenade launcher, keep moving, shoot
  the cores. Keep out of the beams' 200 line; heal at 50.
- **Origin (S35; 2000 + 1000 + 2000 HP).** Guide: the truck's cannons when it is at the rear, the
  Gatling gun (zip line to the walkway) when at the sides, without overheating, shooting the blobs;
  then its yellow core; then the double (from cover behind crates, missiles or grenades). C: a
  hurt state at a damage sum of 160 or on any x5 hit. Take every missile (pools below) before.

### 3.4 Items: what to take (take anything cheap that helps)

Read from the areas' deferred groups (take family 0, `tools/area_overview.py` reports; item
names are the catalog's, as the guide also uses them). Pools (`001C40B0`, BM): shells D_00810CA8
(pickup 0x11 +6, 0x12 +12, the shotgun unit +6), grenades D_00810CAA (0x13 +6, 0x14 +12, each
grenade-launcher unit +6), napalm D_00810CAC (0x15 +1, the flamethrower +1), missiles D_00810CB0
(0x16 +1; each missile-launcher part +1 once all three are held), each capped at 99; SPR4
magazines (0x10: +30 reserve each). **Take every item below unless the column says otherwise.**

| Item | Where (area / sub, record, position) | Stretch | Take? |
|---|---|---|---|
| battery 6 (0x1B) | AREA11 g[0] (212, 230, 227) | S02 | required |
| zoom scope (0x08), shotgun unit (0x01), shells x6 (0x11) | AREA04 s0 g[2] (434, 15, 80), g[4] (416, 15, 102), g[7] (468, 22, 55): behind door [45] | S09 | **yes, before the boss**; fit both (SWITCH / CUSTOMISE SPR4) |
| flamethrower unit (0x04), napalm x2 | AREA13 g[2] (570, 174, 1076); g[1] (565, 157, 905), g[9] (647, 185, 1307) | S10 | yes (beasts take double from flame); the unit's place is off the played line: scout |
| missile launcher A (0x0C) | AREA13 g[0] (650, 169, 705) | S10 | yes (needed with B and C for missiles) |
| interceptor unit (0x0B) | AREA03 s1 g[1] (571, 25, 669) | S15 | yes, near [22]'s room |
| night vision scope (0x09) | AREA08 s0 g[2] (322, 220, 633), 85 from the lift's arrival | S16 | yes (the guide's dark rooms) |
| delta auto sight (0x0A) | AREA07 s0 g[0] (230, 220, 589), by chamber C | S19 | yes |
| battery 18 (0x1C) | AREA19 s1 g[0] in the truck | S14 | required |
| battery 24 (0x1D) | AREA19 s0 g[4] (877.2, 210, 976) | S23 (or earlier if S11 / S12 pass it: scout) | required for AREA16 (guide) |
| missile launcher B (0x0D); six-shot grenade launcher (0x03) | AREA19 s0 g[3] (850, 210, 1013); g[1] (949, 265, 761) | S12 / S23 / S31 (the guide: by the harness zip line) | yes |
| grenade launcher unit (0x02) | AREA00 s2 g[9] (-109, -60, -1598), cond 4 (after [30]'s event starts) | S26 | yes, in the fight (guide) |
| full-auto trigger group (0x0F) | AREA14, given by [2] (0x823B30) at the summit | S27 | automatic |
| missile launcher C (0x0E) | AREA16 s0 g[0] (445, 205, 167) | S33 | yes |
| harness (0x18), climbing spikes (0x19), parka (0x1A) | AREA17 drop; AREA14 g[1]; AREA13 [4]'s scene | S30, S27, S10 | required |
| recovery A (0x1E) | AREA11 g[1], g[3]; AREA01 s0 g[10], g[13], g[14]; AREA00 g[29], g[32], g[37], s2 g[5]; AREA02 s0 g[13], g[18]; AREA03 s0 g[0]; AREA04 g[3], g[5]; AREA06 g[10]; AREA07 s2 g[0], s3 g[2]; AREA13 g[8]; AREA14 g[4], g[6]; AREA15 s0 g[2]; AREA16 s1 g[0], g[3]; AREA17 g[5]; AREA18 g[2]; AREA19 s0 g[8], g[14], s1 g[3]; AREA21 g[4] | throughout | yes |
| recovery B (0x1F) | AREA11 g[2]; AREA03 s1 g[6]; AREA04 g[10] (y 67); AREA06 (code group 0x826A00); AREA16 s0 g[2], s1 g[11]; AREA17 g[0]; AREA19 s0 g[15], s1 g[7]; AREA20 g[3], g[4], g[5]; AREA21 g[8] | throughout | yes; keep two for bosses |
| MTS vaccine (0x20) | AREA00 g[33]; AREA02 s0 g[15], s1 g[1]; AREA04 g[6]; AREA06 g[1], g[8], g[9]; AREA07 s3 g[1]; AREA13 g[7]; AREA15 s0 g[4]; AREA16 s1 g[7]; AREA19 s1 g[6]; AREA21 g[6]; AREA22 g[1]; AREA01's event gives one | throughout | yes (one per bed visit) |
| booster A (0x21) | AREA00 g[36], g[38], s2 g[8]; AREA06 g[2]; AREA08 s3 g[4]; AREA14 g[2], g[8]; AREA15 s1 g[1]; AREA16 s1 g[9] | throughout | yes (effect not measured) |
| booster B (0x22) | AREA13 g[3]; AREA15 s1 g[2]; AREA22 g[0] | S10, S13, S07 | yes (health 100, infection 0, M) |
| magazines (0x10) | AREA11 g[5]; AREA01 s0 g[16]; AREA00 g[26], g[27]; AREA04 g[9]; AREA06 g[7]; AREA08 s0 g[3]; AREA15 s1 g[0]; AREA16 s1 g[1]; AREA19 s0 g[0]; AREA20 g[7], g[8] | throughout | yes |
| shells (0x11 / 0x12) | AREA04 g[7]; AREA08 s3 g[3], g[5]; AREA15 s1 g[7]; AREA16 s0 g[3], s1 g[8]; AREA18 g[4]; AREA19 s0 g[2], g[7]; AREA22 g[3], g[4], g[5] | throughout | yes |
| grenades (0x13 / 0x14) | AREA14 g[0]; AREA18 g[3]; AREA21 g[3] | S27, S28, S35 | yes |
| napalm (0x15) | AREA00 s2 g[0]; AREA03 s1 g[11]; AREA08 s3 g[2]; AREA13 g[1], g[9]; AREA14 g[3], g[7]; AREA15 s1 g[5]; AREA16 s1 g[10]; AREA19 s0 g[9], g[12]; AREA20 g[1] | where cheap | yes if within about 30 units of the line |
| missiles (0x16) | AREA03 s1 g[0]; AREA14 g[9]; AREA15 s1 g[3], g[4]; AREA16 s1 g[2]; AREA19 s0 g[5], s1 g[1]; AREA20 g[0]; AREA21 g[0], g[1] | before S35 | yes (Origin) |

Not placed as pickups (given by events or held from the start; not read): the tactical grip
(0x00, the guide's flashlight for the dark level-2 lab), the U.R.S. cover (0x05), the dot sight
(0x07), the suspension harness (0x17, the guide's crate-and-harness swing in the level-2 lab).
The recording logs when each appears in C64.

### 3.5 Heal, recharge, cure, save: where

- **Beds** (00159620; use with an MTS vaccine: health 100, infection 0, M): AREA02 sub 1 [0] (the
  supply room, S05), AREA07 (two), AREA15 sub 0 [16] (S13, S22, S31), AREA16, AREA21.
- **Rechargers** (00159210 model 0x2C): AREA02 s1 [4], AREA07 s0 [20], AREA08 s3 [8], AREA13 [60],
  AREA15 s0 [26], AREA16 s1 [6], AREA18 [21], AREA21 [38]. Capacities: 6-gauge 12 half-units,
  18-gauge 0x24, 24-gauge 0x30 (001C40B0, BM).
- **Save terminals** (00159B90): AREA00, AREA01 (two), AREA02, AREA06 (two), AREA07 (two), AREA08
  (two), AREA13 (two), AREA15, AREA16, AREA18, AREA21. A save costs 4 half-units (SAVE_GAME.md).
  Saving is play, never loaded; save before S20, S26, S30 and S35 when the charge allows (it makes
  the chain's card hold a recent state, useful to the user, not to the run).
- 00159970 (AREA02, 13, 15, 16, 18, 19, 21) is probably the ammunition refill the guide mentions
  with the ICUs (L, not read).

### 3.6 Per stretch: threats, floors and fallbacks

"Floor" = health / infection to have when the stretch ends (if missed: the fallback). "Fork
from" = the kept take to branch from when the stretch keeps failing (section 8.4: the abandoned
later takes are deleted, the chain stays one line).

| Stretch | Threats (3.2) | Plan | Floor | Fallback |
|---|---|---|---|---|
| S02 AREA11 | flames, the fan, the crevice | the first level's beats; take all six pickups | 80 / 0 | redo S02 |
| S03..S04 AREA01, AREA00 | bugs from crates and nests, pods, generators | melee bugs, keep off pads; take the recovery units and magazines | 70 / 30 | fork from S02's end, avoid the crates the beats broke |
| S05 AREA01 -> 02 | bugs, the passing car (a02_02), flames | bed in the supply room before AREA02 sub 0 | 80 / 0 | the bed again |
| S06..S08 AREA04, 22, 01, 06 | bugs, 00147390 in AREA04 / 06, 0013D2D0 in AREA06 | run the conveyor line; in AREA06 pass the leapers beyond 20 | 70 / 40 | fork from S05's end and use a booster |
| S09 storage boss | 0012E3A0 boss + bugs, 00147390 | door [45] room first: zoom scope, shotgun, shells; fight from y >= 47 | 60 / 40 after the fight | fork from before door [45]; switch shotgun / pistol-core tactics; heal up first |
| S10 AREA13 | cold, sentry 0x824BB0, turret line, beasts 00141D20 at the boom, the blast | parka first; recharger [60]; booster B (g[3]) after the blast; flamethrower if scouted cheap | 70 / 0 | fork from S09's end; take the flamethrower and napalm first |
| S11..S12 AREA19 | 0012E3A0 x5 (100 / 180 HP), flyers 001383C0, bugs, strikers, flames | guns on flyers; run past the big ones; ladders | 60 / 40 | fork from CP10; clear the hall's two creatures with the shotgun before the ceiling hang |
| S13..S14 AREA15, AREA19 sub 1 | the roof creature (phase-gated), the hall's two 0012E3A0 (180) | bed [16]; take the roof's items | 100 / 0 at S13's end | bed again |
| S15..S17 AREA03, AREA08 | 0013D2D0 x11 (the walk to door [13] died once), sentries, 0012E3A0, flyers | AREA03: pass the six leapers on the stair at more than 20, never stop; shotgun if cornered; AREA08: night vision, live floor costs 8 per 110 frames: cross it on the ceiling | 60 / 70 | fork from S14's end with a full charge and two recovery B; or clear sub 0's leapers from the lift's top with the pistol lock |
| S18..S19 AREA04 sub 1, AREA07 | 00147390 x2 (snipe from above, guide), bugs, flames, sentries (dormant after flag 0x15) | the seventeenth level's healthier branch (a03d, infection stays 85) is the model; take the beds in AREA07 | 60 / 70 | fork from S17's end; cure first in AREA07 |
| S20..S24 | as S18; AREA13 / AREA19 again | scouted lines only | 70 / 40 | fork back to CP19 |
| S25..S26 AREA02 sub 2, AREA01, AREA00 sub 2 | 00147390 x2 (reach 200), pods, flames, tendrils; the Section A boss | the north side of the channel (a02c_00), the seal in the corner; boss per 3.3 | 100 / 0 before the boss | fork from S24's end; collect AREA00's grenade launcher first |
| S27..S29 AREA14, AREA18 | beasts 00141D20 x2, sentry 0x823FC0, flames; 00147390 x2 and bugs in the plane | flamethrower on the beasts; cut the sentry's cable | 70 / 40 | fork from CP26 |
| S30 Roger | 00133E30 | section 29 (rifle from the far band, then shotgun knockdowns; no grenade launcher held) | 50 / any after | fork from S29's end with more grenades (AREA14 g[0], AREA18 g[3]) |
| S31..S34 | respawned leapers, 00147390, flyers, pods; AREA16 leapers x5, 0012E3A0 x2 | the guide's "three Gunners" in storage: snipe from above | 70 / 40 | fork from the last area arrival |
| S35 Origin | AREA21's three creatures | per 3.3; all missiles | any | fork from AREA21's arrival with more missiles (AREA20 g[0], AREA21 g[0], g[1]) |

## 4. The 15 dog tags and Roger's knife

**Count and identity (code).** The item catalog's lines 45..59 are the 15 RECON dog tags
(FINDINGS "MESSAGE BANK EXPORTED"; CURIOSITIES entry 9), i.e. items C64 0x2D..0x3B (the
catalog line is the item id). Scanning every area's deferred groups for take family 0 (C64) with
item 0x2D..0x3B (build/s87/areaNN/overview.json of `tools/area_overview.py`; family-2 records of
the same numbers are documents, CC3) finds exactly one pickup site per id, 15 in all: the
public count of 15 holds. Every one is 0015AFA0 with library model 0x57.

| Tag (item) | Area / sub, record | Position | Condition | When in the run | Detour |
|---|---|---|---|---|---|
| 1 (0x2D) | AREA04 s0 g[11] (s1 g[10]); group 0x827230 at the death | (544.9, 55.0, 255.7) | cond 3: flag 0x12 = 0xFF and not taken; cond 4: counter 0x12 != 0 (the group 0x824A40 spawns) | S09, after killing [3]'s creature | the fight itself (several minutes) |
| 2 (0x2E) | AREA14 g[10] | (349.5, 431.9, 1283.6) | **taken (g38)** | S27, at the climb's base | small |
| 3 (0x2F) | AREA03 s1 g[7] | (641.5, 25.2, 676.7) | not taken | S15, by [22]'s Use point (649.8, 684) | very small |
| 4 (0x30) | AREA06 s0 g[4] (s1 g[4]) | (-304.1, 60.2, -684.5) | not taken | S08 | unknown: 174 units west of door [19]'s arrival (-130.1, 60, -670.9), same height |
| 5 (0x31) | AREA02 s0 g[17] (s2 g[4]) | (316.0, 15.9, 96.4) | not taken | S05 (or S25) | unknown in sub 0; in sub 2 on the y-15 platform, 123 units west of entry 4 (439, 15, 99) |
| 6 (0x32) | AREA03 s0 g[1] | (357.8, 0.2, 502.3) | not taken | S21 (taken, g21) | none: from (357.8, 506.5) facing -z beside the stair 32's foot |
| 7 (0x33) | AREA03 s1 g[2] | (452.2, 25.2, 718.2) | not taken | **S32 (1), s32a / g53 (registered, GUIDED-31)** | the corridor's and the block's leapers shot first, the lane's box broken (section 37) |
| 8 (0x34) | AREA20 g[6] | (27.7, 90.8, 231.2) | not taken | S34 | unknown |
| 9 (0x35) | AREA15 s1 g[6] | (863.4, 290.1, 973.3) | not taken | **taken in S22 (g23)** | the lower floor's loop round the room under the mezzanine, two boxes broken (section 18) |
| 10 (0x36) | AREA03 s2 g[0] | (763.3, 25.1, 629.9) | not taken | **S32 (2), s32b / g54 (registered, GUIDED-31)** | round the block's east end from sub 2's entry 0 (section 37); not walled off |
| 11 (0x37) | AREA19 s0 g[10] | (1071.1, 190.2, 990.8) | not taken | S34, by AREA13's hatch [63] from AREA04's lift [57] (section 38) | bugs on the platform (S11: 0 -> 100 infection) |
| 12 (0x38) | AREA13 g[10] | (772.5, 215.3, 1232.6) | not taken | S10 (the roof) | small: 6 units from a13b_s0's end |
| 13 (0x39) | AREA03 s1 g[8] | (521.4, 55.1, 840.7) | not taken | S21 (taken, g21) | in the duct's z-840 branch: taken crawling |
| 14 (0x3A) | AREA17 g[1] | (407.0, 220.1, 284.0) | not taken | S30 | unknown (not walked) |
| 15 (0x3B) | AREA17 g[2] | (495.0, 228.2, 215.6) | not taken | S30 | unknown (not walked) |

Tags with two records (1, 4, 5) share one taken bit (the same puid in both subs), so each is taken
once. Taken tags stay in C64; nothing on the line uses them up (no 001C47E0 call names 0x2D..0x3B).
The radar unit (C64 0x06, S13) helps find them (guide).

**Roger's knife: C64 0x2C**, dropped by 0x824280 at the arena centre (340.0, 221.5, 269.0) (S30; section 29). It is the flag the
ending reads for the healing bonus (section 5).

## 5. The ending, the completion save and the second playthrough (code)

Read from the byte-matched C of `src/func_001AD740.c` (task slot state +9 = 3 of the game task
001AD250, BM). Its header still calls it the game-over / continue task; that is a label (it
predates this read): what it writes is the ending and the second playthrough's start. What
enters it: 001AD010 (BM), at the fade's hold-black with D_008106B8 set, moves the task to +9 = 3
when the request byte 0x70003B93 is non-zero (2 also stops the stream). AREA21's [53] stores
D_008106B8 = 1; **who sets 0x70003B93 for the ending was not read.**

- **State 0 / 1** (only when 0x70003B93 == 1): a 0x30-frame wait, then a fade and a wait for
  Start (pad bit 0x800) or 0022D380, then 001B0C00(4).
- **State 2, the completion.** Before anything else it reads the bag: `knife` = C64 0x2C
  (D_00810C90) non-zero; `tags` = how many of C64 0x2D..0x3B are non-zero. Then: the clear
  counter D_0081070A (save-block byte 0x0A) + 1, saturating at 0xFF; the new game 001AF2C0 (the
  0x640-byte block reset) with D_00810750 (block +0x50, the play time) kept; AREA11 sub 0 entry 0;
  8 SPR4 magazines (001C40B0(0x10, 8)); the pools D_00810CA8 = 50, D_00810CAA = 30, D_00810CAC =
  10, D_00810CB0 = 25. **With the knife:** C64 0x1E x20, 0x1F x5, 0x20 x5, 0x21 x5, 0x22 x3 (the
  healing items). **With all 15 tags:** C64 0x03 + 1 (catalog line 3: the six-shot grenade launcher
  unit), the grenade pool D_00810CAA = 99, D_00810CA6 = 3 (meaning not read). The pools are, by
  001C40B0 (BM): D_00810CA8 shells, D_00810CAA grenades, D_00810CAC napalm, D_00810CB0 missiles
  (section 3.4), so every second playthrough starts with 50 shells, 30 grenades, 10 napalm and 25
  missiles' worth of ammunition (the weapon units themselves are not given, except the six-shot
  launcher for all tags). The guide does not state these rewards; they are code only.
- **The clear byte makes the second playthrough harder.** D_0081070A, which the end task bumps,
  is the byte the creature code reads to raise hit points and damage (port translations checked
  by oracles, e.g. 0013D2D0 60 -> 100, 00141D20 200 -> 350, Roger 1000 -> 2000; section 3.2's
  values after the slash). S36 plays only to the ITEM page, so this matters for later NG+ tests.
- **State 3**: the ending pictures (two image packets shown in turn, countdowns of 0x1C60 and
  0x1AC frames, Start skips), with 001FF080(0, 0x37) at its start.
- **State 4 / 5**: the save screen 00225A00, then 00225AC0(1) until done. This is "the game asks
  to save": the block saved is already the second playthrough's start with the bonuses. The slot
  list then shows the glyph 0x9E for a block whose byte 0x0A is set (SAVE_GAME.md, the slot list).
  Whether this save also costs 4 charge (the ordinary save mode does) was not read; after the
  reset the charge is the new game's.
- **State 6**: the task ends (+9 = 4, 001ADF00). What runs next (presumably the new game's
  AREA11 start) was not read: the recording shows it.

**What the run does (S36; scope cut 2026-11-16, user: end when the credits finish, keep the clear save on the final take's card, do not record New Game+; the second-playthrough steps below are kept as reference only):** let the ending play (do not skip the pictures in the kept take, so
the user sees them; a skip is one Start press if time matters), save to the run's own card (its first
free slot) when asked, then keep playing: through the second playthrough's opening to first control,
open the status screen's ITEM page and hold it long enough to show the magazines, the healing
items and C64 0x03 / 0x42, close it, and end the chain there. If state 6 returns to the title
instead of the new game, the run picks LOAD GAME, the completion save, and plays to the same ITEM
page: that is the game's own path, not a restart (the run did not die), and it is recorded in
the same chain. A side take from the title (New Game on a fresh card) is not needed.

## 6. Guide and code: disagreements and open blockers

| # | Topic | Guide (lead) | Code / captures | Status |
|---|---|---|---|---|
| B1 / D1 | Storage's upper level from the hall (S20, S23, S31) | two switches: a platform, then the forklift's side switch raises its crate; climb and jump to the door | the console [69] / platform [68] was tried (it rises 82 units from the console; joins the balcony's north part only); the console [37] works from the floor and raises the lift [36] to y 24.9 (2026-11-04, section 10); climbing onto it was cut short by the hall's creatures; the beam at z 376 goes one way down | **open; climb the raised lift next** |
| D2 | Order of the labs | Section D first (metal plate, the level-2 lab's door unlocked, not entered), storage (Gary, AREA07's detonator), back up to door [44], then AREA08 | we did AREA08 first, then AREA04 sub 1 and AREA07; flag 0x25 is set by whichever lab is second (both C) | both orders work by the code; ours is played and shorter after B1 (door [44] -> AREA03 -> AREA19 directly) |
| D3 | Leaving the level-2 lab | an air vent and a pipe to the residential area | AREA08's only area exit is the lift [8] to AREA03 sub 2 (WORLD_GRAPH section 6); sub 0's door [6] (0x823870, flag 0x17 scenes) is unplayed | the plan uses the lift and AREA03's [15]; door [6] to be looked at |
| D4 | The truck's battery pack | 16 slots | C64 0x1C capacity 0x24 half-units (001C40B0 case 0x1C, NM; measured) | the guide's number is wrong or counts differently |
| D5 | First way into the filtration plant | the detonator's bridge and a hatch; the tool shed's hatch "for later" | hatch [63] behind door [20] (played) first; hatch [62] leads to entry 9 rooms whose door [22] needs C64 0x24 | agree; our ninth / tenth levels took [62] first as a detour |
| B2 / D6 | The drawbridge on the way to AREA00 sub 2 | crossed | 0x826200 (C): tilted 60 degrees while flag 0x08 is set, flat when flag 0x2C is set; a01w_s0 fell; flag 0x2C = 1 set in S22 (g23, the infirmary script; 0x826200 reads it at AREA01's next load) | **crossed (g32): flat at the load after flag 0x2C = 1** |
| B3 / D7 | AREA00 sub 2's arrival corridor | a boss arena | player-only walls 1584..1586 and a hive mound close it; the strip is reached by a ledge grab on its east face (0x3 face 1763) from (-17.5, -1565); [30]'s quad is the only way off its west edge, so the fight cannot be skipped (section 22) | **crossed in scouts; the fight is open (x5 records on bone 28, R2 aim)** |
| B4 | AREA14 valley -> bench (C64 0x19) | a box by a sentry gun | lane CAP3 (port EIGHTEENTH 7d, k01_03): the crate 1791 (y 404) and a hang climb onto the block 1453 | **crossed (g37)** |
| D8 | Dog tag 1's place | a cheat list: "on the treadmill" | fixed (544.9, 55, 255.7), past the conveyor's top (CURIOSITIES 40) | code decides |
| D9 | Roger's dog tags | Roger leaves his tags and knife | Roger's death drops only C64 0x2C; tags 14 / 15 are on the roof from the arrival | code decides; take all three |
| D10 | The storage creature's tag | where it falls | cond 3 / 4 records at a fixed place, after flag 0x12 = 0xFF | agree in substance |
| D11 | Two Predators at the compound | a flamethrower fight | no such fight met on our AREA13 line (two hits in the field in a13c_03, source not read) | unread |
| D12 | The residential area | separate from B Wing | AREA19 sub 1 (building B's ground facility) | naming only |
| D13 | Shotgun unit and zoom scope | listed in storage's first and second visits | in the room behind door [45], which opens with the keypad's bit 5 (second visit) | second visit |
| D14 | The ending's trigger | n/a | who sets 0x70003B93 at the ending, and what follows the end task's state 6 | read before S35 if cheap; the run shows it |

## 7. Checkpoints (named in the chain, never loaded)

CP01 first control; CP02 AREA01 arrival; CP05 AREA04 arrival; CP08 keypad done; CP09 AREA13
arrival (tag 1 held); CP10 AREA19 entry 10; CP12 AREA15 arrival; CP13 C64 0x25 held, infection
0; CP14 AREA03 arrival; CP15 C64 0x2A held, tags 3, 6, 7, 10, 13; CP16 flag 0x18; CP19 flag 0x25;
CP20 door [44] passed; CP21 C64 0x24; CP23 C64 0x1D; CP25 AREA00 sub 2; CP26 AREA14; CP28 C64
0x28; CP30 C64 0x2C, 0x2B, 0x18, tags 14 / 15; CP31 D_00810847 bit 2; CP33 D_00810845 bit 4;
CP34 AREA21; CP35 D_008106B8 = 1; CP36 the completion save written; the end: the ITEM page of
the second playthrough. Each CP is the end tick of the take that reaches it, with its machine
hashes (`end.json`).

## 8. Recording design

### 8.1 What a guided take is

Exactly a user take (README "Recording your own gameplay"; `tools/record_original_play.py`):
a folder with `input.log` (the fork's 32-byte input records, the pad it applied per vsync),
`rows.tbl` (pad block, position, counter, area, rand, clock per game tick), `movie.tbl`,
`start.json` / `end.json` (vsync, tick, EE cycle, PC, region hashes), `end.p2s`,
`card_start.ps2` / `card_end.ps2`, `verify.json` (the hidden exact replay) and `take.rec` (the
EMREC the port plays). A take starts from the previous take's `end.p2s` and card, so the chain
is one machine history from the title. The port's `tools/watch_takes.py` stitches a chain by
the `after` links of `start.json` and plays it tick for tick (rand and clock columns follow).

### 8.2 The driver: `tools/record_guided_run.py` (built 2026-11-04; section 10 has what differs)

- It imports `record_original_play` and reuses `arm`, `disarm`, `machine`, `records`,
  `timeline`, `use_card`, `replay`, `write_rec`, `first_difference` (all take a take folder as
  an argument; it does not call `play` / `verify` / `listing`, which use the module's
  `build/human_play` root).
- **Launch** (the visible exception, section 0 rule 4): `LaunchConfig(iso, statefile=<previous
  end.p2s or the title state>, rtc=RTC, renderer=17, present=True, unlimited=False,
  audio_backend='Cubeb', lease_s=86400, ini_overrides={'InputSources': {'Keyboard': 'false',
  'SDL': 'false'}, 'SPU2/Output': {'OutputMuted': 'false'}})`, with the default launcher ini (not
  `play_ini`, which binds a controller), `launcher._hide` disabled for this instance, and
  `show(pid)` called **once** after the VM is up (no later focus stealing). The only pad the
  game can read is the DebugServer's `pad_set`. Cards: `use_card` with the take's own card.
- **Playing**: segments are Python functions in `tools/guided_run/segments.py`, one per take,
  built from route_capture's helpers (`walk_path`, `face`, `goto`, `use_press`, `stick_toward`,
  the l18 helpers) over a thin client that steps the live instance one vsync at a time
  (`run until vsyncs 1`), reads the row spans, and sets the pad (closed loop: the pad reaches the
  game's pad block two frames later, pcsx2_session.py). The loop is paced to 59.94 Hz of wall
  time so the user sees normal speed; if the round trip cannot keep up, the run is slower than
  real time but still exact (section 9 step 2 measures it). Waypoints come from the route docs'
  measured positions and the beats' traces in `build/fork_refs/**` (allowed sources), re-steered
  live: the run's state differs from the beat chain's (rand, health, freed nodes), so beat pads
  are never replayed blind.
- **Threat monitor** (section 3.1): every frame the client also reads the live actor list
  (D_00275BC0 over the pool at 0x7A5640, stride 0x2F0), each actor's behaviour, position and
  +0x34, and the player's health (+infection, charge); the segment's policy table (3.2) turns an
  enemy inside its range into an action (run on, lock and fire, melee, heal). Decisions read only
  emulated state, never wall time, so a take plays the same hidden or visible (8.7).
- **Status line** per segment in the terminal: take name, stretch (e.g. `S10 the main
  compound`), try n of N, tick, health / infection / charge, next target, and the tags held.
- **End of a take**: the segment's success predicate (area bytes, a flag, an item, a position,
  control back) -> halt -> `machine`, `disarm`, exact `state_save end.p2s`, card copied, then
  `write_rec`, then the hidden exactness replay (`replay`, TRIES 3, `replay_config`: renderer
  13, unlimited). A take whose replay is not exact is not kept (it is re-recorded; section 8.4).

### 8.3 Folders and names

- `build/guided_play/` in the decomp (ignored; disc-derived). **Only the kept chain is a
  recording to keep** (user, 2026-11-02; the coordinator updates CLAUDE.md's never-delete line to
  name the kept chain only).
- Kept takes: `build/guided_play/g01_title_newgame`, `g02_area11`, ... (`g` + two digits +
  stretch slug); `start.json` `after` names the previous kept take; the first take's `after` is
  null and its state is the title state. Each also holds `timeline.json` (its beats, events and
  times, 8.8) and, from the TIMELINE lane on, `ev.tbl` (the per-tick items and vitals).
- Failed tries: `build/guided_play/_tries/<take>/try01`, `try02`, ... each a complete take
  folder while it exists (useful for looking at why it failed). **The recording lane deletes a
  stretch's `_tries/<take>/` once that stretch's kept take is verified exact, and the whole
  `_tries/` at the run's end at the latest** (with the checked remover: literal paths, no
  wildcards). A kept take abandoned by a fork (section 8.4) is moved into `_tries/` and deleted
  the same way, so `after` links never branch.
- `build/guided_play/chain.json`: the kept order, each take's checkpoint (section 7), how many
  tries each took and what they varied (a text record; the tries' files are deleted), the plan
  revision, the sources each segment used, and the run's state (`recording`, `paused`, `done`).
- **The port**: `tools/watch_takes.py` reads only `../extermination-decomp/build/human_play`; a port
  lane adds `--root DIR` (default unchanged) so `python3 tools/watch_takes.py --root
  ../extermination-decomp/build/guided_play g01_title_newgame` stitches the guided chain. `chain()`
  already follows `after` links inside one root, so the two chains never mix.

### 8.4 Retries without breaking continuity

A segment's try starts from the last kept take's `end.p2s` and `card_end.ps2`. If it fails
(death: D_008106B9 / health 0; a fall out of bounds; a timeout; the success predicate not met)
the try is closed into `_tries/`, and the next try starts from the same end state with a
changed input (another waypoint set, a different wait before a jump, another weapon or tactic);
the same input from the same state reproduces the same failure, so the driver records what it
varied. Only the try that succeeds and replays exactly becomes `gNN` and joins the chain. A try
that reaches its goal below the stretch's floor (section 3.6) counts as failed.

**Forking back.** When a stretch keeps failing, or the chain arrives too weak for what comes
next, the run forks from an earlier kept take named in 3.6 (go back for items, clear enemies
first, take another path, cure first): the kept takes after the fork point are moved into
`_tries/` (deleted once the new branch passes them), and the new takes continue the numbering
with `after` set to the fork point. The chain stays one line from the title. Be open to trying
different things: the chain only has to be continuous, not first-try.

A blocked stretch (B1..B4) is scouted hidden from the chain's last end state (section 9 step 3),
which is exploration, not part of the chain. Retries are played visibly like the kept takes
(unless the take is hidden, 8.7).

**Block mode** (2026-11-17, DebugServer 0.4.0): takes from g47 on are recorded on canonical blocks
(`blocks: canonical` in `start.json`); g01..g46 replay with `upstream_blocks`. The driver picks the mode
from the take's `start.json` (no field = upstream); searches run on 0.3.0 found their ticks under the old
timing and are redone for a stretch not yet kept.

### 8.5 Time cost

The game is about 5 to 6 hours of play for a practised player; a scripted run with the detours
of section 4 is likely 6 to 8 hours of game time, recorded in real time, plus retries (estimate
+30 to 50%), plus the hidden checks at about 3.5x (+30%): on the order of 10 to 15 hours of
exclusive emulator time over several sessions, before the scouting of the unplayed stretches.
Takes of 10 to 30 minutes keep a failure cheap. Hidden takes (8.7) cut the wall time of a
stretch to the emulator's uncapped speed (the checks run at about 3.5x real time).

### 8.6 Nothing from the user's recordings (how it is guaranteed)

- The driver's only root is `build/guided_play`; one path helper resolves every file it reads
  or writes and refuses anything under `build/human_play` or the port's `build/takes`.
- `--after` resolves inside `build/guided_play` only; the driver has no `--beat` from human
  takes. The first take starts from the fork's title state, the same start every take uses (it
  is not from a user take).
- Segment waypoints carry a `src` field: a route beat name, a route doc section, a code read,
  or `new` (scouted by this run). The driver refuses a segment without one.
- A check in the driver's self-test (and a grep before each commit of the driver or plan files)
  fails if `human_play` appears anywhere except in the refusal helper.
- The guided chain uses its own cards (`ps2_card.write` for the first), never a human take's.

### 8.7 Pauses, hidden takes, watching later, sharing the emulator

1. **Pause and resume only at take boundaries.** Every kept take ends on an exact saved state
   (`end.p2s`) and its card (`card_end.ps2`), so `record_guided_run.py resume` continues the
   chain from the last kept take in `chain.json`, any day later, with no other state. A pause
   request mid-take (the flag file `build/guided_play/PAUSE`, or Ctrl+C) ends the current try
   cleanly as a failed try (halt, logs collected, closed into `_tries/` and deleted per 8.3),
   closes the session and releases the emulator lock; `chain.json` says `paused`. The pause
   flag is also read between takes, so the run stops after the take in progress if asked to
   finish it first (`--pause-after-take`).
2. **`--hidden` per take**: no window, uncapped speed (`unlimited=True`), muted, the launcher's
   normal hiding; otherwise the same config (inputs off, the same title / end state and card).
   **Why it is the same gameplay:** the driver advances the emulator by whole vsyncs and decides
   every pad from emulated memory only (positions, actors, flags; frame counts, never wall-clock
   time), so the pad sequence and the machine's history depend only on the start state and the
   plan; pacing to 59.94 Hz only adds sleeps between steps, and the window, renderer and audio
   backend do not reach EE / IOP state (the user's takes already prove it: they are played
   visible with renderer 17 and verified by a hidden, uncapped replay with renderer 13).
   **How it is verified:** the same exact-replay check as every take (EE RAM, scratchpad, VU and
   IOP hashes and the EE cycle at the last vsync); and once, in the probe (section 9), one
   segment played both hidden and visible from the same state must give byte-equal `input.log`
   and end hashes.
3. **Watching a hidden take later.** `record_guided_run.py show gNN` replays the take's pad
   (`timeline(records(take))`) from its `start.json` state in a visible fork window at normal
   speed with sound, inputs off, on a scratch copy of its start card: read-only, nothing is
   written into the take or the chain, the session's scratch folder is removed after. In the port:
   `tools/watch_takes.py --root ../extermination-decomp/build/guided_play` (8.3), which plays the chain
   from the title.
**Watching the run** (lane SHOW-THROUGH, 2026-11-18). Every command reads the kept chain only;
the fork window plays at 59.94 Hz with sound and closes at the end (Ctrl+C stops it early):

- `.venv/bin/python tools/record_guided_run.py chapters`: the chapter times over the chain
  (H:MM:SS); `list`: the kept takes in chain order; `timeline gNN`: one take's beats and events.
- `show gNN`: one take, from its start state, then stop.
- `show gNN --through [gMM]`: gNN, then every next kept take in chain order up to gMM (default
  the last, g80: the ending, the credits and the clear save), in one window, no input needed.
  Example, from Roger's fight to the end: `show g47_area17_roger --through`.
- `show --at H:MM:SS --through`: starts at the kept take that holds that chapters time (at the
  take's start; it prints how far before the asked time that is).

How the boundaries stay exact: each take plays from its own start state, in its own block mode,
with its own card re-seats; agent vsyncs run on across a session, so a re-seat's vsync is
rebased on the take's start. At a boundary the next take's start state is loaded in place
(`state_load`) when its block mode and card equal the session's (every boundary but one: the
card first changes inside g80), else the session is closed and relaunched (only g46 -> g47,
upstream -> canonical blocks). Every take's start and end machine (hashes + EE cycle) and its end
card are checked against start.json / end.json / card_end.ps2, and a mismatch stops the show.
Measured hidden (`--hidden`, tests only: no window, uncapped, muted), 2026-11-18: g45 -> g47
and g79 -> g80 all exact, card included; an in-place boundary costs 0.14 s, the relaunch 2.2 s
(visible, the window closes and reopens).

4. **Sharing the emulator.** A take holds the run lock `build/.pcsx2.lock` (pcsx2dbg's
   `Session(lock_wait=...)`, as record_original_play) only while it plays and is checked; the
   driver takes the lock again for each take and waits for it like any job. While the run is
   paused, between takes, or waiting, capture lanes take the lock normally; the guided run never
   stops a session it did not start.

### 8.8 The timeline: beats, events and chapters for the video (lane TIMELINE, 2026-11-16)

The user will publish the finished run as a video with captions of what Claude is trying and
chapter timestamps (user, 2026-11-16). Every take therefore carries `timeline.json`
(`tools/guided_run/timeline.py`, format `guided-timeline/1`):

- **Beats:** `{beat, objective, start_tick, end_tick, start_vsync, end_vsync, source}` in run
  order. The segment marks where each beat began (`segments.mark`: the main-loop counter of the
  route's newest row, which it already holds: nothing is read or sent, so the pad is the same);
  the counter maps to the take's tick. `objective` is the caption: `segments.OBJECTIVES` (beat
  -> one plain line; **every new beat gets a line**), else a readable form of the beat name.
- **Events:** `{tick, vsync, kind, label, source}`: `location` (an area / sub change that holds
  30 ticks, named by section 1's guide names, `AREA nn sub n` otherwise), `pickup` (key items,
  weapons and parts, dog tags, Roger's knife), `use` (a key item spent), `supply` (ammunition,
  healing items), `heal` (health up 20 or more, or a healing item used), `movie` (movie.tbl),
  `scene` (the selector set outside a load for 12 s or more; a door's own stretch is about
  8.7 s), `fight` (start and end of a fight beat, `timeline.FIGHTS`), `save` (the take's card
  changed; tick unknown, so derived). Pickups, uses and heals come from the take's `ev.tbl`, a
  per-tick fork table (C64 items and pools, health, infection) armed beside rows.tbl: read
  inside the emulator, no effect on the game.
- **Ticks:** `tick` is the take's game-tick index (rows.tbl's row; take.rec's tick rows, its M
  rows not counted); threats.json's `t` is `tick + 3`. Time is `vsync / 59.94` (a movie or a
  load runs many vsyncs inside one tick).
- **Sources:** `live` (a new take), `rerun` (backfill: the kept take's segment played again from
  its start state through the same `record_try` path, hidden, stopped at the first tick whose
  position leaves the kept take; kept only when its whole input.log is byte-identical and its
  last vsync's machine hashes and EE cycle equal the kept end.json), `derived` (the beats after a
  re-run's divergence: a passage beat (door, lift, ladder, ...) ends at the next area / sub /
  entry change, the others split the rest evenly; their events then come from a `replay` of the
  kept pad log), `take` (locations, movies, scenes from the take's own tables).

Commands: `record_guided_run.py timeline gNN` (beats and events, take time and chain time),
`chapters` (YouTube-style list over the kept chain, first chapter 0:00, chapters at least 10 s
apart, scenes only from 20 s, a movie and a scene of one beat merged, `*` = derived time),
`backfill [gNN ...]` (kept takes without a timeline.json; only that file is added to a kept
take; scratch in `build/guided_timeline/`, removed per take), `take ... --dry --compare-with
gNN` (a rehearsal's pad log against a kept take's); `timeline.py refresh` re-derives the
take-table events of every timeline.json offline after a rule in timeline.py changes (beats and
ev-table events stay). New takes write `timeline.json` and `ev.tbl` themselves. The caption and
subtitle renderer comes after the run (user: the video is made once the run is finished in the
port).

**Backfill (2026-11-16): 38 of 39 kept takes are exact re-runs** (input.log byte-identical, the
last vsync's machine hashes and EE cycle equal end.json; 1.3 h hidden): g01..g07, g09..g40.
**g08 is derived:** its re-run left the kept line at tick 1039 inside `_a06_crate_south_door2`
(a 0.05 difference in z: a shared helper changed after g08 was kept); `a06_00_beam` is exact,
the six later beats are derived (anchored on the dog tag 4 / booster A pickups and the area
changes), and its events come from an exact replay of the kept pad log. The chain so far is
1:59:52 at 59.94 Hz, about 110 chapters.

Guided takes now serve as port capture sources: the port's tools/capture_from_take.py turns kept takes into route sets under build/fork_refs/guided-20261117/ (AREA17: g44–g48).

### 8.9 The video (lanes VIDEO-CLIP and VIDEO-LOOK, 2026-11-20)

"Claude plays Extermination (PS2)" is made from the kept chain alone: each take's own pad replayed from
its start state, nothing re-recorded. Tools in `tools/youtube_video/` (the outputs are disc-derived:
`build/youtube_video/` only, never committed):

1. **Capture** (`.venv/bin/python tools/youtube_video/capture.py gNN --from V0 --to V1`, take vsyncs): the
   take's pad as an input_timeline from its start state, its own block mode and a scratch copy of its start
   card, hidden and uncapped, software renderer 13 (only it keeps pixels in GS memory). Between V0 and V1:
   the fork's frame store with `fields: true` (every displayed field, one per vsync; hash-only gs_priv, no
   state keyframes, which the fork's DETERMINISM.md measures identical to a capture-free run), the
   emulated-time audio tap (48 kHz s16 with per-vsync sample marks) and a loop-top table `draw` (both frame
   lists' context-1 FRAME_1 / XYOFFSET_1, and the player's health and infection). The run then goes on to
   the take's end and the machine (region hashes + EE cycle) is compared with end.json.
2. **Picture** (`fields.py`): each 512x224 field line-doubled at its own interlaced height (the port's
   Original rule, FIDELITY_FEATURES.md: the field drawn on the half line one line lower; the half line is
   the OFY of the draw environment whose FRAME_1 FBP equals the field's DISPFB2 FBP), nearest neighbour.
3. **Captions** (`script.py draft gNN` -> `tools/youtube_video/scripts/gNN.json`, format `yt-captions/2`,
   editable): objectives (timeline.json beats), locations, the events (timeline.json pickups, heals,
   scenes, fights; threats.json hits, infections, melee attacks, first sightings of non-bug threats; five or
   more item events on one tick become one "the game rewrites the bag" line, g80's New Game+ reset), and
   `notes`, the plan: what Claude was thinking or trying, each with its `source` (a section of this file, a
   beat docstring in segments.py, a threats.json event). Notes are written by hand or by an agent from those
   sources; nothing without a recorded source. Events read like the game's own messages, not like tool
   output: "Found: {SHOTGUN UNIT}" (`{...}` is drawn in the game's item-name colour), with the item's name
   as the item screen shows it in the capture; distance read-outs ("... within 16 units") are dropped or
   reworded. The draft is a first pass and keeps the events and notes already in the file (`--events` drafts
   the events again).
4. **Compose** (`python3 tools/youtube_video/compose.py gNN --capture DIR --start M:SS --seconds S --out
   X.mkv [--stills ...]`; the system python3 for Pillow, the field decoding streams from the .venv). The
   layout is the user's (2026-11-20): the picture fills the height at 4:3, nothing is drawn over it, there
   is no title, clock, meter or footer, and the captions live only in the two side bars. Left bar, top to
   bottom: the location's name (no header), the objective, the events (newest first, a new one bright for
   5 s). Right bar: the plan (the notes active at that moment, newest first, no header and no tags). Notes
   or events that do not fit whole are left out, oldest first; nothing is clipped. (The sentence "played by
   route scripts and controllers, not live per-frame AI" is no longer in the picture: it belongs in the
   video's description.)
   - **Canvas: 2560x1440 at 60000/1001 fps, the picture 1920x1440, each bar 320 wide.** 448 lines divide
     none of YouTube's heights (1080, 1440, 2160), so "fill the height" and "whole-number rows" cannot both
     hold on a standard canvas. An exact 3x (1344 lines) would need a 2389x1344 upload, which YouTube may
     class under 1440p and rescale. Chosen: the standard 1440p canvas (YouTube serves it as uploaded, in
     its better codec tier), nearest neighbour both ways: every source row is shown 3 or 4 times and every
     column 3 or 4 times, nothing blended, so the 512x448 picture can be read back from any frame bit for
     bit (checked on the clip). 1080p was rejected (rows 2 or 3 lines, bars 240 wide: too narrow for text);
     2160p (`--height 2160`) has 2.25x the pixels for the same picture (not rendered).
   - **In-game look** (`gamelook.py`): the bars are drawn with the game's own font and menu art, read at
     render time from the port's ignored `assets/` (exported from the user's disc by the port's exporters;
     nothing is copied into this repository): `font.emfn` (the tall 12x20 message font with its 001CBE10
     advances for all text; the small 16x16 status-screen font for the location and the two labels),
     `scene_snow/panel/status_hub_atlas.emha` sprite 0 (the status screen's backdrop, behind both bars:
     user 2026-12-05 "zoom out the texture more so its just like the in game menus", so it is no longer one
     stretched copy but two still tiled layers at 4 and 2.5 units per texel, averaged, as the menus' scrolling
     layers look; darkened; `gamelook.BACKDROP_LAYERS`), `scene_snow/panel/item_root.emir` sprite 2 (the grey
     rounded box of the item screen's "Found:" message, its corners kept and its edges stretched) and
     `message/message_data.emmd` (the message colours D_0026EC10: the body grey and the item-name cyan).
     Text is drawn as 001CC3B0 draws it: four outline passes in its outline colour, then the fill. One font
     pixel is 2x2 video pixels, nearest neighbour. The tall font covers ASCII and Latin-1; compose.py stops
     on a character it lacks or on a word wider than a bar (g09 needed neither).
   - Infection in the events (user 2026-12-05): a line only when infection passes 50%, 75% or 100%
     (`script.INFECTION_MARKS`; the start is the previous kept take's end checkpoint), not every rise.
   - Audio: the tap cut at the same vsyncs by its marks, PCM. Video: FFV1 (`--codec x264rgb` for H.264 RGB
     `-qp 0`), one lossless .mkv master.

**Sizes, measured on the sample window** (7,193 frames, 120 s; the user's question "the original renders
at a low resolution: should a native capture not be much smaller than 2 GB?"):

| What | Codec (all lossless RGB) | Bytes | Per 2 min |
|---|---|---|---|
| The capture's field store (7,320 fields, zstd) | fork frame store | | 1.0 GB |
| Native fields 512x224 | FFV1 | 528,863,827 | 0.53 GB |
| Native fields 512x224 | x264rgb -qp 0 veryfast | 633,934,749 | 0.63 GB |
| Native fields 512x224 | x264rgb -qp 0 veryslow | 355,928,710 | 0.36 GB |
| Line-doubled 512x448 | FFV1 / x264rgb veryfast / veryslow | 564,551,843 / 1,114,533,176 / 607,629,244 | 0.56 / 1.11 / 0.61 GB |
| Old layout, 1920x1080 (picture 1194x896) | x264rgb veryfast | | 1.67 GB |
| New layout, 2560x1440 (picture 1920x1440) | x264rgb veryfast | 4,355,612,204 | 4.36 GB |
| New layout, 2560x1440 | FFV1 | 2,347,222,783 (with PCM) | 2.35 GB |

So: native is smaller, but not small. The game's picture is 24-bit colour with fine texture detail and
filtering noise in every pixel and it moves all the time; the best lossless coder still needs 3.4 bits per
pixel (49 KB per field, 24 Mbit/s). The rest of a composed master is the upscale: nearest-neighbour copies
add no information, but a lossless coder still pays for them (FFV1 about 4.4x the native stream for 24x
the pixels; x264 at a fast preset about 7x: its lossless mode predicts copied pixels badly, which is why
the first clip was 1.67 GB). The side bars cost almost nothing.

**The smaller exact pipeline** (built): `fields.py pack CAPTURE --out build/youtube_video/native/<name>`
turns a capture into `fields.mkv` (the raw 512x224 fields, x264rgb `-qp 0` veryslow) + `native.json` (the
half line per field, the audio marks, the stream's SHA-256) + the audio tap; the packed stream is decoded
again and must hash equal to the captured fields. compose.py renders from the archive exactly as from the
capture (the sample clip was rendered from it), so the capture store can be deleted after packing. The
sample window: 1.0 GB -> 383 MB (360 MB video + 23 MB PCM). This archive is the lossless record of the
run; the 1440p master is a render of it and can be rebuilt at any time.

**The sample clip** (2026-11-20, second look): g09 take time 3:43..5:43 = chain 0:35:43..0:37:43 (the
shotgun unit, the zoom scope and shells, door 45, the card reader, the storage boss with the recovery unit
at its start, dog tag 1, the lift). The capture of take vsyncs 13300..20620 (renderer 13) ended on g09's
end.json machine exactly; 7,320 fields, 3,660 on each half line, every one placed by its draw environment.
Output `build/youtube_video/clip_g09_storage_boss.mkv`: 2560x1440, FFV1 + PCM, 7,193 frames, 120.004 s of
video and of audio (the tap's 5,760,160 samples trimmed by 6 to the video's length), 2.35 GB; stills in
`build/youtube_video/stills/`. A decoded frame equals its still PNG bit for bit, and the 512x448 picture
read back from that frame equals the archive's. Sync (measured on the first clip, same cut): the six
shotgun presses' sound rises 3 fields after the pad record (the game reads the pad two fields later), the
same in every press. Costs: capture 167 s for the 6:04 take; pack about 65 s; compose 250 s (29 fps).
Caption changes for the game's wording: item names as the item screen shows them (CARD KEY - ALPHA,
SHOTGUN UNIT, ZOOM SCOPE, SHOTGUN SHELLS x6, RECOVERY UNIT - TYPE A, DOGTAG 1), the "within N units"
lines dropped (one kept as "A large creature appears"), the unit's own 6 shells folded into its pickup,
the notes shortened for the narrow bar (about 15 characters a line).

**The full video (3:14:33, 79 takes, 699,691 fields), what it needs on top:**
- Per take: capture the whole take, pack it, delete the capture (stores are about 150 KB a field, up to
  4.2 GB a take; packed about 49 KB a field) with its tail (below, "Take boundaries"), check each boundary with
  `fields.py join`, then compose the takes in one pass with `compose.py --clip` (built and used for the finale
  clip; a concat of per-take segments would cost a second copy of the master and a vsync of silence and a black
  field at every boundary). Estimates from the sample: capture about
  1.5 h, pack about 1.8 h, compose about 6.5 h (29 fps); the native archive about 34 GB + 2.2 GB PCM for
  the whole run; the 1440p FFV1 master about 226 GB (323 KB a frame). YouTube takes at most 256 GB, and
  it re-encodes whatever it gets: a near-transparent H.264 upload file (a 20 s test at CRF 14, 4:2:0:
  26 Mbit/s) would be about 38 GB for the run. The user's rule stands (one lossless master, no compressed
  copies), so that file is only a suggestion for the upload step and is not made.
- Captions: a script for every take (`script.py draft` for all 79, then notes for each beat, about 181
  chapters, from this file's per-segment sections and the beat docstrings). The chapter list for the
  description is `record_guided_run.py chapters`.
- g46 -> g47 changes block mode (upstream -> canonical): each take is captured in its own session anyway.
- g75..g80: a software-renderer replay differs from the take in EE RAM (a buffer list's order) and IOP
  timestamps from the AREA21 transition (`GuidedSession.take_renderer` in record_guided_run.py); Metal keeps no pixels in GS memory. Their
  capture under 13 will not end on end.json; capture.py checks them by input log, rows and scenes instead
  (below, "The finale clip").
- g80's ticker: the New Game+ bag reset at 5:33 is not play (section 71); the draft folds it into one line
  (the g80 script drops it, and the ending's health restore, to keep the bars calm).

**Take boundaries (lane VIDEO-FINALE, 2026-11-21; M).** A capture from a take's vsync 0 (its start state just
loaded) shows a black field 1 (all six g75..g80 captures, every pixel 0), and the audio tap's sample 0 is the vsync
after it starts, so the chain's first vsync after a boundary has no true picture or sound in the next take's
capture, and a take's last field has no sound in its own. So a whole-take capture (`--to` the take's end) runs a
**tail** (`--tail`, default 3 vsyncs) past the end: fields, sound and the draw table go on, the end machine and the
rows / input-log check are taken at the end first, and the tail plays the next take's first pad entries at their
chain vsyncs. `fields.py join A B` then proves a boundary: A's tail field n + 2 and its sound (801 or 800 samples)
equal B's field 2 and sound, byte for byte, and the half lines agree. A clip over several takes shows each take's
fields 2 .. n + 1 (A's tail field n + 1 stands for B's black field 1) with each part's sound cut at its own marks and
joined without padding (`compose.py --clip parts.json`, one encoder pass, so no concat copy of the master is needed).

**Capture checks (capture.py `check_play`, recorded in capture.json `play` / `verified_by`).** Besides the end
machine, the replay's own input log and rows / movie tables are kept beside the capture and compared with the
take's: every pad record; every game field of rows.tbl on every tick (pad, position, counter, area, the load flag,
the selector, the task slot, yaw, rand's state, the world clock; the EE cycle a tick stop lands on is emulator
timing and is reported apart); the movie flag per vsync; and the locations, movies and scenes that timeline.py works
out from the replay's rows must land on the take's timeline.json ticks (a boss phase ends with its scene).

**The finale clip (2026-11-21).** User: "record the full final boss fight and a few minutes before that fight. I
just want to see the ending again." Chain 2:53:28 to the credits + 10 s, the current look unchanged:

| Take | Captured (take vsyncs, renderer 13) | Passed | Boss phase end on the take's tick | Join into it |
|---|---|---|---|---|
| g75_area20_area21 | 0..5,799 + tail 3 | input log (5,799 records) + rows (4,247 ticks x 11 fields) + 5 events; EE cycle off on 40 ticks from 2,388 (max 1,424), equal at the end | (none) | (clip start) |
| g76_area21_prep | 0..6,500 + 3 | input log + rows (6,500 x 11) + 1 event; EE cycle off on 84 ticks (max 2,620) | (none) | from g75: field and sound equal |
| g77_area21_phase1 | 0..12,864 + 3 | input log + rows (12,864 x 11) + 3 events; EE cycle off on 345 ticks (max 3,052) | scene "The creature changes into its second form" at tick 11,515 | from g76: equal |
| g78_area21_phase2 | 0..15,530 + 3 | input log + rows (15,530 x 11) + 2 events; EE cycle off on 136 ticks (max 2,951) | scene "The second form falls" at tick 12,680 | from g77: equal |
| g79_area21_phase3 | 0..6,868 + 3 | **end machine exact** (and input log + rows, EE cycle equal on every tick) | the end (the double down; g80's ending scene at its tick 0) | from g78: equal |
| g80_area21_ending | 0..8,846, run on to 28,268 | input log + rows (28,268 x 11, the whole take) + 5 events (the credits at 8,245, the pictures at 19,972); EE cycle off on 212 ticks from 5,592 (max 3,051); the window ends at 8,846, the run went on for the check | | from g79: equal |

Nothing diverged in play: every compared tick is on the row, and every EE-cycle difference is gone again by the take's last tick. Capture cost: 49..180 s a take (renderer 13, uncapped); packing about 1..4 min a take. Archives (the lossless record):
`build/youtube_video/native/<take>/` (fields.mkv, native.json, the audio tap, capture.json, and `verify/` with the
replay's input log, rows, movie table and the join result), 4.0 GiB for 56,422 fields (tails included). Captions:
`tools/youtube_video/scripts/g75..g80.json` (events in the item screen's names: RECOVERY UNIT - TYPE A / B, MTS
VACCINE, GRENADE CARTRIDGE x12; notes from sections 54..69, each with its source; the g79 hits drop the monitor's
"by a bug", since the beam, the bugs and his own blasts all hit there, 68.1). Output `build/youtube_video/clip_finale.mkv`
(`compose.py --clip build/youtube_video/clip_finale_parts.json`): chain 2:53:28 to 3:09:09, 2560x1440, FFV1 + PCM,
56,404 frames, 941.007 s of video and of sound (45,168,323 samples; the joined tap was 45 samples longer and is
trimmed at the end), 19,202,234,736 bytes (2.45 GB per 2 min), composed in 1,809 s (31 fps). Every field on its
half line (none whole-line). Sound against picture: 0 samples at g75's start, then +5, +10, +21, +33, +38 at the
next five joins (the tap runs at about 800.80079 samples a vsync against the video's 800.8: under 1 ms over the
clip). A decoded frame (g78 take vsync 8,000) equals its still PNG bit for bit. Stills (`build/youtube_video/
stills_finale/`): the arrival (g75 1:10.07), Dennis (g77 0:40.04), the first form (g77 1:56.78), the second form
(g78 2:13.47), the double's last stab (g79 1:54.28), the ending (g80 1:40.10).

**The base video from the original (lane VIDEO-BASE, 2026-12-05; stopped).** `base_run.py run` captures every kept take
whole (capture.py, tail 3), packs it beside the next take's capture (fields.py pack, nice'd, decode-verified), copies the
replay tables to the archive's `verify/`, deletes the capture store (a checked remover that refuses paths outside
`build/youtube_video/`), joins it with its neighbours and stops on any failure; a take that diverges in play is not packed.
`base_run.py manifest` writes `native/MANIFEST.json` (chain order; fields, seconds, bytes, chain start, check, join with
the next take; totals). capture.py now moves the store out of the session scratch instead of copying it (one copy on
disk). compose.py `--manifest native/MANIFEST.json` renders the whole run in one pass (each take from vsync 2 to n + 1,
the last to n; master frame f = chain vsync f + 2), `--window H:MM:SS SECONDS` cuts a stretch of it,
`--missing-scripts blank` draws empty bars for takes without a caption script; the sound is written part by part (the
whole run's PCM is 2.2 GB); ffmpeg and python are found on PATH when the .venv is absent. Tested on 4 s across the
g79 -> g80 join: video and sound hash equal to the old `--clip` render of the same window.
The run was stopped after g01 (user 2026-12-05: the run video is to be recorded from the port, as part of showing off
the recomp; a port-side lane takes it over). g01 is archived (end machine exact); the existing g75..g79 whole archives and
g80's window 0..8,846 stay as the original-game reference for a later comparison with the port's recording.

**The base video from the port (lane PORT-VIDEO, 2026-12-05; the recording the video uses).** User (2026-12-05): "I
want the recording from the port not the emulator because its part of the marketing for showing off my recomp of
this project." `tools/youtube_video/port_run.py run --port ../port-video` plays the whole kept chain in the native
port (port branch `port-video`, commit 3a62a141) as ONE process from the boot, exactly as `watch_takes.py --check
--root build/guided_play g01_title_newgame` does (the same stitched recording, drive-replay table, empty card folder
and EM_TEST_CARD_FRESH; rand() and the world clock follow the recording), and keeps every displayed field:
- **Port switches** (port docs/STARTUP.md "EM_REPLAY_CAPTURE_ALL=1 and EM_CAPTURE_DISPLAY=1"):
  `EM_REPLAY_CAPTURE_ALL=1` asks for one capture per main-loop step, title, movie, load and game steps alike (one
  per displayed field, in step order); `EM_CAPTURE_DISPLAY=1` makes the render target the 512x448 display itself,
  the game rectangle filling it, so a capture is the Original profile's picture before any window scaling (a field
  frame is its 512x224 GS field line-doubled at its interlaced height, as f_gsfield shows it; a frame the GPU draws,
  a movie, the title or a status / item page not yet in the GS model, is drawn into the display's own pixels).
  The captures stream as BMPs through a FIFO (the field side files go to /dev/null) and the offline mix
  (`EM_REPLAY_AUDIO`, 800.8 samples a step at 48 kHz) through a second FIFO into one-minute spool chunks that
  are deleted once every finished take is past them: nothing raw sits on the disk.
- **Archive** (`build/youtube_video/port_native/<take>/`, `yt-port-native/1`): `fields.mkv` (each frame that is
  exactly a field line-doubled, as its 512x224 field: lossless x264rgb `-qp 0 -preset veryslow`), `full.mkv` (every
  other frame as its 512x448 picture, same codec), `native.json` (frames `[v, line, caption vsync, step]`, v from 1;
  line 0 / 1 or "full"; the caption vsync is the original take's vsync of the tick the step played, so the caption
  scripts timed on the original apply unchanged; per-frame sample marks; the SHA-256 of each decoded stream and of
  all 512x448 pictures), `audio.wav` (the take's port sound, cut at step boundaries: step n's samples are
  `n * 4004 // 5 .. (n + 1) * 4004 // 5`, so picture and sound are aligned by construction), `port.json` (the
  take's ticks compared / on the recording, steps, movie steps). Each stream is decoded again after encoding and
  must hash equal to what was written. A take runs from the step that plays its first recorded tick to the step
  before the next take's: one process, so there are no take-boundary tails, black first fields or joins to prove
  (compose shows every frame, master frame f = the run's frame f). The lead-in (the boot to the title state g01
  starts from, 1,343 steps) is played and not kept. No health / infection per frame (compose does not read them;
  the captions come from the original's timeline).
- **Manifest** (`port_run.py manifest`, `port_native/MANIFEST.json`, `yt-port-manifest/1`): the takes in chain
  order with frames, seconds, bytes, chain start, the check, the first and last step; per take that its steps and
  its sound are contiguous, and its join with the previous take (its first step follows that take's last, and its
  sound starts at the sample where that take's ended); totals. compose.py `--manifest` reads it.
- **Stops** (killing only the port it started): a FAULT / fail-stop line, any compared tick off the recording
  (watch_takes.py's rule: position 0.01, heading 0.001, area), a finishing take that fails its decode check, the
  port's error exit, or the disk: at a take boundary with less than 12 + 2 GB free it stops cleanly and names the
  take to go on from (`--resume-from TAKE`: EM_FAST_UNTIL to that take's first tick, then record; a part can be
  moved to the other computer first); inside a take below 12 GB (the take is then kept as partial).
- **Capture changes nothing** (the chain's first 40,000 ticks, 54,398 steps: g01..g03): the `EM_STATE_TRACE`
  digests of the capture run and of a `watch_takes.py --check` (EM_NO_RENDER) run are identical on every step, the
  playback logs are identical in every column but `cap` and `af`, and 38,420 / 38,420 ticks are on the recording.
- **The picture is the Original profile's**: at the port's default headless target (1920x1440, the 4:3 rectangle
  compose uses), 35 sampled field frames (g01's end and g02) equal the 512x448 capture scaled nearest-neighbour as
  compose scales it, pixel for pixel. GPU-drawn frames (the movies, the title, the pages; 15,082 of g01..g03's 53,055 frames, most of them the opening movie) are
  drawn at the display's 512x448 and scaled up, where a 1440p window would draw them at 1440p; that is the PS2's
  own display resolution, and those frames are the ones not yet in the GS model.
- **A later part is exact**: a run fast-forwarded with EM_FAST_UNTIL to 300 ticks before g02 and recorded across
  the g01 -> g02 boundary equals the continuous run on all 900 frames (pictures, half lines) and all 720,720
  sound samples.
- **Speed and size** (measured on g01..g03): 50..75 frames a second with the encoders nice'd (the whole run about
  3.5 h); g01 (the title and the opening movie, 9,524 of 11,526 frames GPU-drawn) 524 MB, 0.16 GB a minute; g02
  (AREA11, snow) 1,461 MB, 0.24 GB a minute; g03 (AREA01) 984 MB, 0.18 GB a minute. Codecs tried on 1,500 g02
  fields (lossless all): x264rgb veryslow 1.00, slower 1.02, x265 lossless (gbrp) 1.12..1.41, FFV1 (range coder,
  large context) 3.2: x264rgb veryslow stays.

- **Window proof g74 -> g75** (`--fast-until 1379:3429 --steps 1100`: the chain fast-forwarded and checked,
  601,340 / 601,340 ticks on the recording, then 400 frames of g74's end and 700 of g75's start recorded across the
  take boundary; the take split, the captions' vsyncs and the sound cut held across it). Against the PCSX2 archive
  of g75 (`tools/youtube_video/port_compare.py PORT_TAKE PCSX2_TAKE`; a measure of the residuals, not a gate):
  - pictures: the port's frame for caption vsync c equals the original's field at c + 3 (one constant offset over the
    window, measured: the vsyncs the two sides key a tick to differ by 3 fields). The 635 field frames: 128
    identical, the others differ in 0.026% of their pixels (median; 90th percentile 0.063%, mean absolute
    difference under 0.01 levels), small GS residuals. The 65 GPU frames (the item screen, "HEALING ITEMS", where
    a recovery unit is used) differ in 92% of their pixels (mean 6.3 levels): the port draws that page with the GPU
    (crisp text and art), the original through its GS page (softer): a known L10 GS residual (port
    FINISH_LINE.md);
  - sound: per second, the port's sound best matches the original's 2,424..2,432 samples (3 fields) earlier than
    the caption alignment, the same 3 fields as the picture (within 30 samples, under 1 ms), with correlation
    0.61..0.93 (the SFX mixes differ in level and detail; the port's RMS is 80..97% of the original's); from
    second 9 (the hovercraft-boarding scene) the music and voice match at 0.9993..0.9998 (2.4..3.8% RMS
    difference) one field earlier (3,225 samples); second 8, where the scene starts, is silent in the original and
    not in the port (RMS 1,334). L09 sound residuals (port FINISH_LINE.md), recorded here as measured.

- **The whole run: DONE 2026-12-05.** `build/youtube_video/port_native/` holds all 79 takes and MANIFEST.json:
  698,138 frames, **3:14:07**, 38.6 GB, no take missing, every take contiguous, every join proven, every tick on the
  recording (674,917/674,917). How it was made: part 1 (`--port ../port-video`, 05:57..09:21, log
  `port_log/20261205-055743/`) recorded g01..g74 (600,641/600,641 ticks) and stopped cleanly at g75 for disk space; part 2
  (`--port ../port-opening-frame --resume-from g75_area20_area21`, the movie fix in, log `port_log/finale_part.out`)
  recorded g75..g80 to the end of the recording. The takes with movies recorded before the fix (g01, g02, g04, g05, g11,
  g13) were re-recorded with the fixed build and swapped in after a picture-by-picture check (framemd5 per v): only the
  movie frames differ, every other frame and the whole audio.wav are byte-identical to the run's copy. Real size rate:
  0.20 GB a minute overall (the projection held; the disk dipped to 12.6 GB free). The port branches were merged into
  port main (gates: zero warnings, test-newgame-control, test-start-at, test-norender-equal, test-movie-field,
  test_sweep 407/407, `watch_takes --check test1` 17212/17212).
  Pitfalls paid for: (1) a window that stops exactly on a take's last frame loses that frame's last sound samples (FINISH
  FAILED "the sound ends at sample ..."): give `--steps` two frames more; the stop then overruns by several hundred frames
  into the next take, whose folder is written unflagged (`partial` false), so delete it before resuming that take. (2) A
  `--resume-from` whose fast-forward ends at a segment's first tick (g05: EM_FAST_UNTIL=99:1) shows two cold fields at the
  take's start (the screen holds no earlier frame); resume from the take before and keep only the later take (g04 -> g05
  was exact).

**Composing on another computer.** Copy, with the decomp checkout's `tools/youtube_video/` (compose.py, fields.py,
gamelook.py, the caption scripts in `scripts/`): the whole `build/youtube_video/port_native/` folder (every take's
archive and MANIFEST.json). The bars' font and menu art are read from the port's `assets/` (font.emfn,
scene_snow/panel/status_hub_atlas.emha, scene_snow/panel/item_root.emir, message/message_data.emmd): export them on
that computer from the user's own disc with the port's exporters (port docs/STARTUP.md), never copy them from here
to anywhere shared; the archives too stay private (derived from the disc). Needs python3 with numpy and Pillow, and
ffmpeg (H.264 decoding, the FFV1 encoder). Then:
`python3 tools/youtube_video/compose.py --manifest PATH/port_native/MANIFEST.json --assets PORT/assets --out
master.mkv` (`--missing-scripts blank` while takes have no caption script yet: only g09 and g75..g80 have one;
`--window H:MM:SS SECONDS` for a test). The master is 2560x1440 FFV1 + PCM, about 226 GB for the run.

**Where the port differs from the original, in video time (lane DIFFMAP, 2026-12-05).** The user wants to see every
place the video's port differs from the original: `tools/youtube_video/diffmap.py` (data: `diffmap_known.json`, the
FINISH_LINE L09 / L10 residuals as areas / exact take rows / GPU-drawn page runs). `known` places them by the kept
timelines' location events and the port archives' caption vsyncs; `measured TAKE` compares a port take with its PCSX2
archive (the constant field offset, the share of differing pixels per frame, correlation and level per second; writes
`build/youtube_video/diffmap/measured/<take>.json`, ~13 min for g01); `report` writes
`build/youtube_video/diffmap/DIFFERENCES.md` + `differences.json` (the video time of each stretch; a take the port has
not finished is placed by the original's vsync count and marked estimated). **After the recording finishes, one command**
(`.venv`-less system python3 is enough): `python3 tools/youtube_video/diffmap.py all` (port_run.py manifest, measured for
every take that has both archives: g01, g75..g79, g80 once complete, then the report). Nothing is committed from its output.
Since 2026-12-05 `all` re-measures a take whose archive is newer than its measurement (a cached g01 had outlived the movie
re-record), and an `align` pass searches the original field offset (-12..+40) for every stretch where most pixels differ,
plus each such stretch's sound lag with a +-1 s window; the report says "the same pictures shown N vsyncs earlier", "a
GPU-drawn page" (item / status / title: same text and layout, the GS page's softer drawing and backdrop) or "the pictures
themselves differ". Seconds where both sides are under -60 dBFS are silence, not a difference. Result on the finished
recording: the movies are the same pictures (mean difference 0.15..1.7 of 255, decoder rounding) shown early (22 vsyncs
in g01, 11 in g75), with the picture 5.3 vsyncs ahead of its sound relative to the original in both. PROVISIONAL (user
2026-12-05): the improved fork `~/Developer/pcsx2-agent` fixes emulator timing, the recordings will be regenerated with it,
and the small timing differences are not to be chased until then.

**The movies' framing (lane OPENING-FRAME, 2026-12-05).** The opening movie's "smaller picture" in the port's g01 was a
real port bug, not the capture switch: the port fitted the whole 640x480 movie picture to the 512x448 display (its
normal 1920x1440 output too), where the original shows each field's half of the picture's central 512x384, about 1.25
times larger with the edges off screen (port GS_EXACT.md section 11 "The movie picture inside the field",
FIDELITY_FEATURES.md "Movies framed as the original's display shows them"). Fixed on port branch `opening-frame`
(from port-video). g01 re-recorded with it into `build/youtube_video/opening_frame/rec3/` (`port_run.py run --port
../port-opening-frame --steps 11526`; port_native/ untouched) and measured: the movie aligns with the PCSX2 archive at
one frame offset (24 vsyncs: the emulated disc set-up before the movie's gate is not reproduced), mean absolute
difference per channel median 1.3..1.6 levels (36 before), 3..4% of pixels off by more than 8 levels (59% before; the
rest is the platform decoder's rounding against the IPU's); every frame outside the movies equals the run's own g01
byte for byte. `diffmap.py measured` on it (`--port-dir`/`--out-dir`, written to `build/youtube_video/opening_frame/diffmap/`) keeps its one offset for the whole take (+3, the title's), which is not the movie's, so its movie numbers compare different instants: median mean absolute difference over the movie 20.1 -> 6.0 levels, share of differing pixels 0.74 (the decoder's rounding touches most pixels by a level or two); the frames after the movie unchanged (median 0.006%, 485 of 1,866 identical, as before). The sound was never different: within the movie it is the
same PCM (correlation 1.0000) at a constant lag, which the tools' per-second search (+-0.1 s around the caption
alignment) could not reach. One residual stays open: measured against the capture, the port's sound lags its own picture
by about 9.4 vsyncs in the movie (the port's frame shows the capture's vsync v + 24 and plays its v + 14.6) and by
about 4.1 in play after it (v + 23 and v + 18.9): whether that is the fork audio tap's own
latency or a real A/V offset (the movie's IOP stream start, which the port does not translate) is not measured. Every
take with a movie now has the fixed framing in `port_native/` (merged to port main; see "The whole run" above).

## 9. What the recording lane does first

1. **Probe (hidden, 2 minutes of play):** from the title state, inputs OFF in the config, drive
   `pad_set` for a few hundred frames with `arm`'s `input_log` and tables on; confirm that
   `input.log` records the scripted pad, that `timeline(records)` replayed by `replay` is exact,
   and that `write_rec` gives a `take.rec` the port's `watch_takes --check` accepts. If the
   fork's input log does not record `pad_set`, fix that before anything else.
2. **Pacing and sameness (1 minute each):** the closed-loop step rate visible with sound on
   (decide 59.94 Hz pacing or the slower-than-real-time fallback, and tell the user); then the
   same segment hidden from the same state: equal `input.log` and end hashes (8.7). Test the
   pause flag and `resume` on the probe too.
3. **Scout the blockers hidden**, in route order, from our own states (allowed: `fork_refs`
   beats; constructed cards only for information, never in the chain): B1 from a07b_07 / a04e_00
   (the lift [36] / console [37], then [68] / [69], then the box stack); B2 (does flag 0x2C = 1
   from AREA15's 0x824E50 lay the bridge flat; what gates 0x824E50); B3 (AREA00 sub 2's [30]);
   B4 (AREA14's bench). Record each finding in the port's route docs as usual.
4. Build the threat monitor's policy table from section 3.2 and check it on two played stretches
   (S09's boss approach and S15's AREA03 stair, where the exploration died), hidden, from our
   recorded beats' states, before the chain needs it.
5. Then record the chain from `g01`, Part A first (all played), each tag and every section 3.4
   item on the way, checking each stretch's floor (3.6), and stop at the first stretch whose
   scouting is not done; pause there (8.7) so the emulator is free.
6. After the chain reaches CP35, record S36 as section 5 says, and update this document's
   status lines with the kept takes and their checkpoint ticks.

## 10. Recording lane GUIDED-1 (2026-11-04): what was built, measured and kept

**The driver** `tools/record_guided_run.py` with `tools/guided_run/segments.py`, as section 8:
`GuidedSession` is a `pcsx2_session.ForkSession` (so route_capture's `Route` and every beat
function run on it unchanged) launched with the guided config (input sources Keyboard / SDL / Mouse
off, StartPaused, the take's own card, MTVU off), with the input log and the rows / movie tables
armed before the first tick, and memory writes refused (`Route.teleport` raises). Commands:
`take NAME --segment SEG [--hidden] [--dry]`, `resume` (the next segment of `segments.PLAN` after
the last kept take; removes the PAUSE flag), `verify`, `show` (a kept take's pad in a visible
window, read-only, scratch card), `fork TAKE`, `list`, `probe`, `selftest` (the path guard refuses
the user's recordings; every segment has a `src`; neither file names the user's folder). A try is
recorded into `_tries/<take>/tryNN`; when it reaches its predicate, meets its floor and replays
exact it is renamed to `build/guided_play/<take>` and the take's other tries are deleted by the
checked remover. `--dry` is a hidden rehearsal (not verified, deleted, recorded in chain.json's
`tries` as a dry run). Route beats are reused through `segments.beats(...)`: each beat starts with
one fresh row on the default sampler (as `run_beat`), and their counter pins (`br_pin`, `dmg_pin`,
`opt_pin`) are no-ops (they waited for counters of the beats' original sources).

**Probe results (section 9 steps 1 and 2).**

- `pad_set` is in the input log (source 1 on every vsync after the first `pad_set`; source 0, the
  neutral host pad, before it). The 120 s probe (title, NEW GAME, the movie, the opening, then a
  synthetic stick and Square pad) replays **exact** with `input_timeline` offset `record vsync -
  start vsync - 1` (`SHIFT = -1`, the same rule as the user's takes), hidden and visible.
- **Hidden and visible are the same gameplay:** the probe played hidden and visible from the title
  state gave byte-equal `input.log` (538,912 bytes) and equal end hashes and EE cycle
  (138,304,582,715).
- **Pause:** a PAUSE flag mid-take ended the try, deleted it, released the lock, left no emulator
  and set chain.json `paused`; `resume` then recorded g01.
- **The port accepts take.rec:** `tools/watch_takes.py --check --root <folder> --port
  ../extermination-recomp` (port branch `guided`, commit 1a942ab3, not merged) played the probe's
  take.rec: the load and the opening cutscene exact; the synthetic gameplay pad leaves at offset 75
  by 0.10 units (a port difference on a pad no person would play; not followed up).
- **After the opening the player cannot move until about 72 ticks past first control** (measured
  from g01's end: a held stick moved the player only from the 42nd tick after the load, which ended
  30 ticks past control). It is the game's own state (the same in a continuous play), so a segment
  that starts at first control idles first; route_capture's `goto` otherwise reads the wait as
  stuck.

**Pacing (step 2): slower than real time.** The emulator's own frame limiter, stopped and
restarted every tick, gave 12.9 ticks per second visible (the game runs one tick per vsync). The
driver therefore runs the emulator uncapped and sleeps to keep emulated time at or behind 59.94
vsyncs per wall second (the sleeps only space the steps; nothing emulated depends on them).
Measured per tick in AREA11 gameplay, with the host under a parallel port build (load average 20
to 65): hidden (software renderer, no window) 10.7 ms, 91 ticks/s; visible Metal with the window
38 ms, about 26 ticks/s (0.43x real time); visible software renderer 64 ms. Sampling the game
costs under 1 ms; the time is the visible emulator's frame. So the visible takes play at roughly
0.4x to 0.5x speed on this host while other lanes build: exact, but slow motion to watch (the sound
follows emulated time, so it is stretched and broken up by the per-tick halts). Re-measure on an
idle host; the alternatives are hidden takes (8.7) watched later with `show` (which plays the
recorded pad continuously, at the emulator's own speed) or the port's `watch_takes --root`.

**Kept takes.**

| Take | Stretch | Ticks | Tries | End (CP) | Health / infection / charge |
|---|---|---|---|---|---|
| g01_title_newgame | S01: title, NEW GAME, the movie, the opening | 1,898 | 1 visible (+1 paused, deleted) | CP01 first control, AREA11 | 100 / 0 / 0 |
| g02_area11 | S02: AREA11, the main line (beats 01..08, 10..15) to the AREA01 arrival | 12,243 | 2 visible (try 1 deleted) | CP02 AREA01 sub 0 entry 4 | 100 / 0 / 8 |

Both replay exact (g01 73 s, g02 183 s hidden). The port plays the stitched chain to the AREA01
arrival (`watch_takes.py --check --root ../extermination-decomp/build/guided_play --port
../extermination-recomp g01_title_newgame`). The gameplay segments once left the recording by a pi/8
heading: watch_takes fed a guided take's pad one tick early (guided takes replay with `shift: -1`,
user takes with the -2 rule); fixed in port a846d5c6, after which the chain from the title plays
144,038 of 144,038 ticks exact, all 318 segments, into AREA19 (user report 2026-11-18). g02 visible took 17.9 ticks/s
(0.30x real time) on the loaded host. Try 1 (the pickup variant) took the ledge ammunition, the
map and the tower's item, then 12_crevice_jump could not start from the plateau ladder's foot;
try 2 (the main line) was kept, so g02 holds none of the optional AREA11 pickups (the battery
only). The variant now re-walks 11_crevice_prompt after the ladder (not rehearsed).

S02 rehearsals (hidden, deleted): the main line (FIRST_LEVEL_ROUTE beats 01..08, 10..15) reached
the AREA01 arrival at health 100 (12,243 ticks); with the BRANCH pickups, br_00 (ledge ammunition),
br_01 (the map) and br_09 (the cage key) were taken, but 10_cage_roof_roger cannot start from the
cage floor where br_09 ends, so the cage key is left out until a way back up is scripted.

**B1 scouting (hidden, from `a04e_00_hall`: health 55, infection 85; throwaway, deleted).**

- **The console [37] works from the hall floor (M).** The walk south of the pillar, (436, 150) ->
  (430, 192) -> (400, 192) -> (375, 190) -> (360, 178) -> (357, 160), passed (f219; the pillar did
  not stop it, unlike a04e_s1_hoist's line north of it); Use at (362.5, 151.8) facing +x took at
  f274 (the player in the scripted action 0x41 until about f500), and the lift [36] at (375.9,
  167.7) rose from y 14.9 to 24.9 between f394 and f454 and stayed up. The box [39] stands at
  (397.2, 24.4, 167.7), beside the pillar (x 390..404), and did not move: so the guide's "crate"
  the side switch raises is the lift [36] itself (L).
- **Not reached: standing on the raised lift.** The push to its west face from (361.9, 173.7) was
  knocked off by the hall's creatures (infection 85 -> 100 at about f630 while waiting at the
  console; health 55 -> 11 by f828 west of the lift, 0 at f1494). Whether the lift top (24.9) leads
  on to the machine blocks (top 47) or the pillar (53.9) is still open; the route there must arrive
  near full health and clear or outrun the hall's creatures first (3.1), which a scouting start at
  55 / 85 cannot.

**Not done in this lane (next lane, in this order):**

1. B1 again from a healthier start (the chain's own CP19, or a04e_00 after healing): [37] by the
   south walk above, then climb the raised lift [36] from its west face with `next_climb` (yaw
   +x), then try north onto the machine block (x 368..383.7, z 139..169.6, top 47) and east onto
   the pillar (top 53.9); then the platform [68]. Shape: `rc.open_session` on the beat state,
   `use_sixteenth_sampler(r, owners=A04E_HOIST)`, `sixteenth_run`, `l18_use`, `next_climb`;
   outputs in `build/guided_scout/` (deleted after). B2, B3, B4 as section 9 step 3.
2. S02's cage key (a return from the cage floor to the 08 end), then S03 onward as segments built
   from the route groups' beat lists (`A01_BEATS`, `A00_BEATS`, ...), each rehearsed with `--dry`
   before its visible take; add the dog tags and section 3.4 items as small beats.
3. The threat monitor of 8.2 is not written: the reused beats carry their own (route-era)
   handling; build it before S09 (the boss) and S15 (the AREA03 stair).

## 11. Recording lane GUIDED-2 (2026-11-16): pacing, the threat monitor, scouting

**Pacing (re-measured, load average 14 to 19 while the port lane built):** visible 18.3 ticks per
second (0.31x real time; the same with the host display's vsync off in the window's present,
17.7), hidden 89.6 ticks per second (1.5x). The user then asked for hidden takes (2026-11-16,
going to sleep): from g03 on the chain is recorded `--hidden` and watched later with `show` or the
port's `watch_takes --root`. `probe --from-chain --shifts ''` measures the rate in gameplay from the
chain's last end (throwaway, deleted).

**Hidden takes run on Metal (renderer 17), not the software renderer.** A hidden take stepped tick
by tick with renderer 13 did **not** replay exact: g02's first hidden try and two 30 s probes from
g01's end diverged at the first tick the player moves (the low bits of the position; the applied
pads in `input.log` and `replay_input.log` byte-equal), with or without the threat monitor's
reads. The same probe hidden with renderer 17 (no window, uncapped, muted) replays exact at 86
ticks per second. GUIDED-1's hidden-equals-visible check only covered the title and the opening,
where the pad does not move the player. `GuidedSession.take_renderer`: 17 for every live take
(`GUIDED_HIDDEN_RENDERER` / `GUIDED_VISIBLE_RENDERER` override it), 13 for the continuous replay.

**The threat monitor** (`tools/guided_run/threats.py`, section 8.2): `GuidedRoute` (a
route_capture `Route`) calls `Monitor.before_step` before every tick of a beat. One Pine request
per tick reads the whole actor pool (0x100 records: +0x00 status, +0x10 behaviour, +0x34 hit
points, +0xB0 position) and the player (health, infection, action, position, yaw, the selector and
status bytes, magazine, reserve, the healing items C64 0x1E / 0x1F / 0x20). Its policy table is
section 3.2's (bugs and worms: melee; leapers, flyers, beasts: R1 lock and Circle bursts; large
creatures and gunners: evade, the beat runs on; pods, pads, tendrils, mounds, strikers: hazards,
logged). It acts only in free control (selector 0, no status page, action 0) and only with what the
segment allows (`r.guarded(allow=...)`; `r.calm()` for precise sequences): rock the stick out of a
grab (0x3B / 0x3C / 0x3D), melee a bug in front (turn, Circle, up to four swings), a burst of at
most 8 rounds that stops after three rounds without damage or when the player is hit (rule 3.1.1:
never a stand), heal from the HEALING page (START, ITEM, HEALING, LEFT, Cross) under the floor when
no creature is within 40, or at once under 35. Every take writes its log (`threats.json`: hits taken
with the creatures near, actions, minimum health). Tested hidden on a04e_00's hall: the heal took
health 55 -> 85 with recovery A; the pistol bursts on the leaper landed 9 of 72 rounds (100 -> 55
HP) before the burst limit was added: **the pistol does not hold a leaper**; the monitor's bursts are
for flyers and finishing, the leaper needs the shotgun (S09's room).

**B1 (AREA04 sub 1's hall to the upper level), scouted hidden from a04e_00 (health 55, infection
85, pistol only):**

- **Height map (the port's sub-1 EMCL, highest floor per point):** the machine blocks are x
  370..382 and 391..403, z 139..170, top 47; above them the north strip (x 385..406, z 139..169) at
  56 and the north balcony (x 340..382, z 142..172) at 55; the pillar x 391..403, z 172..182 top 54
  joins the strip at z 170; the floor round them is 13..15 (the gap between the blocks, x 383..390,
  is floor). So pillar, strip and balcony are one upper level, 40 above the floor.
- **The lift [36]'s platform** (raised by the console [37], y 24.9; its top 26.4) stands north of
  block 1 (x about 370..385, z 170..184). Measured: from (377.5, 13.7, 187) facing -z, Cross grabs
  its edge and the pull-up stands the player at (377.5, 26.4, 180). Once, from the platform's east
  edge (385.6, 26.4, 174) facing +x, Cross grabbed the pillar's face (hang at y 33.4, action 0x10);
  that try had no stick on the hang (fixed since), so the pull-up onto the pillar top (54) is the
  next thing to see.
- **The hall's creatures decide it:** the leaper (0013D2D0, 100 HP, resting at (495.7, 218.9))
  wakes as soon as the player walks (about 250 ticks after the start, whatever the path) and the two
  gunners (00147390, 180 HP) follow; at 55..85 health with the pistol every try ended under 20 or
  dead before the pillar. B1 is to be finished from the chain's own CP19 state, armed with S09's
  shotgun and shells (kill the leaper first: shotgun under 20), healed to the floor first.
- Walk that reaches the console without passing south of the pillar: (409, 150), (409, 186), (386,
  186), (366, 182), (361, 165), (360, 155), then `l18_use` at (362.5, 151.8) facing +x (new).

**B2 (AREA01's drawbridge), code (byte-matched C):** the bridge 0x826200 sets its tilt only at its
load (state 0): 10 degrees with flag 0x06, 60 with flag 0x08, and **flat (0) whenever flag 0x2C is
non-zero**, so the value 1 from AREA15 is enough, at the next AREA01 load. AREA15 sub 0's 0x824E50
(func_overlay_AREA15_00824E10) stays (state 1) only while flag 0x2C is not 0xFF and flag 0x26 is
0xFF (001BA1C0 tests 0xFF); it starts script 0x829330 when the arrival entry byte D_00810702 is 1
and D_00810784 (flag 0x2C) is 0. Flag 0x26 = 0xFF comes from AREA19 sub 1's [53] script 0x82D590
(item 0x24, S21; the constructed k00 card's derivation). So S21 then an AREA15 sub 0 arrival at
entry 1 opens the bridge; which door gives entry 1 is the next read. (AREA14's [5] arrival script
also sets flag 0x2C = 0xFF, k01_02: after the power plant the bridge is flat anyway.)

**B3 (AREA00 sub 2's boss), code + one hidden try from k01_00 (constructed, information only):**
[30] 0x825E80 (its caller 0x825D70 stays while flag 0x2B is not 0xFF) starts script 0x82ABC0
when the player enters the quad at 0x82B740, read from RAM: **x -60..-48, z -1622..-1581 (y -45)**;
at the script's end counter 0x2B = 3, it spawns the group 0x827F50 (the boss) and starts music 0x17.
The height map shows the quad beside a strip at y -44 (x -48..-24, z -1660..-1540) over the -60
floor that runs west to the reader's floor; the try walked k01_01's east line to (0, -60, -1578)
and west to x -15.5, where a wall stopped it (the strip's east face; a grab was not taken under the
bugs). Next: reach the strip from its south or north end (z -1660 / -1540) and walk west into the
quad; the arena is then the way to the reader [19] (the guide's order: boss, then Security Room).

**B4 (AREA14):** not scouted in this lane.

**g02 re-recorded with the AREA11 pickups (fork back to g01).** The BRANCH pass's "ammunition"
beats are healing items: br_00 takes recovery A (C64 0x1E, g[3] on the 220 ledge), br_12 recovery
B (0x1F, g[2] on the 355 top); br_01 the map. Healing is what the B1 hall showed the run lacks, so
the chain was forked back to g01 (`fork`; the old g02 moved to `_tries/` and deleted once the new
one was kept) and S02 re-recorded with br_00, br_01, br_11..13. The plateau ladder's foot is cut
from the crevice by two pipes (EMCL: top 280, z 360..385 and z 275..290): `_plateau_to_crevice`
climbs onto the first facing -z and the second's end at (472, 291.5) facing -z (as
11_crevice_prompt does), then 12_crevice_jump. The yard's recovery A (br_10) and the ledge magazine
(br_05..08) start from 09_fence_door's end and stay out; the cage key (br_09) too.

**Kept takes (all hidden from g02 on, Metal, exact replays):**

| Take | Stretch | Ticks | Tries | End | Health / infection / charge | Healing held |
|---|---|---:|---|---|---|---|
| g01_title_newgame | S01 | 1,897 | 1 (GUIDED-1, visible) | CP01 first control | 100 / 0 / 0 | - |
| g02_area11 | S02 with br_00, br_01, br_11..13 | 17,403 | try 2 (try 1 on renderer 13 replayed off) | CP02 AREA01 entry 4 | 100 / 0 / 8 | A 1, B 1 |
| g03_area01 | S03: a01_s0, s2, s5, out, a01_00, 01, s1, 02..07 | 22,514 | 1 | AREA00 sub 0 entry 0 | 100 / 0 / 8 | A 2, B 1 |
| g04_area00 | S04: a00_00..10 (a full-stick walk to the cage door before a00_04) | 11,522 | 1 | AREA01 entry 0 (the shaft landing) | 100 / 10 / 8 | A 2, B 1 |

No dog tag yet (tag 5 in AREA02 is the first, S05). chain.json state `paused` at g04.

**S05 (AREA01 -> AREA02) is not kept: the bugs' bites.** Four dry runs from g04's end all ended
with infection 100: bites (+10 each) at a01r_02's bridge, (0, 0, -553..-568), and in AREA02 sub
0 at (293, 0, 31), (287, 15, 38), (428, 15, 94). With the monitor's melee one run reached the AREA04
arrival at 58 / 100 (below the 80 floor), another failed at a02_04's panel Use; without melee, and
with the bugs shot by the pistol lock (`shoot_bugs`: 47 rounds), a01r_02's walk stalled under the
bites at the bridge. The bed (a02_s0, the vaccine from a01r_01's event) is in the supply room
before sub 0, so it does not cure the sub-0 bites. **Two live runs of the same segment from the
same state did not play the same** (the melee configuration reached AREA04 once and stopped at the
panel once): the closed loop reads emulated state, and the tick-stepped live emulation is not
repeatable run to run, while each take's own replay is exact. So a try that fails can succeed
unchanged; the driver's tries are not a strict function of the input.

**What the next lane does first** (GUIDED-2's list; item 1 and the tag in item 3 were done by
GUIDED-3, section 12):

1. S05: look at where the bridge's bugs come from (are they the a01r_s0 pickup's crate, or the
   event's?) and whether variant 1 (no a01r_s0) avoids them; run past the bridge without stopping
   (the beat's `walk_path` stalls when a bite interrupts it: push through with
   `rc.sixteenth_run`-style rocking); in AREA02 sub 0 avoid the three bite spots or take the bed
   *after* sub 0 (a detour back to the supply room), or accept 80 / 100 and cure at the next bed
   (AREA07). Then S06 / S07 (segments written, not rehearsed).
2. B1 from the chain's own CP19 with S09's shotgun: kill the leaper first, then the console [37] by
   the north walk, the lift's platform from (377.5, 187) facing -z, the pillar from the platform's
   east edge facing +x (pull up with the stick), then the strip and the balcony. B3: the strip's
   south or north end into [30]'s quad. B4 not started.
3. Dog tag 5's place in AREA02 sub 0 (316, 15.9, 96.4) is 112 units west of the third bite spot on
   the y-15 platform: scout it with S05.

## 12. Recording lane GUIDED-3 (2026-11-16): S05..S09 kept, the storage boss killed

**Kept takes (hidden, Metal, exact replays; one try each):**

| Take | Stretch | Ticks | End | Health / infection / charge | Healing A / B / vaccine | Tags |
|---|---|---:|---|---|---|---|
| g05_area02 | S05: a01r_00, 01, s0, 02, 03, the bed a02_s0, a02_00..03, dog tag 5, the panel, a02_05 | 21,324 | AREA04 entry 0 | 100 / 40 / 0 | 2 / 1 / 0 | 5 |
| g06_area04 | S06: a04_00, 01, s2, 02..05 | 8,950 | AREA22 entry 0 | 100 / 40 / 0 | 2 / 1 / 0 | 5 |
| g07_area22_area06 | S07: a22_00..02, a01u_00..02 | 4,761 | AREA06 arrival | 100 / 40 / 0 | 2 / 1 / 0 | 5 |
| g08_area06 | S08: a06_00, the crate and the south corridor (vaccine g[8], dog tag 4) before door [2], the keypad, booster A g[2], out, the running jump, door [1] | 6,631 | AREA01 entry 7 | 90 / 60 / 0 | 2 / 1 / 1, booster A 1 | 5, 4 |
| g09_storage_boss | S09: a01v_00..02, a22b_00..01, door [45], the NPC's card, the shotgun (fitted), the zoom scope, shells (12), door [45] out, the reader, the creature killed with the shotgun, dog tag 1, the lift | 21,855 | AREA13 entry 0 (CP09) | 100 / 80 / 0 | 1 / 1 / 1, booster A 1 | 5, 4, 1 |

The charge is 0 from g05 on (the panel [24] and the switch took the 8 half-units): no save until
a recharger (AREA13 [60], S10).

**S05: what changed.** The bridge's bugs are the event's own group 0x829220 (FOURTH_LEVEL_ROUTE:
six 0012A5D0, three placed at (-12.4, -547), (11.2, -549), (17.9, -548) at the bridge's south
foot, spawned at the event's end), so they meet every variant; with the monitor's melee the
bridge cost one bite. The supply-room bed then cures it (the vaccine from the event); sub 0
added 40 more (the wreck's climb at (293, 0, 31), the platform). The panel Use is preceded by
`clear_bugs` (stand while the monitor melees anything within 14) and made calm. **Dog tag 5**
is in the lane between the crate stacks (EMCL: x 310..320, z 54..98, y 15): north from (314,
46) to (316, 88), Use facing +z from (316, 93.4) (C64 0x31). The supply room's vaccine (88.4,
9.7, -269.9) is behind the room's south wall (z -251), not reachable from the arrival.

**Crates and generator pads.** Most cheap-looking items near the line are inside crates
(001551B0 placements at the item's position: AREA04 g[3], g[5]; AREA22 g[1], g[3]; AREA06
g[10]; AREA13 g[8]), and the crates stand round generator pads (0015A2C0) that keep spawning
bugs. A scout toward AREA04 g[5] (three pads) went 40 -> 90 infection in 800 ticks: every
melee swing (action 0x36) was answered with a bite (0x3E). **Standing still near a pad is the
worst thing the run can do** (a dry run that waited at AREA06's run-up for the bugs to clear
ended at 22 / 100): crate items are left out, and the monitor's melee is only for a bug in
reach on the way.

**S08.** Booster A (g[2]) is taken from (-340, -667.5) facing it (something stops the player at
z -668; the item is at (-343.7, -674.5)). The vaccine g[8] and dog tag 4 (C64 0x30) are in the
west / south corridors (EMCL: floor 60 over x -368..-356, and z -700..-682 east to x -300); they
are walked **before** door [2], because the running jump over the beam's quad must follow the
room at once: in three dry runs a bite at the run-up (-297, -595) turned the jump into a walk
onto the quad and the beam dropped the player into the pit at (-236.7, 19.2, -580.8). The
run-up is approached exactly ((-297.2, -594.9), the point the route beat jumped from) and the
jump aims at z -586.5 (the beat aimed at -584).

**A take's Use right after a pickup.** Door [45]'s Use from inside its room was refused five
times right after the zoom scope / shells takes and taken after 600 idle ticks (the room has no
creature); `take_item` now waits for 40 ticks of control and the room idles 600.

**S09 (the storage boss), scouted hidden from saved chain states (build/guided_scout, deleted):**
door [45] (the a04_use predicate 'out of control', not a06_use's door program: refused twice
from (440.3, 114.5)), the NPC's card, the shotgun (capture_boss_fight.beat_shotgun: fitted),
the zoom scope from (442, 78.6) facing -x (the pocket is blocked from the south), the shells
from (461.6, 56) facing +x (6 -> 12), door [45] out, the reader [50] (a generator pad stands
6 units from its Use point; a bite once knocked the player north and the press took the
document g[1] instead; the document is not reachable from there), then the creature, found in
the live pool (the route's node addresses differ: [3]'s +0x240 read 0 and a scout died
waiting): R1 and Square every 50 ticks killed it, dog tag 1 dropped and was taken. One scout
reached AREA13 at 36 / 100 (a -25 bite as the creature arrived, three spits +10; the fork
recording entered at about 100 / 20 and ended 100 / 50); one dry run's lift Use right after
the tag's take did not start the ride in 3000 ticks (now retried until the ride starts). The
full dry run of the segment from g08 then reached **AREA13 at 100 / 80 with dog tags 5, 4, 1**
(one recovery A used before the fight). The floor is 30 / 100 because the infected latch is
likely here. Booster B (AREA13 g[3], (703.6, 158.9, 1334.8), free, not in a crate) is 92 units
from the AREA13 arrival: S10 takes it first (the path leaves the arrival's pocket by its
south-east side, z 1262, then north at x 708..712, then west along z 1318..1326; EMCL, not
walked). AREA13's recovery A g[8] near the arrival is in crate [26] by
the pad [69].

**What the next lane does first:** S10 (AREA13): booster B g[3] at once (the infection is 80;
the walk above, EMCL only), then the parka scene, the recharger [60] (charge 0 since g05),
the flamethrower g[2] / missile launcher A g[0] if free (check `overview.json` placements for a
001551B0 crate at the item's position first; skip crate items) and dog tag 12; the segments
S10.. are not written yet (`tools/guided_run/segments.py` PLAN ends at g09). Scout from a kept
take's `end.p2s` with `record_guided_run.py scout NAME --state ... --script beats --arg
'beat,...' --save` (any beat of the segment table, the monitor acting) and the
`tools/guided_run/heightmap.py` EMCL map (floors, `--walls y0,y1`) before writing a beat; use
`--dry` before each take. Then S11.. and B1 from CP19 with the shotgun (section 11).


## 13. Recording lanes GUIDED-4 and GUIDED-5 (2026-11-16): S10 kept, S11, S12

**Kept takes (hidden, Metal, exact replays):**

| Take | Stretch | Ticks | Tries | End | Health / infection / charge | Tags, items |
|---|---|---:|---:|---|---|---|
| g10_area13 | S10: AREA13 (NINTH a13_00..03, ELEVENTH a13c, TWELFTH a13d, a19b_00) | 27,427 | 1 | AREA19 entry 10 | 85 / 0 / 4 | 5, 4, 1, 12; the flamethrower, the cold protection, the crowbar; napalm 3, shells 6 |
| g11_area19 | S11: AREA19 sub 0 (TWELFTH a19b_01..02, THIRTEENTH a19c_00..07), recovery A g[14] | 20,025 | 1 | AREA19 sub 1 door [52] | 85 / 0 / 4 | 5, 4, 1, 12; recovery A 2 |
| g12_area19_area15 | S12: AREA19 sub 1 -> sub 0 -> the stair tower -> AREA15 (FOURTEENTH a19d_00..20, `_a19d_alcove` for a19d_04) | 26,280 | 1 | AREA15 sub 0 arrival | 67 / 20 / 4 | 5, 4, 1, 12; recovery A 1 |
| g13_area15 | S13: AREA15 (FOURTEENTH a15_00..01, FIFTEENTH a15b_00..04), the bed [16] | 22,655 | 1 | AREA19 sub 1 entry 4 | 100 / 0 / 4 | 5, 4, 1, 12; C64 0x06, 0x25 |
| g14_area19_area03 | S14: AREA19 sub 1 -> sub 0 -> AREA03 (FIFTEENTH a19e_00..07): the truck [46], the battery, the panel [24] | 10,687 | 1 | AREA03 entry 1 | 80 / 50 / 4 | 5, 4, 1, 12; C64 0x1C |
| g15_area03 | S15: AREA03 (FIFTEENTH a03_00, SIXTEENTH a03b_00..06; `_a03b_item2a`, dog tag 3) | 17,336 | 1 | AREA08 entry 0 | 65 / 70 / 4 | 5, 4, 1, 12, 3; C64 0x2A |

**Booster B could not be taken first.** The AREA13 lobby around the arrival is walled in (the
EMCL walk of section 12 does not exist in play) and its generator pad's bugs bit twice in a
scout that stood at the lobby's north wall. Booster B g[3] is taken where the original order
reaches it: the roof stair after the blast (`_a13_cure_napalm`, 100 / 0).

**AREA13 is loaded once in the chain** (from the AREA04 lift, as NINTH's a13_00 did), while
ELEVENTH / TWELFTH (a13c, a13d) were recorded on its second load, where later nodes sit lower:
their owner addresses are wrong here. `find_node` / `g13_owners` find [44] (0x823E90) and the
hatch [63] (0x826850) in the live pool by behaviour and position.

**Outdoors.** Outdoor pickups need `a13_take` (the idle player plays the cold clips, which
break the approach and settle of a plain take); full-stick walks circle a waypoint (`a13d_go`
eases the stick near it).

**Skipped on purpose.** Missile launcher A g[0]: two 00141D20 beasts at x 590..640, z 770..830
grabbed a scout twice (100 -> 45). The flamethrower detour (napalm g[1], flamethrower g[2])
cost 1,160 ticks and met no creature, so it stays. AREA13 crates g[4], g[6], g[7], g[8]
(generator pads). **Dog tag 11** (AREA19 sub 0 g[10], the y-190 platform under the walkway) is
deferred to S21: two scouts met the bugs and a generator pad there (one jumped off the
platform's west edge under a bug; one took the tag, then went 0 -> 100 infection while the bugs
held it near the ladder). `_a19_tag11` stays written for that visit.

**S11 (AREA19 sub 0 -> sub 1 door [52]).** TWELFTH a19b_01..02 and THIRTEENTH a19c_00..07, with
recovery A g[14] ((956.8, 210.4, 826.1), free, on the y-210 floor) taken on the way to the
ladder at z 859.5 (`_a19c_ladder959_g14`). Battery 24 g[4] (877.2, 210, 976) and missile
launcher B g[3] (850, 210, 1013) are left for S23: their y-210 floor (EMCL: x 830..920, z
970..1018, under the y-265 deck) joins only the y-220 strip to its north (z 1024..1048) and the
y-200 floor beyond it; a pit (y 130..140) and the y-230 roof separate it from S11's y-210 floor
(z 820..892) and from S12's west deck.

**S12 owners.** The FOURTEENTH beats read fixed node addresses of the route's own sub-1 load
(A19D_OWNERS: creature A 0x7A7980, creature B 0x7A7C70, the bugs, [34]..[40], [46], the seal
[48], door [49]). `_a19d_owners` (the segment's first beat) finds each in the live pool:
the static owners by behaviour and their position in the route's a19c_07 end snapshot, the
two creatures (0012E3A0) by the nearest to where the route met them (A west of the fire near
(819.5, 909.2), B south near (809.8, 843.0)), then rebuilds A19D_SPANS.

**S12 scouted and dry run (GUIDED-5).** Scouted hidden from g11's end in four parts (00..03,
04..08, 09..16, 17..20), every beat as written; the first dry run then ended at 69 / 70: the
bugs of the lift's west side (three 0012A5D0) took infection 20 -> 60 while a19d_04's three
climb tries at x 795.4 stood there (an exploration lead that starts no climb). `_a19d_alcove`
walks straight on: the dry run reached AREA15 at 67 / 20. The losses that stay: creature A's
spit across the fire (85 -> 55 over a19d_00..01, as in the route's own capture: 67 then 52),
creature B's blow at 17 units (-20), the flyers of the west deck and the bar 1195. The g[3]
heal (item 0x1E, +30) and one recovery A (the monitor, below 35) bring it back. Floor 45 / 50
(AREA15's bed [16] cures in S13).

**Lessons (both lanes).** Never stand still near a generator pad; crate items near pads are
skipped; a Use right after a pickup can be refused (wait 40 ticks, retry); find enemies and
owners in the live pool, never by recorded addresses; a dry run from a kept take repeats
exactly (the same inputs give the same machine), so a failed dry run fails the same way until
the beat changes.

**S13 (AREA15): dog tag 9 deferred to S22.** The tag (AREA15 sub 1 g[6], (863.4, 290.1, 973.3),
free) lies in the hall's north corridor (EMCL walls at y 291..300: z 955..975, x 765..895). A
wall at z 939 closes the entry's area (x 891..930, z 900..936) to the north and a room stands
under the mezzanine (x 780..860, z 870..950), so the walk goes round it (south through x
865..885, west along z 850..865, north along x 765..775, east along the corridor). A scout from
g12 stopped between the crates [10] / [11] (822.6, 849 / 863) at (834, 860) with a hit (67 ->
57, nothing in the monitor's list) and a clip it did not leave in 600 ticks. `_a15_tag9` stays
written; the second visit (S22, Cindy in the infirmary) passes the hall again. S13 is the
route's a15_00..01 and a15b_00..04 (the bed [16] cures to 100 / 0).

**S14 (AREA19 -> AREA03).** The route's a19e_00..07 as written (their owner rows are read only,
so the fixed A19E_OWNERS addresses do no harm). The truck's Use point stands by a generator pad
and a tendril field: 0 -> 40 infection while the EVENT page is worked there (+5 / +10 a touch);
the first dry run reached AREA03 at 80 / 50. Floor 50 / 60.

**S15 (AREA03 -> AREA08).** Tag 10 (sub 2 g[0], (763.3, 25.1, 629.9)) is in a room walled off from
sub 2's entry (EMCL walls at z 650 and 660, x 760..790): not on this visit. (Wrong: those walls are one block, passed round its east end; section 37.) Tag 3 (sub 1 g[7]) is
12 units from g[3]'s Use point (`_a03b_tag3`): taken. Tags 6, 7, 13 are not scouted. The route's
a03b_03_item2a closed one of [22]'s pages and timed out waiting for control while the next page
stood open (two dry runs); `_a03b_item2a` presses Triangle while any page is up and leaves the
item 0x1F heal to the monitor (C64 0x1F: 2 kept). The leapers (0013D2D0) of sub 0 / sub 1 took
infection 50 -> 70 in one touch near (377, 55, 663); floor 50 / 70.

**Next (S16..).** S16 AREA08 (SIXTEENTH a08_00..06): write the segment from the route's A08
beats; the chain stands at 65 / 70, so a cure (a bed, booster B, the vaccine) is the first thing
to look for in AREA08's overview. Then S17.. as section 2 and B1 from CP19 (section 11). AREA03's EMCL is in
the port's `assets/levels/03/sub*/area03.emcl`.

## 14. Recording lane GUIDED-6 (2026-11-16): S16..S19 kept

| Take | Stretch | Ticks | Tries | End | Health / infection / charge | Tags, items |
|---|---|---:|---:|---|---|---|
| g16_area08 | S16: AREA08 (SIXTEENTH a08_00..06; booster A, the recharger [8]) | 12,624 | 1 | AREA03 sub 2 entry 1 | 85 / 75 / 36 | 5, 4, 1, 12, 3; booster A used; recovery A 1, B 2 |
| g17_area03_area04 | S17: AREA03 sub 2 -> sub 1 -> AREA04 (SIXTEENTH a03c_00..01, SEVENTEENTH a03d_00..01; the deck leaper shot) | 4,630 | 1 | AREA04 sub 1 entry 2 | 85 / 75 / 36 | shells 4 |
| g18_area04 | S18: AREA04 sub 1 (SEVENTEENTH a04d_00..02) | 11,918 | 1 | AREA07 entry 0 | 65 / 75 / 36 | C64 0x29; recovery A 2, B 2 |
| g19_area07 | S19: AREA07 (SEVENTEENTH a07b_00..07; the vaccine g[1], the bed [21]) | 19,607 | 1 | AREA04 sub 1 entry 10 (CP19) | 100 / 0 / 36 | flags 0x15, 0x25; CC3 0x11, 0x14, 0x62; recovery A 3, B 2 |

**Booster A is the cure in hand (C).** The HEALING page (002160B0, BM) lists the kinds 0..4
whose counts D_00810C82..86 are not 0, cursor on the first; d-pad DOWN moves one entry (RIGHT
does not: a scout used recovery A instead). Kind 3 (C64 0x21, booster A): health +30 and
infection (D_0081085C) -30, floored at 0, unless the infected latch D_00810707 is set; kind 4
(booster B): 100 / 0. `segments.use_healing(r, item)` picks any of them and checks the count.
S16 opens with booster A at the lift's arrival: 65 / 70 -> 95 / 40.

**AREA08's west room (sub 0).** The bugs (0012A5D0) there could not be killed: 66 light-melee
swings, 30 pistol rounds (R1 lock) and 2 shotgun shells in three scouts killed none (they block
the walk like a body about 5 units round: the monitor's "near bug 5.0"), and every swing was
answered with a bite. The magazine g[3] is inside the box [37] at the bug home 0x825100[9]
(298.2, 658.9): six bites there in a scout (40 -> 100). The hive mound (001BF6B0, 80 HP; it
launches bugs every 300..660 frames while it tracks the player, C) died to two shells from
(283, 664), but the stand cost two bites. Kept line: break the boxes, the switch [21] calm (no
monitor melee), the slider [19] calm through the gap (z 653..661) on the route's line: one bite
(door [17]) in all of sub 0. The magazine and the night vision scope g[2] (in a box of the same
row) are left. **S16's monitor only rocks and heals** (no melee).

**Sub 2 and 3.** The ceiling beat calm (with the monitor's melee the sub-2 bugs held the player
at the slider [9] for 2,000 ticks, 50 -> 100). The recharger [8] (00159210 at (143.8, 257,
72.4)) stands beside the terminal [13], behind a block at x 146..152, z 77..83 (EMCL y 260):
reached by z 86.5, Use from (143.8, 79) facing -z: charge 4 -> 36. The way back is calm at the
lift's buttons (the lift-room bug bit twice there under the monitor's melee) and retries the
walk into the car (it stopped 3 units short while the car was still coming). Losses kept: one
bite at door [17], the sub-0 creature's blow at (351, 577) (-10), a sub-2 bite, the sub-3
creature (+15) at the slider [17]. The sub-3 pit (booster A g[4], napalm, shells; floor y 130)
was not scouted.

**Scouts are not dry runs.** A scout started from a scout's saved state does not continue the
machine exactly as one take would (the save lands at a vsync boundary): the chained scouts
reached sub 3 at 85 / 70 where the first full dry run of the same beats hit 100 at the sub-2
slider. Judge a line by `take --dry` from the kept take.

**S17 (AREA03 -> AREA04 sub 1).** a03c_01's curtains (001C1030) are found live (`_a03c_duct`;
the beat's nodes were the route's load). The deck leaper (0013D2D0) that a03d_00 let land its leap
(-20) is met at (440, 735) facing -x and shot when inside 22 on the same level (`shotgun_near`):
**R1 must be held about 30 ticks before Square fires** (12 ticks fired nothing), two shells
killed it with no hit taken; a leaper 10 below on the y-45 deck took four shells without damage
(the lock does not reach across levels: `dy` 5). The seal [23] and door [24] answer leapers with
the shotgun and retry the Use (a dry run's leaper knocked the player off door [24]'s point
twice, -20 each). The first dry run (as recorded) ended 65 / 95.

**S18 (AREA04 sub 1).** The route's a04d_00..02 with the box [40] found live (`_a04d_door73`).
Costs: the pod by the event polygon (-5 twice) and one hit by the box.

**S19 (AREA07) and the cure.** The vaccine (C64 0x20) is AREA07 sub 3 g[1] at (167.9, 232.3,
158.3), on the north face of a walled strip (EMCL z 145..160, x 130..172) that parts the room;
reached by the gap x 175..200 (east of the generator pad at (176, 145.2)) and taken from (167.9,
165.5) facing -z; a Use there takes the nearer of g[1] and recovery A g[2], so it is repeated
until the vaccine is held. Taken on the way out after the terminal (before it, the stand among
the bugs cost 75 -> 100). The bed [21] (00159620 with 001C4AF0 [22] at (269.5, 220, 654.5)) is
behind sub 0's slider [8] ((302.5, 655), Use from (309, 655) facing -x) in an octagon room; walks
at z 650..672 all stop at x 280.4 (the pair is a closed body about 9 round), and the Use from
(280.6, 654.5) facing -x opens the vaccine prompt after the bed's action 0x41: 100 / 0. a07b_06's
HEALING page is dropped (it waits for health to rise; the monitor heals).

**Scouts replay a take only with its guard.** `scouts.beats` takes `guard=rock+heal+shoot|...`:
with the segment's own guard a scout from a kept take reproduces the dry run exactly (S19's
scout to door [11] ended at the dry run's tick and vitals); with the default guard (melee) it
diverged at once. The earlier S16 difference (above) was this, not the save boundary.

**Not taken on this pass.** Tags 7 (AREA03 sub 1 g[2], the y-25 room north of the corridor,
reached from x 462..486; the corridor's leaper at (522, 641) stands on the way) and 13 (g[8], a
y-55 duct at z 835..845, x 470..555, its access not found) are left for S20 / S21's AREA03 visits;
tag 10 (sub 2, walled off) and tag 6 (sub 0) too. AREA08's magazine and night vision, AREA07's
recovery A g[2].

**Next: S20, B1** from CP19 (AREA04 sub 1 entry 10, 100 / 0, charge 36, shells 4, recovery A 3 /
B 2): a04e_00 to the hall, the leaper (100 HP: three shells at under 20) and the two gunners, the
console [37], the lift [36], the pillar, the strip and the balcony to door [44] (section 11).

## 15. Recording lane GUIDED-7 (2026-11-16): B1 scouted, no take kept

No take was kept; the chain stays paused at g19 (CP19). Twenty-odd hidden scouts from g19's end
(`scouts.py`: b1_up, b1_leaper, b1_fascia, b1_runclimb, b1_snipe, b1_platform, b1_balcony,
b1_block69, b1_full; their output folders deleted) settled most of B1's geometry and rules; the
last open step is how the upper level reaches the south ledge.

**Code rules that decide B1 (decomp C and the port's PLAYER_* docs, read).**

- 00160220 step 5: in AREA04 the ledge probes are skipped while the feet are in x 315..360, z
  315..385, y 10..20: nothing under or beside the south ledge is climbable from the floor.
- 0015DF10: a ledge top of attribute 0x46 is never a ledge. The crate pile under the ledge (top
  42.9, x 343..362.6, z 340.7..380.8) is 0x46; the lower crates (28.9) are attribute 3.
- 0015EC50: the running jump only enters with a landing more than 4.01 below the take-off.
- The guided session refuses memory writes (by design): creatures cannot be switched off in a
  scout; every geometry test runs under the hall's creatures.

**Geometry (sub-1 EMCL, walked).** The south ledge is a deck (0x78, 55.95) x 318..351.5, z
334..381 over a room at floor level (the 0x825040 polygon); door [44] at (320, 54.9, 360.5),
yaw +pi/2 (Use facing -x; spawn entry 2 is (332, 54.9, 365.5)). Its east railing (0x50) leans from
(350, 54.9) to (346.2, 65.4) along z 334.9..380; a player-only wall (0x51) stands over it to 82.8
only for z 334.9..366.8, so the railing is open above at z 366.8..380. The beam (0x3D hang edge y
90.3..91.6 at z 376, x 319.7..500) starts at the deck's step (0x3D floor, y 58, x 327..343, z
373..379). North of the gap (floor 15, z 276..334) the second deck (0x78, x 318..351.5, z
224..276) is the platform [68]'s place: the platform (0x825510 subtype 0x11, live node at (317,
y, 260)) moves only in y, 14.9 <-> 55, in a pit x 316..351, z 245..275 (floor 9.9, walls about 5
high).

**Measured (hidden scouts from g19's end through a04e_00).**

| Step | Result |
|---|---|
| console [37] by the north walk, Use (362.5, 151.8) facing +x | lift [36] up (as GUIDED-2) |
| lift [36] from (377.5, 190) facing -z, Cross | grabbed, on top (379, 26.4, 180) (3 of 3) |
| pillar from the lift's east edge (385.6, 26.4, 176..182) facing +x, stick held on the hang | on top (396.9, 53.9, 176..182), action 5 after the pull-up (3 of 3) |
| pillar top north at x 397 | stopped at z 169 (the forklift crate [39], 0x825D60 at (397.2, 24.4, 167.7)); at x 392 the walk reached (380, 157) once, stopped at (393, 168) once; x 404 falls off the east side |
| north balcony west at z 146 | to (330, 146), y 54.9 |
| west balcony south at x 342 | stopped at (342, 190): the gap between the 69 block (x 321..339) and the railing (x 346.5) |
| 69 block (top 68.9) from (330, 175) facing +z | grabbed, crossed to (330, 199) |
| on south | stopped at (332.4, 54.9, 219.6): the deck ends there while the platform is down |
| console [69] from the floor, Use (326.5, 342.5) facing -x | flag 0x65 = 1, counter 0x65 = 2, platform node y 14.9 -> 55 (about 400 ticks) |
| the floor walk north with the platform up | the open pit is a trap: a walk at x 340..345 fell in (9.9) and died there; x 362 passes east of it |
| crate 28.9 at its north-east corner from (364.6, 335.4..335.9) facing -x | grabbed (3 of 3 when not hit); from x 364.3 at z 358 or 370 no grab |
| from the 28.9 top facing -x at the deck's fascia (x 351) | no grab; a push walks off its west edge under the deck |

**The guide (lead; a public walkthrough on cheatcodes.com, paraphrased).** Later visits: climb
the forklift's crates to the upper level, then jump to the door to the Information Area; the door over
Gary's seat on the floor (door [44]) leads on to the level-2 lab. On the second visit (sub 0):
climb the forklift's crates, jump a gap to a locked door, shimmy along a wall pipe (the beam) and
drop into the cage. So the upper level reached by the lift [36] and the pillar is the guide's;
the jump from there to door [44]'s deck is what is still unseen (the platform [68] raised first,
then south over it to z 276, then the gap of 58 to z 334: a jump needs a take-off 4 above the
landing, so look for one: the 69 block (68.9), the platform's real top when raised, the beam).

**Combat facts (do not repeat).** The hall's two gunners (00147390) hit -10 from 30..36 units and
the hits knock the player off the crates; the leaper (100 HP) wakes in about 150 ticks. Pistol
from the pillar top: 5 hits of 23 rounds on the leaper (25 damage), none of 30 on a gunner (a
scout spent all rounds). The shotgun's R1 lock took the bugs near the player before the leaper:
one shell of three hit (42). The creatures do not hit the player on the pillar top and the north
balcony (no hits in four scouts up there).

**Next.** One scout of the whole upper route with the platform raised first (b1_full: console
[69], north at x 362, console [37], the lift, the pillar, the balcony via x 392 / (380, 157), the
69 block, south over the platform to z 276, then a running Use south); heal before the climb (the
scout reached the pillar at 60 and died later). If no jump reaches the deck, S21's detour: the
slider [41] -> AREA02 sub 2 -> AREA01 entry 3 -> AREA22 -> AREA04 entry 1 (the east balcony) ->
the lift [57] -> AREA13 -> the hatch [63] -> AREA19 (S10..S12's line).

## 16. Recording lane GUIDED-8 (2026-11-16): B1 crossed, S20 kept

| Take | Stretch | Ticks | Tries | End | Health / infection / charge | Tags, items |
|---|---|---:|---:|---|---|---|
| g20_area04_b1 | S20: AREA04 sub 1, the hall to door [44] (EIGHTEENTH a04e_00, then B1) | 5,795 | 1 | AREA03 sub 1 entry 0 (CP20) | 50 / 30 / 36 | flag 0x65 (the platform up), lift [36] up; shells 4, recovery A 3 / B 2 (none used) |

**What the code said (read before scouting).**

- **0015EC50 is not a landing test.** Its 4.01 rule reads the floor column 4.5 units past the
  edge face it finds ahead (the gap's floor), with +254 = that floor minus the feet; the jump
  enters when it is more than 4.01 below the take-off. The landing's height is not tested: a
  level-to-level jump over a lower gap enters (AREA13's a13d jump, 280 -> 280 over 40). Section
  15's "the take-off must be 4 above the landing" was a misreading. Tier 3 (running) launches with
  a 6.3 lunge and then speed 1.8 at about 38 degrees, back to the take-off height after 38 frames
  (the port's PLAYER_RUNNING_JUMP.md); AREA11's tower jump covered 61.8 from the Cross to the
  landing. The raised platform's south edge (z 275) to the deck's north fascia (z 335, y
  49.9..54.9, no railing on that side) is 60.
- **Attribute 0x78 floors are not collision** (the grid gate: kinds 0x5A and above never pass,
  FINDINGS "surface attr"). The 55.9 floors over the platform's pit, the deck and the strip are
  markers; what stopped section 15's walks were live boxes and the forklift crate.
- **Attribute 0x50 never collides** (the railings), 0x51 only for the player (query id 0). **Revised (GUIDED-36, section 40):** that holds for the segment query; the movement probe 0019AD00 admits 0x50, so railings stop the walk.
- 0x825510 subtype 0x11 (C): the platform's own script 0x82C060 raises it once counter 0x65 is
  set by the console [69]'s script 0x82BD60, and it sets flag 0x65 itself: the player need not
  wait at the console. 0x825B00 (C): the lift [36] stays raised (D_00810834 = 1).
- The forklift crate [39] (0x825D60, C) is a static owner; its model is a box with top 68.9 at
  (397.2, 167.7) that closes the strip north of the pillar. 0x8260C0 (the reel that rolls down the
  conveyor, flag 0x3B) is sub 0's.

**The line (scouts, then the take; segments.py S20, `_b1_*`).**

| Step | How | Measured |
|---|---|---|
| console [69] | B1_WEST south, Use from (326.5, 342.5) facing -x, leave at once | counter 0x65 = 1; the platform rose by itself |
| console [37] | east of the open pit north, Use from (362.5, 151.8) facing +x | D_00810834 = 1 after about 170 ticks |
| lift [36], pillar | as section 15 | on the pillar top (396.9, 53.9, 182.3) |
| crate [39] | from (396, 171.5) facing -z, Cross | on its top (395.6, 68.9, 162.0) |
| north balcony | off its west side: (396, 160), (388, 150) drops to 54.9; round the boxes (370.6, 149.2) and (341.2, 161.9) by (383, 160), (360, 161), (352, 150), (330, 147), (328, 175), (339, 178), (339, 190.5) | live boxes (001551B0, 14 wide, tops 68.9) stand on the upper level: (401.7, 157.5), (370.6, 149.2), (341.2, 161.9), (337.6, 201.6), (334.0, 232.4) |
| west balcony | the boxes (337.6, 201.6) from (339, 191) and (334.0, 232.4) from (334, 222.5) broken by the light melee | then (340, 212), (336, 228), (335, 240) on the raised platform |
| jump | from (335, 225) run +z, Cross at z >= 274 (pressed at 274.6), stick held, released at the landing | (scout g8_west) take-off at z 276.2, apex y 65.0 at z 310.8, landed (342.9, 54.9, 334.5): 0.5 inside the deck |
| door [44] | (334, 345), (325, 360.5), Use facing -x | AREA03 sub 1 entry 0 (257, 55, 636.5) |

**Combat (the hall's floor phase decides the cost).** The leaper (0013D2D0, 100 HP) wakes at
once and follows the player to both consoles and the lift; the gunners (00147390) hit -10 from
afar, also on the lift's top. The shotgun is a poor answer here: the R1 lock takes the nearest
lockable creature (001AA4E0: types 1, 2, 4..8, 0xC with +2 = 2: gunners and the leaper; bugs and
boxes do not qualify), and a dry run fired seven shells for one hit (42); standing to shoot costs
more than it saves. The first kept g20 (9,000 ticks, 100 / 0) spent every healing item and every
shell; it was forked away (`fork g19_area07`) and S20 re-recorded without shooting, leaving the
consoles at once, the heals only on the floor and the lift (recovery A at 60 or under; the status
screen stops the game) and at 45 or under up top: 5,795 ticks, 50 / 30, nothing used. The walks
(`b1_walk`) run under the monitor (rock, heal) and step round a body in the way.

**Tool fixes.** A take's beat starts its rows at f 0 while later rows carry the session's frame
count, so a walk timed by rows' f inside a beat's first walk ended at once (`b1_walk` and
`scouts.walk_report` now count their own ticks). Pine reads are 32-bit aligned (`r.s.read(addr,
4)`).

**Next: S21** from CP20 (AREA03 sub 1 entry 0, 50 / 30, charge 36, shells 4, recovery A 3 / B 2):
heal first; door [25] to sub 0, the slider [15] to AREA19 entry 0, the ladder 694 to the tower, the
y-450 landing's [53] (flag 0x25 set, flag 0x26 clear: item 0x24). Dog tags 7 and 13 (AREA03 sub
1) are on this visit's way (section 14).

## 17. Recording lane GUIDED-9 (2026-11-16): S21 kept (g21, g22)

| Take | Stretch | Ticks | Tries | End | Health / infection / charge | Tags, items |
|---|---|---:|---:|---|---|---|
| g21_area03 | S21 (1): AREA03 sub 1 -> sub 0 -> AREA19 entry 0 | 9,509 | 1 | AREA19 entry 0 | 70 / 30 / 36 | tags 13, 6; shells 4 -> 1; recovery A 3 -> 0 |
| g22_area19_tower | S21 (2): the deck, the ladder 694, the flights, [53] | 2,799 | 1 | AREA19 sub 1, the y-450 landing (CP21) | 70 / 30 / 36 | C64 0x24 (no hit taken) |

**Code read before scouting.** AREA03's door table (WORLD_GRAPH): sub 1 [25] -> sub 0 entry 0, sub 0 [15] ->
AREA19 entry 0. The lift's bottom buttons (C): [12] 0x8265D0 opens the bottom doors by D_00275CA0 (use point
0x828FD0: (533.5, -25, 420.1), face +0.785), [10] 0x825DF0 rides (use point 0x828B90: (552.5, -25, 416.8), face
-2.356; room move to entry 3). D_00275CA0 was set when the chain came back (the bottom doors closed), so [12] is
needed. 0015AE20 (C): a pickup taken while the action is 0x2D (the crawl) plays its own take script, so dog tag 13
(in the duct's z-840 branch, EMCL x 406..560) is taken crawling (Cross, then Triangle closes the page). 001BECC0 /
001BE5F0 (C): a pod's zone is 17 round and 2 high, it opens when the player moves inside, and strikes (-5) when its
cloud passes 4 (about 7 ticks later) with the player still inside; 60 HP, killable. AREA19 [53] 0x827550 (C): no Use,
the landing inside 0x82F820 (x 897..914, z 945..962) at y 445..460.

**Measured (scouts from g20 / g21, then the takes).**

- **Leapers (0013D2D0, 60 HP here).** An ambush works: stand, R1 held (the stance up), Square when one comes inside
  19 on the player's level (`leaper_ambush`): one shell killed the passage's leaper at 18.2 with no hit taken; at 27..30
  a shell took 35 (60 -> 25) or missed. Walking into a leaper's reach let it land two leaps (-20 each) before a shell
  could fire (the stance takes ~30 ticks). The R1 lock takes the nearest lockable thing: beside the pods (or a leaper's
  body) shells and pistol rounds missed the leaper and hit the pod. **The pistol missed the leapers in every scout (0 of
  16 rounds)**: `lw_answer` uses only the shotgun. A waiting leaper spits (+20 infection, no health) from about 20.
- **AREA03 sub 1's room by door [25]** holds two pods 31 apart ((456, 640.5), (478.6, 619.2): their zones overlap, no
  free path) and the block's leaper (440..476, 684..696), which wanders down the stair 165 once shots are heard in the
  corridor. Every scouted fight there cost 40 or more (one died); the kept line runs straight from door [26] past the
  corridor's sleeping leaper and through the pods' gap (one strike, -5) to door [25]. **Dog tag 7** (its room is beside
  that block) is left for S23, which arrives at entry 1 beside it: bring shells.
- **The duct.** The crawl moves in strides of about 4.5 and turns only inside a junction's square; a stop at the
  junction (557, 735.5) heading -z was not found in three tries (strides land at 739, 734, 731; the turn west at 734
  coasted to 731.3 and met the wall), so the take leaves by the hatch over door [26]'s room (stick up until the action
  ends, then the hang's drop). `sixteenth_crawl_out` stops at its first check right after a turn (the action is not
  0x2D then): `crawl_exit` holds the stick until the hang.
- **Sub 0.** Its six leapers wake on the way (S15 passed them the other way with no leap): one leap at tag 6 (from
  (357.8, 506.5) facing -z; taken), two at the lift's buttons; the shotgun answered there. The top tunnel runs
  diagonally (EMCL walls along x + z): a03_00's points (553, 404), (562, 395) stand at its walls; the centre line is
  used.
- AREA19: the deck, the ladder and the tower met no creature; [53]'s script starts as the walk enters the polygon and
  takes the player (a walk to the next point then times out: the beat stops at the polygon).

**Resources.** g21 used every recovery A (CP20's 50 needed one; the leaps at tag 6 and at the lift two more) and three
shells. Recovery B 2 remain. S22 leads to AREA15 sub 0 (vaccine g[4], recovery A g[2], the bed [16]).

**Next: S22** from CP21 (AREA19 sub 1, the y-450 landing, 70 / 30, charge 36, shells 1, recovery B 2): door [50]
facing -z (a19d_20) to AREA15 sub 0; the plan's S22 (Cindy, 0x824E50, flag 0x2C) is unplayed: read 0x824E50's gate
first. Tags 9 (`_a15_tag9`, AREA15 sub 1) and 11 (AREA19 sub 0) are on the later AREA15 / AREA19 visits.

## 18. Recording lane GUIDED-10 (2026-11-16): S22 kept (g23)

| Take | Stretch | Ticks | Tries | End | Health / infection / charge | Tags, items |
|---|---|---:|---:|---|---|---|
| g23_area15 | S22: AREA15 subs 0 / 1 (Cindy, dog tag 9, the bed) | 20,290 | 1 | AREA19 sub 1 entry 4, the y-450 landing (CP22) | 100 / 0 / 36 | tag 9; flag 0x2C = 1, CC3 0x15; shells 1 -> 7, napalm 3 -> 4, magazine +30; recovery A g[2] taken and used, the vaccine g[4] used at the bed |

**Code read before scouting.** func_overlay_AREA15_00824E10 (runtime 0x824E50, C): at its load it stays only
while flag 0x2C is not 0xFF and flag 0x26 is 0xFF (S21's [53] sets 0x26); it starts script 0x829330 when the
arrival entry byte D_00810702 is 1 and flag 0x2C is 0. Door [50] gives entry 0 (scouted: no script); the
slider [13] from entry 0's side gives entry 1 and the script plays with no input for about 7,640 ticks (flag
0x2C = 1, CC3 0x15, D_00810804 = 1; the player is left at (969, 240, 918.5) in the infirmary). On the second
arrival flag 0x2C is 1, so the script does not replay. 0x826200 (the drawbridge, C) lays flat at its load
whenever flag 0x2C is non-zero: B2's flag is set; the bridge is seen at S25. 001551B0 (C), state 2: a box hit by
the light melee spawns its group's records, swaps to its broken model and stays while three or four corner
probes find floor; the walk passes it. The use scan (FINDINGS item system section 3): within 10 in x/z,
facing within pi/4 beyond 7, no wall test.

**Measured.**

- **Sub 0.** The vaccine g[4] (863.9, 248.8, 854.5) lies on a bed in the south-west room, reached from entry 0
  by the north and west rooms (`heightmap.py --path`, new: a BFS over an EMCL's floors and walls); the
  approach stops at (856.5, 848.5), 9.5 away: facing 0.88 (the bearing) was refused, 1.04 taken. After the
  script a live clip by the bed [16] stops every walk on z 855.5 (S13's stance (966, 846) is closed); the press
  from (964.25, 855.5) facing the bed opens the HEALING prompt after more than 120 ticks. The slider's press is
  taken from (918.05, 925.0); (916.3, 928.4) was not reachable on the second visit.
- **Sub 1** (entry 0 (906, 290.1, 925.3), no creatures on the lower floor). The south (z 843..868) and north
  (z 951..976) corridors run round the walled room under the mezzanine; four boxes (001551B0, 14 wide) close
  them: (822.6, 849) and (822.6, 863) (S13's stop; the shells g[7] inside), (820.2, 957) and (834.2, 971) (the
  napalm g[5]). Three are broken by the light melee. Near a broken box the idle player plays clip 75, so
  `rc.settle` (clip 0) never ends: the takes use `a13_take`. Three hits (-10 each, action 0x3E, no listed
  creature near) on the way out: (849, 864), (772, 913), (771, 946); none on the way back. 0x219870 nodes stand
  at (854.9, 299.9, 837) and on the west corridor's wall at (762.1, 300, 910) / (762.1, 300, 940) (not read).
  The east way to the tag over the mound (x 862..894, z 943..965, y up to 305) has 8..12-unit edges; a walk
  from the north corridor to the mound's north pocket stopped at walls.
- Door [9] (the node at (911, 290, 940.3)) from (911, 936) facing +z gives AREA19 sub 1 entry 5 on the y-500
  landing; one flight down, door [50] again, the slider, the bed (100 / 0), the slider back, door [14].

**Tool changes.** `heightmap.py --path x0,z0,x1,z1` (with `--box`, `--step`, `--walls`, `--below`, optional
`--slope`): grid BFS waypoints over an EMCL (scouting leads: live boxes are not in the EMCL). Scouts
`g10_*` in scouts.py (the door / slider / bed / box / use-scan probes).

**Next: S23** from CP22 (AREA19 sub 1, the y-450 landing, 100 / 0, charge 36, shells 7, recovery B 2). Battery 24
(C64 0x1D) is sub 0's g[4] at (877.2, 210, 976) on the y-210 walkway north of the [32] rooms; a BFS over the
sub-0 EMCL links it to neither the y-210 floor by g[14] nor the [32] room (only through the slider [22], whose
lock bit 0 the reader [21] sets with C64 0x24), and WORLD_GRAPH 8c's scan links the entry-9 rooms to neither
entry 0 nor 10. So the way in is AREA13's hatch [62] (entry 9). Two ways to AREA13: the plan's (AREA19 door
[25] -> AREA03 entry 1 (dog tag 7 beside it) -> AREA04 -> lift [57] -> AREA13 entry 0), or AREA19 entry 10's
ladder (00196970: the circle at entry 10 gives AREA13 entry 7, by hatch [63]) and AREA13 back from door [20]'s
side to the [62] room (S10 came the other way by a stair, ladders and a running jump: read whether it reverses
before scouting). Shells g[2] (12) are in the [32] room; g[7] in sub 0. Tag 11 (sub 0's y-190 platform, S11's
bugs) is on the way to entry 10.

## 19. Recording lane GUIDED-11 (2026-11-16): S23 (1)..(3) kept (g24..g26)

| Take | Stretch | Ticks | Tries | End | Health / infection / charge | Tags, items |
|---|---|---:|---:|---|---|---|
| g24_area19_door25 | S23 (1): the tower down, the ladder 694, the deck, the catwalk, door [25] | 2,891 | 1 | AREA03 sub 0 entry 1 (the y-80 tunnel) | 100 / 0 / 36 | none |
| g25_area03_area04 | S23 (2): AREA03 sub 0 -> door [13] -> sub 1 -> door [24]; AREA04's upper level west -> east by two running jumps; the lift [57] | 8,996 | 1 | AREA13 entry 0 (CP24) | 95 / 10 / 36 | none (one pod strike) |
| g26_area13_hatch62 | S23 (3): AREA13 doors [8], [14], [17], the hatch [62] with the crowbar, its ladder | 3,537 | 1 | AREA19 sub 0 entry 9 (CP25) | 95 / 10 / 36 | none |

**Why not entry 10's ladder (code and EMCL first, then four scouts).** The entry-10 rooms of AREA19 sub 0 (the
y-185 platform under the hatch [63]'s ladder, the y-190 platform with dog tag 11, the walkway, the y-195 platform,
[7]'s room) do not join the y-265 deck: the catwalk (x 1005..1030, z 820..1100, y 265) has an attribute-0x50
railing at x 1006.2 that stopped a walk and a full-stick run at x 1010.6 (in AREA19 the 0x50 railings collide;
section 16's "0x50 never collides" was AREA04's), an attribute-0 wall at x 1030 (y 260..320) on its east side, and
0015EC50 (C) refuses the running jump inside hand-placed boxes for AREA19 sub 0: the catwalk (y 260..270, x
1000..1035, z 990..1130), the walkway (y 210..230, x 1040..1100, z 970..1050) and the y-195 platform (y 185..210, x
985..1020, z 920..950). The y-210 floor behind door [27] reaches sub 1 only by the ladder at z 859.5, whose top [34]'s
key-8 cell closes (FOURTEENTH section 2). The battery's y-210 floor (x 832..968, z 970..1016) is walled from the
walkway (attribute-0 walls at x 970 and z 1020, y 130..250). So dog tag 11 and the entry-10 ladder are reached only
from AREA13's hatch [63] (S24 or later).

**AREA03 (sub 0 -> sub 1 -> door [24]).** AREA19's door [25] gives sub 0 entry 1 (the y-80 tunnel). S21 left the lift
car at the top with its doors open: the outer button [11] is not offered (a Cross was not taken); into the car,
[9] facing -2.356. The tunnel runs diagonally (a03f_lift's centre line). Sub 0 to door [13]: a03b_00's straight
run stood 600 ticks at the beam's west end (264, 454) under a leaper and a pod (100 -> 45 with the monitor's
pistol; the pistol only wakes them: 16 rounds, no hit); `lw_walk` on a03f_sub0's line reversed (its sidesteps)
passed with one pod strike (-5). Sub 1 entry 1 is (432, 25, 625.6), west of the pods; the stair 165, the y-45
platform, the stair 164, (378, 664) and the passage west (a03e_passage reversed) reach door [24] with no creature
met. **Dog tag 7** (452.2, 25.2, 718.2) stays deferred: its band (z 658..680, x 455..495) is entered only between a
0x46 box (440.8..454.1, 658.4..665.6, top 47) and the pod (456, 640.5)'s zone; the walk stopped against the box and
the corridor's leaper woke (four shells, 95 -> 45, one recovery B in a scout). Leads: kill the pod with the pistol
from entry 1 (pods are lockable), ambush the corridor leaper with the shotgun at entry 1, then the band.

**AREA04 sub 1's upper level, west -> east (new).** The north balcony stops at x 405; the east side starts at x 470
(a 65 gap, too far: the running jump covers about 60). In the alcove north of the gap a machine (x 423.3..456.8, z
109.8..137.8, top 50.9) stands between full-height walls (z 140 for x 318.6..410 and x 470..561; x 410 and x 470 for
z 109.8..140). Line: the deck at entry 2 -> a run north from z 379 and Cross at z <= 336.5 (tier 3 after about 25
ticks; landed (326.4, 55, 274.2) on the raised platform [68]); the west balcony's boxes (334.0, 232.4) and (337.6,
201.6) are back after the reload and broken again; the north balcony round its boxes; the box (401.7, 157.5) at the
strip's end broken; from (393, 168) a run east, the stick toward (445, 120) from x 390, Cross at x >= 403.5: landed on
the machine (451.3, 50.9, 117.7); from (440, 112.5) a run south between the top's posts (attribute 0xC, x 430.7..433.7
and 446.1..449.1, z 134..137), the stick turned toward (500, 158) at z 131, Cross at z >= 135.5: past the corner (470,
140), landed (489.6, 54.9, 162.0) on the pillar top (the z-166.5 railing held it). The lift [57] (001BD560 at (561.2,
54.9, 260)) stands closed: the call button (001BC960 at (560, 69.9, 281.2)) from (555, 281.2) facing +x, then the
inner button (561.2, 69.9, 242) from (566, 244) facing -x: AREA13 entry 0 (634.5, 160, 1273). The same line serves
S32 (the east balcony's door [43]).

**Tool changes.** segments.py S23A / S23B (`_g24_*`, `_g25_*`); scouts.py `jump_dir` (a running jump in any
direction), `g11_*` (the catwalk, the jumps, the lift, `g11_seg`: a segment's beats as a scout, saved on error).

**AREA13 (second load from the AREA04 lift).** NINTH's a13_00..05 read fixed owner addresses of the first load;
[3] / [4]'s scenes are over here, so `_g26_doors` waits on the area bytes (door [8] facing -z: entry 2; the button
[16] facing -z: entry 8; outdoors to door [17] from the east: entry 4) and `_g26_hatch62` finds the hatch [62]
(0x826850 near (720, 1253.7)) live: its header byte 5 (offered) and byte 4 (state 2 = open); counter 0x61 bit 0.
a13_05_shaft as written: AREA19 entry 9 (710, 240, 1256.8). No creature met, no hit.

**Next: S23's rest** from CP25 (AREA19 sub 0 entry 9, 95 / 10, shells 7, recovery B 2): a19_00_duct as written (a
scout passed it), a19_01_pickup_g2 takes the shells g[2] (7 -> 19 in a scout) but its own check wants the pool 0 ->
12 (first visit): wrap it with a check on the pool's rise; then the reader [21] with C64 0x24 (001576E0: model 0x13,
D_00810854 bit 0) on the y-220 platform east of the room, door [22] (room move), battery 24 g[4] (877.2, 210, 976) and
missile launcher B g[3] (850, 210, 1013). Unplayed: code beyond a19_01. Then S24 (back by entry 9's ladder: AREA13
entry 6, door [17], button [15], door [8], the lift [10] to AREA04 entry 7; or AREA13's hatch [63] for entry 10's rooms,
dog tag 11).

## 20. Recording lane GUIDED-12 (2026-11-16): S23 (4) kept (g28)

| Take | Stretch | Ticks | Tries | End | Health / infection / charge | Tags, items |
|---|---|---:|---:|---|---|---|
| g28_area19_battery24 | S23 (4): the duct, the [32] room's shells, the reader [21], door [22], the creature by peeks, missile launcher B g[3], battery 24 g[4] | 7,018 | 1 | AREA19 sub 0 entry 6, the battery floor (CP26) | 100 / 20 / 48 | C64 0x0D, 0x1D; shells 7 -> 19 -> 14; recovery B 2 -> 0 |
| g29_area19_area04 | S24 (1): door [22] from the east, the duct back, the ladder, AREA13 doors [17] / [14] / [8], the lift [10] | 8,791 | 1 | AREA04 sub 1 entry 7, the east balcony (CP27) | 100 / 50 / 48 | none (bugs: +30 infection) |
| g30_area04_area01 | S24 (2): the east balcony, door [43], AREA22 (a22_00..01), door [8] | 2,834 | 1 | AREA01 sub 1 entry 6, the upper floor (CP28) | 100 / 50 / 48 | none |

**The [32] room and the reader.** a19_01 is wrapped (`_g27_pickup_g2`: the pool rose 7 -> 19). The y-220 platform
(x 756..771, z 1020..1048) is reached only by the ramp (z 1021..1029, y 202 -> 219) from its low west end (x 721..730):
a wall along z 1030 closes the ramp from the room east of x 732 (a walk to (738, 1026) stopped at (735.8, 1035.2)). The
reader [21] (00158810, (770, 235, 1044)) from (765, 1044) facing +x with C64 0x24 sets D_00810854 bit 0; door [22]
(001BB860 at (771.5, 220, 1035.8), doorway z 1030..1038) from (767, 1034.5) facing +x: entry 6 (783.5, 220, 1035.8) on
the y-220 corridor (x 774..837, z 1026..1040), whose ramp (x 832..838, z 994..1021, 218 -> 210) leads down to the
battery floor (x 840..970, z 985..1012).

**The creature (0012E3A0, 180 HP; +0xD = 0x81, so 001B41F0 does not refuse its hits).** It stands at (917, 210, 993)
and wakes when the player steps onto the floor (x about 846; the ramp's foot at (835, 1003) did not wake it); it bites
for 28 / 39 inside about 22 and spits (+25 infection) from 28..32 units. Scouts: the items taken past it (two bites,
one recovery B); fights on the floor (two deaths: the R1 lock fired few shells when R1 was released between shots;
`shotgun_near`'s face / R1 30 ticks / Square works); a stand on the ramp (g27, kept then abandoned: 9 shells, one
bite, two spits, 77 / 70, and S24's scouts then reached infection 100: the platform's bug +10, the AREA13 lift lobby's
generator-pad bugs +20). **The kept way (`_g28_creature_peek`):** wake it at (846, 1003), hide in the corridor at (816,
1033) (the ramp's walls leave it no sight line), and while it stands inside 45 of the ramp top step to (835, 1021),
face it, R1 30 ticks, Square, back: five shells, five hits, no spit; the bites on the wake walk and the peeks cost
the two recovery B (the monitor heals under 35 near a creature, under 50 otherwise). Recovery B (0x1F) restores
health only; infection falls only by boosters (0x21, 0x22) and a bed with a vaccine, none of which is near: keep
infection low from here.

**Flyers and bugs here.** The flyers (001383C0) hold the player (action 0x3C) and bite (-10 / -18); a hold that starts
inside a calm wrapper runs its full length (a scout under `a13_take`'s calm: -30 and infection 60 -> 100), so the
battery floor's takes (`g27_take`) press and close the page calm and wait for control with the monitor on. The [32]
room's two bugs (0012A5D0, 15 HP) follow onto the platform; neither the monitor's melee (13 swings), the shotgun (5
shells) nor pistol bursts (15 rounds) hit them, and standing near them costs +10 a bite: walk past.

**S24 as recorded.** `_g28_door22_back` (door [22] from (776, 1034.5) facing -x: entry 5), `_g28_duct_back` (a19_02
with its approach repeated), a13b_00, a13b_01, `_g28_button15`, a13b_03 and `_g28_lift10`: in this AREA13 load door [8],
the lift [10] and its buttons sit at other nodes than A13B_OWNERS (door [8] 0x7AA880, lift 0x7AAE60, buttons [12]
0x7AB440, [13] 0x7AB730, [15] 0x7ABD10), so the beats wait on the area bytes and read the lift and buttons found live.
The infection cost is the [32] room's two bugs (+20 between the platform and the duct's exit) and the AREA13 lobby's
generator-pad bugs (+10; a scout that waited for the car at the button [12] took +20, so the wait is at (680, 1252)).
AREA04's lift gives sub 1 entry 7 (570.7, 54.9, 244.6). **The hall floor is closed from the east balcony:** a walk west
over the balcony's edge at z 344 stopped at x 538 (the 0x50 railing x 533.5 holds here), and the conveyor (z 250..270)
carries two hive mounds (80 HP, (438, 40.7, 254.6), (442.1, 60, 268)) besides a04e_01's player-only walls; a striker
stands at its top (506.3, 55, 239.2). So S24 leaves by door [43] (001BC350 at (540.5, 54.9, 410), from (540.5, 403.5)
facing +z): AREA22 entry 0, S07's a22_00 / a22_01 as written, door [8] (`_g29_door8`: this load gives AREA01 **sub 1**
entry 6 (119, 60, -349.1)). No hit on the way.

**Next: S25** from CP28 (AREA01 sub 1 entry 6, the upper floor, 100 / 50, recovery A 0 / B 0). AREA01 sub 1's doors
(WORLD_GRAPH): [9] AREA00 entry 0 (the drawbridge's south door), [11] AREA02 entry 0 (gate D_00810842 bit 1, the AREA02
sub-2 seal's bit), [12] AREA02 entry 1 sub 1 (the supply room and its bed [0]), [13] room move, [14] AREA22 entry 5,
[15] AREA06. Leads: from the upper floor down to the ground and the drawbridge (0x826200, flat at this load since flag
0x2C = 1: B2) to door [9]; S07's a01u beats and S09's a01v beats cover the upper floor and the catwalk; the AREA02 sub-2
seal is not needed for door [9]. Infection is the run's limit (50): a cure needs a vaccine and a bed (AREA22 g[1] sits
in crate [5] among generator pads, S07 note; the supply room's bed is [12]'s way) or a booster (AREA00 sub 2 g[8] is on
S26's ground). Scout first, cap ~8 scouts per blocker.

## 21. Recording lane GUIDED-13 (2026-11-16): S25 kept (g31, g32)

| Take | Stretch | Ticks | Tries | End | Health / infection / charge | Tags, items |
|---|---|---:|---:|---|---|---|
| g31_area01_area22 | S25 (1): door [14], AREA22's ladder, the reader [9] with C64 0x23, door [10], its room, door [7], door [6] | 6,354 | 1 | AREA04 sub 1 entry 1 (545.5, 54.9, 384.9) (CP29) | 100 / 50 / 48 | booster B (C64 0x22); shells 14 -> 26 |
| g32_area04_area00 | S25 (2): the conveyor, the slider [41], AREA02 sub 2's seal and door [22], the drawbridge, the tunnel, door [9] | 6,104 | 1 | AREA00 sub 2 entry 0 (-40.5, -35, -1303.1) (CP30) | 55 / 60 / 48 | none |

**No way down from AREA01's upper floor (EMCL first).** The catwalk (x 110..140, z -330..-680, y 60) and its
west arm (z 665..675) carry walls on both sides in the band y 61..66 (`heightmap.py --walls 61,66`); its gap at z
-405..-440 is a01u's running jump. So S25 goes back through AREA22 to AREA04's upper level and down into the hall.

**AREA22, the room behind door [10] (new).** From entry 5 (120, 158.5, 104.6) a22_s1's line to the ladder
(115, 234.5) facing +z; on the landing the reader [9] (00158810 model 0x12 at (105.5, 254, 280)) from (105.5,
274.5) facing +z takes the Alpha card (C64 0x23, held since S09; the card stays held): D_00810857 bit 3. Door [10]
(001BB860 model 0x16) from (115, 276) facing +z: entry 4 (115, 239, 293.5). Booster B g[0] (00219550, C64 0x22,
(132.7, 239.1, 286.6)) from (128.5, 289.5), its page closed with Triangle (kept for later); shells g[5] (100.7,
247.8, 297.7) and g[4] (99.8, 247.9, 301.4) from x 105 facing -x: 14 -> 26. Back: door [10] from (115, 287)
facing -z, the ladder down from (115, 243) facing -z (`a13d_ladder_down`), a22b_00's corridor east (the monitor's
melee met the south arm's bugs: five swings, no bite), door [7] from the south, a22b_01's north arm, door [6]:
AREA04 sub 1 entry 1 on the east balcony's south end. No hit.

**AREA04 sub 1: into the hall by the conveyor (new; the first drop failed).**
- The pillar ledge (x 502.5..530, z 168..195.5, y 55) has no railing on its west (x 499.5) or south (z 195.5)
  faces, and a walk west off it drops 40 to the hall floor (no fall cost). But the floor north of the conveyor
  holds the leaper (0013D2D0) at (496, 15, 219), a generator pad at (483.5, 211.8) and a gunner (00147390, 180 HP)
  that wanders (first seen at (441, 184)); a scout that dropped there and ambushed the leaper ended at 60 / 100
  (bites, a -40 hit, no shotgun hit counted).
- **The conveyor** (0x4 floor x 430..500, z 249.5..270.5, rising east from y 18.9 to 53.9) is open from the
  east balcony between the 0x50 railings at x 503.5 (z 227.5..250 and 270..292.5); its belt carries the player
  west, so the line goes from (499, 261) at full stick toward (489, 292): off its south lip at x about 490
  (east of the floor-level 0x50 fence x 429.9..481.1, west of the corner box x 494.8..501.1), a drop of about 33.
- South of the conveyor a crate field (001551B0 at (486.6, 299), (482.4, 315.5), (476, 329.4), (466, 319), (456,
  309), (472.4, 305.1), two more on top) and a drum-like 0x156F30 at (505.3, 14.9, 322.7) stand east of the pad
  (443.6, 326.8); the room x 470..511.7, z 349..380 is fenced (0x50, top 44.9; its door [55] needs the seal [54]).
  The line (502, 297), (499, 308), (495, 322), (493, 341), (465, 345), (455, 360), (440, 370) passes them, then
  a04e_01's Use at the slider [41]: AREA02 sub 2 entry 4. Two pickups inside the crates / the fenced room are
  left. A second gunner stands under / south of the conveyor ((486, 259), (456, 295)); in the take no hit.

**AREA02 sub 2: the seal [21] and door [22].** a02c_00 opens with `sixteenth_heal_30`, which would spend
booster B (the only healing item): `_g33_seal` is a02c_00 without it. The corridor walk now keeps off the
generator pad (31.1, -104.2) (a02c_00's line crossed it): (40, -40), (15, -60), (12, -85), (9, -108), (5, -140),
(-10, -175), (-28, -179). A gunner (00147390) at about (27.7, -118.6) by that pad shoots the corridor's north
end every ~110 ticks (-10, "near: []" in the monitor's log, which lists only close actors): the stand and the
melee must be quick: `a04_go` to (-33.8, -183.2), face (tol 0.12), light melee (the seal broke 17 ticks after
facing when nothing interrupted), then door [22] at once (Cross facing -z from (-30.5, -181.5), repeated after
a grab). The corridor's bugs reach the door about 100 ticks after the seal; a slow door use cost 50 -> 100
infection in one scout. The take: 95 (the pod at (265.8, -10.5), as a02c_00), three gunner shots, one bite at
the door: 65 / 60 into AREA01 sub 1 entry 3 (-25, 0, -210).

**B2 crossed: the drawbridge is flat.** From entry 3 south along x 0: y 0 the whole way over [42] (0, 3, -315)
and [41] (0, 3, -525) into the train room (20, -590). 0x826200 (C) reads flag 0x2C at the area's load; flag 0x2C
= 1 (S22's infirmary script) is enough. A gunner beside the bridge hit -10 from 43.

**The tunnel to AREA00 (sub 1's load).** The crate stack from the north as a01_crate_crossing; a crate
(001551B0 at (23, 0, -772.7)) stands in a01_06's line south of it, so the walk goes (8, -764), (-5, -785). Two
gunners (00147390, 180 HP) wander the tunnel: one about (-11, -5, -840) (a shotgun fight there killed it with 7
shells but cost 85 -> 5: it bites -20 inside 15 between shells), one by the landing's ramp at (-21, -60, -1181)
(-18 and +35 infection at 15). The line keeps to the tunnel's east side: (8, -800), (14, -828), (14, -870), (12,
-905), (15, -965), (7, -975), (3, -988), (5, -1060), (12, -1150), (18, -1178), (15, -1212), then west along the
ramp's foot (-30, -1214), (-40.5, -1218), up the ramp and the landing to (-40.5, -1271.5), door [9] facing -z
(the shaft door's place): AREA00 sub 2 entry 0. The take met none of them in the tunnel.

**Tool changes.** segments.py S25A / S25B (`_g31_*` .. `_g34_*`), `GUNNER`, `g34_gunner` (kept for a later fight,
not in the line); scouts.py `g13_nodes_at`, `g13_a22`, `g13_room`, `g13_beats` (guard= prefix), `g13_ledge_wait`,
`g13_near`. The S25 (2) floor is (50, 70): the take ends at 55 / 60 with booster B unspent.

**Next: S26** from CP30 (AREA00 sub 2 entry 0, 55 / 60, shells 26, napalm 4, booster B 1, recovery A 0 / B 0).
AREA00 sub 2's pickups (WORLD_GRAPH): recovery A g[5], booster A g[8] (C64 0x21), C64 0x02 g[9] (the grenade
launcher the guide puts at the boss), C64 0x15 g[0], item 0x26 g[3] behind the slider [20] (the reader [19] with
C64 0x24, bit 4). The arrival corridor (x -45..-35, y -35) drops east 25 to the floor (y -60) east of the hive
mound (port EIGHTEENTH 7c; k01_01's line to [28]); B3 (the corridor's south walls 1584..1586 and the mound) and
the boss [30] (0x825E80, counter 0x2B) are next. Booster B (100 / 0) is the reserve for the boss; take booster A
and recovery A on the way.

**B3, read and scouted from CP30 (hidden, not in the chain).**
- The arrival corridor (x -45..-35, y -35): its west wall (x -45) and the south walls stop walks; its east edge
  is open only between z -1303 and -1319: (-40, -1311) then (-26, -1311) drops 25 to the east floor, beside a
  generator pad (-13.9, -1299.4) and a pod (-15.2, -1321.2): -5 each. The east floor (x -20..24) runs south to z
  -1690 past pads (25.1, -1385.2), (16.2, -1466.4), (-3.8, -1585.1), (14.1, -1632.9), the hive mounds with their
  mates at (31.6, -8.5, -1394.7) and (-12, -6.7, -1435.7) (the latter is the mound between the east floor and the
  reader's side), a striker (56.8, -60, -1467.3); [28] (0x826790, the train panel) is at (50, -59, -1590).
- The live pool already holds the boss (0014D260 at (-129, -40.5, -1579), with 0x8241B0) in the west room (x
  -136..-56, z -1500..-1690, y -60; pods (-125.5, -1541.1), (-108.6, -1513)); 0x825D70 at (-138.7, -40.7,
  -1500.2). [30]'s quad (x -60..-48, z -1622..-1581) is that room's east edge, where the 0x50 wall x -48.5 has
  its only gap (z -1622.5..-1581.2): the way in is from the strip.
- The strip (0x3 slab x -50..-20, z -1645..-1540, top -44, 16 above the floor): its east face (0x50, x -20,
  y -60..-44) stopped a walk; its north end is closed by a player-only wall (0x51, z -1555); two pickups lie on
  it ((-39.9, -43.9, -1606.3), (-46.7, -43.9, -1620.8); the guide's grenade launcher is in the arena). A step (x
  -25..-20, z -1675..-1645, top -44) joins its south-east corner: **a ledge grab from (-21.5, -1679.5) facing +z
  works** (scout: (-21.35, -44, -1672.5)), reached by (0, -1650), (2, -1672), (-12, -1684), (-22.5, -1684) (the
  attribute-8 walls x -17..-13, z -1644..-1610 close the direct line). A walk north from the step fell back east
  to the floor: attribute-8 mound geometry covers the strip's south part (x -48..-13, z -1662..-1599, up to y
  -12; floors at -44..-34 at x -44..-21, z -1634..-1607). Next: from the step, small steps north-west hugging x
  -24 (or a jump) onto the strip's floor at z <= -1640, then west / north along x -45 to the gap and the quad.
  Health at the step was 45 / 60 (the scouts' cost: the drop's pad and pod).

## 22. Recording lane GUIDED-14 (2026-11-16): B3 crossed in scouts, the Section A boss read; no take kept

No take was kept: the chain still pauses at g32 (CP30). All work below is hidden scouting from CP30 (scouts.py
`g14_*`), with the boss's code read first (port `em_area00s2_creature*.c` and `em_area00_overlay.c`, both
translations of byte-matched decomp C; decomp `src/func_001A6440.c`, `func_00183C40.c`, `func_001B41F0.c`).

**B3 is crossed: onto the strip by its east face.** Attribute 0x50 never collides (section 16), so the x -48.5
"wall" is not what bounds the strip; the collision is the 0x3 faces: 1763 (the strip's east face, x -20, y -47..-44),
1761 (its west face, x -50) and two 4-high curbs on top (1753 / 1760 at x -49.1, z -1539.9..-1580.6; 1756 / 1757 at
z -1622.9..-1642.5) with a 0x3 lip 1755 / 1758 along the south edge. **A ledge grab from (-17.5, -60, -1565)
facing -x lands on the strip at (-22.5, -44, -1565)** (two scouts, same result). The line from CP30: (-40, -1311),
(-26, -1311) (the drop), (-28, -1336), (-5, -1346), (3, -1365), (6, -1420), (2, -1500), (-8, -1540), (-14, -1565)
(`G14_EAST2`): the drop still costs -5 (the pad at 7.9) and the pod (-15.2, -1321.2) hits from 16 (-5). On the strip
the player-only walls 1604..1607 (0x51) fence the mound's pentagon (x -48..-20, z -1645..-1608): the step of
GUIDED-13 enters that pentagon, which is why its walks fell back. The walk (-35, -1575), (-38, -1598) and
recovery A g[5] (`take_item` from (-39, -1602.5) facing -z, C64 0x1E) works; the monitor then used it at 45 -> 75.
The strip's g[7] (-46.7, -1620.8) lies in [30]'s quad.
- **The boss cannot be skipped.** [30]'s quad (read from RAM 0x82B740: x -60..-48, z -1622..-1581, a 2D test of
  D_00810350) is exactly the gap between the curbs, the only way off the strip's west edge; the curbs stop walks
  (the player stops at x -44) and a running Cross at x -42 did not jump. The NE ramp of the arena (x -66..-51,
  z -1503..-1566) is closed from the east floor by 1540 / 1541 (0x0, y -57..-50 at x -48.5). Without the trigger
  the creature stays in move 4 (header 2, ctl+0x52 = 100: immune, no attacks).
- **The trigger.** Entering the quad starts script 0x82ABC0 (about 730 ticks, action 0x41); it puts the player at
  (-94, -59, -1543), 50 from the creature, D_00810803 = 2 then 3, spawns 0x827F50 (the grenade launcher, C64 0x02,
  at (-108.6, -59.5, -1597.5), 21 from the creature). From then the player cannot get farther than about 70..78
  from the creature (walks stop at (-61.2, -1594.6), (-80.4, -1639), (-79.9, -1518.6); no EMCL wall there: a live
  bound, not read).

**The creature (0014D260; 1200 HP, 2000 on New Game+).** It never moves from (-129, -40.5, -1579). Moves: 0 idle
(ctl+0x50 drawn 0..255 between attacks); 1 three lashes (clip windows; damage 20, 25 in phase 2 or NG+); 2 a side
sweep (15); 3 a 13-way fan of effect 3 (the gas) only when the player is within 25 of it; 4 the pre-fight wait.
The hits are hull contacts (001A7B80: its records with mask 0x10 against the player's 0x20), not range bands: the
bone tips reach 78.6 from its centre (bone 39 in the sweep, 61.5 in the lashes), so **every point of the arena is
in reach**: each attack cycle (300..500 ticks) hit once for 15 / 20 in every scout (45 -> 30 -> 10 -> 0 when
standing; knockback state 0x3E / 62). Bugs (0012A5D0) join (one bite -10 and infection 60 -> 100 in one scout).

**How it takes damage (code + measured).**
- The tilt (0014E670): ctl+0x58 (node +0x248) toggles about every 60..200 ticks; while it is set, +0x5D gains bit
  0x80 and 001B4810 runs. The hull chain (+0x58, 44 records, 001A6440's layout) has **two x5 records on bone 28**
  (second mask byte 0x80, centroid about (-128, -53, -1579), y -51..-54 through a whole cycle, normals facing
  south-east and south-west): a hit there while +0x5D has 0x80 stores 0x8000 (001B41F0) and counts x5. Other
  records: six on bone 11 (the top, y about -16) and the tentacles (bones 27, 32, 34..38).
- **The R1 lock aims at the node's centre** (00183C40 mode 9: +0xB0, y -40.5; lock radius 110, D_008106E0 =
  the creature from 61..77 measured), 13 above the x5 records: locked rifle rounds took 5 each (about 85 % hit
  at 50..77; 1200 -> 1115 for 19 rounds), never 25. Shotgun shells (R1) at 32: one of four hit (42), the rest
  missed (the centre ray passes between records). 80 rounds x 5 + 23 shells is under 1200.
- **R2 (first person) has no lock** (D_008106E0 = 0, action 50) and **the left stick pitches the gun: ly 0xFF
  pitches UP** (gun +0xC0 y from 0.005 to 0.96 in 90 ticks, about 0.012 a tick), so ly 0x00 pitches down. Six R2
  rounds at +0.96 (aimed too high) missed. Next: R2, ly 0 until the gun's direction y is about (core y - muzzle y)
  / distance (the R1 muzzle is 15 above the feet: about -0.16 at 50), the yaw at bone 28.
- **An x5 hit costs time:** 0014E9C0 leaves ctl+0x52 = 255 after a 0x8000 hit (hits ignored for 255 ticks) and
  0014E420 closes the tilt for 240 (ctl+0x56); ordinary hits leave ctl+0x52 = 0. So x5 rifle rounds give 25 per
  ~300 ticks; the x5 shotgun (35 x 5 = 175 under 50, 42 x 5 = 210 under 20) is the lever: seven x5 shells kill.
  The mailbox +0x36 keeps the last pellet's value, so the centre pellet on bone 28 is not enough when a later
  pellet hits a tentacle.

**Plan for the next lane (S26 fight).** (1) Measure an R2 shotgun shell (Square in R2 is untested: it may be the
light switch; then the R2 rifle) aimed at bone 28 from 30..50 while the tilt is set; keep the result per shell
(x5 or not). (2) If x5 shells land at least one time in three, the fight is: R2 shells at bone 28 when open,
healing at 35 (recovery A, then booster B), between shells keep the 255-tick immunity in mind (nothing to do;
reposition). (3) Otherwise read the grenade launcher's ammo (C64 0x02 at the launcher's spot; no grenades are
held) and 0x827F50. Health budget: CP30 55 + recovery A 30 + booster B 100; every attack cycle costs 15..20.
Scout states: build/guided_scout/g14_a/end.p2s (the intro running, 45 / 60, recovery A held) was the base of every
fight scout; scratch, deleted at this lane's end, so the next lane re-makes it with `g14_onstrip` + a walk into the
quad (or `g14_strip`).

**After the boss (from the code; unplayed).** The corridor at the arena's north-west (x -185..-145, z -1515..-1485)
leads to the reader [19] at (-185, -45, -1499.1) facing +x (C64 0x24 held) and the slider [20] (-185.7, -60,
-1492.2) into the room x -228.8..-188.5, z -1512.5..-1473: item 0x26 g[3] (-214.3, -48.9, -1477.9), g[4] (-207.9,
-51.4, -1507.3), g[10] (-228.1, -45, -1491.2) and **a save terminal [22] (00159B90) at (-219.9, -49, -1476.4)**.
[28]'s block [23] (34.6, -60, -1628.9) holds five bugs (group 0x828060 records 11..15) beside a pad (14.1, -1632.9)
and tendril fields. Booster A g[8] (106.3, -73.7, -1598.5) lies on the track bed (y -79 / -69 platforms): not taken.

**Points of no return (S26..S35, from section 2's routes).** (1) [28]'s train ride leaves AREA00 sub 2 for good
(only its pickups stay: booster A g[8], C64 0x15 g[0] at y 42, the strip's g[7]); (2) AREA14's [6] -> AREA17 (S29):
**dog tag 2** (AREA14 g[10]) first; (3) AREA17's cable ride [38] -> AREA11 (S30): **dog tags 14, 15 and Roger's
knife** first; (4) AREA20's [32] -> AREA21 (S34): **dog tag 8** first; (5) the ending (S35). Tags 7 and 10 (AREA03
subs 1 / 2) and 11 (AREA19 sub 0) stay reachable on S31's way back through AREA03 and AREA19 (section 2 S31): no
remaining tag is lost at S26..S29 by taking the train now.

## 23. Recording lane GUIDED-15 (2026-11-16): S26 (1) and (2) kept, the Section A boss killed

| Take | Stretch | Ticks | Tries | End | Health / infection / charge | Tags, items |
|---|---|---:|---:|---|---|---|
| g33_area00_boss | S26 (1): the east floor, the ledge grab onto the strip, recovery A g[5] (spent: 45 -> 75), [30]'s quad, the trigger script | 2,666 | 1 | AREA00 sub 2, the fight's control at (-94, -59, -1543) | 75 / 60 / 48 | recovery A (taken, spent) |
| g34_area00_boss | S26 (2): the Section A boss killed: six R2 shotgun shells, all x5 (210 each) | 4,931 | 1 | AREA00 sub 2, control after the death event (-63, -60, -1594) | 100 / 96 / 48 | booster B spent at infection 92; shells 26 -> 20 |
| g35_area00_item26 | S26 (3): the reader [19], the slider [20], item 0x26 on the counter, back through the arena, onto the strip and off its east face | 2,994 | 1 | AREA00 sub 2 east floor (-13, -60, -1600) | 85 / 96 / 48 | item 0x26 (C64) |

**The lever: stand inside the gas range, R2 shotgun at the x5 quad.** Bone 28's two x5 records are one two-sided
quad (centroid about (-128, -53.3, -1578.1), normals (0.72, 0, -0.7) and (-0.69, 0.11, -0.71)). Measured from the
fight's control (scouts.py `g15_*`):
- **The creature's moves depend on the distance (0014D5F0, C):** when ctl+0x34 is 25 or less and the byte
  0x8104E4 is not 1 it only gasses (move 3); the gas costs no health, +16 infection per cycle (about every 450
  ticks: 60 -> 76 -> 92); the cycle that reaches 100 also hits -15 and sets 0x8104E4 = 1, and from then on it
  lashes (20 / 25). Farther out (40, 77) every cycle lashes or sweeps for 15..25 (the tentacles reach the whole
  arena). So the stand point is (-117, -1592), 17.8 from its centre, and booster B is spent at infection 88 or
  more (92 -> 0): six more harmless gas cycles.
- **R2 aim.** In R2 the left stick has a dead zone up to 0x30 off centre; lx above 0x80 turns the yaw down
  (atan2 of the gun's direction), ly above 0x80 pitches up; full deflection is about 0.02 rad a tick in yaw and
  0.011 in pitch, and the pad reaches the game 2 ticks late. `g15_aim` is a banded controller (0x7F / 0x60 / 0x44 by
  the error) on the gun's muzzle +0xA0 and direction +0xC0 toward the quad. Square in R2 fires the shotgun (the
  armed forwarding of 001607D0 is the same for R1 and R2: Square 0x80 the shotgun, Circle 0x20 the rifle).
- **Shells.** A shell fired while the tilt flag (node +0x248) is set and ctl+0x52 is 0 either misses the quad
  entirely (no pellet: the mailbox +0x36 stays 0) or counts x5: 175 from 40, 210 from 17.8 (mailbox 0x8023 /
  0x802A). When the tilt is closed the quad does not take hits (rifle rounds at it: one of 15 took 5). After a x5
  hit the next x5 window comes about 680 ticks later (255 of immunity, the tilt closed 240, then its timer).
- **The search.** Which tick a shell leaves decides its pellets; `g15_search` takes a fork checkpoint
  (`checkpoint_save` / `checkpoint_restore`) at each window and tries delays 0..16 aimed ticks until a shell
  lands x5; the decisions (`G36_PLAN` = 0, 0, 5, 0, 0, 0) replay identically without checkpoints (`g15_plan`,
  then the take: the first try was exact). Bugs within 7 are meleed by the monitor's melee from the battle loop
  (none came). The fight took 3,400 ticks; the creature then runs state 2 move 1 and D_00810803 = 129.
- **Booster B and the status screen:** the menu opened in the fight at control; it failed (a 600-tick timeout)
  when tried during a knockdown / with infection latched, so heal before 100.

**S26 (3), after the boss (g35).** The death event leaves the player at (-63, -60, -1594). To the north-west
corridor: (-95, -1530), (-110, -1508), (-132, -1507), (-150, -1505), (-174, -1499) (the arena's north edge z -1500
stops a line through (-129.5, -1489); the pods (-108.6, -1513) and (-125.5, -1541.1) hit -5 each in passing). The
reader [19] with C64 0x24 as k00_beat_reader (Use from (-178.5, -1499.1) facing -x: D_00810841 = 0x14). The slider
[20] is a Use from (-181.5, -1492.2) facing -x (a walk alone stops at x -180.5) into area4 0002 0B; item 0x26 g[3]
lies on a counter (x -226..-212, z -1481..-1474, top -49; `heightmap.py`), whose south face stops the player at z
-1485.2: the Use takes it from (-212.7, -1485.2) facing +z (from x -213.9 / -214.3 it was not taken). Back: the
slider from (-190.5, -1492.2) facing +x, the arena to (-54, -1600), a ledge grab facing +x onto the strip at z
-1600, east along z -1600 off its east face (a drop of 16). A bug from the strip met the first scout at the slider
(-30 and infection 60 -> 100 at once): `g15_bugs` waits for bugs before the slow Uses; the take met none.

**S26 (4), not solved: [23] and the train panel [28].** The five bugs of [28]'s block (group 0x828060 records
11..15) come at the player on the floor west of [23] (34.6, -60, -1628.9): every scout was bitten at once (-25,
infection 96 -> 100, the latch) and then held in place by grabs (0x3B) and bites; the walk stopped at (26..32, -1613..
-1630), never reaching [23]'s face, so k01_beat_item26's climb and the EVENT page were never reached. The shotgun
(segments.shotgun_near) missed them for 2,000 ticks (14 shells: never again); the monitor's melee landed swings but
killed none in 1,800 ticks. Leads for the next lane: (1) read the bugs' spawn / position first (they start on or by
[23]; a scout's actors listed two at (22.9, -56.1, -1609.7) and (39, -60, -1621.3)); (2) melee them one at a time
from the strip's foot before walking east (they come to the player); (3) the R2 rifle at them (no lock in R2) or the
R1 rifle lock; (4) the approach k01 used ((18, -1629) east) is blocked at x 26 while a bug stands there. Health 85
and no healing item left: AREA14's first items matter; infection is 96 (the latch at 100 costs 2 per 240 ticks).

**Tool changes.** segments.py S26A..S26D (`_g35_*`.. `_g38_*`, `G36_PLAN`, S26D not yet in PLAN); scouts.py
`g15_*`: `g15_battle` (the R2 aim, the fight loop with checkpoint search or a plan, bug melee, booster B),
`g15_search` / `g15_plan`, `g15_aim` / `g15_aim_err` / `g15_band` / `g15_target`, `g15_stand` / `g15_hold` (hits by
place), `g15_stick` (R2 stick rates), `g15_post`, `g15_counter`, `g15_item`, `g15_bugs`, `g15_heal`.


## 24. Recording lane GUIDED-16 (2026-11-16): S26 (4) and S27 (1) kept, the train to AREA14, the climbing spikes

| Take | Stretch | Ticks | Tries | End | Health / infection / charge | Tags, items |
|---|---|---:|---:|---|---|---|
| g36_area00_area14 | S26 (4): from the strip's foot straight through the opening at x 21.5, the ledge climb onto [23], [28]'s Use point, item 0x26 from the EVENT page: script 0x82D070, the train | 3,304 | 1 | AREA14 entry 0 | 85 / 96 / 48 | item 0x26 spent |
| g37_area14_spikes | S27 (1): k01_beat_item19 as it is: the crate 1791, the block 1453 (the hang climb), the ramp, g[1] | 1,136 | 1 | AREA14 bench (402.1, 448.5, 1375.6) | 80 / 96 / 48 | the climbing spikes (C64 0x19) |

**Why [23]'s bugs were not fought: the latch is (almost) permanent.** 0021C270 (C) caps health at 60 and sets
D_00810707 = 1 once infection reaches 100; only 0015C750 (the bed with an MTS vaccine, HEALING kind 2) and
001AF2C0 clear it. On the HEALING page (002160B0, C) booster A (kind 3) lowers infection by 30 and booster B
(kind 4) sets 100 / 0 **only while D_00810707 is 0**; latched, both give health up to 60 and leave infection at
100. Latched, every hit costs at least 2 more (measured: bites 3, the creature's lashes 2) and the drain runs.
The next bed is far (AREA15 at S31, AREA16 at S33), so at g35's 96 no bite may land before AREA14's boosters.

**The bugs (0012A5D0, C; scouts `g16_survey`, `g16_r1`).** Five, 15 HP: slots 10..14 of the pool (slot 12 in the
arena). 10, 12 and 14 respawn in place (sub+0xE0 set: state 3 -> 4, a random hold from D_00275380, then back
when 001B13F0 finds the player more than 80 from the spawn point); 11 and 13 do not. From g35's end every
standing scout was bitten at tick 226..300 (slot 11 from the strip's face, then 14 leaping from 8..16).
- The R1 lock (D_008106E0) takes bugs from about 47 down to about 10 (then it drops); a bug behind the player
  or the strip is not locked. One shotgun shell kills (a pellet of 35 / 42 > 15); the rifle needed 7 rounds for
  3 hits at 40. A bite costs infection +10 (health not measured unlatched).
- `g16_fight` (scouts.py): the stance toward the nearest bug, a shell at every opportunity (lock on a bug within
  reach, the stance 30 ticks old), each delay found by fork checkpoints (the first that kills with no hit in 12
  ticks), hits backtrack up to 3 decisions. With reach 45 it killed 11, 10 and 13 in 700 ticks with no bite
  (`g16_s2`), but 10 respawned and 14 still came in.
- **The lever: go at once.** `g16_go` (the run (0, -1612), (12, -1624), (20, -1629), (25.5, -1630), the ledge
  climb facing +x, [28]'s Use point (33.9, -1630.4) facing 1.92, START) tried every 20 ticks of the fight, from
  a checkpoint: the first try (20 ticks in) reached the status hub in 180 ticks with no hit; the bugs freeze
  while the hub is open (the 0x70003B8D early-out of 0012A5D0). `g16_event26` then picks ITEM, EVENT, item 0x26
  (k01_beat_item26's pages). The take replays the decision (`G38_GO = 20`) without checkpoints.

**Rejected: re-fighting the boss for a lower infection (`g16_boss`, from g33).** Standing outside the gas range
does not save infection: a lash adds infection too (+15: 92 -> 100 on the first lash, then the latch, 175-point
shells, death at 3,850 ticks). The fight's infection cost is about 16 a cycle wherever the player stands, so
g34's 96 is close to the floor for this fight (only a shorter fight would lower it).

**S27 (1), AREA14 (g37).** The arrival survey (`g16_area`): the eggs 0x156620 by the valley line, two 00141D20
beasts far south on the plateau (y 690, z 930..955), turrets 0x823FC0 on the heights; pickups 0x219550 at
(559.4, 579.2, 1151.1), (394.7, 448.5, 1375.5) (the spikes), (327.6, 679.3, 1358.2) (booster A g[2], the top's
west), (687.6, 690, 1001.8), (479.4, 679.9, 1295.7) (recovery A g[4]), (450.4, 432.2, 1320.3), (502.2, 515.2,
1210.4) (booster A g[8], a ledge), (546.7, 683, 946.4) (the box, recovery A g[6]), (380.8, 538.6, 1250.3),
(638.5, 683, 1037.1); dog tag 2 is a 0015AFA0 at (349.5, 431.9, 1283.6). k01_beat_item19 played unchanged:
one hit at (552, 390, 1364) cost 5 health and no infection.

**S27 (2), not solved: dog tag 2 (segments `_g39_tag2`, S27B, not in PLAN).** After [0]'s script (the bench
line, then control) the walk reaches the tag, but a Use (take_item) from 3 units east (facing -x), north,
south or west never starts a take (600-tick timeouts; the walk crossed its spot at z 1284.6). 0015AE20 (C)
starts the take only when the pickup's +0xB has bit 4 (its Use test) and picks the take animation by its y
against the player's: read what sets +0xB bit 4 for this record (radius, facing, a deferred condition: its
+0xD is 87) before more presses. The tag must be held before [6] (AREA17, S29).

**Tool changes.** scouts.py `g16_*` (`g16_pool`, `g16_survey`, `g16_r1`, `g16_bugs_live`, `g16_fight`, `g16_go`,
`g16_search`, `g16_event26`, `g16_menu`, `g16_boss_rules` / `g16_boss`); `g15_battle` takes optional `stand` /
`heal` callables (defaults unchanged), `g16_area`, `g16_run`; segments.py S26D is `_g38_go` (`G38_GO`), S27A
(`k01_03_item19`) and S27B (`_g39_tag2`, `G39_TAG2_USES`), PLAN through g37.

## 25. Recording lane GUIDED-17 (2026-11-16): S27 (2) and (3) kept, dog tag 2, the face, booster A

| Take | Stretch | Ticks | Tries | End | Health / infection / charge | Tags, items |
|---|---|---:|---:|---|---|---|
| g38_area14_tag2 | S27 (2): the bench line, [0]'s script, the walk to (356, 1283.6) and one Cross at once | 3,232 | 3 (two failed on a settle) | AREA14 (355.3, 432, 1284.6) | 80 / 96 / 48 | dog tag 2 (C64 0x2E) |
| g39_area14_face | S27 (3): k01_face_climb from the base, [2]'s summit script (item 0x0F), booster A g[2] used, recovery A g[4] | 14,274 | 1 | AREA14 top (471.3, 677, 1295.5) | 100 / 66 / 48 | booster A used; recovery A 1 |
| g40_area14_area18 | S28 (1): the plateau, the box over g[6] (recovery A), 40 ticks' wait, round the eggs north to the plane's west side, a ledge climb onto the cabin floor, the cabin, the cargo ramp, 00190F20's quad | 2,063 | 1 | AREA18 entry 0 (294, 175, 199.5) | 100 / 66 / 48 | recovery A 2 |

**Dog tag 2: the code accepts it; the old tries never pressed.** The record (slot 11, 0x7A7690) has +2 = 0xC7 (kind 7:
the eye-ray test), +8 = 3, +3 = 0, tuning {10, 3.5, ...}. 00184BA0's gates were clear (3B8D, D_0028A9A0, D_008106EF
all 0, the tag in the active list D_00275B5C). From the walk's end (356.8, 1284.6), 7.4 units east facing -1.78, all of
00183EF0's archetype-3 terms pass (XZ 7.36 <= 10, dy 0.15 <= 3.5, the bearing within pi/2; the eye ray from y+16 meets
only the floor 2079, class 0x40, not 0x2800) and one Cross set +0xB = 4 and action 0x41 (the take). The earlier failures
were the tool's: outdoors the standing player plays the cold idle clip 20, never clip 0, so `rc.settle` (control and clip
0) timed out after 600 ticks before or after the press (take_item's settle; the new `take_here` presses at once, and
`use_healing(..., clips=(0, 20))` / `settle_clips` accept clip 20).

**S27 (3).** `_g40_face` is k01_face_climb after [0]'s script (played in g38) from the base (383.5, 1272.5); [2]'s script
at the climb-over gave item 0x0F and left control at (409, 680, 1209). `_g40_booster`: the top's west strip (heightmap.py:
677..679 at x 348..360, z 1260..1356; the block 712 at x 324..342, z 1314..1344 is walked round on its east), a19d_go_rock
to (349.5, 1359.5) then due west to (333.5, 1358.8), g[2] taken and used at once (80 / 96 -> 100 / 66); back east of the
block (the straight line from the booster to (352, 1300) runs into it) and k01_beat_face's line to g[4] (479.4, 679.9,
1295.7), kept. No hit on the whole stretch (the turrets did not fire).

**Tool changes.** segments.py: `take_here`, `settle_clips`, `use_healing(clips=)`, `_g39_tag2` (one press), `_g40_face`,
`_g40_booster` (`G40_TO_BOOSTER`, `G40_TO_G4`), S27C / `s27c_area14_face`, PLAN through g39. scouts.py: `g17_tagrec`,
`g17_tag2`, `g17_gates`, `g17_press`, `g17_run` (g16_run with the traceback), `g17_items`.

**S28 (1): the way into the plane (the open blocker of port EIGHTEENTH 7d / WORLD_GRAPH 8j), read then played.**
00190F20's quad is an XZ test (001B1EA0 plane 0), so any height over the ramp counts. The EMCL (export_collision.py,
read with a ray / polygon script in the scratchpad) and the grid walkers (0019D330 / 0019F730: 0x50 always skipped,
0x51 only for query id 0, 0x52 only for id 2, 0x53 skipped only for id -1; 0019AD00 / 0019AFE0 / 0019AB20 set the id to
the actor's +2 & 0x1F, the rays 0019A570 / 0019B2C0 to -1) show: the pit and the block 2086 are fenced by 0x53 walls
1675..1686 (they stopped the walk to the block at x 751.8: the old "ledge climb onto the block" lead is walled), the
panel 1531 is 0x50 (never solid; it is not a floor), the beasts (+2 = 2) are kept out of the pit by 1730 (0x52), and
the plane's hull walls 1574..1577 (0x51, the player's id 0) run only from y 674 to the cabin floor 1528 (y 705.1). The
ground beside the hull is 689..690, so from (721.5, 868) facing atan2(0.88, 0.47) the cabin floor is a 15-unit ledge
(l19_climb takes it); inside, the cabin leads south-east onto the cargo ramp 1530 and the quad: AREA18 entry 0.
Measured: the beasts (00141D20, 300 HP) leave the plane to meet the player (hits 20..30, no infection); the block probe
lost 25, the cabin climb 30 at wait 0, and three of eight block tries died. `scouts.g17_s28` runs the take's own beats
with `segments.G41_SEARCH = (40, 10)` (fork checkpoints inside `g41_plane`): wait 0 took a hit, 40 none; the take
replays G41_WAIT = 40 without checkpoints. The napalm boxes east along z 1030 were left (a beast came to 10.8 units).

**AREA14's pickups (g17_items at g39's end, type +0x2E / family +3):** grenades 0x13 at (559.4, 579.2, 1151.1); napalm
0x15 in the boxes at (638.5, 683, 1037.1) and (687.6, 690, 1001.8); recovery A g[6] (taken); booster A 0x21 at
(502.2, 515.2, 1210.4); missiles 0x16 in the box at (380.8, 538.6, 1250.3) (a ledge of the face); family-2 (CC3 notes and documents, not needed: section 26)
0x2C at (450.4, 432.2, 1320.3) by the bench, 0x46 in the valley box at (574.2, 390.1, 1337.0), 0x2D at (280.9, 696.7,
1196.9) near [6]. Not taken: none is needed for S29..S30, and the top's are behind the beasts.

**AREA18 at arrival (g17_t23):** item 0x28 g[1] at (521.3, 153.1, 184.4) with a Gunner 0x147390 (180 HP) at (502.9,
154, 177.6); a second Gunner at (379.4, 98.4, 169.5); five bugs 0012A5D0 (slots 7..11, deferred: +0 = 2) round (453..499,
122..180, 163..237); recovery A g[2] 0015AFA0 at (445.3, 153.5, 227.2); grenades 0x14 g[3] at (328.2, 207.9, 204.2); 0x11
g[4] in the box at (433.8, 100.6, 199.9); CC3 0x5A g[0] at (391.2, 100.1, 169.9); the slider [18] 001BB860 at (456.3,
100, 189), the panel 00159210 (lock bit 0) at (439.2, 100, 184.2), 00159970 at (521.5, 153, 170), 00159B90 at (472.9,
100, 172.1). Infection 66: three bites before the latch. Leaving: x <= 285 -> AREA14 entry 1 (757.7, 705.1, 860.5),
where [4] plays with item 0x28.

**Tool changes (S28).** segments.py: `box_take`, `_g41_plateau`, `_g41_plane` (`g41_go`, `G41_TO_HULL`,
`G41_HULL_YAW`, `G41_CABIN`, `G41_WAIT`, `G41_SEARCH`), S28A / `s28a_area14_area18`, PLAN through g40. scouts.py:
`g17_search` (a wait search from a saved state; it drifts from the take, use `g17_s28`), `g17_s28`.


## 26. Recording lane GUIDED-18 (2026-11-16): AREA18 read and scouted; no take kept

No take was kept: the chain still ends at g40 (AREA18 entry 0, 100 / 66). S28 (2) is designed end to end except
the north deck, where every scouted line ended at infection 96..100.

**The plane's collision, read from the live grid.** export_collision.py finds no grid header in chunk22 (its header
check wants 4-aligned offsets; AREA18's table offset is 0x51B6), so `scouts.g18_grid` copies the live grid section
(world-section directory [0] at 0x28A598) to the scout folder and `heightmap.py` now reads such a copy directly
(`decode_grid` at offset 0). What it shows (y up):
- The arrival (294, 175, 199.5) stands on the cargo ramp: two 45-degree surfaces (attribute 3, x 286..369, 184 -> 100;
  attribute 0x78 above it, x 287..336). The player slides down it (action 0x30) and cannot walk up it from the hold.
- The west hold (floor 100, x 365..398). Two decks at 153 run east, the north one (x 398.5..524, z 163.3..190.9) and
  the south one (x 398.5..499, z 209..236), over a trench (floor 100, z 191..209; at x 478..524 a 0x35 ramp up to 123).
- A crate 128 (x 386..398, z 219..231) stands against the south deck's west face: two ledge climbs (28, then 25 from
  its north face facing +z, then facing +x; 0015DF10 takes 4.01 < dy <= 32).
- A crate bridges the trench at deck height (x 392..406, z 192.9..206.9, y 152.7..166.7; a 1x1 post on its middle),
  2 units from either deck: a ledge climb up from the south deck facing -z at (400, 210).
- The north deck has a bulkhead at x 435 (8.5 high). The grid calls it 0x50 (never solid) but the player is stopped
  there and `l19_climb` finds no ledge (the cell world holds it). A full-height 0x53 wall runs along z 187 from x 469
  east and across the south deck at x 468 (flames 001E3D90 burn east of it), so the north deck's east part (x 435..524)
  is open to the trench only at x 435..469.
- Steps up the ramp (attribute 3 crates): F (176.3, x 350.5..364.5, z 193..207, in line with the bridging crate),
  A (177.2, x 346..360, z 218.5..232.5), B (192.2, x 316..346, same z), C (206.3, x 321..335, z 193..207; grenades
  g[3] on it), D, E (214.3, z 170..184), G (184.3, x 354..368, z 170..184). The grid's 184 / 214 boxes at z 156..170
  are 0x50 (not solid).
- Under the north deck, through the slider [18] (room move: from (456.3, 195) facing -z the player arrives at (456.3,
  100, 177), area4 12000112): the recharger [21] (439.2, 184.2) and the save terminal (472.9, 172.1).

**The way out (scouted, fork checkpoints).** From the bridging crate's south-east corner (405.4, 204.1) a run west and
Cross at x <= 397.5 lands on F (356.9, 176.3, 205.7); from F (356.9, 205) Cross at once running +z lands on A (356,
177.2, 220.9); a ledge climb facing -x at (348, 225) reaches B (343.6, 192.2, 230); a run west along B and Cross at
x <= 322 (or 319) lands on the ramp's top floor, and 00190F20 (x <= 285) loads AREA14 entry 1 (757.7, 705.1, 860.5).
No damage on any of these jumps. `segments.g42_exit` plays them.

**The way in.** The slide, gunner [6] (180 HP) by `a18_burst` (R1 held, Square every G42_GAP = 20 ticks): six shells,
no hit (100 / 66, shells 14; a gap of 12 took a hit, the old 66-tick cycle three bites of -20). After a shotgun burst
the player plays clips 0x31 / 0x33 for about 64 ticks and cannot walk (a walk then reads as blocked). The crate and the
south deck (`g42_climb`), then at once the running jump north from (404.7, 222.7) facing -z, steered to (452, 175),
Cross at z <= 213.5: the north deck at (457.9, 172.1) (`g42_jump`; scouts.g18_jumps: three lines all land).

**The blocker: the north deck's east part.** Gunner [5] patrols x 460..505 and stands in the deck's 27-unit width;
bug [11] sleeps on its north wall (477, 159.5, 165.4) and bugs [7], [9] follow; item 0x28 g[1] (521.3, 184.4) lies at
the dead end. Measured: a shotgun fight there (9 shells) cost 40 health and +30 infection (bites at 14 units while the
lock took the gunner); running past the gunner to the item failed (it blocks and bites: 50 / 100); a fork-checkpoint
search over the wait in the hold before the climb (`G42_SEARCH`, waits 0..220 in steps of 20 and 30) found one wait
(30) that reached the item at 80 / 66, but the way back west (the bulkhead) or south (the trench jump back lands on
the south deck's boxes) ended at 96..100 in every try. On the south deck bugs [8] and [9] reach the climb point about
220 ticks after the climb: shells at 8..12 units missed (the bugs sit on the deck's faces), one at 5.5 killed; the
pistol lock (the monitor's shoot) missed them too.

**Leads for the next lane (in order).** (1) Leave the north deck west by a running jump over the bulkhead (west from
(472, 176), Cross at x <= 450..442, toward (395, 178): `scouts.G18_WJ` 13..15, not run), then the bridging crate from
the north (a ledge climb facing +z at (404, 189)) and `g42_exit`; it skips both the trench jump back and the boxes.
(2) Kill gunner [5] from the dead end after the item (it follows the player there) with `a18_burst`, the search
accepting at most one bite. (3) The save terminal and recharger under the north deck (slider [18]) are the last save
before Roger: optional (a save is play, it helps the user, not the run). (4) If infection still ends above 86,
fork from g39 for AREA14's second booster A g[8] (502.2, 515.2, 1210.4), not yet scouted.

**AREA14's key items (the question before S29 leaves AREA14).** The three family-2 records GUIDED-17 left in AREA14
(0x2C by the bench, 0x46 in the valley box, 0x2D near [6]) are CC3 entries, WORLD_GRAPH's pickups line for AREA14
reads "CC3 0x2c: s0 g[5]; CC3 0x2d: s0 g[12]; CC3 0x46: s0 g[11]". CC3 (D_00810CC3) is a separate table from the
item counts C64 (D_00810C64): 001B6EA0 sends a family-2 take to 001C4760, which only adds to D_00810CC3[type] (and
posts the status page's request for types >= 0x20). In the decomp's C, nothing else reads D_00810CC3 except the
status UI's owned-id reads (00213F30, port AREA01_UI.md); doors test lock bytes, scripts test flags and counters,
and item gates take C64 (001C47E0). Roger's knife is C64 0x2C (dropped by 0x824280 in AREA17) and the ending's tally
reads C64 0x2C and C64 0x2D..0x3B (section 5), never CC3. So none of the three is needed: they are notes or
documents for the status page, and S29 may leave AREA14 without them.

**Tool changes.** heightmap.py: reads a raw live grid copy. scouts.py: `g18_grid`, `g18_probe`, `g18_gap`,
`g18_watch`, `g18_slider`, `g18_jumps`, `g18_crate`, `G18_WJ` / `g18_wjumps`, `g18_AB`, `g18_hold`, `g18_vitals`,
`g18_search`, `g18_upto`. segments.py: `a18_gunner`, `a18_burst` (G42_GAP), `a18_bugs`, `a18_hold`, `g42_slide`,
`g42_climb`, `g42_cross`, `g42_jump` (G42_JUMP), `g42_dash`, `g42_back`, `g42_out`, `g42_exit`, `g42_deck`
(G42_WAIT, G42_INF, G42_SEARCH), S28B / `s28b_area18_area14` / `s28b_done` and PLAN's g41_area18_area14 (not
played: its north-deck beats are the open part), OBJECTIVES for every new beat.

## 27. Recording lane GUIDED-19 (2026-11-16): AREA18's leads tried, forked back to g39, booster A g[8] kept

| Take | Stretch | Ticks | Tries | End | Health / infection / charge | Tags, items |
|---|---|---:|---:|---|---|---|
| g40_area14_booster | S28 (0): the ramp's two slides steered onto the ledge, booster A g[8] used at once, the valley, the crate and block climbs, the face again, back across the top | 8,385 | 1 | AREA14 top (471, 676, 1298) | 100 / 36 / 48 | booster A used; recovery A 1 |
| g41_area14_area18 | S28 (1) again: the plateau, the box over g[6] (recovery A), a 200-tick wait (G41_WAIT, searched again: from this timeline 0 took two hits, 40 died, 80 / 120 were knocked down the ramp, 160 took hits, 200 none), the cabin climb, the cargo ramp | 2,519 | 4 (two replays differed under a host load of 22..30, one fell below the floor) | AREA18 entry 0 (294, 175, 199.5) | 100 / 36 / 48 | recovery A 2 |

**AREA18's leads from the old g40 (100 / 66), six scouts (`scouts.g19_lead`: the slide, the hold wait 30, the climb,
the jump north, the dash, one fork checkpoint at the item, then plans of steps).** The dash's Use at (513.4, 183.2)
played action 0x3A (no take: bug [11] had woken on the way, the dash passes 9 units from its sleeping place, and it sat
5 units off); a second Use took item 0x28 at 80 / 66. Every way back from there reached the latch: (1) the running jump
west over the bulkhead (`G18_WJ` 13..15) stops at x 440: the player never clears it (100); (2) gunner [5] killed from
the dead end by `a18_burst` (9 shells) while the three bugs sat at 5.0 units: +30 in the fight (96), then 100; (3) the
shotgun hold (`a18_hold`, Square at bugs within 6..8) and the monitor's light melee (`mhold`, 38 swings) never took a
bug's 15 health (the bugs at 5.0 units are out of both); (4) `g42_back` (the trench jump south) lands at z 222, west of
it the deck's boxes block the walk at (455.7, 222): reached the south deck at 52 / 100. The cost from the item on is at
least +34 (capped by the latch), so the orchestrator's rule (no line at or under 86) forked the chain back to g39.

**The fork (`record_guided_run.py fork g39_area14_face`).** The old g40 (AREA18 entry 0 at 100 / 66) moved to
`_tries/` and was deleted once its replacement (g40_area14_booster + g41_area14_area18) was kept and verified.

**Booster A g[8]: the ramp read before scouting.** heightmap.py with `--below` (the highest floor hides the ramp under the
plateau's canopy polygons) shows a ramp of slope polygons (ny 0.66: 001A4030 classes ny^2/(nx^2+nz^2) between 0.49 and
3.0 as 0x1000, a slide) from the plateau's east side (560, 1046) south: a first slide to a flat landing (579..587, x
550..568, z 1105..1156), a chute (x 532..548, z 1140..1160), and the second slide (x 508..580, z 1160..1240) down to the
valley (y 422 -> 390). The booster's ledge (y 515, x 504..516, z 1192..1212, flat) meets the second slide at z 1192.
The slide (action 0x30) keeps its x unless the stick steers it (measured about 0.5 unit of x per unit of z). Scouts
(`scouts.g19_ramp`, fork checkpoints at the ramp's top): entering off the landing's south edge (x 551) or through the
chute with the stick held behind ends at x 525..540 at z 1192 (the valley, no damage); entering the chute at its top
(x <= 547) and steering due west at once (toward (380, 1150)) until z 1190 reaches x 519 at z 1191 and stops on the
ledge at (518.2, 1206.6). Booster A taken from (507.5, 1208) and used: 100 / 66 -> 100 / 36. From the ledge the second
slide continues to the valley, then k01_beat_item19's climbs (the crate 1791, the block 1453), the bench, g40_face's
climb, and the top back to g[4]: the top floor near the climb-over is z <= 1228 west of x 460 (G40_TO_G4's (418, 1240)
works only from the west; from the climb-over it walks off the edge: a scout fell 250 units and died).

**Tool changes.** segments.py: `_g43_booster` (`G43_RAMP_TOP`, `G43_SLIDE`, `g43_steer`), `_g43_valley`, `_g43_bench`,
`_g43_top` (`G43_TO_G4`), S28Z / `s28z_area14_booster` / `s28z_done`, PLAN g40..g42 renamed (g40_area14_booster,
g41_area14_area18 = s28a, g42_area18_area14 = s28b). scouts.py: `g19_lead` (plans of steps from the item checkpoint:
wjNN, burst, bholdN, mholdN, take, back, crate, exit), `g19_ramp` (steering variants with 'x<X' / 'z>Z' switches).

**AREA18 from g41 (100 / 36): what the next lane does (S28 (2), `g42_area18_area14`).** Infection 36 leaves six bites
before the latch; the measured cost past the item is at least +34. `_g42_deck` as written fails at the dash's Use
(action 0x3A): take the item with a second Use (`scouts.g19_lead`'s `take` step), then leave at once (standing near the
dead end costs a bite about every 100..370 ticks with three bugs at 5 units, and nothing tried killed them). Fix
`g42_back`'s walk after the trench jump (it lands at z 222, the boxes 001551B0 at (416..444, 228) block x < 456:
step north to z 213 first), and consider skipping gunner [5] (its burst costs about 9 shells and +30 while the bugs bite).
Then the bridging crate from the south and `g42_exit`. Search the hold wait again from g41 (G42_SEARCH) before the take.

## 28. Recording lane GUIDED-20 (2026-11-16): S28 (2) and S29 kept, Gary's bomb, to AREA17

| Take | Stretch | Ticks | Tries | End | Health / infection / charge | Tags, items |
|---|---|---:|---:|---|---|---|
| g42_area18_area14 | S28 (2): the slide and gunner [6] (`a18_burst`), 240 ticks in the hold, the crate and the south deck, the jump north, the dash and item 0x28, gunner [5] passed, a walk off the north deck into the trench, west through it into the hold, the crate, the south deck and the bridging crate again, the crates up the ramp; [4]'s script at AREA14 entry 1 walks the player out of the cabin | 9,165 | 1 (replay exact) | AREA14 (709.5, 687.2, 946.5) | 70 / 46 / 48 | Gary's bomb (C64 0x28) |
| g43_area14_area17 | S29: [4]'s script left the player outside the plane at (709.5, 946.5); the G41_TO_HULL line and AREA14_PLATEAU back to the top, west along it (z 1210 past x 260), [6]'s Use point (222.5, 1185.1) facing -1.85, one Cross: script 0x828120, AREA17 entry 0 | 1,450 | 1 (replay exact) | AREA17 entry 0 | 70 / 46 / 48 | none |

**The bugs, read first.** The bug brain 0012A5D0's idle sense 00128640 measures the 3D distance to the player
(D_00810350): past 70 it stays idle; under 30.1 it picks (00128600's roll) the approach 0012B410, the pounce 0012B970 or
the bite lunge 0012C490; under 60.1 the approach, the multi-phase attack 0012BE20 or the lunge. Every bite is
001B5360's radius-6 contact sphere about 10 units ahead of the bug (FINDINGS "BUG BRAIN STATE MACHINES"); a latch
gives +10 infection and is shaken off by Cross (the monitor's rock). So bugs within 70 always come: nothing makes a
bug ignore the player, and speed (less time near them) is the only lever; the measured cost was +10 per latch.

**Scouts (four, fork checkpoints in the hold; `scouts.g20_deck`, `g20_exit`).** (1) The fixed GUIDED-19 line (second
Use, no gunner burst, `g42_back` with the step north) over waits 0..220: the dash with the second Use reached the item
at 100 / 46 (waits 80, 120, 220) or 80 / 36 (140), but `g42_back`'s trench jump south from (455, 172) fell short into
the trench at (450, 100, 204.6) in five of twelve tries, and landed on the boxes (y 167) in two. Falling took no
damage. (2) So the way back is the trench on purpose (`g42_drop`): walk south off the north deck at x 452, west through
the trench (it opens into the hold; the box g[4] at (433.8, 199.9) is passed on its south), and the way in again
(`g42_climb`, then the bridging crate from the south). Waits 140, 160, 240 reached the bridging crate at 70..85 / 46;
`g42_exit` then failed every time. (3) A trace showed why: the walk to (357, 199) on F stalled 180 ticks, the walk to
(350, 225) on A stalled, and the walk to (343, 225.5) on B ran off B's north edge at z 218.5 (the full-stick run cannot
stop in 4 units) and slid down the ramp into the bugs. (4) `g42_exit` now walks nowhere on the crates: each jump starts
where the last landed (F: one jump at once, A: the ledge climb onto B straight from the landing, B: the run west along
the landing's z): both plans reached AREA14 at 60..70 / 46. The take replays wait 240 without checkpoints (dry 1 of 1
after a fix: control shows for one tick at the arrival before [4]'s script takes it, so the exit waits for 40 ticks of
control). Host load 15..22 throughout; no replay mismatch.

**S29 (`s29_area14_area17`).** Code first: [6] 0x825FD0 accepts the Use only with C64 0x28 held, at (222.5, 1185.1)
within r 7 / h 20 facing about -1.85 (section 2 S29). heightmap.py on area14.emcl: the top floor (679..680) runs west
to x 200 at z 1190..1240; a curved wall (y 681..695) runs from (281, 1198) south-west to (200, 1165) and [6]'s base
rings (221..236, 1195..1210); the Use point lies between them. Three dry runs: (1) the walk to (235, 1192) stopped at
(261.2, 1200.8); (2) via (250, 1199) stopped at (260.7, 1201.8): something the EMCL does not hold stands at x 260
below z 1205; (3) `scouts.g20_paths` (a fork checkpoint at (275, 1210), three variants): along z 1210 to (245, 1210),
then (235, 1195) and (224, 1187) reaches the point (the west loop round [6] works too). No creature came near on the
whole stretch. `g44_out` starts from where [4]'s script leaves the player (outside the cabin; the cabin exit points
are kept for a start inside it).

**Where g43 ends, and AREA17 read for S30 (`scouts.g20_a17`, idle from g43's end, no input).** g43 ends while the
player stands on [6] at (223.9, 888.9, 1185.5): AREA17 is requested (area4 '1100000e', control shown), but the
load comes 50..350 ticks into the next take (area4 '11000011', the pool still AREA14's until then; the take's
done test read the request byte). Then [30]'s intro script 0x826A20 (action 0x41, 3B8D = 2) runs about 3,650
ticks and leaves the player at (156.5, 220, 300), the position [30]'s skip path also sets (section 2 S30's
0x823BA0 note: a skip via 001BA1F0 bit 1 jumps there at once). With no input Roger then hits about every 300..400
ticks (action 0x3E; the player knocked back toward (150, 304..311)) and the player died about 2,700 ticks after
control returned (health 0 at 70 / 46 start). The S30 lane starts from g43: wait for the load (the pool's
behaviours change), let the intro play (or test the skip: it is play, the guide's START), then read 00133E30's
attack states (00134300..00135D00; the arena centre (340, 270), the near / far flag at 94) and its hit intake
001368D0 (x5 when bit 0x8000; a 25-damage sum knocks it down) before scouting. Ammunition at g43: shells 14,
napalm 4, grenades 0, missiles 0; recovery A 2. AREA17's own recovery A g[5] and recovery B g[0] and dog tags
14 (407, 220.1, 284) and 15 (495, 228.2, 215.6) are not yet surveyed (the grid copy needs the loaded area).

**Tool changes.** segments.py: `g42_dash` (a second Use), `g42_back` (`G42_BACK_BURST` off, the step north to z 213),
`g42_drop` (`G42_DROP_PATH`, `G42_TRENCH`), `G42_RETURN` = 'drop', `G42_WAIT` = 240, `g42_exit` (no walks on the
crates; waits for [4]'s script), OBJECTIVES for `_g42_drop` and the new `_g42_deck` line. scouts.py: `g20_deck`,
`g20_exit`, `g20_paths` (beats, a walk, a fork checkpoint, variants of points). S29: `_g44_arrive`, `_g44_out`,
`_g44_ride` (`G44_CABIN_OUT`, `G44_TO_TOP`, `G44_WEST`, `G44_USE`), S29 / `s29_area14_area17`, PLAN g43.

## 29. S30 Roger: the plan from the code (lane ROGER-PLAN, 2026-11-16)

Read only, no emulator: the boot C 00133E30..001373B0 (Roger and his missiles), 001B3C30 (the beam), AREA17's
overlay C, the AREA17 report (`tools/area_overview.py`, build/s87/area17) and g43's end.json. Marks as section 3
(**C** code, **M** measured, **L** lead). Roger's actor is D_008106C0 ([30] stores it when it spawns group
0x8263C0); his control block is actor + 0x1F0 ("ctl"). Fields worth logging every tick: actor +0x34 HP, +0x36 the
mailbox, +4 / +5 / +6 the states; ctl+0x34 the distance to the player, +0x50 the attack cooldown, +0x52 the hit
immunity, +0x54 / +0x58 the knockdown sum and its window, +0x56, +0x5B the part bits, +0x5C the far flag.

### 29.1 Roger's behaviour (C)

- **The frame (00133E30).** ctl+0x34 = the horizontal distance to the player; actor +4: 0 init (00133FD0: HP 1000,
  2000 after a clear; part bits ctl+0x5B = 0x1F; actor +0x5D = 0x81, so his x5 hull class is always armed),
  1 the fight (00134090), 2 hurt or dying (00136140), 3 freed. ctl+0x50 / +0x52 / +0x56 / +0x58 / +0x5E count
  down one a tick.
- **The leash (001366E0).** Whenever Roger is more than 62 from the arena centre (340, 270) he is put back on the
  circle of radius 60: he never leaves that disc.
- **Near or far (00134090).** ctl+0x5C = 1 when **the player** is more than 94 (horizontal) from (340, 270). This
  flag, not Roger's distance, picks the attack family: near means melee only, far means ranged only.
- **States (+5); every attack ends in state 0:**
  - 0 rest (00134300): clip 6 (15 times in 16) or clip 0, a roar (cue 0x84B) and, when far, a drawn ripple
    (001E04E0, visual only); leaves at the clip's end, or at once while ctl+0x56 runs (300 after a knockdown).
  - 1 idle (00134500), 60..187 ticks, then rest again. Near: walks at 0.4 toward the player (re-aimed every 0..15
    ticks); when ctl+0x50 is 0: under 50 a coin picks the bite (5) or the charge (6), at 50 or more the charge.
    Far: walks to the point 60 from the centre on the side **away from** the player; once within 45 degrees of it
    and ctl+0x50 is 0, a 16-entry table (D_00245190) picks beams (2) 4 times in 16, a missile pair (3) 4 in 16,
    missile volleys (4) 8 in 16.
  - 2 beams (001348E0; needs part bit 1 or 2): clip 0x11, then clip 0x12 once or twice while he turns 1 degree a
    tick toward the player's side; each live part fires every 11 ticks (the first after 0..7). 001B3C30 casts a
    ray 200 long along the part (bone 43 for bit 1, bone 33 for bit 2): the player takes 15 (20 after a clear)
    unless the world is hit first (cover works), and not inside the player's hit protection (0021BE40).
  - 3 missile pair (00134DC0): clip 0x14 (cue 0x850 at frame 7), clip 0x15: at its event both launchers fire (bone
    42 while part bit 4 lives; bone 38 always: bit 8 never breaks), cue 0x851, clip 0x16.
  - 4 missile volleys (00134FF0): clip 0x17, then clips 0x18 / 0x19 up to 6 times (a coin each time), each firing
    the pair at frame 35 / 39 (cue 0x851), then clip 0x1A; he turns 5 degrees a tick to face the player. Ranged
    attacks leave a cooldown of 0..31 ticks.
  - The missile (001370C0 / 001373B0): 2.2 units a tick; from tick 10 to 300 it turns at most 0.7 degrees a tick
    toward **the player's position at launch** (not the live one); it bursts (effect 0x8000006B) on the world,
    within 15 of that point after tick 20, or once 190 or more from the centre. Its damage is carried by the burst
    (not read, L). M (section 28): a player standing at (156.5, 300), 186 from the centre, was hit every 300..400
    ticks and died (70 -> 0) in about 2,700 ticks; the beams cannot reach there (Roger stood about 246 away), so
    those were missiles on a target that never moved.
  - 5 bite (001352E0): clip 7 (cue 0x84D at frame 30; turns 5 degrees a tick), clip 9 (cue 0x84E at frame 70; a
    lunge at 0.5 between frames 62 and 20); a hull contact (001A7B80: his mask-0x10 records on the player's 0x20)
    at frame 49 or below hits 25 (30). Hit: clip 0xB, done. Miss: clip 8 (follows at 0.5), clip 0xA (cue 0x84F)
    and a second lunge, contact at frame 37 or below: 30 (35); clip 0xC.
  - 6 charge (00135870): clip 0xD (turns 5 degrees a tick); within 50 it strikes at once, else clip 0xE runs at up
    to 0.8 until within 50, 300 ticks, or the player goes far; the strike clip 0xF (cue 0x84E at frame 37, moves
    at 0.5 above frame 21, contact at frame 30 or below: 30 (35)); clip 0x10. Melee leaves a cooldown of 60..91.
  - 8 the intro (00135D00): the scripted walk; ctl+0x52 = 100 keeps hits off; it ends when D_00810805 reaches 4
    (the intro's end or the skip).
  Every attack writes health only (D_008104D4, the player's pending damage; the 25 / 30 bites set the player's
  hit bit, not the latch type): **Roger adds no infection** (the missile burst unread, L).
- **Hit intake (001368D0, every fight tick).** A pending mailbox is dropped while ctl+0x52 is not 0. Otherwise
  amount = mailbox & 0xFFF, x5 with bit 0x8000; it is added to ctl+0x54 while the 25-tick window ctl+0x58 is open
  (else it starts the sum), and HP -= amount. Part bits break when HP falls under 401 (0x10: from then an orange
  wound glows at bone 15), 301 (bit 2: the bone-33 beam), 151 (bit 4: the bone-42 launcher), 51 (bit 1: the
  bone-43 beam); each break sets 0x8000. **Knockdown** (state 2) when HP is 0, the sum reaches 25, or the mailbox
  has 0x8000 or 0x2000; otherwise ctl+0x52 = 30 when it has 0x4000 or 0x1000 (the flame's 0x400A), else 0.
- **The knockdown (00136240).** Clip 0x1B with 0x8000 (a slide backward, cue 0x856), else clip 0x1C (cue 0x854 /
  0x855). The hurt path never reads the mailbox and clears it at the end: **hits during a knockdown are lost**. At
  the clip's end ctl+0x52 = 120 (120 more ticks of nothing), ctl+0x56 = 300 and ctl+0x50 = 0, so he picks his
  next attack at once. One knockdown is worth one hit; the clip lengths are not in the code (measure).
- **Death.** HP 0 -> 00136490: D_00810805 = 8, [30] starts script 0x8270A0 (the camera circles for 380 frames),
  clip 0x1D; the callback 0x824280 spawns group 0x826500: **the knife C64 0x2C at the fixed point (340.0, 221.5,
  269.0)**, wherever he fell. Counter 0x2D then wakes [33] / [34].
- **The cores.** 00136CB0 draws a green glow on each live part (bone 25 for bit 1, bone 3 for bit 2, bone 13 for
  bit 4) and the orange wound at bone 15 under 401: the guide's "cores" (L). Where his x5 hull records are is model
  data, not code: read them live (as section 22's g14_hullrecs, on D_008106C0).

### 29.2 What we can deal (g43's inventory)

g43 holds the shotgun unit (C64 0x01), the flamethrower (0x04), missile launcher B only (0x0D; A and C are
missing), no grenade launcher (0x02 / 0x03), 4 magazines (C64 0x10); shells 14, napalm 4, grenades 0, missiles 0.
"Charge 48" is the battery (devices, saves): no weapon draws on it.

| Weapon | Per hit | x5 | Knocks down | Notes |
|---|---|---|---|---|
| SPR4 rifle | 5 | 25 | the 5th round inside 25 ticks, or any x5 round | reserve D_00810CB4 not logged; at most 120 (4 magazines x 30, 00157CE0's full test); full-auto 1 round per 6 ticks |
| shotgun | 42 under 20, 35 under 50, 25 beyond (one pellet; the last pellet's value counts) | 210 / 175 / 125 | every landed shell | 14 shells |
| flamethrower | 10 (0x400A) | - | never: each flame hit buys 30 ticks of immunity, longer than the window | at most 10 per 31 ticks; burn per napalm unit not read |
| melee | 3 (15 measured on the storage creature) | - | - | needs bite range |
| grenades, missiles | 20 | - | - | unusable: no launcher, no rounds |

**Rates.** A shell is worth one knock cycle (clip + 120 ticks), so fire one only when ctl+0x52 is 0 (a shell into
the immunity is wasted). The rifle is best in bursts of 4 (20) then a pause until the window closes (25 ticks after
the 4th round): about 20 per 44 ticks, no knockdown. Keep the rifle off the x5 records: an x5 round is 25 and a
whole knock cycle. The R1 lock aims at the node's centre (00183C40), not an x5 point on the Section A boss (§22).

**Totals.** No x5 at all: shells 14 x 35 = 490 (588 under 20) + rifle at most 600 (about 510 at §22's 85 %) =
1,000..1,190: enough only with the full reserve. Each x5 shell turns 35 into 175, so 175 N + 35 (14 - N) + rifle >=
1,000 needs N >= 4 with no rifle and N >= 1 with 500 from the rifle. If the reserve is low and no x5 lands, the
shortfall is 510 - 4.25 x reserve. **1,000 is reachable from g43**, with the rifle's reserve the number to read
first.

**Ammunition reachable.** AREA17 has none: its deferred items are g[0] recovery B (in a box), g[1] / g[2] tags 14
/ 15, g[3] a document, g[4] an overlay object, g[5] recovery A; its 21 crates (00156620) list no item. Fork-backs:
g42 (AREA18) has shells 0x11 g[4] (+6) at (433.8, 100.6, 199.9) by the trench line, 00159970 at (521.5, 153, 170)
(probably the rifle refill up to magazines x 30, L) and recovery A g[2] at (445.3, 153.5, 227.2); g43's start
(AREA14) is 60..110 from the napalm boxes (+1 each) at (687.6, 690, 1001.8) and (638.5, 683, 1037.1), by the
beasts (§25). Grenades and missiles anywhere are useless without launchers.

### 29.3 Survival

Roger: bite 25 then 30, charge 30, beam 15 (30 / 35 / 35 / 20 after a clear), the missile burst unread (M: one hit
per 300..400 ticks on a standing player). No infection (C) and no bugs in AREA17's roster, so infection stays 46.
The four flames 001E3D90 that the fight spawns (group 0x826420) stand at (79.5..149.3, 220, 269.7..283.3), just
west of the start: about -5 per 90 ticks in their band (M, AREA07); do not retreat west along z 270..285.

Healing: recovery A is +30 (held 2); AREA17 adds recovery A g[5] at (572.2, 240.4, 258) and recovery B g[0] in a
box (00219550: break it) at (432.9, 260, 99.3); recovery B is health only (amount not read). At g43 the budget is
70 + 60 = 130: four 30-hits are survivable, the fifth kills. With g[5] and g[0]: 160 + B. Rule 3.1 (100 and three
items) is met only after both AREA17 items and one recovery A used (100 with A, A, B). Heal from the status screen
outside a hit reaction (§23: it failed during a knockdown).

### 29.4 The map

Distances from the centre (340, 270): the start 186 (west); the knife 1; **tag 14** (407, 220.1, 284) 68, at the
edge of Roger's disc (62 plus his reach): after the kill; **tag 15** (495, 228.2, 215.6) 164 (east, far band);
recovery A g[5] 232 (east, y 240, beside [36] / [40]); recovery B's box 194 (y 260: the raised floor along z
80..150, crates 10..12, 19, 25, 27..29; a second raised floor runs along z 425..452); the Major [34] (534, 220,
293) 195 and the harness drop (511.5, 220.3, 316.5) 178. The roof's floors and walls are unknown (no AREA17 EMCL;
the grid copy needs the loaded area: `g18_grid` at the arrival).

Before he engages: he attacks at once, but only from range while the player is more than 94 from the centre, and
both healing items and tag 15 lie in that far band. A loop outside the 94 circle (passing x 340 at z under 176 or
over 364) meets missiles only; keep 145 or more from the centre and the beams (200 from a part, Roger 60 beyond the
centre on the far side) cannot reach. Whether that loop exists on the roof is the grid scout's question. During a
knockdown: no (every item is 100 or more beyond the leash).

### 29.5 Recommendation: fight from g43, no fork-back (provisional)

The numbers work from g43: rifle plus 14 shells reach 1,000 with no x5 if the reserve is near 120, and four x5
shells do it alone; the healing deficit is fixed inside AREA17 (two items in the far band, no melee there). A fork
to g42 re-records S28 (2) (9,165 ticks, one good try after two lanes of scouting) for 6 shells and one recovery A.
**Fork back only if** the reserve reads under about 60 and the x5 records prove unhittable, or the far band has no
path to g[0] / g[5].

1. **Scouts (fork checkpoints, nothing kept), at g43's end:** wait for the load; the intro skip (START, 001BA1F0 bit
   1; play, saves about 3,650 ticks) against the full intro (both end at (156.5, 220, 300)); read D_00810CB4 /
   D_00810C62; copy the grid and map the ring outside 94 / 145 and the ways up to y 240 / 260; read Roger's hull
   chain for the mask-0x80 records; measure clips 0x1B / 0x1C, one missile burst and one beam.
2. **Opening:** keep moving across each missile's line after cue 0x851 (they fly to where the player was); hold
   145..190 from the centre (out of the beams, inside the rifle's 260: Roger stands 205..250 away).
3. **Heal up first:** along the far band, tag 15, recovery A g[5], recovery B's box g[0]; one recovery A at once
   (100, holding A, A, B).
4. **Rifle, far:** R1 lock, bursts of 4 then 25 or more ticks off, a step between bursts; until the reserve ends
   or HP is about 490 or less. The breaks at 400 / 300 / 150 / 50 knock him down by themselves. Heal at 50
   between volleys.
5. **Shotgun, near:** step inside 94 of the centre; he walks in and, at ctl+0x50 = 0, winds up a bite (clip 7, cue
   0x84D) or a charge (clip 0xD). One shell at 20..50 (inside 20 for 42 / 210) in the windup or the rest clip,
   only with ctl+0x52 = 0; it knocks him down; back off to 20..50 through the knockdown and its 120 ticks; the next
   shell as ctl+0x52 reaches 0 (he attacks again at once). R2 at the x5 records if the hull read places them in
   reach, else R1 for 35. Heal at 50 (at once at 35), right after a knockdown starts.
6. **After the kill** (the 380-frame death script): the knife at (340, 269), tag 14 (407, 284), anything left of
   tag 15 / g[5] / g[0], then [33]'s area and [34] (C64 0x28 taken, 0x2B given, the harness 0x18 at (511.5, 220.3,
   316.5)), the cable ride, [38] -> AREA11 entry 3. Tags and knife do not gate [38]; they are lost after it.

**Checkpoint searches** (checkpoint_save / restore, as g15_search; each decision must replay without them, as
G36_PLAN): every shell's tick after ctl+0x52 reaches 0 (delays 0..16: x5 or not, landed or not); the side-step
after each launch cue when far; the first heal; the step into the near zone (so his first pick is a windup, not a
charge from 50+ already running).

## 30. Recording lane GUIDED-21 (2026-11-16): Roger scouted from g43; no take kept

Scouts only (all from g43's end or states made from it; `scouts.g21_*`); the chain is unchanged (g43 last, 70 / 46).
Marks as section 3 (**C** code, **M** measured).

**Arrival and the intro skip (M, `g21_arrive`).** AREA17 is loaded (area4 '11000011', 3B8D = 2) a few hundred ticks
into the next take, long before Roger's actor exists (it spawns about 2,900 ticks in, near the intro's end). START
during the intro skips it: control 62 ticks after the press, at (156.5, 220, 300), the same place as the full intro
(START at 400, 1,500, 2,400 or 2,928 ticks: control at 462 / 1,562 / 2,462 / 2,990; the full intro gives control
about 3,980 ticks in). So S30 opens: wait for 3B8D = 2 in AREA17, START, wait for control.

**What the player holds (M).** The rifle magazine 20 and D_00810CB4 = 80, and **both drop by one per round**: the
rifle has 80 rounds in all (at most 400 damage), not 100. Shells 14, napalm 4.

**The roof (M, the live grid `g18_grid` + heightmap.py).** Not one floor: the **disc** (y 220, radius about 94 round
(340, 270): exactly the near / far line) is ringed by a **moat** 40 below (y 179.5, attribute 0x5D) and, beyond it,
a **ring walkway** (y 220, radius about 150..190: the start, tags none) with raised arcs (y 258..260) north (z
410..460) and south (z 80..150); outside the ring the roof ends (falls to y -324 / 115 are death). **The only way
found onto the disc:** from the start north along the ring ((160, 330), (175, 360), (195, 385), (205, 392)), a ledge
climb onto a 14-high block (`l19_climb` from (207.5, 392) facing +x: (210.3, 234, 387.6)), a second onto the north arc
(from (219.5, 396.5) facing yaw 0.785: the arc's edge runs diagonally there; facing +x from (224.5, 391.5) never
grabs), east along the arc ((240, 410), (260, 440), (300, 440), (360, 434), (380, 430)), then **a narrow ramp down**
((372, 400), (366, 375), (362, 360): y 259 -> 221) onto the disc. Control to the disc: about 1,350 ticks, two
missile hits on the way (50 left). The east ring (tag 15 at y 228, recovery A g[5] at y 240) and the south arc
(recovery B's box, y 260) were not walked.

**Roger's attacks as measured.** Far (player beyond 94): Roger stays within about 12 of the centre (he did not walk
to a far point); beams (+5 = 2, about 275 ticks) never reached the ring or the ramp; missile pairs / volleys (+5 3 /
4) hit **-10 each** with a knockback (action 0x3E) about 35..80 ticks after launch, on a player who stands; a
walk of 20 units after each launch dodges most but not all. **Knockbacks near an edge kill** (twice the player was
thrown off the ring / the ramp). Near: from rest he charges (+5 6) at once; the strike lands 30 (-30). The
**knockdown** (a landed shell) lasts about 71 ticks (clip), then he attacks at once while ctl+0x52 counts the 120
(C): the charge strike landed about 104 ticks after he rose, **inside the immunity**, so after every knockdown the
player must leave the near zone (to the ramp, beyond 94): the charge then aborts (C, M).

**Damage (M).** Shotgun: 0 from 110..195 (out of range), 35 at about 50, 42 at 16..22, every landed shell knocks
him down. Rifle from the ring (R1, about 186..230): 5 a round, 5 of 8 landed; holding Circle fires one round (each
press is a round). **No x5 at all:** R2 shells aimed at each x5 record (bones 25, 13, 15, 3: the cores, 16..31 above
his feet, on his front: their normals face the player during a charge, dot 0.6..0.96) gave 35 at 50 for every delay
0..10 and every record, and 42 at 16..22. The shotgun keeps the last pellet's record (section 22): at 50 the spread
covers the body; at close range the R2 aim (`g15_aim`, banded) did not settle on a core within 60 ticks before the
bite landed (-25). R2 rays go along the gun (no lock, section 22), so this is the aim's speed, not the targeting.

**The cycle that works (`g21_cycle`, measured three times, 35 each).** Wait on the ramp (far; step between (366.5,
376.5) and (372, 398) when a missile is launched); when he rests after a ranged attack, walk to 38 from him, R2 for
25 ticks, aim, fire when he comes within 55 (he charges): knockdown; run back to the ramp before he rises; heal
(recovery A from the status screen worked twice on the ramp, 40 -> 70). About 1,000 ticks and one shell per cycle;
at 35 a shell the 14 shells are 490.

**Budget, therefore.** Without x5: shells 14 x 35..42 = 490..588, rifle at most 400, napalm unknown: **under 1,000**.
So S30 needs either x5 shells (each 175..210; five or six suffice) or more ammunition.

**x5 is possible at close range (M, the last scout, `g21_cyc` arg `search:4000:18:26`).** Standing 18 from him
(walked in when he rested after a volley), R2 with the 'f' target gate, he chose the bite; at the opportunity
(d 26) `decide2`'s candidates aimed for up to 8 ticks at records 1, 5 and 4 (the bones 25 / 15 cores, about 30 above
his feet) and **each shell took 210 (42 x 5)**, but the bite also landed (-25) because those aims came 8 ticks late;
records 2, 6, 7 (bones 13 / 3, lower) gave 42 with no damage. Pre-aiming at the highest facing core from the start
(a 'high' target) never reached the fire gate (even at tol 0.1) before the bite: reverted. So the lever exists; what
is missing is aiming at a high core **before** the windup ends.

**Leads for the next lane (in order).**
1. A fast close aim: walk in during his rest to 16..20 from him, R2, and pre-aim at the core facing the player
   **before** he starts the bite / charge (he is still while resting); test the pitch first (the cores are 16..31
   above his feet, the muzzle 15: the gun must pitch up 0.1..0.5); g21_cycle's `decide2` searches the records with
   checkpoints. Also test the R2 shell from 20..30 during the charge windup (clip 0xD, 100+ ticks from near).
2. The flamethrower: 10 a hit (C), 4 napalm; measure the hits per unit and whether its 30-tick immunity (0x4000)
   lets the rifle's sum still knock him down.
3. Ammunition by a fork back (section 29.2): g42 (AREA18) shells +6 (g[4]) and 00159970 (likely the rifle refill to
   magazines x 30, unread); 20 shells x 35 + 400 = 1,100 only with every round landing: x5 is still the safer lever.
4. The guide's grenade launcher is not held (C64 0x02 / 0x03).

**Tool changes.** scouts.py: `g21_roger`, `g21_rs` (Roger's states, ctl fields, the player), `g21_wait_roger`,
`g21_arrive` (the skip variants, pools, hull, grid, pickups), `g21_missiles`, `G21Log` (transitions), `g21_lab`
(idle / walk / climb / l19 / hold / stalk / fire_at / rifle / shot / r2shot steps), `g21_battle` (stand-and-shoot,
superseded), `g21_faces` (the cores against the player), `g21_cycle` / `g21_cyc` (the ramp cycle with searches).

## 31. Recording lane GUIDED-22 (2026-11-16): the ammunition fork-back scouted from g42; no take kept

Scouts only (all from g42's end or states made from it; `scouts.g22_*`); the chain is unchanged (g43 last, 70 / 46).
The lane stopped at the context cap before recording: the whole ammunition line is designed and scouted end to end
except S29 from the new AREA14 arrival (that scout was interrupted). Marks as section 3 (**C** code, **M** measured).

**The refill, read (C).** 00159970's Use goes through 00157CE0: for any type but 0x38 it refuses when D_00810CB4 ==
D_00810C63 x 30 (full: D_00810C63 is the magazine count, 4), else it posts event 0x8000000C, which opens the status
machine 00211970 with D_008106B0 = 5: state 10 asks (p[6] = 1; the swapped edge mask's 0x8000, d-pad Left, moves it to
0 = yes; 0x40, Cross, confirms), state 11 counts up (Triangle / Circle / Cross skip) and sets the magazine D_00810C62 =
30 and the reserve D_00810CB4 = D_00810C63 x 30. A magazine pickup (C64 0x10, 001C40B0 case 0x10) adds a magazine and
30 rounds. **M:** from 80 the refill gives 120 rounds (magazine 30); the flow is Cross until its program takes the press
(the first one or two Crosses play action 0x3A and take nothing), the prompt (ui state 0x0A) about 160 ticks later,
Left, Cross, the count fills at state 0x0C 14 ticks later, Cross closes; about 300 ticks from the take, no hit taken
while the status screen showed (gunner [5] 10 units away).

**AREA18 on re-entry (M).** Gunner [6] stays dead, item 0x28 stays taken; gunner [5] (180 HP) and five bugs (slots 5..9,
15 HP) are live. Shells 0x11 g[4] (+6) lies inside the 001551B0 box slot 22 (433.5, 99.9, 199.8) in the trench, and
recovery A g[2] inside box slot 25 (444.2, 153, 228) on the south deck: `box_take` (the light melee breaks them).

**AREA14 back into the plane (M, `g22_search`, 13 waits).** From g42's end (709.5, 946.5) the two beasts (00141D20, 300
HP; at (722, 991) and (633, 983)) reach the hull's climb point (721.5, 868) in every try: waits 0..150 and 350..600 took
two or more hits (two deaths), **waits 200, 250 and 300 one hit of 25 each (3 of 3)**: AREA18 entry 0 at 45 / 46,
1,593 ticks (G45_WAIT = 200). No hit-free wait was found; luring the beasts was not tried.

**The AREA18 line that works (M, `g22_beats` from the arrival state, one run end to end):**
`_g45_deck` (the slide; no gunner at the foot; G45_HOLD_WAIT 0; g42_climb; at once g42_jump; east to (513, 170); the
refill: reserve 80 -> 120, 1,779 ticks, no hit), `_g45_trench` (g42_drop's line into the trench, the box over g[4]
broken from its east (443.5, 200.5), shells 14 -> 20, west, g42_climb, the bridging crate; 2,030 ticks; one -10 at the
bridging crate), `_g42_exit` (1,860 ticks): **AREA14 entry 1 on the cabin floor (757.7, 705.1, 860.5) at 35 / 46, shells
20, rifle 120, recovery A 2.** [4]'s script does not play again (control at once on the cabin floor), so S29's
`_g44_out` takes its cabin path (G44_CABIN_OUT), which passes the beasts' hull corner again: unscouted.

**Failed orders (M).** Shells first from the hold (the box from its west at (423.5, 200), then recovery A g[2] on the
south deck, `_g45_hold` + `_g45_south`): the 1,241 ticks on the south deck let the bugs gather, and bug [7] at (407, 212)
blocked the run-up of the jump north (the player stopped at z 211.9 and fell into the trench). The first refill helper
(Left / Cross spammed before the prompt) left the player standing at the refill for 1,800 ticks: gunner [5] and the bugs
killed him (45 -> 0).

**Plan for the next lane (in order).**
1. **S29 from the new arrival** (`g22_beats` with `_g44_arrive,_g44_out,_g44_ride` from a state at the end of
   `_g42_exit`): check the cabin path past the beasts; heal with recovery A at the cabin if it hits (the S28 / S29
   floors are 50: at 35 the take needs `heal_a(r, 50)` before the end, or a lower floor for these segments).
2. Optional: recovery A g[2] (box slot 25) by `scouts.g22_g2jump` (written, not run): the climb, g[2] at once, then a
   straight jump north from (452, 222) facing -z (the north deck at x 435..469 is open to the trench) before the bugs
   reach the climb (~220 ticks after it).
3. Record: `g43_area14_area18` (`_g45_plane`), `g44_area18_area14` (`_g45_deck`, `_g45_trench`, `_g42_exit`),
   `g45_area14_area17` (S29). Register the segments (floors), PLAN rows and OBJECTIVES first; then
   `record_guided_run.py fork g42_area18_area14`, record, verify, and delete the old g43 from `_tries/` (checked remover).
4. S30 from the new end: `_g46_skip` (wait for area4 11000011, START, control) and `_g46_ring` (the ring, the two
   ledge climbs, the arc, the ramp to (366.5, 376.5)) are written, not yet run. Then the x5 cycle (section 30 lead 1):
   walk in during his rest to about 26 from him (where section 30's x5 shells landed; the high-core pre-aim at 18
   never converged, probably the pitch), R2 for 25 ticks, aim at a high core record (1, 5 or 4 in g14_hullrecs order),
   fire once the aim settles (during the rest, with ctl+0x52 = 0), flee beyond 94 before he rises (~71 ticks).
   Budget now: shells 20 (x5 175..210 each; six suffice alone) + rifle 120 rounds (at most 600) against 1,000; health
   35..65 + recovery A 2 (+ AREA17's g[5] / g[0] and AREA18's g[2] if taken).

**Tool changes.** segments.py: `g41_go(r, wait, path=None)`; `G45_*`, `A18_BOX_G4` / `A18_BOX_G2`, `rifle_refill`,
`g45_plane`, `g45_hold`, `g45_south`, `g45_north_go`, `g45_north`, `g45_deck`, `g45_trench` (beats `_g45_*`); S30's
`A17_RING` / `A17_CLIMB1` / `A17_CLIMB2` / `A17_ARC` / `A17_RAMP`, `a17_walk`, `g46_skip`, `g46_ring` (beats `_g46_*`,
untested). No segment, PLAN row or OBJECTIVES entry is registered yet. scouts.py: `G22_TO_HULL`, `g22_replane`,
`g22_search`, `g22_beats`, `g22_menu`, `g22_g2jump`.

## 32. Recording lane GUIDED-23 (2026-11-16): the ammunition fork-back kept (g43..g45), Roger

Marks as section 3 (**C** code, **M** measured). The chain forked back to g42 (`fork g42_area18_area14`); the old
g43_area14_area17 (70 / 46, shells 14, rifle 80) was deleted after its replacements were kept and verified.

**Kept takes (all hidden, try 1, replay exact).**
- `g43_area14_area18` (`s28c_area14_area18`, `_g45_plane`, 1,593 ticks): G45_WAIT 200, the hull line, the cabin
  climb, the cargo ramp: AREA18 entry 0 at 45 / 46 (the one beast hit of 25, as section 31 measured).
- `g44_area18_area14` (`s28d_area18_area14`, `_g45_deck`, `_g45_trench`, `_g42_exit`, 5,669 ticks): the refill
  (rifle 80 -> 120), the trench box (shells 14 -> 20), one -10 at the bridging crate: AREA14 entry 1 on the cabin
  floor at 35 / 46. Done check `s28d_done`: Gary's bomb, shells >= 20, reserve >= 120.
- `g45_area14_area17` (`s29b_area14_area17`, `_g44_arrive`, `_g47_cabin`, `_g44_out`, `_g44_ride`, 1,825 ticks):
  AREA17 entry 0 at **35 / 46, shells 20, napalm 4, rifle 120, recovery A 2**, Gary's bomb, tags 9 (1..6, 9, 12, 13).
- Floors of the three new segments are 30 / 100 (orchestrator decision: no recovery item spent in these stretches;
  heal at Roger instead); their guards are `{'rock'}` (S28) and `{'rock', 'melee'}` (S29: no rifle on the beasts).

**S29 from the cabin (M, `scouts.g23_s29search`).** With no wait the beasts are at the hull corner when the player
gets down (hit 25 at (696, 899), then 10 at (535, 1005): dead from 35). A wait of **150 ticks** in the cabin
(`G47_CABIN_WAIT`; the beasts at (718, 967) and (612, 993) after it) gave no hit at all to AREA17. Only waits 0 and
150 were tried (the search stops at the first clean one).

**Recovery A g[2] (M, `scouts.g22_g2jump`, one run): skipped.** The climb, the box, the jump north worked, but the
bugs on the south deck took -5 health and **+20 infection** (46 -> 66) for a +30 item; with the refill and the
trench still ahead among the gathered bugs, the cost outweighs it (orchestrator decision 1). Health comes from
AREA17 instead.

**S30 (1) kept: `g46_area17_ramp`** (`s30a_area17_ramp`: `_g46_skip`, `_g46_ring`, `_g46_heal`; 2,314 ticks, hidden,
try 1, replay exact): the ramp's waiting point (363.6, 224.3, 368.1) at **35 / 46, shells 20, rifle 120, recovery A
1**, Roger 1,000. Fixes found on the way (M):
- **The skip:** START 120 ticks after the load came before the intro (action 0x41 starts about 315 ticks in) and
  was not taken (the full intro played, 3,984 ticks). Now: wait for area4 11000011 and action 0x41, 60 ticks, START:
  control 416 ticks into the take.
- **The ring walk:** `a17_walk` waited out every tick that was not `in_control`, but walking is action 1 / 5, so the
  player crept 1.5 units in 45 ticks. It now waits only on a scene, the status screen or a knockback (0x3E / 0x41).
- **The ring costs two or three missile hits:** 35 -> 15 at the ramp's foot, and one more already in flight hit
  23 ticks later (5). Recovery A (+30) then works on the ramp, but the roof's idle clip is **10**, so every heal
  needs `use_healing(..., clips=A17_CLIPS)` (A17_CLIPS = 0, 10, 20, 75); with clip 0 only the heal never ran and the
  player stood until he died (the first cycle scout).

**The x5 shell, solved (M, `scouts.g21_cycle` with `pre` and `waits`, from g46's end state).** Stand 30 from him
(walked in when he rests after a ranged attack), R2 25 ticks, aim **at hull record 1 from the start** (`pre=1`: the
fire gate measures the error against record 1, not the default target), fire when he comes within 55 at ctl+0x52 =
0. The decision searches record x extra aimed ticks (record 1 first, then three others; extra 0 / 4 / 8 / 12):
**three shells, three x5 (175 each), decisions `1/0`, `1/12`, `1/12`** (at d 45, 50, 50), Roger 1,000 -> 475 in
3,120 ticks, no shell-time damage. Without the extra ticks (record only) 2 of 4 shells were x5 (35 otherwise).
Scout arg: `search:9000:30:55:0.05:1:0.4.8.12`; plan mode takes `i/e` entries (`1/0,1/12,1/12`).

**What kills now: health and the edges.** Health went 35 -> 65 (the cycle's heal at <= 45, the last recovery A)
-> 55 -> 35 between cycles (missiles on the ramp; one 'in' with no shot), and at t 3,597 a knockback threw the player
off the ramp (y -35: death) with Roger at 475. An earlier run without the delay search died at cycle 6 (Roger 580).
Three more x5 shells (525) finish him: about 2,000..3,000 more ticks.

**Plan for the next lane (in order).**
1. **The searched decisions do not transfer to a straight run (M).** From g46's end the plan replayed straight
   (`g21_cyc` arg `P:30:1:1/0,1/12,1/12`: stand 30, pre-aim record 1) fired its first shell at t 688 for **0**
   (the search's was at t 686 for 175) and its second for 35; the player died at t 3,323 with Roger at 965. The
   search's shot follows a checkpoint restore, which shifts the timing by a tick or two. So bake incrementally:
   replay the plan prefix straight, search only the next decision (fork checkpoints), append it, repeat (one scout
   per shell), or make the fire rule closed-loop (fire only when the aim error on record 1 is under tol **and** the
   pose test that made x5 is true, read from memory each tick) instead of a list of indices. Then make the OUT phase safe: the knockback near the
   ramp's edge kills. Leads: a waiting point nearer the ramp's middle line or on the north arc's top (380, 430) (166
   from the centre: far), the dodge step perpendicular to the missile when it is within about 25 (its turn rate is
   0.7 degrees a tick at 2.2 units a tick: a turning circle of about 180), or walking during the whole OUT phase.
2. Health: recovery A g[5] (572.2, 240.4, 258) on the east ring and recovery B g[0] (box, (432.9, 260, 99.3)) on the
   south arc are unwalked; a fork back of g46 could fetch g[5] before the ramp (each ring stretch costs about one
   missile hit per 700 ticks).
3. Bake: a `_g48_fight` beat (timeline.FIGHTS has 'Roger fight' / 'Roger defeated') running `g21_cycle` in plan
   mode with the searched decisions; segment `s30b_area17_roger` (floor about 5: the fight ends when he dies), then
   section 31 step 4's knife, tags 14 / 15, [34], the cable, [38] (verify the knife and the tags before [38]).

## 33. Recording lane GUIDED-24 (2026-11-17): Roger killed, the knife and dog tag 14 (g47)

Marks as section 3 (**C** code, **M** measured). Emulator: the fork's DebugServer 0.4.0 (canonical blocks), so a
checkpoint search transfers to a straight run: the whole fight was searched once and replayed straight with the
same ticks (scouts `g24_f13` searched, `g24_p1` the plan), then the dry take and the take matched it.

**Kept: `g47_area17_roger`** (`s30b_area17_roger`: `_g48_fight`, `_g48_knife`; hidden, try 1): Roger 1,000 -> 0
with **six shells (five x5 for 175, the last 125)** in 2,522 ticks, one missile hit (-10) on the ramp, recovery A
used at the start (35 -> 65); then his death script, **Roger's knife** (C64 0x2C, at (340, 221.5, 269)) and **dog
tag 14** (C64 0x3A, (407, 220.1, 284)). End: **55 / 46, shells 14, napalm 4, rifle 120, no recovery item**,
Gary's bomb, tags 10 (1..6, 9, 12, 13, 14).

**The fight that works (`scouts.g48_fight`, plan G48_PLAN = m1, 1/12, 1/8, 1/16, 1/12, 1/16, 1/12).**
1. OUT once, on the ramp (far), until his first rest after a ranged attack; each missile launch is a searched
   decision `mK` (which ramp / disc point to stand on, judged over the missile's flight).
2. IN: down to the disc's edge (361, 357), R2 25 ticks, pre-aim hull record 1; the shell when he charges in
   (within 55, ctl+0x52 = 0, aim error under 0.12 / 0.24); the decision `1/e` = record 1 after e more aimed ticks
   (e 0..16), searched for x5 with no health lost (held a tick while no x5 and he is beyond 42).
3. **The disc cycle (the key):** after each knockdown do not go far again. Run to the point 78 from the centre on
   the far side from him (round him when he stands in the line), turn to him by the stick (R2 alone turns about
   0.02 a tick), stand until he is up with ctl+0x52 <= 40, R2 and pre-aim: he charges (near: melee only, no
   missiles), and the next shell lands as he crosses 55. Each cycle about 350 ticks, no damage.

**What failed on the way (M; for the captions).**
- Waiting on the north arc's top (y 258, 36 wide, no edge deaths): the walk down to the disc took about 150 ticks
  and he had started the next volley by then; missiles still hit there (-10).
- Dodging along the ramp: the ramp points straight at the centre, so a missile flying at the player passes
  through every point of it: every ramp position took the hit. Side points on the disc beside the ramp's foot
  dodge them, but only when reached before the launch (about 45 ticks of flight).
- Walking straight from the ramp's upper points to the edge left the 8-wide ramp (the moat: death); walks now
  follow the ramp's middle line point by point, with a half stick within 8 of a point (a full stick overshot
  and turned).
- Pre-dodging when a missile attack starts (+5 = 3 / 4) moved the player before the launch, so the missiles then
  targeted the new spot: worse.
- After a reposition the shot never came: the player faced away and R2 turned too slowly (yaw error 1.3..2.9 when
  he arrived within 55; bites / charges landed 25 / 30). Turning by the stick first fixed it (all six shells).

**Post-kill map (M, `scouts.g48_after` and the live grid, unchanged by his death).** Control returns at once,
then his death script holds the player (action 0x41) a few hundred ticks. Pickups left: tag 15 (495, 228.2,
215.6), recovery A g[5] (572.2, 240.4, 258), recovery B's box (432.9, 260, 99.3), a fam-2 record type 0x2E at
(543.1, 246.6, 262). The disc reaches the east ring only by two 3-wide beams (y ~214) across the moat (north one
from (432, 306) to (490, 324), south one from (432, 234) to (490, 218)): too narrow. **The way east is the outer
ring walkway (y 220, 8..12 wide):** up the ramp to the north arc, east along it, drop to the ring at its east end
(about (446, 444)), then south-east along the ring ((470, 420), (494, 396), (508, 378), (518, 360), (515, 335)) onto
the east ring (x 496..536, z 240..340): the harness drop (511.5, 316.5), the Major [34] (534, 220, 293), tag 15 to
the south (the y 226..228 floor at z 205..230), recovery A g[5] on the y-240 platform east of x 574.

**Next (S30 (3)):** from g47's end (399.5, 285): the ring walk above (scout it with `l19`-free walking; the drop
from the arc is 38), tag 15, recovery A g[5], then [34] (Use; C64 0x28 taken, 0x2B given, the harness dropped),
the harness, the cable ride (0016BC40: a floor of attribute 0x20 under a cable of attribute 0x3C: find it in the
grid), [38] -> AREA11 entry 3. Before [38] verify C64 0x2C, 0x3A and 0x3B are held (point of no return).

## 34. Recording lanes GUIDED-25 / -26 (2026-11-17): S30 (3) scouted and written (-25), recorded as g48 (-26)

Marks as section 3 (**C** code, **M** measured). Scouts only (from g47's end and states made from it); the chain is
unchanged (g47 last, 55 / 46). The lane stopped at the context cap before the dry run and the take: segment
`s30c_area17_cable` (beats `_g49_major`, `_g49_booth`, `_g49_items`, `_g49_cable`) is registered with its PLAN row
(`g48_area17_cable`) and OBJECTIVES; every beat was scouted, and a straight scout of the whole segment was run
(result below).

**The outer ring is not a way east (M + the live grid).** The y-220 strip round the north-east (x 440..530, z
340..460) lies **outside** the roof's boundary wall: a closed ring of attribute-0x51 walls (y 220..309, radius about
200 round the centre) separates the arcs and the disc from it. Section 33's "drop from the arc onto the ring" is
blocked by that wall, and the arc's east edge also has an 8-high parapet. The six 3-wide beams (top 213.5) are
radial spokes; the two east ones end under 0x50 railings at the platform's edge. A scout walking the arc east also
met crate slot 24 at (395.7, 433.1): the arc line now passes south of it (`A17_ARC_EAST`, kept for reference).

**The way east is the Major's bridge (C, M).** [33] 0x8245A0 waits for flag 0x2D, then for the player inside its
polygon 0x827530 (the disc's east panel, x 410..436, z 235..305, the y-221 floor). Entering it sets D_00810786 = 1,
and [34] plays script 0x8275E0 (about 1,950 ticks, no input needed; D_00810786 and D_00810806 end at 0xFF). That
scene brings the bridge [37] 0x826170 (flag 0x2E) from the disc's east edge to the east platform along z 270 (walked
at y 219.4). [34]'s polygon 0x8283A0 is the platform (x 496..532, z 239..310). Entering it starts script 0x827A40,
whose dialogue waits for Cross. Gary's bomb (C64 0x28) is taken and D_00810807 = 1, with the player left at
(516, 220, 292).

**The console [36] (C, M).** 00183EF0 tests kind 4 with the parameters at 0x828E30 (10, 20, pi/2): within 10 of
[36] (542.9, 245.6, 277.5), |dy| <= 20, the player facing -x. [36] stands on a desk inside a booth (x 537..575,
z 255.8..304, floor 240, ceiling 269). The booth opens only to the east (x 575, z 267.4..304), and the way in is the
slope at x 536..557 (222 -> 240), then the y-240 strip to x 585. Recovery A g[5] (572.2, 240.4, 258) is inside the
booth too. The Use works from (551.2, 279.0) facing -x. At (550.5, 278.9) the approach was blocked and five
presses were refused. The scene (about 4,800 ticks, Cross every 40) gives the program disk C64 0x2B (an item page,
closed with **one** Triangle: a second Triangle opened the status screen and stalled the next walk) and drops the
harness C64 0x18 at (511.5, 220.3, 316.5).

**The cable (C, M).** 0015D4C0 case 0x20: on the action press, standing on attribute 0x20 with the harness held,
a ray 40 up must hit attribute 0x3C. The pad is (504.5..520.5, y 229.5, z 196.8..210.5), beside tag 15. The cable
polygon (y 254.2) covers x 501..517, z 202.4..206.6, and the stand point is (510, 204.5). In AREA17, 0016BC40's
state 0 sets D_00810835 at once (state 0x63). [38] then plays script 0x8284F0 (Cross advances it) and requests
**AREA11 entry 3**, measured at about (466, 270, 371). **This press is the point of no return**: `_g49_cable`
checks C64 0x2C, 0x3A, 0x3B and 0x18 before it.

**Measured line (scouts, 55 / 46 throughout, no enemies on the roof after Roger):** `_g49_major` about 10,900
ticks (both scenes), `_g49_booth` about 6,200, `_g49_items` about 1,800 (the harness, then dog tag 15 from
(501.5, 215.6) facing -x: tags 11), the cable scene to AREA11 about 8,400.

**The straight scout of the whole segment (M, `g25_straight`, from g47's end, no checkpoints):** all four beats passed: 10,935 + 6,256 + 1,469 + 8,170 = 26,830 ticks, **AREA11 entry 3 in control at (460, 269.6, 424) at 55 / 46**. Recovery A 1, the knife, tags 11 (1..6, 9, 12..15), the disk C64 0x2B and the harness C64 0x18 were held, Gary's bomb was given, shells 14, napalm 4, rifle 120. No hit was taken.

**Result (GUIDED-26, 2026-11-17): kept as `g48_area17_cable`.** Dry run and take both passed first try: 26,830 ticks
(the scout's count), verify **exact** at vsync 26830 (canonical blocks, shift -1, 201 s); chain now 47 takes. It ends in
control on AREA11 entry 3 (460, 269.65, 424) at **55 / 46**, charge 48; shells 14, napalm 4, grenades 0, missiles 0
(the rifle's 120 is from the scouts, not re-read); Roger's knife held; **tags 11** (1..6, 9, 12..15); the program disk
C64 0x2B, the pulley harness C64 0x18 and recovery A taken (the pickups, the booth and the cable at 3:13, 4:44, 4:57,
5:08, 5:31 of the take). `timeline.SCENES` labels its five scenes (the 12-second rule found five): the Major's bridge,
the Major takes Gary's bomb, the console (the disk and the harness), the cable (the harness hooks on, 19.5 s) and the
cable ride. Next: S31 from AREA11 entry 3 (tags 7, 10 and 11 on the way back, tag 8 before AREA20 [32]).

**Tool changes.** segments.py: `A17_TO_PANEL`, `A17_BRIDGE`, `A17_TO_BOOTH`, `A17_RECA`, `A17_CONSOLE`,
`A17_FROM_BOOTH`, `A17_HARNESS`, `A17_TO_TAG15`, `A17_TAG15`, `A17_CABLE`, `a17_line` (half stick within 8, scene
ticks not counted, `scene_stop`), `a17_scene` (Cross on a held scene, one Triangle per item page), `a17_scene_to`,
`g49_major` / `g49_booth` / `g49_items` / `g49_cable`, `S30C`, the segment and the PLAN row. scouts.py:
`g49_flags`, `g49_east`, `g49_wait_free`, `g49_major`, `g49_press`, `g49_peek`, `g49_usetest`, `g49_dbg`.

## 35. Lane GUIDED-27 (2026-11-17): S31 (1) and (2) scouted and registered (s31a, s31b); no take kept

Marks as section 3 (**C** code, **M** measured). Scouts only, hidden, from g48's end and states made from it; the chain is
unchanged (g48 last, 55 / 46). Two segments are registered with PLAN rows, OBJECTIVES and a SCENES label, each passed
a straight scout from the previous one's end (no checkpoints). A cheaper lane records them.

**AREA11 on the return (M, the live grid at g48).** Entry 3 (460, 269.65, 424) stands on the east 270 plateau's
north part. A pipe crosses the plateau diagonally from (448, 344) to (488, 376). It is a 10-high box (attributes
0x4 / 0x46, top 279.9) that cuts the north part off from the south part. Pickups present: recovery A (0x1E) at
(467.3, 184.8, 227.4) on the crevice floor (not taken: no way back up was looked for), magazines at (311.6, 249.8,
328.7) (off the line). The security gun 0x825940 at (387, 231.8, 290.3) is awake (lifecycle 4, flag 0x30 already
0xFF at the arrival) but it never fired at this line. Roger is gone.

**What works (M).**
- The pipe: a Cross ledge climb facing -z from (477, 380) (a running Cross at the pipe also started action 8);
  from (459, 366) facing it diagonally nothing started, and a 30-tick push did not move the player.
- First-level line from there (route_capture beats 11..15): the east pipe end climbed from (470, 292) facing -z;
  the crevice jump (Cross at z <= 249.5) lands at (476.5, 269.8, 183.8).
- The east tower: route_capture's `goto(445, 178)` from the landing reaches about (445.6, 179.6), and the Cross
  facing -x climbs onto the top (437.7, 289.75, 179.8). The climbable part is the 3-wide post (x 436.5..439.5,
  z 175.3..178.3); the rest of the face is attribute 0x50. A walk down the face's east side stopped at
  x 444.98 and Cross did nothing (three tries). Walking first to (476, 188) from the landing was blocked.
- The tower jump (Cross at x <= 411.5) lands at (330, 289.75, 186). A scene of about 1,000 ticks follows
  (not identified: flag 0x30 was already 0xFF before it). `timeline.SCENES` calls it "The tower jump: east
  tower to the west tower" (the recorded timeline puts it 15.5 s long at tick 1,707, inside `_g50_tower`).
- The exit fan (0x827630, the unit with +0x2E = 1, found live): its cycle is phase 4 (fast) -> 1 (a 60-tick
  countdown) -> 2 -> 3 (30) -> 4. A walk under it in phase 4 is blown back (action 0x3E, -5 health). A walk
  started from (329.5, 172) at phase 1 with the wait >= 55 passes z 156 in about 16 ticks. Roger's departure is
  done, so the box requests 001B0C60(1, 1, 4): **AREA01 sub 1 entry 4 (0, 0, -542.5)**.
- Tool pitfall: at 55 health the standing clip is 20, so `rc.settle` / `rc.face` / `rc.climb` (which wait for
  clip 0) time out. The new `segments.face_c` / `climb_c` / `walk_c` / `run_jump` accept clip 20.
  `rc.in_control` is false while walking (action 1), so a walk loop must not stop on it.

**AREA01 sub 1 on the return (M).** It now holds four gunners 0x147390 (250 HP; at (4.9, -776.4), (55.9, -589.7),
(4.4, -57.5, -1156.5), (-25.9, -638)), two flyers 0x1383C0 (one hovering over entry 4 at y 53, one over the bridge
at (34, 51, -333)), pods and generators. The line north from entry 4 along x 0 (g34_bridge reversed) took no hit
in three runs. The walk toward (30, -262) is blocked at (25.6, -263) (crates 0x156620 at (15, -270) / (33.8,
-293.9)); the line goes (10, -250), (20, -225). Entry 3's room (x -28..48, z -200..-250) has two doors: the north
one (-20.5, -192.5) is AREA02 sub 2's door [22] place, and **the east one (50, 0, -220.5), Use facing +x from
(44, -220.5), leads to AREA02 sub 1, the supply room**, arriving at (78.1, 0, -225).

**The supply room (M, live).** Bed [0] 00159620 (75, 0, -188.2), recharger 00159210 (80.1, 8.2, -244), the
refill 00159970 (57.5, 15, -292.6), a save terminal (116.2, 8, -184). Door [9] (109, 0, -252.2), Use facing -z
from (109, -246), is a room move to sub 1 entry 3 (104, 0, -272.1): a store south of the wall. **The vaccine
C64 0x20 g[1] is there at (88.4, 9.7, -269.9)**, on a box beside a shelf (x 82..86, height 17). A Use from
(93.8, -270.1) facing -x was refused ("Use not taken"); that is the open item (try other stand points, or the
far side). `segments.g51_bed` is the draft: door [9], the vaccine, door [9] back, then the bed
(route_capture a02_s0_mts_bed's stand point (75, -195) facing +z, the HEALING prompt, Yes).

**Registered segments and their straight scouts (M).**

| Segment (take) | Beats | Straight scout | End |
|---|---|---|---|
| `s31a_area11_area01` (`g49_area11_area01`) | `_g50_plateau` 1,019, `_g50_tower` 1,669, `_a11_fan_exit` 2,493 | 5,181 ticks, no hit | AREA01 sub 1 entry 4 (0, 0, -542.5) in control, 55 / 46, charge 48 |
| `s31b_area01_area02` (`g50_area01_area02`) | `_g51_bridge` 1,237 | from s31a's scouted end, no hit | AREA02 sub 1 (78.1, 0, -225) in control, 55 / 46 |

Items, ammunition and tags are unchanged by both: recovery A 1, the knife, the disk 0x2B, the harness 0x18, shells
14, napalm 4, magazines 4, tags 11 (1..6, 9, 12..15).

**Recorded (GUIDED-28, 2026-11-17).** Both takes were dry-run first (one try each), then kept on try 1, hidden, with
no hit; the chain is now g01..g26, g28..g50 (49 takes, 2:19:07 of chapters).
- `g49_area11_area01`: 5,181 ticks (1:26), verify exact (canonical blocks, shift -1; one first replay of the take
  differed by a pad row at vsync 38 and the second replay was exact). End: AREA01 sub 1 entry 4 (0, 0, -542.5), 55 / 46,
  charge 48, tags 11, shells 14, napalm 4. Timeline: location Rear of Compound at 0:00, scene "The tower jump: east
  tower to the west tower" (15.5 s, tick 1,707), location Section B and scene "The exit fan: back into tunnel B"
  (27.5 s, tick 3,492). `timeline.SCENES` labels both (the provisional "west tower top" was the tower jump's scene).
- `g50_area01_area02`: 1,237 ticks (0:20), verify exact (canonical blocks, shift -1). End: AREA02 sub 1, the supply
  room, (78.1, 0, -225) in control, 55 / 46, charge 48, tags 11, shells 14, napalm 4. Timeline: location Section B,
  then Section C, supply room at 0:18; no scene reaches 12 s.

**Infection and health plan (S31 onward).** 55 / 46 with one recovery A and no vaccine or booster. The supply
room's vaccine plus its bed gives 100 / 0 before AREA02 sub 0 / AREA04 (then the 0x147390 "Gunners" of storage).
After that the next beds are AREA15 sub 0 [16] (S31's end, with AREA15 s0 g[4]'s vaccine if not taken) and
AREA16. Booster B in AREA15 s1 g[2] (if still there) is the reserve. Keep the recovery A for AREA03's leapers.

**Next (S31 (3)):** solve the vaccine's Use (`_g51_bed`), then the bed; from the supply room door [9]'s other
exits to AREA02 sub 0 -> door [25] (D_00810843 bit 3) -> AREA04 entry 0, sub 1 -> the upper level (as g20, S20)
-> door [44] -> AREA03 sub 1: **tag 7** (452.2, 25.2, 718.2), sub 2's entry 0: **tag 10** (763.3, 25.1, 629.9) if
the route passes it, AREA03 -> AREA19 s0: **tag 11** (1071.1, 190.2, 990.8, the east y-190 platform), then AREA15
(Cindy takes the disk). Tag 8 (AREA20 g[6]) must be held before AREA20 [32] (a beat checks C64 0x34).

**Tool changes.** segments.py: `face_c`, `climb_c` (push), `run_jump` (a landing scene waited out), `walk_c`,
`door_c` (room moves too), `a11_fan`, `a11_fan_exit`, `g50_plateau`, `g50_tower`, `g51_bridge`, `g51_bed` (draft),
`S31A`, `S31B`, the segments and PLAN rows. scouts.py: `g50_walk` (a token plan: walk, climb, jump, goto, door,
item, beat), `g50_fan` (the fan pair's phase log). timeline.py: one SCENES label.


## 36. Lane GUIDED-29 (2026-11-17): S31 (3) and (4) scouted and registered (s31c, s31d); no take kept

Marks as section 3 (**C** code, **M** measured). Scouts only, hidden, from g50's end and states made from it; the chain is
unchanged (g50 last, 55 / 46). Each segment passed a straight scout from the previous one's straight-scout end (no
checkpoints). A cheaper lane records them.

**The vaccine (C, M).** The store's two records are 0015AFA0 pickups with +8 = 3, so 00183EF0 tests archetype 3: XZ
within tuning[0] = 10 of the record; dy = player minus record; a record above the player passes while |dy| <= 17 +
tuning[1] (3.5), so the vaccine on its box (y 9.7) is taken from the floor; within 7 units the bearing is not tested;
kind 7 adds the eye ray from y+16, which must not meet a 0x2800 face. 0015AE20 then picks the reach animation by the
record's height against the player's (here the middle one, 0x41). From (93.8, -270.1) facing -x one Cross took it at
once (+0xB = 4, action 0x41). GUIDED-27's refusal was the tool's: `take_item` uses `rc.face` / `rc.settle`, which wait
for idle clip 0, and at 55 health the player stands in clip 20. The beat now walks with `walk_c`, faces with `face_c`
and presses with `take_here`. Notes:
- The box stops the walk at x 93.66, so the stand point is x 93.8, not 93.0.
- The store's second record (88.3, 9.5, -272.6; +3 = 2, lying flat) started a take (action 0x41) but changed nothing
  in C64 0x00..0x5F in 300 ticks: not an inventory item (probably a document). Left alone.
- Door [9] back works from the store side at (105, -259) facing +z. Its kind-5 test centre is the door minus 5 along
  its yaw, (104, -252.2), radius 10; from the -z side the facing test is the player's yaw against the door's (0).
- The bed's foot stops the walk at about (75.8, -198.9); a half-stick push toward (75, -195), then face +z, Use, the
  HEALING prompt, Left, Cross: 100 / 0 (the vaccine spent).
- The refill and the recharger are not needed: rifle magazine 30, reserve 120 (4 magazines, full); charge 48 (the
  24-gauge maximum). No save was made (section 3.5 saves before S20, S26, S30 and S35 only).

**AREA02 on the return (M).** The supply room's duct (a02_00_duct) still leads to the south tunnel (AREA02 entry 5).
The car ran in g05, so the line goes north through the junction (no switch), east along the rails, over the stopped
car (a02_03_over_wreck) and along the east platform to door [25]. Door [25] is still unlocked from g05's panel and
leads to AREA04 entry 0 (sub 1). A gunner 0x147390 stands near the car: in scouts its shots cost -15 at (193, 0, 5)
during the climb, once or twice (85 or 70 at the arrival). Bugs by the door were cleared by the monitor's melee
(`clear_bugs`) before each press.

**AREA04 sub 1 from entry 0 (M).** B1's state holds from g20: the lift [36] is up (D_00810834 = 1) and the platform
[68] is up (flag 0x65), so the consoles are skipped. Live at entry 0: a gunner (250 HP) at (393, 358) by the entry,
gunner [10] at (427, 12, 192) east of the lift, the hall's leaper (100 HP), two pods ((368, 284), (338, 317)), hive
mounds on the east upper level. The line: west round the tower (A04_HALL_WEST's points) to the lift's south face,
then S20's climbs and walks.
- From the 70-health arrival, gunner [10] shot the player at the lift's foot every 120 to 165 ticks (-15) and the
  leaper spat -15 from 18 units, each hit cancelling the climb. That run reached AREA03 at 55 / 20 with the
  recovery A used.
- Two variants made it worse and were dropped. Climbing the lift's west face ended in death (the leaper bit -25 at
  6 units). Meeting the leaper at (390, 250) with the shotgun also ended in death: 4 shells, one hit of 42, and the
  spits kept landing.
- From the straight S31C end (85 / 0) the same line took **no hit** (2,897 ticks).
- The shotgun is a poor answer to this leaper. It spits from about 18 units, and only the first shell of four hit.

**Registered segments and their straight scouts (M).**

| Segment (take) | Beats | Straight scout | End |
|---|---|---|---|
| `s31c_area02_area04` (`g51_area02_area04`) | `_g51_bed`, `_g52_duct`, `_g52_wreck`, `_g52_door25` | 6,113 ticks from g50's end, one gunner hit (-15) at the car | AREA04 entry 0 (440, 14.9, 356.9) in control, 85 / 0, charge 48 |
| `s31d_area04_area03` (`g52_area04_area03`) | `_g53_hall`, `_b1_crate39`, `_b1_boxes`, `_b1_jump`, `_b1_door44` | 2,897 ticks from s31c's straight-scout end, no hit | AREA03 sub 1 entry 0 (257, 55, 636.5) in control, 85 / 0 |

Items after both: the vaccine taken and spent at the bed, recovery A 1 (not used), the knife, the disk 0x2B, the
harness 0x18; shells 14, napalm 4, rifle 30 + 120; tags 11 (1..6, 9, 12..15).

**GUIDED-30 results (2026-11-17): both kept, exact.** Each: dry run, then the take (try 1 kept), then verify
(`exact: true`, `blocks: canonical`, shift -1).
- `g51_area02_area04` (`s31c_area02_area04`): 6,113 ticks; replay exact at vsync 6113. End: AREA04 entry 0 (area 040100)
  in control, 85 / 0, charge 48, tags 11, shells 14, napalm 4. One hit taken (-15, the gunner at the car). No scene of
  12 s or more, so no `SCENES` label.
- `g52_area04_area03` (`s31d_area04_area03`): 2,897 ticks; replay exact at vsync 2897. End: AREA03 sub 1 entry 0 (area
  030100) in control, 85 / 0, charge 48, tags 11. No hit. No scene of 12 s or more, so no label. The chain holds g01..g26
  and g28..g52.

**Tool changes.** segments.py: `A02_VACCINE` (93.8, -270.1), `g51_bed` (rewritten: `walk_c` / `face_c` / `take_here`,
door [9] back by its own press, the bed's half-stick push), `g52_duct`, `g52_wreck`, `g52_door25`,
`A02_TUNNEL_NORTH`, `A02_TO_DOOR25`, `g53_hall`, `A04_ENTRY0_TO_LIFT`, `heal_a(..., clips)` (accepts the hurt idle
clips 10 / 20; the default is unchanged), `S31C`, `S31D`, the segments, PLAN rows and OBJECTIVES. scouts.py:
`g52_recs` (active-list records near a point: the use-test fields), `g52_vacc`, `g52_a04`, `g53_watch` (creatures
within 70 every 5 ticks), `g53_pickups`.

**S31 (5), not solved: dog tag 7 (scouts from s31d's straight-scout end, AREA03 sub 1 entry 0 at 85 / 0).** The
beats `_a03e_passage`, `_g54_duct` (new), `_a03e_door26`, `_a03e_tag7` (S21's draft, now with a box broken) were
scouted in one run each. The live grid (scouts.g18_grid) and the pool show this:
- **`_a03e_passage`** still meets the passage's leaper from the slope's top. One shell hit (42), and its bite cost
  -20 / +20 at (375, 55, 690). Arrival in the corridor at about 65 / 20, shells 13.
- **`_g54_duct` works** (C: the duct's map from a03e_tag13). Enter the mouth facing +x, crawl east to x 556.9, turn
  south, and the hatch drops into door [26]'s room. Tag 13 was taken in g21, so the z-840 branch is skipped.
  `_a03e_door26` works as in S21.
- **The lane to tag 7's room.** The room (x 442..493, z 703..718, y 25) opens only by the lane x 484..495 from the band
  (z 658..676); the y-45 block (x 442..478, z 682..697) stands west of the lane. A live box 0x1551B0 at (486.5, 25,
  687) closes the lane. It stopped the walk at (490.1, 675.5), and the light melee from (489, 677) facing +z breaks
  it (`scouts.break_box`, now in `_a03e_tag7`). A second box stands at (475.1, 662.7) in the band.
- **The band's leapers.** Two leapers 0x13D2D0 (100 HP each) wake there. One was asleep at (484.5, 665.8), 11 units
  from the lane, during the first scout.
- **The second scout took dog tag 7 (tags 12) and then died on the way back** at (487, 655). The bites cost -25 /
  +20, -20 / +20 and -20 / +20 at 6 to 9 units. Three shells killed one leaper (slot 12: 42 + 42 + 16); the other
  (slot 9) was untouched when the player died, at infection 60 with shells 9. The recovery A was not used (heal_a's
  threshold was 50 and the bites came faster than the walk's checks).

**Next (S31 (5)).** Make `_a03e_tag7` survivable before registering it:
1. Kill the band's leapers from the corridor before entering the band (the shotgun from 15 to 18 units; three
   shells killed one).
2. Use the recovery A once health is at or under 50, before the box.
3. Do not walk back the band's west part: from the lane go straight south-east to (497, 652).
4. Plan the shells: 14 at s31d's end. The passage costs one, the two leapers about six.

Then `_a03e_door25` (S21) to sub 0, and tag 10 (AREA03 sub 2 g[0], (763.3, 25.1, 629.9)). Section 14 calls its room
walled off from sub 2's entry, so read AREA03's door table for the sub-2 entry that opens it before scouting. Then
`_a03f_sub0`, `_a03f_lift` to AREA19 entry 0, tag 11 on sub 0's east y-190 platform, then AREA15 (Cindy takes the
disk, the bed [16]).


## 37. Lane GUIDED-31 (2026-11-17): S32 (1)..(3) scouted and registered (s32a, s32b, s32c): dog tags 7 and 10, AREA19; no take kept

Marks as section 3 (**C** code, **M** measured). Scouts only, hidden, from g52's end and states made from it; the chain is
unchanged (g52 last, 85 / 0). Each segment passed a straight scout (`scouts.g17_run`, the segment's own guard
`rock, heal`, no checkpoints) from the previous one's straight-scout end. A cheaper lane records them.

**The leapers (C).** Read in the decomp C before scouting:
- 001418F0 wakes a leaper on a hit, or on 90 frames of sight (180 within 45 degrees of its facing, 80 elsewhere,
  |dy| <= 18, a clear ray). The port's SIXTEENTH_LEVEL_ROUTE 2.1 has the same rule.
- 00141A30 is the hit handler (the leaper's, despite its file comment). A hit is ignored while st+0x88 or st+0x89 is
  set. Damage adds up while hits come within 25 frames (st+0x8A). An awake leaper (e[4] = 1) is stunned (e[4] = 2)
  when the sum reaches 25 or the hit carries 0x8000; st+0x88 then stays set, so hits during the stun are lost.
- 00140760 is the stun's state 0. When the stun animation ends it returns to e[4] = 1 with e[5] = 8, the leap, and
  clears st+0x88.
- What this means: one shell (42) stuns and is followed by a leap. The rifle (5 a round, one round per 6 ticks) stuns
  only every fifth hit and loses the rounds in between, so it is no answer. A sleeping leaper (e[4] = 0) is not
  stunned, but the hit wakes it (st+0x70 = 0xF0).

**S32 (1): dog tag 7 (M).**
- `_a03e_passage` still costs one spit (+20 infection) and one bite (-20) from the deck's leaper (slot 10, left at
  58 HP). The arrival in door [26]'s corridor is at 65 / 20 with shells 13.
- **`_g55_leapers` (new).** The corridor's leaper sleeps at (521.8, 641.4). The beat walks at it until 16 units away
  (it has not had 90 frames of sight yet), holds the R1 stance for 30 ticks, then fires Square whenever it is inside
  19. Three hits (42, 42, 16) killed it at 11.8 units with no hit taken; each stun's leap fell short.
- The block's leaper had already woken during the passage. It calmed (timer 0) at about (432.6, 25, 647). From
  (505, 650) facing -1.6 it saw the player, came, and was shot from 20.5, then 16.8: three hits, no hit taken.
  Shells 13 -> 7 for both. `leaper_fight` fires at most every 32 ticks; a Square pressed during the pump is not
  taken. Slots are found live (`live_leaper`).
- `_a03e_tag7` (rewritten, not in any kept take) runs from (498, 650): the lane (490, 656) -> (489, 675), heal at 50
  (not needed at 65), the box broken from (489, 677), the tag taken facing +z from (452.2, 713.5), then straight
  back to (497, 652). Tags 12, no hit.
- `_g56_slider29` (new): the corridor east along z 647.5. The two curtains are found live (001C1030 nearest x 639.6
  and x 677) and each is cut by one melee. Then the east room and the slider [29] facing +x from (749, 672): sub 2
  entry 0 (770, 25, 672). The striker 0x1C06E0 at (749.9, 643.8) and the east room's leaper did not act.

**S32 (2): dog tag 10 (M; C: the port EMCL of AREA03 sub 2).** Sub 2 has no other entry: the door table lists the
slider [5] (back to sub 1 entry 6) and the lift [7] (AREA08). The "walled off" of sections 13 and 36 was wrong. The walls at z
651.5 / 662.5 are one block (x 757.5..790.5, attribute 3) and the bar 28 stands at x 780.5..783.5, z 661..687, so
the walk goes round the bar's north end and the block's east end: (776, 680), (778, 693), (790, 692), (800, 670),
(800, 640), (770, 634.5). The tag is taken facing -z from (764, 634.5); a 0x51 wall stands at z 627.2 just south of
it. Then the same way back and the slider [5] facing -x from (764.5, 672): sub 1 entry 6 (732.9, 25, 672). Tags 13.
- On the reload, sub 1 holds two leapers: the deck's (back at 100 HP) and the east room's at (724.9, 697.6), 27
  units from entry 6. The corridor's and the block's leapers stay dead; the curtains are back.
- `_g57_west`: the curtains are cut from the east, then the corridor west to (497, 652). `_g57_door25` is
  `a03e_door25` from (474, 640) on (its walk points are now a parameter, defaulting to S21's). One pod strike
  (-5) at (468, 637), as S21. Arrival at sub 0 entry 0 (432, 25, 569.4), 60 / 20.

**S32 (3): Section D and the lift (M).**
- All five sub-0 leapers wake on S21's line (slots 9 and 10 at the entry; 7 and 8 at the beam's west end; 6 at
  the ramp's foot). Leapers 6, 7 and 8 follow about 25 to 35 units behind to the lift. 9 and 10 lose the player at
  the stair's foot.
- **Failed:** `a03f_lift`'s walk into the car zig-zagged for up to 280 ticks at the doorway (its lw_walk sidesteps).
  In two straight scouts a leaper grabbed and bit (-25 each); one ended in death. A direct walk to [10]'s use point
  stuck on the car wall at (542.8, 410.6) and died.
- **The car (C, EMCL).** Its south-west wall runs along x + z = 962. The doorway is the gap between the posts at
  about (542, 420.5) and (545, 417).
- **`_g58_lift` (new).** It presses [12] only if D_00275CA0 is set (it was clear, so the doors were open). Then,
  calm, it walks (539.5, 415.5) -> (543.5, 419) -> (548, 422.5) -> (552.5, 417.5) with `a19d_go_rock`, faces -2.356
  and presses Cross until the ride starts. The ride started about 180 ticks after the walk's end, with no hit.
  `a03f_top` (a03f_lift's tail, split out unchanged) then heals at 50 with the hurt clips, walks the tunnel and
  takes the slider [15].
- `_g58_sub0` is `a03f_sub0(tag6=False)`: tag 6 has been held since g21. One pod strike (-5) at (257, 0, 480).

**Registered segments and their straight scouts (M).**

| Segment (take) | Beats | Straight scout | End |
|---|---|---|---|
| `s32a_area03_tag7` (`g53_area03_tag7`) | `_a03e_passage`, `_g54_duct`, `_a03e_door26`, `_g55_leapers`, `_a03e_tag7`, `_g56_slider29` | 5,360 ticks from g52's end; the passage's spit and bite only | AREA03 sub 2 entry 0 (770, 25, 672) in control, 65 / 20, tags 12, shells 7 |
| `s32b_area03_tag10` (`g54_area03_tag10`) | `_g56_tag10`, `_g57_west`, `_g57_door25` | 3,322 ticks from s32a's straight-scout end; one pod strike | AREA03 sub 0 entry 0 (432, 25, 569.4) in control, 60 / 20, tags 13, shells 7 |
| `s32c_area03_area19` (`g55_area03_area19`) | `_g58_sub0`, `_g58_lift` | 2,642 ticks from s32b's straight-scout end; one pod strike | AREA19 entry 0 (1022, 265, 1103.2) in control, 55 / 20, tags 13, shells 7 |

After all three: tags 13 (1..7, 9, 10, 12..15); still to get 11 and 8. Recovery A 1 (not used), the knife, disk
0x2B, harness 0x18; shells 7, napalm 4, rifle 30 + 120; charge 48.

**Recorded (GUIDED-32, 2026-11-17).** All three kept on try 1, each verify `exact: true`, `blocks: canonical`:
- `g53_area03_tag7`: 5,360 ticks; AREA03 sub 2 entry 0 at (770, 25, 672); 65 / 20, charge 48; hits: the passage's spit and bite (85 to 65); tags 12 (dog tag 7 taken); shells 7, napalm 4.
- `g54_area03_tag10`: 3,322 ticks; AREA03 sub 0 entry 0 at (432, 25, 569.4); 60 / 20; one pod strike (65 to 60); tags 13 (dog tag 10); shells 7.
- `g55_area03_area19`: 2,642 ticks; AREA19 entry 0 at (1022, 265, 1103.2); 55 / 20; one pod strike (60 to 55); tags 13; shells 7. The leapers at the lift doorway did not stop it.
No take has a scene of 12 s or more, so no `SCENES` label was added; the provisional `('g55_area03_area19', 0)` label was dropped and g55's timeline backfilled with `--force`. Chain: 54 takes; chapters 139 over 2:24:47. Next: dog tag 11, AREA15, tag 8.

**Mismatch noted.** A scout started from a state saved at the end of `_g58_sub0` (`t19d`) boarded the lift with no
trouble. The straight run from s32b's end, with the same beats, met the leapers at the doorway. A state saved by a
scout (`to_vsync`, then `state_save`) does not continue exactly like the straight run. Register only from straight
scouts, as the rule already says. (Explained and fixed in section 38: `--save` is a take boundary; use
`--save-exact` inside a segment.)

**Timeline.** `timeline.FIGHTS['_g55_leapers']`, OBJECTIVES for the eight new beats, (the provisional lift-ride `SCENES` label was dropped at recording: no scene of 12 s or more).

**Tool changes.**
- segments.py:
  - new beats: `leaper_fight`, `live_leaper`, `g55_leapers`, `curtain_cut`, `g56_slider29`, `A03_SUB2_SOUTH`,
    `g56_tag10`, `g57_west`, `g58_lift`;
  - `a03e_tag7` rewritten;
  - changed without changing S21: `a03e_door25(pts)`, `a03f_sub0(tag6)`, and `a03f_lift` split into
    `a03f_lift` + `a03f_top(clips)`;
  - `sub_done`, `S32A`..`S32C`, the segments, PLAN rows and OBJECTIVES.
- scouts.py: `t7_leapers` and `t7_hunt` (`H:` hunt, `A:` ambush, `W:` a leaper and door log on every step).

**Next (S33).**
- Record g53..g55 (dry run first, one try each).
- Tag 11 (AREA19 s0 g[10], (1071.1, 190.2, 990.8)). Section 19 found the y-190 walkway closed (attribute-0 walls
  at x 970 and z 1020, y 130..250) and reached it only from AREA13's hatch [63]. Read that before scouting from
  AREA19 entry 0.
- Then AREA15 (Cindy takes the disk; the bed [16] cures the 20 infection).
- Tag 8 (AREA20 g[6]) before AREA20 [32].
- With 7 shells left, the next leaper fights need the hunt-while-asleep method (`leaper_fight`): three shells each.

## 38. Lane GUIDED-33 (2026-11-17): the scout-state determinism check; S33 (1)..(3) registered (s33a..s33c): Cindy takes the disk, back to AREA01; no take kept

Marks as section 3 (**C** code, **M** measured).

**Why a scout state did not continue like the straight run (M).** One case from g55's end (AREA19 entry 0):
P1 = 60 ticks of the stick held forward, P2 = 45 ticks of the stick half right, then 45 neutral (`scouts.det_check`).
- Straight (P1 then P2) against P1, `scout --save`, then P2 from that state: the main-loop counter and the absolute
  `ee_cycle` agree on all 90 ticks of P2, but the position differs from P2's tick 2 on (x 1022.146 against 1022.0):
  P2's first stick change reached the game one vsync later.
- P1, then exactly what `--save` does before saving (`set_pad(0)`, held back, and `to_vsync`), then P2 in the same
  session, without any save: equal to the restored run on every tick. So the save and the restore are exact (no fork
  bug), and the difference is the save procedure: the run to the next vsync uses up the vsync at which the next
  beat's first pad would have reached the controller.
- Verdict (a): our scouts saved a take boundary, not a beat boundary. The threat monitor's Python state (its tick,
  cooldowns, `near`) was not carried either, which can change a guarded beat on its own (b, ours too).

**Fix (tools).** `record_guided_run.py scout --save-exact` saves at the tick stop (no run to the vsync) and writes
`end.carry.pkl` beside `end.p2s` (the pad hold and the monitor's state); a scout started from such a state re-sends
the hold with its first step and restores the monitor. P1 `--save-exact`, then P2 from it, equals the straight run
on every tick (counter, `ee_cycle`, position). `--save` is unchanged: it is the take boundary, right for a segment's
end and for straight scouts, since a take ends the same way.

**Dog tag 11: deferred to S34 (C: EMCL and WORLD_GRAPH; M: the live pool).** The tag (AREA19 s0 g[10], live slot 7,
type 0x37, (1071.1, 190.2, 990.8)) lies on a y-190 floor walled in under the y-220 walkway; the catwalk from entry 0
(x 1012..1020) has walls on both sides (section 19). The entry-10 rooms connect only to entry 10's ladder (AREA13 e7,
the hatch [63]) and, by [7]'s room and door [27], to the ladder at z 859.5, whose top lands west of [34]'s key-8 cell
(enabled at load once flag 0x46 is set): a dead end. So the only way in and out is AREA13: the lift [57] from AREA04's
east balcony, the south roof (a13d: a stair, ladders, a running jump), door [20], the hatch [63], the platform's bugs
(six 0x12A5D0 live in sub 0, one 19 units from the tag; S11's scouts went 0 -> 100 infection there), the tag, entry 10's
ladder back up, then AREA13 back to the lift [10] (whether the roof line reverses is not read).
- Cost now: from AREA19 entry 0 two extra AREA03 + AREA04 crossings (there and back, about 10,000 ticks and a pod
  strike each way; the AREA04 bugs cost +24 infection a crossing), plus the AREA13 loop.
- Cost later: the run passes AREA04's east balcony beside the lift [57] in S33 (3) and again in S34 (AREA22 -> AREA04
  sub 1 -> door [48], lock D_00810845 bit 4, AREA20); only the AREA13 loop remains.
- Infection is 44 after S33 (3) and no cure is on the way before AREA16 (its sub 1 vaccine g[7] and recovery items).
  So the loop goes on the S34 pass, after AREA16, with tag 8 (AREA20 g[6]) right after it.

**Shells (M: g17_items at AREA19 entry 0, AREA19 sub 1, AREA15 subs 0 / 1).** Seven shells; nothing on S33's line
gives more:
- AREA19 s0 shells 0x11 (live slot 4, (872.6, 293.6, 896.0)) lie on the y-293 strip (x 856..872, z 880..992; walls at
  x 852 / 876 from y 268 to 300), beside a striker 0x1C06E0 (864.6, 293, 952), missiles (854, 293.1, 955.8) and recovery
  B (873.7, 293.1, 957.7); flyers (0x1383C0, 80 HP) patrol nearby. No way onto the strip was found in the EMCL.
- AREA19's only harness cable (attribute 0x3C, x 965, y 317.8 -> 300.8, z 931 -> 791) starts over the attribute-0x20
  floor (959.5..970.5, y 292, z 919.6..933.6) and runs south to the six-shot grenade launcher (949, 265.2, 760.8),
  recovery A (971, 274.9, 731.9) and napalm (975, 275.6, 732.6); how the y-292 pad is reached and how one comes back
  were not read.
- AREA15 sub 1's booster A (949.2, 382.6, 841.0), booster B (1093.8, 369.5, 944.9) and two missiles stand on y-369..383
  floors above the y-290 roof (no way up found in the EMCL); AREA19 sub 1's vaccine (835.8, 380.4, 941.0) is in the hall
  with three 0x12E3A0 creatures (180 HP). None was taken.
- Next shells: AREA22 g[3..5] (S07's generator pads; on S33 (3)'s line, not taken), AREA16 s0 g[3], s1 g[8].

**AREA15 (M).** Door [50] (S22's beat), the slider [13] to entry 1: 0x824990's script plays with no input and takes
the disk: C64 0x2B 1 -> 0, CC3 0x1C, D_00810847 bit 2 (`_g59_cindy` checks all three). The bed [16] needs a vaccine
(none held, AREA15's g[4] was used at g23), so health stays 55. `_g59_door14` goes back round the desk to the slider
and door [14].

**AREA03 again (M).** S23's beats as written: the car stood at the top since g55, the lift down, sub 0 to door [13]:
the five leapers (slots 6..10) wake and keep about 35 away, one pod strike (-5) at (272, 0, 464); sub 1 to door [24]
met nothing. **AREA04:** g25's two running jumps passed unchanged; the west balcony's and the north strip's bugs bit
once each (+12 infection each, no health). The east balcony to door [43] (`_g60_balcony`, then S24's g29_door43),
AREA22 (S07's beats) and door [8]: AREA01 sub 1 entry 6, no hit.

**Registered segments and their straight scouts (M).** Each from the previous one's straight-scout end (`scout
--save`), the first from g55's `end.p2s`; guard `rock, heal`; no checkpoints.

| Segment (take) | Beats | Straight scout | End |
|---|---|---|---|
| `s33a_area15_cindy` (`g56_area15_cindy`) | `_a19f_ladder694`, `_g59_tower`, `_a15c_door50`, `_g59_cindy`, `_g59_door14` | 8,715 ticks; no hit | AREA19 sub 1 entry 4 (907, 450, 956), 55 / 20, disk given |
| `s33b_area19_area04` (`g57_area19_area04`) | `a19e_s0_down694`, `_g24_door25`, `a19e_07_door25`, `_g25_lift_down`, `_g25_door13`, `_g25_door24` | 6,552 ticks; one pod strike | AREA04 sub 1 entry 2 (332, 54.9, 365.5), 50 / 20 |
| `s33c_area04_area01` (`g58_area04_area01`) | `_g25_jump_north`, `_g25_strip`, `_g25_machine`, `_g25_east`, `_g60_balcony`, `a22_00_door7`, `a22_01_corridor`, `_g29_door8` | 6,178 ticks; two bug bites (+24 infection) | AREA01 sub 1 entry 6 (119, 60, -349.1), 50 / 44 |

After all three: tags 13 (11 and 8 to get), recovery A 1, the knife, harness 0x18 (the disk is given); shells 7, napalm
4, rifle full; charge 48.

**Timeline.** OBJECTIVES for `_g59_tower` (S21's tower beat, reused: its Beta-card caption no longer fits),
`_g59_cindy`, `_g59_door14`, `_g60_balcony`; a provisional `SCENES[('g56_area15_cindy', 0)]` = 'Cindy takes the
program disk' (check with `record_guided_run.py timeline g56_area15_cindy`; drop it if the scene index differs).

**Next (S34).** Record g56..g58 (dry run first, `--tries 1`). Then from AREA01 sub 1 entry 6: door [15] -> AREA06, the
beam's collapse (a06_04, played) and the fall, door [3] / [1] with D_00810847 bit 2 (now set by the disk scene) ->
AREA16 entry 0 (S32 in section 2; a06_05 was locked before the disk). AREA16: the panel [2] needs the 24-gauge pack
(held since g28), missile launcher C s0 g[0], shells s0 g[3] / s1 g[8], the vaccine s1 g[7] and a bed if there is one.
One probe from s33c's straight-scout end (M): S07's `a01u_00_gap_jump` passed on this AREA01 sub-1 load, then `a01u_02_progression_exit` stopped at once ('door [19] not reached', blocked at (124.2, 60, -634.1)); S07 played sub 0, so read sub 1's layout and door table before re-steering it.
Then AREA06 -> AREA01 -> AREA22 -> AREA04 sub 1: the tag-11 loop by the lift [57], back, door [48] (D_00810845 bit 4, set by
AREA06's script 0x8276C0 after AREA16's event), AREA20: tag 8 before [32].


**Recorded by lane GUIDED-34 (2026-11-17).** All three kept on try 1 after a passing dry run; verify.json `exact: true`, `blocks: canonical` for each.
- `g56_area15_cindy`: 8,715 ticks; replay exact at vsync 8,715; AREA19 sub 1 entry 4 at (907.0, 450.0, 956.0); 55 / 20, charge 48; no hit (55 held); tags 13; shells 7, napalm 4. One scene (Cindy takes the program disk, 0:50 to 2:02, about 72 s): the provisional `SCENES` label `('g56_area15_cindy', 0)` is kept (provisional note removed).
- `g57_area19_area04`: 6,552 ticks; exact at vsync 6,552; AREA04 sub 1 entry 2 at (332.0, 54.9, 365.5); 50 / 20, charge 48; one hit (55 to 50); tags 13; shells 7, napalm 4. No scene of 12 s or more, no label.
- `g58_area04_area01`: 6,178 ticks; exact at vsync 6,178; AREA01 sub 1 entry 6 at (119.0, 60.0, -349.11); 50 / 44 (the second figure rose from 20), charge 48; no hit (50 held); tags 13; shells 7, napalm 4. No scene, no label.
Chain: 57 takes; chapters 148 over 2:30:44. Next: S34 (the AREA01 sub-1 progression exit stopped at once in the probe above), dog tag 11, AREA06 -> AREA16.


## 39. Lane GUIDED-35 (2026-11-17): S34 (1) registered (s34a): AREA01 sub 1 -> AREA06 sub 1; AREA06 sub 1 is a blocker (B5); no take kept

Marks as section 3 (**C** code, **M** measured).

**AREA01 sub 1 (M).** S34's probe stopped because `a01u_02` walks straight from the gap jump's landing to (0, -670): on
this load that line hits the catwalk's east wall at (124.2, -634.1). `_g61_door15` walks a01u_01's catwalk line first
(south to z -650, west along the arm), then a01u_02's points and its Use at (-103.5, -674.5) facing -x: door [15]
(001BC350, at (-109.8, 60, -674.5) live) gives **AREA06 sub 1** entry 0 (-130.1, 60, -670.9). No event on the catwalk
(0x82B590 played at g07); no hit.

| Segment (take) | Beats | Straight scout | End |
|---|---|---|---|
| `s34a_area01_area06` (`g59_area01_area06`) | `a01u_00_gap_jump`, `_g61_door15` | 1,754 ticks; no hit | AREA06 sub 1 entry 0 (-130.1, 60, -670.9), 50 / 44, charge 48 |

After it: tags 13, recovery A 1, the knife, harness 0x18, battery 24; shells 7, napalm 4, rifle full. A gunner
(0x147390, **250** HP here) stands 42 away at the arrival.

**AREA06 sub 1 is not sub 0 (M: the live pool and its grid, scouts.g18_grid / g13_near).**
- No beam: no 0x824560 node is placed, so a06_04's collapse cannot run. The pit (floor y 19, x -256..-224) has
  slopes up to the y-60 floors; tall walls (x -180 east, x -300 west, y 60..90+) close both floors from the pit
  except at the two pads: the north-east pad (x -200..-180, z -572..-596, y 63) and the west pad (x -300..-284, z
  -574..-594, y 63).
- The pit's live pool: rubble props 0x1C4960 (x -218..-224 and x -258..-272, z -590..-614, y 17..32) and a large
  0x1C48C0 prop at (-236.5, 17.5, -606) close it at z about -592; a second gunner (250 HP) at about (-231, 19, -670)
  south of them; a leaper (0x13D2D0, 100 HP) by the arrival and one at (-141.5, -765.5) that follows into the pit;
  strikers on the slopes and the y-100 bar; the slider [1] (001BB860 model 0x3E) at (-240, 20, -800.5).
- 0x823580 (record [28] in sub 1, AREA06_OVERLAY) spawns arcs (class 0x8000003B) from (-255, 20, -635) to random points
  in x -255..-225, z -765..-595 for 90 frames of every 330 (C): the pit floor is a timed hazard.
- **Off the north-east pad into the pit (tried, M):** `G61` walk (-165, -662), (-174, -640), (-176, -605), (-185,
  -588), (-195, -585), then west down the slope to (-235, 18.6, -589): -15 on landing (no actor near: an arc), and
  then it is a trap: south blocked at z -592 / -587.6 (x -230 / -240.5), west blocked at x -252, a stun (action 1)
  and a bite cost the recovery A in one scout. A running jump south from there did not start (the stun). The slopes
  push the player back down (action 6). Never take this drop in a take.
- **The way to the slider [1] (lead, from the grid):** the west floor's platform (x -312..-300, z -750..-762, y 63)
  has the only opening in the west wall: a ramp east down the slope to the pit floor at z about -760, 30 north of the
  slider, about 90 south of the pit gunner; a 0x1C1A80 wall station stands at its top (-317.3, 60, -761.5). The east
  side's matching ramp (x -229..-184, z -751..-769) ends at the x -180 wall. So the west floor must be reached first:
  open. Leads: the overhead bar (sub 0: attribute 0x34, y 95.5, x -350..-201.3, hung from the west's raised block;
  here the y-100 cells x -302..-212, z -626..-644 with a vaccine at (-238.5, 100.8, -630.3) and a striker on it), the
  room door [5] (001BC350 at (-348.8, 60, -654.5)), and whatever set D_00810730[6] = 1 (not read: the disk script or
  an AREA06 script; its writers 001AD360, 001AD740, 001AF220, 001FEFE0, 001FF030).
- Pickups (sub 1): recovery A (-128, 60.4, -644.2) in the crate 0x1551B0 beside the arrival; magazines (-127.6,
  60.2, -582.2) by the leaper; vaccines (0x219550) at (-201.9, 50, -731.4) on the east slope and on the bar.

**Tool changes.** segments.py `_g61_door15`, `S34A`, `s34a_area01_area06`, PLAN row g59, OBJECTIVES; scouts.py
`g61_run` (g33_run plus the doors and sliders near the end), `g61_moves`, `g61_climb`, `g61_jump`. No SCENES label
(no scene of 12 s or more in s34a).

**Next.** Record g59 (dry run first, `--tries 1`). Then **B5**: read how the west floor of AREA06 sub 1 is reached
(the sub-1 placement table, the bar from the east, D_00810730[6]'s writer) before scouting; cap ~8 scouts. Then
AREA16, the tag-11 loop and tag 8 as section 38 "Next".



## 40. Lane GUIDED-36 (2026-11-17): B5 solved from the code (the fallen beam); S34 (2) registered (s34b): AREA06 sub 1 -> AREA16; no take kept

Marks as section 3 (**C** code, **M** measured). Nine scouts in all, four of them before the hypothesis.

**What the code and the data said (C).**
- AREA06 sub 1's placement table (`tools/placements.py extract/OVERLAY/AREA06.BIN --vaddr 0x8283D0`, 68 records):
  doors [1] (the slider to AREA16, gate D_00810847 bit 2), [4] (to AREA01 entry 7, at the arrival), [5] (the room
  move into the keypad room, entries 2 / 1, both on the west side). Nothing links the floors: no lift, ladder or bar
  on the east side. Sub 1 is sub 0 after the beam's fall: the beam [11] is gone, [30] 001C48C0 (the fallen beam) and
  nine 001C4960 rubble props lie in the pit's north end, and a 0x78 marker pad sits at the east ramp's top.
- The spawn table (0x24D650 -> 0x275520 -> sub 1 0x24C190) has four entries: e0 (-117, 60, -670.9) the arrival,
  e1 / e2 either side of door [5], e3 (-240, 20, -788.5) in the pit before the slider (AREA16's [7] comes back here).
  No other entry reaches the west floor.
- Collision gates (the port's em_collision.c, read from 0019AD00 / 0019A570): the movement probe admits attribute
  0x50, so the railings stop the player (section 16's "0x50 never collides" holds for the segment query only);
  attributes 0x5A and above never collide for the player, so the sub-1 grid's 70 rubble polygons (0x5C) and the 0x78
  pads are camera / creature data. The ledge column table skips attributes >= 0x50 and takes cell faces of type
  0x2000 only, and a ledge top must be flatter than 36 degrees (the 0x19F330 slope); so neither the east railing nor
  the 45-degree slab behind it (grid 790) is climbable.
- The east rim (x -179.4, z -770..-599.5) is a 0x50 railing (M: the walk stops at x -174.9 at z -704 and -763); the
  only opening is the NE pad (x -200..-180, z -600..-570). Both pit walls are 45-degree slopes of authored class 0x10
  (a slide). The east ramp channel (x -220..-179, z -770..-750) is closed by 0x50 walls on both sides and a 0x51
  box (x -228..-220) at its foot.
- The live cell directory (*0x28A5A8, 59 uids; `scouts.g62_hulls`, `g62_hullbytes`): uid 0x24 is the fallen beam,
  44 polygon primitives over x -284.7..-204.2, z -633.8..-577.9, y 16.9..39: a walkable top from its high north-west
  end (about (-266, 39, -579)) down to y 25.7 at its east end, which lies in the east slope at x about -214 where
  the slope is y 25.7, and a south-west branch (top y 26.1, x -242..-257, z -622..-634). Its north face (z -592 at
  x -240) is what stopped GUIDED-35's walk in the pocket. The rubble cubes (uids 1..9) sit on and beside it.
- The arc spawner 0x823580 (+5: 0 calm, 1 active; +0x1F0 counts down one per tick): calm 240 ticks, active 90 (M).

**The line (M).** `_g62_beam`: from the arrival to the NE pad by (-165, -662), (-174, -640), (-176, -605), (-185, -596),
(-196, -596) (kept moving past the tendril pad at (-168.2, -632)); the stick toward (-260, -610) for 90 ticks: off the
pad's west edge, the slide (action 0x0B) down the east slope at z about -597, the landing (action 0x0F) on the beam at
(-217, 26.6, -598.4); toward (-250, -612) for 60 ticks along the top to (-243, 25.7, -608.5). `_g62_slider`: the
beam's south-west branch to (-247, -632), off its tip into the pit at (-250, -646), south along x -255 (24 from the pit
gunner at (-230.8, 17, -678.9)), east round a box (x -268..-250, z -720..-700, top y 23) by x -246, then (-250, -745),
(-243, -780) and Use facing -z at (-240, -791): the slider [1] (bit 2 set by the disk scene) gives AREA16 sub 0 entry 0.

| Segment (take) | Beats | Straight scout | End |
|---|---|---|---|
| `s34b_area06_area16` (`g60_area06_area16`) | `_g62_beam`, `_g62_slider` | 1,763 ticks; one hit (-15) on the beam, then the heal guard used recovery A (35 -> 65) | AREA16 sub 0 entry 0 (305, 175, 515.9), 65 / 44, charge 48 |

After it: tags 13 (11 and 8 to get), no recovery item, the knife, harness 0x18, battery 24; shells 7, napalm 4, rifle
full. The straight scout starts from s34a's straight-scout end (`scout g62_s34a --save` from g58's `end.p2s`, equal to
GUIDED-35's: 1,754 ticks, 50 / 44 at AREA06 sub 1 entry 0).

**What failed and why (M).**
- Walking west off the east floor (z -704, z -763): the 0x50 railing; the tendril pad [48] at (-172.6, -751.7) took
  -15 twice while standing at its end (keep moving past pads).
- Waiting on the NE pad for a fresh calm phase of the arcs (277 ticks): a leaper woke and followed onto the beam (-15
  twice, recovery A spent, knocked off the beam's south edge). The kept line slides at once: at the pad (tick 183) the
  arcs are calm until tick 368, and the pit run has no hit.
- The first pit line (-255, -690) -> (-252, -740) stopped at (-256.2, -695.6) on the box x -268..-250, z -720..-700.
- The one hit on the beam (tick 276, calm phase, no creature within the monitor's range) is most likely the pit
  gunner's ranged probe (reach 200); not avoided.

**Tool changes.** segments.py `arc_phase`, `arc_wait_calm` (`G62_CALM = 0`: the kept line does not wait), `_g62_beam`,
`_g62_slider`, `S34B`, `s34b_area06_area16`, PLAN row g60, OBJECTIVES; scouts.py `g62_s34a` (a segment's beats plus the
live grid), `g62_ramp`, `g62_slide`, `g62_hulls`, `g62_hullbytes`, `g62_beats`. No SCENES label (no scene of 12 s or
more; check with `record_guided_run.py timeline g60_area06_area16` after the take).

**AREA16 at the arrival (M: the live pool within 400).** Items: CC3 0x67 (s0 g[1]) at (294.4, 175, 496.9), 19 from
the arrival; shells 0x11 (s0 g[3]) at (338, 175.6, 378); missile launcher C 0x0E (s0 g[0]) at (445, 205, 167);
recovery B 0x1F (s0 g[2]) at (460.9, 200.4, 184.6). The panel [2] (00158EC0 model 0x23, lock D_00810851 bit 1) at
(454.5, 215, 205); sliders at (253.5, 200, 325), (445, 200, 203.5) and [7] (305, 175, 541) back to AREA06 entry 3.
Three bugs 0x12A5D0 (30 HP) at y 214..228 and the objects 0x1BE6C0 / 0x1BECC0 / 0x1BF6B0 / 0x1BFFD0 (the water
barrier the guide describes: not read).

**GUIDED-37 results.** g59_area01_area06 kept on try 1: 1,754 ticks (matches the scout), verify exact (canonical blocks, shift -1), end AREA06 sub 1 entry 0 (area 060100) at (-130.11, 60.0, -670.9), hp 50 / inf 44 / charge 48, no new hits, 36 item flags set, 13 tags, shells 7 (grenades 0, napalm 4, missiles 0); chain now 58 takes. No scene of 12 s or more. g60_area06_area16 NOT kept: the dry run reached AREA16 sub 0 entry 0 (1,763 ticks, hp 65 / inf 44 / charge 48, tags 13), but both real tries replayed differently (try 1: 1,763 ticks, first difference at vsync 10 / tick 11, field pad, row 10; try 2: 1,746 ticks, first difference at vsync 26, field pad, row 26; the take had pad byte 0x20 where the replay had 0x1b / 0x0b). The failed tries were deleted; no beats were changed.

**g60 determinism (lane GUIDED-38, 2026-11-17).** Not our Python and not the beats: something outside the
session wrote the controller during GUIDED-37's live tries. The pad row's byte 0x810E7A is the held direction's
repeat timer: 0x20 at rest, one less per tick while a direction is held. In a clean run the stick goes on at
input.log vsync 3, the game sees it at row 5, and the timer reads 0x20 - (row - 5): 0x1B at row 10 and 0x0B at row 26,
exactly the replay's values in GUIDED-37's two verify failures. So the replays were the clean runs and each take
had a timer restart (0x20) mid-hold: the game read a released stick for a tick while the hold was unchanged, and
input.log (sampled at the vsync where the hold is applied) does not record it. The same thing explains the two
tries that fell into the pit (chain.json tries 1 and 3) and is the likely source of `record_original_play`'s
"held key read as released for one tick" replays. It was environmental: GUIDED-37's four live runs (04:59 to
05:01) all had it; six runs from g59's end afterwards (two pairs in one process as `take --tries 2`, idle and under
10 `yes` processes, each replayed; then the dry run and the take) had none, all with the same end machine
(ee_cycle 2740172281356, ee_ram 0x9d0d29c18808451c). What wrote the controller was not identified (the fork's
source is firewalled); the likely path is the emulator's host input layer releasing its keyboard-bound pad inputs on
a host event (upstream PCSX2 releases keyboard binds when the app loses focus), and the guided sessions' [Pad1]
bound every input to a keyboard key. Fix (tools only, no route change): `GuidedSession.config` unbinds every [Pad1]
input (`PAD1_BINDS`), so the DebugServer hold is the only writer; `pcsx2_session.ForkSession._run_tick` checks
`step_ticks`' `pad.now` against the session's hold at every stop (free) and records any difference in
`pad_interference` (end.json `transport`); `GuidedSession` sets `pad_strict` on live tries, so a difference ends the
try at once as a `TransportError` (a host failure; `take --tries` retries) instead of surfacing as a replay
mismatch after the run. Checked: an outside `pad_set` trips it on the next step; the unbound session's take and
replay have the same end machine as the bound runs. For the fork: while a DebugServer hold or timeline owns a
pad, host-side input writes should not reach it (or should be logged). Earlier kept takes are not affected: each
was verified exact by a replay, which a one-tick release in the take would have broken.

**GUIDED-38 results.** g60_area06_area16 kept on try 1: 1,763 ticks (matches the scout and the dry run), verify
exact (canonical blocks, shift -1), end AREA16 sub 0 entry 0 (area 100000) at (305.0, 175.0, 515.89), hp 65 / inf
44 / charge 48 (one hit of 15, then the heal guard's recovery A: 35 -> 65), item 0x1E spent (36 item bytes set), 13 tags, knife,
shells 7 (grenades 0, napalm 4, missiles 0); pad_interference none; chain now 59 takes, 150 chapters over 2:31:43.

**Next.** g60 is kept. Then AREA16 (S33 in
section 2): read 0x1BE6C0 / 0x1BECC0 / 0x1BF6B0 / 0x1BFFD0 (the barrier) and the panel [2]'s charge cost (model 0x23,
+0x34) before scouting; health is 65 with no recovery item, so take s0 g[2] (recovery B) and s1's recovery A g[0] /
g[3], the vaccine g[7] and the shells g[3] / g[8] on the way; sub 1's [11] (0x824690) runs flag 0x31's event, then [7]
back to AREA06 entry 3 (in the pit: the west stair to the west floor, the room, the roof, the y-100 catwalk and a jump
east are the likely way back east; not read), then the tag-11 loop and tag 8 (section 38 "Next").


## 41. Lane GUIDED-39 (2026-11-17): AREA16's water barrier read and solved; S35 (1) registered (s35a): AREA16 sub 0 to the panel corridor; no take kept

Marks as section 3 (**C** code, **M** measured). Fifteen scouts in all (eight with ticks before the plan held; the
rest memory reads, the beat checks and the straight scout).

**The water barrier (C: the AREA16 overlay's byte-identical C, docs/AREA16_OVERLAY.md).** Counter 0x33
(D_0081080B) holds it. The pipe 0x8261A0 ([11], (307.1, 185.7, 427.5)) sets bit 1 when it takes a hit while the
player's melee link (*D_008102C8) reads 1 (a live swing), so shots do not count. The cooling unit 0x8263D0 ([13], (318,
188.9, 504.2), facing -x) toggles bit 0 at frame 139 of its Use script. The water 0x825800 ([10]) acts on the player
below y 205 in z 400..466: under z 430 it is held at 430, and under z 455 a walk that the current turns back starts
the knockback script 0x82A1C0 (back to z 472). Once (counter & 7) >= 3 it freezes (state 0xC8, bit 2, its script),
then waits for a hit on itself (+0x36): counter 0x33 = flag 0x33 = 0xFF, the ice breaks and stays open (state 2 on a
reload).

**The line (M).** `_g63_water`: the stick toward -z from (305, 470) for 46 ticks reaches z about 437 (the closest
point), one light melee: bit 1 (the knockback follows). Use the unit from (313, 504.2) facing +x: the script and the
freeze end with control back about 500 ticks later, counter 7. From (308, 476) (the ice's face: cell hull 5 at z
472.2) facing -z, one light melee: 0xFF. `_g63_corridor`: south along x 306 (the y-175 corridor is x 297..311 here),
up the ramp (x 306, z 368..340) to the y-200 corridor (x 315..450, z 310..340); three curtains 0x1C1030 (cell hulls
1..3) at (350, 325), (390, 325) and (445, 290), one light melee each; past the pod (417, 200.8, 326) to the corner;
south along the N-S corridor (x 430..460) to (445, 240).

| Segment (take) | Beats | Straight scout | End |
|---|---|---|---|
| `s35a_area16_water` (`g61_area16_water`) | `_g63_water`, `_g63_corridor` | 2,788 ticks; two pod strikes (-5 each, no infection) | AREA16 sub 0 (446.0, 200, 229.7), 55 / 44, charge 48 |

After it: tags 13 (11 and 8 to get), no recovery item, the knife, harness 0x18, battery 24; shells 7, napalm 4,
rifle full. The straight scout starts from g60's `end.p2s` (`scout g63_s35a --save`, script `g61_run`, arg
`_g63_water,_g63_corridor|rock,heal`).

**What failed and why (M).**
- Walking into the current: it turns the walk back at z about 436 and the knockback carries the player to z 472; the
  pipe is still in reach of the light melee from there.
- The pod: the corridor is 30 wide and the pod's zone is 17, so it strikes twice (on the way in and out); the R1 lock
  with Circle (three rounds at the pod, the south-wall bug and the hive) did no damage to any of them.
- Calm walks past the corridor's bugs (0x12A5D0 on the walls at (369, 222.7, 310.4) and (459.2, 204.8, 310.2)): a bite
  (+12 infection) and grabs on one line (65 -> 40); the beat walks guarded (`rock`, `melee`), which met none.
- The panel [2] from (454.5, 210.5) facing -z (calm): a bug dropped onto the player's back (0x3B, -18) and took the
  Use; the slider [3] then answered with its locked message (0x41), no room move.
- Shells s0 g[3] (338, 175.6, 378): the y-175 corridor's east wall is at x 311 at z 374; they lie in another room (the
  way in not found).

**For the next stretch (C, unscouted).** The panel [2] (00158EC0) sets its cost from its model byte: 0x14 -> 4, 0x22 ->
0x10, others 0x18, so model 0x23 costs 0x18 (24 half-units of the 48 held). It opens the slider [3] (room move e2 /
e3, (445, 200, 203.5), facing -z from z about 209.5) into the room with missile launcher C (pedestal hull x 438..452,
z 160..174) and recovery B (460.9, 200.4, 184.6). Sub 1 (the slider [1] at (253.5, 200, 325), the y-200 corridor's west
end; a bug at (255.4, 212.4, 336)): [11] 0x824690 at (305, 100, 200) starts its script 0x829970 when the player stands
on it (D_008104C4, the object under the player, as AREA02's turntable and AREA11's truck read it) and counter 0x31 < 2;
its end sets counter / flag 0x31 = 0xFF and CC3 0x1E. [39] 0x824440 / 0x824540 (393.2, 245, 108.9) plays 0x829340 in its
area at y > 195 (counter 0x31 = 1, item 0x1D's use); the C does not make it a precondition of [11]. Sub 1 also has the
bed 00159620 [7] (161, 123.5, 147), the recharger [6] (155, 130.5, 216), the rifle refill [4] and the save terminal [5]
behind the hinged door [3] (131.8, 123.5, 155.5). Door [48]'s bit 4: AREA06's 0x825E20 plays 0x8276C0 (D_00810845 bit 4)
on the AREA06 load after flag 0x31 is set, so AREA16 must run [11]'s event and leave by sub 0's [7] (305, 175, 541) ->
AREA06 entry 3 (sub 1's [0] gives sub 0 entry 1).

**Result (lane GUIDED-40, 2026-11-17).** g61_area16_water kept: the dry run (`--tries 1`) reached its end, the take kept try 1, 2,788 ticks (0:46), replay exact at vsync 2788 (canonical blocks, shift -1), `verify` exact, no pad interference. End: AREA16 sub 0 (446, 200, 229.7), 55 / 44, charge 48, tags 13; chain 60 takes, its time starts 2:31:43.

**Tool changes.** segments.py `a16_c33`, `g63_water`, `curtain_cut_xz`, `g63_corridor`, `S35A`, `s35a_area16_water`,
PLAN row g61, OBJECTIVES; scouts.py `a16_state`, `g63_water` (a step list: go, push, face, melee, use, take, cut, kill,
door, idle, fire), `g63_nodes`. No SCENES label (the freeze is about 500 ticks, under 12 s; check with
`record_guided_run.py timeline g61_area16_water` after the take).

**Next.** Record g61 (dry run first, `--tries 1`). Then S35 (2) from s35a's straight-scout end: the panel walked guarded
(the bug), the slider [3], launcher C and recovery B, back north and west along the y-200 corridor (the pod again) to the
slider [1]; sub 1: the recovery A items, the vaccine g[7] and the bed, the shells g[8], the recharger, [11]'s event;
then sub 1's [0] and sub 0's [7] back to AREA06 entry 3, then the tag-11 loop and tag 8 (section 38 "Next").

## 42. Lane GUIDED-40 (2026-11-17): g61 and g62 kept; S35 (2) registered (s35b): AREA16 sub 0 -> the panel, recovery B, sub 1

Marks as section 3 (**C** code, **M** measured). g61_area16_water was kept first (section 41's result line). Then
fourteen scouts from g61's end (`scouts.g64_steps`, a step list: g63_water's steps plus guarded walks `gogo`, `clear`,
`yes`, `usep`, `items`, `pads`, `watch`, `tr` (a tick trace with an optional press), `appr`, `climb`, `col`, `gdoor`,
`png`, `rd`, `vit`) and the straight scout.

**The generator pads by the panel (C: FINDINGS "GENERATOR", M: `pads`).** Two 0015A2C0 pads stand by the slider [3]:
(452.4, 200, 237.2) kind 3 (box x 442.4..462.4, z 222.2..252.2), mode 2, a worm emitter (a worm at the 121st
consecutive frame in its box), and g61 ends inside its box; (437.4, 200, 222.6) kind 0 (box 5 x 5), mode 1, a breather
with its pair of tendril fields (001546C0). A third, (285.5, 200, 317.1) kind 5 (x 270.5..300.5, z 307..327), mode 1,
lies in the y-200 corridor's west end. Measured: standing about 20.3..20.5 from the tendril pair (the panel's Use point
(454.5, 210.5) as `approach()` creeps toward it) draws a lash about 240 ticks in: action 0x3E, infection +12, nothing
in the monitor's lists; at 20.7 (x 455) 300 ticks drew none.

**The line (M).** `_g64_panel`: from g61's end straight out of the worm box to (455, 211.5) (the walk stops on x 455),
face -2.84 (toward the panel), one Cross: the battery prompt's Yes. The panel [2] (00158EC0 model 0x23) takes the
whole charge: 48 -> 0 (cost 2 x 0x18, as the panel [24]'s 2 x 0x10), about 1,270 ticks of its program. `_g64_room`:
the slider [3] from (445, 209.5) facing -z (a room move, area4 1000.02), recovery B (460.9, 200.4, 184.6) from (458,
187) facing 2.27, the slider back from (445, 197.5) facing +z with the monitor on. `_g64_west`: north at x 440 (between
the two boxes), the y-200 corridor at z 331 past the pod, west at z 333 north of the breather's box to (266, 328); the
wall bug by the slider [1] (12A5D0 at about (259.3, 209.9, 334.5)) shot at if it is within 15 of (259, 334), the bugs
cleared, the slider [1] from (259.5, 325) facing -x: AREA16 sub 1 entry 0 (228.4, 200, 325.5).

| Segment (take) | Beats | Straight scout | End |
|---|---|---|---|
| `s35b_area16_sub1` (`g62_area16_sub1`) | `_g64_panel`, `_g64_room`, `_g64_west` | 4,517 ticks; one pod strike (-5), the slider [3]'s bug met by six melee swings, no infection | AREA16 sub 1 entry 0 (228.4, 200, 325.5), 50 / 44, charge 0, recovery B 1 |

The straight scout starts from g61's `end.p2s` (`scout g64_s35b --save`, script `g61_run`, arg
`_g64_panel,_g64_room,_g64_west|rock,heal`).

**Recorded (this lane).** g62_area16_sub1 kept: the dry run (`--tries 1`) reached its end in 4,517 ticks, the take kept try 1, 4,517 ticks (1:15), replay exact at vsync 4517 (canonical blocks, shift -1), `verify` exact. End: AREA16 sub 1 entry 0 (228.4, 200, 325.5), 50 / 44, charge 0, recovery B 1, tags 13, shells 7, napalm 4; chain 61 takes, g62 starts at 2:32:30. The panel's program (about 21 s) is a scene event: `timeline.SCENES` ('g62_area16_sub1', 0) 'The door panel drains the battery' (`timeline.py refresh g62_area16_sub1`).

**What failed and why (M).**
- Standing in the worm box at the start (`clear` 40 ticks, then the walk): a lash or bite at the panel (44 -> 80 over
  three in one scout); leaving the box at once avoids it.
- `a04_use` / `approach()` to the panel's point (454.5, 210.5): it creeps for ~290 ticks about 20.4 from the tendril
  pair and takes a lash (+12) before the press; one press from x 455 facing the panel does not.
- Missile launcher C (00219550 type 0x0E at (445, 205, 167)) on the machine 0x8273F0 [9]: the machine's round skirt
  stops the player 13.1..13.4 from its centre on all four sides (player radius about 4.4); `take` (a04_use) retries
  until it gives up, Cross at the skirt does nothing, `climb_at` gets no ledge grab, the running jump does not start
  there. Its column moves D_00275B40[2] (0 in sub 0 here) by 35.5 and only counter 0x31 / the +0x2E4 trigger move it;
  0x824690's event ([11] in sub 1) starts the fifteen sub-1 columns, not sub 0's [9]. Left out.
- The slider [3]'s way back: a wall bug (12A5D0) reaches its outside during the room move and bites as control
  returns (+12) when the room stay is long (the launcher tries); with the straight line's short stay the monitor met it.
- The slider [1] with `clear` and a calm Use: the wall bug beside it bit during the Use (+12); shooting at it first
  (it drops on the back and the rock throws it off) then `clear`: none.

**Sub 1 (M: `items`, `pads` at entry 0; C: section 41).** Pickups (all 00219550 unless noted; slot = g index): g[0]
recovery A (382.6, 105, 206.6) and g[8] shells (195, 155, 299.2) and g[1] magazine (149, 205, 90.8) lie on 0x8273F0
columns (+5 over the column's base, as launcher C: probably out of reach the same way); g[2] missiles (415.1, 135,
297.9), g[3] recovery A (386.5, 55, 234.2), g[7] MTS vaccine (435.6, 150, 95.3), g[9] booster A (232.4, 55, 146.0),
items 0x68 / 0x69 (162.8, 207.1, 167.4 / 232.6) and 0x6A (305, 100, 230.8) (family 2); 0015AFA0 napalm (271, 161.1,
277) and recovery B (267.4, 160.4, 275.9), dot sight (175.9, 138.5, 199.1), six-shot grenade launcher (143, 215,
153.1). Pads: (189.5, 200, 327.1) kind 5 inert (on the way west from entry 0), (169, 150, 269) inert, (348.5, 55, 180)
breather, (355, 55, 213.6) inert, (277.5, 100, 249.1) kind 5 worm emitter, (258.8, 100, 204) breather (box 5 x 5),
(213.8, 150, 276) inert.

**Tool changes.** segments.py `g64_panel`, `g64_room`, `g64_west`, `S35B`, `s35b_area16_sub1`, PLAN row g62,
OBJECTIVES; timeline.py SCENES (g62, 0); scouts.py `g64_steps`.

**Next (S35 (3), unscouted).** From g62's end, AREA16 sub 1 entry 0 (228.4, 200, 325.5) at 50 / 44, charge 0, recovery B
1: copy the live grid first (`scout ... --script g18_grid`, then `heightmap.py grid.bin --box ...` per level: y 200,
150, 123.5, 100, 55) and read the sub-1 placements (tools/placements.py 0x82B0B0) before walking. The y-200 level has
the sliders [1] (120, 200, 268.5) and [2] (136.5, 200, 130) (room moves) and the switch 00826C50 [44] (175, 200, 124)
([45] at y 150, [46] at y 100: each starts one of three scripts and, 120 frames on, sets +0x2A on two chain members:
probably the lifts between the levels; read 0x826C50's chain before using them). Targets: the vaccine g[7] (435.6, 150,
95.3), recovery A g[3] (386.5, 55, 234.2), the hinged door [3] (131.8, 123.5, 155.5) to the bed [7] (161, 123.5, 147),
the rifle refill [4] (140, 123.5, 186), the recharger [6] (155, 130.5, 216) and the save terminal [5] (169, 130.5,
217.3) (vaccine + bed: 100 / 0; recharge); then [11]'s event at (305, 100, 200) (stand on it: flag / counter 0x31 =
0xFF; the columns move), sub 1's [0] to sub 0 entry 1, sub 0's [7] (305, 175, 541) to AREA06 entry 3 (door [48]'s bit
4). Keep moving past the breathers (100 frames in a box opens one) and the worm emitter (277.5, 100, 249.1) (121
frames). Launcher C (the public guide, a lead only: "the third launcher part", "the tanks opened"): in the C, once counter
0x31 is 0xFF each 0x8273F0 column counts +0x2D4 down and at 0 retires its child (class 8, 0x828200) with sound 0x453 and
effect 0x80000077, and a column built after the event (counter 0x31 > 1) starts with no child; so look at launcher C again
after [11]'s event: from sub 1's [0] (sub 0 entry 1, the slider [1]'s side) east along the y-200 corridor (the pod) to the
slider [3] (open since the panel) and back, before sub 0's [7]; the same may open the sub-1 column items (g[0], g[1],
g[8]).

## 43. Lane GUIDED-41 (2026-11-17): AREA16 sub 1 mapped and scouted; [11] is the hydraulic booth; nothing registered, no take kept

Marks as section 3 (**C** code, **M** measured). About 40 scouts from g62's `end.p2s` (AREA16 sub 1 entry 0 (228.4, 200,
325.5), 50 / 44, charge 0), the live grid (`scouts.g18_grid`) read with `heightmap.py`, the node attributes read from
the grid's node records (+0x1A attribute, +0x1B class). No hit taken in any scout (50 / 44 throughout).

**The way through sub 1 (M).** Levels: y 200 (entry corridor, the west rooms, the switch area), 150 (B, x 130..235,
z 230..310), 123.5 (the bed room), 100 (D: a ring round the pit), 55 (the pit).
- Entry corridor west to (121, 280); the slider [1] from (120, 276) facing -z: room move (area4 1001.02) into the south
  room (120, 256.5).
- The bed room: from the south room west down the stairs (x 98 -> 60 at z 233, the landing (35, 232), south along x 35,
  east along z 157) to the west room at y 123.5; door [3] (hinged, 0x1BC350) from (125.5, 155.5) facing +x in, from
  (138.1, 155.5) facing -x out. The recharger [6] from (155, 209.5) facing +z, `usep` then the prompt's Yes: charge
  0 -> 48 (about 380 ticks). g62's end to the bed room 1,091 ticks; recharged at 1,471. The rifle refill [4] and the
  save terminal [5] were not used (rifle full; no save: the charge is needed below).
- To the lower levels: the middle room (x 130..145, z 180..225) south to z 176, the west room (x 105..132, z 122..175),
  the slider [2] from (130, 130) facing +x: room move (1001.03) into the switch area (x 140..175, z 104..150). Then
  (170, 114), (190, 113): escalator 1 (0x827030 [42], x 182..200, z 125..230, belt +z) down to B at (195, 246);
  escalator 2 ([43], x 205..226, z 122..236, belt -z) down to D's west part (222, 100, 116.9). The south strip (z
  62..74) runs east to D's east part (x 330..430); x 405 north to z 275, then west along z 275..279 (the north part).
- The switches 00826C50 [44] / [45] / [46] (C): each reverses both escalators (+0x2A on the chain members 0x827030 [42]
  and [43]); not needed going down.

**Database terminals (M).** Items 0x68 (162.8, 207.1, 167.4), 0x69 (162.8, 207.1, 232.6) and 0x6A (305, 100, 230.8)
(family 2) are DATA BASE entries: a Cross near one opens the page (ui 03 02 04, D_008106B1 = the entry), Triangle
exits. 0x68, "Operation of the T705B Hydraulic Observation Booth" (three pages): the booth stands on the bottom level;
when the researcher enters it, its sensors start the console and it moves in front of the "Origin" in the giant
incubation tank. A guarded walk past (141.6, 216.6) opened 0x69 for about 630 ticks and left the player at (170, 200,
202) (cause not identified: no press in a04_go; avoid the middle room's east side or exit the page with Triangle).

**[11] is the booth (C + M).** The central dais (305, 100, 200) is inside the tank: eight 0x51 walls from y 100 to 164.8
round x 278..332, z 173..227 (and 0x51 above to y 250); it is not reachable. 0x824690 [11] starts script 0x829970 when
D_008104C4 (the object under the player) is itself: the booth is the box x 340..392, z 227..266 east of the tank (0x51
walls, a floor of attribute 0x50 at y 99.59; [11] draws its marker at (345, 113.3, 258.5)). Walking onto it from the
east (from (398, 235) toward (360, 250)) at (391.1, 100.1, 243.2) started the event: action 0x41, the screen black,
then the booth rides up (the player at (366.1, 161.9, 124.4) about 3,000 ticks in); counter 0x31 1 -> 2, flag 0x31 1
(counter 0x31 was already 1 at g62's end). Then a dialogue scene (the line "Crazy bastard!") and no change of state for
more than 7,000 ticks: that branch had charge 0 (the console in the booth probably takes the battery; the end of
0x829970 sets counter and flag 0x31 = 0xFF only with counter 1 or 2). **Not yet tried with charge 48.** Do not walk on
the 0x50 floor by accident: the route east of the tank keeps to x >= 395 until the booth is wanted.

**The vaccine g[7] (435.6, 150, 95.3): not reached (M, C).** It lies on a y-150 platform (x 400..440, z 60..98), 50 above
D, with no stair. The only climbable beside it is the attribute-0x3B ladder at x 376..382, z 61.5 (Use from (379, 66)
facing -z: action 0x15 then 0x17, about 0.14 up per tick, the `ladder` step); it tops out at feet y 163.0 (about 460 ticks
from y 100). The hang strip of attribute 0x3D (x 384.5..406.1, y 179..180, z 64.1) lies beside its top
and the overhead-grip ceilings 0x3C (y 174..214) run from above the platform north-west to (318..338, z 166..187), where
an attribute-0x20 floor (315.8..329.9, y 191.1, z 174.9..189.1) is the grip's entry (port docs/PLAYER_LADDER_ENTRY.md:
0x20 with a probe 40 up hitting 0x3C). On the ladder the stick left / right and Cross at y 160..163 did nothing (the
ladder state's sidestep needs +24C 2 / 3 and a clear side probe, PLAYER_LADDER_CLIMB.md; not reached). The bars at
x 402.5..420, y 118.5..148.5 are overhead class-0x20 strips the player walks under. The bed needs the vaccine, so the
bed [7] was not used. Read the ladder's +24C side rule or the 0x3C grip line before trying again; or skip the vaccine.

**Other ladders (attribute 0x32, C: the grid's nodes).** The pit to D at x 268.5, z 166.5..173.5 (from the pit at
x 258..268 facing +x); D to the y-160 shelf at z 263.5, x 246.5..253.5 (from z 254.5..263.5 facing +z; napalm and recovery
B 0x15AFA0 at (271, 161.1, 277) / (267.4, 160.4, 275.9) on it); the shelf to y 195 at x 273.5, z 289..296 (facing +x).
The pit holds recovery A g[3] (386.5, 55, 234.2), under the booth's east end, and booster A g[9] (232.4, 55, 146), 30
from the pit ladder; creatures there not met.

**Tool changes.** scouts.py `g64_steps`: `ladder:x,z,yaw,N` (to the point, face, Cross until a ladder action, up N
ticks) and `stick:lx,ly,N[,button]`.

**Next (S35 (3), unregistered).** From g66's recharged state (rebuild it: g62's end, the slider [1], the stairs, door
[3], the recharger, 1,471 ticks), door [3] out, the stairs up, the middle room (Triangle if a database page opens), the
west room, the slider [2], the escalators down, the south strip east, x 405 north, then onto the booth from the east
at (391, 243) with charge 48: let 0x829970 run; answer a battery prompt if one shows (next_prompt_yes); expect counter
and flag 0x31 = 0xFF. Then booster A g[9] by the pit ladder if cheap, back up (escalators against their belts or a
switch), the corridor, sub 1's [0] to sub 0 entry 1, launcher C at the slider [3] (columns built after the event have
no child, C), sub 0's [7] to AREA06 entry 3 (D_00810845 bit 4). Split it into segments at the bed room, the booth, and
sub 0.

## 44. Lane GUIDED-42 (2026-11-17): S35 (3) and (4) registered and recorded: g63 (the recharger) and g64 (the booth: counter and flag 0x31 = 0xFF) kept

Marks as section 3 (**C** code, **M** measured).

**S35 (3), the recharger (M).** GUIDED-41's way (section 43) as two beats: `_g65_bedroom` (the entry corridor west
to (121, 281), the slider [1] from (120, 276) facing -z, the stairs (110, 250) (98, 233) (60, 233) (35, 232), south along
x 35, east along z 157 to (122, 156), door [3] from (125.5, 155.5) facing +x) and `_g65_recharge` (to (153, 195), the
recharger [6] from (155, 209.5) facing +z, one Use, the prompt's Yes, its program (about 13 s): charge 0 -> 48; back to
(145, 160) and door [3] out from (138.1, 155.5) facing -x: sub 1 entry 6 (116.8, 123.5, 160.5)). The database page
0x69 did not open on this line (it is on the y-200 level). One step-list scout (`g64_steps`, g65_a) and the straight
scout (`scout g65_s35c --save`, script `g61_run`, arg `_g65_bedroom,_g65_recharge|rock,heal`) from g62's `end.p2s`:
no hit, no creature met.

| Segment (take) | Beats | Straight scout | End |
|---|---|---|---|
| `s35c_area16_recharge` (`g63_area16_recharge`) | `_g65_bedroom`, `_g65_recharge` | about 3,160 ticks, no hit | AREA16 sub 1 entry 6 (116.8, 123.5, 160.5), 50 / 44, charge 48 |

**Recorded.** g63_area16_recharge kept: the dry run (`--tries 1`) reached its end in 3,163 ticks, the take kept try 1,
3,163 ticks (0:52), replay exact at vsync 3163 (canonical blocks, shift -1), `verify` exact. End: AREA16 sub 1 entry 6
(116.8, 123.5, 160.5), 50 / 44, charge 48, recovery B 1, tags 13, shells 7, napalm 4; chain 62 takes, g63 starts at
2:33:45. The recharger's program is a scene event: `timeline.SCENES` ('g63_area16_recharge', 0) 'The bed room charger
refills the battery'.

**The middle room's scene (C + M).** GUIDED-41's "database page 0x69 opens on its own" is not a page: the ui stays
closed and no Cross is pressed. It is 0x824540 (called by the sub-1 object 0x824440 while counter 0x31 is 0): with the
player above y 195 inside the six-point area 0x829600 it starts script 0x829340, which walks the player from (137.3,
216.4) to (170, 200, 202) in the east room (about 630 ticks); at its end counter 0x31 = 1. The booth needs it (0x824690
sets 0xFF at its script's end only with counter 1 or 2), so the line walks into it on purpose (`_g66_middle`).

**The booth's stall (C + M).** With charge 48 the booth's script 0x829970 stops in the same place as GUIDED-41's charge-0
try: no battery prompt, no charge used. The blk PC (node +0x1F8) stays on record 24, op 0x0A sub 3 (wait for the
player's anim-done bit, +0x200 & 0x1000), after record 22 set anim 5 with mode 1. (Corrected in section 46: the rate is
+0x1F4 = 0.5, not +0x1F8, and clip 5 holds, so the wait ends by itself after about 9,236 ticks while Falken's dialogue
plays; it is not a stall.) Cross does nothing there. Record 17 (op 0x13 sub 1) has set the
script-pause gate (spad 0x70003B91), and START skips to the end marker (record 25, op 0x18): the script ends with counter
0x31 = 2 and 0x824690 sets counter and flag 0x31 = 0xFF (measured 1 -> 0xFF, 0 -> 0xFF). Control comes back in the booth
at (360.4, 100.1, 242.1). Idling there drew two lashes (action 0x3E, +12 each: 44 -> 68) about 480 and 800 ticks after
control; the straight line east is blocked, the way out is its north-east side (375, 252), (390, 250), and the stick is
not taken for about 30 ticks after the skip. Whether the rate-0 stall also happens in ordinary play (a different anim
rate left over from before the event) is answered in section 46: there is no stall.

**S35 (4), the booth (M).** Beats `_g66_middle` (the stairs up, (132, 240), (137, 228), south until the scene's action
0x41, then control: (170, 200, 202), counter 0x31 = 1), `_g66_slider2` (the east room south-west through the gap at z
166..177: (162, 195) (158, 180) (156, 174) (146, 171) (135, 168) (128, 145) (128, 133), the slider [2] from (130, 130)
facing +x: (148.5, 200, 130)), `_g66_down` ((170, 114) (190, 113), escalator 1 (191, 128) to (195, 246), escalator 2
(212, 246) (215, 236) to (222, 120), the strip (225, 68) to (380, 70) (the vaccine platform's walls block x 395..415 at
z 65..95), north to (380, 125), (405, 135), x 405 north to (398, 236)) and `_g66_booth` (toward (360, 250) until action
0x41, wait for the PC on record 24, 60 ticks, START, control, 30 ticks, out by (375, 252) (390, 250) (404, 250)). Scouts
g66_a..g66_l (`g64_steps`), the live grid (`g18_grid`, `heightmap.py --walls`), the straight scout `scout g66_s35d
--save` (script `g61_run`, arg `_g66_middle,_g66_slider2,_g66_down,_g66_booth|rock,heal`) from g63's `end.p2s`: no hit,
no infection.

| Segment (take) | Beats | Straight scout | End |
|---|---|---|---|
| `s35d_area16_booth` (`g64_area16_booth`) | `_g66_middle`, `_g66_slider2`, `_g66_down`, `_g66_booth` | 4,426 ticks, no hit | AREA16 sub 1 (413.4, 100, 254.3) on D east of the booth, 50 / 44, charge 48, counter and flag 0x31 = 0xFF |

**Recorded.** g64_area16_booth kept: the dry run (`--tries 1`) reached its end in 4,426 ticks, the take kept try 1,
4,426 ticks (1:13), replay exact at vsync 4426 (canonical blocks, shift -1), `verify` exact. End: AREA16 sub 1 (413.4,
100, 254.3), 50 / 44, charge 48, recovery B 1, tags 13, shells 7, napalm 4, counter and flag 0x31 = 0xFF; chain 63 takes,
g64 starts at 2:34:38. `timeline.SCENES` ('g64_area16_booth', 0) 'The observation booth rides up to the Origin' (the
middle room's scene, about 10.5 s, is under SCENE_MIN_S).

**What failed and why (M).**
- `gogo` straight from the middle room to the west room after the scene: the scene leaves the player in the east room
  (x 150..172); the walls at x 148..150 (z 178..245) and a diagonal wall (152, 164)..(166, 176) leave one gap at z
  166..177.
- The strip east to (405, 70): blocked at x 395.5 by the vaccine platform's walls; go north at x 380 first.
- Cross presses at the booth's stall: nothing (the wait is on the anim bit, not a message).
- Walking out of the booth east at once after the skip: blocked@0 (the stick ignored for about 30 ticks, and the
  straight line east blocked).
- Recovery A g[3] (386.5, 55, 234.2) in the pit: not tried (a wall bug 12A5D0 at (347.6, 55.7, 219) and the breather
  (348.5, 55, 180) are near it; the pit ladder is at x 268.5).

**Tool changes.** segments.py `g65_bedroom`, `g65_recharge`, `S35C`, `s35c_area16_recharge`; `g66_middle`,
`g66_slider2`, `g66_down`, `g66_booth`, `a16_c31`, `A16_BOOTH_WAIT`, `S35D`, `s35d_area16_booth`; PLAN rows g63 / g64;
OBJECTIVES; timeline.py SCENES (g63, 0) and (g64, 0).

**Next (S35 (5), unscouted).** From g64's end (413.4, 100, 254.3): with counter 0x31 = 0xFF the fifteen sub-1 columns
(0x8273F0) count +0x2D4 down and retire their children; look at the column items g[0] recovery A (382.6, 105, 206.6),
g[8] shells, g[1] magazine once the columns have moved (`col` op). Then back up: escalator 2 / 1 against their belts or
a switch [44..46] (each reverses both), the west rooms, the corridor east to sub 1's [0] (sub 0 entry 1), launcher C
at sub 0's slider [3] (columns built after the event start with no child, C), then sub 0's [7] (305, 175, 541) to AREA06
entry 3 (door [48]'s bit 4). The vaccine is the other lane's.

## 45. Lane GUIDED-43 (2026-11-17): S35 (5) the vaccine registered and recorded as g65 (provisional); S35 (6) the bed not started

Marks as section 3 (**C** code, **M** measured). Six step-list scouts (`g64_steps`, g67_a..f) and the straight scout
(`scout g67_s35e --save`, script `g61_run`, arg `_g67_ladder,_g67_vaccine,_g67_exit|rock,heal`) from g64's `end.p2s`.

**Provisional.** While this lane worked, the user decided that the guided run lets story dialogue scenes play instead
of skipping them with START. g64_area16_booth skipped the booth's dialogue, so it is re-recorded, and every take after
it (g65 below) is re-recorded from the new end. The mechanism and the stand points below still hold.

**The vaccine climb (C + M).** The vaccine g[7] (435.6, 150, 95.3) lies on a y-150 platform (x 400..440, z 60..100, west
wall x 400, back wall z 60) with no stair. The 0x3B ladder (face x 376..382, z 61.53, y 100..180.5) and the 0x3D hang
strip beside its top (x 384.48..406.08, y 178.98..179.99, z 64.13, the front of a beam) are a designed pair. The 0x3C
grip line is not needed. Player record 0x8102B0: +5 state, +6 sub-state, +D the no-dismount flag.
- The ladder (C: 0015D4C0, 00180460, 001662D0). Case 0x3B of 0015D4C0 sets +D = 1, so the top has no dismount (that
  needs +D == 0). The climb runs in cycles of +3.0 (001662D0 sub-state 4) and stops with the feet at exactly 163.0;
  the state then stays at +5 0x0C, +6 0x01 (M). Measured: Cross from (379, 66) facing -z gives action 0x15, then 0x17
  about 55 ticks later. With the stick held up, the feet reach 163.0 about 600 ticks after the foot.
- The sidestep (C: 00174FD0, 001662D0 sub-state 1). The stick needs gait D_00810E57 != 0, so it is pushed past 48 from
  centre. Stick right (lx 0xFF) gives quadrant +24C 2. If the side probe 00180600 (9 / 10 / -2) is clear, +6 goes 0x32,
  0x33, then holds at 0x34. Measured: +6 = 0x34 within 8 ticks. Stick right maps to +x here, as in AREA11. +1F0 stays
  0x17 throughout, which is why GUIDED-41 "saw nothing". The row position stays (379, 163, 61.4). The record's
  +0xB0..+0xBB vector moves to (381.9, 174.2, 65.5), so it is not the feet position: the plan's "+B4 = feet" was wrong.
- The reach (C: 001809B0). In 0x34, a fresh Cross edge (D_00810E74) runs a sweep at x + 9, feet + 16, z + 6 -> z - 4
  (mask 7) that must hit the 0x3D strip. It then runs +6 0x46 (+1F0 0x19), the interpolation 0x47, and 0x48 -> +5 = 9
  (the hang, +1F0 0x10). Measured: a 4-tick Cross with the stick still right, with no neutral tick after the sidestep,
  was taken at once. The player moves to (388, 159.5, 65.6) and shows +1F0 0x10 about 24 ticks later.
- The shimmy (C: 001647D0, 0017E7C0, 0017F320). Holding the stick right moves the player about 0.12 per tick (M). It
  stops where centre + 4.5 passes the strip's end, at x 401.68, after about 145 ticks. +6 goes 0x29, then 0x2A while
  the stick is held. Stick up would not pull up, because +D == 1.
- The release and drop (M). On a neutral stick, +6 goes 0x29/0x2A -> 0x31 -> 0x01. From 0x29 this takes about 80
  ticks. A drop pressed during 0x31 is not taken: scout g67_c, with only 40 neutral ticks after a short shimmy, stayed
  hanging. With +6 == 0x01, stick down + Cross gives +1F0 0x13, then 0x0D, then a landing at (401.68, 150, 68.52).
  That is a 9.5 fall, below 0017C580's -14.5 band, so there is no damage (50 -> 50). The landing has about 1.7 to
  spare before the x = 400 edge.
- The take (M). Walk (420, 70), (434, 88). One Use from (434, 89) facing +z: "Got MTS vaccine" (inventory 0x810C60
  changes; HEAL kind 0x20).
- The exit, option A (M). Walk west over the diagonal block (x 410..420, z 80..90, top 146.8, 0x51 slopes), toward
  (415, 84) then (395, 102). The player slides off (+1F0 0x0B, then 0x0F) and lands on D at about (386..397, 100,
  94..102). The drop is about 50 with no damage in four scouts and the take. Option B (the north edge, exactly 50.0,
  a hurt landing) was not needed.
- No wall bugs or generator pads near the ladder foot (`near:80`, `pads`): the nearest pads are at (396, 100, 127.6)
  (kind 2) and the pit (315, 55, 121). No creature met on the line. A leaper (0x13D2D0, slot 168) stays about 30..35
  away on the walk down x 405.

**The column items (M).** With counter 0x31 = 0xFF, the live items are: recovery A g[0] (382.6, 105, 206.6) and g[3]
(386.5, 55, 234.2, in the pit); the magazine g[1] (type 0x10) at (149, 205, 90.8), south of the switch area; shells
g[8] (type 0x11) at (195, 155, 299.2) on B; booster A g[9] (232.4, 55, 146); napalm and recovery B on the y-160 shelf
(g[10] / g[11]). g[0] is not cheap. It stands between two columns (0x8273F0 at (382.7, 100, 176.5) and (382.6, 100,
206.6), +0x2D4 = 0, +0x2E4 = 0), and a calm `take` there was blocked at (398, 193.7). In that time the leaper grabbed
the player (action 0x3C) and took 25 + 12 + 12 + 1: dead (scout g67_f). The take line keeps south of z 110. g[1] and
g[8] lie near S35 (6)'s way up (the switch area and B) but were not tried.

**The switches (M).** These are the live 00826C50 nodes: [44] at (175, 200, 124) in the switch area, [45] at (203, 150,
242) on B between the escalators, and [46] at (227, 100, 117) on D at escalator 2's foot (222, 100, 116.9). Escalator
chain members 0x827030 are at (190.5, 200, 116.5) and (215.5, 150, 243.5). Each switch reverses both escalators
(section 43, C). Using [46] was not scouted: the death in g67_f came first, then the decision above.

**S35 (5), the vaccine (M).** Beats: `_g67_ladder` (x 405 south, (380, 125), (380, 75), the ladder foot (379, 66)
facing -z, then the climb, sidestep, reach, shimmy, release and drop, each step waiting on +5 / +6 or +1F0, not on a
tick count); `_g67_vaccine`; `_g67_exit` (the slide, then (380, 100), settled). The straight scout ran 1,962 ticks with
no hit.

| Segment (take) | Beats | Straight scout | End |
|---|---|---|---|
| `s35e_area16_vaccine` (`g65_area16_vaccine`) | `_g67_ladder`, `_g67_vaccine`, `_g67_exit` | 1,962 ticks, no hit | AREA16 sub 1 D (380.5, 100, 100.3), 50 / 44, charge 48, the vaccine held |

**Recorded (provisional).** g65_area16_vaccine kept. The dry run (`--tries 1`) reached its end in 1,993 ticks (the
first dry run failed only on the end check: the walk ended in action 1, and a settle was added). The take kept try 1:
1,993 ticks (0:33), replay exact at vsync 1993 (canonical blocks, shift -1), `verify` exact. End: AREA16 sub 1 D
(380.5, 100, 100.3), 50 / 44, charge 48, recovery B 1, the MTS vaccine, tags 13, shells 7, napalm 4; chain 64 takes.
The timeline has three beats and the pickup "Got MTS vaccine". It will be re-recorded after the new booth take.

**What failed and why (M).**
- `stick:..,cross` in the scout op: the button names are upper case (`CROSS`).
- The drop after a short shimmy (g67_c): +6 was still 0x31 after 40 neutral ticks. The beat now waits for +6 == 0x01.
- Recovery A g[0] by the columns (g67_f): the approach was blocked, and the leaper's grab killed the calm player.
- The first dry run: the end check needs the player in control (action 0), and the walk ended in action 1.

**S35 (6), the bed: not started.** It stopped at the decision above. The plan for the next lane, from the re-recorded
vaccine take's end (380, 100, 100): (380, 70), (300, 68), (225, 68), (222, 90), (222, 110), then switch [46]. Its Use
point is unscouted: try (221, 117) facing +x, or (227, 111) facing +z. Then ride escalator 2 up (+z after the flip) to
B, and escalator 1 up (-z) to the switch area; magazine g[1] (149, 205, 90.8) is near there. Then the slider [2] west,
the west room, the middle room (no scene: counter 0x31 = 0xFF), the south room, the stairs down, and door [3] from
(125.5, 155.5) facing +x. Then the bed [7] (161, 123.5, 147): Use, and answer the HEALING prompt as `g51_bed` does
(LEFT, Cross): 100 / 0. Section 3.5's save plan ("before S35") does not call for the terminal [5] here. If the
alternative of walking against the belts is wanted, compare it on ticks.

**Tool changes.** segments.py `A16_PLAYER`, `a16_st`, `g67_ladder`, `g67_vaccine`, `g67_exit`, `S35E`,
`s35e_area16_vaccine`; a PLAN row for g65; OBJECTIVES.

## 46. Lane GUIDED-44 (2026-11-17): the booth re-recorded with Falken's dialogue (g64), the vaccine re-recorded (g65); S35 (6) the bed not started

Marks as section 3 (**C** code, **M** measured). The user's decision (2026-11-17): story scenes play out, no START.

**The booth's wait is not a stall (C + M).** Section 44's "the player's anim rate (+0x1F8) is 0.0, the anim never
ends" was wrong. Record 22 of script 0x829970 (op 0x0A sub 1, clip 5, rec +0xC = 0.5): func_001B9A00 writes the
player's +0x1F4 = 0.5 (not +0x1F8). func_0015BA50 (state 4, +5 = 0) advances the clip with anim_advance_time(p,
+0x1F4); +0x1F8 is zeroed by func_00182D70 on every scripted takeover and is not used on this path. Record 24 waits for
+0x200 & 0x1000, which anim_advance_time (0x1C64F0) sets when +0x3C <= 1 and the clip header's +4 is -1 (loop) or -2
(hold); a clip index there would chain (0x4000) and never set it. Record 16 starts MUSIC.DAT cue 56 (Falken's
dialogue). The check (scout `g68_check`, `scouts.g68_booth`, from g63's end): at record 24 the player record shows
+0x2C = 5, +0x2F3 = 2, +4 / +5 = 4 / 0, +0x1F4 = 0.5, +0x3C = 4618.0 falling 0.5 a tick; clip 5's header (bank
D_0028A490[0x96], entry 6) has +4 = -2 (hold). The wait ended by itself 9,236 ticks after record 24 (+0x3C 1.0, 0x1000
set), control came back at (360.4, 98.3, 242.1) with counter and flag 0x31 = 0xFF, 10,557 ticks after action 0x41.
Nothing hit the player during the scene (50 / 44 throughout). No original quirk: START is no longer used.

**S35 (4) re-recorded (M).** `_g66_booth` now waits (pad neutral, budget 11,000) for control with counter and flag 0x31 =
0xFF instead of START. Chain forked back to g63 (`fork g63_area16_recharge`), straight scout `g68_s35d` (same end as
before), then the take. g64_area16_booth kept: dry run and take try 1, 13,535 ticks (3:45), replay exact at vsync 13535
(canonical blocks, shift -1), `verify` exact. End: AREA16 sub 1 (413.4, 100, 254.3), 50 / 44, charge 48, recovery B 1,
tags 13, shells 7, napalm 4, counter and flag 0x31 = 0xFF. `timeline.SCENES` ('g64_area16_booth', 0) "Falken at the
hydraulic booth" (176 s; timeline backfilled, rerun exact).

**The column leaper (M).** With the dialogue played, the take after the booth starts about 140 ticks after the event's
end (the old g64 ended about 470 ticks after it). A leaper (0013D2D0, slot 95) appears on the column top (382.7, 104.9,
176.5) about 120 ticks in (`g68_ec`), wakes as the player walks down x 405, comes down to D and roams x 338..397, z
116..158 (`g68_eg`); it meets the platform slide at the landing. Its attacks: a spit (action 0x3E: -20 health or +20
infection, from up to about 19) and a grab (0x3C, -25). Tries:
- No fight (`g68_ea`): blocked at the landing, then the grab: 25.
- Asleep on the column, walked at to 16, shotgun (`g68_ef`): all 7 shells, nothing taken off (100) until it came down;
  the rifle (R1 + Circle every 8 ticks, `g68_rifle` / `g68_ra`): 100 throughout. Neither weapon touches it on the column top.
- The stance at (405, 130): the worm pad (396, 127.6) lashed (-5), then the grab: 5 left (`g68_ed`). At (380, 95) facing
  +z (`g68_ee`): spit and grab, 5 left.
- Waiting on the platform until it is 50 from the landing (`g68_eh`): it came to the landing anyway and spat from 18.8,
  out of the shotgun's reach: 35 / 84, 1 shell.
- The shotgun stance at once after the landing (`g68_eb`, kept): the grab (-25) and one spit (+20 infection) land, then
  three hits of 42 kill it: 25 / 64, shells 4.

**S35 (5) re-recorded (M).** `_g67_exit` is the kept line above (`leaper_fight` when a leaper is within 40 of the
landing); the segment's floor is (20, 70) since the bed (S35 (6)) restores 100 / 0 next. g65_area16_vaccine kept: dry
run and take try 1, 3,027 ticks (0:50), replay exact at vsync 3027, `verify` exact. End: AREA16 sub 1 D (372.4, 100,
93.0), 25 / 64, charge 48, recovery B 1, the MTS vaccine, tags 13, shells 4, napalm 4; the leaper dead; chain 64 takes,
g65 starts at 2:38:23. Timeline: "Got MTS vaccine", fight "The leaper at the platform's foot" / "The leaper down"
(`timeline.FIGHTS['_g67_exit']`). The old g64 / g65 were deleted (checked remover) after their replacements verified.

**Other leapers (M).** At g65's end four more leapers sit on column tops: (370, 104.9, 294.1) on D's north part, (165.5,
154.9, 299.2) and (225, 154.9, 299.1) on B by the shells g[8] (195, 155, 299.2), and (205, 204.9, 349.1). Skip g[8];
keep the escalator line at z <= 250 on B.

**S35 (6), the bed: not started (context budget).** Plan unchanged from section 45, from g65's end (372.4, 100, 93.0):
(380, 70) or straight west along the south strip, (225, 68), (222, 90), (222, 110), switch [46] at (227, 100, 117) (Use
point unscouted: (221, 117) facing +x or (227, 111) facing +z; or walk against the belts: 0x827030 moves the player's z
by only 1/6 a tick, so walking up against a belt may cost less than the switch: compare); escalator 2 up to B (stay
south of z 250), escalator 1 up to the switch area, slider [2] west (from the east side: Use point unscouted, about
(144, 130) facing -x), the west room, the middle room (no scene: counter 0x31 = 0xFF), the south room, the stairs down,
door [3] from (125.5, 155.5) facing +x, the bed [7] (161, 123.5, 147): Use, LEFT, Cross as `g51_bed`: 100 / 0.

**Tool changes.** segments.py `A16_BOOTH_WAIT` comment, `g66_booth` (no START), `s35d` text, `g67_exit` (the landing
fight), `s35e` text and floor, OBJECTIVES `_g67_exit`; scouts.py `g68_booth` (the booth check), `g68_rifle`;
timeline.py SCENES (g64, 0), FIGHTS `_g67_exit`.

## 47. Lane GUIDED-45 (2026-11-17): S35 (6) the bed (g66) and S35 (7) out of AREA16 to AREA06 (g67) recorded; launcher C taken

Marks as section 3 (**C** code, **M** measured). Scouts `scouts.g69_steps` (new: g64_steps plus `heal`, `cgo` a calm
walk, `cwatch`, `rf` the rifle, `sg` / `lfl` the shotgun stance at the nearest large creature / leaper; the large
creatures logged after every step) g69_a..i, g70_a..c, and two straight scouts.

**Two large creatures (0012E3A0, 150 HP) in sub 1 (M).** With counter 0x31 = 0xFF the columns have dropped them: one on
D's south strip by (257, 82) (awake: it walks at the player and stood in the line at x 285), one in the switch area by
(160, 107) (it stayed 22..30 away and never attacked). A guarded walk (the monitor's `evade`) stepped back into the
strip creature's bite: 25 -> 0 (g69_a). Calm walks pass both with no hit (g69_d, g69_f); the strip creature blocks the
line at x 285 for about 200 ticks and is walked round by z 74.
- Recovery B heals 25 -> 100 (g69_c, about 590 ticks with the status page); not needed, kept for bosses.
- Escalator 2 is walked up against its belt in 78 ticks (no switch [46]); escalator 1 carries the player toward its top
  (its belt runs -z here). The B shells g[8] and the shelf items were not tried (the shelf (y 160) and B are walled
  apart, x 235 / 241; the y-195 platform beside it is a dead end).
- The slider [2] from the east: Use from (143.5, 130) facing -x: the west room (124.5, 200, 130).

**The bed [7] (C + M).** 00159620 sets +8 = 5: 00183EF0 archetype 5 is only XZ within 14 of the bed's +0xB0 point (161,
147) and |dy| <= 4, no facing test. The bed faces -x (rot y -1.571) and is long in x: the walk stops at x 140 on its
west (21 from the centre: no Use) and at z 158 on its north (11.4: Use works). `face_c` / `settle_clips` wait for clips 0
or 20 and at 25 health the player stands in clip 10, so the beat faces with `a13_face`. The HEALING prompt as
`g51_bed` (LEFT, Cross): 25 / 64 -> 100 / 0, the vaccine spent.

**The column leaper over the entry corridor (M).** The leaper on the column top (205, 204.9, 349.1) comes down at a
player walking z 326 (grab -25, spits; g70_a try 1: 75 / 40, blocked). The shotgun stance (`leaper_fight`) fired three
shells while it was still on the column top (|dy| 4.9 passes its 5 test; column tops take no hits) and then ran out
(58 HP left). Walking at z 320 (the corridor's south edge is about z 310: at z 313 a grab threw the player down onto B)
passes it with no hit.

**Launcher C (C + M): taken.** Sub 0 is rebuilt on the load after counter 0x31 = 0xFF, so the machine [9]'s column
(0x8273F0 at (445, 200, 167)) starts with no child (`col`: +0x2E8 0, nothing else) and the item is reachable: one Use
from (445, 181) facing -z, "Got missile launcher C". The curtains (001C1030) are back after the load and are cut again;
the pod strikes three times (-5 each) and two tendril lashes add infection (+12 by (354, 322), +5 at the worm pad's box).

**Door [48]'s bit (M).** D_00810845 was 0xAD at g66's end and 0xBD after the AREA06 load: bit 4 is set by AREA06's
0x825E20 / script 0x8276C0, which plays as a 26 s scene on arrival (`timeline.SCENES` ('g67_area16_out', 0)).

**Not used.** The rifle refill [4] (rifle full) and the save terminal [5] (section 3.5's save plan does not call for
one here); the magazine g[1] on the switch-area column (by the creature).

| Segment (take) | Beats | Result |
|---|---|---|
| `s35f_area16_bed` (`g66_area16_bed`) | `_g69_strip`, `_g69_slider2`, `_g69_bedroom`, `_g69_bed` | dry run and take try 1: 3,259 ticks (0:54), replay exact at vsync 3259 (canonical blocks), `verify` exact; end the bed room (165, 123.5, 158), 100 / 0, charge 48, recovery B 1, tags 13, shells 4, napalm 4; no hit |
| `s35g_area16_out` (`g67_area16_out`) | `_g70_up`, `_g70_launcher`, `_g70_out` | dry run and take try 1: 6,931 ticks (1:55), replay exact at vsync 6931 (canonical blocks), `verify` exact; end AREA06 sub 1 entry 3 (-240, 19.09, -788.5), 85 / 17, charge 48, recovery B 1, missile launcher C, tags 13, shells 4, napalm 4, rifle full; D_00810845 bit 4 set |

Chain 66 takes; g67 starts at 2:40:08.

**What failed and why (M).**
- g69_a: the guarded walk on the strip: the large creature's bite at 25 health (death).
- The bed from the north with `face_c`: the clip-0/20 settle timed out at 25 health (clip 10); from the west: 21 from the
  centre, out of archetype 5's 14.
- g70_a: z 326 in the entry corridor: the leaper's grab; z 313: thrown onto B; the shotgun stance: shells spent on the
  column top.
- g70_b (first): the corridor's curtains are back after the load (blocked at x 342, then bugs to infection 100 while
  the scout idled).

**Next (S36, unscouted).** From g67's end, AREA06 sub 1 entry 3 (the pit): east out of the pit (section 40's beam line
reversed or the pit's east side; read the sub-1 grid first), AREA06 -> AREA01 -> AREA22 -> AREA04 sub 1: the tag-11
loop by the lift [57] and back, door [48] (bit 4 now set), AREA20: dog tag 8 before [32]. Infection 17: plan a booster
or bed before AREA20.

**Tool changes.** segments.py `g69_strip`, `g69_slider2`, `g69_bedroom`, `A16_BED`, `g69_bed`, `S35F`, `g70_up`,
`g70_launcher`, `g70_out`, `S35G`, segments `s35f_area16_bed`, `s35g_area16_out`, PLAN rows g66 / g67, OBJECTIVES;
scouts.py `g69_big`, `g69_steps`; timeline.py SCENES ('g67_area16_out', 0).


## 48. Lane GUIDED-46 (2026-11-17): S36 (1) out of the AREA06 pit (g68) and S36 (2) AREA01 -> AREA22 -> AREA04 sub 1 (g69) recorded

Marks as section 3 (**C** code, **M** measured). Scouts: `scouts.g71_steps` (g69_steps plus `take`, `rjump`, `arcs`,
`calm`), `g71_jumplog` (the catwalk jump with per-tick rows and the gunner / tendril nodes), `g61_run`; the live grid
from g67's end (`g18_grid` + heightmap.py; scratch, deleted).

**The way out of the pit (C: the live grid and AREA06's sub-1 placement table; M).**
- The west ramp (x -300..-257, z -769..-751, 45 degrees) is surface 0x35 (a drive surface, class 0x40; the port's
  SEVENTH_LEVEL_ROUTE.md calls it the slide into the pit) between 0x50 railings. Walked up against its drive from
  (-256, -760) it reaches the west floor (y 60) in about 100 ticks, no hit, the arcs quiet on this line.
- The room's south wall has an attribute-0x32 ladder (x -345..-338, z -681.4, y 60..85). Climbing with the stick held
  ends in action 0x18 at y 69. The stick released, then a half stick north for about 10 ticks steps onto the roof (y 85,
  railed at y 85..93). Holding the stick at 0x18 does not move the player, and a walk started straight from 0x18
  reads as blocked.
- The catwalk (attribute 0x03, y 100.4, x -300.5..-210.9, z -645.5..-625.2, 0x51 side walls up to x -179.9) starts just
  east of the roof's railing: a ledge climb facing +x from (-305, -635) (rise 15.4) lands on it at (-298.5, 100.4).
  It holds the MTS vaccine (0015AFA0 type 0x20, (-238.5, 100.8, -630.3)), taken from its west side facing +x, and a
  striker (-278.5, 100.4, -635.3) that did not strike.
- From its east end a running jump (Cross at x > -214) clears the east railing (x -179.4, top y 70): the player lands
  at about x -172.4, y 60. Air steering does nothing; the side walls keep the line inside z -641.4..-628.
- The landing's stun (action 0x0F) lasts about 45 ticks. Released, the player stays put. Held, the stick slides the
  player on east about 14 units.
- The gunner (0x147390) stands at (-169.8, 60, -657.6). A landing at z -641.7 (16 from it) drew its hold (action 0x3C)
  about 67 ticks later in every try: -20 health, +40 infection (85 / 17 -> 65 / 57). The monitor's rock did not
  shorten it. A landing at z -628 (29 away) draws nothing. What looked like a tendril lash in the first tries was this
  hold: the breather pad (-168.25, -632), kind 3, sits beside the landing, but the jump never stays long enough to
  open it.
- Then east between the block (z -620) and the cable bundle, south at x -140 (30 from the gunner), door [4] from
  (-115, -674.5) facing +x: AREA01 sub 1 entry 7 (-84.4, 60, -670.3).

**AREA01 -> AREA22 -> AREA04 (M).** S09's beats a01v_00_catwalk_east, a01v_01_gap_jump, a01v_02_door18 and
a22b_00_to_door7 play unchanged on these loads. a22b_01_door6 reaches door [6], but this load gives AREA04 **sub 1**
entry 1, and that beat checks for sub 0. `_g72_door6` is the same walk with a sub-1 check. No hit; AREA04's bugs were
not met (the arrival is on the upper level at y 54.9). AREA22's g[3..5] pickups are not on this line and were not
tried.

| Segment (take) | Beats | Result |
|---|---|---|
| `s36a_area06_area01` (`g68_area06_area01`) | `_g71_ramp`, `_g71_roof`, `_g71_catwalk`, `_g71_door4` | straight scout, dry run and take try 1: 3,169 ticks (0:52), replay exact at vsync 3169 (canonical blocks), `verify` exact; end AREA01 sub 1 entry 7 (-84.4, 60, -670.3), 85 / 17, charge 48, MTS vaccine 1, recovery B 1, tags 13, shells 4, napalm 4; no hit |
| `s36b_area01_area04` (`g69_area01_area04`) | `a01v_00_catwalk_east`, `a01v_01_gap_jump`, `a01v_02_door18`, `a22b_00_to_door7`, `_g72_door6` | straight scout, dry run and take try 1: 3,545 ticks (0:59), replay exact at vsync 3545 (canonical blocks), `verify` exact; end AREA04 sub 1 entry 1 (545.5, 54.9, 384.9), 85 / 17, charge 48, MTS vaccine 1, recovery B 1, tags 13, shells 4, napalm 4; no hit |

Chain 68 takes; g69 starts at 2:42:57. No scene of 12 s or more in either take (no SCENES label).

**What failed and why (M).**
- A walk started straight from the ladder's top (action 0x18) is blocked. Release the stick first, then a half stick
  north.
- The jump along z -640 (s36_d, s36_f..s36_i): the gunner's hold about 67 ticks after the landing. Running away
  during the stun, or toward the south, does not help, because the hold's timing is fixed and south is toward the
  gunner.
- The first east-floor line south of the bundle passed 38.8 from the gunner and took its ranged hit (-15).
- `run_jump` settles with the stick held through action 0x0D, which slides the landing east. The new beat releases
  the stick at the landing.

**AREA04 sub 1 at the arrival (M: g17_items).** Recovery A 0x1E (481.5, 15.3, 314.8), MTS vaccine 0x20 (504.4,
15.2, 356.6) and magazines (479.1, 15.1, 372.8) lie on the lower floor (y 15); item 0x4A (557.7, 54.9, 299.1) lies on
the upper level.

**Next (S37, unscouted).** From AREA04 sub 1 entry 1 (545.5, 54.9, 384.9):
1. South along the east balcony (g25 / `_g60_balcony`'s line, reversed where it applies) to the lift [57].
2. The tag-11 loop. Section 38 has the facts:
   - the lift [57] to AREA13;
   - the south roof (a13d: the stair, the ladders, the running jump);
   - door [20] and the hatch [63];
   - the AREA19 platform's bugs (six 0x12A5D0);
   - dog tag 11 at (1071.1, 190.2, 990.8);
   - entry 10's ladder up;
   - AREA13 back to the lift.
3. Door [48] (D_00810845 bit 4 is set).
4. AREA20: dog tag 8 before [32].

Infection is 17, with a vaccine and recovery B held. Use the vaccine at the next bed. Re-plan before AREA20 if
infection passes 60.

**Tool changes.** segments.py: `G71_*`, `g71_ramp`, `g71_roof`, `g71_catwalk`, `g71_door4`, `S36A`, `g72_door6`,
`S36B`, segments `s36a_area06_area01` and `s36b_area01_area04`, PLAN rows g68 / g69, OBJECTIVES. scouts.py: `g71_steps`,
`g71_jumplog`.


## 49. Lane GUIDED-47 (2026-11-17): S37 (1) AREA04 -> AREA13 door [20] recorded (g70); S37 (2) the tag-11 loop registered, not kept

Marks as section 3 (**C** code, **M** measured). Scouts: `scouts.g71_steps` with new ops `rb` (route or EXTRA beats by
name, guarded), `blog` (the bugs within R every N ticks), `rk` / `sk` (`segments.rifle_bugs`: the rifle or the shotgun at
the nearest bug); the live pool; heightmap.py on AREA19 sub 0's EMCL (scratch, deleted).

**AREA04 sub 1's lower floor: not taken (M).** Recovery A (481.5, 314.8), the MTS vaccine (504.4, 356.6) and the
magazines (479.1, 372.8) lie on the hall floor (y 15), closed from the east balcony (the 0x50 railing at x 533.5, section
19) and guarded by the leaper, a pad and the gunner (section 19's drop scout ended at 60 / 100). No cheap way down and back
up to the lift [57] was found; they fit a later bed trip (the hall floor -> the slider [41] -> AREA02, the bed [0]). Item
0x4A at (557.7, 54.9, 299.1) on the balcony is a family-2 record (not a pickup the walk takes) and was left.

**S37 (1): AREA04 sub 1 entry 1 -> AREA13 entry 5 (M).**
- The east balcony north (g29_door43's line reversed), the lift [57] with g25_lift57's two button Uses: AREA13 entry 0.
- Doors [8] and [14] as g26_doors (the scenes are over): entry 8 outdoors.
- The roof ladder (723.7, 1199) from entry 8 by (740, 1150), (770, 1180), (770, 1190), (740, 1180), (728, 1195). A walk
  toward (735, 1170) is blocked at (702.5, 1155.7). Outdoors a settled player plays the cold clip 20 and a Cross is not
  taken (three straight scouts at z 1197.6..1197.9): the beat pushes half stick into the ladder and presses Cross every
  10 ticks until action 0x15 / 0x17.
- The roof, the walkway, [44]'s platform, the fallen boom and the slope (a13c_01 / 05 / 06's lines; [7]'s scene is over):
  the south yard (637, 154, 891). TWELFTH a13d_00..06 unchanged: the stair, the ladders, the running jump, door [20]:
  entry 5 (1064, 160, 872). One -5 hit on the way; the [7] beasts were seen at about 48, not met.

**S37 (2): the hatch [63] and dog tag 11 (M, C: FINDINGS "bug brain", section 29.2).**
- The hatch [63] (0x826850 at (1081, 160, 845)) stays open (state 2) since g10. Its Use point (1071.5, 844.9) facing +x
  gives the ladder and AREA19 sub 0 entry 10. [7]'s arrival scripts ran on the first visit only: the player is left on
  the ladder at y 238 (action 0x17), and the stick down reaches the foot (1086.5, 185, 845). The area bytes change before
  the player is placed (the AREA13 position still reads for a few ticks), so the wait checks y > 200 on a ladder action.
- a19b_01_ledge (the x-1097.5 shuffle, about 500 ticks, and the ledge climb at (1092, 955.5)) passes unchanged in the
  iteration scouts.
- **The bugs (0012A5D0) here are variant B, 30 HP.** The light melee does 3 a hit: the monitor's 88 swings killed none
  and 7 bites took 17 -> 100 (s37_b3). The rifle's rounds pass over them (26 rounds at 5 units, no damage, s37_b6), and so
  do three shotgun shells (s37_b9; GUIDED-19 saw the same in AREA18). Each bite (action 0x3E) is +12 infection. They climb
  walls (y 150 -> 190) and hang on the platform's south face near the climb point. One (slot 27, home (1080.5, 971.6))
  wakes about 190 ticks after the landing in these scouts, and closes on the player at about 0.2 a tick.
- **The tag take that works (s37_b11): a half-stick walk toward (1073.5, 990.8) pressing Cross every 8 ticks from x
  1077.5.** A full-stick press is a running jump off the west edge (s37_b7). A settle, a turn and a press took 40 ticks
  and was not taken (s37_b10). The take program (action 0x41) lasts about 160 ticks, and the bug waits at about 11.
  Control returns, and it bites within 15 ticks (+12) whether the player stands or walks off.
- **The way back.** The ledge strip is flat only at x >= 1096 (heightmap: x 1088..1092 slope down to the y-150 floor),
  so a line from the drop at (1093, 951) toward (1098, 946) slid the player off onto y 150 (-10, s37_b12 / b13). The
  written return drops onto the step at x 1094, turns east to (1098, 953) first, then goes south along x 1098, along the
  y-170 strip, with a ledge climb facing -z onto the entry-10 platform and the ladder up facing -x. **It is not scouted
  to its end.** The heightmap also shows a floor way round: the y-150 floor's west ramp (x 1040..1052, z 864..884) rises
  to the y-170 floor at z <= 860, which leads to the entry-10 platform. Its pads are at (1051.7, 847.4), (1077.9, 868.3),
  (1069, 902.4) and (1055.2, 933.6).
- **Straight scout from g70's end: failed.** On the chain's own timing the bugs gathered at the ledge climb point:
  three bites at (1095..1096, 170, 950..956) during a19b_01's climb tries (17 -> 53), a fall to y 150 (-10) and 'no
  ledge climb'. The iteration states (s37_a3 / a4, saved off the chain's timeline) had the bugs elsewhere, so their
  results do not carry over. No s37b take was made.

| Segment (take) | Beats | Result |
|---|---|---|
| `s37a_area04_area13` (`g70_area04_area13`) | `_g73_lift57`, `_g73_out`, `_g73_boom`, `a13d_00_stair` .. `a13d_06_door20` | straight scout, dry run and take try 1: 9,025 ticks (2:30), replay exact at vsync 9025 (canonical blocks), `verify` exact; end AREA13 entry 5 (1064, 160, 872), 80 / 17, charge 48, MTS vaccine 1, recovery B 1, launcher C, tags 13, shells 4, napalm 4; SCENES ('g70_area04_area13', 0) 'The lift ride up to the Front of Compound' (14.4 s, backfilled with --force) |
| `s37b_area19_tag11` (`g71_area19_tag11`, PLAN row) | `_g73_hatch63`, `a19b_01_ledge`, `_g73_tag11`, `_g73_back` | registered; straight scout fails at the ledge climb (bugs); not recorded |

Chain 70 takes, ending at g70 (2:46:27 over 160 chapters).

**Next (S37 (2) again), from g70's end.**
1. Do not climb at a19b_01's point while bugs hang there. Either wait on the ledge at a distance with `blog` until the
   south face is clear, or take the floor way: from the ladder's foot down to the y-170 floor, west and the ramp down to
   y 150, then a climb onto the y-190 platform's west or south face. The platform's west edge (x 1056) is a 40-unit face,
   so a climb must be found.
2. Take the tag with `_g73_tag11`'s walk-press. Expect one bite after the take (+12); the planned budget is two bites
   (17 -> 41), and if it goes over 60, a bed before AREA20.
3. Run `_g73_back` to its end (not yet seen), or the floor way back.
4. Then S37 (3): AREA13 entry 7 back to the lift [10] (AREA04 entry 7) by door [20] and the south roof reversed (not
   read: the running jump west and the ladders up), door [48], AREA20 and tag 8.

Nothing kills these bugs that the run holds now, except perhaps the flamethrower (10 a hit with the burn bit; not tried,
and its selection in the equipment page is not scripted). The orchestrator decides whether a flame attempt is worth
napalm.

**Tool changes.** segments.py: `g73_lift57`, `g73_out`, `g73_boom`, `g73_hatch63`, `g73_ladder_foot`, `g73_tag11`,
`g73_back`, `BUGS`, `rifle_bugs`, `S37A`, `S37B`, segments `s37a_area04_area13` and `s37b_area19_tag11`, PLAN rows g70 /
g71, OBJECTIVES. scouts.py: `g71_steps` ops `rb`, `blog`, `rk`, `sk`. timeline.py: the g70 SCENES label.

## 50. Lane GUIDED-48 (2026-11-17): why the bugs took no damage (the heavy stab kills them); S37 (2) the tag-11 loop recorded (g71), dog tag 11 held

Marks as section 3 (**C** code, **M** measured). Scouts: `scouts.g74_steps` (ops `bugs`, `vol`, `r2`, `stab`, `rbs`,
`gidle`, `climb`, `dwalk`, `idle`; everything else goes to `g71_steps`) from `scout --save-exact` states built on g70's
end along the straight line (s48_foot at the ladder's foot, s48_plat on the platform), and `g17_run` for the straight
scout of the whole segment. All scratch, deleted.

**The bugs' hit intake (C, then M).**
- 0012A5D0's only hurt trigger is the mailbox +0x36, polled every active tick by 00128B80; 00129FC0 subtracts its low
  byte from HP +0x34 (30 for variant B). Nothing in the brain makes it invulnerable: no wall, hang or burrow state
  skips the poll (state 1 runs it after 001B17A0 in every sub-phase), and the hit volume is there: every bug carries a
  volume list at +0x58 whose first record's channel-0x20 filter byte is set, so the bullet and lock rays (mask 0x20)
  can hit it (M, `vol`).
- **Firearms:** the R1 stance's lock (00185A10) is a ray down the barrel, and the barrel stays level unless the stick
  pitches it. A bug is about 2 units tall on the floor or on a wall below the gun, so the level ray never meets it: E0
  (0x8106E0) stayed 0 through the R2 and R1 tries, and the rounds fly over (GUIDED-47's 26 rounds). In the R2 stance the
  stick pitches the gun about 0.002 a tick (dir y -0.01 -> -0.63 in 300 ticks, ly 64; ly 192 pitches up), far too slow
  for a bug that closes at 0.15..0.2 a tick, and 00199220's screen box (66 x 45 around the centre) does not reach a bug
  below the level line. On the 0x39 ledge (action 0x2F, the wall shuffle) no stance is entered at all (gun dir 0).
- **Melee:** the light combo (001735C0, Circle) writes 3 a hit through the player's melee link, and
  a landed hit ends the combo; a 30-HP bug needs ten, and it bites (+12) between them. **The heavy stab (Square,
  unarmed: mode 0x22, 00173E60) writes 15 (0x100F seen in the mailbox), and two kill a variant-B bug** (M, `stab`: bug
  26 at 5 units, 30 -> 15 -> 0 in three presses, no bite). GUIDED-47's `sk` op pressed Square with R1 held (the armed
  stance), which is not the stab.
- **Waking (C, 00128640):** within 70 (3D) a bug picks the approach, the pounce or the bite lunge (30.1 / 60.1 bands,
  00128600's roll); the gates are the selector 0x70003B8D, the fade and player context 0x28 (not reached on foot).
  Killed bugs with sub+0xE0 set respawn at home (state 3 -> 4) once the player is more than 80 away; AREA19's six have
  it clear, the two far ones (slots 23 / 24) set.

**The fix (tools).** threats.py: a monitor action `stab` (allow set): a bug (0012A5D0) within reach gets up to three
heavy stabs (Square, 40 ticks each) instead of the light melee; `melee()` takes the button, swings and wait. s37b's
guard is now {'rock', 'stab', 'heal'}. segments.py: `g73_back`'s ladder up releases the stick when the area bytes
change (a13d_ladder_up's wait for control above the foot never ends at a ladder whose top is another area: the stick
held up walked the player into the hatch room's wall); the duplicate GUIDED-47 block (a second `BUGS`, `rifle_bugs`,
`g73_tag11` and an older `g73_back` that overrode the newer one) removed.

**What was tried (M).**
- The y-150 floor way: the ramp at x 1038..1054 down, then east at z 955 toward the step: blocked at x 1068.5 by a
  wall the EMCL floors do not show (the step's ramp starts at y 160.9 at x 1074); no ledge climb there. Dropped.
- R2 at bug 26 from the y-170 floor edge (46 away, 20 below): no lock, no hit (above). Dropped.
- a19b_01 unchanged with the monitor's stab: the shuffle and the ledge climb passed with no bite (bugs 26 and 27
  stabbed down on the way, three rocks), 80 / 17 on the platform. Then `_g73_tag11` and `_g73_back` calm: no bite.

| Segment (take) | Beats | Result |
|---|---|---|
| `s37b_area19_tag11` (`g71_area19_tag11`) | `_g73_hatch63`, `a19b_01_ledge`, `_g73_tag11`, `_g73_back` (guard rock, stab, heal) | straight scout from g70's end, dry run and take try 1: 5,880 ticks (1:38), replay exact at vsync 5880 (canonical blocks), `verify` exact; end AREA13 entry 7 (1070.1, 160, 844.9), 80 / 17, charge 48, **dog tag 11 taken (tags 14)**, MTS vaccine 1, recovery B 1, launcher C, shells 4, napalm 4, rifle full; no bite in the whole loop |

The chain ends at g71.

**Next (S37 (3)), from g71's end (AREA13 entry 7, the hatch room).** Back to the lift [10] (AREA04 entry 7): door [20]
to the south yard, then TWELFTH's south roof reversed (a13d_06 .. a13d_00: the running jump west and the ladders up are
not read in that direction), then door [48], AREA20 and tag 8. Use the `stab` guard wherever bugs (0012A5D0) are met.

## 51. Lane GUIDED-49 (2026-11-17): S37 (3) back to the lift [10] (g72) and S38 (1) door [48] into AREA20 (g73)

Marks as section 3 (**C** code, **M** measured). Scouts: `scouts.g17_run` / `g74_steps` (`rbs`, `dwalk`, `cgo`, `tr`,
`png`, `near`, `items`) from `scout --save-exact` states built on g71's and g72's ends along the straight line;
heightmap.py on the port's AREA13 sub 0 and AREA04 sub 1 EMCLs, plus a scratch wall lister over the same EMCL
(vertical polygons in a box: x / z / y extents and attribute; nothing printed beyond extents). All scratch, deleted.

**S37 (3): AREA13 entry 7 -> the lift [10] (M).** TWELFTH's south roof reverses as read from the floors:
- Door [20] from inside: Use at (1064, 881) facing +z gives entry 10 (1064, 160, 889).
- The ladder at z 836.4: the foot floor (x 1016.2..1027.6, z 836.4..845.4, y 176.5), up facing -z. The second
  block's east-face ladder (x 991.4) from (994, 810), up facing -x onto its top (y 281).
- **The running jump west** mirrors a13d_03: from (984, 820) facing -x, Cross once x < 968 (the block ends at 960;
  a13d_03 pressed at 914.1 and landed 60 on). It landed at (902.1, 280, 813) on the first block's top. Dropping off
  the second block's west face into the y-240 gap was not needed.
- The first block's west ladder from its top floor (893, 831), and the ladder at x 798.5 from (802, 819.3); both go
  down facing -x. Then a13d_00 reversed: the upper flight west, the lower flight east, south and west through the
  south region.
- ELEVENTH's slope and the fallen boom reverse as walked (the boom is a cell, not in the EMCL). The boom's top ends
  at (815.3, 211.4, 1137.6), where a walk to (812, 1135) was blocked, so the line goes on to (810, 1145), then to
  [44]'s platform and up the walkway to the roof. The roof ladder goes down from its top floor (723.7, 1213) facing -z.
- Straight lines west from the ladder's foot were blocked at (719.5, 1169.9) and at (728.2, 1156.1); g73_boom's line
  from entry 8, reversed, works.
- Then the button [15], door [8] (a13b_03) and `_g28_lift10`: AREA04 sub 1 entry 7.
- Two -5 sentry hits (0x824BB0 on the hatch room's roof) at the z-836.4 ladder's foot. Beasts were seen at about 47
  in the south region, not met. A lobby bug grabbed once (rock, stab), with no bite.

**S38 (1): AREA04 sub 1 entry 7 -> door [48] -> AREA20 (C: WORLD_GRAPH AREA04; M).**
- **A radio dialogue plays out of the lift car** (new after AREA16's event). At (550.8, 250.2) the player is placed
  at (552.5, 262) under action 0x41, and the lines wait for Cross: one line stayed up for 900 ticks. Its hint is the
  way to the dock through the storage's security room. It is advanced with Cross every 120 ticks (`a17_scene`
  gained an `every` argument, default 40) and lasts about 1,050 ticks. It is not skipped.
- Door [48] (001BC350 model 0x15 at (560.5, 14.9, 153), id 4|0x80, bit 4 set) stands in the room under the
  balcony's south end. Its walls (EMCL): x 502.5 / 560, z 140 / 193, y 15..55. The room has a column at x 522..536,
  z 140..173, with a gap at z 173..186.
- It is entered by door [46] (001BC350 model 0x15 at (501.5, 14.9, 162), a room move with bit 3 set) from the hall
  floor west of it. Door [46] gives entry 4 (516.5, 14.9, 157).
- The balcony is railed off from the pillar ledge (0x50 at x 529.8..533.5, z 170..217.5; walks stopped at (538.3,
  198.7), (537.8, 200.4) and (537.8, 175.1)). But the room's roof (z 140..166) joins them: g25_lift57's line reversed
  is (552, 200), (545, 168), (530, 164), (515, 172).
- At stick 0.6 the player caught the west edge and hung (action 0x11). A full-stick run off the west face (x 499.5)
  lands at (482.8, 15, 174.3) with no fall cost.
- **The first scout cost 70 -> 10 and infection 17 -> 77.** `_g26_use`'s Use point (496.5, 162) lay inside the
  wall's stop (the player halts at x 495.0), so each try pushed 200 ticks while the gunner (-15) and the leaper
  (-15 a leap, +20 a spit) closed in.
- With the Use point at (494, 162), the door is taken at once. The take crosses the floor in about 90 ticks with no
  hit.
- In the room, round the column by (519, 178), (535, 180), (550, 165), then [48] from (555, 150.9) facing +x.
- AREA20's arrival walks the player from door [2] to (94, 190, 104) and holds him about 2,000 ticks. It ends by
  itself.

| Segment (take) | Beats | Result |
|---|---|---|
| `s37c_area13_area04` (`g72_area13_area04`) | `_g74_door20`, `_g74_roof_up`, `_g74_jump_west`, `_g74_roof_down`, `_g74_stair_down`, `_g74_boom_up`, `_g74_ladder_down`, `_g74_button15`, `a13b_03_door8`, `_g28_lift10` (guard rock, stab, melee, shoot, heal) | straight scout, dry run and take try 1: 10,236 ticks (2:50), replay exact at vsync 10236 (canonical blocks), `verify` exact; end AREA04 sub 1 entry 7 (570.7, 54.9, 244.6), 70 / 17, charge 48, tags 14, MTS vaccine 1, recovery B 1, launcher C, shells 4, napalm 4, rifle full |
| `s38a_area04_area20` (`g73_area04_area20`) | `_g75_door48` (same guard) | straight scout, dry run and take try 1: 4,540 ticks (1:15), replay exact at vsync 4540 (canonical blocks), `verify` exact; end AREA20 entry 0 (94, 190, 104), 70 / 17, charge 48, tags 14, MTS vaccine 1, recovery B 1, launcher C, shells 4, napalm 4, rifle full; no hit; the radio dialogue and AREA20's arrival played in full |

Chain 73 takes, ending at g73 (2:52:10).

**AREA20 at the arrival (M, the live pool).**
- Dog tag 8: the pickup 0015AFA0 at (27.7, 90.8, 231.2), on the y-90 floor 100 below the arrival.
- On that floor: a gunner (00147390) at (81.1, 92.4, 236.2), four bugs (0012A5D0) at x 78..106, z 235..285, pods
  (001BECC0) at (75, 125), (75, 155), (105, 129.3), (115, 104), (76.4, 291.3), and generator pads at (96, 282.9),
  (101.2, 306.1), (98, 393.4).
- Four more bugs at y 153..170 (x 60..117, z 323..345), and a flyer (001383C0) at (110.3, 150.1, 288.4).
- 0015AFA0 pickups: two on a y-130 level near the arrival, (74.6, 82.3) and (65.8, 73.9). Two more at (60.1, 107.8,
  292) and (115.1, 150.1, 327.5).
- 00219550 records at (165.2, 90.5, 125.6), (63.2, 90, 359.6), (195.2, 143, 114.4), (84, 130, 72.9) and (56.7, 90.1,
  277.7).
- [32] (0x8239B0) at (224, 85, 238). Door [2] (back to AREA04 entry 5) at (80, 190, 68.8).

**Next (S38 (2), tag 8), from g73's end.**
1. Copy the live grid (`scouts.g18_grid`; no AREA20 EMCL is exported) and read the way down from y 190 (the y-130
   level, then y 90) with heightmap.py on grid.bin.
2. Plan the walk to (27.7, 231.2) west of the gunner. Kill bugs with the `stab` guard. The gunner is 180 HP (evade);
   a leaper-style ambush does not apply.
3. Take the y-130 recovery items on the way if cheap.
4. A beat checks C64 0x34 (tag 8) after the take. Do not take [32]: the endgame (AREA21, the final boss, the ending,
   the credits, the clear save) is planned by the orchestrator.

**Tool changes.** segments.py: `g74_door20`, `g74_roof_up`, `g74_jump_west`, `g74_roof_down`, `g74_stair_down`,
`g74_boom_up`, `g74_ladder_down`, `g74_button15`, `g75_door48`, `S37C`, `S38A`, segments `s37c_area13_area04` and
`s38a_area04_area20`, PLAN rows g72 / g73, OBJECTIVES; `a17_scene(every=)`.

## 52. Lane GUIDED-50 (2026-11-17): S38 (2) dog tag 8 scouted from the live grid; no take kept; g73's scenes labelled

Marks as section 3 (**C** code, **M** measured). Scouts: `scouts.g18_grid` at g73's end (AREA20's live grid section,
1,102 nodes), heightmap.py on its grid.bin, a scratch wall lister (vertical polygons in a box: extents and attribute
only), then `g74_steps` (`rbs`, `cgo`, `climb`, `take`, `watch`, `near`, `items`) from `scout --save-exact` states.
All scratch, deleted.

**AREA20's floors (M, live grid).**
- The arrival deck (y 190, x 64..109.5, z 72..128) is railed (attribute 3) except at z 78..92 on its east side, where
  the pillar x 110.6..112.5, z 81.5..88.5 carries a ladder (0x32) on its east face down to the y-143 level.
- The y-143 level: a south part (x 110..170, z 72..100, railed at x 110 and along z 98.5..99 for x 110..141) and a
  north part (x 140..199, z 100..129). The block x 138.5..140.4, z 111.5..118.5 carries a ladder (0x32) on its west
  face down to the y-90 floor.
- The y-130 level (x 64..100, z 72..90 and x 64..80.7, z 90..110.6) and two y-110 steps (x 80.7..100.7, z 90.4..110.6;
  x 100.7..140.4, z 70..90.4) lie under the deck. Their faces are 20 high (attribute 3) and a Cross ledge climb takes
  each one (`climb_c`, measured twice). Player-only walls (0x51) close the corner x 119..150, z 70..112.
- The y-90 floor: x 64..118 from z 112 north, the west wall x 60 (y 100..150) is open only at z 220..280, the alcove
  x 20..60 with tag 8 (rock faces at its back, walls z 220 and z 280). A crate stack 0x156620 stands in the alcove's
  south part (x 42..60, z 220..237). The structure x 96..120, z 180..220, the crates 0x156620 (x 86..110,
  z 156..180) and the boxes 0x1551B0 (79.4, 172.7) and (71, 187) close the floor between z 160 and z 190 except by
  breaking a box.
- Pickups (type byte +0x2E): 0x219550 missiles (165.2, 90.5, 125.6), napalm (63.2, 90, 359.6), recovery B
  (84, 130, 72.9) on the y-130 level and (56.7, 90.1, 277.7) at the alcove's north-east corner; 0015AFA0 recovery B
  (120.8, 90.4, 404), magazines (74.6, 130.2, 82.3) and (65.8, 130.2, 73.9) on the y-130 level (section 51 called
  them recovery B: they are magazines), dog tag 8 (27.7, 90.8, 231.2).

**What worked (M).**
- `_g76_ladders`: the deck ladder down facing +x from (107, 85), the y-143 level east and north to (143, 115), its
  ladder down facing -x: the y-90 floor at (129.2, 90, 115) in 1,191 ticks, no hit.
- `_g76_missiles`: missiles g[0] taken from (159, 125.6) facing +x (scout s50_a5: missiles 0 -> 1). In the beat's
  own walk the Use was refused at (157.8, 125.4), so the Use point is now (160.5, 125.6); not re-scouted.
- `_g76_boxes`: round the railing's corner, north of the two pods, past the pod (75, 155) (one strike, -5) to
  (68, 176), and the box (71, 187) broken by `scouts.break_box`.

**What failed and why (M).**
- **The pods (001BECC0 with a 0x1BE6C0 body) strike -5 about every 97..112 ticks inside about 16.5**, the first strike on
  entry. The pods at (75, 125), (105, 129.3) and (115, 104) fence the y-130 items. No reachable climb point onto the
  y-110 steps is 17 from every pod. A walk to (92, 113) cost -5, and a climb at (127, 93) cost -20.
- **Nine rifle rounds with the R1 lock did no damage to the pod (115, 104)** (`shoot_node`, `_g76_pod`; hp 60 before
  and after). The y-130 recovery B and magazines are left.
- **The gunner (00147390; +0x34 = 250 at arrival, 205 when met) patrols on its own (M, `watch` from the ladder's
  foot).** It goes (95, 224) -> (110, 223) -> west to the alcove mouth (63.5, 253), rests about 240 ticks, then
  (63, 272), then south down the x 70..80 corridor (78.7, 202 at tick 840).
- In s50_a11 it was at the box when the line went north: a grab, then -20 (+40 infection), -30 at 25, and recovery B
  was used. The tag Use was then refused at (31.7, 234.7) facing -2.35. That line reached the alcove at 95 / 69.
- In s50_a12 `a18_burst` fired every shell: 4 shells, two hits of 42 (205 -> 121), and the player died (-20, -30,
  -15).
- A fight is out with 4 shells and no armour-piercing round (the rifle does not hurt gunners, section 15).

**No segment registered, no take recorded, chain unchanged at g73.**

**g73's scenes labelled.** `timeline.SCENES` gained the following labels, and `backfill --force g73_area04_area20`
re-ran exact (records, bytes and end machine equal; 48.9 s):
- ('g73_area04_area20', 0) 'The radio: the way to the dock through the security room';
- ('g73_area04_area20', 1) 'Arrival at the Secret Naval Port'.

**Next (S38 (2), from g73's end).**
1. Beats `_g76_ladders`, `_g76_missiles` (re-scout the new Use point) and `_g76_boxes` stand as written.
2. Time the corridor against the gunner's patrol with a fork checkpoint search (section 8 pitfall "Timing-sensitive
   actions"): after the box, wait W ticks (or wait at (95, 152), 23 from the pods), then `_g76_tag8`'s walk north
   along x 64 to (62, 247), west along z 246 into the alcove. Keep the W with no gunner hit.
3. The tag's Use from (33, 237) facing -2.31 was refused (ui 0x0701 at the press). Try a nearer point, about 4 east
   of the tag, facing -x.
4. Then leave the alcove the way the gunner is not, and end the segment between tag 8 and [32]. Do not take [32].
5. A beat checks C64 0x34.
6. Health is 70 / 17 with recovery B 1 and the MTS vaccine 1. AREA21 has a bed and a recharger.

**Tool changes.** segments.py: `g76_ladders`, `g76_missiles`, `g76_boxes`, `g76_tag8` (unfinished), `g76_burst`, `g76_pod`,
`shoot_node` (R1 lock and Circle at a node by behaviour and position). timeline.py: two SCENES labels for g73.

## 53. Lane GUIDED-51 (2026-11-17): S38 (2) dog tag 8 recorded (g74); tag 8 held, all 15 tags

Marks as section 3 (**C** code, **M** measured). Scouts: `scouts.g76_search` (`pre:w,..`: the deck wait searched by fork
checkpoints over the ladders and the box; `w:w,..`: the box wait searched by fork checkpoints over the tag walk and its
Use) and `g74_steps` (`items`, `near`, `take`, `watch`) from `scout --save-exact` states. All scratch, deleted.
Orchestrator update mid-lane (ENDGAME-PLAN): missiles g[0] are worthless (no launcher A, C64 0x0C = 0; 001C40B0 adds
missiles only with all three parts), so the line skips them.

**What worked (M).**
- **The flyer (001383C0, 80 HP)** circles the second ladder at y 125..170. A 650-tick wait on the arrival deck
  (`G76_DECK_WAIT`, y 190, above its circle) puts the 380-tick climb down in a gap of its loop: the y-90 floor at 70 HP.
  Searched with fork checkpoints at 200 / 350 / 500 / 650; only 650 was clean.
- **Past the pod (75, 155)** at full stick (`sixteenth_run` to (68, 175)): two strikes (-5, -5). The eased `a13d_walk` slows
  to a crawl within 12 units of each waypoint (stick 0.4) and took three. The gap x 64..86 between the west wall and the
  crates keeps every line within about 11 of the pod, so at least one strike comes; the second lands about 97 ticks later,
  at the circle's edge, after the first strike's 36-tick knockback.
- **The gunner** stands on the crates by the box (y 104) when the line arrives. After a 300-tick calm wait at the broken box
  (`G76_BOX_WAIT`), the walk north along x 64 and west along z 246 reaches the alcove, and
  the Use from (31.7, 231.2) facing -x (`G76_TAG_USE`, about 4 east of the tag) takes dog tag 8 at once. Two bug grabs
  (action 0x3B) were rocked off, and one -5 came on the way in.
- Box waits searched (fork checkpoints, from the box state): 0 died (shot and grabbed in the corridor), 150 took the tag at
  -15, **300 took it at -5**. From 450 on, the player is shot at the box: the gunner on the crates (86.7, 104, 171.5),
  19 away, hits -18 three times.

**What failed and why (M).**
- **Straight down without a deck wait:** the flyer bit -22 on the second ladder. Waiting for it at the ladder's top,
  guarded (`flyer_clear`), it bit -22 there too, and the guard's one shot was dry.
- **Missiles g[0]:** the Use from (157.8, 125.1) was refused again. The line skips them now.
- **The gunner's "unseen" -15 hits are its shots.** Projectiles (0x1F5040) fly from it, -15 about every 110 ticks, at
  up to about 50 units, over the alcove's open east side. This explains the -15 hits with no creature near on the
  ladder, at the box and at the tag.
- **Recovery B g[4] (56.7, 90.1, 277.7) in the alcove's NE corner is not taken.** From the tag, the walk there was shot four
  times (-15 x3, -10) and died: the gunner at (85.5, 221.9) fired into the alcove.
- **Waiting in the alcove's south-west corner (31, 224) is not safe either.** After about 1,100 ticks a flyer came down and
  bit -22, then gunner shots and a bug: 55 -> 3 in 1,500 ticks. The segment therefore ends at the tag.
- The y-130 magazines and recovery B (pods) were not tried (the brief leaves them).

**Registered and recorded.** `s38b_area20_tag8` = (`_g76_ladders`, `_g76_boxes`, `_g76_tag8`), guard rock / stab / melee /
shoot (no heal, so recovery B is kept), done = C64 0x34 held (`tag_done`), floor 40 / 50. The dry run reached the end on
try 1 (3,862 ticks).
- **g74_area20_tag8:** 3,862 ticks, kept on try 1, verify exact at vsync 3862 (`blocks: canonical`). End AREA20 (30.69,
  90.45, 227.91) at 55 / 17, charge 48. Dog tag 8 held (C64 0x34), tags 15 (all). MTS vaccine 1, recovery B 1,
  launcher C, the knife. Shells 4, napalm 4, missiles 0, rifle unchanged. Timeline: three beats, and the events
  "Secret Naval Port" and "Got dog tag 8" at 1:01.

**Next (S38 (3), from g74's end: towards [32], not taken by this lane).**
1. The end is exposed. The gunner patrols back to the alcove mouth (63.5, 253) and shoots over the open east side; a
   flyer comes down into the alcove after about 1,100 ticks. Leave at once.
2. Pick a way out that the gunner's patrol does not cover, timed by a checkpoint search on g74's own timeline. Use
   g76_search's `w` mode as the model.
3. Recovery B g[4] (56.7, 277.7) lies on the way north, but only with the gunner away (it fired from (85.5, 221.9)).
4. A pod at (76.4, 91.8, 291.3) sits north of the alcove mouth.
5. Live bugs (0012A5D0) on the floor: (100.5, 256.3), (106, 225.6), (78.9, 285.1), (84.4, 242.2) and (121.2, 301.2).
6. An item (0015AFA0, type 0x2F) at (60.1, 107.8, 292).

**Tool changes.** segments.py: `G76_DECK_WAIT` (650) and `G76_BOX_WAIT` (300); `g76_ladders` (the deck wait);
`g76_boxes` (no missiles stop, the full-stick pod pass); `g76_tag8` (now the box wait, `g76_tag8_walk` and
`g76_tag8_take` with `G76_TAG_USE`); `flyer_clear` (kept, but not used: it was bitten); `tag_done`; `S38B`; segment
`s38b_area20_tag8`; three OBJECTIVES. scouts.py: `g76_gunners`, `g76_search`.

## 54. Lane GUIDED-52 (2026-11-17): S38 (3) the alcove to [32] to AREA21 (g75); AREA21 scouted before the trigger

Marks as section 3 (**C** code, **M** measured). Scouts: `scouts.g18_grid` at g74's end (AREA20's live grid),
heightmap.py, two scratch listers (walls and floors by attribute), `scouts.peek` (the [32] quad), `scouts.g77_search`
(the exit run, the recovery B detour), the straight scout `g17_run` and, in AREA21, `scouts.g78_steps`. All scratch,
deleted.

### 54.1 [32] and the way to it (C, M)

- **[32] (0x8239B0) is not a door to walk up to.** Its state 1 calls 0x823BE0 once counter 0x34 (D_0081080C) is 1
  (g73's arrival script 0x826830 set it). 0x823BE0 tests the player's XZ against the quad at 0x8273B0 (001B1EA0
  mode 0, four corners, no height): **x 148..180, z 226..305** (read live). Inside, counter 0x34 = 2, script 0x8270B0
  plays, and at its end 001B0C60(0x15, 0, 3) requests AREA21 entry 3. The model 0x5B at (224, 85, 238) is only the
  placement's position.
- **The way (M, live grid).** The y-90 floor's east wall (x 118.5, player-only 0x51 walls) stops at z 230..315. A low
  curb (attribute 4, 3.5 high) at x 120 leads onto a gangway (y about 92), which runs east between player-only walls
  at z 236 and z 304 over the basin (floor y 50). The heightmap misses the gangway floor (it rasterises only the
  grid's up-facing polygons, and the gangway reads as y 50). A full-stick run east along z 265..268 crosses the curb.
  The quad is entered at (148.7, 92.2, 267.3). East of it are the y-80 piers, the y-85 hovercraft deck (x 164..252,
  z 228..308) and its y-135 roof, none of them needed.
- **The gunner did not move.** From g74's end it stood on the crates at (83.8, 104, 175.5), 75 away, and stayed
  there through both scouts and the take. The first scout's straight run (s52_a1, no wait) reached the quad in
  191 ticks with no hit, so no checkpoint search of the start was needed.
- **Recovery B g[4]** (00219550 at (56.7, 90.1, 277.7)) was taken from (55.5, 273.5) facing 0.28 on the way out
  (s52_a2: no hit, recovery B 1 -> 2).
- **AREA21 entry 3 puts the player at (35.7, 48.0, 210.3)**, on the y-48 floor next to Cindy [44] (32, 48, 218),
  not at the placement's (44, 35.2, 203) (section 54.2).

### 54.2 g75: registered, scouted, recorded (M)

`s38c_area20_area21` = (`_g77_exit`, `_g77_check`, `_g77_area21`), guard rock / stab / melee / shoot / heal,
done = AREA21 entry 3 in control (`sub_done('150003')`), floor 30 / 50.
- `_g77_exit`: the settle, a full-stick run (35, 242), (45, 255), (54, 268), recovery B from `G77_RECB_USE`, then
  (70, 262), (110, 265), (119, 268).
- `_g77_check`: Roger's knife (C64 0x2C) and all 15 dog tags (C64 0x2D..0x3B, as `record_guided_run.TAGS`).
  Otherwise the beat raises. Passed: knife 1, tags 15.
- `_g77_area21`: the gangway into the quad (stops when counter 0x34 = 2), then `a17_scene_to(r, '15', every=120)`.
  Its new `every` argument (default 40, so older beats are unchanged) also gives `a17_scene` its cadence.

| Take | Result |
|---|---|
| `g75_area20_area21` | straight scout, dry run (`--tries 1`) and take: 4,417 ticks (1:39) every time, no hit. The take was kept on try 3 (tries 1 and 2: see 54.3). Replay exact at vsync 5968 (canonical, shift -1); `verify` exact (`GUIDED_REPLAY_RENDERER=17`). End: AREA21 entry 3 (35.7, 48.0, 210.33), 55 / 17, charge 48. Recovery B 2, MTS vaccine 1, launcher C, the knife, tags 15. Shells 4, napalm 4, missiles 0, rifle unchanged. Timeline: scene 'Boarding the hovercraft' at 0:10 (script 0x8270B0, about 24 s), movie 'The hovercraft movie' at 0:34 (about 32 s), location Hovercraft and scene 'Arrival on the hovercraft' at 1:06 (script 0x82B240, 1,963 ticks, about 33 s) |

### 54.3 The renderer finding: the AREA21 load replays exact only under the take's renderer (M)

- Tries 1 and 2 reached the end with identical inputs, and the take-side hashes were equal on both. Every software
  replay (renderer 13, the replay default) ended at the same vsync, tick, `ee_cycle` and pc, with every rows / movie
  row equal (`first_difference` null). But `ee_ram` and `iop_ram` differed, the same way six times out of six.
- A diff of the two end states (the take's end.p2s against a saved software-replay end, scratch, deleted): 58 EE words
  differ. They are pointers in a buffer list (0x4836EC, 0x767728..0x767B5C, the same buffers in a different order).
  8 IOP words differ, and these look like IOP cycle timestamps about 1,000 cycles apart. Nothing the game shows
  differs.
- **The same try replayed under Metal (`GUIDED_REPLAY_RENDERER=17`, the renderer every live take uses) is EXACT.**
  The take was then kept with that variable, and `verify` was run with it.
- So during the AREA20 -> AREA21 transition (script 0x8270B0, the movie, the load, script 0x82B240), the IOP / EE
  timing depends on the GS renderer. This matches the fork's own determinism condition "the same renderer"
  (docs/PCSX2_FORK.md, 0.4.0). Every earlier take replayed exact under 13.
- **Decision for the orchestrator:** keep verifying with the take's renderer (17) from g75 on. That means either
  making 17 the replay default or always setting the variable. Note that a software-renderer capture of g75 (video)
  differs in RAM, but not in anything shown.

### 54.4 AREA21 before the trigger (M from g75's end; C where marked)

Scouts s52_a21 (the live grid section, 512 nodes, and the pool), s52_b1..b8 (`g78_steps`). Counter 0x35 was never
touched: the scouts used only door [30] (entry 3 -> 4), never [27] or [33].
- **The pool at the arrival: no creature is alive.** The endgame plan's "crawlers [10]..[14]" are breakable boxes
  0x1551B0 (hp 1), and its "nests [15]..[26]" are drums 0x156620 (attribute 0x46, never a ledge), as in AREA20. The boxes stand beside
  missiles g[0] (151.9, 35.1, 74.4) and g[1] (123.5, 35, 260.7), grenades g[3] (47.8, 35.1, 74.4), document g[2]
  (24.1, 85, 103.7) and **recovery B g[8] (170.4, 75.5, 190.7)**. g[8] is on the east block's y-75 roof by the box
  (172.4, 75, 187.8), and the ladder at x 138.5, z 190..197 (y 35..75, facing -x) climbs to it. g[5] is type 0x30,
  family 2 (a document). Recovery A g[4] (35.3, 35.1, 125.6) and the vaccine g[6] (33.6, 48.4, 186.2) are as
  planned. **g[6] is in the arrival room itself** (y 48).
- **Rooms.** The arrival room is x 24..57, z 183..238, floor y 48, under the Gatling roof. Stairs (attribute 0x35)
  at x 36..54, z 192..207.5 go down to y 35.2. Door [30] (Use from (55, 198) facing +x at the stairs' foot) leads to
  entry 4, measured at (71, 35, 203) on the deck (626 ticks with the load). The deck is y 35, x 24..175, z 16..268,
  with water (y 10) round it.
- **The Gatling walkway (x 21..61.7, z 180.8..229.2, y 75) is fenced on every side by player-only walls (0x51)**:
  z 180.8 and z 229.2 (y 74.5..114), x 21 (the whole west edge) and x 61.7 (y 62.6..102.5). No walk or climb
  reaches it. **The way up is the harness zip line**, an attribute-0x3C cable underside along x 55: y 142 over
  z 29..45, sloping to y 99 at z 205, level to z 218.6. Its pad (attribute 0x20) is x 49.6..60.3, y 119.5,
  z 29.1..42.9, on the west tower's top (y 118, x 24..54, z 22..52). The pulley harness C64 0x18 is held.
- **The line to the gun (measured, 2,450 ticks from the arrival, no input needed beyond these):**
  1. Door [30] to entry 4.
  2. The deck south to (56.5, 126.5). The ladder (attribute 0x32, x 51.5, z 123..130, y 35..85): Cross facing -x
     (action 0x15, then 0x17), stick up to the y-85 roof (x 24..52, z 82..136).
  3. Along that roof, then up its stairs (attribute 0x35, x 31..49, from z 87 / y 85 to z 54 / y 118) onto the
     tower.
  4. Stand at (55, 119.5, 36) and press Cross: action 0x29, then 0x2A, hanging. The player stays put until **the
     stick is held down (ly 0xFF)**; stick up or neutral does nothing (s52_b4). Then the ride goes down the cable,
     z 36 -> 214.6 in about 130 ticks, ending in action 0x2B. Cross drops the player onto the walkway at
     (55, 75, 214.6).
  5. `rc.a04_use(40, 213, pi)` mounts the gun. A plain walk and turn drifted 8 units, and its Use was refused.
- **The Gatling [62] (node 0x7B0680 here; C: 0x8297C0, 001741D0).**
  - Mount: Use within reach of (40, 213) facing pi puts the player in action 0x38 with context +0x230 = 0x28, at the
    gun's local (0, 1, 8). The player turns with the gun (player yaw = gun yaw + pi). The gun is ready
    (player +0x1F1 = 1, gun +6 = 1) within 90 ticks of the Use.
  - **Yaw stick:** lx 0xFF *decreases* gun yaw +0xC4, and lx 0x00 increases it. It has inertia: the turn rate
    builds about 0.001 x n a frame (0x829310) and coasts after release. Measured: 0 -> -1.25 in 30 ticks of full
    right. A target at bearing B (atan2(dx, dz) from the gun) needs gun yaw B - pi.
  - Pitch stick (ly) sign: **not measured** (the model's +0x70 was not located).
  - **Fire:** Square or Circle held (0x70003B74 | 0x70003B78). The heat (+0x22C, a float) rose exactly +1 a tick
    while held (119 after 120 ticks) and fell 0.5 a tick when released, whether mounted or not. One round per 6
    ticks (C).
  - **Dismount: Cross** (press edge, 0x70003B76: 001741D0 state 4). The player was in plain control (action 0)
    about 45 ticks after the press. Getting off the fenced walkway again was not tried.
  - Overheat (> 900: player +0x302 = 1, forced off, 1800 ticks locked) was not provoked.
- **Not measured:**
  - A round's damage on a creature: none is alive before the trigger. Code: 10, x5 50.
  - The three creatures' x5 hull records: their nodes (groups 0x82A540 / 0x82A5A0 / 0x82A600) are spawned only by
    the trigger script's end and the phase callbacks. No node exists before that, so the +0x58 chains cannot be
    read early. Read them in the fight's first scout.
  - The cannon [61] seats.

### 54.5 The endgame plan, confirmed and corrected

- Confirmed (C + M):
  - [32] is an XZ quad, not a door.
  - Tag 8 and the knife were held before it.
  - Script 0x82B240 plays at the arrival with no input from us. Its lines advance by themselves or with Cross every
    120 ticks (a17_scene; 1,963 ticks).
  - Gatling heat: +1 / -0.5 a tick.
  - The fire buttons.
- Corrected:
  - Entry 3 is at (35.7, 48, 210.3).
  - The "crawlers / nests" are boxes and crates (above).
  - Recovery B g[8] is on the east block's roof.
  - The walkway is reached only by the zip line, from the west tower's pad.
  - Dismount is Cross.
  - The replay renderer (54.3).

### 54.6 What failed and why (M)

- Tries 1 and 2 of g75 were not kept: they were exact under Metal but differ under the software replay renderer (54.3).
- The first walk to [30] stopped at the stairs' foot (51, 37, 196): [30] is a door, used with Cross.
- At the cable, stick up and neutral (about 700 ticks) do nothing. Only stick down starts the ride.
- The first mount attempt failed: `a13_face` after a 1.5-unit-tolerance walk turned the player 8 units away from the
  mount point, and the Use was refused. `a04_use` mounts at once.
- The scouts' a13_settle while hanging on the cable timed out after 1,500 ticks (only a scout cost). `g78_steps` now
  skips it.

### 54.7 Next (S39 (1) the prep, from g75's end; not started)

1. In the arrival room: vaccine g[6] (33.6, 48.4, 186.2).
2. Door [30] to the deck, then **door [27] into the east room (entry 1: bit 1 of counter 0x35)**. The bed [40]
   (spend the held vaccine, keep the new one), refill [36], and recovery B g[8] (ladder 138.5 to the y-75 roof, break
   the box). Recharger and save are optional.
3. Out by [27] to entry 2 (the counter is 1: no trigger).
4. **Door [33] into the west room (entry 5: bit 2, counter 3)**. Recovery A g[4] and refill [39]. End the segment
   there, in control (`g76_area21_prep`): the next arrival at entry 2 or 6 starts script 0x82B5E0 and the fight.
5. The fight segment then leaves by [33] to entry 6 (61, 106), lets 0x82B5E0 play (Cross every 120), and runs the
   54.4 line: the ladder 22 units away, the y-85 roof, the stairs, the pad, the ride, the mount. That is about 1,500
   ticks with phase 1 already up. Read the creatures' hull records on that first scout.
6. Phase 1 from the Gatling (the endgame plan, section 2): read the creature every tick, aim yaw = bearing - pi,
   keep bursts of about 90 ticks and the heat under 850, and shoot the blobs first. Pattern 2 (rear) may be out of
   the walkway's line; the cannon [61] (100, 63, 69) is the plan's answer and is not scouted.

**Tool changes.**
- segments.py: `g77_exit`, `g77_check`, `g77_area21`, `G77_RECB_USE`, `G77_QUAD`; `S38C`; segment
  `s38c_area20_area21`; PLAN rows g74 / g75; three OBJECTIVES; `a17_scene_to(every=)`.
- timeline.py: SCENES for g75 (0, 1) and MOVIES ('g75_area20_area21', 0).
- scouts.py: `g77_search` (`w`, `pts`, `guard`, `take`), `g78_node`, `g78_gun`, `g78_steps` (grid, go, face, press,
  gun, hold, idle, near, node, hp, mount; the rest goes to g74_steps; no settle while not in control).

## 55. Lane GUIDED-53 (2026-11-17): S39 (1) the AREA21 prep recorded (g76); phase 1 first scouts (no fight take)

Marks as section 3 (**C** code, **M** measured). Scouts: `scouts.g78_steps` (the live grid at g75's end, read with
heightmap.py and a scratch attribute lister), `g17_run` (the beats straight), and the new `scouts.g79_steps`
(pool, phase creature, hull, rounds, stick response, aim loop `g79_track`). All scratch deleted except the two
fight states in 55.7.

### 55.1 The prep: geometry and corrections (M)

- **The arrival room:** the stairs (attribute 0x35, x 36..54, z 192..207.5) have a rail on their south side (z 192,
  x 32..62). The vaccine g[6] (33.6, 48.4, 186.2) is reached round it at x 28 and taken from (33.6, 189.5) facing -z.
- **The ladder at x 138.5 is on the deck, outside the east room:** wall face normal -x, foot floor x 128.5..138.5
  (the deck), top floor x 138.5..148.5 (the y-75 roof). So it is climbed facing **+x** from (134.5, 193.5) and
  descended facing -x from (141.5, 193.5). (54.4 said "facing -x": that is the face's normal.) The x 51.5 ladder is
  the mirror case (foot east of it, climbed facing -x).
- **Recovery B g[8] stands inside the box 0x1551B0 (172.4, 75, 187.8).** Its hull stops the walk at x 161 and
  z 199 (no grid wall there). `break_box` from (159, 190) breaks it with the light melee; g[8] is then taken from
  (167, 190.7) facing +x.
- **Doors:** [27] from the deck at (137, 214) facing +x gives entry 1 (156, 35.2, 209); from inside at (145, 214)
  facing -x gives entry 2. [33] from the deck at (53, 101) facing -x gives entry 5 (34, 106). [30] as 54.4.
- **The counter (M, read live):** entry 1 set counter 0x35 (D_0081080D) to 1; entry 2 left it at 1 with flag 0x35
  (D_0081078D) 0 and the player in control; entry 5 set it to 3. The door-visit rule of the endgame plan is
  confirmed.
- **The bed [40]** (00159620 at (161.9, 35.2, 189.3)) takes the Use from its north side (half stick south from
  (161.9, 200) until it stops the walk, face -z), the HEALING prompt as g69_bed: 55 / 17 -> 100 / 0, vaccine 2 -> 1.
- **The refills [36] / [39] were skipped:** the rifle is full (magazine D_00810C62 = 30, reserve D_00810CB4 = 120
  = 4 magazines x 30), and 00157CE0 refuses a full rifle (C; the note above `rifle_refill` in segments.py). Neither the
  recharger nor the save terminal was used.

### 55.2 g76: registered, scouted, recorded (M)

`s39a_area21_prep` = S39A (`_g78_vaccine`, `_g78_door30`, `_g78_recb`, `_g78_recb_take`, `_g78_east_in`,
`_g78_bed`, `_g78_east_out`, `_g78_west_in`, `_g78_reca`), guard rock / stab / melee / shoot / heal, done
`s39a_done` (area 150005, in control, counter 0x35 == 3, flag 0x35 0), floor 50 / 50.

| Take | Result |
|---|---|
| `g76_area21_prep` | straight scout, dry run (`--tries 1`) and take: 5,903 ticks (1:38) every time, no hit. Kept on try 1; replay exact at vsync 5903 (canonical, shift -1); `verify` exact (Metal default). End: AREA21 entry 5, the west room (35.3, 35.2, 125.3), 100 / 0, charge 48. Recovery A 1, recovery B 3, MTS vaccine 1, launcher C, the knife, tags 15. Shells 4, napalm 4, missiles 0, rifle 30 + 120. Counter 0x35 = 3, flag 0x35 = 0: the fight not started. Timeline: 9 beats, vaccine 0:06, recovery B 0:33, the bed 1:02, recovery A 1:35 |

### 55.3 The trigger and the line to the gun (M, from g76's end)

- **`_g79_trigger`:** door [33] from inside at (45, 101) facing +x gives entry 6; script 0x82B5E0 plays at once
  (`a17_scene`, Cross every 120 ticks while a line waits) and **puts the player at (97.5, 35, 187)** on the deck,
  not at entry 6. Control 2,220 ticks after the press (2,840 from g76's end). Flag 0x35 = 0xFF; counter 0x35 stays 3.
- **Phase 1 is alive at once:** node 0x7B1E00 (behaviour 0014EC00), HP 1000, +0x5D = 0x81, pattern 0, under water.
  No other creature exists at the trigger's end.
- **`_g79_tower`, `_g79_zip`, `_g79_mount` (54.4's line):** from (97.5, 187): (60, 118), (57, 126.5), the ladder
  from (55.5, 126.5) facing -x, the roof and its stairs to (55, 36): 910 ticks; one -5 hit on the roof (39, 85, 127),
  source not identified. The zip line: Cross facing +z (0x29, 0x2A), stick down until 0x2B, Cross: on the walkway
  (55, 75, 213.9) 325 ticks later. `a04_use(40, 213, pi)` mounts (0x38) in 280 ticks. Mounted 1,514 ticks after
  the trigger's end, at 95 / 0.
- The gun is not ready for about 60 ticks after the mount: Square held then fires nothing and the heat stays 0.

### 55.4 The Gatling's controls (M)

- **The sticks are digital.** Yaw: lx 0xA0 does nothing, 0xBF acts like 0xFF. Held, the turn rate builds about
  0.001 rad a tick^2 to a top rate of about 0.0175 rad a tick (reached after about 20 ticks); on release it stops
  about 2 ticks later (the pad reaches the game two frames later). Pitch behaves the same.
- **Pitch: the barrel's local direction is (0, +0x74, +0x78) of the gun node** (sin and -cos of the pitch). **ly 0xFF
  (stick down) raises the barrel, ly 0x00 lowers it**; the limit is +-40 deg (sin 0.643) both ways. A round's
  direction (+0xC0 of the round, behaviour 0x825C70) shows the same angles.
- Rounds: 7 a tick in a straight line, one per 6 ticks while fire is held; heat +1 a tick held, -0.5 released
  (54.4). Overheat was not reached (the aim loop never passed 166).
- **The working aim loop (`scouts.g79_track`):** one batched pool read a tick; yaw = bearing - pi and pitch from the
  gun (40, 77, 205) to the target led by its per-tick velocity over the rounds' flight; bang-bang on each stick
  (hold toward the error; release once the error is within 2.6 ticks of the current rate or 0.003); fire while both
  errors < 0.02. Tracking error stays within about 0.01 rad.

### 55.5 Phase 1 measured (M)

- **The cycle:** pattern 0 then 1: it rises east of the arena (x 250..370, z -60..95), above y 10 for about 230 ticks,
  then dives; about 350..470 ticks a surfacing. The third surfacing in every scout was pattern 2: a leap from about
  (290, 25, 253) over the arena (y up to 225, passing near (78, 219, 94)) to about (-19, 84, -276). **That leap
  crosses the walkway's line of fire** (hits landed on it, below), so the rear pattern needs no cannon.
- **One round = 10** on the body (HP 1000 -> 990 per hit). **Hits come in threes, then the creature dives:** each
  surfacing took exactly 3 hits (30) in every scout, consistent with the code's "25 or more knocks it under". So
  the body rate is 30 per surfacing.
- **Aim point:** the hull (42 records; masks 000001, 000101, 010000, 008000) spans about y -71..+34 round the node
  (+0xB0). Aimed at the node + 0 with no lead: 3 hits in 380 ticks; node - 35 with half lead: 6 in 1,100;
  **node - 35 with full lead: 11 hits in 1,100 ticks (110), no blob hit.**
- **The x5 records:** two 4-vertex records on bone 16 (mask byte 1 = 0x80). Their place moves with the pose: at the
  top of the body (y 140, node y 74.8) in one sample, at the bottom (y 29.8, 60 behind the node, node y 100.8) in
  another. Not aimed at yet (50 a hit, then it leaps back in: 50 per surfacing, against the body's 30).
- **Blobs (0014C220, 5 HP) are the danger.** A spray of four comes at the gunner when the creature is up. A contact
  costs **-15 health and +15 infection** (the plan's +20 is wrong here) and **throws a mounted player off the gun**
  (action 0x3E, then 0 in control at the seat). The loop's blob mode (nearest blob within 220 first) did not clear
  them reliably.
- **The long scout (4,000 ticks, node - 35, full lead):** 130 damage in about 2,800 ticks (1000 -> 870), then the
  blobs won: hits of 15, 15, 15, 15, 18, 17, infection 100, **the player died**; after the third throw the remount
  (`a04_use`) failed three times (the player stood at about (35.6, 76, 214.6) in action 0x3F). The cannon was not
  tried, and the walkway was not left.

### 55.6 The phase-1 plan (to firm up; not baked)

1. Trigger, tower, zip, mount: the four `_g79_*` beats (in segments.py, not yet in a segment).
2. From the seat: `g79_track` aimed at the node - 35 with full lead; heat stays low (duty about 1/3).
3. **The blob answer (open):**
   - read the blobs every tick (slot, HP, path) and check whether a round kills one;
   - the blob mode needs a tighter lead and its own tolerance;
   - or dismount and step aside when a spray comes (they are aimed: does a moving player dodge them?);
   - and heal from the status page (recovery B x3, A x1, vaccine x1) before 50 / above 50.
4. Then try the x5 records (live bone-16 centroid as the aim point) for 50 a surfacing. At 30 a surfacing, 1000 HP
   needs about 33 surfacings (about 13,000 ticks).
5. Before phase 1's HP reaches 0, leave the cannon alone (not used). Phase 2 needs a fresh plan.

### 55.7 Scout states kept for the next lane (save-exact, on g76's timeline)

- `build/guided_scout/s53_trig/end.p2s` (+ `end.carry.pkl`): `_g79_trigger` straight from g76's end; the player in
  control at (97.5, 35, 187), 100 / 0, phase 1 just spawned.
- `build/guided_scout/s53_mount/end.p2s` (+ `end.carry.pkl`): from s53_trig, `_g79_tower`, `_g79_zip`,
  `_g79_mount` straight; mounted on the Gatling at 95 / 0, gun yaw 0, heat 0 (ready about 60 ticks later).
- Use: `record_guided_run.py scout NAME --state build/guided_scout/s53_mount/end.p2s --script g79_steps --arg
  'pad:0,0x7F,0x7F,60;aim:N,every,850,0.02,220,1,-35'`.

### 55.8 What failed and why (M)

- The first vaccine walk stopped at (34.5, 196.4): the stairs' south rail at z 192. Fixed by going round at x 28.
- The first roof walk stopped at x 161: the box round g[8]. Fixed by breaking it first.
- The first aim loops never fired: a proportional stick does nothing below the dead zone (0xA0). Fixed with bang-bang.
- The second loop oscillated (+-0.1 rad): it ignored the two-tick pad delay. Fixed with the 2.6-tick release rule.
- Aiming at the node with no lead mostly missed (rounds 50..140 away as the creature dived). Fixed with -35 and lead.
- The long scout died to blobs (55.5). This is the open problem.
- `g78_steps` ops forwarded from a mounted state spend about 500 ticks in a13_settle (its timeout): `g79_steps`
  has its own `gun`, `pad`, `resp` ops for that reason.

**Tool changes.** segments.py: `G78_C35`, `G78_F35`, `g78_c35`, the S39A beats, `G78_BED`, `s39a_done`, segment
`s39a_area21_prep`, PLAN row g76, nine OBJECTIVES; `G79_GUN_USE` and the `_g79_trigger`, `_g79_tower`, `_g79_zip`,
`_g79_mount` beats (EXTRA_BEATS only). scouts.py: `G79_P1`, `g79_pool`, `g79_p1`, `g79_rounds`, `g79_scan`,
`g79_gunstate`, `g79_aim`, `g79_track`, `g79_steps` (pool, p1, rounds, gun, hull, aim, resp, pad, mem, watch,
fire, track, rb).

## 56. Lane GUIDED-54 (2026-11-17): S39 (2) phase 1 solved from the Gatling (g77)

Marks as section 3 (**C** code, **M** measured). Code: the port's `em_area21_creature_b.c` / `_moves.c` / `_parts.c`
(0014EC00 and its states, oracle-checked) and the decomp C of the blobs (0014C220, 0014C680, 0014CDD0), the round
(AREA21 overlay 0x825C70) and the HEALING page (002160B0). Scouts: `scouts.g80_track` (the loop), `g80_tally`,
`g80_lead`, `g80_body`, `g80_burst`, `g80_blobwatch` and the `g79_steps` ops `p80`, `fb`, `bw`, `hc`.

### 56.1 Phase 1's hit rule (C, confirmed M)

- **The hit tally 001513B0** (run by state 1, 0014EDD0, and by the knock-back's move 0 in state 2): a hit adds its
  damage (x5 with bit 0x8000) to the window sum ctl+0x50 while the window byte ctl+0x61 is not 0, else starts a new
  sum; every hit sets the window to 25 and 0014EC00 counts it down once a frame. **In state 1 a sum of 25 or more, a
  hit with a kind bit in 0xA000 (x5 or the cannon's 0x2000), or 0 hit points knocks it under**: state 2 move 0 (the
  knock-back 00150260), the sum cleared, a 30-frame grace (ctl+0x60; hits in it are dropped). So "three rounds, then it
  dives" is 30 inside 25 frames. **Two rounds 6 frames apart (20), then 25 or more frames with no hit, never knock it
  under** (M: chains of two landed again and again in state 1). A x5 round (50) or a cannon shell (80; x5 400) always
  knocks it under: no gain per surfacing over paced body hits.
- **The knock-back takes every hit:** in state 2 the tally adds each hit to the hit points (no second knock-under;
  grace 0 for rounds after the first 30 frames). It climbs 2.5 (fall -0.04) and recedes along -z; measured up to 7
  hits a knock-back (M).
- **The spray comes only at a leap's top** (0014EEF0 step 2: the first frame the climb ctl+0x38 turns negative, half
  the time by an RNG bit: 00150F40, four blobs). A leap starts at a random spawn point at y -120 with the climb 3.0 and
  a fall of -0.018..-0.020 a tick^2: the top comes about 150..165 ticks later at y 105..127. **A creature knocked under
  before its top never sprays.** The knock-back returns to state 1 move 0 step 0, which clears the leap total ctl+0x52
  and the count ctl+4 (the swing, move 1, needs 200 or 1200 frames without such a reset).
- **Far leaps:** rounds aimed at leaps about 380..410 from the gun end about 20 ticks out (about 140 along the line;
  something on the way takes them, not identified). Those leaps cannot be hit or knocked under, so they spray half
  the time.

### 56.2 The blobs (C, M)

- 0014C220 / 0014C680 / 0014CDD0: 5 HP (D_0081070A clear), 1.88 a tick, a 240-frame life, the heading turned 4.5 deg
  toward the player every 0..15 frames, an arc aimed at the player's y + 10; they end on the floor or a wall. Contact
  is a hull test with the player (001A7B80) unless the player is protected (0021BE40: event byte, +0x20E, the 0021BB00
  action set; the mounted 0x38 is not protected): pending -15 health and 20 infection (measured +15, then +12), the
  player thrown off the seat (0x3E), 60 frames of protection.
- **The Gatling never killed a blob** (M: about 500 rounds in the old loop's blob mode, 0 kills; the round's hit test
  0019A570 mask 0x20; why the blob is not hit is unread). Blob mode is off in g80_track.
- **Dodging on the walkway failed** (M, from a state just after a spray): Cross on the seat dismounts (0x38 -> 0 in
  about 50 ticks, at the seat); walking 25 units south or north-east was still hit, and east of x 60 the walkway ends
  (the player fell to the deck among the bugs).
- **The MTS vaccine does nothing away from a bed** (C, 002160B0): kind 2 needs the record from 00185420 (the bed's
  use point); the bed [40] is behind the locked doors. Infection only goes up in the fight.

### 56.3 Aiming (M)

- **The rounds' line passes (40, 88.8, 205)** (a round at birth, pitch 0.28: (40, 92.7, 191.7), direction (0, 0.278,
  -0.961)), not (40, 77, 205): GUIDED-53's "node - 35" was 12 low and only hit by luck.
- **The body:** the main hull group (38 records, mask 000101) sits at about node + (0, -7, 3) in a leap and swings by
  up to 20 in the knock-back clip; `g80_body` reads it each tick (record centroids once, the bone matrices per tick).
  The x5 pair (mask 008000, bone 16) swings up to 95 round the node; aimed at directly: one x5 hit (50) in 1,500 ticks.
- **Lead:** the node's per-tick velocity and acceleration (finite differences) over the flight (distance / 7 + 2);
  without the acceleration the knock-back's arc is missed.
- Fire timing (M, `fb`): a press from rest fires at once (the round appears 2 ticks later), then one every 6 ticks
  held; Square held 7..12 ticks = two rounds.

### 56.4 The plan (`g80_track`, segment `s39b_area21_phase1`)

From the seat, 61 ticks for the gun, then each tick one pool scan, the tally and the body centroid: aim at the body
(lead with velocity and acceleration, bang-bang sticks); in state 1 fire chains of two (Square 8 ticks) only when the
chain of the last hit, the rounds in flight (eta = distance / 7) and the new pair stays under 25 with gaps under 30;
once the top is less than 40 ticks plus the flight away, fire continuously (the knock-under before the top); in state 2
fire continuously; heat rule 850 / 550 (never reached). Thrown off: wait for control, `a04_use` remount. Stop at 0
hit points. Then `_g80_phase_end`: the knock-back, the end leap (counter 0x36 = 1), [45]'s scene 0x82BEC0, phase 2
spawned (0x10), the scene's end (0x11), 40 ticks in control.

| Scout | Result |
|---|---|
| s54_a (paced, blob mode on, node - 35) | 270 in 3,000 ticks; 0 blobs killed; three sprays, three contacts |
| s54_b (acceleration lead, node - 35) | 10 in 2,500: rounds pass 20..25 under the node (the src y error) |
| s54_e / f (node - 4, knock-under before the top) | 250 in 3,500, no contact: only the kill chain (30) a leap |
| s54_j (+ state-2 fire, body aim, src y 89) | 210 in 1,500: up to 6 knock-back hits |
| s54_m (aim at the x5 pair) | 50 in 1,500 |
| s54_n3 / n5 (stick feed-forward) | 110 / 60 in 1,500: no gain (the fight is chaotic; dropped, ff 0) |
| **s54_p** (s54_j's loop to the end) | **phase 1 down in 9,439 ticks: 100 hits, 2 sprays reached the gunner (65 / 42)** |
| s54_straight (g76's end, the six beats) | the same fight tick for tick (trigger 2,840, mount 4,325, phase 1 at 0 at 14,295) |
| s54_end (the phase change) | 1,544 ticks: the scene puts the player on the deck at (84.5, 35, 221), in control, counter 0x36 = 0x11 |

### 56.5 What failed and why

- Shooting blobs: the rounds never kill them (56.2).
- Dismount and step aside: the blobs home and the walkway is small; east of x 60 is a drop to the deck.
- GUIDED-53's aim point (node - 35) and the src (40, 77, 205): the line is 12 higher (56.3).
- Pairs early in a leap rarely land: the gun slews up to 0.5 rad to each new spawn point and settles about 60 ticks
  later; most damage comes from the kill chain (30) and the knock-back (0..70).
- Far leaps (56.1) are lost and may spray; both contacts in s54_p came from those.

### 56.6 The take

No take kept (the lane stopped at its context cap after the rehearsal; orchestrator 2026-11-17). Segment
`s39b_area21_phase1` (S39B: `_g79_trigger`, `_g79_tower`, `_g79_zip`, `_g79_mount`, `_g80_phase1`, `_g80_phase_end`,
done `s39b_done`, floor 30 / 70) is registered, PLAN row `g77_area21_phase1`; `timeline.FIGHTS['_g80_phase1']` and
`SCENES` for g77 (0: "Dennis: father and son", 1: the second-form scene) are in. **Dry run (`take --hidden --dry
--tries 1`): reached on try 1, 15,840 ticks (4:24 at 60 Hz): the trigger 0:00, the tower 0:47, the zip 1:02, the
mount 1:07, phase 1 from 1:12, the phase change from 3:58; end phase 2, counter 0x36 = 0x11, 65 / 42, charge 48,
tags 15, the player in control on the deck (84.5, 35, 221).** It is the straight scout tick for tick, so the next
lane runs `take g77_area21_phase1 --segment s39b_area21_phase1 --hidden --tries 2`, then `verify` (exact, canonical)
and `timeline` (check that scene 0 is the 0x82B5E0 stretch and scene 1 the 0x82BEC0 one).

**Recorded (GUIDED-55, 2026-11-17):** `g77_area21_phase1` kept on try 1 (the dry run's plan), 15,840 ticks (4:24); verify
exact at vsync 15840 (canonical blocks, shift -1, 137 s); chain now 76 takes, 3:00:58. End: phase 2, counter 0x36 = 0x11,
position (84.5, 35, 221) on the deck in control, health 65 / infection 42, charge 48, 15 tags and the knife, items
unchanged from g76, ammo shells 4, napalm 4, grenades 0, missiles 0. Timeline: scene 0 "Dennis: father and son" (0:10),
fight "Final battle: the creature, first form" 1:12, first form defeated 3:58, scene 1 the second-form change (4:01).

### 56.7 Phase 2 notes

- After the scene the player stands on the deck at (84.5, 35, 221), not on the gun. Phase 2 (00151590, 2000) enters
  at (100, 35, 95) and stays on the deck; its swipe and lunge reach a player within 100 / 90 (endgame plan 2). The
  cannon [61] removed itself 255 frames after 0x10 (during the scene). Back to the Gatling = door-free line: the tower
  ladder at x 51.5, the stairs, the zip line (about 1,500 ticks, `_g79_tower` / `_g79_zip` / `_g79_mount`).
- Vitals entering phase 2: 65 / 42 (56.6), items unchanged; infection cannot be lowered in the fight (56.2); recovery A x1 (+30), B x3
  (+100 health) remain for health.
- Phase 2's knock-down rule (00152CC0, endgame plan 2) is a stun total, not phase 1's window: read it before
  scouting; its volley / burst also throws blobs.

## 57. Lane GUIDED-56 (2026-11-17): phase 2 scouted, not solved (no take)

Marks as section 3 (**C** code, **M** measured). Code: the port's `em_area21_creature_c.c` / `_moves.c` (00151590,
oracle-checked). Scouts (all from g77's end): `scouts.g81_steps` (ops `tr` tracer, `heal`, `p2`, `h2`, `t2`),
`g81_search` (a checkpoint search over deck waits: wait, the three `_g79_*` beats, then optionally `fight:N` of
`g81_track`), `G81Trace` (a per-tick read-only tracer hooked into `raw_step`: phase 2's state changes, the lives of
pieces / blobs / bugs, every player hit or infection rise with the nodes within 40). Endgame plan phase23.md items
1, 2 (partly), 7 and 8 (partly) answered; 3..6 and 9..10 not started.

### 57.1 Phase 2's moves (C, confirmed M)

- **At g77's end the creature is already in a lunge** (state 1, move 3, step 1) at (104, 35, 136), volley pause
  443, burst pause 0, ctl+0x57 0. The lunge's alert reached the player 61 away at (74, 35, 189): 25. The watch
  move's contact (001A7B80) reached 52 away at (70, 35, 176): 20. The hull is far larger than its node suggests.
- **The burst windup (M, three bursts):** move 5 step 1 (clip 5) 105 ticks, step 2 (clip 6) 80, step 3 (clip 7): the
  six pieces at its frame 40, step 4 (clip 8) 90 after step 3, back to the watch 120 later. **Move-5 start to spawn
  = 226 ticks.** Then the burst pause ctl+0x44 = 100..611 (C 00152930).
- **The burst's blobs are behaviour 0x14C220** (phase 1's blob), born with the pieces (4), not 0014D1E0 as phase23.md
  assumed. Blobs launched at a gunner on the tower arc very high (y up to 370) and were **still alive 700 ticks
  later**, arriving at the Gatling after the mount (the 240-frame life does not bound them; unread).
- **Pieces (0x153540)** fly along +-x at y 80..106 and end at the x clamps 20 / 180 (M, every piece). When the
  creature is near z 200..230, a westward piece ends at about (19, 106, 210), 25 from the seat: **10 damage, thrown
  off** (M, effect 0x1E4CE0 at the hit).
- **Volley bugs (0x12A5D0):** 14 already live at g77's end, 19..20 a few hundred ticks later (the cap 20 then stops
  volleys, C 00151940). They leap: bugs seen at y 48..75 under and on the walkway. Bites throw the player (0x3E).
- **Infection rises without health loss:** +12 events (thrown, no hit points lost) standing at (84.5, 35, 221) at
  ticks 133 and 273 and at the ladder foot (51, 38, 126). Source not identified (bugs within reach in every case).
- **x5 records (M, `h2`):** mask 008000 on bones 2 (two records, node + (3, 23, -31)), 8..10 (one side, node + (-9..-8,
  36..48, -14..-26)) and 11..13 (the other, + (11..13, 36..48, -12..-24)); the body group 000101 is 44 records on 8
  bones, centroid node + (2, 27, -23); group 010000 6 records. The x5 centroid of all eight lies between the two
  shoulder clusters, so `g81_track`'s cancel mode aims at the x5 bone nearest the gun.

### 57.2 The walk back to the Gatling (M)

g79's line (deck -> (60, 118) -> the x 51.5 ladder -> roof -> stairs -> tower -> zip -> seat) from g77's end, by deck
wait (`g81_search`, guard rock/stab/melee/shoot/heal):

| Wait | Walk | At the seat |
|---|---|---|
| 0 (state `s56_mount`) | one hit (10, walkway), 55 / 54, seated at 1,799 ticks | 4 blobs in the air: thrown at +58, never remounted, dead |
| 20 / 60 | lunge 25 + contact 20 on the deck, blob 15 on the walkway | the mount failed |
| 100 / 320 | blob or bite on the tower top | the zip failed (`condition not reached`) |
| 140 | infection only (+24) | piece 10 at +94, then blobs; dead (fired 3 rounds) |
| 200 / 260 | 20 / 25 and 15s; 4 blobs in the air at the mount | dead |
| 380 | seven hits of 20 on the deck | dead |

Recovery A first (the status page, 425 ticks at the start) also works (65 -> 95) but delays the walk into the lunge.

### 57.3 The controller (not baked)

`g81_track` (modes idle / body / cancel; heat 850 / 550; x5 only during move 5 from step `x5_from`) **never got a
windup while seated**: in every line the gunner was thrown within 100 ticks of mounting (blobs from the bursts during
the walk, or a piece) and **the remount (`rc.a04_use` from (40, 213) facing pi) failed every time** under phase 2
(600 frames without action 0x38; 0 remounts in 8 fights). So the x5 cancel is still untested; nothing was baked,
no segment s39c registered, no take.

### 57.4 What failed and why

- Walking at once: the lunge already running at g77's end reaches 61 and the contact 52 (57.1).
- Any timing: once the player's y >= 75 (the roof, tower, zip, walkway) the far flag makes every watch frame with
  burst pause 0 start a burst; the 1,300-tick climb always sees one or two bursts, whose blobs arrive at the seat.
- Remounting under fire: `a04_use` never re-seated the player in phase 2 (in phase 1 it did).
- Recovery A at the start: the 425 ticks let the lunge catch the walk.

### 57.5 Next (for the orchestrator)

1. Make the remount robust first (read why `a04_use` fails after a throw in phase 2: the landing spot, the
   protection window, a blob arriving mid-approach); without it no phase-2 controller survives one throw.
2. Arrive with nothing in the air: search deck waits AND a hold on the zip pad / tower top until the blobs of the
   last burst are gone (`G81Trace` lives) and the burst pause is running; then mount and cancel the next windup.
3. Then the x5 cancel scout proper (phase23.md 1): a windup from the seat, x5 hit before the spawn frame (226 ticks).
4. Infection reaches 100 on most lines; the budget (phase23.md) assumed blobs only. Decide whether a fork-back to an
   earlier take (a booster before AREA21) is worth it.

State kept: `build/guided_scout/s56_mount/end.p2s` (+ `end.carry.pkl`, `--save-exact`): g77's end + the wait-0 walk,
seated on the Gatling at 1,799 ticks, 55 / 54, recovery A unused, 4 blobs in the air (they hit at +58).

## 58. Lane GUIDED-57 (2026-11-17): S39 (3) phase 2 solved from the Gatling (g78)

Marks: **C** code (the origin read of 001AAA90 / 001A6440; what it found is in this section and 70.5), **M** measured. Scouts from `build/guided_scout/s56_mount`
(g77's end + GUIDED-56's wait-0 walk, seated at 1,799 ticks, 55 / 54, four blobs in the air): `scouts.g82_steps`
(ops `mp`, `off`, `use0`, `use`, `hb`, `stk`, `t3:{g81_track kwargs}`, `beat:name`).

### 58.1 The fixes

- **Fix 1, the live mount point: CONFIRMED (M).** The Gatling's mount point (gun+0xD0 matrix, x = m[12] + 8 m[8],
  z = m[14] + 8 m[10]) is the seat itself: with the gun at yaw 1.0 it is (46.74, 209.31), where the seated player
  stands. After a throw the player lands ~7 from it on the walkway ((52.6, 75, 213.1), y 75, gun+0 = 1, 0x28A9A0 = 0,
  the gun at index 0 of the class-4 list); Cross there mounts at once (action 0x38 in under 15 ticks), twice in a row
  under blob fire. `scouts.g82_mount` walks (half stick) toward the live point re-read each tick, no facing step, and
  presses Cross; `g81_track` uses it (`live_mount`). The old `a04_use` from (40, 213) spent its time on the approach,
  the facing step and the settles and was thrown again before the press. **After every mount the gun ignores the stick
  for ~45..61 ticks (M)**, and the gun keeps its yaw across throws.
- **Fix 2, the blobs' hull: READ (M).** Every live blob (all 0x14C220 in this state) uses the shared chain
  *(0x28A720) = 7 records on bone 2, radius ~2.5: six with mask 000100 (byte 1 = 1) and one 010000 (contact);
  +0x5C..+0x5E = 01 01 01. So rounds can hit them, but only while a blob is in the class-2 list (0x275B8C, count 2..3:
  one of four blobs at a time, the one near the camera / in its cone). Not needed in the end: fix 5 removes the blobs.
- **Fix 3 / fix 4 (blob shooting / dodging): not needed**, not scouted.
- **Fix 5, the burst cancel: CONFIRMED (M).** An x5 round during the windup (state 1, move 5) knocks phase 2 down
  (state 2: 50 damage, no pieces, no blobs). From the seat with fixes below, every windup after the first was cancelled
  (29 downs in one fight). An x5 hit is dropped while the hit pause ctl+0x50 runs (60..123 after each down), which runs
  into the next windup's step 1, so the cancel lands ~100 ticks into each windup; the cycle is ~290 ticks and does ~70.
- **Gun dynamics (M, `stk`):** the left stick accelerates the yaw ~0.003 rad/tick^2 at full deflection (~0.001 at half,
  a dead zone below ~0.5), top speed ~0.078; at neutral it stops at ~0.01 rad/tick^2. The old bang-bang braked at
  2.6 v and overshot by 0.4..0.6 rad (half-period oscillation ~50 ticks).

### 58.2 The controller (`segments.G82_LOOP`, `scouts.g81_track`)

From the seat, per tick: the target is the x5 hull record (mask byte 1 & 0x80) facing the true barrel (normal toward
the barrel origin, kept while it faces; `g82_x5recs`) during a windup, else the body records; the lead uses the true
barrel origin (M = *(gun+0x118) + 0x90, origin M (0, 4, -8.2), `g82_barrel`) and the error is taken against the
barrel's own direction; stick: brake (neutral) inside v^2 / 0.02 + v, else at least 0.55 deflection (1.0 above 0.12
rad); fire when within 0.02 rad, not cooling (850 / 550) and ctl+0x50 <= 0. After a throw: wait for control, then
`g82_mount`. Seated healing from the status page (`segments.use_healing38`, mounted variant: back to action 0x38):
recovery A then B at health <= 30, from fight tick 1,500 at <= 20, only after 70 seated ticks (a heal right after a
mount failed once). **The mounted status page works (M):** A 25 -> 55, B 30 -> 60 and 20 -> 60 (latched).

### 58.3 The take

Segment `s39c_area21_phase2`: `_g79_tower`, `_g79_zip`, `_g79_mount` (GUIDED-56's walk, no deck wait), `_g82_fight`
(g81_track with G82_LOOP until phase 2's HP 0), `_g82_scene` (the scene 0x82C5C0, Cross every 120 on a waiting line,
until in control 40 ticks). Dry run = the scout tick for tick: 15,935 ticks; seated at 1,799 (55 / 54); four throws in
the first 546 fight ticks (the walk's burst blobs at +58 / +135, a piece at +276, the first, uncancelled burst at
+546: infection 54 -> 74 -> 89 -> 100, latched); after that no hit but the latch drain (2 every 240 ticks); 29 cancels,
743 rounds; phase 2 at 0 at take tick 12,918 (fight 1,798..12,918); the scene 0x82C5C0 12,918..15,935 leaves the
player at (100, 35, 224), counter 0x36 = 0xFF. Heals: A at +240 (25 -> 55), B at +745 (30 -> 60) and +5,485 (20 -> 60).

**Result: g78_area21_phase2 kept (try 1), 15,935 ticks (4:25), verify EXACT at vsync 15,935 (canonical blocks, Metal),
chain 77 takes. End: AREA21 on the deck at (100, 35, 224), in control, 24 / 100 (latched), charge 48; recovery B x1,
vaccine x1 (recovery A used); rifle 30 + 120, shells 4, napalm 4; tags 15; counter 0x36 = 0xFF.** Timeline: FIGHTS
`_g82_fight` (second form), SCENES (g78, 0) 'The second form falls' (labels resolve by take name, so a kept take's
SCENES entry applies only after `backfill --force`; g77's two SCENES entries still show their objective labels).

### 58.4 What failed and why

- `a04_use` from (40, 213) as the remount: too slow under fire (approach + face + settles), not a wrong point here.
- The first scout's gun-yaw op kept steering the stick after a throw and walked the player off the walkway.
- x5 aim at the bone centroid: rounds stopped on body records in front of it (round ends ~6 short); aim the x5 record
  that faces the barrel instead.
- x5 from windup step 2 (`x5_from` 2, body fire in step 1): worse (HP 270 left vs 20 at 9,000 ticks): step-1 body hits
  are dropped by the hit pause anyway, and the later cancel lengthens the cycle.
- A heal 1 tick after a remount: the status page did not complete (`heal_gap` 70 since).

### 58.5 Next (phase 3)

The player leaves phase 2 at 24 / 100 (latched: health cap 60, drain 2 / 240 ticks), with recovery B x1, the vaccine
(useless off the bed), rifle 30 + 120, shells 4, napalm 4. Phase 3 (the double, 2000 HP, phase23.md) needs the walk back
to the Gatling (~1,500 ticks: ~12 health of drain) and ~200 rounds with the beam (15) and its blob every 580..1091.
Options: (1) straight on from g78 (one B = to 60); (2) a fork back to g75/g76 for a booster or fewer infection hits
before AREA21 (the four arrival throws here cost 55 health and the latch: an arrival with no blobs in the air would
keep infection < 100 and the drain off); (3) avoid the arrival blobs (a hold on the zip pad until the walk's burst
blobs are gone, GUIDED-56 57.5 (2)). Keep: build/guided_play/g78 (kept) is the start for phase 3.

## 59. Lane GUIDED-58 (2026-11-17): S39 (4) phase 3 (the double) scouted from g78: option 1 fails, no take

Marks: **C** code (port em_area21_boot.c = 00137830 / 001381D0), **M** measured, **L** inference. All scouts from
g78's end (`build/guided_play/g78_area21_phase2/end.p2s`) with `scouts.g83_steps` (ops `p3`, `tr`/`trd`
(`G83Trace`), `heal`, `go`, `walk`, `beam`, `lines`, `climbs`, `pool`, `f3` = `g83_track`, the phase-3 Gatling loop,
untested because the gun was never reached). 16 scouts, all scratch (deleted).

### 59.1 The mechanics (confirmed or corrected)

- **Start (M):** the double (00137830, node 0x7BB0E0) stands at (102.9, 35, 162.0), 2000 HP, state 1 move 1, blob
  countdown ctl+0x32 = 1000, side 0. It enters move 2 about 20 ticks of world time in; the beam starts at once.
- **The beam reaches the deck everywhere tried (M):** one hit (15) and a throw (0x3E, ~90 ticks without control)
  every ~180 ticks, at (100, 224), (83, 188), (73, 162), (64, 211), (64, 222), (104, 176), (139, 175), (101, 261).
  With the 2-per-240 drain, 58 health lasts ~650..1,100 ticks on the deck in every one of 9 runs.
- **The beam line (M, `g83_beam`):** origin (5.62, 0.98, 0) in bone 4's matrix, direction bone 4's local x. Over 300
  ticks it sweeps elevation -18..+36 deg and yaw about +-12 deg around the bearing to the player, origin y 46..57,
  ~10 in front of the double. So the seat (needs +24 deg), the y-85 roof (+26) and the tower top (+29, 137 away) are
  inside its sweep; whether geometry covers them was not measured (corrects phase23's "pitch only from clip 1").
- **The pen (M, new):** from (100, 224) the player cannot leave a pen round the double. Walking stops (action 1, no
  motion) at z = 161.5 for x 73..118 (the floor rises 35 -> 36.9 just before it), at x = 64.5 for z 190..237, at x = 59
  for z 244..261, at z = 260.7 (x 100), at (115, 232) and at (138.7, 175.4). The live grid section at g78's end is open
  deck (y 35) at all of these, so the faces are other collision. (Corrected by the read of the double's arena (section 70.5),
  C: the faces are mostly static walls, not wreck pieces: the west building wall x 60 (z 190..237), a static wall x 53
  plus drums (z 244..261), the hull of [53] 0x827040 plus a static player-only wall at z 266.5 (north), the west face
  x 119.4 of a static block (115, 232), the wreck piece of key 0x1B by the east building (138.7, 175.4), and in the
  south a key-0x10 wall of kind 0x51 that tests only the player's moves, not the beam. The doors stay locked.) No ledge
  grab (Cross, the stick on the face: `try_climb`) at 13 points on these faces, including the drums 0x156620 (HP 1,
  attribute 0x46, never a ledge, C) at x 61.6..69.1, z 235..261. The ladder (x 51.5, z 123..130), and so the roof, tower, zip line and the Gatling, lie outside it.
- **Damage left to the player inside the pen (C/M, section 3 and endgame plan):** rifle 5 a round (x5 25) with
  30 + 120 rounds = 750 at most; shotgun 4 shells; napalm 4. The double has 2000. (Missed here, section 60: the
  knife's heavy stab does 60 a hit on the double, no ammunition; the beam is what stops it.) Body hits never make it hurt (a
  bullet sets no guard: 001381D0); an x5 hit makes it hurt (no beam) for 60..123 frames, x5 then stripped 240 frames.
- **Bugs (M):** volley bugs 0x12A5D0 are still live on the deck; the guard's stab loop (`stab`, `melee`) holds the
  player in place under the beam (m 0x37 between throws); `rock` alone does not free the walk either (the faces do
  the stopping).
- **Heal on foot while latched (M):** recovery B 24 -> 58 (60 cap, a drain tick during the page); the status page
  pauses the world. `segments.use_healing` needs `clips` relaxed (the latched idle clip is not 0); `g83_steps heal`
  passes any clip.

### 59.2 Result and decision

**Option 1 (straight on from g78) does not survive:** the Gatling is outside the pen and the deck is under the beam.
**Option 3 (a phase-2 arrival with no blobs, infection < 100) was not run:** it changes only the health brought into
phase 3 (100 instead of 60 after B: ~3 more beam hits of life); the pen and the beam do not depend on it, and the
player weapons cannot do 2000 from inside (corrected in section 60: the knife can, but not before the beam kills). **Option 2 (fork back before AREA21) has the same limit.** No take kept;
chain unchanged (g78, 77 takes).

What failed, one line each: the g79 line from the deck (stops at z 161.5, x 73); west along z 222..206 (x 64.5);
the x 60 line (z 173 / x 64.5); the east line (138.7, 175); north (z 260.7); climbs on every face (no grab).

### 59.3 Next (for the orchestrator)

A read lane before any more scouting: (1) the pieces' placement and collision (the class-0xB records [9]..[1] and
their uids at 0x70003250): is the pen closed, where is its gap; (2) how the original means phase 3 to be won from
the pen: what can damage the double (hit bits 0x1000 x4 / 0x2000 / 0x4000 / 0x5000 sources in 001381D0, any object
in the pen: 0x823B40 nodes at (95.8, 37.2, 161.6) and (105.6, 36.1, 165.6), [26] 0x826E60, [29] 0x826BB0, the
guide's "zip line between the deck and the walkway" if it exists in phase 3); (3) whether the player's hits on the
double carry x5 from the rifle (R2 first person on the x5 records, 25 a hit plus a hurt window without beam). The
phase-3 tooling (`G83Trace`, `g83_track` with a blob mode, `g83_beam`, `lines` / `climbs` probes) is in scouts.py.

Also fixed: GUIDED-57's controller edit had leaked into `g79_track` and `g80_track` (`brake_a`, `live_mount` names
they do not define); `backfill --force g77_area21_phase1` failed on it (NameError in `_g80_phase1`). Both functions are
restored to their pre-GUIDED-57 text, and the backfill re-ran (59.4).

### 59.4 g77 timeline backfill

`backfill --force g77_area21_phase1` (after the fix above): re-run exact (15,840 records equal, bytes equal, end
machine equal); timeline.json 6 beats, 5 events. Both SCENES labels now show: "Dennis: father and son" (0:10) and
"The creature changes into its second form" (4:01).

## 60. Lane GUIDED-59 (2026-11-17): S39 (4) phase 3, the knife at the double's feet: 60 a stab, but the beam still hits (no take)

Marks: **C** code, **M** measured, **L** inference. Plan: the double read's plan 1 (section 70.5; the heavy stab, class
0x1000 x 4 = 60, from inside the beam's origin). Five scouts from g78's end, each with recovery B first (`heal:1f`,
24 -> 58), then `scouts.g84_knife` (new, through `g84_steps` op `knife`: walk to a spot, stop where the walk is
blocked, face the double, heavy stab, wait for control, repeat; bugs or blobs within `blob_r` first; per-stab damage,
player hits with the beam's (t, perp), side flips, 0x8102B0 bit 2). All scratch, deleted; no states kept.

### 60.1 The mechanics (confirmed or corrected)

- **The knife works (M, confirms C):** the heavy stab (Square two ticks, no R1) takes 60 from the double (+0x34) per
  hit, landing 14..15 ticks after the press; the guard ctl+0x40 reads 29 just after (a 30-frame guard). From the west
  stop 5 of 5 stabs hit (2000 -> 1700), from the east 3 of 3, from the north 3 of 5 (the 2nd and 4th did nothing).
  No x5 (never 75). The hit word +0x36 is consumed inside the tick (never non-zero at a tick end).
- **The stab cycle (M):** control returns 56 ticks after a press, or 116..152 (the two alternate). About 100 ticks a
  stab: 34 stabs for 2000 is ~3,400 ticks.
- **The double stops the player (M, corrects double.md's L "actors do not block player movement"):** the walk ends
  ~14.8 from its centre (102.9, 162.0) on every side: (101.4, 36, 176.8) north, (88.2, 36.7, 163.2) west,
  (117.4, 36.5, 164.9) east. The knife reaches the body from there; the "6..8 from its centre, behind the hand"
  spot cannot be reached.
- **The beam still hits at every stop (M):** 15 and a throw (action 0x3E, ~90 ticks) about every 180 ticks while
  side +0xD = 1, during stabs too. All five runs died 730..890 ticks after the heal (four hits plus the drain). At the
  hit ticks the player's centre (y + 5) lay 6..12 off the bone-4 line of `g83_beam`, at t -0.7..+4.8 (by the origin):
  that line model does not predict misses (L: the hull test is wider, or the segment is not bone 4's x as modelled).
- **Bugs and blobs (M):** 16 volley bugs (0x12A5D0, 30 HP) followed the player in to 3..5 units; none grabbed in these
  runs. No double blob (0x14D1E0) spawned before the deaths (its countdown, 1000 at the start, 979 after the heal,
  had not run out). 0x8102B0 bit 2 was set for 68 ticks once or twice a run (meaning not read).

### 60.2 Result and decision

**Plan 1 fails on the beam, not on damage.** ~3,400 ticks of stabbing at ~1 beam hit per 180 ticks is ~19 hits
(~285 health) against 58 (cap 60 under the latch). **Plan 2** (a point-blank R2 rifle x5 round every 240+ frames: 25 and a hurt window of 60..123 frames
without the beam) could at best take about half the beam time away
(~10 hits): still far past 58, so it was not run. No take kept; chain unchanged (g78, 77 takes).

What failed, one line each:
- (103, 167): walk stopped at (101.4, 176.8) by the double; 3 stabs hit (1820), dead at tick 785.
- (90, 163): stopped at (88.2, 163.2); 5 of 5 hit (1700), dead at tick 893.
- (116, 163): stopped at (117.4, 164.9); 3 of 3 hit (1820), dead at tick 732.
- Two controller bugs in the first tries (fixed before the runs above): the walk released the stick whenever the
  action was not 0 (1 / 5 while moving), and nearby bugs pulled the target off the walk.

### 60.3 Next (for the orchestrator)

The knife is a free finisher (60 a stab, any side, from the 14.8 stop) but cannot carry the fight alone under the
beam. The choice is double.md's "If the knife fails": a fork back for the six-shot grenade launcher (280 a grenade,
class 0x2000, every hit a hurt = no beam), with the knife between grenades. Tooling for it: `scouts.g84_knife`
(stop-point stabbing, the per-stab and per-hit log) and `g84_steps` op `rel` (the player on the beam line).

## 61. Lane GUIDED-60 (2026-11-17): the six-shot grenade launcher found and registered (s37b2); it is NOT reachable from g70's end

Marks as section 3 (**C** code, **M** measured). Sources: heightmap.py and the attribute polygons of the port's AREA19
sub 0 EMCL, the door table (port assets, placements 27 / 31), 0015D4C0 (C), 0017C580 (C), the live pool. Scouts
`s60_*` from g55's end (the only kept state on the y-265 deck): `g71_steps` / `g74_steps` with the new beats,
`scouts.g83_zipdbg` (a per-tick trace of the cable), and `g17_run` for the straight scout.

### 61.1 The route (C, then M)

- **The way up.** The deck's catwalk (x 1006..1030, y 265) carries a ladder (attribute 0x32, face x 1006.4, z
  921.6..929.5, y 265 -> 290) onto the y-290 roof (x 950.6..1004.6, z 911..939.6; 0x50 railings with a gap at the ladder).
  The cable's pad (attribute 0x20, x 959.5..970.5, z 919.6..933.6, y 292) is on that roof, under the cable (attribute
  0x3C along x 965: y 317.8 over z 916..931, sloping to y 300.8 at z 810.6, level to z 790.6). Entry 0 (1022, 265, 1103)
  south along x 1017 to (1009, 925.5), the ladder facing -x, west to (965, 926.5): 696 ticks (M).
- **The ride (M, `g83_zipdbg`).** Cross facing -z: action 0x29 (about 100 ticks), then 0x2A; the stick held down (ly
  0xFF) rides south at 1 a tick from z 926.6 to 795.6 (y 295 -> 278). At the end the player **stays hanging** (0x2A,
  clip 0x181), not 0x2B as in AREA21. Holding the stick on there ended a first scout in the pit (y 130), so the beat
  releases it at z < 796 and presses Cross: the player drops onto y 265 at (965, 795.6).
- **The box and door [31] (M).** The ride ends inside a box (x 950..980, z 790..820, y 265; walls to y 305). Its south
  wall holds door [31] (001BC350, door id 4, record (3, 4)) at (960.5, 265, 788.3). Use from (960.5, 795) facing -z:
  entry 4 at (965.5, 265, 776.3), the launcher's room (x 925..980, z 720..787). The node at (928.2, 265, 759) is a
  prop (0x1C4820), not a door; its Use is refused.
- **The items (M, `take_item` from the floor).** g[1] the six-shot grenade launcher C64 0x03 (949, 265.2, 760.8) from
  (953, 765) at yaw -2.38. g[5] recovery A (type 0x1E, 971, 274.9, 731.9) and g[6] napalm (type 0x15, 975, 275.6,
  732.6) stand on boxes, and each is taken from the floor north of it facing -z. The three take about 1,050 ticks, and
  they give **grenades 0 -> 6**, napalm 4 -> 5 and one recovery A. Another pickup (type 0x10) lies at (951.9, 130,
  833.1) in the pit and was left.
- **The way out (C, M).** Door [31] from the room side (Use facing +z at (960.5, 781)) gives entry 3, in the box. The
  box's north wall (z 820) has no polygon between y 265 and 305 over x 950..980 (the cable's way in). A full-stick walk
  north off its edge at x 958 drops 55 onto the y-210 floor, west of its railing (x 969.3). 0017C580 puts a 50..104
  drop in the 5-damage band unless it is a gait-3 landing facing the stick. **Measured: no damage**, landing at (958,
  210, 844.7); door to floor, 650 ticks.
- **Into the entry-10 rooms (M).** This is a19c_06's line reversed. Go west and north round the floor's railing (z
  879), then down the stair (0x35, z 881..894) east to y 159, then (978, 868), (985, 838), (1005, 833) to (1026,
  837.3). Use door [27] facing +x (lock bit 2 has been set since g11): entry 1 at (1049.2, 170, 832.5). Then (1055, 836),
  (1065, 845), (1072, 857) to (1088, 861), north of the entry-10 platform; a walk to (1080, 855) is blocked by the
  platform. From there g71's beats run unchanged: a19b_01_ledge, `_g73_tag11`, `_g73_back`. The end is AREA13 entry 7.
- **Why not from g70's end (C: EMCL; M: section 19).** The entry-10 rooms and the y-210 floor reach the deck (y 265)
  nowhere:
  - The deck and catwalk are 55..70 above them (the y-210 floor, the y-195 platform), and the ledge climb tops out
    about 40 up (0015D4C0 case 0x3D).
  - The 0x50 railings at x 1005.6 / 1006.2 collide in AREA19.
  - The only ladders up from that side end at AREA13 (entry 10) and at sub 1 entry 7, west of [34]'s key-8 cell (a
    dead end).
  - The cable is one-way, and its box opens only downward.
  
  **So the launcher is reached only through AREA19 entry 0:** AREA03 sub 0's slider [15] (g55's line), door [25] from
  AREA03 sub 0 entry 1, or the tower (sub 1, ladder 694). The loop then comes back through door [27] and entry 10's
  ladder, so it can replace g71 and end where g71 ends.

### 61.2 The segment

`s37b2_area19_tag11_gl` (`S37B2`, guard rock, stab, heal; done = AREA13 entry 7) has these beats:
1. `_g83_roof`
2. `_g83_zip`
3. `_g83_door_s`
4. `_g83_items`
5. `_g83_out`
6. `_g83_door27`
7. `_g83_to_ledge`
8. `a19b_01_ledge`
9. `_g73_tag11`
10. `_g73_back`

It starts at **AREA19 entry 0** (the deck). Its end is g71's end, so **s37c needs no change**. OBJECTIVES has an entry
for every new beat. No PLAN row was added.

**Straight scout (M, `g17_run`, from g55's end, no checkpoints, `--save`): passed.**
- 8,253 ticks.
- End: AREA13 entry 7 at (1070.14, 160, 844.9), the same as g71's end.
- 55 / 20 (no hit, no bite), charge 48, **tags 14 (tag 11 taken)**, the knife.
- **Grenades 6**, napalm 5, shells 7, recovery A taken.
- Bugs came within 8.6..11 and two generator pads within 15, but nothing hit.

On g55's timeline these are g55's vitals. From the real fork they will be the fork's vitals.

### 61.3 What failed and why (M)

- `_g83_zip` waiting for action 0x2B: the ride's end in AREA19 stays 0x2A. The stick held on for 900 ticks ended in the
  pit (y 130); fixed (release at z < 796).
- `_g83_to_ledge`'s first point (1046, 837): behind entry 1 (1049.2, 832.5), so 'blocked'; dropped. (1080, 855):
  blocked by the entry-10 platform's corner; replaced by (1072, 857), (1088, 861).
- One piecewise scout (`rbs` chain from s60_d27) stopped in `_g73_back`'s ledge shuffle at z 915.9 ('blocked', after
  one bite: infection 32). The straight scout passed the same beat with no bite; treat it as the bugs' timing, and keep
  the stab guard.

### 61.4 Next (for the orchestrator)

**Fork point: g69, not g70.** The brief's fork (g70's end, AREA13 entry 5) cannot reach the launcher without going
back to AREA04 first. That would mean s37c's route twice, about 10,200 extra ticks. Forking at **g69's end** (AREA04 sub
1 entry 1) replaces g70 and g71 with:
1. **A new approach segment (not read or scouted):** AREA04 sub 1 east balcony -> AREA03 -> AREA19 entry 0. These
   recorded lines apply, all in the other direction or from another entry:
   - g58's upper-level line, with its two running jumps, reversed to entry 2 / door [44] (AREA03 sub 1);
   - g57's door [13] / lift / tunnel reversed, or g52..g55's sub 1 -> sub 0 -> slider [15];
   - S32C (`_g58_sub0`, `_g58_lift`) for the sub-0 lift and the slider.
   
   Read whether the AREA04 jumps reverse before scouting.
2. Then `s37b2_area19_tag11_gl`, then g72 onward unchanged.

Commands, in order, once the approach is registered (PLAN rows: g70 -> the approach segment, g71 -> s37b2):
1. `.venv/bin/python tools/record_guided_run.py fork g69_area01_area04`. It moves g70..g78 into
   `_tries/<take>/abandoned`, which is deleted once the new branch passes them. So fork only when the approach and
   s37b2 have dry-run clean from g69's end.
2. `take g70_<approach> --segment <approach> --dry --tries 1`, then the take.
3. `take g71_area19_tag11_gl --segment s37b2_area19_tag11_gl --dry --tries 1`, then the take.
4. Re-record g72..g78 with their segments in order, each `--dry --tries 1` first: `s37c_area13_area04`,
   `s38a_area04_area20`, `s38b_area20_tag8`, `s38c_area20_area21`, `s39a_area21_prep` (with the grenades, below),
   `s39b_area21_phase1`, `s39c_area21_phase2`.
   
   Re-run the checkpoint-found waits (phase 1 / 2 aims) on the new timeline (section 8 pitfall).
5. Phase 3 with grenades (280 each, a hurt each: about 8 hits, six held + 12 from AREA21's pickup).

If the orchestrator keeps the g70 fork: the new stretch is s37c's route back to AREA04, then the approach, then s37b2,
then s37c again.

**AREA21 prep (s39a) for the boxed grenades g[3] (47.8, 35.1, 74.4, type 0x14, +12):** break its box (the knife's
heavy stab or the light melee, from the north) and `take_item` from the floor beside it before the trigger [32]. This
needs one scout, since the box's kind and HP are not read.

**Tool changes.** segments.py: beats `g83_roof`, `g83_zip`, `g83_door_s`, `g83_items`, `g83_out`, `g83_door27`,
`g83_to_ledge`, `S37B2`, the segment `s37b2_area19_tag11_gl`, OBJECTIVES. scouts.py: `g83_zipdbg` (args yaw, lx, ly,
ticks[, drop]).

**States kept** (save-exact unless noted, on g55's timeline, not the fork's):
- `build/guided_scout/s60_pad` (on the pad);
- `build/guided_scout/s60_straight` (`--save`, the segment's end).

The others were deleted.


## 62. Lane GUIDED-61 (2026-11-17): the approach from g69's end registered (s37x); approach + s37b2 pass straight from g69

Marks as section 3 (**C** code, **M** measured). Sources: heightmap.py on the port's AREA04 sub 1 EMCL and on the live grid
(`scouts.g18_grid`, AREA04 sub 1), the live pool, 0015EC50 (section 16: the 4.01 test reads the gap's floor, not the
landing). Scouts `s61_*` from g69's `end.p2s` and save-exact states made from it; `scouts.g84_jsearch` (running-jump tries
from one fork checkpoint). Nothing forked, no take recorded.

### 62.1 The route (M)

1. **`_g84_pillar`.** Entry 1 (545.5, 54.9, 384.9) north along the east balcony (g60_balcony's walk reversed) to the
   pillar top's east end (522, 156): 357 ticks, nothing met. Two live boxes stand on the pillar top at (487, 147); the
   line along z 158 passes them.
2. **`_g84_machine`** (g25_east reversed). Run west along z 158 from x 520, the stick toward (445, 122) from x 486, Cross
   at x <= 476: past the wall corner (468, 140) through the alcove's open side (z 140, x 416..462), landing on the
   machine (436.6, 50.9, 117.6). Presses at x 474, 476 and 478 all landed; x 471 fell into the pit (the corner).
3. **`_g84_strip`** (g25_machine reversed). The strip's east end is closed. The live box 0x1551B0 (401.7, 54.9, 157.5,
   about 20 wide, top 69) stopped jumps at x 413 at y 60, and the strip's own east face stopped them at x 409.3 below y
   55. Of 24 tries, 15 fell into the pit (floor 15) and one stayed on the machine. So the jump goes past the box's north side onto
   the lift [36]'s pillar top (x 392..405, z 168..182, y 53.9) or the strip's corner beside it.
   - The line: from about (438.6, 117.6) run +z between the top's posts, the stick toward (400, 160) from z 130, Cross at
     z 135.
   - The family (from x 440, turn at z 129..130, targets (398..400, 152..165)) landed there three of three. From x 427,
     two of four.
   - The machine's bug (0x12A5D0 at about (447, 53, 136)) bit (+12 infection) while a calm walk stood on the machine. The
     beat therefore first stands guarded with the heavy stab until no bug is within 14 for 30 ticks (at most 240), and
     no bite followed.
4. **S20's beats unchanged:** `_b1_crate39` (the crate climb from (396, 171.5) is on this pillar top), `_b1_boxes`,
   `_b1_jump` (S20's own direction, south from the raised platform) and `_b1_door44`. The arrival is AREA03 sub 1 entry 0
   (257, 55, 636.5).
5. **`_g84_sub1`** (g25_door24 reversed). The passage east, the stair 164 down, the y-45 platform, the stair 165 down to
   (425, 648), then `a03e_door25` from (425, 648) by (430, 625) to (436, 606), facing -z: sub 0 entry 0 (432, 25, 569.4).
   The deck's leaper did not act.
6. **`_g58_sub0`** as S32C. One pod strike (-5) at (257, 0, 480), as in g55.
7. **`_g84_lift`.** This is `_g58_lift` with every grab rocked off: `g84_face` rocks all of A19D_GRABS, and it allows
   12 tries. Then `a03f_top`, the tunnel and the slider [15]: AREA19 entry 0.
   - **Failed with `_g58_lift` itself** (scout s61_a19, first run):
     - A leaper spat (+20 infection) at the doorway, then held the player (action 0x3C) at [10]'s use point.
     - `rc.a13_face` / `a13_settle` shake only 0x3B / 0x3E, and the beat is calm, so the hold was waited out: five
       bites, 80 -> 0.
   - `_g58_lift` is unchanged; g55 is kept and recorded with it.

### 62.2 The segment

`s37x_area04_area19` (`S37X`, guard rock, stab, heal; done = AREA19, entry 0): `_g84_pillar`, `_g84_machine`,
`_g84_strip`, `_b1_crate39`, `_b1_boxes`, `_b1_jump`, `_b1_door44`, `_g84_sub1`, `_g58_sub0`, `_g84_lift`. OBJECTIVES has
every new beat. PLAN rows: `('g70_area04_area19', 's37x_area04_area19')`, `('g71_area19_tag11_gl',
's37b2_area19_tag11_gl')`; g72..g78 rows unchanged.

**Straight scouts (M, `g17_run`, no checkpoints, each `--save`):**

| Run | From | Ticks | End | Vitals and items |
|---|---|---|---|---|
| s37x | g69's `end.p2s` | 7,932 | AREA19 entry 0 (1022, 265, 1103.19) in control | 80 / 17 (one pod strike), charge 48, tags 13, shells 4, napalm 4, grenades 0 |
| s37b2 | s37x's straight end | 8,297 | AREA13 entry 7 (1070.14, 160, 844.9) in control | 80 / 29 (one bite on the ledge, +12, near (1098, 170, 902)), charge 48, **tags 14**, **grenades 6**, napalm 5, shells 4, recovery A taken, the knife |

Shells at g69 are 4 (the pool, `player().pools`), not 7.

### 62.3 What failed and why (M)

- Pillar -> machine, Cross at x 471: hit the alcove's corner (468, 140) and fell into the pit.
- Machine -> strip, 15 of 24 tries (the aims at the strip's open part, z 144..166, and the steep turns): stopped by the strip's east face (x 409.3, below
  y 55) or the box (x 413, y 60), and fell into the pit (y 15).
  - Pressing at x <= 425 from the west lane came after the walk-off at the machine's west edge (x 423.3): a fall
    (0x0B), no jump.
  - The way out of the pit is the hall floor (S20's lift [36] line, gunners), so the beat must not fall.
- A guarded walk to (440, 113) on the machine stood at (438.6, 117.6): something on the machine top stops it there.
  The stand point is (438.6, 117.6).
- `_g58_lift` at the doorway: a leaper's hold (0x3C) waited out in calm, death (62.1 step 7).

### 62.4 The fork and record commands (for the recording lanes)

Run them in this order. Each take: `--dry --tries 1` first, then the take, then `verify`. The tool is the decomp `.venv`
python on macOS arm64; the fork runs under Rosetta and is hidden.

```
.venv/bin/python tools/record_guided_run.py fork g69_area01_area04
.venv/bin/python tools/record_guided_run.py take g70_area04_area19 --segment s37x_area04_area19 --dry --tries 1
.venv/bin/python tools/record_guided_run.py take g70_area04_area19 --segment s37x_area04_area19 --hidden
.venv/bin/python tools/record_guided_run.py verify g70_area04_area19
.venv/bin/python tools/record_guided_run.py take g71_area19_tag11_gl --segment s37b2_area19_tag11_gl --dry --tries 1
.venv/bin/python tools/record_guided_run.py take g71_area19_tag11_gl --segment s37b2_area19_tag11_gl --hidden
.venv/bin/python tools/record_guided_run.py verify g71_area19_tag11_gl
```

Then re-record g72..g78 under their old names and segments, one at a time, each dry first:
- `g72_area13_area04` with `s37c_area13_area04`;
- `g73_area04_area20` with `s38a_area04_area20`;
- `g74_area20_tag8` with `s38b_area20_tag8`;
- `g75_area20_area21` with `s38c_area20_area21`;
- `g76_area21_prep` with `s39a_area21_prep` (add the boxed grenades g[3] first, section 61.4);
- `g77_area21_phase1` with `s39b_area21_phase1`;
- `g78_area21_phase2` with `s39c_area21_phase2`.

Re-run the checkpoint-found waits (the phase 1 / 2 aims) on the new timeline (section 8 pitfall).

`fork` moves the old g70..g78 into `_tries/<take>/abandoned`. They are deleted only once the new branch passes them, so
fork only when the dry runs above can follow at once.

Notes for the recorders:
- g70 and g71 differ from the straight scouts only if the replay differs: both segments passed with no checkpoint.
- The vitals on the new branch are higher than the old g70/g71 (80 / 29 at g71's end against 55 / 20 on g55's
  timeline), and grenades 6 / napalm 5 / one more recovery A are held from g71 on.
- The `timeline` / `chapters` checks apply as usual. No scene of 12 s or more is expected in g70; g71 has none either
  (section 61).

### 62.5 States kept (save-exact unless noted; on g69's timeline, the fork's own)

- `build/guided_scout/s61_mach` (on the machine, after `_g84_machine`): for a re-search of the strip jump.
- `build/guided_scout/s61_door44b` (AREA03 sub 1 entry 0, after `_b1_door44`, 85 / 17).
- `build/guided_scout/s61_straight_x` (`--save`, AREA19 entry 0: the approach's straight end).
- `build/guided_scout/s61_straight_b2` (`--save`, AREA13 entry 7: s37b2's straight end).

The other `s61_*` scratch folders were deleted.

**Tool changes.**
- segments.py:
  - `turn_jump` (a running jump with a turn, any direction; returns the take-off, the landing and a trace);
  - `g84_pillar`, `G84_MACHINE` / `g84_machine`, `G84_STRIP` / `g84_strip`, `g84_sub1`, `g84_face`, `g84_lift`;
  - `S37X`, the segment, OBJECTIVES and the two PLAN rows.
- scouts.py: `g84_jsearch`.

### 62.6 Recorded (GUIDED-62, 2026-11-17)

Forked back at g69 (`fork g69_area01_area04`); the old g70..g78 are in `_tries/<take>/abandoned` (kept until the new
branch passes them). Each take: dry run, take (try 1), `verify` exact with canonical blocks. No scene of 12 s or more in
either take, so `timeline.SCENES` is unchanged.

| Take | Segment | Ticks | End | Vitals (hp / inf, charge) | Items |
|---|---|---|---|---|---|
| g70_area04_area19 | s37x_area04_area19 | 7,932 | AREA19 entry 0 (1022, 265, 1103.19) | 80 / 17, 48 | tags 13, shells 4, grenades 0, napalm 4 |
| g71_area19_tag11_gl | s37b2_area19_tag11_gl | 8,297 | AREA13 entry 7 (1070.14, 160, 844.9) | 80 / 29, 48 | tags 14, grenades 6, napalm 5, shells 4, the six-shot launcher, recovery A |

Chain: 70 takes, 2:48:27. **g72 (`s37c_area13_area04`) failed its dry run at 5,251 ticks** in `_g74_boom_up`: "the slope up
to the boom: waypoint 3 (660, 972) not reached", at (641.4, 177.5, 971.0), yaw 1.657, 75 / 29. The dry left no folder; g72
is not recorded. The beats before it (door 20, the roof, the west jump, the ladders, the stair) passed. g73..g78 are not
re-recorded.

## 63. Lane GUIDED-63 (2026-11-17): g72..g75 re-recorded on the grenade branch (from g71's end)

Marks as section 3 (**C** code, **M** measured). Scouts: `scouts.g85_trace` (new: every tick's position, yaw, action,
clip, pad and the actors within R; `@R!` lists every live pool record, not only `threats.POLICY`'s) and `g17_run`
straight scouts, from g71's / g74's `end.p2s` and save-exact states. All scratch, deleted.

### 63.1 The fixes (M)

- **g72, `_g74_boom_up` (the GUIDED-62 failure).** From g71's end a beast (0x141D20, 300 HP, slot 22) follows the
  player up the slope from the south yard. The walk to (660, 972) at tol 1.5 stopped 1.9 short at (658.1, 972.0); the
  beast then stood about 12 off and its body pushed the player west up the slope to (641.4, 177.5, 971.0), facing the
  waypoint (scout s62_boomt). The beast never hit. Fix: the slope walk's tol is 2.5, so the walk goes on at once.
  The next waypoint, (650, 990.5), is orbited (the run's turning circle, radius about 4.3) until `a13c_walk`'s limit
  and is passed within its slack 4; this held in the scout, the dry run and the take. The beast fell behind.
  - The +12 infection at (661, 160, 1252) in `_g74_button15` came with no listed creature near (section 63.2).
- **g75, `_g77_exit` (dry run failed: infection 81 > 50).** Two causes, both new on this branch.
  1. The approach to `G77_RECB_USE` (55.5, 273.5) stops at (54.7, 270.4) and stood there 200 ticks. A bug
     (0x12A5D0) came from (88, 282) to 5 off and waited. `take_item` is calm, so after the pickup it grabbed (0x3B) and
     the grab was waited out: 330 ticks, -18, infection +40 (scout s63_c).
  2. A **spit**: projectile 0x1E2E80 flies along z 271 from the east at y about 96..104, then the impact 0x1EA240,
     action 0x3E, **+12 infection and no damage** (scout s63_c4, every pool record listed). Its shooter was not
     identified; the bug (88, 282) east of the corner was the only creature that way. The monitor cannot see the
     projectile (it reads only `threats.POLICY` behaviours), so the event says `near: []`.
  - Fix (`g77_take_guarded`, on by `G77_RECB_GUARDED`; `take_item` is unchanged): the Use from where the approach
    stops (`G77_RECB_USE2` = (54.7, 270.4), yaw 0.27; Use at tick 121), the item page closed guarded (rock, stab),
    only 5 ticks in control, then away south-west by (47, 258) out of the spit's line, then the old run east.
  - Tried first and dropped: a guarded clear (step toward any bug within 14, stab it) before the take ended before
    the bug arrived and the spit bit (+12); a guarded hold after the take was bitten by the spit (+12).
- **Tool fix: scene labels in live timelines.** A take's `timeline.json` was built in its try folder, so the labels in
  `timeline.SCENES` / `MOVIES` (keyed by the take's name) never applied live; earlier lanes relabelled with
  `backfill --force`. `timeline.build` / `take_events` now take the name (`record_guided_run.write_timeline` passes
  it). g73's two labels were restored with `timeline.refresh` (no re-run); g75 got its labels live.

### 63.2 The takes (M)

Each take: dry run (`--tries 1`), take, `verify` exact (canonical blocks, Metal), `timeline`. All kept on try 1.

| Take | Segment | Ticks | End | hp / inf, charge | Grenades, napalm, shells | Tags | Notes |
|---|---|---|---|---|---|---|---|
| g72_area13_area04 | s37c | 9,733 | AREA04 sub 1 entry 7 (570.7, 54.9, 244.6) | 75 / 41, 48 | 6, 5, 4 | 14 | sentry -5 at the ladder's foot as before; +12 infection at (661, 160, 1252) in `_g74_button15`, no listed creature (likely a spit, 63.1) |
| g73_area04_area20 | s38a | 4,539 | AREA20 entry 0 (94, 190, 104) | 75 / 41, 48 | 6, 5, 4 | 14 | no hit; the radio played with Cross every 120 ticks |
| g74_area20_tag8 | s38b | 3,764 | AREA20 (29.84, 90.32, 230.07) | 60 / 41, 48 | 6, 5, 4 | **15** | deck wait 650 and box wait 300 held on this timeline (no re-search); pod -5 twice, -5 near the gunner; dog tag 8 at 1:00 |
| g75_area20_area21 | s38c | 4,247 | AREA21 entry 3 (35.7, 48.0, 210.33) | 60 / 41, 48 | 6, 5, 4 | 15 | no hit; recovery B g[4] taken; knife and 15 tags checked |

Healing items at g75's end (C64 0x1E / 0x1F / 0x20): recovery A 1, recovery B 2, MTS vaccine 1 (at g71's end 1 / 1 / 1;
the brief's "recovery A x2" reads 1). Chain: 74 takes, ending at g75 (about 2:55:05).

The old g72..g78 still sit in `_tries/<take>/abandoned` after the new g72..g75 passed: the tool did not remove them.
They were left alone (orchestrator decision).

### 63.3 Next

g76 (`s39a_area21_prep`) from g75's end: add the boxed grenades g[3] first (section 61.4), then g77 / g78 with the
phase 1 / 2 aims re-searched on this timeline, then phase 3 with grenades (section 62.4). Vitals are 60 / 41 (the old
g75 was 55 / 17): infection is 24 higher, so plan the vaccine or a booster before phase 3.

**States.** Deleted as superseded by the kept g70 / g71: `s60_pad`, `s60_straight` (sections 61) and `s61_straight_x`,
`s61_straight_b2` (62.5). Kept: `s61_mach` and `s61_door44b` (62.5, mid-g70, for a re-search of the strip jump).

**Tool changes.** segments.py: `g74_boom_up` slope tol 2.5; `G77_RECB_GUARDED`, `G77_RECB_USE2`, `g77_take_guarded`,
`g77_exit` (the guarded take and the (47, 258) leg). scouts.py: `g85_trace`. timeline.py / record_guided_run.py: the
take name for live labels.

## 64. Lane GUIDED-64 (2026-11-17): g76 re-recorded with the boxed grenades (18 held); phase 1 dry-run passes (no take yet)

Marks as section 3 (**C** code, **M** measured). Scouts from g75's / g76's `end.p2s`: `g17_run`, `g17_items`,
`g78_steps`, `g85_trace` and the new `scouts.g86_search` (a checkpoint search of a segments wait constant). All scratch
(`build/guided_scout/s64_*`), deleted.

### 64.1 g76: the boxed grenades (M)

- **The box over g[3]** is a 0x1551B0 box (hp 1) at (52.1, 35, 72.9), on the deck south of the west building; grenades
  g[3] (00219550, type 0x14) lie at (47.8, 35.1, 74.4). The box's hull stops a walk about 11.5 from its centre (as g[8]'s
  box on the east roof): a walk toward (52, 84) stopped at (54.4, 84.3).
- **New beats** (segments.py): `_g86_grenades` (from entry 2 by (100, 160), (62, 110), (56, 95); `break_box` with the
  light melee from (54.5, 85); `take_item` from (47.8, 77.9) facing -z) and `_g86_west_in` (north along x 56 to door
  [33], entry 5, counter 0x35 = 3). S39A = the old nine beats with these two in place of `_g78_west_in`.
- Refills [36] / [39] skipped as before: the rifle was never fired since (00157CE0 refuses a full rifle, 55.1).

| Take | Segment | Ticks | Verify | End | hp / inf, charge | Items | Grenades, napalm, shells |
|---|---|---|---|---|---|---|---|
| g76_area21_prep | s39a | 6,500 (1:48) | EXACT at vsync 6500 (canonical, Metal) | AREA21 entry 5, the west room (35.29, 35.2, 125.26), counter 0x35 = 3, flag 0 | 100 / 0, 48 | recovery A 2, B 3, vaccine 1, the knife, tags 15 | **18**, 5, 4 |

Straight scout, dry run and take all reached on try 1. Timeline: 10 beats; vaccine 0:06, recovery B 0:33, the bed 1:02
(60 -> 100), grenades +12 at 1:29, recovery A 1:45. Chain: 75 takes.

### 64.2 Phase 1 on this timeline (M)

1. **The spray on the zip pad.** Straight from g76's end, a leap in the west sprayed four blobs (0x14C220) that reached
   the pad 79 ticks into `_g79_zip`'s grab: -15, +20, a throw, and the grab never reached 0x2A (dry run 1 failed there).
   Holding on the pad does not help: waits 0..360 there (`G86_ZIP_WAIT`, beat `_g86_wait`, in no segment) were all hit.
2. **A wait in the west room before the trigger** (`G86_PRE_WAIT`, beat `_g86_prewait`, first in S39B) re-rolls the
   fight. `g86_search` (search waits 2, 32, .., 212) gave clean mounts at 62, 152, 182. **The search is not exact:**
   it pre-steps two pad-released ticks and resends the pad after each restore (a restore puts the state's carried stick
   hold back on the controller, which `pad_strict` rejects). 60 straight was clean to the seat, but 150 straight was hit
   on the pad. Treat its hits as leads and confirm each one with a straight dry run.
3. **Wait 60, the old `g80_track` (dry run 2): dead.** The fight ran about 12,900 ticks. Throws by blobs (50 / 45 at
   fight tick ~9,800, 35 / 60 at ~12,250) were each followed by `a04_use`'s slow walk back to the seat. On that walkway
   volley bugs (0x12A5D0) came within 7 and grabbed (0x3B, -18, -17): the player died, and the game went back to the
   title ("frame step skipped").
4. **The fix (`g80_track`, options off by default; on in `G80_LOOP`):** `live_mount` remounts at the live point
   (`g82_mount`, as phase 2), and `heal_at` 30 with `heal_items` (0x1E, 0x1F) heals from the status page while seated
   (`heal_gap` 70). `seated` is reset on a throw. **Dry run 3 (wait 60, the fixed loop): reached, 12,864 ticks (3:34).**
   Phase 1 went down at 3:08, and the phase change ended in control. End 95 / 0, charge 48, tags 15, counter
   0x36 = 0x11.
   - Grenades are not spent: the seat fires the Gatling, and the guard's `shoot` uses the rifle.

### 64.3 Next

1. **g77:** `take g77_area21_phase1 --segment s39b_area21_phase1 --hidden --tries 2`, then `verify` and `timeline`. The
   dry run above is the plan.
   - If the take differs from the dry run, re-run the dry run first.
   - If phase 1 then fails, try `G86_PRE_WAIT` 180 with a straight dry run.
   - Check that `SCENES` (g77, 0 / 1) still label the 0x82B5E0 and 0x82BEC0 stretches.
2. **g78** (s39c, `G82_LOOP`).
   - Arrival option 3 (58.5): phase 1 now ends at 95 / 0, so an arrival with no blobs in the air keeps the infection
     latch off.
   - `g81_search` (deck waits) and a pad hold are the tools.
   - Prefer straight dry runs over `g86_search`, given its pad caveat.
3. **Phase 3:** double.md with 18 grenades (280 each, a hurt each, about 8 hits), then knife stabs in the hurt
   windows.

**States.** None kept (all `s64_*` deleted). `s61_mach` and `s61_door44b` (62.5) are untouched.

**Tool changes.** segments.py: `G86_BOX`, `G86_GREN`, `g86_grenades`, `g86_west_in`, `G86_PRE_WAIT` (60),
`G86_ZIP_WAIT`, `g86_wait`, `g86_prewait`, S39A / S39B updated, `G80_LOOP` + live_mount / heal_at, three OBJECTIVES.
scouts.py: `g80_track` options `live_mount`, `heal_at`, `heal_items`, `heal_gap`; `g86_search`.

## 65. Lane GUIDED-65 (2026-11-17): S39 (2) phase 1 recorded (g77) on the grenade branch; phase 2 and phase 3

Marks as section 3 (**C** code, **M** measured). Scratch in `build/guided_scout/s65*`.

### 65.1 g77: phase 1 (M)

`take g77_area21_phase1 --segment s39b_area21_phase1 --hidden --tries 2` reached on try 1 with the dry run's exact
length (64.2, item 4), so no dry-run re-run was needed.

| Take | Segment | Ticks | Verify | End | hp / inf, charge | Items | Grenades, napalm, shells |
|---|---|---|---|---|---|---|---|
| g77_area21_phase1 | s39b | 12,864 (3:34) | EXACT at vsync 12864 (canonical, Metal) | AREA21 on the walkway (84.5, 35, 221.0), counter 0x36 = 0x11 | 95 / 0, 48 | recovery A 2, B 3, vaccine 1, the knife, tags 15 | 18, 5, 4 |

Timeline: 7 beats; Dennis's scene 0:11, the fight 1:13..3:08, the second form's scene 3:12 (both SCENES labels show).
Chain: 76 takes.

### 65.2 g78: phase 2 dry run (M)

A straight dry run from g77's end, with S39C and `G82_LOOP` unchanged (`take g78_area21_phase2 --segment
s39c_area21_phase2 --hidden --dry --tries 1`), **reached on try 1: 15,530 ticks, phase 2 down (counter 0x36 = 0xFF),
end 80 / 44, charge 48, tags 15.**
- Infection stays under the 100 latch, unlike the old g78 (24 / 100). So the arrival needs no zip-pad hold, and
  option 3 of 58.5 is not needed.
- The Gatling fires its own rounds, so the 18 grenades are untouched (not read in the dry run; check the take's end.json).
- No take was recorded yet: the lane stopped at its context cap.

### 65.3 Phase 3 with grenades: what is read and written, untested (C)

- **Fitting the launcher (C, 00211970 / 00218D90 / 0020B210 / 0017A970).**
  1. In the status hub, the right hover enters the SPR4 SCREEN.
  2. Its hover 6 (lower left; help words 0x2821B4 = 1, 0x2821B8 = 2) is LOWER U.R.S.
  3. That page lists the held units C64 0x00..0x04 in index order. At g77's end those are 0, 1 (shotgun), 3 (the
     six-shot launcher) and 4, so the six-shot is entry 2. The cursor starts on entry 0, and DOWN moves it.
  4. Cross on an entry that is not fitted opens the Yes / No prompt on No. LEFT, then Cross, commits
     D_00810CA6 = the entry.
- **Firing (C).** With D_00810CA6 = 3, the armed stance (R1) plus Square HELD fires: 0017A970 calls 0017A8B0(p, 2) on
  hold. Each fire spawns a grenade actor (0018B3E0).
- **The tools, written but not run:**
  - `segments.fit_lower_unit(r, unit)`: the hover is probed by its help words before Cross; it raises if D_00810CA6
    did not change.
  - `scouts.g87_gl` / `g87_steps`, with ops `fit:3`, `gren` and `gl:{n, spot, keep, pre, hold, post, knife,
    knife_spot, blob_r, heal_at}`. It logs, per shot: the grenades spent, the double's HP drops with their state, and
    the player's hits.
- **Plan for the next lane:**
  1. Take g78.
  2. From g78's end: `fit:3` (check that it reaches the commit), then `gl` with a short hold. Measure whether one hold
     fires one grenade or a burst, the reach, the arc, the lock target (bugs vs the double), and the 280 hit and hurt.
  3. Then grenades in the hurt windows, plus knife stabs from the 14.8 stop (`knife: true`).
  4. Register s39d (g78's end to counter 0x37 = 1 and the ending script 0x82CBD0 starting), add its OBJECTIVES and
     FIGHTS entries, then dry run, take, verify and timeline it as g79.

### 65.4 What failed, states, cleanup

- Nothing failed: g77 matched its dry run, and the g78 dry run reached its end.
- Phase 3 was not reached (context cap).
- **States:** none kept (no save-exact). The scratch `build/guided_scout/s65` (logs only) was deleted.
- **Deletion:** the abandoned old g76..g78 (`_tries/<take>/abandoned`) are superseded only once g78 and g79 are kept.
  Keep them until then.

## 66. Lane GUIDED-66 (2026-11-17): S39 (3) phase 2 recorded (g78); phase 3 with the six-shot grenade launcher

Marks as section 3 (**C** code, **M** measured). Scratch in `build/guided_scout/s66*`.

### 66.1 g78: phase 2 (M)

`take g78_area21_phase2 --segment s39c_area21_phase2 --hidden --tries 2` reached on try 1 with the dry run's exact
length (65.2); the take's own replay is the verify (verify.json: exact, canonical, shift -1, Metal).

| Take | Segment | Ticks | Verify | End | hp / inf, charge | Items | Grenades, napalm, shells |
|---|---|---|---|---|---|---|---|
| g78_area21_phase2 | s39c | 15,530 (4:19) | EXACT at vsync 15530 (canonical, Metal) | AREA21 on the deck (100, 35, 224), counter 0x36 = 0xFF | 80 / 44, 48 | recovery A 2, B 3, vaccine 1, the knife, tags 15 | 18, 5, 4 |

Timeline: 5 beats; the fight 0:26..3:28, the scene "The second form falls" 3:31. Chain: 77 takes.

### 66.2 Phase 3 with the six-shot launcher: measured (M), no win

Eight scouts from g78's end (`g87_steps`), all through a `--save-exact` state taken right after the fit
(`build/guided_scout/s66_fit/end.p2s`, kept). **Phase 3 was not won and s39d is not registered; no g79.**

- **The fit (M):** `fit:3` reaches the commit in 429 ticks, with no damage taken (D_00810CA6 1 -> 3).
- **(a) One shot per hold (M):** R1 for 20 ticks, then R1 + Square held 6 ticks, fires exactly one grenade. 10 ticks of
  R1 with a 4-tick hold fired none (0 of 18), and 16 ticks of R1 failed 6 of 24. With R1 kept held after a shot (the
  stance), a 2-tick re-arm fires again: one shot every 60 ticks, which equals the guard.
- **(b) The lock (M):** every damaging hit landed on the double, 34..45 ticks after the press, from 42..76 away on the
  deck. No grenade went to a bug.
- **(c) No hurt (M, C):** a hit takes **80**, or **30** (8 of 18 in one run, 4 in another; cause not read), never the
  280 that double.md expected. The state stays (1, 2, 0). C (001381D0): a class-0x2000 hit sets a 60-frame guard
  (ctl+0x40 = 0x3C) longer than the 45-frame sum window, so grenades alone can never reach the 160 sum. Only an x5
  record hit would give hurt (001B41F0's armoured leg: the hit word gets 0x8000, so 80 x 5 = 400 plus hurt). The R1
  lock from the north never landed one.
- **The beam (M):** 15 and a throw (action 0x3E, ~90 ticks out of control, pushed back ~7) once per 150..270 ticks
  everywhere on the deck. 8..28 hits per run.
- **Infection (M):** it comes from bug spits (+12..17 with volley bugs 7..10 away, no damage), not from the beam. It
  went 44 -> 100 in 2,000..3,600 ticks in every long run.
- **The best run (s66_g):** 18 grenades in 2,266 ticks for 1,040 damage (2000 -> 960). Then the knife walk from the deck
  to (103, 167) gave up 56 away, and every stab was thrown from 65 away. Dead at tick 5,371, all five heals used.
- **Budget (L, from the measured rates):** health 80 + recovery A 2 x 30 + B 3 x ~31 = ~233, about 15 beam hits, about
  2,300 ticks. 18 grenades give 1,040..1,440, and the rest at 60 a stab is 10..16 stabs (1,000..1,600 ticks plus the walk).
  The fight does not close on this kit unless the beam is avoided or x5 grenade hits are made deliberately.

### 66.3 What failed and why

- `fit_lower_unit` and `g87_gren` / `gren` were never run before: Pine reads must be 32-bit aligned (fixed, aligned word
  reads).
- `g87_gl` crashed at the result write when `spot` was used (a tuple key in `blk`; fixed, string key). One full run lost.
- s66_b: R1 10 / hold 4 fired nothing (0 of 18).
- s66_c (deck, then the west stop): a bug grab (+40 infection) latched infection at 100; the walk stalled; dead at
  3,686 ticks, 810 left.
- s66_d (from the west stop): the walk stopped at (102, 205), 42 away, and the knife stabbed from 64 away; 28 beam hits;
  dead at 4,321 ticks, 710 left.
- s66_e (deck, grenades only): 1,360 damage in 2,693 ticks, infection 100. `pre2` was not used, because the R1 stance
  is not `in_control` and the loop released R1.
- s66_f: the vaccine through `use_healing(r, 0x20)` timed out ("condition not reached in 200 frames") and the page
  stayed open to the end of the run.
- s66_g: the held stance worked (fixed: `stance` in `g87_gl`), but the knife walk gave up 56 from (103, 167)
  (GUIDED-59's `g84_knife` got to 14.8 from the same start). The cause was not read.

### 66.4 Tools (GUIDED-66)

`segments.fit_lower_unit`: aligned reads. `scouts.g87_gl`: `pre2` (keep R1 held between shots and re-arm in `pre2`
ticks), `vacc_at` (the vaccine once infection reaches it; its menu step fails, see 66.3), the stance kept outside
`in_control`, and a JSON key for `blk`. `g87_steps` `gren`: aligned reads.

### 66.5 Next (for the orchestrator)

Options, cheapest first:
1. **Fix the knife walk in `g87_gl`.** Reuse `g84_knife`'s walk, which reached the 14.8 stop from this same start.
   Then re-run s66_g's plan: grenades every 60 ticks, then the knife.
2. **Find what makes a hit 30 rather than 80.** Read the projectile 0018AF50, which unit 3 appears to fire (80 = its
   damage). Then test whether an x5 hit (400 + hurt, no beam) can be aimed.
3. **Kill or avoid the volley bugs (infection).** Fix the vaccine step in `use_healing` (0x20).
4. **If none closes the budget,** decide on a fork back for more grenades or healing.

**States:** `build/guided_scout/s66_fit/end.p2s` (+ `end.carry.pkl`), save-exact at g78's end + 429 ticks (fitted, 80 / 44,
18 grenades). Every other s66 scratch is deleted. The old g78 in `_tries/g78_area21_phase2/abandoned` stays until g79
is kept.

## 67. Lane GUIDED-67 (2026-11-17): S39 (4) phase 3 with the six-shot launcher: the 30s explained, the knife walk fixed, x5 grenades found at the west stop (no win, no take)

Marks: **C** code, **M** measured, **L** inference. Five scouts, all from `build/guided_scout/s66_fit/end.p2s` (g78's end
+ 429 ticks, the launcher fitted; kept). **Phase 3 is not won; s39d is not registered; no g79.** The lane stopped at the
context cap; the s67 scratch is deleted.

### 67.1 The mechanics (read and measured)

- **The six-shot projectile (C, 0018AF50):** flies at 4 a tick for 50 ticks, then falls. (Corrected by 68.4: it
  has no lock and does not home; the round flies straight along the gun's +0xC0. The earlier reading here, a blend
  of 0.2 toward the lock target's point from 00183C40, was wrong.) A direct hit on a class-2
  entity in state 1 calls 001B41F0 with class 0x2000 and 80, passing the struck hull record's +0x1C as the x5 flag:
  an x5 record gives 0xA050 (400, hurt). Then the blast (effect 0x80000069, kind 6) runs the area pass 001A97B0 ->
  001A9360 -> 001A91C0: kind 6 writes **80 if the blast centre is within 10 of the target's point, else 30**, class
  0x2000.
- **Why 30 (C + M):** a hit that arrives inside the double's 60-frame guard (ctl+0x40, set by any class-0x2000 hit) is
  dropped by 001381D0. A grenade landing at the guard's edge (61 ticks after the last hit) loses its direct hit and
  only the blast lands a tick later, at the body surface (more than 10 from the point): 30. Landing well inside the
  guard: nothing at all (s67_a k804). Every 30 in s67_a/b landed 61 ticks after the previous hit.
- **The fix (M):** `hit_gap` (press only `hit_gap` ticks after the double's last hp drop). With 34, 18 of 18 grenades hit
  80: **1,440 in ~2,150 ticks** (s67_c). With 30 the d-72 shots still gave 30s (flight 31 ticks after a 2-tick re-arm).
- **x5 grenades exist (M):** from the **west stop (88.2, 36.7, 162..164)** on the double's 14.8 ring, a grenade struck an
  x5 record twice: **400 and the hurt state (2, 0..1, 0) for 216 ticks with the side at 0 (no beam)** (s67_d k962,
  s67_e k2970). Shots that land in the hurt state do nothing. It is not every shot: in s67_e 1 of 6 landed hits from
  the stop was x5 (the others 80, one 30). The other hull records in the way move with the double's animation (L).
- **Own blasts (M):** at 15..22 from the double the player takes 5 from each of his own grenade blasts (~61 ticks after
  the press). Harmless enough.
- **Firing at the ring (M):** from the stop many presses fire nothing (`spent` 0: 5 of 11 in s67_e, R1 20 + hold 6); the
  cause was not read (L: R1 lock or stance broken by the beam's throws).
- **Healing (M):** recovery B fills to **100 while infection is below 100**, but only to 60 once infection latches at 100;
  A gives +30. So: B early (at <= 45) while infection is under 100; under the latch heal at <= 25 (`heal_lat`).
- **The knife (M):** `g84_knife` with `reach` reached the 14.8 ring (s67_b (98.3, 176.0) 14.8; s67_c (104.1, 176.9) 14.9;
  approach via (86, 168) to (91.9, 172.0) 14.9 in 213 ticks). From the north stop 4 of 6 stabs hit 60 (s67_c). After the
  beam's throws push the player out to 20..25, the re-approach from the north stalls at ~20.6 (s67_d: four detours, never
  back on the ring; cause not read, L: bugs or wreck pieces).
- **The beam (M):** still one hit (15 + throw) every ~100..180 ticks on the ring outside the hurt state.

### 67.2 The runs

| Scout | Plan | Damage done | Double left | Died at (ticks) | Notes |
|---|---|---|---|---|---|
| s67_a | gl pre2 2, then knife (old blocked rule) | grenades 1,210 (3 x 30, 1 lost), knife 0 | 790 | 4,330 | knife "blocked" at 21.3 by a stall; 25 stabs in the air |
| s67_b | + `hit_gap` 30, `reach` 16.5 | 1,210 (3 x 30), knife 0 | 790 | 2,509 | ring reached at k 490 of the knife, but no heal during the walk (fixed) |
| s67_c | `hit_gap` 34, heal 45 | **1,440 (18 x 80)** + knife 245 | 315 | 3,292 | the latch made three heals +15 each (fixed: `heal_lat`) |
| s67_d | `approach` via (86, 168), then grenades from the ring | 1,450 (one **x5 400**) | 550 | 4,244 | throws pushed the player out to 22..43; the knife never got back |
| s67_e | `g88_x5`: west stop only, fire outside hurt / guard / strip | 750 (one **x5 400**) | 1,250 | 3,381 | 1,000 ticks before the first shot fired; 5 of 11 presses fired nothing |

Health spent per run: ~230..330 (80 + B 3 + A 2); the beam and bugs take ~15 per 100..180 ticks.

### 67.3 What failed and why

- s67_a: the knife walk's stall rule (40 non-improving ticks) fired 21 from the double; every stab missed.
- s67_b: g84_knife checked heals only after the walk; it died walking (fixed: the heal check runs before the walk).
- s67_c: B and A used under the latch at 45 healed +15 each; 315 left at death.
- s67_d: grenades from the ring sent the player out (throws), the re-approach from the north stalled at ~20.6.
- s67_e: the walk to the exact west point took 1,000 ticks of settling under the beam; half the presses did not fire.

### 67.4 Tools (GUIDED-67, scouts.py)

- `g87_gl`: the knife phase is now `g84_knife` (reach, heals); `hit_gap`; `heal_order`, `heal_lat`; `approach` + `via`
  (walk onto the ring first with g84_knife's walk).
- `g84_knife`: `reach` (walk to the double's live point, accept a stop only within `reach`, detour otherwise, walk in
  again when thrown out), `via`, `walk_only`, `heal_order`, `heal_lat`, heals checked before the walk in reach mode.
- `g88_x5` (new, `g87_steps` op `x5`): the west stop, fire only outside hurt / guard / x5 strip, then the knife.

### 67.5 Next (for the orchestrator)

The best line measured is s67_c's (1,440 + 245, 315 short) with s67_d/e's x5 on top. Cheapest first:
1. **Combine:** s67_c's grenades with `hit_gap` 34 and `heal_lat` 25, fired from the west stop (x5 chance, each x5 = 400
   and 216 ticks without the beam), then the knife from the same stop. Needs: why presses at the ring fire nothing
   (read the R1 lock / lower-unit fire path, or keep the R1 stance with `pre2`), and a re-approach to the west stop
   via (86, 168) after every throw.
2. **Read which x5 record the west grenades strike** (the hull records' +0x1C on bone 2 vs the double's animation
   frame at the hit) to time presses for x5 every time: five x5 hits are 2,000.
3. **If neither closes,** fork back for more healing or grenades: the grenade pickup 0x14 (+12) in AREA21 south at
   (47.8, 35.1, 74.4) on the g76/g77 walk (double.md), or an earlier booster so infection stays under 100 (B then fills
   to 100, not 60).

**States:** `build/guided_scout/s66_fit/end.p2s` (+ `end.carry.pkl`) stays (save-exact, fitted, 80 / 44, 18 grenades).
The s67 scratch is deleted. The old g78 in `_tries/g78_area21_phase2/abandoned` stays until g79 is kept.

## 68. Lane GUIDED-68 (2026-11-17): S39 (4) phase 3 won and recorded (g79): the double down, the ending started

Marks: **C** code, **M** measured, **L** inference. Three scouts (s68_a, s68_b from `build/guided_scout/s66_fit/end.p2s`;
s68_c straight from g78's end), then the take. **Phase 3 is won: s39d is registered and g79 is kept.**

### 68.1 The line (`scouts.g89_combo`, `g89_steps` op `combo`) (M)

- **The walk:** full stick to (86, 168), then to the west stop (88.2, 163.8); 25 ticks without gain = stop here. After a
  throw, farther than 3.5 from the stop walks back (10 walk-backs in the kept run, ~27 ticks each).
- **The presses:** a fresh R1 stance (R1 20 ticks), R1 + Square 6 ticks, R1 4 ticks. Fire only when the double is not
  hurt (state 2) and its guard ctl+0x40 is at most the arm time + 9 - 4 (the hit lands 9 ticks after Square, after the
  guard). This replaced `hit_gap`: it reads the guard directly. 18 of 19 presses fired; 16 hit 80, two hit 30.
- **Bugs:** a live volley bug or blob within 5 is faced and heavy-stabbed (one stab in the kept run).
- **Heals:** B at 45 while infection is under 100 (fills to 100, three times), then A at 25 under the latch (+30, twice).
- **The knife:** out of grenades, `g84_knife` with `reach` 16.5 from the stop: on the ring in 233 ticks; 9 stabs hit 60, the last 50.
- **The kept run:** grenades 1,340, the bug stab that struck the double 60, two stray 5s, the knife 590; the double at 0 at combo tick 4,155
  (6,439 emulated ticks with the status-page heals). The player ends at 20 / 100 with every recovery used. No x5 hit
  this run.

### 68.2 What failed and why (M)

- s68_a: the walk advanced one tick in two: the "not in control" wait ran before the walk and walking is action 1 / 5
  (fixed: walking actions pass). 2,321 ticks to the stop, infection latched on the way; dead at 4,253, the double 920.
- s68_a: a held-stance press 65 ticks after a hit fired at guard 23 and the round arrived inside the guard: 30 only, and
  its blast threw the player (5, action 0x3E). The next press 12 ticks later fired nothing (the post-shot period).
  Fixed: the gate uses the arm time actually pressed (2 held, 20 fresh), so held presses wait for guard <= 7.
- Own blasts still throw the player for 5 when he stands at 15.5..16 (five times in the kept run); harmless to the line.

### 68.3 The take (M)

| Take | Segment | Ticks | Verify | End | hp / inf | Items |
|---|---|---|---|---|---|---|
| g79_area21_phase3 | s39d | 6,868 (1:54) | EXACT at vsync 6868 (canonical, shift -1, Metal) | AREA21 on the deck, counter 0x37 = 1, D_0081078F = 1 | 20 / 100 | grenades 0, napalm 5, shells 4, vaccine 1, recovery 0, the knife, tags 15 |

`take --dry --tries 1` reached; the take kept try 1 (its own replay is the verify). Timeline: 3 beats (`_g89_fit`,
`_g89_fight` FIGHTS 'Final battle: the double', `_g89_ending`), 5 heals; chain 78 takes, 3:06:41. The ending script
starts in the kill's tick, so this take has no scene event; the ending's SCENES label belongs to the next take.

### 68.4 The x5 rule (X5-READ; C, not used, untested; the box and the shot limit in 70.5)

The six-shot has no lock and no homing: the round flies straight along the gun's +0xC0 from +0xB0 (gun = u32 0x8102D0);
an x5 hit needs the gun aimed so the flight segment first meets a double record with byte 1 = 0x80 (a replica of
001A6440 over the live hull was a local scratch tool, deleted in GUIDED-70). After an x5 hurt (216) ctl+0x44 strips x5 for 240
more. Presses fail while the stance is still raising, on Square's press-edge tick, during throws / 0x3E / the stance
exit, and in the ~58..60-tick post-shot period. The kept line did not need it; it is the lever if the fight is ever
re-recorded for margin.

### 68.5 Next (for the orchestrator)

The ending segment from g79's end: script 0x82CBD0 (lines that wait for Cross: Cross every 120 ticks; NEVER START, a
skip jumps over the credits), the credits (end task, scroller 0022D380), the clear save; end after the credits
(sections 69.1-69.2 and 70). Its first scene gets the SCENES label (the double falls, the ending).

**States:** `build/guided_scout/s66_fit/end.p2s` (+ `end.carry.pkl`) kept as briefed (no longer needed once the ending
is kept). The s68 scratch is deleted. The old g78 in `_tries/g78_area21_phase2/abandoned` stays (a recording).

## 69. Lane GUIDED-69 (2026-11-17): the ending scouted to the card screen; segment s40a registered (no take yet)

Marks: **C** code, **M** measured. One straight scout (s69_a, hidden, from g79's end with g79's card, no input at all)
to the card screen, plus a 700-tick probe. The lane stopped at the context cap before the save and the take
(orchestrator): **g80 is not recorded; the run is not complete yet.**

### 69.1 The ending as measured (M; ticks from g79's end)

| Part | Ticks | Notes |
|---|---|---|
| Script 0x82CBD0 | 8,245 (2:18) | the player in action 0x41 for the first 334 ticks; the message machine D_002821B0 in mode 2 from 582 to 7,877 (the voiced stream); the selector clears at 8,244 with 0x70003B93 = 1 |
| End task state 0 / 1 sub 0 | 1 + 48 | the 0x30 wait |
| The credits (state 1 sub 1) | 11,614 (3:14) | exactly plan.md's figure; then the sub-2 fade, 64 |
| The NG+ reset (state 2) | 1 | |
| Picture A (state 3 sub 2) | 7,265 (2:01) | after 28 ticks of sub 0/1; then a 64-tick fade |
| Picture B (state 3 sub 5) | 429 | then a 64-tick fade |
| State 4, then the card screen (state 5, m[0] = 1) | at 27,846 | 19,601 after the end task began |

**No Cross is needed in this script:** op0C sub 1's handshake word D_00282224 (1 = a line waits, bit 0x8000 = answered;
001B7D60, C) stayed 0 for the whole script, and it ran to its end with no input. The lane-standard proxy (Cross every
120 ticks while the selector is set and the player is in 0x41) would have pressed twice (ticks 119 and 240) on no wait;
`scouts.g90_script` now presses only on D_00282224 = 1, 120 ticks into the wait.

### 69.2 Corrections to the endgame plan's ending and save sections (C, M; the plan's scratch is deleted, 70.5)

- The end task's bytes are the gameplay task slot 0x28A750 (rows.tbl `task0`): +9 the dispatcher mode (1 gameplay, 3
  the end task), +0xA the state, +0xB the sub-state. The scratchpad pointer 0x70003B6C names whichever task ran last
  (measured 0x28A7B0 between frames): do not read the slot through it.
- "op0C lines: Cross waits": none in 0x82CBD0 (69.1).
- The card screen (C, 00225D20 / 00226070): m[0x15] is its step (0 the pre-question, 1 the port choice, 2 the slot
  screen 00227300). The pre-question (m[0x19] set) comes only after a back-out; there Cross with m[9] = 0 leaves WITHOUT
  saving. In the port choice, port 1 is m[0x48] = 0 (forced when only port 1 answers, m[0x28]); Cross (game bit 0x40)
  takes it. In 00225D20, game bit 0x2000 sets m[9] = 1 and 0x8000 clears it; by the libpad byte swap (START 0x0008 is
  the game's 0x0800) 0x2000 is d-pad Right and 0x8000 Left. Which one the slot confirmation 00227980 uses for Yes is
  not yet measured: `scouts.g90_save` tries Left then Right and keeps the one that reads m[9] = 1.

### 69.3 Tools (GUIDED-69)

- `record_guided_run.py scout --card <card.ps2>`: the session's slot-1 card (e.g. a kept take's card_end.ps2); the card
  after the scout is kept as card_end.ps2 in the scout folder.
- `tools/ps2_card.py ls <card.ps2>` and `listing()` / `read_file()`: the directories and files on a card image (round
  trip checked on a built card), to read the clear slot EX_DATA.0n after the take.
- `scouts.g90_*` (script, credits, save, after; `g90_ending --arg 'stop=...;from=...;observe=N'`, `g90_probe`) and
  segment **s40a_area21_ending** (beats `_g90_script`, `_g90_credits`, `_g90_save`, `_g90_after`; done = the end task
  over, block +0xA >= 1, +0xF = 1, area 0B 00 00), planned as `g80_area21_ending` in `segments.PLAN`.
- timeline: the end task's credits and pictures are scene events (`END_SCENES`: 'The end: the credits', 'The ending
  pictures', numbered with the selector scenes for `SCENES`); no location event while the end task runs (its NG+
  reset rewrites the block's area bytes to AREA11).

### 69.4 Next (for the orchestrator)

1. Scout the save from `build/guided_scout/s69_a/end.p2s` (save-exact at the card screen, + `end.carry.pkl`) with
   `--card build/guided_scout/s69_a/card_start.ps2` (g79's card): `--script g90_ending --arg 'from=save;observe=600'`.
   Read the result's card events (m[0x15], m[1], m[2], m[9]) and which direction set Yes; check
   `python3 tools/ps2_card.py ls build/guided_scout/<name>/card_end.ps2` shows BASCUS-97112-DS00-00 with its eight
   files, and EX_DATA.00's byte 0x0A >= 1, +0xF = 1, area 0B 00 00, the knife and tag bonuses (block 0x582..0x586
   healing counts, 0x567, pools at 0x5A8 / 0x5AA / 0x5AC / 0x5B0, 0x5A6 = 3). What follows state 6 is still unread.
2. Then `take g80_area21_ending --segment s40a_area21_ending --hidden --dry --tries 1`, the take (`--tries 2`), verify,
   timeline (check `chapters` lists 'The end: the credits'), commit; the kept take's card_end.ps2 is the user's NG+
   card (never delete it).
3. Endgame-plan facts not yet in this file (from a read-only check before deleting build/endgame_plan/): the clear
   byte's hard-mode HP 1500 / 3000 / 3000; AREA21 [37] (160.4, 43, 233), [38] (153.3, 43, 230.9), [36] (173, 35.2,
   224.3), [39] (28.3, 47.8, 112.4); door [30] open only in frames 1492..2000 of phase 2's scene; the double's damage
   per weapon (shotgun 42 / 35 / 25 by range, flamethrower 10 with a 30-frame guard, light knife 12 / 12 / 20); the
   0x823B40 nodes are visuals only (59.3's lead); action 0x3F is the infected death; phase 2 stays in x 85..105,
   z 80..200; do not be on the status page when the double dies; the x5 box on bone 2 at (1.88, 1.48, -0.04), about
   1.8 x 1.0 x 1.7, and at most 6 shots per stance (x5_rule.md). 67.1's "the round homes" is wrong (68.4).
   References to build/endgame_plan/ remain at FULL_RUN_PLAN 4722, 4817, 4868, 5566, 5570, 5579, HANDOFF 44 and in
   segment / scout description strings. (Done in GUIDED-70: these facts are in 70.5, the references point there, the scratch is deleted.)

**States kept:** `build/guided_scout/s69_a/` (the card-screen state for step 1). Deleted: the probe scratch s69_p.
`build/guided_scout/s66_fit` is still there (delete once g80 is kept).

## 70. Lane GUIDED-70 (2026-11-17): the clear save is blocked: the chain's card reads as unformatted (no g80)

Marks: **C** code, **M** measured, **L** inference. Seven hidden scouts (s70_*), no take. **g80 is not recorded; the
run is not complete.** In the chain's machine history the game cannot save to the card: its card check reads the
card as unformatted, and the game's Format then fails in the fork.

### 70.1 What was measured (M)

- **From the card screen** (s69_a's state, g79's card): the port choice takes Cross at tick 5 (port 1 found; port 2
  answers GetInfo -11, no card there). The slot screen's card check 002280F0 then reads GetInfo result 0 (the same
  card), type 2, free 0 and **format word 0** (m+0x50..0x63), asks again until the count +0x20 runs out, and at tick 22
  shows error screen 0 (m[1] = 4, m[2] = 0): the save mode's format prompt. The slot list and its confirmation
  00227980 are never reached, so **which direction gives Yes there is still not measured.**
- **Not a timing effect:** 600 idle ticks before the check give the same answer. Straight from g79's end (s70_straight,
  no input) the ending runs exactly as 69.1 (script 8,245 ticks, the end task 19,601, the card screen at 27,846) and
  the check fails the same way at 27,868. The g80 take would fail there too.
- **The format prompt** (s70_fmt, `--arg format=1`; scratch card): Cross on line 0xD, then in 00227DE0 **Left sets
  m[9] = 1 (Yes)** (the game's bit 0x8000; Right clears it), then Cross: the Format command (0x10 at m+0x50) answers
  **-2** three ticks later and m[3] = 4 (the failure line). On the card file it wrote 256 bytes (the 128 bytes at +0x80
  of pages 0 and 8 went from 0xFF to 0) and nothing else. This is the -2 that the fork's fresh cards gave
  (port SAVE_GAME.md 6.2).
- **The card's bytes do not matter:** scratch copies with one byte changed (a free page, or the superblock page's
  padding at +0x1F0 with its ECC redone) get the same answer (result 0, format 0). The chain's cards (g01's
  card_start, g79's card_end), build/card_test/t1's card_start and a new `ps2_card.write` card are byte-identical.
- **What differs from t1** (build/save_yes_probe/formatted, the same title state and the same card bytes, one
  session): its last GetInfo result in the title state is -2 (the title's probe of the fresh card it was made with).
  At its first card check (vsync 12,424) GetInfo answered **-1 (a changed card, formatted)**, then format word 1, and
  the save was written.

### 70.2 Reading (L)

The IOP's card manager cached "unformatted" from the title state (made on a fresh card) and re-reads the card only
when the card reports a change. t1's one session from the title got that change. The guided chain's sessions each
load a state saved with the same card and never do: GetInfo answers 0 ("same card") with the cached format 0.
Neither time nor the card's content brings the change. The emulator side is not read (firewall: the fork's source).

### 70.3 Options (for the orchestrator / the user)

1. **A fork feature (recommended):** re-seat the slot-1 card (eject, then reinsert after some vsyncs) through the
   DebugServer / MCP, in a fork lane (firewall). g80 would re-seat it once on the card screen before the port choice,
   which is what a player does by pulling the card and putting it back. That is an outside event, so the take must
   record it in its input log or start.json so that verify can replay it. The game should then read -1 and save
   (the t1 path). Then: the 69.4 / brief steps (scout from s69_a, take, verify, chapters).
2. A fork lane finds what the emulator compares on a state load, and whether a card can show as changed that way.
3. Record g80 to the card screen and end it without the save (the run ends after the credits). The user asked for the
   clear save on the final take's card, so this needs the user's decision.

### 70.4 Tools (GUIDED-70, scouts.py)

- `g90_save` logs the libmc words (m+0x50..0x63), m[3], m[4] and the retry count +0x20 in its `card` events. Its
  format-prompt path (Cross, Yes by the d-pad read back from m[9], Cross; a failed format raises) runs only with
  `fmt` (`--arg format=1`). By default error screen 0 raises before any press.
- `g90_ending --arg idle=N`: N idle ticks before the card check (for scouts).

### 70.5 Endgame-plan facts (kept from build/endgame_plan before it was deleted; C unless marked)

The clear byte's hard-mode HP 1500 / 3000 / 3000. AREA21 points: [37] (160.4, 43, 233), [38] (153.3, 43, 230.9), [36]
(173, 35.2, 224.3), [39] (28.3, 47.8, 112.4). Door [30] opens only in frames 1492..2000 of phase 2's scene. The
double's damage per weapon: shotgun 42 / 35 / 25 by range, flamethrower 10 with a 30-frame guard, light knife
12 / 12 / 20. The 0x823B40 nodes are visuals only (59.3's lead). Action 0x3F is the infected death. Phase 2 stays in
x 85..105, z 80..200. Do not be on the status page when the double dies. The x5 box is on bone 2 at (1.88, 1.48,
-0.04), about 1.8 x 1.0 x 1.7, with at most 6 shots per stance (68.4). The arena faces, the x5 rule and the double
read's plan 1 are in 58, 60 and 68.4. 67.1's homing claim is corrected there (68.4: no lock, no homing).

### 70.6 States and cleanup

Kept: `build/guided_scout/s69_a/` (the card-screen state with g79's card, for the save scout once the card can be
re-seated) and `build/guided_scout/s66_fit` (to be deleted once g80 is kept, as 68.5 says). Deleted: the s70_*
scouts and their scratch cards, and `build/endgame_plan/` (its facts are in 70.5).

## 71. Lane GUIDED-71 (2026-11-17): the clear save written (g80); the guided run is complete

Marks: **C** code, **M** measured. **The run is done:** g80_area21_ending is kept (try 1, 28,268 ticks = 7:51,
verify-exact twice, canonical blocks, DebugServer 0.5.0), and its card holds the clear save. The chain is 79 takes,
3:14:33 at 59.94 Hz, 181 chapters (`record_guided_run.py chapters`). It ends at the save's done message and the end
task's teardown, as the user asked (no NG+ recording, never START from g79's end on).

### 71.1 The re-seat (M; fork DebugServer 0.5.0, docs/PCSX2_FORK.md)

- What blocked the save (70) was the emulator's card change test, not the game or the card: see PCSX2_FORK.md "Memory-
  card re-seat". The fix is an action a player can do: **pull the memory card out of slot 1 and put it back.** On the
  card screen, before the port choice, `scouts.g90_reseat` asks the fork for `card_reseat {port 0, slot 0, frames 60,
  after_vsyncs 1}` (the card out for 60 vsyncs) and idles 120 ticks with no input; the game's card check then reads a
  changed, formatted card and the save goes through (the t1 path). In g80 it began at vsync 27,846 (reinserted at
  27,906); `card_status` after the idle (scout s71_save): slot 1 present, not out, terminator 0x5A (the game's).
- **Recorded and replayed:** the input log marks the re-seat (record byte 16 bit 0, port 17, slot 18, frames u16 at 20).
  `record_original_play.card_events` / `schedule_card_events` re-schedule every mark (`card_reseat {at_vsync}`) after
  the start-machine check and before `run` in `replay()` (verify), `replay_events()` and `show`; a marked take needs a
  0.5.0 server. g80's verify.json lists the re-seat it scheduled. The request's reply is also in the take's threats.json
  (`card_reseat` event: `scheduled` and `now_vsync`).
- Regression (0.5.0, before the take): g01_title_newgame (upstream blocks), g46_area17_ramp (upstream) and
  g79_area21_phase3 (canonical) all replay exact. No kept take before g80 has a mark.

### 71.2 The save (M; scout s71_save from s69_a, then g80)

- With the re-seat: port 1 Cross at tick 0 of the save beat, slot 0 Cross at 17, **Left sets Yes** (m[9] = 1) at 27,
  Cross at 37; the write's card steps finish about 222 ticks into the beat, the done message follows, and the end
  task leaves the card screen (state 6) at 301. The scout's card and g80's card_end.ps2 are byte-identical.
- The card (`python3 tools/ps2_card.py ls`): directory BASCUS-97112-DS00-00 with its eight files (the directory entry,
  EX.ico, icon.sys, EX_DATA.00..04). **EX_DATA.00** (1,600 bytes, the block at 0x810700): area 0B 00 00, byte 0x0A
  (the clear counter) 1, byte 0x0F 1; the knife bonus: healing counts 0x582..0x586 = 20, 5, 5, 5, 3; the all-tags bonus:
  0x567 = 1 (the six-shot launcher unit), grenades 0x5AA = 99, byte 0x5A6 = 3; pools shells 0x5A8 = 50, napalm 0x5AC =
  10, missiles 0x5B0 = 25 (section 5). EX_DATA.01..04 are empty (area 0, clear 0).
- After the save (scout, 600 observed ticks): the dispatcher goes 4 (teardown), 0, 1, then 2 (the new game's load);
  the take stops at the teardown.
- The timeline's "Used ..." / "Got ..." events at 5:33 into g80 are the NG+ reset rewriting the bag (section 5), not
  item use.

### 71.3 The New Game+ card (for the user)

**`/Users/abe/Developer/Extermination/extermination-decomp/build/guided_play/g80_area21_ending/card_end.ps2`**
(8,650,752 bytes) is a PCSX2 memory-card image in the Mcd001.ps2 format, holding the clear save in its first slot.
To test New Game+: copy it into your own PCSX2 memcards folder (for example as a new card file) and select it for
slot 1 in PCSX2's Memory Cards settings, or point slot 1 at a copy. Use a copy, so the kept take's file stays
unchanged; it is part of a kept recording and is never deleted. Then LOAD GAME on the title. The tools never touch the
user's PCSX2 folders.

### 71.4 Cleanup

Deleted once g80 was kept: `build/guided_scout/s69_a`, `build/guided_scout/s66_fit` and this lane's scout
`build/guided_scout/s71_save` (and its logs). The chain has no `_tries/g80_area21_ending` left.
