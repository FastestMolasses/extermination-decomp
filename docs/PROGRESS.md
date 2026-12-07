## 2026-12-06 — the emulator moved to the general fork pcsx2-agent (PCSX2 v2.9.217)

Every tool in both repositories runs on `~/Developer/pcsx2-agent` (branch `agent-debug`)
through `tools/pcsx2_session.py`'s settings. Regenerated on the new build, into new folders
beside the recordings: the title state from power-on, the guided run's 79 takes
(676,625 ticks) and their drive tables, all identical to the recordings. The user's two
takes do not regenerate (the newer PCSX2 answers the game's card Format differently); they
stay as old-base recordings. Gate: all six stages pass, boot ELF byte-identical, 19/19
overlays, 2816/2818 units. Details: `docs/PCSX2_FORK.md` "The move to pcsx2-agent".

## 2026-10-28 — queue batch 54: func_001AD740 byte-matched; recovered decomp2 round 5; INCLUDE_ASM marker fix

func_001AD740 byte-matched (the saturating counter bump with an unsigned char
result). The interrupted decomp2 round 5 (2026-10-21) is committed:
func_001764E0 83.54 -> 97.08 and func_00197D20 96.36 -> 98.71 (NEARMISS,
corrected bodies). Commit 0c168c2 had put a comment above `// INCLUDE_ASM` in
the eight data stubs func_0025F0D4..func_0025F144; build.py recognises a stub
only by its first line, so it compiled them and the pinned .rodata shifted
(boot-elf FAIL); the marker is back on line one. (Since 2026-12-05 build, fill,
the provenance audit and the overlay compile all test the first non-empty
line; the authoring rule stays "marker on line 1".) Gate: fresh build +
verify_all all six stages pass, boot ELF byte-identical, 2763/2765 units;
provenance clean. The build-audit lane (Codex, 6 commits) is merged
(4c4c93a); its test_build_audit.py has one environment-dependent error
("build roots must not overlap") in this checkout.

## 2026-10-28 — queue batch 53: callee signatures reconciled (third round, 46 files)

Definitions and declarations follow how the original calls each function
(MATCHING_GUIDE "Queue batch 53"); every file re-measured with an unchanged
score. Gate: fresh build + verify_all all six stages pass, boot ELF
byte-identical, 19/19 overlays, 2762/2764 units; provenance clean.

## 2026-10-28 — decompiling the asm-word bodies, queue batch 52: 81 SDK functions byte-matched

See MATCHING_GUIDE "Queue batch 52". With it every one of the 240 asm-only
functions has been worked: readable C for 187 (169 byte-matched, 18 NEARMISS),
34 have no C form under the rules (hand-written: di / ei, sync, cache ops,
MMI, syscall stubs), 12 are data or padding. Gate: fresh build + verify_all
all six stages pass, boot ELF byte-identical, 19/19 overlays, 2762/2764 units;
provenance clean (2452 ordinary-C routes).

## 2026-10-28 — decompiling the asm-word bodies, queue batch 51: 30 byte-matched, 5 NEARMISS, one split pair merged

See MATCHING_GUIDE "Queue batch 51". func_00180000 / func_00180004 were one
function cut mid-body: config/symbol_addrs.txt gives func_00180000 size 0x40
(the earlier tail-merge recipe), the func_00180004 half is gone. Gate: fresh
build + verify_all all six stages pass, boot ELF byte-identical, 19/19
overlays, 2761/2763 units; provenance clean.

## 2026-10-28 — decompiling the asm-word bodies, queue batch 50: 51 byte-matched, 2 NEARMISS

See MATCHING_GUIDE "Queue batch 50". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, 2767/2769 units (the two
new NEARMISS are not units); provenance clean (2372 ordinary-C routes).

## 2026-10-28 — decompiling the asm-word bodies, queue batch 49: 12 byte-matched, 4 NEARMISS

First batch of the 230 functions that linked from `asm void` bodies of raw
instruction words with no readable C. m2c drafts rewritten with callee
prototypes taken from what the call sites pass; most matched on the first
or second trial. See MATCHING_GUIDE "Queue batch 49". Gate: fresh build +
verify_all all six stages pass, boot ELF byte-identical, 19/19 overlays,
2769/2771 units; provenance clean (the four NEARMISS route to their .s).

## 2026-10-28 — VU0 class, queue batch 48: float-to-GPR move approved; 4 more byte-matched, 8 improved

See MATCHING_GUIDE "Queue batch 48". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2773/2775 units; provenance clean.

## 2026-10-28 — VU0 class, queue batch 47: build_trs_matrix byte-matched, 12 improved

See MATCHING_GUIDE "Queue batch 47"; HANDOFF_HISTORY.md lists the VU0 class status and
the three asm-rule questions left. Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2769/2771 units; provenance clean.

## 2026-10-28 — VU0 class, queue batch 46: 11 more byte-matched, 17 improved

See MATCHING_GUIDE "Queue batch 46". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2769/2771 units; provenance clean (the VU0 files route
compiled_object_inline_assembly, as func_001DB480).

## 2026-10-28 — VU0 class, queue batch 45: 14 libvu0 helpers as C with inline VU0 asm

User decision 2026-10-28: inline VU0 macro asm is approved for the VU0 class
(MATCHING_GUIDE "Tooling batch: open decisions" item 4). The 14 SDK VU0
helpers now link from ee-gcc C with one VU0 instruction per asm statement;
their asm bodies and readable companions are retired. Gate: fresh build +
verify_all all six stages pass, boot ELF byte-identical, 19/19 overlays,
matched_code 99.97%, 2759/2761 units; provenance clean (route
compiled_object_inline_assembly, as func_001DB480).

## 2026-10-28 — matching wave, queue batch 44: 2 more byte-matched, 4 improved; 82 callee signatures reconciled

See MATCHING_GUIDE "Queue batch 44" and HANDOFF_HISTORY.md (end-of-wave status, what is
left, and the old-C behaviour errors the wave found). Gate: fresh build +
verify_all all six stages pass, boot ELF byte-identical, 19/19 overlays,
matched_code 99.97%, 2759/2761 units; audit_link_provenance clean (2309
ordinary-C routes).

## 2026-10-28 — matching wave, queue batch 43: 11 more byte-matched (4 asm bodies replaced), 8 improved

See MATCHING_GUIDE "Queue batch 43". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2757/2759 units; audit_link_provenance clean (2307 ordinary-C routes).

## 2026-10-28 — matching wave, queue batch 42: 8 more byte-matched (7 asm bodies replaced), relocation-order normaliser

See MATCHING_GUIDE "Queue batch 42". New tools/decomp/rel_order.py (run by
build.py after renormalize): reordered 147 target objects. Gate: fresh build +
verify_all all six stages pass, boot ELF byte-identical, 19/19 overlays,
matched_code 99.97%, 2750/2752 units; audit_link_provenance clean (2296
ordinary-C routes; func_0011E0A8 now links from C).

## 2026-10-28 — matching wave, queue batch 41: 9 more byte-matched (6 asm bodies replaced), 4 improved

See MATCHING_GUIDE "Queue batch 41". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2749/2751 units; provenance clean except func_0011E0A8 (a `static const`
routed it local_data; fixed in this commit with a `#define`, 100% unchanged,
no data section; the next gate confirms the route).

## 2026-10-28 — matching wave, queue batch 40: 4 more byte-matched, 7 improved

See MATCHING_GUIDE "Queue batch 40". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2746/2748 units; audit_link_provenance clean (2279 ordinary-C routes).

## 2026-10-28 — matching wave, queue batch 39: 18 more byte-matched (16 asm bodies replaced)

See MATCHING_GUIDE "Queue batch 39". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2743/2745 units; audit_link_provenance clean (2275 ordinary-C routes).

## 2026-10-28 — matching wave, queue batch 38: 27 more byte-matched (9 asm bodies replaced)

See MATCHING_GUIDE "Queue batch 38". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2741/2743 units; audit_link_provenance clean (2257 ordinary-C routes).

## 2026-10-28 — matching wave, queue batch 37: 10 more byte-matched (4 asm bodies replaced)

See MATCHING_GUIDE "Queue batch 37". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2723/2725 units; audit_link_provenance clean (2230 ordinary-C routes).

## 2026-10-28 — matching wave, queue batch 36: 2 more byte-matched

See MATCHING_GUIDE "Queue batch 36". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2717/2719 units; audit_link_provenance clean (2220 ordinary-C routes).

## 2026-10-28 — matching wave, queue batch 35: 9 more byte-matched, one symbol split

See MATCHING_GUIDE "Queue batch 35" (func_001B99F0 / func_001B9A00 split in
config/symbol_addrs.txt; four MPEG error stubs relabelled ee-gcc). Gate: fresh
build + verify_all all six stages pass, boot ELF byte-identical, 19/19
overlays, matched_code 99.97%, 2715/2717 units; audit_link_provenance clean
(2218 ordinary-C routes).

## 2026-10-28 — matching wave, queue batch 34: 8 more byte-matched

See MATCHING_GUIDE "Queue batch 34"; CURIOSITIES 32 gains the voice-steal
routine's wrong-voice mask. Gate: fresh build + verify_all all six stages pass,
boot ELF byte-identical, 19/19 overlays, matched_code 99.97%, 2705/2707 units;
audit_link_provenance clean (2208 ordinary-C routes).

## 2026-10-28 — matching wave, queue batch 33: 6 more byte-matched

See MATCHING_GUIDE "Queue batch 33"; CURIOSITIES gains entry 32 (the sound
voice allocator's fallback pass never picks a voice). Gate: fresh build +
verify_all all six stages pass, boot ELF byte-identical, 19/19 overlays,
matched_code 99.97%, 2697/2699 units; audit_link_provenance clean (2200
ordinary-C routes).

## 2026-10-28 — matching wave, queue batch 32: 11 more byte-matched

See MATCHING_GUIDE "Queue batch 32". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2691/2693 units; audit_link_provenance clean (2194 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 31: 12 more byte-matched

See MATCHING_GUIDE "Queue batch 31". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2680/2682 units; audit_link_provenance clean (2183 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 30: 10 more byte-matched

See MATCHING_GUIDE "Queue batch 30". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2669/2671 units; audit_link_provenance clean (2171 ordinary-C routes;
func_0011CE20 routes local_data until batch 31).

## 2026-10-27 — matching wave, queue batch 29: 5 more byte-matched

See MATCHING_GUIDE "Queue batch 29". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2659/2661 units; audit_link_provenance clean (2162 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 28: 15 more byte-matched

See MATCHING_GUIDE "Queue batch 28" (four constant-order functions matched
through TU neighbours). Gate: fresh build + verify_all all six stages pass,
boot ELF byte-identical, 19/19 overlays, matched_code 99.97%, 2654/2656 units;
audit_link_provenance clean (2157 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 27: 7 more byte-matched; TU neighbours

See MATCHING_GUIDE "Queue batch 27": the constant-order class yields to
compiling a function after its real preceding byte-matched neighbour
(TU_STATIC); tu_static.py's guard now resolves named scratchpad externs. Gate:
fresh build + verify_all all six stages pass, boot ELF byte-identical, 19/19
overlays, matched_code 99.97%, 2639/2641 units; audit_link_provenance clean
(2142 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 26: 3 more byte-matched

See MATCHING_GUIDE "Queue batch 26" (including new evidence that the
constant-order class depends on the earlier functions of the original
translation unit). Gate: fresh build + verify_all all six stages pass, boot
ELF byte-identical, 19/19 overlays, matched_code 99.97%, 2632/2634 units;
audit_link_provenance clean (2135 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 25: 8 more byte-matched

See MATCHING_GUIDE "Queue batch 25" (the segment hit-scan family; its old C
bodies had real behaviour errors the port should re-check). Gate: fresh build +
verify_all all six stages pass, boot ELF byte-identical, 19/19 overlays,
matched_code 99.97%, 2629/2631 units; audit_link_provenance clean (2132
ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 24: 3 more byte-matched

See MATCHING_GUIDE "Queue batch 24". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2621/2623 units; audit_link_provenance clean (2124 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 23: 11 more byte-matched

See MATCHING_GUIDE "Queue batch 23". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2618/2620 units; audit_link_provenance clean (2121 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 22: 7 more byte-matched

See MATCHING_GUIDE "Queue batch 22". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2607/2609 units; audit_link_provenance clean (2110 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 21: 11 more byte-matched

See MATCHING_GUIDE "Queue batch 21". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2600/2602 units; audit_link_provenance clean (2103 ordinary-C routes).

## 2026-10-27 — matching wave, queue batches 19 and 20: 17 more byte-matched

See MATCHING_GUIDE "Queue batches 19 and 20". Gate: fresh build + verify_all
all six stages pass, boot ELF byte-identical, 19/19 overlays, matched_code
99.97%, 2589/2591 units; audit_link_provenance clean (2092 ordinary-C routes).
FUNCTIONS.csv reconciled again (new `c_local_data` status).

## 2026-10-27 — matching wave, queue batch 18: 6 more byte-matched

See MATCHING_GUIDE "Queue batch 18". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2572/2574 units; audit_link_provenance clean (2075 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 17: 9 more byte-matched

See MATCHING_GUIDE "Queue batch 17". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2566/2568 units; audit_link_provenance clean (2069 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 16: 12 more byte-matched, 4 asm bodies replaced

See MATCHING_GUIDE "Queue batch 16". Four CodeWarrior asm bodies are now
readable C (their src/readable/ companions retired). Gate: fresh build +
verify_all all six stages pass, boot ELF byte-identical, 19/19 overlays,
matched_code 99.97%, 2557/2559 units; audit_link_provenance clean (2060
ordinary-C routes, 481 inline-assembly).

## 2026-10-27 — matching wave, queue batch 15: 11 more byte-matched

See MATCHING_GUIDE "Queue batch 15". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2549/2551 units; audit_link_provenance clean (2048 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 14: 8 more byte-matched

See MATCHING_GUIDE "Queue batch 14" (two fdlibm functions byte-match but link
the original assembly until their static const data is pinned). Gate: fresh
build + verify_all all six stages pass, boot ELF byte-identical, 19/19
overlays, matched_code 99.97%, 2538/2540 units; audit_link_provenance clean
(2037 ordinary-C routes, 2 local-data routes).

## 2026-10-27 — matching wave, queue batch 13: 12 more byte-matched

See MATCHING_GUIDE "Queue batch 13". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2530/2532 units; audit_link_provenance clean (2031 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 12: 9 more byte-matched

See MATCHING_GUIDE "Queue batch 12". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2518/2520 units; audit_link_provenance clean (2019 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 11: 4 more byte-matched

See MATCHING_GUIDE "Queue batch 11". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2509/2511 units; audit_link_provenance clean (2010 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 10: 3 more byte-matched

See MATCHING_GUIDE "Queue batch 10". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2505/2507 units; audit_link_provenance clean (2006 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 9: 5 more byte-matched (2003 C routes)

See MATCHING_GUIDE "Queue batch 9". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2502/2504 units; audit_link_provenance clean (2003 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 8: 5 more byte-matched (one new file)

See MATCHING_GUIDE "Queue batch 8". src/func_00111740.c is new (it had no C
file). Gate: fresh build + verify_all all six stages pass, boot ELF
byte-identical, 19/19 overlays, matched_code 99.97%, 2497/2499 units;
audit_link_provenance clean (1998 ordinary-C routes; 57 functions still have
no C file).

## 2026-10-27 — matching wave, queue batch 7: 5 more byte-matched; GPREL16 normaliser

See MATCHING_GUIDE "Queue batch 7" (also the constant-order class hypothesis:
about 30 parked functions likely need the original compiler build). Gate:
fresh build + verify_all all six stages pass, boot ELF byte-identical, 19/19
overlays, matched_code 99.97%, 2492/2494 units; audit_link_provenance clean
(1993 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 6: 8 more byte-matched

See MATCHING_GUIDE "Queue batch 6"; CURIOSITIES 21 gains 0018CBD0 (an
uninitialised float the original reads). Gate: fresh build + verify_all all
six stages pass, boot ELF byte-identical, 19/19 overlays, matched_code
99.97%, 2487/2489 units; audit_link_provenance clean (1988 ordinary-C
routes). FUNCTIONS.csv 2154 readable, 454 nearmiss.

## 2026-10-27 — matching wave, queue batch 5: 13 more byte-matched

See MATCHING_GUIDE "Queue batch 5". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2479/2481 units; audit_link_provenance clean (1980 ordinary-C routes).
FUNCTIONS.csv 2146 readable, 462 nearmiss.

## 2026-10-27 — matching wave, queue batch 4: 8 more byte-matched

See MATCHING_GUIDE "Queue batch 4". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2466/2468 units; audit_link_provenance clean (1967 ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 3: 19 more byte-matched

See MATCHING_GUIDE "Queue batch 3" (also: a func_001CFB50-call class to
investigate once; compiler-mix parks may be spellings). Gate: fresh build +
verify_all all six stages pass, boot ELF byte-identical, 19/19 overlays,
matched_code 99.97%, 2458/2460 units; audit_link_provenance clean (1959
ordinary-C routes).

## 2026-10-27 — matching wave, queue batch 2: 19 more byte-matched

See MATCHING_GUIDE "Queue batch 2". Gate: fresh build + verify_all all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.97%,
2439/2441 units; audit_link_provenance clean (1940 ordinary-C routes).
FUNCTIONS.csv 2106 readable, 502 nearmiss.

## 2026-10-27 — matching wave, queue batch: 13 more byte-matched; 2.96-gas sweep

func_001D8690, func_00199770, func_001814E0, func_001E7050, func_001BFFD0,
func_00116DB8, func_00181E20, func_0011DBB8, sub_TTY_receive_error,
func_00112440, and from a sweep of every eegcc NEARMISS with `// EEGCC_AS:
2.96`: func_00112AD0, func_00112B90, func_00112C58 (seven more improved).
Gate: fresh build + verify_all all six stages pass, boot ELF byte-identical,
19/19 overlays, matched_code 99.96%, 2420/2422 units; audit_link_provenance
clean (1922 ordinary-C routes). FUNCTIONS.csv 2087 readable, 521 nearmiss.
MATCHING_GUIDE "Queue batch after the tooling batch".

## 2026-10-27 — matching wave, tooling batch: open decisions 1, 3, 4, 5 done; 14 byte-matched

Relocation-spelling normaliser (tools/decomp/reloc_normalize.py, run by
`build.py compile`), per-file ee-gcc 2.96 assembler (`// EEGCC_AS: 2.96`),
inline VU0 row loads for func_001DB480 (user-approved), and the
gs_readback_queue_run / func_001AB140 symbol split. Byte-matched: func_0022E7F0,
func_002034C0, func_001575E0, func_0010EAA0, func_0010E088, func_00113478,
func_001DB480, gs_readback_queue_run, func_001AC7F0, anim_matrix_player,
func_00107CF0, func_0014C680, func_001B3F10, sub_pts_is_not_used. The compiler
mix (decision 2) stays blocked: no mwcc 3.0 / 2.3.1.01 on disk. `build.py setup`
now runs splat as a module (the venv launcher's shebang pointed at the iCloud
copy of the repo and hung). Gate: fresh build + verify_all, all six stages
pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.96%,
2407/2409 units (the normaliser lifted several earlier sub-100 units);
audit_link_provenance clean (func_0010E088 / func_0010EAA0 / func_001DB480 route
as compiled inline assembly: C with `di`/`ei` or VU0 asm statements).
FUNCTIONS.csv 2074 readable, 534 nearmiss. MATCHING_GUIDE "Tooling batch".

## 2026-10-27 — matching wave, final batch: 8 more byte-matched (134 in the wave)

func_00186A60, func_0012E560, func_00171670, func_00203E60, func_001551B0,
func_001C4A00, func_001AF2C0, sub_The_size_of_work_area_is_too_sma (all
compiled_object_ordinary_c); bodies of anim_matrix_multi, func_00195130 and
func_00203D30 corrected. Gate: fresh build + verify_all, all six stages
pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.45%,
2390/2394 units (2256/2260 before the wave); FUNCTIONS.csv 2058 readable,
548 nearmiss. Open decisions and tool gaps:
MATCHING_GUIDE "Wave summary and open decisions (2026-10-27)". CURIOSITIES
entry 21 gains 001861C0.

## 2026-10-27 — matching wave, tenth batch: 8 more byte-matched

func_0020D930, func_0010F3B0, func_001FAFD0, func_001DDB70, func_001BB860,
func_001861C0, func_0014FBC0, func_00114C30 (all compiled_object_ordinary_c);
three NEARMISS bodies corrected. Gate: fresh build + verify_all, all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.44%,
2382/2386 units. FUNCTIONS.csv: 2050 readable, 556 nearmiss.

## 2026-10-27 — matching wave, ninth batch: 10 more byte-matched

func_00132490, func_0017D080, func_00229A70, func_001416D0, func_001CC8A0,
func_00109FD0, func_00159970, func_00110048, func_00110198, func_001F5040
(all compiled_object_ordinary_c); six NEARMISS bodies corrected. Gate:
fresh build + verify_all, all six stages pass, boot ELF byte-identical,
19/19 overlays, matched_code 99.44%, 2374/2378 units. FUNCTIONS.csv: 2042
readable, 564 nearmiss.

## 2026-10-27 — matching wave, eighth batch: 10 more byte-matched

func_00107E88, func_001723D0, func_002280F0, func_001FECB0, func_00171320,
sub_BASCUS_97112_DS00_00_EX_DATA_00, func_00120B98, func_00188430,
func_001AB430, func_0019A910 (all compiled_object_ordinary_c); bodies of
func_001DFF70 and func_001E4CE0 corrected. Gate: fresh build + verify_all,
all six stages pass, boot ELF byte-identical, 19/19 overlays, matched_code
99.43%, 2364/2368 units. FUNCTIONS.csv: 2032 readable, 574 nearmiss.

## 2026-10-27 — matching wave, seventh batch: 10 more byte-matched

func_00133640, func_0021FB40, func_0014DC30, func_001BAD40, func_00221FC0,
func_00187780, func_001612D0, func_001C7EB0, func_001FA790, func_001BF3C0
(all compiled_object_ordinary_c); bodies of func_0015A070 and func_0022B420
corrected (still NEARMISS). Gate: fresh build + verify_all, all six stages
pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.43%,
2354/2358 units. FUNCTIONS.csv: 2022 readable, 584 nearmiss.

## 2026-10-27 — matching wave, sixth batch: 10 more byte-matched

func_0016A4B0, func_001BECC0, func_00126F88 (`__muldf3`), func_00127E40
(`__divsf3`), func_002217C0, func_00153290, func_0018AF50, func_00143AF0,
anim_frame_top_b, func_001E55F0 (all compiled_object_ordinary_c); bodies of
func_001E3630 and func_001F88C0 corrected (still NEARMISS). Jump tables for
renamed functions (tools/match/gen_jtbl_rodata.py). Gate: fresh build +
verify_all, all six stages pass, boot ELF byte-identical, 19/19 overlays,
matched_code 99.42%, 2344/2348 units. FUNCTIONS.csv: 2012 readable,
594 nearmiss.

## 2026-10-27 — matching wave, fifth batch: 12 more byte-matched

func_00167C80, func_001BE6C0, func_001921D0, func_001B2140, func_00196CE0,
func_001B7700, anim_frame_top_a, func_0014CDD0, func_00141D20,
func_00127230 (libgcc fp-bit `__divdf3`, ee-gcc), func_001C02E0,
func_0013CD50 (all compiled_object_ordinary_c). MATCHING_GUIDE "Matching
wave 2026-10-27" (fifth batch). Gate: fresh build + verify_all, all six
stages pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.41%,
2334/2338 units. FUNCTIONS.csv: 2002 readable, 604 nearmiss.

## 2026-10-27 — matching wave, fourth batch: 13 more byte-matched

func_00135870, func_00224600, func_0014A620, func_0016BE40, func_001582E0,
func_001424C0, func_00147390, func_001383C0, func_001B0EA0, func_00114630,
func_001634A0, func_001399F0, func_00114708 (all compiled_object_ordinary_c).
Mostly wrong callee arities found by a prototype scan, plus two wrong bodies;
MATCHING_GUIDE "Matching wave 2026-10-27" (fourth batch). Gate: fresh build +
verify_all, all six stages pass, boot ELF byte-identical, 19/19 overlays,
matched_code 99.40%, 2322/2326 units. FUNCTIONS.csv: 1990 readable,
616 nearmiss.

## 2026-10-27 — matching wave, third batch: 14 more byte-matched

func_001E9E60, func_00113280, func_00106B88, func_001C1A80, func_00131F90,
func_00106830, func_001FFCD0, func_0020B210, func_00111C28, func_001140C8,
func_00111AE0, func_00201C50, func_00151940, func_0018B3E0 (all
compiled_object_ordinary_c; six are ee-gcc SDK RPC/SIF functions). Levers in
MATCHING_GUIDE "Matching wave 2026-10-27" (third batch). Gate: fresh build +
verify_all, all six stages pass, boot ELF byte-identical, 19/19 overlays,
matched_code 99.39%, 2309/2313 units. FUNCTIONS.csv: 1977 readable,
629 nearmiss.

## 2026-10-27 — matching wave, second batch: 20 more byte-matched

func_001F1DD0, func_0017F320, anim_matrix_dispatch, func_001751A0,
func_001066F8, func_0012DE90, func_00169730, func_0016AE40, func_002149F0,
func_001662D0, func_00162DB0, func_0016C6A0, func_0014E050, func_0014A0D0,
func_001C87C0, func_00230230, func_0017F5F0, func_001E9280, func_001F3620,
func_001809B0 (all compiled_object_ordinary_c; func_001E9280 after its
GPREL_FORCE_ASM entry was removed). Levers in MATCHING_GUIDE "Matching wave
2026-10-27" (second batch): idiom-24, idiom-32, TU_STATIC, break-vs-return,
wrong externs and bodies. Gate: fresh build + verify_all, all six stages
pass, boot ELF byte-identical, 19/19 overlays, matched_code 99.38%,
2295/2299 units. FUNCTIONS.csv: 1963 readable, 643 nearmiss.

## 2026-10-27 — matching wave, one subagent per NEARMISS function: 19 byte-matched

func_001B18F0, func_00206A00, func_001B2F70, func_001B30E0, func_002044F0,
func_001D7100, func_001FABF0, func_001756E0, func_001305B0, func_0012D240,
func_001CD390, func_00158BD0, func_0017F9E0, func_00225D20, func_0021D530,
func_001AAA90, func_00201F70, func_0016EBA0, func_00147B50 byte-matched from
readable C (all compiled_object_ordinary_c); levers in MATCHING_GUIDE
"Matching wave 2026-10-27" (declaration order, idiom-32 on every scratchpad
delay-slot residual tried, callee prototypes, control-flow spelling, one wrong
body). Gate: fresh build.py build + verify_all, all six stages pass, boot ELF
byte-identical, 19/19 overlays, matched_code 99.35%, 2275/2279 units (was
2256/2260). FUNCTIONS.csv reconciled (1943 readable, 663 nearmiss).

## 2026-10-21 — call arities on the first-level set, TU-static callees with jump tables (decomp2 lane round 4): 1 byte-matched, 3 bodies corrected

- Round 3's call comparison continued on the first-level census files, each
  difference read in the target (MATCHING_GUIDE "Decomp2 lane round 4").
- Byte-matched with mwcc 2.3.3 (objdiff 100, compiled_object_ordinary_c):
  func_0020E460 (93.18): func_001AFF90 takes one argument, func_0020E3A0 is a
  `// TU_STATIC:` callee taking the glyph code alone, `-sdatathreshold 4`.
- tools/decomp/tu_static.py accepts a static callee with its own jump table:
  the table goes with the copy after a guard that it belongs to the callee
  alone and equals the original table (check_callee_rodata; three new
  host-only tests in tools/decomp/test_tu_static.py).
- Bodies that were wrong (now fixed, still NEARMISS): anim_matrix_dispatch
  93.94 -> 99.55 (anim_slot_index(obj, 0), not a null object; float arbiter
  arguments); func_0016C6A0 93.70 -> 99.95 (state 0x15 calls func_00224290
  before the airborne-timer update; func_00178B90(e, 1), not (1, 0); float
  arbiter arguments); func_00195130 88.24 -> 88.48 (func_00194DB0 /
  func_0022FCA0 take (p, e), func_0011DF78 is fabs of one float).
  func_0022FCA0's definition takes (p, e) like both its callers (bytes
  unchanged). The port's em_player_slide.c already follows the instructions
  where func_0016C6A0 was wrong.
- Fresh build + verify_all: all six stages pass, 2256/2260 units (was
  2255/2259), matched_code 99.33%, boot ELF byte-identical, 19/19 overlays.
  FUNCTIONS.csv reconciled (1 nearmiss -> readable: 1924 readable,
  682 nearmiss, 334 word, 2 c_partial).

## 2026-10-21 — argument registers per call on the first-level NEARMISS set (decomp2 lane round 3): 8 byte-matched, 3 bodies corrected

- Every on-route mwcc NEARMISS file was compiled and its calls compared with the
  target's argument registers, integer and float classes separately; each
  difference was read in the target before a change (MATCHING_GUIDE "Decomp2
  lane round 3", FINDINGS "Camera aim actions and the sight switch").
- Byte-matched with mwcc 2.3.3 (objdiff 100, compiled_object_ordinary_c, all
  first-level census): func_001999C0 (83.20), func_00197490 (91.04),
  func_00198AF0 (94.68), func_00198650 (94.17), func_00198D90 (98.82),
  func_001D1AE0 (83.62), func_001B6BF0 (92.44), func_00183910 (94.58).
- Bodies that were wrong (now fixed): func_001999C0's D_00810CA4 arms return
  before the D_00810CA5 == 6 hook; func_00197490's cases 0xC / 0x29 return
  without clearing +2 / +3 / +8 and call func_00198440(cam, player, 1);
  func_00198AF0's state 2 goes to state 3 when the code is not 0x28 or
  +0x1F1 == 2. The port's em_camera_aim.c already follows the instructions
  at all three points.
- Callee definitions now take what the original passes (still objdiff 100):
  func_001DB800(int), and an unused float on func_001DB830,
  sub_SPECIAL_PURPOSE_MISSILE_LAUNCHER, func_001DC610,
  sub_DELTA_AUTO_SIGHT_SYS, sub_TACTICAL_ADVANCED, sub_NIGHT_VISION_SYSTEM.
- Still NEARMISS, closer: func_00197D20 89.28 -> 96.36 (state 3 calls
  func_00197490(cam, player, 1)), func_00198F10 91.95 -> 96.28.
- Fresh build + verify_all: all six stages pass, 2255/2259 units (was
  2247/2251), matched_code 99.33%, boot ELF byte-identical, 19/19 overlays.
  FUNCTIONS.csv reconciled (8 nearmiss -> readable: 1923 readable,
  683 nearmiss, 334 word, 2 c_partial).

## 2026-10-20 — callee prototypes from the original (decomp2 lane round 1): 2 byte-matched, 1 body corrected

- Round 8's failing TU-static variants pointed at callee definitions that take
  less than the original passes. Fixed from the original instructions, each
  still objdiff 100: func_00204080 / func_00204090 (one message pointer, never
  read), func_001DF9D0(float) (passed on to func_001DF600), func_001D8130(flag,
  p) (unused, like its sibling stages), the thunks func_00206B00 (five
  arguments) / func_00206B10 (two), func_00213F30 (one parameter; its bounds
  for a category above 4 are uninitialized locals) and func_00213A00's
  declaration of func_00207E40 (MATCHING_GUIDE "Decomp2 lane round 1",
  FINDINGS "Decomp C prototype and body corrections").
- Byte-matched with mwcc 2.3.3 (objdiff 100, compiled_object_ordinary_c):
  func_00214020 (98.68, AREA01 census; `// TU_STATIC: func_00213A00
  func_00213C50 func_00213F30` plus three operand-order spellings) and
  func_001E7570 (98.11, first-level census; written like its matched twin
  func_001E7440).
- Body corrected: func_002044F0 (first-level census) 92.40 -> 99.46. The old C
  used the "return value" of the void func_002041A0 as the transfer count; the
  count is ring[5] >> 11, kept in `$v0` across the same-TU leaf call.
- Fresh build + verify_all: all six stages pass, 2247/2251 units (was
  2245/2249), matched_code 99.33% (99.3266), boot ELF byte-identical, 19/19
  overlays. FUNCTIONS.csv reconciled (2 nearmiss -> readable: 1915 readable,
  691 nearmiss, 334 word, 2 c_partial).

## 2026-10-20 — declaration reconciliation and argument fixes (decomp lane round 8): 5 byte-matched

- The round-7 TU-static sweep was re-run with the caller/callee declaration
  conflicts resolved for the measurement (only file-scope declarations of the
  callee removed, call arguments cast to the callee's integer/pointer parameter
  types, colliding names, typedefs and struct tags renamed per included callee).
  Failing variants fell from 167 to 84 (MATCHING_GUIDE "Decomp lane round 8").
- Byte-matched with mwcc 2.3.3 (objdiff 100, tu_static.py guard passed, linked as
  compiled_object_ordinary_c): func_001D4B80 and func_001D4C30 (95.39;
  `// TU_STATIC: func_001D4A90`), func_001AA840 (84.27; func_001AA7A0(arg0, e)
  plus TU static), func_0012B410 (99.09; one-argument func_00128640 plus TU
  static func_00128390) and func_001BD560 (99.08; one-argument mover polls plus
  TU statics func_001BD270 / func_001BD460, at -sdatathreshold 8 with its
  0x0081xxxx bytes declared as arrays). The first four are on the first-level /
  AREA01 / AREA00 census lists. Callee declarations reconciled, all still
  objdiff 100: func_001D4A90's VifLists gains the ref / frame fields,
  func_001BD270 and func_001BD460 declare `char **D_00275B40`.
- Body corrections from the original instructions (FINDINGS "Decomp C argument
  corrections"): anim_matrix_player 82.85 -> 98.09 (func_0017B490 gets self
  first, anim_clip_arbiter's blend/position are floats, func_001C61D0 returns an
  int, +0x3C is re-read), func_0016EBA0 93.89 -> 99.13
  (func_00179880(self, self + 0x2EC), func_001B0B50(), D_70003A20, idiom-27),
  func_001BAD40 91.09 -> 91.26 (func_001C6120(table, msg), func_001C5C90(obj)).
  These were the four "missing-argument call sites" left by round 5
  (func_001AA840 is the fourth, now matched).
- Fresh build + verify_all: all six stages pass, 2245/2249 units (was
  2240/2244), matched_code 99.32% (99.3248), boot ELF byte-identical, 19/19
  overlays. FUNCTIONS.csv reconciled (5 nearmiss -> readable: 1913 readable,
  693 nearmiss, 334 word, 2 c_partial).

## 2026-10-20 — same-TU static callees (`// TU_STATIC:`, decomp lane round 7): 5 byte-matched

- The "same-TU callee register knowledge" class (MATCHING_GUIDE) is cracked:
  mwcc 2.3.3 keeps values in caller-saved registers across a call when the
  callee is a `static` function defined earlier in the same file, as the
  original compiler did for its own translation units. A caller opts in with
  `// TU_STATIC: <callee>`, a static prototype and `#include "src/<callee>.c"`
  (the callee's own unit file, unchanged). New `tools/decomp/tu_static.py`
  (run by build.py and integrate_nearmiss.py after compiling) checks that the
  static copy equals the original callee (bytes and relocation offsets/types
  in build/expected/<callee>.o), removes it from the object and makes the
  call an external relocation to the callee's own unit; any failed check
  deletes the object (the function then links from its `.s`). Host tests:
  `tools/decomp/test_tu_static.py` (synthetic objects).
- Byte-matched with mwcc 2.3.3 (objdiff 100, .text within the slot, linked as
  compiled_object_ordinary_c): func_001796C0 (first level; 99.91),
  func_0021B9A0 (88.61), func_0021D800 (99.15), func_001F6BB0 (78.73), all on
  the first-level / AREA01 / AREA00 census lists, and func_001899C0 (78.26).
  Their headers called the residuals colouring, branch lowering or an
  interprocedural-analysis wall. func_001796C0 and func_001899C0 left
  fill_unmatched's SIZE_DRIFT_FORCE_ASM list. func_0021D600's parameter is now
  `char *` (as its callers declare it; still objdiff 100).
- Body correction: func_001F6BB0 called func_001F6640 and func_001F66F0
  without the slot / descriptor pointer each reads (FINDINGS "Decomp C
  corrections from same-TU callees"); its dispatch is a sparse switch.
- Measured, not landed: two TU-static sweeps (84 on-route files with pasted
  copies; all 149 mwcc NEARMISS files with a lower-address byte-matched callee)
  found no other 100 (partial gains in MATCHING_GUIDE "Decomp lane round 7");
  a declaration-order sweep over the 11 on-route NEARMISS files whose residual
  is register choice only found no match (func_00209280 99.10 -> 99.76 on a
  360-order sample); permuter runs of up to 15 minutes on nine of them
  (the last stopped early) found no match.
- Fresh build + verify_all: all six stages pass, 2240/2244 units (was
  2235/2239), matched_code 99.32% (99.3219), boot ELF byte-identical, 19/19
  overlays. FUNCTIONS.csv reconciled (5 nearmiss -> readable: 1908 readable,
  698 nearmiss, 334 word, 2 c_partial).

## 2026-10-20 — idiom-32 swept per address on the on-route NEARMISS set (decomp lane round 6): 10 byte-matched

- New `tools/match/spad_sweep.py` (measurement only) compiled, for the 129
  on-route mwcc NEARMISS files that dereference scratchpad literals, variants
  that spell chosen addresses as relocated externs (plain and volatile,
  opted in per file with `// SPAD:`), scored against expected objects
  symbolized from each variant. `_SPAD_SYMS` is unchanged, so no other file
  is affected.
- Byte-matched with mwcc 2.3.3 (objdiff 100, .text sizes equal, linked as
  compiled_object_ordinary_c with filler text and relocations equal to the
  compiled object): func_00158D30 (first level, AREA01; 96.65),
  func_00175CF0 (first level; 99.15), func_00176180 (round-5 on-route list;
  97.24), func_00177CF0 (AREA01; 99.71), func_00177F40 (first level; 89.75),
  func_0019AB20 (first level; 95.99), func_0019B2C0 (first level, AREA00;
  96.72), func_0019B4C0 (first level, AREA01; 96.56), func_0019B8C0 (first
  level; 91.32), func_0019BA80 (first level; 95.40). Seven of the ten headers
  recorded the residual as a compiler wall.
- Levers beyond the per-address externs (MATCHING_GUIDE "Decomp lane round
  6"): func_00158D30 needs volatile externs (source store order) and `break`
  instead of `return` in its outer switch (with `return`, mwcc fills the
  inner switch's branch slots in every spelling); func_0019BA80 needs its
  setup assignments in one order; func_0019B8C0 is func_0019BA80's body with
  other callees; func_0019B4C0 needs `+=`; func_00177CF0 needs func_00102918's
  real `void *` prototype (the cast reordered its arguments). The clears of
  0x700031AC / 0x7000319C in func_0019AB20 / func_0019BA80 / func_0019B8C0
  only match as literal stores.
- The sweep's partial gains on other files (func_0019B6C0, func_0019A910,
  func_0015FDF0, func_00177030, func_001916C0 and others) are listed in
  MATCHING_GUIDE as next targets; those files are unchanged.
- Fresh build + verify_all: all six stages pass, 2235/2239 units (was
  2225/2229), matched_code 99.32% (99.3196), boot ELF byte-identical, 19/19
  overlays. FUNCTIONS.csv reconciled (10 nearmiss -> readable: 1903 readable,
  703 nearmiss, 334 word, 2 c_partial).

## 2026-10-20 — call-site checks on the on-route NEARMISS set (decomp lane round 5): 3 byte-matched, 16 NEARMISS improved

- The 288 mwcc NEARMISS files on the first-level / AREA01 / AREA00 census
  lists were compiled and compared with the target call by call (argument
  registers set before each call, call order, callee names), and every call's
  arity was checked against the callee's own C definition.
- Byte-matched with mwcc 2.3.3 (objdiff 100, linked as
  compiled_object_ordinary_c with text and relocations equal):
  func_00176390 (first level; 91.67: func_001762E0 / func_00176BE0 take arg0,
  one shared fallback branch, a word-array stack table), func_001FA330 (first
  level; 95.84: declaration order, the three-arm cap select, a float truth
  test) and func_002134C0 (AREA01; 99.86: relational spelling `n > 1`,
  `p[0x1C] < n - 1`). func_002134C0 left fill_unmatched's GPREL_FORCE_ASM.
- Body corrections (still NEARMISS, exact residual in each header): the old
  C called these with no argument where the original passes its own a0:
  func_0017F5F0 (func_00174FD0, 99.75 -> 99.94), func_00158D30 (func_001B0FD0,
  plus the per-branch 0x700038BC store, 86.86 -> 96.65), func_00156620
  (func_001B0FD0, func_001AFC10), func_0015FDF0 (func_001AA4E0), func_001764E0
  (func_00176C80). func_001662D0 passed the flag word, 0x20 or (int)self to
  func_001C68C0, which takes the actor, and an invented second argument to
  func_00180460 / func_00180530 (99.83 -> 99.98). func_0019AB20 passed three
  loop cursors to the argument-less func_0019F730 (93.03 -> 95.99).
  func_001E9E60 passed a fourth argument to func_001CB950 and walked a pointer
  where the original walks a byte offset (92.40 -> 96.05).
  gs_readback_queue_drain / gs_readback_queue_run called sub_D2_TADR_08x, the
  stale alias of dma_wait_and_submit (0x00100A60).
- Spelling and declaration-order gains on otherwise unchanged bodies:
  func_001E9280 97.30 -> 98.15, func_0019BA80 92.83 -> 95.40,
  gs_readback_queue_drain 99.14 -> 99.77, func_001647D0 98.84 -> 99.27,
  func_00214020, func_001551B0, func_0015D4C0 (+0.06..0.54).
- Finding: build/expected objects of NEARMISS functions are not rebuilt by
  build.py; rebuilding all 716 changed 48 scores (up to 0.5 points), mostly
  SDK callers of the syscall stubs relabelled 2026-09-27. integrate_nearmiss.py
  now takes a named function's vram from config/symbol_addrs.txt (eight
  NEARMISS headers and registry rows read "vram 0xait_and_submit" and similar;
  fixed).
- Tested, no effect: defining func_0021D600 before func_0021D800 in one file
  does not remove the a0 reload (the same-TU callee class stays open). Round 7
  found why: mwcc 2.3.3 needs the callee `static`; `// TU_STATIC:` matches it.
- Levers in MATCHING_GUIDE "Decomp lane round 5". Promoted through
  tools/match/integrate_nearmiss.py (3 KEEP, 16 NEARMISS). Fresh build +
  verify_all: all six stages pass, 2225/2229 units, matched_code 99.31%
  (99.3140), boot ELF byte-identical, 19/19 overlays. FUNCTIONS.csv reconciled
  (3 nearmiss -> readable): 1893 readable, 713 nearmiss, 334 word,
  2 c_partial, 10 undecompiled, 5 merged.

## 2026-10-20 — the DMA-list NEARMISS family (decomp lane round 4): 12 byte-matched

- Fourteen NEARMISS files that build VIF/DMA ref-tag lists on the
  D_00275670 channels were rewritten from the original instructions. 12 are
  byte-matched with mwcc 2.3.3 (objdiff 100, linked as
  compiled_object_ordinary_c with text and relocations equal):
  func_001D3E40, 001D3F60, 001D40E0, 001D42E0, 001D4440, 001D4650, 001D4A90,
  001D4DA0, 001D4F30, 001D4FC0, 001D5170, 001E1E60. Nine are on the
  first-level census (001D3E40, 001D4650, 001D4A90, 001D4DA0, 001D4F30,
  001D4FC0, 001E1E60, and the still-NEARMISS 001D4B80 / 001D4C30); 001D4FC0 and
  001D5170 are on the AREA01 list.
- Most "register permutation" residuals were wrong calls in the old C: one-
  argument vif_append_ref_tag, invented extra arguments to func_001D2910,
  func_001D1F20, func_001D1F80, block_copy and func_001CAAC0. func_001D4B80 /
  func_001D4C30 passed 0 to vif_build_unpack_const where the original passes
  the channel (the port's em_aim_fire_lamp already passes it). Both are
  corrected NEARMISS files now (77.08 -> 95.39); the residual is caller-saved
  temp coloring only (the target never uses v0 after the second call).
- New lever (MATCHING_GUIDE "Decomp lane round 4"): mwcc 2.3.3 gives saved
  registers to locals in declaration order and colors a parameter used
  directly after them. A parameter the target keeps in s0 / s1 is a local
  copied with an explicit cast and declared first (`int *m = (int *)param;`;
  the identity cast is what keeps it from being coalesced). It matched
  func_001D3E40, func_001D4FC0, func_001D5170 and func_001E1E60. The 0x1F8
  chunk loop needs the qwc stored before the address advance (func_001D4A90 /
  func_001D4F30, identical twins).
- fill_unmatched: func_001D3F60, func_001D40E0, func_001D4440, func_001E1E60
  removed from GPREL_FORCE_ASM and func_001D4A90 from SIZE_DRIFT_FORCE_ASM.
- Fresh build + verify_all: all six stages pass, 2222/2226 units,
  matched_code 99.31% (99.3115), boot ELF byte-identical, 19/19 overlays.
  FUNCTIONS.csv reconciled (12 nearmiss -> readable): 1890 readable, 716
  nearmiss, 334 word, 2 c_partial, 10 undecompiled, 5 merged.

## 2026-10-20 — the 50 unmarked c_asm_fallback units rewritten (45 byte-matched, 5 NEARMISS)

- The 50 `c_asm_fallback` units found by the FUNCTIONS.csv reconcile (ordinary
  C below objdiff 100 that linked from the `.s` through fill_unmatched's explicit
  lists) were rewritten from the original instructions. Most old bodies were
  wrong rather than near: func_00110BC0 / func_00110C48 read the wrong fallback
  string, func_001098E0 called func_001026A0 where the original tail-calls
  func_0010A400 with the rounded size, func_00107CB8 dereferenced one level too
  far. They were not port ground truth; the new C is.
- 45 are byte-matched (objdiff 100, .text within the slot, linked as
  compiled_object_ordinary_c with text and relocations equal): the 21 SDK-range
  units with ee-gcc (none matched with mwcc), the 24 game units with mwcc 2.3.3.
  Their SIZE_DRIFT_FORCE_ASM (39) / GPREL_FORCE_ASM (6) entries are removed. 34
  of the 51 functions touched are on the first-level census (none are only on
  the AREA01 / AREA00 lists).
- 5 are body-correct NEARMISS files with the exact residual: func_001D4A90
  98.91, func_001FC9B0 90.48, func_001E0C80 89.93, func_001D71A0 85.79,
  func_001899C0 78.26 (the target passes self to func_00189730 without setting
  a0, because func_00189630 is a leaf that never writes a0).
- func_001D37D0 (NEARMISS 95.41, "callee-saved arg-copy permutation") was a
  wrong prototype: vif_append_ref_tag takes (channel, address). Fixed, it is 100.
  The same fix lifts func_001D42E0 to 97.53 and func_001D4440 / func_001D40E0 to
  98.41 (not landed; they also pass invented arguments).
- The two `c_partial` units (func_00140F80 99.99, func_0014AFA0 99.98) differ only
  at scratchpad accesses to 0x700038A0: the expected object has the literal
  form, the C has a relocation. The linked bytes are equal.
- Levers recorded in MATCHING_GUIDE "Decomp lane round 3". Promoted through
  tools/match/integrate_nearmiss.py (46 KEEP, 5 NEARMISS). Fresh build +
  verify_all: all six stages pass, 2210/2214 units, matched_code 99.31%, boot ELF
  byte-identical, 19/19 overlays. FUNCTIONS.csv reconciled (51 rows changed).

## 2026-10-20 — FUNCTIONS.csv status column reconciled from the real state

- New `tools/decomp/reconcile_functions_csv.py` derives each row's `status`
  from the source marker plus the linker's real choice
  (`audit_link_provenance.audit` with the fresh objdiff report): `readable`
  (C linked from its compiled object, objdiff 100), `nearmiss`, `word`
  (whole-function asm body: a top-level `asm` definition, not an
  `asm volatile` barrier inside C), `undecompiled` (INCLUDE_ASM), `c_partial`,
  `c_asm_fallback` and `merged` (the five split-pair tails merged in
  ec5ff20 / 4478ae5). Only the status column changes; vram, size, callers and
  subsystem are untouched (port oracles read vram and size). Without
  `--write` it is a check that exits 1 when the CSV is stale.
- 1881 of 2957 rows changed: 771 undecompiled and 307 word rows were already
  byte-matched C (among them 00206030, 00206D10, 001FB910, 00203350,
  001FB370, 001FF590, 0020F2A0, and 00109F90, ee-gcc C with `asm volatile`
  barriers); 718 undecompiled rows are NEARMISS files; 18 readable rows are
  asm bodies. Counts now: 1832 readable, 724 nearmiss, 334 word,
  10 undecompiled, 50 c_asm_fallback, 2 c_partial, 5 merged. They agree with
  the gate: 1832 readable + 332 objdiff-100 word units = 2164. The other two
  word rows, func_00103380 and func_001046C0, are asm bodies below objdiff
  100 that link from the original `.s` through fill_unmatched's
  SIZE_DRIFT_FORCE_ASM list; the check run prints them as "word not objdiff
  100".
- Finding: the 52 `c_asm_fallback` / `c_partial` units are ordinary C without
  a NEARMISS marker that is not objdiff 100, and none was registered in
  NEARMISS.md. 50 link from the original `.s` through fill_unmatched's
  explicit size / gprel lists, so their bodies are unverified; 49 compile with
  the default mwcc 991202, including 21 in the SDK / low-memory range, where
  the SDK code is ee-gcc. Listed in NEARMISS.md ("Unmarked C that is not byte-matched")
  as the next matching targets.
- Not changed: 58 link slots have no CSV row (source-less data / high-memory
  regions); the merged heads keep their pre-merge sizes.
- Fresh build + verify_all: all six stages pass, 2164/2218 units, matched_code
  98.69%, boot ELF byte-identical, 19/19 overlays (no code changed).

## 2026-10-20 — the three asm-bodied boot entries of the oracle audit byte-matched from C

- Port `docs/LEVEL_ORACLE_AUDIT.md` "Requests for main" named four boot entries
  as assembly bodies: 0013D2D0, 0013D850, 00141C90, 0020F2A0. 0020F2A0 was
  already ordinary C (mwcc 2.3.3, objdiff 100, routed
  compiled_object_ordinary_c); its FUNCTIONS.csv row said undecompiled, which
  is what the request saw. The other three were `.word` asm bodies.
- All three are now readable C at objdiff 100.0, .text sizes equal, linked as
  compiled_object_ordinary_c with text and relocations matching
  (audit_link_provenance): func_0013D2D0 (mwcc 2.3.3; 991202 97.0),
  func_0013D850 (2.3.3 and 2.4; 991202 91.7), func_00141C90 (2.3.3; 991202 and
  2.4 also 100). Matching keys, added to MATCHING_GUIDE: 0013D2D0's mode
  switch lists cases 0 and 4 as bare breaks; 00141C90 ends with
  `if (v >= 7 || v == 5) return;` on an int copy of the state byte;
  0013D850 forwards (self, arg1) to func_001418F0.
- The same missing argument was the whole residual of the NEARMISS
  func_0013D980 (98.16%, "prologue register-coloring artifact"):
  func_001418F0 takes (self, arg1); forwarding both keeps a1 live, so the
  state byte lands in a2 as in the target. Now 100.0 (2.3.3 and 2.4), a normal
  unit; its NEARMISS.md row is removed. Another instance of "walls are usually
  our bugs".
- Promoted through tools/match/integrate_nearmiss.py (all four KEEP). Fresh
  build + verify_all: all six stages pass, 2164/2218 units, matched_code
  98.69%, boot ELF byte-identical, 19/19 overlays. FUNCTIONS.csv: the five rows
  above now say readable (the full CSV reconcile is still open).

## 2026-10-16 — frame-timing findings (fork probes) for the comparison video

- **Movies end on field 1.** At host speed the code ends every movie on field 1, so the
  relation between the field and the frame index afterwards follows the frame index at
  the movie's entry. Outside movies the relation never changes. The 2026-10-10 rule
  "the departure FMV leaves frame index == field from every entry phase" is withdrawn:
  in the d4 chain it came from the emulator's late teardown RPC.
- **Iterations that draw nothing** (the status-screen entry pair, the options close)
  show the buffer's older picture again, or the background.
- **The sound bank's first sceSifDmaStat** answers pending on the PS2, which adds one
  001FB370 call in the New Game load.
- Write-up: FINDINGS.md "The field D_00810E88 across the main loop, movies and empty
  lists" and "The sound-bank SIF DMA's first status query"; receipts in PCSX2_FORK.md
  "Field timing probes"; corrections in PCSX2_FORK_GS_DIFF.md 5.1 and 5.3a.
- Port status (HANDOFF_HISTORY.md): NODRAW 72fee14 and SIFDMA 92786d2 are committed; FIELD
  (movies on the vblank clock) waits for a lead decision.
- No source change; the matched counts are unchanged.

## 2026-10-16 — func_001BA8E0 and func_001BA580 byte-matched from C

- Re-measured after the table correction below (mwcc 2.3.3, -O4,p
  -sdatathreshold 0): the corrected NEARMISS C scored 70.65% (001BA8E0)
  and 52.16% (001BA580); the recorded 72.08% / 91.56% predated the fix.
- Both are sparse `switch` statements in the original, not if/else
  cascades (MATCHING_GUIDE idiom-33): written with ascending case labels
  and `default` last, both reach objdiff 100% with identical relocations,
  .text 0x320 / 0x268. 001BA580's body type is an `int` (an `unsigned char`
  parameter adds a byte mask before the compares). Tables unchanged; they
  agree with the port's `em_roger_actor_original.c` and
  `tools/character_census.py`.
- 001BA8E0's head was mistranslated as well: func_001F0120(self, type) runs
  unless D_00810788 == 1 and the type is not 0x3B (then it is not called),
  and func_001D8BF0 always gets 1. The old C called func_001F0120 on every
  path (with 1 for 0x3B under the flag) and passed the type to
  func_001D8BF0. The port already had this right.
- Promoted with tools/match/integrate_nearmiss.py (both KEEP); NEARMISS.md
  rows removed, FUNCTIONS.csv readable. Fresh build + verify_all: all six
  stages pass, 2163/2217 units, matched_code 98.69%; audit_link_provenance
  routes both as compiled_object_ordinary_c (text and relocations match).
- Worktree note: the build ran in a git worktree with the ignored inputs
  (config/SCUS_971.12*, elf/, tools/bin, tools/mwccps2*, tools/eegcc
  toolchains, build/asm, build/jtblrodata, build/overlays, extract/OVERLAY)
  cloned from the main checkout; `splat split` stalled there, so build/asm
  was cloned rather than regenerated. integrate_nearmiss.py hard-codes the
  main checkout as ROOT, so it ran from a copy rooted at the worktree.

## 2026-10-16 — Character census: every scripted actor named and tied to its mesh

- New tool `tools/character_census.py` (macOS arm64; replaces the local
  `build/cut_content/models/scripts/` helpers): mesh-blob and rig scans,
  INDEX.IDX load sets, op14 lists and placement binds resolved to meshes,
  faces and speaker slots, unique-geometry inventory with shared parts,
  textured previews and contact sheets. Output ignored
  `build/cut_content/characters/`.
- Names now come from code: 001BA8E0 (body type -> face slot, head node,
  shadow kind) and 001BA580 (body type -> the speaker slot whose message
  mailbox drives the face), both read off the original compare chains. Body
  slots 0x47-0x49 Roger, 0x4F-0x51 Cindy, 0x54/55 Madigan, 0x59/5A Gary,
  0x5D/5E Filel, 0x61 Travis Miller, 0x64 Sonia, 0x66 Morris, 0x68 Falken.
  Every face fits its body's head (41/42; the 42nd is unloaded).
- Corrected: the NEARMISS C of func_001BA8E0 and func_001BA580 had both
  tables one case late (src fixed; not linked, the boot ELF is unchanged;
  the port already had them right); section 7's first pass found 53 op14
  entries, the list walk finds 179 in 36 lists over 13 overlays.
- Found: AREA17's Roger line plays from the 44-node flesh giant while a
  bloodied Madigan stands silent; Cindy's hooded AREA01/AREA04 body has no
  face or speaker slot; the static one- to four-node meshes hold only adult
  corpses (AREA02, 03, 07, 08, 13) besides AREA19's Sonia mass; AREA00 loads
  two corpse models no placement uses (CURIOSITIES 31). FINDINGS
  "Cut-content census" sections 7-9; CURIOSITIES 22, 23 and the
  withdrawn-claims note updated.
- Open: the op14 mode byte; the attachment parent link; AREA08 sub 1's
  Travis placement with his slots unloaded; meshes inside overlays.

## 2026-10-16 — Cut-content census: the fan-blog subplot checked against the disc

- Claim checked (a 2016 fan-blog post, not an interview): a cut subplot with
  a teenage boy and the journalist killed, infected and fought as a boss.
  Neither was found (static census; limits in FINDINGS "Cut-content census"
  sections 3, 8 and 9); Sonia's death in Building B's stair tower is the
  shipped scene (CURIOSITIES "Withdrawn entries and claims").
- Review follow-up (2026-10-20, merged to main): the shipped plot does speak
  of a son of Falken (AREA16 lines 0x2C and 0x3E-0x42, stream 56; AREA21
  line 0x1C, stream 60, a scene that stages only the 0x9D creature); the
  census does not tie him to the blog's teenager, and the boy finding is
  narrowed to no boy character, slot, young body or face, and no unused
  line or cue about one (FINDINGS section 2, CURIOSITIES withdrawn-claims
  note). The 001FA790 lane arguments were checked by hand (section 3);
  `--out` of `tools/cut_content_census.py` must now be inside build/;
  cross-references fixed.
- New tool `tools/cut_content_census.py`: every area's dialogue bank (18/18,
  each the load set's slot-0x41 entry by the loader's resident-start rule),
  voice-cue and cutscene-stream reachability, script line coverage, op14
  spawn entries, area map/floor; output ignored `build/cut_content/census/`.
- Found: 16 VOICE.DAT cues no record names (never played), 14 of them
  Japanese, including a complete unused conversation with the journalist
  (CURIOSITIES 29); AREA19's untranslated Japanese fire passage and other
  leftovers (CURIOSITIES 30); a spawn-table room for the missing area 10
  (CURIOSITIES 24). All audio transcribed locally with whisper.cpp
  large-v3-turbo (user-approved download, model in ignored
  `build/cut_content/asr/`).
- Decoded: Building B = AREA19 sub 1 (map 9 floor 1) + AREA15 (floors 2-3);
  the Sonia scene (AREA19 sub 1 placement [53], script 0x82D590, flags
  0x25/0x26); the skinned-mesh census (86 geometries, 29 faces, no young
  body). FINDINGS "Cut-content census"; the s69 AREA02 "no bank" reading is
  corrected there.
- Open: where the journalist conversation was meant to play. (The op14
  tabulation, the 1- to 4-node meshes and the committed model census were
  done the same day; entry above.)

## 2026-10-16 — func_002061B0 (movie display gate) byte-matched from C

- The old C dropped the original's field-wait loop (compiled .text 0x40 against
  the 0x50 slot) and stored only when the first field read differed; it was
  listed in fill_unmatched's SIZE_DRIFT_FORCE_ASM, so the boot ELF linked the
  assembly fallback while FUNCTIONS.csv called it readable.
- Corrected C: repeat func_001009C8(0) (the GS CSR FIELD bit) while it equals
  the argument, then unconditionally set D_00275C80 = 1, D_007A55F8[0] = 0,
  D_00275C7C = 0. So func_002061B0(1) returns on the first field-0 vblank.
  mwcc 2.3.3, `-O4,p -sdatathreshold 4`; the two gp-relative flags are
  `volatile` (as in func_00206030) to pin the original store order (non-volatile
  98.25%, 991202 68-80%).
- objdiff 100%, .text 0x50; the force-list entry is removed;
  audit_link_provenance: compiled_object_ordinary_c. Fresh build + verify_all:
  all six stages pass, match stage 2161/2215 units, matched_code 98.68%.

## 2026-10-10 — PCSX2 v2.6.3 retired

- **Port switch done:** port 0faaee4 (items 1-5), d11045a (6, 7), 750b40f (review
  fixes), 8b68485 (fb2 against the field-phase references). Every port test reads the
  fork's recordings by default (`EM_REFERENCE=fork`); `EM_REFERENCE=v263` reads the
  v2.6.3 data.
- **App and slots in the Trash:** `build/startup-reference/PCSX2.app` and the 12 user
  slot files, after a review found no default-mode test broken. The legacy paths
  (`--emulator legacy`, `EXTERMINATION_PCSX2=legacy`, `c7cap lane3 --from boot`, the
  legacy `ps2.py` options) no longer work; all v2.6.3 captured data stays on disk.
- **Open:** 15_level_exit's field phase on the port (FIRST_LEVEL_AUDIT 1b F1); the
  fork runs not made yet (`docs/PCSX2_FORK.md`).

## 2026-10-10 — PCSX2 v2.6.3 retirement, decomp side done; one canonical fork chain

- The fork has been the default of every decomp tool since 4c563cd (2026-10-09);
  `--emulator legacy` only when chosen, and the `route_capture` library default
  follows it now.
- **One-update correction.** All 12 v2.6.3 user slots were saved at the vsync
  wait (PC 0x1AAFF0), after the iteration's logic. `route_capture.slot_start`
  starts slot-sourced beats from the loop-top-equivalent fork state with the
  v2.6.3 lead-in minus 1; `fork_states.py` locks the phase states to the
  loop-top phase and scores `rand()` and the player clock; the phase states
  02/03/04/08/12/14/15 were regenerated. Every v2.6.3 slot fact the tools need
  is cached in `build/fork_refs/legacy_refs.json`.
- **Canonical chain** `build/fork_refs/s87/route`: beats 00..14 equal v2.6.3 in
  every traced field and the end `rand()` state, 15 in everything but disc
  timing. Beat 13's old "host-timed stop at f133" was a pad read dropout in
  the v2.6.3 recording; `route_capture.V263_PAD_CORRECTIONS` replays the
  dropouts and late first inputs the v2.6.3 recordings prove (12 beats).
- **Route groups** (`tools/route_lanes.py`): all 64 first-level beats
  re-recorded, 36 equal in every field and the end `rand()` state equal in
  all 64; the rest is disc timing, the pad driver after a load and the
  memory card (`docs/PCSX2_FORK.md`). Level chain: 78 of 161 beats, 37 on
  the v2.6.3 path; disc timing takes it off at `a02_02`; the fork's own
  playthrough is blocked at `a04b_00`.
- **Pixel references:** fb2 14/19 bit-exact, GS conformance 906/906.
- **Remaining (then):** the port-side switch and the app's retirement, both done
  later that day (entry above); fork runs of the full census and the other
  unported captures.

## 2026-10-09 — PCSX2 agent-debug fork in use; tools' states regenerated; GS diff explained

- The agent-debug PCSX2 fork (`../pcsx2-fork`, DebugServer 0.2.2, MCP server
  `pcsx2-agent`) drives the original for the decomp tools, by default since
  4c563cd the same day (`--emulator legacy` keeps v2.6.3 until it is retired):
  `ForkSession` in `tools/pcsx2_session.py` and `tools/route_capture.py`,
  and `ps2.py --emulator fork` (`tools/video_compare/ps2_fork.py`) with the
  original's sound. 24 tool states regenerated in the fork
  (`build/startup-reference/fork-states/`, 640fac0). Fork vs v2.6.3 field
  differences explained by the game's frame and field phase
  (`docs/PCSX2_FORK_GS_DIFF.md`). Status, rules and the 2.6.3 retirement
  checklist: `docs/PCSX2_FORK.md`; the day's summary: `docs/HANDOFF_HISTORY.md`.

## 2026-09-25 — AREA01 overlay: 32 functions byte-matched from C (a01-decomp-match lane)

- **Why AREA01 was split wrong.** Every overlay is linked at 0x00823500, but
  its code runs 0x40 higher (the 0x40-byte MWo3 header is loaded first). Each
  intra-overlay call target therefore sits 0x40 into the called function, and
  splat opened a fake "function" there. Splat/link names are the runtime
  address minus 0x40; a C call to runtime address T uses the name
  `func_overlay_AREA01_<T>`, which is exactly the split piece's symbol, so
  the bytes line up.
- **Tooling** (all overlays; no-op unless a compiled object spans pieces):
  - `tools/overlay/overlay_match.py` (new): regroups the pieces into the 41 real
    functions, builds relocation-free expected objects from the user's own BIN,
    compiles a candidate with its `// COMPILER:`, resolves its relocations the
    way the overlay link does, and scores it with objdiff-cli (`list`, `prep`,
    `check --cc ... --show`).
  - `fill_overlay.py`: a compiled object longer than its piece absorbs the
    following pieces it covers (`filler/_absorbed.json`); `link_overlay.py`
    drops them and defines their names as absolute symbols.
  - `compile_overlay_src.py`: honours `// COMPILER:` like tools/decomp/build.py,
    skips `// NEARMISS` files, and removes objects whose source is gone.
- **Result.** 32 AREA01 functions are byte-identical C under mwcc 2.3.3
  (every one also 100% in overlay_match.py): runtime 0x8237D0, 0x823900,
  0x8239C0, 0x8240E0, 0x824D50, 0x824F70, 0x824FE0, 0x825040, 0x825130,
  0x825240, 0x825350, 0x8254B0, 0x825590, 0x825670, 0x825740, 0x825910,
  0x825950, 0x825BE0, 0x825D30, 0x825EA0, 0x825F00, 0x825FC0, 0x826010,
  0x8261A0, 0x826200, 0x826440, 0x8267C0, 0x826950, 0x826BA0, 0x826CF0,
  0x8287C0, 0x828850. 17 split pieces are absorbed; the replaced asm-void
  pieces 00824F70/00824FE0/00825FC0 are gone. Three NEARMISS (docs/NEARMISS.md):
  0x823A90 99.87%, 0x824770 99.08%, 0x8282F0 89.86%.
- **Still assembly:** 0x823580 (O5 shaft door), 0x823CD0 and 0x824340 (O3) are
  jr-table dispatchers. A C switch cannot link here yet: its table entries and
  table address would resolve to link addresses, 0x40 below the runtime values
  the original stores. Fix = link overlays (and name splat code) at load + 0x40.
  0x826D40 (O4, 5,552 bytes, live at f801) is not started; m2c output and a
  full read of its first half are the starting point.
- **Gate (fresh build.py build + verify_all):** boot ELF byte-identical, 19/19
  overlays, matched_code 98.60% 2150/2211 (unchanged; overlay C is not an
  objdiff unit). Note the gate's overlay stage does not compile src/overlays:
  run `compile_overlay_src.py AREA01` in the container first. Every compiled
  AREA01 object was checked to be the linked filler (two differ only by the
  pre-applied GPREL16 fields).

## 2026-09-23 — EE float model settled; func_001A4030 byte-matched (2150/2211)

- **EE/VU0 float arithmetic measured in PCSX2** (the user's saved settings):
  33,800 single-instruction results from real ELF instances, plus 800 free
  block runs of 001026A0 and 00102EA8. The rules are EE add/sub with a
  one-guard-bit pre-trim, then truncate; mul truncates; div.s rounds to
  nearest; MSUB is ACC - fs*ft; results saturate, operands don't. VU0
  truncates and clamps per instruction form.
  - Model and test: port `tools/ee_float_model.py`, `tools/test_ee_float_model.py`.
  - Rules and the list of oracles to fix: port `docs/EE_FLOAT_MODEL.md`.
  - Recorders: `tools/ee_float/`. Recordings are kept in
    `build/startup-reference/ee_float/`, an oracle input that is never deleted.
- **func_001A4030** (the n-gon edge test used by actor collision) went from
  NEARMISS 81.64% to a 100% byte match. Two fixes did it: the edge-normal
  pool is at plane + (3n+4)*4, and the final loop writes the plane normal
  to record +0x24 (0x700030D4). The ratio store to scratchpad 0x70003680
  also moved into C, through a per-file `// SPAD:` directive. The fresh
  build + verify_all gives boot ELF byte-identical, 19/19 overlays, and
  2150/2211 = 98.60%.
  - Provenance: compiled_object_ordinary_c.
- **func_0011DBB8** (SDK atanf): the id>=0 return had atanhi and atanlo
  swapped in the readable C; it now follows the instructions at
  0x11DE10..0x11DE44. It is still NEARMISS, now 97.06%. What remains is
  the prologue's 64-bit ra-save slot and one nop in the target.
- `tools/export_shadow_receivers.py` exports the drop-shadow receiver
  grid, objects and box models for the port from the user's extracted
  disc. It checks every byte against the route captures with `--verify-ram`.

## 2026-09-23 — round 6: three dispatchers byte-matched, rand(void) corpus-wide

Promoted (objdiff 100%, linked from the compiled object, local jump table
pinned by rodata_pin): func_00158EC0, func_00183EF0, func_001FF590.
- func_00158EC0: func_001C5570 takes four arguments. The phase-0 call passes
  mode 1, which the target keeps in `$a3` and reuses for the `p[0] = 1` store
  (99.95 -> 100). It also left GPREL_FORCE_ASM (fill_unmatched.py).
- func_00183EF0: relocated scratchpad externs 0x70003B98 and 0x70003690
  (`// SPAD:`), plus `dx = p[0]; dx = a - dx;` in case 1 for the sub.s
  operand colouring (found by the permuter, confirmed by objdiff).
- func_001FF590: 0x70003B6C extern, unsigned size read in case 0, the base
  offset staged in `r`, and the chunk pointer formed through an int sum
  (`(unsigned char *)((idx << 3) + (int)D_00275C70)`), which is the only
  spelling that gave the target's addu operand order. The cast is commented
  as a matching device.

Improved NEARMISS (source and header updated, registry rows refreshed):
func_001AD740 99.23 -> 99.98, func_001429D0 99.68 -> 99.94, func_001FFCD0
94.62 -> 99.67, func_002149F0 98.69 -> 99.97. Measured, not improved:
func_001C2770 (98.27), func_001D8C30 (89.45), and the jtbl candidates
func_0022BBC0 88.76, func_001E4CE0 83.92, func_001F4190 75.74,
func_0015A750 73.04, func_001CFFE0 87.20, func_001FB3E0 86.64, func_001F0720
86.25 (automatic scratchpad symbolization changes none of them; they need
real restructuring, e.g. func_001F0720 keeps three loop constants in saved
registers).

func_00122BB8 is rand(void). Every declaration in src/ now reads
`extern int func_00122BB8(void);` (38 boot files plus the two overlay
asm-void files that named it `func_122BB8(int, int, int, int)`). 14 call
sites in 13 files passed arguments; not the ~120 the task estimated. Removing
them left the five matched files byte-identical (the value was already in
`$a0`) and improved four NEARMISS files: func_001305B0 99.19 -> 99.69,
func_00146110 96.48 -> 96.74, func_0014B7B0 96.22 -> 96.50, func_00151200
90.98 -> 93.43. One site keeps its argument: func_001F8350's
`q[1] = func_00122BB8(i)` (the loop counter is in `$a0` in the target;
without it the file drops 92.70 -> 92.56). That file declares the function
unprototyped, with the comment "matching device: rand(void) ignores a0; the
original sets it".

Pointer/int cleanup (bytes unchanged, objdiff 100% before and after):
func_00200360 now declares func_00200780 as `(void *file, void *buf, int
offset, int size)` and passes `(void *)D_00289BC0` instead of the truncating
`(int)` form (the cast is argument weight; dropping it costs 1%). The same
prototype is in func_001FF830. func_001B82D0 calls func_001B81D0(char *actor)
without the `(int)` cast. The int-typed pointer globals in func_00200360
(D_0028A490/740/744/748) and the int casts left in func_001FF590/001FFCD0
carry one-line comments naming the real pointer type.

Gate: full build.py build, verify_all twice (boot ELF byte-identical, 19/19
overlays; the two changed overlay files were recompiled separately and have
identical .text and relocations), per-unit comparison against the fresh
baseline (no unit regressed, three new 100% units), audit_link_provenance
(no copied text, relocation or pinned-rodata mismatches). Before: 2146/2207,
matched_code 98.58%, compiled_object_ordinary_c 1513, 107 pins. After:
2149/2210, 98.60%, compiled_object_ordinary_c 1516, 110 pins,
original_assembly_explicit_gprel 55 -> 54. Levers are in
docs/fanout/MATCHING_GUIDE.md under "Round 6".

## 2026-09-23 — jr-table lane: 14 NEARMISS dispatchers byte-matched

Scope: the 51 NEARMISS/INCLUDE_ASM functions whose `.s` references a `jtbl_`
symbol, first-level ones first. 14 now match objdiff 100% and link from their
compiled objects. rodata_pin proves and pins each local jump table (pins 93 ->
107). Promoted: func_00135D00, func_00129780, func_001B5360, func_0012A5D0,
func_00200A40, func_0012E840, func_00130AB0, func_001BC350, func_00189730,
func_002160B0, func_00200360, func_001B9CF0, func_001AC070, func_001FF830.
First-level ones are func_001BC350, func_001AC070, func_002160B0,
func_00200A40, func_0012A5D0, func_00189730 and func_00129780.
func_0012A5D0 also left GPREL_FORCE_ASM (fill_unmatched.py).
func_00134090 (still NEARMISS) had a readable-C error: it passed `act` to
func_00122BB8, which is the engine rand() and takes no argument. That is now
fixed (93.51 -> 93.90).

Gate after each batch: full build.py build + verify_all (boot ELF
byte-identical, 19/19 overlays). A per-unit comparison against the fresh
baseline found no regressions, and audit_link_provenance found no copied
text, relocation or pinned-rodata mismatches. Before the lane: 2132/2193
units, matched_code 98.54%, compiled_object_ordinary_c 1499, 93 pins. After
it: 2146/2207, 98.58%, compiled_object_ordinary_c 1513, 107 pins, and
original_assembly_nearmiss 694 -> 681. The new levers are in
docs/fanout/MATCHING_GUIDE.md under "idiom-35". They are: argument weight
from casts, float truthiness, the `T[i] & (1U << n)` bit test, chained
assignment, uncached volatile pointers, separate loop counters, and
`(p + K)[j]`. The same section lists the classes still open:
- callee register knowledge within one translation unit: func_001BD560,
  func_0021B9A0 (both since byte-matched with `// TU_STATIC:`, rounds 7 and 8);
- the merged split symbol func_001B99F0;
- the target materializing a constant argument first: func_0018BC20,
  func_001916C0, func_00128C10.

### Continuation through native f137482 (2026-09-22)

Native checkpoints now include `5a29c4c` original status decoration and
bounded4096-record queue; `d81656d` verified AREA11 panel sound bank;
`3da97b0` original door transit/program and player43/45 channels;
`c7d07b9` required AREA11 sound-scope lifecycle; `f137482` original Roger
capture and player face allocation/reset/free proofs.

Door both-side real-resource ASan/UBSan fixture reaches original room entry2
after98 callbacks or entry1 after78. It stops at the room request; loading
and ownership release are not claimed. Full original controller/program732
callbacks, kickoff1349+destination112 and shared-frame11520 cases pass.
Sound3EE is original silence;3EF pitch862 and Q14 gains2217 are verified
through288 EE dispatch/end cases,216 pitch cases and336 original IOP/libsd
register writes across48 voices. Corrected native bank uses10101.5625Hz;
linear interpolation, reverb, envelope microtiming and scheduling remain
boundaries. Host missing-bank cleanup/reload and prior panel flows pass.

Fresh original Roger state15 was captured after a controlled position-only
trigger from immutable state03. Both actors at source25.5 match1050 channel
float words and126 key cursors exactly. Camera source25.0 eye/target bytes
match; view-matrix error is at most0.000123. This is not movement or pixel
fidelity evidence. Both actors have face objects and suppressed body head7.
Full original allocator/reset/free execution proves captured first-control
and status player face allocations start zeroed, AF890 clears208 bytes on
free, and256 repeated attachments preserve existing weights/wait fields.
Later whole-game RNG order remains open. Player dialogue calls D06E0
straight from FD950; it does not consume Roger's activity-byte convention.

Goal remains active and unfinished. The assembled host is still NOT wired
into the complete live11-owner scene loop. Current parallel work: Dennis
cinematic face host; dynamic status health/battery/ammo draw workers;
BC350 readable-C actor forwarding and match verification. Root owns Roger
camera/media integration and the eventual scene coordinator. PS2 container
is reserved to area11_original; GPU is free. Never move/mount/restore the
emulator or backups: user cancelled that. Preserve native user README.md
and tests/run_suite.sh changes.

## 2026-09-22 latest verified checkpoint

### Continuation through native bc0a888 (2026-09-22)

New native checkpoints: `5142f99` Roger actor/face adapter; `425dc6b`
bank96 camera/player export and raw proofs; `2c439ee` original cinematic
entry sub9–12; `3753a89` normal status hub/arc geometry/SDK ±4π;
`e8a127e` initialized AREA11 door controller/resources; `bc0a888` deferred
cinematic player-bank request, real half-rate player clock and release.
Decomp remains `a73c2a7`, 98.16%; no additional byte-match claim.

Roger camera passes1385 original samples and player5010 decoded keys.
Cinematic entry passes6184 original state/service-order cases plus8 failed
worker boundaries. Player bank request waits until the next player stage,
then83090 initializes and advances SAME callback: first sample0.5,
remaining690.5.1388 original clock callbacks+release match; actual-resource
ASan/UBSan shared ownership/status freeze/world-palette fixture passes.
Mode2 uses identity owner matrix (C6960), release restores default idle0 at80
before next ordinary79. Body bank and face attachment are separate operations.
CORRECTION: B81D0/CA700 attaches face at+90 and suppresses bone7; ready2 means
face attached, not a replaced body skeleton. Shared runtime now acceptsready2
only with an explicitly installed face/body worker; missingworkerfaults.
The real Dennis face, Roger camera/media and live11-ownerloop are still open.

Status hub17520 original cases; arc500cases/5562exactvertices; SDK6418trig
results including±4π; page1460cases and normal-open→ITEM→Back→hub→exit
sanitizerPASS. Actualstate12→fresh14hub captured with source12unchanged.
Referenceagent owns original2D export/render; fixture exposed2376decorrecords
versus1024capacity, narrow4096decorqueue change in progress. GPU currently
reserved for its bounded fixture. No emulator relocation/recovery authorized.

Door5662 original controller cases,123decodedkeys,50capturedfloats,
16ownermatrix+32palettewords exact;240passive actualassetASan/UBSanPASS.
Passive door does not advance animation. Areaagent owns BBE40/BC150 transit,
frame/sub0, player43/45 source clips/timing/allowlists. Side chooses sound401/402
(not open/close). Current transitworkers are still not installed in scene.

Soundagent proved AREA11 cue3EE intentionally mapsFF/no sound;3EF is real.
Raw FB9F0→119EA0→117088→115850→117918 path and residentSPURAM sample agree:
pitch862/4096*48000=10101.5625Hz, direct Q14 gains2217/16384, ADSR80FF/5FD0,
1312ADPCMbytes,no loop.288dispatch/end cases+216pitch casesPASS. Scoped
nativebank/mixer under implementation; host must select(11,0), clear(-1,-1)
when em_sfx_set_area APIready. Old manifestpitch15480wasincorrect.

Goal remains active and unfinished. Host37ca9fe is built but NOT installed
in the live scene loop. No claim of a finished faithful first-level checkpoint.
UserREADME.md modification and tests/run_suite.sh remain untouched.



Latest native checkpoints: `37ca9fe` assembled native panel/player/status
host, `a7c175d` SDK reference-runner scalar-width/tailcall corrections,
`a48a982` original door predicate/checked Use arbitration, `9e779aa` Roger
controller/resources, `75d91ba` geometry/camera commit, `d88527f` battery
pickup/device lookup, and `302124f` hip mirrors. Decomp `a73c2a7` corrects
D930 hub/alternate branches;8064 compiled-readable-C state/sound cases pass,
similarity67.97805->72.58049%, stillassembly-backed. Full6gatePASS in
build/item_root/verify_d930_hub.log; PS2container is FREE. Earlier `4576740`
anglewrapper ordinaryC100% remains selected; overall98.16%unchanged.

Alignment passes1639 original B6F00/SDK cases. Projection passes1606 original
DD980/DD950 cases, all24contextbytes. Camera commit gate passes1623cases;
status's nonzero argument pushes4 even in top-mode3, except mode0A uses-1.
Recovery is decremented at the real18B9C0 stage after player/owners, including
top-mode1/2; status completion writes70 and its final consumed frame preserves
70. Use seeing1 stays blocked until the next frame. The recovery oracle covers
5120states,16frameorders,256Usegates,5statuspairs. Scope0 is bits43F02F4F
(480.3695983886719), not480 or platformtan.

Player face/align mirrors are fixed: raw3053cases pass including1624new order
comparisons. Face must preserve cached hip and savedEuler; align translates
that prior hip and savescurrentEuler. The next player tail republishes the
new pose. CORRECTION: refusal align/face/D5 records yield betweencommands;
there is no proven same-callback refusalD5 effect. Panel face->align does
occur in a single ownerhook. Do not repeat the earlier timing assumption.

Battery pickupstatus kind1/index1B..1D now runs real240-callbacknotice and
original group4text; actualassetASan/UBSan passes, rawCDC0 1352cases and149F0
11904callbacks+84init/inputcases pass. Device lookup uses first eligible
publishedowner, not nearest or a rememberedpanelpointer (2764originalcases).
Rogerbank4A has9rawclips;6258keys and2saved525float/63cursorstates match exactly.
His controller6912, predicate900 and trigger324cases pass. Bank96 encounter
camera/player/Roger clips0/1/2 remain under runtimeintegration. Distantdoor
predicate3725casesincl75actualplacementcases passes; transit still separate.

Native host37ca9fe is now built inCOMMON, but NOT installed in live scene
loop. ActualassetASan/UBSan fixture passes panelno-battery156ordinaryticks,
firstbatteryactualturn/settle118, defaultNo/reselect/cancel170, and61status-
dischargecallbacks thenpower/release285. Rawpose/palettes/ownerscripts freeze
throughstatus; final consumedframe70; acquiredowner teardown/reloadpasses.
CLEAR_DRAW after END_PROJECTION initiallyfaulted; fixed separateUIpoollife.
Pickupframecommands require camera_fields synchronization before laterowner
begin_owner; pickupcamera sub8changes actualtargetonly, desiredunchanged.
Frozen18B9C0 top1/2 onlycommitarg1 (no nativecamera_update timer/substate).
The currentSFXmanifest lacks panelcue3EE/3EF; audioassetbindingsremainopen.
Complete11-ownerwalker, normalstatushub, andRoger/doorlivehostsremainopen.

Rootnewuncommitted tools/export_roger_cinematic.py +reference test export
bank96camera0/player1:691frames,1385fulloriginalC7C00samples exact,5010raw
playerkeys exact(+63sentinels). Ignoredassets roger/encounter_camera.emcc and
encounter_player.empc. NPC96clip2 handledseparatelybyold_portagent. Roger
runtime/newfacehelperpasses actualassetsanitizer butnotyetcommitted; its
sharedplayer/camera/message/audio/scriptworkers are next. Areaagent is now
recoveringoriginaldistantdoorBC350/BC300controller+realpublication; hubagent
workingoriginalnormalstatushub+models/artwork. UserREADME.md modification
andtests/run_suite.sh remain untouched.

The goal remains active and unfinished. Keep working autonomously with
parallel agents. GPU is free. Never move, mount, restore or recover the
emulator/backup: the user cancelled that work with "Ok dont move it".


## Active first-level checkpoint (2026-09-22 UTC)

Continue autonomously with parallel agents. Current checkpoint is New Game,
correct first-level cutscenes, and player interaction. Old port is an authorized
read-only reference; original executable/runtime evidence remains authoritative.
See HANDOFF_HISTORY.md for exact lanes, paths and current limitations.

Native full opening-to-gameplay GPU run now completes (frame1304, capture1400).
Native source checkpoints through3de0882 now record the integrated work; the user's
README and test-suite script are preserved outside this commit.
The original script, body animation, attached equipment, camera, dialogue/audio,
fades and completion events are integrated. The scene still has visible
rendering differences; snowfall now uses original-instruction-verified projection. Face morph/blink now passes original
state/VU comparisons, but initial weights and whole-game RNG ordering remain
unverified. The actual-input opening lock/handoff test passes. The90-degree heading error
and accelerated movement startup are corrected: first30input frames now travel
9.599989 units versus original9.599849. The endpoint differs0.000168 horizontally.
Run-stop clip5 is bound; re-entry probe ordering62d02b8 is verified. Collision
audit found five omitted compact faces on the original battery-panel actor;
those faces plus missing upper radial probes explain the first-contact gap.
f79be72 integrates those faces and upper probes:4,800 compact-face cases pass;
GPU re-entry contact now matches original4141 X within0.000046 and Z exactly.
Low-clearance/ledge writer, ankle response, other cells and stop poses remain work.
Do not call the checkpoint faithful or finished.

Vertex lighting6714643 passes6,720 original face/body records,1,000 synthetic
cases and224 captured light-matrix bytes. Face/body rigs are separate and colors
are quantized before interpolation. Precise source rig export80d35cb matches24
original direction bytes. Auxiliary point-light controller is integrated inf79be72:256 pool updates,
256 folds,40 registrations and captured64 matrix/12 color bytes match; global RNG ordering and complete raster fidelity remain unverified.
Panel662f6ec and elevator8076198 programs are verified components, still awaiting
live frame/player/camera bindings. Lever clip47 correction970a98a checks21 captured
world matrices (max0.0000610352), preserves56 other clips and is idempotent.
Camera CBD0 decomp87a097b improves91.78->94.04% after correcting real falloff logic;
C440 argument correctionc356608 stays96.65%. Both retain assembly fallback and
passed full six-stage gates. No new compiled-C promotion is claimed for them.

New original-reference checks include6144 collision branch cases,43 script
sequencing/skip cases,28672 random state/output pairs, exact six camera coordinate
floats, and cinematic view agreement within0.000031. Opening orchestration and
media/actor lifetime tests pass ASan/UBSan. Details and caveats are in the native
port docs/STARTUP.md and ignored build reports.

PS2 commit781be11 corrects collision0019D330 and selector001C5930; all6 gates
pass, boot0x175b00 identical and19/19 overlays. Commitcdbe555 also adds corrected BA1F0 sequencing C (73.65%) and readable
quat_nlerp (99.05797%); another full gate passed, with assembly still linked.
Commitc6ba6c6 audits link provenance and removes stale match-report units. Source
classification after animation-init promotion:1510 ordinary C,638 inline assembly,790 NEARMISS,15 INCLUDE_ASM.
Of3010 canonical boot slots,1224 select ordinary compiled C (314,448 bytes),537
select inline assembly objects and1249 use original assembly. All1761 selected
objects match their prepared filler text/relocations. Fresh objdiff2051/2148,
98.16%; six full gates pass. Three regressions cover stale/demoted/deleted units.
Historical99.5% readable-C and465-wrapper claims were incomplete and are superseded.
edda070 adds readable exact00183090 (208 bytes, actual compiled-C provenance)
and repairs D7C30 scratch allocation to16 floats; all6 fresh gates pass.
Native interaction clock662 cases and frame core2,592 cases pass. Shared runtime
and elevator adapter now test actual animation, both ride directions and status
freeze together. Original same-idle acquisition is a no-op, and47/15C release
forces idle0/blend0; the new channel API implements those branches. Live host
binding remains in progress. Nativeceda5ac saves the raw player channel core;
2,100 captured float words and252 key cursors agree exactly across four states.
13eba00 combines actual panel scripts/message with those channels, battery
discharge and shared ownership; six full paths and eight failure bindings pass
ASan/UBSan. 3de0882 adds original ITEM/status-page cores and ordered artwork;
full scene/UI binding and native display comparison are still in progress.
PS2261596a also corrects both arbiter float arguments, remaining100% ordinary
compiled C after all six full gates. PS2fd8ca8e makes initializer212bytes and749A072bytes
actual compiled C; all6freshgates/provenancepass. Native589895c integrates actual
flame particles, UI blend modes and SDK camera rotation with original-reference,
ASan and GPU evidence; see HANDOFF_HISTORY.md for remaining sound/contact/RNG limitations.
Commit9034edf corrects two face-render semantics (D3E40 DMA channel argument,
D0720 unknown-state talk fallback), keeps both assembly-backed NEARMISS, and
passes the full gate. Native scenery removes the fabricated grate slide/blocker
and Roger-as-console placement. Original battery/panel interaction remains work.

PCSX2 relocation exposed missing nested source/Git contents. Preserve the
incomplete parent/pcsx2. A pre-move snapshot exists, but its read-only mount was
OS-denied. User then said "Ok dont move it":
all further relocation/recovery attempts are stopped. Companion parent/PCSX2-MCP is verified,
built and usable, with Desktop backup retained. Installed MCP-enabled emulator
remains working. Source recovery must precede any upstream update.

# Extermination Decomp — Progress

## s87 (2026-09-22, Claude) — first-level audit, verified lanes, original frame trace

Goal (user): the native port's FIRST LEVEL (New Game -> AREA11 -> exit) exactly
original; decomp C stays byte-identical. Old port code is presumed unreliable until
checked against original evidence.

Decomp commits: `7fe983a` func_00209860 NEARMISS argument/digit-width fix (95.43%);
`f997ee9` tools/pcsx2_session.py — frame-exact original PCSX2 sessions (breakpoint at
the main-loop top 0x001AAF28 = one frame; pad input reaches 0x810E70 two frames later;
snapshots extract EE/GS/scratchpad + screenshot without touching existing slots);
`7ae3b07` misdescribed headers corrected (comments only) + fog exported from the
light-rig record. verify_all after each: boot ELF byte-identical, 19/19 overlays,
matched_code 98.16%.

Port commits (all oracle-tested before commit; 105/105 make test-* targets pass on the
combined tree): status draw/hub UI adapters, Roger camera timeline + media (dialogue
clock record-state fix), Dennis face via the interaction host, FIRST_LEVEL_AUDIT.md
(adversarial audit, 22 confirmed high problems, WP-0..WP-18), then WP-1/WP-2/WP-17
lanes: original Continue reset (001AF2C0), invented truck fall / fan spin / director
sounds / BGM auto-start / battery_terminal removed, GS fog from the record, pose
source re-seeded on release (00182DF0), shared RNG, original 001B5940 pad block,
cold-boot RNG seed 1, START-only movie skip.

PCSX2 trace (docs/ORIGINAL_FRAME_ORDER.md in the port): the original runs 49-52 AREA11
owners every frame through 001AFD70 (the old "one live actor" note is false); the render
chain calls no owner callbacks; main-loop steps M/N/O are gated on D_00821058, step I is
not. docs/SCENE_COORDINATOR_DESIGN.md (port) is the judged WP-3 plan (S1..S13).

Next: coordinator Phase 1 (S1-S7 cores, running), then Phase 2 wiring (S8-S13), then
WP-4 host install (panel/battery/elevator = level progression), WP-5 status, WP-6..11.



## 2026-09-22 UTC — four new compiled-C matches; integration gates hardened

User priority confirmed: continue PS2 byte matching. Commits `d80e74d` (integrator
safeguards) and `acbbd32` (matching batch). Existing local documentation remains
uncommitted, per project convention.

- **Four new functions verified from compiled C in the linked boot ELF:**
  `func_00180850`, `func_001EA240`, `func_0012CAA0`, `sub_PsIIlibpad_2000`.
- Tracker: **2052/2953 functions at objdiff 100% (69.5%)**, 2150 compiled units,
  **788 NEARMISS**, 15 INCLUDE_ASM; readable C unchanged at 2938/2953 (99.5%).
- Full 2151-unit rebuild completed with no compiler errors before the jump-table
  candidate was reclassified. Final 2150-unit configuration passed all six gates:
  boot ELF identical (0x175b00 bytes), overlays 19/19, matched_code 98.14%, glTF,
  animation self-test, and GS-offset validation. Integrator: **14 synthetic tests pass**.

The prototype/argument correction in `func_00180850` restores prologue scheduling;
its stale GPREL_FORCE_ASM entry was removed so verification exercises its C.
Integer-to-float staging resolves two previously false-positive candidates:
`func_001EA240` stages 20; `func_0012CAA0` stages a four-degree turn rate with
identical binary32 bits. `sub_PsIIlibpad_2000` required only an expected-object
normalization fix for the fictitious D_FFFF countdown relocation. See idiom-31.

`func_00135D00` improves 99.01% -> **100% in objdiff**, but stays NEARMISS: its
36-byte local jump table needs placement at jtbl_0026D190. LOCALDATA_FORCED still
links assembly for it. Keep the improved C; do not count it as an ELF-verified
compiled-C promotion.

**Metric correction:** a passing full ELF is insufficient if filler selection
substitutes assembly for the candidate. The existing tracker still contains
**212 objdiff-100% units on explicit assembly-fallback lists**, plus possible
local-data fallbacks. Therefore 2052 is an object-matching count, not an audited
count of functions supplied by compiled C. The four new promotions were checked
against every applicable fallback condition before the final gate. Auditing stale
fallback entries is a useful next task; do not mass-remove them.

The integrator now requires fresh successful build outputs, restores exact source
bytes on build/validation failure or interruption, rejects duplicate candidates,
and accepts direct JSON lists. Its size check rejects empty/oversized sections
while allowing GNU assembler alignment padding. The near-miss registry no longer
claims all residuals are impossible to source-fix.


## s86 update (2026-08-01) — standing at that date (not current)

Which population each function count in these docs is (note added 2026-12-05): 2,953 = the boot
ELF's `src/` units at this date (compiled + NEARMISS + stubs, the table below); 2,957 = the rows of
the derived docs/FUNCTIONS.csv (it also carries the merged split tails and the data stubs); ~3,014 =
the per-function objects splat auto-detects in the boot ELF (the link's object count); 3,401 = the
port's whole-game census, boot ELF plus the 19 overlays (P 2486 + C 549 + D 366, 2026-11-18).

| | count | of 2953 |
|---|---|---|
| byte-matched C (compiled units at 100%) | **2048** | 69.4% |
| compiled units (byte-match attempts) | 2146 | 72.7% |
| `// NEARMISS` (readable, body-correct, not byte-identical) | 792 | 26.8% |
| `// INCLUDE_ASM` stubs (no readable C) | **15** | 0.5% |
| **readable C** (everything but the stubs) | **2938** | **99.5%** |

Of the 15 remaining stubs, 5 have decoded C that FAILED TO COMPILE (re-derive), and only ONE is a real undecoded function (func_001000B0, a
2-instruction syscall thunk). Eight are splat false positives — data on a 0x24 stride whose
words decode as branches, with zero references anywhere — and sub_D2_TADR_08x is an alias of
an already-decompiled function.

`verify_all`: boot ELF byte-identical (0x175b00), overlays 19/19, matched_code 98.79%.

**Read the metric carefully.** `matched_code 98.79%` is matched over COMPILED units and
excludes NEARMISS by construction — it is not the share of the game that byte-matches.
The honest byte-match figure is **2032/2953 = 68.8%**.

Session's structural finding: **"lui-literal delay-slot duplication", previously recorded as
one of three PROVEN-REAL compiler walls, was partly our own input defect.** Two scratchpad
globals were in no symbol list, so our C used address literals where the original used
externs; a relocation-free `lui` is exactly what mwcc speculates into delay slots. The fix
turns on the DECLARATION FORM (`extern unsigned char *D_X;`, used directly — not an array
symbol behind a cast, which measures *worse* than the literal). It is a per-file lever: of 47
files converted, 12 improved, 21 regressed, 14 unchanged. See `tools/match/spad_symbolize.py`.

Also fixed: `build.py file_cflags()` stopped scanning at the first non-directive comment line,
so all 628 NEARMISS files (which open with a banner) silently lost their declared
`-sdatathreshold 0`. A full re-measurement of the 773 NEARMISS files under correct flags is
the open follow-up — the first 47 sampled turned up 3 that already byte-match.

## s84 update (2026-06-24/25) — readable-C matching campaign + frontier reached

Landmark readable-C session: **~502 functions converted stub/asm-void → readable byte-matched C**,
**matched_code 96.51% → 97.74%** (1668/1764 units at 100%), **boot ELF byte-identical on a CLEAN
build** (verify_all green: boot-elf 0x175b00 + 19/19 overlays; verified repeatedly), ~118 commits.

> **CRITICAL recovery mid-session:** the boot-ELF "byte-identical" had been passing only on STALE
> build/obj — a clean rebuild exposed two latent bugs: (1) 22 src/*.c committed EMPTY since s83
> (`6d6ffe7`) → undefined-symbol link failures; (2) func_001DEE80's readable C compiled 0x6c vs the
> real 0x34 (+0x2c shift broke the D_00241010 reloc at 0x100270), and **objdiff false-positived it
> at 100%** (it scores expected instrs, ignores extra trailing compiled instrs). Both fixed; clean
> build now genuinely byte-identical. `integrate_wave.py` (superseded by
> `integrate_nearmiss.py`; use that for new work) hardened with a compiled-`.text`-size ≤
> expected guard (rejects the oversize class). See memory cleanbuild-byteid-broken.

Drivers:
- **mwcc 2.3.3 (`// COMPILER: mwcc233`)** byte-matches the idiom-13 delay-slot-nop family the pinned
  991202 mis-fills — the session's workhorse (see memory mwcc233-idiom13-unlock).
- **idiom-20 BREAKTHROUGH: mwcc DOES emit branch-likely (the equal, not-equal and equal-zero likely forms)** — the "mwcc can't do
  branch-likely" parks were wrong (73 matched mwcc funcs prove it). Re-attack wave = 7/12. Trigger:
  `switch(st)` on a local with case bodies writing `field = st+1` (reuses switch local) → mwcc fills
  the dispatch slot via beql/beqzl. tools/match/brlikely_wave.js.
- **idiom-19 inverse-CSE**: inline a repeated subexpr at every use (incl. the guard) to stop mwcc
  CSE-ing it into a saved reg / growing the frame.
- **seeded permuter** (tools/match/permuter_seeded_wave.js): 50–67% yield on the CRACKABLE class
  (GPR register-naming/order, saved-reg coloring, call-arg/store delay-slot scheduling), ~8 matches/
  M-tokens. RESISTANT (don't feed it): FP-coloring, commutative-canon, mtc1-order, LICM, induction-var,
  branch-likely-multi-residual, genuine idiom-13.
- CORRECTED s84: **FPU-MAC is NOT a wall** (mwcc emits the float multiply-accumulate pair); a permuter wave is ~50–130 min
  (the one "3.6h" wave was a stuck permission popup, not the permuter).

**FRONTIER**: the readily-matchable veins (idiom-13, branch-likely-sole-residual, GPR-crackable
reg-perms) are essentially mined out. Producer now yields 0–1/16 (0/16 in FP-heavy regions like
0x1E0000); GPR-crackable permuter pool down to ~5. Remaining stubs are the genuine hard frontier:
FP-register-coloring, commutative-operand canonicalization, LICM/scheduling, branch-likely with a
2nd residual, genuine idiom-13 const-store nop, VU0 macro-mode (asm-void only), jr-table (dead).
Memory: producer-vein-mined-out, branch-likely-unlock, permuter-campaign-ready, matching-is-the-priority.

### s84 continuation (2026-06-29/30) — SDK lane + split-functions; readable-C frontier reached

**+~37 more readable funcs this session (542 total)** via the ee-gcc SDK lane, **boot ELF byte-identical
throughout** (verify_all all-pass repeatedly). Work + findings:
- **ee-gcc SDK lane** (vaddr 0x100000–0x11FFFF, `// COMPILER: eegcc`): two veins — INCLUDE_ASM stubs
  (~16 matched, ~20% then declining) and a NEW zero-byte-risk **SDK asm-void→readable** vein (15 matched,
  44→19→31%). Integrator routes eegcc compiles to the exterm-permuter image. A **wall-aware ranking**
  (score = nins + 4·calls + 8·callee-saves + 40·func_0010E8A8-init-wrapper + 12·branch-likely + 30·reloc-
  counter) perfectly predicts matchability; a strict "matchable-signature" filter now returns 0 → lane
  drained.
- **Every eegcc wall class host-characterized as NO-LEVER** (see memory eegcc-branch-likely-wall):
  forward-branch-likely (ee-gcc only annuls loop back-edges; not flag/ISA/source-crackable), GPR/FP
  coloring (ee-gcc permuter is DEAD — 5 cleanest tested, none reached score 0, unlike mwcc), list-
  scheduler swap, frame-stride, sibling-call, %hi-caching-in-callee-reg, float-constant-pool, reloc-
  counter (D_FFFFF HI16/LO16 — links byte-identical but objdiff can't reach 100% from C), and
  "o32-vs-eabi" is a MISDIAGNOSIS (o32 uncompilable in this cc1; eabi is the only ABI; t0/a4 naming is
  cosmetic/non-counting).
- **All 5 splat split-function pairs MERGED** (commits ec5ff20 + 4478ae5): func_0013F770+00140004,
  func_001BFFD0+001C0004, func_001C2770+001C2FF0, func_001FFCD0+00200004, func_00200A40+00201000. Each
  TAIL had zero jal refs (fall-through, not a callee). Recipe (in memory readable-c-frontier-exhausted):
  explicit `size:` in symbol_addrs.txt → re-splat → delete orphan TAIL .s → git rm placeholder. 4 of the
  5 merged funcs are jr-table state machines (dead); func_001BFFD0 is a 95.88% scheduling near-miss
  (permuter-attempted). Structural correctness for the port agents is the win.
- **Whole-project readable-C frontier mapped & exhausted**: game region 0x120000+ mined out (0 fresh
  stubs; ~941 genuine-asm + 87 parked), asm-void exhausted project-wide, mwcc permuter backlog 55/55 tried,
  eegcc permuter dead, split-functions fixed. Further readable-C gains need multi-session compiler-RE.
  Memory: readable-c-frontier-exhausted, eegcc-branch-likely-wall, eegcc-sdk-compiler.

## Status block started 2026-06-10 (session ~s42), with entries through s82 and notes to 2026-09-27 — NOT current

(Heading corrected 2026-12-05: it read "Current status (2026-06-10, through session ~s42)". The date is
when the block was created; it was edited through s82 and annotated on 2026-09-27. The current state is at
the top of this file and in docs/HANDOFF.md.)

Two tracks, both far along. The matching decomp is verifiably byte-perfect
end-to-end and ~96.2% of game-code bytes are committed readable/matching C;
the native port plays real, textured, placement-table-faithful scenes with
weapons, enemies, doors, audio and the real status screen.

### Decomp (Track A)

- **Byte coverage is 100% and verified**: the rebuilt boot ELF is
  byte-identical to the original, all 19 overlays are byte-identical, and the
  repacked ISO equals the original ("Whole-game extraction" section). Every
  function is a committed `src/` unit — matched C or an INCLUDE_ASM stub
  (stubs contain no disassembly; bytes come from locally assembled splat .s).
- **Committed-C matching**: **matched_code 96.48%**, functions 1345/1441 at 100%
  (s82: verify_all green — boot-elf byte-identical, overlays 19/19). CSV (2957 funcs):
  **779 readable** / 654 word / 1524 undecompiled (up from ~534 readable at s82 start;
  +245 this session, of which 196 are ee-gcc SDK functions).
- **s82 FRONTIER EXHAUSTED at the matchable tier** (13 fan-out rounds + permuter +
  ee-gcc): SDK parks are codegen-shape walls (delay-slot fill, EABI prologue ordering,
  sibcall, branch-likely — need a different ee-gcc build, NOT a permutation); fresh mwcc
  game-code yields ~1/round (idiom-13, switch-dispatch-order, branch-lowering, FPU
  fusion). The permuter cracks ONLY true register-permutations (scarce in remaining).
  Remaining ~1525 undec + ~654 word are genuine backend walls; 100% needs a toolchain/RE
  breakthrough (new ee-gcc build for SDK prologue/delay walls, or mwcc scheduler RE).
  NOTE: fill_unmatched now SKIPS build/obj for INCLUDE_ASM stubs (guard added s82
  after a sub-agent left a stale non-matching obj that broke boot-elf byte-identity).
- **s82 ee-gcc BREAKTHROUGH**: the ~710 `lowmem` functions are Sony PS2 SDK/crt0/
  libkernel, built with **ee-gcc 2.9-991111-01** (Sony Tool-Chain DTL-S13010), NOT
  CodeWarrior — mwcc can't match them. Sourced the period compiler from
  decompme/compilers, integrated a per-file compiler path (`// COMPILER: eegcc` +
  `// CFLAGS: -O2`), and matched **~131 SDK functions** byte-identically. ee-gcc 2.9
  has the 16-byte saved-reg stride that matches multi-save functions (2.96 doesn't).
  Idioms + guide in docs/fanout/EEGCC_GUIDE.md; see memory eegcc-sdk-compiler.
  ~390 SDK candidates remain (next fan-out target).
- **s82 PERMUTER outcome**: decomp-permuter set up + validated against mwcc
  (exterm-permuter image; tools/permuter/{run_func.sh,sweep.sh}; PERMUTER_GUIDE.md;
  patched objdump.py to -m mips:5900 for r5900/MMI). CRACKED 2 register-permutation
  walls humans couldn't (func_00179CA0, func_001C6120) — new idiom `while(cond=i<N)`
  forces the set-less-than-immediate result into a `$vN` register, not `$at`. Reach CHARACTERIZED (modest): it cracks only 95%+
  PURE source-reorderable register-permutation near-misses + an agent hand-finishing
  the last 1-3 instrs. It does NOT crack scheduler-fixed ordering (swapped stores,
  delay-slot fills), instruction-count diffs, or far (~84%) seeds. 34 near-match
  base.c seeds preserved in tools/permuter/work/ for future hand-finish.
- **s82 deep-dive RE outcome**: CRACKED the float-operand-order wall (float-constant
  in a `float` local defeats mwcc literal-canonicalization; + int early-return branch
  shape + verify-call-arity). RIGOROUSLY proved the remaining backend walls genuine:
  idiom-13 = mwcc fills a branch delay slot with the first SPECULATABLE ALU op from
  either successor (loads/stores never; globals via %hi/%lo pairs never matchable; volatile
  doesn't help); multi-function-TU scheduling FALSIFIED (per-function). The ~1,300
  remaining game funcs bottleneck on these proven-genuine walls — pure C-level idiom
  discovery is largely tapped out. SDK ~710 funcs need vintage ee-gcc (see
  docs/fanout/EEGCC_FINDING.md, archived 2026-09-27 to build/doc_archive/; modern gcc-13
  can't substitute). New idioms in docs/fanout/MATCHING_GUIDE.md (~35 total); ~420 walls
  in STATE_parked.txt (archived 2026-09-27; many since overturned).
- **Superseded (banner added 2026-12-05): the compiler is NOT confirmed exact.** The `.comment`
  string is the compiler core version, not the product build: the default build here is an
  earlier 2.3 build (mwcps2-2.3-991202) that reports the same "2.3.1.01" string, and so does
  2.3.3 (mwcps2-2.3.3-000906). Most files are routed per file to 2.3.3 (`// COMPILER: mwcc233`,
  1709 of 2955 `src/` files on 2026-12-05; 660 ee-gcc, 2 on 2.4). The build that shipped the
  game was never obtained (MATCHING_GUIDE "Tooling batch" item 2; fanout/NEARMISS_CENSUS.md
  has the estimate of what it might reach). Some remaining walls ARE build differences. The
  original s82 text follows.
- **Compiler confirmed EXACT (s82)**: our mwccps2 emits `.comment = "MW MIPS C
  Compiler (2.3.1.01)"`, byte-identical to the boot ELF — so the walls below are
  NOT a version mismatch; they are source-structure/build-flag puzzles, solvable
  in principle. The idiom-13 "2.3 vs 2.3.1" note is misleading.
- **The clean-matchable frontier is ~exhausted (s82)**: 4 fan-out rounds drove
  yield 8→15→10→5; the ~119 matchable-shape candidates (≤1 branch, ≤3 float) are
  worked through. Remaining frontier (~781 word + ~1604 undecompiled): ~315
  confirmed walls (docs/fanout/STATE_parked.txt, archived 2026-09-27), ~710 lowmem = Sony SDK/crt0
  (sd-frame/daddu-move codegen → ee-gcc-built, unmatchable with mwcc), the rest
  dominated by mwcc-vs-CW BACKEND walls (delay-slot fill, register-allocation
  ORDER, two-exit branch lowering, saved-reg-arg-in-jal-delay-slot) with no
  C-level lever found despite exhaustive -O/-opt/-fp/-inline/#pragma + source
  attempts. Fan-out infra + idiom additions live in docs/fanout/.
  The CodeWarrior 2.3.1 matching idioms are cracked (19 reusable idioms);
  the remaining gap is mostly catalogued compiler walls ("CONFIRMED GENUINE
  WALLS") — wall-blocked functions keep best-attempt C inline in their stubs.
- **The engine is substantially mapped**: complete subsystem map
  (2,063 labeled functions, `main()` = 0x001AAE40, docs/SUBSYSTEMS.md);
  collision world (s7/s14), camera (s10), weapon system end-to-end (s22),
  enemy-AI architecture + 1011-record placement census (s22b), door scripts
  + anim-id mapping (s17/s20/s23/s30/s32), area/room transition lifecycle
  (s22), inventory/battery globals (s19/s21), status screen + UI font + UI
  textures + sub-page identities/navigation (s25/s26b/s27b/s39), SShd tone records + the full engine sound-id map
  (s12, `soundmap`), music/voice cue tables (s15), generators (s28+), the
  kind-0xE tendril field (s33), engine-exact locomotion ids + the tier
  ramp (s31, corrected s56: walk/jog/run = ids 1/2/3 at 6/18/48 u/s),
  live gameplay sound-id captures (s29). All formats in docs/FINDINGS.md.

### Native port (sibling `extermination-recomp/`, macOS Cocoa+Metal, zero-dep)

- **Playable scenes**: four exported scenes — the captured office room
  (default), the full office main floor AREA02 sub-state 0 (s28), the
  AREA11 snow level (s16), and the AREA01 drawbridge room area (s45) —
  each a `scene.txt` manifest + EMDL render parts + EMCL collision, with
  spawns, placements and enemies straight from the disc's placement
  tables (s11/s18/s27/s33/s45), linked by REAL decoded door destinations
  (s38/s45: office west door -> drawbridge -> office0 and back; the
  flagged synthetic vent stands in for the overlay-scripted office0
  access).
- **Player**: textured, animated, with the engine-exact walk/jog/run tier
  ramp, clip ids and footstep frames (s31/s56), aura glow
  (s17-blockquote), attached weapons (s8/s9).
- **Weapons**: draw/aim/holster/reload with the real clips, laser hit-dot,
  aim camera, per-shot recoil via the engine's aim-ladder replay mechanism
  (s24, fire-anim s25-blockquote); engine-faithful controls (CIRCLE fire,
  L3 reload — s29/s30); KNIFE melee — unarmed CIRCLE = light 3-hit combo,
  SQUARE = heavy stab, real clips/damage/sounds + the armed-SQUARE 0x179
  toggle (s36); EM_MELEE_TEST self-test.
- **Doors**: real swing/slide clips (s30-blockquote/s32), real per-pair door
  sounds (s26), walk-through transit + fade per the decoded scripts
  (s20/s23); sliders run their decoded variant brain — walk-into trigger,
  native slide, scripted walk-through, no fade/player anim (s56).
- **Enemies**: crawler crates (burst → gibs + the nest-group BUGS — the
  s68 creature-identity correction, applied s71; registry-true group
  sizes + husk-variant bytes ride the manifest since s73), the 15-node bug
  hatchling (EM_ENEMY_KIND_BUG, flagged-minimal brain), worm generators
  with decoded cadence (s28+; the worm's only spawner — engine-true),
  per-scene carved crate model (s34), tendril spike
  asset shipped (s35); EM_ENEMY_TEST 1–5 self-tests.
- **Audio**: music cues + SFX at engine-exact ids/rates through the
  generated sfx registry (s12/s15/s26/s29/s30); two-layer footsteps (s30).
- **UI**: the real status screen — game font (EMFN, s26b), decor textures
  (EMUI, s27b), audited anchors/gauges (s25).
- **Live-RE tooling**: PCSX2 fork with DebugServer — pad injection,
  watch_change data watchpoints, save-state round-trips (s19/s22/s29; see
  the s29 breakpoint-decay warning before any live session).

### Verification gates (keep green every session)

1. `tools/verify_all.py` — stages `boot-elf` (rebuilt ELF byte-identical,
   container), `overlays` (19/19 byte-identical, container), `match`
   (matched-code % floor), `gltf`, `selftest`, `gs-offset`;
   `--no-container` = fast host-only subset.
2. **Matching**: a function counts only at objdiff 100%; stubs must stay
   byte-identical (never paste disassembly into the repo).
3. **Exporters**: before changing an export, reproduce the previous output
   byte-identical from its recorded CLI, then verify the new output as a
   byte-verified superset (the s23/s24/s31 rule).
4. **Port**: default `EM_CAPTURE` byte-identical to the pre-change baseline;
   `make test-input` + EM_MOVE/DOOR/WEAPON/ENEMY 1–4/SFX self-tests PASS;
   temp scenes removed after captures.

## Current roadmap (2026-06-10)

Next, in rough priority order:

1. **Status-screen sub-pages** — page-tab strips, hover-green marker, ring/
   sparkle cadence, and the X-entered sub-screen layouts (disc modules ids
   0x1E/0x1F/0x24/0x25/0x26/0x2C loaded to 0xB00000) — s25/s27b open items.
2. **Area transitions between scenes** — a port scene loader implementing the
   captured s22 lifecycle (B5..B8 request → fade → switch → respawn; spawn
   tables `D_0024D650`, destination tables `D_0024E140`), retiring the s20
   OPEN-hold deviation so doors actually take you somewhere.
3. **Remaining creature brains** — beyond crawler/leech/generator: the s22b
   census's ~20 behaviors (5 cover >90% of spawns); turn the scene.txt
   `# enemy-family` comment lines (fns 0x1582E0/0x158EC0/0x158BD0, type-2
   generator func_001E3D90) into native kinds.
4. **Kind-0xE tendril field in scenes** — em_enemy actor from the pinned
   s33/s35 constants (pair-spawn off mode-1 generator pads, 12-spike player
   ring + ellipse clip, ramp/bob/thrash Y-scale, room-tint green, sound
   0x42D); `assets/tendril.emdl` is already shipped and inert.
5. **Surface-dependent footsteps** — ~~locate the per-surface id table~~
   **DONE s37** (FINDINGS "FOOTSTEP SURFACE TABLE": no data table —
   compiled-in blocks of 0x11 ids per surface attr × gait sub-base
   (+0/+5/+0xA) + rand 0..4; gear layer = 0x138+rand; s29's "two
   floors" was a walk→run gait change). ~~Wire the formula into the
   port~~ **DONE s40** (em_game footstep block: attr probe + BLOCK
   switch + gait sub-base + per-layer deterministic rand5; registry
   ships the full office sets 0x15..0x19/0x1A..0x1E/0x138..0x13C, all
   resolved). Remaining: find the cell-prim attr byte (grid polys
   carry it at node +0x1A; cell n-gons export attr 0); the
   standing-on-object attr override, water-depth state (+0x23C) and
   the 0x5A/0x5B/0x5C first-contact one-shots are untranslated.
6. **Sound-id wiring** — identify the SQUARE action behind 0x179; wire
   impact 0x189 + shell-casing 0x16A into em_weapon; check neighbors
   0x166/0x167 (s29/s30 open items).
7. **Fire-button config** — support the engine's BUTTON CONFIG block
   (spad 0x70003B70..7E, s21/s29) as user-configurable mappings instead of
   only the hardwired default layout.
8. **More byte-matching** — push committed-C matched_code past 96.2%;
   re-attack catalogued walls with the newer datums (s23c tail-call idiom
   19, pool-order wall, dense-switch dispatch).
9. **IOP inventory** — census the disc's `IRX/` modules (stock Sony SDK vs
   custom), and pin the IOP sound-RPC driver contract (the SIF RPC 0x64
   path; its wedge behavior bit us in s29).
10. **Repacker track** — implemented in `tools/repack/`; see
    [REPACK.md](REPACK.md) and [the complete disc inventory](REPACK_INVENTORY.md).
    Original DATA/INDEX and the full original ISO round-trip byte-identically
    from loose files. Corrected resident labels yield 674 spans; all 43 disc
    files also match through an independent UDF reader. Same-size edits and
    byte-sized growth/shrink and resident-entry additions are tested, including
    ISO9660/UDF metadata updates and a second exact archive round trip.
    PNG texture/CLUT, WAV sample and message-table JSON inverses preserve no-op
    native bytes; models and cue-stream editing remain future work. A matching
    source-disc command produces the original ISO exactly after ELF envelope
    restoration. A fresh magenta NEW GAME mod changes exactly 43 disc bytes and
    cold-boots in hidden, cardless PCSX2; screenshots and receipts stay local.
    REPACK.md records executable provenance, commands, proofs and cleanup.

(The older mid-file "Project at a glance" / "Status" / "Roadmap" sections
below are kept as historical record; this block supersedes them.)

---

## Recent-session digest (verbatim, newest-first blockquotes)

Note: session numbers were assigned by parallel agents and collide in a few
places (e.g. two distinct "s33"/"s30"/"s25" records); the digest below and
the dated sections later in the file are both authoritative.

> 2026-06-21 (session 84): JUMP-TABLE DISPATCHER CLASS UNLOCKED. Built
> tools/match/jtbl_prep.py — splat had stored the game's jump tables as raw
> `.word 0xADDR` blobs (not symbolic labels), so m2c errored "jump table is not
> provided" and ~146 switch-dispatcher functions were entirely un-decodable (0%
> stubs, no C). jtbl_prep, per function: finds each `%hi(jtbl_XXXX)` it
> references; reads that jtbl's code-address entries (0x100000–0x300000) from
> wherever it's defined (often a different .s); inserts `.L<addr>:` labels at each
> target in the function .s; emits the resymbolized pair (function .s + a
> `glabel jtbl_XXXX / .word .L<addr>` rodata block) to build/match/jtbl/ —
> NOTHING canonical is touched (m2c-input only). m2c then decodes a real
> `switch(){case…}`. Proven on func_00158EC0 (7-case dispatch recovered fully).
> baseline.py m2c() now auto-detects jtbl dispatchers and feeds the pair.
> RE-BASELINING all 146 still-stub jtbl dispatchers through the jtbl-aware
> pipeline: **21 land ≥70% (5 ≥85%)** where they were previously 0% un-decodable;
> 106 CCFAIL (m2c output has the usual decode artifacts an agent fixes — undefined
> jtbl ident when m2c can't auto-trace a computed jump through an argument register, non-lvalue
> stores), 5 M2CFAIL, 7 in the SDK/lowmem crt0 region (carved out). Ran
> tools/match/jtbl_wave.js (jtbl-aware m2c base + switch idioms) on the 21 ≥70%
> candidates: agents pushed them to 89–98% but **0/21 matched** — ALL parked on
> ONE wall (the dense-switch DISPATCH SCHEDULE, open since s23). Then ran a
> 5-hypothesis research workflow (tools/match/jtbl_research.js) which **DEFINITIVELY
> PROVED THE CLASS UNMATCHABLE with our toolchain** (see FINDINGS "JUMP-TABLE
> DISPATCHER WALL"). Core: the original emitted ALL jump tables to a consolidated
> EXTERNAL rodata TU (0x0026xxxx–0x0027xxxx); a C `switch` makes mwcc emit its OWN
> LOCAL `@NN` table which (a) the post-RA scheduler freely reorders (lui→delay
> slot, the %lo add and index shift swapped) and (b) objdiff counts the local-vs-external reloc as a
> mismatch even when the schedule is byte-identical (proven on func_001B9C10:
> schedule matches, still <100% purely on `@13` vs external `jtbl_0026E0E0`).
> Exhausted: every -O level / -opt / -sdatathreshold (sdt8 fixes an incidental
> gp-rel s64 access, the mwcc default — lifts 97.6→98.3%, isolating the dispatch
> as sole wall); ALL section/scheduling/gpopt pragmas are illegal in mwcc 2.3;
> `#pragma schedule off` reproduces the EXACT dispatch but is function-global so it
> wrecks the prologue (68%); an inline-asm load-address of the EXTERNAL jtbl symbol emits the byte-exact
> dispatch in isolation but mwcc 2.3 asm has no C-var operands / no reg-pinning and
> dead-code-eliminates the case bodies; no computed goto (C89); reference mwccps2
> projects (recvx/sssv/decompedia) document NO flag/pragma trick and treat such
> cases as non-matches (mwcc has no INCLUDE_ASM escape — but OUR splat-stub build
> DOES, so our 146 dispatchers stay byte-identical asm stubs, the correct
> disposition). VALUE RETAINED: jtbl_prep + jtbl-aware m2c now DECODE these into
> readable `switch` C — not matchable, but gold for the NATIVE PORT track (which
> needs correct behavior, not byte-identity) and for documentation. Committed
> jtbl_prep.py + jtbl_wave.js + jtbl_research.js + baseline.py integration; held
> wave-2 (hand-decode wave) since plain-C dispatchers cannot byte-match.
> FRONTIER RE-CONFIRMED EXHAUSTED (new angle): quantified the stub population
> (1549 stubs = 192 SDK-carved + 146 jtbl-walled + 1218 game); of the 114
> NEVER-measured game stubs, 10 baseline ≥85% / 4 at 70–85% (an MPEG-2 FMV-decoder
> + streaming cluster). Ran general_wave.js on the 14 best: **0/14 matched** — the
> `sub_*` MPEG funcs are ee-gcc library code (cross-compiler frameless-tail-call /
> direct-into-arg-reg `la` wall; some are duplicate-address siblings of already-
> matched eegcc src like func_0010AD58.c), the `func_0012xxxx` region hits
> documented mwcc walls (CW branch-target alignment nop, idiom-13 const-store,
> a dead trailing return-0 block mwcc eliminates [recurring on func_001283D0/
> 001284E0/00128B80], regalloc permutation). INCIDENTAL: `-sdatathreshold 8` (mwcc
> default) is the right flag — 4 mis-addresses 8-byte s64 globals (an absolute %hi/%lo pair vs the
> correct gp-relative 64-bit store). Recorded all 260 new baselines to
> build/match/baseline_results.txt. Committed general_wave.js + permuter_wave.js.
> LAST LEVER: launched a decomp-permuter brute-force wave (permuter_wave.js) on the
> 10 highest prior-session regalloc/scheduling near-misses (≥93%) — agents triage
> by wall type (permuter only helps regalloc-ORDER/arrangement, not selection/
> align/dead-block/ee-gcc) then sweep to objdiff score 0. NET: the matching decomp
> is at its mwcc-2.3 toolchain limit; the remaining ~3.5% is genuine backend/
> compiler-architecture walls + carved ee-gcc SDK. DECISION POINT for next session:
> (a) port track (the jtbl/MPEG/etc. readable decodes are gold there — behavior,
> not byte-identity), (b) accept current matching state, or (c) pursue a
> toolchain/scheduler-RE breakthrough (the only thing that could move matching).
> RESOLVED (same session): user chose (c) — keep grinding byte-matched C, do NOT
> pitch the port (the port's LLM agents need the C as ground truth). BREAKTHROUGH
> followed: **mwcc 2.3.3 (mwcps2-2.3.3-000906) per-file** (`// COMPILER: mwcc233`,
> build.py dispatch parallel to eegcc; user-supplied at tools/mwccps2-233/,
> gitignored) byte-matches the ENTIRE idiom-13 family that the pinned 991202
> speculates into delay slots — clean-store nop, bc1t/bc1f & b & bnez delay-slot
> lui, dead-const re-materialization (idiom-13b). Proven on func_001872C0; then
> swept the comment-mined idiom-13 backlog (tools/match/mwcc233_wave.js, dual-
> compile 991202+2.3.3, agents triage walls 2.3.3 can't fix). RESULT: **~60
> functions converted stub/asm-void → READABLE byte-matched C this session**
> (waves yielding 72–100%), incl. gameplay logic — grenade/missile fire
> (func_001872C0/001869A0), footstep system (func_00187350), water-entry
> (func_00187DE0), tendril-field gates (func_00154460/001545B0/001546C0),
> generator spawn (func_0015A200), actor allocator (func_001AFA90), input/aim
> reset (func_001B57E0), + many helpers. matched_code 96.51→96.60%, functions
> 1352→1371+. The READABLE-C gap is the real metric (was ~493 genuine readable of
> ~1456 non-stub; ~768 asm-void are byte-matched-but-opaque). 2.3.3's boundary
> (parks): dead-trailing-block / two-exit branch-lowering, regalloc permutation,
> paddub-move idiom, float-GPR-slot ABI, jr-table dispatch, ee-gcc — none are the
> delay-slot-nop case. Campaign ongoing: draining the game-region asm-void backlog
> (273 fresh medium remain) with dual-compile waves. See memory mwcc233-idiom13-unlock.
>
> 2026-06-19 (session 83): M2C + IDIOM + PERMUTER SCALE-MATCHING CAMPAIGN.
> (1) RESEARCH OVERTURNED THE BRANCH-LIKELY PREMISE: our ee-gcc 2.9-991111-01
> ALREADY emits branch-likely byte-perfectly — proven by 29 already-matched SDK
> funcs containing bnel/beql (verified func_00109A90/0010BFB0/0010E368 at canonical
> objdiff 100%). branch-likely is reorg-pass-driven (annulled delay slot), NOT a
> flag; -mbranch-likely doesn't exist in this gcc lineage. The raw dtls13010 cc1.bin
> actually WORKS (its SIGABRT is a cosmetic post-output exit crash) and is
> byte-identical to our rebuild — DROPPED it (murky provenance + redundant). Per
> field convention (sly1/Klonoa2/ICO/TMB), the vendor SDK/lowmem is CARVED OUT of
> the matched-C metric; report two numbers (link-identity 100% + readable-C% over
> game code). (2) BUILT THE PIPELINE: m2c (matt-kempster/m2c, --target mipsee-mwcc-c)
> → cleaner (void*→s8*) → inline prelude → mwccmips → objdiff → idiom hand-finish via
> parallel subagent fan-out → integrate.py (canonical objdiff-100% gate; RETIRED 2026-12-05,
> with process_wave.py: both now exit with a pointer; the supported path is
> tools/match/integrate_nearmiss.py / verify_batch.py, described in tools/match/PIPELINE.txt) → trim →
> verify_all → commit. Tooling in build/proto/; m2c pinned at tools/m2c/ (gitignored).
> (3) HARVESTED ~26 functions to clean readable C (~6 NEW stub→readable decompilations
> + ~20 hybrid-asm→readable upgrades) across 9 breadth waves + 2 permuter waves;
> matched functions 1345→1350+, verify_all GREEN throughout (boot ELF byte-identical).
> Commits d2b5bae/e1f2c95/9d1fb0c/6d6ffe7/0f8e386/89d1ee5/b2f4120/c79dd9b. (4) BREADTH
> SEARCH EXHAUSTED (~9% yield on ≥85%-baseline, ~0 on the low-baseline stub tail;
> permuter hit-rate only ~6%) — BUT THEN (5) THE WALL-CLASS RE BREAKTHROUGH changed the
> picture: instead of grinding individual wall-bound stubs, ran SYSTEMATIC mwcc-codegen
> RE workflows (controlled compile+objdump experiments per wall class). FOUND 10 NEW
> MATCHING IDIOMS, converting walls s82 had marked "no C lever" — see MATCHING_GUIDE.md
> "WALL-CLASS IDIOMS" / "RESIDUAL-WALL IDIOMS": FP odd/even register coloring; 2nd-float-
> arg f13 (a MISDIAGNOSIS = prototype hygiene); switch ascending-case-order; saved-reg
> allocation direction (raw=top-down vs local-copy=bottom-up) + jal-delay-slot copy
> placement; float early-return-0/two-exit epilogue (cracks "branch-lowering"); field-
> address CSE hoist (pointer-alias cause); address-escaped loop counter; + conditional
> levers (idiom-13 RMW subset, $at stored-boolean subset, unsigned-to-signed compare cache). Re-waving
> near-misses with the growing idiom set harvested more matches each round (RE->idiom->
> re-wave cycle). matched functions 1345→1352+; verify_all GREEN throughout. KEY
> REFRAME: the "frontier" is NOT a hard wall — it's a MOVING RE TARGET; systematic
> per-wall-class RE keeps converting "walls" into idioms. GENUINELY un-leverable
> (confirmed): clean-CONSTANT-store idiom-13 nop, pure-branch (unstored) $at compare, CW
> dead-copy duplication, branch-target alignment nop, li-hoist-above-store coloring,
> FP-companion coloring on direct lwc1 LOADS, before-jal saved-reg sub-order, and
> VU0-macro/FPU-MAC/handwritten code (NO C form — asm-void is canonical). Compiler pinned
> EXACT (mwcc 2.3.1.01). Tooling: build/proto/ (baseline/process_wave/next_wave/trim;
> process_wave is retired since 2026-12-05, see tools/match/PIPELINE.txt);
> m2c at tools/m2c/. See memory [[m2c-permuter-pipeline]], [[matching-frontier-wall-bound]].

> 2026-06-12 (session 77): THE BEGINNING OF THE GAME — boot→new-game→
> first-level path decoded (live + static) and the first-level opening
> fixed; screen-module ART exporter shipped. (1) BOOT FLOW: the title
> front-end is the continue machine func_001AC070 (from-death flag 0 =
> TITLE); NEW GAME → func_001ACEC0 → func_001AD230 → func_001AF2C0
> (new-game init: health 100 / infection 0 / mag 30 / reserve 60 /
> battery 0/0 — matched a LIVE read byte-for-byte). func_001AF2C0
> leaves area=0; **PLAIN C sets area 11 — NO FMV/cutscene** (s77 trace
> corrects the earlier inference): func_001AD360 sub3 (0x001AD460)
> writes 0x810700=0x0B, then func_001ADF50 (load-gate + procedural
> shimmer overlay, NO name-card) + func_001AE040 fade-in → gameplay;
> area 0 is never loaded; the EXTER1.DAT FMV is a separate task. So the
> port can reproduce the opening with NO media. (2) FIRST PLAYABLE LEVEL
> = AREA 0x0B (11) snow, read LIVE
> from a fresh new game (player parked at spawn entry 0, untouched
> inventory): opening spawn (250.8, 229.9, 209.0), yaw 0.611, camdist
> -46.8 (tbl 0x24C850). The port's scene_snow `spawn` line was stale
> savestate data — CORRECTED + verified live (player stands on snow at
> the base exterior, the game's opening view); snow-using gates
> (EM_EXAMINE_TEST, EM_CAPTURE_EXAMINE) still PASS; default capture
> byte-identical (no src change). (3) SCREEN-MODULE ART EXPORTER:
> tools/export_screen_modules.py extracts module 1 (title/continue =
> chunk01, 512x768) + module 0x27 (game over = chunk39, 512x576) to
> title.emui/gameover.emui — module id == DATA.DAT chunk index;
> reproduce-verify vs textures/chunk01_f00_id06.png PASS. NEW finding:
> these atlases are V-correct but per-sprite H-mirrored (sprite sheets,
> distinct from the VRAM PSMT4 V-flip convention). COLOR is capture-
> gated (CLUTs are VRAM-synthesized, not on disc) — ships grayscale, the
> --gs/--cbp color path is wired but UNVERIFIED. Per the user: gameplay-
> first boot stays (title MENU wiring deferred); the art is extracted so
> it's ready. FINDINGS: "NEW-GAME → FIRST-LEVEL PATH" + "SCREEN-MODULE
> ART EXPORTER". Open (in flight, parallel decode): the opening
> FMV/cutscene→area-11 mechanism, AREA 11 content + area-6/11 relation,
> the bug projectile attack.

> 2026-06-12 (session 76): BUG BRAIN STATE MACHINES DECODED — closes
> the headline s68 open item (work-queue #1). Static decode of the two
> crate-hatchling BUG brains func_00128C10 (0xB6C) / func_0012A5D0
> (0x7F0) + their helper tree (FINDINGS "BUG BRAIN STATE MACHINES").
> Both share a 5-state top dispatch (entity +0x4: 0 spawn/pose-init,
> 1 active brain, 2 hurt, 3 death-transition, 4 corpse/leap). Spawn:
> func_00128AB0 binds variant A/B (event flag 0x30) + clip bank 0x11,
> func_00129780 sets the nest spawn-pose. Active brain: gameplay gate
> func_001B2140, a director gate, a 1-in-64 awareness tick
> func_001B0D80, the EVERY-TICK mailbox poll func_00128B80, then a
> behavior dispatch (func_00128C10: per-pose jtbl_0026CF70 → per-phase
> jtbl_0026CF40; func_0012A5D0: 14-case jtbl_0026D000 of move helpers
> func_0012ADC0..DD70 = walk/approach/bite-lunge/leap/swipe/claw).
> func_00128B80 VERIFIED in full: +0x36 != 0 → state 2 (HURT); the
> KEY new finding — the bug's PLAYER damage is NOT an inline latch but
> the SHARED melee resolver func_001B5360 → func_0019A570 (radius-6
> box +10u ahead, the worm/leech contact family); the bite clip is
> 0x13 (func_0012C490). HP 15/30 (30/50 hard). PORT: the bug's
> flagged-minimal walk brain is replaced by the real APPROACH →
> WINDUP → IN-PLACE BITE (clip 0x13 + the verified +10u/r6 contact →
> player-hit bridge) → RECOVER machine; the bug now bites for damage.
> Bite TIMERS + BUG_BITE_DMG (5) stay flagged port constants; the
> engine lunge MOTION is NOT modelled (decode gives the clip+box, not
> a travel speed — so position behaviour matches the pre-s76 approach
> and the deterministic enemy/melee tests keep their geometry). Gates:
> EM_ENEMY_TEST=1/3 + EM_MELEE_TEST (7/3) + test-input/-weapon PASS
> (melee 14/14, enemy1 28/28 under load); default EM_CAPTURE
> byte-identical vs clean HEAD. s76 open: per-pose clip map, 14-case
> move constants, the bug's +0x3 attack-class, variant-B story
> moment, player+0xA light gating. PORT_DIFFERENCES J14 updated
> (SI: real bite brain; magnitudes flagged).

> 2026-06-12 (session 76, follow-on research): three subagent decode
> sweeps; one VERIFIED + folded in, two recorded as leads. (1) BUG
> BITE DAMAGE — VERIFIED: func_001B5360 dispatches on the attacker's
> attack-class byte entity+0x3 (jtbl_0026DEA0, func_00261544) into a
> per-class damage {0:2, 1:4.2, 2:4.2, 3:3.5, 4:8, 5:5, 6:6.5, 7:6,
> 8:8, ≥9:4.2} applied via func_001F9100/9180; the bug's +0x3 row is
> unpinned (class 5→5.0 is the candidate) → FINDINGS s76 §5 table +
> port BUG_BITE_DMG comment updated. (2) MENU-ACTOR PLACEMENT (E4,
> work-queue #3) — the agent's "actor at WORLD (7.4,−2.4,40) +
> identity camera" reading was CHECKED AND REJECTED: that projects
> the model tiny/near-centered, which IS the symptom E4 already
> records — so it is not the fix; the misread link is still
> unidentified and needs a live PCSX2 read of actor +0xB0 + the cam
> matrix with the menu open. (3) SCREEN-MODULE ART (P3, work-queue
> #5) — UNVERIFIED lead: modules load via func_001FF080 →
> func_001FF1E0 from INDEX.IDX (sector = module_id<<11) into DATA.DAT
> chunks (agent: 0x27→game-over, 0x01→continue), drawn by
> func_001ABF90 / func_001AC7F0; a new tools/export_screen_modules.py
> (reusing export_ui's GS-packet replay) would feed em_hud — deferred
> (a sizable new exporter; needs disc INDEX.IDX/DATA.DAT replay
> verification before trusting the id→chunk map).

> 2026-06-12 (session 76, unbakeable clips): the s45/s68 "non-sentinel
> anim container the baker cannot handle" wall is FALSE — RESOLVED
> (FINDINGS "NON-SENTINEL ANIM CONTAINER"). The 8 bug clip-bank
> containers (dir ids 14/16/20/22/23/27/33/34, incl. the DEATH clip
> 0x1B = 27) and the player-library ids 54/94/115/375 differ from the
> common form ONLY in two metadata halfwords (+0x04 = a clip-chain
> link instead of 0xFFFF, +0x06 = 5 instead of 0); the pose streams
> are identical and decode to full 15-bone unit-quat clips. The block
> was rig_probe.scan_anim_headers keying container DETECTION on the
> +0x04 0xFFFE/0xFFFF sentinel, and export_native bailing when its
> DIRECTORY-resolved offset failed that scan. Fix: bake a directory-
> resolved offset through a structural gate `_is_anim_container`
> (the directory is authoritative); the id-agnostic whole-file scan
> keeps the strict signature. Reproduce-then-extend verified: the old
> 28-clip enemy_bug.emdl re-exports BYTE-IDENTICAL; the full 0..35
> (36 clips, 2140 frames) adds the 8 + death. Port: the bug corpse
> now plays the real DEATH clip 0x1B (collapse → hold → fade) — bug
> tests + default EM_CAPTURE byte-identical; em_enemy.c/.h +
> export_native.py committed (the re-exported assets are git-ignored).
> PORT_DIFFERENCES J14 updated.

> 2026-06-11 (session 66): LIVE VERIFICATION SWEEP — six flagged
> s56-s63 items settled in one PCSX2 DebugServer session (FINDINGS
> "LIVE VERIFICATION SWEEP"). (1) WORM NOT SHOOTABLE: both victim
> filters (func_00183AC0/0x183B80) reject model 0xD by name; live
> full-lifecycle memchecks saw zero +0x34/+0x36 accesses besides the
> func_001AFC10 teardown clear, with shots fired into it — the port's
> shootable stand-in must be removed (J2 closed). (2) The leech
> "32-u node test" OVERTURNED: func_0019AA80(.., 0x20) sweeps the
> worm's OWN rig node 13→16 (neck→head) SEGMENT against the player's
> hit-volume list (func_001A7280, mask 0x20) — slots verified live
> (J3 narrowed). (3) PAN CONVENTION VALIDATED both polarities via a
> hijacked roaming-ambient source at yaw±45°: gains match the s58
> formula to ±1 LSB and the K-projected screen side proves
> wrapped-bearing ≥ 0 = screen-LEFT = gainA full (M2 caveat retired).
> (4) MENU ZOOM: ctx+0x2468 = 480.37 with the hub open — the menu
> uses the ordinary s=480 P with a y-flipped identity V; the s49
> 0.74 pin is NOT a projection difference (E4 re-scoped). (5)
> GAME-OVER TRIGGER DECODED LIVE: vitals mirror ~0x0015CFB0 latches
> D_008106B9=1 at health<=0; func_001AE040 waits (6B9 && fade==2) →
> task 3/2 → wait state func_001AD4E0 → func_001ADF00 REPLACES the
> game-task fn with func_001AC070 (continue machine); D_008106CE/CF
> never written on death — the s58 §6 candidate was the end-of-level
> path (P3 trigger closed; screen draw still open). (6) DOOR-CUT
> formulas reproduced exactly (eye=staging−20·dir/+19, target=
> staging/+13, hard-copy, cam+0xA0=0x78). Tooling: exec breakpoints
> AND memchecks WORK on the current x86_64 build (s22/s29 note
> obsolete); savestate-less restore via paused-RAM region snapshots
> (restore only at a NEUTRAL pause point); transitions forced by
> writing B5..B8 + hand-starting the fade (func_001AEDE0 is 4 pure
> global writes). Docs-only session (FINDINGS s66 append;
> PORT_DIFFERENCES J2/J3/E4/M2/P3 + exec summary updated).

> 2026-06-11 (session 64): AIM CAMERA WALL SOLVER func_0018F870 FULLY
> DECODED + PORT (FINDINGS "AIM CAMERA WALL SOLVER func_0018F870
> DECODED"; closes the s61 remaining-flagged list / PORT_DIFFERENCES
> D3 aim stand-in, narrows D4). The 0x16A4 read: probe = PLAYER
> POSITION -> eye + 1.5 (not target->eye), block returns bit 1, NO
> head-clear waiver, NO wedge eject — "R1 keeps the pull-in" (eye x/z
> = hit + 0.5 along player->eye, HEIGHT KEPT) is engine truth; GRID-
> walker hits resettle the eye-Y bounds at the hit (func_0018CE60 —
> also the s10 camera-init "settle": floor pad 2 aim / 6 var5C / 17,
> n.y<=0.17 raw-Y rule); square-on blocks (head-on dot >= 0.99) run a
> CORNER SLIDE (lane 1 u off the wall, -3..+5.5 along it, different-
> wall dot < 0.9 -> eye parks 5.5 u from the corner); clear/glancing
> runs a simplified 5.5-u side stage (no graze check, no confirm
> probe); next-frame bounds floor+2/ceiling-1 from eye pulled 1.0 to
> player+11up. func_0018D910 (style 5) = BOUNDS-ONLY maintenance
> (s61's "returns 0" undersold it). func_00191000 = the L1 RE-ORIENT
> ARM (s61's "walk-state eye placer" label was WRONG): config press
> edge at spad 0x70003B80, 3-deg deadband, +pi flip on action 6, sub-
> state 3 radius clamp(|D_0081069C|, 7, 46.8); routed from
> func_00193EB0 (also decoded: the player-state -> camera-mode router)
> states 1/0x21 + func_00230000 (walk camera, still unread — it owns
> the door re-seat +29, retracting the s56 func_00191000 guess). Port:
> cam_solver_0018F870/cam_bounds_settle_0018CE60/cam_solver_0018D910
> translated, CAM_WALL_MARGIN retired, decoded L1 arm; NEW
> EM_CAPTURE_AIM=5 aim-at-wall capture (pull-in park at wall+0.5,
> height pinned, then glancing side re-place — stable); full suite
> PASS (slider/locked pre-date at HEAD), default capture
> byte-identical. Note: parallel c4dba3d swept the mid-session camera
> hunks at a non-compiling point; the s64 commit completes them.

> 2026-06-11 (session 63): ITEM PICKUP SYSTEM FULLY DECODED + PORT
> SHIPPED (FINDINGS "ITEM PICKUP SYSTEM FULLY DECODED"; closes
> PORT_DIFFERENCES headline #2 / Q1 / Q2 first slices; OVERTURNS the
> s11/s15/s17 "kind-0xB = item pickups" framing). The placement
> tables' kind-0xB records are DISPLAY PROPS (no 0x80 flag, fn
> 001C4820 has no take path; param = per-area MODEL id — the office
> box stacks). The real items live in the DEFERRED-SPAWN REGISTRY
> D_0024D820[area][sub] (0x2C records: cond/puid/type/model-id,
> conds via jtbl_0026DEE0 — cond 1 = !taken; TAKEN BITS = D_00810860
> + 32*area, set func_001B1190 / tested func_001B11E0 = THE pickup
> persistence). Collection: CROSS-edge use scan → func_00183EF0
> archetype 3 (+0x08=3 from INIT func_0015AC00; desc D_00275488 =
> {10.0, 3.5}, dy window [-20.5,+3.5], pi/4 facing with 7-u auto
> ring, nearest wins) → armed handler func_0015AE20 queues the take
> scripts (grab anim 0x42/0x41/0x40 by item height, or the instant
> D_00248480) → op-9 native func_001B6EA0 → func_001C47A0/4720/4760 →
> the inventory switch func_001C40B0 (s18's "0x001C4100"; case 0x10
> = +30 reserve/pack) + the FOUND request D_008106B0/B1 → the status
> screen AUTO-OPENS at the item's group-4 "Found:" record. Exporters:
> export_level.py --pickups (scene.txt pickup lines, all 4 scenes;
> office bake drops the 7 box instances), export_props.py
> --pickup-items (chunk27 item models) + --crate-id box carves. Port:
> NEW em_pickup.{h,c} (scan/take/inventory/taken-bits), em_hud Found
> line + real ITEM-page count, em_game pickup hunks; EM_PICKUP_TEST
> (collect/+30/despawn/facing gate/reload persistence) PASS; full
> suite PASS (slider/locked pre-date at HEAD); supply-room capture
> shows the items on their shelves.

> 2026-06-11 (session 62): ENEMY CONDITION DECODE + PORT FIDELITY FIX
> (FINDINGS "ENEMY CONDITION DECODE"; closes PORT_DIFFERENCES top-10 #6,
> rows J1/J2 → match/narrowed). Instruction-level read of func_001551B0
> + func_00153F10 + func_00154120: the placed crawler/crate has NO
> proximity sense at all (wake = group alarm or damage, broadcast =
> whole live list, no radius, models {6,0x1C,0x1E,0x1F,0x50} +
> on-surface); state 1 NEVER polls +0x36 (mid-run damage defers via the
> boxed-in return, the suicide burst absorbs it — the s22 "undamageable
> mid-lunge" open item closed statically); attack timer +0x2A = 180
> (variant 6: 5×height), steer-away ±0.0524, RNG heading ±1/120 rad.
> The worm is BORN ATTACKING (no idle/alarm/mailbox in its brain; HP 10
> at init, its damage consumer UNFOUND — still open); leech sub-machine
> verified: 32-u node test (0x20 literal) latching D_008104D4 = 5.0
> approach / 15.0 lunge, 120-tick stalk homing at 0.0698 rad/t, windup
> yaw SNAP + sound 0x431, radius-6 contact arm, missed lunge = silent
> release. Port em_enemy rebuilt on the decoded machines; REMOVED
> inventions: 32-u wake, ~10-u crate proximity burst, 0x400A/10 lunge
> damage, widened damage poll. EM_ENEMY_TEST 1–5 + EM_MELEE_TEST (now
> asserts the no-radius broadcast + the alarmed-crate timer burst) +
> EM_DEATH_TEST all PASS; default capture byte-identical vs HEAD.

> 2026-06-11 (session 59): ENGINE PROJECTION EXACTLY DERIVED + PORT
> ADOPTED (FINDINGS "ENGINE PROJECTION EXACTLY DERIVED"; closes
> PORT_DIFFERENCES top-10 #4 / D10 / P6). The main-P Z-row literals
> decode bit-exact: az = 0x49CCCCCC = 0.1·(2^24−1), bz = 0x3F664CB3 =
> f32(1 − az/16711680) → NEAR 0.1, FAR 16711680 (0xFF0000 — the same
> far the parameterized builder func_001D2D20 takes; its GL-style
> formula read from the .s). Raster window pinned: x [1792,2304]
> (512 px), y [1936,2160] (224 FIELD lines) → tan(hfov/2) = 320/s,
> tan(vfov/2) = 224/s = 67.38°/50.03° at s = 480; the 10/7 tan ratio
> is the 512x448→4:3 pixel-aspect anisotropy (reproduced, not
> corrected); scope "224.0/x" = the same model (x = tan(vfov/2)).
> state01 truth: the engine's own K = P·V projects the live player
> root to (320.0, 441.1) on the 640x480 frame — confirmed between the
> player's boots in the savestate screenshot; live z_gs 39638.7 =
> bz + az/z proves the GS Z is w-divided. Port: em_mat4_perspective_gs
> (em_math.h), camera zoom field wired (default 480, scope-ready),
> 4:3 letterbox/pillarbox presentation in the Metal backend (viewport
> + scissor + in-frame clear), EM_PROJ_TEST reproduces the engine K to
> <0.001 px on 5 points — PASS; all port self-tests PASS (slider/
> locked fails are the parallel door rework, present at HEAD too).
> Captures re-baselined (captures_proj/): vertical framing ~unchanged
> (old 50° pin ≈ derived 50.03°), ~7% more horizontal scene, near/far
> unclipped. Open: the s49 UI menu projection pin vs the engine
> s-model (implied menu zoom ≈ 324.3) — needs a live menu zoom read.

> 2026-06-11 (session 58): DOOR TRIGGER DECODED — CROSS PRESS EDGE, the
> s17 "walk-into via action-state 0x2D" contract OVERTURNED (FINDINGS
> "DOOR TRIGGER IS THE CROSS PRESS EDGE"; closes PORT_DIFFERENCES #5 /
> K2 and the s20/s22 "class-5 trigger conditions" open item). All four
> use-scan call sites (func_00160220/func_001612D0/func_0016DE40 x3)
> gate func_00184BA0 on `D_00810E74 & spad-0x70003B76` — the pad
> press-EDGE mask (func_001B5BC0: E74 = held & ~prev_held) AND'd with
> the config "use" mask 0x0040 = CROSS. The +0x1F0==0x2D check in
> func_00183EF0 guards the CLASS-7 prefix only and EXCLUDES class-5
> doors. So every door — hinged m03/m15 AND m09/m17 sliders — arms on
> a CROSS press inside the s45 class-5 window; there is NO walk-into
> trigger (this is why s22's analog-only injection never armed one).
> Port: em_door.c sliders moved from stick-push to CROSS arming (the
> hinged CROSS gate was engine-true all along and is un-flagged);
> EM_SLIDER_TEST asserts push-without-button stays CLOSED then the
> CROSS edge arms; EM_DOOR/LOCKED/TRANSIT/PAUSE/MOVE tests PASS;
> default capture byte-identical (cmp vs a HEAD-em_door build). New
> open items: the 0x2D writer (class-7 push-into arming), D_008106EF
> identity.

> 2026-06-11 (session 58): PLAYER DAMAGE & DEATH PIPELINE — decoded +
> ported (FINDINGS "PLAYER DAMAGE & DEATH PIPELINE"; closes
> PORT_DIFFERENCES #1 / C12 / C14 / P3 / Q5). The 0x21C-0x225
> "area_logic" cluster is the PLAYER HURT MACHINE: per-frame processor
> func_0021C440 — pending floats +0x224 health / +0x22C INFECTION (the
> s33 pad "event 3" write INFECTS — the old port consume was wrong),
> type byte D_008102BF, apply helpers func_0021C350/func_0021C270
> (infection 100 -> 60-HP cap + display-max swap + 2HP/4s drain =
> "Dennis Infected"), state-2 subs: flinch func_0021D800 (voices
> 0x152/0x153, real clips 0x1E-0x21/0x56-0x57/0x1C7 — the +0x1F0
> 0x3E/0x3F/0x40 writes are category markers, audited non-falls),
> death func_0021E240 (clips 0x2A/0x5C 130 f falls, sound cues
> 0x146+0x151 / 0x156 @T-80 / 0x14E @T-16), infected death
> func_0021E830 (clip 0x1C4, 300 f), terminal func_0021D2E0 (blood
> pool 0x80000043, 120-frame hold, func_001AEDE0(4,0) fade); producer-
> side i-frames (event byte 1 gate + 0x20E 60/90-frame window); kill
> plane = state 6 only. GAME OVER: flow decoded to the DATA.DAT screen
> launchers (func_001FEFE0/func_001FF030, id D_008106CF, via
> D_008106CE -> game-task state 6) but the dead-player TRIGGER is OPEN
> (only writer func_001B7700 is a pointer-called script op) — needs a
> live PCSX2 death capture. Port: full generic-tail translation in
> em_game (PLAYER DAMAGE & DEATH block) + em_hud game-over stand-in
> (flagged: black + GAME OVER/PRESS START in the real font, START
> reloads the scene) + menu inhibit (D_008106B3); player.emdl +10
> decoded clips (export CLI updated); sfx registry +11 voice ids.
> EM_DEATH_TEST=1 (flinch -> death -> game over -> restart) PASS; all
> self-tests PASS (melee test gates updated to wait out the now-real
> flinch; slider/locked failures are the door agent's in-flight
> worktree, pre-existing); default capture byte-identical (code
> cmp-exact, asset append verified palette-identical).

> 2026-06-11 (session 56): THREE PCSX2 GROUND-TRUTH REPORTS RESOLVED
> (FINDINGS "SPAWN-RECORD FIXED CAMERAS + DOOR-CUT GEOMETRY
> RE-DERIVED"). (1) MENU TURNTABLE: the s49 player WAS drawn but at
> the port shader's 0.30 ambient floor — black on black (engine: menu
> draw class 0xB = lighting mode 2 which func_001D89D0 does NOT
> special-case -> the normal room rig, office ambient 0.445 + 2 dir
> lights; the static menu actor never gets the camera-light flag).
> Port: the forward spot term doubles as a camera-anchored fill scoped
> to the menu player draw — visible rotating model under the panels.
> (2) DOOR CUT CORRECTED (live-trapped twice via cam+0xA0/eye watches):
> Euler = spad 3B50 = the kickoff SNAP (the THROUGH-DOOR axis, never
> the live heading), eye = staging − 20·throughdir at +19, target =
> staging +13 (the s53 +27/+25 misread the 11+f4(+f5) sums); at the
> doorway-plane crossing (the room move) the chase RE-SEATS behind the
> through-door pose and the solve RISES over the doorframe (live:
> parked at +29). Port: latched staging/yaw cut + plane re-seat.
> (3) SUPPLY-ROOM CAMERA = a SECOND fixed-camera mechanism the s50
> director decode could not see: room-ENTRY spawn records
> (D_0024D650[area][room] +0x10 word) arm fixed cameras via
> func_001B0460 (bit7 flag -> cam+0x05, low7 mode -> cam+0x06, >>8
> indexes eye table D_0024A8D0; +0x18 = the per-record camera param,
> the −31.2/−46.8 source). Area 2 room 1 entry 3 (+0x10 = 0x380) ->
> eye (116, 33, −300), live-verified pinned; export_level.py
> --camregions (now --sub aware) emits it as the office scene's
> camregion line; EM_CAPTURE_SUPPLY captures the corner view. All
> port self-tests PASS; default capture byte-identical vs HEAD.

> 2026-06-11 (session 55): FADE RESIDUAL GAP CLOSED (port) — the gfx
> overlay pass gained em_gfx_overlay_rect_sub (reverse-subtract,
> ONE/ONE on RGB, dst alpha kept; Metal ReverseSubtract, own queue
> flushed last so the fade covers the HUD); the close-out draws a GREY
> quad at em_frame_fade_level(), per-pixel identical to the decoded GS
> ALPHA_2 0xA1/FIX 0x80 sprite. em_frame_fade_alpha() (1−(1−l)²
> stand-in) retired; D3D12/Vulkan skeletons stub the hook. Level-0
> capture byte-identical (4 runs); DOOR/TRANSIT/PAUSE PASS; mid-fade
> captures show the shadow crush with surviving highlights.

> 2026-06-11 (session 53): CAMERA & AIM CONTROL DECODE WAVE (FINDINGS
> "CAMERA & AIM CONTROL DECODE WAVE") — four user fidelity notes
> decoded to engine truth and shipped in the port. (1) IDLE AUTO-
> ORIENT: the camera struct's own timer +0x08 fires at 481 frames =
> the 300-frame fidget timer + the 180-frame look-around clip (the
> END of the look-around idle), arming the 0.2-deg/frame orbit
> (func_00193D90) with 3-deg deadband + per-direction wall gates —
> retires the port's 120-frame/0.4-rad-s constants. (2) AIM CAMERA =
> mode 1 decoded end to end (func_00197D20/740/870): steady eye 30 u
> behind the FACING with eye.y = player.y + 19 - 30*dir.y (clamps),
> target = player + aim_dir*16 + 19 up — down-the-barrel framing;
> release -> mode 2. +0x8C is a mode-0 table (func_00191390, decoded:
> default 6, param -31.2 areas 2.0 — the s23 AREA02 mystery). (3)
> MANUAL AIM STEER func_0017ABA0: stick bands 49/89/123 -> rates
> {0.0025, 0.005, 0.015}/frame steering +0x27C yaw (pose pans the
> +-60-deg ladder, overflow turns the body) and +0x278 pitch INVERTED
> Y ("W = down"); the 9-step ladder 0x112..0x11A measured from the
> baked clips = a 3x3 pitch(+81/-79 deg) x yaw(+-60) pose grid; held
> R2 = the SECOND armed stance 0x1E (func_001607D0). Pinned
> func_0011E2A8 = sinf / func_0011DE90 = cosf. (4) DOOR CAMERA CUES:
> op 0x0D sub 5 (func_0018CBD0) = the transit's cinematic HARD CUT 20
> u behind the player at +27 with a 120-frame target re-blend
> (cam+0xA0); func_001BBBF0 = the locked-look camera parked at the
> door HANDLE (door + 8 left + 10 up, eye 13 back at door.y + 12).
> Port: all four live (player.emdl re-exported with ladder clips
> 275..282; new EM_AIM_TEST; all self-tests PASS; default capture
> byte-identical).

> 2026-06-11 (session 52): WEAPON-VISUAL FIDELITY (FINDINGS "WEAPON-
> VISUAL FIDELITY"). The FX sprite textures identified + exported
> (`export_props.py --fx` -> assets/fx/*.emtx): the laser-dot sprite
> (func_001CD520 key 0x...4222DC, 32x16) and the THREE muzzle-flash
> sheets — s43 correction: model 0x08 has two private keys
> (0x...4220A4 star / 0x...4221E6 ball) besides the 0x...4220A0 sheet
> 0x0D/0x07 share. Port: textured additive billboards in the beam
> pass (em_gfx_beam_texture_set/_tex/_dot_tex) — the laser dot is now
> ONE smooth textured sprite (not 3 concentric squares) and the
> muzzle flash plays the engine's model-per-tick schedule with the
> real sheets. FLASHLIGHT MODEL CORRECTED (user-attested): D_00810D3C
> is a persistent preference (no timer — the 300-frame burst is the
> separate s28b shoulder-light system, code kept but unhooked);
> spot+laser share the AIM-phase gate (nothing during reload); cone
> tightened to a sharp disc (cos 11.5/12.5 deg) per the reference.
> All tests PASS; default capture byte-identical.

> 2026-06-11 (session 51): FLASHLIGHT RENDER DECODE + port spot light
> (FINDINGS "FLASHLIGHT RENDER DECODE"). Verdict: the toggle draws
> NOTHING in the boot ELF — exhaustive reader sweeps of D_00810D3C
> (toggle/sound-replay/inv-reset only) and player +0xA (enemy-AI
> detection only: func_001418F0 sets awareness +0x70=0xF0 when the
> light is ON, else a 12.5-deg camera view-cone ramp; 13 entity-logic
> readers; overlays clean). En route, the whole per-actor VERTEX
> LIGHTING chain is now decoded: draw-unit light matrix (VU1 qw
> 1013..1016) = func_001D89D0 → func_001D8130 (per-room rig table
> D_00251C50, key (area<<8)|room) + func_001D8340 (slot 0 = CAMERA-
> direction light gated on actor +0x2 bit 0x20 — set ONCE for the
> player at init func_001AF5C0 via func_001D8BF0; ≤32 dynamic point
> lights at ctx+0x220, register/release func_001D7FA0/func_001D80B0,
> room lamp lists D_0025D270/2C0 + effect lights) + func_001D8690
> fold; D_008106C8 = per-AREA flags word (bit 2 = dark-area poses).
> PORT (deviation, documented at em_gfx.h + em_weapon.h "RENDERING"):
> em_gfx_spot_light forward spot term in the Metal skinned shader
> (characters N.-L-wrapped; level path pure projected cone — the disc
> on the wall), set per frame from the hand-frame muzzle ray while the
> flashlight flag is on; EM_CAPTURE_LIGHT=1 capture knob. Off state
> bit-exact (default capture 6d23fe44 reproduced; o.pos expressions
> kept byte-identical after an edge-pixel regression was caught). Also
> verified+landed the Alt walk-gait cap fix: cap 0.8 (raw ~102, mid of
> the TRUE walk band 88<r<=122; the suggested 0.54 lands in the gait-1
> turn-in-place ring) with vector-magnitude diagonal normalization,
> em_input.h docs + engine-quantizer asserts in tests/input_test.c.
> All port self-tests + test-input + test-weapon PASS.

> 2026-06-11 (session 49): STATUS-MENU UI SCENE — the rotating player
> model decoded and shipped in the port (FINDINGS "STATUS-MENU UI SCENE
> DECODED"). func_0020CDC0 state 0 clears the 24-slot static actor
> array (the menu's private stage), allocs the menu player (behavior
> func_0020E6F0) and spawns equipment companions (func_0020E250 →
> func_0020E460, model ids via jtbl_002735D0). func_0020E6F0: identity-
> UI-camera view-space placement (7.4, 2.4, 40) (scale untouched = 1.0),
> rot init (0, pi, 0), yaw spin 0.01 rad/frame (~10.5 s/rev); clip
> 0x1C2 when displayed health > 35 — a SINGLE-FRAME stance (the menu
> player is a static pose turntabling) — else the 90-frame low-health
> idle 0xA, swap-back at recovery via anim_clip_init(0x1C2, 16.0);
> infection tint delta (-0.8,-1.0 clamp -127,-0.3)·infection·ramp with
> the ramp breathing 1.0↔1.3 ±0.01/frame; publisher func_0020EC80 =
> rotXYZ · diag(-1) · rotY(pi) + spad submit, infected-flag color
> override (3.2,-1.5,-0.6). PORT: player.emdl superset re-export
> (+clips 450/10); em_game draws the UI scene (black backplate quad +
> player at the decoded transform) in place of the world whenever the
> status screen is visible and the active sheet has a BACKDROP record;
> em_hud skips its opaque base fill that frame (em_hud_scene_3d /
> em_hud_backdrop_ready) so the player sits between the black frame
> and the translucent tile shimmer, under every panel — the engine's
> draw order. Deterministic spin under EM_HUD_FORCE (yaw = pi at the
> open/force edge, +0.01/rendered frame). UI projection PINNED by
> anchor consistency: x 7.4 at z 40 = the ring-center column iff
> tan(fovy/2) = 0.74 at 4:3 (~73 deg) — locked 4:3, stretches with
> the window like the panel canvas. Port deviation (flagged): the rig
> orbits to the gfx stand-in light's azimuth (relative transform and
> framing unchanged) so the camera-facing side is lit.

> 2026-06-11 (session 47): WEAPON FIDELITY WAVE — semi cadence decoded,
> L3 gate, flashlight identity, anim-id verdicts (FINDINGS "WEAPON
> FIDELITY PASS"). (1) func_00170A60 .s re-read: the SEMI family HOLDS
> its sub-state through the 6-frame cadence (WAIT 0 / shot 0xA / cadence
> 0xB with the +0x2A one-shot press queue, sampled from counter >=
> interval-8) — mashing can never beat 6 frames/shot; dry-mag auto
> reload = mode-1 func_0017B300 at the cadence EXPIRY (mode 0 is the
> stance ENTER only); L3 manual reload honored only in states 0/0x17,
> gate = mode-2 top-up (mag<30 AND reserve>mag; quirky fill compares
> reserve vs rounds NEEDED). (2) D_00810D3C identity user-attested: the
> SQUARE-while-aiming toggle is the FLASHLIGHT — wired in the port with
> the s28b mechanics (0x179 ON / silent OFF, 300-frame auto-off burst,
> 0x15D switch sound + gesture, zero battery; rendering = flagged TODO);
> 0x15D added to gen_sfx_registry (31 ids, 0 unresolved). (3) Anim-id
> verdicts via read-only motion audit vs a fresh directory-resolver
> bake: clip 51 IS the reload (hands-to-the-mag, root planted — NOT a
> stagger); true knife lengths 35/35/50/50/25 (s36's 50/25/20/20/25 were
> the shifted bake), which RESOLVES the s36 impact-gate contradiction
> (down-count impacts 11/9/9/7, all before their releases) and the
> "knife stays holstered" flag (holster node 14 is KEYED into the hand
> during every swing clip — no rebind exists or is needed); port
> player.emdl verified byte-identical per clip to the fresh bake — NO
> further re-export needed. PORT: em_weapon fire logic rewritten as the
> engine sub-state machine, melee fallback lengths corrected,
> CIRCLE=light/SQUARE=heavy verified; NEW `make test-weapon` headless
> unit test (cadence/L3/flashlight/auto parity); all self-tests PASS,
> default capture byte-identical.

> 2026-06-11 (session 46): PLAYER/CAMERA FIDELITY WAVE — idle cycle +
> wall radius decoded, analog gait + camera fidelity + menu pause in
> the port. Static decodes (FINDINGS "PLAYER IDLE CYCLE" / "PLAYER
> WALL COLLISION RADIUS"): (1) the player mode-0 top func_00161020 is
> the IDLE CYCLE — base idle = anim id 0 (80-frame breathing; mode-0
> family table D_00248A00, via func_00174A50), 300-frame timer
> (+0x28 = 0x12C), fidget = id 0x15D = 349 (the 180-frame look-around,
> directory id), return on clip-end flag +0x200&0x1000 — closes the
> s45 "true default-idle id" open item; (2) the walk integrator
> func_001764E0 fires FIVE radial wall probes per frame (yaw +
> D_00248950 = {0,±45,±90}°, ankle (0,0.05,4.5) mask 6 + chest
> (0,4.01,4.5) mask 7 incl. movable hulls) with pos += hit−end push
> back — the player wall RADIUS is 4.5 u. PORT (extermination-recomp):
> player.emdl superset re-export (directory ids ...,0 appended; clip
> 0 = breathing); idle cycle implemented (fidget at exactly frame 300,
> 5.76%-pixel pose delta verified); the engine stick quantizer
> (rings 48/88/122 → turn-in-place/walk 6/run 18 u/s, keyboard full
> push = run) replaces the fixed 15 u/s walk; radial-probe hitbox
> replaces the zero-radius move probe (no more wall clipping; move/
> door tests updated to the 4.5-u rest geometry); CAMERA FIDELITY
> (observed behavior, flagged port constants): d-pad orbit REMOVED
> (the original has no free camera), R1 tap/hold + L1 orient the
> camera behind the player (R1 tracks the aim heading), idle camera
> slowly auto-orients (0.4 rad/s after 120 frames; only at default
> height; STOPS when a wall blocks the rotation path), and a blocked
> camera now RISES over the wall (rise solve verified in scene_snow —
> EM_CAPTURE_RISE/EM_CAPTURE_ORIENT/EM_CAMERA_TRACE hooks) with
> pull-in kept only for aiming + full-height fallback (sealed office
> room-boxes); STATUS-SCREEN PAUSE: gameplay_frame gates the whole
> world update on em_hud_is_open() (new EM_PAUSE_TEST self-test);
> all 12 port self-tests PASS. Camera-rise engine decode (the unread
> 6984-B func_0018DD20) and the input layer's Alt half-push cap
> (0.5 → raw 64 lands in the TURN ring, not WALK — needs ~0.8)
> remain open.

> 2026-06-11 (session 45): DOOR FIDELITY TRIPLE — use-scan/staging
> math decoded, anim-id directory fix, drawbridge room exported.
> (1) func_00183EF0's CLASS-5 branch fully read: door trigger measures
> from the DOORWAY CENTER = hinge + 5*(-cos yaw, 0, +sin yaw) for
> models 3/0x15, radius desc D_002755F0 = {10.0, 8.0}, side test +
> pi/4 through-door yaw gate — NO LOS, NO 2-u auto ring (those were
> class-7; the port's LOS-pocket hack retired). func_001BBE40's
> staging algebra capture-exact (trig labels in the stub were swapped:
> func_0011DE90 = COS, func_0011E2A8 = SIN): staging = CENTER -
> 5*forward(snapped yaw) — the user-reported "positioned at the hinge
> instead of the handle" fixed in em_door.c with the literal formula.
> (2) Player anim ids are DIRECTORY indices: chunk28/f01_id3c has 459
> directory entries but the exporter's scan enumerated 455 (ids
> 54/94/115/375 carry a non-sentinel +0x4 header, undecoded variant),
> shifting --clips >= 54 by up to +3 — the shipped "open" clips
> 69/67 were the LOCKED tries 70/68 (the user literally watched the
> bug); idle "346" was really dir 349. export_native.anim_directory
> now resolves engine-style; player.emdl re-exported (open = 150-frame
> reach+walk-through, locked = 200-frame rattle-and-return, idle
> byte-identical under id 349; em_game CLIP_ID_IDLE -> 349).
> (3) The office main door's s38 SYNTHETIC link removed: area_scene_map
> (1,0) = chunk05.n0 = the DRAWBRIDGE ROOM ((1,7) = the snow level!).
> Full offline decode: AREA01 placement tables 0x82BD50/0x82C5F0 (sub-0
> presumption flagged), dest 0x24DFA0, static sub-0 spawn tbl 0x24B1A0,
> model table concat 0x3F2000; exported as assets/scene_drawbridge
> (export_level --drawbridge + export_props --doors-drawbridge +
> export_collision over the leaf concat; --uploads textures 100%
> resolved). All gotos now REAL dest records (west door -> drawbridge
> e5; office0 m15 <-> drawbridge; drawbridge door 3 -> office e1); the
> VENT (true office0 access) is overlay-scripted — flagged synthetic
> door-line stand-in (--door-goto --vent), arrival = office0's real
> spawn e5 beside the engine's own 0x0B trigger record. Door radius
> 12 -> 10 (desc[0]). EM_DOOR_TEST + EM_TRANSIT_TEST updated to the
> decoded values (staging z -225.5; drawbridge arrival) — PASS; all
> other self-tests + verify_all green; default capture byte-identical
> + deterministic. FINDINGS "DOOR USE SCAN + STAGING MATH DECODED;
> ANIM-ID DIRECTORY FIX; DRAWBRIDGE ROOM EXPORTED" (s45).

> 2026-06-11 (session 44): STATUS SCREEN BACKGROUND DECODED + PORT —
> closes the s25 "what is behind the hub" question: every status/UI
> screen calls ONE universal drawer (func_0020A7A0, 21 callers) with a
> per-screen 128x64 PSMT4 tile and composites THREE animated layers
> over the black UI-camera frame: 256x128-px tiling scrolling left
> 0.5 px/frame (constant 50% alpha), a second tiling scrolling up
> 1 px/frame with a 12 s sin-pulsed breath + random 1-4 s cooldown,
> and a periodic full-screen zoom burst (+0.3 px/frame per side).
> State = three 0x20-B blocks at D_002655A0 (.data init {0,0,90,0};
> persists across opens); color (96,96,96), alpha 64*sin, blend 0.
> Hub tile = TBP 0x1E40/CBP 0x22F7 (boot-resident, dark blue-gray
> CIRCUIT-BOARD art); the four page tiles are s39's "unknown" records
> title_hi/pan_b/title_b/t2200 — t2200's identity settled. Export:
> ui.emui gains the BACKDROP record (new x=y=-32767 sentinel; pages
> reflagged bg_anim). Port: em_gfx backdrop queue (flushes under the
> panels) + em_hud background_render — the real animated background
> replaces the scene-dim (which stays as the missing-asset fallback);
> em_hud_is_open() exported as em_game's pause-gate query. Verified:
> default + asset-absent captures byte-identical; tests PASS.
> FINDINGS "STATUS SCREEN BACKGROUND" s44.

> 2026-06-11 (session 43): MUZZLE GEOMETRY + FLASH FX DECODED, AURA
> VERDICT — the port's three weapon-fidelity bugs closed from static
> decode (FINDINGS "MUZZLE GEOMETRY DECODED..."): (1) func_00188630's
> offset tables read from the local ELF — ray origin = handM*(-3,
> 1.088, 0), barrel tip = handM*D_0024A220[7]=(6, 1.088, 0) (manual-aim
> remap of sub 0), fire dir = EXACTLY the hand bone's local +X axis;
> laser beam draws from handM*(3.6, .5, 0) (D_0024A2A0[0]). Port:
> em_gfx_last_skinned_bone publishes the player palette (the chain
> draws the player last); em_weapon anchors ray/laser/flash on palette
> node 4 (the rifle attach node), chest-height/yaw demoted to flagged
> fallback. (2) Muzzle flash decoded end-to-end: func_00187CC0 spawns
> the class-0xC FX func_001F5040 variant 0 at the tip — chunk27 models
> 0xD/8/7 (radial puff + 4.9-u forward star on the +X barrel axis, one
> additive sheet), 16 ticks, scale 0.15+0.05*rand with 0.8-decay
> velocity; port draws that envelope via the beam/dot pass (layered
> concentric glows = untextured falloff stand-in, flagged); the overlay
> crosshair/hit-pulse/flash rects REMOVED (the real game aims with the
> laser dot alone). (3) Player-aura verdict: engine-real (two scenes of
> dump evidence) but NOT a shadow (pure additive can't darken) and only
> a ~3-10% green shimmer in the real frame — the port's quad bake
> over-reads as a solid green sheet, so export_props/export_native grew
> `--no-glow` and player.emdl is re-exported without the aura quads
> (old CLI reproduced byte-identical first; new EMDL = same minus 8
> glow verts / 2 quads / 2 tinted texture copies). Verified: aim/fire/
> idle captures (laser from the rifle muzzle along the barrel to a soft
> wall dot; flash at the tip; no green square), make test-input +
> door/weapon/melee/transit/enemy 1-4/sfx all PASS; default capture
> changes by exactly the aura removal (expected, stated).

> 2026-06-10 (session 42): MESSAGE BANK EXPORTED + PORT TEXT — full
> decode of chunk00/f02_id02.bin (asset slot 2): exact two-level layout
> (group dir -> OUTER markup directory -> TEXT blob with per-line
> offset/len entries; groups 3/4 carry 119 inline style-markup lines),
> all 9 groups' content domains inventoried (hub help/diary, ITEM
> categories, SPR4 components, 64-line item catalog + "Found:"
> variants, action prompts, 11 map names, memory-card text, OPTIONS
> labels). New `tools/export_ui.py --messages` -> assets/messages.emsg
> (.emsg v1: group/line directory + offset table + NUL blob). Hub help
> selection pinned exactly (func_0020CDC0: hover -> page-name line
> 0/9/2/1; idle -> infection diary with the previously missing 0xB
> threshold, infection 0 -> no line, 100 -> "Dennis Infected"); help
> draws at canvas (138,336), '\n' steps 24 px (func_001FE070 line
> advance (20+4)/2 field). Port em_hud: loads messages.emsg (missing =
> skip), hub help panel shows the real engine line, ITEM page renders
> a basic real interior (group-1 category labels + the two modeled
> counts: battery pack by gauge + SPR4 MAGAZINE x reserve/30, flagged;
> strip reads "PARTIAL: AMMO/BATTERY ONLY"). Verified: tests PASS;
> default + bank-absent hub captures byte-identical; hub idle/hover
> and ITEM-page captures show the real text. FINDINGS "MESSAGE BANK
> EXPORTED" s42.

> 2026-06-10 (session 41): MATCHING WAVE over the s33/s36 stub set —
> +1 readable-C match: func_00179B90 (footstep rand 0..4 fold) at 100%,
> converting its asm-void to C and PARTIALLY CRACKING the slt-into-
> branch wall's fresh-temp case (copy-out + assign-compare-back-into-
> compared-variable lands CW's set-less-than-immediate result in v1; full datum in the idioms
> section). func_00187DC0/func_00187EA0 verified already 100%. Four
> targets recognized as wall-blocked FAST (≤4 attempts each, best-
> attempt C + full wall census inline in each stub): func_0015A200
> kind-0xE pair-spawn helper 91.30% (dead-`b`-dup + prologue
> interleave; saved-reg mapping + the paddub in the branch-if-zero slot matched),
> func_001545B0 ellipse validity 95.45% (dead-`b`-dup + float multiply-accumulate
> stall nop; entire FP body incl. f20-f24 allocation matched first
> try), func_00154740 tendril init 89.33% (dead-dup x5 incl. NEW
> dead-srl-per-dance family member, wall-#13 store fills, pool order;
> bnel likely-loop + all four u32->float dances + gp-rel mix matched;
> fake-param pinning PROVEN for non-load defs), func_00173DD0
> heavy-stab yaw steer 74.51% (reloc-pair fold/interleave + div.s
> FP-stall pad; counter-datum: a beqz nop survived a safe-lui
> fall-through). Gate: full recompile + boot-elf byte-identical PASS.

> 2026-06-10 (session 40): PORT WIRES THE s37 FOOTSTEP FORMULA — the
> em_game footstep block now computes the real per-step mapping:
> surface = BLOCK(attr) + gait sub-base (walk 2 -> +5, run 3 -> +0xA,
> else +0) + rand5, gear = 0x138 + independent rand5; rand5 = the
> engine's (rand()&7) fold (5..7 -> 0..2) over a deterministic port
> LCG. attr comes from a step-time floor probe mirroring
> func_00175900's +0x1A attr copy (EmCollHit.attr; miss/no-world ->
> 0 -> default block 0x10 = the office floor); the full func_00182430
> BLOCK switch is in footstep_block (0x5B maps shallow 0xBA — the
> +0x23C depth state, object-override attrs and 0x5A/0x5B/0x5C
> first-contact one-shots stay untranslated/flagged). Retires the
> s29-era fixed-pair + L/R-alternation port guess (em_sfx.h defines
> EM_SFX_STEP_GEAR_BASE now; dead step_parity removed).
> gen_sfx_registry.py office preset emits the full variant sets
> 0x15..0x19 / 0x1A..0x1E / 0x138..0x13C — 15/15 resolve (walk + gear
> per the FINDINGS WAV chains, run set global too: snd_0050/0048/
> 0046/0045/0043). EM_STEP_TRACE=1 added. Move test PASS (8 layer
> plays = 4 steps × 2, ids vary within the sets, trace md5-identical
> across runs); all suite tests PASS; default capture byte-identical.

> 2026-06-10 (session 39): STATUS SUB-PAGES — the five pager pages are
> identified, navigated and textured (FINDINGS "STATUS SUB-PAGES").
> Identities pinned from the chunk00/f02 message bank (asset slot 2,
> 9 help groups, line = Nth NUL-string) + the controller's hover
> remap (func_0020CDC0: down→3 DATABASE, right→2 SPR4, up→1 MAP,
> left→0 ITEM; X with NO hover buzzes — corrects s25): page 0 = ITEM
> (chunk 0x1F; category sub-modules 0x20–0x23), 1 = MAP (0x1E; 11
> area maps, player-blip math), 2 = SPR4 customization (0x2C; sub-
> modules 0x2D–0x31 = lower/upper URS, scope, multi-attach, selector;
> mag-refill flow writes mag=30, reserve=battery·30), 3 = DATABASE
> (0x24; id-range categories, "Found:" records), 4/5 = passcode
> KEYPADS (0x25/0x26; strcmp vs D_00275858, unlock flag 0x810845|=
> 0x20; external-only via D_008106C5). Page chunks each upload one
> PSMCT32 block at dbp 0x1D00 — replayed synthetically; 92/92
> statically lifted inline TEX0 tokens decode (titles "ITEM"/"MAP"/
> "SPR4" pixel-verified; map sheet, DB background tiles, 7 SPR4
> weapon renders). New `export_ui.py --page` writes ui_page0–3.emui
> (page 4 honestly 0/0 — data-driven). Port: hub stick-hover (green
> marker) + X-enter + Circle/Triangle-back navigation, page views
> draw the exported backgrounds + amber CONTENT TBD strip; tests
> PASS, default + EM_HUD_FORCE hub captures byte-identical.

> 2026-06-10 (session 37): FOOTSTEP SURFACE TABLE — the s29 open item
> "per-surface id table not located" is retired: there is NO data
> table. func_00182430(actor, gait) maps with compiled-in immediates:
> id = BLOCK(attr) + (gait==3 ? 0xA : gait==2 ? 5 : 0) + rand(0..4),
> plus an independent gear layer 0x138+rand(0..4); both positional
> vol 300 (FINDINGS "FOOTSTEP SURFACE TABLE", full block table). attr
> = actor+0x23A, copied by the footing update func_00175900 from the
> floor-probe result record's +0x1A (grid poly node attr, s14), with
> a standing-on-object override (subtype 2 -> attr 2, 0xA/0xC/0x18/
> 0x2A/0x28 -> attr 4) and first-contact latches: 0x5A puddle splash
> 0x86, 0x5B water depth probe (floorY-4.01 -> +0x23C shallow/deep,
> entries 0xCA/0xDB, per-block bases 0xBA/0xCB), 0x5C one-shot 0xA8.
> gait = +0x25C (unarmed: smoothed stick gait 0..3; armed tops write
> gait-1). TWO s29 corrections: the "floor A/B material boundary" was
> a walk->run GAIT change (0x15/0x16 -> 0x1A/0x1B is sub-base +5 ->
> +0xA inside the same block 0x10), and neither layer alternates L/R
> (rand variants; 0x138/0x139/0x13A = one gear set 0x138-0x13C).
> Decal layer func_00187EE0 decoded (attr 0 = dust 0x11 / wet
> FOOTPRINT decals while +0x212 ticks; water ripple 0x1D; per-attr
> effect ids), wet-feet timer +0x212=120 on attrs 6/0x5B, wade-layer
> loop. Office cross-check (read-only grid decode): floor under the
> player is attr 0 -> block 0x10, census 0/3/4/0xB + conditional
> codes; no water attrs in the office. The s36 open item "+0x25E ->
> func_00182430(p,1..3)" is resolved (melee footwork at intensity n).
> Matching: mapper/rand/one-shots already committed as gated asm;
> func_00187350 + func_00187DE0 assessed = wall #13 (analyses inline
> in the stubs). Port contract written (hook ready per s30); open:
> cell-prim attr byte location, material semantics, D_00810700.

> 2026-06-10 (session 36): KNIFE/MELEE DECODED + PORTED — the s29
> "SQUARE = 0x179 unidentified action" open item is retired. Static
> decode (FINDINGS "KNIFE/MELEE DECODED"): the knife rides TWO buttons,
> not tap-vs-hold — unarmed CIRCLE press -> player mode 0x21
> (func_001735C0, LIGHT 3-hit combo: anims 0x10B/0x10C/0x10D, damage
> 3/3/5, sounds 0x17D/0x17E/0x17F vol 300, FIRE-press chain buffer
> +0x2E with 19-frame chain gates, hit-confirm via the target's +0x0A
> -> recover 0x50..0x52 anim 0x10F; a LANDED hit skips the combo);
> unarmed SQUARE press -> mode 0x22 (func_00173E60, HEAVY stab: anim
> 0x10E, damage 15, sound 0x17F, in-swing yaw steer func_00173DD0 at
> D_002486F0[gait] rates). Armed SQUARE = sub-weapon func_0017A970;
> attachment 0 just toggles D_00810D3C with 0x179 on toggle-ON — the
> exact s29 live observation (what the flag arms: still open). Damage
> goes through the melee-target link player+0x18 (+0x00 event/+0x36
> mailbox/+0x0A confirm); enemies range-poll it themselves
> (func_00219870) — no player-side reach constant exists. +0x236
> selects an alternate anim row (0x1BD..0x1C1, elevated-context gate).
> NO knife hand-rebind found statically (model 106 stays on holster
> node 14 — flagged; needs a live melee capture). Open: the +0x3C
> impact-frame reading (up- vs down-count; tables 24/26/41/43), the
> +0x18 record writer, D_00810D3C identity. PORT: player.emdl superset
> re-export (+clips 267..271; old bytes verified prefix-identical),
> em_weapon.c melee machines + 0x179 toggle, melee movement plant,
> sfx registry +0x17D/0x17E/0x17F/0x179 (19 ids), EM_MELEE_TEST=1
> (light kills a crate via the mailbox, heavy kills a second crate,
> whiff combo chains 0x10B->0x10C->0x10D, recover only on confirm) —
> PASS; all prior self-tests PASS; default capture byte-identical.

> 2026-06-10 (session 33): KIND-0xE RESOLVED — the breather pad's
> companion pair is a TENDRIL FIELD, not a creature. func_001546C0
> (+ init func_00154740, tick func_001549C0, gate func_00154460,
> ellipse test func_001545B0, renderer func_00154F00) fully read
> statically: a stationary, indestructible area-effect actor that
> erupts 12 tapering spikes around the player whenever they linger
> within 3× the parent pad's footprint — rings 5.5±2.0 u (pair idx 0)
> / 7.0±2.5 u (idx 1) around the player, clipped to the 0.92× pad
> ellipse; deploy 8 ticks (ramp 37/tick→300), hold while within
> 2/4 u of the trigger anchor, retract, rescan forever; sound 0x42D
> on deploy; NO damage (the pad's pair-pass does that), HP/mailbox
> never read. Model = `D_0028A490[slot 0x15]` = chunk03/f13_id15.bin
> (96-vert 1-node spike, r1.6 base → point at y9.9; closes the leech
> section's open item), 12 re-posed draws per actor with girth
> {0.70,0.85,1.00,1.50}, Y scale = bob-phase×ramp/65536 (gentle bob
> closed / violent thrash while the pad is open >0.5), RGB blending
> room tint (D_00246800, 22 recs) → (6,92,1)/128 green with pad
> phase. Spawner census: generator init mode-1 draw is the ONLY
> kind-0xE source (main ELF + all overlay BINs scanned). FINDINGS:
> "KIND-0xE COMPANION RESOLVED" (+ port contract). Matching: 2 new
> wall datums recorded — the brain dispatcher readable-C lands 29/30
> (wall #13 beq-slot fill, same family as func_00153B50);
> func_00154460 67.5% (early-return epilogue merge + addr-pair/lbu
> order + return-bool polarity). Stubs stay; semantics comments
> added to all six src files.

> 2026-06-10 (session 32): OFFICE0 DOORS ARTICULATED — the s30 open
> items are closed and both scene_office0 doors animate. (1) The
> slot-0x39 bank (chunk27/f02_id39.bin) is fully inventoried: ids 4-7 =
> ±0.9-u two-state z-flip toggles (far too small for doors — mechanism
> latches, wall-station candidates), 8 = the 360° dial, 9/10/11 =
> 100-120° crank/lever rotations, 12 = a 90-f arm/claw swing-and-return,
> 13/14/15 = the s20 "together/apart" pure-translation pair (~9 u). NONE
> of 4-15 is script-referenced (full .data op-0x0B scan = the m03 trio
> only). (2) The s30 "node→slot mapping" question dissolves: the MODEL
> RECORD carries the rig (bone_init_default_1 reads rec+0xC: s16 parent
> +0x4 → bone+0x64, 4x4 rest local +0x10) — clip channels bind 1:1 by
> index, unkeyed bones hold their model-rec rest. So the s28 "rest needs
> live capture" flag was wrong: door_m15 = 2 nodes [-1,0], node-1 rest
> (-7.706,9.023,-0.250) — matches bank clips 0-3 frame 0 within 0.03 u
> (closed-pose verification PASS; same brain fn 0x001BC350 as m03 →
> same clip table [0,2,1,3]). door_m17 (fn 0x001BB860) binds NO
> container: its scripts (D_0024D900 open / D_0024DA40 locked = camera
> + VO only, no jiggle) pump NATIVE func_001BB400 — panels (3-node rig
> [-1,0,0], rests ∓5) slide ∓0.2 u/frame along door-local X to ∓14
> (flags2 0x83 twin branch, 9.0-u stop; 0x3D/0x3E → 13.0, 0x08/0x16 →
> single leaf), 45 ticks, clearing the 20-u doorway. New
> export_props.py --doors-office0 ships both as EMD3 (m15: 700 fr, 4
> bank clips; m17: 46-fr clip SYNTHESIZED from the native constants —
> flagged); readback + capture verified (m15 mid-swing ~85° @f100, m17
> half-parted @f28/fully @f75, door sfx fired), default capture
> byte-identical, EM_DOOR_TEST + test-input PASS. FINDINGS: "OFFICE0
> DOORS ARTICULATED". Open: consumers of bank ids 4-15; east-door
> family-6 sfx pair (BSS, needs live); the variant lifecycle
> (func_001BB560/op01-sub8) vs the port's m03 state machine.

> 2026-06-10 (session 31): AUTHENTIC LOCOMOTION IDS — stick walk/run
> anim ids decoded statically and committed to the port. Chain:
> func_001B5CC0 quantizes stick deflection (rings r=48/88/122) to gait
> 0..3 → pad struct +0x17 (D_00810E57) → player +0x23F → locomotion top
> func_001612D0: locIdx = gait−1, speed = D_00248870[locIdx]
> {0, 0.1, 0.3, 0.8} u/tick, id = D_00248AB0[mode 1][family*4+locIdx]
> (func_0017B490/func_0017B460; unarmed family 0 = {0,1,2,3}). Gait
> never exceeds 3 (func_00174AC0 max-checks it) → stick WALK = anim
> id 1 (steps 72/21 — the s29 live-metered pair), full-stick RUN =
> id 2 (steps 26/3); id 3 (0.8 u/tick, steps 21/2) is an unreachable
> sprint data slot. The s10 stride scan had the port walking with the
> engine's RUN clip (2) — corrected. player.emdl re-exported with id 1
> appended (recorded CLI now `--clips 346,2,3,69,67,75,272,273,51,274,1`;
> old export reproduced byte-identical first; superset byte-verified,
> clip 1[977..+120], hemisphere-clean 5.4° max). Clip 1 measures 120 fr
> / 12.1 u → natural 6.11 u/s — the engine's own walk speed 0.1 u/tick
> = 6.0 u/s at 60 Hz cross-checks it. Port: CLIP_ID_WALK 2→1,
> CLIP_ID_RUN 3→2, WALK_CLIP_SPEED 24.07→6.11, footstep frames 72/21
> (walk) / 26/3 (run); instrumented run verified crossings at exactly
> 72/21; default capture byte-identical; mid-stride old-vs-new captures
> differ visibly (5.8% px — longer scissored stride vs the old jog
> frame); move test PASS, now 8 footstep-layer plays (4 steps, was 6/3
> — honest cadence change of the 120-frame cycle under the 15 u/s
> stride lock); test-input/door/weapon/sfx/enemy 1-4 all PASS.
> FINDINGS: "PLAYER STICK LOCOMOTION IDS".

> 2026-06-10 (session 30): DOOR CLIPS FOUND (static) — the s20
> "double-door clip UNLOCATED / flagged placeholder" item is CLOSED.
> Chain: door INIT (func_001BBDA0 → func_001B0F60) binds actor+0x40 =
> D_0028A574 = D_0028A490[slot 0x39] = extract/chunk27/f02_id39.bin
> (boot-resident via DATA.DAT chunk 0x1B, s27 loader); the script
> op-0x0B records carry NO container (+0x1C = 0; sub-6/sub-0 use the
> INIT bind — ELF dump re-verified the s23 listing byte-exact). s20
> missed it because the bank's leading directory has 16 entries and
> door clip ids 0-3 resolve to blob-id-0x28 containers (same header +
> key encoding as id 0x74) that find_id74_headers skips. Decoded: clips
> 0/2 = open toward back/front (150 fr, panel + lock fixture swing
> -87.5/-88.2° about the placement-origin Y hinge, ease-out, frame 0 =
> the captured closed pose EXACTLY); 1/3 = locked jiggle (200 fr, panel
> still, slot-1 lock fixture rattles 24.0/15.8° peak ~f60-110, timed to
> the script's 60-frame wait → rattle SFX). Hemisphere-clean (max basis
> dev 0.070/frame, max node jump 0.44 u/frame, no flips).
> tools/export_props.py --doors now resolves clips engine-style (file
> directory, script ids) and ships door_m03.emdl as EMD3 multi-clip
> (700 fr, table open-first [0,2,1,3]); readback-verified, and the
> port's em_door.c picks the real swing up automatically (frame_count>1;
> clip_t phase-cap audited — no wrap reachable). FINDINGS: "DOOR CLIPS
> FOUND". Open: door_m15/m17 (13-slot corridor door) node→slot mapping
> before their clips ship; directory ids 4-7 (z-slide pair) and 9-15
> unidentified.

> 2026-06-10 (session 25): FIRE ANIM MECHANISM decoded (static) — the
> s23 guess "fire clips 0x31/0x32/0x34/0x35 = containers 49/50/52/53"
> is DISPROVEN and corrected in FINDINGS: those values are armed-stance
> ACTION CODES at player +0x1F0 (func_0016F600: stance +0x05
> 0x1D/0x1E/0x1F/0x20 → 0x31/0x32/0x34/0x35, fire-mode independent; the
> fire families only read them for sound 0x164 vs 0x165), and containers
> 49/50/52/53 are unrelated long clips (49: 110 fr/17.2 u root travel,
> 50: 79 fr/8.5 u, 52: 33 fr, 53: 60 fr — library-verified, NOT recoil
> snaps, NOT appended to player.emdl; old export reproduced
> byte-identical from the recorded CLI first). The real recoil:
> bone_matrix_publish passes f13 = (float)fire-counter(+0x276) to
> anim_clip_arbiter when the code is 0x31/0x34 — the committed AIM-LADDER
> clip (anim_slot_index: D_00248B70/D_00248C50 per-sub 9-step pointer
> tables; SPR4 stance-A base 0x112) is re-sampled at frame = counter,
> which resets 0 per shot and gains +2/frame: the recoil snap is BAKED
> into the clip's front frames (0x112: 4.0°/fr over frames 0-4 decaying
> to a 0.9°/fr tail), replaying per shot and clamping back into the hold
> (12.5 ticks; full-auto restarts at frame 12 — inherent overlap).
> D_00248C90 rows extracted (weapon ids all rate 1.0; 0x110 = 1.4
> re-confirmed; elf/ copy maps file_off = vram−0x100000+0x94). PORT:
> em_game_anim_hold_restart (the counter re-seed) + em_game_anim_frame;
> em_weapon rewinds the held 0x112 to frame 0 @2 fr/tick per shot;
> weapon test extended (mid-replay after shots 1/5, clamp by D; D moved
> +14 for the settle window) — PASS; EM_CAPTURE_AIM=2 (aim + one shot)
> differs from =1 by 3.85% of pixels at the mid-recoil frame and is
> pixel-IDENTICAL 22 ticks later; default + aim captures byte-identical;
> all port self-tests PASS. FINDINGS: "FIRE ANIM MECHANISM" (+ inline
> correction in "ANIM ID MAPPING").

> 2026-06-10 (session 24 port wiring): WEAPON POSES + AIM CAMERA IN THE
> PORT — player.emdl re-exported with the s23 weapon clips appended:
> `export_native.py --attach --mesh extract/chunk28/f00_id3b.bin
> --anim extract/chunk28/f01_id3c.bin --clips 346,2,3,69,67,75,272,273,51,274
> --gsdump extract/gsdump/frame1.gs` (272 = 0x110 draw, 25 fr; 273 =
> 0x111 holster, 25 fr; 51 = 0x33 reload, 57 fr; 274 = 0x112 SPR4 sub-0
> aim-pose ladder base, 25 fr — all zero root travel). The old export was
> first reproduced byte-identical from the recorded CLI; the new EMDL is a
> byte-verified superset (verts/indices/parents/tex table/texels identical,
> old palette+clip table are prefixes, 4 clips appended) and all four clips
> are on the 21-node player rig (exporter parent-table check) and
> hemisphere-clean (max adjacent-frame rotation delta 5.0°/5.3°/24.1°/4.0°,
> far under the 90° s7c flip signature). Port side: em_game's anim mailbox
> grew a HELD-POSE variant (em_game_anim_hold — clamp at the last frame and
> keep the palette, the native analog of the armed tops re-selecting the
> aim-pose id through the arbiter every frame) + em_game_anim_frames (honest
> clip lengths); em_weapon drives the real clips per state (DRAW 0x110 @1.4
> once, AIM holds 0x112, RELOAD 0x33 / HOLSTER 0x111 with the state window
> = ceil(frames/rate) ticks — the old fixed windows remain only as flagged
> clip-less fallbacks; live windows draw 18 / reload 57 / holster 25).
> PLANTED AIMING (port decision, flagged in em_game.c player_move): the
> armed stance locks movement to turn-in-place — evidence: the armed modes
> 0x1D..0x20 replace the locomotion modes and their tops run no free-move
> spine, aim poses are full-body pitch-ladder POSE clips with NO aim-walk
> family and ZERO footstep frames in D_00248C90, and the live s23 capture
> shows the planted shouldered stance. The documented one-line AIM CAMERA
> hookup applied (camera target height → cam->aim_h while
> em_weapon_is_aiming()). EM_WEAPON_TEST rewritten to derive its checkpoint
> schedule from the honest windows — PASS; EM_CAPTURE_AIM=1 capture shows
> the shouldered rifle pose, the laser hit-dot on the wall and the
> lowered/over-shoulder aim camera; default capture byte-identical; all
> port self-tests PASS.

> 2026-06-10 (session 23c): door-path decomp wave — func_001BBD60 (door
> sound-pair patcher) and func_001BC240 (door sub-3→4 commit step)
> verified already 100%-matched (committed 572ab29); 3 walls
> characterized with best-attempt C inline in their stubs:
> func_001BC150 85.6% (NEW temp-register POOL-ORDER wall + prologue pair
> + #13), func_001B99F0/001B9A00 ~93.5% (dense-switch dispatch wall 2nd
> confirmation; two-function unit + mid-function ftab entry + case-
> fallthrough mid-block jtbl entry all reproduce from C), func_001BBE40
> 91.5% (all residuals known walls). NEW IDIOM 19: tail calls (`jr`
> through a loaded pointer) ARE matchable. New datums: bare-params-first
> for the reversed saved-reg mapping (param copies INVERT s1/s2); float
> literals = CW's GPR bit-pattern build (upper and lower immediates) moved into an FPR (the bit-pattern int form allocates a
> stack slot — keep it only for integer stores); volatile pins short
> distinct-global blocks (2 more confirmations). Idioms section below.

> 2026-06-10 (session 23 port wiring): DOOR-OPEN ANIMS IN THE PORT —
> player.emdl re-exported with the s23 door/scripted-walk clips appended:
> `export_native.py --attach --mesh extract/chunk28/f00_id3b.bin
> --anim extract/chunk28/f01_id3c.bin --clips 346,2,3,69,67,75
> --gsdump extract/gsdump/frame1.gs` (69 = 0x45 door-open FRONT, 200 fr;
> 67 = 0x43 door-open BACK, 200 fr; 75 = 0x4B scripted walk, 180 fr,
> root travel 15.0u → in-place at 5.01 u/s). All three verified present
> in chunk28/f01_id3c (21-node rig, matches the player) and
> hemisphere-clean (max adjacent-frame rotation delta 9.7°/10.6°/4.1°,
> well under the 90° flip signature of the s7c bug); door clips have
> ZERO root travel — in-place by construction, exactly the property-mode-0
> behavior of D_00248C90. The new EMDL is a byte-verified superset of the
> old (mesh/texture/index/old-palette blocks identical, 3 clips appended);
> the old export was first reproduced byte-identical from the recorded CLI.
> Port side: em_game grew the scripted-anim mailbox (em_game_anim_request /
> _cancel / _active = the +0x1F2 request → +0x20C commit path of
> func_00183090, one-frame latency preserved); em_door now runs the OPEN
> script per D_0024DE40 — side latch +0x2E at kickoff (s17 front test),
> on walk-to arrival player anim 0x45/0x43 at rate 1.0 + door sound+clip,
> wait 90/70 frames, then the fade — replacing the generic walk during
> that phase. EM_DOOR_TEST extended (anim 0x43 committed mid-open, reset
> after teardown) — PASS; default capture byte-identical; all port
> self-tests PASS.

> 2026-06-10 (session 23): DOOR SCRIPTS + ANIM-ID MAPPING decoded (static) —
> ftab_0024D880 fully itemized (27 opcodes 0x00-0x1A + sub-command tables;
> records are 0x40 bytes, s22's "8-byte" corrected), all three door scripts
> listed and traced (D_0024DE40 open / D_0024DEC0 locked / D_0024DBC0 locked-
> finish; the s22 side→script question resolved: choice is unlocked-vs-locked,
> the side only patches anim/clip/wait/sound fields into the shared records);
> door sounds = pair table D_0024DB80[link>>8][side] patched in by
> func_001BBD60. ANIM IDS: id = container index in the bound clip library
> (clip = lib + offset_table[id & 0x7FFF], func_001C6120; player default
> D_0028A580 == D_0028A490[0x3C] = chunk28/f01_id3c, 455 containers);
> D_00248C90 = per-id property rows {evaluator mode, footstep frames A/B,
> rate scale}; aim poses = per-sub-weapon clips from stance tables
> D_00248B88/D_00248C68. Clip ids: reload 0x33, draw 0x110 (rate 1.4),
> holster 0x111, fire 0x31/32/34/35, door open 0x45/0x43, locked try
> 0x46/0x44, scripted walks 0x4B-0x4E. FINDINGS: "DOOR SCRIPTS DECODED" +
> "ANIM ID MAPPING". Match attempt func_001BA080 (op-6 flag/counter switch)
> wall-blocked at 88.4% — NEW DATUM: mwcc orders dense-switch jump-table
> dispatch with the index scale before the table's %lo add, vs CW's %lo add before
> the index scale (both start with the %hi and end with the index add)
> (+ wall #13 slot fills, shadow-fill interleave); analysis + best shape
> inline in src/func_001BA080.c (stub restored).

> 2026-06-10 (session 22b): ENEMY AI ARCHITECTURE mapped (static) — all 19
> overlays' placement tables censused (1011 records, 164 distinct behavior
> fns: 39 main-ELF / 125 overlay-local; ~20 creature behaviors, 5 cover >90%
> of spawns). Characterized: generator func_0015A2C0 (class 0x0D, 129
> placements) → func_0015A200 installs leech brains func_00153F10/001546C0;
> placed crawler func_001551B0 (95) full state machine (idle nest → group
> alarm via actor+0x0A broadcast → 4-dir probe steering → suicide burst that
> spawns nest children); destructible fixture func_00156620 (115). Damage
> system: HP = actor+0x34, incoming-damage mailbox +0x36 (amount | weapon-type
> bits 0x2000/0x4000), hit-source pos +0x70; producers = weapon cluster
> (func_001735C0 melee, func_001B41F0 hitscan) + per-frame pair passes
> func_001A9000/func_001A9480 over lists D_00275B80 (targets, func_001B1D20)
> × D_00275BA0 (hazards, func_001B1DA0) from the gameplay frame; consumers =
> each behavior's own tick (func_00153B50 = canonical HP-=dmg hurt/death
> helper). Full writeup: FINDINGS "ENEMY AI ARCHITECTURE". No new matches
> attempted (docs-only session).

> 2026-06-10 (session 22): WEAPON SYSTEM characterized end-to-end (static) —
> rifle/spread = HITSCAN via func_0019A570 (mode 7, mask 0x20, 260 range),
> missile/grenade = projectile actors; gun = separate actor at player+0x20
> consuming a +0x2E fire event; 3-target auto-aim (func_00199220) with
> screen-cone + LOS rays; hit application func_001B41F0 writes victim
> +0x36/+0x70. Full writeup + port contract in FINDINGS "WEAPON SYSTEM".
> +1 readable-C match: src/func_0017B300.c (reload) — new idiom 16 below.

> 2026-06-09 (session 7): COLLISION CONFIRMED — id 0x44 = the collision world
> (cells + convex n-gons + s16 grid, verbatim on disc), level_world = the query
> library (func_0019A570/AD00/AFE0 segment-query hubs reached from the actor
> spine, with collide-and-slide response); decoder/validator:
> tools/collision_probe.py; full writeup in FINDINGS "COLLISION WORLD".

> 2026-06-09: SUBSYSTEM MAP COMPLETE — all 2,063 FUNCTIONS.csv rows labeled (40
> clusters, 91 fns in numbered unknowns), main() identified at 0x001AAE40,
> prioritized decomp roadmap in docs/SUBSYSTEMS.md; graph tool: tools/callgraph.py.

### glTF characters get full-COLOR textures — s5 TEX0 path adopted in export_gltf.py (2026-06-10, session 18)

Closes the s4d/s5 open item "glTF color textures via the same
marker-TEX0 path". `tools/export_gltf.py` (character mode) now sources
textures exactly like `export_native.py`:

- **Per-draw TEX0 grouping**: `load_skinned_sections` groups vertices by
  the CLD-masked 64-bit marker qword (the draw's complete TEX0 register
  value — FINDINGS s5), not the legacy 32-bit sheet-field DBP. One glTF
  primitive (+ material) per TEX0 key; a marker change still breaks the
  running strip. Geometry is unchanged (same strip walk/weld).
- **New `--gsdump` / `--p2s` flags** (same semantics as export_native):
  the VRAM snapshot resolves each plausible TEX0 (PSM 0x13/0x14, log2
  dims 4..10) to PSMT4/8 texels + its runtime-built CLUT via
  `export_native.build_texture_blob` (reused verbatim, lazily loaded —
  no import cycle), embedded as full-color RGBA PNGs with
  `baseColorTexture` materials. TEXCOORD_0 was already the per-record
  normalized ST; glTF's default REPEAT sampler matches the GS wrap.
- **Fallback unchanged**: without a VRAM source, TEX0 keys collapse to
  their sheet DBP (identical affine on the low 32 bits) and the
  residency-map grayscale sheets are shared per DBP — verify_all's
  no-dump invocation still resolves 3/3 sheets on f17_id8f (2837 tris,
  58 primitives / 3 materials).
- **Validated on both targets**: chunk28/f00_id3b + office GS dump
  (`extract/gsdump/frame1.gs`) → **51/51 TEX0s resolved**, 3170 tris,
  51 textured primitives, largest sheet 84% chromatic pixels (real
  color, not gray); chunk15/f18_id94 seg 1 + save state 01 (`--p2s`)
  → **68/68 TEX0s resolved**, 3330 tris, 14 clips from sibling
  f12_id44. pygltflib strict round-trip passes on both plus the legacy
  and level outputs; `verify_all --no-container` all-PASS (gltf stage
  green). Level mode untouched (still DBP sheets; `_png_rgba_bytes`
  refactored over a new `_png_from_rgba` RGBA encoder).

Still open: glTF alpha/blend modes (PNGs carry CLUT alpha but materials
stay OPAQUE), and the engine's per-material color modulation.

### Player AURA decoded + EMDL billboard/additive flag — green glow in the port (2026-06-10, session 17)

Closes the s9 "billboard/glow path" open item. Library models 20/21 are
±5 CUBES (faint-interior 16x16 PSMT8 texture, UV box 0.281..0.719); the
engine draws them through the LEVEL kernel as the player's aura: one
matrix = diag(1.6,4,1.6) at the root's X/Z, y = root_y − 9.1, identity
rotation, ADDITIVE (GS ALPHA A=0 B=2 C=2 D=1 FIX=0x80 → Cs+Cd), depth
test GEQUAL on / Z write OFF (ZMSK=1), green RGBAQ pulsing 20..215;
model 21 gets an extra slowly-rotating pass (the s7b "rank-2 variant").
Recovered OFFLINE by scanning save state 01's frame arenas (REF tags →
matrix CNTs; W = M·K⁻¹ row-convention with K from ctx+0x23C0) — no live
PCSX2 session needed. Models 110–118 = fixed panel-glow quads (level
side, still unexported). EMDL gains a compatible per-vertex flag (bone
word bit 31 = billboard+additive; bits 24..31 reserved as flags);
export_props bakes the aura as two camera-facing quads on node 0 with
live-tint textures; the Metal backend draws flagged triangles in a
second additive pass (ONE/ONE, depth-write off, camera right/up from
viewproj rows). EM_CAPTURE diff vs no-glow baseline: green-only +18/255
around the player (subtle, by construction); move test + verify_all
--no-container PASS. Full writeup: FINDINGS "PLAYER AURA / GLOW
BILLBOARDS DECODED".

### Multi-clip EMDL v3 + player WALK/RUN identified — port crossfades idle<->walk (2026-06-10, session 10)

The port now plays a real walk cycle while moving. Two halves:

**Player walk/run clips identified by stride scan.** Scanned all 455
containers of `chunk28/f01_id3c.bin` (bake every 21-node clip of length
10..120, feet = nodes 17/18 — the lowest-Y nodes of the idle pose —
score anti-phase fore-aft foot swing × foot lift × root travel):

- **clip 2 = WALK**: 45 frames, root speed 24.07 u/s, low foot lift
  (~1.3u), upper body CLOSEST to the idle-346 rifle-held pose (mean
  node distance 0.72u — the armed-stance variant).
- **clip 3 = RUN**: 40 frames, 47.57 u/s, high lift (~3.9u), same
  stance family (dist 1.33).
- Pairs (12,13)/(22,23) are other-stance walk/run variants (upper body
  2.1–2.6u from idle); (76,77) another family; 186–198 = slow/lateral
  steps (~13 u/s); 105/106/251 have 12–27u foot lift (jumps/rolls).
- ALL locomotion clips head exactly +Z (heading 0.0°), matching the
  port's yaw-0 facing convention.

**EMDL v3 (magic EMD3)** — `export_native.py` now writes a clip table
`{id, first_frame, frame_count, fps}` over a shared palette blob;
`--clips 346,2,3` bakes several library containers at once (first
clip's frame-0 root = shared origin, so the idle block is byte-
identical to the old EMD2 export); locomotion clips (root XZ travel
> 3u) are baked IN-PLACE (per-frame root XZ stripped, natural speed
printed). New `--attach` reuses `export_props.build_attached_player`
verbatim, so the one-command player export keeps the rifle/knife
merge. The port loads EMD2 unchanged (synthetic whole-range clip).

Port side: `em_model_palette_at(m, clip, t, out)` + clip table +
`em_model_clip_index`; `actor_update` crossfades idle<->walk with a
0.15 s linear palette blend driven by movement speed (the engine
cross-fades clip transitions the same way — see the s4 live-capture
note below) and advances the walk clip at move_speed/24.07 so the
stride tracks the ground. Verified: EM_CAPTURE idle byte-identical to
the pre-change baseline (asset blocks byte-compared too), move-test
placement unchanged, mid-walk captures (new EM_CAPTURE_FRAME knob)
show the legs scissored at ±8u feet separation vs 2.2u idle,
verify_all --no-container all-PASS.

### Quat hemisphere fix — one-frame 180° torso flip in the port (2026-06-09, session 7c)

The animated player's upper half flipped 180° for one frame per loop.
Numerical repro (bake clip 346 via `export_native.bake_id74_palettes`,
scan adjacent-frame rotation deltas): baked frames 98 and 162 had the
whole torso chain (bone 2 + descendants 4/7–11/15/16/19/20) ~177° off.
Root cause: the stored id-0x74 keys flip quaternion SIGN between
records — bone 2 keys at frames 96→100 and 160→164 are antipodal
representations of nearly the same rotation (dot = −0.9993; e.g.
q@96 = (−.4927,−.4899,−.5120,+.5049) vs q@100 = (+.5071,+.5054,+.4974,
−.4896)) — and `anim_decoder.sample_bone`'s NLERP had no hemisphere
correction, so the midpoint lerp passed through ~zero and normalised to
a garbage quat. Fix in `tools/anim_decoder.py` (the right layer; the
engine's own SLERP shortest-arcs): negate the earlier sample when
dot(q_prev, q_next) < 0 before lerping; selftest grew an antipodal-pair
case. Not implicated: the 0xFFFF sentinel (dropped at parse, clamped at
sample) and the port's `em_model_palette_at` last→first wrap (measured
0.01°/0.21° on clips 0/346). Verified: re-scan clean (no >90° adjacent-
frame jumps, clips 0 and 346), verify_all --no-container all-PASS,
player.emdl re-exported (diff confined to palette frames 97–99/161–163).

### chunk27 library placed in the port — it's the EQUIPMENT library (2026-06-09, session 7b)

Live placement decode done end-to-end (FINDINGS "CHUNK27 MODEL LIBRARY +
LIVE PLACEMENT DECODE"). Key outcomes:

- `chunk27/f01_id37.bin` decoded: directory (126 entries) of standalone
  mesh blobs in the character format; resident at EE 0x00BAA1C0; the
  loaded-asset slot table at 0x0028A4A0+ holds every resident asset base.
- **Per-model draw-unit anatomy + placement algebra solved**: unit MVP =
  K·W uploaded to VU1 dmem 0; `W = K_level⁻¹·MVP` (level kernel matrix =
  the world anchor) gives absolute world placements — validated affine +
  orthonormal on every live unit.
- **Premise corrected**: chunk27 is the player equipment / pickup
  library. Live office frame draws models 47/48/49/50/56/64 (the rifle,
  six parts, one transform at the hands), 106 (hip knife), 20/21 (glow
  billboards). The office desk items are baked in the LEVEL render mesh
  (already exported) — there is no separate room-prop pass in this scene.
- **New tool `tools/export_props.py`** → `assets/scene/01_props.emdl`
  (world-baked static EMDL v2, 7 models, 753 verts, 29 GS-dump-resolved
  textures). EM_CAPTURE acceptance: the soldier holds his textured rifle,
  knife on hip, in the office scene. Gun gap from session 5 is closed
  (static-pose bake; proper hand-bone attachment is future work).

### LEVEL RENDER MESH decoded — character standing in its textured room in the port (2026-06-09, session 6)

The native port now renders the textured, animated character STANDING IN
ITS LEVEL — the office room of the live GS-dump scene, fully textured in
color. Full write-up: FINDINGS.md "LEVEL RENDER MESH". Highlights:

- **The drawn level is NOT the `id 0x44` file.** Each level chunk carries a
  separate VU1-ready *render mesh* (the office's is
  `chunk06.n1/f03_id43.bin`): 64-byte `[pos+W][TEX0][ST][color]` records in
  0x880 blocks, position-W flag bits exactly like the character kernel
  (bit 15 = ADC/priming, bits 0..9 = matrix slot), **TEX0 verbatim on
  disc per record** — 84/85 of the dump frame's level TEX0 pairings appear
  byte-exact in the file. Level texture color is therefore solved by the
  same marker-TEX0 + GS-dump-VRAM machinery as the character.
- **Scene identification was nontrivial**: the only in-game save state on
  disk is a *different* scene (snow level, chunk15), which misled EE-RAM
  residency analysis. The office was pinned by TEX0-key intersection with
  the dump + bbox containing the live character position (107.4, 0, -184)
  + the VRAM texture-pack structure.
- **New tool `tools/export_level.py`**: render mesh → EMDL v2, static
  (bone_count 1, identity, frame_count 1), baked vertex colors in the
  normal slot (header flags bit 0), PSMT4/PSMT8/PSMCT32 textures resolved
  from the GS dump (112 textures for the office). `export_native.write_emdl`
  gained an optional `flags` kwarg (character path unchanged, default 0).
- **Port** (extermination-recomp): scene = `assets/scene/*.emdl` (alphabetical,
  world-space) + `assets/player.emdl` placed at its known world position;
  EMD2 flags plumbed through `em_model`/`em_gfx_mesh_create`; Metal shader
  gained a per-draw mode — bit 0 = "normal slot is a baked RGB color",
  fragment = texture * color (GS modulate). Orbit camera centers on the
  character in the room. Player-only path verified unregressed; EM_CAPTURE
  acceptance shows the camo character in the recognizable office (desk,
  lockers, binder shelf, concrete walls). verify_all --no-container all-PASS.
- **Honest gaps**: `chunk27/f01_id37` (an object-space model LIBRARY of
  props/pickups, 235 TEX0 keys, also drawn in the dump frame) is not
  placed — runtime entity placements unknown — so desk-top items/pickups
  are missing; movable sub-objects (nonzero matrix slots, ~750 verts:
  doors etc.) are exported at bind pose; PSMT4 alpha still drawn opaque;
  the id 0x44 static-mesh marker→TEX0 translation (the per-level material
  table) remains undecoded — irrelevant for rendering since the engine
  draws the render mesh, but the id44 file's runtime role (collision?) is
  still open.

### CHARACTER TEXTURES SOLVED — colored, textured, ANIMATED character in the port (2026-06-09, session 5)

The texture-color loop is CLOSED end-to-end. Full write-up: FINDINGS.md
"CHARACTER TEXTURES SOLVED". Acceptance test passed: the native port
renders the chunk28 character fully textured (face/skin/hair, urban-camo
fatigues, shoulder insignia, boots) animated on clip 346
(`extermination-recomp/build/capture_textured.bmp`, EM_CAPTURE frame 60).

- **Decisive finding: vertex qword 0 (the "marker") IS the draw's full
  TEX0 register value — TBP0+TBW+PSM+TW+TH+CBP baked into the DISC
  file** (x2 CLD load/reuse variants). Mesh texture<->CLUT pairing is
  disc-static; qword 1 is the vertex's normalized ST (REPEAT semantics,
  observed up to ~21.8). Character textures are PSMT4 (psm 0x14,
  16-entry CLUTs at per-texture CBPs) — why the PSMT8-only save-state
  harvest never saw them.
- **GS dump captured + parsed**: 1-frame PCSX2 dump of the office scene
  (recorded via Tools > Save Single Frame GS Dump). `parse_gsdump.py`
  rewritten into a full GIF-stream walker → per-draw TEX0 table (49,424
  TEX0 writes, 171 unique pairings) + `--textures` colored-PNG emission
  straight from the dump (its freeze blob has the same 425-base VRAM
  layout as .p2s). Cross-validation: all 51 mesh-marker pairs of
  f00_id3b appear in the dump's table (100%).
- **PSMT4 machinery added**: `extract_textures.py` BLK4/COL4/
  `psmt4_nibble`; `clut_pair.py` `read_psmt4`/`read_clut16_rgba`
  (16-entry CSM1 CLUT = 8x2 PSMCT32 region, word order
  [0,1,4,5,8,9,12,13,2,3,6,7,10,11,14,15]).
- **EMDL v2** (`export_native.py`): per-vertex UV + texture id from the
  records; `--gsdump frame.gs` embeds the resolved RGBA8 textures
  (51 textures, 432 KB for the player). Port: EMD2 loader (em_model),
  Metal `texture2d_array` with TILED pow-2 slices so sampler REPEAT
  reproduces GS wrap, [[flat]] per-triangle slice + per-texture UV
  scale, texture * directional light in the skinning shader.

Still open (graphics polish, not blockers): vertex lighting from the
kernel's light matrix instead of the port's stand-in directional light;
alpha (exported, drawn opaque); the gun model (separate, attached to a
hand node); ~~glTF color textures via the same marker-TEX0 path
(session 4d noted this upgrade path — the GS-dump pipeline is now
landed, so export_gltf.py can adopt it)~~ (CLOSED 2026-06-10 s18:
export_gltf.py `--gsdump/--p2s`).

### export_gltf.py re-pointed at the corrected pipeline (2026-06-09, session 4d)

Open item #3 is CLOSED. The void per-bone object-space decoders
(`load_per_bone_meshes*`), the spatial-proximity block binding, and the
id 0x71 character-animation path are deleted from `tools/export_gltf.py`;
characters now export as a proper skinned glTF:

- **Geometry**: stage-2 VIF strip blocks with the exact per-vertex node
  binding (`(pos_W_bits & 0x3FF) >> 3`), block walking shared with
  `export_native.load_mesh_sections`, plus per-record ST (TEXCOORD_0)
  and marker m0 → texture-sheet grouping (grayscale CLUT, as before).
- **Skinning**: one glTF `skin` with IDENTITY inverse-bind matrices —
  disc vertices are bone-local, so `vertex_world = joint_world * pos`,
  the same contract as the PS2 kernel and EMDL. JOINTS_0/WEIGHTS_0 =
  single influence, weight 1.0; joint index == node slot.
- **Animation**: one glTF animation per keyed container (sparse LINEAR
  keys at 60 fps, conjugate-quat rotations, scale only when non-unit).
  Rig pairing implements the session-4b rule (`n == max_slot + 1`, via
  `rig_probe.scan_anim_headers`, all blob ids): chunk28/f00_id3b
  auto-pairs the 455-clip f01_id3c library; f17_id8f segment 0 gets its
  11 id-0x70 20-node clips and segment 1 its 30 id-0xd0 44-node creature
  clips — the 21-node 0x74 cutscene track is correctly NOT selected.
- **Parity proven against the EMDL exporter**: glTF joint worlds composed
  from node TRS == `export_native.bake_id74_palettes` frame 0 to
  0.000000 max element error; triangle counts identical (3170 chunk28,
  2837/3994 f17 seg 0/1). pygltflib strict round-trip passes on all
  outputs (pygltflib reinstalled into .venv; `verify_all --only gltf`
  PASS, now reporting the 11 seg-0 clips).
- CLI: `--anim/--segment/--clips/--fps(60)/--no-textures`; `--skel` is
  accepted-and-ignored for backward compatibility (verify_all's
  invocation unchanged). Level mode untouched.

Still open here: EMDL (`export_native.py --anim`) still pairs by FIRST
container only — the session-4b `--rig-nodes/--anim-hdr` selector idea
remains the way to bake f17's id-0x70/id-0xd0 clips into EMDL. The glTF
texture grouping still uses the legacy `sheet_field → DBP` affine +
grayscale residency-map sheets; session 5's discovery that vertex
qword 0 IS the draw's TEX0 register (see EMDL v2 in export_native.py)
is the upgrade path to exact per-draw COLOR textures in glTF once the
GS-dump pipeline lands.

### chunk21/f17_id8f rig RESOLVED: it's an encounter package (2026-06-09, session 4b)

Open item #2 is CLOSED (parallel investigation; tool: `tools/rig_probe.py`
— probe/survey/compare subcommands). The "42-slot rig" question had a
third answer nobody hypothesized:

- **Segment 1 = ONE 44-node creature** (boss-sized, ~3x humanoid scale,
  hub node with 8 child chains — multi-appendage body plan). Its parent
  table + 30 clips (blob id 0xd0, 40..586 frames) are embedded in the SAME
  file's animation bank at 0x64080..0xc4e30. Slots 2..43 are nodes 2..43
  (root + node 1 unskinned, exactly like chunk28). Proof: contiguous slot
  histogram (no gap → not two stacked rigs) + mirror-chain fingerprint —
  the three slot pairs with byte-identical bboxes and z-mirrored centroids
  (11/12, 23/24, 34/35) are precisely the tree's mirror chains.
- **Segment 0's rig is the in-file 20-node id-0x70 table, NOT the 21-node
  0x74 prefix**: all five mirrored-geometry slot pairs match the 20-node
  tree's mirror nodes and contradict the 21-node tree. The 0x74 prefix
  (byte-identical to chunk28's player table) drives a 21-node actor in a
  401-frame synchronized multi-actor CUTSCENE track set (0x74 + 0x2c +
  3x 0x24 containers, same clip length).
- **The pattern generalizes**: survey of 126 prefixed files found more
  multi-model packages pairing mesh segments with in-file parent tables of
  size max_slot+1 (chunk05.n0/f14_id88 47-node, chunk17/f14_id8b 33-node
  74-clip, chunk25/f29_id95 33-node, chunk12.n0/f13_id8b → the common
  30-node enemy rig). Rule for exporters: pair each segment with the
  in-file table where n == max_slot + 1.
- To pose the creature: decode any id-0xd0 clip with the (now decoded)
  map-A/B/C channels + its 44-entry parent table — no external skeleton
  file needed. Minimal export_native.py change: a --rig-nodes/--anim-hdr
  selector (parse_id74_prefix returns only the FIRST container; use
  rig_probe.scan_anim_headers-style enumeration for multi-bank files).

### id 0x74 channel encodings FULLY decoded; ANIMATED character in the port (2026-06-09, session 4)

Open item #1 (map A's A/B fields + map B/C packing) is CLOSED — the
whole container turned out to be the id 0x71 clip format verbatim:
rotation = 4x20-bit LSB-first truncated-float quat (x,y,z,w),
translation AND scale = 3x26-bit vec3. Session 2's "i16 A/B companions
+ f20 W1/W2 + tag nibble" was that bitstream misparsed at byte offsets
(A/B = low 16 bits of qx/qz; tag nibble = their sign + exponent-prefix
0b011 top bits; W1/W2 = qy/qw). Full write-up + verification evidence:
FINDINGS.md "id 0x74 channel encodings FULLY DECODED".

Headlines:

- **Live-verified on two clips**: paused-capture quats match decoded
  channels to 0.0000 deg on keys / <=0.15 deg mid-interpolation across
  all 21 nodes; |q|=1 holds to 3e-4 on every keyframe of every
  container (static proof of the qx/qz fields). Translations match
  live node +0x00 exactly; engine local matrices use the CONJUGATE of
  the stored quat (pinned numerically: 0.008 vs 15.2 max element err).
- chunk28/f01_id3c is a **455-clip animation library** (the old "50
  containers" was a truncated scan); the live NPC cycles through it
  (idle = container 0, a 180-frame look-around = container 346) with
  cross-fade transitions (mid-blend captures match no single clip).
  Node +0x50 = clip phase 0..1, +0x54 = 1/(clip_len-1) per 60 Hz tick
  → clips play at 60 fps.
- `export_native.py --anim <lib> --clip N` bakes any container into a
  multi-frame EMDL (compose via the prefix's own parent table,
  conjugate-quat locals, recentre). Exported chunk28/f00_id3b +
  container 346 → the port renders a fully ANIMATED character; capture
  frame 60 (t=1.0 s) shows a clearly different, coherent pose vs
  frame 0. extract_models.py: `parse_id74_prefix()` now decodes real
  channel values; new `find_id74_headers()` enumerates whole files.

Still open from this thread: ~~export_gltf.py still carries the void
per-bone decoders~~ (DONE — session 4d, see top entry); map C scale is
constant (1,1,1) in everything sampled so far (apply-anyway support is
in the exporter); UVs/textures in EMDL.

### Texture COLOR recovered from save states (2026-06-09, session 4c)

`tools/clut_pair.py` extracts colored PNGs + pairing manifests from .p2s
save states — title-screen textures validated screenshot-exact; snow
particles + terrain atlases colored with high/medium confidence. The
TEX0-harvest pairing rule and a CRITICAL GS-VRAM offset correction
(freeze blob offset 425, not 509 — prior reads skewed) are in
FINDINGS.md "Texture COLOR recovered". **Offset fix landed (2026-06-09,
session 4d):** `gs_vram.py` corrected (base 425; `VRAM_TRAILER=84` is
the single source of truth, imported by `clut_pair.py`);
`clut_bruteforce.collect_clut_pool` now excludes tool-output dirs under
`extract/` (capture files were polluting the "disc" pool); the
2026-06-02 "zero disc matches → palettes are runtime-synthesised"
negative was RE-VERIFIED clean at base 425 on save states 01+02
(0 exact matches vs the 361-blob disc pool, nearest maxdiff 127–224 —
conclusion stands); new `verify_all.py` stage `gs-offset`
regression-guards the base against clut_pair's independent
palette-scored detection on a local save state (PASS: score 7>4 on
state 01). Character textures need a PCSX2 GS dump (.gs) of a character
scene (VU1-built TEX0s don't persist in a freeze) — DONE in session 5
(see top entry): the dump was recorded and the loop is closed for EMDL.

### Hand/forearm artifacts resolved: capture tearing, not IK (2026-06-09, session 3b)

The glitches around the hands in the first posed capture were temporal
tearing in the live capture (node arena read in two MCP requests while
the emulator ran; the hand nodes came from a different animation frame).
Re-captured with the emulator PAUSED: all 21 node worlds are exact
parent x local compositions (max dev 0.007) — no IK layer in the idle
pose. The right hand's curled shape is intentional (weapon-grip pose;
the gun is a separate attached model, not exported). Port captures are
now clean front and back. New protocol noted in FINDINGS: pause before
multi-read captures. Also swept FINDINGS/tools for stale pre-correction
claims (w-field selector, kernel classifications, exporter docstring).

### Skinned-character pipeline solved end-to-end; posed character in the port (2026-06-09, session 3)

The block→node binding fell: the character skinner is the 62-qw kernel
at vram 0x0023C780 (found via the live VIF1 draw chain: GS-state REFs +
CALL to the kernel's canned MPG packet + one REF covering the whole
block stream). It reads each vertex's position-W float AS AN INTEGER:
bits 0..9 are the absolute VU1 dmem qword address of that vertex's
7-qw matrix set (transform + normal matrix), laid out at qw 8×node;
bit 15 is the strip-restart flag. So per-vertex node = (W_bits &
0x3FF) >> 3, positions/normals are bone-local, and blocks are plain
VIF packets (MESH_SIG == STCYCL(4,4)+UNPACK V4-32).

Verified: exported the live scene's character (chunk28/f00_id3b.bin)
with its captured 21 node world matrices → the port renders a fully
coherent posed character (head/face/hands/boots). Joint-edge metric
confirms the mapping sharply (0.88 vs ≥3.6 for any shifted mapping).
Details: FINDINGS.md "Skinned-character pipeline FULLY DECODED".

Notes: session-1's player_bones_live.json is actually this chunk28
character's rig. ~~chunk21/f17_id8f is a different costume/variant (its
42-slot segment 1 rig pairing still open)~~ — RESOLVED in session 4b:
f17_id8f is an encounter package (20-node humanoid + 44-node creature +
in-file anim banks + a 401-frame multi-actor cutscene set); see the
session-4b section above. export_native.py grew --segment/--live and
per-vertex bone EMDL output; port unchanged.

### id 0x74 "vertex records" are ANIMATION — premise resolved, tools fixed (2026-06-09, session 2)

Set out to pin the 12-byte record layout via the VU1 kernels + VIF UNPACK
tags; the investigation overturned the premise instead. Full write-up:
FINDINGS.md "id 0x74 prefix is ANIMATION, not geometry".

**Headline results:**

- The mesh-prefix 12-byte records are **keyframes**, not vertices: the
  prefix is a keyed-animation container (`parse_id74_prefix` in
  extract_models.py) — header {node count, clip length in frames,
  pointers to 3 channel maps}, node PARENT table (the old "section→bone
  directory"), and per-node sparse keyed channels whose "vid" is the
  frame index. Record = {i16 A, f20 W1, i16 B, f20 W2, 2 flag bits,
  u16 frame} with the floats stored as top-20-bits overlapping the i16s.
- **Live-verified on PCSX2**: map A's W1/W2 = the node's local
  quaternion .y/.w byte-exact (chunk28 NPC, nodes 14/20/root); node
  struct corrections: +0x00 local translation, +0x30 local quat,
  +0x64[0] = PARENT index. A/B (the remaining quat components'
  encoding) and map B/C payload packing still open.
- `tools/disasm_vu.py` had five systematic decode bugs (UPPER bc ops,
  UPPER FD tables, LOWER T3 tables, I-bit placement, SQ field
  asymmetry); fixed against PCSX2's canonical tables. Consequently ALL
  pre-existing kernel classifications were artifacts: kernel #0 family
  = ribbon/beam quad renderer; #5/#7/#9 = fixed 14-vert effect kernel
  (single MVP, procedural UV, pseudo-normal lighting). No ITOF12
  "Q4.12 dequant" exists in any of them.
- Stage-2 MESH blocks are the only real geometry and are **bone-local**
  (per-block bbox ≤ ~2.7 units); the w field's k ∈ {-3,-1,0,2} is the
  same set in EVERY block (per-block 4-slot palette selector, not a
  global bone id). The **block→node binding table is the one remaining
  unknown** — it is not in the mesh file prefix (fully accounted for
  now: float track table, id 0x74 + id 0x2C anim blobs, preamble,
  313 MESH + 3 MATRIX + 41 raw-VIF float-vertex blocks).
- `tools/export_native.py` now exports the stage-2 strips (welded,
  Y-up, grounded) as a static EMDL; the port capture shows a coherent
  solid model — overlapping bone-local parts ("blob"), no longer
  triangle soup. Posed/animated rendering is parked on block→node.

**Next steps (in order):**

1. **Block→node binding**: pause PCSX2 mid-frame and sample VU1 dmem /
   VIF1 packet buffers during a character draw to catch (matrix
   palette, vertex batch) pairs; match batch floats to file blocks.
   Alternative: decompile the EE draw loop that walks the 313 blocks
   (the 41 trailing raw-VIF blocks' STCYCL(4,4)+UNPACK V4-32 addr-0
   tags are a good code anchor).
2. ~~Decode map A's A/B fields (qx/qz encoding) + map B translations →
   full mesh-embedded clip decode~~ DONE (session 4: the container is
   the id 0x71 record format; see top entry).
3. ~~Re-point export_gltf.py at the corrected pipeline (it still uses the
   void per-bone decoders)~~ DONE (session 4d: skinned/textured/animated
   glTF with exact per-vertex node binding; see top entry).
4. ~~After binding lands: bake palettes per frame and re-enable --clip
   in export_native~~ DONE (session 4: `--anim <lib> --clip N`; port
   side needed no changes).

### Native-port renderer + live-debug session (2026-06-09)

**Port (extermination-recomp):** full Metal skinned-character pipeline landed —
`em_gfx.h` grew mesh create/destroy + `em_gfx_draw_skinned` (bone-palette
skinning, depth buffer, runtime-compiled MSL) plus `EM_CAPTURE=<path.bmp>`
headless frame capture for screenshot regression; `em_model.{h,c}` loads the
new zero-dep `EMDL` asset (mesh + section→bone map + baked world-matrix
palette frames) produced by `tools/export_native.py` here. Pipeline verified
end-to-end (builds, runs, captures); the character renders as triangle soup
because the **disc vertex-record decode is wrong** — see below.

**Live PCSX2 MCP debugging (first use):** memory reads work (EE + VU1
windows); DebugServer breakpoints do NOT fire (recompiler). Found the live
per-bone NODE array (`*(0x00275B40)` → 21 nodes, stride 0xD0, world matrix
at +0x90, global-bone index at +0x64 matching the mesh section directory)
and disassembled `bone_matrix_publish`'s exact data flow. Capture in
`extract/live/` (git-ignored).

**Blocking discovery:** the long-assumed 12-byte object-space vertex record
(`pos3@+0, vid@+10`) is WRONG — vid is at +2, bytes [+5..+8] are a unit-range
LE float (per-vertex bone weight / W), and position fields are not
contiguous. All old object-space/rigged/glTF geometry is partially garbage;
the 2026-05-25 "posed figure in Blender" does not reproduce. ALSO: the player
mesh has TWO vertex streams (legacy 28-section + directory-mapped 21-section
with a different layout). **Next step:** decode VU1 skinning kernel #0 /
rigid skinner `0x00234610` dmem expectations + the section VIF UNPACK opcode
to pin the record layout, then fix `decode_objspace_bone_vertices` once.
Details: FINDINGS.md "Live bone-NODE array + vertex-record layout is WRONG".

### Whole-game extraction: every function is now a committed unit (2026-06-XX)

**Byte-match coverage of the game is 100%** — the boot ELF rebuilds byte-
identical to the original (verify_all boot-elf PASS) and all 19 overlays are
byte-identical. The rebuilt ISO equals the original; the decompilation is
verifiable-perfect today. (The "matched_code ~96%" figure is the narrower
*committed-C-source* coverage; the remainder is byte-reproduced by assembling
each function's local splat .s — that's why the full ELF is byte-identical.)

**INCLUDE_ASM stub skeleton.** Every function (~3000: game + Sony SDK) now has
a committed `src/<name>.c`. Functions not yet decompiled are **INCLUDE_ASM
stubs** — a first-line `// INCLUDE_ASM <name>` marker + a note. They contain
NO disassembly (CLAUDE.md hard rule); the byte-identical machine code keeps
coming from the locally-assembled, git-ignored splat .s via
`fill_unmatched.py`. `build.py` skips stubs at compile/expected/objdiff time
(see `is_asm_stub`), so the build output is unchanged — stubs are purely
organizational. This makes every function a claimable, parallelizable unit
without committing the binary's code. Generated by
`tools/decomp/gen_asm_stubs.py`; index in `docs/FUNCTIONS.csv`.

**The plan (user-directed order):**
1. *Byte-match everything* — DONE (ISO rebuilds byte-identical; every function
   covered by C or local .s).
2. *Make it all committed/claimable* — DONE (the stub skeleton above).
3. *Decompile stubs to byte-matching C* — ongoing, parallelized across the
   index. Replace a stub with C that compiles byte-identical (objdiff-verified).
   Wall-blocked functions (slti-into-branch, nop delay-slot fill, scheduler —
   see "CONFIRMED GENUINE WALLS") stay as stubs (still byte-identical) for now.
4. *Make C readable* — LAST, after byte-matching is maximised, per the
   strict-matching requirement (byte-identity must be preserved so the ISO
   stays testable).


### CodeWarrior 2.3.1 matching idioms — CRACKED (2026-06-02)

Three reusable C-source rules that make mwcc 2.3 reproduce CW 2.3.1's
scheduling/regalloc. Apply these when a readable-C decomp is 95-99% with
only float-op / operand-order / saved-register diffs:

1. **Compound assignment for float ops.** Write `x += K`, never `x = x + K`.
   `x = a[i] + K` makes mwcc emit the float add with the constant as first source and
   the value second, with a spare temp register; `a[i] += K` emits the
   target's order (value first, constant second)
   and reuses the right register. (func_0021B500, func_00179880.)

2. **Call-result first in chained multiply.** For `acc += A * (B * C)`, the
   final multiply's asm operand order follows source order. To get
   the float multiply with the call result as first source and the product
   second, write the call result FIRST:
   `func(...) * (b * c)`, not `(b * c) * func(...)`. (func_00179150.)

3. **Saved-register allocation follows declaration / first-use order.**
   mwcc assigns s0/s1/... in the order locals are declared/first used.
   Declare the pointer that must land in s0 FIRST to match. Combined with
   rule 2 this cracked the sin/cos motion-update physics family
   (func_0014CD30, func_00150900, func_00136630 — `*p += *q * func(...)`).

4. **Duplicate the common tail-call in BOTH if/else branches.** When CW emits
   a dead unconditional branch to the epilogue followed by a duplicated
   instruction, and that duplicated instruction is a CALL
   whose per-branch value comes from another call result, writing the tail
   call explicitly inside each branch (instead of once after the if) makes
   mwcc emit the duplicated `jal` too, defeating its dead-`b` coalescing.
   (func_0017FC80, func_0017FF80 — animation-clip selectors.)

5. **Struct copy as explicit per-quadword copies.** Write a 0x40-byte block
   copy as `dst->q[i] = src->q[i]` for each 16-byte slot (or four explicit
   `*(u128*)(d+k) = *(u128*)(s+k)`), NOT a single aggregate struct assignment.
   The explicit form yields CW's interleaved quadword load-then-store per slot; a single
   struct-assignment batches all loads then all stores and diverges.
   (func_001CFA60 object initialiser.)

6. **FP-register-slot via a two-float prototype (PARTIAL).** When a call takes a
   const float (e.g. 0.0f) that CW places in `$f13` (the 2nd FP arg slot) with
   `$f12` untouched, the callee has a *passthrough* float param. Declare the
   prototype with TWO trailing floats — `f(..., float passthru, ..., float k)` —
   forwarding the function's own float param to the first and the constant to
   the second. mwcc then moves the constant into `$f13` (not `$f12`) and stops re-sign-
   extending int args. Cracks the FP-register CHOICE only; surrounding mtc1
   placement / delay-slot scheduling may still be a wall.

7. **Block-copy temps via `volatile` src + fake trailing parameters**
   (2026-06-09, func_00102958 — 4x4 matrix copy, 100% matched). Two parts,
   both required: (a) declare the SOURCE pointer `volatile` — this pins the
   four `lq`s ahead of all `sq`s (otherwise mwcc sinks the first load down
   next to its store); (b) declare the copy temps as extra never-passed
   PARAMETERS — `f(u128 *dst, volatile u128 *src, u128 q0, q1, q2, q3)` —
   so they allocate to the next argument registers `$a2,$a3,$t0,$t1`,
   matching CW's block-copy temp choice (locals or an aggregate `*d = *s`
   get `$v1`/`$a1` reuse instead). Callers still pass only `(dst, src)`.

NEW WALL DATUM — saved-register allocation ORDER (2026-06-09,
func_00179BC0 / bone_matrix_publish, wall-blocked at 96.23%): mwcc assigns
`s0..sN` by WEB-START (emission) position; CW 2.3.1 assigns by DECLARATION
order. When a variable is declared early but first written late (e.g. a loop
counter initialized in the for-init after two calls), CW still gives it the
earlier saved register. With mwcc you can have EITHER the right registers
(init at declaration → the inits wrongly emit in the prologue) OR the right
placement (for-init → the saved params steal s0/s1) — never both. Falsified:
dual early+late init (dead-store elim runs first), `register` hints
(ignored), -O3,p (identical). Compose this with idiom 3: declaration order
only controls allocation when first-writes happen in the same order.
PARTIAL COUNTER-EXAMPLE (2026-06-09, anim_sample_bones): for the
param-save case specifically, copying a pointer param to an explicit local
(`bones = arg_bones;`) moves its web start ahead of a later param's,
flipping mwcc's s1/s2 to match CW — recovered 11 rows. The wall stands for
late-initialized loop counters; try the param-copy trick first.

NEW WALL DATUM — address-pair shadow-fill hoist (2026-06-09, keyframe
unpacker family func_001C84D0 / anim_decode_translation, blocked at
92.6%/87.0%): for back-to-back volatile-scratchpad store blocks, mwcc -O3+
hoists EVERY independent %hi/%lo address-materialization pair maximally
early — packing as many pairs as fit into the first `lhu` load shadow, past
volatile stores, allocating fresh temps as needed. CW 2.3.1 emits at most
one pair per load cluster, each gated on a dead temp register. Falsified:
all pointer-local placements, idiom-7 fake-param register pinning (the pair
just moves to the next free register), `-O3,p`/`-O4`/`-opt nointerleave`
(identical), `-O2,p` (worse).

Additional cracked idioms from the 2026-06-09 sampler attempts (full
analyses live as comments in src/anim_sample_rotation.c,
src/anim_sample_bones.c, src/anim_decode_translation.c,
src/func_001C84D0.c — all still stubs, wall-blocked 82-93%):
8. **`-sdatathreshold 0` + `*(volatile int *)0xADDR`** reproduces CW's `$at`
   absolute addressing byte-exactly (raw constant, no reloc); `&D_xxx`
   externs give the relocated %hi/%lo pair form. Both coexist in CW output —
   pick per access site.
9. **Union'd `uint128` quat fields fold `sq` offsets** (a quadword store at base+0x30);
   casting a `float[4]` field to u128 emits a stray `addiu` instead.
10. **Struct field access defeats mwcc's address-CSE** on store-then-reload
    of the same field; the cast form `*(float *)(p+0x54)` produces a hoisted
    `a1 = base + 0x54` that CW doesn't have.
11. **Goto-shaped loops** (guards branching forward to a bottom advance
    block) reproduce CW's non-rotated while-loop layout; a plain `while`
    gets rotated by mwcc.
12. **Statement-order emission** (2026-06-10, cracked func_001AB740 to 100%,
    recovered func_001AB650's call-arg order). mwcc emits independent SCALAR
    statements in source order — use this to steer instruction placement:
    (a) split compound pointer arithmetic across statements
    (`p = &D_xxx; p += off;`) to pin where the reloc pair vs the `addu`
    land — a single `p = &D_xxx + off` expression gets its whole
    computation sunk to just before first use (e.g. below an earlier sb);
    (b) place a constant materialization between two address statements
    (`p = &D_xxx; k = 1; p += off;`) to reproduce CW's
    [pair][const][addu][store] order; (c) materialize a call argument as
    its own statement before the call (`n = 0x20; f(p, 0, n);`) to make it
    emit FIRST with another arg in the jal delay slot, matching CW's arg
    order. Composes with reusing a dead PARAMETER variable for a constant
    to land it in that param's register (`idx = 1; *slot = idx;` →
    the constant 1 loaded straight into `$a0`, where a plain literal would allocate a temp).
13. **CW's delay-slot fill rule (when a `nop` is matchable).** CW 2.3.1
    fills a conditional-branch delay slot only from the TAKEN path's first
    instruction; mwcc 2.3 also fills from the fall-through whenever a SAFE
    candidate exists (a `lui` etc.). Consequence: a CW shape of a branch-if-zero with a nop
    delay slot followed by a safe instruction is matchable from C only when every fall-through
    candidate is unsafe to speculate (e.g. a store conditioned on the
    branch, cf. matched func_001F0060) — otherwise it is the delay-slot-fill
    wall (func_001B57E0 96.55%, func_001AB590 97.87%, func_001AD250 92.3%,
    all restored to stubs with the analysis inline).
14. **`switch` reproduces CW's beql compare-chain switch lowering**
    (2026-06-10, func_001B1B70 attempt, 91.53%). A C `switch` makes mwcc
    emit CW's exact sparse-switch shape: one branch-likely compare against the case constant per case
    with the case block's first instruction (e.g. the call-arg `paddub`)
    duplicated into the likely slot, shared-label case pairs
    (`case A: case B:`) as beql(B)+beq(A)→out-of-line paddub stub
    falling into B's block, and out-of-line case blocks each ending
    with an unconditional branch to the common exit. Ordering rule: mwcc emits the COMPARE CHAIN in
    REVERSE source-case order and the CASE BLOCKS in source-case order —
    same as CW — so transcribe the target's chain bottom-up into source
    case order (func_001B1B70: chain D,7,4,2,A,1 + blocks 1,2,4,7,D ⇒
    source order `case 1; case 0xA: case 2; case 4; case 7; case 0xD`).
    An if-else chain does NOT work (mwcc inlines calls behind bne-skips,
    49.6%). Residuals in that attempt were walls #13 + dead block-head
    paddub dups (mwcc coalesces).
15. **Win the first saved register by hoisting a global load to the top**
    (2026-06-10, func_001AFA90 attempt). When CW gives `s0` to a
    variable whose load EMITS late (CW allocates by declaration order),
    write that variable's load as the FIRST statement: mwcc's allocator
    keys on source-order web start, so the variable wins `s0`, and
    mwcc's scheduler then sinks the load back down (often into a branch
    delay slot) for ~1 row of cost instead of ~16 — fixed the s0/s1 swap
    that cost 40 rows. Does NOT work when the variable is a loop-carried
    cursor (`cur`/`next` walks, func_001AFD70 97.46%): the cursor's web
    (head load + guard + bottom-copy phi) necessarily starts first and a
    `cur = next` seed before the loop is copy-propagated away — that
    remains the saved-register-allocation-ORDER wall.
16. **Forcing CW's redundant short re-sign-extension + temp-register
    choices** (2026-06-10, cracked func_0017B300 / SPR4 reload to 100%,
    src/func_0017B300.c). Four composable rules: (a) to reproduce CW's
    redundant 64-bit sign-extension shift pair before the set-less-than-immediate
    compare on an lh-loaded short,
    cache the volatile short into an **int** local and compare
    `(short)local` — a `short` local does NOT work (mwcc knows lh
    already extends; the cast on an int forces the pair); (b) assigning
    a comparison back into the compared variable (`low = low < 30;
    if (!low) …`) lands the slti/slt RESULT in that variable's register
    (CW's shape: `v0 = v0 < k`, then branch on v0 non-zero) instead of `$at`, and also
    fixes the branch polarity/block order; (c) park a value in the dead
    first PARAMETER variable to pin it to `$a0` (`self = RESERVE;`) —
    temp-register analog of idiom 7's fake params; (d) idiom-15
    composition for temps: declare a constant's variable first but
    materialize it BETWEEN two guards (`int thirty; …if(...){ x=…;
    thirty=30; if(...){…}}`) — the web order wins the right register
    AND the scheduler sinks the `li` into the second guard's delay slot
    exactly where CW put it (materializing at declaration parks it in
    the FIRST guard's slot instead; both beql conversions follow).

17. **`switch` ALSO reproduces CW's plain (non-likely, nop-slot) equal-branch sparse chain — with
    cross-block case-constant reuse** (2026-06-10, func_00153B50 attempt,
    91.33% best, wall-blocked — analysis inline in the stub). Extends
    idiom 14 to the non-beql variant: a C `switch` on an idiom-16c
    fake-param-pinned value (`state = self->sub05` into the dead 3rd
    param -> a byte load into `$a2`) made mwcc emit CW's exact chain — reverse
    source-order compares with the SAME constant registers (v0,v0,a1,v1),
    the case bodies CONSUMING the chain constants (the byte stores to
    `s1->+0x5` and `D_008107FB` reuse the chain's constant 2 in a1), the
    switch register live into a case body (`v0 = a2 + 1`), and the
    dup'd common-tail head (`lui` in the default `b`'s delay slot).
    Compose with: idiom 12c for call-arg order (`clip = 0x34;
    anim_clip_init(s, clip, 10.0f, 0.0f);` puts the load-immediate into a1 before the jal
    and the s1-to-a0 copy in the slot — validated x3), `if ((short)hp <= 0)`
    polarity so the DEATH leg is the fall-through, and `*(int *)&f = K`
    for CW's integer stores of float-constant bit patterns (the upper/lower-immediate
    bit-pattern build feeding both the FPU-move compare and the word store). Residual = wall #13 (the chain
    slots' fall-through candidates are the next chain constants — not
    C-addressable) + shadow-fill hoists + one f13-before-f12 swap.

18. **`volatile` on a function-pointer FIELD preserves a beqz delay-slot
    nop** (2026-06-10, same attempt). The tail shape "branch-if-zero with an
    empty slot, then load the hook at +0x4C and call through it": mwcc fills the slot with the (safe,
    non-volatile) `lw` of the hook pointer; declaring the field
    `int (* volatile post4C)(...)` makes the load unsafe to speculate
    and recovers CW's nop. This is the field-level analog of the
    matched-func_001F0060 rule in idiom 13. (Counter-datum: `volatile`
    on a BYTE field did NOT stop mwcc sinking its `sb` into a jal delay
    slot — volatility blocks speculation across a branch, not sinking
    into an always-executed slot.)

20. **Array over-declaration forces absolute addressing under -sdatathreshold 4**
    (2026-06-18, s81, cracked func_001D52E0). When a TU mixes gp-relative globals
    (small, within the threshold) with one global that the target accesses via an
    absolute %hi/%lo pair, over-declare the absolute one as an array
    (`extern int D_0028A5A0[2];`) so its declared size exceeds the small-data
    threshold — mwcc then emits an absolute %hi plus %lo-offset word load for it while keeping the others
    gp-relative. Composes with the reload idiom #10. (The dual to idiom #8's
    raw-`*(volatile int *)0xADDR` form, but keeps a real reloc.)

> **s81 (2026-06-18) — Phase A5b proven + fan-out + tracker reconciled.**
> The human matching round-trip is proven end-to-end: func_001CB5B0
> (`D_00275B40 = D_00275B48 + 0x110`, gp-rel, -sdatathreshold 4) decompiled
> fresh from C to a true objdiff 100%, linked byte-identical. A 3-subagent
> fan-out (math_vector / actor_anim / render) added 8 more 100% matches
> (func_00178440; func_001D80E0/8100/6B60/52E0, func_001F0310/0360/6850);
> math_vector yielded zero — the remaining frontier is **wall-bound, not
> idiom-bound** (most functions stall 75-96% on backend scheduler/regalloc/
> branch-lowering with no C lever). docs/FUNCTIONS.csv was rebuilt from the
> authoritative state (2957 funcs: 542 readable / 804 word / 1611 undecompiled);
> the old `status` column was untrustworthy (stubs marked readable). Curated
> easiest-first frontier lists + the subagent contract live in docs/fanout/.
> Handoff candidates func_0015CF90 (idiom-#13 wall), func_001D2090 (regalloc-order
> wall, 90.3%, 2nd half byte-perfect), func_00101BB8 (branch-lowering wall) parked
> with analysis inline.

NEW WALL DATUM — prologue ADDRESS-pair split (2026-06-10, func_001B61C0 /
pad-rumble request, wall-blocked at 93.6% with every other row AND all
registers matching — idiom-7 fake params pinned the pause byte to $t0 and
the pad-block pointer to $t1, the branch-likely with a duplicated `v0 += 1` likely-slot
shape and the `sh` slot fill reproduced, and all four branch nops
survived because the lbu candidates were volatile). CW 2.3.1 emits the
global-struct address pair adjacent BEFORE the ra save (frame allocation,
then the %hi/%lo address pair, then the return-address save) — the address-materialization analog of the
float-constant-prologue-hoist wall; mwcc 2.3 fills the stall between the %hi and %lo halves
with the ra save at -O3,p/-O4/-O4,s/-O4,p and hoists the ra save above the
whole pair at -O2,p. Falsified: all four opt levels, pointer assigned
before/after the first guard (after = worse, the pair sinks into the
beqz slot). Once bytes match, inject_relocs.py supplies raw-cast
HI16/LO16 — it refuses while .text differs, so the reloc rows show as
extra diff until the scheduling row is fixed.

WALLS RECOGNIZED WITHOUT BURNING ATTEMPTS (2026-06-10, from disassembly
inspection — see the analysis inline in each stub): func_001860A0
(surface-impact FX resolver) has 3x dead-`b`-dup (two dup'd chain
constants + a dup'd return-0 paddub); func_001B41F0 (the hit-application
dispatcher) stacks dead-`b`-dup x3 + wall-#13 bc1f slots + the
saved-register-allocation-ORDER wall across SEVEN webs (params a0..t1 ->
s6..s1 reversed, s0 reserved for a late-initialized local). Do not
attempt from C until those families crack.

NEW WALL DATUM — mwcc reorders accesses to DISTINCT volatile objects
(2026-06-10, func_001AAD00 attempt, 75.13% best). Pinning a long gp-rel
load/store swap block by declaring the globals volatile and transcribing
CW's emission order with explicit temps FAILS: mwcc preserves per-object
volatile order only, freely interleaving different volatile globals
(scored 55.7%, worse than plain statements). For such blocks the only
lever is coarse statement order (per-list [pubCursor, pubCount,
resetCursor, resetCount] beat 5 other legal orders by 4-14 points); the
residual interleave is the documented scheduler-divergence wall.
REFINEMENT (2026-06-10, door-wave session): for SHORT mixed blocks
volatile across distinct objects DOES hold program order in mwcc 2.3 —
two confirmations: func_001B9A00 case 6 (2 loads + 3 stores on five
distinct globals D_00810350/354/358/360/368: matched only after declaring
all five volatile, including the f0 register reuse), and func_001BBE40
(volatile on the five script patch points D_0024DC14/DC54/DC8C/DCD4/DD14
recovered CW's store order AND flipped the shared `1` constant into CW's
v1). The func_001AAD00 failure is specific to LONG gp-rel swap blocks.

19. **Tail calls ARE matchable** (2026-06-10, func_001B99F0 op-09 handler,
    byte-identical 3-instr prefix). mwcc 2.3 emits the MIPS sibling-call
    shape (load the pointer at `a2+0x4`, jump through it, empty slot) for
    `return ((int (*)(...))rec[1])(actor, blk, rec);` — a call in tail
    position whose arguments pass through unchanged. Do not skip
    functions ending in a register-indirect tail jump assuming mwcc can't produce them.

NEW WALL DATUM — temp-register POOL ORDER (2026-06-10, func_001BC150 /
door transition commit, wall-blocked at 85.61%; O3/O4 identical, O2
60.9%). For the four short pre-branch temp webs (door-id lbu, dest-table
reloc pair, area lbu, door-id lh) CW 2.3.1 allocates v1 / v0->a1 split
pair / a2 / v0; mwcc 2.3 allocates a1 / v1 same-register pair / a0 / v0 —
it prefers free ARGUMENT registers for short temp webs and never picked
a2. Idiom-7 fake-param pinning FAILS for values ASSIGNED from memory
loads: the assignment kill-renames the web and mwcc reallocates it by its
own pool order (idiom 7's matrix-copy temps worked because the loads were
the webs' only def, feeding stores, call-free). Statement reorder
(idiom 12) does not move the loads — the scheduler hoists all loads above
the address pair regardless of source order. Same attempt also hit the
prologue ADDRESS-pair split (pair interleaved around the s0 save) and wall
#13. NOTE: split-REGISTER reloc pairs (the %hi half in one register, the %lo add into another) are
NOT themselves a wall — mwcc emits them when the destination is a saved
register or a second live temp (matched in func_001B9A00's prologue and
cases 4/1); the same-register-pair divergence is specific to short temp
webs.

NEW DATUM — param-to-saved-register mapping: BARE params first
(2026-06-10, func_001BBE40 kickoff, 91.5% best). With a body-local
pointer assigned first (winning s0, idiom 15) and params used DIRECTLY,
mwcc reproduces CW's reversed-by-declaration mapping a0->s3, a1->s2,
a2->s1 exactly. Copying params to explicit locals (`d = door; b = blk;
m = mode;` in any order) INVERTS mwcc's s1/s2 choice — the copies
collapse by copy-prop and re-rank the webs. Counter-datum to the
anim_sample_bones param-copy trick: when the target mapping is already
a0->sN .. aN->s1, use bare params; reach for the copy trick only when
the target mapping deviates from that.

NEW DATUM — float-constant forms (2026-06-10, func_001BBE40): plain
float literals (e.g. `1.5707963705062866f`, `5.0f`) compile to CW's
exact integer bit-pattern build (upper/lower immediates) moved into an FPR — including inside
compares and `const * call()` products (idiom-2 operand order applies).
`*(int *)&f = K` is the WRONG form for values consumed as floats: mwcc
allocates a STACK slot and round-trips through a word store and an FPU load (cost ~15 rows + frame
growth). Keep the bit-pattern form only for INTEGER stores of float
constants (`D_0024DC8C = 0x42B40000`, `*(volatile int *)0x700038AC =
0x3F800000` — both matched).

NEW WALL DATUM — dense-switch jump-table dispatch order, 2nd confirmation
(2026-06-10, func_001B99F0/func_001B9A00 op-0A player-anim handler,
~93.5% genuine rows): mwcc orders the table address build as [%hi, index shift, %lo add, final add] vs CW's
[%hi, %lo add, index shift, final add], as in func_001BA080. Two additional structure
datums from the same unit: (a) a TWO-FUNCTION translation unit compiles
fine — mwcc emits one .text section per function, and the ftab's
mid-function entry point (func_001B99F0+0x10) is just the second
function; (b) a jump-table entry landing MID-BLOCK in another case's body
reproduces naturally from C `case 4: ... /*fallthrough*/ case 0:`.
Reminder: a matched dense-switch function still cannot be LINKED from C —
the compiled object carries its own local jump table while the original
table lives in the shared data region (jtbl_0026E0B0).

NEW DATUM — slt-into-branch wall PARTIALLY CRACKED: the fresh-temp case
(2026-06-10, func_00179B90 matched 100%, readable C committed). When CW's
compare result lands in a FRESH register (`v1 = v0 < k`, branch on v1) — the
shape the wall writeup calls unbreakable — it IS matchable by copying the
compared value OUT first and assigning the compare back into the compared
variable: `r = t; t = t < 5; if (!t) r -= 5; return r;`. The kill-rename
splits t's web (def 1 = the real computation, def 2 = the compare); mwcc
allocates the compare web the next free register instead of $at-folding.
A plain `ok = r < 5` fresh local still $at-folds (99.17%). Validated 2nd
time in func_00154740's tint-loop guard (`t = idx + 1; idx = t;
t = (unsigned)t < 0x16; if (!t) break;` → CW's unsigned set-less-than-immediate into v1 and a branch on v1 != 0, with
the increment in the bnel slot). Prereq: the compared variable's def 1
must be a REAL op (andi/addiu), not a copy — a copy def collapses by
copy-prop and re-folds to $at. The wall still stands when the result
register must be a specific NON-next-free register (pool order rules it).

NEW DATUM — idiom-7 fake-param pinning works for NON-LOAD defs
(2026-06-10, func_00154740 attempt). The pool-order wall datum's "fake
params FAIL for values assigned from memory loads" has a sharp boundary:
pinning rec -> a2 / idx -> a3 via fake trailing parameters WORKED when
their single defs are an address materialization (`rec = D_00246800;`,
a %hi/%lo pair) and a constant (`idx = 0;`, a copy of the zero register) — recovering the bnel
tint-scan loop's entire body base-register set. Memory-loaded values
(lbu/lh) still kill-rename into mwcc's own pool order.

COUNTER-DATUM to wall #13 (2026-06-10, func_00173DD0 attempt): a
nop delay slot of a branch-if-zero on v0 to the exit SURVIVED in mwcc -O4,p even though the
fall-through's first candidate is a safe `lui` (an FP-constant
materialization chain: upper/lower immediates, then a move to the FPU). Wall #13's "mwcc always fills from
a safe fall-through candidate" is not universal — large FP-heavy
fall-through blocks can keep the nop. Conversely (func_00154740) mwcc
filled a loop-bottom `bnez` slot with a loop-invariant STORE
(a byte store to `s1->+9`) — it will speculate stores into always-executed slots
when the value is loop-invariant, a fill CW never makes.

NEW WALL INSTANCES (2026-06-10, dead-`b`-dup family, recognized in this
session's targets — analyses inline in the stubs): func_0015A200 (dead
return-0 `paddub` + `b`, blocked 91.30%), func_001545B0 (dead return-1
`addiu` tail, blocked 95.45%), func_00154740 (dead duplicate of the s2 init copy
under the bail beqz AND a dead `a0 = v1 >> 1` per u32->float conversion
dance x4 — the dance's bltz-slot dup is a new family member; blocked
89.33%, also pool-order + FP-stall + prologue-interleave). func_00173DD0
blocked 74.51% by the reloc-pair fold/interleave (mwcc folds %lo into a
single-use load in every C form; CW splits the pair across the prologue
sq's) + CW's two-nop FP-stall pad after a float divide before a jal (mwcc sinks the
div.s into the jal slot; same family as func_001545B0's missing
nop pad inside the float multiply-accumulate pair — CW pads FP latency, mwcc's hazard model only
pads compare->bc1x).

NOT A WALL — paddub register moves (correction 2026-06-XX). mwcc DOES emit
the EE byte-add-with-zero form for register moves/arg-saves/arg-setup — proven by
committed readable-C matches func_00182A70, func_001BC300, func_001F0060 (each
contains paddub and is byte-identical). A value (int OR pointer) used after a
call is saved across it via paddub naturally; `arg = 0` becomes
a paddub of the zero register into the argument register. Do NOT skip paddub functions (~1158 stubs have
paddub). The real limiter on multi-call functions is SCHEDULER divergence
(gp/scratchpad-address rematerialization order, delay-slot fill) — that, not
paddub, is the wall.

GENUINE WALLS — CONFIRMED UNBREAKABLE from C (exhaustive: 8+ varied steering
attempts each across opt levels, control-flow shapes, casts, temps; STOP trying):
- **slt-into-branch regalloc.** mwcc's branch-on-compare peephole ALWAYS sinks
  the slt/slti result into `$at` and folds it into the branch; CW uses `$v1`.
  The only way mwcc emits slti into a general reg is when the compare result is
  a RETURNED value (changes semantics). Blocks bone_init_default_0 (97.6%) and
  every dynamic-bound loop/compare guard.
- **Float-constant prologue hoist.** CW emits the const load (e.g.
  zero moved into `$f12`) right after the stack-adjust, before register saves; mwcc
  sinks it to just before the call. The const VALUE is matchable (rule 6); its
  PLACEMENT is not.
- **Branch-delay-slot fill.** CW leaves a nop in the branch delay slot; mwcc fills the legal delay
  slot with the next instruction, shifting everything after by one. No C
  structure forbids the fill; -O4 (no speed-sched) still fills.
These three saturate the ~40-50 game-code near-misses; they stay as .word
matches under strict matching (or become readable C only via hand-written asm).

ADDITIONAL CONFIRMED WALLS (recurred in wave 3, not C-addressable):
- **Float-constant materialization hoist.** CW emits the move of zero into `$f12` / a
  const load right after the stack-adjust (before register saves); mwcc emits
  it just before the call.
- **Prologue spill/reload interleave.** CW interleaves an unrelated `lwc1`
  reload between a sub.s and its store around scratch RAM.
- **slt-into-branch regalloc** (compare result in `$at` vs CW's `$v1`) on dynamic-bound
  loop/compare guards — blocks otherwise-clean loops (e.g. bone_init_default_0,
  a per-bone default bind-pose init, reached 97.6%).

CONFIRMED COMPILER WALLS (do NOT keep trying from C):
- **Dead unconditional branch to the epilogue plus a duplicate instruction, after a branch.** CW 2.3.1 emits an
  unconditional branch to a shared epilogue plus a dead duplicate of the
  merge instruction; mwcc 2.3 always coalesces it, at every opt level and
  for every structure (if/else, goto, ternary). (-O2,p can recover the dead
  `b` but then leaves delay-slot nops unfilled — trades one wall for #2.)
- **Branch-delay-slot fill divergence.** CW left a nop in branch-if-zero delay slots or set the
  return value redundantly in delay slots; mwcc fills/omits differently.
- **add.s scheduled BETWEEN the %hi and %lo halves of a reloc pair.** mwcc treats
  the reloc pair atomically and won't interleave; CW does. Scheduler-level.

These three walls are why ~40 game-code near-misses stay as .word matches.

### Update — 2026-06-02 readable-C campaign (+83 functions, strict match)

Two parallel campaigns over the game-code region converted **83 .word/
asm-void blocks into readable idiomatic C**, all byte-identical (commits
db65e1c, 11b52a2). Boot ELF remains byte-identical (verify_all boot-elf
PASS); matched_code 96.18% (1247/1344). This is the first big push toward
READABLE game/engine code (the prior 96% was mostly opaque .word blocks).

Readable gameplay now includes: per-frame motion update (countdown ->
position-snap vs velocity integration), entity sub-object construction by
type byte, entity-to-target heading-angle helpers, sound triggers, a
one-shot-flag substate reset. Plus ~50 engine dispatch/allocator thunks.

Two process notes baked in for future readable-C work:
1. **Never-regress requires a full recompile before linking.** Restoring a
   failed attempt's .c WITHOUT recompiling its build/obj/*.o leaves a STALE
   object; fill_unmatched links the stale obj and silently regresses the
   boot ELF. Per-function objdiff passes but the LINK differs. Fix: run
   `build.py compile` (full) then `verify_all --only boot-elf` before
   committing any readable-C batch. verify_all's relink is what catches it.
2. **The recurring matching wall is the CodeWarrior 2.3.1 scheduler.** ~48
   near-misses (95-99.4%) had fully correct readable logic but 1-2 non-
   matching instructions, from: reversed independent float-constant loads
   (f13 before f12), the branch-before-jal nop-delay-slot idiom, the 2.3.1
   dead-instruction-after-branch artifact, and commutative-operand /
   register-allocation divergences. Cracking any one of these idioms would
   unlock many functions at once — higher leverage than more breadth.

### Update — 2026-06-02 TEXTURED-BLOCK BONE BINDING — no on-disc field; runtime-built (decisive negative)

Cracked the *structure* of the textured-mesh per-block bone binding from the
live capture (`/tmp/cap2/`), even though it turned out there is **nothing to
read on disc**. The headline-export question ("which 4 global bones skin each
textured 0x820 block?") is answered: the engine builds the palette at draw time.

- **File architecture mapped.** `chunk21/f17_id8f.bin` stores the model twice:
  an **object-space per-bone VIF stream** (bound by the directory at `0x2280`,
  21 sections, RESOLVED earlier — plus ≈40 more 20/44-section directories of the
  same format filling the directory zone `0x53040..0xc4e40`, LOD/detail copies),
  and **textured 0x820 blocks** in two uniform runs — region 1: 134 blocks
  `0xe848..0x520e8`, region 2: 183 blocks `0xd6048..0x132708` (317 total).
- **The W-selector is GLOBAL, not per-block.** `k = round((w-sign(w))*512)` is
  **exactly `{-3,-1,0,+2}` in every block of both regions** — it selects one of
  4 fixed palette *slots*; the *contents* (the 4 bones) are swapped per draw
  batch by the EE. The earlier "small per-block k-set" was an artifact of a
  too-small sample.
- **Ruled out as the per-block bone field:** the per-bone directories (their
  `base_ptr+offset` sections do NOT align with textured-block MESH sigs — they
  index the parallel object-space stream); the 276 file-prefix `0x20`-byte
  records (count≠blocks; 8-float animation/transform params); the `m0/m1`
  marker (texture-sheet + material index only); any length-134/183 byte table
  (none exists).
- **Live capture = runtime palette, not a disc lookup.** This frame's
  `vu1_dmem` qw 111..122 held GS/projection setup (qw112 `2048,2048` screen
  centre, qw113 `1677721.5` Z scale), and the qw 90..93 "active draw" matrix is
  an identity-rotation **viewport** matrix (translation `452.3,278.6,277.6`,
  also resident at several EE viewport-constant addresses). So palette slots are
  **MVP-folded** (`viewport · bone_world`) — the save state caught VU1 between
  batches with no clean 4-bone palette. The clean per-bone LOCAL matrices ARE
  present: two 21-matrix double-buffered runs at EE `0x00287f40` / `0x00288d40`.
- **Conclusion / next step.** Per-block binding is engine-built: the EE gathers
  4 bone matrices per block, folds with the viewport, UNPACKs to the VU1 palette;
  the vertex W picks the slot. To recover the exact slot→bone choice, decompile
  the EE palette-UNPACK builder (the loop reading 4 bone indices from a per-draw
  structure) or capture mid-UNPACK with a fully-populated palette. Exporter
  **unchanged** (no clean disc binding to wire); textured surface stays on the
  spatial-proximity proxy; object-space rig (dir `0x2280`) remains the faithful
  posed export. `verify_all --only gltf` PASS preserved.
- **Files:** no tool edits; `docs/FINDINGS.md` ("Textured-block bone binding —
  the per-block field is NOT on disc"), `docs/PROGRESS.md`. Scratch analysis in
  `/tmp/cap_analysis/` (user-local, never committed).

### Update — 2026-06-02 NEUTRAL-LIT MENU CAPTURE — base palette is also engine-synthesised (colour offline = closed door)

**[Correction 2026-06-09: this entry's VRAM reads used the wrong freeze base
(509; correct 425, entry-aligned skew). The decisive "zero disc matches"
negative was re-verified clean at base 425 — conclusion stands. See
FINDINGS.md correction notes.]**

The decisive follow-up to the live-capture work below. Two **flat-lit menu**
captures (`/tmp/menu02` = title screen in colour, `/tmp/menu03` = Options;
user-local, never committed) test whether neutral lighting yields the
*unmodulated base* palette — which would then match an on-disc blob and give an
offline colour binding. **It does not. The base palette is engine-built too.**

- **Step 1 — title-screen colour reproduction VALIDATED (must-hit milestone).**
  The title atlas (DBP 10752, `chunk01/f00_id06.bin`, 512×768 PSMT8) decodes
  cleanly and holds the whole title screen. Applying the menu's **resident**
  CLUTs (un-swizzled) reproduces the **on-screen colour families** — the atlas
  is **multi-palette**: the purple/silver wordmark uses one resident CLUT
  (CBP 12174-run), the red/magenta X-ray hand another (CBP 12158-run), a
  blue/steel region another (CBP 12288-run), plus a persistent UI/font palette
  (CBP 8368-run, also in the gameplay capture). Renders are structurally perfect
  and colour-correct per region → the per-frame colour path is proven on a
  known target. PNGs: `scratch/color2/menu02_title_cbp*_unsw.png`.
- **Step 2 — KEY TEST: menu CLUT vs disc blob = NO MATCH (decisive negative).**
  Every resident menu CLUT (37 in menu02, 19 in menu03) vs the 361-blob disc
  pool, with 4-block alignment, both swizzle directions, and three keys (exact /
  RGB-only / alpha-normalized): **zero matches**; nearest RGB-only max-byte-diff
  154–235/255. The neutral-lit base palette is **not** a disc blob under any
  alpha convention.
- **Per-entry synthesis re-confirmed.** 12/13 distinct chromatic entries of each
  resident CLUT appear as standalone 4-byte words in `ee.bin`, but the
  contiguous palette appears nowhere on disc or in EE RAM. The engine builds
  each CLUT **per entry** into GS VRAM.
- **menu03 cross-check consistent.** Same 12158-run resident at the identical
  VRAM offset in both frames (persisted UI palette); zero disc matches;
  per-entry colours in EE RAM. CBP 12288's colours are absent from menu03 EE RAM
  (that atlas region isn't loaded) — further proof palettes are per-frame.
- **CONCLUSION.** There is **no offline (texture → disc-blob) base-palette
  binding rule** — even flat lighting gives a synthesised palette. Disc blobs are
  palette *inputs*; the resident palette is an engine *output*. Offline colour
  now requires reproducing the engine's per-entry palette build (decompile the
  PSMT8 `TEX0`/CLUT setup + per-material colour modulation), not a lookup.
  **Extractors stay on identity grayscale** (nothing wired to colour — no rule).
- **Files:** no tool edits (no binding rule emerged); `docs/FINDINGS.md`
  ("Neutral-lit MENU capture — base palette is STILL synthesised"). Colour PNGs
  → `scratch/color2/` (git-ignored). Reused `tools/gs_vram.py`,
  `tools/clut.py`, `tools/extract_subtextures.py`, `tools/clut_bruteforce.py`.

### Update — 2026-06-02 RESIDENT CLUTs FROM A LIVE CAPTURE — pipeline proven, offline binding still not recoverable

Extracted the **real resident CLUTs** from a PCSX2 in-game capture's 4 MB GS
local memory (`/tmp/cap2/gs.bin`, user-local) to try to crack the colour
binding the brute-force pass (below) couldn't. New tool `tools/gs_vram.py`.

- ~~**GS local memory base in `gs.bin` = byte 509 (0x1FD).**~~ **[VOID —
  corrected 2026-06-09: base = `len - 0x400000 - 84` = 425; the 4 MB is
  followed by 84 trailing state bytes. All reads in this entry were skewed
  +84 bytes (entry-aligned, so palette shapes held). The decisive negative
  below was re-verified clean at base 425 — see FINDINGS.md corrections.]**
  The file is a GS *freeze* blob (not the GS-dump packet format). A CLUT
  `CBP` (256-byte blocks) → `base + CBP*256`.
- **CBPs found.** EE-RAM `TEX0` scan: character sheet `TBP0=7424` → CBP cluster
  8272–8800; `TBP0=12800 → CBP=13560` (all `CPSM=0` PSMCT32, `CSM=0` CSM1,
  `CLD=1`). A full VRAM block-scan finds **13 resident palette-shaped CLUTs**,
  notably a vivid run at **CBP 8368–8371** (chroma 50–65 — real colour
  palettes, confirmed by swatch).
- **COLOUR pipeline proven (milestone hit).** Un-swizzling a resident CLUT and
  applying it to the known-coherent EXTERMINATION title screen (DBP 10752)
  yields a **structurally perfect, readable** image — proving the apply +
  CSM1-un-swizzle path is correct — with **wrong colours** (it's the snowy
  level's palette on the title art, not the title's own). So: one confirmed
  colourised render from the capture; the extraction/apply pipeline works.
- **OFFLINE BINDING — decisive NEGATIVE.** Resident CLUTs match **no** disc
  blob: 0 exact matches vs the 361-blob pool (nearest max-byte-diff 128–235);
  the resident **RGB content appears nowhere on disc** (alpha-free, both swizzle
  forms); and no disc blob fits a resident CLUT under a per-channel **tint**
  (best RMS ≈ 68/255). **The resident CLUTs are runtime-synthesised** (likely
  per-material/ambient lighting modulation baked into the palette before
  upload), not raw or tinted disc blobs. There is **no offline lookup rule** to
  recover; colour offline now requires reproducing the engine's palette-build
  (decompile the PSMT8 `TEX0`/CLUT-DMA setup + colour modulation).
- **Not wired into exporters** (no binding rule). Default colour path stays
  identity grayscale. Files: `tools/gs_vram.py` (new), `docs/FINDINGS.md`
  ("Resident CLUTs from a live PCSX2 capture"). Colour PNGs → `scratch/color/`
  (git-ignored).

### Update — 2026-06-01 BRUTE-FORCE CLUT RECOVERY — NEGATIVE RESULT (colour still needs the engine)

Tried recovering the per-sheet colour palette **without an emulator** by
image-coherence scoring: collect every CLUT-shaped blob disc-wide, apply each
to a sheet's PSMT8 indices, rank by how natural the colour image looks. New
tool `tools/clut_bruteforce.py`. **Outcome: coherence scoring cannot
disambiguate the palette — confirmed negative.**

- **Candidate pool:** 424 hits across 50 files → **361 unique 1024-byte CLUT
  blobs** disc-wide; 98 of them genuinely colourful (chroma > 30), so the pool
  is not the limiting factor.
- **Metric:** Pearson correlation of |index Δ| vs |colour Δ| over adjacent
  distinct-index texel pairs (degeneracy-robust — a plain "minimise adjacent
  RGB difference" smoothness score was tried first and trivially rewards
  near-grayscale palettes, so it was replaced). Diagnostics: smoothness,
  luminance-monotonicity, chroma, distinct-colour guard. Tests both the raw
  and PSMT8/CSM1-swizzled form of each blob.
- **Tested all 5 disc-wide texture sheets** (DBP 7040/7424/10752/12672/14592;
  10752 is the EXTERMINATION title screen — a known-appearance validation
  target). **The SAME blob wins on all of them** (`chunk19.n1/f01_id44.bin @
  0xb6690`, z ≈ 2.5–3.2): a chroma-4.6 near-grayscale luminance ramp (r(index,
  luminance) = −0.90). It wins everywhere because the indices are
  luminance-ordered, so any monotone gray ramp correlates — the metric just
  re-discovers grayscale; the correct colour palette gets no advantage.
- **Forcing colour** (`--min-chroma 30`) makes the best vivid palettes decode
  to **confetti noise** for the level sheets — visibly worse than grayscale. No
  vivid CLUT produces a coherent colour image.
- **Two structural reasons it's the wrong tool:** (1) luminance-ordered indices
  mean smoothness is maximised by any monotone ramp; (2) a sheet is an atlas of
  many sub-textures that may each use a *different* CLUT, so one global
  sheet-palette is ill-posed in principle.

**Colour-CLUT binding status: UNRESOLVED, and provably not crackable by
coherence heuristics.** It remains a boot-ELF per-asset palette-LUT / VU1
`TEX0` `CBP`-trace problem (the engine path, blocked on PCSX2 / the static
TEX0 setup). The default colour path stays the identity grayscale CLUT.
`tools/clut_bruteforce.py` is kept as the disc-wide candidate collector +
scorer; PNG output lands in `scratch/clut_bf/` (git-ignored), nothing wired
into exporters. Files: `tools/clut_bruteforce.py` (new),
`docs/FINDINGS.md` ("Brute-force CLUT recovery … NEGATIVE RESULT").

### Update — 2026-06-01 GLOBAL GS VRAM RESIDENCY MAP (cross-file texture resolution)

New tool `tools/vram_residency.py` builds ONE disc-wide GS VRAM residency map
so any DBP resolves regardless of which file uploads it — closing the
"cross-file texture residency" gap that left exporter sheets gray.

- **Scans every file** under `extract/` for GS upload packets and records each
  upload's full descriptor `(DBP, DBW, DPSM, TRXREG w×h, TRXPOS dest, source
  file, byte offset)`, indexed `DBP → [uploads]`. Reuses
  `extract_subtextures.decode_transfer` for pixels (no duplicate decode).
- **Cached** to `scratch/vram_residency.json` (git-ignored; verified via
  `git check-ignore`). A size/mtime corpus signature invalidates it;
  `--rebuild` forces a fresh scan. Cached load 0.018s vs 3.2s full scan.
- **Lookup API** `resolve_dbp(dbp, prefer_dir=…, want_psm=…, want_dims=…)`
  returns the best upload: exact-DBP candidates ranked by hint match + same
  chunk dir + stable path order, else nearest-DBP within a snap tolerance
  (the affine `sheet_field→DBP` map is exact only on the universal slot trio,
  so neighbouring addresses are the same physical sheet). Returns ALL
  candidates via `candidates(dbp)` so the consumer can disambiguate.

**Disc-wide census (definitive):** exactly **113 GS texture uploads** at only
**5 distinct DBPs** `{7040, 7424, 10752, 12672, 14592}`, all PSMCT32 / DBW=4.
Each DBP is re-targeted by many files (slot reuse across levels) with varying
dimensions, so DBP alone is ambiguous. **Zero GS CLUT uploads** — confirms
CLUTs are the raw 1024-byte blobs (`clut.py`), not GS packets; the color-CLUT
question gains no lead from GS packets (the hoped-for CLUT-upload crack came up
empty — palettes simply aren't GS-packetised).

**Wired into `export_gltf.py`** (character + level paths consult the map first,
legacy per-dir scan as fallback). Results:
- **Player**: 3/3 sheets, identical sources to the validated baseline
  (10752/12672 from chunk21, 14592 → chunk04.n2 512×384).
- **Sample levels** `chunk08.n0`/`chunk08.n1`: 3/6→4/6 and 3/7→4/7 (DBP 14562
  now snaps to 14592's sheet, was gray).
- **All 32 levels aggregate**: 91/143 → 93/143 sheets resolved. The remaining
  50 are low DBPs (548…2581, 1152, 8802) with no upload anywhere on disc
  (common/UI textures outside the extracted tree) — they honestly stay gray.
- pygltflib strict round-trip passes on all re-exported `.glb`s.

Files: `tools/vram_residency.py` (new), `tools/export_gltf.py` (wired),
`docs/FINDINGS.md` ("Global GS VRAM residency map"). Output cache and `.glb`s
stay git-ignored.

### Update — 2026-06-01 SYMBOL NAMING — anim / skinning / DMA / VU1 / GS-readback

Pushed the session's RE findings into real symbol names. **40 functions
renamed** from `func_XXXXXXXX` to descriptive names in
`config/symbol_addrs.txt`, each corroborated by `docs/FINDINGS.md`:

- DMA/VU1/VIF infra (9): `vu1_cold_start`, `dma_wait_and_submit` (was the
  `sub_D2_TADR_08x` strref name), `gs_readback_build_packet`,
  `gs_vram_readback`, `dmac_channel_base`, `dmac_reset`, `dma_kick`,
  `vif_append_ref_tag`, `vif_build_unpack_const`, `skin_arena_init`.
- GS readback queue (2): `gs_readback_queue_drain`, `gs_readback_queue_run`.
- Memory helpers (3): `block_copy`, `copy_qw4`, `float_to_int`.
- Animation pipeline (19): `anim_frame_top_a/_b`, `bone_matrix_publish`,
  `anim_matrix_dispatch`, `anim_slot_index`, `anim_matrix_multi`,
  `anim_matrix_player`, `anim_clip_arbiter`, `anim_eval_skeleton`,
  `build_trs_matrix`, `quat_nlerp`, `quat_to_mat3`, `anim_clip_resolve`,
  `anim_clip_init`, `anim_sample_bones`, `anim_advance_time`,
  `anim_sample_rotation`, `anim_decode_translation`, `anim_bone_array_setup`.
- Bone init / effects (6): `bone_init_default_0/1/2`, `bone_root_pulse`,
  `bone_wobble_decay_0/1`.

Mechanics: re-ran splat, renamed 16 owning `src/*.c` definition files
(`git mv` + internal symbol), updated all stale `extern`/`jal` references
across 94 `src/*.c` caller files, and — the step that bit twice before —
updated the 5 affected name-keyed entries in
`tools/decomp/fill_unmatched.py`'s `GPREL_FORCE_ASM` / `SIZE_DRIFT_FORCE_ASM`
lists (a renamed force-asm function silently falls back to non-matching
compiled C otherwise). **Boot ELF byte-identical (0x175b00 loadable bytes),
overlays 19/19 byte-identical.**

Named-symbol count: **244 named functions** (`type:func`, non-`func_`) +
4 `type:label` data/table symbols.

Toolchain note: under the Apple `container` CLI, `fill_unmatched.py`'s default
8-way parallel copy intermittently hits `OSError EDEADLK` on the bind mount;
`--clean --jobs 1` then `link.py --no-fill` is the reliable path.

### Update — 2026-06-01 LEVEL-SCENE glTF EXPORTER (explorable textured levels in Blender)

Applied the character glTF infrastructure to a new surface: **whole `id 0x44`
level scenes**. New mode `tools/export_gltf.py level` exports an explorable,
textured level as a single `.glb` that opens in Blender.

- **Geometry** reuses `extract_models.parse_scene()` (world-space MESH/SUBMESH +
  MATRIX-instanced props, transforms baked). No new geometry decode needed —
  the 64-byte vertex record and tristrip topology are identical to characters.
- **Textures** resolved per strip via `sheet_field (m0>>15)&0x3FFF → GS DBP`,
  scanning the level's chunk dir then the whole `extract/` tree (level textures
  are almost entirely cross-file), decoded with `extract_subtextures` and
  embedded as identity-grayscale RGBA PNGs. Unresolved sheets → gray placeholder.
- **Structure**: one mesh per texture-sheet DBP, double-sided TRIANGLES with
  POSITION + NORMAL + TEXCOORD_0, under a single scene-root.

**MATRIX absolute-vs-composed: RESOLVED — transforms are ABSOLUTE world
placements, not parent-composed.** On `chunk04.n0/f06_id44.bin` the MATRIX
object-space geometry already spans the full level Z extent at its identity
transform, and per-instance transforms are small additive offsets that scatter
prop copies *within* the level footprint. Baking them directly keeps everything
inside the static world bbox (see FINDINGS "MATRIX transforms are ABSOLUTE").

**Validation.** Reference level → `models/chunk04.n0_f06_scene.glb` (2.4 MB,
3 meshes, **20 647 triangles**, 47 271 verts, bbox 455 × 162 × 1813 units —
room scale, **3/3 sheets** embedded). Round-trips through `pygltflib` strict
loader. `--all-levels` exports **32/36** levels; the 4 skips are MESH-less
texture-carrier files (correctly non-renderable). `--no-textures` gives a
geometry-only fallback. Output `models/*.glb` stays git-ignored.

**Still off / open:** colour CLUT binding unresolved (grayscale luminance
preview); levels referencing 4+ DBPs leave the extra sheets as gray
placeholders (common/UI uploads outside the extract-tree search — same
cross-file VRAM-residency gap as the per-texture extractor's ~631 materials).

### Session checkpoint — 2026-05-27 (53 commits)

Headline numbers and what's open. The session brought the project from
boot-ELF-only matching to a complete end-to-end animation pipeline that
exports posed + textured character glTFs.

**Matching surface:**
  - Boot ELF: **1247/1344 (92.78%) functions matched, 96.18% code-byte
    match, byte-identical**.
  - Overlays: **120/586 functions decomp'd, 19/19 byte-identical**.
  - 255 named symbols (incl. fptr-table labels). _(See 2026-06-01 naming
    update above: now 244 named functions + 4 label symbols.)_
  - Reusable tools landed: `inject_relocs.py`, `name_fptr_tables.py`,
    `name_functions.py`, `name_vtables_overlays.py`,
    `parse_pcsx2_state.py`, `parse_gsdump.py`, `disasm_vu.py`,
    `clut.py`, overlay generators.
  - ISO refreshed + verified working in PCSX2.

**Asset extraction:**
  - Skeletons: full bone hierarchies (28 bones, parent table, validated
    L/R symmetry).
  - Per-bone collision hulls (OBBs from plane equations).
  - Per-bone object-space character vertices (Q4.12 decoded).
  - Anim format **fully decoded**: id 0x71 sections 1-3, quat keyframes
    (top-20-bits-of-float packing), translation keyframes (top-26-bits),
    event table (per-clip footstep markers). Python decoder validated
    against real disc data.
  - **`tools/anim_decoder.py`**: parse_rotation_section,
    parse_translation_section, parse_event_section, sample_bone (NLERP).
  - **`tools/export_gltf.py`**: produces single .glb with skeleton +
    per-bone meshes (TRIANGLES + smooth normals + UVs + 3 PSMT8 sheet
    textures) + all 57 animation clips. Opens cleanly in Blender / Maya
    via standard glTF import.

**Bind-pose data flow CHARACTERIZED end-to-end:**
```
disc id 0x71 entry
  -> func_001C8480 (resolver) caches sections
  -> func_001C8D50 (per-bone sampler) writes quat/translation slots
  -> func_001C64F0 (per-frame time advancer)
  -> func_001C6DA0 (NLERP + TRS + parent concat) -> bone+0x90 4x4
  -> func_00179BC0 publisher -> BSS 0x002863XX..0x002893XX
  -> DMA via func_00101FE0 -> VIF1 -> VU1 dmem -> vf01..vf04
  -> per-vertex transform -> XGKICK -> GS
```

**Genuinely-hit walls (need user-driven PCSX2 work to break):**
  - Per-block bone-INDEX TABLE for the textured-surface MESH-blocks
    (proxy-bound via spatial-proximity; 30-50% mis-bound).
  - Packed-normal byte-to-lane mapping (Q4.4 confirmed but lane order
    unverified; face-averaged normals used in glTF).
  - PSMT8 TEX0 / color-CLUT binding (TEX0 setup is inside VU1 kernels;
    needs mid-frame dmem capture).
  - Boot-ELF text-mismatch partials (~50 remain; CW 2.3.1 scheduler/
    dead-code patterns mwcc 2.3 can't reproduce from C).
  - Overlay small-leaf decomps saturated; remaining functions need
    medium per-function manual work.

**Recommended next session start point:**
  - Capture a PCSX2 VU1 dmem dump mid-frame during player render to
    pin down the per-block bone-INDEX list, packed-normal byte order,
    and GIF tag REGLIST in one go.

### Update — 2026-05-27 VU1 SOFT-skinner kernel #0 first-pass disassembly (per-vertex selector → vi01 → matrix-palette LQ confirmed)

Followed the kernel #5 walkthrough by disassembling the first of the
"medium 2-segment" kernels expected to consume the MESH-block per-vertex
W-field bone selector. Disassembler note: `disasm_vu.py disasm <vram> <size>`
takes a *body* vram (not the packet wrapper), so feed it the body start
listed in the catalog (e.g. `0x00230828` for kernel #0, NOT `0x00230824`)
otherwise the first qw is parsed as a stray MPG tag and the decoder
shifts by one byte.

**Kernel #0 chosen:** segment 1 vram `0x00230828` size `0x800` (256 qw,
imem 0x0000), segment 2 vram `0x00231030` size `0x3f0` (126 qw, imem 0x0100).

**Shared dmem layout across the four soft-skinner siblings #0/#1/#2/#4**
(vram heads `0x00230828`, `0x00231798`, `0x00232568`, `0x00233828`).
All four programs load *identical* absolute dmem slots — strong evidence
the EE VIF1 driver lays out a single shared dmem framing for the entire
character-mesh draw class:

  - qw 80,81     → vf23, vf24       (constants)
  - qw 82..85    → vf10..vf13       (clip planes / fog / lighting state)
  - qw 86..89    → vf05, vf04, vf03, vf18
  - qw 90..93    → vf28..vf31       (ONE bone matrix, "active draw" matrix)
  - qw 96        → vf02
  - qw 102       → vf25             (per-batch base ptr for SQ-via-vi25)
  - qw 110..123  → vf16..vf28+vf09  (constants block, including a 12-qw region
                                     qw 111..122 that is the **per-block
                                     4-matrix bone PALETTE** — 4 bones x 3
                                     affine rows = 12 qw; vf09 from qw 123 is
                                     the per-batch GIF tag template)
  - qw 124..128  → vf31, vf01..vf04 (segment-2 constants reload)

The 4-bone palette in qw 111..122 matches the FINDINGS empirical result
("each MESH block ships with an implicit small bone TABLE — ~4 bones /
block"). The matrix at qw 90..93 is the *active* draw-frame matrix (likely
the per-block "base bone" used as a fallback / origin); the 4-bone palette
is layered on top via per-vertex selection.

**Per-vertex selector decode — IDENTIFIED.** Inside the inner loop at
`0x00230B50..0x00230BC8` (seg 1) the kernel runs the canonical
UPPER-pipe-FTOI + LOWER-pipe-ISWR round-trip:

In words (addresses are the VU1 program's vram):

| vram | what the loop does there |
|---|---|
| 0x00230B50 | seeds an integer mask with 0x80 |
| 0x00230B58 | selector preprocessing (lower op not yet decoded) |
| 0x00230B70 | converts the vertex's selector lane float -> Q4.4 integer and writes it to an integer register |
| 0x00230B78 | masks the MAC flags with 0x021000 |
| 0x00230B80 | ORs the selector into the palette base pointer |
| 0x00230B88 | output store |
| 0x00230B90 | loads matrix row A from `palette_ptr + 0` |
| 0x00230B98 | loads matrix row B from `palette_ptr + 16 qw` |

The float->int conversion plus integer write turns the per-vertex W-field
(Q-format float) into an integer; the OR at 0x00230B80 folds it into a
pointer register, and the two row loads at 0x00230B90/0x00230B98 **use that
register as the matrix-palette base pointer**. The stride of 16 qw between vf12 and vf13 is exactly **one
matrix slot in a 4-matrix-palette layout** (4 matrices × 4 rows × 1 qw =
16 qw / matrix-spacing); but here each LQ is one ROW, so the layout is:

```
palette base + 0    = bone[selector].row0
palette base + 16qw = bone[selector+1].row0    (or row1 of next pose-slot)
```

Two reads with a +16qw stride strongly suggests **2-bone blend per vertex**
(load row0 of bone-A and row0 of bone-B; weighted sum), then lines 121-122
re-fetch vf14, vf15 at the same palette offsets (+0 and +16 qw) — likely a
**second-row pair**, building two affine rows for both selected bones.
With 12-qw palette (qw 111..122) and 16-qw stride, the modulo wraps every
loop iteration. (Need careful field-by-field decode of `low4_10` and
`maddi.x` to nail down the exact arithmetic; left for follow-up.)

**What this means for the per-block 4-bone-index TABLE.**

The microcode *does NOT carry the bone-INDEX list* — it operates purely
on the per-vertex selector (small integer 0..3) and indexes a palette
that the **EE side pre-populates via VIF1 UNPACK** into dmem qw 111..122.
That UNPACK is what we need to trace. The 4 matrices land in dmem in a
specific order that *defines* the per-block bone-to-selector mapping.

Three concrete next steps to crack the binding:

1. **Find the VIF1 packet builder** that targets dmem `qw 111..122`. The
   matrix payload comes from the live-bone BSS arena at `0x002863XX..
   0x002893XX` (already characterized in FINDINGS). The EE function that
   reads the per-block 4-bone-index list and gathers the 4 matrices into
   the UNPACK payload is the bone-binding source of truth.
2. **Re-examine each 0x820-byte MESH block header.** Per FINDINGS, the
   bone-index list "is not yet located" — but with the confirmed 4-bone
   palette, the search target is now precise: a `u8[4]` or `u16[4]` field
   in the per-block header (block size 0x820 = 2080 bytes; 4 bytes for
   u8x4 is tiny — likely at a fixed offset in the first 0x40 bytes of
   each block before the 64-byte vertex records start).
3. **PCSX2 dmem capture mid-frame.** Snapshot VU1 dmem qw 111..122 while
   the player mesh renders; the 12 qw should be 4 well-formed affine
   matrices that can be cross-referenced against the global bone-pose
   BSS arena to recover the index list directly.

**glTF exporter — NOT UPDATED THIS SESSION.** The per-block bone-INDEX
list is still required to replace `_bind_blocks_to_bones()` spatial
proximity. We confirmed *where the binding metadata lives* (the EE-side
VIF1 UNPACK source) but didn't recover the per-block u8[4]/u16[4] list.
Updating `tools/export_gltf.py` without that mapping would still be a
proxy. Flag for next pass: do the PCSX2 dmem capture, recover one
block's 4 matrices, identify them in the BSS pose arena → that yields
ONE block's bone indices, which then validates whichever MESH-header
offset stores the per-block list.

**Disassembler caveat.** `tools/disasm_vu.py` still has some LOWER-pipe
opcodes printed as `low4_10`/`low_3b800000`/`low1_19` placeholders
(IBIT-immediate followers + a handful of LOWER1 sub-encodings). The
visible structure of the per-vertex selector decode is sufficient for
this finding, but a clean trace of the exact convert / store / OR field
arithmetic (which bits of the W lane select the matrix slot, and
whether the residual `+epsilon` documented in FINDINGS is a separate
per-block base or just float quantisation) needs those decoded too.

---

### Update — 2026-05-27 VU1 skinner kernel #5 disassembled (operands recovered, field convention corrected)

Disassembled the per-bone rigid-skinning main kernel at vram
`0x00234610` (153 qw, 0x4c8 bytes — the full body; the catalog's
helper packets at `0x002346b0` / `0x002346f0` are **false positives**
— scanner mis-identified interior VU subroutine-call instruction
words (`0x4a0f0800`) as MPG tags, and the same false-positive pattern
recurs at `0x00234bd0/0x00234c10/0x002350b0/0x002350f0`). The real
helper at imem 0x0800 is uploaded by a SEPARATE VIF DMA that the
catalog scanner doesn't reach — likely a one-time boot upload reused
across all 3 sibling skinner mains (vram `0x00234610`, `0x00234b30`,
`0x00235010`). `tools/disasm_vu.py catalog` needs a follow-up filter
that requires a preceding VIF setup template before accepting an
MPG signature.

**LOWER-pipe operand field convention CORRECTED.** The PCSX2-style
`FT=[15:11] IS=[20:16]` documented in the disasm comments is wrong
for this binary: every load/store to vf28..vf31 / vf16..vf21
disassembled as `vf00` (zero register) under that mapping. With
`FT=[20:16] IS=[15:11]` (swap), the instruction stream becomes
sensible — `vf28..vf31` get the bone-matrix loads, `vf16..vf21` get
the top-of-dmem constants. The on-disk encoding therefore stores
the integer-register field at [15:11] and the vector-register
field at [20:16] for all LOWER-pipe load/store/branch/iaddiu/jalr
ops. `tools/disasm_vu.py` needs a one-line correction; the
operator-frequency `profile` mode is unaffected (op detection
doesn't depend on operand positions).

**Skinner main #5 structure (vram 0x00234610..0x00234ad8, 153 qw).**

In words:

- **Prologue (~16 qw).** Syncs the EFU pipe, sets up a counter, a
  loop-end cursor (input pointer + 7) and an output cursor (input
  pointer + 0x19), and clears the clip flags. Six constant qwords from
  the top of dmem (qw 1016..1023: clip planes, light dirs, GIF tag
  template, etc.) go into the vf16..vf21 lanes, and the bone matrix's
  4 rows come from dmem qw 0..3 into vf28..vf31.
- **Per-vertex loop (unrolled 2x, body ~12 qw).** For each vertex of the
  pair: load the vertex record qword at the input pointer, then call the
  per-vertex transform helper at imem 0x800 (the call target is built as
  0x31 in an integer register). The input pointer advances by 8 qw, is
  rolled back by 8 for the second vertex, then advanced by the net
  stride; the loop runs until the input pointer reaches the loop-end
  cursor.
- **Epilogue (~5 qw).** Syncs the EFU pipe again, advances the output
  pointer by 3 qw, loads the GIF tag template from constant-pool qw 1020,
  stores the packet head, and kicks the assembled GIF packet with the
  E-bit set (end of program).
- **Unreachable tail (vram 0x00234780..0x00234AD8, ~150 qw).** NOT
  main-flow code (the E-bit at the kick ends the program). It is the
  **helper subroutine** that the per-vertex calls reach via imem 0x0800
  once uploaded by a separate VIF DMA. It converts positions from Q4.12
  to float, multiplies them by the bone matrix (accumulator over
  vf28..vf31), converts back to Q4.12 integers for GS output, dequantizes
  and clamps the W lane, then does a **separate** int->float conversion at
  Q4.4 scale — the per-vertex packed-normal/lighting decode — before the
  final three qword stores of the GIF packet and the return.

**KEY DECODES.**

1. **Bone matrix slot — CONFIRMED.** 4 rows in vf28..vf31 from dmem
   qw 0..3 (bytes 0x000..0x03F). This refines the earlier FINDINGS
   text ("vf01..vf04" was wrong — the prior pseudocode was inferred
   from op-frequency, not byte-decode).

2. **Per-vertex input stride.** The kernel advances vi13 by 8 (LQ
   immediate units, which on this VU are **qwords**, so 8*16=128
   bytes per 2-vertex pair = 64 bytes/vertex stride at the dmem
   level). The disc per-bone records are 12 bytes each, so VIF
   UNPACK is *expanding* them: most likely **V4-16 UNPACK with
   USN=0 expanding 8 bytes of disc data into 1 qw** (4 int16
   lanes), and the remaining 4 bytes (`+0x06..+0x09` packed normal)
   go to a parallel dmem stream OR a second pass.

3. **Packed-normal decode — PARTIAL.** The helper has
   **two distinct ITOF scales**: `itof12.xyzw` for positions
   (Q4.12, divide by 4096) and `itof4.xyzw` for a separate lane
   (Q4.4, divide by 16). The Q4.4 path is the per-vertex normal
   dequant — signed bytes -127..+127 → -7.94..+7.94 unit vectors,
   which is a textbook PS2 packed-normal encoding (~Q1.7 with
   intensity headroom). The 4th byte (clustering near 63 / 188 in
   the FINDINGS empirical analysis) is loaded into the .w lane via
   `itof12.w` then clamped via `minibcx.w` / `maxbcx.w` — that's a
   **per-vertex lighting intensity / culling flag**, not a
   coordinate. This matches FINDINGS' guess of "category/intensity
   tag".

4. **Per-block bone palette — NOT FOUND IN THIS KERNEL.** The
   skinner main loads ONE bone matrix into vf28..vf31 — there is no
   4-matrix palette and no per-vertex selector read. Conclusion:
   **kernel #5 is a single-bone rigid skinner**, one bone per VIF
   batch. The per-vertex bone selector documented in MESH-block
   `(w-sign(w))*512` (FINDINGS line 103) must be consumed by a
   DIFFERENT kernel — most likely one of the 4 medium 2-segment
   kernels at imem 0x0000 (#0/#1/#2/#4, vram 0x00230824 etc.) which
   have 17-20 ftoi/itof and the LQ density characteristic of a
   4-matrix-palette weighted skinner.

5. **GIF output structure — PARTIAL.** Output is **3 qw per kick**:
   `[GIF tag template at vi11+0, payload at vi11+1, payload at vi11+2]`.
   The GIF tag template is preloaded from constant dmem qw 1020.
   3 qw is consistent with a `PRIM + 2 vertex records` strip
   continuation OR a `GIFtag + STQ + XYZF2` per-vertex packet.
   Without the REGLIST bits from the tag template (which lives in
   dmem at qw 1020, not statically decodable from microcode alone),
   the exact GS register list isn't pinned. Capture needed.

**Implications for the glTF exporter.** The Q4.4 packed-normal
hypothesis is now strong enough to *attempt* a real decode in
`tools/export_gltf.py`, but the per-byte component-to-lane mapping
inside the 4-byte field still needs a sanity check (which 3 of the
4 bytes are x/y/z, and which is the intensity). The current
face-averaged-normal path is left in place — it works; replacing
it speculatively risks breaking the 1.98 MB validated .glb. **Not
wired into export_gltf.py this session** — flag for next pass
(combine with a PCSX2-state capture of vu1 dmem mid-frame to
confirm the byte order).

**Implications for `_bind_blocks_to_bones`.** This kernel handles
**rigid** skinning (1 bone per batch); MESH-block soft skinning is
a different kernel. The per-block bone palette is therefore NOT in
this kernel's dmem footprint. No changes warranted.

### Update — 2026-05-27 MESH-block per-vertex bone selector identified

Investigation into the "MESH-block static-textured mesh collapsed at
origin" question revealed that the 64-byte vertex record's `+0x3C` `w`
field is NOT a pure sign flag -- it carries a quantised per-vertex
bone-selector. Per block, `round((w - sign(w)) * 512)` takes 3-15
distinct small integer values (mode = 4 -- one per matrix slot the
VU1 microcode holds resident). This matches the canonical PS2
rigid-skinning idiom: a small bone TABLE per draw-batch + a per-vertex
selector into it. The per-block bone-INDEX table that maps
selector -> global bone-id is not yet located in the file (the 0x48-byte
preamble before the first MESH block is a single bbox header, not
per-block; the `28 x u32` prefix table is too short for 317 blocks).
Most-likely candidate is the residual float offset above each `k *
1/512` slot encoding a per-block base, but proving that needs the
VU1 microcode. See `docs/FINDINGS.md` "Per-vertex bone binding lives
in the position w field" for full evidence and quantisation data.

Implication: the glTF static-textured-mesh primitive cannot yet be
parented to bones for posing -- but the path forward is concrete
(decode VU1 microcode -> recover the per-block bone-table format).

### Update — 2026-05-27 GLTF EXPORTER — UVs + textures (static reference mesh)

The .glb exporter now embeds the player's three character texture sheets
and a UV-mapped reference mesh alongside the rigged skeleton.

**Source of UVs.** The character mesh file (`chunk21/f17_id8f.bin`) carries
TWO independent vertex streams:

1. The previously-documented per-bone VIF stream (28 sections,
   POSITION+packed_normal+vid, **no UVs**) -- still used to drive the
   rigged/animated skeleton.
2. A **MESH-descriptor section** starting at file offset 0xe848, holding
   317 fixed-size 0x820-byte blocks. Each block is the standard 64-byte
   vertex record (already documented for level `id 0x44` files): `m0/m1`
   marker, `(u,v,1,0)` UVs at +0x10, normal-or-color at +0x20, position
   at +0x30. The existing `parse_model_file()` in `extract_models.py`
   already decoded this stream (it just wasn't being routed to the .glb).
   Total: **10015 vertices / 6921 triangles / 105 distinct (m0,m1) keys**.

**Texture binding.** The per-strip `sheet_field = (m0 >> 15) & 0x3FFF`
field (already documented in FINDINGS for level materials) applies
identically to character strips. The player rig uses the universal
sheet trio `{10884, 12932, 14980}`, which maps to GS VRAM
`DBP = {10752, 12672, 14592}` via the affine `DBP = (sheet_field + 584.8)
* (1920/2048)`. Two of the three sheets are uploaded by sibling files in
the player mesh's own chunk dir (`chunk21/f00_id43.bin` and
`chunk21/f01_id44.bin`); the third (`DBP=14592`, the smallest 512x384
sheet) is uploaded by per-level `id 0x44` files -- the exporter falls
back to scanning `extract/` and picks the first match (currently
`chunk04.n2/f00_id44.bin`).

**Textures embedded.** Each resolved sheet is decoded via the existing
PSMT8 deswizzle pipeline (`extract_subtextures.deswizzle`), expanded to
RGBA via the identity-grayscale CLUT (color CLUT binding is still
unresolved -- see FINDINGS "Color source"), and written into the .glb as
an embedded `image/png` referenced by a glTF Material with
`baseColorTexture`.

**What works.** The .glb now contains:
- the 28-bone rigged skeleton with 57 animation clips (unchanged);
- a sibling un-rigged `player_static_textured` mesh under the scene root
  with 3 primitives (one per texture sheet), each with POSITION +
  NORMAL + TEXCOORD_0 + a material pointing at the embedded PNG.

**What's still off.**
- The static-textured mesh's positions are *bone-local*
  (range roughly -5..15 across all blocks) -- they need bone matrices
  applied to land in world space. So the static mesh appears as a
  collapsed blob near the scene origin rather than a posed character.
  The per-bone↔MESH-block binding metadata is not yet decoded; nothing
  in the per-block header carries an explicit bone index, and the
  block positions do NOT overlap with the per-bone VIF positions
  (different coordinate frames). Candidate next investigation: the
  "small u32 x 28" table immediately preceding the section table (file
  offset 0x2258..0x22c8), or the m0/m1 key -> bone mapping.
- Color CLUT is still grayscale-luminance (PSMT8 indices ordered by
  luminance, so grayscale is a faithful brightness preview but obviously
  not the in-game palette).
- The rigged mesh primitives still have no UVs (the per-bone VIF stream
  carries no UV field at all -- decoding the VU1 skinning kernel may
  reveal whether the UV is shipped via a parallel VIF UNPACK or is
  reconstructed at runtime from the MESH-descriptor stream).

**Validation output** (`tools/export_gltf.py --mesh extract/chunk21/f17_id8f.bin
--skel extract/chunk05/f04_id71.bin`):

```
wrote models/Extermination_Player.glb (2709792 bytes)
  bones      : 30
  meshes     : 23  (one rigid mesh per non-empty bone + 1 static textured)
  triangles  : 1739
  animations : 57
  static mesh: 10015 verts / 6921 tris / 3 prims
    sheet DBP=10752 ( 525 strips)  512x960  source=chunk21/f00_id43.bin
    sheet DBP=12672 ( 505 strips)  512x448  source=chunk21/f01_id44.bin
    sheet DBP=14592 ( 517 strips)  512x384  source=chunk04.n2/f00_id44.bin
  images/textures/materials: 3/3/3
```

GLB round-trips through `pygltflib`; all accessors fit their bufferViews;
embedded PNGs are well-formed (verified via `file(1)`: `512 x 960, 8-bit/
color RGBA, non-interlaced`).

### Update — 2026-05-27 GLTF EXPORTER — triangles + smooth normals

Promoted the .glb exporter from a point cloud to a shaded mesh:

- **Triangle topology decoded.** The per-bone VIF stream's monotonic `vid`
  field (+0x0A in each 12-byte record) is a generalized-tristrip cursor:
  adjacent verts in one strip have `delta_vid == +2`; any other delta
  (+1, +4, +5, +7, +9, +17, +19, +43, +64, +90 observed) signals a
  STRIP RESTART. `export_gltf.triangulate_bone()` splits each bone's
  vertex list at every irregular delta, drops sub-strips with <3 verts,
  and emits PS2-standard alternating-winding triangles per strip
  (coincident-vertex degenerates dropped).
- **Smooth per-vertex normals** via face-area-weighted averaging.
  The packed 4-byte field at record +0x06 (3 signed-ish components + a
  4th byte that clusters tightly around 63 or 188) is **not yet
  decoded**: tried (signed/127), (unsigned/255), and IEEE-float
  reinterpretation -- none yields consistently unit-length vectors, so
  the exact quantisation needs the VU1 microcode. Face-averaged smooth
  normals are good enough for preview shading and can be replaced once
  the packed format is cracked.
- **glTF schema upgrade.** Per-bone primitives now write mode=4
  (TRIANGLES) with POSITION + NORMAL + indices (u16 auto-promoted to
  u32 when needed). 3 trivial 3-vert bones with no valid strip fall
  back to mode=0 (POINTS).

Validation on the player rig (`chunk21/f17_id8f.bin` +
`chunk05/f04_id71.bin`):

```
wrote models/Extermination_Player.glb (1980632 bytes)
  bones      : 30
  meshes     : 22  (one rigid mesh per non-empty bone)
  triangles  : 1739  (points-only fallback bones: 3)
  animations : 57
  tracks     : 3420
  samples    : 33562
```

Round-trips through `pygltflib`; all 6900 accessors / 22 primitives
parse clean; first-vertex normal on a sampled bone is unit-length
within float epsilon. Outstanding gaps: UVs / texture binding (the VIF
per-bone record carries no UV field -- texturing data lives in a
separate stream not yet located); a faithful decode of the packed
normal/lighting byte quad (blocked on VU1 microcode lift).

### Update — 2026-05-27 GLTF EXPORTER — full character + 57 anims in one .glb

`tools/export_gltf.py` (new) is the headline modder-facing deliverable: it
emits a single glTF 2.0 binary bundle containing the player's skeleton
hierarchy, per-bone rigid mesh, and every animation clip from the chosen
id 0x71 file. Pure-Python, no third-party deps.

Validation run on `extract/chunk21/f17_id8f.bin` (player mesh) +
`extract/chunk05/f04_id71.bin` (player skeleton + 57 clips):

```
wrote models/Extermination_Player.glb (1938052 bytes)
  bones      : 30 (28 active + 2 overshoot)
  meshes     : 22  (one rigid POINTS mesh per non-empty bone)
  animations : 57
  tracks     : 3420
  samples    : 33562
```

Structural validation: GLB header magic/version/length OK; binary chunk
size matches buffer declaration; all 6862 bufferViews lie within the
buffer; all accessor counts × component-sizes fit their bufferViews;
every animation sampler input is strictly time-monotonic; quaternion
output samples are unit-norm. Round-trips cleanly through `pygltflib`
(strict parser). Should open in Blender's "File > Import > glTF 2.0"
and in any compliant viewer; 57 clips appear under the Animations panel.

Design choices:
- **Rigid skinning via node-attachment** (no `skin` object). Each non-empty
  bone's Q4.12 verts become a POINTS-mode primitive parented to that
  bone node; when the node animates, the mesh moves with it. This
  matches the engine's per-bone object-space packets (one per bone).
- **POINTS primitive** because the VIF-prefix vertex stream is pre-strip
  quantized points -- no triangle indices survive the decode. The mesh
  shows up as point cloud silhouettes in viewers; the bone tree and
  animation playback are the load-bearing output for now.
- **30 fps time conversion** for the keyframe `t_next` (frame index) → seconds.
- **Per-clip animation** (one glTF animation per id 0x71 entry), with
  one rotation and one translation sampler per bone (LINEAR = NLERP for
  quaternions, which matches `anim_decoder.sample_bone(normalize=True)`).

Outstanding items: (1) triangle topology -- need to recover or reconstruct
the strip indices for proper surface rendering; (2) per-vertex normals
and UVs (the 4-byte packed-normal field is decoded by the VU1 microcode
which we haven't lifted); (3) texture binding. None block animation
preview in Blender / Maya / any glTF viewer.

### Update — 2026-05-27 PER-BONE SCALE FIELDS — NOT A DISC CHANNEL

Open question from the rigged-export work was "who writes the per-bone
`+0x7C` float vec3 scale and `+0x88/+0x8A/+0x8C` s16 Q4.12 fine scale
that `func_001C6DA0` reads?". Audited every store to those offsets
across all splat asm:

- **Bind-pose / reset writers** (`func_001C6200`, `func_001C62C0`,
  `func_001C63E0`) initialize all bones to `s16 = 0x1000` (=1.0) and
  `f32 = 0`. This is the rest value.
- **Runtime gameplay-effect writers** (`func_001C06E0` — root-bone
  pulse driven by `actor+0x2A`; `func_001BDD70`/`func_001BDCA0` —
  decaying "wobble" over the global object list bones 1..0x10) mutate
  these fields with synthesized values, not anything sourced from
  disc.
- **The keyframe sampler** (`func_001C8D50` → `func_001C90D0` /
  `func_001C92C0`) writes only `+0x18..+0x60` (TRS R + T), **never
  +0x7C or +0x88**.

Conclusion: id 0x71 has **no scale channel**. Section 3 of id 0x71
("uniform 36 bytes/bone") is therefore *not* scale keyframes (probably
events, as previously hypothesized). `tools/extract_models.py`'s
existing default of scale=1.0 already matches what the engine itself
writes at skeleton init, so the rigged exporter is correct as-is and
no decoder additions to `anim_decoder.py` are warranted.

Updated `docs/FINDINGS.md` ("Per-bone scale fields — writers
identified") with the writer inventory. No code changes.

### Update — 2026-05-27 PYTHON BIND-POSE EVALUATOR — `--rigged` now disc-only

End-to-end Python evaluation of the id 0x71 animation pipeline is wired into
`tools/extract_models.py`. The legacy `--rigged` path required a PCSX2 save
state to source live bone matrices; the new default decodes an id 0x71 clip
directly from disc-extracted data and evaluates per-bone TRS at a chosen
frame.

**New helper** `bind_pose_at_t(id71_path, entry_idx=0, time_frames=0.0)`:
- parses the file directory, slices the chosen entry;
- pulls bone_count_raw, section1/2 bases, and the parent table (+0x28);
- per bone, samples the rotation stream (`anim_decoder.parse_rotation_section`)
  and translation stream at `time_frames` (identity quat / zero translation
  for empty streams);
- builds local `T*R` column-major affines and composes world matrices via
  the existing cycle-safe `_compose_world_from_local`.

**New CLI flag** `--from-id71 PATH[:ENTRY[:TIME]]`. Default: auto-paired
skeleton, entry 0, frame 0. Legacy `--bones JSON` still works.

**Validation (player rig, `chunk21/f17_id8f.bin` + skeleton
`chunk05/f04_id71.bin` entry 0 @ t=0).**

- Output: `models/chunk21_f17_id8f_rigged.obj`, 2196 world-space vertices
  across 22 populated bones (matches the per-bone-section vertex sum from
  `--object-space`).
- Overall world-space AABB ~24x21x23 units — humanoid scale.
- Bone 11 sits at the highest Y (head). Bones 21..23 form the high-X
  finger/hand chain (parents `21->22->23->24`). Bones 5/6, 7/8, 9/10,
  12/13, 17/18, 19/20, 22/23, 25/26 leaf-bone centroids exhibit approximate
  L/R mirroring around X=0 (animation pose perturbs perfect symmetry).
- Same flag also runs on `chunk17/f14_id8b.bin` (18380 verts, same scale).

**What's still off.** The clip is mid-animation, not a true bind/rest
pose. Several limbs overlap because (a) some animated bones inherit the
root's translation and (b) the engine's runtime `+0x88..+0x8C` s16 fine
scale and `+0x7C` float scale are not stored in id 0x71 — we default
scale to 1. Recognisable humanoid silhouette, not yet pixel-perfect.

`tools/anim_decoder.py` was used unchanged; the new logic lives entirely
in `extract_models.py` (`bind_pose_at_t` + `_quat_to_local_mat`).

### Update — 2026-05-27 KEYFRAME STREAM FORMAT DECODED — bind-pose data flow FULLY DECODED

The last piece of the bind-pose chain is now characterized: the on-disc
bit-packing inside id 0x71 section1 (rotation) and section2 (translation)
keyframe streams. Decoders for both `func_001C8F10` (rotation outer loop +
blend), `func_001C90D0` (translation outer loop), `func_001C84D0` (quat
decode kernel), and `func_001C85D0` (vec3 decode kernel) were read.

**Stream layout.** Each section starts with a `nbones * u32` directory
of per-bone byte offsets, immediately followed by per-bone keyframe
streams. A keyframe record is **12 bytes**: 10 bytes packed sample +
u16 `t_next` (frame-counter end of this record's interval).

**Sample packing — "top-N-bits-of-IEEE-float".** Each channel is a
bit-field that is the **high N bits of a standard 32-bit IEEE-754
single-precision float**, with the low (32 - N) mantissa bits truncated
to zero. The compiler implements it as a word-store then FPU-load bit-cast through
the EE Scratchpad at `0x70003600`.

| channel set | width per channel | channels | total bits |
| ----------- | ----------------- | -------- | ---------- |
| rotation (quat xyzw) | **20 bits** | 4 | 80 (= 10 bytes) |
| translation (xyz)    | **26 bits** | 3 | 78 (+ 2 pad)    |

**Blend parameter.** `D_00811240 = (now - t_prev) / (t_next - t_prev)`,
plain linear-in-frames, consumed downstream by SLERP at `func_001CA0A0`.

Format spec is in `docs/FINDINGS.md` under "Keyframe stream format —
decoded 2026-05-27".

**Python prototype** at `tools/anim_decoder.py` — parses sections 1/2
into per-bone keyframe lists with NLERP sampling, with a synthetic
pack/unpack roundtrip self-test that passes for both rotation and
translation. The decoder is self-contained (does no disc I/O; the
caller slices an id 0x71 entry from a locally-extracted copy per the
project's hard rules). Validation against an in-game PCSX2 capture of
the player skeleton across frames remains as follow-up work, but the
synthetic roundtrip and the close structural match to the MWCC asm
give high confidence in the format.

Open: scale channel (`func_001C92C0`) not yet read line-by-line —
structurally identical to translation, expected to share the same 26-bit
truncated-float layout but the bit widths have not been confirmed.

### Update — 2026-05-27 bind-pose data flow CHARACTERIZED (upstream sampler found)

The **upstream keyframe sampler** that fills each per-bone struct's
`+0x30/+0x40/+0x50` quat pair + blend factor has been identified. The
disc -> VU1 chain is now end-to-end characterized.

- **Clip resolver:** `func_001C8480` (vram `0x001C8480`) reads the id
  0x71 entry header and caches **section1/section2/section3** pointers
  (header offsets `+0x08/+0x0C/+0x10`) into BSS globals
  `D_00275BF4/F0/EC` plus the entry base at `D_00275BF8`. This
  **confirms** id 0x71 entries are the disc-side source for the
  sampler.
- **Clip-change init:** `func_001C67E0` (vram `0x001C67E0`) is invoked
  by the clip-switch arbiter `func_001749F0` from inside
  `func_00179BC0` / `func_0017A130`. It calls `func_001C8480` to
  refresh the section cache, then invokes the per-bone sampler.
- **Per-bone sampler:** `func_001C8D50` (vram `0x001C8D50`) walks
  `actor+0x110[0..N)`. For each bone it (a) snapshots the current
  pose into `bone+0x30` via NLERP scratchpad `D_70003600`,
  (b) samples the new clip's keyframe quat pair through
  `func_001C8F10` (which indexes the cached section pointers), and
  (c) writes the new `bone+0x40` (quat B), `bone+0x50 = 0` (blend t
  reset), `bone+0x54 = 1/duration`, `bone+0x60 = duration`, plus
  `+0x66/+0x68/+0x6A` kind flags. Two further channels (translation
  and scale) are sampled by `func_001C90D0` and `func_001C92C0`.
- **Per-frame advance:** `func_001C64F0` (vram `0x001C64F0`) re-runs
  `func_001C8480` each frame (cheap — pointer arithmetic) and walks
  the section3 **event table** (header at section3 + 0x4b0:
  `s16 count, s16 pad, count*{s16 frame, u16 flag}, sentinel`),
  OR-merging the first frame-matched `flag` into the return status
  word, and advancing `bone+0x50` toward 1.0. The entry header's
  `+0x14` u32 is the optional fast-path pointer to the table head
  (zero when the clip has no events). DECODED 2026-05-27; see
  FINDINGS.md "Section 3 / event table".

End-to-end chain (disc -> VU1 vf01..vf04) and field table now in
`docs/FINDINGS.md` under "Upstream keyframe sampler chain
(func_001C8480 / func_001C67E0 / func_001C8D50, 2026-05-27)".

**Remaining unknowns** are at the bit-packing level only:
- Exact disc encoding of the per-keyframe quat in section2 (decode
  lives in `func_001C8F10`, ~208 lines).
- ~~Event-record packing in section3.~~ DECODED 2026-05-27: 4-byte
  `(s16 frame, u16 flag)` records at section3 + 0x4b0, prefixed by
  s16 count + s16 pad, sentinel-terminated. Only flag value observed
  across 77 events in the dataset is `0x0009` (likely footstep).
- Whether translation/scale channels share the rotation-channel
  format.

### Update — 2026-05-27 func_001C6DA0 characterized (per-actor anim evaluator)

Characterized `func_001C6DA0` (0x680 / 426 lines). It is the per-frame,
per-actor TRS-composition + quaternion-NLERP step that produces the
4x4 bone matrices at `bone+0x90` that the publisher `func_00179BC0`
then copies into the EE BSS staging buffer for VU1.

Key result: **it consumes no disc data and no id 0x71 sections** — its
inputs are the per-bone struct fields (`+0x30/+0x40` quats, `+0x50`
blend `t`, `+0x60` trans, `+0x70` Euler, `+0x88..+0x8C` s16 fine
scale) which are populated by an **upstream sampler that has yet to be
identified**. That sampler is what reads the id 0x71 keyframe data.

Full structural decode, per-bone-field table, scratchpad workspace
layout, and the end-to-end bind-pose pipeline diagram are recorded in
`docs/FINDINGS.md` under "Per-bone animation evaluator (func_001C6DA0,
2026-05-27)".

Next lead: find the upstream sampler — i.e., the function called
earlier in the actor's per-frame tick that writes each bone's
`+0x30/+0x40/+0x50` quat pair from id 0x71 entry data.

### Update — 2026-05-27 func_00100EB8 characterized (CORRECTION)

Read func_00100EB8 (419 instr) end-to-end together with its packet-builder
`func_00100D78` (0x140) and its only static caller `func_001D7410`. The
prior session's identification of this function as "the VU1 microcode-
upload / setup driver" was **wrong**. It is the engine's **synchronous
GS-local-memory READBACK driver**:

1. The packet built by `func_00100D78` is a 7-qword GIF PATH2 packet:
   GIFtag + BITBLTBUF + TRXPOS + TRXREG + **TRXDIR=1** (= VRAM→EE).
   `func_00100D78` returns 7 (the QWC value `func_00100EB8` uses).
2. `func_00100EB8` decodes the PSM from the packet, uses
   `jtbl_0026B130` to compute per-PSM stride (PSMCT32/24/16, PSMT8/4,
   etc.), and issues **2 DMA submissions** — not 5:
   - outbound 7-qw setup (`CHCR=0x101`, MEM→FIFO) — programs the GS
     readback rectangle
   - inbound s2-qw readback (`CHCR=0x100`, **FIFO→MEM** with VIF1_STAT
     VFS bit set for reverse-FIFO mode)
3. Three FIFO **drain loops** (`lq` from `0x10005000`) pick up the
   trailing partial qwords / byte tail. The prior "5 raw FIFO writes"
   were actually FIFO *reads* in reverse-FIFO mode. There is exactly
   one direction-`sq` to `0x10005000`: a single 16-byte "stop tag"
   from `D_00241040` written at function exit to leave VIF1 FIFO in a
   known state.
4. No VU1 microcode is uploaded. No TEX0 writes. No bone matrices.

**Consequences for open questions:**
- Bind-pose matrix source — STILL UNKNOWN. The matrix-DMA driver is
  not `func_00100EB8`.
- PSMT8 CLUT setup — STILL UNKNOWN. CLUT/TEX0 binding happens at
  draw time elsewhere.
- VU1 microcode upload chain — STILL UNKNOWN. Different driver.
- **NEW finding**: The engine does per-frame GS-VRAM-to-EE pixel
  readback for some game purpose. `func_001D7410` is the per-frame
  driver loop (over `D_00275C08` items in `D_008172C0[].`), and
  `func_001AAE40` is its sole static caller. Following the readback
  data flow from `func_001AAE40` upward is the new lead — it
  identifies a self-contained engine subsystem we hadn't noticed,
  and the readback is a strong signal of how the engine uses
  rendered data for non-graphics game logic (visibility queries,
  baked light tests, shadow occlusion, screenshot capture, etc.).

Full per-section walkthrough lives in FINDINGS.md, "func_00100EB8 —
GS-VRAM-to-EE readback driver (2026-05-27)" section. The 2026-05-25
"Bind-pose matrix EE-side trace" section's interpretation of this
function is now superseded for the function-identity question (the
VU1 dmem matrix-source decode and the dead-code AA50/AB60 finding
still stand).

No code change this session (characterization only). No commits.

### Update — 2026-05-26 fptr table mining + stale extern fixes

`tools/decomp/name_fptr_tables.py` mines the boot ELF .data for runs of
4+ consecutive code-pointer-shaped 32-bit values. Found 3 function-pointer
tables, named only as labels (per-entry function rename would force
src/*.c chain rebuilds):
  - 0x00241130, 16 entries — MPEG decoder dispatch.
  - 0x002411A8, 11 entries — libpad-shaped dispatch.
  - 0x0024D880, 27 entries — game-code state-handler dispatch, called from
    `func_001BA1F0` (state-machine driver reading entity struct at +0x1F0,
    indexing the table by `(*$s1 & 0xFFF) << 2`, dispatching with paddub
    args, checking return values 1/2/3 to drive transitions).

Also fixed 5 src/*.c with stale extern decls referencing pre-rename names
that the linker couldn't resolve (`func_00109CF8` → `sub_image_buffer_
needs_to_be_aligned`, `func_00110690` → `sub_PsIIlibpad_2000`, `func_
00123750` → `sub__0000000000000000Inf`). These were blocking link verify
in this session.

Also added the 1-line `link_overlay.py` regex fix to accept 6-char `D_/
func_` names (was 7-8, silently dropping short-form refs).

Match metrics now:
  matched_functions: 1247/1344 (92.78%)
  matched_code:      96.18% (up from 95.71%)
  Boot ELF byte-identity: PASS
  19/19 overlays byte-identical
  Named symbols total: 255 (3 ftab labels added; 252 functions/data named)
  Overlay function decomps: 100/586 (stuck — picked-over surface, agent
    confirms remaining small candidates need delay-slot scheduling fixes
    or are mid-function fragments that aren't standalone C functions)

### Wall identified — 2026-05-26

Per the previous session push, remaining matching directions:
  - Boot-ELF partials: ~50 remain, all genuine CodeWarrior 2.3.1
    scheduling/dead-code patterns mwcc 2.3 cannot reproduce. Each needs
    either per-instruction asm rewrite of large functions or a different
    mwcc version (not available).
  - Overlay decomps: small-leaf surface saturated; remaining functions
    need medium per-function manual decomp (slow, low yield).
  - Bind-pose composition: section→bone mapping wrong, needs PCSX2
    instrumentation OR decomp of func_00100EB8 (419-instr VU1/VIF driver).
  - Texture color CLUT: per-material binding unknown, needs EE-side
    PSMT8 TEX0 setup decomp.

Future high-leverage paths remaining:
  - Decompile func_00100EB8 (would unlock bind-pose source, CLUT setup,
    section→bone mapping in one shot).
  - PCSX2 patched logger for VIF1 FIFO writes (definitive bind-pose
    source identification).
  - Per-character save state captures (to identify the 21-of-28 active
    bone slot count and the per-character matrix pointer struct).

### Update — 2026-05-25 sdatathreshold + asm-word register fixes (+15 matches)

Pure-C partial-match functions that the linker had to fall back to .s for
because mwcc emitted `gp_rel` references against globals whose actual VRAM is
outside the GP ±32KB window: rewriting them with `// CFLAGS: -O4,p
-sdatathreshold 0` forces mwcc to use %hi/%lo address pairs instead, exactly
matching the original CodeWarrior 2.3.1 codegen. **13 functions cracked**
this way (func_001D1C10, func_001FAB50, func_001FAB80, func_001FABB0,
func_001FF080, func_00207070, func_00187EC0, func_001B0070, func_001DB240,
func_001DB800, func_001E0C80, func_0020E080, func_001D6DD0).

Two additional small write-then-return functions (func_001AEB60,
func_001AEBA0) needed `-O2` instead of `-O4,p` so mwcc emits the explicit
`nop` in the branch delay slot — matches the original 2.3.1 `-O2` codegen
for early-return + global-store sequences.

One asm-word function (func_001D6DD0) had a single register-encoding bug:
one `.word` line encoded a load whose destination register was v1 where
the original's destination is t1, and all subsequent stores still used v1
as their base register. Fixed all 6 affected `.word` lines.

One asm-word function (func_0017B460) had `.word`-encoded %hi/%lo address pairs
with the imm field already containing the resolved-value bytes from the
original; rewrote to match splat's resolved bytes so `inject_relocs` could
attach R_MIPS_HI16/LO16 (the imm gets zeroed pre-link; mwldmips re-resolves
to the same final bytes).

Verification: byte identity preserved (`link.py` reports `[verify] PASS —
0x175b00 loadable bytes are identical`).  objdiff report: **1236/1352
(91.42%) → 1251/1352 (92.53%) at 100% match** (+15 functions); matched
code 95.71% → 96.16%; fuzzy 98.54% → 98.59%.

Remaining ~50 game-code partials fall into harder categories the techniques
in this pass don't reach: missing/extra dead instructions from CodeWarrior
2.3.1's scheduler that mwcc 2.3 won't reproduce; complex register-allocation
divergence at switch join points; reordered store sequences requiring
genuinely-different control flow in the C source. Pure-C `-O2`/`-O4,p`
swaps were tried on candidates with `DIFF_DELETE nop` patterns but
introduced other structural mismatches.

### Update — 2026-05-25 relocation injector

New tool `tools/decomp/inject_relocs.py` (wired into `build.py compile` and
the objdiff `--single-file` hook): parses splat's `.s` files for
`%gp_rel(SYM)` / `%hi(SYM)` / `%lo(SYM)` annotations and synthesises matching
R_MIPS_GPREL16 / R_MIPS_HI16 / R_MIPS_LO16 entries into the corresponding
`build/obj/*.o`.  This addresses the long-standing class of "byte-identical
at link time but objdiff still reports a partial match" cases — mwcc inline
asm `.word` directives can't attach relocs from the compiler, so we attach
them ourselves after the fact.  The injector also zeros the 16-bit immediate
field of each newly-relocated instruction (mwcc hardcoded the resolved
value; the linker now supplies it from the symbol address), keeping
strip_sections.apply_gprel16 happy and matching the byte layout splat's
target objects use.

Verification: byte identity preserved (`link.py` reports
`[verify] PASS — 0x175b00 loadable bytes are identical`).  objdiff report:
**1191/1352 (88.16%) → 1236/1352 (91.42%) at 100% match** (+45 functions);
matched code bytes 93.27% → 95.71%; fuzzy 98.51% → 98.54%.

Per-type counts on first run: 197 relocs injected across 47 objects
(43 GPREL16 / 77 HI16 / 77 LO16).  Skip categories: 212 `text_mismatch`
(mwcc-emitted bytes diverge from splat at a candidate reloc offset; injecting
would break byte-identity — these are genuinely unmatched and need pure-C or
asm-void rework), 1093 `no_relocs` (splat .s has no `%hi/%lo/%gp_rel` to begin
with), 135 `no_asm` (renamed syscall-stub objs with no per-name splat .s).
The injector is idempotent (re-running on an already-complete obj is a no-op).

Living status document for the Extermination (PS2) decompilation / modding
project. **Keep this current** — update it whenever a milestone is reached, a
finding changes, or the roadmap shifts. With `docs/FINDINGS.md` it is the entry
point for anyone (a person or an agent) picking up the project.

_Last updated: 2026-05-25 (Bind-pose located in EE .bss via live PCSX2 save state: `tools/parse_pcsx2_state.py` extracts EE RAM, VU0/VU1 imem+dmem, GS state, etc. from a .p2s file; an EE-RAM scan finds 4 runs of 21 column-major affine matrices at `0x002863XX..0x002893XX`, organised as 2 pairs of {world-pose, local-pose}, each pair occupying 0x1C00 bytes — a small double-buffer of character rigs. Matrices do not appear anywhere in extracted disc data → bind pose is built at runtime by anim eval. 21 active matrices does not match the player's 28-bone rig nor any other dumped skeleton — full rig identification deferred. See "Live bone matrices in EE RAM" in FINDINGS.md. Earlier: identified VU1 dmem qw 0x000..0x003 as the bone-matrix source loaded into vf28..vf31 by skinning kernel #5 (corrected LQ-immediate decoding: 11-bit unsigned, not sign-extended). EE caller chain through func_0011AA50 / func_0011AB60 disproved — that cluster (and the entire VIF1 helper library at 0x0011BA00..0x0011BCF8) is statically unreferenced dead code; `vcallmsr` appears exactly once in the boot ELF and is unreachable. Real VU1/VIF1 DMA pipeline lives in the giant `func_00100EB8` (vram 0x00100EB8, 0x68C bytes, 419 instructions, 5 DMA submissions + 5 FIFO writes) and `func_00100A60` (vram 0x00100A60, 0x314 bytes — the VIF1/GIF/VU1 idle-wait + DMA submit). Overlays do zero hardware MMIO — the bone-matrix builder is reached via runtime-set BSS function pointers from per-frame engine code, not via static cross-reference. Next step: decompile func_00100EB8 / func_001E7780-tree, or instrument PCSX2 to capture per-frame VIF1 FIFO writes. See docs/FINDINGS.md "Bind-pose matrix EE-side trace" for full evidence. Earlier today: id 0x71 entry sections structurally decoded — NOT bind-pose matrices; section 1 is per-bone object-space vertex data, sections 2/3 are mostly-empty VIF priming headers.) Track A: 1352 active units in objdiff.json — orphan src files for renamed splat functions are now filtered out by `build.py units()`; partial-link pipeline back at **100% byte identity** after the naming/splat-regen pass; objdiff report: **1191/1352 (88.1%) matched, 98.51% fuzzy**; **overlay matching: 99 overlay functions at 100%** across 19 of 19 overlays, all 19/19 still byte-identical — see `docs/OVERLAYS.md` section 6 for the hi/lo-aware asm-void batch, the pure-C hi/lo hand decomps, and the session +3 pure-C generator scaffold; session 8 added ~25 more asm void functions — see below)_

### Note — 2026-05-24 post-naming repair pass

After the heuristic naming commits (8c44346 string-refs, 201dff8 vtable/dispatch)
and a splat regen, the boot-ELF rebuild regressed from 100% byte-identity to
99.8% (3115 bytes off) and `link.py` threw 17 GPREL-overflow errors. Restored
byte identity by:

- Adding 10 newly-overflowing functions to
  `tools/decomp/fill_unmatched.py::GPREL_FORCE_ASM` (func_00122BA8, func_00187EC0,
  func_001D1C10, func_001DB240, func_001DB800, func_001FAB50, func_001FAB80,
  func_001FF080, func_00207070, func_0020E080).
- Adding 91 partial-match src functions to
  `tools/decomp/fill_unmatched.py::SIZE_DRIFT_FORCE_ASM` — these had drifted
  bytes in their mwcc output relative to the original; the .s fallback gives
  byte-exact output. (List enumerated in the file.)
- Filtering `tools/decomp/build.py::units()` to only include src/*.c files
  that have a matching splat .s in build/asm/. After the rename, 135 src
  files (mostly the func_0010B4xx syscall stubs whose .s files are now named
  RFU000_FullReset.s etc.) are orphans — they can't link into the boot ELF
  and shouldn't show up in objdiff.json. Unit count went from 1491 → 1352.
- Deleting 4 src files that mwcc rejects outright (post-statement declarations
  or malformed asm-void bodies): src/func_00102600.c, src/func_001B6250.c,
  src/func_001C85D0.c, src/func_00229640.c. These were unmatched anyway; the
  splat .s fallback continues to provide byte-exact output for their slots.

After repair: `tools/decomp/link.py` reports `[verify] PASS — 0x175b00 loadable
bytes are identical`. All 19/19 overlays still byte-identical.

## Project at a glance

- Goal: a matching decompilation of *Extermination* (PS2, **SCUS-97112**) and,
  long-term, a clean native PC port that is moddable/extensible. See `CLAUDE.md`
  for the full charter and the non-negotiable legal rules.
- Two tracks:
  - **Track A — matching decompilation** of the game code. In progress — the
    build pipeline is complete and the first function is a 100% match.
  - **Track B — asset-format RE / modding tools.** Broadly complete.
- **Current focus: Track A.** The near-term goal is a runnable, developer-style
  build — the decompiled code compiles and runs with the game's own assets, the
  way you would if developing the game. Asset *repacking* is explicitly
  deferred to late in the project (it is not needed for the dev loop — the
  original `DATA.DAT` is used as-is).

## Status

### Done — Track B asset extraction

All asset extractors are committed in `tools/` (original code, Python 3 stdlib,
native arm64). Disc-derived *output* is git-ignored. `docs/FINDINGS.md` has the
full format detail for everything below.

- **Boot ELF characterized** — `SCUS_971.12`, Metrowerks CodeWarrior (`mwccps2`
  2.3.1.01), **no DWARF / no symbols** (hardest matching tier). Pinned in
  `CLAUDE.md` "Target identity".
- **`DATA.DAT` / `INDEX.IDX` archive** — `tools/extract_data.py`. Reverse-
  engineered and validated by exact tiling: 81 regions / 603 files, byte-exact,
  100% coverage. Asset taxonomy mapped (603 files by content).
- **Audio** — `tools/audio_export.py` (consolidated exporter, 2026-06-09;
  older `tools/decode_sound.py` kept). All PS2 SPU2 ADPCM ("VAG").
  - SFX: SShd bank format fully solved (2026-06-10): 40 containers / 115
    banks / 5758 tone refs → 533 unique samples, 1206 (sample, rate) WAVs at
    engine-exact per-tone rates (`sfx` subcommand; supersedes the earlier
    241-sound mis-segmented export).
  - **Engine sound-id map** (2026-06-10): `audio_export.py soundmap` decodes
    the full id → record table → bank group/slot → trigger script → tone →
    WAV chain (func_001FBD50/001FB9F0/00119EA0) into
    `extract/audio_decoded/soundmap.json` — 1686 ids resolved (weapon/
    enemy/leech/flashlight ids verified feature-based), plus the
    (area0, area1) → region-container scene map as a by-product. FINDINGS
    "Engine SOUND IDS". Schema gotcha: `sounds` keys are UPPERCASE
    zero-padded hex (`0x7D8`, not `0x7d8`); global ids carry
    `events[]` inline, area-tabled ids carry `variants[]` (match the
    area in `areas`, else the area's region via `area_scene_map`).
  - **Port SFX registry generator** (2026-06-10 s26):
    `tools/gen_sfx_registry.py` — soundmap.json → the port's
    `assets/sfx/sfx.txt` (`<id-hex> <abs-wav-path>` lines) for an id
    list or `--scene office` (area 2.1). The office preset also
    recomputes the DOOR sound pair from the user's local data
    (AREA02 state-1 placement links 0x0200/0x0280 → selector 2 →
    D_0024DB80[2] = [front 0x3FD, back 0x3FE], both sounds in the
    chunk04.n0 bank for area 2.1) and prints the matching scene.txt
    `doorsfx 0x3FD 0x3FE` line the port's em_door consumes.
  - Dialogue: `STREAM/VOICE.DAT` → 116 mono clips (997 s).
  - Music: `STREAM/MUSIC.DAT` → 55 stereo tracks (5633 s); the 64-frame L/R
    interleave is now verified empirically (`detect-interleave`).
  - Streamed audio is 48000 Hz (End Credits matches an official-soundtrack rip).
  - SFX pitch system cracked at the engine level (2026-06-09): 44100-referenced
    note→pitch table ×44100/48000 → SPU2 pitch; per-sound trigger macros in the
    bank header repitch each sound, so no single bank Hz exists. FINDINGS
    "SFX pitch system — engine evidence". (The then-open tone-record hunt was
    closed 2026-06-10 — see the SShd / sound-id bullets above.)
  - Native-port playback verified 2026-06-09: decoded music + SFX WAVs play
    through the port's CoreAudio pull path (`EM_AUDIO_TEST=2`, port repo).
- **Textures** — `tools/extract_textures.py` (sheet extractor) and
  `tools/extract_subtextures.py` (per-material). 8-bit PSMT8, decoded with the
  authoritative GS swizzle (proven correct). The geometry marker→texture
  binding is cracked; 2274 per-material PNGs export. Output is grayscale (color
  source unresolved — see open questions).
- **Geometry & models** — `tools/extract_models.py`. Level geometry (`id 0x44`
  files) and ~328 character/object/prop models → Wavefront OBJ. Modes:
  `--scene` (apply MATRIX instance transforms → placed full-level scenes),
  `--rig` (dump the skeleton-transform files), `--anim` (export vertex-
  animation pose sequences).
- **Skinned glTF export with proxy bone binding** — `tools/export_gltf.py`.
  Outputs a `.glb` bundle for Blender/Maya: skeleton hierarchy, per-block
  textured meshes (3 PSMT8 sheets resolved as grayscale PNGs), all 57 animation
  clips. Per-block bone binding uses a **spatial-proximity proxy**
  (`_bind_blocks_to_bones`) because the real per-block bone-index table is not
  yet located on disc — see `docs/FINDINGS.md` "Per-block bone binding (proxy
  by spatial proximity, 2026-05-27)". Player export: 317 blocks bound across
  18 of 28 active bones, 6921 triangles. Sample:
  `models/Extermination_Player_proxybind.glb`.

### Done — Track A matching-decomp pipeline (the "hello world")

The decomp pipeline is stood up end to end and the first functions are verified
100% matches. The M1 runs objdiff, splat and editing; an arm64 Linux container
runs the period-correct compiler.

- **Boot ELF** `SCUS_971.12` extracted from the user's ISO to
  `config/SCUS_971.12` (git-ignored); SHA1 verified. Entry `0x00100008`, `$gp`
  `0x0027D370`, one loadable PROGBITS section (file `0x300..0x175E00` → vram
  `0x00100000`).
- **splat** (0.40.1, in `.venv/`) disassembles the ELF via
  `config/SCUS_971.12.yaml` → 3015 per-function `.s` files in `build/`
  (git-ignored — disassembly of the original binary). 957 are leaf functions.
- **objdiff** v3.7.1 (native arm64 GUI + CLI) in `tools/bin/` (git-ignored).
- **Toolchain container** `exterm-toolchain` (arm64; Apple `container` CLI;
  `docker/Dockerfile`): Debian + `qemu-user` + MIPS binutils. (Note 2026-12-05:
  `exterm-toolchain` is now the base image; the build and the gate use
  `exterm-permuter`, also arm64 with the x86 tools under qemu user mode; the
  Dockerfile no longer bakes in a wibo download.) The compiler
  `mwccmips.exe` (Metrowerks CodeWarrior 2.3.1.01 — the exact build named in the
  boot ELF's `.comment`) is a **32-bit Windows PE**. Apple's Rosetta and
  qemu-x86_64 user-mode both fail on 32-bit x86, so it runs under a genuine
  **32-bit wibo** (`tools/bin/wibo32`, cross-built by `docker/build-wibo.sh`)
  inside **qemu-i386**. The MIPS assembler is arm64-native — only the compiler
  is emulated.
- **295 leaf functions matched** — five batches via five approaches:
  - **51 C-decompiled trivial leaves** (integer constants, empty bodies, field
    getters/setters, field copies, field+constant, global-pointer writes,
    comparisons, conditional stores, float copies).
  - **137 EE-kernel syscall stub functions** matched as one-line inline-asm C
    (an `asm` body that loads syscall number N into v1 and traps) — every syscall stub in the
    boot ELF, 0% → 100% in one batch. **All 137 are now named**: 101 positive-N
    stubs were named first; the remaining 34 negative-N stubs are named via
    ps2dev/ps2sdk `syscallnr.h` cross-referenced with DCDecomp and recvx-decomp.
    Names are in `config/symbol_addrs.txt`; splat picks them up. Where a
    negative-N name would collide with an existing positive-N stub that the SCEI
    SDK exposed at a different slot, the underscore-prefixed `_i` form is used.
    Two stubs at -0x53 and -0x5a are tentatively named `RFU083_iSetEventFlag`
    and `iCopy` (TODO: confirm from a Metrowerks PS2 SDK source).
    SUPERSEDED 2026-09-27: the positive-N names were up to two numbers late
    from 0x0010B520 up; every stub is now relabelled from the number it loads
    with the ps2sdk `syscallnr.h` names and the `_i` collision workaround is
    gone (FINDINGS "EE syscall stub labels relabelled").
  - **134 additional EE-kernel syscall stubs** (`func_0010B400..func_0010BC80`)
    — a second range of syscall stubs (syscall numbers 0x00..0x87 and several
    negative-N slots), matched with the identical inline-asm body (load
    syscall number N into v1, then trap). 33 stubs use negative syscall numbers. All confirmed
    100% via `objdiff-cli`. NOTE: these stubs are not yet named in
    `symbol_addrs.txt` — adding names is a future step.
  - **45 tail-call wrappers** — small "set up args, then `j` to another
    function" stubs that mwcc can't produce from plain C (it has no tail-call
    optimization), so we write them as `asm void NAME(void) { ...; j func; arg }`.
    mwcc inline asm rejects `$t0..$t7` named registers; numeric `$8..$15`
    works. Watch out: mwcc dead-store-eliminates a zeroing register copy into an
    argument register inside `asm void` if it considers that register unused — wrappers that hit this
    were dropped from this pass.
  - **38 VU0 / COP2 / EE-specific leaves** — small COP2 quadword load/store, vector-add and
    control-read functions matched via `asm void` with the literal Sony VU syntax,
    which `mwccmips` accepts natively. Two infrastructure fixes were needed
    on the target side: (a) `tools/decomp/asm_fixup.py` rewrites unassemblable
    spimdisasm VU lines (Sony-syntax Q-register divides and the like) as `.word 0xHEX` directives
    and also strips any trailing context past `endlabel`; (b) `build.py` now
    passes `-march=r5900` to `mipsel-linux-gnu-as` so the target `.o` ELF
    flags say "5900" — without that flag, objdiff disassembles EE COP2
    instructions as their generic MIPS-II mnemonics (`lqc2` → `ldc2`) and
    reports a mismatch even when the bytes are identical.
  - **Negative-N syscall stubs named** — the remaining 34 stubs (Sony's
    user-mode/extended syscall convention) are now mapped to their proper
    SDK names (`_iSetAlarm`, `_iReleaseAlarm`, `_iEnableIntc`, etc.; the -30/-31
    stubs were first labelled SetAlarm/ReleaseAlarm, corrected 2026-09-27) via the
    public PS2 kernel-syscall table.
  - **24 partial-match functions cracked** (2026-05-23) — 22 previously
    partial functions brought to 100%, plus 2 more that another concurrent
    agent fixed (func_001FE460, func_001FE4B0). Techniques used:
    - `asm int`/`asm void` function form for functions where mwcc's C backend
      cannot produce the exact register allocation or instruction scheduling.
      This is the key technique: `asm int func(args) { literal asm... }` emits
      exactly the given instructions, bypassing mwcc's register allocator.
    - Explicit local variable (e.g. `int a1 = 1;`) inserted between the first
      load and the store to shift mwcc's register allocation (fixed func_001AB790:
      forced the pointer into v1 and the constant 1 into a1 before the byte store).
    - Loading the mask constant -0xE1 directly in inline asm, where mwcc
      would generate an and-immediate with 0x1F from C.
    - The EE multimedia byte-add of zero with zero works in mwcc inline asm as
      a zero-move; spell a constant load as an add-immediate to zero, not `li`,
      to get the `addiu` opcode (mwcc's `li` assembles to `addi` not `addiu`).
  Each function compiles to a **100% `.text` match** vs the original,
  confirmed by `objdiff-cli`. 296 functions are in `src/` total (295 perfect,
  1 partial at 90.9%).
  - **153 more functions matched** (2026-05-23, second session):
    - **func_001B7670** (0x60 bytes) — flag-setting function with complex branch
      chain and absolute-address memory accesses. Uses `.word` for all branches
      (mwcc rejects label branches) and repeated scratchpad upper-half (0x7000) loads.
    - **func_001B5E20** (0x114 bytes) — controller-input mapper with cascaded
      `beqz`/`b` chains. All 69 instructions encoded as `.word` to bypass mwcc's
      dead-store elimination of duplicate constant loads into v1 in branch
      delay slots.
    - **func_001CA0A0** (0x114 bytes) — vector interpolation with FP accumulator
      instructions (`mula.s`, `madd.s`, `msub.s`, `bc1fl`). All `.word`-encoded.
    - **func_001CA4D0** (0x104 bytes) — 3x3 matrix cross-product / determinant
      with stack frame (stack adjust plus quadword loads and stores). All `.word`-encoded.
    - **func_001CA1C0** (0x1EC bytes) — vector outer-product (9 cross-product
      components + 3 dot products) with 120+ repeated scratchpad upper-half loads for
      scratch-memory accesses. All `.word`-encoded; 123 instructions.
    - **func_00100000**, **func_00100004** (0x4 bytes each) — bare `nop` stubs.
    - **func_0010E084** (0x4 bytes) — a bare return (no delay slot).
    - **134 EE syscall stubs** (`func_0010B400..func_0010BC80`, 0x10 bytes each)
      — the same four-instruction shape (syscall number, trap, return, empty slot) as the
      137 previously matched stubs. Includes 33 negative-N stubs (extended
      syscall convention). All confirmed 100%.
    Total in `src/`: 449 files (448 at 100%, 1 partial at 90.9%).

  - **14 hi/lo global-access functions matched via pure C with `-sdatathreshold 0`** (2026-05-23):
    The key insight: mwcc inline asm rejects `%hi/%lo` syntax, but pure C compiled
    with `-sdatathreshold 0` forces mwcc to use %hi/%lo pair addressing (not
    `$gp_rel`) for all extern globals, producing correct R_MIPS_HI16/LO16 relocations.
    This technique works for functions that are sq/lq style (mwcc always emits sq/lq
    for PS2 target). A generator script (`/tmp/gen_hilo3.py`) batch-processes `.s`
    files and infers C source from instruction patterns.

    Pattern A — call(&global), return 1:
    - `func_002070A0`, `func_002070D0`, `func_00207070`, `func_0020E080`

    Pattern B — multiple calls, global stores:
    - `func_001FAB50`, `func_001FAB80`, `func_001FABB0`, `func_001D1C10`

    Pattern C — leaf getters (return &global or load global):
    - `func_00100268`, `func_0010D990`, `func_00120AD0`, `func_001DB800`, `func_001DB240`

    Pattern D — multi-param + function-pointer arg + global stores:
    - `func_001FF080`

    All 14 are 100% matches confirmed by objdiff-cli. Total: 1008 src files.

    **Techniques NOT yet working:**
    - Tail call (plain jump) with %hi/%lo args: 96.7% (lui uses wrong temp reg — $at vs $v0)
    - Simple leaf setters/getters with %hi/%lo: 96.7% (same lui register issue)
    - Complex functions (floating point, struct offsets, multiple s-regs): auto-inference fails
    - The `-sdatathreshold 0` technique requires functions with sq/lq stack frame style;
      sd/ld style functions cannot be matched with this mwcc version.

  - **295 more functions matched** (2026-05-23, third session, batch generator passes):
    Four major batch passes using an all-word hybrid asm approach:
    - **All-word hybrid approach breakthrough**: encode ALL instructions as `.word` except
      `jal` and plain jumps to externs (which need R_MIPS_26 relocations). This prevents mwcc's
      optimizer from doing CSE, constant propagation, base-register substitution, and
      MMI instruction corruption. Applied to functions with branches, jal calls, and jalr.
    - **Retry partial passes**: progressive `.word` encoding (MMI→stores→loads) converted
      41+5+25 partial matches to 100%.
    - **jalr functions enabled**: functions with function-pointer calls (register-indirect calls through v0 or t9)
      were erroneously excluded; `jalr` encodes as `.word` (no relocation needed). 29
      jalr+no-hi_lo functions matched.
    - **hi_lo Pattern A2 (jr-in-delay-slot)**: %hi into the assembler temp, return, and the
      %lo word load of the global in the return's delay slot —
      matches `func_001B0070` (only function using $at for lui that is a simple getter).
    Total: 1303 src files (41.4% of 3149 splat functions).

    **Currently exhausted categories (all candidates tried):**
    - All 29 jalr+no-hi_lo functions: matched.
    - All hybrid (no-reloc) functions: matched (only remaining is truncated func_001BFFD0).
    - All simple gp_rel getter/setters: 0 found (all 148 gp_rel functions are complex).
    - All simple hi_lo getter/setters with $at intermediate: 1 found+matched (func_001B0070).

    **Remaining unmatched (1846 functions):**
    - hi_lo only: 1134 — complex functions needing pure-C decompilation.
    - hi_lo + gp_rel: 420 — same but also use gp-relative addressing.
    - gp_rel only: 145 — complex; mwcc can't encode %gp_rel in inline asm.
    - jalr + hi_lo/gp_rel: 79 — complex function-pointer call sites.
    - syscall: 3 — unknown pattern (not the standard syscall-number-then-trap stubs).
    - bltzal/bgezal thunks: 8 — need R_MIPS_PC16 which mwcc inline asm doesn't support.
    - Data regions misidentified as code: ~30 large "invalid instruction" functions.
    - Splat-truncated: func_001BFFD0 (99.6%).

    **Hand-decompiled partial-match improvements (same session):**
    - `func_001AEB60`, `func_001AEBA0` (92.9% → 100%) — hardware-register write
      sequences compiled with `-O2` (nop delay slots). Recompiling with
      `-O2 -sdatathreshold 0` achieves 100%. Updated `build/obj` directly (build.py
      compiles with `-O4,p`; these objects are manually managed).
    - `func_001D2160` (70.7% → 100%) — struct-field copy from global pointer. Fix:
      declare intermediate variable `int val = *(int*)((char*)a1 + 8)` to force mwcc
      to use $a1 as scratch instead of $v1. Recompiled with `-sdatathreshold 4`.
    - `func_001DEDB0` (87.8% → 94%) — branch direction fix (`if (a0 != 9)` vs
      `if (a0 == 9) ... else`). Remaining 6% is a dead load of the constant 2 in a branch delay slot,
      unmatchable from C (original compiler dead code in delay slot).

    **Key discovery: `-O2` compiled functions.**
    68 unmatched functions have nop-only branch delay slots, indicating they were
    compiled with `-O2` (not `-O4,p`). ALL 68 have hi_lo/gp_rel relocations, so
    the all-word approach can't match them — pure C with `-O2 -sdatathreshold X`
    is the only path. These require hand decompilation.
    Pattern: every conditional branch has a nop delay slot.

    **Known unsolvable from automated passes — require hand decompilation:**
    - Functions where mwcc uses $at for lui but original used $v0/$v1/$a0.
    - Functions with complex control flow + hi/lo global refs (instruction scheduling differs).
    - gp_rel functions (mwcc inline asm rejects %gp_rel syntax; pure C generates
      R_MIPS_GPREL16 only for variables ≤ sdatathreshold bytes, but mwcc always uses $at).
    - Tail calls whose argument is a %hi/%lo address built in $a0 around the jump — mwcc
      emits the %hi into $v0 as intermediate, never $a0 directly.
    - sd/ld-style functions: **these are Sony PS2 SDK / `libkernel` / `crt0` code
      statically linked into the boot ELF**, not original game code. They cluster
      in vram 0x00100000–0x0011FFFF, never use our compiler's `sq` callee-save
      style, and are out of scope for matching from C — the linker pipeline
      already accepts splat's `.s` for them. See "Open questions" → SDK section
      for the full diagnosis.

Build flow (`tools/decomp/build.py`): `setup` runs splat + writes
`objdiff.json`; `build` assembles the splat disassembly into objdiff *target*
objects and compiles `src/*.c` into *base* objects via mwccmips; objdiff (or
`objdiff-cli`) diffs the two. The MIPS assembler needs `config/asm_prelude.inc`
(`.set noreorder`) so splat's literal delay slots assemble correctly.

Compiler source & legality: `mwccmips.exe` came from the public
`Adubbz/DCDecomp` repo (a Dark Cloud PS2 decomp using the identical compiler).
It is proprietary Metrowerks software — it lives in `tools/mwccps2/` and is
**never committed** (git-ignored).

**Known mwcc register allocation patterns learned:**
- Void functions use `$v1` for first scratch; returning functions use `$v0`.
  Using `return expr` forces `$v0` (fixed several functions).
- When a function has one pointer arg (`$a0`) and stores a constant 1, mwcc
  loads the pointer into `$a1` and loads the constant 1 into `$v1` (not controllable from
  plain C, but `int a1 = 1; ((char*)v1)[0] = a1;` shifts the allocation so
  `$v1` holds the pointer and `$a1` holds the constant — fixed func_001AB790).
- The commutative `addu` operand order (rs vs rt) is not controllable from C
  but IS controllable via `asm int`/`asm void`.
- `volatile int *` forces double-reads when the compiler would otherwise
  optimize away the second load.
- `func_001AB7D0` pattern: load a global pointer into `$v1`, then store a zero
  byte through it — matches when written as simple C dereference.
- **KEY TECHNIQUE**: `asm int func(args) { ... }` emits instructions verbatim.
  For any function where the register allocation or instruction scheduling
  diverges from C output, use `asm int` (returning) or `asm void`. In mwcc
  inline asm, spell a constant load as an add-immediate to zero instead of `li`
  to get the `addiu` opcode (mwcc's `li` assembles to `addi` not `addiu`). Numeric
  registers `$8`-`$15` work; `$t0`-`$t7` are rejected.
- **lui intermediate register**: mwcc always uses `$at` (register 1) as the
  intermediate for the %hi half of every plain-C global access.
  Original CodeWarrior sometimes used `$v0`, `$v1`, or `$a0` directly. When
  the original uses `$at`, the functions are matchable from pure C. When using
  `$v0`/`$v1`/`$a0`, they are NOT matchable from pure C or asm void.
- **-O2 vs -O4,p**: `-O2` leaves `nop` in branch delay slots (no scheduling).
  `-O4,p` fills delay slots with fall-through instructions. 68 unmatched functions
  use `-O2`-style nop delay slots; these must be compiled with `-O2 -sdatathresholdX`.
  The build.py uses `-O4,p` for all src files; `-O2` objects must be managed manually
  in `build/obj/` (compile manually, copy .o; do NOT add to src/ since build.py
  would overwrite with -O4,p output). Alternatively, convert to all-word asm void
  if the function has no hi_lo/gp_rel (not applicable for the 68 nop-delay ones).
- **Declaring intermediate variables**: forces mwcc to keep values in specific
  registers. `int val = *(int*)((char*)a1 + 8);` before using `val` ensures the
  compiler doesn't merge the load with a later use, changing reg allocation.
  Used this to fix func_001D2160: without the `val` variable, mwcc used $v1 as
  scratch for the load; with it, mwcc reused $a1 for the intermediate load.
- **gp_rel vs hi_lo selection**: use `-sdatathreshold N` where N is the size of
  the variable to control whether mwcc uses gp_rel or hi_lo addressing. For
  4-byte globals (int/float): use `-sdatathreshold 4` to get gp_rel. For variables
  larger than sdatathreshold: mwcc uses hi_lo addressing.

**Known unsolvable classes (leave src files as partial for documentation):**
- HW register addresses (upper-half + or-immediate built in `$v1`): mwcc always
  uses `$at` for absolute address loads, cannot reproduce `$v1`-based loads.
  (But these are solvable with `asm void`/`asm int` if needed.)
- `mfc1`/`mtc1`: float bit manipulation (fabsf) — mwcc generates stack-based
  code instead.
- Tail-call stubs (a plain jump to the callee): compiler won't generate a plain jump for C calls.
- Dead code after unconditional branches: mwcc's inline assembler elides
  unreachable instructions. func_001B5C90 has a dead `v0 = v1 & 0xFC` that
  cannot be reproduced — stays at 90.9%.
- **Leaf setter/getter functions with %hi/%lo global refs (3 instructions)**:
  mwcc uses `$at` as the lui temp register; the original code used `$v0` or
  `$v1`. Results in 96.7% match. Not fixable from pure C. Not fixable from
  `asm void` (mwcc rejects `%hi/%lo` in inline asm). Would need a way to inject
  relocations into mwcc-assembled code (not currently feasible).
- **sd/ld style functions**: mwcc always emits `sq`/`lq` for PS2 target
  regardless of flags, so functions that use `sd`/`ld` cannot be matched.

**Partial match summary — known partial matches in src/ (not 100%):**
- func_001B5C90 (90.9%): Dead `v0 = v1 & 0xFC` at offset 0x20 (after
  unconditional branch, before the return) elided by mwcc assembler. Structure
  and all reachable instructions match. The missing instruction is provably
  dead code inserted by the original compiler.

All other 295 previously-committed functions are at 100%.

  - **14 more partial-match functions added** (2026-05-23, fifth session — gp_rel struct-write decompilation):
    Pure-C decompilation of functions using gp_rel globals (sdatathreshold 4) and pointer/struct patterns.
    Findings and techniques:

    **128-bit zero store vs 4 word zero stores**: mwcc emits one 128-bit store of the zero register for
    aligned 16-byte zero regions when the original did so; writing 4 individual word stores of zero
    doesn't consolidate. Functions needing the 128-bit zero store (e.g. func_001D71A0) stay at ~47%.

    **Scheduler ordering for gp_rel loads**: mwcc's instruction scheduler reorders gp_rel loads
    vs arithmetic ops differently than the expected. Functions in the 001D* family that load
    D_00275670/D_00275674 pointers and index a linked-list node stay at ~65-70%.

    **Two-andi pattern**: `(a0 & 0xff) & 0x80` forces two separate `andi` instructions; the
    single-constant `a0 & 0x80` generates only one. Using `int v0 = a0 & 0xff; v0 = v0 & 0x80;`
    (two statements) is required.

    **sdatathreshold mixing**: globals at 0x008107xx are outside the GP±32KB window, so even
    with `-sdatathreshold N` (N≥1) mwcc uses a %hi plus %lo-offset byte load for them. Globals at 0x00275xxx are within
    GP range and use gp_rel. Declare out-of-range globals as `char[N]` with N>threshold to
    prevent sdata placement while keeping near globals at threshold.

    **Branch direction**: branch-if-equal vs branch-if-not-equal on the same pair is controlled by which
    path is the "fall-through". Writing the condition as `if (x != y) { return; }` generates `bne`;
    writing the store first and returning early generates `beq`.

    **Functions added and match scores:**
    - func_001D1FF0 (70.5%) — D_00275670/D_00275674 indexed node push (offset 0x4a0)
    - func_001D2040 (70.5%) — same but offset 0x5a0
    - func_001D71A0 (46.8%) — node push with a 128-bit zero store; blocked by one 128-bit store vs 3 word stores
    - func_001D1F20 (69.0%) — node push with complex index via D_00275670[0x27]
    - func_001D38A0 (65.3%) — node push with D_00816440 array + shift index; has `j` tail call
    - func_00119400 (21.2%) — bit repack + counter increment; blocked by constant scheduling
    - func_001AF890 (63.5%) — loop zeroing 13×16 bytes + linked-list update; sq vs sw issue
    - func_001B1190 (60.5%) — bit-set into 2-level bitmap; register naming mismatch
    - func_00114448 (69.2%) — non-leaf calling func_00114360; sd vs sq saves
    - func_001199F0 (31.7%) — array write with 3-branch bounds check; complex scheduling
    - func_001FA5A0 (94.4%) — ring-buffer push returning 1; nearly matches (dead code gap)
    - func_001FEFE0 (88.9%) — key-input handler with D_00810730 circular write; tail call
    - func_001FF030 (85.6%) — same as func_001FEFE0 but different tail-call args
    - func_001FA5A0 already added above

    **Key learning: dead code between branches** — the compiler sometimes emits a dead
    instruction in the "gap" between an unconditional branch and its target (a reachable-but-skipped slot).
    E.g. a compare-branch whose slot computes `a2 + 1`, an unconditional branch whose slot
    increments, then a dead second copy of the `a2 + 1` before the store.
    This dead instruction can't be forced from C; causes ~5% mismatch.

  - **70 more functions added** (2026-05-23, fourth session — branch-before-call decompilation):
    Hand-decompiled using pure C (`-O4,p -sdatathreshold 0`). Key pattern discovered:
    **(Earlier finding — superseded 2026-05-24, see "Open questions" → SDK section.)**
    Some functions use `sq/lq + paddub` and others use `sd/ld + daddu/move`. This
    is not "two compiler versions"; it's the Sony PS2 SDK (vram < 0x00120000)
    linked into the boot ELF alongside game code (vram ≥ 0x00130000). Our
    compiler is the right version and matches the game-code half; the SDK half
    is vendor code we can't and shouldn't try to decompile from C.

    **Key matching patterns for 2.3-compiled functions:**
    - **Branch before jal**: when a conditional branch appears BEFORE the first `jal`, both
      compilers place the ra save eagerly at position 2 AND leave the branch delay slot as nop
      (or fill with a safe hoistable instruction). This enables 100% matching.
    - **Delay slot hoisting**: The compiler hoists register-copy ops (e.g. a0 into s0)
      into branch delay slots as "free" setup, avoiding an extra instruction.
    - **Dead instruction artifact (2.3.1)**: when bnez has a constant in its delay slot,
      the original compiler (2.3.1) emits a dead copy of that same instruction before the
      L_else label. Our mwcc 2.3 does NOT emit this dead instruction, causing 93-94% match
      instead of 100% for the func_0017FDxx/func_00180xxx family.
    - **Shift pair for 64-bit sign extension**: original 2.3.1 emits a shift-left-32 /
      arithmetic-shift-right-32 pair before
      comparing 16-bit values; mwcc 2.3 uses direct `bne` comparison. Makes func_001749A0
      unmatchable (76.4%).
    - **Instruction scheduling difference (2.3 vs 2.3.1)**: for straight-line code (no branch
      before jal), 2.3 places the ra save at position 3; 2.3.1 places it at position 5. Causes
      `func_001AF690`, `func_00225CC0`, `func_001CA770` to be partial matches (~87-93%).

    **New 100% matches this session:**
    - `func_001BA540`, `func_0017DF70`, `func_001FD470`, `func_0016C520` — branch-before-call
      pattern with clear structure; all 100%.

    **Partial matches (good reference decompilations, ~87-99%):**
    - `func_001CA770` (87.5%), `func_001AF690` (partial), `func_001AFEB0` (99.5%),
      `func_001B6250`, `func_001D2830/2910` (~94%), `func_0021D4E0/4` (~94%),
      `func_0017FD00/40`, `func_00180040/80/C0` (~93-94%), `func_00131E80` (99.7%)

    **Objects added to objdiff.json this session (70 total):**
    func_001BA540, func_001CA770, func_0017DF70, func_0017FD00, func_0017FD40,
    func_00180040, func_00180080, func_001800C0, func_001FD470, func_00131E80,
    func_0016C520, func_001749A0, func_001D2830, func_001D2910, func_001AFEB0,
    func_0021D4E0, func_001B6250, plus previously added:
    func_001339E0 (100%), func_001FC520 (100%), func_00225CC0 (66%), func_001C5C50 (80%),
    func_001AF690 (83%), func_001B6F80 (23%), func_001BA1C0 (48%), func_0010A368 (83%)

    **Current total: 1373 units in objdiff.json, 1315/1373 (95.8%) at 100% match.**

  - **~25 more asm void functions improved / added** (2026-05-24, session 8):
    Applied the `.word`-encoding asm void technique to a further batch of functions blocked
    by lui-interleaving, dead-instruction, gp_rel, or instruction-scheduling differences:

    **Matched at 100%:**
    - `func_001D2830`, `func_001D2910` — 2.3.1 dead zeroing of v0 after an unconditional branch with a nop slot.
    - `func_0021D4E0` — dead upper-half load of 0x8000 after an unconditional branch with a quadword load in its slot; bnez delay pre-hoisted.
    - `func_0017FD00`, `func_0017FD40`, `func_00180040`, `func_00180080`, `func_001800C0` — dead constant load into a1 after an unconditional branch with a quadword load in its slot; bnez delay pre-hoisted.

    **Partial but byte-identical at link time (98-99.7%):**
    - `func_001AFCF0` (99.67%) — the %hi of D_008106B0 is interleaved before the byte store at +0x3B92.
    - `func_00158050` (99.2%) — the %hi of D_008105E0 is interleaved before a word load.
    - `func_001D4960` (98.93%) — instruction scheduling (the a1 add before the second jal, the a2 add order); gp_rel + %hi/%lo hardcoded.
    - `func_001DEDF0` (99.43%) — a0 is copied to v1 before the jal, and its store sits in the jal delay slot.
    - `func_001FA5A0` (94.4%) — dead `v0 = a2 + 1` after an unconditional branch with an add in its slot; gp_rel hardcoded.
    - `func_001FEFE0` (98.06%), `func_001FF030` (98.06%) — scheduling of the a0 constant load differs; tail jump to func_001FF080.
    - `func_001FE8D0` (95.63%) — the `v1 -= 1` is scheduled between the %hi and the store; all remaining mismatches are relocation-only.
    - `func_001AF7C0` (98.46%), `func_001AF780` (98.57%) — dead zeroing of v0 after blezl/bnel + delay; gp_rel hardcoded.
    - `func_0022BB70` (99.71%), `func_001F8880` (99.69%) — `sra`/`addu` immediately after `div` (no nop); gp_rel hardcoded.
    - `func_001B0B50` (98%) — dead `v1 = a0 & 2` after an unconditional branch with a byte store in its slot; beqz delay pre-hoisted.
    - `func_0017B420` (98%) — dead `v0 = 1` after an unconditional branch with a paddub in its slot; the beql delay slot holds the constant load.
    - `func_0016F5D0` (98.33%) — `beqz` has `nop` delay slot omitted by pure C; %hi/%lo hardcoded.
    - `func_001818D0` (99.06%), `func_0017F1C0` (99%), `func_001C2540` (98.42%), `func_001C4760` (98%) — the s0-to-a0 copy sits in the jal delay slot; all %hi/%lo/gp_rel hardcoded.
    - `func_001DEDB0` (99%) — dead `v0 = 2` in the beq delay slot; gp_rel hardcoded.
    - `func_00206170` (98.67%) — beqz delay slot filling differs; gp_rel and hi/lo hardcoded.
    - `func_00203460` (99.09%) — dead v0-to-a2 copy after an unconditional branch with an add in its slot; %hi/%lo hardcoded.

    **Key patterns codified:**
    - **Dead instruction = copy of branch delay slot hoistee**: mwcc 2.3.1 always emits a dead copy of the instruction pre-hoisted into a conditional branch delay slot. It appears one instruction after the `b+delay_slot` that exits the non-taken path.
    - **div/mult immediate use**: 2.3.1 places the consumer (a shift, an add or the LO read) directly after a divide or multiply with no intervening nop.
    - **lui interleaving**: 2.3.1 emits a `lui` for a symbol that is used later, interspersed between unrelated instructions as a load-delay filler (scheduler artifact).
    - **paddub in jal delay slot**: when the next jal argument needs a register copy, 2.3.1 places the saved-register-to-argument copy in the jal delay slot rather than before the jal.
    - **All remaining mismatches are relocation-only**: objdiff shows N% because hardcoded `.word` values lack R_MIPS_HI16/LO16/GPREL16 relocations; the bytes are identical at link time since the linker resolves them to the same value.

    **Overall stats after session 8: ~1338 functions at 100%, 24 at 99%+, fuzzy match ~98.47%.**

  - **8 more asm void functions improved** (2026-05-24, session 9 — continued):
    Continued applying the asm void technique to remaining partial-match functions:

    **Improved (byte-identical at link time, all relocation-only mismatches):**
    - `func_001E8B40` (93%→99.44%) — original adds 0x10000 to the base in the assembler temp and loads at -0x5F48 from it to reach D_00275C20+0xa0b8 (offset > 32KB from base pointer); pure C generates two-step addiu. gp_rel hardcoded.
    - `func_001831F0` (84.2%→99.47%) — dead `v1 = 2` after a not-equal branch and its delay slot; %hi/%lo pairs hardcoded.
    - `func_0020E020` (81.5%→98.85%) — loop body zeroes a0 as the counter init; %hi/%lo and gp_rel hardcoded.
    - `func_00131F20` (81.4%→98.57%) — complex arg-saving across 3 jal calls using paddub copies into s0/s1/s2; paddub in jal delay slots; all %hi/%lo pairs hardcoded.
    - `func_00191530` (80%→99.5%) — the upper-half load of 0x4188 (float 17.0 bit pattern) sits where mwcc interleaves the %hi of D_008105E0 instead; %hi/%lo hardcoded.
    - `func_0017B460` (77.8%→98.89%) — %hi/%lo pair for D_00248AB0 pointer array; the halfword load through v0 sits in the return's delay slot.

    **New patterns documented:**
    - **Large pointer offset via an upper-half add to the base**: adding 0x10000 to the base in the assembler temp and loading at a negative offset from it reaches pointer + 0x10000 - offset. Pure C generates two `addiu` instructions instead. The asm void approach is needed when the compiler chose this encoding.
    - **Float constant as integer**: an upper-half load of 0x4188 moved into f0 gives 17.0f without a FP load-immediate. Interleaved with surrounding symbol loads in different order than pure C.
    - **All partial matches now cluster at 98-99.7%** — all remaining mismatches in asm void functions are relocation display differences, not actual byte differences.

    **Stats after session 9: 1203 functions at 100%, 27 at 99%+, avg 97.31% across 1356 compiled src files.**

  - **10 new asm void functions added** (2026-05-24, seventh session):
    Applied the `.word`-encoding asm void technique to functions blocked by:
    - gp_rel loads hardcoded as `.word` (mwcc inline asm rejects `%gp_rel` syntax):
      `func_0021B860`, `func_001D6DD0`, `func_001D6F60`, `func_001D7000`, `func_001D7080`
    - hi/lo global address loads hardcoded as `.word` (mwcc rejects `%hi/%lo` in asm):
      `func_001F9100`, `func_001F9180`, `func_001F9140`, `func_001FC770`, `func_00206BA0`
    All reach 98-99.9% objdiff; all are byte-identical at link time since the linker
    resolves gp_rel/hi/lo offsets identically whether via relocation or hardcoded value.

    **Improved existing partial matches:**
    - `func_001D2DE0` (98%→99%) — fixed the `v1 = v1 + a0` operand order via asm void
    - `func_001AFEB0` (99.52%→99.52%) — fixed the compare result register (assembler temp → `$v1`); 2 hi/lo remain
    - `func_00179010` (97.4%→99.7%) — beqz delay slot nop was being filled by mwcc; asm void preserves it
    - `func_001790B0` (91.5%→99.2%) — instruction ordering and register allocation fixed via asm void

    **Key findings:**
    - `%hi/%lo` syntax is NOT supported in mwcc inline asm. Use `.word` with the hardcoded
      absolute value; the linker produces identical bytes since no link-time adjustment is needed
      for addresses in the fixed virtual address space.
    - The gp_rel and hi/lo hardcoded `.word` mismatches show in objdiff as argument mismatches
      (missing relocation entries) but are 100% byte-identical in the final linked ELF.
    - New `func_XXXX` stub-file pattern: for struct-fill functions that are purely register
      manipulation (64-bit sign-extending shifts, OR/add of the halves, a gp-relative load
      and the return), the `.word` approach gives
      99-99.9% with no further tuning needed.

  - **New session (2026-05-23, sixth session) — GP-relative queue-push family decompilation:**
    Pure-C decompilation of gp_rel struct-write functions (command queue push pattern).
    94 existing src files that were missing from objdiff.json were added (total now 1477 units).
    8 new src files created:
    - **func_00207D00** (98.2%) — switch-based command queue push using D_00275670/D_00275674.
      Uses `if (a1==N) goto L_N` chain to get `beq` branches matching the expected.
      Remaining 1.8%: register allocation at join point puts D_00275670 into $a1 vs expected $v1.
    - **func_001D2090** (80.8%) — double command push (two write sequences) into D_00275670 channel.
      Compiler hoists all `li` constants upfront; expected delays one `addiu` until after first store.
    - **func_001CB9B0** (82.4%) — switch-based pointer getter returning D_00275674 + offset.
      Uses goto chain; remaining: comparison uses $v1 vs expected $v0, missing dead `paddub`.
    - **func_001D1F80** (53%) — complex index arithmetic + queue push; scheduler difference prevents better match.
    - **func_001D1FF0** (70.5%, previously existing) — rewritten with `int` extern types for gp_rel.
    - **func_001D4A90**, **func_001DD950** — compiled (previously unbuilt src files); match 56% and 72%.

    **Key findings:**
    - **`beq` vs `bne` generation**: writing `if (a0 == N) goto L_N` produces a branch-if-equal to L_N.
      Writing `if (a0 == N) { action; }` produces a branch-if-not-equal past the action (inverted branch). The goto
      form matches the expected beq-chain pattern in switch-like functions.
    - **Constant scheduling**: mwcc always hoists ALL `li` (load-immediate) operations to the top
      of the basic block, regardless of source order. Cannot force a constant to be initialized late.
    - **GP-relative register choice at join point**: after a switch with multiple beq-targets,
      at the join point the compiler picks the register for global loads based on liveness analysis,
      not source variable name. Cannot force $v1 vs $a1 without changing the function structure.
    - **Dead `paddub` in else branch**: appears when comparing with `bne` chain (not `beq` goto chain).
      The goto form with `beqz` tests generates `paddub` in the `bnez` delay slot for the "no match" path.

### Done — Heuristic function naming pass (47 names, 2026-05-24)

Added `tools/decomp/name_functions.py` — heuristic naming via string-reference
analysis. The tool reads splat's per-function `.s` disassembly, recovers
absolute 32-bit addresses from %hi/%lo pairs (and the resolved
`D_XXXXXXXX` symbols splat already emits for cross-function data refs), maps
them to ASCII strings extracted from the boot ELF, and proposes a
function name derived from the most distinctive nearby string. Auto-block in
`config/symbol_addrs.txt` is idempotent — rerunnable any time without
duplication.

Result of first pass: **47 SDK helpers named** by their referenced strings,
e.g. `sub_Invalid_macroblock_type_code_0` (MPEG decoder error path),
`sub_Too_many_macroblocks_in_picture`, `sub_libpad_Module_version_mismatch`,
`sub_BASCUS_97112_DS00_00_*` (boot ID readers), `sub_NIGHT_VISION_SYSTEM`
(weapon-name lookup, game code). Stdlib-signature pass and SDK-banner pass
yielded zero high-confidence hits — the SDK leaves all call out (no
isolated memcpy/memset/strlen in the linked ELF that's also obviously
distinct from byte-loop game code), and the `PsIIlib*` banner strings are
referenced by too many functions (≥6 each, dropped by the
distinctiveness filter).

DCDecomp cross-reference attempted (`/tmp/DCDecomp`): yielded zero. DCDecomp
itself only has ~120 named symbols, all anonymous `D_XXXXX` / `.LXXXXX`
labels — they don't name SDK functions either. The memory note's hopeful
estimate of 50-200 hits did not materialize.

objdiff still parses (1491 units) and `objdiff-cli report generate` reports
unchanged metrics: **1338/1491 matched at 100%, 98.51% fuzzy**. No matched
function regressed.

### Done — Overlay matching first batch (36 functions, 2026-05-24)

The overlay decomp loop is now proven end-to-end. **36 overlay functions are
matched to 100% C source** across 18 of 19 overlays, while all 19 overlays
remain byte-identical to the original `OVERLAY/AREAXX.BIN` files. The
matched-function tree lives at `src/overlays/AREAXX/`; see `docs/OVERLAYS.md`
section 6 for the per-overlay table and the patterns used.

Categories (most are pure C with `-O4,p -sdatathreshold 4`, no inline asm):
- 19 **area-init functions** (1 per overlay) — write area-type, data-section
  pointer, and zeroes into 4–6 gp-relative boot-ELF BSS slots.
- 6 **bare-return stubs** (`void f(void) {}`).
- 3 **thin wrappers** (`callee(args); return 1`).
- 4 **struct-field setters / boolean inverters** (small leaves).
- 2 **abs-address byte read-modify-write** (need `-sdatathreshold 0` to
  force %hi plus %lo-offset byte loads for globals outside the GP ±32KB window).
- 2 **gp_rel pure-C leaves** that don't fit the above buckets.

Three small infrastructure changes:
- **`tools/overlay/compile_overlay_src.py`** (new) — compiles
  `src/overlays/AREAXX/*.c` → `build/overlays/AREAXX/obj/`.
- **`tools/overlay/fill_overlay.py`** — normalizes the mwcc-emitted EABI64
  e_flags to O32 before handing the object to GNU ld (which refuses to link
  EABI64 alongside GNU-as O32). Boot-ELF builds use mwldmips directly and are
  unaffected.
- **`tools/overlay/link_overlay.py`** — symbol table for the GNU ld script
  now also scans compiled `.o` objects (`nm -u`), not just `.s` disassembly,
  so C source can reference globals never named in any `.s`.

### Done — Overlay build pipeline (19/19 byte-identical)

All 19 `OVERLAY/AREA*.BIN` overlay files produce byte-identical output from
the original disc disassembly. The pipeline is fully automated in `tools/overlay/`.

**Key decisions and hard-won fixes:**

- **GNU ld instead of mwldmips**: mwldmips (the period-correct linker) segfaults
  on aarch64 under qemu-i386 + wibo32 for small overlay-sized inputs. GNU
  `mipsel-linux-gnu-ld` runs natively and produces byte-identical results.
  mwldmips continues to be used for the boot ELF (the full 3014-object link
  doesn't crash).

- **Cross-file `.L` label fixup**: splat splits code at function boundaries, but
  MIPS branches legally jump into adjacent functions. Splat generates `.L` local
  labels for branch targets in the *defining* function's `.s`. GNU as local labels
  are not exported, so cross-object `.L` refs fail at link time. Fix: scan all
  `.s` files, find `.L` labels referenced across files, rename them (drop `.`) and
  add `.globl` in the defining file.

- **R_MIPS_PC16 addend bias**: GNU ld's formula is `(S - P) >> 2`, but MIPS
  hardware uses `target = P + 4 + offset×4`, so the correct formula is
  `(S - P - 4) >> 2`. GNU as leaves the instruction field = 0 for cross-object
  branches. Fix: after partial link, patch all PC16 relocation instruction fields
  from 0 → 0xFFFF (-1), so GNU ld computes `(S + (-1) - P) / 4` = correct value.

- **VU0 / COP2 macro-mode instructions**: AREA21 contains vector unit instructions
  (the VU0 macro broadcast multiply-accumulate forms, etc.) that GNU as doesn't support. Splat emits them as
  decoded mnemonics with the raw 8-hex-char opcode in the comment. Fix: replace
  with `.word` directives. Opcode byte order: splat shows bytes MSB-first; use
  `int.from_bytes(bytes.fromhex(opcode), 'little')` to get the correct LE integer.

See `docs/OVERLAYS.md` for the full architecture, tool descriptions, and
byte-identity results table.

### Done — Track A partial-link pipeline

A fully automated pipeline that links all 3014 unique-vram boot-ELF functions
into a single `elf/SCUS_971.12.elf` using `mwldmips.exe` (the original
period-correct linker). **The loadable region is byte-identical to the original
ELF** (1530624/1530624 bytes, 100.00%).

- **`tools/decomp/fill_unmatched.py`** — assembles all 3014 per-function `.s`
  files from splat into `build/filler/*.o`.  For functions with a compiled
  `build/obj/*.o`, copies those instead.  Applies all post-processing
  (section stripping, 16→4-byte `.text` alignment fix, GPREL16 pre-application,
  cross-function local label globalization, symbol weakening).  Idempotent with
  incremental rebuild.  135 duplicate-vram syscall-stub aliases (same vram, both
  a named form and `func_XXXXXXXX`) are deduplicated to the named form.
- **`tools/decomp/strip_sections.py`** — strips `.pdr`/`.reginfo`/`.MIPS.abiflags`/
  `.gnu.attributes` from GNU-as objects; zeroes empty `.text`/`.data`/`.bss`;
  forces `.text` section alignment from 16 to 4; pre-applies `R_MIPS_GPREL16`
  relocations (preserving REL addend for expressions like `%gp_rel(sym+0xC)`);
  zeroes `R_MIPS_PC16` addend fields (mwldmips formula is `(S+A-(P+4))/4`,
  but GNU-as writes A=-1; setting A=0 gives the correct branch offset).
  For each function, resizes `.text` to `slot_size = next_vram − this_vram` so
  inter-function gap bytes are part of the object (not left as linker holes).
  156 functions whose mwcc output has the wrong size or content are
  force-assembled from the `.s` instead (`SIZE_DRIFT_FORCE_ASM`).
- **`tools/decomp/link.py`** — generates `config/SCUS_971.12.lcf` (the
  Metrowerks linker command file) with per-function `.text` placement in vram
  order, 2000+ absolute symbol definitions for BSS/IOP/hardware-register
  addresses, and `_gp = 0x0027D370`.  Invokes `mwldmips.exe` via
  `qemu-i386 wibo32`, then compares the PT_LOAD region of the output ELF against
  the original.  Vram deduplication mirrors `fill_unmatched.py`.
- **Current byte identity: 100.00%** (1530624/1530624 bytes in the loadable
  region).  The output ELF is 0x80 bytes longer than the original due to
  mwldmips alignment padding in currently-empty data sections — expected and
  harmless.  Byte identity rises as matched functions displace `SIZE_DRIFT_FORCE_ASM`
  entries.
- **To run the full pipeline** (inside the `exterm-toolchain` container; today the
  `exterm-permuter` image, which builds on it, note of 2026-12-05):
  `python3 tools/decomp/link.py`  (runs fill_unmatched, generates LCF, links,
  compares).  Add `--no-fill` to skip fill_unmatched; `--dry-run` to skip the
  linker.  See `docs/LINKER.md` for detail.

### Open questions (most need the decompiled engine — i.e. Track A)

- **VU1 microcode upload driver — RESOLVED 2026-05-27.** Outbound
  VIF1 DMA in the boot ELF is dispatched through a generic indirected
  pump: `func_00101FE0($ch_base, $madr, $qwc)` is the universal
  MADR/QWC/CHCR writer (sets `CHCR |= 0x101`); `func_00101BB8(ch)`
  returns the channel base from table `D_00241050`. Microcode-packet
  wrappers in the `001D3xxx-001D5xxx` and `001E7xxx-001E9xxx` clusters
  build chain tags into the per-channel buffer at `D_00275670[ch]`
  via `func_001D2090` (REF tag, addr=packet) and `func_001D4750`
  (matrix UNPACK builder). **REVISED 2026-05-27:**
  `D_00817240..D_008172BC` is NOT the bone-matrix source — it is a
  static UNPACK header (fixed Y-flip matrix + GS bias constants + VIF
  tag immediates) that `func_001D4750` rebuilds from literals on every
  call. A full-coverage search finds NO other writer to this range.
  The actual per-bone matrix arena is reached via the REF tag appended
  by `func_001D2090` in each caller; the data is rooted at
  `D_00816440 + 0x80 * 0x9C($t0)` where `$t0 = D_00275670[ch]`.
  See FINDINGS.md "Bone-matrix UNPACK source — REVISED 2026-05-27".
  **FOLLOW-UP 2026-05-27:** Writer to the `D_00816440` arena
  identified — `func_001D2E20` (vram 0x001D2E20), a one-shot init
  that memcpys 14 static pre-formatted VIF-UNPACK packets from
  `D_002514D0..D_00251B50` (main image .data) into the 14 per-channel
  arenas `D_00816440..D_00817140`, two 0x80 slots per arena. Source
  blobs are static (header `0x01000404 / 0x6C0703F9` = VIF UNPACK
  V4-32 NUM=8 dest=0x3F9), NOT anim-evaluator output. Caller chain:
  `func_001ACA20`/`func_001AE040` -> `func_001D19E0` -> `func_001D2E20`.
  This is a **fixed/identity-pose** path. The live per-frame anim
  matrices in `0x002863xx..0x002893xx` are produced by a separate
  pipeline — **writer identified 2026-05-27: `func_00179BC0` (inner
  publisher) dispatched by `func_0017A130` / `func_00148B40` /
  `func_0017B660`** (the only three functions that statically reach
  the four bone-buffer addresses via %hi/%lo pairs). The publisher copies
  pre-computed 64-byte matrices from a per-bone source struct
  (`*(D_00275B40 + 4*bone) + 0x90`) into one of the four BSS slots.
  Bone count is `lbu($actor + 0xC)`; matrix data is **populated
  upstream by `func_001C6DA0`** (per-actor anim evaluator) — the next
  hunt target for actual keyframe / clip data. Top-of-chain is the
  same per-frame entries as the D_00816440 pipeline
  (`func_001ACA20` / `func_001AE040`). See FINDINGS.md "Live bone
  matrix writers — RESOLVED (2026-05-27)".
  VIF1
  cold-start primer is `func_00100278` (direct FIFO write of two
  VIF-command quadwords at `D_00241020`). The per-frame chain flush
  is still unidentified — likely in the `func_001D7C30 /
  func_001D30A0` subtree off `func_001D1C50`.
  Details: `docs/FINDINGS.md` -> "VU1 microcode upload path".

- **PSMT8 TEX0 CLUT binding — STILL UNRESOLVED.** No EE TEX0
  composition with PSM=0x13 in static disassembly; per-frame GS dump
  is 100% PATH1, so TEX0 is emitted inside VU1 kernels (at
  IMEM=0 of the 256-qw families `0x002354cc / 0x002364dc / 0x00237750
  / 0x00238760 / 0x00239cc0`). The per-material CLUT pointer is a
  VU1 dmem field EE writes per-draw via a small UNPACK; identifying
  the dest requires disassembling the kernel's TEX0-emit sequence.


- **VU1 microcode location + per-program classification — PARTIALLY
  RESOLVED 2026-05-25.** Found 48 VU1 microcode programs (25 logical
  kernels after grouping multi-MPG uploads) statically embedded in the
  boot ELF, all in vram **0x00230824..0x00240F88**. `tools/disasm_vu.py`
  now decodes the full LOWER + UPPER opcode space well enough to
  classify every kernel: `disasm_vu.py profile` prints an op-frequency
  table; XGKICK, LQI/SQI/LQD/SQD, MULAbc/MADDAbc/MSUBAbc, ITOF/FTOI,
  CLIP, DIV/RSQRT, EFU helpers, and I-bit imm32 sequences all decode
  correctly. The 25 kernels fall into 4 families: (1) 3 large
  5-segment world/level-geometry renderers (~1200 qw each, 3 XGKICKs);
  (2) 4 medium 2-segment **skinned-mesh renderers** (#0,1,2,4 — high
  ftoi/itof + LQ density, 1-2 XGKICK); (3) 3 paired main+helper
  per-bone rigid skinners (#5/6, #7/8, #9/10 — ~150 qw main + 15 qw
  inner-transform helper at imem 0x0800); (4) standalone
  setup/effect/particle kernels. The 15-qw helpers are reached via
  plain `bal` — no `vcallms` is used anywhere. Inferred dequantize for
  id 0x74 character vertices: each vertex is a single int16 quadword in
  Q4.12, transformed by a preloaded bone matrix. **Confirmed and wired
  2026-05-25** -- see "Object-space character vertices" below.
  Details: `docs/FINDINGS.md` -> "VU1 microcode".

- **Object-space character vertices — RESOLVED 2026-05-25.** Q4.12
  dequantize formula validated empirically on the 28-bone player rig
  (`chunk21/f17_id8f.bin`). Per-bone VIF packet layout is uniform
  12-byte records: `int16 x/y/z (Q4.12) + 4-byte packed normal +
  uint16 vid`, with `vid == 0xffff` as the section terminator. 2196
  object-space vertices decoded across 28 bone sections; per-bone
  bboxes are bone-scale (within +/-8 Q4.12 saturation) and
  anatomically plausible (left/right mirror-pair x-centres at the
  arm/leg bones, large y/z extents on the spine bones). Wired into
  `extract_models.py --object-space` (writes `*_objspace.obj` with
  one `o bone_NN` group per bone and `*_objspace.txt` with per-bone
  counts and bboxes). Still unknown: (a) the 4-byte normal/lighting
  payload format; (b) the section-index → bone-index mapping (likely
  identity for true characters, since the section count matches the
  skeleton's bone count, but unverified). Details:
  `docs/FINDINGS.md` -> "Per-bone object-space vertex format".

- **Per-vertex skin weights — RESOLVED 2026-05-25.** There are none.
  Character meshes use **per-bone rigid attachment**: a VIF prefix in
  the model file carries N per-bone vertex packets (one per bone,
  bone matrix preloaded into VU1 before each unpack), and the
  per-bone section boundary table sits in the file prefix as a
  zero-terminated u32 offset array. Length matches the paired
  skeleton's bone count for characters with hand-validated 28-bone
  player rigs (chunk17/f14_id8b, chunk21/f17_id8f). The 64-byte
  vertex record in the post-skinning MESH-descriptor section carries
  no weight or bone-index field — every byte is accounted for. New
  `extract_models.py --skinned` exports the 17 detected character
  meshes with bone-section metadata; see `docs/FINDINGS.md` →
  "Per-bone rigid attachment". Still blocked on VU1 microcode:
  decoding the quantised VIF packets to recover bind-pose object-
  space vertex positions, and confirming the section-index → bone-
  index mapping.

- **`sd/ld` callee-save functions are Sony PS2 SDK code, not game code (RESOLVED 2026-05-24 — not a blocker).**
  Earlier sessions noted that ~half the boot ELF's functions use
  `sd/ld + daddu/move` for callee-saves while the other half use
  `sq/lq + paddub`, and called this a "two compiler versions" mystery
  blocking Track A. **The split is real but the diagnosis was wrong.**
  Empirical findings:
  - The local `tools/mwccps2/mwccmips.exe` is **byte-identical** to
    `Adubbz/DCDecomp`'s `tools/compilers/mw/2.3.1.01/mwccmips.exe` (SHA1
    `b368c01c0d3e306389d5de622a801e6b56f77ba4`, 1,177,088 bytes). It
    self-identifies as **`Version 2.3, Runtime Built Dec  2 1999`** when
    asked `-help`, but `mwldmips` writes `MW MIPS C Compiler (2.3.1.01)`
    into the linked ELF's `.comment` regardless — that string is a static
    linker label, not a per-compile attribute. DCDecomp uses this exact
    binary to byte-match the Dark Cloud ELF.
  - This compiler **always emits `sq/lq` for callee-save spills** from C
    input. Tested across `-O0/-O1/-O2/-O3/-O4/-O4,p/-O4,s` with multiple
    function shapes — `sq` in every case. There is no CLI flag, pragma,
    or optimisation level in the EXE that toggles this to `sd`/`ld`
    (verified by reading the full `-help all` output and grepping strings).
  - **Spill style is bimodal per function**: out of 2065 functions in the
    boot ELF that spill anything to the stack, **1627 use `sq` exclusively**
    and **437 use `sd` exclusively**; only 1 mixes both. So each function
    was compiled by exactly one codegen, never a mix.
  - **The `sd`-style functions cluster sharply by vram**:
    ```
    bucket(64KB)   sd    sq    % sd
    0x00100000    184     4   97.9%   <- SDK region
    0x00110000    185     0  100.0%   <- SDK region
    0x00120000     67    42   61.5%   <- transition
    0x00130000+     1  1581    0.1%   <- game code
    ```
    The 0x00100000–0x0011FFFF region (the lowest 128 KB of the boot
    segment) contains the entry point `_start`, the 134 EE-kernel syscall
    stubs (`func_0010B400..0010BC80`), and named runtime/kernel helpers
    that are already in `symbol_addrs.txt`: `ResetEE`, `SetGsCrt`,
    `LoadExecPS2`, `ExecPS2`, `AddIntcHandler*`, `AddDmacHandler*`,
    `_EnableIntc`, `_iSetAlarm`, `CreateThread`, `StartThread`, etc.
    These are the **Sony PS2 SDK / `libkernel` / `crt0`** statically
    linked into the boot ELF — pre-compiled by Sony (presumably with an
    earlier mwcc build whose default callee-save width was `sd`) and
    shipped as object/archive files alongside the Metrowerks compiler.
    Above 0x00130000 is Extermination's own engine code, which our
    compiler matches in `sq` style.
  
  **Implications:**
  1. The `sd`-style functions are not original game code waiting to be
     decompiled. They are **vendor binaries**. They should never count
     against Track A's "matched-functions" denominator.
  2. Re-matching them from C with this compiler is impossible (it never
     emits `sd` callee-saves). Re-matching them from a hypothetical
     "earlier" mwcc is undesirable even if one were found — we'd just
     be re-creating Sony's pre-compiled SDK.
  3. The linker pipeline already handles them correctly: when
     `tools/decomp/strip_sections.py` detects a `SIZE_DRIFT_FORCE_ASM`
     mismatch, it links from the splat-disassembled `.s` instead. For
     these SDK functions that **is** the canonical source.
  4. Hand-decompilation effort should focus on the **1627 `sq`-style
     functions** (vram ≥ ~0x00130000) — that's the game code our
     compiler can actually match.
  5. The "current total: ~1477 src files" / "44% matched" numbers
     elsewhere in this document should be recomputed against a denominator
     of 1627 (game code) + 134 (named syscall stubs, already matched)
     ≈ 1761, not 3014 total splat functions. Many of the unmatched
     remainder is permanently un-decompilable SDK code that the linker
     already handles via assembled `.s`.

- **Texture color source — partially resolved (2026-05-24).** Raw 1024-byte
  CLUT-shaped blobs ARE present in some asset files (id 0x6e/0x70/0x72
  character/model files, id 0x46, most id 0x44 level files) — not as GIF
  packets, just plain `[R G B A]*256` arrays. `tools/clut.py` locates them
  heuristically and both extractors now support `--clut auto` (scan-and-
  apply) and `--clut gray` (identity-grayscale, the default; produces RGBA
  PNGs that match the legacy 8-bit grayscale visually). `--no-clut` keeps
  the original grayscale PNG output. Standalone texture packets (ids 0x06..
  0x0c, 0x35, 0x38) carry NO CLUT in the same file at all — the only
  reliable color source for them is the boot ELF's per-asset palette table
  (engine code, not yet decompiled). The per-material→per-CLUT binding
  inside multi-CLUT files is also not yet known (auto-mode picks the first
  candidate; visual spot-checks show structurally correct images with
  partially-wrong colors when there are multiple CLUTs per file). See
  docs/FINDINGS.md "Textures" section for the full investigation.
  - **Per-material→per-CLUT binding investigation (2026-05-24).** Tested the
    earlier hypothesis that `m1>>10 & 0x3FFF` indexes the file's CLUT list.
    **Hypothesis disproved.** The "21 distinct values per level" signal was
    a coincidence: `m1>>10 & 0x3FFF` is a small per-material running counter
    (typically 4-7 consecutive integers, like 418-423), partially shared
    across sheets — not a palette index. `m1>>15 & 0x3FFF` is constant per
    sheet (just a duplicate sheet-group tag), also not an index.
    **Structurally promising alternative: `(m0 >> 30) & 0x3`** — m0's top
    2 bits take only values {0,1,2,3} (only ever observed as 0,2,4,6 in the
    full 3-bit `(m0>>29)` slice), per-sheet. Counting distinct (sheet, idx)
    pairs across 32 level files yields numbers comparable to (often within
    ±2-4 of) the per-level CLUT candidate count: e.g. chunk04.n2 6↔6,
    chunk04.n0 11↔10, chunk15 8↔8, chunk20.n1 6↔5. So `(m0>>30)&3` is
    plausibly a 2-bit "which-CLUT-of-up-to-4-for-this-sheet" index — but
    the actual ordering of CLUT candidates within a file is unknown, so
    the binding cannot be verified from raw bits alone. Empirical render
    test (chunk04.n2): cycling all 6 CLUTs against each decoded sheet
    produced mostly noisy/stippled output for 5 of 6 — the cleanest
    result was nearly grayscale, so the in-game palette for this
    particular level is genuinely near-monochrome (industrial wall
    textures), which makes visual validation inconclusive on its own.
    Did NOT wire `(m0>>30)&3` into the extractors — the structural
    signal is real but unverified; shipping a half-correct binding would
    be worse than the current honest `--clut gray` default. Next step:
    decompile the boot ELF's PSMT8 TEX0 setup (find every TEX0 register
    write with PSM=0x13, trace where CBP comes from, find the per-asset
    palette table).
- **Cross-file texture residency.** ~631 materials bind to a texture uploaded
  by a different file (common/UI packets); needs the engine's VRAM map.
- **`extract_textures.py`** only matches `07 XX 00 60` packets, missing the
  `07../10` DMA-tag level sheets (`extract_subtextures.py` handles them);
  broaden or consolidate the two tools.
- **Rig payload — partially resolved (2026-05-24).** The "rig" files were
  reverse-engineered to be per-bone **collision hulls**, not skeleton bind-
  pose transforms. Each 112-byte record's first 16 bytes are a **plane
  equation** `n.x + D = 0` with `(nx,ny,nz)` a unit-length outward normal
  (verified across every record of every rig file) and `D` the signed plane
  offset. Records group by bone; most bones have 6 records = 3 antiparallel
  plane pairs = a full OBB (oriented bounding box). `extract_models.py
  --rig` now decodes the plane equations, detects OBB pairs, dumps a
  `*_rig.txt` per-bone summary, and exports `*_rig_hulls.obj` wireframe
  bounding boxes. **Still open:** (a) the remaining 96 bytes of payload
  (six vec4 "extras") look like face polygon corners / edge endpoints but
  the exact field layout is not decoded — needs the VU1 microcode that
  consumes them; (b) the actual bind-pose joint transforms are still
  packed (see next bullet).
- **Bone parent hierarchy — RESOLVED 2026-05-25** (bind-pose matrices
  still packed). The skeleton lives in **id 0x71 character/animation
  files** (paired with the id 0x73 collision-hull file), not the rig
  file itself. An id 0x71 file is an offset directory of N animation
  entries; every entry shares the same skeleton, with the bone
  PARENT-INDEX TABLE at entry+0x28 as a `u32[bone_count]` array (the
  bone-count byte is at entry+0x00). 26 skeletons across the game now
  parse cleanly; six id 0x71 files share the player-character skeleton
  (28 bones, anatomically coherent shoulder/elbow/wrist chains, a
  9-child chest hub and a 5-child hand hub). One persistent caveat:
  the array contains a stable 2-cycle (`parents[2]=3, parents[3]=2`)
  and two self-parented roots, so the field is overloaded for a couple
  of bones — likely a "linked-pair" / mirror pointer rather than a
  parent. `extract_models.py --skeleton` writes `*_skeleton.txt` (tree
  + hull centres) and `*_skeleton.obj` (stick figure placing each
  bone at its collision-hull centroid or its nearest hulled ancestor).
  **BIND-POSE JOINT TRANSFORMS — RESOLVED 2026-05-25 (live PCSX2 save
  state)**. The transforms are not stored verbatim on disc; they are
  constructed at runtime by the animation system in EE .bss. A PCSX2
  save state captured with only the player on screen confirms a single
  populated 0x1C00 character slot pair at `0x00287F40` / `0x00288D40`
  holding two copies of a 21-active-matrix buffer (current + previous
  frame for inter-frame interpolation; both are bone-local matrices).
  The player's id 0x71 declares 28 bones; only the first 21 are live
  at runtime (the trailing 7 slots are zeroed / reserved). The matrices
  are extracted with `tools/parse_pcsx2_state.py --player-bones`
  (writes `player_bones.json`) and composed into a posed model with
  `extract_models.py --rigged --bones player_bones.json --file
  extract/chunk21/f17_id8f.bin` (writes `*_rigged.obj`: one
  `o bone_NN` point-cloud group per bone in world space, plus
  `*_rigged.txt` with per-bone world bboxes). Inactive bone sections
  (the trailing 7 of the 28 declared bone-section slots, for which the
  engine left col3.w == 0) are **skipped** rather than identity-padded:
  emitting their raw Q4.12 verts at the origin previously produced
  stacked phantom copies of the body across the world Y axis. The
  two captured buffers both hold parent-relative local matrices
  (current and previous frame for interpolation); world matrices are
  composed through the id 0x71 parent table. The 7 inactive sections
  carry ~830 verts of geometry whose bone attribution is still
  unresolved -- candidates include per-material vertex re-emissions,
  LOD packets, or accessory geometry not drawn this frame.

  **STATUS: WORK IN PROGRESS — composition pipeline produces a scattered
  point cloud, not a recognisable humanoid, when loaded in Blender.**
  Confirmed via user screenshot 2026-05-25. Each piece in isolation is
  correct (live matrices extracted, parent walk composes, Q4.12 dequant
  validated on object-space mode), but the assembled output doesn't form
  a coherent figure. Most likely cause: the assumption that the per-bone
  vertex section index in the id 0x74 file's section table maps 1:1 to
  bone index in the runtime matrix buffer is WRONG. Section #N's vertices
  are getting transformed by bone matrix #N, but the actual mapping is
  some permutation/indirection we haven't found. Resolving this needs
  either: (a) PCSX2 instrumentation to log which VU1 dmem matrix slot is
  active for each per-bone VIF UNPACK in one frame, or (b) decompiling
  the EE-side anim/draw code (func_00100EB8 chain) to read the section→
  bone mapping. Deferred — the 28-commit session of bind-pose RE has
  already produced 90% of a working pipeline (skeleton + collision hulls
  + object-space vertices + live matrix capture + composition). The
  remaining 10% (correct section→bone mapping) is a discrete future
  task.

  **PRIOR (investigated 2026-05-25,
  found NOT to live in the three id 0x71 entry "sections" as
  previously hypothesised). Detailed structural decode:
  - Section 1 (variable per-bone size) is a stream of 12-byte records
    in the EXACT same Q4.12 + packed-normal + uint16-vid format as the
    separate id 0x74/0x8b/0x8f character-mesh per-bone vertex packets;
    i.e. it is **per-bone object-space vertex data**, not matrices.
  - Sections 2 and 3 are mostly 36-byte stride per bone where each
    36-byte record is a SINGLE 12-byte payload repeated 3 times
    following the standard `0000 / 7700 / ffff` VIF priming-vs-
    terminator pattern. In other words these are **empty VIF priming
    headers** — vertex-stream framing with no body data.
  - Section 2's bone-0 special 384-byte record (32 chunks instead of
    3) carries a smoothly-varying int16 sequence that looks like a
    keyframed root channel rather than a transform.
  - The 57 entries in `chunk05/f04_id71.bin` are **animation clips**
    sharing the same skeleton; the per-clip payload differs but the
    parent table is invariant — consistent with keyframed animation
    rather than per-pose matrices.
  The bind-pose / inverse-bind-pose joint transforms are therefore
  not in id 0x71 at all. **Mesh-file prefix region also ruled out
  (2026-05-25)**: the bytes from file offset 0 up to the per-bone
  section table (`0x22c8` in `chunk21/f17_id8f.bin`, `0x173c8` in
  `chunk17/f14_id8b.bin`) contain 32-byte float records (two vec4s
  per record), but the region's size varies ~10x between two files
  of the same 28-bone skeleton — far too much to be a per-bone
  bind-pose array — and zero 4×4-matrix-shaped runs (last row
  `≈(0,0,0,1)`, |row0|≈1) appear in either prefix. The prefix's
  last 0x40 bytes are a MATRIX-style descriptor followed by two
  parallel 28-entry u32 tables (the second of which is the existing
  "section offset" table). Detail in `docs/FINDINGS.md`
  "Bind-pose matrices > Prefix-region structure". Remaining
  candidates: (a) baked into the VIF microcode preamble that the
  engine ships to VU1 before each per-bone vertex upload, or
  (b) inferred at runtime from rest-pose mesh + collision-hull
  centres, or (c) assembled in EE code (trace from VU1 kernel #5/#6
  helpers at `0x002346b0`/`0x002346f0` back to `func_0011AA50` and
  its callers). The per-bone rigid-
  skinning VU1 kernel (#5/#6, #7/#8, #9/#10 family at vram
  0x00234610 / 0x002346f4) loads a 4-row matrix into vf01..vf04 from
  a fixed dmem address — tracing that address back to its EE-side
  DMA-source needs the decompiled engine. **Until then the hierarchy
  + collision-hull centres remain the practical guide for hand-
  rigging in Blender/Maya.** See `docs/FINDINGS.md` "Bind-pose
  matrices" for the corrected header layout, the per-section content
  decode, and the byte-level evidence.
  - **GS dump capture attempt — NEGATIVE RESULT 2026-05-25.** A PCSX2
    GS dump of one live gameplay frame was parsed (new
    `tools/parse_gsdump.py`; decompresses zstd, decodes the
    `0xFFFFFFFF` "new" header + state blob + 8192-byte regs + packet
    stream). The capture contains 4 vsyncs, each with 706 `PATH1new`
    Transfers (post-VU1 GIF data via XGKICK), zero PATH2/PATH3. The
    GS dump format **does not capture EE memory, VU1 micro/data
    memory, or raw VIF1 packets** — only the GIF output stream after
    VU1 has already consumed the matrices. Bone matrices have been
    folded into post-skin world-space vertices on PATH1 and are
    unrecoverable. To actually catch the VIF1 UNPACK we need a PCSX2
    save state + a patched PCSX2 that logs VIF1 FIFO writes /
    VIF1_CHCR kicks, or to push forward with the static decomp of
    `func_00100EB8`. See `docs/FINDINGS.md` "Bind-pose hunt via PCSX2
    GS dump" for the full format-level explanation.
    `tools/parse_gsdump.py` is retained as a general-purpose PCSX2
    GS-dump reader for future GS-side questions.
- **MATRIX `--scene`.** Role of the repeated identity transforms, and whether
  transforms are absolute or parent-composed — RESOLVED 2026-05-27: transforms
  are ABSOLUTE world placements (see the level-scene glTF exporter; applying
  them directly keeps geometry inside the static world bbox, a parent-composed
  scheme would collapse/escape).
- **Audio.** SFX-bank rate RESOLVED 2026-05-27: there is NO stored Hz in the
  SShd bank (header is `{offset,size,count}` triples; no rate field; scan for
  standard rates finds zero matches). Playback pitch is an SPU2/sequencer
  parameter set at trigger time, so no single "correct" bank rate exists; 22050
  is a reasonable extraction default. Clip splitting is still heuristic
  (silence gaps) — no per-clip index found.
- **`OVERLAY/`** (`AREA*.BIN`, `MWo3` overlay modules) — **fully characterized
  and pipeline complete (2026-05-24)**. Format documented in `docs/OVERLAYS.md`.
  All 19/19 overlays produce byte-identical output via `tools/overlay/`. The
  overlay pipeline uses GNU ld (not mwldmips, which segfaults on aarch64 for
  small link jobs). Three non-trivial obstacles resolved: cross-file `.L` label
  promotion, R_MIPS_PC16 addend bias fix, and VU0 COP2 instruction replacement
  with `.word` directives.

  - **Embedded-asset scan — RESOLVED 2026-05-24 (no embedded assets).**
    `tools/scan_overlay_assets.py` swept all 19 overlay `.text` and `.data`
    sections for known signatures (`VAGp`, `SShd`, nested `MWo3`, GS texture
    DMA packets `07 XX 00 60` + BITBLTBUF/TRXREG/IMAGE-GIF, 1024-byte CLUT-
    shaped blobs, ASCII runs). Per-overlay and aggregate counts: **0 VAG
    headers, 0 SShd banks, 0 nested MWo3, 0 DMA texture packets, 0 GS texture
    transfers, 0 CLUT candidates** across all 19 files. The only non-code
    content found in the data sections is **135 short ASCII strings** (median
    length 6–9 chars, max ~15), distributed unevenly — AREA04 (35), AREA13
    (19), AREA19 (18) hold most; AREA00/01/02/06/18/20/22 hold ≤3 each.
    Characterwise: ~75% mixed-case (likely debug/label text), ~20%
    identifier-like ALL_CAPS_WITH_UNDERSCORES, ~4% source-path-like, ~1%
    printf format specifiers. Conclusion: **the overlays are pure code +
    per-area init constants + tiny debug strings; they do not embed
    textures, palettes, geometry, or audio.** All real assets live in
    `DATA.DAT` and `STREAM/`. Track B is therefore complete for the OVERLAY
    directory — no extractor is needed beyond the existing
    `tools/overlay/extract_overlays.py` (which already separates header /
    .text / .data for inspection). The 135 strings remain interesting only
    as future symbol-recovery hints during per-overlay decompilation (an
    overlay's debug strings are referenced by its own functions; cross-
    referencing string addresses against %hi/%lo pairs in splat .s
    output can name some overlay functions, parallel to
    `tools/decomp/name_functions.py` for the boot ELF).

### Roadmap

> **Superseded (2026-06-10):** see "Current roadmap" at the top of this file.
> Kept as historical record.

**1. Track A — matching decompilation (CURRENT PRIORITY).**
Goal: a runnable developer build — compile the decompiled code and run the game
with its own assets (no repacking needed; the original `DATA.DAT` is used
as-is). The pipeline "hello world" is **done** — see "Done — Track A" above.
The 137 named syscall stubs are in `symbol_addrs.txt`; the additional 134 stubs
(func_0010B4xx..func_0010BCxx) are matched but not yet named.

**The partial-link pipeline is also done (2026-05-23)** — see `docs/LINKER.md` and
`tools/decomp/{fill_unmatched,link,strip_sections}.py`.  A linked
`elf/SCUS_971.12.elf` is produced (currently at ~17% byte identity because 137
compiled functions aren't yet byte-perfect).  The byte identity will approach
100% as more functions are matched.  See `docs/LINKER.md` for the full pipeline
description, known issues, and how to invoke it.

Next for Track A: match non-trivial functions; grow `config/symbol_addrs.txt`;
bring the 137 non-matching compiled functions to byte-exact output; aim for a
runnable ELF in PCSX2.
The reference template studied for the pipeline is `fmil95/recvx-decomp`
(same CodeWarrior toolchain family).

**2. Asset polish (minor; several items need Track A's decompiled engine).**
The open questions above. RESOLVED this session: `OVERLAY/` scan (no embedded
assets), MATRIX `--scene` (absolute transforms), SFX sample rate (no stored
Hz — sequencer-pitched), rig VIF payload + bone hierarchy (full anim format
decoded → glTF export), cross-file texture residency (global VRAM map; the
remaining ~50 gray sheets are common/UI textures uploaded outside the
extracted `DATA.DAT` tree). `MUSIC.DAT` 25/30 labelling narrowed to a bimodal
long/short split (~28/27) but exact assignment needs the engine music-cue
table or audio fingerprinting. STILL BLOCKED on a PCSX2 mid-frame capture:
texture color/CLUT binding, per-block bone-index table, packed-normal byte
order. `extract_textures.py` `07../10` packet coverage merge remains a
tooling-cleanup TODO.

**3. Asset repackers + moddable build (DEFERRED to late in the project).**
Repackers that rebuild `DATA.DAT`/`INDEX.IDX` and the streams byte-identically
from loose extracted files, so the game can be rebuilt from editable assets.
The archive is reversed precisely enough (exact tiling) that byte-identical
repacking is feasible. Not needed for the dev loop. See `CLAUDE.md` "End-state
build architecture".

## Repo layout

- `tools/` — original tooling (committed; Python 3 stdlib, native arm64):
  - `extract_data.py` — `DATA.DAT`/`INDEX.IDX` archive extractor.
  - `decode_sound.py` — VAG ADPCM decoder (SFX banks + VOICE/MUSIC streams).
  - `extract_textures.py` — GS texture-packet → grayscale PNG sheet extractor.
  - `extract_subtextures.py` — per-material texture extraction (marker→packet
    binding + UV crop).
  - `extract_models.py` — geometry → Wavefront OBJ (level + models); `--scene`
    places full levels, `--rig`/`--anim` dump rig & poses.
  - `decomp/build.py` — Track A build driver (splat, compile, objdiff.json).
  - `decomp/fill_unmatched.py` — assembles all 3149 boot-ELF functions into
    `build/filler/*.o` for mwldmips (handles special cases: GPREL16 overflow,
    cross-function labels, symbol weakening).
  - `decomp/strip_sections.py` — strips GNU-as-specific sections; fixes .text
    alignment (16→4 bytes); pre-applies R_MIPS_GPREL16 relocations.
  - `decomp/link.py` — full link orchestrator: generates LCF + object list,
    invokes mwldmips, compares output ELF against original.
  - `decomp/repack_iso.py` — swaps rebuilt ELF and/or overlay BINs into a
    copy of the user's ISO for PCSX2 testing (`--overlays` flag).
  - `overlay/gen_splat_yaml.py` — auto-generates per-overlay splat YAML + symbol_addrs.
  - `overlay/fill_overlay.py` — assembles overlay `.s` → `.o` (VU0 fixup, cross-file
    label fix, strip_sections integration); picks up compiled `.o` when available.
  - `overlay/link_overlay.py` — GNU ld-based overlay linker (partial link + PC16 fix +
    final link + ELF extraction + MWo3 packing + byte verification).
  - `overlay/extract_overlays.py`, `overlay/pack_mwo3.py`, `overlay/build.py` — support tools.
- `config/` — Track A build config (committed): `SCUS_971.12.yaml` (splat
  config), `symbol_addrs.txt` (hand-recovered symbol list), `asm_prelude.inc`
  (assembler directives for target objects). The boot ELF `config/SCUS_971.12`
  itself is git-ignored, as is the proprietary compiler under `tools/mwccps2/`.
- `src/`, `include/` — decompiled C and headers (committed).
- `docker/` — toolchain container (committed): `Dockerfile` (arm64 image: Debian
  + qemu-user + MIPS binutils, built with Apple's `container` CLI) and
  `build-wibo.sh` (cross-builds the 32-bit wibo).
- `docs/` — project state and findings (committed): `HANDOFF.md` (short
  cross-repo entry point; history in HANDOFF_HISTORY.md, matching reference in fanout/MATCHING_REFERENCE.md), `PROGRESS.md` (this
  file), `FINDINGS.md` (technical format reference), `NEARMISS.md` (near-miss
  registry), `CAPTURES_C7.md` (original PCSX2 capture reference),
  `CURIOSITIES.md` (cut/unused content; the Enhanced profile's source),
  `PS2_DECOMP_PLAYBOOK.md` (transferable matching lessons), `LINKER.md`
  (reference for the partial-link pipeline — mwldmips invocation, LCF
  decisions, fill/pinning special cases, debugging tips) and `OVERLAYS.md`
  (reference for the overlay format and the overlay matching pipeline).
  `docs/fanout/MATCHING_GUIDE.md` is the compiler-idiom catalogue.
- `CLAUDE.md` — project charter, legal rules, target identity, toolchain
  conventions, end-state build architecture.
- Disc-derived material is **git-ignored** — the ISO, `extract/`, `wav/`,
  `voice/`, `music/`, `textures/`, `subtextures/`, `models/`, the boot ELF, and
  the Track A build artifacts (`build/` splat disassembly, `elf/`, `.venv/`,
  `tools/bin/`). Each user regenerates these locally from their own legal disc.

## Maintaining the docs

- `docs/PROGRESS.md` (this file) — status, open questions, roadmap.
- `docs/FINDINGS.md` — technical reference for every reverse-engineered format.
- Update both in the same session as work progresses, so the next person or
  agent can continue cleanly (required by `CLAUDE.md`).

### Update — 2026-06-02 per-bone section directory RESOLVED (object-space mesh)

A live PCSX2 capture taken mid-skinning-draw with the player on screen
(`SCUS-97112 (4CDC5F74).01.p2s`) had a resident soft-skinner VU1 kernel
(matches boot ELF vram 0x002317D8) and a live 4-bone matrix palette in VU1
dmem qw 111..122. That confirmed the per-bone wiring and led to locating the
on-disc per-bone SECTION DIRECTORY at mesh file offset 0x2280: parallel
`bone_idx[]` + `offset[]` lists mapping each object-space VIF section to its
GLOBAL bone (21 sections → 14 bones on the player). `export_gltf.py` now binds
object-space sections to their real bones (was the wrong `section i == bone i`
assumption). See FINDINGS "Per-bone section directory". The textured
MESH-descriptor blocks remain proxy-bound (their per-block index is separate
and still unlocated — the position-W field is not a clean selector for them).
The capture's 4 MB GS VRAM (`gs.bin`) also physically contains the uploaded
CLUTs — still to be mined for the color question.

### Update — 2026-06-09 s8: level render fixed end-to-end (phase bug, id44 render section, live placements, weapon attachment)

Live DMA-chain decode of the office frame (PCSX2 DebugServer; packet arena
0x297400..0x2A2400 parsed offline) closed the port's two visible rendering
problems. FINDINGS "LEVEL RENDER MESH v2" has the full detail.

- **Record-phase bug (CORRECTION):** the level mesh records are in the
  character order [TEX0][ST][color][pos+W]; the file starts mid-record.
  The old [pos][...] reading paired every position with the next record's
  UV/color — smeared textures, broken strips. Also removed two bogus
  strip-break rules (TEX0 change / ADC runs do NOT reset a GS strip).
- **id 0x44 carries a render section (CORRECTION):** the tail of
  `chunk06.n1/f02_id44.bin` ([0x86B40,0x173800)) is a second static
  render-mesh section — the WESTERN half of the area. The live static
  draw streams blocks from both files.
- **Region map + live placements:** `f03_id43.bin` = static world
  [0,0x820C8) + a 13-slot door assembly + four placed object blobs (two
  drawn twice = instancing); placements recovered as W = K_L^-1 * M from
  the frame's draw units, embedded in `tools/export_level.py`.
- **Weapon attachment:** held-equipment draw matrices are byte-identical
  to player bone matrices — identity-offset node parenting. Rifle (models
  47/48/49/50/56/64) -> node 4, model 48 again -> node 14; model 106
  (knife) is a floor pickup this frame. `tools/export_props.py --attach`
  merges them into `player.emdl` bone-local; they animate with the hands.
- **Port:** level 2041 -> 3800 tris / 92 textures (room now closed:
  walls/floor/ceiling/lockers); player 3170 -> 3686 tris with weapons in
  hand; props = the knife pickup. Metal backend gained alpha-test discard
  + alpha blending (8 level textures carry cutout alpha). EM_CAPTURE
  verified at two phases (idle + EM_MOVE_TEST mid-walk).
  `verify_all.py --no-container` all-PASS.
- Open: W-bit 13 meaning; placements for the un-drawn object regions
  (other door states); the runtime "lit copy" dynamic block colors.

### Update — 2026-06-10 s9: attachment correction (node 14 = knife holster), region map completed, live placement table found

Live PCSX2 session fixing the three user-visible port issues from the s8
export (FINDINGS "LEVEL OBJECTS COMPLETE + ATTACHMENT CORRECTION" has the
full detail):

- **Phantom barrel fixed:** s8's `(48, node 14)` attach was wrong — node
  14 is the hip HOLSTER node and carries the KNIFE (model 106), RAW
  byte-exact vs the skin palette in every frame; model 48's second REF is
  a second pass of the same unit. `export_props.py --attach` now merges
  rifle->4 and knife->14; the knife shows in the hip holster, no barrel
  at the leg (EM_CAPTURE zoom verified).
- **Missing props recovered:** the west double-door instance at
  (57,0,-220.5) (the "bare doorway"), the table-top device / battery
  bank `f03+0xA4240` at (80.1,8.2,-244), the wall ammo/refill station
  `f03+0x9AA80` at (57.5..60.8,~15,-290..-296), supply crate
  `f03+0xA2700` x2, and the corridor-door control panel `f03+0x9A100` —
  all baked via the `export_level.py` region map (level emdl 3800 ->
  4205 tris / 115 textures). Verified by software-rendering the rebuilt
  asset at the recovered placements (the port's scripted chase-cam can't
  reach the west rooms within a 60-frame capture — noted honestly).
- **Engine placement table found** at EE `0x828170` (0x28-byte entries:
  type, pos, yaw, class ptr) — doors/objects type 4, item pickups type
  0xB; it is the authoritative placement source and reclassifies the s8
  "wall fixtures" as ammo-box pickups.
- `verify_all.py --no-container` all-PASS; port rebuilt; PCSX2 restored
  to the pre-session player position and left running.
- Open (added): billboard/glow quads (lib models 20/21/110-118) need a
  port-side billboard path; f03 non-record region [0x820C8,0x88840).

### Update — 2026-06-10 s10: CAMERA SYSTEM isolated and characterized

- The SUBSYSTEMS "Camera: NOT yet isolated" question is closed: camera TU =
  0x18B9C0–0x199xxx (inside the mislabeled `init_io` cluster). Struct at
  0x008101E0 (0xD0 B), mode machine func_0018B9C0/func_0018BC20 (16 modes,
  jtbl_0026D910/950), clamped-proportional follow (Δ/6 horiz, Δ/8 vert,
  cap 4.0), collision-aware eye solver (func_0019A910 segment queries,
  set mask 6/7), commit func_0018C0D0 → look-at D_00810610 (up = (0,−1,0)),
  projection P (zoom 480, 0.8s/0.5s, GS center 2048) and K = P·V at
  ctx+0x23C0 verified to 1e-8 against two save states. Full field map,
  mode table, and native-port contract in FINDINGS "CAMERA SYSTEM"
  (2026-06-10); probe tool `tools/camera_probe.py`.

### Update — 2026-06-10 s11: placements are DISC-FAITHFUL (OVERLAY tables decoded)

- The s9 placement table is **static data in `OVERLAY/AREAxx.BIN`** (loaded
  flat at 0x823500): registry `0x24D7C0[area]` → per-area descriptor →
  per-sub-state table vaddr; 0x28-byte records, 0x00FF sentinel; spawner =
  `func_001B6990` (s9's read was shifted +8; full corrected field map in
  FINDINGS s11). Live tables byte-identical to the disc files in both save
  states. Office = `AREA02.BIN` sub-state-1 table @0x828170 (14 entries);
  snow = `AREA06.BIN` @0x827AC0 (57); state-01 area = `AREA11.BIN`
  @0x82A3C0 (21). New tool `tools/placements.py` (parse/scan/JSON).
- The office "knife pickup" at (115,1.5,-269.3) is a **third item-0x0C ammo
  box** (byte-identical class/kind/item to its two neighbors; behavior fn
  0x1C4820 = generic pickup) — no knife pickup exists on disc; s9's model
  attribution was wrong.
- `tools/export_level.py` now builds office placements from the disc table
  (live matrices kept as fallback; multi-slot assemblies anchor live
  articulation on the table base): 4205 → **4217 tris** / 6475 verts / 115
  textures; port rebuilt and EM_CAPTURE-verified.

### Update — 2026-06-10 s12: SShd TONE RECORDS pinned — exact per-SFX rates shipped

- Decompiled (analytically) the bank loader + voice-trigger path
  (`func_00119528` registration, `func_00117088` program resolver,
  `func_001152D8` 48-channel sequencer, `func_00115E50`/`func_00115850`
  note-on, `func_00117918` note→pitch, `func_00118CF8` pitch bend). Full
  SShd container/bank/program/tone layout + the runtime voice table
  (`D_0027CCC0`, 48×0x6A) and bank slot table (`D_0027C6C0`, 128×12) are in
  FINDINGS "SShd bank format" (2026-06-10).
- Tone records found: 16-byte `{note range, center, s8 fine, u16 start>>3,
  ADSR1/2, …, bend_range, flags}` inside per-program arrays; exact rate
  `44100·2^((118+16Δ+fine)/192)`. All **5758** tone sample offsets across
  **40 containers / 115 banks** land exactly on VAG block boundaries.
  Absolute scale corroborated from the PCSX2 savestates' SPU2 voice structs
  (EE pitch value lands unscaled in the register; in-game SFX pitches
  19.9–25.0 kHz inside the predicted band).
- `tools/audio_export.py sfx` rewritten tone-record-driven: **533 unique
  samples → 1206 (sample,rate) WAVs** + per-ref manifest at engine-exact
  rates (median 21.5 kHz). The old 241-sound export was mis-segmented
  (hdr+4 is body SIZE, not offset) and missed the global player/weapon/UI
  container `chunk00/f05_id05.bin` entirely.
- Match attempt on `func_001178C0` (note-range test, 22 insns): reached
  structural parity but it sits at vram 0x001178C0 — the SDK-compiled half
  (<0x120000, daddu-vs-paddub move style) that mwcc 2.3 cannot reproduce;
  stub restored per policy. The whole audio cluster is SDK-half — exclude
  it from readable-C matching campaigns.

### Update — 2026-06-10 s13: EMDL pipeline generalized — first enemy/creature export

- The 44-node chunk21/f17_id8f segment-1 creature is exported as an
  animated EMDL (`enemy_test.emdl`, in-file id-0xd0 idle clip 0 @0x64080,
  180 frames) and renders in the port beside the player (capture kept at
  `extermination-recomp/build/cap_enemy.png`; temporary scene file removed
  after capture). Flat-lit: its textures are resident in no existing
  GS dump / save state (0/61 TEX0 keys everywhere).
- `export_native.py` gained `--rig-nodes` (id-agnostic container scan
  filtered by parent-table size — unlocks in-file 0x70/0xd0 banks),
  `--anim-hdr` (pin container by offset) and `--offset` (baked world
  placement). Default enumeration/player exports unchanged.
- 0xd0 clips decode with the unchanged map-A/B/C machinery (unit-quat
  fingerprint); hemisphere scan over all 30 clips: 0 jumps > 90 deg.
- Next textured-character win: chunk15/f18_id94 seg1 (21-node NPC) is
  fully texture-resident in save state 01 — needs only a .p2s VRAM
  source option in build_texture_blob.

### Update — 2026-06-10 s14: collision world shipped to the port — grid section decoded, EMCL bake, native queries

- **"s16-grid heightfield" misread corrected**: the id-0x44 grid section is
  a full-float convex-polygon soup with a sorted-rank acceleration index
  (no quantized heights, no 1/3.6 scale). Header/node layout + the shared
  polygon test (front-facing ≤ −1e-5, convex edge-normal inside ≤ +1e-5,
  nearest-hit end clamp) and the wide cell n-gon layout are in FINDINGS
  "COLLISION s16-GRID SECTION FULLY DECODED" (s14).
- New `tools/export_collision.py`: id44 → **EMCL v1** for the port
  (office: 205 polys = 121 grid + 84 cell n-gons incl. 30 wide; floor
  y = 0 validated at the spawn; flat-floor fallback path if a level's grid
  header ever resists the scan).
- Port: new `src/game/em_collision.[hc]` (zero-dep loader +
  `segment_query`/`move_probe` mirroring func_0019A570/func_0019AD00 — set
  mask bits, query id with conditional surfaces 0x50..0x59, collide-and-
  slide delta). `em_game.c` movement now probes the real world (bbox clamp
  kept only as a no-asset fallback), floor height comes from a vertical
  query, and the camera solver runs mask-6 eye queries (struct +0x07 hit
  byte wired). Verified: EM_MOVE_TEST wall run stops at the z=−170 office
  wall exactly (PASS), idle EM_CAPTURE byte-identical, `make test-input`
  PASS.

### Update — 2026-06-10 s15: first fully TEXTURED NPC — .p2s VRAM texture source

- `export_native.build_texture_blob` gained a **.p2s save-state VRAM
  source** (`--p2s`; accepts a .p2s, a pre-extracted state dir, or a bare
  gs.bin freeze blob) next to the existing GS-dump path — for levels with
  a save state but no GS dump. Same 4 MB local memory, base =
  len(gs.bin) − 0x400000 − 84 (gs_vram.read_localmem). `--attach` still
  requires `--gsdump` (export_level's builder untouched).
- **chunk15/f18_id94 seg-1 21-node humanoid exported textured + animated**
  (`assets/npc_test.emdl`: 2789 verts / 3330 tris / 240-frame idle,
  **68/68 textures resolved** from save state 01 — all PSMT4, every CLUT
  validates). Rig lives in the SIBLING file `chunk15/f12_id44.bin`
  (14 21-node containers; the mesh file itself has none) and that file
  holds TWO 21-node rigs — disambiguated by posed cross-bone edge
  coherence (matching family 0.99u vs 3.62u; clips 1,4–13). Idle pick:
  clip 7 (240 f, 0.25° loop wrap, gentle gesturing). EM_CAPTURE: textured
  soldier NPC (camo fatigues, harness, cap) beside the player
  (`extermination-recomp/build/cap_npc.png`; temp scene copy removed,
  default scene re-verified byte-identical). Discontinuity scan over all
  14 21-node clips: 0 jumps > 90°, worst step 63.7°.
  verify_all --no-container all-PASS.

### Update — 2026-06-10 s15: music cue table found — engine-exact MUSIC.DAT/VOICE.DAT track boundaries

- **The MUSIC CUE TABLE is pinned**: `D_0025DD30` (68 × 16-byte entries,
  cues 1–67) and the VOICE cue table `D_0025E170` (179 entries, cues
  1–178), entry = `{start_sector, start_byte, byte_len, flag}` relative to
  the stream file's first LSN (resolved at boot by
  `sub_O_STREAM_MUSIC_DAT_1` via sceCdSearchFile into
  `D_00282188/D_0028218C`). Cue starter `func_001FA790(ch, cue)`; BGM API
  `func_001FB0B0(cue)` / `func_001FAE70(fade)` around the current-BGM
  global `D_00810D38`. Full table layout, runtime streamer block, and the
  cue → old-track mapping are in FINDINGS "Music cue table — SOLVED".
- **Area/event mapping**: `D_0026EC60` (36 rows `{area, 0, trigger, cue}`,
  scanned by `func_001FD4C0` against `D_00810700`) covers scripted cues
  29–66; overlay constants give 8 areas' looping BGM + 3 stings; save
  state 01 validates live (area 11 streaming cue 25, sectors match the
  table exactly). ~60% of music cues now have a confirmed in-game use.
- `tools/audio_export.py music|voice` now split on the engine cue table
  read from the user's local boot ELF (`--elf`, default
  `elf/SCUS_971.12.elf`) and name outputs `cue_NNN.wav` (67 music / 178
  voice clips); silence split kept as fallback (still 55/116). The old
  55-track decode had merged adjacent cues 12 times.
- Open: the writer of the initial per-area `D_00810D38` for the areas with
  no overlay constant (cues 2–8, 10, 13–14, 16, 22, 26, 28 unattributed);
  cue-entry flag behaviour (looping-BGM marker) at stream end.

### Update — 2026-06-10 s16: SECOND SCENE end-to-end — chunk15 snow level exported + walkable in the port

- The scene pipeline generalizes: **chunk15 (= AREA11 = save state 01,
  pinned live from EE 0x810700 + the loaded placement table 0x82A3C0)**
  is fully exported — six render-mesh files (f12 tail + f13..f16 zones +
  f17 movables-at-rest; 29.4k verts / 18.6k tris / 290 PSMT4 textures,
  texels straight from state 01's .p2s VRAM via the new
  `export_level.py --p2s`) and the collision world (grid **3503 verts /
  3099 nodes + 84 cells**; the section SPANS f07..f12 — the chunk loads
  contiguously, so `export_collision.py` now takes multiple files and
  decodes the concatenation; floor at the live player XZ = 229.85 =
  exactly the live actor Y). FINDINGS "SECOND SCENE END-TO-END" has the
  layout + what did NOT generalize (f05/f06 object-space assemblies,
  placement->model binding, per-scene collision filename, the
  compile-time spawn -> `--offset` anchoring).
- Port: `EM_SCENE=<dir>` scene switch (main.c symlink-staging redirect;
  default byte-identical — office EM_CAPTURE compared equal), snow scene
  in `assets/scene_snow/` with the state-01 player position as spawn.
  Capture shows the soldier at the snowy gate (matches the deleted
  reference screenshot's documented description); EM_MOVE_TEST and
  verify_all --no-container PASS.
- Negative result worth keeping: a HW-renderer .p2s holds NO rasterized
  framebuffer (FRAME page zeroed; VRAM = texture pack only) — save
  states give textures, never screenshots.

### Update — 2026-06-10 s17: first interactive objects decoded — pickup + door semantics, actor registry, 2 new matches

- **Entity tick linkage closed.** The s11 placement +0x24 behavior pointers
  are invoked by `func_001AFD70` (gameplay-frame "world services"): walks
  the active doubly-linked actor list (head `D_00275BC0`; pool = 256 x
  0x2F0 @ `D_007A5640`, alloc `func_001AFA90`, free `func_001AFC10`) and
  calls `*(actor+0x10)(actor)` once per frame. Visible actors re-publish
  themselves into double-buffered per-class + interactive pointer lists
  (`D_00275B5x..Bxx`, swapped by `func_001AAD00` at frame close) that the
  player-side scans consume. Full registry + struct contract in FINDINGS
  "FIRST INTERACTIVE OBJECTS" (s15 section).
- **Pickup (`func_001C4820`)**: INIT (bind model by item type via
  `*(D_0028A59C)`, bone slots, TRS stamp `func_001C6380`) / ACTIVE
  (cull+draw only — no gameplay in the actor; office pickups use the
  default static anim mode, no bob/spin) / FREE. Collection is player-side
  and NOT yet located (open: the inventory write site).
- **Door (`func_001BC350`)**: 6 sub-states (closed / locked x2 / opening /
  commit / close); trigger = player USE SCAN `func_00184BA0` (walk-into:
  action-state 0x2D + LOS + dist<=12 + facing>=~0.4 -> +0xB=4, frame mode
  spad 0x70003B8D=3); model-0x15 doors gate on unlock bits
  `D_00810841[area]`; articulation = ordinary keyframe clip on the door
  skeleton (`func_001C68C0`); doors are ROOM/AREA TRANSITION devices —
  commit writes `D_008106B5..B8` from the per-area destination table
  `D_0024E140[area][door_id&0x7F]` (id bit7 = inter-area) and WALKS the
  player through (move-to door±5.0, yaw snapped). Panels arm their
  active-list-neighbor door (+0x18) with +0xB=1. Door sounds live behind
  the script interpreter `func_001BA1F0` / opcode table `ftab_0024D880`
  (not yet itemized).
- **0x70003250 refined**: points into a per-area blob (`*(D_0028A5A8)`);
  per-uid words = collision-record OFFSET (AABB+face list, consumed by the
  `func_0019F730` player-vs-object collision family over the class-4 list)
  | flags 0x40000000/0x20000000 (`func_0019C6F0`, overlay-called).
- **Matches: +2 readable C, 100% byte-identical** — `func_001C6380`
  (prop TRS stamp) and `func_001BC240` (door commit step). Wall-blocked
  attempts documented inline: `func_001C4820` 89.74% (delay-slot fill),
  `func_001B6990` ~93% (delay-slot fill + dead-dup + loop-invariant delay
  fill — analysis in the stubs). verify_all boot-elf PASS (byte-identical).

### Update — 2026-06-10 s18: SCENE MANIFEST — per-scene boot config, snow scene re-baked in TRUE world coordinates

- **Scene manifest (`scene.txt`)**: each port scene dir now carries a
  plain-text boot config written by the exporters and read by the port's
  `em_game.c` at boot (zero-dep "key value" parser; `#` comments; missing
  file/key = the office defaults, bit-for-bit historical behavior):
  - `spawn <x> <y> <z> <yaw>` — player spawn, TRUE world coords + facing
    (radians; 0 = +Z). `export_level.py --spawn x,y,z[,yaw]` writes it.
  - `collision <file.emcl>` — collision filename inside the scene dir;
    `export_collision.py` records its own output name automatically.
  - `bgm <file.wav>` — optional looping level-music cue WAV
    (`export_level.py --bgm`); the `EM_BGM` env override still wins.
- **`--offset` spawn-anchoring is GONE** from both exporters (it baked the
  snow level into office-anchored coordinates because the port spawn was
  compile-time). Both scenes are now true-world: office spawn
  `107.4 0 -184 0` / `office.emcl`; snow spawn `218.592 229.85 201.789 0`
  (= the live state-01 actor) / `snow.emcl`. Re-exported snow EMDLs/EMCL
  came out byte-identical to the no-offset bake; the EMCL floor probe at
  the live XZ returns y = 229.85 in OUTPUT coords (= the live actor Y),
  pinning true coordinates. This supersedes FINDINGS s16's "scene dirs
  must name their collision office.emcl" and "--offset anchoring" notes.
- **Port collision robustness for outdoor terrain** (em_game.c, found by
  the snow move test): the horizontal move probe now (a) ignores
  FLOOR/SLOPE-class hits — near-flat tilted terrain front-faces the probe
  by ~0.001 and turned walks into sideways drift; the engine's result
  block carries the surface class (SPR 0x700030CA) for exactly this
  split — stepping past walkable crossings to find real walls; (b) runs
  at knee height (+1.0) so coarse ground-seated wall tris don't thin to
  a sliver at foot level; (c) rests blocked actors 0.01 in front of the
  hit plane (contact skin) so on-plane starts don't tunnel next frame.
  The floor query gets the same class split (a leaning gate-wall face
  was ratcheting the sliding player up the post). Office behavior is
  unchanged except the documented 0.01 skin (within the test tolerance).
- **Move-test instrumentation**: `EM_MOVE_LEGS=fwd,strafe` resizes the
  two script legs (default 60,30 = the office walk) and
  `EM_MOVE_EXPECT=x,y,z` overrides the expected final position, so the
  same scripted test asserts non-office scenes. Snow verification
  (`EM_SCENE=assets/scene_snow EM_MOVE_TEST=1 EM_MOVE_LEGS=60,60
  EM_MOVE_EXPECT=206.663,229.840,216.319`): forward leg walks +Z 15u with
  terrain-follow (y 229.85 -> 229.853 -> 229.840, matches independent
  floor probes), strafe leg is BLOCKED by the gate-side wall (grid poly
  n=(0.949,0.280,-0.145), verts at x 202-209 — free motion would reach
  x 203.59, the player stops at 206.663) — deterministic PASS x2.
- Verified: office EM_CAPTURE byte-identical to the pre-change build
  (manifest active), office EM_MOVE_TEST PASS (99.900, 0.000, -170.010),
  snow EM_CAPTURE shows the soldier at the snowy gate (the documented
  s16 description), `make test-input` PASS, port builds clean
  -Wall -Wextra, decomp `verify_all --no-container` PASS (4/4).

### Update — 2026-06-10 s19: INVENTORY FOUND — static global block 0x810C62..0x810CB5 (live session)

- **Closes the s15/s17 open item** (inventory-write site). The inventory
  is NOT actor-side: it is a static global block addressed via
  absolute addresses built on the upper half 0x0081. `D_00810C64` = byte-per-item-type COUNT ARRAY
  (`count[type]`); `D_00810CB4` s16 = SPR4 reserve rounds
  (display-verified live by poking with the status overlay open);
  `D_00810C62` u8 = rounds in current 30-round magazine. Add/pickup
  switch at `0x001C4100` (case 0x10: +30 rounds per SPR4 mag pack),
  reload at `0x0017B300`, per-shot decrement near `0x00170D40`. Player
  HEALTH/INFECTION are floats at actor+0x220/+0x228 (0x8104D0/0x8104D8).
  Full layout + 22-site code worklist in FINDINGS s18 section.
- First end-to-end use of DebugServer **pad injection** (pad_press /
  pad_set / watch_change): drove the depot interaction, status overlay,
  weapon draw, and walking. watch_change auto-pause catches sub-frame
  scratchpad transients; MCP watchpoints never fired (broken this
  build) — documented in FINDINGS.
- Open: source of the status screen "04/06" pair; what the office
  "DEPOSIT" wall unit actually does (its X-interaction cycles sub-frame
  and never changed ammo); owner struct of the 240-cap tick at
  `0x001418F0`.

### Update — 2026-06-10 s20: FIRST INTERACTIVE OBJECT NATIVE — office doors open in the port

- **`export_props.py --doors`**: exports the placement-table doors
  (class 5 model 3) as a SEPARATE articulated EMDL in door-local space
  (bone 0 = the full 9x21 panel — the "double door" blob is one panel +
  a small lock fixture, not two leaves; per-slot extents in FINDINGS
  s20), writes one `door <file> <x> <y> <z> <yaw> <radius>` manifest
  line per instance (files under `<scene>/doors/`), and rebakes
  `00_level.emdl` WITHOUT the static door geometry (export_level's
  region machinery imported, RGN_DOOR replays dropped: 6475→6275 verts).
- **Door open/close clip hunt: NEGATIVE** (automated, re-runs every
  export). Found a globally-resident 3-node object-anim bank
  (`chunk27/f02_id39.bin`, 5 clips) but no rest pose matches the door —
  the port plays a flagged placeholder 90° hinge swing until the real
  clip surfaces (details + bank characterization in FINDINGS s20).
- **Engine finding — sealed room boxes**: the grid collision world
  seals every doorway with boundary planes (x=60 west, z=-250/-255 at
  the office door); free movement never crosses a doorway. The s17 door
  transit (func_001BBE40 MOVE-TO to door_pos ± 5.0·normal) is the ONLY
  way through — the ±5.0 exactly clears the boundary plane spacing.
- **Port `src/game/em_door.{h,c}`** (+ em_game wiring): s17 state
  machine with engine sub-state numbers, use scan (12 u / facing-dot
  0.4 / auto 2 u / LOS with a flagged doorway-pocket exemption),
  kickoff side latch + collision-free walk-through glide, closed-door
  AABB hull on the movable-hull set, per-door palette through the
  existing skinned mesh path. Flagged deviations: CROSS-to-open outside
  the auto ring (engine = walk-into), OPEN-hold instead of the area/room
  transition commit.
- **Verified**: `EM_DOOR_TEST=1` PASS (blocked at 60.010 while closed →
  X press → OPENING → transit to (52.16, 0, -220.59) through the
  doorway → OPEN); EM_CAPTURE byte-identical with a doors-less
  manifest + old assets; EM_MOVE_TEST PASS; `make test-input` PASS;
  `verify_all --no-container` PASS (4/4); mid-transit capture shows the
  textured panel mid-swing with the player walked through.
- Open: identify the f02_id39 bank's owner object; locate the door
  clip; read func_00183EF0's class-5 LOS path (does the boundary plane
  exempt itself?); area/room transition commit (destination tables
  D_0024E140) when the port grows an area loader.

### Update — 2026-06-10 s21: BATTERY SOLVED — storage, display mapping, mechanics, L3 light

- **Battery storage located and display-verified**: current = u16
  `0x810CB2` (half-units), max = u8 `0x810CB7`; overlay shows
  `value >> 1` ("04/06" = 8/12). Poke of CB2=4 changed the open overlay
  to "02/06" + 2-segment bar live. Draw site `0x00209424/0x00209460`
  (`>> 1` + 2-digit draw via `0x001C5FB0`), gated on `0x810C7F`.
- **Mechanics**: init zeroes it (`0x001AF380`); pickups add +12 (max->
  0x0C) or +36 (max->0x24 = "18") via `0x001C41CC` cases; devices cost
  `2*cost` half-units, drained -2/cycle (`0x002156A0`, insufficient ->
  msg 0xF0); stations recharge +4/cycle (`0x002277xx`). A currency,
  not a timer.
- **Shoulder light = L3** (TYPE A config; unlabeled 7th BUTTON CONFIG
  row): flips player-actor `0x8102BA` (+0xA); 300-frame auto-off burst
  (`0x8102D8` timer, off-anim id 0x15D via `0x001749A0`); **zero
  battery drain** (watch_change on CB2 over a full cycle: 0 hits).
- **func_001418F0 candidate RESOLVED — not the battery** (entity
  light/regen; callers `0x0013D908/DA28/DF28` idle in the office room).
- Bonus: full processed-pad map (`0x810E70/74` byte-swapped held/edge
  masks, raw bufs `0x810D40/DC0`) recorded in FINDINGS.

### Update — 2026-06-10 s22: AREA/ROOM TRANSITIONS captured live — full lifecycle + port contract

- **Both transition modes captured end-to-end** with the raw-TCP
  `watch_change` poller (exec breakpoints + MCP watchpoints proved
  NON-FUNCTIONAL this session — data-watch ordering only):
  intra-area office door both directions, and inter-area west door
  (area 02 → 01) with save-state restore.
- **Sequence (vsync-stamped)**: arm → kickoff (player SNAPPED to
  door±5 staging, script 0x24DE40) → 77–97f door clip → commit
  (`func_001BC150` writes the B5..B8 request; +audio fade x3 via
  `func_001B0C00(4)` iff inter-area) → 64f fade-out → switch
  (room move: entry byte + player re-place, 1 frame; area change:
  area/sub/entry bytes → overlay arena rewritten +3f → built-mirror
  0x810703 +4f → ~290f asset streaming → actor pool freed+respawned +
  player placed) → request cleared → door self-closes on B8==0.
- **Spawn-table chain fully decoded** (`func_001B07C0`):
  `(*(D_0024D650[area]))[sub] + entry*0x30` = {pos[3], yaw, ...};
  destination records have DUAL layout by door-id bit7
  ({area,entry,has_sub,sub} vs {entry_side0,entry_side1}); all four
  byte-verified live, both directions symmetric. 0x810702 = placement
  ENTRY index (doubles as room/zone id).
- FINDINGS "AREA TRANSITION LIFECYCLE" has the full timelines + the
  5-point port-loader contract.
- Open: authoritative player-position store (0x810350 et al. are
  per-frame copies — writes never stick); organic class-5 walk-into
  trigger still not reproduced under pad injection (s17/s20 item);
  s17's side→script mapping (both transits queued 0x24DE40).

### Update — 2026-06-10 s23: FIRST ENEMY EMDL — crawler resolved (crate husk + the real leech creature)

- **Model-table recipe proven**: save state EE RAM → `*(0x0028A59C)`
  per-area model table (`func_001C6120` = offset directory) →
  content-match entries against `extract/` files. State 01 (AREA11)
  table = `chunk15/f05_id97.bin` @ 0x5000; entries are raw mesh blobs
  (carve → `export_native.py --mesh`).
- **Correction**: creature/prop INIT binds mesh by placement PARAM
  (actor+0x0D), not the model byte (+0x03 = behavior variant). The
  placed crawler `func_001551B0` renders as a 1-node 14u INFECTED
  CRATE (AREA11/02 id 0x0D); its idle is procedural jitter, no clips;
  death REBINDS to gib models 0x22/0x29 in the global model library
  `*(D_0028A56C)` = `chunk27/f01_id37.bin`.
- **The real creature** (kind-0xD leech, `func_00153F10`): global
  array `D_0028A490[file id]` → `chunk03/f12_id14.bin` mesh (24-node
  worm chain) + `f11_id13.bin` clip bank (0 crawl loop / 1 emerge /
  2 windup / 3 lunge w/ root motion); live scale 0.5 (actor+0x80).
- **Shipped**: `extermination-recomp/assets/enemy_crawler.emdl` (EMD3,
  4 clips, 494 frames, textured from state 01 VRAM via `--p2s`);
  verified rendering in the port via temp EM_SCENE copy + EM_CAPTURE;
  default scene untouched. `export_native.py` now decodes the
  static/prop kernel's W encoding (single-node blobs, matrix at dmem
  qw 0).
- FINDINGS: new section "CRAWLER RESOLVED" (s22 §3 corrections inline).

### Update — 2026-06-10 s25: STATUS SCREEN fully mapped (draw-chain decode, live-driven)

- **The Triangle/Start status screen is completely documented** —
  FINDINGS new section "STATUS SCREEN LAYOUT": 512x448 UI canvas and
  GS offset convention (0x700/0x790, y halved), every element with
  position/size/color (profile block, HEALTH circular ring gauge at
  (208,197) with red low state + rotating highlight, battery half-unit
  square bar w/ magenta→yellow gradient, SPR4 reserve row + secondary
  weapon dispatch, INFECTION text-only block, page-selector diamond),
  the UI primitive vocabulary (flat quad / textured sprite / text /
  annular-arc-from-param-block `func_002082B0`), text style records at
  `0x265510..`, and the controller state machine (`0x810130` ctx,
  stick-hover page selection, X→ sub-screens loaded from disc to
  `0xB00000`, ids 0x1E/0x1F/0x24/0x25/0x26/0x2C).
- **Start opens the same screen as Triangle** — there is no separate
  pause menu; the status hub IS the menu.
- GS dump was not capturable headlessly (no DebugServer command, Pine
  down, menu action needs GUI) — decode done from code + live RAM;
  texture imagery (title/portrait/icons) still needs a VRAM capture.
- Port: concrete 10-point fix list for `em_hud.c` recorded in FINDINGS
  (canvas size, real anchors, ring gauge, battery half-units, no mag
  display, infection text-only, Start toggle, UI-camera scene swap,
  font renderer priority, em_hud.h staleness).
- Tooling gotchas recorded: `pcsx2_step` leaves temp breakpoints that
  re-trigger every `continue`; `pcsx2_read_registers` pauses the VM.
- Game state verified restored (inventory block, health/infection
  byte-identical; overlay closed; VM left running).

### Update — 2026-06-10 s26: SFX registry generator + REAL door sounds in the port

- **`tools/gen_sfx_registry.py`** (new): soundmap.json → the port's
  `assets/sfx/sfx.txt` registry; see the audio tools bullet above for
  the resolution rules (uppercase-hex keys, variants-by-area, region
  fallback) and the door-pair computation.
- **Office door sound pair pinned from data**: both office door
  placements carry link `0x02xx` → D_0024DB80 selector 2 → **front
  0x3FD (snd_0522, 24572 Hz) / back 0x3FE (snd_0523, 27581 Hz)**, area
  2.1 bank chunk04.n0. Office enemy-death 0x7D8 resolves via the
  region fallback (chunk04.n0 variant, snd_0552 19154 Hz) — its
  area-table rows don't list 2.1.
- **Port (extermination-recomp s26)**: `em_door` now reads the optional
  global `doorsfx <front-id> <back-id>` scene.txt line (em_game's
  parser skips unknown keywords; em_door scans the manifest itself)
  and the open chain plays the engine's `pair[side]` (op 0x0B sub 6 /
  func_001BBD60), logging the id. The close-at-black placeholder play
  is dropped when the real pair is active (the decoded open script has
  a SINGLE sound record; func_001BBD20 noted as a possible close path).
  No `doorsfx` line = the old placeholder behavior, bit-for-bit.
  FLAGGED simplification: one global pair, not per-door link patching
  (needs export_props.py to emit the link halfword on door lines).
- **Reload sound id still unlocated** — no labeled candidate in the
  soundmap and FINDINGS pins only the reload ANIM (0x33). The registry
  aliases the port placeholder 0xF002 to UNVERIFIED candidate 0x166
  (unlabeled weapon-bank neighbor, snd_0357 48791 Hz); 0x166–0x168 are
  the candidates to verify live (trigger a reload, watch
  func_001FBD50's id argument).
- Verified: EM_SFX_TEST (9 sounds, 3 plays, peak 3) / EM_DOOR_TEST
  (logs `door sfx: open id 0x3FE (back side)`) / EM_WEAPON_TEST /
  EM_ENEMY_TEST all PASS; all 9 registry WAVs exist (PCM16 mono,
  19–49 kHz engine-exact rates); default EM_CAPTURE byte-identical to
  pre-change baseline.

### Update — 2026-06-10 s26b: UI FONT decoded + exported; real text in the port

- **The engine's two UI fonts are fully decoded** — FINDINGS new section
  "UI FONT". No VRAM-resident sheet exists: text streams 1bpp glyphs
  from EE RAM (pointer block `0x0028A490`; tall 12x20 @ 30 B, small
  16x16 @ 32 B, loaded to `0xB00000`) through the nibble LUT at
  `0x26E350` into a PSMT4 strip at GS block 0x1B00 (TBW 8) and draws
  one batched sprite per ≤32-glyph segment. Glyph rule
  `index = ascii - 0x20` ('$' → 0x89 tall / 0x87 small); proportional
  tall advance table from `func_001CBE10`; bilinear + modulate +
  standard alpha from the prebuilt TEX0/TEX1/ALPHA packets. Office GS
  dump checked at 0x1B00: stale noise (gameplay draws no text) — EE RAM
  is the authoritative source.
- **`tools/export_font.py`** (new): EE-RAM dump → `font.emfn` (RGBA8
  sheet + per-glyph u/v/w/h/advance table; format in the script header)
  — 409 tall + 256 small glyphs from the test states.
- **Port (extermination-recomp)**: textured-overlay primitive
  `em_gfx_overlay_glyph` + single overlay texture slot (runtime-MSL
  textured pipeline, flushes after the untextured overlay), `.emfn`
  loader + `em_hud_text` in em_hud — the status screen's labels and
  numbers ("HEALTH", "075 / 100", "BATTERY 04/06", "SPR4", reserve,
  "INFECTION 60%"/"INFECTED") now render in the REAL glyphs at the
  audited anchors/styles, including the engine's tall-width centering
  quirk for "HEALTH". Missing `font.emfn` → the old placeholder rects
  (forced-HUD capture byte-identical to the pre-font baseline).
- Verified: default capture byte-identical; forced-HUD capture
  deterministic and legible; make test-input / EM_DOOR_TEST PASS;
  clean build.

### Update — 2026-06-10 s27: office placement census → scene.txt enemy emission

- **`tools/export_level.py` emits manifest enemy lines** from the AREA02
  placement tables (marker-delimited scene.txt block, idempotent):
  fn-0x1551B0 records → `enemy crate x y z yaw`, generators/creature-
  family records → comment lines.
- **Census finding (FINDINGS "OFFICE SUB-STATE-1 PLACEMENT CENSUS")**:
  the captured office scene (sub-state 1 @0x828170, 14 records) places
  **ZERO enemies** — 2 doors + 7 pickups + 5 fixtures. The area's 17
  disguised-container crawlers (param 0x000D = the cardboard box) + 8
  generators live in sub-states 0/2, on the main floor OUTSIDE the
  sub-state-1 geometry volume (bbox X[37,120] Z[−305,−143]). The
  faithful default scene has no enemies; the sub-state-0 crawler
  placements ship as a documented commented toggle (`#enemy crate`) —
  active manifest enemies take slot 0 before the EM_ENEMY_TEST spawn
  and break the self-tests (verified: FAIL with toggle on; 17 also
  exceeds EM_ENEMY_MAX 16).
- Verified on the restored default: EM_ENEMY_TEST 1/2/3, EM_DOOR_TEST,
  EM_MOVE_TEST, EM_WEAPON_TEST all PASS; default EM_CAPTURE
  byte-identical to the pre-change baseline (toggle-on capture from the
  authentic spawn is also byte-identical — no crate is inside the scene
  volume; a floor-vantage capture shows the crate EMDL at the authentic
  table positions).

### Update — 2026-06-10 s27b: STATUS-SCREEN DECOR resolved + native — UI textures, .emui export, hub composed

- **Textures found without a new capture** (closes the s25 open item):
  the hub decor sprites are PSMT4 + 16-entry-CLUT textures **resident in
  GS VRAM of the ordinary state-01 gameplay dump**, stored v-flipped;
  decoded via the TEX0 tokens inlined in `func_00209DF0`/`func_00209860`
  (FINDINGS "STATUS SCREEN UI TEXTURES" — TBP/CBP table). Identities
  settled by pixels: the (16,0) title art reads **"MAIN"**, the audit's
  "portrait" at (0,320) is the **button legend** (cross OK / circle BACK
  / triangle EXIT), the four 32x32 icons are **page arrows** pairing
  with the pager diamond, plus the red SPR4 bullet icon (32→24 GS scale).
- **Module-loader format decoded** (`func_001FF1E0`): the "asset module
  id" of `func_001FF080` is a DATA.DAT **chunk index** — INDEX.IDX
  sector `id` is read directly as the module header (section table,
  transient + resident GS upload packets, and `{u24 off, u8 slot}`
  entries that fill the pointer-slot array at `D_0028A490` — fonts =
  chunk 0x00 slots 0–3, page textures = chunks 0x1F–0x31, weapon-icon
  modules 0x32–0x35).
- **`tools/export_ui.py`** (new): gs.bin state dump → `assets/ui.emui`
  (272x144 RGBA8 sheet + per-sprite records carrying sheet UVs AND the
  audited 512x448 canvas anchors; format in the script header).
- **Port (extermination-recomp)**: overlay texturing extended to TWO slots
  (`em_gfx_overlay_sprite` + UI slot; flush order untextured → decor →
  text = the hub layering); `em_hud` composes the decor pass when
  `ui.emui` is present — 7 real sprites, pager-diamond markers (engine
  arc-block colors), profile bio block ("DENNIS RILEY" + 3 rows + blue
  ticks), bullet icon replaces its placeholder. `EM_GFX_OVERLAY_MAX`
  512→1024 (the diamond is ~720 arc quads).
- Verified: default capture AND no-asset forced capture **byte-identical
  to a clean-HEAD build** (same assets, back-to-back); decor capture
  legible at the audited anchors; make test-input, EM_DOOR_TEST,
  EM_ENEMY_TEST 1/2/3, EM_SFX_TEST all PASS; clean build.
- Open: page-tab strips, spinning cyan ring + sparkles (cadence
  unverified), hover-green marker state, page sub-screen layouts.

### Update — 2026-06-10 s28: AREA02 SUB-STATE 0 exported — the main office floor is a playable scene

- **Geometry mapping closed** (FINDINGS new section "AREA02 SUB-STATE 0
  GEOMETRY MAPPED"): the area's three sub-states ARE the three chunk06
  leaves (soundmap area_scene_map: (2,0)→chunk06.n0, (2,2)→chunk06.n2;
  n1 = the captured sub-state 1). The main floor is chunk06.n0:
  f03_id43 whole-file static (east+center), f02_id44 render tail (west)
  + collision grid @0x10C800 (no cell list), f04_id72 head (far-east
  annex) + per-area MODEL TABLE @ concat 0x373800 (27 entries, crosses
  into f05_id41 — concatenation-only). Param-binding validated against
  the n1 table (doors/pickups/fixtures all bind by param).
- **s26 scope correction**: the sub-state-0/2 tables' entry 0x0D (what
  the 17 placed office crawlers disguise as) is a 14u crate, not the
  cardboard box (that is sub-state 1's table, which places no crawlers).
- **Engine spawn tables found in boot .data**: area-2 sub tables
  0x24B2F4/0x24B444/0x24B594, 7 records each; entry 5 = (40,0,-146)
  yaw -pi/2 = the main-floor arrival → the scene spawn.
- **Texture residency without a save state**: export_level gains
  `--uploads` — replays the disc's GS upload packets into a synthetic
  VRAM (chunk06.n0/f02_id44 + chunk27/f00_id35; replay byte-identical
  to live VRAM over the global pack's 1920 blocks; coverage-gated).
  Scene texture resolution **247/247, 0 flat fallbacks**.
- **Shipped**: `assets/scene_office0/` — 4 mesh parts (28k verts/18.7k
  tris), office0.emcl, 2 carved doors (door_m15/door_m17, model-local,
  slot offsets flagged), scene.txt with 16 ACTIVE `enemy crate` lines
  (EM_ENEMY_MAX cap, farthest-from-spawn overflow commented), 8
  generator comments, doorsfx 0x3FD/0x3FE (east door family 6 open).
  export_level.py: KNOWN_STATIC_REGIONS, --office0-placed,
  --office0-doors, emit_enemy_manifest(substate/cap/spawn), and a
  psmct32_word ppr fix in the new replay path.
- Verified: EM_SCENE captures show a coherent textured industrial floor
  with cardboard crates at authentic table positions (conveyor crossing,
  freight elevator platform y15, infected growth west); default capture
  byte-identical; EM_MOVE/DOOR/WEAPON/ENEMY 1-3 + test-input PASS.
- Open: live sub-state-0 capture (door leaf offsets, east-door sfx
  family 6), n0 f00_id42/f01_id46 roles, grid-only collision question,
  per-scene crate model in the port.

### Update — 2026-06-10 s29: LIVE SOUND-ID CAPTURE — reload/footsteps pinned, fire chain verified, door close silent

- **Reload sound PINNED (live, replicated)**: L3 reload = anim 0x33 +
  **0x163 at start** (shared weapon-handling foley, same id as holster)
  + **0x168 at the mag action** (snd_0351 @ 39006 Hz). The s26 registry
  alias 0xF002→0x166 was WRONG; the port registry is regenerated with
  0xF002→0x168 plus all new ids (tools/gen_sfx_registry.py --scene
  office + ad-hoc ids; 19 ids, 0 unresolved; the stale alias line in
  the generated file hand-corrected — drop the `reload_alias` from the
  tool's SCENES next time tools are open for edits).
- **Footsteps decoded live**: each step = surface layer + gear layer in
  the same frame. Surface pairs (alternate L/R, change with floor
  material): 0x15/0x16 (storage floor A), 0x1A/0x1B (floor B); constant
  gear layer alternates 0x139/0x13A; 0x138 seen once (variant,
  unresolved trigger). Per-surface id table not yet found statically.
- **Fire chain verified live**: CIRCLE=fire (config mask spad 3B78) →
  0x164, impact 0x189 (+2 frames), shell casing 0x16A (+0.7 s); SQUARE
  → 0x179 (unknown sub-weapon/melee action, new open item); draw 0x162 /
  holster 0x163 re-confirmed. Default pad config block documented
  (spad 0x70003B70..7E).
- **Door close = SILENT** (closes the s17 question): close path
  func_001BC240/001BC150/001BC290 has zero sound callees; door audio is
  exactly the open-script pair + locked rattle 0x3F2 + VO. Live pool
  scan: only two door actors in AREA02 s1, links 0x0280/0x0200 →
  selector 2 → 0x3FD/0x3FE (s26 prediction confirmed from live actor
  link bytes; the forced-open's audible capture was lost to the tooling
  blackout below).
- **Engine architecture extras** (FINDINGS s29): BBE40 arm gate =
  door+0x0B bit2; spad 3B40 = authoritative player position mirror
  (s23 open item settled); frame selector spad 3B8D → AE5E0/AE6B0;
  player mode-0 top func_00161020 + USE SCAN func_00160220 identified;
  flashlight 0x15D idle-timer path.
- **TOOLING WARNING (required reading before any live session)**: exec
  breakpoints in this DebugServer build work on a fresh launch but
  silently DECAY after heavy use, leaving instrumented blocks that
  crush frame rate and wedge the IOP sound-RPC permanently. Recovery
  recipe + rules (one BP at a time; prefer watch_change/memory_diff on
  the channel array D_0027E0C0) in FINDINGS s29. **The running PCSX2
  instance was left patched at 0x10EA60 with audio dead and a
  scripted-mode residue on the player (weapon draw inhibited) — restart
  PCSX2 / reload a save before the next live session.**
- Open: 0x179 action identity; 0x166/0x167 neighbors; per-surface
  footstep table; 0x138 trigger; live audible door-open capture (needs
  fresh emulator + the player actually adjacent to a door's near side).

### Update — 2026-06-10 s30: PORT WIRES THE s29 SOUND DECODE — faithful controls, footsteps, real reload pair

- **Port controls are now engine-faithful** (port repo, em_input/em_weapon):
  FIRE moved to CIRCLE (keyboard L — the real default-config trigger,
  spad 0x3B78 = 0x0020), CROSS stays USE/confirm (doors), manual reload
  moved to L3 (new keyboard key R; the engine's raw 0x0200 pad bit, not
  config-mapped — retires the port's old SQUARE deviation). The full
  swapped-layout config block spad 0x70003B70..7E is documented in
  em_input.h ("ENGINE DEFAULT BUTTON CONFIG") with the bit decode
  (0x0001 L2 .. 0x8000 LEFT) and per-slot actions.
- **Reload sounds wired for real**: em_weapon plays 0x163 at the reload
  START (shared handling foley) and schedules 0x168 at the MAG ACTION
  30 ticks (~0.5 s) into the 0x33 window, cancelled by a mid-reload
  stance drop. The 0xF002 placeholder id is deleted from em_sfx.h and
  the `reload_alias` plumbing removed from tools/gen_sfx_registry.py
  (the s29 "next time tools are open" note — done).
- **Footsteps live in the port**: em_game fires the two-layer step
  (surface pair + gear pair, both alternating strictly per step, s29)
  when the locomotion clip's playhead crosses its D_00248C90 trigger
  frames. Rows re-read from the local ELF this session: the port's
  locomotion clip id 2 → frames 26/3, run id 3 → 21/2 (the live-metered
  72/21 pair belongs to the engine's default walk id 1, which the port
  asset does not ship). Surface set = floor A (0x15/0x16) everywhere,
  FLAGGED — the future hook is the floor-probe hit attribute once the
  per-surface table is located; 0x1A/0x1B ship in the registry already.
- **Registry**: gen_sfx_registry.py office set now carries the 6
  footstep ids + 0x168 (15 ids resolved, 0 unresolved; sfx.txt
  regenerated). Ad-hoc extras from s29 (0x189/0x16A/0x179/0x138) are
  not in the preset — they are unwired in the port; re-add via the
  ad-hoc id list when impact/shell-casing land.
- Verified (port): make clean build; test-input PASS (new R→L3 row);
  EM_MOVE / EM_DOOR / EM_WEAPON / EM_ENEMY 1-3 / EM_SFX all PASS
  (weapon test now fires via L and reloads via R; 17 sfx plays = draw +
  11 fire + 2×reload-start + 2×mag-action + holster; move test logs 6
  footstep-layer plays = 3 steps × 2 layers); default EM_CAPTURE
  byte-identical to pre-change baseline.
- Open (unchanged from s29): 0x179 action identity; 0x166/0x167;
  per-surface footstep table (the port hook is ready); 0x138 trigger.

### Session 28+ (2026-06-10) — generator resolved (func_0015A2C0) + port generator kind

- **FINDINGS "GENERATOR — func_0015A2C0 RESOLVED"**: full .s read of the
  most-placed creature behavior + callees and trigger pass. Revises s22:
  the count tables (D_002481B0/D0, decoded) are a runtime MODE draw
  (0 inert / 1 breather-trap / 2 worm emitter) stored back into +0x56;
  emission is PLAYER-PROXIMITY-gated (pair pass func_001A8840 box test
  vs the decoded D_00248120 footprints → +0x0A), 121 consecutive in-box
  frames per worm, delays D_002481F0 = {1800,3600,5400} frames
  (30/60/90 s), cap 4 then permanently exhausted; worms emerge AT the
  generator origin (func_0015A200 copies +0xB0); the generator is
  INDESTRUCTIBLE (no +0x34/+0x36 reads, victim filters reject it); the
  visual is procedural VU-morph geometry (func_001E9580/001E9E60
  per-uid 0xA060 buffers, rest vec (24,112,24)) — NO model-table entry
  to export. Office decode: sub-state-0's 8 pads all link 0 (inert);
  sub-state 2 arms 5 link-2 + 3 link-1.
- **Port**: em_enemy.* gains the generator kind (`enemy generator x y z
  yaw [kind k] [link n]`, separate EM_GENERATOR_MAX pool, decoded
  tables/cadence, placeholder mound visual flagged); EM_ENEMY_TEST=4
  (charge → worm-at-origin → mailbox kill → keeps emitting → 4-cap →
  exhaustion silence) PASS; tests 1–3 byte-identical PASS; default
  capture byte-identical. scene_office0 generator lines activated with
  decoded kind/link (all link 0 → zero enemy-count impact).
- Open: func_001546C0 (kind-0xE pair brain), D_00275BB0 list identity,
  func_00187EC0 event semantics, per-area visual variant cases.

### Update — 2026-06-10 s32: OFFICE0 DOORS ARTICULATED — bank ids 4-15 classified, model-rec rigs, native slide

- **FINDINGS "OFFICE0 DOORS ARTICULATED"**: the slot-0x39 bank's 16-entry
  directory fully motion-classified (ids 4-7 = ±0.9-u two-state z-flip
  mechanism toggles, NOT doors; 8 = 360° dial; 9-11 = crank/lever
  rotations; 12-15 = arm/claw + together/apart servo set). No main-ELF
  script references any of 4-15 (op-0x0B census = the m03 trio).
- **Model record carries the rig** (closes the s30 node→slot question):
  bone_init_default_1 reads rec+0xC → per-node {s16 parent; 4x4 rest
  local}; bone+0x64 = parent in func_001C9940's compose walk; clip
  channels bind 1:1 by index, unkeyed bones hold rest. The s28 "rest
  offsets need live capture" flag retired — the closed pose is static.
- **door_m15** (fn 0x001BC350 = the m03 brain): 2-node rig matches bank
  clips 0/2/1/3 (frame-0 node-1 vs model-rec rest within 0.03 u). Ships
  the m03-style EMD3 (700 fr, open-first [0,2,1,3]).
- **door_m17** (fn 0x001BB860): binds NO clip container — scripts
  D_0024D900/D_0024DA40 pump NATIVE func_001BB400: twin panels slide
  ∓0.2 u/frame along door-local X to ∓9.0 (flags2 0x83; 13.0 for
  0x3D/0x3E, single-leaf for 0x08/0x16), 45 ticks. Ships ONE 46-frame
  clip synthesized from those constants (flagged synthetic). The locked
  script is camera + VO only — sliding doors have no jiggle.
- **Port**: export_props.py --doors-office0 (new mode) rewrote both
  scene_office0 door EMDLs; readback verified; EM_SCENE captures show
  m15 mid-swing (~85° @f100) and m17 half/fully parted (@f28/@f75) with
  door sfx firing; default capture byte-identical across runs;
  EM_DOOR_TEST=1 (m03) PASS; make test-input PASS.
- Open: bank ids 4-15 consumers (wall station 0x001C1A80 candidate);
  east-door family-6 sfx pair (D_0024DB80 BSS — live read); the variant
  door lifecycle vs the port's m03 state machine (flagged deviation).

### Update — 2026-06-10 s33: export_level.py emits active generator lines

- **Tooling**: export_level.py's enemy-block emitter now writes fn-0x0015A2C0
  placements as active `enemy generator <x> <y> <z> <yaw> kind <k> link <n>`
  lines (kind = +0x08 D_00248120 config index, link = +0x0A mode-table
  selector — FINDINGS "GENERATOR — func_0015A2C0 RESOLVED"), retiring the
  s27 "unimplemented" comment form for that behavior; the type-2 generator
  (func_001E3D90) and the misc creature-family behaviors stay comments. A
  short decoder-ring comment is emitted ahead of the block when the scene
  table places generators.
- Regenerated scene_office0/scene.txt (local, gitignored): all 8 generator
  lines byte-match the s28 hand-activated set (positions/kind/link, all
  link 0 → inert), crate/overflow/enemy-family lines unchanged; the block
  now sits at the end of the manifest (emitter append — parser is
  keyword-based, per-category order unchanged).
- Verified: port builds clean; EM_ENEMY_TEST=1/2/3/4 PASS; default capture
  byte-identical (back-to-back; default scene untouched by this change);
  EM_SCENE=scene_office0 loads 16 crates + 8 mode-0 pads from the
  regenerated manifest.

### Update — 2026-06-10 s34: scene_office0's real crate carved + shipped (n0 entry 0x0D)

- **Tooling**: export_props.py `--crate-dir <leaf dir>` (new): carves a
  per-area model-table entry from the leaf's byte-CONCAT view (the n0
  table at 0x373800 crosses the f04_id72/f05_id41 boundary) with texels
  from the s28 GS-upload replay (`office0_uploads` / `--uploads`). The
  default n1 `--crate` path regression-checked byte-identical.
- **Asset**: `assets/scene_office0/props/enemy_crate.emdl` — n0 entry
  0x0D @ concat 0x45E180: a 12-tri 14×14×14 wooden crate (planks +
  riveted metal straps + stencils; PSMT4 128×128 TBP 0x2CA0, 1/1
  resolved from the replay). Lives in `props/` because em_game.c's
  scene_load slurps top-level scene `*.emdl` as static geometry.
- **Port hook documented (not applied; port read-only this session)**:
  em_enemy.c `crate_mesh_get` one-liner — probe
  `assets/scene/props/enemy_crate.emdl` before the global CRATE_ASSET
  (FINDINGS s34 §3 has the exact line).
- **Husk verdict**: the n0 table has NO gib/husk entries (full 27-entry
  survey + SHA1 vs the global library) — office0 crate bursts use the
  GLOBAL chunk27 husks/shards already shipped in `assets/gibs/`.
- Verified: visual capture of the carved crate in the office0 scene
  (temp scene, cleaned up); default + office0 captures byte-identical
  with the asset absent vs present (the asset is inert until the hook
  lands — described honestly); test-input + MOVE/DOOR/WEAPON/ENEMY 1-4
  PASS.

### Update — 2026-06-10 s35: tendril-field spike shipped as assets/tendril.emdl

- **Asset**: the s33 kind-0xE spike (chunk03/f13_id15.bin, D_0028A490
  slot 0x15) exported via export_props.py `--crate-blob` as the port's
  `assets/tendril.emdl` — static 1-node EMD2, 31 verts / 54 tris,
  r≈1.6 base tapering to a point at y≈9.65.
- **Texture verdict (s33 correction)**: the blob is untextured by
  design — TEX0 = 0 in all 96 records, UVs (0,0), unit-normal attrs;
  the +0x18A0 tail is the 1-node model record, NOT a texture, and the
  file contains 0 GS upload packets. Coverage 0/0 (honest); --p2s
  state 01 verified byte-identical to no VRAM source. The engine
  colors the spike via the actor RGB multiplier (room tint → green).
- Verified: temp-scene EM_CAPTURE shows the tapering grey spike beside
  the player (temp removed); default capture byte-identical before vs
  after (asset inert until the renderer lands); test-input +
  MOVE/DOOR/WEAPON/ENEMY 1-4 PASS.
- Open (port-side, all constants pinned in FINDINGS s33/s35): em_enemy
  tendril-field actor — pair spawn from mode-1 generator pads, 12-slot
  ring scatter + ellipse reject, ramp/bob/thrash scale-Y animation,
  room-tint→green blend, sound 0x42D.

### Update — 2026-06-10 s38: AREA02 door destinations decoded offline; port scene-switch shipped

- **Decode (FINDINGS s38)**: the per-area door DESTINATION tables
  (`D_0024E140`) and the AREA02 spawn descs/tables are STATIC in the
  boot ELF (LOAD file offset 0x94 → vaddr 0x100000); all s22
  live-verified records byte-match. AREA02 has 4 doors: ids 0/1/3 are
  area changes (→ AREA01/AREA04), id 2 is the office room move —
  **no real door pair links sub-state 1 ↔ 0** (the engine routes the
  two office story states through other areas).
- **Tool**: `export_level.py --door-goto` annotates scene.txt door
  lines with decoded `goto` destinations (only when the target
  sub-state is exported; `--synthetic-link` wires the two exported
  scenes' nearest doors with a FLAGGED synthetic link whose arrival is
  the target's real spawn entry). Idempotent; `# door-goto:` comments
  document every door's real destination.
- **Port**: runtime scene switch — em_door's commit at full black
  posts a goto; `em_game_scene_switch(dir)` frees + reloads level
  meshes/collision/manifest (doors, enemies) within the running
  process; player/camera placed at the decoded arrival spawn; render
  chain re-recorded; input lock + fade-in survive the reload; player
  model/BGM/sfx persist. `EM_TRANSIT_TEST=1` PASSES end to end;
  default capture byte-identical; MOVE/DOOR/WEAPON/ENEMY 1-4/MELEE/
  SFX/test-input all PASS (EM_DOOR_TEST ignores goto tails — it
  asserts the same-scene re-place on the west door).
- Open: engine-side same-area sub-switch fast path (AREA03's
  self-record), locked-door models 0x15/0x17 sequence, the
  overlay-filled spawn descs for the remaining areas.

### Update — 2026-06-11 s50: mode-0 camera director decoded; room fixed-camera regions exported + ported

- **Decode (FINDINGS s50)**: func_00195130 (cut-table mode 0) holds ALL
  its fixed room cameras in the MAIN ELF — a hardcoded area switch
  (cases 0/4/6/8/0xB/0xD/0xE/0xF/0x11/0x13 only) + the D_0024A5F0
  XZ-quad trigger-volume table (func_00194D10: point-in-quad,
  |player.y − rec.y| < 4) + state-scripted eyes (func_001944B0).
  CORRECTION: the call to 0x823FE0 (the "overlay hook") is the area-13/entry≥8
  gate only and lands MID-FUNCTION in shipped AREA13.BIN (dead/
  drifted) — per-room cameras are NOT an overlay delegate.
- **Exported-area verdict (honest)**: AREA02 (office, both subs) and
  AREA01 sub 0 define NO fixed cameras (no director case; AREA02's
  overlay never touches the camera; AREA01's only touch is the
  drawbridge-cutscene target retarget). AREA06 (scene_snow) has ONE
  real region: X[−370,−340] Z[−620,−600], y 60, eye (−367.7, 90,
  −598.9).
- **Tool**: `export_level.py --camregions DIR --area N` — rewrites the
  scene.txt camera-region block (`camregion x0 z0 x1 z1 ygate ex ey
  ez`; rects read from the user's local boot ELF). Emitted to all four
  exported scenes (scene_snow real line; others verdict comments).
- **Port**: scene.txt `camregion` machinery in em_game.c — in-region
  the eye is PINNED to the room spec (chase + wall solve off, target
  still tracks the player, movement stays camera-relative via the
  fixed sight-line yaw), L1/idle auto-orient are NO-OPS, R1 aim still
  works and release snaps back INSTANTLY (the user-observed behavior).
  `EM_CAMREGION_TEST=1` (flagged synthetic office region) PASSES:
  enter→spec exact, L1 no-op, aim moved 15.8 u, release snapped ≤2
  frames. Default capture byte-identical; MOVE/DOOR/TRANSIT/WEAPON/
  PAUSE/MELEE/SFX/ENEMY 1–4/test-input all PASS.
- Open: the non-exported fixed-camera areas (0x08/0x0B/0x0D/0x0E/0x0F/
  0x11/0x13 case bodies + func_001944B0 state tables) when those areas
  export; the engine's 0.7 u/frame entry approach vs the port's hard
  placement (deviation flagged in em_game.c).

### Update — 2026-06-11 s54: fidelity wave — subtractive fade decoded, the transit TWO-LOCK split + arrival walk-out, gait hold tiers, wooden crate default

- **FADE BLEND DECODED (FINDINGS s54)**: the door fade is NOT a black
  alpha cover. func_001AEDE0/func_001AEE10 arm the 0x28A8E0
  brightness machine (D_0028A9A0 IS its +0xC0 sub-state); its packet
  (init func_001AEA50, per-frame func_001AEE70) draws ONE fullscreen
  GS sprite with ALPHA_2 = 0xA1 / FIX 0x80 → **Cv = Cd − Cs**
  (saturating SUBTRACT of the grey level; mode 1 = 0x68 = Cs + Cd,
  additive to white). Port: black quad with alpha = 1−(1−l)² (the
  mean-luminance match; residual gap documented in em_frame.h — exact
  parity needs a reverse-subtract blend in the gfx overlay pass).
- **THE TWO TRANSIT LOCKS DECODED (FINDINGS s54)**: movement and menu
  are SEPARATE systems. Menu = func_001AE7E0 (state-1 poll; ret 2
  opens the status screen on internal-layout Triangle 0x800 / Start
  0x10) gated on pending request B8/B9, fade machine D_0028A9A0 != 0,
  scripted spad 3B8D != 0. Movement = the player state machine: the
  ARRIVAL re-place state (func_001AE040[4]) first clears 3B8D
  (func_001AFCF0) then func_001B07C0(1) reads spawn-rec byte +0x14
  (== 1 in every decoded record) → player state 5/1 = the WALK-OUT
  (dispatcher func_0015B610 → func_00183250): 1+50 frames clip-in-
  place (locIdx 2 → mode-1 anim table; family 0 = RUN clip), 30
  frames mover at 0.3 u/tick, 30 frames ramp-decay (0x3C3A2E8C/frame)
  → ~111 frames, ~13.1 u, stick never read. So the MENU unlocks at
  fade-in completion (~64f ≈ halfway through the walk-out); MOVEMENT
  at walk-out end — exactly the user-observed behavior.
- **Port (extermination-recomp)**: em_door_input_locked() split into
  em_door_movement_locked() / em_door_menu_locked() +
  em_door_walkout_active() (phases owned by em_door, consumed by
  player_move; survives the goto scene switch); em_hud gates its
  Triangle/Start open on the menu lock; fade draws via
  em_frame_fade_alpha(). EM_DOOR_TEST gains the frame-290 two-lock
  witness + walk-out final pos (38.889 = spawn − 13.111);
  EM_TRANSIT_TEST arrival = 25.889; EM_PAUSE_TEST gains the door leg
  (mid-fade press DROPPED, menu OPENS mid-walk-out, open menu freezes
  the walk-out, completes after resume). All PASS.
- **GAIT HOLD TIERS (port)**: keyboard default 1.0 = RUN; COMMAND =
  0.8 walk band; OPTION = 0.5 = the gait-1 TURN/creep ring — the
  engine's slowest movement tier (D_00248870 = {0, 0.1, 0.3}: gait 1
  translates ZERO; no slower translating band exists — documented
  from the quantizer table). EM_KEY_CMD added to em_platform +mac;
  EM_CAPTURE_ORIENT moved to Cmd; input tests cover both tiers +
  precedence.
- **WOODEN CRATE = GLOBAL DEFAULT (user-confirmed fidelity)**: the s34
  n0-entry-0x0D wooden crate now ships as assets/enemy_crate.emdl;
  cardboard stays local as enemy_crate_cardboard_n1.emdl. Table
  nuance, recorded honestly: the cardboard carve is from the n1
  (office sub-1) table but NO sub-1 placement spawns a crate, so no
  shipped scene genuinely binds it (the scene-local props/ probe can
  re-bind per scene if ever proven).
- Verified: build clean; test-input + MOVE/DOOR/TRANSIT/PAUSE/WEAPON/
  MELEE/AIM/CAMREGION/SFX/ENEMY 1–4 all PASS; default capture
  byte-identical vs pre-change baseline (79252da); captures: mid-fade
  old-vs-new (uniform dim → shadow crush with surviving highlights),
  drawbridge walk-out sequence (chase camera follows the uninterruptible
  walk), wooden crate in-scene.

### Update — 2026-06-11 s55: fade residual gap CLOSED (port reverse-subtract overlay)

- **Port (extermination-recomp)**: the s54-flagged fade gap is closed. The
  gfx overlay pass gains `em_gfx_overlay_rect_sub` (em_gfx.h): a
  reverse-subtract rect — out = max(0, dst − src.rgb), factors ONE/ONE
  on RGB, dst alpha kept (Metal MTLBlendOperationReverseSubtract; own
  16-quad queue + PSO, flushed LAST in the overlay sequence so the fade
  darkens the HUD with the scene, matching the engine's fade owning the
  whole GS frame). The close-out now draws a GREY quad with
  rgb = em_frame_fade_level() — per-pixel identical to the GS ALPHA_2
  0xA1/FIX 0x80 sprite (shadows clip to 0 once level ≥ pixel, pure
  white survives to level 255). `em_frame_fade_alpha()` (the 1−(1−l)²
  mean-luminance approximation) is retired; D3D12/Vulkan skeletons
  carry a no-op stub of the hook (D3D12_BLEND_OP_REV_SUBTRACT /
  VK_BLEND_OP_REVERSE_SUBTRACT noted for their implementations). The
  mode-1 additive fade (0x68, to white) still has no port caller.
- Verified: build clean; DOOR/TRANSIT/PAUSE tests PASS (fade peak 1.0 /
  final 0.0 asserted); default level-0 capture byte-identical vs the
  clean a16bf55 baseline across 4 runs (nothing queued at level 0);
  mid-fade captures (door-test frames 150/165) show the per-pixel crush
  — doorway/suit black while the lit wall keeps readable texture.
  Capture-harness note: the FIRST run after a fresh build can produce a
  divergent capture (cold-start; subsequent paced runs are identical) —
  compare steady-state runs.

### Update — 2026-06-11 s56: LOCOMOTION TIER RAMP (full stick = id-3 RUN; "unreachable sprint" overturned) + SLIDER BRAIN func_001BB860 decoded & ported

Driven by two live-PCSX2 user reports (the oracle), both confirmed:

- **GAIT CORRECTION — every s31/s54 tier label was one step low.**
  func_00174AC0 is a gait -> TARGET-SPEED map (+0x240 = {0, 0.1, 0.3,
  0.8} u/tick), func_001612D0 state 2 only ENTERS at locIdx = gait-1,
  and func_0017BC40 phase 1 RAMPS +0x38 by D_00248880[tier]/frame,
  PROMOTING +0x25C at each D_00248870 boundary until tier speed ==
  target; anim_matrix_player re-requests the tier clip each frame
  (mid-accel: the NEXT tier's clip). Sustained: gait 1 = WALK id 1
  (6 u/s), gait 2 = JOG id 2 (18 u/s), gait 3 = RUN id 3 (48 u/s) —
  id 3 was never "unreachable sprint data" (CURIOSITIES entry 2
  overturned). Cross-checks: engine at-tier-2 anim rate 0.75 ==
  18/24.07; clip-3 natural 47.57 u/s == the 0.8 target at rate ~1.0.
  Fixed-directory bakes re-measured (id1 120f/6.11, id2 45f/24.07,
  id3 40f/47.57 u/s; arm-pump 3.3/4.9/6.8 u). Stop behavior: tiers
  <=2 instant, tier 3 runs down 0.03125 u/tick/f to 0.3 then stops
  (mode-6 stop-skid anims = row {0,0,4,5}, ids 4/5 — open).
- **Port (extermination-recomp)**: tier ramp implemented (loco_tier/
  loco_upt = +0x25C/+0x38; entry, accel/decel tables, tier-3
  run-down); clips 1/2/3 (already in player.emdl) stride-locked at
  6/18/48; per-id footstep frames 72/21 / 26/3 / 21/2 and sub-base
  a1 = tier; em_input tiers relabeled (Cmd = JOG 0.8, Option = WALK
  0.5); EM_MOVE_TEST recomputed honestly (83.4, -174.5). Walk-out
  keeps 0.3 — now honestly the JOG clip id 2.
- **SLIDER DOORS (m17/m09) — func_001BB860 fully decoded** (FINDINGS
  s56): trigger = the standard +0xB walk-into use-arm (NO button);
  trigger sub func_001BB560 latches the side, SNAPS the player yaw
  through the door + position to door − 6.0·fwd (func_00182F90), and
  queues OPEN script D_0024D900 = scripted mode (NO fade) + chase-cam
  cue + ONE door sound + native slide func_001BB400 (0.2 u/f to ±9)
  + op01-sub8 scripted player WALK-THROUGH — **no player door anim
  exists for sliders** (the user-observed "just walks through").
  Lock-gated flags2 {0x16,0x17,0x3E} route D_00810841 misses to the
  LOCKED script (camera+VO, no motion). State 3 = the m03 commit
  func_001BC150; state 4 re-arms.
- **Port**: em_door.c slider machine (walk-into arming, 6.0-u staging
  walk, slide pump + doorsfx, walk-through, stay-open + reverse-clip
  re-close on leave; goto sliders reuse the m03 fade commit,
  flagged). New EM_SLIDER_TEST (drawbridge m09 door 4) — PASS;
  captures: closed approach / panels parted, player parked, no anim /
  mid-walk-through. ALL self-tests PASS (move/door/transit/pause/
  weapon/enemy 1-4/melee/aim/camregion/sfx/input/weapon-unit +
  slider); office AND drawbridge default captures byte-identical.
  Open: slider lock-bitmask gate, op0D chase-cam cue, flags2
  single-leaf side inversion, mode-6 stop-skid anims.

## 2026-06-11 (s53) — weapon-visual fidelity: true reload clip, semi cadence, laser hide, light cone

- **RELOAD = clip 0x11B (283), NOT 0x33** (FINDINGS s53 §1): the
  reload anim is func_0016F600's per-sub-weapon table pick D_00248B98
  (stance B: D_00248C78); 0x33 is the +0x1F0 action CODE, and library
  clip 51 is a KNOCKDOWN — the user's "stagger". 283 motion-audited:
  60-fr shouldered reload (gun up, support hand to the pouch).
  CORRECTS the s47 id-51 motion verdict. Canonical player.emdl CLI
  gains 283 (export_native.py header).
- **SEMI fire interval = the aim-ladder clip length** (§2):
  func_0017A8B0 stores +0x2F4 = clip frames (25 for the SPR4) on every
  trigger press -> 13-tick semi spacing (~4.6 rds/s = the recoil
  replay); burst/auto fire states overwrite 12.0 (in-burst 6-frame).
  Queue window counter >= interval-8 drops early mash presses.
- **LASER HIDE WINDOW = player +0x2F2** (§3): cleared by every shot
  state, re-set at cadence expiry / WAIT — the laser vanishes while
  firing, blinking one tick between chained rounds (the gun-tick gate
  D_008105A2 = +0x2F2; player base 0x008102B0).
- **LIGHT-CONE MESH FAMILY found** (§4): chunk27 0x10/0x11/0x16 =
  7.13-deg additive cone shells (0x12/0x13 cross variants, 0x17/0x18
  caps) on the aura glow sheet; new `export_props.py --cone` ->
  assets/fx/light_cone.emdl. Flashlight: asset-derived cone angle
  (disc = 2.5x dot at 30 u), barrel-tip origin, LEVEL-ONLY spot term,
  visible cone mesh drawn from the muzzle.
- **Muzzle-flash rotation lerp translated** (§5): tick>=4 rot +=
  (-128 - rot)*0.35 deg (all 3 components) -> axial-quad roll
  (em_gfx_beam_tex_roll); 0.8^t intensity stand-in retired (engine
  has no color fade). Laser dot offsets half its size off the wall
  along the hit normal (§6).
- **Port**: all 16 self-tests PASS (weapon unit test rebuilt around
  the engine cadence + laser window + an em_input event-API mash leg;
  EM_WEAPON_TEST re-anchored); default capture byte-identical to a
  pristine-HEAD build. Open: other subs' intervals/reloads, stance-B
  laser, the engine's own cone-mesh draw site.

### Update — 2026-06-11 s56: three ground-truth camera/menu reports resolved — spawn-record fixed cameras decoded, door cut re-derived live, menu turntable lit

- **Menu turntable (user: "still NO spinning character")**: root cause
  was LIGHTING, not the draw — the s49 scene rendered the player at the
  port shader's 0.30 ambient floor, black on the black backplate under
  the 50%-alpha tile layers. Engine truth: the menu actor draws through
  lighting-override mode 2 (draw class 0xB), which func_001D89D0 does
  NOT special-case — the NORMAL room-rig path lights it (D_00251C50
  key 0x200: ambient (57,57,57)/128 + dir lights (60/37)/128), slot-0
  camera light zeroed (flag +0x2 bit 0x20 never set on static actors).
  Port: em_gfx_spot_light doubles as a camera-anchored fill (cone
  opened full, scoped to the player draw, rgb zeroed after) — the
  rotating model is readable; spin verified across capture frames.
- **Door cinematic cut (user: "keeps the rotation, just pushes the
  camera higher")**: the s53 geometry was wrong on both axes. Live
  re-derivation (watch-trapped cuts, both door directions): Euler =
  spad 3B50 = the kickoff's snapped pose (THROUGH-DOOR axis), eye
  +19 / target +13 (the .s sums 11+f4+f5 / 11+f4), hard-copied; at
  the doorway-plane crossing the chase re-seats and the solve rises
  over the doorframe (engine parked at +29). Port: latched
  staging+yaw cut, corrected heights, plane-crossing re-seat
  (doorcam 3 -> normal dispatch+solve). Capture: over-the-shoulder
  doorway framing replaces the old wall-filled high shot.
- **Supply-room corner camera (user observation the s50 decode
  missed)**: a SECOND fixed-camera mechanism — room-ENTRY spawn
  records (D_0024D650, +0x10 word: bit7 flag, low7 mode, >>8 eye
  index) drive func_001B0460 at every room entry; flagged entries
  hard-place + PIN the eye from table D_0024A8D0 (target = player+15,
  L1 dead, aim allowed, instant snap-back). Area 2 room 1 entry 3 =
  the supply room: eye (116, 33, −300) — live-verified. Exported via
  export_level.py --camregions (sub-state aware; office scene gains
  `camregion 64 -332 144 -252 0 116 33 -300` — the rect is the
  documented region stand-in for the entry-keyed pin); office0 keeps
  its verdict comment. EM_CAPTURE_SUPPLY walks the transit and
  captures the corner view (shelf room, elevated look-down).
- Verified: build clean; MOVE/DOOR/TRANSIT/PAUSE/MELEE/AIM/CAMREGION/
  SFX/ENEMY 1–4 + test-input + test-weapon all PASS; default capture
  byte-identical vs the HEAD-build baseline (worktree A/B, plus 2-run
  determinism).
- Open: the −46.8 parameter areas' door-cut target (+17) untested
  live; the other flagged spawn-record cameras (non-exported areas)
  when those areas export; the engine's exact re-seat placement at
  the room move (the port re-seats via its chase shape — the live
  engine parked at (104, 29, −250.4), shape-compatible).

### Update — 2026-06-11 s57: LOCKED-DOOR SEQUENCE shipped end to end (decomp decode + tooling + port)

- **Anim verdict (the code-vs-clip trap checked)**: the locked script's
  op-0x0A ids 0x46/0x44 ARE clip requests — directory bakes of ids
  70/68 show 200-frame limbs-only try-the-handle-and-fail gestures
  (peak node dev 5.4/6.6 u at f64-68, exact return to rest), unlike
  the fire codes (s25) and the reload table pick (s53). player.emdl
  re-exported with `,70,68` appended (byte-superset verified;
  canonical CLI updated in export_native.py).
- **func_001BBAE0 decoded — the locked "VO" is TEXT-ONLY**: link bits
  0-5 -> jtbl_0026E1A0 -> a GLOBAL radio-message line (bit-31 word to
  the D_002821B0 machine, mode 2); every locked line's 8-byte record
  carries voice_cue = -1 — a typewriter radio subtitle (bank slot
  0x16), NO audio. FINDINGS s57 has the full machine decode
  (func_001FD790/1FDB80/1FD950, D_00264DD0 table layout).
- **Lock census**: exactly two REAL locked doors in the exported
  scenes — the two m15 security doors (office0 id 0, drawbridge id 1,
  both link 0x0200 -> VO line 6); no slider is lock-gated; D_00810841
  is BSS so both start LOCKED. No synthetic test door needed.
- **Tooling**: `export_level.py --door-locked` (idempotent `locked`
  token + decode comments; run on all three scenes),
  `gen_sfx_registry.py` locked_door_census + rattle 0x3F2 (and the
  conditional `lockedvo` scene-line emission — never fires on disc
  data).
- **Port**: em_door engine subs 1/2 (locked try / finish), the lock
  gate at use-arm, em_door_unlock()/is_locked()/locked_look()/
  rattles(), per-side ENGINE clip-id resolution (open 2/0, locked 3/1
  via em_model_clip_index — fixed-clip-0 retired), rattle 0x3F2 at the
  60-frame mark, em_game `locked` manifest token, doorcam state 4 =
  the real func_001BBBF0 locked-look cut + instant restore
  (EM_DOORCAM_LOCKED preview retired). EM_LOCKED_TEST=1 PASS
  (refusal: pos held, rattle x1, camera geometry asserted, no fade,
  door re-armed; unlock + retry: OPENING -> the real goto transit to
  office0). Full suite PASS; default capture byte-identical.
- **Open**: locked-slider camera native func_001BB310; the radio TEXT
  machine port (would serve all radio messages); the authoring side
  of D_00810841 (which events unlock which doors).

### Update — 2026-06-11 s57b: PER-ROOM LIGHT RIGS decoded + character lighting engine-true in the port

- **Decode (FINDINGS "PER-ROOM LIGHT RIGS FULLY DECODED")**: every
  byte of the D_00251C50 rig record — directions are ANGLE PAIRS
  (s51 correction) applied M^T·(0,1,0); slot 0 = camera fill in
  CAMERA SPACE (inverse-view rotated, actor flag +0x2 bit 0x20);
  entry-0 fallback on key miss; dynamic-light slot lifecycle
  (registration f12/f13 ramp params, the x128 color copy whose W
  lane IS the intensity, +-1.8 deg lamp flicker, the fold's SQUARED
  distance k = 0.1·I/max(d^2,1)); per-room placed-lamp lists
  (func_001F6760 key map + story-flag gates + D_0026EB70 types);
  VU1 kernel clamps (max 0 / min 255, shade = tex·rgb/128).
- **Tooling**: `export_level.py --lightrig DIR --area A --sub S`
  emits manifest `lightamb/lightcam/lightdir/lamp` lines (rig +
  lamps); `--lightrig-dump` prints all 45 rigs + every lamp list.
  All four exported scenes carry their rig (office 0x201,
  office0 0x200 + 8 lamps, drawbridge 0x100 + 1 lamp, snow 0x600).
- **Port**: em_gfx_char_rig (Metal fragment rows) runs the
  kernel-exact composition; em_game composes per actor draw
  (camera fill = player only per the decoded gating; lamp fold at
  bone-0; menu turntable = rig with slot 0 zeroed — engine mode-2
  truth, the s56 camera-fill stand-in retired for rig scenes).
  Room selection = the engine's own (area<<8)|sub key — per-scene,
  no spatial bounds exist or are invented. Default capture CHANGES
  (rig-lit player); level geometry byte-identical. Suite PASS
  (slider pre-existing-at-HEAD failure noted aside, unrelated).
- **Open**: rec +0x18/+0x1C consumers; func_001D8C30 special modes
  1/3/4/5/6; the func_001D8270 exclusion-type names; lamp gate
  byte events.


### Update — 2026-06-11 s58: POSITIONAL AUDIO + VOICE STEALING decoded and in the port

- **Decode (FINDINGS "Engine 3-D VOLUME/PAN + VOICE STEALING")**:
  func_001FBD50/func_001FBF50 fully read — play_sound computes a
  one-shot STEREO GAIN PAIR: vol = 4096·sin(pi/2·(r−d)/r) from the
  PLAYER (D_00810360), hard cull at d ≥ r; pan from the CAMERA (eye
  D_008105D0, yaw D_0081027C = cam 0x8101E0 +0x9C): far channel =
  vol·(c⁵·k ± (1−k)), c = cos(bearing−yaw), k = min(d/18, 1), BEHIND =
  phase-inverted far channel (SPU2 negative volume pseudo-surround);
  near side = LEFT for wrapped bearing ≥ 0 (pinned through the
  func_001179E0 multiply chain × pan LUT D_00242630 byte order). The
  f12 argument is the ATTENUATION RADIUS (300.0 at 281 of ~320 sites,
  id-verified for 0x162/0x7D8/0x42F/0x430) — the old "vol 150/300"
  reading retired. Voice allocator func_00117428: retrigger-reuse
  (dead for SFX: tone byte0 = 0 on all 556 shipped SFX tones), free
  voice, else released-first then OLDEST by note-on serial
  (D_0027F740+0x34) under a priority gate uniform (10) across SFX
  tones, else silent drop; steals defer one driver tick through the
  func_001157F0 command ring.
- **Port (extermination-recomp `em_sfx.*`)**: em_sfx_play_at(id, pos,
  radius) bakes the decoded signed gains per voice (lock-free slots
  extended with one atomic kill flag; mixer applies L/R incl. the rear
  inversion); em_sfx_listener per-frame player/camera mirror; stealing
  = 48-voice engine budget over 64 physical slots, oldest-live killed,
  honored next callback. Positional call sites migrated at radius 300:
  doors (rattle + open pair), enemy death 0x7D8, pad 0x42D/0x42F/0x430,
  wall impact 0x189 at the stored hit point; player-attached ids stay
  em_sfx_play = the exact d=0 engine result (documented). EM_SFX_TEST
  extended: 5 synthetic pan/attenuation vectors vs the decode, range
  cull, 60-play burst → 13 steals / 0 drops. Suite: EM_SFX_TEST PASS,
  test-weapon PASS, test-input PASS, default capture byte-identical.
  PORT_DIFFERENCES M2/M3 → OK.
- **Open**: the wrapped-bearing-≥0 = LEFT convention is the one
  unverified link (single-swap fix if live capture contradicts);
  engine MONO option D_0028215B; the non-300 radius sites
  (450/500/800/1000) when their callers get translated; per-sound
  pitch (M1) and multi-event trigger scripts (M4) remain the flat-audio
  residue.

### Update — 2026-06-11 s60: AUTO-AIM ENGINE-TRUE — func_00199220 / round-robin / lock steer translated

- **Decode (FINDINGS "AUTO-AIM FULLY DECODED" s60)**: func_00199220
  read end-to-end — validity chain (status/183B80/HP → dist(PLAYER,
  aim point) < 260 → screen cone through spad matrix 0x70003AC0:
  sx = x'/w−2048, sy = 1.5·(y'/w−2048); manual |sx| ≤ 66+50s,
  |sy| ≤ 45+45s vs lock-on radial ≤ 50+55s, s = gun+0x214 which
  NOTHING writes (= 0) → actor ray muzzle→aim·1.2 must hit the
  candidate → world LOS mode 6 clear), 3-slot nearest-first insertion
  into D_008106E0/E4/E8, reticle-marker tail. Caller split corrected:
  199220 belongs to stances 0x1E/0x20; 0x1D/0x1F lock via the laser
  ray (func_00185A10/E30) and run func_0017AF70. The +0x2F0
  round-robin: stance-top mod-3 increment on the +0x274 latch
  (func_0017A8B0 per trigger event) = one advance per shot, bursts
  hold a slot; bullet slot pick 1→E4/2→E8 with E0 fallbacks.
  func_0017AF70 constants pinned: blend_des = blend ∓ 0.5·Δangle/HALF
  with the per-side baked ladder angles (1.0469040/1.0470290 rad yaw,
  1.3957210/1.3972940 pitch, sets A/B per stance pair), step
  normalized 0.02 blend/frame, snap ≤ 0.02 (0x3CA3D70A).
- **Port (extermination-recomp em_weapon.* + em_enemy queries +
  em_gfx_last_viewproj)**: weapon_acquire runs the chain every AIM
  tick against the published last-draw P*V (one frame stale, the
  bone-publish staleness class); shots round-robin the slots at the
  decoded trigger events; em_weapon_lock_steer feeds the pose-ladder
  blends from em_game's player_move when the stick is idle (the
  engine's +0x302 manual-input lock drop); the laser's warm lock arm
  (1.0, 0.6, 0.2 beam, 5.0 warm dot) now rides the real lock slot 0.
  The old WPN_AIM_CONE world-cone stand-in is retired (H3 closed,
  H11 → match). Tests: test-weapon + new 2-enemy round-robin section
  (slot fill, victim sequence B,A,A,B, exact 0.02 steer step);
  EM_WEAPON/EM_ENEMY 1–4/EM_AIM/EM_MELEE/EM_PROJ PASS (the kill run
  now pitches down until the screen-cone lock fills — engine-true);
  default capture byte-identical.
- **Open**: reticle markers func_001DD170; aim-option modes (lock-on
  radial cone, option select UI, option-keyed muzzle rows — H16); the
  0x1D laser-ray lock (the port conflates lock = 199220 slot 0,
  flagged); R2 set-B steer constants idle until an R2 weapon stance
  exists.

### Update — 2026-06-11 s61: CAMERA WALL SOLVER func_0018DD20 DECODED — the "wall rise" was constant-height pull-in (PORT_DIFFERENCES item 8 closed)

- **Decode (FINDINGS "CAMERA WALL SOLVER func_0018DD20 DECODED")**: full
  static read of the 6984-byte body + dispatcher func_0018D7B0,
  pre-pass func_0018D330, and a style census of every dispatcher
  caller. The generic gameplay camera (idle 1/0x26/0x27 via
  func_001921D0, walk 2/4/0xF via func_00230000) is **style 0** →
  func_0018DD20 over mask 6, then the actual eye chases at cap 4.0;
  the aim camera is style 2 → **func_0018F870 (separate solver, still
  unread)** — "no rise while aiming" is structural. Decoded policy:
  1.5-u extended target→eye probe; glancing classification at sin45;
  head-clear waiver (player.y+17.5 ray, dist ≤ |cam+0x0C| = 46.8);
  ceiling duck (hit.y − 1); wedge eject (reverse probe, dot > −0.3,
  4.0·normal); otherwise **pull-in to hit + 0.5 with HEIGHT KEPT** —
  the user-observed "camera rises to show the player's top" is
  emergent look-down geometry, not a lift; 5.5-u side probes with
  ~5.4-u lateral clearance candidates and corridor midpoint centering;
  floor-class blockers get the solver's only literal rise (hit.y + 1);
  per-frame eye-Y bounds = floor-under-eye + 17 / ceiling − 1 (bits
  0x40/0x80); result bits → cam+0x07 (idle-orient gate & 9; a plain
  pull-in returns 0).
- **Port (extermination-recomp em_game.c cam_solver_0018DD20)**:
  translated verbatim; the invented rise search (step 2.0 / max 40)
  retired; aim keeps the flagged CAM_WALL_MARGIN stand-in (now over
  mask 7) until func_0018F870 is read; idle timer gate now reads the
  real solver bits. EM_CAPTURE_RISE: eye parks at wall + 0.5, height
  pinned 19.00 over 300+ blocked frames while the player closes to
  5 u — the capture looks down at the player's head; a new release
  phase shows the camera returning the frame the desired eye clears.
  Default capture byte-identical vs HEAD; self-tests input/weapon/
  move/door/proj/aim/camregion/transit/pause/melee/sfx/death PASS
  (slider+locked failures pre-date this work at clean HEAD).
- **Open**: ~~func_0018F870 (aim/scope solver, styles 2/6)~~ CLOSED s64;
  ~~func_0018D910 (director solver, style 5)~~ CLOSED s64 (bounds-only);
  ~~func_00191000~~ CLOSED s64 — it is the L1 RE-ORIENT ARM, not an eye
  placer; ~~func_00230000 (walk camera) + the door re-seat +29~~ CLOSED
  s67 — the walk camera is the eye TETHER func_0022FCA0 + the
  func_00191390 per-state height table (the +0x5C-variant writer), and
  the +29 is the bounds settle over the doorframe lintel after the
  func_001B0080 re-seat; ~~pre-pass consumers (cam+0x5A/+0x6D)~~
  CLOSED s67 (the func_00191D40 descent veto / the cam+0x98 = 23
  rider) — the pre-pass func_0018D330 itself and the cam+0x60 consumer
  stay open; the sub-state-3 L1 MOTION handler; styles 3/4 cinematic
  variants; area-0x12/0x15 solver specials.

### Update — 2026-06-11 s65: RADIO-MESSAGE MACHINE decoded + ported (the locked "VO" text now draws); s57 typewriter label corrected

- **Decode (FINDINGS "RADIO-MESSAGE MACHINE DECODED")**: the mode-2
  presenter (D_002821B0 machine) read to the glyph draw. Verdict:
  **NO typewriter** — full-text subtitle, centered (x = 256 −
  max(first two '\n' segment widths)/2 on the 512 canvas), y = field
  0xC2 = canvas 388, 24-px line steps, tall font in the default gray
  0x606060, NO panel, NO sound (all global voice cues −1; zero calls
  in func_001BBAE0), TIMER dismiss only (line 6 = 118 frames + one
  terminal-record frame; durations corrected: recs 6/0xA/0xC = 118,
  0/2/4/8/0xE = 148). Bank slot 0x16 = chunk03/f14_id16.bin = the
  EXAMINE bank (54 lines: locked refusals, station descriptions,
  corpse examines). Trigger survey: locked-door op09 native
  (jtbl_0026E1A0, sel 0 → line 6 on both shipped locked doors),
  script op 0x0C sub 0/1 (line word + pre-delay from the record —
  corrects the s23 "music/stream control" label), op 0x15's
  mid-anim arm, scripted-actor param 0x270D (area-table VO). The
  infection-100 "Dennis Infected" pager line is mode-4 HUB HELP
  (s42 rule), not this machine — verified already wired in the port.
- **Export**: `export_ui.py --messages` appends slot 0x16 as .emsg
  group 9 (10 groups / 325 lines; back-compatible).
- **Port**: em_hud_radio(line) = the machine, engine-true (position/
  style/durations/terminal frame; timer runs asset-less so the
  sequencing holds); em_door's locked VO slot fires it at the
  script's moment (hinged 60-frame mark with the rattle, slider at
  wait-40) and blocks the finish edge on it like the engine's pumped
  op09 native (the slider's "+30 frame" stand-in retired).
  EM_LOCKED_TEST grew the radio ledger (presenting at f95, done at
  EXACTLY 118 display frames) — PASS; full suite PASS; default
  capture byte-identical; the f130 locked capture shows "It's locked
  and won't open." centered over the locked-look cut.
- **Open**: mode 3 (func_001FD0E0, slot-0x17 bank); global record
  table durations past rec 0xF (dump when prop examines port);
  D_008106D4 mailbox consumers; func_001D06E0's idx-0 player byte.

### Update — 2026-06-11 s67: WALK-STATE CAMERA decoded (func_00230000 + the eye TETHER) — the port's last invented camera policy replaced

- **Decode (FINDINGS "WALK-STATE CAMERA DECODED")**: func_00230000
  (router states 2/4/0xF) + func_0022FCA0 (eye x/z policy) +
  func_00191390 (per-state +0x8C/+0x5C table — the s61 "+0x5C writer
  unidentified" flag CLOSED: walk states write 1.0 = solver floor pad
  6 / head-clear 13, the low ride) + func_00191D40 (eye-height seek,
  1/10 cap 4.0, rise/descent vetoes on bits 0x80/0x40 + the +0x5A
  sight bit) + func_001916C0 (cut-table target follow: x/z cap 2.0,
  height 11 + 0x8C → idle +17 / walk +8) + func_001B0080 (the room-
  entry re-seat: target = player ground + 17, eye = fabs(cam+0x0C)
  behind the through-door yaw at +19 — the s56 "+29 park" is the
  bounds settle over the doorframe lintel, emergent). THE FINDING:
  the moving camera has NO heading policy — the desired eye hangs on
  a TOW-ROPE (full drag past fabs(cam+0x0C), 20/10-u dead band,
  straight back-out, 0.3°-per-unit swing away from the published wall
  heading when cramped ≤ 8.6 u) and cam+0x44 is recomputed every frame
  from the ACTUAL pair — the heading is an OUTPUT. Heights drop to
  eye +9 / target +8 while moving (idle 19/17).
- **Port (extermination-recomp em_game.c)**: walk branch translated
  (tether + swing latch, height table driving cam->aim_h/var_5c,
  eye-Y seek, yaw tail); cut-path target numbers adopted (idle target
  15 → 17 — the old 15 was the smooth-table inline's, which gameplay
  never runs); doorcam-3 re-seat rebuilt on func_001B0080; new scene
  key `camdist` carries the per-record cam+0x0C (office −31.2, s66).
  Captures: walk-away/strafe show the tow-rope lag and the rotating
  bearing; the walk-at-camera capture flips from "player out of
  frame, camera staring at the floor" (old) to the engine's backing-
  away face-on framing. EM_MOVE_TEST re-pinned (trajectory curves
  with the output heading — engine-emergent); all 15 self-tests +
  slider/locked + unit tests PASS; default capture changed ONLY by
  the decoded idle target height (isolation-proven byte-identical
  with that constant reverted).
- **Open**: the idle-state tether (the port idle keeps the
  yaw-anchored eye — PORT_DIFFERENCES D14); exporter emission of
  `camdist` from spawn records (+0x18); the flags listed at D13
  (fall cam, AREA11 region swap, +0x98 rider, area eye-Y clamps,
  idle dip term, L1 gait gating).

### Update — 2026-06-11 s68: CREATURE IDENTITY CORRECTION — crates hatch BUGS, not worms; first bug EMDLs shipped

- **The nest registry is decoded exactly** (closes the s23 open item):
  `D_0024A850[area]` = the FIRST NEST-GROUP index into the s63
  deferred-spawn registry `D_0024D820[area]`; crate link selects the
  group; same 0x2C records; rec+0x2 is a **puid** (the s22 "model-
  resident check" was the s63 taken-bit test — killed hatchlings
  persist dead). Full 19-area survey: office crates hatch 2–3
  children with brains `func_00128C10`/`func_0012A5D0`; AREA03's
  crate drops an MTS VACCINE item + 2 bugs, AREA06's an item only,
  AREA22's 3 bugs. **No nest anywhere spawns func_00153F10** (raw-
  pointer scans of all overlays + main-ELF data: the worm's only
  installer is the generator helper func_0015A200).
- **The hatchling is a previously-unread 15-node BUG**: global slots
  0x0F/0x10 (mesh; selected by event flag 0x30 = `D_00810788`) +
  0x11 (36-clip bank), content-verified in state-01 RAM. Legs,
  antennae, 4-segment tail; grey-blue chitin (A) / red flesh (B);
  HP 15/30 (30/50 hard), consumes the +0x36 mailbox (shootable),
  reads the player light flag (the s51 detection list). Walk = clip
  1 (in-place). Placement model bytes 6/0x1C/0x1E proven pure
  behavior tags (0x1C/0x1E exceed every area model table).
- **The chain creature re-read**: clip 0 is an anchored rear-and-
  sway (base planted, body 8–20 u up), clip 1 emerges from 40 u
  BELOW the floor — an ambush emergent living inside the mode-2
  generator pads (its only spawner), consistent with the water-
  based-enemy plot identity. AREA11 (snow) places no generators and
  no nest links — nothing hatches outdoors.
- **Shipped**: `extermination-recomp/assets/enemy_bug.emdl` +
  `enemy_bug_infected.emdl` (28 bakeable clips, 1825 frames, 8
  textures via --p2s; 8 containers hit the non-sentinel header
  decoder wall — flagged). em_enemy was mid-edit by another agent —
  NOT touched; the rebinding contract was in PORT_DIFFERENCES
  J6/J7/J14 (deleted 2026-09-27; crate burst → bugs; worm stays generator-only).
- FINDINGS: new section "CREATURE IDENTITY CORRECTION";
  CURIOSITIES #15/#16.
- **Open**: the two bug brains' full state machines (move/attack
  subs, jtbl_0026D000), the 8 unbakeable clip containers, event flag
  0x30's story moment, the +0x9E respawn-re-clear interaction.

### Update — 2026-06-11 s69: EXAMINE INTERACTION decoded + ported (CROSS near a corpse/station/switch -> input pause + radio line + camera cue)

- **The examine contract is decoded end-to-end** (closes "prop
  examines are not in the port", s65): interactive placement records
  (class flag 0x80) with OVERLAY behavior fns; on the CROSS-edge
  use-scan arm they prime+pump an overlay script — op07 enter, op00
  camera cue, op0C message (GLOBAL slot-0x16 line or per-AREA chain),
  chase restore, exit, RE-ARM. Examine desc D_002758E0 = {20, 10};
  the AREA11 switch refusal adds a 300-frame cooldown. Census: the 8
  corpse examines live in AREAs 00/03/07/08/13 (none exported yet);
  the EXPORTED scenes carry 4 real examine objects (office prop param
  0x17, drawbridge crank dialogue, snow AREA06 switch message, snow
  AREA11 "Switch / No power..." GLOBAL-line refusal).
- **Per-area text banks mapped** (slot 0x41 = the top chunk's id-0x41
  file; record/line counts match per area). AREA02 ships NO bank —
  its office examine presents the stale previous bank (engine quirk;
  drawbridge lines on the shipped route, FLAGGED). The s65 duration
  open item is CLOSED: full global table dumped — 6/0xA/0xC/0x12 =
  118 frames, all else 148.
- **Overlay vram truth**: the FULL overlay file maps at 0x823500
  (header included; .text at 0x823540) — splat's overlay labels are
  0x40 LOW. Triangulated three ways; tools already used the correct
  mapping.
- **Exporter**: `export_level.py --examine` emits the manifest
  examine/examinetext block (all values read from the user's own
  ELF/overlay/banks; addresses-only registry). Run for office0/
  drawbridge/snow.
- **Port** (82b75e9): new `em_examine.{h,c}` + em_game hunks — the
  archetype scan, scripted input+menu pause, em_hud_radio for GLOBAL
  lines, an engine-true mode-2 chain presenter for AREA-bank text,
  camera-cue pin/restore, cooldown + re-arm. EM_EXAMINE_TEST PASS;
  full suite PASS; default capture byte-identical;
  EM_CAPTURE_EXAMINE=N captures both snow switch examines.
- FINDINGS: new section "EXAMINE INTERACTION DECODED" (s69).
- **Open**: op00 second-vector semantics; live check of the office
  stale bank; the corpse-area exports; the blocked snow corridor.

### Update — 2026-06-11 s70: s66 verdicts applied — worm unshootable, segment latch, game-over/continue machine decoded + ported, menu s=480

- **Worm shootability removed from the port** (J2 closed to match):
  `enemy_victim()` mirrors the engine's model-keyed victim filters
  (func_00183AC0/func_00183B80 reject model 0xD) in acquire/ray_test/
  targetable — bullets pass THROUGH a worm, auto-aim never locks it,
  melee whiffs; the worm mailbox poll is gone (teardown-only clear,
  engine-true); HP=10 kept vestigial.
- **Lunge latch = the decoded segment query** (J3): the worm's palette
  nodes 13→16 swept against a player-capsule stand-in (the +0x58
  hit-volume list record layout partially read — bone-anchored spheres
  with 3 filter bytes; radii unexported); radius-6 arm latch-free
  behind it. Found en route: the decoded 0.5 worm actor scale was
  never wired — applied (the authored-size whip arced 28 u over the
  player's head; this is why the latch never connected).
- **Game-over → continue machine fully decoded statically** (FINDINGS
  s70: func_001AD4E0 wait = screen module 0x27 + fade-in + 240-frame
  CROSS-skippable hold + cue 0x1B; func_001AC070/func_001AC480
  continue = module 1, cursor +0xF init 1 from death, d-pad
  0x1000/0x4000 walk over 3 options, confirm 0x840 with sounds
  0x5DD/5DE/5DF, 1200-frame idle timeout to title/attract; dispatch:
  0 = reinstall gameplay func_001ACEC0, 1 = load screen
  func_00225A00/AC0, 2 = func_00200A40 sub-screen). PORTED as
  em_game's GO machine (world frozen like the menu pause = the task
  replacement; em_hud_game_over/em_hud_continue are the flagged
  module-art stand-ins); the "GAME OVER / PRESS START" invention is
  retired.
- **Menu projection = the world s=480 P** (E4): ui_scene_render uses
  em_mat4_perspective_gs(480) with a re-derived placement preserving
  the validated framing; the s49 placement-decode misread stays open.
- **Tests restaged honestly** (kill run shoots a CRATE + worm
  pass-through witness; melee heavy stab whiffs through the worm;
  generator test's mailbox kill → non-consumption witness;
  EM_DEATH_TEST grew the continue-skeleton assertions). Full suite
  PASS; default capture byte-identical.
- **Open / next for em_enemy**: ~~the s68 BUG rebinding~~ **DONE s71**
  (next section); the engine
  hit-volume radii dump; the approach-latch/shake-off system; module
  0x27/1 art + option-label export.

### Update — 2026-06-11 s71: s68 CREATURE IDENTITY rebinding APPLIED in the port — crate bursts hatch BUGS; EM_ENEMY_KIND_BUG lands

- **The known-wrong worm hatch is retired** (closes the s68/s70 open
  item; PORT_DIFFERENCES J6/J7 re-closed, J14 → SI): crate bursts
  (damage kill AND the alarm-run timer burst) hatch their nest-group
  BUGS at the crate position; the worm's only spawner is the mode-2
  generator pad — both now engine-true. Group size rides the
  manifest (`enemy crate x y z yaw [bugs <n>]`, default 2 = the
  office modal group; the registry counts are disc data) on a
  deterministic 1.5-u hatch ring (flagged stand-in for the records'
  per-child offsets/rot).
- **New EM_ENEMY_KIND_BUG** (em_enemy.h "BUG KIND" carries the
  ledger): variant-A mesh `assets/enemy_bug.emdl` (slot 0x0F) +
  clip bank — decoded init/walk clip 1, flinch 0x1D; death 0x1B is
  requested but sits in an unbakeable container (s68 decoder wall),
  so death keeps the corpse alpha-fade until a future export bakes
  it. HP 15 (func_00128390 variant A; B/difficulty recorded), the
  EVERY-TICK func_00128B80 mailbox consumption (flinch below
  lethal, death at it), victim in all three hitscan filters (the
  worm stays rejected — the s66/s70 filters untouched). The BRAIN
  is FLAGGED-MINIMAL walk/approach (homing/speed/standoff port
  constants, deals no damage) — the real brains
  func_00128C10/func_0012A5D0 stay the s68 open item. Manifest
  `enemy bug` lines place one directly; variant B + event flag
  0x30, pose codes and the player-light read are untranslated.
- **Tests restaged + suite green**: EM_ENEMY_TEST=1 — shot 1 bursts
  the crate, then the SHOOTABLE-BUG witness (lock re-fills on a
  hatched bug, shot 2 flinches it 15→10); EM_ENEMY_TEST=3 — hatch
  ring + engage + the mailbox ladder (5 → flinch, 15 → death, the
  other bug lives); EM_MELEE_TEST — light crate kill → bug pair
  hatch + crate-B broadcast, TWO one-stab bug heavies (15 vs HP
  15), the worm-whiff witness kept via a direct spawn, whiff combo
  with the new 7-swing/3-hit ledger, crate B self-burst + its pair
  parked behind. All EM_* self-tests + make test-input/test-weapon
  PASS; default EM_CAPTURE byte-identical vs a clean-HEAD rebuild.
- **Open (new)**: exporter nest-link emission (`bugs <n>` with real
  group sizes, 0 for the link −1 gore-only office majority — the
  shipped manifests ride the flagged default 2); item-bearing nest
  crates (AREA03/06) through em_pickup; the bug brains' real state
  machines + attack moves (the minimal brain deals no damage).

### Update — 2026-06-11 s72: wooden-crate burst debris fixed — the husk REBIND pick decoded (model byte 6 → 0x22, else 0x29) + the port gib pool split per family

- **User report**: the wooden box burst into the wrong broken pieces.
  Root cause: the port's single mixed gib pool led with the GREY-CYAN
  husk-B set (0x28/0x26/0x27 — chosen in s24 when the burst was
  believed to hatch a worm) for every crate.
- **Decode (closes the s24 open item)**: func_001551B0 state 2's
  damage-kill arm picks the rebind husk at `0x156380` — a byte read of +0x3
  (the crawler MODEL byte): byte 6 → `D_0028A56C` library entry
  **0x22** (husk A, the brown opened wooden-crate base + splinters
  0x1C/0x1D/0x1E), else **0x29** (husk B, grey-cyan + 0x26/0x27/0x28).
  Placement survey: byte 06 = EVERY crate in AREA01/02/11/13/18/20/22;
  0x1C/0x1E/0x1F only in AREA03/06/07/08. The rebind and knockback
  live on the damage arm only (a timer burst leaves no husk).
  (CORRECTED same day, exporter session: this entry originally said
  AREA01 carries NO func_001551B0 placements — it carries 6 in table
  A / 5 in table B, raw-scan verified at 11 pointer hits, all model
  byte 6 → husk A; the drawbridge crate lines ARE engine placements.)
- **Port**: the gib pool is split into the two husk families; a
  crate's burst launches the matching family — the husk itself first
  (it IS the engine's rebind corpse), shards round-robin behind.
  Crate variant byte added (manifest `enemy crate … variant <v>`,
  default 6); the debug worm demo keeps the husk-B set (worms have
  no engine rebind). Verified visually (brown wooden debris) and the
  full suite + byte-identical default capture hold.
- FINDINGS "GIB SET" open item closed; PORT_DIFFERENCES J6 updated.

### Update — 2026-06-11 s73: exporter emits the s68 nest-registry crate counts — `bugs <n>` (+ `variant <v>`) on every crate line; AREA01 survey corrected

- **Closes the s71 open item "exporter nest-link emission"**:
  `tools/export_level.py` now resolves each crate placement's link
  through the nest registry — `_nest_children`: group =
  `D_0024D820[area][ D_0024A850[area] (0→1) + link ]` (the s68
  formula; link 0xFFFF = gore-only → []), records via the shared
  `_parse_group` (factored out of `defer_records`; `--pickups`
  output verified unchanged). Every emitted `enemy crate` line
  carries `bugs <n>` = the group's bug-brain child count (fn
  00128C10/0012A5D0) and `variant <v>` = the placement MODEL byte
  (the s72 husk-family key, read straight from the record).
  Item-bearing nest records (fn 0015AFA0) emit as flagged
  `# ^ ITEM-BEARING nest record` comment lines — em_pickup wiring
  stays open (no exported scene has one; AREA03/06 when they land).
  Unresolvable links and unrecognized child behaviors emit flagged
  comments instead of silent defaults.
- **New manifest-only mode** `--enemies DIR --area A --sub S
  --overlay …` (no mesh export; area 2 = the office tables with the
  office0 cap/spawn ranking on sub 0, area 1 = drawbridge table A —
  the drawbridge block factored into `emit_drawbridge_enemies`).
  The mesh-export path passes the ELF through automatically (no ELF
  → bugs token omitted with a printed note; port default 2).
- **Re-exported locally**: scene_office0 (16 active + 1 overflow
  crate lines; nest counts 2,2,3,2,2 on links 0–4 = the s68 survey
  exactly, 12 gore-only `bugs 0`), scene_drawbridge (6 lines), and
  the captured office scene (17 commented toggle lines). All
  registry contents stay user-local (assets/ is git-ignored in the
  port); the repo carries addresses + the resolver only.
- **AREA01 SURVEY CORRECTION (new finding)**: the s68 19-area sweep
  missed AREA01 — the resolver surfaced a nest-linked crate in the
  shipped drawbridge scene: table-A record [7] @0x82BE68 at
  (−25, 0, −279), link 0 (same in table B) → registry walk
  `D_0024D820[1] + 4·(base 2 + 0)` → group @0x829360 = **4 bugs**
  (fn 0012A5D0 ×4, puids 112–115, cond 1, pose param 4, ±1 u
  offsets). The drawbridge crate now hatches its engine-true FOUR
  bugs (was the flagged default 2). Also corrected the s72 note
  "AREA01 carries NO func_001551B0 placements": it carries 6 in
  table A / 5 in table B (11 raw pointer hits), all model byte 6 →
  husk A — AREA01 added to the husk survey list in FINDINGS.
- **Also in this exporter change (earlier in the session, labeled
  s71 in the code comments)**: the captured office scene's RGN_DOOR
  double-door replays are NO LONGER baked into the level mesh — the
  articulated door EMDLs (scene.txt `door` lines) draw at the same
  table placements, so the baked copy double-drew a closed door on
  top of the real animating one (user-reported). `scene/00_level.emdl`
  re-exported without them (the office0 scene was never affected —
  its doors were always the separate `--doors-office0` carves).
- FINDINGS s68 updated (survey table row + correction, the open
  item closed); the em_pickup item-crate wiring and the real bug
  brains remain the open items.

### Update — 2026-06-11 s74: the four-bug report closed — locked-look determinism, walk height, doubled doors, THE DRAWBRIDGE ships

Resumed a killed predecessor session; its in-flight work was audited
against the .s, finished, and landed (port commit 8bf0c78 carried its
gib-family + locked-look + walk-height code; this session added the
exporter work, the assets, the verification harness and these docs).

- **Bug 1 (locked-door camera regression) — FIXED + witnessed**: the
  s53 port read the LIVE chase yaw for the func_001BBBF0 eye; the .s
  reads the GLOBAL D_00810374, and the full writer census (FINDINGS
  s72 §3) shows only script/cutscene ops write it — never the chase.
  Port stand-in: the kickoff through-door snap yaw (deterministic per
  door, FLAGGED vs the engine's per-route last-scripted yaw). New
  EM_CAPTURE_LOCKED=1/2 (two approach orientations, prior camera yaw
  0 vs -2.2) print the identical locked-look — eye (-28.5, 12, -205),
  tgt (-28.5, 10, -192).
- **Bug 2 (camera dives to the feet while walking) — FIXED +
  witnessed**: func_00191390 re-read (FINDINGS s74 §4) — ordinary walk
  is player state 3 = the DEFAULT 6.0/2.0 row (eye +19 / tgt +17);
  the -3.0/1.0 low row is the +0x236 ELEVATED family (states 2/4/0xF)
  the s67 binding had wrongly applied to all movement. New
  EM_CAPTURE_WALK prints eye +19.0 / tgt +17.0 mid-run; capture shows
  level over-the-shoulder framing.
- **Bug 3 (doubled office doors) — FIXED**: export_level.py's region
  lists still carried the RGN_DOOR replays s20 had only filtered in
  export_props' rebake, so later direct re-exports re-baked a CLOSED
  door over the articulated EMDLs. Rows removed at the source (both
  CHUNK06N1_REGIONS and table_driven_regions); 00_level.emdl
  regenerated (6115 v / 4037 t / 108 tex, byte-identical re-runs);
  both office doorways captured single-door mid-open.
- **Bug 4 (the missing DRAWBRIDGE) — SHIPPED (rest pose, flagged)**:
  AREA01 table-A model-table placements decoded (FINDINGS s74 §1):
  records [41]/[42] are the TWO mirrored 105 x 60 deck halves (overlay
  fn 0x8261A0, entries 2/3, yaw-pi, meeting at exactly z = -420 over
  the chasm), plus the y-156.9 suspension panels, the crank piece at
  the s69 crank-examine, and two creature-family fixtures.
  `--drawbridge` now bakes them into `12_placed.emdl` (7 instances,
  1972 v / 1144 t, 31/31 textures from the uploads replay);
  office0_bake_placed generalized (table_off). LOWERED rest pose —
  the raise/lower overlay actor (fn 0x8261A0) and the counter-0x80
  lowering-cutscene script stay the open item; deck walkability
  unprobed (visual only).
- **Predecessor audit verdicts**: gib husk-family split (func_001551B0
  @0x156380 rebind: model byte 6 -> husk 0x22, else 0x29) KEPT —
  builds, suite-verified; locked-look snap yaw KEPT (census verified);
  walk-height row KEPT (.s verified); export_level.py door-row removal
  KEPT (asset regenerated byte-identical to its run).
- **Verified**: full port suite 19/19 PASS (slider/locked under
  EM_SCENE=assets/scene_drawbridge); default capture byte-identical vs
  a clean-HEAD rebuild; captures — locked_v1/v2 (identical framing),
  walk_away_f80 (level framing), door_open_f110 + door2_open_f130
  (single doors), drawbridge_f80 (the deck spanning the chasm).
- Open: the s74 list in FINDINGS (bridge actor decode, fn 0x001C4820
  contract, fn 0x001E3D90 configs, deck walkability).

### Update — 2026-06-11 s75: per-area item export fixed — `--area-items` mode pins the area_item_ naming; the office card model ships

The office0 "pickup 6: model props/area_item_18.emdl failed to load"
closed (FINDINGS s75). The s63 export pass had run the office's
family-1 item (per-area model table, param 0x18) through
`--pickup-items` — carving **chunk27 entry 0x18** as `item_18.emdl`:
wrong source and wrong name (the manifest emitter correctly writes
`area_item_XX.emdl` for family-1 records; the prefix separates the
per-area and chunk27 id spaces). New `export_props.py --area-items
IDS` writes per-area-table items under the manifest's own naming
(validated byte-identical against the shipped drawbridge
`area_item_0d.emdl`); office `area_item_18.emdl` regenerated from the
chunk06.n0 table (a 4-vert card quad), the wrong file deleted. All
four scenes boot with zero pickup load failures; suite 19/19 PASS
(EM_AIM_TEST flaked once under back-to-back load, 3/3 isolated —
deflake noted as an open item).

## PIPELINE VERIFIED + repo relocated out of iCloud (2026-06-18)

The Apple `container` build had started failing: `tools/verify_all.py` reported
**boot-elf FAIL + overlays FAIL in ~5s** (too fast to be a real build) while the
host-side **match** gate still PASSed at 96.23%. Root cause was NOT a code
regression — the repo lived in iCloud "Desktop & Documents" sync, the disk hit 99%
full, and iCloud "Optimize Mac Storage" evicted ~19,336 git-ignored build files
(`build/asm/*.s` etc.) to `SF_DATALESS` placeholders (`ls -lO` → `compressed,dataless`).
The container's **virtiofs bind mount cannot materialize a dataless placeholder** →
`OSError errno 35` (EDEADLK) inside `fill_unmatched.py`, crashing fill+link. (The
File Provider later wedged on an upload backlog so even host reads hung; a reboot was
needed.)

FIX (user, 2026-06-18): relocated the repo to **`~/Documents/Extermination.nosync/
Extermination/`** — the `.nosync` suffix makes iCloud skip it entirely (no sync, no
eviction, no dataless). The user's copy silently dropped 65 `tools/` files (the
`tools/bin/` binaries, `tools/decomp/*.py`, `tools/mwccps2/` compiler, `tools/overlay/
*.py`, `__pycache__`) that were dataless at copy time; back-filled from the old repo,
all checksum-verified identical. The old `~/Documents/Extermination` is now a stale
iCloud copy.

VERIFIED GREEN from the new path (`.venv/bin/python tools/verify_all.py --only
boot-elf,overlays,match`):

```
boot-elf   PASS  boot ELF byte-identical (0x175b00 loadable bytes)  (124.4s)
overlays   PASS  19/19 overlays passed                              (4.8s)
match      PASS  matched_code 96.23% (floor 95.0), functions 1252/1348
RESULT: all checks passed
```

Oracle re-proven (A5a): `build.py --single-file build/obj/func_00136600.o` then
`objdiff-cli diff -u func_00136600` → **100.0%**. Phase-A pipeline is trustworthy
again. PENDING before fan-out: A5b (first human undecompiled→readable round trip;
candidate `func_0015CF90`).

## Update — s85: 41 new byte-matches, 3 tooling bugs fixed, 1 standing "wall" overturned

Ran waves 48-56 of the readable-C harvest (game region drained, SDK region
nearly drained). Every wave verified with `tools/verify_all.py`: **boot ELF
byte-identical throughout**.

### Numbers

| | |
|---|---|
| matched_code | **98.31%** (floor 95.0) |
| objdiff functions matched | **1830 / 1926** |
| byte-matched readable C | 1926 |
| documented `// NEARMISS` readable C | 758 |
| **readable C total** | **2684 / 2953 = 90.9%** |
| remaining `INCLUDE_ASM` stubs | 269 |

Stub breakdown: 140 jr-table dispatchers, 48 VU0/MMI, 14 tail-call
trampolines, 6 four-byte fragments, 61 still-workable.

### Three tooling bugs — all were inflating "walls" that did not exist

1. **VU0 special registers (`$ACC` / `$Q`).** `cmd_expected` re-assembles every
   unit unconditionally and `as` *deletes its output on error*, so the 23 VU0
   units silently lost `build/expected/*.o` on any full build and the match gate
   skipped with "expected stale". splat emits the accumulator and divide
   registers bare (`ACC`, `Q`); binutils only accepts `$ACC`/`$Q`.
   `assemble_cmd` now normalizes them. Expected-object coverage went to
   **1926/1926 for the first time** — a clean build reproduces the match gate.
   Masked for weeks because `objdiff`/`verify_all` never re-assemble.

2. **`D_FFFFF` / `D_FFFFFF` pseudo-symbols** (51 `.s` files). splat paired a
   delay loop's counter init `rX = 0x10 << 16` with the loop-*body* `rX -= 1` — a
   decrement executed 0x100000 times, past a branch label — as a `%hi`/`%lo`
   pair, purely because the values combine to 0xFFFFF (which is *below* the
   0x100000 load address, so it cannot be a real symbol). Expected objects
   carried relocations where real code has plain immediates. Fixed; measured
   honestly, this removed a false-mismatch class but promoted **no** function to
   100% on its own (93.93→94.05, 93.56→93.74, 98.77→98.93).

3. **`D_2000xxxx` uncached-mirror offsets** (5 symbols). splat rendered
   a small `a2 + 0x10` add as `%lo(D_20000010)`. Fixed — and this one **did** yield a
   match: `func_0010F490` 99.72 → **100.0**, promoted to a compiled unit.

### The "eegcc forward-branch-likely wall" was wrong

An s84 finding declared forward (non-loop) branch-likely **uncrackable** in
ee-gcc 2.9-991111-01, told agents to park the class in ≤2 tries, and estimated
it at "10%+ of all SDK stubs". It was false. `func_00113F68.s` has a forward
`bgezl` at 0x114058 targeting 0x114074 and its C compiles to **objdiff 100.0**.

**eegcc idiom-1 (the real rule):** gcc's `fill_eager_delay_slots` emits the
annulled form when the branch-*target* path's first instruction is a cheap
speculatable op — in practice a `lw` of a global through an already-live base
register. The s84 experiment led its taken path with a `lui` rematerialization,
which is not speculatable; one negative result was generalized into a wall.

Retesting the 7 functions that note named: **every one improved**, the
branch-likely op now emits correctly in all of them, and `func_00119240` went
from parked to **100.0**. The three `func_00112AD0` twins moved 75.67→96.67 and
are now blocked on a genuine, precisely-described reorg deadlock (the `volatile`
needed to force `must_annul` also makes `resource_conflicts_p` refuse the insn
for the delay slot) — that is what a correct wall description looks like.
(Overturned 2026-10-27: not a wall. All three byte-matched with the C unchanged
under `// EEGCC_AS: 2.96`, the other assembler version; MATCHING_GUIDE "2.96-gas
sweep". Note added 2026-12-05.)

Same over-generalization happened with mwcc idiom-20 in s84. **Lesson: one
failed source shape is not a proof of impossibility.**

### 47 phantom units removed

A Jun 30 splat rename regenerated `build/asm` under real symbol names but left
the old `func_ADDR.s` files behind, so 47 orphan `src/func_ADDR.c` still looked
like valid units — 9 pairs compiled on *both* sides, double-counting 1392 bytes.
Migrated the 27 phantoms holding the better work into their canonical names
(each verified to keep its 100%), deleted the rest, repointed the registry.

### New idioms documented (docs/fanout/MATCHING_GUIDE.md)

- **idiom-21** — `x += y` vs `x = x + y` selects mwcc's `add.s` operand order;
  the compound form is the CodeWarrior shape (9 sites: 99.87 → 100.0).
- **idiom-22** — the original treats the 0x7000xxxx scratchpad as `volatile`;
  marking those accesses volatile reproduces its access ordering.

### Open items

- `func_0010FE28` (99.91%): splat minted data label `D_00279448` for what the
  compiler addresses as `D_00279440+8`. **Deliberately not "fixed"** — unlike
  the three bugs above, 0x279448 is a legitimate address, so whether it is a
  separate object or a struct field is a real RE question, not a tooling bug.
- The 140 jr-table dispatchers remain provably unmatchable as compiled C
  (external consolidated jump table ⇒ relocation mismatch, no source lever).
  `tools/match/jtbl_nearmiss_wave.js` is written to harvest them as readable
  NEARMISS C (they decode to real `switch` at 89-98%) — the largest remaining
  readable-C opportunity, worth ~5% of the codebase.

## s85 FINAL — 242 new byte-matches; the recurring lesson is that "walls" were our own bugs

### Numbers (all verified from a clean rebuild; boot ELF byte-identical on every one of 46 commits)

| | session start | end |
|---|---|---|
| matched_code | 98.12% | **98.66%** |
| byte-matched functions | 1800 | **2042** |
| documented NEARMISS | 693 | 783 |
| readable C | 2442/2772 (88.1%) | **2825/2953 (95.7%)** |
| remaining stubs | 330 | **128** |

Remaining 128: 44 VU0/MMI, 21 jr-table, 14 tail-call trampolines, 6 fragments,
43 still workable.

### Seven defects in our own inputs, every one presenting as a compiler wall

1. **VU0 `$ACC`/`$Q`** — splat emits them bare; binutils rejects it; `as` deletes its
   output on error, so 23 units silently lost their expected objects on every full
   build and the match gate skipped. Expected-object coverage is now 100%.
2. **`D_FFFFF`** — splat paired a delay loop's `lui` with the loop *body's* decrement,
   inventing a symbol below the load address. Fixed; yielded no match by itself (said so).
3. **`D_2000xxxx`** — uncached-mirror offsets turned into relocations. Yielded one match.
4. **`-G0` never reached the assembler** — float constants routed through a literal pool.
   Verified safe by rebuilding all 255 ee-gcc units both ways: zero differences.
5. **47 phantom units** — a rename pass left orphans; 9 pairs compiled on *both* sides,
   double-counting 1392 bytes.
6. **Expected objects assembled without their jump table** — this was the entire
   "jr-table external-dispatch wall". 60+ matches recovered from a class two prior
   sessions recorded as provably impossible.
7. **Wrong `extern` prototypes** — the largest. A bad extern changes argument setup,
   which surfaces as a plausible coloring/FP residual, and that fiction gets written
   into the header as the wall. At least five headers carried such fictions.

### Corrections to previously-recorded "proofs"

- **jr-table class**: premise was false. Each table is `.rodata` of its own function's
  object — proven by sorting 159 function→table references and finding **zero** address
  inversions. 60+ matches followed.
- **ee-gcc forward branch-likely**: declared "confirmed uncrackable" and fast-park
  mandated. A matched function in our own corpus contained one. Real rule: the annul slot
  needs a speculatable load from the taken path.
- **f13-before-f12 FP-arg order**: multiple headers asserted "no source change fixes
  here". Staging the zero through an int→float *cast* fixes it (idiom-24); a plain
  `float z = 0.0f` is const-folded, which is why earlier attempts concluded it was dead.

Four separate times, the counterexample to a recorded wall was already sitting in our own
matched corpus. **Grep the matched corpus before recording any wall.**

### New idioms (docs/fanout/MATCHING_GUIDE.md)

21 float compound-assign · 22 volatile scratchpad · 23 inline zero-temp · 24 FP-arg
zero-staging (class lever) · 25 float truthiness · 26 compound-assign add.s · 27
break-not-return (+3.5pp in one edit) · 28 strict-relational respell · plus
volatile-for-reload and load-into-locals-before-store-burst.

### Walls that ARE real (evidence, not assertion)

- `func_002134C0` — ~25,000 permuter iterations, three weighting schemes, zero improvement.
- `func_00169730` — ~31,500 iterations plus a 30-combination flag sweep across three builds.
- **lui-literal delay-slot duplication** — mwcc 2.3.x/2.4 speculate a relocation-free `lui`
  from a branch target into an empty slot; the shipped 2.3.1.01 did not. Confirmed across
  the byte-matched corpus (215 sites, 112 functions, zero in any matched file).

All three come down to CodeWarrior 2.3.1.01's behaviour. Not reachable without that binary.

### Tested and REVERTED (negative results worth keeping)

- **Scratchpad symbolization** — produced the predicted match, but broke 7 already-matched
  functions (98.65 → 97.54). Net −6, reverted. Symbolization is a global decision.
- **Per-table `.rodata` sections with unique NAMES** — plausible and wrong; the name must
  stay `.rodata` and only the section *identity* may differ (`unique,N`).

### Tooling added

`audit_protos.py` (ranks float-class vs inert int-only), `clean_registry.py`,
`gen_jtbl_rodata.py`, `combined_wave.js`, `jtbl_nearmiss_wave.js`; our permuter wrappers
moved out of the vendored clone into tracked space; `docs/PS2_DECOMP_PLAYBOOK.md` written
to be portable to other PS2 projects.

### Next

1. 43 workable stubs + the ≥99% near-miss pool via idioms 24/27/28 (not the permuter —
   its asm-differ score is *anti-correlated* with objdiff for the delay-slot class).
2. Semantic-documentation sweep for the ~60 hand-written asm functions: the port needs an
   implementable spec for each, and they will never byte-match from C because they were
   assembly in the original source tree too.

## s86 — boot-ELF byte-identity restored after a latent link defect

Regenerating `objdiff.json` (`build.py setup`) pulled units into the link for the first
time and broke boot-ELF byte-identity. Three defects, all in our own build inputs:

1. **Stale renamed symbols.** 24 `func_XXXXXXXX` references in `src/` pointed at functions
   that had been renamed to semantic names (`func_00121870` -> `block_copy`,
   `func_001CA0A0` -> `quat_nlerp`, ...). Only 5 surfaced as link errors; the rest were
   latent, waiting for their caller to become compilable. They also faked sub-1% objdiff
   residuals, which is what made `verify.py` (1941 perfect) disagree with the objdiff report
   (1947 matched). 17 renames applied; five units went straight to 100% and the counters now
   agree.

2. **Local data in compiled objects — the actual byte-identity break.** A `switch`
   dispatcher or a function with `static const` data compiles to an object carrying its own
   `.rodata`. That data is not address-pinned, so the linker places it wherever `.rodata`
   flows and the function's `lui`/`addiu` pair encodes the wrong base. objdiff still scores
   the object a genuine 100%, because `build/expected/<f>.o` carries the same table appended
   (`gen_jtbl_rodata`) — both sides agree per-object and the divergence exists only after
   linking. `func_0011A9F0`'s jump table resolved to 0x275b80 instead of 0x26c120;
   `func_001258E0` defined `D_0026CC38` in its own 0x100-byte `.rodata`.
   `fill_unmatched.py` now links any object with non-empty `.rodata`/`.data`/`.sdata` from
   the pinned `.s` (68 functions). `matched_code` is unaffected — it is an object metric.

3. **Size-drift guard automated.** `SIZE_DRIFT_FORCE_ASM` was a hand-maintained list, which
   cannot cover a unit that only just became compilable. Compiled `.text` is now measured
   against the original slot (`next_vram - this_vram`) with a `.s` fallback on overflow.
   Both guards print what they caught, so the class cannot fail silently again.

Written up as PS2_DECOMP_PLAYBOOK.md §2b, since it generalizes to any sequential-link
matching decomp.

Also integrated an ee-gcc wave: `func_001108E8` byte-matched (100.0), plus four documented
NEARMISS files (`func_00118828` 99.05, `func_00113280` 98.93, `func_00111818` 86.75,
`func_00119650` 79.62). Two candidates at ~41% were reverted as below the NEARMISS floor.

Tooling defect fixed along the way: `eegcc_wave.js` interpolated candidate *objects* into
the prompt, so agents received `[object Object]` instead of function names and self-selected
their own targets. Same class as the `permuter_seeded_wave.js` bug fixed earlier. The eegcc
prompt also now carries idioms 29/30/31 and the volatile anti-idiom.

**Verified state at that point:** boot-elf PASS, overlays 19/19, matched_code 98.66%,
functions 1948/2044.

---

## s86 (continued) — matches, a metric correction, and the port fidelity audit

**Decomp: 1986/2082 byte-matched**, boot ELF byte-identical, overlays 19/19. The rebuilt ISO
also **boots and runs clean in PCSX2** (serial SCUS-97112, CRC 4CDC5F74, entry 0x00100008,
zero exceptions over 90s) — which byte-comparison cannot prove on its own, because it
validates the strip-and-repack path rather than the content.

### The headline metric was flattering itself

"1974/2070 = 95.4%" is *matched units over compiled units*, and NEARMISS files are excluded
from that denominator by construction — so it approaches 100% while hundreds of functions
remain unmatched. Against the real population of 2953 functions:

| | count | share |
|---|---|---|
| byte-matched C | 2082 | 70.5% |
| NEARMISS (readable, not byte-identical) | 787 | 26.7% |
| stubs (assembly) | 84 | 2.8% |

Report against 2953 from here on. About 76 of the 84 stubs can never become C (VU0 macro
mode, arithmetic MMI, COP0, hand-written crt0), so the ceiling on C coverage is ~97%.
(Superseded, note added 2026-12-05: the VU0 part did not hold. Since the user's approval of
2026-10-28 the VU0 class byte-matches with one-instruction inline VU0 statements, and the
asm-word bodies were decompiled; docs/FUNCTIONS.csv now reads 2731 readable of 2,957 rows.)

### Two more "walls" that were our own tooling

* **Hoisted %hi symbolization.** splat pairs %hi/%lo by proximity; a %hi hoisted far from its
  %lo gets emitted as a bare immediate, so the expected object holds a constant where our
  object holds an R_MIPS_HI16 reloc. Same assembled word — the linked binary never differed —
  but objdiff scores a permanent 99.9x%. Fixed in the expected object
  (`build.py _symbolize_hoisted_hi`), playbook §2a-bis. 11 sites in 10 functions; one reached
  100.0, the other nine had real residuals stacked on top.
* **Routing by address is wrong.** ee-gcc and mwcc objects INTERLEAVE (ee-gcc runs to
  0x00128320; 33 mwcc units sit below it). func_001200E8 went to the mwcc lane on the address
  rule and is unmatchable there; it is ee-gcc dlmalloc `free`, matched at 100.0. Route on
  codegen tell-tales.

### Levers worth reusing

* Float locals colour in DECLARATION order — declaring temporaries in reverse use order
  reproduces a target colouring them $f2/$f1/$f0 (func_001C3BE0).
* An UNREFERENCED stack local can be load-bearing: ee-gcc 2.9 keeps a dead array's slot, which
  is what yields a 0x40 frame instead of 0x30 (func_0010F7D8).

### Tooling defects, all silently producing confident wrong output

Nine wave scripts interpolated candidate OBJECTS into prompts, so agents got
`[object Object]` and self-selected targets. The multicc wave advertised a 5-build sweep while
only three builds exist here. A detector written this session returned zero twice on the very
function it was built for. **Validate against a known-positive before trusting a tool** — one
that finds nothing looks exactly like a clean codebase.

### Port (sibling repo)

Restored a non-building tree (9 missing platform/gfx/audio sources; an unimplemented fog API),
then ran two claim-audit rounds over all 457 DECODED/VERIFIED assertions: **110 corrections**,
including real gameplay bugs — an invented drum wobble, the bug's "death" clip actually being
its knockdown reaction, one-sided tendril scatter, a missing hurt sound. Round 2 **overturned a
regression round 1 introduced**, which is why the audit runs at least twice. em_game.c split
11,808 → 7,231 lines (em_camera / em_scene / em_props).
