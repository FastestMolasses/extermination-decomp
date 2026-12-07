# Docs index (open only what you need)

**Orchestrating?** Load the project skill `orchestrator` (`.claude/skills/orchestrator/SKILL.md`).

Start: HANDOFF.md (current state; 11 KB, ~3k tokens after the 2026-12-05 trim; keep it under that). Sizes: FINDINGS ~260k tokens, PROGRESS ~140k, PCSX2_FORK ~27k: grep, never read whole.

## Decomp repo docs/
- HANDOFF.md: goal, current state, open user decisions, toolkit pointers.
- HANDOFF_HISTORY.md: older status logs (2026-09..11, incl. the long 2026-11-17..20 state moved out of HANDOFF on 2026-12-05), verification-toolkit detail.
- PROGRESS.md: dated history and roadmap, newest first; grep by function or date.
- FULL_RUN_PLAN.md: Claude's guided full run of the original (segments, scouting, threats); 8.9 the YouTube video (tools/youtube_video/).
- PIPELINE_PERF.md: measured build/emulator/token costs and the plan to cut them.
- FINDINGS.md: reverse-engineered formats and engine behavior (sections below).
- CURIOSITIES.md: cut/hidden/unused content and engine quirks (source of Enhanced switches).
- STRUCTS.md: runtime structures from the readable C. SUBSYSTEMS.md: function-to-subsystem map.
- FUNCTIONS.csv: every function (address, size, status, callers); status is generated.
- NEARMISS.md: registry of readable near-miss C (not byte-identical). BUILD_AUDIT.md: build-audit tool.
- fanout/MATCHING_IDIOMS.md: the compiler-idiom catalogue (idioms 12-35, scheduler model, old wall list; restored from history 2026-12-05, read its header). Idioms #1-#20: PROGRESS.md "matching idioms — CRACKED".
- fanout/MATCHING_GUIDE.md: matching-wave batches and lane levers since 2026-10-27 (how to byte-match).
- fanout/NEARMISS_CENSUS.md: every remaining NEARMISS unit by residual class, levers tried and next idea (2026-11-17); the mwcc 2.3.1 estimate.
- fanout/MATCHING_REFERENCE.md: compiler setup, build loop, NEARMISS rules, process lessons.
- fanout/EEGCC_GUIDE.md, fanout/PERMUTER_GUIDE.md: ee-gcc and permuter how-tos (untracked).
- PS2_DECOMP_PLAYBOOK.md: portable lessons for PS2 matching decomps.
- LIBRARY_INBOX.md: one-line lessons queued for the PS2 recomp library (~/Developer/PS2RecompLibrary); a queue, normally empty; rules in CLAUDE.md "The PS2 recomp library".
- LINKER.md: partial-link pipeline. OVERLAYS.md: overlay matching plan (19/19 identical).
- AREAnn_OVERLAY.md (00-22): per-overlay decompilation status.
- FIRST_LEVEL_DECOMP.md / LEVELS_DECOMP.md: decomp coverage of the first level / later levels.
- OPENING_ACTORS.md: AREA11 opening actor assets. WORLD_GRAPH.md: area changes, locks, story gates.
- STARTUP.md: cold boot, startup screens, intro movie.
- PCSX2_FORK.md: the debugging emulator fork (`pcsx2-agent` since 2026-12-06: settings, what was regenerated, the card Format finding, timing models), start here for any emulator work.
- PCSX2_FORK_GS_DIFF.md: why fork GS fields differ from v2.6.3. PCSX2_TESTING.md: live-edit cheat addresses.
- CAPTURES_AUDIO.md, CAPTURES_C7.md, CAPTURES_C10.md: what each original capture holds.
- GS_CONFORMANCE.md: GS software-renderer reference captures. VIDEO_COMPARE.md: side-by-side video tool.
- MODDING.md: modding surface. REPACK.md: lossless disc/archive rebuild. REPACK_INVENTORY.md: disc identity.
- REPACK_MODELS.md (design: model compiler), REPACK_PORT.md (design: port mod loader).

## FINDINGS.md sections (by line; grep the heading)
- 39-305: 2026-09-22 checkpoints, first-level runtime corrections, matching findings.
- 306-1000: glTF/rig export, anim decoder, disc layout, overlays, DATA.DAT, textures.
- 1001-2140: audio (VAG), VU1 notes. 2141-3130: VU1 microcode, GS readback, DMA pump.
- 3130-4480: bone/anim evaluator, keyframes, skinning, character textures.
- 4485-5400: engine frame anatomy, level mesh, collision world, model library, placements.
- 5395-6180: camera, spawn tables, music cues, AREA11 end-to-end.
- 6178-7500: interactables, inventory, battery, doors, weapons, enemy AI.
- 7466-9500: area transition, door scripts, anim ids, laser, gibs, status screen, font, sounds.
- 9500-12000: tendrils, knife, footsteps, door destinations, flashlight, camera decode waves.
- 12000-14500: fades, locomotion, door/locked sequences, light rigs, damage, projection, auto-aim, pickups, radio.
- 14482-16140: game over, new-game path, enemy damage contract, camera/letterbox, examine.
- 16137-16800: drawbridge, bug brains, crates, AREA01 route captures.
- 16791-17520: NEARMISS body corrections, linked-from-C promotions, AREA11 details, cut-content census.
- 17455-end: decomp C corrections (rounds 7, 8, decomp2), camera aim actions.

## Port repo ../extermination-recomp/docs
- FIRST_LEVEL_AUDIT.md: first-level work items (H, WP) and status. FIRST_LEVEL_CENSUS.md: live-function census. WHOLE_GAME_CENSUS.md (port; tools/game_census.py): every reachable function, recorded or not, and its port status; list (B) = hidden gaps.
- SECOND_HALF_AREAS.md: plan and state of the later areas.
- *_LEVEL_ROUTE.md (FIRST..EIGHTEENTH): original route, captures, phases per level.
- AREA*_PORT.md, AREA*_ASSETS.md: per-area port notes and asset exports.
- SCENE_COORDINATOR_DESIGN.md, ORIGINAL_FRAME_ORDER.md: scene coordinator and frame order.
- PORT_PROFILES.md, FIDELITY_FEATURES.md, LAUNCHER_OPTIONS.md: profiles, public fidelity list, options/decisions.
- EE_FLOAT_MODEL.md: measured EE/VU0 float rules. PERFORMANCE.md: port performance.
- Port CLAUDE.md: tests, cleanup, port rules.
