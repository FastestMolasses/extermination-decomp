# Extermination — Curiosities, hidden systems and engine quirks

Cut, hidden, unused or unreached content and notable engine quirks found
during the decompilation and the port work. This file is the source for the
port's Enhanced cut-content switches (port `docs/PORT_PROFILES.md` rule 5 and
`docs/LAUNCHER_OPTIONS.md`).

**Statuses**

- **decoded** — the behaviour is proven from the original code (byte-matched C,
  an original-instruction oracle, or a static decode that names every step) or
  from an original capture.
- **partial** — some of it is proven, the rest is open; the entry says which.
- **unverified** — an inference, a label or a single observation; nothing
  proves it yet.
- **withdrawn** — contradicted or superseded; retained in the last section
  under its stable entry number so the claim is not reintroduced.
- **note** — a checked observation kept so it is not rediscovered or
  mis-stated (a source check, an absence, a place, a set of data nothing
  uses). It is not restorable content and never a switch. (Declared
  2026-12-05; entries 40, 42, 45, 46, 48, 51, 52, 53 use it.)
- **not a curiosity** — the entry number is kept for a claim that turned out
  to be ordinary reachable behaviour; the entry says what the claim was.
  Never a switch. (Declared 2026-12-05; entry 47.)
- A heading may qualify its status in parentheses or after a semicolon
  ("decoded (code only)", "decoded (one case reached)", "decoded (first
  visit); return visit played"). Entry 35's heading reads "reachable": it is
  a corrected entry whose content is ordinary reachable content, with the
  earlier "never loads" claim listed under the withdrawn claims.

**Rules**

- Only **decoded** entries may become Enhanced cut-content switches, and only
  when their kind is restorable content (below). Engine quirks are Original
  behaviour that the port reproduces; a fix for one belongs in
  `LAUNCHER_OPTIONS.md` as a bug-fix option, not here.
- **Kinds.** Restorable content: *hidden system*, *hidden or unreached UI*,
  *unreached content*, and *cut content* that left something on the disc.
  Trivia, never a cut-content switch: *shipped feature* and *optional
  content* (both already in normal play), *design detail*, *assets*, *player
  clips once thought unused*, *dead code*, *engine quirk* (Original
  behaviour), and cut content with nothing left to restore.
- Every entry points at its evidence (FINDINGS section titles, port docs,
  `CAPTURES_C7.md`). A label is not evidence: an entry built on a name or a
  description, not on the code or a capture, is unverified.
- Entry numbers are stable IDs (FINDINGS and PROGRESS cite them). Withdrawn
  entries keep their number in the last section. New entries take the next
  number and go BEFORE "Notes for the port's candidate lists" and "Withdrawn
  entries and claims", which stay the last two sections (entries 41-53 had
  been appended after them; moved back in order 2026-12-05, text unchanged).
- No disassembly, no game text (describe, don't quote) and no disc data.

Evidence-pointer and consistency review: 2026-10-20 (all numbered entries;
statuses unchanged). Previous full review: 2026-09-27 (every entry re-checked; entries 17-25 added;
review corrections applied to 1, 3, 4, 6, 8-12, 14, 15, 17, 18, 21 and
23-25). Entry 28 added 2026-10-02 (the port's chain step AIMLIVE) and withdrawn
the same day (the port's chain step AIMCAP fix round; see the last section).
Entry 12's blank label decoded 2026-10-08 (the port's chain step OPTIONS).
Entries 29 and 30 added and entry 24 extended 2026-10-16 (the cut-content
census, FINDINGS "Cut-content census"), with a withdrawn-claims note on the
fan-blog subplot. Entry 31 added and entries 22 and 23 extended 2026-10-16
(the character census, sections 7-9).

---

## 1. Light and enemy perception — partial

*Kind: hidden system.* The old "light-based stealth system" flagship was
largely a misreading; what is left is smaller but real.

- **Corrected (the old reading is withdrawn).** `func_001418F0` is byte-matched
  C. It takes an actor and that actor's AI block. It reads bit 0 of byte +0xA
  of the actor it is given, and its byte-matched caller 0013DD40 passes the
  actor itself. Its other callers, 0013D850 and 0013D980, are byte-matched C
  too and also call it as (self, arg1), passing the actor itself, so all three
  static callers confirm the reading: +0xA bit 0 is a per-actor flag of the actor
  passed, not the player's light. Which code writes it for the actors 0013DD40 serves is not
  identified. (The crate brain 001551B0 writes +0xA only on boxes, models 6,
  0x1C, 0x1E, 0x1F and 0x50 with +0x52 set; port `CRATES_DRUMS_ORIGINAL.md`.)
  The timer (+0x70) and counter (+0x78) live in the AI block:
  - With the timer at zero and the bit set, the timer is armed (240) at once.
    Without the bit it computes a bearing from floats +0xB0 / +0xB8 of the
    record at `*(D_00275B40+0x3C)` and passes it, with 18.0, to 001B3F10.
    Each frame 001B3F10 returns non-zero the counter is bumped, otherwise it
    is reset, and at a difficulty-indexed count (D_002753C8) the timer is
    armed. The record is unidentified: elsewhere D_00275B40 is the current
    actor's bone-pointer array (FINDINGS "Per-bone animation evaluator";
    port `LOCOMOTION_DISPLAY.md`: the player's +0x110 during the player
    callback), and which actor's array it holds when 001418F0 runs is not
    established. The "camera/view struct" in the `func_001418F0.c` header is
    a label. What 001B3F10 tests is also read from C headers only
    (unverified): 001418F0's header calls it a turn-done test, 001B3F10's own
    NEARMISS header a bearing, range and line-of-sight test against
    D_00810360. The "12.5 degree view cone" was a misread argument: the call
    passes 18.0.
  - An armed timer clears after the AI block's +0x5C float has stayed above
    70.0 for 180 consecutive frames; at or below 70.0 the counter resets.
- **The L3 byte.** L3 (the unlabelled 7th button-config row, entry 12) flips
  player byte +0xA, and in a live session it returned to 0 by itself after
  about 5-6 s (FINDINGS "BATTERY LOCATED", live). No reader of the player's
  +0xA is known (the s51 sweep found none through the player base), and the
  writer that clears it is not identified. The "300-frame burst with an
  off-gesture" once attributed to it is the idle look-around timer of
  00161020 (FINDINGS "PLAYER IDLE CYCLE"; port `em_locomotion_display`,
  translated from the original instructions, touches no light byte).
  What the player sees when pressing L3 is not recorded.
- **The gun light draws** (Square while aiming: D_00810D3C, draw enable
  D_008106C7). While the player is in the aim states, 00187780 (NEARMISS C)
  issues the 00187690 light draw request, and it adds the light-cone shells
  through 001D9530 only when bit 0x20000000 of the area flags word
  (001B0070, which returns D_008106C8) is clear (`src/func_00187780.c`, the
  001D9530 call). AREA11's D_008106C8 is 0x20081910 in save-state captures
  02-15 (port `ORIGINAL_FRAME_ORDER.md` P31) and 0x20089910 in the
  09_fence_door route capture (port `RENDER_CONTEXT.md`); bit 0x20000000 is
  set in both, so in the first level the cone shells are skipped and only
  the draw request runs; AREA01 (0x8D00 / 0x8D01) draws them. Port
  `FIRST_LEVEL_AUDIT.md` R03/R04 records this; FINDINGS "FLASHLIGHT RENDER
  DECODE" (s87 correction) names the gate but not that AREA11 sets the bit.
  The gun light costs no battery (FINDINGS "WEAPON-VISUAL
  FIDELITY", user-attested).
- **One behaviour reacts to the gun light (decoded).** `func_00138900`
  (byte-matched C), state 2: the counter is bumped while the gun light is on
  and the player (D_00810360) is within 150 units, and reset otherwise. The
  advance test is counter > 0, so the actor advances on the first such
  frame (or when its own +0xA bit 0 is set), plays clip 3 and sound cue 0x816.
  Which creature runs it is not identified; it is in AREA01's sub-1 owner
  lane (port `AREA01_OVERVIEW.md`, lane S1) and did not run on either
  recorded route.
- **Unverified.** `func_00185A10` (NEARMISS C, a target-acquisition scan)
  switches its scan cone between two angles depending on D_008106C7 under a
  difficulty condition, per its C header; whose scan it is has not been
  established.
- **Decoded, unchanged:** lighting comes from the per-room light-rig table
  D_00251C50 (45 entries) plus an always-on camera fill light that player init
  sets on the player (FINDINGS "FLASHLIGHT RENDER DECODE" section 2, "PER-ROOM
  LIGHT RIGS FULLY DECODED").
- The dark-area animation rows once folded into this entry (001B0070() & 4)
  are entry 17.
- Open: the creature behind 00138900; who writes +0xA for the actors
  0013DD40 serves; who clears the player's +0xA; whether anything reads it.

## 3. Four player clips with the variant container header — partial

*Kind: player clips once thought unused.* Player clips 54, 94, 115 and 375
use a container header whose two metadata halfwords are populated (a
follow-on link and a category), not the common sentinel. They were once
"unknown payloads"; they are ordinary chained clips and all bake (FINDINGS
"NON-SENTINEL ANIM CONTAINER"; port `PLAYER_CLIPS.md` section 2: 0x36 → 0x35,
0x5E → 0x5F, 0x73 → 0x72, 0x177 → 0x178). Identified by the user watching
them rendered, then traced (FINDINGS "WOODEN CRATE behaviour corrections"). Two of them are on the first-level route:

- **94 (0x5E) — on the route.** The user identified it as a crouch; in play
  it is the slide entry, requested in route beat 06, and chains to 0x5F
  (port `PLAYER_CLIPS.md`; FINDINGS names 0016C6A0 as a static requester).
- **115 (0x73) — on the route.** The user identified it as a landing; it is
  requested on the falls of route beats 10, 11 and 12 and chains to 0x72
  (port `PLAYER_CLIPS.md`; FINDINGS names 0016C6A0 and 00162DB0 as static
  requesters).
- **54 (0x36) — a shake-off struggle, not seen on the route.** Static
  decode: the reaction handler 002208C0 plays clips 0x35 → 0x36 → 0x35 with
  a rumble and sound 0x154. The live bug latch uses different clips (0x2C /
  0x2E / 0x24, FINDINGS "BUG LATCH / SHAKE-OFF — LIVE-VERIFIED"), so the
  attacker that triggers the 0x35/0x36 path is not identified.
- **375 (0x177) — unverified, not seen on the route.** Chains to 0x178. No
  static requester; probably a scripted or cutscene request (needs a write
  watch on the player's clip id).

## 4. Passcode keypads with codes in memory — partial

*Kind: hidden or unreached UI.* Status-menu pages 4 and 5 are 3x4 numeric
keypads that the page diamonds cannot reach. They open only by an external
request (D_008106C5), compare the entry with a string from D_00275858[page-4]
and, on page 4, set unlock bit 0x20 of D_00810845 (FINDINGS "STATUS
SUB-PAGES", static decode). The code strings at D_00275858 are not dumped.
Open: who sets D_008106C5, the doors behind the unlock bit, and the keypad
textures (data-table driven, not exported).

## 5. Dead code shipped on the disc — decoded

*Kind: dead code.* A brute-force scan of the boot ELF and all 19 overlays (call
words and address-building pairs) finds no reference to the VIF1 helper
library at 0x0011BA00..0x0011BCF8, nor to the 0011A9F0..0011AB70 microprogram
dispatcher cluster. That cluster holds the boot ELF's only EE-side VU1
microprogram start, so VU1 programs are started only by DMA-chain tags
(FINDINGS "Bind-pose matrix EE-side trace", 2026-05-25). None of them ran on
either recorded route (route census). Linked-in library code, not cut
gameplay. The AREA13 "broken helper" once listed here is withdrawn (see
Withdrawn).

## 6. The battery is a currency, not a timer — decoded

*Kind: engine quirk.* The battery never drains on its own. Powering a device
spends twice the device's cost in half-units and stations recharge in steps
(live-verified, FINDINGS "BATTERY LOCATED"). Three battery-pack pickups,
001C40B0 cases 0x1B, 0x1C and 0x1D, add 12, 36 and 48 half-units per pack,
raise the capacity to at least that pack's value and cap the charge at the
capacity, so a smaller pack refills charge without lowering the capacity
(port `AREA11_PANEL.md`, "Inventory and validation", from the original
instructions). They match the catalog's 6, 18 and 24 gauge battery packs
(FINDINGS "MESSAGE BANK EXPORTED", group 3). FINDINGS "BATTERY LOCATED" first
listed only the first two classes; its 2026-09-27 correction adds the third. The display shows half the
stored value; the AREA11 battery page's half-unit charge is re-proven by the
port's oracle (port `AREA11_PANEL.md`).

## 7. The magazine-equivalent 30:1 fold — decoded

*Kind: engine quirk.* Ammo bookkeeping keeps a hidden magazine-equivalent
counter (D_00810C63, cap 98) whose overflow folds into the round reserve at
30:1. The reserve is the total pool including the loaded magazine: reloading
sets the magazine to min(30, reserve) and subtracts nothing, and each shot
decrements both (FINDINGS "INVENTORY LOCATED", "WEAPON SYSTEM").

## 8. Per-area crate models — partial

*Kind: assets.* The breakable box (owner 001551B0, which never reads the
player: port `CRATES_DRUMS_ORIGINAL.md`) takes its model from the per-area
model table (placement param 0x0D → table entry 0x0D), so the same object
has a different model per area: a 14-unit bevelled crate in AREA11, a small
cardboard box in the office table (FINDINGS "OFFICE CRATE BLOB"; the old
"crawler disguise" wording there is a label). The debris husk also differs
by placement byte: the wooden husk for byte 6 (every crate in
AREA01/02/11/13/18/20/22) and a grey-cyan family in AREA03/06/07/08
(FINDINGS "GIB SET", closing note). FINDINGS "WOODEN CRATE behaviour
corrections" item 1 first called its 14-unit hit box the "office/AREA02"
crate, but its live reads were of AREA01 crate actors (0x7AB440…0x7AC2F0),
so that was most likely a mislabel rather than a conflict with the office's
cardboard model; the item now carries that correction (2026-09-27). Open: no AREA02 crate has been measured.

## 9. The 15 named RECON dogtags — partial

*Kind: shipped feature (collectibles).* The item catalog (message bank
group 3, lines 45-59) names 15 dogtags after members of the RECON squad
(FINDINGS "MESSAGE BANK EXPORTED"). At least one is placed in the shipped
game: the office sub-0 item group holds dogtag 13 on the upper floor
(FINDINGS "ITEM PICKUP SYSTEM FULLY DECODED"). Open: the other placements
and any reward for collecting them. Until a dogtag is shown to be unplaced,
none of them is cut content.

## 10. The infection diary — decoded

*Kind: shipped feature (text shown in normal play).* When no page is
hovered, the status hub's help panel shows one of five first-person diary
lines graded by the displayed infection (1-19, 20-49, 50-69, 70-89, 90-99),
and a final line announcing the protagonist is infected at 100 (FINDINGS
"MESSAGE BANK EXPORTED", hub
help-line selection rule). Infection 100 also sets the infected latch that
caps health at 60, starts the infected drain and swaps the music (entry 14).

## 11. The alternate melee row: melee while ducked under a low ceiling — decoded

*Kind: shipped feature (situational moves).* Every melee table has a second
row (knife clips 0x1BD..0x1C1, their own impact and release timings)
selected by player +0x236 (FINDINGS "KNIFE/MELEE DECODED" section 5, whose
2026-09-27 correction records the latch below). +0x236 is the low-clearance latch:

- 001764E0's overhead column probe raises it when an overhang is at least
  13.8 above the feet and there is crawl space ahead, so the player ducks
  under it (port `PLAYER_FLOOR.md` P16, `FIRST_CONTROL.md`; the port's
  translation is oracle-tested against the original).
- 001756E0 keeps it after the floor snap only while cover within 13.99
  remains overhead, and releases it otherwise; area 0x12 forces it on link
  type 6 (port `PLAYER_FLOOR.md`).
- The recovery path of 00162A40 and the hang's climb-up end set it through
  001760C0 (port `PLAYER_RECOVERY.md`, `PLAYER_HANG.md`); entering the fall
  state (00179680) clears it.

So row 1 is melee while ducked under a low ceiling. (The caller's inherited
`$s1 & 4`, entry 21, gates a different clause of 001764E0, not this row.)
The port's `em_player_weapon_states_b.c`
indexes both rows. The FINDINGS player field table's old "armed-stance
flag" name for +0x236 was a label; the table now names the low-clearance
latch.

## 12. The unlabelled 7th button-config row — partial

*Kind: shipped feature (an unlabelled control).* The BUTTON CONFIG screen
has a 7th row with no label. In TYPE A it binds L3, which flips player
byte +0xA (live, FINDINGS "BATTERY LOCATED"); L3 also doubles as reload
while the weapon is drawn. What +0xA does is open (entry 1).

**Why the row is blank (decoded, 2026-10-08).** The label exists: the help
text's button-config group (group 8) has a line 0x24 for the row, a reload
label with a laser-sight qualifier in brackets. The line drawer 001FCBD0
splices a two-digit hex token after its token character '[' into the line
only when the byte after it is '7'..'9'; otherwise it draws nothing for the
line, so the label never appears. Evidence: the port's translation
em_options_001FCBD0 and its original-instruction oracle
(`tools/test_options_reference.py`, the text cases over the OPTIONS
recordings; port `docs/OPTIONS.md` section 8). A restored label would be a *hidden or
unreached UI* switch; the row's function (+0xA) stays open.

## 13. Multi-actor animation track sets — partial

*Kind: assets.* `chunk21/f17_id8f` opens with a 21-node, a 3-node and three
1-node track containers that all share a 401-frame length, beside two mesh
segments and a 41-clip bank (FINDINGS "chunk21/f17_id8f is an ENCOUNTER
PACKAGE"). The structure is decoded from the data. That the synchronized
tracks are a cutscene is an inference; no code that plays them is
identified.

## 14. Music cue table: the credits cue and the infected-state music — partial

*Kind: design detail.* The cue table is decoded from code (FINDINGS "Music
cue table — SOLVED"). Cue 24 is a hardcoded override: 001FAE70 plays it
instead of the area music while D_008104E4 == 1 (except in area 0x15 and for
cues 0xB, 0xC and 0x17). D_008104E4 is player +0x234, the infected latch: it
becomes 1 when infection reaches 100, and the same byte caps health at 60
and arms the infected drain (FINDINGS "PLAYER DAMAGE & DEATH PIPELINE", the
field table and the infection apply). So cue 24 is the music that plays once
the player is infected (entry 10). FINDINGS "Music cue table" first called
it an "alert-mode override", a label the code contradicts; its 2026-09-27
correction and the cue table now name the infected state. Cue 1 as the end credits rests on
an audio match with the official soundtrack, not on a traced caller
(unverified).

## 15. Crates hatch bugs, and some hide items — decoded

*Kind: design detail.* Nest-linked crates spawn the records of their area's
nest group (the deferred-spawn registry D_0024D820), verified against RAM
(FINDINGS "CREATURE IDENTITY CORRECTION"):

- The children are a 15-node bug (global creature slots 0x0F/0x10, a 36-clip
  bank, HP 15 or 30, 30 or 50 on the harder setting), never the chain worm.
- AREA01's nest-linked crate hatches four bugs. AREA03's hides a vaccine
  pickup guarded by two bugs. AREA06's holds only an item. AREA22's hatches
  three bugs (00128C10). The five office crates hatch 2-3 each. Most crates
  link to no nest and only break (FINDINGS "CREATURE IDENTITY CORRECTION"
  section 2, the 19-area survey table).
- AREA11 places no generators and its crates carry no nest links.
- Event flag 0x30 switches every later hatchling from the grey-blue skin
  (slot 0x0F) to a red infected skin (slot 0x10). The story moment that
  posts it is open.
- Correction: no player-light gate was found in the two bug brains
  (structural decode, FINDINGS "BUG BRAIN STATE MACHINES DECODED" section
  6). Both appear in the s51 list of +0xA readers, and FINDINGS leaves light
  detection "not resolved here".

## 16. The chain creature emerges from a fixed generator pad — decoded

*Kind: design detail.* The 24-node chain creature is installed only by
mode-2 generator pads (organic growths); no nest record anywhere installs it.
Its loop clip is an anchored, reared sway (the base never moves). Its emerge
clip starts about 40 units below the floor, a missed lunge despawns it, and
no weapon can hurt it (FINDINGS "CREATURE IDENTITY CORRECTION" section 6;
"LIVE VERIFICATION SWEEP" section 1). The water-borne reading matches the
story's virus (the user's knowledge of the game).

## 17. Area flag bit 2: alternate locomotion rows and a slow health drain — partial

*Kind: hidden system.* Bit 2 of the per-area flags word D_008106C8 (from
the area table) switches the player's clip selection 0017B490 to an
alternate row set (port `LOCOMOTION_DISPLAY.md`). Together with either bit
of 0x60 (and D_00810C7E == 0) it arms a passive drain in 0015D100 that takes 1.0
health every 360 ticks (port `PLAYER_STAGE_WORKERS.md`; both translated from
the original instructions). Neither bit is set in AREA11 (D_008106C8 =
0x20081910) or AREA01 (0x8D00/0x8D01). Open: which areas set them. The old
"dark area" and "hazard room" names are labels.

## 18. Breaking a box wakes only the boxes not resting on world ground — decoded

*Kind: engine quirk.* The breakable box 001551B0 (a box, not a crawler; it
never reads the player) sets +0x52 at INIT from a floor probe: 0 when the
probe result is 4 (world ground), 1 for any other result. When a box is
damaged, its state-4 broadcast walks the whole live list and sets +0x0A = 1
on every box-model node (6, 0x1C, 0x1E, 0x1F, 0x50) whose +0x52 is non-zero;
there is no radius check. So breaking any box wakes exactly the boxes not
resting on world ground (in AREA11, the one box stacked on another), and
boxes on world ground are never woken. In AREA11, box 0x7A7980 sits 14
units above 0x7A7F60 and is the only one with +0x52 = 1; damage on any
AREA11 box wakes it (port `CRATES_DRUMS_ORIGINAL.md`, three AREA11 captures
and an oracle run over the captured list). The s76 result "breaking one
wakes none" (FINDINGS "WOODEN CRATE behaviour corrections", item 2, which
claimed +0x52 is 0 on every placed crate) held only for AREA01's unstacked
crates; that item now carries this correction (2026-09-27).

## 19. Sound requests that play nothing — decoded

*Kind: engine quirk.*

- AREA11's power-panel callback 001580C0 requests sound 0x3EE, but the area's
  remap byte for it is FF, so the request returns -1 and nothing plays (port
  `AREA11_PANEL_SFX.md`, `SFX_REGISTRY_FIRST_LEVEL.md`).
- In AREA02 sub 1, 0x7D8 and 0x3F2 are remapped to FF as well (port
  `SFX_PITCH.md`).
- The flame sound 0x413 was requested 812 times on the first-level route;
  808 requests were refused because the gains were out of range, so no track
  started (port `SFX_REGISTRY_FIRST_LEVEL.md`, capture probe).

## 20. The intro movie's data left in the effect lane-3 parameters — decoded

*Kind: engine quirk.* The effect lane-3 ring's +0x40 quadwords double as the
movie player's data buffer (block_copy under 002036E0). Their contents at the
AREA11 opening depend on whether and when the player skipped the New Game
movie. Played to the end, 4 slots are non-zero (the same as at the title).
Skipped about 1.9 s in (as in the route captures' save states), 20 slots are.
The effect barrel 001F0720 copies them into its lane-3 packets every frame,
but no lane-3 slot is active and nothing from lane 3 is drawn in the first
level, so the leftovers are invisible (`CAPTURES_C7.md`, conclusions and
sections 2 and 2b).

## 21. Code that uses registers its caller left — decoded (one case reached)

*Kind: engine quirk (latent).* Several original functions read a saved
register they never set on some path, so the result depends on the caller.
The first case below is reached in normal play; for the others, whether the
game reaches the path is not established.
C cannot express this, so the decomp's C and the port document these paths or
refuse them.

- **001764E0** (the player's radial wall probes; the function runs on every
  idle and walk tick): its ankle pass, which runs only on walk-callback ticks
  (+4 == 1 and +5 == 1), applies a class-0x2000 slope hit only when the
  caller's `$s1 & 4` is set, and it never sets `$s1`. On ordinary ticks the
  main register file holds 1 there (the save-state register file), so the
  slope clause is off; only 001612D0's reversal-resume path leaves the
  0017B490 clip id in `$s1` and can turn it on (port `PLAYER_FLOOR.md` P16,
  `LOCOMOTION_DISPLAY.md`). This case is reached and decoded.
- **0019D770** (camera grid walker): when no span is shorter than the limit
  word, it walks with the three saved registers left by its only caller,
  0019A910. Whether the game ever reaches this path is not established.
  0019CF50 has the same shape (FINDINGS "NEARMISS body corrections from the
  AREA01 lanes").
- **0022BBC0** (the player's burn-particle driver on the AREA01 route; its old
  "staff-roll director" label is unproven): the trail period and the burst
  kind live in saved registers. An actor whose burst kind is 6 or more reuses
  the previous actor's burst. For the first such actor, and for the period
  divisor when seq[0xD] >= 10, the values are whatever the caller left
  (FINDINGS "NEARMISS body corrections from the AREA01 wave-2 lanes"; port
  `AREA01_UI.md`).
- **001551B0** (breakable box): INIT with +0x0E bit 0 set (the box still
  owes its nest a child) and no nest link reads a saved register that
  001AFD70's walk left holding the next node; the port module keeps that
  (port `CRATES_DRUMS_ORIGINAL.md`).
- **001861C0** (shot / lock-on hit handler, byte-matched 2026-10-27): the
  lock-record register is set only when the game-mode test passes; on the
  other path the function reads whatever its caller left there. The matched
  C reproduces this as a local that is uninitialised on that path. Whether
  the game reaches the path with a live lock record is not established.
- **0018CBD0** (byte-matched 2026-10-27): the falloff local is never
  initialised. When the angle is not compressed (ang >= the limit), the
  0.3 * falloff term stored to +0x24 uses whatever the caller left in that
  saved float register, not zero (the old comment's "zero" was wrong). The
  matched C keeps the local uninitialised. Port code that assumes zero there
  is unverified until checked against a capture.
- Port `AREA01_SYS.md` lists more reads of this kind in stubbed callees
  (0015A750, 0017B490, 0018CBD0, 0019C830, 0019CB60, 0019D330, 0019E280,
  001CFBE0), each on a path the port must keep unreachable.

## 22. AREA01's console character and the optional first conversation — decoded

*Kind: optional content.* Placement [36] in AREA01 is a character at the
control-room console, not a crank (the old FINDINGS s69/s74 "crank" and
"bridge-lowering cutscene" labels are withdrawn). The character is Roger:
the placement's behaviour (0x825350) binds D_0028A490[0x47], his body, with
face slot 0x88 and speaker slot 1 (FINDINGS "Cut-content census" section 7,
2026-10-16). The AREA01 route capture shows the following (FINDINGS "AREA01
route capture", port `SECOND_LEVEL_ROUTE.md` section 2):

- With the story byte D_008107D9 = 0 the character's conversation is
  optional and changes no sampled progress byte.
- Trying the locked shaft door sets the byte to 0x80. The second
  conversation then sets it to 0x81, which opens the shaft door. This is the
  main path.
- A third branch (byte 0x81, script 0x82A660) exists. It was captured on
  the original (decomp build/fork_refs route_a01/a01_s7_npc_third_talk) and
  the port's skip of it compared equal (port lane FIN-E, 2026-11-20); a
  played, unskipped comparison is still open.

## 23. Content on the disc not reached on the recorded routes — partial

*Kind: unreached content.* "Not reached" means absent from the recorded
first-level and AREA01 route censuses (decomp `tools/route_census.py`); it is
not a proof of unreachability.

- **The fan's second exit (captured: the guided run's take g49 leaves AREA11
  through it, lane FIN-E 2026-11-20).** AREA11 fan record
  [2] exits directly to AREA01 sub 1, entry 4 only after Roger's departure
  has run once (D_00810758[0] == 0xFF). The first pass leaves through the
  departure to AREA01 sub 0 instead. So one known way into AREA01 sub 1 is
  returning to AREA11 and taking the fan's second exit; other ways in (doors
  from other areas) have not been excluded. The 108 functions of lane S1 are
  statically reached only from sub-1 owners, but some of them ran on the
  route through other callers: 17C370, 187EC0 and 21BC40 are tagged route in
  port `AREA01_OVERVIEW.md`, whose lane-S1 note now makes the same
  distinction (port `FIRST_LEVEL_EXIT.md` section 4).
- **AREA01, unvisited:** the north room beyond the two 0x8261A0 owners
  (called bridges in FINDINGS; not seen moving), the upper floor (doors to
  area 0x16 and AREA06), a second character record [38] (overlay 0x825740,
  not spawned in the recorded load; it binds Roger's body like [36], FINDINGS
  "Cut-content census" section 7), and several deferred pickups (port
  `SECOND_LEVEL_ROUTE.md` section 7).
- **Functions that never ran** on either route: the gun-light-reactive
  00138900 and the alert-timer family 001418F0 / 0013D850 / 0013D980 /
  0013DD40 (entry 1), the gun-light lamp 00187780 (D_008106C7 stays 0 on the
  route; port `FIRST_LEVEL_CENSUS.md`), and 001E3630, once called an enemy
  beam. It is not cut content: it is the behaviour of the global effect
  0x80000039 (record 0x258740 of the effect table at 0x257C90), whose only
  spawner is the gun node 00188630 for sub-weapon 4 (the flamethrower unit):
  the flamethrower's burst. No route took the flamethrower (port
  `WHOLE_GAME_LEDGER.md` section 5.2, 2026-11-18).

## 24. Four missing level numbers — partial

*Kind: cut content, trivia (nothing on the disc to restore).* The disc has
no AREA05, AREA09, AREA10 or AREA12 overlay. The shipped overlays carry
dense ids 1-19 in filename order (AREA04 is id 5 because AREA00 is id 1;
AREA11 is id 9), and the boot ELF's overlay filename table lists exactly the
19 shipped names (decomp `docs/OVERLAYS.md` section 1 and "Filename table";
FINDINGS "`OVERLAY/AREA*.BIN` — MWo3 runtime code overlays"). The
byte-matched area-transition dispatcher `func_001E7780` (linked from the
compiled C) has arms for areas 0-4, 6-8, 11 and 13-22 and none for 5, 9, 10
or 12, so the code has no slot for them. The inference (not proven) is that
the numbers were dropped before the overlay ids and the filename table were
built. OVERLAYS.md section 8 item 5 once gave the wrong cause for AREA04's
id (AREA05 absent and the id counter continuing); it now says the id is 5
because AREA00 takes id 1 (corrected 2026-09-27). One data table still
reserves a number (2026-10-16): the spawn table D_0024D650 has a room for
area 10 holding a single spawn record, at (500, 80, 219) with map nibble 7,
the map AREA20 and AREA21 use (FINDINGS "Cut-content census" section 5);
the message, placement and dispatcher tables have nothing for it, and areas
5, 9 and 12 have no spawn room. Open: the other tables (area flags, names),
and what the levels were.

## 25. The random generator is not seeded for New Game — partial

*Kind: engine quirk.* rand (0x00122BB8, byte-matched ee-gcc C) is a linear
congruential generator whose state starts at 1. The C7 trace of New Game
found the state still 1 at the NEW GAME commit and no srand call in any
captured stretch (`CAPTURES_C7.md` section 3, "What was recorded" and the
findings). So a New Game from a fresh boot, with no attract demo shown,
starts from state 1 (decoded for that case, from the capture). This does
not make every New Game identical:

- The only direct call to srand (0x00122BA8) in the boot ELF is at
  0x001ACCE0 in `anim_frame_top_a` (NEARMISS C, 0x001ACA20), state 4 sub 0,
  which seeds 0x45 and then enters play; no overlay calls it directly (a
  word scan of the local overlays, 2026-09-27). That function is the
  attract-demo task (decomp `docs/STARTUP.md`, title timeout). New Game does
  not reseed, so a New Game after a title timeout has shown the demo, or
  after earlier play, starts from wherever those left the state (static
  only; a call through a pointer is not excluded).
- Even from state 1 the callers' draw order is not fixed: two New Game runs
  agree call for call only up to AE+31, then the order of callers diverges
  with the run's timing (`CAPTURES_C7.md` section 3, "Run to run"), so which
  draws each consumer gets varies from run to run.

Port `FIDELITY_FEATURES.md` (random numbers) agrees: it records that the
start state was measured with no attract demo run and that the opening's
call order differs between runs.

---

## 26. The security gun that waits for your return — decoded (first visit); return visit played

*Kind: design detail (content for a return visit).* Above the fence door in
AREA11 hangs a fixed security gun (0x825940, at (387, 231.8, 290.3)) with its
power cable (0x827490) reaching the ground. On the first visit the gun stays
switched off for the whole level: its dormant state 0x64 only checks story
flag 0x30 (D_00810788) each frame, and every AREA11 capture holds that flag at
0 (the gun's one setup rand() draw gives its sweep timer 584, which never
runs). Switched on, it would sweep with a sight beam, turn and fire (5 points
of damage), with a lamp that goes green while scanning and red while aiming.
Only an AREA17 script sets the flag (to 1), AREA17 holds the only area change
into AREA11, and an AREA11 manager cutscene that starts only when the flag is
non-zero sets it to 0xFF — so the gun is built for a return visit (inferred
from the code; no capture of the return exists). Hitting the cable disables
the gun (it droops, its lamp fades) and saves taken bit 0x50, so the gun
would come back disabled. The same gun and cable appear in AREA01, 03, 07,
11, 13, 14, 19 and 20. The old "husk creature / husk partner / first-level
enemy" labels came from misreading the cable's type byte 0x29 as a crate
debris model. Evidence: decomp build/workflows/verify-area11-husks.output.json
(code, captures, overlay scan), FINDINGS s78 §7 correction, the C7 rng traces.
First visit, captured (decomp docs/CAPTURES_C10.md, section AIM): rifle
rounds aimed at the cable from both stances end on the pillar face behind it
and leave it unhit, but a light melee (Circle) at its foot hits it: the cable
takes the hit, the gun goes to its disabled lifecycle 2 and taken bit 0x50 is
set on the first visit (build/aimfire/capture/aim_11_cable_melee).
Return visit (port lane FIN-E, 2026-11-20): the guided run's takes g48 / g49
play the return to AREA11 with the flag set, and card g49 is the save made
after it; the port plays both on the row. The "no capture of the return"
above predates the guided run.
Open: the AREA17 path and a save loaded after it were not traced.

## 27. The truck pit's floor is a death plane the body falls through — decoded

*Kind: engine quirk (Original behaviour).* Under the truck pit and the
whole south of AREA11 lies a flat plane of 70 grid nodes of attribute 0x5D
at y 100.8 (x 80..571, z 360..658). Attribute 0x5D is above the movement
walkers' 0x5A cut-off, so the plane does not hold the player up; the fall
state's ground test sees the attribute and runs 0021D250 (health 0, death
reaction +5 = 0x16, rumble and the latched-kill voice 0x159), and the dead
body keeps falling: in the capture it is at y -636 when the game-over screen
comes up. The kill plane at y -200 (0015D460) belongs to the living
player's state and is not involved. Riding the truck down leaves the player
on its roof (y 154.6) in the pit; the capture tried only stepping off the
roof, which is the death, and no way back up was looked for (whether one
exists is open). Evidence: decomp `docs/CAPTURES_C10.md` section DAMAGE (beat
dmg_07_pit_fall, `build/c10/damage/dmg_07_pit_fall`), the attribute census of
the AREA11 grid (port `FIRST_CONTROL.md`) and 0021D250 (port
`PLAYER_FALL.md`).

## 29. An unused third conversation with the journalist, Japanese only — partial

*Kind: cut content (audio left on the disc).* VOICE.DAT cues 161-167
(48 s together) are a complete exchange between Dennis and Travis Miller,
the freelance journalist (speaker slot 6), recorded only in Japanese. Travis
hails Dennis as a marine; Dennis asks whether he is still investigating and
remarks that he has stayed safe; they compare what they know of Dr. Falken
(Travis has never seen him since he got in and wonders whether he exists);
Dennis asks where he will go; Travis says he will keep reporting while he
lives, and leaves. Travis is alive throughout.

- **Never played (decoded, static).** Voice cues start only through a
  dialogue record's cue field, and no record in any area names 161-167;
  there is no subtitle text for them in any bank and no English take
  (FINDINGS "Cut-content census" sections 1 and 3; a call through a
  function pointer is not excluded).
- **Content (unverified wording).** From a local Whisper large-v3-turbo
  transcription, 2026-10-16, with the user confirming by ear that the cues
  are Japanese; the summary above is our translation. Clips and transcripts:
  `build/cut_content/voice/`, `build/cut_content/asr/out/` (ignored).
- **Where it belonged (unknown).** The cue numbers sit with the late
  recordings: after AREA14's last cues (152-160), before AREA13's 168-169.
  The shipped Travis scenes are AREA13 (the first meeting) and AREA08 (the
  second, where he leaves with his story); the Falken topic places this one
  before AREA16, where Dennis meets Falken. Which area and trigger it was
  meant for is not in any table.
- Not restorable as it stands: it has no record, text, script or staging,
  so an Enhanced switch would need invented content.

## 30. Untranslated and unused voice and text leftovers — partial

*Kind: cut content (audio and text left on the disc) and dead data.* The rest
of the census (FINDINGS "Cut-content census"; content as in entry 29, from
the local transcription and the user's listening; translations ours):

- **AREA19's fire passage, Japanese only.** AREA19 lines 0x4A and 0x4C
  (Dennis: the fire is out; he may get through now) and 0x5E (he cannot go
  back this way) are Shift-JIS text, the only non-English dialogue lines in
  the game; 0x4A names cue 69 and 0x5E cue 174, both Japanese audio
  (69 matches the two lines' text). No script reaches the three lines. The
  unnamed cue 68 (Japanese: so that is where it burst) sits beside them.
- **Japanese corpse remarks:** cues 37 and 38 (a body chewed apart; what
  creature did it) and 170 (a gruesome body; what happened here). The
  English game has comparable examine lines as text only (global bank
  0x26-0x34, AREA00 0x2F / 0x33).
- **Cue 56** (Japanese: Dennis asks for any information), numbered inside
  the AREA08 Travis scene (cues 55 / 57).
- **Cues 12 and 67:** short non-speech takes by the transcription (a throat
  clear, a laugh); the user hears Japanese voice.
- **Cue 73** is the English take of AREA19 line 0x50 (Dennis needs a special
  key), whose record names no cue, so the line plays silent. **Cue 123** is a
  man screaming.
- **MUSIC.DAT:** cutscene-range streams 31 (18 s) and 58 (23 s) have no
  stream-table row and no direct caller and hold music and effects only;
  MUSIC.DAT stream 67 (1 s, just past the row range, also without a row) is
  a spoken left/right channel check. All nine movies are
  named in the boot ELF.
- AREA04 line 0xF3 (a voiced hint, cue 171) is not reached by any script; an
  object probably starts it (not traced), so it is not counted as cut.

## 31. Two corpse models AREA00 loads and never places — partial

*Kind: assets (unused copies; trivia).* AREA00 sub 0 and sub 1 load an
area model table whose entries 0x16-0x18 are rigid corpse meshes: 0x16 is
the gutted civilian placed in the AREA02 office, 0x17 a sitting body and
0x18 a lying one that exist nowhere else on the disc (FINDINGS
"Cut-content census" section 9; `tools/character_census.py`).

- **Never placed (static census).** No placement record, deferred-spawn
  record or constant model-table bind (001C6120 on D_0028A59C) in any
  overlay or the ELF names entries 0x16-0x18 in AREA00. A bind through a
  computed index is not excluded.
- **Wrong textures there.** Each carries a single texture reference that
  AREA00's own level upload fills with other texels, so drawn in AREA00
  they would be wrongly textured; this fits copies left in the table, not
  props meant for the area.
- Not restorable: nothing on the disc says where they would lie.

---

## 32. The sound voice allocator's fallback pass can never pick a voice — decoded (code only)

*Kind: engine quirk (latent).* func_001172B8 picks a free voice out of the 48
hardware voices. Its first pass returns the first voice whose state is idle;
when none is idle, a second pass is meant to choose the voice with the lowest
priority word. The trackers for that minimum start at the int value -1 and are
compared with zero-extended halfword priorities, so no priority is ever below
them and the second pass never selects anything: the function returns -1 (no
voice) whenever every voice is busy; what each caller then does is not traced
yet. Evidence: the C of func_001172B8 (a 98.21% NEARMISS from matching wave
batch 33 whose logic follows the original instruction by instruction; the
residual is register colouring only). Not yet observed in a
capture (that would need all 48 voices busy at once).

- **The steal routine marks the wrong voice** (func_0011A2B0, byte-matched,
  matching wave batch 34). After its scan it ORs `1 << (limit - start)` into
  the voice-in-use mask at D_0027F740+0x28 and calls func_001157F0(3, i, 0, 0)
  with `i` equal to the scan's end, not the index of the voice it took; the
  effect at run time is not traced yet.

## 33. The SDK's VU0 context save never saves the float registers, and the restore overwrites them — decoded (code only)

*Kind: engine quirk (latent, SDK).* func_0011AB80 is the VU0 context save: when
func_0011A9C0 reports VU0 idle it stores the VU0 control registers and integer
registers vi0..vi15 into the context block, but not the 32 float registers.
Its counterpart func_0011AC60 (restore) loads the control and integer
registers back, and then STORES the live vf0..vf31 into the context block's
float area instead of loading them. The float half sits in the wrong function:
the float registers are never restored, and a restore overwrites whatever the
context block held for them. Evidence: both functions byte-matched (matching
wave queue batch 52, decompiled from asm-word bodies). Callers and any visible
effect are not traced yet; nothing here is known to run in the first level.

## 34. The AREA00 arrival scene ignores START for its first 62 frames — decoded

*Kind: engine quirk (player-visible).* The in-engine cutscene skip
(func_001AE6B0, byte-matched) accepts START or SELECT while the scratchpad
byte 0x70003B91 is 1 and D_0028A9A0 is 0. In the AREA00 arrival scene
(script 0x828D60, after the a01_07 load), 3B91 becomes 1 on row 543, but the
skip is first accepted on row 605: for 62 frames, while the arrival's fade-in
is still running, START does nothing. Every other skippable scene from AREA01
through the revisit accepts the skip on the frame 3B91 rises (the revisit's
a01r_01 event two frames later). Evidence: the original's skip runs on the
PCSX2 fork, which log the rise and the first accepting row (K1 lane,
2026-10-29; captures in local build/startup-reference/cutscene_skip/), and the port's
`make test-cutscene-skip` against them. Not a switch candidate: the port
reproduces it as the original does.

## 35. AREA02's third population (sub 2) — reachable (earlier "never loads" withdrawn)

**Correction (port lane FIN-E, 2026-11-20):** sub 2 is reachable. AREA15's
0x823C80 stores 0x82 into D_00810730[2] (bit 7 set, sub 2), and the recorded
route `a04e_01_door41` entered AREA02 sub 2 (start card a02c_00). The
bullets below are the earlier, wrong reasoning (they missed that write),
kept for the record.

*Kind: placement data (a later population).* AREA02 carries a third placement
table, sub 2 (0x8283D0, 53 records, a later "after" population of the floor),
next to sub 0 (58 records) and sub 1 (14).

- **No route into it.** No door record enters AREA02 with sub 2. The only
  other selector is the duct's 00179910, and it picks sub 2 from sub 1 only
  when bit 7 of D_00810730[2] is set.
- **Nothing sets that bit in play.** Only the script-op-0x11 request path
  (001B7700 into 001FF030 / 001FEFE0) writes bit 7 there. A scan of AREA02.BIN
  and of the boot ELF's script windows finds no op 0x11 record that runs in
  area 2. Two op 0x11 records exist elsewhere, one in AREA00.BIN (the switch's
  sub-1 request) and one in AREA04.BIN; their exact targets are not written
  up here yet. So in play the duct always leads to sub 0. No capture loads
  sub 2.
- Evidence: port lane B1 (2026-10-30), from the code. The static reasoning is
  in port `docs/FOURTH_LEVEL_ROUTE.md` section 8 item 7.
- Open: a dynamic check that the AREA04 record never requests area 2 with
  bit 7, and what sub 2 places, before this could become a switch.
- **Note (port lane SLOTS, 2026-11-20):** the "AREA04.BIN" op 0x11 record is
  not a script record: the walk of every script chain of the boot ELF and the
  19 overlays (decomp `route_census.py` `_wg_scripts`, any data word pointing
  into a module's data as a candidate entry) finds exactly one op 0x11 record,
  AREA00's (0x82A600, mode 2). See entry 50.

## 36. World triangles that take their colour from the frame's first pixel — partial

*Kind: engine quirk (data).* AREA22's and AREA04's static world banks hold
vertex records whose batches carry a TEX0 of zero, so those triangles sample a
1 x 1 texture at GS address 0, which is the first pixel of the frame buffer at
FBP 0. The original draws them that way: its GS dumps over the door [18] and
door [6] arrivals show them on every world frame dumped (6 a frame at door
[18]; 4, then 10, at AREA04). On a frame whose field is at FBP 0x38 the
sampled texel is not part of the field being drawn.

Evidence: port lane G1 (2026-10-30), fork GS dumps of a01u_s1, a01v_02 and
a22b_01; port `docs/LEVEL8_PORT.md` "The GS barrier at three door arrivals"
and `docs/STATIC_WORLD.md`. Open: what these triangles are in the scene, and
whether an authoring tool left the zero TEX0 or it is intended. Not a switch
candidate; the port reproduces it.

## 37. The first boss: a ×5 spot, a shotgun that counts one pellet, and a blind spot — partial

*Kind: engine quirk (player-visible).* All from port lane F1's fork recordings
(2026-10-30, pad input only; port `docs/EIGHTH_LEVEL_ROUTE.md` section 8) and
the decomp C.

- **Ten pellets, one hit.** The shotgun fires 10 pellets at 42 / 35 / 25 by
  distance, but each pellet overwrites the creature's pending damage (+0x36),
  so a shell lands one pellet's damage in a tick. Measured health: 200, 158,
  116, 74, 32, 0, five of the six shells the pickup gives. Decoded.
- **The ×5 spot.** Two hull records on bone 4, about 10 units up, carry mask
  byte 0x80; a hit there multiplies damage by 5 with effect 0x80000076 and
  sound 0x15D. The recorded pistol run's first hit, 25, is one. A shell there
  would do 210, which is more than the creature's health; that is inferred from
  the code, not recorded. That these polygons are the visible shoulder core
  (the public guide's weak point) is also inferred.
- **It cannot be shot from the conveyor.** The creature arms only when the
  player is at y >= 47 inside polygon D_00245020; until then it stays in
  state 9 and refuses hits. Decoded.
- Beating it gives DOGTAG 1 (item 0x2D) and nothing the route needs: a04b_04
  rides the lift past it alive, and the world graph shows no gate on the tag.

## 38. The boss's blood pool is placed by a stack slot nothing wrote — partial

*Kind: engine quirk (latent).* 0x824A40 spawns the purple pool 0x80000004
(001F77B0) at the creature's death, and the pool's position comes from a stack
slot the function never writes. Both fork recordings put it at
(544.9, 54.3, 255.7), right beside the dog tag's fixed place, so what is left in
that slot is stable on the two paths recorded. Evidence: port lane F1
(2026-10-30). Open: what leaves that value there, and whether another path
moves the pool. The port reproduces the recorded place; other paths are not
measured.

## 39. An unexplained script actor in the boss event — partial

*Kind: unknown.* Event [3]'s script 0x828450 places a 19-node script actor of
kind 0x34 (+0x96) with library model 0x53. Port lane D1 (2026-10-30) exported
its shadow proxy; what it depicts is not established.

## 40. The boss's guide-book names, checked — note

*Kind: note on sources.* A public walkthrough says first person is L1 in this
fight; on the original R2 enters first person (action 0x32). A public cheat
list puts dog tag 1 "on the treadmill"; on the original it lies at a fixed
(544.9, 55, 255.7), about 40 units past the conveyor's top, so that is at best
the same end of the room.

## 41. AREA15's ambient loop: a 63-step drone that plays forever, one tick short — decoded

- AREA15 sub 1's ambient sound 0x44E (0x4E3 and 0x58A..0x59A use the same script)
  is a 63-operation SFX script of volume, pitch and pan slides that never ends: it
  loops through its B0 60 operation.
- The first wait after the jump is one tick shorter than on the first pass, so the
  second and later passes run out of phase with the first.
- Evidence: the original's 00118790 and 00118418 (the script loop and pan slide)
  and the fork's track trace; the port's SFX lockstep passes V over 0x44E, past its
  loop (lane K1, 2026-10-30).

## 42. AREA13's outdoor wind, and sound 0x44F that is absent — note

*Kind: note.* AREA13's outdoor wind 0x44E is a 7,152-tick looping script with pan
slides. Sound 0x44F is absent in AREA13: D_00282164 = -1, and the captures have
none (lane H1, 2026-10-30).

## 43. AREA07 sub 3's cabinet pickups, sealed in — partial

*Kind: engine quirk.* Sub 3's cabinet pickups (items 0x20 and 0x1E) sit inside walls
that only stop the player, read from the collision grid; taking them was not tried
(lane L1, port `docs/SEVENTEENTH_LEVEL_ROUTE.md` section 7).

## 44. AREA07 sub 2's flames outlast the event — partial

*Kind: engine quirk.* The flames and the band walls stay after flag 0x15 is set, and
the band costs about 5 health per 90 frames, measured in exploration, so the recorded
return uses the crawl. What ends them, if anything, is unknown (same source).

## 45. AREA13's door [17]: the recorded Use at the edge of its reach — note

*Kind: note.* Door [17]'s recorded inside Cross stands at the very edge of the Use's
reach, so a small steering difference misses the door (lane M1, 2026-10-31, beat
a13c_01).

## 46. AREA08 sub 2 is the one place surface mode 0xA can stop hurting — note

*Kind: engine quirk.* The player's hit path takes surface mode 0xA as a hit everywhere
except AREA08 sub 2 once D_00810770 (event 0x18) is 0xFF: the byte-matched 0021C3F0
returns 0 only in that case (port `em_player_stage_workers.c`, lane P1, 2026-10-31).

## 47. The heavy beast's jump aside: a gait byte, not a difficulty byte — not a curiosity

*Kind: none (reachable behaviour; kept so the number stays stable).* The heavy beast
(00141D20 / 00142070 family) has a behaviour 7, the jump aside (00144C20), that 001429D0
takes only when D_0081050C == 3. Earlier notes called that byte a per-difficulty index
(the decomp comments of func_001B3F10, func_001418F0, func_0013D980, func_001333F0,
func_001469B0, func_0014BB10 and AREA02's 00824D10 still do). Lane CREATURES (port,
2026-11-20, port docs/FINISH_LINE.md section 25) traced it: 0x0081050C is the player
record 0x008102B0 + 0x25C, the gait step 0..3 of the walk / run blend 0017BC40, written
by about 75 byte stores in the player code (a scan of the boot ELF and all 19 overlays
for stores to it by constant base and by the +0x25C offset). On the original a held full
stick gives 1 / 2 / 3 after 0 / 6 / 15 frames and 0 on release. So behaviour 7 is
ordinary, reachable behaviour: in behaviour 2, the beast within 15 units, the player in
its 45-degree front cone, running (gait 3) with his heading within 45 degrees of the
beast's (running straight away from it), and the landing probe clear. It is hard to meet
on purpose (the stalking beast is slower than a running player) and has not yet been
seen on the original (port FINISH_LINE capture K17). No Enhanced switch: nothing is cut.

## 48. AREA07 sub 1 and AREA08 sub 1: placement tables no door selects — note

*Kind: possibly unused content (placement data).* AREA07 and AREA08 each carry a sub-1
placement table (38 and 37 records, the same counts as their sub 0 tables). Lane FIN-E
(port, 2026-11-20, port docs/FINISH_LINE.md section 18, row L06) swept all 176 door
destinations of port WORLD_GRAPH section 6 and found no door, lift or area-change request
that selects either sub 1. What the tables place, and whether they differ from sub 0, is
not yet written up; a static search for other writers of the sub selector (the kind that
overturned entry 35) is open. A note, not a decoded entry, and no Enhanced switch.

## 49. AREA13's death pan: a camera set piece behind a hit code nothing posts — partial

*Kind: dead code (a camera set piece).* The walking camera 00195130 (byte-matched)
has a state 4 that only AREA13 enters: outdoors (entry index D_00810702 >= 8), when
the player's pending hit code +0xF is 0xB, it sets the camera's state byte to 4 and
plays a two-stage pan toward fixed eyes (669.3, 182.3, 1082.5), then (765.6, 279.1,
1103.4), holds 120 frames and fades out with 001AEDE0(4, 0). The same hit code 0xB
is the only way into the damage processor 0021C440's arm for the blast reaction
0021EF30 (player state 2, sub 0x14), and the death wait 0021D2E0 skips its own
fade-out when +0xF is 0xB, so the pan was meant to carry that death's fade.

- **Nothing posts 0xB.** Every byte store to a record's +0xF in the boot ELF and all
  19 overlays (their full disassembly, 3,598 functions; lane SLOTS) stores a constant
  (1, 2, 4, 6, 7, 8, 9, 0xA, 0xC or 0x63, read back from the byte-matched C) or sets
  bit 7, or bumps a counter of another record; none stores 0xB or copies a value in. 0021EF30 ran in none of the
  81 recordings (decomp `game_census.py`).
- Decoded: the pan's steps, eyes and fade (00195130, byte-matched; port
  `em_camera_area11_specials`, original-instruction oracle with every branch both
  ways). Open: a store of +0xF through a wider store (a word at +0xC, a block copy)
  is not covered by the scan.
- Evidence: port lane SLOTS (2026-11-20), port `docs/FINISH_LINE.md` section 19;
  port `docs/CAMERA_AREA11_SPECIALS.md` (area 0xD, state 4).

## 50. The in-place sub reload: script op 0x11 modes 0 and 1, and the bank-set streamer — partial

*Kind: dead code (an engine path no data uses).* Script op 0x11 (001B7700) asks the
game task for an in-place sub change of the current area: mode 2 stores
D_008106CE = 2 and the task's state 6 calls 001FF030 (the sub's static-object bank
through module 0x1D); modes 0 and 1 store D_008106CE = 1 and state 6 calls 001FEFE0
instead, which keeps the sub in D_00810730[area] and starts the loader task in state
2: the bank-set streamer 00200360. The only op 0x11 record in the game is AREA00's
switch (script 0x82A540, record 0x82A600), mode 2. So 001FEFE0 and 00200360 never
run: no script uses modes 0 or 1, D_008106CE has no other writer, and the loader's
own steps store only 0x63 to its state byte.

- Decoded: the dispatch (001B7700, 0x1AE040 state 6, 001FEFE0, 001FF080, 001FF0D0;
  byte-matched). Open: what 00200360 streams (not translated; never run).
- Evidence: port lane SLOTS (2026-11-20), port `docs/FINISH_LINE.md` section 19 and
  `docs/WHOLE_GAME_LEDGER.md` section 7; decomp `route_census.py` (the script chains
  and the stores to D_008106CE / D_008106CF).

## 51. AREA17's five owners that nothing spawns — note

*Kind: possibly unused content (behaviour code).* AREA17 holds five owner behaviours that
no word or code constant in the boot ELF or any overlay names: 0x8235E0 and 0x823860 (two
matrix-packet owners) and a group of three, 0x823580 / 0x8236F0 / 0x823800 (three effect
emitters and a ring, 0x2C apart: the size of a deferred record), which look like an orphan
deferred item that is on no list. All 43 placement and 6 deferred records of AREA17 carry
other, explicit behaviours, and no script names the five (port lane FIN-G, 2026-11-20,
port docs/FINISH_LINE.md section 24, `tools/scan_owner_references.py`). Not traced: the
boot-table consumer that holds the same address words, so "unreachable" is inferred. What
they draw is not written up. A note, not a decoded entry, and no Enhanced switch. (AREA08's
0x8235E0, once listed with them, is reachable: an op 9 callback of script 0x825880 started
from door [6]'s helper 0x823630, and ported.)

## 52. The sound driver's noise voices, used by no sound — note

*Kind: unused engine feature.* The EE sound driver can put a voice in SPU2 noise mode:
00115850 sets the noise mask when a tone's flags byte has bit 0x02, and nothing else writes
it. Port lane FIN-G (2026-11-20, port docs/FINISH_LINE.md section 24,
`tools/scan_sound_tone_flags.py`) scanned all 116 sound banks on the disc (5,771 tones):
the flag bits used are 0x01, 0x20 and 0x80, and no tone sets 0x02. So no sound in the game
uses noise. Decoded from the data; nothing to restore.

## 53. The large creature's ledge climb (state 3): no placement can take it — note

*Kind: possibly unused content (behaviour code).* The large creature 0012E3A0 (dispatcher
0012E840) has a climb onto a ledge, state 3 (0012F980, then the fall and landing 0012FA50),
which only 00132FB0 starts (from its state 2, 0012F100; no other function writes its state 3).
00132FB0 refuses in areas 7, 8, 0x10, 0x12 and 0x13 (D_00810700) and for a creature whose +0xD
has bit 1 (value 2). A scan of the boot ELF and all 19 overlays for the behaviour word 0x0012E3A0
(placement and deferred records) and for a lui/addiu pair building it in code finds 16 records:
AREA04's one (the first boss, +0xD 3: bit 1 set), AREA07's four and AREA08's four (+0xD 0),
AREA16's two (+0xD 0x80) and AREA19's five (+0xD 1, 0x41, 0x81): every other one sits in a
refused area. So no creature the shipped game spawns can climb; 0012FA50 stays reachable by a
fall (001328D0). Port lane BOSSES, 2026-11-20 (port docs/FINISH_LINE.md section 29). A note,
not a decoded entry, and no Enhanced switch: what the climb looks like is not recorded.

---

## Notes for the port's candidate lists

The candidate list in port `LAUNCHER_OPTIONS.md` and the source list in port
`PORT_PROFILES.md` already incorporate the 2026-09-27 corrections: entry 1's
old stealth claim is withdrawn, entry 3's clips are ordinary, and the
dogtags (9), diary (10) and config row's existing function (12) are shipped
features. Those corrections need no further port edit.

Entry 12's later blank-label decode (2026-10-08) is distinct from the row's
still-open function. Its proven label-drawing behaviour could support a
separately scoped decoded UI entry, subject to the lead's status decision;
the whole entry remains partial and is not eligible as a switch under the
rule above. The port candidate lists predate that later decode.

---

## Withdrawn entries and claims

Kept so the old claims are not reintroduced.

- **2. The unreachable sprint.** Anim id 3 is the ordinary full-stick run: the
  tier ramp 0017BC40 promotes the locomotion tier until it matches the target
  speed (walk id 1, jog id 2, run id 3). FINDINGS "LOCOMOTION TIER RAMP" (s56).
- **5 (part). The AREA13 "drifted, broken helper".** The director's call to
  0x823FE0 was judged to enter mid-function. That reading used link addresses:
  overlays are linked at 0x00823500 but run 0x40 higher (PROGRESS 2026-09-25).
  At runtime 0x823FE0 the shipped AREA13.BIN begins a function with its stack
  setup (checked against the local AREA13.BIN on 2026-09-27), so the call is
  an ordinary area-13 camera hook. FINDINGS "MODE-0 CAMERA DIRECTOR" section
  3 keeps the old reading with a correction after it (2026-09-27).
- **1 (part). The light-based stealth loop:** "light on means instant maximum
  awareness", the 12.5 degree cone, the 300-frame shoulder-light burst and the
  clip-0x15D off-gesture. Corrected in entry 1.
- **3 (part). "Hidden, undecodable animation payloads."** The clips are
  ordinary (entry 3).
- **15 (part). "The bug brains read the player's light flag."** No light gate
  was found (entry 15).
- **18 (part). "Breaking one crate wakes none."** True only for AREA01's
  unstacked crates; a box not resting on world ground is woken (entry 18).
- **11 (part). "The port plays row 0 only"** and the ledge / ladder / hang
  guesses for the alternate melee row. Row 1 is the low-clearance row
  (entry 11).
- **14 (part). "Alert-mode music override."** Cue 24 follows the infected
  latch (entry 14).
- **AREA01 "drawbridge crank" and "bridge-lowering cutscene"** (FINDINGS
  s69/s74 labels, never entries here). Placement [36] is a character
  (entry 22).
- **28. "The knife's swing trail is spawned but never drawn."** Disproved
  (port chain step AIMCAP fix round, 2026-10-02): the trail is drawn. 00189D30
  passes 001EFF10 `*(*(+0x14)+0x110) + 0x90`, the knife bone's world matrix,
  so the trail's +0x1F0 is the slot + 0x90 (0x7D9EB0 in AREA11) and 001F15F0
  tests row 3, the hand (370.45, 193.95, 359.58 in aim_09's end snapshot).
  Against aim_09's clip matrix (render context 0x811CC0 + 0x2240; the camera
  is identical on all 267 rows) the hand is inside the clip volume and the
  world origin is outside. The AIM census run hits 00102990, the packet path,
  from aim_09 f26. The entry's evidence described the port's wrong argument
  (the slot itself), not the original. Port `docs/AIM_FIRE.md` section 11.3.
- **"A cut subplot with a teenage boy, and the reporter killed, infected
  and fought as a boss" (never entries here; checked 2026-10-16).** The claim
  comes from a 2016 fan-blog post (Survival Horror Feeder, "Extermination
  Development - PS2 (DeepSpace)", 2016-02-04) that says it paraphrases a
  GameSpy article by an unnamed lead producer, which is no longer online. It
  says Cindy meets a boy, Dennis brings him back and the two find Sonia dead
  in Building B's stairwell, that the reporter becomes a boss, and that the
  models and subtitle strings remain on the disc. Disc census (FINDINGS
  "Cut-content census"; all section numbers below refer to that section):
  - **The boy: not found.** There is no boy character: no speaker slot is
    unaccounted for (0-9 are ten known characters), no body or face on the
    disc is small or young (section 8), the static one- to four-node meshes
    hold only adult corpses (section 9, inspected 2026-10-16), and every
    scripted actor is a named adult (section 7). No unused line, voice cue or
    cutscene stream is about one (all 178 cues and the 38 cutscene streams
    transcribed; entries 29 and 30 are the unused ones). Meshes inside
    overlays were not scanned.
  - **The shipped plot's son of Falken.** The shipped game does speak of a
    son, in two scripted scenes (FINDINGS section 2): in AREA16, Falken
    (speaker slot 9) speaks to someone as his son in line 0x2C and, in
    lines 0x3E-0x42, says he will kill to save him (stream trigger 3, line
    run 0x03-0x53, spoken in MUSIC.DAT stream 56; the scene stages Falken's
    body 0x68 and area-table machinery). In AREA21 line 0x1C, Dennis remarks
    that father and son are together again (trigger 23, run 0x17-0x21,
    stream 60; that scene's op14 list stages only body 0x9D, the horned
    column creature, not 0xA0 or 0xA3, which belong to the next scene). Who the son is in the shipped plot
    is not traced, and the census does not identify him with the blog's
    teenager.
  - **The reporter as a boss: not found.** Travis Miller has one body (a
    civilian with a camera, AREA08 and AREA13 only), no mesh reuses its
    parts, no line or cue has him die or turn, and his unused Japanese
    conversation (entry 29) ends with him alive and leaving. The infected
    companion the shipped game does have is Roger: the AREA01 mutant built on
    his body and the AREA17 fight (FINDINGS section 8).
  - **Matches the shipped game, not a cut:** Sonia is found dead in Building
    B's stair tower (AREA19 sub 1, map 9 floor 1; FINDINGS sections 5 and 6),
    but Dennis is alone there and the scene spawns no other actor.
  - What the disc does keep from cut or untranslated work is entries 29 and
    30 (Japanese-only audio and text), not the blog's subplot.
