# Library inbox

Candidate lessons for the PS2 recomp library (`~/Developer/PS2RecompLibrary`), from both
repos (decomp and port). See CLAUDE.md "The PS2 recomp library".

**Rules of use**
- Append one line when work teaches something that would help a *different* PS2 game: a
  compiler, tool or emulator behaviour; a PS2 hardware/SDK rule; a pipeline bug and how it
  hid; a process or agent pitfall; a generic tool, module or technique. Game-specific
  facts (formats, addresses, routes) do not belong here.
- One line each: `- <date> <lane>: <the lesson in a sentence> (evidence: <doc/section,
  commit or test>)`. No disassembly, no disc-derived data.
- Do not read the library to write a line. The sync pass (library `UPDATING.md`) reads
  this file, transfers what generalizes, and then removes the absorbed lines here.
- Keep it short: this is a queue, not a record. An empty list is the normal state.

## Open

- 2026-12-06 EMU-MIGRATE: save states do not cross an emulator base, but a state-rooted chain still regenerates if its root state is itself reproducible from power-on: remake the root, then replay each take in a fresh process from the state the new build saved for the take before it, under the take's own block model, renderer and card, comparing every table row with its cycle count. Here 79 takes (676,625 ticks) came out identical across PCSX2 v2.9.114 -> v2.9.217 (evidence: docs/PCSX2_FORK.md "What was regenerated", tools/regen_chain.py).
- 2026-12-06 EMU-MIGRATE: under upstream block shapes a state load empties the code cache and block shapes are part of the timing, so one straight run from power-on is NOT the recorded take-by-take chain; regenerate per take in a fresh process, exactly as it was recorded (evidence: docs/PCSX2_FORK.md "Migration inventory").
- 2026-12-06 EMU-MIGRATE: when a replay differs across emulator bases, the control is the same debug layer built on the old base: it separates "our tooling changed" from "upstream changed" in one run. Then narrow by the first differing tick of timing, the first differing game word, and a per-tick table of the subsystem's words on both builds (evidence: docs/PCSX2_FORK.md "The card Format").
- 2026-12-06 EMU-MIGRATE: a capture that sends the memory-card Format to a fresh, unformatted card file is tied to one emulator base: v2.9.114 failed the game's Format (pending 133 ticks, result -2), v2.9.217 completes it (72 ticks, result 0), so the recorded inputs meet another game state from there. Record takes on a pre-formatted card, and treat any card-format path as base-specific (evidence: docs/PCSX2_FORK.md "The card Format", port docs/SAVE_GAME.md 6.2).
- 2026-12-06 EMU-MIGRATE: split and whole probe blocks are the same machine when the tick PC is a loop top every path reaches by a branch: 34 takes recorded under split probe blocks replay identically, cycle counts included, under whole probe blocks. Upstream-block recordings do not move to either (one take timing-only, one game-visible) (evidence: docs/PCSX2_FORK.md "Timing models").
- 2026-12-06 EMU-MIGRATE: count tick stops, not ticks: a state recorded as "N ticks one at a time" from power-on needed N+1 tick stops (the first stop aligns to the tick PC without executing a tick); one short gave a machine one tick early that looked like a base difference (evidence: docs/PCSX2_FORK.md "What was regenerated", title state row).
- 2026-12-06 EMU-MIGRATE: keep the emulator's location in ONE hub module that exports the fork's settings before its client is imported, and let every other tool (both repositories) take them from it; then a move of the emulator or of the repositories is one setting. Derive repository paths from the file's own location, never an absolute path, and register the MCP server with a script that derives its env the same way (a local-scope registration is keyed by the project's absolute path) (evidence: tools/pcsx2_session.py, tools/register_pcsx2_agent_mcp.sh).
- 2026-12-06 EMU-MIGRATE: an attribute added to a shared base class can hide a subclass's method of the same name (a hub attribute `config` hid a recorder's `config()`; the first failure was a "NoneType is not callable" in a lane an hour later). After changing a hub class, grep every subclass for the new names and smoke-run each subclass once (evidence: commit d46eff3a).
- 2026-12-06 EMU-MIGRATE: keep the hub importable without optional packages (import them where first used): other repositories' comparers import it under the system Python, and a top-level import of a venv-only package turned one reference test red (evidence: commit f7c86bb3).
- 2026-12-06 EMU-MIGRATE: the emulator writes under its keep root, not where the tool asked; move every output out (the state AND its sidecar json) with the client's collect call, and clean leftovers only with the client's `sessions clean`, never rm (evidence: tools/regen_chain.py).
