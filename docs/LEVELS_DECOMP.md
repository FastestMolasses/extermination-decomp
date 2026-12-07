# Later-level decompilation coverage

Lane report, 2026-10-01 (Claude, level side track, decomp lane LDEC). This document lists every
boot-ELF function that the level census deltas of levels 2..11 recorded as executed, that is not
on the first-level census, and whose decomp source was still assembly or missing when this lane
started, and what it is now. It contains addresses, names, measurements and descriptions only:
no original instructions.

The first-level functions (the port's `docs/FIRST_LEVEL_CENSUS.md`, 1184 functions, and the C10
capture-lane rows of `docs/FIRST_LEVEL_DECOMP.md` section 7) belong to the first-level chain's
decomp lane and were not touched. Overlay functions of the deltas are covered by the per-area
overlay documents (`docs/AREAxx_OVERLAY.md`).

## 1. Result

Inputs: the census deltas `build/s87/census/{a01, a00, a02, a04, a22, a01u, a06, a06b, a01v,
a04b, a13, a19, a13b, a13c, a22b}_delta.json` (both their `functions` and `new_functions` lists;
`a22b` adds no function the others lack). Union of boot functions: 1637. Not on the first-level
census nor in `docs/FIRST_LEVEL_DECOMP.md`: 473. Their source markers on 2026-10-01 before this
lane: 254 compiled C, 174 NEARMISS C, 43 CodeWarrior `asm` bodies, 1 `INCLUDE_ASM` stub
(`func_001F6FB0`) and 1 row without a file of its own (`func_001C2FF0`, the splat false-split
tail of `func_001C2770`, whose NEARMISS C already covers it).

The 45 assembly / stub / missing rows now stand as follows (section 3 has one row each):

| Now | Functions | Meaning |
|---|---:|---|
| C, byte-matched | 31 | The asm body was replaced by C that objdiff rates 100% in the build's own report (`tools/decomp/build.py`, boot ELF byte-identical). |
| asm body + companion C | 12 | The asm body stays (it links byte-identically and is a matched unit); readable C with a NEARMISS header is in `src/readable/<f>.c`, and the asm file ends with a pointer to it (the convention of `docs/FIRST_LEVEL_DECOMP.md`). |
| NEARMISS C | 1 | `func_001F6FB0`, the former `INCLUDE_ASM` stub, is now a `// NEARMISS` file (readable C; the linker uses the `.s`). |
| covered already | 1 | `func_001C2FF0` (see above). |

(Update 2026-10-02, lane DMATCH, section 7: four of the 12 companions, func_001BE5F0,
func_0021BE40, func_001D0D60 and func_0019F680, are now byte-matched C; 35 C, 8 asm body +
companion. Section 3 keeps the 2026-10-01 rows.)

(Update 2026-10-02, lane DFIX2, section 8: func_0021BE40 and func_001D0D60 now link from their
compiled C, as does func_001BBD20 of section 6; func_0011C128 and func_001D6DD0 link from their
compiled asm bodies. matched_code is now 2159/2214.)

Every one of the 45 now has readable C. All 31 byte-matched functions link from their compiled
C: 19 did at once, and the other 12, which `tools/decomp/fill_unmatched.py` still forced to the
original assembly through stale `SIZE_DRIFT_FORCE_ASM` entries, were released by lane DFIX the
same day (section 6).

matched_code is unchanged by this lane (2155/2211, 98.65%): the replaced asm bodies were matched
units already. (Lane DFIX's correction of func_001BBD20 later made it 2156/2211, 98.66%; section 6.)

## 2. Method

1. **List.** Union of the delta files' boot rows, minus `build/s87/census/route_functions.json`
   (the first-level census) and the function rows of `docs/FIRST_LEVEL_DECOMP.md`; each left row
   classified by its `src/<f>.c` marker.
2. **Decode.** m2c (`tools/m2c`, cleaned by `tools/match/m2c_clean.py`) gave a first draft; every
   function was rewritten by hand against the original instructions (argument registers the callee
   reads, stack frames, field widths, branch shapes) with the callee prototypes taken from
   already-matched callers. The port files that cite each address (section 3, port
   cross-reference) were read as a cross-check of the semantics only; a port label is not
   evidence.
3. **Match.** Private scratch harness `build/ldec/` (ignored): mwcc 2.3.3 for game code, ee-gcc
   2.9-991111-01 for the SDK libm / libc rows, mwcc 991202 / 2.4 swept where useful; the expected
   object is normalised exactly as `build.py` does (scratchpad symbols, per-file `// SPAD:`).
   A handful of source variants per function (the idioms of section 4); no permuter.
4. **Install.** 100% C replaced the asm body; the rest became companions (asm bodies) or a
   NEARMISS file (the stub). `tools/check_no_disassembly.py` is clean on every touched file.

## 3. Coverage table

"first beat" is the first census beat (game order) that ran the function. "objdiff %" is the C
measured against the original (100.00 = byte-identical in the build's objdiff report; companions
and the NEARMISS file are measured on the scratch build). "links as" is
`tools/decomp/audit_link_provenance.py` after the final build.

| function | address | bytes | first beat | now | objdiff % | compiler | links as | note |
|---|---|---|---|---|---:|---|---|---|
| func_0011C128 | 0x0011C128 | 0x39C | a01r_00_to_train_room | asm body + companion C | 87.62 | ee-gcc | original assembly (.s; SIZE_DRIFT_FORCE_ASM) | ee-gcc register allocation and the schedule of the reduction (semantics follow the instructions, incl. the path for tiny x) |
| func_0011E0A8 | 0x0011E0A8 | 0x9C | a04b_03_reader | asm body + companion C | 78.21 | ee-gcc | compiled asm body | ee-gcc keeps x in a GPR and fills the likely-branch slot with the integral store; register choice |
| func_00123020 | 0x00123020 | 0x144 | a06_02_keypad | asm body + companion C | 0.00 | ee-gcc | compiled asm body | hand-written MMI strcmp (parallel subtract / pack of quadwords); companion states the algorithm |
| func_0012B850 | 0x0012B850 | 0x118 | a01v_01_gap_jump | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C | Linked from C since lane DFIX removed its stale SIZE_DRIFT_FORCE_ASM entry (section 6). |
| func_0012D850 | 0x0012D850 | 0xE8 | a00_09_ne_room_out | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C | Linked from C since lane DFIX removed its stale SIZE_DRIFT_FORCE_ASM entry (section 6). |
| func_0012E3A0 | 0x0012E3A0 | 0x1B8 | a04b_03_reader | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_00133DB0 | 0x00133DB0 | 0x78 | a04b_03_reader | asm body + companion C | 88.00 | mwcc 2.3.3 | compiled asm body | the empty-then branch shape around +0x54 and the speculated constant in the last compare |
| func_00142330 | 0x00142330 | 0x184 | a13c_05_boom | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C | Linked from C since lane DFIX removed its stale SIZE_DRIFT_FORCE_ASM entry (section 6). |
| func_0015B030 | 0x0015B030 | 0xF8 | a01_07_level_exit | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C | Linked from C since lane DFIX removed its stale SIZE_DRIFT_FORCE_ASM entry (section 6). |
| func_0015B610 | 0x0015B610 | 0x160 | a01_04_return_north | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C | Linked from C since lane DFIX removed its stale SIZE_DRIFT_FORCE_ASM entry (section 6). |
| func_00163D50 | 0x00163D50 | 0x13C | a01_04_return_north | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C | Linked from C since lane DFIX removed its stale SIZE_DRIFT_FORCE_ASM entry (section 6). |
| func_001790B0 | 0x001790B0 | 0x9C | a01_s5_duct | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_0017F240 | 0x0017F240 | 0xE0 | a01_00_train_room | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_00181430 | 0x00181430 | 0xAC | a06_s1_bar | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C | Linked from C since lane DFIX removed its stale SIZE_DRIFT_FORCE_ASM entry (section 6). |
| func_00183250 | 0x00183250 | 0x1A0 | a01_04_return_north | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C | Linked from C since lane DFIX removed its stale SIZE_DRIFT_FORCE_ASM entry (section 6). |
| func_00183440 | 0x00183440 | 0x94 | a13_05_shaft | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_00191120 | 0x00191120 | 0xEC | a01_00_train_room | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C | Linked from C since lane DFIX removed its stale SIZE_DRIFT_FORCE_ASM entry (section 6). |
| func_00193D90 | 0x00193D90 | 0x118 | a00_09_ne_room_out | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C | Linked from C since lane DFIX removed its stale SIZE_DRIFT_FORCE_ASM entry (section 6). |
| func_0019F680 | 0x0019F680 | 0xA8 | a06_s1_bar | asm body + companion C | 97.10 | mwcc 2.3.3 | compiled asm body | load order of the two table bases, register choice in the element loads; CW alignment nop before the shared return |
| func_001A8E80 | 0x001A8E80 | 0xBC | a02_02_ladder_escape | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_001AA640 | 0x001AA640 | 0xB8 | a02_01_switch | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_001B2BF0 | 0x001B2BF0 | 0x104 | a04b_03_reader | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C | Linked from C since lane DFIX removed its stale SIZE_DRIFT_FORCE_ASM entry (section 6). Per-file `// SPAD: 0x700031D0`. |
| func_001B7670 | 0x001B7670 | 0x60 | a00_04_cage_terminal | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_001BDE60 | 0x001BDE60 | 0x158 | a04b_04_lift | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_001BE5F0 | 0x001BE5F0 | 0xC4 | a04_05_progression_exit | asm body + companion C | 92.35 | mwcc 2.3.3 | compiled asm body | no dead join-head copy after the final b; zone pointer register |
| func_001C2FF0 | 0x001C2FF0 | 0x9F8 | a00_02_south_route | covered by func_001C2770 | — | mwcc 2.3.3 | — | Splat false-split tail of func_001C2770; its readable C is the NEARMISS file src/func_001C2770.c (one function, 0x1278 bytes). No file of its own. |
| func_001C48C0 | 0x001C48C0 | 0x9C | a02_05_progression_exit | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_001C4960 | 0x001C4960 | 0x98 | a02_00_duct | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_001C4AF0 | 0x001C4AF0 | 0xAC | a01r_03_door16 | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_001C4BA0 | 0x001C4BA0 | 0x108 | a13_05_shaft | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_001C5050 | 0x001C5050 | 0x58 | a00_10_progression_exit | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_001D0400 | 0x001D0400 | 0xAC | a01_07_level_exit | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_001D0D60 | 0x001D0D60 | 0x1BC | a01_s5_duct | asm body + companion C | 94.32 | mwcc 2.3.3 | original assembly (.s; SIZE_DRIFT_FORCE_ASM) | FPR coloring of the blend weights (f20/f21 swapped) and the cvt schedule |
| func_001D6DD0 | 0x001D6DD0 | 0x90 | a00_09_ne_room_out | asm body + companion C | 40.6 | mwcc 2.3.3 | original assembly (.s; SIZE_DRIFT_FORCE_ASM) | packed-word schedule + registers (991202 69.0) |
| func_001D7000 | 0x001D7000 | 0x7C | a00_09_ne_room_out | asm body + companion C | 98.39 | mwcc 2.3.3 | compiled asm body | register allocation |
| func_001DEDB0 | 0x001DEDB0 | 0x28 | a00_09_ne_room_out | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C | Linked from C since lane DFIX removed its stale SIZE_DRIFT_FORCE_ASM entry (section 6). |
| func_001DEE80 | 0x001DEE80 | 0x34 | a00_09_ne_room_out | asm body + companion C | 78.54 | mwcc 2.3.3 | compiled asm body | IPA wall (a1 kept in a1 across the same-TU leaf func_001DEDB0) |
| func_001DEEC0 | 0x001DEEC0 | 0x20 | a00_09_ne_room_out | asm body + companion C | 66.38 | mwcc 2.3.3 | compiled asm body | IPA wall (same) |
| func_001EFFD0 | 0x001EFFD0 | 0x88 | a00_02_south_route | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_001F4E40 | 0x001F4E40 | 0xF4 | a02_01_switch | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_001F6FB0 | 0x001F6FB0 | 0x800 | a00_09_ne_room_out | NEARMISS C (former INCLUDE_ASM stub) | 62.77 | mwcc 2.3.3 | original assembly (.s; NEARMISS) | VU0 macro code written as C float arithmetic; register allocation and schedule |
| func_00207CA0 | 0x00207CA0 | 0x24 | a06_02_keypad | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_00207CD0 | 0x00207CD0 | 0x24 | a06_02_keypad | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_0021BD60 | 0x0021BD60 | 0xE0 | a00_04_cage_terminal | C, byte-matched | 100.00 | mwcc 2.3.3 | compiled C |  |
| func_0021BE40 | 0x0021BE40 | 0x90 | a04b_03_reader | asm body + companion C | 90.83 | mwcc 2.3.3 | original assembly (.s; SIZE_DRIFT_FORCE_ASM) | branch layout of the float test |

### Port cross-reference

Port files (`../extermination-recomp/src/game/`) whose text cites each address (first three by name;
a citation is a pointer for review, not evidence of a verified translation):

- func_0011C128: em_area02_misc
- func_0011E0A8: em_level8_port_creature
- func_00123020: em_area06_port
- func_0012B850: em_area01_exita, em_level8_port_gap
- func_0012D850: em_area01_exita, em_area00_low
- func_0012E3A0: em_level8_port_creature
- func_00133DB0: em_level8_port_creature
- func_00142330: none
- func_0015B030: em_area01_exitb
- func_0015B610: em_area01_render_frame, em_area11_bindings, em_level_smoke_test
- func_00163D50: em_player_fall
- func_001790B0: em_player_closure_0e_18
- func_0017F240: em_player_closure_0e_18, em_player, em_player_hang
- func_00181430: em_player_closure_10_12_19
- func_00183250: em_area01_math_player, em_area01_render_frame, em_area11_bindings
- func_00183440: em_area01_render_frame, em_level9_port_exit, em_player_stage_live
- func_00191120: em_area06_port_node, em_camera_follow_original
- func_00193D90: em_camera_area11_specials, em_camera_leftovers, em_camera
- func_0019F680: em_area06_port, em_area06_port_node
- func_001A8E80: em_area02_misc, em_coll_list_passes, em_collision_world
- func_001AA640: em_area02_misc
- func_001B2BF0: em_level8_port_probe, em_level8_port_creature
- func_001B7670: em_area00_low
- func_001BDE60: em_level8_port_lift
- func_001BE5F0: em_area04_port, em_level9_port_anim
- func_001C48C0: em_area02_math
- func_001C4960: em_area02_math
- func_001C4AF0: em_area02_math
- func_001C4BA0: em_level9_port_anim
- func_001C5050: em_area00_world
- func_001D0400: em_area01_exitb, em_area01_exita
- func_001D0D60: em_area01_math_owner, em_area01_room, em_area04_port
- func_001D6DD0: em_area00_hud, em_area00_fx_gs
- func_001D7000: em_area00_hud, em_static_world
- func_001DEDB0: em_area00_hud, em_render_context
- func_001DEE80: em_area00_low, em_area00_hud, em_render_context
- func_001DEEC0: em_area00_hud, em_area00_low, em_render_context
- func_001EFFD0: em_area00_fx_spawn, em_area00_low, em_level8_port_creature
- func_001F4E40: em_area02_misc, em_area02_math
- func_001F6FB0: em_area00_fx_glow
- func_00207CA0: em_area06_port
- func_00207CD0: em_area06_port
- func_0021BD60: em_area00_low, em_area00_world
- func_0021BE40: em_level10_port_boot, em_level8_port_creature

## 4. Levers used

All are from `docs/fanout/MATCHING_GUIDE.md` and `docs/FIRST_LEVEL_DECOMP.md` section 4; none is
new, but these rows confirm them on later-level code:

- **Relocated scratchpad externs keep branch delay slots empty.** A literal `0x7000xxxx` address
  lets mwcc speculate its upper-half load into a conditional branch's delay slot; naming the
  scratchpad byte as `extern` (global `_SPAD_SYMS` 0x70003B8D / 0x70003B91, or a per-file
  `// SPAD: 0x700031D0`) gives the original's empty slots: func_001B7670 (45.21 -> 100),
  func_001B2BF0 (96.77 -> 100).
- **`case K: default:`** keeps the compare of a value that shares the default body and the
  original's dead constant in the first branch's delay slot: func_001DEDB0 (87.80 -> 100),
  func_001C4960 (`case 3: default:`).
- **Pointer-typed prototypes** for pass-through arguments: func_001C5050 (90.91 -> 100, the
  argument order of func_001D7FA0 follows the pointer types).
- **Negated tests / branch arms in the original's order**: func_00191120 (`if (!(d <= step))`,
  80.42 -> 100), func_0015B030 (`if (!(x < 2)) ... else ...`, 90.32 -> 100), func_0012E3A0 (split
  `||` into two early returns, 97.64 -> 100), func_0021BD60 (one combined condition with the
  shared return-1 tail, 72.68 -> 100), func_0017F240 (`x != (z = 0.0f)`, idiom-23, 93.84 -> 100).
- **idiom-28 strict relational respell**: func_00163D50 (`> 1` for `>= 2`), func_0021BD60
  (`== 0x21 || == 0x22` for the unsigned range test).
- **Declaration order / compound spellings**: func_001790B0 (`int i` before the table pointer,
  `<= 6`), func_00183440 (`*p += 1.0f` then re-read), func_001F4E40 (one variable updated in
  place, `a *= t; a >>= 8; ...`), func_001A8E80 (the y difference built in a local with `-=`),
  func_00183250 (an int-returning prototype cast to short at the call, so the original's
  sign-extension appears).
- **Struct member for a doubleword at an offset**: func_00207CA0 / func_00207CD0 (the 64-bit
  texture word read as `p->q78`, 20.33 -> 100).

## 5. Gate and open items

Final run (build lock held, 2026-10-01 19:52-20:05): `tools/decomp/build.py build` and `objdiff`
rc 0, `.venv/bin/python3 tools/verify_all.py` all six stages PASS: boot ELF byte-identical
(0x175b00 loadable bytes), 19/19 overlays, matched_code 98.65% (2155/2211), glTF, anim self-test,
GS offset. The build's objdiff report rates all 31 byte-matched functions 100.0.
`audit_link_provenance.py`: no copied-text, relocation or pinned-rodata mismatches; the 19
byte-matched functions not on a force list link from their compiled C with copied text and
relocations equal to the prepared object.

**Stale `SIZE_DRIFT_FORCE_ASM` entries: resolved** (lane DFIX, section 6). The 12 functions this
section listed (func_0012B850, func_0012D850, func_00142330, func_0015B030, func_0015B610,
func_00163D50, func_00181430, func_00183250, func_00191120, func_00193D90, func_001B2BF0,
func_001DEDB0) now link from their compiled C.

**Open.**

- Near-miss walls: func_001DEE80 / func_001DEEC0 are the intra-TU register analysis wall
  (they call the same-unit leaf func_001DEDB0; a static-helper link step would promote them);
  func_001D7000 (98.39) and func_0019F680 (97.10) are register allocation / load order;
  func_001D0D60, func_001BE5F0, func_0021BE40, func_00133DB0 are branch-shape or FPR colouring
  residuals; func_001D6DD0 is a schedule difference (mwcc 991202 measures 69.00 on the same C).
- func_00123020 (strcmp) is hand-written MMI code; the companion states the algorithm.
- func_001F6FB0 uses VU0 macro instructions; its NEARMISS C writes them as FPU arithmetic.
- The port's census for the later levels should pick up the "Decomp" status of these rows at
  its next recount.

## 6. Force-asm cleanup and NEARMISS body corrections (lane DFIX, 2026-10-01)

**Force-asm cleanup.** The 12 stale entries of section 5 were removed from
`SIZE_DRIFT_FORCE_ASM` in `tools/decomp/fill_unmatched.py` (nothing else in that file changed).
Proof (build lock held, 21:43-21:53): `tools/decomp/build.py build` rc 0; `.venv/bin/python
tools/verify_all.py` all six stages PASS (boot ELF byte-identical, 19/19 overlays, matched_code
98.65%, 2155/2211); `tools/decomp/audit_link_provenance.py`: each of the 12 has route
`compiled_object_ordinary_c` with the filler's text and relocations equal to the prepared
object, and no copied-text, relocation or pinned-rodata mismatch anywhere. objdiff rates each
of the 12 at 100.0 in that build.

**NEARMISS body corrections.** The decomp C that the level port lanes (port docs/LEVEL8..11_PORT.md,
AREA04_PORT.md) found wrong against the original instructions was corrected after the
instructions were re-read: func_00118418, func_001E4610, func_001424C0, func_001459A0,
func_0019A6F0, func_001CDDC0, func_001BD9F0, func_00196CE0, func_001C1030, func_00118790,
func_001305B0, func_001C1A80 (all stay NEARMISS) and func_001BBD20 (ordinary C, now objdiff
100%; it still links from the `.s` through its own `SIZE_DRIFT_FORCE_ASM` entry, which this
lane was not asked to remove: a candidate for the next cleanup). Each change, the scratch
original-instruction harness that checked it, and the points checked without a change are in
`docs/FINDINGS.md` "NEARMISS body corrections from the level side-track lanes". Final gate
(build lock held, 22:04-22:17): build rc 0, verify_all all six stages PASS (boot ELF
byte-identical, 19/19 overlays, matched_code 98.66%, 2156/2211: func_001BBD20 is the new
matched unit), audit_link_provenance with no mismatches.

**Review fix round (2026-10-01).** func_001305B0's state 1 keeps the original's re-read of
owner+0x30 for func_001B12B0 (objdiff 99.19; the intermediate direct-result form scored 99.00
with the same behaviour); func_001E4610's header no longer calls the func_001CE660 argument
loads a dead prefetch. FINDINGS wording made exact (the four outcomes the harness cannot reach,
the source of func_001CDDC0's S/T/Q rounding difference), plus pinned harness cases for the
review's named survivors and two equivalence arguments (FINDINGS, same section). Gate under the
build lock, 22:55-23:07: build rc 0, verify_all all six stages PASS (boot ELF byte-identical,
19/19 overlays, matched_code 98.66%, 2156/2211), audit_link_provenance with no copied-text,
relocation, pinned-rodata or missing-filler mismatch.

## 7. Near-miss matching pass outside the first level (lane DMATCH, 2026-10-02)

Scope: the 22 overlay NEARMISS functions of AREA06, 07, 13, 14, 15, 16, 17, 19 and 21, and the
13 later-level rows of section 3 that were still not byte-matched C (the 12 asm bodies with
companions and the NEARMISS file func_001F6FB0). First-level census functions were not touched.
Each function got a bounded attempt: a compiler sweep (mwcc 991202 / 2.3.3 / 2.4; the 3.0 and
3.0.1 builds are not installed), the levers of `docs/fanout/MATCHING_GUIDE.md`,
`docs/FIRST_LEVEL_DECOMP.md` sections 4 and 9 and the AREA overlay lever lists (about 5-20
source variants per function), and for register / scheduling residuals the decomp-permuter
(mwcc 2.3.3, the tuned weights of `tools/permuter/run_func233.sh`, 500 s at 3 jobs; overlay
candidates are scored on relocation-resolved text against the extracted overlay bytes).
Scratch (git-ignored): `build/dmatch/` (variant harness `var.py`, boot harness `boot/`,
permuter dirs `perm/`, gate `gate.sh` and its logs).

### Result

**Byte-matched and promoted: 9** (5 overlay, 4 boot).

| function | before | lever |
|---|---:|---|
| func_overlay_AREA13_00827F50 (runtime 0x827F90) | 98.46 | The spark counter is set (`i = 4;`) at the top of the block, before the two vector setups, and the loop is `i++; while (i != 0) { ...; i--; }`. mwcc 2.3.3 then keeps the original's run-time increment, zero test and count-down, with the counter in s0 and self in s1. |
| func_overlay_AREA19_00824BA0 (0x824BE0) | 98.66 | In the second func_001CFA60 call of each case the phase +0x1F0 is read into a local before the random fraction is built: f12 is loaded first and a0 / a1 last, as in the original. |
| func_overlay_AREA19_00826BD0 (0x826C10) | 99.94 | `(x = 15.0f) + *p` puts the constant in f1 and the loaded value in f0; the last rest-height read (+0x2E8, after the +0x4C method) is a `volatile` read, which keeps it ahead of the +0xB4 load (idiom-22). |
| func_overlay_AREA19_00829A30 (0x829A70) | 99.53 | Declaration order: the child pointer before the +0x2E8 slot pointer (child in s0, slot pointer in s1). |
| func_overlay_AREA21_0082A190 (0x82A1D0) | 97.50 | The target +0x1F4 is read through a `volatile` load into a local before the func_0011DF78 call, so +0xC4 is reloaded after its store as in the original (the "reload versus forward" residual); the new target is stored inside the compare, `(*target = ...) > +0xC4`, which keeps the stored value in its register. |
| func_001BE5F0 | 92.35 | The second test as an empty then-branch, `if (h <= r) { } else { return 0; }`, then `return 1;`: the original's branch to a return-1 block and its dead join-head copy. |
| func_0021BE40 | 90.83 | One combined `||` condition with `return 1;` and a final `return 0;` (the func_0021BD60 lever of section 4). |
| func_001D0D60 | 94.32 | Declaration order `float w; float frac;` (fraction in f21, weight in f20). |
| func_0019F680 | 97.10 | obj+0x1C read through a `volatile int` (loaded before the table base, as in the original) and the three floats read as fields of a 12-byte struct indexed by the halfword index. |

The overlay files dropped their `// NEARMISS` line and compile (`compile_overlay_src.py`); the
boot functions went through `tools/match/integrate_nearmiss.py` at threshold 100 (KEEP, 100.0
after relocation injection) and replaced their asm bodies; their `src/readable/` companions
were deleted. func_001BE5F0 and func_0019F680 link from their compiled C. func_0021BE40 and
func_001D0D60 are objdiff 100% but still link from the `.s` through their
`SIZE_DRIFT_FORCE_ASM` entries in `tools/decomp/fill_unmatched.py`, which this lane was not
allowed to edit: two candidates for the next force-list cleanup (with func_001BBD20 of section
6). matched_code is unchanged (2156/2211): the asm bodies were matched units already, and
overlay C is not an objdiff unit.

**The volatile-read lever.** Three of the nine (and the earlier 0x825C70 extern lever of
AREA21) are load-order or reload residuals that a `volatile` read of one field fixes without
changing what is read: mwcc 2.3.3 keeps a volatile load in place, so it neither forwards a
stored value into it nor schedules it after a neighbouring load. It did not fix the AREA15
twins (whole-struct volatile 94.94, selective reads 93.38-96.11) or AREA17 0x825560.

### Walls (bounded attempt, not matched)

| function | best | attempt and residual |
|---|---:|---|
| func_overlay_AREA06_00823B10 | 97.12 | 12-byte table copies: the original moves the last word through a GPR, mwcc through an FPR. Struct / union element types (char, short, unsigned, padded) added to the earlier list; all 97.12. |
| func_overlay_AREA07_00823550 | 99.88 | The 2^31 divisor is built in a2 by the original, a0 by mwcc. Inline helper (98.51), rand result as int / float local, operand orders: unchanged. Permuter: no better candidate. |
| func_overlay_AREA13_00829A60 | 94.23 | The state byte is loaded into a2 before the self copy. Unused block pointer, 2 and 3 parameters, a switch local, a `volatile` state read: unchanged (the AREA16 0x8237A0 wall). Permuter: 96.50 by objdiff through unrelated rewrites (a do-while wrapper, a shared 0x8001 local) that leave the dispatch residual; not kept. |
| func_overlay_AREA14_00823DF0 | 95.96 | mwcc 2.3.3 / 2.4 re-emit the dead slot-filler copies (idiom-13b) that the original lacks; 991202 drops them but fills the call slots differently (87.88). A compiler-build difference; not re-tried beyond the sweep. |
| func_overlay_AREA15_00824030 | 95.13 | Same class as AREA14 0x823E30 (sweep only). |
| func_overlay_AREA15_008253F0 / 00825CD0 | 96.42 / 96.45 | Reloads of 0x70003A2C after its store: `volatile` struct and selective volatile reads of +0x0 / +0xC (93.38-96.11). RESOLVED 2026-11-17 (lane MATCH-7): four separate scratchpad externs in place of one struct; the swing product stored to 0x70003A24 and read back (the register-to-itself float move); the clamped angle stored through the literal address and re-read through the extern (a true reload); the phase step as one condition expression; the +0x1F4 compare through self. |
| func_overlay_AREA16_00823760 | 98.27 | Same state-byte residual as AREA13 0x829AA0 (volatile state read unchanged). Permuter: no better candidate. |
| func_overlay_AREA16_00823CE0 | 99.34 | RESOLVED 2026-11-17 (lane MATCH-OVL2): byte-identical and compiled (state 1 walks the block pointer itself; locals declared in first-use register order). Earlier: Saved-register order in the case-1 loop (5040 declaration orders earlier). Permuter: 99.47 by swapping the two pointer increments at the loop end; the saved-register residual remains; not applied. |
| func_overlay_AREA16_00824650 | 99.04 | The D_00810809 == 1 compare to the default body: case 1 with its own copy of the body (91.81-98.06, mwcc does not merge it), plus a loop-padding nop. |
| func_overlay_AREA16_008252D0 | 92.05 | List scheduling of the packet loop (sweep only). RESOLVED 2026-11-17 (lane MATCH-OVL2): the size stored inside the product and read back, 0.3 as `3.0f / (float)t`, 0.0001 added before the seed step; byte-identical and compiled. |
| func_overlay_AREA17_00825520 | 99.41 | The 0x70003A20 load before the 0x70003A24 store: volatile reads, locals, compound forms (98.66-99.50, all change size). Permuter best scored 99.17 by objdiff (worse). RESOLVED 2026-11-17 (lane MATCH-7): the range-test words 0x70003A20 / 0x70003A24 as relocated externs, with the squared range stored and read back for the compare (`D_70003A24[0] = D_70003A24[0] * k; if (!(D_70003A20[0] <= D_70003A24[0]))`); the re-read is the register-to-itself float move. |
| func_overlay_AREA19_00823740 | 99.39 | Branch-target padding nop in a different place (sweep only). |
| func_overlay_AREA19_00823CD0 | 93.11 | List scheduling of the flame / smoke loops (sweep only). RESOLVED 2026-11-17 (lane MATCH-OVL2): size products before the random, a direct extern store, 20.0 as an int local converted to float; byte-identical and compiled. |
| func_overlay_AREA19_008273F0 | 94.91 | The (self + 0x1F0) + 0xF4 store pointer: block-pointer locals of four types and placements (83.83-90.68). Permuter: candidates at 94.91 (no gain). |
| func_overlay_AREA21_00825AC0 | 97.59 | 0.1 is materialised before 1.0 in the original: argument locals, assignment expressions, volatile reads (97.45-98.43, same 8 differing words). Permuter: no better candidate. RESOLVED 2026-11-17 (lane MATCH-A21): 0.1 as an int local converted to float, `1.0f / (float)t` with `int t = 10`; byte-identical and compiled. |
| func_overlay_AREA21_00827380 | 96.50 | The block pointer built last: removing the `blk` local cuts the differing words from 22 to 9 (objdiff 95.86, not kept); staged floats (96.24). Its jump table would also need pinning. RESOLVED 2026-11-17 (lane MATCH-7): both float arguments of the func_001FC3C0 call as int-staged constants in float locals (150.0 and 4096.0), and the block pointer written in the argument list with no function-scope local; the jump table is placed by jt_pin.py. |
| func_0011C128, func_0011E0A8 | 87.62, 78.21 | ee-gcc libm leaves: the SDK-leaf wall of `docs/FIRST_LEVEL_DECOMP.md` section 9 (sweep only). |
| func_00123020 | 0 | Hand-written MMI strcmp: no C form. |
| func_00133DB0 | 88.00 | The +0x54 test branches over a `b` to the exit: empty then, else-return, one-case switch, goto, early-return chain, volatile reads (88.00-91.33). |
| func_001D6DD0 | 40.61 | Packed-word spellings (34.97-40.61); mwcc 991202 57.47, 2.4 51.81 on the same C. |
| func_001D7000 | 98.39 | Register allocation of the packet writer: local / global spellings (38.32-98.39). Permuter: no better candidate. |
| func_001DEE80, func_001DEEC0 | 78.54, 66.38 | Intra-unit register analysis wall (section 5): needs a static-helper link step. |
| func_001F6FB0 | 62.77 | VU0 macro code: no C form. |

### Gate

Under the decomp build lock (`build/dmatch/gate.sh`, lock 07:36:59-07:55:44 UTC): the five
overlay files installed and the boot integrator run (4 KEEP); `compile_overlay_src.py` and
`tools/overlay/build.py --area ... --no-extract --no-yaml --no-splat` for AREA13, AREA19 and
AREA21 (each "1/1 overlays passed", full files byte-identical: AREA19 50048 bytes, AREA21
42880 bytes); `config/overlays/AREA13.lds` and `AREA19.lds` regenerated; full
`tools/decomp/build.py build` and `objdiff` rc 0; `.venv/bin/python tools/verify_all.py`: all
six stages PASS (boot ELF byte-identical, 0x175b00 loadable bytes; 19/19 overlays;
matched_code 98.66%, 2156/2211; glTF; selftest; gs-offset). The objdiff report rates the four
boot functions 100.0. `audit_link_provenance.py`: no copied-text, relocation, pinned-rodata or
missing-filler mismatch; func_001BE5F0 and func_0019F680 route `compiled_object_ordinary_c`
with text and relocations equal to the prepared object. Overlay provenance
(`build/dmatch/prov.py`): every linked AREA13 / AREA19 / AREA21 filler object (132) equals its
compiled `.text` outside relocation fields, the five new ones included.
`tools/check_no_disassembly.py` is clean on every touched file.

Bounded mutation sweep (one constant or offset per promoted function: 15.0 -> 15.5, i = 4 -> 3,
the volatile +0x1F4 -> +0x1F0, phase +0 -> +4, 0.25 -> 0.5, +0x20E -> +0x20C, .y -> .z, +4 -> +8,
1.0 -> 2.0): no mutant stays byte-identical (99.88-100.00 with 1 differing word).

## 8. Force-asm cleanup and NEARMISS body corrections, second round (lane DFIX2, 2026-10-02)

**Force-asm cleanup.** `audit_link_provenance.py` before this lane listed 66
`SIZE_DRIFT_FORCE_ASM` entries whose unit objdiff rates 100: 3 ordinary C (func_001BBD20,
func_001D0D60, func_0021BE40) and 63 CodeWarrior asm bodies (the class the 2026-09-23 note in
`tools/decomp/fill_unmatched.py` left open). Removed: the 3 ordinary-C entries and the 45 asm-body
entries that are neither on the first-level census nor in `docs/FIRST_LEVEL_DECOMP.md` (the list
is in the fill_unmatched note; it includes func_0011C128 and func_001D6DD0 of section 3). Every
removed unit's compiled `.text` fits its slot (0 to 12 bytes under) and carries no data section.
The 15 first-level asm bodies of the same class stay listed (first-level chain's files):
func_0010C0C8, func_0010C290, func_0010C2F8, func_0010C360, func_0010C3C8, func_0011DE90,
func_0011E2A8, func_00177460, func_0019A310, func_0019ED80, func_0019F330, func_001A4D10,
func_001B1EA0, func_001CF470, func_00205F90. Nothing else in that file changed.

**NEARMISS body corrections.** The six logic notes of the port lanes L12T / L13T (port
docs/LEVEL12_PORT.md and LEVEL13_PORT.md section 0) were applied after the instructions were
re-read, plus the twin func_0011E520 of func_0011E420: func_0016EF50 (five points), func_0011E420,
func_0011E520, func_0013C8C0, func_001B2F70, func_00139E00, func_00139240. Three became
byte-identical in the process and were promoted through `tools/match/integrate_nearmiss.py`
(threshold 100, KEEP; the integrator's NEARMISS.md row removals were undone, the registry is
append-only, new rows appended instead): func_0016EF50 (90.09 -> 100), func_0011E420 and
func_0011E520 (91.97 -> 100, ee-gcc). The other four stay NEARMISS: func_0013C8C0 93.31 -> 94.02,
func_00139E00 96.86 -> 97.03, func_00139240 99.15 -> 99.57, func_001B2F70 98.37 -> 98.59. Each
change, the levers, the scratch original-instruction harness (`build/dfix2/harness/dfix2_diff.py`,
ignored; full mode 10508 cases, 0 differences, all original branch outcomes reached except two that
cannot occur) and the pre-fix failures are in `docs/FINDINGS.md` "NEARMISS body corrections from
the level side-track lanes, second round". The LEVEL8..11 lists were applied by section 6; the
LEVEL9 note on AREA13 0x829AA0 is a packet store order with no behaviour difference.

**Gate** (build lock held, 11:23-11:52 UTC, `build/dfix2/gate.sh`): integrator 3 KEEP;
`tools/decomp/build.py build` rc 0 (2214 units); `.venv/bin/python tools/verify_all.py` all six
stages PASS: boot ELF byte-identical (0x175b00 loadable bytes), 19/19 overlays, matched_code
98.67% (2159/2214, up from 2156/2211 by the three promotions), glTF, selftest, gs-offset.
`audit_link_provenance.py`: no copied-text, relocation, pinned-rodata or missing-filler mismatch;
the 6 ordinary-C units (func_001BBD20, func_001D0D60, func_0021BE40, func_0011E420, func_0011E520,
func_0016EF50) route `compiled_object_ordinary_c` and the 45 asm bodies
`compiled_object_inline_assembly`, each objdiff-perfect with the filler's text and relocations
equal to the prepared object. Route totals now: 1662 ordinary C and 482 asm bodies objdiff-perfect
from their objects; on the force lists 47 + 6 partial units and the 15 first-level asm bodies.
`tools/check_no_disassembly.py` is clean on every touched file.

**Open.** The 15 first-level asm-body entries above (same proof would apply; first-level chain).
The audit lists func_00140F80 and func_0014AFA0 as copied ordinary C that objdiff rates below 100
(99.99 / 99.98) although the boot ELF is byte-identical; this was already so before this lane and
was not examined. A LEVEL14 logic note (func_001EDE40, port docs/LEVEL14_PORT.md) arrived in
docs/NEARMISS.md during this lane; it is outside this lane's LEVEL8..13 scope.
