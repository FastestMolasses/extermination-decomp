# CLAUDE.md — Extermination (PS2) Matching Decompilation

Persistent project instructions. Load these every session.

## What this project is

A matching decompilation of the PlayStation 2 game **Extermination** (Sony-published,
2001), with the long-term goal of a clean, moddable, native port for **macOS, Windows,
and Linux**. This is a PS2 / Emotion Engine (EE, MIPS R5900) matching-decomp effort in
the same family as these reference projects — study their structure and conventions
rather than inventing our own:

- `TheOnlyZac/sly1` — Sly Cooper, GCC-based, objdiff-driven, BYO-disc. Exemplary structure.
- `RossyDoubleUnderscore/ICO-decomp` — ICO, targets 1:1 matching.
- `entriphy/kl2_lv_decomp` — Klonoa 2.
- `fmil95/recvx-decomp` — RE: Code Veronica X (CodeWarrior/MWCC + wibo example; DWARF-symbol case).

The realistic scope is a multi-year, possibly multi-person effort. Do not pretend
otherwise, and help me prioritize accordingly (see "Scope & priorities").

## Project state & documentation

The repository's `docs/` folder is the living record of project state and
findings. **Read it at the start of every session, and keep it up to date.**

- `docs/PROGRESS.md` — current status, completed work, open questions, and the
  roadmap. This is the entry point for continuing the project.
- `docs/FINDINGS.md` — technical reference for reverse-engineered file formats
  and engine behavior (large; grep it).
- `docs/HANDOFF.md` — the short, current cross-repo entry point (goal, toolkit,
  state, next steps). Update it at the end of every session.
- `docs/CURIOSITIES.md` — cut, hidden and unused content and engine quirks (the
  source for the port's Enhanced cut-content switches; only `decoded` entries may
  become switches). When work finds or decodes one, or proves an entry wrong,
  update it in the same session, with its evidence and decode status; keep it
  clean (no stale labels, duplicates or unsupported claims).
- Delete docs that are obsolete or superseded (fix every reference to them);
  git history keeps them. Don't let outdated docs linger.
- The native port (`../extermination-recomp`) keeps its roadmap in its own docs:
  `docs/FIRST_LEVEL_AUDIT.md`, `docs/SCENE_COORDINATOR_DESIGN.md`,
  `docs/ORIGINAL_FRAME_ORDER.md` (see the port's CLAUDE.md).

Whenever you reach a milestone, learn or revise a finding, or change the
roadmap, update these files **in the same session** so the next person or agent
can pick up cleanly. Treat keeping `docs/` current as part of finishing any task.

## The PS2 recomp library (user, 2026-12-05)

`~/Developer/PS2RecompLibrary` (published: https://github.com/FastestMolasses/PS2RecompLibrary)
is my reusable library for future PS2 decomps, recomps and
their agents: the lessons, tools, runtime code and templates distilled from this project
("so we dont waste time on duplicated work"). It is the one sanctioned bridge between
this project and later ones: it holds nothing disc-derived, and later projects copy from
it, never from this repo. Start at its `INDEX.md`; its rules are `AUTHORING_RULES.md`.

- **Keep it current while this project finishes** (launcher, more platforms,
  optimizations, fixes): "I will be including this project in the Extermination recomp
  so that we can keep it up to date".
- **Cheap path for any lane:** when work here teaches something that would help a
  *different* game (a compiler or tool behaviour, a PS2 rule, a pipeline bug and how it
  hid, a process pitfall, a generic tool or module), append one line to
  `docs/LIBRARY_INBOX.md` (what, where the evidence is). No library reading needed.
- **Transfer:** whoever syncs (the orchestrator at a checkpoint, or when I give commit
  hashes) follows the library's `UPDATING.md` / skill `ps2-library-sync`:
  `python3 tools/sync_sources.py report --all` there lists the library copies and docs
  the new commits touch plus the inbox lines; transfer, `mark`, log, then clear the
  absorbed inbox lines here.
- A lane that already has the library open may write to it directly (skill
  `ps2-library-contribute`), under its rules: nothing disc-derived, no disassembly, no
  third-party code, game-specific facts only as labelled examples.

## Hard rules (non-negotiable — these protect the project legally)

I own a legal copy of the game. These rules are absolute; do not relax them even if I
seem to ask you to in a moment of convenience.

- **Never commit, upload, paste, print in full, or otherwise redistribute** the ISO, the
  boot ELF, disassembly of the original binary, extracted assets, or any original game
  code/data. Treat all disc-derived material as: *user-supplied, generated locally on the
  end user's machine from their own copy, never shipped.*
- The repository contains **only my own original code, build scripts, and tooling.**
  Anything derived from the disc is produced locally by each user from their own legal copy.
- **No disassembly in comments or docs either.** Code and docs cite original
  addresses and describe behaviour; they never reproduce the instruction
  stream (per-line "mnemonic operands" comments, pasted objdump/splat
  blocks). A single mnemonic named in prose to explain a rule is fine.
  `python3 tools/check_no_disassembly.py --staged` is part of every
  pre-commit leak scan (both repos have it). Exception (user decision
  2026-09-23, "leave as is for now"): the existing CodeWarrior `asm`
  function bodies in `src/` stay committed; do not move them or rewrite
  history unless the user asks.
- **Before any `git add` / commit, verify nothing disc-derived is included.** If a planned
  commit might contain disc-derived material, stop and warn me. When in doubt, ask.
- Maintain a strict `.gitignore` covering at least: `iso/`, `*.iso`, the boot ELF
  (`SLUS_*`, `SLES_*`, `SCUS_*`, `*.elf`), extracted assets, `*.bin` dumped from the disc,
  and any local scratch dumps. Add to it proactively as new disc-derived artifacts appear.
- **Do not help circumvent disc copy protection or facilitate piracy.** The supported
  workflow is always "the user supplies their own legally-dumped disc."
- **Keep this project completely isolated from my other code.** Never reference, import
  from, link against, or copy from any of my other repositories. (I am separately
  developing a commercial game; it must remain entirely unentangled with this project.)

## Sources (user, 2026-12-05)

Sony's SDK manuals (GS, VU, SPU2, library references) are permitted sources of hardware
and library facts: "it's ok if it references Sony manuals, that means it's basing it off
hard facts". Cite the manual and section a table or rule comes from, like any other
source. A rule of 2026-10-21 excluded them ("no leaked/NDA documentation"); it was an
agent's inference, it removed work without my knowing, and it is withdrawn. Rule for the
future: a source restriction that would remove work or block a subsystem is mine to make;
ask me, and record the cost. Unchanged: the hard rules above (nothing disc-derived
committed, no disassembly in comments or docs), no code copied from emulators into the
port, the emulator-fork firewall, and public walkthroughs as leads only.

## My environment

- **Primary machine: Apple Silicon MacBook Pro (M1, arm64, macOS).** I do all interactive
  work here: reading code, Ghidra, objdiff, testing in PCSX2.
- I also have an **x86_64 Linux environment** and a **Windows machine** available.
- Assume the **period-correct PS2 build toolchain** (ee-gcc, or possibly Metrowerks
  CodeWarrior / MWCC via wibo) is best run in **x86_64 Linux, not natively on arm64.**
  Prefer a Docker `linux/amd64` container or a Linux VM for the compiler/build/match step.
  Only fall back to Windows if something genuinely requires it — and say so explicitly.
  (What was built: an arm64 Linux container image that runs the x86 compilers under qemu
  user mode + wibo; see "Toolchain & tooling conventions".)
- **For every tool you recommend, state where it runs:** native arm64 macOS, needs Rosetta,
  or needs the x86_64 Linux environment. When a step has both a macOS-native and a
  Linux/Docker path, show both and recommend one.

## Toolchain & tooling conventions

- **objdiff** (`encounter/objdiff`) is the heart of the matching loop. It has native macOS
  arm64 binaries — run it locally on the M1.
- **splat** is the disassembler/splitter that produces target objects for objdiff (Python,
  runs fine on arm64). Use its full-disassembly mode for objdiff target objects.
- **Compilers (established):** game code is Metrowerks CodeWarrior `mwccps2`: the default
  is the 2.3-991202 build, and 2.3.3 (most files) or 2.4 (two files) is selected per file
  via `// COMPILER:` (3.0 / 3.0.1 were tried and are not installed; no file uses them).
  SDK/low-memory code is ee-gcc 2.9-991111 (`// COMPILER: eegcc`; its 2.96 assembler is a
  per-file option). Both run via wibo/qemu inside the Apple `container` image
  `exterm-permuter` (`docker/permuter.Containerfile`), which is an **arm64** Linux image running the x86 tools under qemu
  user mode (not an x86_64 image; corrected 2026-12-05); `tools/decomp/build.py` drives it.
- **PCSX2** (the debugging fork `pcsx2-agent`, checkout `~/Developer/pcsx2-agent`, x86_64
  under Rosetta) runs the original for captures and lockstep comparisons (see
  "Verification toolkit").
- **Ghidra** runs on arm64 macOS with an arm64 JDK.
- Prefer cloning a reference template repo and adapting it over building scaffolding from
  scratch. Check any cloned repo for a Dockerfile first — it may solve toolchain setup.

## Target identity (PINNED — characterized 2026-05-22)

Decomp projects live or die on targeting exactly one build. Recorded below;
never silently change:

- Regional serial: `SCUS-97112` (USA, Sony first-party; boot ELF `SCUS_971.12`, VER 1.00, NTSC)
- Boot ELF SHA1: `2cca045edce7db2af2c865bd80b46f79661608f0`
- Boot ELF SHA256: `ee052236783e7d3e865754d3ff9fee71290addeb7d146c86caa7ff2724d1e17a`
- Boot ELF size: `1532624` bytes — ELF32 LSB MIPS, statically linked
- Original compiler: `Metrowerks CodeWarrior` — `MW MIPS C Compiler (2.3.1.01)`, PlayStation2
  (from `.comment`). NOT ee-gcc → matching compiler is `mwccps2`, run via wibo in the
  toolchain container. The exact shipped build was never obtained: the builds on hand
  (2.3-991202 and 2.3.3) reproduce almost everything between them, and the remaining
  near-misses include a compiler-version class (docs/fanout/NEARMISS_CENSUS.md).
- DWARF debug symbols present? `No` — `.shstrtab` is exactly 0x2d bytes, accounting only for
  `.shstrtab/.strtab/.symtab/.comment/.reginfo`; no `.debug_*`/`.mdebug`. `.symtab` has zero
  entries (effectively stripped). → Hardest tier: fully blind matching (like Sly1/ICO).
- Layout: one boot LOAD segment at vaddr `0x00100000` (filesz `0x175b00`, memsz `0x00723500`);
  a runtime overlay arena at vaddr `0x00823500` fed by modules in disc `OVERLAY/`.
- Entry point `0x00100008`; `$gp` = `0x0027D370` (crt0 builds 0x0027D370 from the high half
  0x28 and the low half -0x2C90 in a scratch register, then copies it into `$gp`). The loadable content is a single unnamed PROGBITS
  section, file `0x300..0x175E00` → vram `0x00100000`; splat auto-detects ~3014 functions.

## Scope & priorities

- A full matching decomp is the long game. Be honest about effort and never imply a 3D PS2
  game can be "ported in a weekend."
- Flag the **cheaper parallel win**: reverse-engineering the **asset file formats** and
  building extraction/viewer tools can deliver real modding value *long before* the code is
  matched. Help me weigh "advance the matching decomp" vs. "ship modding tools" at decision
  points.
- **End-state build architecture:** the goal is that a user supplies their own legal disc,
  the build extracts the assets to loose files, compiles the decompiled code, and *repacks*
  the assets into the original containers — producing the same game. So every asset
  extractor needs a matching **repacker** (loose files → byte-identical container). This is
  what makes the game genuinely moddable and extensible — assets live as editable separate
  files, and a rebuild reproduces the game.

## How to work with me

- I have a strong software-engineering background and am comfortable with C/C++, assembly,
  and reverse-engineering tools. Explain the *why* briefly — I want to understand the
  pipeline, not just run commands — but don't over-explain basics.
- Proceed **step by step.** Propose next steps; don't blindly execute multi-step plans
  without checkpoints. (The bootstrap path — template, objdiff, splat, container, first
  100% leaf — is long done; the current goal is below.)
- Give exact, copy-pasteable commands, labeled by environment (macOS-arm64 vs. Linux/Docker).
- When something needs a cross MIPS toolchain (e.g. an `ee`/`mips` objdump or binutils),
  tell me how to get an arm64-friendly build.

## Current goal (user, updated 2026-11-16)

**Finish line (user, 2026-11-19):** "take this project to the finish line (besides other
platforms and the launcher)". Then the user records a thorough run, both runs go through the
port (nothing missing, nothing faults), and only then performance work. The remaining-work
list is the port's `docs/FINISH_LINE.md`. Exact GS on the GPU (port `docs/GS_GPU_DESIGN.md`)
is approved as an experiment/demo; it must stay pixel-identical.
Performance goal (user, 2026-11-19): "optimize the hell out of this game across every metric
(while still remaining faithful to the original)" — CPU, energy, GPU, RAM, load time, disk,
latency, so many computers run it at maximum efficiency. Exactness is never traded.

The first level (2026-09-22) and the route to the first boss are done. Now:
port EVERY area to the original's behaviour (the second half: AREA14, 16, 17, 18,
20, 21 and the ending; state in the port's `docs/SECOND_HALF_AREAS.md` and
`AREA*_PORT.md`), record Claude's own guided run of the whole game as one
continuous chain (`docs/FULL_RUN_PLAN.md`), keep the decomp's C byte-identical,
and keep optimizing the pipeline (time, CPU/RAM, LLM usage: `docs/PIPELINE_PERF.md`).
Nothing counts as original until an original-instruction oracle or an original
capture confirms it ("a label is not evidence").

**Sound, back on the roadmap (user, 2026-12-05):** the port's Original output has no SPU2
core stage (no reverb, effect return, core master volumes or core routing). A first version
was removed on 2026-10-21 under the withdrawn source rule ("I wasn't aware we had removed
important code like that"); it is kept on the port's branches
`archive/codex2-spu2-core-stage` / `archive/codex2-spu2-removal`. Restoring it, checking it
against Sony's SPU2 manual and the fork's SPU2 tap, and wiring it into the Original output is
row S01 of the port's `docs/FINISH_LINE.md` (section 33), part of the finish line.

**Orchestration:** whoever coordinates the work loads the project skill
`orchestrator` (`.claude/skills/orchestrator/SKILL.md`): session start, lane briefs
and model tiers, worktrees, merge/verify, the hard-rules block for briefs, standing
user decisions, and pitfalls already paid for. Keep that skill, this file, the
port's CLAUDE.md, `docs/HANDOFF.md` and `docs/INDEX.md` current whenever the
pipeline or a standing decision changes — nothing may live only in chat history.

The finished port ships two profiles (user, 2026-09-23; rules in the port's
`docs/PORT_PROFILES.md`). **Original** is the default and the only thing fidelity
work measures: the exact GS framebuffer shown at 4:3, with no smoothing and no CRT
simulation. The original code is the oracle (user, 2026-09-27): what the code does is
reproduced; PS2 hardware timing is not (the disc answers at host speed, no
slowdown, no CRT; the recorded disc-drive timing is an optional switch, off by
default). The public list of fidelity features is the port's
`docs/FIDELITY_FEATURES.md`; every launcher option and pending user decision
is in the port's `docs/LAUNCHER_OPTIONS.md`. A PS2 compile target for the
port's game code is a future user goal. **Enhanced** adds the user's improvements as switches over the same
logic. Its cut-content items come from this repo's `docs/CURIOSITIES.md`.

## Verification toolkit

- `tools/verify_all.py` — six-stage gate (boot ELF byte-identical, 19/19
  overlays, matched_code floor, glTF, anim self-test, GS offset). Its `match`
  stage measures whatever is already in `build/obj` + `build/expected`: run
  `tools/decomp/build.py build` first (incremental since 2026-11-16: ~2 min cold, seconds when little changed; `--force` rebuilds all; run the gate with `.venv/bin/python tools/verify_all.py`, ~1 min) before quoting counts or judging
  a build-config change (last fresh count recorded: 2816/2818 units, 2026-11-17,
  commit 55fd86fa, docs/HANDOFF.md; the 2026-09-23 baseline was 2149/2210, 98.60%. These are
  ratios over COMPILED units: NEARMISS and stub units are outside the denominator, so
  neither is a share of the whole game; the per-function status is docs/FUNCTIONS.csv.
  Jump-table dispatchers link from C since local .rodata pinning,
  tools/decomp/rodata_pin.py).
  `--strict` (opt-in since 2026-12-05) turns any skipped stage into a failure and requires
  both objects of every unit first; the link check fails a short link, or a longer one
  whose extra bytes are not zero.
- Promotions go through `tools/match/integrate_nearmiss.py` (guards) and
  `tools/decomp/audit_link_provenance.py` (the linked object must really be the
  compiled C, not an assembly fallback).
- `tools/pcsx2_session.py` — drives the ORIGINAL game in the debugging FORK
  (`pcsx2-agent`'s app through its launcher; `ForkSession`, hidden): exact
  one-frame steps, pad input (reaches 0x810E70 two frames later), memory
  reads, snapshots with the displayed field. It is the one place the emulator's
  location lives (settings `PCSX2_AGENT_*`, table in `docs/PCSX2_FORK.md`); every
  other tool in both repositories takes it from there. Owned sessions only, under
  the run lock `build/.pcsx2.lock` (`owner.json`); never stop what you did not
  start. Save states: `build/startup-reference/fork-states/` (`manifest.json`) and the
  recordings' own folders; the adopted ones are in the new build's format, the rest keep
  the old base's, which the new build cannot load. The registered MCP server is `pcsx2-agent` (the fork's
  bridge, local scope, registered by `tools/register_pcsx2_agent_mcp.sh`; run that
  again after the repositories move; done for `~/Developer/Extermination/` on 2026-12-06);
  it loads its tools in new sessions.
- **PCSX2 v2.6.3 is retired** (user decision 2026-10-09; done 2026-10-10): its
  app and the 12 user slots are in the macOS Trash, and the legacy paths
  (`--emulator legacy`, `EXTERMINATION_PCSX2=legacy`) no longer work. Its
  captured data stays on disk and is still readable (`EM_REFERENCE=v263` in
  the port). Details: `docs/PCSX2_FORK.md` "Retiring the 2.6.3 app".
- Never move, mount, restore or "recover" the emulator install or its backups
  (user instruction).
- **The debugging fork is `pcsx2-agent`** (user, 2026-12-05 and 2026-12-06: "I want to
  first migrate extermination to the new pcxs2-agent"; done 2026-12-06):
  `~/Developer/pcsx2-agent` (https://github.com/FastestMolasses/pcsx2-agent), default
  branch `agent-debug` on upstream PCSX2 v2.9.217, x86_64: DebugServer protocol v2 with a
  frame store, watch tables, logging probes, divergence finder, an emulated-time SPU2
  audio tap, exact GS reads and boot-rooted recordings, plus an MCP bridge. No game and
  no personal data in it; this project reaches it through settings and its profile
  `config/pcsx2-agent-profile.json`. Read `docs/PCSX2_FORK.md` first, then the fork's
  `AGENTS.md` and `agent/docs/`. It is a separate GPL tool: agents that read its emulator
  or engine source never write port code or decomp `src/`.
- **Save states are per emulator base.** The new build (save version 0x9A5D) does not
  load the old fork's states (0x9A59), nor v2.6.3's (0x9A55). Recordings were regenerated
  by replay into new folders beside the old ones (`build/guided_play_agent/`,
  `build/drive_replay_guided_agent/`, `build/fork_refs_agent/`,
  `build/startup-reference/agent-states/`); what came out identical and what did not is
  the table in `docs/PCSX2_FORK.md` "What was regenerated". **One copy, done 2026-12-06:**
  `tools/adopt_regenerated.py apply --yes` put the 362 proven regenerated states in their
  old files' places (`build/adopted_regenerated.json`) and the four twin trees were removed
  (`docs/PCSX2_FORK.md` "One copy"). A recording's other files are never deleted. About
  350 old-format states with no regenerated copy stay as data (tests read memory out of
  them); no build on disk loads them (the old-base build was deleted; the fork's branch
  `base/v2.9.114` rebuilt would), and no tool needs one.
- The former checkout `../pcsx2-fork` and the `PCSX2-MCP` bridge were deleted on
  2026-12-06 (user: "Just permanently delete the old forks"); nothing names them.
- **Location (2026-12-06):** both repositories live in `~/Developer/Extermination/`, as
  `extermination-decomp` (this one) and `extermination-recomp` (the port; on GitHub
  `FastestMolasses/extermination-decomp` and `FastestMolasses/extermination-recomp`,
  renamed from `Extermination` and `extermination-port`; the old addresses redirect). Tools find each other as siblings
  by those folder names.

## Tests

- Tests exist to prove the port matches the original: the whole game since the
  goal moved past the first level (2026-11; the first-level-only scope below was
  the rule until then). Port tests follow the port's CLAUDE.md "Tests" section
  (~10 s default runs with exhaustive sweeps behind `EM_TEST_FULL=1`,
  headless — no windows — and the retirement rules). Decomp-side proof is the
  six-stage gate plus per-function objdiff; don't add long bespoke suites where
  a byte-matched function already proves the behavior.
- **Retire a test** when the user asks; when it covers a mechanism no longer on
  the live path; when it encodes non-original
  behavior; when a stricter test supersedes it; or when its module is certified
  (byte-matched original function + a passed full oracle sweep + exercised by the
  level smoke) — then shrink it to a smoke sample and keep the exhaustive
  variant only behind `EM_TEST_FULL=1`. Never retire a test to make a change
  pass; record retirements in the commit message and docs.
- Automated runs never put windows in front of the user: the native port is
  headless under test variables; PCSX2 runs hidden through `pcsx2_session.py`;
  never leave an emulator running.

## Temporary artifacts and cleanup

- Screenshots, captures, traces, emulator snapshots, scratch objects and lane
  builds go under ignored `build/<task>/` (or the session scratchpad) — never the
  repo root, `docs/` or `src/`. One folder per task so it can be removed as a
  unit.
- Never delete: `build/startup-reference/**` (original captures and save states =
  oracle inputs), the user's ISO/ELF/config, `extract/`, and receipts that a
  committed doc cites.
- Never delete a recording (user, 2026-11-01: they want to watch them again in the
  port): `build/fork_refs/**` (every recorded beat), `build/human_play/**` (the user's
  takes), `build/guided_play/**` (Claude's guided full run's kept chain; its failed tries in `build/guided_play/_tries/` are deleted once a stretch's kept take is verified, user 2026-11-02), and the port's `build/drive_replay*`, `build/rand_replay*`, `build/beat_rands`,
  `build/start_saves`, `build/boss_fight`. Disk cleanup never touches them.
- Clean up at checkpoints: (1) before a work package's final commit — delete its
  intermediate screenshots, snapshots (state.p2s / eeMemory / gs dumps), trial
  objects and permuter scratch not referenced by docs; (2) at session end —
  remove scratch trees, baseline checkouts, stray files in the repo root, and
  any running emulator, then update `docs/HANDOFF.md`; (3) whenever `build/`
  exceeds ~5 GB or artifacts are older than 7 days and unreferenced.
- Keep only the latest before/after screenshot pair per comparison topic.
- Clean only generated artifacts; never user files.
