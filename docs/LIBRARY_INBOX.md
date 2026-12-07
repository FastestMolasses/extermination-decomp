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
- 2026-12-07 disc-only audit: a release gate for any recomp is "every asset from the player's disc alone": run every export step in order in a fresh worktree whose decomp has no `build/` (no captures) and an empty assets tree; here 120 of 195 steps needed emulator RAM captures and ~240 installed files came from steps nobody had listed (hand-run passes, seeded manifests) (evidence: port docs/DISC_ONLY.md, this session's audit).
- 2026-12-07 disc-only audit: what exporters take from RAM captures sorts into (A) disc bytes the loader placed (rebuild from the disc's descriptors plus the loader's placement rule), (B) a few run-time numbers (load cursors, bound ids, handle bindings: derive or pin as committed number tables, never disc bytes), (C) GS memory (replay the original upload chains), (D) verification (make optional); A and D dominate, so most "needs the emulator" exporters are a day of plumbing, not new RE (evidence: port docs/DISC_ONLY.md).
- 2026-12-07 disc-spu2: IOP modules can be loaded straight from the disc's IRX files for oracle runs (relocate R_MIPS_32/26/HI16/LO16 with the HI16 carry taken from the following LO16; link imports by export slot; zero BSS); prove base independence by relocating at a second pair of bases, and record a read-before-write footprint, which also exposes original code reading uninitialised stack (port tools/iop_disc_image.py, docs/DISC_ONLY.md disc-spu2).
- 2026-12-07 lead: on macOS a DYLD_INSERT_LIBRARIES `open()`/`fopen()`/`stat()` interposer gives the exact list of asset files a whole playthrough opens; SIP-protected launchers (/usr/bin/timeout, /usr/bin/python3) silently strip DYLD_* from the child, and a test harness that filters its own env prefix (EM_*) drops the logger's switch, so name the switch outside the prefix and launch through a non-system Python (evidence: this session's openlog run).
- 2026-12-07 disc-shadows: a "needs a capture" exporter often only verifies; check whether the capture feeds bytes or just a post-hoc equality (a hard "no capture to verify against" error is the tell), and when the capture was the only texel source (GS memory), replay the original upload chain from the disc and prove the replay by decoding every texture key against the capture once (port docs/DISC_ONLY.md disc-shadows).
- 2026-12-07 disc-areas-a: when a shared exporter helper's signature changes, grep every wrapper that calls or monkeypatches it by name; here five area wrappers broke silently and only surfaced when a later lane ran them (evidence: port 9ce9932b, 5bdee282).
- 2026-12-07 disc-areas-a: a capture-shaped stand-in object built from the disc (same interface as a RAM capture) plus one "recorded captures only" split for the verification checks turns a capture-verification exporter into a pure disc exporter without touching its byte path (evidence: port tools/disc_capture.py, docs/DISC_ONLY.md disc-foundation).
- 2026-12-07 disc-areas-b: GS state that is only written at run time (area backgrounds) can be rebuilt without an emulator: run the original setup and builder routines over the disc-built load image, stop at the builder's own end, and skip calls that need the run-time camera when they come after the kick being read; all eight backgrounds came out byte-identical (evidence: port tools/export_disc_state.py, docs/DISC_ONLY.md disc-areas-b).
- 2026-12-07 disc-textures: when an asset's content is chosen by run-time state (which models live owners bound, which keys a page replay drew), pin those facts per capture as a committed census (ids, owners, keys, capture names; numbers only) and make the capture path and the disc path run the same code over the same fact list, plus a digest of the final key set that the disc path must match: with captures the census is asserted, without them a catalog that silently lost the owners' keys (396 instead of 460) is refused; a `check` mode that runs the disc path over the disc-built image beside the captures proves every profile before its loader fallback exists (port tools/texture_census.py, docs/DISC_ONLY.md disc-textures).
