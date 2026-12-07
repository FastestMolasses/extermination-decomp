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
- 2026-12-07 macos-app: map keyboard letters/digits by physical keyCode, not characters, or AZERTY/QWERTZ/Dvorak break WASD-style controls; release all held keys and read the pad as neutral on focus loss (GCController stops in the background, key-ups go to other windows) (evidence: port docs/MACOS_APP.md, make test-input / test-mac-platform)
- 2026-12-07 macos-app: a game using Command as a game key conflicts with menu shortcuts: keep only Cmd-Q (confirmed), no Command key for Hide/Minimize; every quit path waits (capped) on memory-card writes or a half save results (evidence: port docs/MACOS_APP.md, em_frame_set_quit_gate)
- 2026-12-07 macos-app: release flow = per-user data root (bundle -> Application Support, env override, else checkout), required-file list + format stamp, build into a temp folder and swap by rename; disc check ISO9660 -> SYSTEM.CNF -> pinned boot ELF hash with a distinct message per wrong case (evidence: port src/em_data_root.c, em_disc_check.c, make test-app)
- 2026-12-07 macos-app: Rosetta checks an x86_64 slice for fidelity on Apple silicon for free; APFS clonefile makes multi-GB test installs nearly free; an offscreen NSView snapshot needs a forced NSAppearance or text renders invisible (evidence: port docs/MACOS_APP.md)
- 2026-12-07 native-assets: recipe steps that hard-code a sibling checkout's output path write into the MAIN checkout when run from a worktree: make output roots a parameter (evidence: port tools/asset_recipe.json, macos lane report)
- 2026-12-07 native-assets: prove a native exporter rewrite per step against the Python oracle, with self-check hooks over far more cases than the recipe uses (74 resource-table cases in seconds); steps whose files a later step edits in place need a "run this step's Python fresh" mode; byte-identical JSON needs Python repr(float)/json.dumps separators/ensure_ascii; exporters should write relative provenance, never machine paths (evidence: port docs/NATIVE_ASSETS.md, tools/assetbuild/compare_native.py)
- 2026-12-07 native-assets: map the ISO and resolve archive members as views of the data file instead of unpacking; embed committed tables as C string literals, one per line, under MSVC's 64 KB literal limit (evidence: port src/assetbuild/, docs/NATIVE_ASSETS.md)
- 2026-12-07 macos-complete-2: an oracle that hooks an SDK math routine to host libm on BOTH sides proves nothing about values (host sinf/atan2f/sqrtf differ from the EE SDK by 1 ulp on real cases): answer hooks with a translation proven against the original instructions and check with a last-bit mutation (evidence: port tools/sdk_math_host.py, FINISH_LINE 32)
- 2026-12-07 macos-complete-2: an app rebuilds its own data by finishing the game's normal quit and re-exec'ing itself with a one-shot env flag cleared on read (works headless) (evidence: port docs/MACOS_APP.md, make test-app step 4)
- 2026-12-07 macos-complete-2: restoring removed work by reverse-applying the removal commit with --3way also brings back that commit's unrelated hunks: restrict to a path list and review (evidence: port 51fdbc17)
- 2026-12-07 native-assets: ad-hoc Python oracle executors (32-bit registers, simplified ops) were all reproduced byte for byte by ONE full-semantics EE interpreter with hooks: prove equality against them instead of porting each executor (evidence: port docs/NATIVE_ASSETS.md, check_foundations firstframe/iop)
- 2026-12-07 native-assets: differential self-checks are cheap proof: the native side writes random cases + hashes, the Python oracle replays them (400 IOP effect sequences in 3 s, original and moved load addresses) (evidence: port tools/assetbuild/check_foundations.py check:iop)
- 2026-12-07 native-assets: compile a stub against the real header early (both headers via __has_include collided on enum names); Python-vs-C format quirks: format(0,'#x') is '0x0' but C %#x gives '0' (evidence: port src/assetbuild/em_assets.h, NATIVE_ASSETS.md)
- 2026-12-07 macos-complete-3: a flock lock opened with O_CLOEXEC is released across an execv relaunch and retaken cleanly (one-copy-per-data-folder survives a self-restart) (evidence: port src/em_data_root.c, test_macos_app.py step 6)
- 2026-12-07 macos-complete-3: to re-measure emulator float/VU vectors on a new emulator build, replay the recorded inputs (not the seeded generators) and compare only lanes the dest mask writes; per-read drive tables saved with recordings re-derive a disc-timing model with no new run; loader sector numbers may be file-relative (evidence: port tools/ee_float_fork_replay.py, tools/drive_model_fork_check.py)
- 2026-12-07 native-assets: matching Python round() in weld keys from C: %.Nf rounds the exact value the same way; fold "-0.000" to "0.000" (Python equal keys) and never let NaN match; self-checks must list their own cases on the Python side (replaying only the native side's keys hides skipped cases); record refusals as "error" on both sides (evidence: port src/assetbuild/ab_model.c, check:model 879 cases)
- 2026-12-07 macos-complete-4: callback words translations store (e.g. a +0x34 contact slot) need a route audit (grep stores of address constants): found two player-reachable fail-stops; a short host I/O count can hang original code (retry the remainder, then report failure); quick-mode case selection can silently drop new cases, so run a mutant; overlays share addresses, so count an overlay row only for a test naming it; a sitecustomize fetch tracer proves an oracle really executed the original entry (evidence: port FINISH_LINE 8.1, tools/oracle_fetch_trace/, test-memcard-host)
