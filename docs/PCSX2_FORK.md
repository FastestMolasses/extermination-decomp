# PCSX2 agent-debug fork: where it is and how to start

The project's PCSX2 for AI agents is the general fork **pcsx2-agent**, a separate checkout:

`~/Developer/pcsx2-agent` (setting `PCSX2_AGENT_REPO`), default branch `agent-debug`,
published at https://github.com/FastestMolasses/pcsx2-agent.

It is upstream PCSX2 `v2.9.217` plus the DebugServer and AgentDebug engine (0.11.0 on
2026-12-06; `hello.server` is `pcsx2-agentdebug`, save-state version `0x9A5D`). The app is
`build-x64/pcsx2-qt/PCSX2.app` in that checkout: x86_64, under Rosetta 2 on the arm64 Mac,
not installed. **Since 2026-12-06 every tool in this repository and in the port runs on it**
("The move to pcsx2-agent" below). It holds no game and no personal data; this project
reaches it through settings only. It can:

- run the original game hidden to a condition in one request (N vsyncs, N
  main-loop ticks, the Nth hit of a PC);
- record every frame compactly and rewind to any frame, verified;
- diff runs and find the first divergent frame;
- log who writes an address;
- count function coverage with no observer effect;
- record the SPU2 output in emulated time;
- read the displayed GS field;
- record a run rooted at power-on and regenerate it on another build.

The former checkout `../pcsx2-fork` (branch `extermination-mcp`, upstream `v2.9.114`,
DebugServer 0.5.0) is no longer named by any tool. It stays on disk until the user says to
retire it (never move or delete it without that word, CLAUDE.md). Sections below dated
before 2026-12-06 describe work done on it and are kept as the record of how each capture
was made; where they give a command, the command still works, on the new fork.

## Read first

1. `~/Developer/pcsx2-agent/AGENTS.md`: the entry point for agents, then `agent/docs/`
   (`SETUP`, `PROFILES`, `RECIPES`, `DETERMINISM`, `EXACTNESS`, `UPSTREAM_SYNC`,
   `MCP_TOOLS`, `TESTS`). MCP clients can read them as `pcsx2://docs/<topic>`.
2. The docstring of `tools/pcsx2_session.py`: this project's hub (settings, `ForkSession`).

Both describe behaviour only, so port-side agents may read them. The fork's emulator and
engine sources are GPL-3 and stay out of our code ("Rules that come with it").

## The move to pcsx2-agent (done 2026-12-06)

The user's word (2026-12-06): "I want to first migrate extermination to the new
pcxs2-agent", then "reverify the game with it". The target was the fork's default branch
`agent-debug` (v2.9.217), whose save-state format the old fork's states do not load in, so
every state had to be made again by replay.

### Settings (the only place the emulator's location lives)

`tools/pcsx2_session.py` exports these before the fork's client is imported; every other
tool in both repositories takes them from it (`fork_python()`, `fork_launch_defaults()`).
The port finds this repository as its sibling folder, so both can move together.

| Setting | Default | What it is |
|---|---|---|
| `PCSX2_AGENT_REPO` | `~/Developer/pcsx2-agent` | the fork's checkout (its client is `agent/python`) |
| `PCSX2_AGENT_APP` | `<repo>/build-x64/pcsx2-qt/PCSX2.app` | the emulator build |
| `PCSX2_AGENT_BIOS_DIR` | `build/startup-reference/portable-data/bios` | the user's BIOS folder (read only; copied per session) |
| `PCSX2_AGENT_INI` | `build/startup-reference/inis/PCSX2.ini` | the base ini every recording was made with |
| `PCSX2_AGENT_ISO` | `Extermination-rebuilt.iso` | the disc image |
| `PCSX2_AGENT_PROFILE` | `config/pcsx2-agent-profile.json` | the game's profile (tick PC, counters, pad word, latency) |
| `PCSX2_AGENT_KEEP` | `~/Library/Application Support/pcsx2-agent/extermination/keep` | where the emulator writes; tools move their outputs out |
| `PCSX2_AGENT_LOCK` | always `build/.pcsx2.lock` | the one run lock of this project |
| `PCSX2_AGENT_PROTECTED` | the never-delete folders | refused as scratch or keep root |
| `EXTERMINATION_PROBE_BLOCKS` | `split` | probe block shape of a canonical-block launch ("Timing models" below) |

The MCP server `pcsx2-agent` (local scope, both projects) is the fork's bridge
`<repo>/agent/mcp-server/pcsx2_agent_mcp.py`, started with the same settings in its `env`
(`PCSX2_AGENT_BIOS_DIR`, `_INI`, `_ISO`, `_PROFILE`, `_KEEP`, `_LOCK`). A server gets its
settings from its own environment, never from the shell's.

Re-verification (2026-12-06): the six-stage gate passes (boot ELF byte-identical, 19/19
overlays, 2816/2818 units). The port's quick sweep passes 407/407, and 407/407 again with
`EXTERMINATION_PREFER_REGENERATED=1` (every reader takes the regenerated copy where one
exists). The port's title chain passes from the regenerated tree, every segment exact,
676,358 of 676,358 ticks; from the old tree the same port gives the documented 674,917 of
674,917. The 1,441 extra ticks are 11 load segments inside g69..g72: the regenerated
tables hold those four takes' loader answers, so their loads are compared tick by tick
for the first time. The user's takes play exactly from their own files (`test1`
17,212 / 17,212, `run1` 170,833 / 170,833). Not run: recording a new take by a person on
the new build (it needs someone at the pad).

Checks of the tooling (2026-12-06): the fork's profile verify on the game 4/4; a hidden
power-on smoke (ticks, memory read, snapshot, clean shutdown) 20/20; the port's quick
reference sweep 407/407 and the New Game control test; the six-stage gate.

### What was regenerated, and what came out

Regenerated files sit in NEW folders beside the recordings, each with provenance (engine,
build, save version, timing model, configuration fingerprint, the source it was made from).
The recordings are untouched. "Identical" means every per-tick table row including the EE
cycle count, the end machine (cycle, five region hashes), the card image and the derived
`take.rec` bytes.

| Set | Regenerated into | Result |
|---|---|---|
| title state (`fork-states/slot01_title`) | `build/startup-reference/agent-states/slot01_title/` | **identical** from power-on: no input, 1314 tick stops, EE cycle 55,444,853,767, the five region hashes and the EE RAM sha256 |
| guided run g01..g80 (79 takes) | `build/guided_play_agent/` | **79 of 79 identical**: 676,625 ticks, 699,691 vsyncs |
| guided drive tables (stream, loader, bank) | `build/drive_replay_guided_agent/` | **79 of 79 identical**: every take's replay exact, and the stream reads, loader answers, sound-bank loads and every `drv.tbl` row equal the old tables (the raw probe logs differ on 30 takes in the emulator's own record numbers, which nothing reads back). The new tree also holds loader answers for g69..g72, which had never been recorded |
| route and level beats, slots 02..14 | `build/startup-reference/agent-states/`, `build/fork_refs_agent/` | **280 of 328 items identical** (every row field the trace recorded, and at each save the EE RAM sha256, the scratchpad, the counters and the field): slots 02, 03, 04 (base and phase) and 08, 12, 14; 70 of 98 `s87` beats; all 35 `c10`; all 12 `aimfire`; 151 of 169 level beats; the 9 boss-fight beats; the AREA15 arrival source. 5 of them (`c10`) differ in a few bytes of IOP memory. **2 differ, and not because of the base** ("Route beats" below); the 36 beats that start behind them are blocked. 10 have no input path (slot 15's memory write, 8 beats on constructed cards, one copy of another recording's rows) |
| the user's takes `test1`, `run1` | none | **cannot be regenerated by replay**: "The card Format" below. Their recordings stay valid on the old base, and the port plays both exactly from them (17,212 / 17,212 and 170,833 / 170,833 ticks) |

**Route beats.** They were recorded closed loop (a policy read memory every tick), but what
reached the emulator is logged, so `tools/regen_routes.py` repeats each beat open loop in a
fresh process from the state the new build saved for the beat before it. Two beats do not
come out: `s87/route_a04/a04_05_progression_exit` (first difference at row 1) and
`levels-recordings-20261102-1/s87/route_a04e/a04e_00_hall` (row 242). The control, the same
logged inputs on the old-base build from the ORIGINAL source states, differs at the same row
in the same fields, three runs out of three: the recordings hold a pad read that their input
logs do not ("Pad read dropouts" below), which is a property of those two recordings, not of
the move. No single added neutral frame repairs `a04e_00_hall` (tried on the old base);
for `a04_05` the first row after the lead-in already differs, and no frame before it is
logged. Their 36 descendants (27 in `s87`: `route_a22`, `a22b`, `a06`, `a06b`, `a01u`,
`a01v`; 9 level beats: the `route_a04b` chain of 2026-10-18 and `route_a04e`, `a02c`,
`a01w` of 2026-11-02) have no state on the new build and stay old-base recordings: still valid data for the port's tests, which read captures only. One
beat (`s87/route/13_east_tower`) differed on its first replay and was identical on the
second (the route tools' pad delivery is host-timed); every other item was identical on
its first replay. GS images are reported, not judged: the old-base build itself does not
repeat them.

**IOP memory, checked afterwards.** The route comparison judged rows, EE RAM and the
scratchpad; `tools/adopt_regenerated.py report` then compared the memory images inside each
old state file and its twin. Of 280 route states, 275 are equal in IOP memory as well
(as are the 10 slot states and all 79 guided takes, which were compared with IOP memory
from the start). Five `c10` beats are not, with EE memory and every row equal:
`options/opt_07_load_cancel` and `damage/dmg_05_load_screen` differ in one byte, the same
byte as in "The card Format" below: both open the LOAD screen, whose card probe the two
bases answer differently. The old-base build reproduces `opt_07`'s IOP memory exactly, so
this one is the base. `damage/dmg_02_flame_death` and the beats recorded from it
(`dmg_03`, `dmg_04`, `dmg_05`) differ in 7 to 10 bytes (IOP-side time words); the
old-base build does not reproduce `dmg_02`'s IOP memory either, three runs of three, so
that is the recording. `regen_routes.py` compares IOP memory since then.

**One copy (the end state).** A recording's rows, RAM images, traces, cards and logs are the
data and were never duplicated; only its save states were regenerated, into the twin trees.
Many tools find a capture by the path of its state file, so the layout chosen is: the
regenerated state takes the old file's place under the old name, and the twin trees go
away. `tools/adopt_regenerated.py report` lists every pair and proves it (the twin's
`regen.json` says identical, and `eeMemory.bin`, `iopMemory.bin`, `Scratchpad.bin` and
`SPU2.bin` are byte-equal in both files; in `SPU2.bin` the old base wrote host addresses
into its voice structures, which differ between two saves of the same machine and are zero
in the new base's files: the one allowed difference). On 2026-12-06 it proved 362 of 369
pairs (273 route states, 79 guided end states, 10 slots; 3,625 MiB of old-format files,
667 path names counting hard links); the 7 others are the two differing beats and the five
with IOP differences. `apply --yes` replaces each proven old file (atomic rename), re-links
its other names, moves the sidecars beside it and moves the table files only the
regenerated drive-table tree holds; it is run on the user's word only, because the
old-format files are gone afterwards. The four twin trees then hold only regenerated
duplicates of the recordings' other files and are removed. **Done 2026-12-06** on the
user's word: 362 states adopted (`build/adopted_regenerated.json`), the twin trees removed,
the port's quick sweep 407/407 on the adopted states. For anything not adopted:

**Old names still work.** `ForkSession` loads a state's regenerated twin when the state was
saved by another base and an identical twin exists (`pcsx2_session.state_for_build`: the same
relative path under `agent-states/`, `fork_refs_agent/`, `guided_play_agent/`, checked
against the twin's `regen.json`); it says so on stderr. So `tools/pcsx2_session.py 04`,
a manifest key or a recorded take's `start.json` keep working on the new build (124 of the
manifest's 173 states have a twin). A state without one fails with the version message and
the old-base build's path. Readers of a state file's contents go through
`pcsx2_session.recorded_state` (`parse_pcsx2_state.extract_zstd_entry` does): the file while
it exists, its twin once it is gone, and always the twin with
`EXTERMINATION_PREFER_REGENERATED=1`, the proof run of the port's sweep made before any old
copy is removed. A path a recording stored as absolute is found under the
repository when the old location is gone (`pcsx2_session.recorded_path`), so the
repositories can move without rewriting any recording.

How a chain is regenerated (`tools/regen_chain.py`; routes: `tools/regen_routes.py`): the
title state from power-on first; then each take in a fresh process from the state the new
build saved for the take before it, under the take's own block model, renderer, MTVU
setting and card, with its input log installed as a timeline by vsync; the tables it
writes are compared row by row with the recording's. A take that differs stops the chain.
One straight run from power-on is not the recorded chain: under upstream blocks a state
load empties the code cache and block shapes are part of the timing, so the fork's
single-process `regenerate` does not apply to these takes.

```sh
# macOS arm64 host (the fork runs x86_64 under Rosetta), decomp .venv; hidden, under the run lock
.venv/bin/python tools/regen_chain.py title                    # the title state from power-on
.venv/bin/python tools/regen_chain.py guided [--from gNN]      # the guided chain, take by take
.venv/bin/python tools/regen_chain.py report
.venv/bin/python tools/regen_routes.py run [--set slots,s87] # route and level beats, slots 02..14
.venv/bin/python tools/regen_routes.py report                  # identical / differs / blocked per set
.venv/bin/python tools/regen_routes.py run --old-base --only ITEM   # the control: old-base build, original states
.venv/bin/python tools/adopt_regenerated.py report             # every state pair, proven or not; changes nothing
# the port's drive tables from the regenerated chain, and the comparison (run from the port)
../extermination-decomp/.venv/bin/python tools/record_drive_replay_guided.py --one-pass \
    --guided-root ../extermination-decomp/build/guided_play_agent \
    --out-root ../extermination-decomp/build/drive_replay_guided_agent --all
python3 tools/compare_drive_tables.py ../extermination-decomp/build/drive_replay_guided ../extermination-decomp/build/drive_replay_guided_agent
```

### The card Format: why the user's takes do not regenerate

`test1` and `run1` replay identically on the new build up to the save terminal in AREA01
(12,306 of 17,825 ticks; 15,989 of 174,798), then leave their recordings. Located by
running the same replay on both bases (the general fork's layer on the old base reproduces
the recording on every row; the new base does not), with MTVU off and on a repeat giving
the same result:

- These two takes were played on the session's default cards: two fresh, unformatted
  8 MiB files, byte-identical on both bases (all 0xFF).
- The terminal's card check shows the format prompt; the user answers Yes; the game sends
  Format at main-loop counter 13,618 (`test1`).
- **Old base (v2.9.114):** the command stays pending for 133 ticks and returns -2. The game
  reports the failure and the user backs out (port `docs/SAVE_GAME.md` 6.2 recorded this).
- **New base (v2.9.217):** it returns 0 after 72 ticks; the game goes on to create and
  write the save, and the battery pays the save's 4 half-units.
- IOP memory differs by one byte from the screen's first card probe on (vsync 12,419),
  with no effect on timing until the Format.

So from that tick the recorded inputs meet another game state. The guided run always plays
on a pre-formatted card, never sends Format, and is unaffected. A console formats a good
card, so the old base's failure reads as an emulator defect that upstream has since fixed;
that reading is an inference, not checked against hardware. Consequences: the two takes'
end states load only in an old-base build; a new take by the user is recorded on the new
build; any capture that sends Format to a fresh card belongs to one base only.

Decided (user, 2026-12-06, "You decide, just make sure everything uses the new agent now.
No need to hold old versions of things"): `test1` and `run1` stay as they are, recordings
the port plays from their own files (it needs no emulator for that); the fork gets no
switch that imitates the old failure; no more emulator time goes into them.

### Timing models

A recording replays exactly only under the block model that made it; each one names its
model, and `probe_blocks_for` / the take's `start.json` select it on replay. Measured on the
new build (2026-12-06), a kept take replayed under another model:

| Recorded under | Replayed under | Result |
|---|---|---|
| model 2 (canonical blocks, split probe blocks): g47..g80, 34 takes | model 3 (whole probe blocks, the fork's reference) | **all 34 identical**, cycle counts included |
| model 1 (upstream blocks): g01 | model 2 or 3 | timing only: every tick's words equal, cycle counts differ from tick 2 |
| model 1: g05 | model 3 | game-visible: a game word differs from tick 14,271 |

Decision: every recording keeps replaying under its own model, which costs nothing and
changes nothing. Model 1 recordings (g01..g46, the user's takes, the route beats) cannot
move. For this game's tick PC (a loop top every path reaches by a branch) models 2 and 3
are the same machine, so a new recording rooted at power-on can be made under model 3
(`EXTERMINATION_PROBE_BLOCKS=whole`). The default stays `split` because other tools arm stop
probes at other addresses under canonical blocks, where the two shapes do differ, and those
were not measured.

### The old-base build, and what goes with it

`~/Developer/pcsx2-agent/build-x64-base-v2.9.114/` (the general fork's layer on the old
upstream base) loads the old-format states (save version 0x9A59), as `../pcsx2-fork`'s own
build does. It was the control in both findings above. By the user's decision of
2026-12-06 no old version is kept: it, `../pcsx2-fork` and `PCSX2-MCP` were deleted that
day, so **nothing on disk loads an old-format state**. What that costs, all of it accepted:

- every state without an adopted twin can no longer be continued from: the user's takes'
  end states, the 2 differing route beats and the 36 behind them, the 5 `c10` beats with
  IOP differences, and the sets with no input path from power-on (the table in "Migration
  inventory" below marks them **no**: slot 15, the constructed-card beats, the probe sets
  made with memory writes) or with one that no tool replays yet (the card-rooted sets
  `bosses`, `creatures`, `flyer`, `find`, `pagewalk`, `laststates`, the write-free
  `fina2` / `fina3` jobs);
- a future cross-base question has no control build (rebuild the fork's branch
  `base/v2.9.114` if one is ever needed).

A state file's contents (EE and IOP memory, scratchpad, SPU2) stay readable without any
emulator, old format or new, and every capture's rows and images are untouched: the
port's tests need no old emulator.

### What changed for a client (the old fork's names, for reading older sections)

| Old (`../pcsx2-fork`) | New (`pcsx2-agent`) |
|---|---|
| folder `extermination/` (`python/pcsx2dbg`, `mcp-server/pcsx2_agent_mcp.py`, `tests`, `docs`, `scripts`) | folder `agent/` (same sub-folders) |
| `EXTERMINATION.md`, `EXTERMINATION_BUILD.md`, `docs/agent-debug/*` | `AGENTS.md` (entry), `agent/README.md`, `agent/docs/*` (BUILD, SETUP, PROFILES, ...) |
| env `PCSX2_FORK_APP`, `_BIOS_DIR`, `_INI`, `_LOCK`, `_SCRATCH`, `_SCRATCH_BASES`, `_OWNER_LABEL` | `PCSX2_AGENT_` + the same suffix |
| defaults taken from this repo (BIOS folder, base ini, run lock) | none in the fork: this project's hub passes them |
| scratch `$TMPDIR/pcsx2-fork*` | `<temp>/pcsx2-agent*` (disposable) and the keep root (what the emulator writes) |
| the game test profile inside the fork | `config/pcsx2-agent-profile.json` (schema `pcsx2-agent-profile/1`) |
| server name `extermination-agentdebug` in `hello` / `version` | `pcsx2-agentdebug` |
| `pcsx2dbg.symbols.build(decomp, out)` | `symbols.convert(sources, out)` (give it `config/symbol_addrs.txt`, `docs/FUNCTIONS.csv`) |
| CMake `EXTERMINATION_SKIP_METAL_SHADERS`, `EXTERMINATION_SIGN_APP` | `PCSX2_AGENT_SKIP_METAL_SHADERS`, `PCSX2_AGENT_SIGN_APP` |

Unchanged: `PCSX2_MCP_PORT`, `PCSX2_AGENTDBG_*`, `PCSX2_NO_MCP`, `PCSX2_SESSIONS_REGISTRY`,
the `-agentdbg-*` flags, and the protocol's commands and replies.

### Migration inventory (2026-12-06, before the switch)

The user gave the word on 2026-12-06 ("I want to first migrate extermination to the new
pcxs2-agent"), and the target is the fork's default branch `agent-debug`, not
`base/v2.9.114`. This is what the move has to carry. Full lists (ignored scratch):
`build/pcsx2_agent_migration/inventory_{decomp_tools,port,oracle_inputs}.md`.

**Where the two repositories reach the emulator.**

| Place | How it reaches the emulator | Before the move |
|---|---|---|
| decomp `tools/pcsx2_session.py` (`ForkSession`; the hub) | the fork's `pcsx2dbg` launcher, sessions and client | `PCSX2_FORK_REPO` / `PCSX2_FORK_APP`, default `../pcsx2-fork`; client path fixed at `extermination/python`; BIOS folder and base ini were the old launcher's built-in defaults (`build/startup-reference/portable-data/bios`, `build/startup-reference/inis/PCSX2.ini`) |
| decomp tools through the hub: `route_capture`, `route_lanes`, `fork_states`, `fork_pixel_refs`, `fb2_phase_refs`, `c7cap_capture`, `c7cap_partb`, `gs_conformance`, `route_census`, `ee_float/harness`, `repack/proof`, `test_pcsx2_session_fork`, `guided_take_probe`, `load_wait_probe` | `ForkSession` / `open_original` | seven of them test for a running emulator by the app's process path |
| decomp tools with a launch of their own: `record_guided_run` (`GuidedSession`), `record_original_play`, `video_compare/ps2_fork` | `pcsx2dbg.launcher` directly | `ps2_fork` had its own `PCSX2_FORK_DIR` and scratch |
| decomp readers of the client's file formats: `youtube_video/{fields,script,capture}`, `guided_run/timeline` | `pcsx2dbg.tables`, `pcsx2dbg.pxfs` | two hard-coded `../pcsx2-fork/extermination/python` |
| port capture and record scripts (about 22: `capture_*`, `record_level_routes`, `record_level_boundaries`, `record_drive_replay*`, `record_rand_replay`, `record_beat_rands`, lane capture scripts) | the decomp's `pcsx2_session` / `route_capture` on `sys.path` | five name the decomp by absolute path; about 10 hard-code the old client path to read tables |
| port `tools/reference_root.py` (`EM_REFERENCE`) | reads captures only | the capture tree is fixed at `../extermination-decomp/build` (`fork` or `v263`); about 230 reference tests go through it |
| MCP server `pcsx2-agent` (both projects, `~/.claude.json`) | the bridge script | `../pcsx2-fork/extermination/mcp-server/pcsx2_agent_mcp.py`, no env |
| docs and skills that tell someone to run it | | both `CLAUDE.md`, the orchestrator skill, `docs/HANDOFF.md`, `INDEX.md`, `PCSX2_TESTING.md`, `VIDEO_COMPARE.md`, `FULL_RUN_PLAN.md`, `REPACK.md`, `README.md` |

**The stored oracle inputs, and what each is rooted in.** One state is under almost
everything: `fork-states/slot01_title`. It is a cold boot of the rebuilt disc image with no
input at all: fast boot, the clock fixed at 2026-01-01 00:00:00, software renderer, MTVU on
(the base ini's value), upstream blocks, the tick PC armed from the start, 1313 ticks one
at a time, then an exact save (2026-10-09). Nothing was written into the machine on the
way. Every other set reaches that machine by loading the file.

| Set | Rooted in | Input path from power-on | Captured under |
|---|---|---|---|
| `fork-states/slot01_title` | power-on | yes: no input, 1313 ticks | model 1 (upstream blocks), renderer 13, MTVU on, base ini, fresh unformatted cards |
| `fork-states` slots 02, 03, 04 (base and phase) | a load of slot01 | yes: one Cross at tick 125..129 after the load (`fork_states.title_inputs`) | model 1, renderer 13, MTVU on |
| `fork-states` slots 08, 12, 14 | the route's beat 02 | by code only (a closed-loop walk, then fixed presses; not logged per tick) | model 1, renderer 13 |
| `fork-states/slot15_roger_encounter` | slot03 plus a memory write (the player moved) | **no** | model 1 |
| `fork_refs/{s87,c10,aimfire}`, the level recordings, `boss_fight_20261030`, `area15_arrival`, the probe sets (413 traced beats) | slot04, one state load per beat | yes: per-tick `inputs` in every `trace.json` | model 1, renderer 13, MTVU off (a few sets on) |
| `fork_refs/pixels` | the same chain | yes, except the `b16` GS probes (they move the PC) | model 1, renderer 13 |
| `human_play/test1`, `run1` (the user's takes) | a load of slot01 | yes: `input.log`, one record per vsync | model 1, played on Metal with MTVU on, replays verified on renderer 13 |
| `guided_play` g01..g80 (79 takes, 699,691 vsyncs, 676,625 ticks) | g01 loads slot01; each later take loads the previous take's end state in a fresh process. All 78 boundaries checked: hashes, EE cycle and card image continue | yes: `input.log` per take; besides pads, g01 swaps in a formatted card and g80 re-seats the card once | g01..g46 model 1, g47..g80 model 2 (canonical blocks, split probe blocks); Metal renderer (17), MTVU off |
| `drive_replay_guided`, `drive_replay_takes`, the port's `drive_replay*`, `rand_replay*`, `beat_rands` | exact replays of the takes and beats | as their source | as their source |
| `fork_refs/{bosses,creatures,creatures2,flyer,find,pagewalk,laststates}`, the write-free `fina2` / `fina3` jobs | slot01, then LOAD GAME from a start card | pads yes; the card is an injected image | model 2 |
| `fork_refs/{finb,aimview,gsstrip,missile,cap2_cards}`, 6 of 10 `fina2` and 2 of 8 `fina3` jobs, level beats on the k00 / k01 cards | memory writes or constructed cards | **no** | |
| every v2.6.3 set (`build/s87`, `c10`, `aimfire`, `b16`, the `startup-reference` probe folders and `*_ee.bin`) | the user's v2.6.3 slots (retired) | **no**: data only | PCSX2 v2.6.3 |

Configuration common to all fork sets: base ini `build/startup-reference/inis/PCSX2.ini`
(cycle rate and skip 0, fast CDVD off, INTC stat, wait loop and instant VU1 on, game fixes on,
patches off), BIOS `SCPH-90001` v2.30 USA with its NVRAM file (part of the boot machine),
the rebuilt disc image, the clock fixed at 2026-01-01 00:00:00. The ini's file date is one
day later than slot01: whether it then held the same emulation keys is shown only by
reproducing slot01 from power-on.

What follows from it: under upstream blocks a state load empties the code cache, and block
shapes are part of the timing, so a straight run from power-on is not the recorded chain.
The recorded chain is "a fresh process per take, load the previous end state, play the
inputs", and that is how it is replayed on the new build: the title state from power-on
first, then every take from the state the new build saved for the take before it.

## Rules that come with it

- **GPL boundary and clean room.** The fork is GPL-3.0 and is only a debugging
  tool. Nothing from it is copied into this repository or the port.
- **Readers of emulator source stay out of our code.** Agents that read PCSX2
  source never write in `../extermination-recomp` or in this repository's
  `src/`.
- **Port-side agents use behaviour only.** They use the fork through its tools
  and its behaviour docs, never its source or its `agent/docs/IMPLEMENTATION.md`.
- **Running it.** The run lock `build/.pcsx2.lock` (transient runtime path, not a retained receipt; mkdir, plus an
  `owner.json` naming the holder; only the holder removes it), hidden runs,
  scratch data outside `~/Documents` and never
  `build/startup-reference/portable-data`. Use the software renderer for
  captures, and leave no emulator running. The fork's launcher and MCP bridge
  do all of this for you.
- **Never stop what you did not start.** Stop only your own sessions, by
  session id, through the tools below. Never `kill`, `pkill` or `killall` a
  PCSX2 process, and never remove a lock you did not take.

### Never stop what you did not start (2026-10-10)

On 2026-10-09 a parallel diagnostic agent killed the emulator of another
agent's census smoke run. It picked a PID from a process listing. The fork's
launcher (`pcsx2dbg/sessions.py`, the fork's `agent/docs/SAFETY.md`) now
makes ownership explicit, and the decomp tools use it:

- Every session writes an owner record,
  `<scratch base>/<session id>.session.json`. It holds the creating
  process's PID, start time and parent PID, a caller label (the script name,
  or `PCSX2_AGENT_OWNER_LABEL`), the hash of a session token, and every
  emulator's PID, start time and port. It is written at launch and removed at
  close. `ForkSession`, `fork_states.py`, `route_capture.py`, the lanes and
  `video_compare --emulator fork` get it through the launcher.
  `OriginalSession` (the v2.6.3 app) records its emulator the same way.
- The run lock carries `owner.json`. `ForkSession`, `route_lanes.py` and
  `take_run_lock()` take it through `RunLock`, which removes only a lock it
  took. A lane accepts `EXTERMINATION_FORK_LOCK_HELD` only when the lock's
  holder is its parent or another ancestor. The legacy-only paths
  (`video_compare/ps2.py`, `repack/proof.py` with
  `EXTERMINATION_PCSX2=legacy`; dead since the app's retirement) used a bare
  `mkdir`/`rmdir`. A bare
  `rmdir` cannot remove an owned lock: the folder is not empty.
- Every stop path checks ownership by session id. Close runs only in the
  creating process. Another process may stop a session only from the
  owner's process tree or with the session's token. Signals go only to the
  recorded PID, and only while its start time matches. The `shutdown`
  command goes only to a DebugServer that reports the recorded PID.
- The reaper removes only sessions whose owner process is dead and whose
  emulators are gone. It leaves orphans (owner dead, emulator alive) to their
  lease.

```sh
# macOS (arm64 host), decomp .venv; starts no emulator
.venv/bin/python tools/pcsx2_session.py --sessions              # owner, age, emulator PIDs, alive; lock holder
.venv/bin/python tools/pcsx2_session.py --reap --dry-run        # what would be removed
.venv/bin/python tools/pcsx2_session.py --reap [--reap-lock]    # dead owner AND emulators gone only
.venv/bin/python tools/pcsx2_session.py --stop <session id> [--token T]   # your own session only
# the same without the decomp: cd ~/Developer/pcsx2-agent/agent/python && python3 -m pcsx2dbg.sessions list
# leftovers under the keep root: python3 -m pcsx2dbg.sessions clean --dry-run, then clean (never rm by hand)
```

Test: the fork's `agent/tests/test_sessions.py` (no emulator, 35/35
in 5 s). It runs two sessions in parallel and checks that one cannot stop
the other's, and that the reaper leaves a live session alone.
- **Output.** Everything it writes from the disc (captures, states, fields,
  audio) stays in scratch or ignored `build/` folders. No disassembly from
  `pcsx2_disassemble` goes into docs, comments or commits.
- **Pushing.** `pcsx2-agent` is published; it may be pushed (remote `github`, branch
  `agent-debug`) after its offline tests and a scan that no personal path, user name, game
  name or serial is in the change (user 2026-12-05). Never force-push, never post to
  upstream PCSX2. In its files and commit messages the game is only "a commercial game".

## Status (table started 2026-10-10; rows updated as dated in them, last 2026-11-17)

**This table records the former fork `../pcsx2-fork` (v2.9.114), the build every capture before
2026-12-06 was made on.** The current build's facts are at the top of this file and in the fork's
`agent/docs/`. The heading date used to read "2026-10-10", the day the table was created; several rows hold later facts.
Newer than the "Fork build" row: DebugServer 0.5.0 (fork `795c93dac`, 2026-11-17, `card_reseat` / `card_status`; section below).

| Item | State |
|---|---|
| Fork build | `pcsx2-fork/build-x64/pcsx2-qt/PCSX2.app`: x86_64, runs under Rosetta 2, not installed. DebugServer **0.4.0** (fork commit `42054772b`, 2026-11-17: canonical block shapes, checkpoints keep the pad hold; 0.3.0 `dd58aad0c` added `step_ticks`; 0.2.2 was `5a3048e8e`). Acceptance results on it: 70/70 v1 smoke, 82/82 BIOS, 21/21 MCP, 38/38 game (`--probes 1200`). The app's version string still reads `v2.9.114-11-gc105df140` (it is fixed when the build is configured), so identify a build by `hello.server_version`. |
| Metal | The Xcode Metal Toolchain was installed on 2026-10-09 (the user's decision) and the fork rebuilt with its Metal renderer (fork `36f3e3a50`; `EXTERMINATION_BUILD.md` section 6). Captures still use the software renderer (13): only it keeps rendered pixels in GS memory. |
| Code signing | Signed with the stable local identity "Extermination PCSX2 Fork Local" (the user's login keychain) since 2026-10-10: CMake option `EXTERMINATION_SIGN_APP` (ON) runs `extermination/scripts/sign_app.sh` after macdeployqt (fork faeded218). The designated requirement (identifier `net.pcsx2.pcsx2` + certificate leaf `cd3b7275...`) is the same across rebuilds, so one `~/Documents` grant survives them. Never re-sign while an emulator from the bundle runs (take the run lock). Recipe to recreate it: `EXTERMINATION_BUILD.md` section 5. |
| MCP bridge | `pcsx2-fork/extermination/mcp-server/pcsx2_agent_mcp.py` (58 tools as of DebugServer 0.5.0, counted on 2026-12-05 from the fork's generated `extermination/docs/MCP_TOOLS.md`; it had 55 on 2026-10-09, and the fork's `EXTERMINATION.md` (57) and `extermination/README.md` (56) carry older counts), registered in Claude Code as `pcsx2-agent` (local scope, the user's decision of 2026-10-09). The legacy Node bridge in `../PCSX2-MCP` is no longer the registered server. |
| Legacy emulator | **Retired on 2026-10-10** (the user's decision of 2026-10-09): `build/startup-reference/PCSX2.app` (v2.6.3; removed 2026-10-10) and the 12 user slot files are in the macOS Trash (`~/.Trash/PCSX2-2.6.3-startup-reference-20261010.app`, `SCUS-97112-slotNN-v2.6.3-20261010.p2s`). The legacy paths (`--emulator legacy`, `EXTERMINATION_PCSX2=legacy`, `c7cap_capture.py lane3 --from boot`, the legacy `ps2.py` options) no longer work. The v2.6.3 captured data stays on disk ("Retiring the 2.6.3 app" below). The duplicate `/Applications/PCSX2.app` went to the Trash on 2026-10-09. |
| Save states | The fork writes version `0x9A59` and refuses v2.6.x states (`0x9A55`) with an explicit error. The user's slots (in the Trash since 2026-10-10) and the `build/s87/...` snapshots loaded only in the retired legacy app. The fork-saved replacements are in `build/startup-reference/fork-states/`, in two generations: `base` (the first regeneration) and `phase` (the default since 2026-10-10: the same game points, `rand()` state and player clock included, with the frame index and field of the v2.6.3 session's first loop top after loading the slot; "Correction" below). Every v2.6.3 fact the tools need (slot phases, save PCs, compared spans, beat lead-ins) is cached in `build/fork_refs/legacy_refs.json`, so no tool needs the slot files any more. |
| Compat with the game | Receipts are in the ignored `build/pcsx2-fork/acceptance/reports/`. The fork cold-boots the game, passes the intro and title, and replays the demo_hill route (4,678 ticks). Against the legacy run, per-tick game state matched once one load segment was aligned (273 against 268 ticks), except 5 rows of the loader busy byte. |
| GS fields against v2.6.3 | **Explained** in [PCSX2_FORK_GS_DIFF.md](PCSX2_FORK_GS_DIFF.md). Most compat-stage frames differed because the game's frame index and field phase differed after the longer load, not because of the renderer. With the phase matched, a fork run reproduces 1,152 of 1,173 v2.6.3 reference captures bit for bit. The fork's software renderer equals v2.6.3's on 906 conformance tests and 112 dumped game fields. The one exception is the half-pixel culling change of upstream `4fa2b8e45`: lines or points starting within half a pixel outside the scissor, 8 captures here. Pair captures by tick and field, and decode each run's own drawing buffer (section 8 there). |
| Fixes of 2026-10-09 | **Presentation off** (fork 0.2.2): builds before it never submitted GPU work while presentation was off, leaked about 1 MB per vsync and aborted the GS thread after long free runs or movies; 0.2.2 submits every 4 vsyncs and the footprint stays flat (765 MB over 36,000 vsyncs). **Shutdown** (0.2.2): about 0.5 s, also after thousands of stops and on lease expiry (before: over 20 s after a long closed loop, then killed). **`-elf` boots** (fork `1e22fdc0c`): the launcher passes real paths, so an `-elf` override from the `$TMPDIR` scratch (under the `/var` symlink) loads and runs. **`ForkSession` steps** (decomp `184f6f1`): `step(n)` advances exactly n frames with `align` False or True (below). |
| arm64 | No native build. Upstream has no arm64 recompilers, and the fork's probes and memwatches live in the x86 recompilers. Rosetta 2 is available through macOS 27. See `EXTERMINATION.md` section 14. |

## One-request ticks: `step_ticks` (fork DebugServer 0.3.0, 2026-11-16)

Behaviour only; the full contract is the fork's `extermination/docs/API.md`,
section "step_ticks" (and `EXTERMINATION.md` section 9).

- **What it is.** One v2 request on the caller's own DebugServer connection
  that does a whole closed-loop tick: `{"cmd":"step_ticks", "ticks":1,
  "pad":{"buttons":B,"lx":..,"ly":..,"rx":..,"ry":..,"port":0},
  "reads":[[addr,len],[addr,len,"iop"]], "read_format":"base64",
  "hash":["ee_ram"]}`. Python: `Client.step_ticks(...)` in the fork's
  `pcsx2dbg` (reads decoded into `reply["data"]`); MCP: `pcsx2_step_ticks`.
- **Refuses** (`ok:false`, nothing runs) unless the VM is paused with no run
  active, and refuses a `pad` while an input timeline or replay owns the pad.
- **Pad:** absent = keep the current hold; an object sets the same hold as v1
  `pad_set` (libpad mask, 1 = pressed; sticks 0x7F neutral); `{clear:true}` =
  `pad_set {clear:true}`. It reaches the controller at the first vsync start
  inside the step, exactly where a `pad_set` sent while paused lands.
- **Runs** `ticks` N (default 1) with `run {until:{ticks:N}}`'s stop semantics
  (or any `until`), `timeout_s`, `halt_on_timeout`.
- **Returns** `run`'s reply (`stop` {reason, pc, vsync, tick, ee_cycle,
  iop_cycle, exact}, `ticks_run`, `vsyncs_run`), `paused: true`, `pad`
  {holding, buttons.., `now`: what the controller holds at the stop, the
  confirmation that the pad applied}, `reads` (one hex/base64 string per span,
  1 MiB in all, taken at the stop like `mem_read`) and, with `hash`,
  `hashes` + `root_hash` as `hash_regions` gives them.
- **Proof** (fork `test_step.py`, from fork state `slot04_first_control`):
  600 ticks of a pad script, 3 runs idle + 3 under 10 `yes` processes (host
  load average up to 38) + `pad_set`-on-a-new-connection + `run` idle and under
  load: all 8 runs identical in every per-tick stop, ee_cycle, iop_cycle and
  region hash. So a pad sent with `pad_set` **while the VM is confirmed paused**
  was already exact; `step_ticks` makes "paused" a checked precondition and
  removes the second connection. The GUIDED-19 replay differences
  (PIPELINE_PERF.md section 8) were therefore not caused by a correctly-paused
  `pad_set` landing a vsync late.
- **Speed** in gameplay under that host load: 83.4 ticks/s with the pad and
  three reads in one request, against 74.9 for `pad_set` + PINE counter read +
  `run` + PINE counter read + two PINE reads; a bare `run {ticks:1}` made 84.4.
  Emulation (about 12 ms per tick there) dominates; the client overhead per
  tick fell from about 1.5 ms to about 0.14 ms.

## Memory-card re-seat: `card_reseat` / `card_status` (fork DebugServer 0.5.0, `795c93dac`, 2026-11-17)

DebugServer 0.5.0 (fork 795c93dac): `card_reseat` / `card_status`. Upstream
re-reads a card on a state load only when its checksum (8 bytes at file offset
0x210, FF on every unwritten card) differs, and upstream states drop the card's
terminator, so after the first session of a chain the game's card check answers
'same card' with the format cached from `slot01_title`'s fresh card
(FULL_RUN_PLAN 70). Loading `slot01_title` itself ejects the card, which is why
t1 saved. `card_reseat {port 0, frames 60}` pulls and reinserts the slot-1 card
at an exact vsync; the game then reads a changed, formatted card and saves
(proven from s69_a: BASCUS-97112-DS00-00 written, replay exact). The input log
marks it (record byte 16 bit 0, port 17, slot 18, frames u16 at 20; byte 19 =
cards out). Fork states saved by 0.5.0 (AgentDebugExact v3) carry each card's
terminator and eject countdown; states from older builds load unchanged.
Format -2 is not root-caused; it is not needed after a re-seat.

In the decomp's tools: `record_original_play.card_events(take)` reads the marks
and `schedule_card_events(c, take, server_version)` re-schedules each one
(`card_reseat {at_vsync}`) after the start-machine check and before `run`; the
guided run's replay, its events replay and `show` call it, and a marked take
needs a 0.5.0 server. `scouts.g90_reseat` is the live re-seat on the ending's
card screen (FULL_RUN_PLAN 71).

## Restore-then-run equals the straight run (fork DebugServer 0.4.0, `42054772b`, 2026-11-17)

Behaviour only; the contract is the fork's `extermination/docs/API.md` (after
the checkpoint table) and `DETERMINISM.md` ("Canonical block shapes").

- **The GUIDED-23 finding was the emulator, not the driver.** On 0.3.0 every
  state load, `checkpoint_save`/`checkpoint_restore` and `jit_reset` dropped
  the compiled code, and the recompiled blocks then came out with different
  extents, which shifts emulated cycles (ee_cycle 1 off within 5 ticks of a
  checkpoint) and later whole game events. That is why a searched shot (tick
  686, hit) fired at tick 688 and missed in the straight take.
- **0.4.0 makes block extents independent of the cache's history**
  (`hello.emulator.canonical_blocks: true`). Proven by the fork's
  `test_restore.py`: from one state, a script run straight and the same script
  with checkpoint / state-file / `jit_reset` detours at three ticks (a pad held
  across one, changing at another; also under 10 `yes` processes; also from
  the `g46_area17_ramp` end state under Metal, and with MTVU on) agree in every
  later tick's stop, ee_cycle, iop_cycle and region hashes. Conditions: the
  same pad per tick, the same armed stop probes (the tick PC), the same
  renderer and MTVU setting.
- **`checkpoint_restore` now restores the v1 pad hold** in force at the save
  (reply `pad_hold`). On 0.3.0 the last pad sent before the restore (a
  candidate's) stayed held and applied at the next vsync unless the client
  re-sent the pad. `state_load` does not touch the hold (unchanged).
- **0.4.0 times differently from 0.3.0 from the first block.** Takes and
  input logs recorded on 0.3.0 or earlier replay exactly only in an instance
  launched with `upstream_blocks=True` (fork `LaunchConfig`; environment
  `PCSX2_AGENTDBG_UPSTREAM_BLOCKS=1`). Their states load and continue
  normally on 0.4.0 timing. A take recorded on 0.4.0 replays on 0.4.0.
- **What the decomp driver needs** (for a separate, firewalled lane):
  1. nothing to make search equal take: restoring before every candidate
     (DRIVER-FIX f2a46a3) is still right and now exact;
  2. re-verifying a take kept before 0.4.0 (`record_guided_run.py replay`)
     must launch with `upstream_blocks=True`, or it reports DIFFERS; decide by
     the take's recorded `server_version` (or its date) and record which mode
     a verification used;
  3. searches run on 0.3.0 found their decisions under the shifted timing;
     re-search the decisions of a stretch not yet kept on 0.4.0 rather than
     reusing 0.3.0 tick numbers;
  4. a client that rewinds its own pad bookkeeping with a checkpoint can rely
     on the restored hold; sending the pad again with the first step after a
     restore is still harmless;
  5. `state_load` does not restore the session's tick counter unless given
     `tick` (unchanged); `checkpoint_restore` does.

- **How our tools pick the block mode** (lane DRIVER-BLOCKS, 2026-11-17).
  Every launch states the mode; nothing relies on the server default.
  - `ForkSession` (tools/pcsx2_session.py) takes `upstream_blocks`; left
    unset it is upstream (every existing state, `fork_refs` replay and
    route/state tool), unless `EXTERMINATION_BLOCKS=canonical`. The video
    compare launcher (`tools/video_compare/ps2_fork.py`) follows the same
    variable.
  - A guided take (`record_guided_run.py`) records `blocks` (`canonical` for
    every new take, scout and probe) and `server_version` in `start.json` and
    in the `verify.json` of its replay. Replay, backfill, the events replay
    and `show` read the take's `blocks`; a take without the field (g01..g46)
    is upstream. A new take that starts from an upstream take's `end.p2s`
    records canonical and replays canonical (states load and continue on
    either timing; the replay still checks the start machine).
    `scout --blocks upstream` exists only to reproduce a pre-0.4.0 take.
    The session refuses to run if `hello.emulator.canonical_blocks` does not
    match the mode asked for.
  - `record_original_play.py` does the same: replays use the take's
    `start.json` `blocks` (the user's takes: upstream), a new play records
    canonical.
  - The tools never use `state_load` (states come in through the launch's
    `statefile`); the searches use `checkpoint_save` / `checkpoint_restore`,
    which restore the tick counter themselves, so no `tick` argument is
    needed anywhere.
  - Proof (2026-11-17, canonical server 0.4.0): upstream replays EXACT for
    g01, g20, g43, g45, g46 and the user's `test1`; a canonical probe of 25
    s from g46's `end.p2s` replays EXACT canonical; a 200-tick pad script run
    straight and with a checkpoint at tick 50, a 30-tick detour and a restore
    has equal positions and `ee_cycle` at every tick.

## The tools run on the fork by default (2026-10-09)

The user decided on 2026-10-09 to retire PCSX2 v2.6.3 and migrate everything.
Every decomp tool that drives the original uses the fork. Until the app went
to the Trash (2026-10-10) the legacy path was available behind an explicit
switch; these switches **no longer work**:

- the command-line option `--emulator legacy` (route_capture, route_census,
  sfx_request_probe, c7cap_capture, c7cap_partb, load_wait_probe,
  gs_conformance, pcsx2_session, video_compare/ps2.py);
- or the environment variable `EXTERMINATION_PCSX2=legacy` (it also covers
  `ee_float/harness.py` and `repack/proof.py`).

```sh
# macOS (arm64 host; the fork runs x86_64 under Rosetta), decomp .venv
# from the decomp repository's root
.venv/bin/python tools/pcsx2_session.py 04 --frames 30 --snapshot build/<task>/walk   # fork, phase/04
.venv/bin/python tools/route_capture.py run --beats 00                                # fork, phase-locked
```

How the fork path works:

- **Sessions.** `pcsx2_session.ForkSession` launches through the fork's
  `pcsx2dbg` launcher: hidden, scratch outside `~/Documents`, software
  renderer, no frame limiter. It takes the run lock itself (it waits) and
  leaves nothing running. `pcsx2_session.open_original(state, backend)` makes
  either session.
- **One session class for every tool.** `route_capture.RouteSession` derives
  from `ForkSession` and picks the emulator when an instance is made
  (`route_capture.FORK`). The tools' own subclasses (census, c7cap, load-wait,
  sfx, gs_conformance) therefore run on the fork unchanged.
- **Their v1 stepping loops.** Those tools step with `resume` and then poll
  `status` until the VM pauses at the loop top or at one of their v1
  breakpoints. On the fork, `self.debug` is `pcsx2_session.ForkV1Debug`:
  - `resume` becomes an async `run {until: {ticks: 1}}`, which also stops at
    their v1 breakpoints, stop probes and memchecks;
  - `status` is answered from the fork's `state`;
  - `pause` becomes `halt`;
  - a tick stop that executed nothing (after a load at the loop top) is run
    again.
- **States.** States resolve through
  `build/startup-reference/fork-states/manifest.json`
  (`fork_state(name, generation)`).
- **Outputs.** Fork outputs never mix with the v2.6.3 captures.
  - The phase generation (the default) mirrors each v2.6.3 path under
    `build/fork_refs/`: `build/s87/route_a01/...` becomes
    `build/fork_refs/s87/route_a01/...`, and so on. Each set gets a
    `manifest.json`.
  - `--generation base` keeps the first regeneration's layout,
    `fork-states/beats/...`.
- **VU1 thread.** Capture tools run the fork with VU1 on the EE thread
  (`--fork-mtvu off`, the default). With VU1 on its own thread (the capture
  ini's `vuThread = true`), two runs of route beat 00 with identical EE state,
  rows and displayed field differed in GS memory at the end snapshot (221,348
  bytes, in the letterbox rows of one buffer and two other areas). With it off,
  the two runs' GS freezes were identical, and EE state and rows were the
  same as with it on. That holds at loop tops. A GS freeze taken at the
  vsync wait (0x1AAFF0) can still depend on host timing with VU1 off: in
  the first of three identical message-frame runs (2026-10-10) the drawing
  buffer at the wait lacked the frame's last text line (442 pixels), in the
  other two it was complete. Take pixel references at loop tops. `video_compare/ps2_fork.py` keeps its own
  `--fork-mtvu` (default: the ini's value).

### Inventory: what used v2.6.3, and where it stands

The tools and probes that launch the v2.6.3 app or read its slots and states
(found by searching for the app path, `portable-data/sstates`, slot numbers,
`-statefile`, `OriginalSession` and port 21512):

| Tool | What it used on v2.6.3 | Sets it writes (legacy path) | Fork status (2026-10-09) |
|---|---|---|---|
| `tools/pcsx2_session.py` | `OriginalSession`: the app with `-statefile` on a user slot or a beat snapshot | the caller's | command line defaults to the fork (`--generation auto`: phase, else base); library: `ForkSession`, `ForkV1Debug`, `open_original`, `fork_state(..., generation)`, `read_phase` |
| `tools/route_capture.py` | `RouteSession` from slot 04 and each beat's snapshot | `build/s87/route` (00..15); `route_a00` .. `route_a22b`, `route_a13*`, `route_a15*`, `route_a19*`, `route_a03` (23 groups); `s87/c7cap/<item>/` (c7); `aimfire/capture`; `c10/{exit,damage,branch,options}` | fork by default, phase-locked (lead-in and tail replayed); `fi`/`fld`/`vs` in every row; `build/fork_refs/<path>`; a manifest per set; states hard-linked into `fork-states/phase/beats/`; `legacy-refs` caches the v2.6.3 facts |
| `tools/route_census.py` | `CensusSession`: thousands of one-shot v1 breakpoints, from slot 01 and beat snapshots | `build/s87/census` | fork by default through `ForkV1Debug`; beats with the recorded lead-in; outputs to `build/fork_refs/s87/census`; smoke-tested on beat 00 (same 518 functions as v2.6.3) |
| `tools/sfx_request_probe.py` | census sessions with persistent breakpoints | `build/sfx_probe` | fork by default; `build/fork_refs/sfx_probe` (planned output, not a retained receipt); not run yet |
| `tools/c7cap_capture.py` | `C7Session`; `ColdSession` (cold boot); slot loads through PINE slots >= 40 | `s87/c7cap/{stream,lane3,rng}` | fork by default; stretches re-drive the fork chain; `build/fork_refs/s87/c7cap`; **`lane3 --from boot` stays v2.6.3-only**; not run yet |
| `tools/c7cap_partb.py` | fb, h7 and fb2 sessions (fb2 needed the ini switched to Renderer 13 by hand) | `s87/c7cap/{fb,h7,fb2}` | fork by default (always software renderer, no ini switch); points from the fork chain; GS register page found at the fork state's offset (1,290 bytes after the tag against 1,246); `build/fork_refs/s87/c7cap`; not run yet |
| `tools/load_wait_probe.py` | `ProbeSession` (breakpoints) from beats 01 and 03 | `build/s87/loadwait` | fork by default, with the recorded lead-in; `build/fork_refs/s87/loadwait`; beat 01 breakpoints mode run (same loader events as v2.6.3) |
| `tools/gs_conformance.py` | slot 04 session, GS kick through `set_pc` (Renderer 13 by hand) | `build/b16/gscap` | fork by default from fork slot 04 (always software); `build/fork_refs/b16/gscap` (planned output, not a retained receipt); not run yet |
| `tools/ee_float/harness.py` (`battery.py`, `blockcheck.py`, `vusig.py`) | `OriginalSession` on slot 04, v1 `step` | `build/startup-reference/ee_float` | `open_original("04")`: fork by default; the recorded vectors were replayed on the fork 2026-12-07 (port `tools/ee_float_fork_replay.py`, 33,800 records identical in every written lane; port `docs/EE_FLOAT_MODEL.md` §1) |
| `tools/video_compare/ps2.py` (+ `ps2_fork.py`) | slot 01 and Media Capture | `build/video_compare/<rec>/ps2` | fork by default (`ps2_fork.py`, a cold boot); every row records the frame index and field, and each captured row the XYOFFSET_1 its field was drawn with (`frame.drawn`: OFY, half line, slot; docs/VIDEO_COMPARE.md "The field phase"); `--fork-title-delay N` (default 0) or `auto` (scans delays until the New Game movie is entered on the port's frame index; `title_delay_scan.json`); run on 2026-10-09 (demo_level), the field-phase test on 2026-10-16 |
| `tools/repack/proof.py` | a private copy of the app, cold boot of a rebuilt image | `build/repack/...` | fork by default (`ForkColdDisc`: no `-elf`, memory cards off); unit tests pass (15); not run live yet |
| `tools/fork_states.py` | reads slots 01..15 and `build/s87/route` offline (match targets) | `fork-states/` | fork only; the slots' phases are cached in `build/fork_refs/legacy_refs.json` |
| `tools/parse_pcsx2_state.py`, `export_gltf.py`, `export_native.py`, `clut_pair.py`, `verify_all.py` (glTF stage) | offline parsing; their examples and the glTF stage read `~/Library/Application Support/PCSX2/sstates` (another install, not the 2.6.3 app) | none | unaffected |
| `build/startup-reference/*.py` (18 disposable probes; 11 launch the app: `collision_run_poll`, `first_control_poll`, `first_control_trace`, `interrupted_run_poll`, `elevator_probe`, `elevator_refusal_probe`, `panel_probe`, `panel_root_probe`, `roger_encounter_probe`, `status_hub_probe`, `debug_probe`) | user slots 03, 04, 06, 07, 08, 11, 12, 13, 14, 15 | `panel/`, `status-hub/`, `elevator/`, `roger-encounter/`, the `*_poll.json` files, `playable_ee.bin`, `opening_ee.bin`, `*_samples.jsonl` | not ported (ignored, disposable). `fork_states.py status` and `roger` replace 08/12/14/15; the rest is re-recorded from route groups (plan below) |
| ignored ad-hoc scripts: `build/s87/frame_trace*/` (13), `build/s87/audio/tools/` (3), `build/startup-reference/cutscene_skip/skip_capture.py` (historical script/receipt not retained), `build/s87/ee_float/harness.py` (old copy) | `OriginalSession` / `RouteSession` | `s87/frame_trace*`, `s87/audio`, `startup-reference/cutscene_skip` | not ported. Those built on `RouteSession` follow `route_capture.FORK` once they call `use_fork()` |

Port tests that read these sets (counted with `git grep` in the port, docs
excluded): `build/s87/route/` 38 files, `s87/census` 39, `s87/c7cap` 11,
`aimfire/capture` 5, `c10/exit` 5, `c10/damage` 5, `c10/branch` 2,
`c10/options` 3, `s87/loadwait` 2, `s87/audio` 4, `frame_trace` 12,
`startup-reference/panel` 14, `status-hub` 11, `playable_ee.bin` 72,
`opening_ee.bin` 43, the level groups `route_a00` .. `route_a22` 1 to 16
each, and 5 tests that read user slots 01, 02, 04 and 14 offline. Since the
port switch (port 0faaee4, d11045a, 750b40f, 8b68485) they read the fork's
recordings by default (`EM_REFERENCE=fork`, `tools/reference_root.py`);
`EM_REFERENCE=v263` still reads these v2.6.3 files, and sets with no fork
recording stay on them by name (`refs.v263(path, reason)`). Nothing here moves
or deletes them.

## Fork states: the tools' save states regenerated in the fork

`tools/fork_states.py` rebuilt, from a **cold boot in the fork**, the v2.6.3
states the tools use (2026-10-09, decomp `640fac0`, fork build
`v2.9.114-11-gc105df140`). Each
state sits at the same **game point** as the old one. Points are matched by
game state, never by the main-loop counter, which differs between the builds:
the task slots, fade and letterbox blocks, scratchpad selectors, the player
actor, camera, UI, area/sub/entry, story, power, inventory and charge bytes,
and the AREA11 owner nodes (battery, panel, elevator, Roger). That is about
1,750 bytes, with the player's clock left out.

Everything is in the git-ignored `build/startup-reference/fork-states/`:

| Path | What |
|---|---|
| `manifest.json` | old name -> new file; how it was reached; the fork rev, hash and repo HEAD (its `fork_repo` field is a path relative to the decomp root since 2026-12-05); counter; SHA-256; the game-state fingerprint (new, old, differences); the byte score against the old state |
| `<key>/` | `state.p2s` (0x9A59, saved with the fork's exact `state_save`), `eeMemory.bin`, `scratchpad.bin`, `gs.bin`, `original.png` (the displayed field, software renderer), `snapshot.json`, `fork_state.json` |
| `beats/s87/route/<beat>/` | route_capture beats 00..15 run in fork mode, laid out like `build/s87/route/` (`trace.json` and the snapshot files) |
| `compare.json`, `verify.json` | each fork route trace compared row by row with its v2.6.3 trace; the load check of every state |
| `logs/` | per-session logs |

| Key (aliases) | Old state | How it was reached | Match |
|---|---|---|---|
| `slot01_title` (`01`) | user slot 01 (counter 1306) | cold boot, fixed RTC, no input, to the first loop top equal to slot 01 (the title fading in) | exact, counter 1313 |
| `slot02_opening` (`02`) | slot 02 (2939) | from `slot01_title`: route_census's title inputs, NEW GAME, the movie, the opening without input; the best tick | exact, tick 843 after the title, counter 2156 |
| `slot03_fade_in` (`03`) | slot 03 (3963) | same run; the fade-in after the opening | exact, counter 3180 |
| `slot04_first_control` (`04`) | slot 04 (4083) | same run; first control, 120 ticks after slot 03 as in the old pair | exact, counter 3300 |
| `route/00_panel_no_battery` .. `route/15_level_exit` (`00_panel_no_battery`, ...) | `build/s87/route/<beat>/state.p2s` | `route_capture.py --emulator fork`, closed loop as the legacy chain, from `04` and then each previous fork snapshot | see below |
| `slot08_battery_prompt` (`08`) | slot 08 (8003) | from `route/02_elevator_refusal`: route_capture's `use_panel` with the battery; the BATTERY use prompt once its UI bytes equal slot 08's, +10 ticks | UI equal; 49 bytes differ (below) |
| `slot12_status_root` (`12`) | slot 12 (8043) | Circle, Circle, as `panel_root_probe.py` did | UI equal; same 49 bytes |
| `slot14_status_hub` (`14`) | slot 14 (8059) | Circle, as `status_hub_probe.py` did | UI equal; same 49 bytes |
| `slot15_roger_encounter` (`15`) | slot 15 (4029) | from `slot03_fade_in`: `roger_encounter_probe.py`'s teleport to (340, 290, 190), 50 ticks after the bank-96 clip starts | exact, counter 3246 |

"Exact" means every compared byte is equal. Outside the compared spans, slots
02 to 04 still differ in about 460,000 bytes of EE RAM. Those bytes are
counters, render and DMA packet buffers (`0x28F708`, `0x2A3802`), scratchpad
work areas, stacks near `0x241000`, and about 2,900 bytes at
`0x7A1D10..0x7A2600` at the start of the actor arena. Those last bytes are not
identified. Slot 01 differs in 1,021 bytes.

The slot 08/12/14 chain differs from the old one in the same 49 bytes:

- the battery pickup's owner node: the route picks the battery up in beat 01,
  while the old slots come from a hand-played run;
- fade byte +6 (`0x20` against `0x04`);
- the low bits of the player's height and of the camera;
- the player actor's blend area (`+0x244..+0x26B`).

The status UI bytes, area, position, power, charge and item counts are equal.

### Route beats in the fork against v2.6.3

`tools/fork_states.py compare` checks traced fields row by row: position,
yaw, action, clip, selectors, UI, request, power, charge, battery item, area,
fade and story.

| Beats | Result |
|---|---|
| 00, 01, 02, 03, 04, 08, 09, 11, 12 | identical in every traced field on every frame, and the same frame count |
| 05 | same 676 frames. Yaw first differs at frame 7, by 2e-5. The stick inputs then differ slightly (closed loop), and the end position differs in the last bits |
| 06 | 182 frames against 205. The legacy capture needed a retry with 23 extra idle frames before its snapshot resumed, and the fork's first capture resumed. Row 0 differs by 5e-4 in x (05's end) |
| 07 | same 557 frames; positions differ in the 4th decimal (06's end) |
| 10 | same 3,568 frames; one clip number differs from frame 3,381 (357 against 358) |
| 13 | 802 frames against 809. Position first differs at frame 133, by 0.1; the closed loop then takes a slightly different path |
| 14 | same 1,818 frames; positions differ by 2e-5 |
| 15 | 884 frames against 801. The beat waits for the fan's slow window, and the fork's run reached it one fan cycle later: the departure triggers at frame 420 against 345 |

**Why the starts differ.** A legacy session loads its state, runs free until
PINE answers, then pauses. Each v2.6.3 beat therefore started 1 to 12 frames
after its source snapshot: for example, counter 11,524 to 11,525, but 7,944 to
7,956 for beat 10. `ForkSession` starts paused on the saved loop top, so every
fork beat starts exactly at its source (0 frames lost). Beats 05 and 15 begin
on a different phase of the game's clocks, and that is consistent with the
small divergences above.

The receipts do not show whether the 2e-5 yaw step in beat 05 comes from that
offset alone or also from emulation differences between 2.6.3 and 2.9.114.
Re-running beat 05 from the legacy snapshot with a frame-exact legacy start
would settle it.

Re-running a beat from a fork snapshot (`fork_states.py rerun <beat>`) gives
the same trace as the fork chain: see "Verification" below.

### Verification (2026-10-09)

- **`fork_states.py verify`, 24 of 24.** Every manifest state loads in the
  fork, and the live machine at the load equals the file (the compared spans
  and the counter). Two steps then advance the counter by one each. The
  fingerprint matches the old capture's row for every state except 08, 12 and
  14, which differ in fade byte +6 only (`0x20` against `0x04`; see above).
  The receipt is `fork-states/verify.json`.
- **`fork_states.py rerun 05_boxes`.** Beat 05 was re-run from the regenerated
  `route/04_elevator_ride` snapshot, written to the ignored
  `build/pcsx2-fork/rerun/05_boxes/`. Its 677 rows are identical to the fork
  chain's trace, so fork replays are exact. Against the v2.6.3 capture, yaw
  first differs at frame 7 (0.11527 against 0.11529). The yaw differs on 99
  rows, and the position from frame 28 on 432 rows. The end state is equal to
  5e-5.

### Using the fork states

```sh
# macOS (arm64 host; the fork runs x86_64 under Rosetta), decomp .venv
# from the decomp repository's root
# step the original from fork slot 04 (first control) and snapshot it
.venv/bin/python tools/pcsx2_session.py 04 --frames 30 --snapshot build/<task>/walk
# run route beats in the fork, phase-locked (sources resolve through the
# manifest; output goes to build/fork_refs/s87/route/..., never to build/s87/...)
.venv/bin/python tools/route_capture.py run --beats 07
# the first regeneration's layout instead (fork-states/beats/...)
.venv/bin/python tools/route_capture.py run --beats 07 --generation base
```

From Python: `ForkSession(fork_state("04"))` (or `fork_state("14_roger_encounter")`,
or the old path) with the `OriginalSession` API (`step`, `pad`, `read`,
`write`, `snapshot`). Notes:

- It launches through the fork's `pcsx2dbg` launcher: hidden, on a fresh
  scratch folder under `$TMPDIR/pcsx2-fork-session`, software renderer, no
  frame limiter.
- It takes the run lock itself, waiting for other runs, and never starts while
  another PCSX2 process exists.
- A state load starts paused (`[UI] StartPaused`), and one frame step is one
  `run {until: {ticks: 1}}` at the loop top. That is about 80 frames a second
  with route_capture's per-frame sample, against about 8 on the legacy app.
- **Stepping.** `align=True` (the default) makes one `run {ticks: 1}` to the
  loop top after the load; a state saved at the loop top stays where it is.
  `align=False` stays exactly on the loaded state. Either way `step(n)`
  advances exactly n frames: a state saved at the loop top loads with the PC
  on the tick PC, and the fork counts that tick without executing, so a tick
  stop that executed no EE cycle is run again once (two in a row raise an
  error). Before decomp `184f6f1`, `align=False` lost the first step
  (counter 3300 -> 3300 from state 04). Test:
  `tools/test_pcsx2_session_fork.py` (4 unit checks; `--live` adds 4 checks
  on state 04).
- `snapshot()` saves with `state_save` (exact) and takes `original.png` from
  `gs_field`.
- `ForkSession(None)` cold-boots the disc with a fixed RTC and passes no
  `-elf` (none is needed). An `-elf` override used to leave the EE in the
  kernel: `$TMPDIR` lies under the symlink `/var`, and the emulator accepts
  the override only when `-elf` names the real path. The fork's launcher
  passes real paths since fork commit `1e22fdc0c`; checked on 2026-10-09: a
  cold boot with `-elf` from the default scratch loaded the ELF and reached
  tick 120. See [PCSX2_FORK_GS_DIFF.md](PCSX2_FORK_GS_DIFF.md) section 9.
- The scratch folder, ISO clone and lock are removed on close.

### Phase-locked states and captures (2026-10-09)

> **Superseded in part on 2026-10-10.** This section's phase target was the
> slot's stored frame index and field, but every user slot was saved inside an
> iteration (at the vsync wait), so the right target is the loop-top phase
> that a v2.6.3 session from the slot started on: the stored one flipped.
> The skip-at-40 states below ran one game update ahead and have been
> replaced; the phase states now come from the d = 0, no-skip boot (the same
> machine state as the base boot). The lead-in, tail, per-row phase report
> and cache below still hold. See "Correction (2026-10-10)".

**Why.** A capture shows the same picture as its v2.6.3 reference only when
both draw the same game tick with the same phase
([PCSX2_FORK_GS_DIFF.md](PCSX2_FORK_GS_DIFF.md) section 8):

- the frame index D_00810E80 picks the drawing buffer. In every capture so
  far, of both builds, it equals the parity of the main-loop counter;
- the field D_00810E88 picks the half-line draw offset. In every capture
  so far it equals the parity of the game's vsync counter 0x00810E90.

On 2026-10-09 the base generation looked off-phase: its boot gave slots 02,
03 and 04 frame index 0 and field 1, against the stored 1 and 0 of the
v2.6.3 slots. That comparison was wrong (the stored values are
mid-iteration); the base states have the v2.6.3 loop-top phase.

**The lever** (`fork_states.py boot --phase-lock`). From `slot01_title`
every input lands on a fixed tick, so a boot is repeatable. The scan, with
receipts in `build/fork_refs/logs/phase_lock_scan_delays.json` and
`phase_lock_boot_skip*.log`, found the following:

- **Holding the title driver back d ticks** moves the New Game commit by d,
  but the AREA11 load absorbs most of it:

  | d | Points at | Frame index, field |
  |---|---|---|
  | 0 | counter 2156 | 0, 1 |
  | 1 | counter 2158 | 0, 1 |
  | 2 | counter 2158 | 0, 1 |
  | 3 | counter 2159 | 1, 1 |

  The field at the opening points stayed 1 in every case.
- **Skipping the New Game movie with START** at a fixed emulated vsync after
  a stop probe on the movie driver func_00203350 decides the field.
  - A skip 0, 1 or 2 vsyncs after the driver starts changes nothing: the
    commit stays at game vsync 11,443.
  - A skip **40 vsyncs** after it gives slots 02, 03 and 04 frame index 1
    and field 0, as in v2.6.3. The points are at counters 2155, 3179 and
    3299, and each matches its v2.6.3 slot in every compared byte (score 0).

  These were the first `phase/slot02_opening`, `phase/slot03_fade_in` and
  `phase/slot04_first_control` (`press_delay` 0, `skip_at` 40; the scan
  pass and the save pass landed on the same counters). They were replaced
  on 2026-10-10.

**Captures** (`route_capture.py --generation phase`, the default):

- **Lead-in and tail.** Each beat first runs its v2.6.3 capture's lead-in:
  the frames the legacy session ran between the load and row 0, which is
  the trace's first counter minus the source state's counter. The pad stays
  as the session left it. The v2.6.3 retry tail is replayed too. When an
  earlier beat already left the v2.6.3 timeline and the source lands on the
  other parity, one more frame restores the phase
  (`phase_correction_frames`).
- **Phase per row.** Every row records `fi` (D_00810E80), `fld`
  (D_00810E88) and `vs` (the game's vsync counter).
- **Report.** `trace.json` "phase" compares each row with the v2.6.3 row
  of the same index:
  - the v2.6.3 frame index is its counter's parity;
  - its field follows from the pairing measured at its source and end
    snapshots, and is left unknown when the two disagree.
- **Where things go.** Beat folders go to `build/fork_refs/<v2.6.3 path>/`,
  each set's `manifest.json` lists every beat (source, lead-in, tail,
  counters, phase report, state hash, fork build), and each beat's
  `state.p2s` is hard-linked into `fork-states/phase/beats/<path>/` and
  registered in the fork-states manifest as `phase/route/<beat>`.
- **Cache.** `route_capture.py legacy-refs` caches every v2.6.3 fact the
  lock needs in `build/fork_refs/legacy_refs.json`: lead-ins, tails, row
  counters, phases at the sources and ends, and the 12 user slots' phases.
  The lock therefore keeps working after the slots and the app are retired
  (filled on 2026-10-09: 225 beats, 12 slots).

**Proof on beat 00** (receipt `build/fork_refs/phase_proof/00_panel_no_battery/proof.json`;
the four run folders were deleted on 2026-10-10 as one-update-early outputs).
Beat 00 was run from the old `phase/04` with its lead-in of 11 frames, four
times. Repeatability and the VU1-thread finding stand; "identical in every
traced field" covered 13 player fields only and missed the one-update lead:

| Check | Result |
|---|---|
| Repeatability | Runs 1 and 2 (VU1 thread on) and runs 3 and 4 (off): all 261 rows identical in every field. The end EE memory and the displayed field are identical in all four runs. |
| Frame index and field against the v2.6.3 rows | Equal on 261 of 261 rows in every run (counters 3310..3570 against 4094..4354). |
| Phase at the end snapshot | The fork's (0, 1) equals the v2.6.3 snapshot's (0, 1). |
| Traced fields and inputs against v2.6.3 | Identical in every traced field on all 261 rows; the inputs are equal. |
| GS memory | The two VU1-thread-on runs differed in 221,348 bytes of GS memory: the letterbox rows of one buffer and two other areas. The two VU1-off runs were identical. Hence capture tools default to VU1 off. |

**The main route and the other phase-locked states (2026-10-09, replaced).**
Run on 2026-10-09 with the default command (`route_capture.py run --beats
00,...,14`) from the old `phase/04`, then `fork_states.py status --generation
phase` and `roger --generation phase`. That chain, its receipts and these
states were one game update ahead (next section) and were replaced on
2026-10-10; the table is kept as the record of what the 13-field comparison
showed.

| Beats | Against the v2.6.3 traces |
|---|---|
| 00..12 | Identical in every traced field on every row, the same frame count and the same inputs, with the frame index and field equal on every row: 261 + 517 + 388 + 686 + 577 + 677 + 206 + 558 + 240 + 533 + 3,569 + 1,261 + 337 rows. The end snapshots have the v2.6.3 phase. This includes beats 05 and 06, which drifted in the base chain, and 06 now has 205 frames as in v2.6.3 (its retry tail of 23 is replayed). |
| 13 | Phase equal on all 803 rows. The position first differs at frame 133, by 0.1, as in the base chain. The v2.6.3 run has a one-frame stop there (CAPTURES_C7.md: three replays all left the recording at f133); 2026-10-10: a v2.6.3 pad read dropout at f130, now replayed (finding 2). The fork beat takes 802 frames against 809, so its end lands on the other parity. |
| 14 | One phase-correction frame after the lead-in (`phase_correction_frames` 1) restores the v2.6.3 phase: equal on all 1,819 rows and at the end. The traced positions start from 13's slightly different end. |
| status 08 / 12 / 14, Roger 15 | Phase equal to the v2.6.3 slots. 08, 12 and 14 differ in the same 49 bytes as the base chain; 12 needed one extra tick (`phase_extra_ticks`). 15 matches in every compared byte. |

Beat 15 (the level exit, minutes of host time) was not run.

**Run to run.** The first of five chain runs of beat 01 left the v2.6.3 path
at frame 16, by 1e-4 in position. A re-run of that beat and three repeats
from `phase/04` were identical to v2.6.3. The cause was not found; the run
shared the host with a parallel `-j10` build. Compare a re-recorded set
with its v2.6.3 trace (`compare_v263.json` does it for the main route)
before relying on it.

**Tools with breakpoints on the fork.** Smoke tests on 2026-10-09:
- `load_wait_probe.py run --beats 01 --mode breakpoints`: 517 of 517 rows
  equal the fork chain's trace. The loader events are 24 dispatches, 17
  polls, 3 reads and 1 request, the same counts as the v2.6.3 probe.
- `route_census.py run --segments 00 --pass FORKSMOKE`, which arms every
  candidate: 518 functions, the same set as v2.6.3 pass A. The end digests
  equal the recorded snapshot, with no unexpected pauses. It took 56 s.

Both ran through `ForkV1Debug`, with persistent, one-shot and return-site
breakpoints. Both smokes were re-run on 2026-10-10 from the canonical chain
(the outputs above came from the one-update-early chain) with the same
results, and each set now has a `manifest.json` (`route_capture.note_fork_set`:
source, lead-in, rows equal to the recorded beat, fork build).

### Correction (2026-10-10): the phase chain was one game update early; one canonical chain

The phase-locked chain of 2026-10-09 started one game update ahead of v2.6.3.
The traced fields the comparison covered did not show it, but the player's
clock, the r9 attachment node (`attach_r9`), the snow and every other
`rand()`-driven effect did.

- **Why.** Every v2.6.3 user slot (01, 02, 03, 04, 06, 07, 08, 11, 12, 13, 14,
  15) was saved by hand inside an iteration: the EE PC stored in each is
  0x1AAFF0, the first instruction of the main loop's vsync wait. Route
  snapshots (v2.6.3 and fork) are at the loop top 0x1AAF28. At the vsync wait
  the iteration's game logic has run, but the end-of-iteration frame-index
  toggle, the vsync ISR and the counter increment have not.
  - The PC is `cpuRegs.pc`, 712 bytes after the `cpuRegs` tag in the state's
    internal structures (`route_capture._legacy_save_pc`). Slots 06..14 have
    a shorter header (their session did not boot with `-elf`), so the tag sits
    0x4F bytes earlier; the 2026-10-09 note that they "store PC 0" read a
    fixed offset. The word 80 bytes before the PC is CP0 EPC, which holds the
    vsync wait in every state, route snapshots included.
  - A v2.6.3 session that loads such a slot first finishes that iteration,
    with no new logic. Its first loop top (counter + 1) has the slot's game
    state and the other phase: slot 04 stores (1, 0); the loop top after the
    load has (0, 1).
  - The 2026-10-09 `phase/slot04` (counter 3299) had the slot's game state
    with the stored (1, 0) at a loop top; replaying the full v2.6.3 lead-in
    from it ran one update more than v2.6.3. The base `slot04_first_control`
    (counter 3300, (0, 1)) is the v2.6.3 loop top 4084.
- **Measured.** From the old `phase/04` the fork made the same 22 `rand()`
  calls per tick as v2.6.3, but one tick early: at the end of every route
  beat its random-number state was 20 to 56 calls ahead, and all 18 fb2
  points re-recorded from it differed (snow and the r9 attachment).
- **The fix, in the tools themselves.**
  - `route_capture.slot_start(slot)` gives the state and lead-in correction
    of any beat or point that starts from a user slot: the fork state whose
    frame index and field are the slot's loop-top phase
    (`legacy_slot_loop_top_phase`: the stored phase flipped when the cached
    save PC is the vsync wait), and -1 frame of lead-in.
    `route_capture.run_beat`, `slot_path` (phase generation),
    `c7cap_partb.py fb2` (first_control) and every re-driver that reads a
    recorded lead-in (`load_wait_probe`, `route_census`, `fork_states.py
    rerun`) use it by default. Route snapshots need no change.
  - `fork_states.py` locks the phase generation to the loop-top phase and
    scores the `rand()` state and the player's clock (two new spans), so a
    state one update away no longer scores 0.
  - The library default of `route_capture` is the fork, phase generation
    (`FORK` follows `EXTERMINATION_PCSX2`); the v2.6.3 app is used only
    when chosen (`use_legacy()`, `--emulator legacy`).
- **One canonical chain.** `build/fork_refs/s87/route` is the corrected main
  route, origin base/phase `slot04_first_control` (counter 3300) with the
  v2.6.3 lead-in minus 1 (`slot_lead_in_correction` -1 in beats 00 and 01).
  It was re-recorded with `route_lanes.py` on 2026-10-10 00:24..00:48 and
  every group was chained from it afterwards (each of the 112 group beats'
  source state predates the beat). The separate copy that
  `fork_pixel_refs.py chain` had written to `build/fork_refs/pixels/chain/`
  was identical to it (all 16 beats: the same rows and the same end EE
  memory) and was deleted; `fork_pixel_refs.py` and `c7cap_partb.py` read
  the canonical chain (`--corrected-chain` is now a no-op).
  - Beats 00..12 equal the v2.6.3 traces in **every** traced field (clock and
    `attach_r9` included) on every row, and their end random-number states
    are equal (`build/fork_refs/s87/route/compare_v263.json`,
    `build/fork_refs/compare/main.json`).
  - Beat 13 left v2.6.3 at row 133 until 2026-10-10 03:16. The cause was
    not a host-timed stop: the v2.6.3 game's pad read returned nothing on
    the frame of beat input f130 (a pad read dropout, finding 2). With that
    dropout replayed (`route_capture.V263_PAD_CORRECTIONS`), beats 13 and 14
    equal v2.6.3 in every traced field and the end `rand()` state, and 15
    differs only in disc timing ("Pad read dropouts" below).
- **The phase states, regenerated** (2026-10-10, `fork_states.py boot
  --phase-lock --no-skip --delays 0`, then `roger` and `status`, all phase
  generation by default now):

  | State | Counter | Against the v2.6.3 slot |
  |---|---|---|
  | `phase/slot02_opening`, `phase/slot03_fade_in`, `phase/slot04_first_control` | 2156, 3180, 3300 | loop-top phase (0, 1); every compared byte equal, `rand()` state and player clock included; EE memory and scratchpad identical to the base states (the boot is deterministic) |
  | `phase/slot15_roger_encounter` | 3246 | from the new `phase/slot03`: loop-top phase, every compared byte equal; EE memory identical to the base state |
  | `phase/slot08_battery_prompt`, `phase/slot12_status_root`, `phase/slot14_status_hub` | 4632, 4674, 4690 | from the canonical route 02: loop-top phase (08 and 12 needed one extra tick); 55 bytes differ: the same 49 as before (below) plus the `rand()` state (4) and the player clock (2), because the v2.6.3 slots come from a hand-played run |
  | `slot01_title` (`phase_free`) | 1313 | the base state already has the loop-top phase (1, 1) |

  `fork_states.py verify` on the 11 slot states (base 01..04, phase 02..04,
  08, 12, 14, 15): all load, the live machine equals the file, and two steps
  advance the counter by one each (`fork-states/verify.json`).
  The fork-states manifest's `default_generation` is now `phase`, and each
  slot entry's `phase` records the stored and the loop-top v2.6.3 phase.
  The base `slot08_battery_prompt` is the only slot state off the loop-top
  phase. The slots' compared spans are cached in `legacy_refs.json`
  (`slot_spans`), so `boot`, `status` and `roger` work without the slot
  files.

### Pixel references re-recorded on the fork (2026-10-10)

User decision of 2026-10-09: re-record the v2.6.3 pixel references in the
fork, with a deterministic field phase. Everything is in the ignored
`build/fork_refs/pixels/<set>/`, in the layout the port's tests read today,
with a `manifest.json` per set. The manifests record the tick, the field
phase (D_00810E88, CSR FIELD and OFY), the drawing buffer (D_00810E80 and
FRAME), the fork build, and the comparison with the v2.6.3 frame.

- Fork build: `v2.9.114-11-gc105df140`, server 0.2.2, repository HEAD
  `2138d41fa`.
- Settings: software renderer, VU1 on the EE thread.
- Tool: `tools/fork_pixel_refs.py` (`chain`, `gscap`, `route`, `compare`).

| Set | Port reader (switch) | Result against v2.6.3 |
|---|---|---|
| `fb2` (19 points, CAPTURES_C7.md 5b) | `test_fb2_pixels.py`: `FB2` -> `build/fork_refs/pixels/fb2`, `ROUTE` -> `build/fork_refs/s87/route`, `FIRST_CONTROL_COUNTER` 4085 -> 3301 | **16 of 19 displayed fields bit-exact**: 00..05, 07, 09..14, first_control, route03_end, route07_end (13 and 14 since their re-capture from the corrected chain, 2026-10-10 07:00). draw.bin is exact at 15 points, z.bin at 17. The 3 others are below. |
| `b16` (GS conformance: gscap, gscap3..8, gscap_repeat; gscap9 below) | `test_gs_raster_reference.py`, `test_gs_fog_conformance.py`: `GSCAP_ROOT=build/fork_refs/pixels/b16` | **906 of 906 tests bit-exact** (and 252 of 252 in the repeat), colour and Z. All 37 batch packets are equal. 187 of 187 page-aligned CT32 uploads are equal, and 111 of 111 in the repeat. 15 T8, T4 or unaligned uploads were not compared directly (11 in the repeat). The local memory outside the tests' buffers holds the game's own frame at the kick, a different moment in each run. |
| `route` (main route end frames) | `test_shadow_original_reference.py --capture` reads `original.png` | Displayed and drawing buffers decoded from the canonical chain's snapshots (`build/fork_refs/s87/route`). **No v2.6.3 pixel reference exists**: those snapshots were saved with Metal, so their GS buffers hold the 0x80000000 fill. Their `original.png` is the 640x480 host presentation, which is not even tick-exact (route 03's shows an earlier letterboxed frame). The fork's `original.png` is the 512x224 field, so this switch needs a port-side change, not only a path. |
| `b16/gscap9` (the half-pixel scissor edge; new, 45 tests) | a port test of the rule (none yet): `GSCAP_ROOT/gscap9/<batch>/<test>.npz`, the inputs in `batch.json` | The fork is the reference (the user's decision). `tools/gs_conformance_probe9.py` (`fork_pixel_refs.py gscap gscap9`), described in GS_CONFORMANCE.md section 10. A v2.6.3 capture of the same packets (`build/b16/gscap9`, 2026-10-10) is the evidence: **21 of 45 equal**; the 24 others differ only where the fork drew a line or point whose first vertex lies 1/16 to 7/16 px past the scissor (8/16 past the top and left edges), and v2.6.3 drew nothing for that primitive. The game's case (5 blended line strips with a vertex at y 223.25) gives exactly the 5 row-223 pixels of PCSX2_FORK_GS_DIFF.md 3.2. |
| `messages/elevator_refusal` (new) | `test_message_capture.py` (now `build/startup-reference/elevator/refusal/original.png`, the v2.6.3 host presentation) | `fork_pixel_refs.py message elevator_refusal`: the canonical beat 02 replayed from its source (211 rows, all equal to the recorded rows), stopped at the vsync wait where the message block at 0x2821B0 equals the v2.6.3 capture's (mode 2, phase 1, line 0x8000001A, +0x68 = 5: all 0x70 bytes equal). `displayed.bin`/`.png`: the 512x224 field shown at the next loop top (counter 4028, beat 02 frame 210), the line's fifth presentation; `draw.bin`: the drawing buffer there (the fourth). No v2.6.3 field exists (the probe's `original.png` is the 640x480 presentation of a hand-played session with poked power: its panel light is green, the route's red). Text line boxes, scaled to 640x480: (267..330, 417..431) and (267..371, 443..457) against the screenshot's (268..330, 419..432) and (268..370, 445..457). |

How fb2 is captured: `c7cap_partb.py fb2 --fb2-out build/fork_refs/pixels/fb2`
(re-run on 2026-10-10 from the canonical chain; points 13, 14 and 15
re-captured at 07:00 after the beat 13 pad correction:
`--points 13_east_tower,14_roger_encounter,15_level_exit`, then
`fork_pixel_refs.py compare fb2`).
- Each point loads the canonical chain's state for its point (first_control:
  `route_capture.slot_start("04")`, the loop-top state of slot 04).
- It replays the v2.6.3 session's own free frames after its load
  (`--lead legacy`, s0 minus the recorded counter, minus 1 on a vsync-wait
  slot), so s0, s1 and s2 are the v2.6.3 ticks.
- It then runs the same two steps with sync snapshots as in v2.6.3.

The three fb2 points whose displayed field differs (`fb2/manifest.json`
"cause"; difference images in `pixels/_compare/fb2/`):

| Point | Displayed RGB pixels | Cause |
|---|---|---|
| 06_hill_slide | 86,371 | **Field phase.** The v2.6.3 session had a post-load hitch: one iteration spanned 17 vsyncs (none in the fork). The v2.6.3 field was drawn at OFY 1936.0, the fork's at 1936.5. Game state, rows and random state are equal. |
| 08_truck_crossing | 105,364 | **Field phase**, the same kind: a 21-vsync iteration in v2.6.3. OFY 1936.5 against the fork's 1936.0. Rows and random state are equal. |
| 15_level_exit | 93,145 | **Field phase** (OFY 1936.5 against 1936.0 at s1; v2.6.3 had 2 extra vsyncs after its load). Since the re-capture rows, tick and random state (0xab03220f) are equal; draw.bin and z.bin are bit-exact. |

Re-captured on 2026-10-10 07:00 from the corrected chain: **13_east_tower**
is now bit-exact in displayed, draw and z (before: 80,495 pixels, the old
beat 13's pad read dropout); **14_roger_encounter** is bit-exact in displayed
and z (before: 3,030 snow pixels from the inherited random state), and its
draw.bin still differs (98,992 words) because the v2.6.3 session's post-load
hitch (22 extra vsyncs before s1) put s0 on the other half line, a v2.6.3
host-timing artefact.

None of the differences is the upstream scissor change: no differing frame
is confined to row 223. None is AREA11 load timing either, because the fb2
points are not inside a load. The field-phase cases are v2.6.3 host-timing
artefacts, so the fork frame is the reproducible one.

### fb2 points on the port's field phase (2026-10-10)

The port draws some fb2 points on the other field phase than the fork's
primary capture (the port's GS_EXACT.md 10.3: first_control, 10, 11 and 12
in the other buffer and on the other half line; 15_level_exit on the other
half line only). The phase is not game state (PCSX2_FORK_GS_DIFF.md 5.1), so
these are recorded again on the fork with the same game state and the port's
phase, as a sibling set: `build/fork_refs/pixels/fb2_phase/<point>/` (the fb2
layout) with `manifest.json` (per point: origin, chain comparison, rows and
`rand()` against the primary point, the phase at s0..s2, pixels against the
primary, plus `findings` and `checks`). Tool: `tools/fb2_phase_refs.py`
(`scan`, `origin`, `chain`, `capture`, `manifest`). No memory is written.

- **The lever: a boot variant.** fork_states.py's opening pass from
  `slot01_title` with the title driver's Cross presses held back d ticks
  (the movie played, as in the canonical boot). Every d from 4 to 11 reaches
  first control with all compared spans of v2.6.3 slot 04 equal (score 0,
  `rand()` state and player clock included), but after a different number of
  iterations and vsyncs before the AREA11 load ends, so all four phase
  combinations occur: (frame index, field) (1, 0) for d 4, 6, 9, 11; (1, 1)
  for d 5, 10; (0, 0) for d 7; (0, 1), the canonical one, for d 8
  (`_origin/scan.json`).
- **The chain.** From the d4 origin (counter 3303, (1, 0); the canonical
  3300, (0, 1)) the canonical chain's beats 01..08 and 10..15 were replayed
  open loop, each in its own session from the previous beat's end state, with
  the canonical lead-in, the recorded inputs on their frames, the pad
  corrections and the tail. Every row of every beat equals the canonical row
  in every field but counter, f, fi, fld and vs; the inputs and the end
  `rand()` state are equal; fi and fld are both flipped on every row (beat
  15's movie included: the canonical chain leaves it with (1, 1), d4 with
  (0, 0), below).
- **Result.** first_control, 10, 11 and 12 (d4): s0, s1 and s2 rows equal
  the primary point's, the `rand()` state at s2 is equal, and the s1 drawing
  buffer and OFY are the port's ((0x38, 1936.5) at first_control, 10, 12;
  (0x0, 1936.0) at 11). 92,570 to 99,585 displayed pixels differ from the
  primary (the half line).
- **15_level_exit: the departure movie sets the relation (corrected
  2026-10-16).** Roger's departure movie E001 plays inside one main-loop
  iteration (beat 15 row 442). All four chains (canonical, d4, d7, d8) left
  it with fi == fld, which was first read as a rule. It is not a rule of
  the code.
  - **What the code does.** The code ends every movie on field 1 at host
    speed (FINDINGS.md "The field D_00810E88 across the main loop, movies
    and empty lists"): the display gate opens on a field-0 vblank, the
    pictures go out in field pairs, and two closing waits return field 0,
    then field 1. So afterwards fi == fld exactly when fi was 0 at the
    movie's entry.
  - **The four chains.** Canonical, d7 and d8 entered on fi 0 and left with
    (1, 1). d4 entered on fi 1 and left with (0, 0) only because the
    teardown's SIF RPC (00203C90 -> 00113CD0 -> 00113F68) spanned a vblank
    in the emulator and moved both closing waits by one field. That is the
    fork's IOP/disc timing. At host speed d4 would leave with (0, 1), fi !=
    fld.
  - **Probe receipts.** `build/fork_refs/probes_1016/movie_end/` ("Field
    timing probes" below).
  - **The movie's vsync count** (4,751 or 4,752 in these chains) follows
    the entry field, the gate and that delay; it does not adapt to the
    frame index.
  - **After the movie** every iteration takes one vsync on the fork.
    v2.6.3's s1 (0x0, 1936.0) came from a 2-vsync iteration of its capture
    session (host timing).
  - **The port** played movies on the host media player's clock with a
    hard-coded field relation until 2026-10-16; it now runs the code's
    field model (port em_movie_field.h, GS_EXACT.md 10.4 "The field
    clock"), and its fixtures press New Game on the canonical run's movie
    entry (D_00810E80 = 1).
  - **`fb2_phase/15_level_exit`** is the d4 chain's point: the same game
    state on the port's half line (1936.0) in the other buffer (0x38).
- **The buffer does not change a pixel.** The d7 chain (fi as canonical,
  fld flipped) and the d4 chain reach points 10 and 12 on the same tick and
  half line (OFY 1936.5) in buffers 0x0 and 0x38: displayed, draw and z are
  bit-exact between them (`checks`). So for pixels only the half line
  matters (checked in AREA11; an inference for AREA01).
- **Validation.** The d7 chain reaches point 15 on the primary's phase from
  another boot; its capture equals the primary bit for bit in displayed,
  draw and z, with the same `rand()` state (`_check/d7/15_level_exit`).

```sh
# macOS arm64 host (the fork runs x86_64 under Rosetta); decomp .venv; hidden, under the run lock
.venv/bin/python tools/fb2_phase_refs.py scan --variants d4,d5,d6,d7,d8
.venv/bin/python tools/fb2_phase_refs.py origin --variant d4
.venv/bin/python tools/fb2_phase_refs.py chain --variant d4 --beats 01_battery,02_elevator_refusal,03_panel_power,04_elevator_ride,05_boxes,06_hill_slide,07_truck_preview,08_truck_crossing,10_cage_roof_roger,11_crevice_prompt,12_crevice_jump,13_east_tower,14_roger_encounter,15_level_exit
.venv/bin/python tools/fb2_phase_refs.py capture --variant d4 --points first_control,10_cage_roof_roger,11_crevice_prompt,12_crevice_jump,15_level_exit
.venv/bin/python tools/fb2_phase_refs.py manifest
```

**The second set (2026-10-16).** Since the port's fixtures press New Game
at title menu tick 15 (its New Game movie entered on D_00810E80 = 1, as
the canonical run), the port's field at every point is the d4 chain's.
08_truck_crossing, 13_east_tower and 14_roger_encounter were captured from
the d4 chain into a new folder, `build/fork_refs/pixels/fb2_phase_d4b_1016/`,
with its own manifest (`port_phase` press15: the port's phase per point in
`PORT_PHASE_PRESS15`; `checks` stay in the first set's manifest). All three:
capture rows equal to the primary's on every field but the phase, the same
rand() state at s2, s1 on the port's buffer and half line (08 and 13 at
0x38 / 1936.5, 14 at 0x0 / 1936.0). The port's harness searches both sets.

```sh
.venv/bin/python tools/fb2_phase_refs.py capture --variant d4 --points 08_truck_crossing,13_east_tower,14_roger_encounter --out build/fork_refs/pixels/fb2_phase_d4b_1016
.venv/bin/python tools/fb2_phase_refs.py manifest --root build/fork_refs/pixels/fb2_phase_d4b_1016 --port-phase press15
```

### Field timing probes (2026-10-16)

These probes ran because of the comparison video's frame timing
(VIDEO_COMPARE.md). They are hidden fork sessions under the run lock, with
pc-triggered tables, traces and the frame store. Receipts and scripts are
in the ignored `build/fork_refs/probes_1016/`, with the scripts in
`tools/`. What the code does is written up in FINDINGS.md: "The field
D_00810E88 across the main loop, movies and empty lists" and "The
sound-bank SIF DMA's first status query".

| Folder | Run | What it measured |
|---|---|---|
| `movie_end/canon`, `movie_end/d4` | E001 from the canonical and the d4 chain's beat 15 | the gate's field, every send (2,305 field-0 / field-1 pairs, none repeated), the 125-vblank stall before the last 2 pictures, the play loop's state-3 exit in the last field-1 send's field, the teardown's return (canonical: within the field; d4: 0.37 into the next one), the closing waits' fields (0, 1 canonical; 1, 0 d4); `cycles.json` gives each event's cycle within its vblank |
| `newgame/d0`, `newgame/d1` | the New Game movie (d0 played to its end: gate 289, feed end 9,907, held sends 9,909..9,912) and the AREA11 load | the movie's 4,761 pairs and 101-vblank stall; the teardown's return (d0: 0.33 into vblank 9912, the entry's field; d1: 0.83 into 9913, 1.79 fields after the entry 0.035 into 9912, so d1's closing waits return 1, 0 and its movie ends on field 0, `movie_events.json`); the 15 001FB370 calls with the pending sceSifDmaStat at call 3 |
| `screens/01_battery`, `screens/03_panel_power` (+ `_listsize`) | route beats 01 and 03 into the status pages | the displayed field per vblank (`cap/` frame store) and the packet buffers' write pointers at the 00101F08 kick: the entry pair's empty lists, the field shown again (193 = 191, 194 = 192; 390 = 388, 391 = 389) |
| `skip/d0_start_1016c` (`tools/probe_skip.py d0_start_1016c 0 320`) | the New Game movie of the canonical boot (entered on D_00810E80 = 1) with START held from 00203350's entry, as the comparison video does (a stop probe on the driver's entry sets the raw pad; released at the next loop top) | 12 field-0 and 12 field-1 sends (pictures 0..11); the gate 25 vblanks after the driver's entry; 00206B70 at gate + 22 with the field D_002DF740 +8 at 11 (the C's queue depth); the play loop's end at gate + 25 and the return at gate + 27 (sync #4 field 1); the loop tops after it (fi 0, fld 1). `skip/d0_start_1016` and `d0_start_1016b` are failed attempts (an unaligned read; START never set) kept as they are |

The fork's late teardowns in d4 and newgame/d1 are emulated IOP timing. CLAUDE.md's rule
(the code at host speed is the oracle) makes the port follow the code's
field 1, not that delay.

### Route groups re-recorded in parallel lanes (2026-10-10)

**Tool.** `tools/route_lanes.py` re-records route_capture groups on the fork.

- **One session, several instances.** It takes the run lock once and starts
  up to `--lanes` worker processes. Each worker runs one beat on its own
  DebugServer port (21612 + lane) and PINE slot (28200 + lane): the
  `pcsx2_session.FORK_LANE` environment. The fork guide allows several
  instances per lock.
- **Scheduling.** A beat starts as soon as its source beat exists, critical
  path first. Every `--yield-every` seconds (900 by default) the scheduler
  lets the running beats finish and releases the lock for a few seconds, so
  other runs waiting on it get their turn; the depth-of-field job did.
- **The beat itself** is route_capture's `run_beat`, unchanged: the same
  driving, closed loop where it is, phase-locked, with a fork-saved snapshot
  that is checked to resume. Output, set manifests and fork-states
  registration are route_capture's.
- **Attempts.** A beat whose traced fields leave the v2.6.3 path is run
  again, up to `--attempts` times. An identical rerun stops it (the
  difference is the fork's own). Otherwise the attempt closest to v2.6.3 is
  kept. The set manifest lists every attempt (`attempts`, `kept_attempt`),
  and `_attempts/<beat>/<n>/trace.json` keeps the traces. On 2026-10-20
  eight `_attempts/<beat>/1` folders that were byte-identical (SHA-256,
  every file) to their kept beat (kept_attempt 1; six under
  `fork_refs/s87`, two under `fork_refs/c10`) were removed (451 MB): the
  beat folder holds the same trace and files, and the set manifest keeps
  both attempts' digests.
- **Comparison.** `compare` sets each beat against its v2.6.3 trace in
  `build/fork_refs/compare/<group>.json`:
  - every row field except the time keys (counter, row index, frame index,
    field, vsync, and the counters inside the pad block and scratchpad
    slices), at the same row index;
  - then aligned by game state: difflib over row fingerprints, where a "hold"
    is extra rows that repeat the previous row (a wait or a load);
  - the end `rand()` state and how many calls apart it is.
  `report` writes `compare/summary.json`.

```sh
# macOS arm64 host (the fork runs x86_64 under Rosetta); decomp .venv
.venv/bin/python tools/route_lanes.py run --groups main,c7,aim,exit,dmg,br,opt --lanes 4 --attempts 3
.venv/bin/python tools/route_lanes.py run --groups levels --lanes 4 --attempts 2
.venv/bin/python tools/route_lanes.py compare --groups main,c7,aim,exit,dmg,br,opt
.venv/bin/python tools/route_lanes.py report
```

**Repeat runs.** `run --out-root DIR` (determinism checks) writes the beats,
their set manifests, the scheduler log and the per-beat lane logs under
`DIR` (`DIR/logs/lanes/`); the official lane logs in
`build/fork_refs/logs/lanes/` are never overwritten by it, and every lane log
is opened for append with a header per run (2026-10-10).

**Fixes found on the way** (decomp `1bba254`):

- **The slot start.** The user-slot correction above is applied in
  route_capture itself.
- **EXIT_PIN.** exit_00, dmg_08 and br_14 waited for the v2.6.3 main-loop
  counter 15800. The fork chain's counters are 784 lower, so they timed out.
  `route_capture.exit_pin()` keeps the pin's distance from route 14's end
  snapshot.
- **a02_04.** A bug grabs the player during the turn at the panel on the
  fork chain. The beat now shakes it off (`a04_shake`) and turns again. On a
  run without a grab the policy is unchanged.

**Pad read dropouts and the v2.6.3 input corrections** (2026-10-10, decomp
`route_capture.V263_PAD_CORRECTIONS`; finding 2).

- **What a dropout is.** On some frames the game's pad read returns nothing:
  the processed pad block 0x810E40 shows held 0, raw sticks `7f7f7f7f` and its
  byte +0x17 cleared, between rows that read the held input. The next row
  reads the input again, with a fresh press edge. No rumble is active and no
  input changes near it. Every input of a route beat otherwise reaches the
  pad block 3 frames after the session sets it (row f + 3), in both
  emulators.
  **One fact, three ways of counting (reconciled 2026-12-05).** The pad
  latency is written as "two frames later" (CLAUDE.md, PCSX2_TESTING.md),
  "after step N+2" (`tools/pcsx2_session.py`) and "row f + 3" (here). All
  three say: the processed pad block shows a new pad state after the third
  main-loop step that follows the set. `pcsx2_session.py` calls the first
  step after the set N, so the third is N+2. `route_capture.py` numbers a
  row by the steps completed and records a set at the last row before it
  (f), so the third step's row is f + 3. "Two frames" counts the delay past
  the first step that runs with the new state. When exporting a script, say
  which count is meant.
- **Both emulators have them, on different frames.** Of the 47 v2.6.3 traces
  that record the pad (aim, exit, dmg, br, opt), one has a dropout (br_11 row
  1031); every other row of all 47 follows the inputs at latency 3. The fork
  recordings of 2026-10-10 00:24 had 7 (aim_05 rows 217 and 375, aim_06 93,
  aim_07 331, aim_09 14, dmg_01 569, br_09 125). On the re-run at 03:16 none
  of those recurred, and br_09's first attempt had one at row 210 instead: the
  fork's dropouts are not repeatable. So the earlier "v2.6.3 host-timed pad
  latency" of aim 05/06/07/09, dmg 01 and br 09 was the fork's own dropout.
- **The corrections replay the v2.6.3 dropouts.** In fork phase mode
  (`run_beat`, phase lock on; `--no-pad-corrections` turns it off) the Route
  sends what the v2.6.3 game read: a neutral pad on the dropout frame
  (`drop`), or the input held back (`late`). The policy's inputs are recorded
  as the policy set them, and the trace's `v263_pad_corrections` lists what
  was applied. Only corrections a v2.6.3 recording proves are in the table:

  | Beat | Correction | Proof |
  |---|---|---|
  | `13_east_tower` | drop at f130 (read at row 133) | open-loop replay of the v2.6.3 inputs from canonical route 12 with one neutral frame at f130: all 810 rows and the end `rand()` state equal; without it, or at f131/f132, rows differ from 133 (`build/fork_diverge_a04/b13_*.json`) |
  | `c7_door1_fence_door_side1` | drop at f197 (read at row 200) | the same replay from canonical route 09: all 545 rows and the end `rand()` state equal; without it the player's action is 1 where v2.6.3 has 5 from row 200 (`build/fork_padfix/replay/c7_*.json`) |
  | `br_11_plateau_ladder_up` | drop at f1028 (read at row 1031) | the v2.6.3 pad block itself (above) |
  | `a01_01_tunnel` | the input set at f0 reaches the game 2 frames late | the replay with that input delayed 2 frames: all 306 rows equal; undelayed, the clip differs from row 3 (`build/fork_diverge_a04/chain/chain.log`; that log's 1..5-frame sweep is a01_07's, not this beat's) |

  The level chain added eight (each proven by a closed-loop re-record that
  equals v2.6.3; "Results, level groups"): one more dropout (`a00_04` f70)
  and late first inputs in `a01_s5` (+4), `a00_01` (+1), `a00_03` (+2),
  `a00_08` (+3), `a00_10` (+3), `a01r_01` (+5) and `a02_02` (+2). A late
  first input appears only at f0 of a level beat, by 1 to 5 frames: a
  v2.6.3 latency when a session starts (the main route's beats have none).
  The main-route and level samplers do not trace the pad, so their
  corrections can only be proven by such a replay or re-record.
- **Attempts.** `route_lanes.py` now counts a fork dropout that the v2.6.3 row
  does not have as leaving the path (`fork_pad_dropouts` in the lane log), so
  the beat is run again; `compare` lists both sides' dropouts per beat
  (`pad_dropouts`) and the corrections applied.

**Results, first level** (re-recorded 2026-10-10 03:15..03:27 with the
corrections: main 13, 14, 15; c7; exit 00/01, dmg 08 and br 14 (from route
14); br 11, 12, 13; the 6 beats with fork dropouts (aim 05, 06, 07, 09, dmg
01, br 09); and at 04:32 dmg 04 and 05 without the phase-correction frame.
The other 45 beats are the 00:24 recordings, already equal or unaffected;
`build/fork_refs/compare/<group>.json`):

| Group | Beats | Rows fork / v2.6.3 | Equal to v2.6.3 in every field and phase | The rest (all with the end `rand()` state equal) |
|---|---|---|---|---|
| main 00..15 | 16 | 13,249 / 13,241 | 00..14 | 15: disc timing only (below) |
| c7 | 1 | 545 / 545 | the one beat | – |
| aim | 12 | 7,272 / 7,272 | all 12 | – |
| exit | 2 | 809 / 802 | – | disc timing only |
| dmg | 9 | 7,298 / 7,292 | 00, 01, 06 | disc timing (02, 03, 07, 08); 04 and 05 start after 03's load (below) |
| br | 15 | 11,273 / 11,273 | 00, 06, 07, 10, 11 | disc timing only (01..05, 08, 09, 12..14) |
| opt | 9 | 3,094 / 3,094 | – | the memory-card record (zero on the fork), plus disc timing |

**Every remaining first-level difference, with its cause** (2026-10-10 03:30
review of `build/fork_refs/compare/<group>.json`). "Equal" means every row
field at the same row index, the frame index and field on every row, the
inputs, and the end `rand()` state. The end `rand()` state is equal in **all
64 beats**, so no remaining difference changes the game's random sequence.

- **Equal (36 of 64):** main 00..14; c7; aim 00..11; dmg 00, 01, 06; br 00,
  06, 07, 10, 11.
- **The fork's disc timing** ("Disc timing at loads" below; finding 4). Only
  loader rows differ; the game state on every other row is equal:
  - the loader read gate D_00282157 (`cd157`) on a few rows around each disc
    read: dmg 02 (3 rows), dmg 07 (3), br 01, 03, 04, 05, 08 (3 each), br 13
    (6), br 14 (7), br 12 (36), br 02 (53), br 09 (103), dmg 08 (32), exit 00
    (50);
  - main 15: the read gate on 50 rows (25 two-row windows, rows 4..431), then
    the AREA01 module load runs 8 frames longer (fork rows 512..520, task
    slots): the arrival is row 749 against 741, the beat 810 rows against 802,
    and the end state equal (no traced key differs at the end);
  - exit 01: the same AREA01 load from row 102 (task slots, then the fade and
    arrival 7 rows later), 374 rows against 367;
  - dmg 03: the game-over screen module's fade and task slots from row 261
    (356 rows against 355). That load was one frame (odd) longer, so dmg 04
    and 05, which start from 03's end, have the other frame index on every
    row (re-recorded 04:32 without the phase-correction frame, which had
    moved their inputs): dmg 05 differs only in the pad block's per-read
    toggles +0x40 and +0x48, which follow the frame index; dmg 04 in those
    toggles, the NEW GAME load's timing (task slots from row 228, fade, 1853
    rows against 1848), the rumble bytes on 10 to 24 rows, and D_00810704
    (`glob` +0x104: set to 255 at row 190 in both, cleared at row 380 on
    v2.6.3 and 385 on the fork: 5 rows, the NEW GAME load's 5-row shift;
    aligned by that shift every row from 470 on is equal but 12 loader-gate
    rows).
    Inputs and the end `rand()` state are equal in both.
- **The pad driver after a state load:** bytes +0x48 (a toggle that flips on
  every read) and +0x58 (a count) of the pad block differ on rows 0..3 in
  dmg 08, br 02, br 09, br 12 and opt 00, 02, 03, 04, 07, 08. They are the pad driver's
  bookkeeping right after the load, not input.
- **The memory card:** every opt beat differs in the memory-card record
  D_00810040 (`mc040`). The fork's states come from a boot without the
  user's card, so that record is zero, as in the port; opt 07 is equal in it
  from row 89 on. opt 00, 02, 03, 04, 06, 07, 08 also differ in the loader
  read gate and the sound handle (`snd150`) on a few rows (disc timing).
- **Explained since:** the c7 action flip at row 200 was a v2.6.3 dropout
  (corrected above); dmg 04's D_00810704, once listed as unexplained, clears
  5 rows later on the fork, part of the NEW GAME load's shift (above). Every
  first-level difference now has a cause: disc timing, the pad driver after
  a load, or the memory-card record.

**Results, level groups** (outside the first level; re-recorded 2026-10-10
03:26..05:49 after beat 15, with the pad corrections; `a01` .. `a02_02` one
beat at a time by a diagnostic driver that searched each departure's
correction, the rest with `route_lanes.py`, 4 lanes, 2 attempts). 78 of 161
beats were recorded (`route_lanes.py` had left out the 2 `a06b` beats, so
"159" before; fixed). `build/fork_refs/compare/<group>.json`.

- **On the v2.6.3 path (end `rand()` state equal in all 37):**
  - `a01` (16): 15 equal in every field; `a01_07` differs only in its AREA00
    module load (9 frames longer, rows 280..289, task slots).
  - `a00` (12): 9 equal; `a00_10` and `a00_s0` differ only in the AREA01
    load (7 frames longer). `a00_00` differs on one row (row 9: heading by
    1.3e-4, hip by 4e-5; equal again from row 10), not explained. Every
    `a00` row has the other frame index than v2.6.3: `a01_07`'s load was 9
    frames (odd) longer, which flips the frame index and the field with the
    game tick unchanged (the AREA01 load of `a00_10`, 7 frames longer,
    flips them back for `a01r`).
  - `a01r` (6): 4 equal; `a01r_03` differs only in a load (task slots,
    holds); `a01r_01` differs only in the message record (`msg`,
    `msgrec`) on rows 729..1091: the fork's message advances 363 frames
    earlier, every other field and row equal. Not proven, but it looks like
    a wait on a disc read.
  - `a02_00` (holds only, +10 rows: a load), `a02_01`, `a02_s0` equal.
- **Where it leaves the path: disc timing, at `a02_02` row 552** (rows
  0..551 equal, the player's state and the end `rand()` state equal to the
  end). Objects
  of the next sub-area change state 7 frames later on the fork (an object
  flag at row 559 against 552; then a door, the save point's rotation and a
  lock), the player and `rand()` still equal. `a02_03` starts with those
  objects 7 frames behind and leaves the path at row 659: the player is
  infected differently (`inf`), `rand()` 24,459 calls apart at its end.
  This is finding 3's disc timing; no input correction can move it.
- **After that: the fork's own playthrough.** `a02_03` .. `a22b_01` (41
  beats) were recorded closed loop, as before, with the player infected
  (health 80, infection 80..100, against 90 and 60 on v2.6.3). It passes
  `a04_03` this time. **Blocked at `a04b_00_door45`:** the Use at door 45
  is not taken in either attempt (health 48, infection 100 at the end of
  the try). The 83 beats from `a04b_00` on (`a04b`, `a13` .. `a03`) are
  not recorded.
- **Corrections found in the chain** (in `V263_PAD_CORRECTIONS`): late first
  inputs `a01_01` +2, `a01_s5` +4, `a00_01` +1, `a00_03` +2, `a00_08` +3,
  `a00_10` +3, `a01r_01` +5, `a02_02` +2, and one dropout, `a00_04` f70.
  Every level beat whose first input is set at f0 risks a late first input in
  its v2.6.3 recording (a v2.6.3 session-start latency); the fork reads every
  first input at row 3.
- **Use as references:** the 37 on-path beats. Not `a02_03` onward.
- **Phase correction now off by default.** `run_beat` used to add one frame
  when row 0's frame index differed from the v2.6.3 row; after `a01_07`'s
  odd load that put `a00_03` and `a00_04` a game tick off. It is now opt-in
  (`--phase-correction`). With it off, dmg 04 and 05 (after dmg 03's
  odd-length load) have equal inputs again.

**Findings.**

1. **The fork's closed loop is not always repeatable.**
   - Route 10 from one state, run 10 times: 8 were identical in every row,
     every machine region (hash store, 3,568 frames) and the end EE memory.
     The other 2 left the path at rows 168 and 724, with the same inputs up
     to there.
   - The C7 beat, run 15 times with the software renderer: 4 left the path
     (rows 94 and 124, and two of the three attempts in the lanes run).
   - The C7 beat, run 8 times with the Null renderer: none did. That does not
     settle it.
   - Route 14 in the lanes run: 3 attempts, 3 different traces, from row 15.
   - Every departure is the same kind of event: the player's action becomes
     5 instead of 1 (or the reverse) on a frame where all traced state and
     the inputs are equal.
   - Also, two runs with identical EE state differed in GS memory at the end
     snapshot (54,296 words of route 00), with VU1 on the EE thread.
   - Open-loop runs with an input timeline did not diverge (4 instances,
     2,884 frames). Neither did runs with a hash-only frame store, which are
     slower.
   - Most likely cause (2026-10-10): the fork's own pad read dropouts
     (finding 2). A dropout during a held stick makes exactly this event: the
     v2.6.3 dropout in the C7 beat turned action 1 into 5 at row 200, and one
     neutral frame reproduces it. The fork's dropouts are not repeatable (br_09
     had one at row 125 in one run, none in the next, one at row 210 in a
     third), and route 14's two failed attempts on 2026-10-10 left the path at
     rows 5 and 9 (hip and heading, same inputs). Proven only where the pad
     is traced; the main-route sampler does not trace it.
   - Still open on the fork side: why a pad read drops out at all, and the GS
     memory difference. Until then the attempts (which now also catch a
     traced fork dropout), and a second run of any beat that matters, are
     the guard.
2. **Pad read dropouts, in both emulators** (2026-10-10; replaces "the
   v2.6.3 recordings carry host-timed pad latency"). On some frames the
   game's pad read returns nothing (held 0, sticks `7f7f7f7f`, pad block
   +0x17 cleared) for one frame; otherwise every input reaches the pad block
   at row f + 3 in both emulators, with no host-timed latency. v2.6.3
   recordings have them in route 13 (f130), the C7 beat (f197), br_11
   (f1028) and a00_04 (f70), and eight level beats' first input came 1 to 5
   frames late (a v2.6.3 session-start latency); the
   `V263_PAD_CORRECTIONS` table replays exactly these ("Pad read dropouts and
   the v2.6.3 input corrections" above). The fork has its own, on random
   frames (aim_05/06/07/09, dmg_01 and br_09 in the 00:24 run; none of them
   recurred). The fork applies v1 `pad_set` at the next vsync, every time.
3. **The fork chain makes the same `rand()` calls as v2.6.3** once the slot
   start is corrected (the end state is equal for 00..12). The earlier
   "identical in every traced field" verdict missed the one-update lead
   because the comparison covered only 13 player fields.
4. **Loader timing.** The loader read gate D_00282157 and some screen-module
   fades differ by a row or two around disc reads, and module loads end a few
   frames later (AREA01 +8 in beat 15 and exit_01, the game-over screen in
   dmg_03). This is the fork's disc timing ("Disc timing at loads"); after the
   pad corrections it is the only difference left in the first level besides
   the memory card.
5. **Request timeouts under 4 lanes.** A client request timed out 4 times in
   the first four-lane run (about 150 sessions), once inside a 300 s
   `state_save`; none in the later runs. The attempts absorbed them. Watch
   for them if lanes go above 4.

**Could the port's level smoke and side-run checkers switch as-is?** They
read the v2.6.3 paths today. The fork sets are under `build/fork_refs/` with
the same layout. Fork counters are 784 lower than v2.6.3's from first control
on (relative counters are equal).

- **Main route 00..14, c7, aim 00..11, dmg 00, 01, 06, br 00, 06, 07, 10,
  11.** Yes. Only the path changes: every field and phase is equal.
- **br 01..05, 08, 09, 12..14; dmg 02, 07, 08; exit 00.** Very likely, unless
  a check compares the loader read gate or the pad driver's bytes on rows
  0..3 row for row (the BRANCH and OPTIONS checkers name the busy byte
  D_00275BD8, not the read gate).
- **opt.** Likely. The card record is zero here, which is the port's
  "known difference". The OPTIONS checker compares the card record only from
  the load row's clear on, and it is equal there in opt_07.
- **Need a row change:**
  - `level_smoke_area01.py` hard-codes `ARRIVAL_ROW` 741 (beat 15's AREA01
    rebuild; 749 on the fork, the AREA01 load ends 8 frames later; the last
    counter, read from the capture, becomes 15786) and `AREA00_ARRIVAL_ROW`
    529 (a01_07's AREA00 boundary; 538 on the fork, the AREA00 load ends 9
    frames later). The port's `src/game/em_level_smoke_test.c` names both
    rows in its phase descriptions and log lines ("route 15 row 741",
    "capture row 529"), which the checker's regex parses: change them
    together;
  - exit_01 and dmg_03..05: their load windows end a few rows later.
- **Level groups:** see "Results, level groups".
- The port test runs themselves are the final word. A port-side job makes
  the switch.

### Disc timing at loads: fork against v2.6.3 (2026-10-10)

A real timing difference exists between the two emulators, and it appears
only around disc reads. It was found in the a04 diagnostics, re-checked by a
reviewer; receipts are in `build/fork_diverge_a04/`: `chain2.out` for beat
15, `chain/` for `a01_07`.

- **Beat 15 (`15_level_exit`):** the streaming disc reads run 26 frames
  later on the fork, from row 4 on. The first row that differs is the
  loader read gate D_00282157 (`cd157`).
  In the closed-loop beat 15 recorded after the pad corrections (2026-10-10
  03:24, same inputs as v2.6.3 throughout) the read gate differs on 25
  two-row windows (rows 4..431, every 8 to 28 rows), the rows between them
  are equal, and the AREA01 module load then takes 8 frames longer (task
  slots, fork rows 512..520): arrival row 749 against 741, 810 rows against
  802, the end state and `rand()` state equal.
- **`a01_07_level_exit`:** the AREA00 module load finishes 9 frames later on
  the fork.
- **What it affects:** timing only. These are the frames on which a read
  completes. The game state is not different: the same code runs on the same
  data. Every row whose only difference is a read gate or a loader fade is
  this effect. That covers the "fork's disc timing" entries above and
  finding 4 in the list of findings.
- **Lead for whoever re-measures the port's disc-drive timing switch:** the
  port's optional PS2 disc-drive timing switch (off in the Original profile)
  takes its drive model from v2.6.3 captures. See the port's
  `docs/IOP_STREAM.md`, sections "Host speed and the PS2 disc-drive timing
  switch" and "Drive model": the C7 stream capture, and the 17-field first
  read after a module-loader read. The fork's drive gives other completion
  frames at loads. **Re-measured 2026-12-07** (port lane macos-complete-3,
  `tools/drive_model_fork_check.py`, from the 79 guided takes' per-read
  tables in `build/drive_replay_guided`, no new run): the model agrees with
  the fork on 14,824 of 14,957 reads (99.11%); the divergences (very long
  seeks give 7 more often than 6, small and never-captured distances) are in
  the port's `docs/IOP_STREAM.md` "Drive model". The measured model is kept.

### What still needs v2.6.3 (2026-10-10)

- **The 2.6.3 app: nothing (retired 2026-10-10).** The one optional case,
  `c7cap_capture.py lane3 --from boot`, armed memchecks before the game code
  ran through a `ColdSession` on the v2.6.3 app only; it no longer works. Use
  `--from title` on the fork, or port the cold start (a fork cold boot with
  `[UI] StartPaused`) when the lane-3 writers are needed again.
- **The slot files: nothing.** Every v2.6.3 fact a tool reads from them is
  cached in `build/fork_refs/legacy_refs.json`: the 12 slots' stored phase,
  counter and save PC (`route_capture.py legacy-refs`, refreshed on
  2026-10-10), and the 12 slots' compared spans (`fork_states.py manifest`,
  `slot_spans`). `fork_states.py boot`, `status` and `roger` and the phase
  lock run from the cache.
- **The v2.6.3 captures: data that stays.** The port reads them with
  `EM_REFERENCE=v263` and for sets with no fork recording (checklist
  below). They stay: `build/s87/...`, `build/c10/...`, `build/aimfire/...`,
  `build/b16/...`, `build/startup-reference/{panel,status-hub,elevator,roger-encounter,cutscene_skip}`,
  `playable_ee.bin`, `opening_ee.bin` and the `*_poll.json` files (the slot
  files themselves are in the Trash).
- **Fork runs not made yet** (fork re-recordings, not v2.6.3 needs; plan
  below): `sfx_request_probe`, `c7cap_capture` (stream, rng, lane3 from the
  title), `c7cap_partb` fb and h7, the full census (`route_census.py run
  --segments all`), `load_wait_probe` beat 03 and the boundary mode, the repack proof live, and the level chain from `a04b_00` on (blocked; "Results,
  level groups").
  Run on the fork so far: `pcsx2_session`, `route_capture` / `route_lanes`
  (every first-level group, 78 level beats), `fork_states`, `ps2_fork`,
  `gs_conformance` and probes 3..9 (`fork_pixel_refs.py gscap`),
  `c7cap_partb fb2`, `fork_pixel_refs.py message`, and the smokes of `load_wait_probe` (beat 01) and
  `route_census` (segment 00).
- **User slots no tool regenerates:** 06 (the panel powered), 07 (panel clip
  0x15C), 11 and 13 (the elevator terminal). They were the probes' inputs,
  and no port test reads them. Their game points are on the canonical route
  (beat 03 powers the panel, beat 04 uses the elevator); their phases, save
  PCs and spans are cached.

### A person's play recorded on the original (2026-11-01)

`tools/record_original_play.py` records a person playing in a visible fork
window: a take starts from `slot01_title` or from the state an earlier take ended
on, the fork's `input_log` keeps the pad applied at every vsync (source 0, host),
and Enter in the terminal ends the take. The take is then replayed hidden from the
same state with an `input_timeline` indexed by vsync, and EE RAM, scratchpad, VU
data and IOP RAM are hashed at the last vsync. The window is the user's one
exception to the launcher's hidden-only rule (their request, 2026-11-01); the data
is still the launcher's scratch data.

Measured: 6,000 vsyncs of timeline input from `slot01_title`, paced, Metal renderer,
presented, Cubeb muted, replayed unlimited on the software renderer: all five
region hashes, the tick and the EE cycle equal (100.6 s against 28.3 s). A hidden
run of the tool with the host pad at rest was also exact.

The user's first take (test1, 18,080 vsyncs, keyboard, title through New Game into
play) replayed exact once a host pad's log was shifted: the game reads a host pad one
vsync before the log's record of it, so the timeline's entries go one vsync earlier.
All five hashes, the tick and the EE cycle were equal at the last vsync, and no row's
position differed. The user's second take (run1, 181,372 vsyncs, 50.4 minutes) replayed
exact the same way.

**A replay is not perfectly repeatable.** About once per replay the game reads a held
key as released for one tick, with the applied pad unchanged, at a place that differs
between replays of the same take: ticks 3090 and 4611 of test1 and tick 9438 of run1 so
far. Usually nothing of it survives. At test1's tick 4611 it moved the player for 587
ticks and the end hashes differed. Its cause is not established. So a verify gets three
tries, and a take's own tables hold every column an EMREC needs, so `take.rec` comes
from the take itself without a replay. test1 and run1 predate that: `trace` replays
them until one is exact.

**Takes and memory cards.** A session's fresh cards are unformatted and the game's
Format fails on them (port `docs/SAVE_GAME.md` 6.2), so in test1 and run1 a save at a
terminal ended in that message and nothing was written. Later takes play with their
own formatted card from `tools/ps2_card.py` in slot 1 and no card in slot 2. A take
that follows another continues its `card_end.ps2`, and a replay starts from the same
`card_start.ps2`. `start.json` names the card; a take without the key used a fresh card.

**Constructed starts** (port `docs/EIGHTEENTH_LEVEL_ROUTE.md` section 7c): a save the original
writer made from a listed progress block (port `tools/build_start_saves.py` `CONSTRUCTED`) is written
into a card image by `tools/ps2_card.py <card.ps2> <save dir>`, and the port's
`tools/record_level_routes.py --card <card.ps2>` copies it into a new folder under the output set's
`_cards/` and points every session of the run at it (`Folders/MemoryCards`, slot 2 off;
`route_capture.SESSION_KW`). The beat then loads it through the options' load row. The user's
cards and slots are never used.

Not yet shown: a real controller. The input record holds no button pressures, so a
partly pressed analog trigger may not replay.

**In the port** (`tools/watch_takes.py`, port README "Watching your own recorded
takes"): a chain of takes plays as one run from the title with no restart, and every
tick's position and heading are compared with the recording. test1 plays to its end,
17,212 of 17,212 ticks compared on the recording. run1 plays to its end since port
88da6693 (2026-11-02): 170,833 of 170,833 ticks on the recording, through AREA11, 01, 00,
02, 04, 22 and 06. Things the takes found that no scripted route had reached: the MAP
page (the keypad's node bind had replaced MAP's since port 827d3c2), the cable's hit
effect (an on-demand table load missing), the box and drum bursts 001E4CE0 outside a
few areas, boot tables gated to later areas, AREA02's turntable carry word, the pull up
0x0A, the loader's 16-region limit, AREA22's camera action 12, the bar grab's index pool,
a nested worker's stale 0x70003A20, the water ripple 001E8B90, callback 00158130, and a
kind-2 particle on the camera plane (the EFU zero).

rand()'s state follows the recording tick by tick in this playback. Without that, the
stream is identical through AREA11 and into AREA01, up to counter 23480, where a face's
7 draws come a tick early (the known voice line that ends a tick early, port
`docs/LEVEL2_CRASHES.md`). The timers drawn from then on differ, so later creature
decisions differ: at counter 37976 the player took a hit from another angle. Port loads
have their own length, so tick counts also part there. A take's `rand` column is the
state at each tick's loop top, and the port's first draw of a tick starts from it
(checked on every tick of those 36,116).

The world clock 0x70003B68 (and its twin D_00810750) follows the take the same way: a
cutscene that ended a tick early left it one behind for good, and the bugs' timers read
it, so bug 15 turned a tick late at counter 39004. Takes recorded from 2026-11-02 carry a
`clock` column; for test1 and run1 the port's `tools/take_clock.py` reads it once from a
hidden replay into `build/takes/<take>/clock.txt`.

### Video comparison on the fork (`ps2.py --emulator fork`)

`tools/video_compare/ps2_fork.py` is the PCSX2 pass of the video comparison
on the fork (decomp `8f9362f`), selected with `ps2.py --emulator fork` (or
`video_compare.py ps2 ... --emulator fork`). Full description:
[VIDEO_COMPARE.md](VIDEO_COMPARE.md) "The fork path".

```sh
# macOS arm64 host (the fork runs x86_64 under Rosetta); decomp .venv via the dispatcher
python3 tools/video_compare/video_compare.py ps2 build/video_compare/my_run.rec \
    --out build/video_compare/my_run/ps2_fork --stride 4 --audio --emulator fork
```

- **Start:** a cold boot of the disc image with a fixed RTC, the intro movie,
  then ps2.py's title driver to NEW GAME (no v2.6.x title state).
- **Ticks:** `run {until: {ticks: 1}}` at the loop top, a stop probe at the
  return from the input step (the processed pad block written there), and a
  stop probe at the movie driver func_00203350 (START skips land on the same
  vsync every run, so the pass is repeatable).
- **Pictures:** DISPFB2 read at loop top t + 2, then that buffer read from GS
  memory at t + 3 (the drawing FRAME buffer, ps2.py's capture point without
  save states); software renderer only. `--fork-field-k K` reads `gs_field`
  at t + K instead (diagnostics).
- **Sound:** `--audio` records the original's SPU2 output with the fork's
  emulated-time tap; each row's `af` holds its sample position, and
  `ps2/audio.wav` covers exactly the logged span.
- **Options:** `--fork-renderer`, `--fork-mtvu`, `--fork-app`, `--max-ticks`,
  `--fork-no-present` (safe from fork 0.2.2 on; presentation stays on by
  default).
- **Result (demo_level, 2026-10-09):** the whole first level in about 6 min
  (44.7 min on v2.6.3); position and heading equal to the v2.6.3 run on all
  13,632 paired ticks; the original's sound in the demo videos
  `demo_level_sound.mp4` and `demo_level_original_sound.mp4` (ignored,
  `build/video_compare/demo_level/`; the MP4s were removed on 2026-10-20,
  superseded by demo_level_1019's master).

### Retiring the 2.6.3 app: checklist (2026-10-10)

The user decided on 2026-10-09 to migrate everything ("Yes, migrate
everything"; "Yes, re-record in fork"; "You have permission to use all
slots"). **Done on 2026-10-10:** after a review confirmed that no port or
decomp test breaks in the default mode, the lead moved
`build/startup-reference/PCSX2.app` (v2.6.3; removed 2026-10-10) and the 12 user slot files (01,
02, 03, 04, 06, 07, 08, 11, 12, 13, 14, 15) to the macOS Trash
(`~/.Trash/PCSX2-2.6.3-startup-reference-20261010.app`,
`SCUS-97112-slotNN-v2.6.3-20261010.p2s`).

- **What stopped working:** every legacy path: `--emulator legacy`,
  `EXTERMINATION_PCSX2=legacy`, `c7cap_capture.py lane3 --from boot`, the
  legacy options of `video_compare/ps2.py`, and anything that loads a v2.6.3
  state.
- **What stays:** all v2.6.3 captured data (`build/s87`, `build/c10`,
  `build/aimfire`, `build/b16`, `build/startup-reference/**` data), the cached
  slot facts in `build/fork_refs/legacy_refs.json`, and the port's
  `EM_REFERENCE=v263` mode, which reads that data. Never delete it while any
  port test reads it.

**Done (decomp side):**

1. **Tools on the fork.** Every tool in the inventory runs on the fork by
   default (decomp `4c563cd`); the `route_capture` library default is the
   fork too (2026-10-10). `--emulator legacy` / `EXTERMINATION_PCSX2=legacy`
   stopped working when the app went to the Trash (2026-10-10).
2. **One canonical chain, slot start corrected.** `build/fork_refs/s87/route`
   (origin `slot04_first_control`, the v2.6.3 lead-in minus 1): beats 00..14
   equal v2.6.3 in every field and the end `rand()` state (13 and 14 since the
   v2.6.3 pad corrections), 15 in everything but disc timing. Every tool that
   chains from it (`route_capture`, `route_lanes`, `fork_states`,
   `fork_pixel_refs`, `c7cap_partb`, `load_wait_probe`, `route_census`)
   starts a user-slot source from `route_capture.slot_start` by default.
3. **Every first-level group re-recorded** from it (`route_lanes.py`,
   2026-10-10, with the v2.6.3 pad corrections): main 00..15, c7, aim, exit,
   dmg, br, opt (64 beats); 36 equal v2.6.3 in every field, the end `rand()`
   state is equal in all 64, and every other difference is disc timing, the
   pad driver's bookkeeping after a load or the memory card ("Every remaining
   first-level difference" above). Level groups: 78 of 161 beats; 37 on the
   v2.6.3 path (`a01`, `a00`, `a01r`, `a02_00`/`01`/`s0`); disc timing takes
   the chain off it at `a02_02` row 552; the fork's own playthrough is
   blocked at `a04b_00`.
4. **The phase states regenerated** on the loop-top phase (02, 03, 04, 08,
   12, 14, 15; "Correction" above).
5. **Pixel references re-recorded** (the user's decision): fb2 16 of 19
   displayed fields bit-exact (draw.bin 15, z.bin 17; points 13..15
   re-captured from the corrected chain on 2026-10-10 07:00); GS conformance 906 of 906 bit-exact,
   plus the new half-pixel scissor set `b16/gscap9` (45 tests, the fork's
   rule; v2.6.3 differs exactly where the rule says); the route end frames decoded from the
   canonical chain; the elevator refusal message frame
   (`pixels/messages/elevator_refusal`, item 7 below). The differences that cannot be removed: v2.6.3 host
   timing in the references (post-load hitches of 3 to 23 vsyncs), frames
   inside the AREA11 load (4 or 5 iterations longer on the fork), and
   upstream's half-pixel scissor culling (the user's decision: follow the
   fork; a port-side job, testable on `b16/gscap9`). The re-capture of fb2
   points 13..15 removed beat 13's route divergence and the inherited random
   state (13 and 14 now bit-exact; 15 differs by the v2.6.3 field phase only).
6. **The v2.6.3 facts cached.** `route_capture.py legacy-refs` (225 beats,
   12 slots with their save PCs) and `fork_states.py manifest` (the 12 slots'
   compared spans) ran on 2026-10-10, before the slots went to the Trash;
   the cache is now the only source of those facts.

**What still needs the 2.6.3 app:** nothing (the optional
`c7cap_capture.py lane3 --from boot` no longer works; "What still needs
v2.6.3").

**The port-side switch: done** (port 0faaee4 items 1-5, d11045a items 6 and
7, the review fixes in 750b40f, the fb2 phase references in 8b68485). Every
port test reads the fork's recordings by default through
`tools/reference_root.py` (`EM_REFERENCE=fork`); `EM_REFERENCE=v263` still
reads the v2.6.3 data, and sets with no fork recording stay on it by name
(`refs.v263(path, reason)`). The items as they were specified:

1. **The 5 tests that read user slots offline** move to the fork states in
   `build/startup-reference/fork-states/` (each folder has `state.p2s`,
   `eeMemory.bin` and `scratchpad.bin`):

   | Port test | Slot | Fork state |
   |---|---|---|
   | `test_sound_bank_reference.py` | 01 | `slot01_title` |
   | `test_area11_sfx_reference.py` | 02 | `phase/slot02_opening` |
   | `test_player_slide_reference.py`, `test_truck_original_reference.py` | 04 | `phase/slot04_first_control` |
   | `test_vu1_object_kernel_reference.py` | 14 | `phase/slot14_status_hub` |

   The fork states are loop-top states: the slot's game state at the next
   loop top (the rest of the saved iteration done, no new game logic). Outside the compared spans (counters, render and DMA
   packet buffers, stacks, scratchpad work areas, about 460,000 bytes) they
   differ from the slots, and slot 14's chain differs in 55 compared bytes.
   A test that reads packet buffers or VU1 data from a slot must be checked
   against the fork state, not just re-pointed.
2. **`test_fb2_pixels.py`:** `FB2` -> `build/fork_refs/pixels/fb2`, `ROUTE`
   -> `build/fork_refs/s87/route`, `FIRST_CONTROL_COUNTER` 4085 -> 3301.
3. **`test_gs_raster_reference.py`, `test_gs_fog_conformance.py`:**
   `GSCAP_ROOT=build/fork_refs/pixels/b16`.
4. **Route readers** (`build/s87/route` 38 files, `s87/c7cap`, `aimfire/capture`,
   `c10/...`, `route_a*`): the same layout under `build/fork_refs/`. Fork
   counters are 784 lower than v2.6.3's from first control through route 14
   and its side groups (since the beat 13 correction); after a load that runs
   longer on the fork the offset shrinks by its extra frames (776 at the end
   of beat 15). Relative counters are equal up to such a load. Which checkers switch as-is: "Could
   the port's level smoke and side-run checkers switch as-is?" above.
5. **`level_smoke_area01.py`:** `ARRIVAL_ROW` 741 -> 749 and its last counter
   16562 -> 15786 on the fork's beat 15 (re-recorded 2026-10-10 with the
   beat 13 pad correction: equal to v2.6.3 but for disc timing; the AREA01
   load ends 8 frames later), and `AREA00_ARRIVAL_ROW` 529 -> 538 on the
   fork's a01_07 (the AREA00 load ends 9 frames later); with them the row
   numbers in `em_level_smoke_test.c`'s phase descriptions and log lines,
   which the checker parses.
6. **`test_shadow_original_reference.py --capture`:** it compares with each
   beat's `original.png`, which on v2.6.3 is the 640x480 host presentation
   (not tick-exact). The fork's is the 512x224 field; the decoded displayed
   and drawing buffers are in `build/fork_refs/pixels/route/<beat>/`. This
   needs a code change, not only a path.
7. **`test_message_capture.py`:** it reads the v2.6.3 screenshot
   `build/startup-reference/elevator/refusal/original.png`, written by the
   disposable `elevator_refusal_probe.py` (host presentation). The fork
   capture is `build/fork_refs/pixels/messages/elevator_refusal/`
   (2026-10-10; table in "Pixel references re-recorded on the fork"):
   `displayed.bin`/`.png` is the 512x224 field, `wait/eeMemory.bin` holds the
   message block the test checks (2, 1, 0x8000001A, +0x68 = 5), and
   `manifest.json` gives the tick, phase and alignment. The test still has to
   change to the 512x224 field (its text band and the line boxes in field
   rows), a port job. **Done** (port d11045a; 750b40f makes
   `EM_REFERENCE=v263` refuse this test with a REFUSED line and exit status
   2, since that reference has only the host screenshot and the retired app
   cannot record a field).
8. **The startup-reference probes' outputs** (`panel/` 14 files,
   `status-hub/` 11, `elevator/` 3, `roger-encounter/` 3, `playable_ee.bin`
   72, `opening_ee.bin` 43, the `*_poll.json` files, `cutscene_skip/`): the
   probes stay v2.6.3-only. Equivalents: `phase/slot02..04` (opening and
   first control), `phase/slot14_status_hub`, `phase/slot15_roger_encounter`,
   and route beats 02, 03 and 04 (elevator refusal, panel, elevator). The
   port decides per file; a file with no equivalent needs a fork capture.
   **Decided** (port 0faaee4): the probe outputs stay v2.6.3 data, read
   through `refs.v263` with the reason.

**Then** the app and the 12 slot files went to the Trash (2026-10-10, the
user's decision). Never delete the v2.6.3 captures above while any port test
reads them.

**Open after the switch** (port side): `EM_TEST_FULL=1 test_fb2_pixels`
compares first_control, 10, 11, 12 and 15 with the field-phase references
in `build/fork_refs/pixels/fb2_phase/` (port 8b68485). 15_level_exit has no
fork run on the port's phase. The 2026-10-16 probes explain why: the
departure movie ends on field 1 at host speed, and the fork's d4 chain left
it one field late through emulated IOP timing ("fb2 points on the port's
field phase"). The port's field after that movie is still its hard-coded
relation (port FIRST_LEVEL_AUDIT 1b F1; the FIELD change is pending,
HANDOFF_HISTORY.md).

### Re-recording plan, set by set

Order matters: each group starts from snapshots of an earlier one. Every
command runs on the fork, phase-locked, hidden, under the run lock. It writes
to `build/fork_refs/<v2.6.3 path>` and a manifest per set, and registers its
states in `fork-states/manifest.json`. Each set's report says on how many rows
the frame index and field equal the v2.6.3 rows (`trace.json` "phase").

| # | Set (v2.6.3 path) | Command (decomp .venv) | Source | Port readers to switch later | Notes |
|---|---|---|---|---|---|
| 1 | main route 00..14 (`s87/route`) | `route_lanes.py run --groups main` | base `04`, lead-in minus one | 38 files | redone on 2026-10-10 with the slot correction, `route_lanes.py` ("Route groups re-recorded in parallel lanes"): 00..12 equal to v2.6.3 in every row field, phase and end `rand()` state; 13 and 14 too since the pad correction (2026-10-10 03:16, `V263_PAD_CORRECTIONS`) |
| 2 | beat 15, level exit | `route_capture.py run --beats 15` | route 14 | (in the 38) | redone on 2026-10-10 03:24 after the beat 13 correction: equal but for disc timing (read gate on 50 rows, AREA01 load 8 frames longer: 810 rows against 802, arrival 749 against 741), end `rand()` equal |
| 3 | status chain 08/12/14, Roger 15 | `fork_states.py status`; `fork_states.py roger` (phase generation by default) | canonical route 02; `phase/slot03` | slot 14 test, `status-hub/`, `roger-encounter/` | redone on 2026-10-10 on the loop-top phase ("Correction"): 15 equal in every compared byte; 08/12/14 differ in 55 bytes (hand-played v2.6.3 chain) |
| 4 | C7 group (`s87/c7cap/<item>/c7_*`) | `route_capture.py run --beats c7` | route snapshots | 11 files (`s87/c7cap`) | redone on 2026-10-10 with the f197 pad correction: equal in every field |
| 5 | C7 stream / rng / lane3 (title) | `c7cap_capture.py stream`, `rng`, `lane3 --from title` | route 01/10/11/13, slot 01 | `test_iop_stream_reference` and others | lane3 `--from boot` stays v2.6.3-only |
| 6 | C7 fb, h7, **fb2 pixel points** | `c7cap_partb.py fb`, `h7`, `fb2` | the 16 route snapshots + first control (`slot_start("04")`) | `test_fb2_pixels.py` and others | fb2 re-run on 2026-10-10 from the canonical chain, 13..15 again at 07:00 after the beat 13 correction: 16 of 19 displayed fields bit-exact (draw.bin 15, z.bin 17), the three others v2.6.3 field phase; fb and h7 not run |
| 7 | AIM (`aimfire/capture`) | `route_capture.py run --beats aim` | route 08 | 5 files | done on 2026-10-10; 05, 06, 07, 09 redone at 03:16 (their differences were fork pad dropouts that did not recur): all 12 equal in every field |
| 8 | C10 EXIT (`c10/exit`) | `--beats exit` | route 14 | 5 files | redone on 2026-10-10 03:19 from the corrected route 14: disc timing only (00: read gate on 50 rows; 01: the AREA01 load, 374 rows against 367) |
| 9 | C10 DAMAGE (`c10/damage`) | `--beats dmg` | routes 07, 11, 14 | 5 files | done on 2026-10-10 (01 and 08 redone at 03:17/03:19): 00, 01, 06 equal; the rest disc timing (02, 03, 07, 08; 04 and 05 follow 03) |
| 10 | C10 BRANCH (`c10/branch`) | `--beats br` | routes 02..14 | 2 files | done on 2026-10-10 (09, 11..14 redone at 03:16..03:19, 11 with the f1028 pad correction): 00, 06, 07, 10, 11 equal; the rest the loader read gate and the pad driver's bytes on rows 0..3 only |
| 11 | C10 OPTIONS (`c10/options`) | `--beats opt` | route 08 | 3 files | done on 2026-10-10: the memory-card record (zero on the fork) and a few loader rows |
| 12 | level groups `a01`, `a00`, `a01r`, `a02`, `a04`, `a22`, `a01u`, `a06`, `a06b`, `a01v`, `a22b`, `a04b`, `a13`, `a19`, `a13b`, `a13c`, `a13d`, `a19b`, `a19c`, `a19d`, `a15`, `a15b`, `a19e`, `a03` (`s87/route_a*`) | `--beats <group>`, in this order | beat 15, then each previous group | 1 to 16 files per group | redone on 2026-10-10 03:26..05:49 with the pad corrections: 78 of 161 beats (`a01` .. `a22b`); 37 on the v2.6.3 path up to `a02_02` row 552 (disc timing); blocked at `a04b_00` on the fork's own playthrough ("Results, level groups") |
| 13 | census (`s87/census`) | `route_census.py run --segments all --pass F`, then `report --passes F` | slot 01, the route | 39 files, `FIRST_LEVEL_CENSUS.md` | thousands of v1 breakpoints through `ForkV1Debug`: smoke-test one beat first (`--segments 00`); the function sets should equal the v2.6.3 census. Smoke (`--segments 00 --pass FORKSMOKE`) re-run on 2026-10-10 from the canonical chain: 518 functions (the v2.6.3 pass A set), 261 of 261 rows equal the recorded beat, end digests equal; the first attempt lost its DebugServer connection at frame 76 and the tool retried (`runs/FORKSMOKE/_failed/`). That was not a fork fault: a parallel diagnostic agent killed that run's emulator by mistake (an incident; see "Never stop what you did not start"). The retried run is valid |
| 14 | load wait (`s87/loadwait`) | `load_wait_probe.py run --beats 01,03 --mode boundary` (and `breakpoints`) | routes 01, 03 | 2 files | the fork's loader runs longer. Beat 01 breakpoints mode re-run on 2026-10-10 from the canonical chain: 517 of 517 rows equal the recorded beat; 24 dispatches, 17 polls, 3 reads, 1 request, as on v2.6.3 |
| 15 | sound requests (`sfx_probe`) | `sfx_request_probe.py run` | the census route | 1 file | |
| 16 | GS conformance (`b16/gscap`) | `gs_conformance.py capture` | `phase/04` (the 2026-10-09 state; the tests' packets do not depend on the game frame) | 2 files | done on 2026-10-10 for all eight sets into `build/fork_refs/pixels/b16` (`fork_pixel_refs.py gscap`): 906 of 906 tests bit-exact; the new set `gscap9` (half-pixel scissor edge, 45 tests) on 2026-10-10, with a v2.6.3 capture as evidence (21 of 45 equal, the rest the rule) |
| 17 | EE float vectors (`startup-reference/ee_float`) | `ee_float/battery.py`, `blockcheck.py`, `vusig.py` | `phase/04` | 2 files | |
| 18 | video compare (`video_compare/<rec>/ps2`) | `video_compare.py ps2 <rec> --out build/fork_refs/video_compare/<rec> --stride 4 --audio [--fork-title-delay N\|auto]` | cold boot | 2 files | pick the title delay whose phase after the first load equals the v2.6.3 run's (rows record both); `auto` matches the frame index at the New Game movie's entry instead, which on the 2026-10-16 test put the opening on the other half line (docs/VIDEO_COMPARE.md); the drift report gives the half-line agreement per segment from the drawn XYOFFSET_1 |
| 19 | startup probes' outputs (`startup-reference/panel`, `status-hub`, `elevator`, `roger-encounter`, `playable_ee.bin`, `opening_ee.bin`, `*_poll.json`, `cutscene_skip`) | not ported; equivalents: `phase/slot02..04` and the status / Roger states' `eeMemory.bin`, route beats 03 and 04 | the phase chain | 14 + 11 + 3 + 3 + 72 + 43 files | the port switch decides per file; the probes stay v2.6.3-only |
| 20 | repack proofs | `python -m tools.repack proof-title` / `proof-gameplay` | cold boot of a rebuilt image | none | fork by default (`ForkColdDisc`) |
