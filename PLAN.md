# OpenSpine development plan

Original Wang project. Later compatibility work is guided by the source
editor's workflow and JSON envelope. This is an independently implemented
native SPX schema, with original synthetic tests; no proprietary implementation
or art was copied.

## Windows production packaging increment (2026-12-30)

- Native AOT editor and Core CLI now build on Windows x64 with Wang 1.0.10 and
  explicit `CWANG=0`: editor 2,680,320 bytes, CLI 1,843,712 bytes. VerifiedImage
  and Main binary export replace unsupported `Sys.FsWriteByteBufNewAtomic` with
  pre-existence checks plus `Sys.FsWriteByteBufAtomic`.
- Added pure-Wang tools `tools/PackageWindows.wang` (recipe + setup pack +
  inspect/SHA check) and `tools/VerifyWindowsSetup.wang` (real silent install,
  CLI validation, shortcut/HKCU checks, silent uninstall cleanup). See
  `docs/WindowsDistribution.md`.
- Repacked `dist/OpenSpine-0.1.0-setup.exe` (1,917,627 bytes, 7 files, payload
  1,651,843 bytes) with `wang-pc-installer/setup`; setup SHA-256
  `fb5d1d22742f836692e6bd2a4e081bfee5c85145e5c79599de032d31cb568e24`,
  payload SHA-256
  `250a06979ce36267861eb6cb2e4d3115a888cf258888a7e212d0bdb52d05362e`.
  Real install/uninstall smoke passed all 26 checks; rebuilt native editor
  (2,631,168 bytes, 45 modules) and CLI (1,928,192 bytes, 29 modules).
- Added pure-Wang `src/Psd.wang` (bounded 8BPS v1 parse + layer/group/Unicode/
  lyid/opacity model build), `src/Audio.wang` (16-bit PCM WAV parse/encode,
  scheduled stereo mix with gain and clamp), and `src/BatchExport.wang`
  (inclusive clip frame baking and whole-project batch bake). CLI commands
  `inspect-psd`, `import-psd`, `inspect-wav`, `mix-wav`, `bake-clip`,
  `bake-all` are wired into `src/Main.wang`.
- Tests: `Psd.test.wang` 3/3, `Audio.test.wang` 3/3, `BatchExport.test.wang`
  3/3, all VM; full `wang test tests --strict -j 1` passes 197/199, with the
  two GUI-lock-cache-dependent suites (`HierarchySession`, `SceneTextures`)
  requiring the staged `build/deps` lock checkout. See
  `docs/FeatureParity.md` for the F01–F16 implementation/test matrix.

## Current frozen macOS comprehensive receipt (SPX/28, source b5519f6)

One frozen end-of-wave `tools/VerifyOpenSpine.py` run exited 0:
**99/99 gates**, 436.85 aggregate gate seconds, zero failure/timeouts.
Exact source `b5519f650caf6fb465b455604754c143f6bf9124`, Wang 1.0.10
compiler SHA-256 `be29526469f4c97b73ea3e7dbdd71bb639321d04e621fac9aeaaed30ddd0a042`,
GUI/tool commit `bfa53d5a4f32a102d3aa1e491e6d6aba77d59864`, style
`f7a6d75fa872e8f268e1c39e72179a38bba38964`, tool SHA
`28ca4981bc116bdea9226c20b351bf820aeb9fe68599f5b1b6fc1fa202002430`,
root/Dev lock SHA-256
`b019d8e978c74aefd4b884ab638e5beffce718ea2a7de993f2465fcf9866a07b`,
`db2ea32a4bd33ae8cd1e8807d60edd11cda2bba4138bdbcc9167c7bce1f96cf5`.
Strict CLI/editor/ordinary typed Dev passed. All strict VM **176/176**
(129.56s), all strict native **176/176** across 53 files (216.57s),
zero skipped/unsupported. Every headless CLI gate and independent
runtime exporter/consumer passed. One native dispatcher build (8.47s)
covered all **49** canonical registered UI probes, including exact
bone GUID migration, target IK, SPX/28 sampled tint, direct graph
handles, single/multi track retiming and compatible clipboard. Actual
M4 CGL texture, draw, weight, clip, affine, graph and native Undo pixels
passed. Actual paired installed app-mode Release/Dev and external
supervisor (26.42s): Release inspector false, Dev true, supervisor
generation rejection, dual authenticated independent sessions,
verified 1280×800 capture, reviewed live Agent batch transaction,
Undo/Redo/second unchanged, actual offscreen asset GUID/IK target and
bone GUID workflows. Exact Release executable SHA
`a74e44b9bdf2a9d785cfd0e252dca63a1addf55e6aca4dbc18b2868f0530e80a`,
Dev `87c397dae22ba1cc0b187c9994ae34d96427fdb9893acb73c92fcb7fe2ace74c`,
shared source `5f9ba2aadd0ff192de902efef0030ded7b6ba911924b3659bb19b13ccdc50632`,
supervisor capture `033991fbadb5ece2c0cb22d16b7a109dfaf9b0e19d3ade0ca7cda93ec948f23f`.
No source changes during the freeze; owned scratch and processes cleaned.
This is one actual frozen Mac capability acceptance, not a physical input,
current Windows/Linux app parity, original full parity or production signoff.
Do not repeat full tests until another coherent feature cohort is ready.

## Frozen macOS comprehensive receipt (SPX/25, source 69907e3)

One bounded frozen-source `tools/VerifyOpenSpine.py` run exited 0:
**87/87 gates**, 364.22 aggregate gate seconds, zero timeout or failure.
Exact source `69907e3780876fce93d25e56ab6ddaf0dc420510`, Wang 1.0.10
compiler SHA-256 `be29526469f4c97b73ea3e7dbdd71bb639321d04e621fac9aeaaed30ddd0a042`,
GUI/tool commit `bfa53d5a4f32a102d3aa1e491e6d6aba77d59864`, style
`f7a6d75fa872e8f268e1c39e72179a38bba38964`, tool SHA
`28ca4981bc116bdea9226c20b351bf820aeb9fe68599f5b1b6fc1fa202002430`,
root and Dev lock SHA-256
`b019d8e978c74aefd4b884ab638e5beffce718ea2a7de993f2465fcf9866a07b`,
`db2ea32a4bd33ae8cd1e8807d60edd11cda2bba4138bdbcc9167c7bce1f96cf5`.
Strict CLI/editor/ordinary typed Dev passed. VM **154/154** (88.71s),
native **154/154** across 47 files (191.93s, zero unsupported). All
native CLI gates and the independent runtime exporter/consumer passed;
one native dispatcher build (7.98s) covers all **42** canonical probe
entries. Actual M4 native registered model/key/brush/atlas/IK UI and
pixel gates passed. Same-run paired app-mode Release/Dev and external
supervisor (23.97s): Release inspector false, Dev true, generation
rejection, independent authenticated sessions/capture and close,
reviewed live Agent batch plan/apply/Undo/Redo and second independent
instance unchanged. Actual native capture SHA
`c019c24e82d2469644ebfd67e2dd33d204c80c25731f9e0505aebe673a3185c9`;
Release executable SHA
`3e80e264daf96693d28157984326b338630820e02662724b431481a8206a3889`,
Dev SHA
`6323bebf51c393fe34e64a8f9dc8e738561de25d738b91a7734fc1ef3297cf1f`,
shared source SHA
`90615eb0fed079b46651e75c8484f9ae63cb8d3778b6841f1e9922fe37a51323`.
The gate count differs from earlier receipts because the 42 native UI
entries now share one native compile rather than each counting a build.
This is actual Mac frozen capability acceptance, not production or
original/physical/Windows/Linux full parity. Do not repeat the full
suite until a new coherent feature cohort is ready. Own scratch and
processes cleaned; keep reusable compiler/package caches separate.

## Frozen macOS comprehensive receipt (SPX/22, baseline a7e0dc84)

One bounded frozen-source `tools/VerifyOpenSpine.py` run exited 0:
**114/114 gates** (1,084.75 aggregate gate seconds; no timeout or failure).
Exact source `a7e0dc84d3b48cb84a5ca406504e63f23bc1de00`,
merged Wang 1.0.10 compiler SHA-256
`35f2e625b11b2976bb646ea1b2ea1d656bec898b7ce970b9dbd0c335d49573df`,
GUI `bfa53d5a4f32a102d3aa1e491e6d6aba77d59864`, style
`f7a6d75fa872e8f268e1c39e72179a38bba38964`, supervisor SHA-256
`28ca4981bc116bdea9226c20b351bf820aeb9fe68599f5b1b6fc1fa202002430`.
Root and Dev lock SHA-256 respectively
`b019d8e978c74aefd4b884ab638e5beffce718ea2a7de993f2465fcf9866a07b`,
`db2ea32a4bd33ae8cd1e8807d60edd11cda2bba4138bdbcc9167c7bce1f96cf5`.
Strict CLI, editor and ordinary typed Dev passed; VM 136/136 (177.22s)
and native 136/136 across 40 files (388.10s, zero unsupported);
all 30 native CLI verifiers, 37 native UI probe build invocations
(421.08s aggregate compile), registered target/frame and pixel assertions
including clipped UV geometry, weighted alpha, atlas, scene textures,
key/curve/deform/skin edits and Undo. Actual app-mode paired Release/Dev
and external supervisor/dual sessions passed (30.65s): Release inspector
false, Dev true, six negative args, stale-generation rejection, second
session unchanged and owned processes closed. Verified native 1280×800
capture SHA-256 `40e9bf18b66564ecd3cc39c1a8ece5e4476afb03ece51a3a521df4207740e67a`;
exact Release `8a2bd744d083b4d8f2ca359c498add08645c1973367105b23022003766b58203`,
Dev `85fb5756f6e5d67d6ab27c96a531f891d526a5a46aa3a3ae9eb86dd24156f72c`.
This is a historical macOS frozen capability wave, not original visual/format
parity, physical input sign-off, latest Windows/Linux application acceptance,
large-project SLA or production completion. Remaining unchecked feature rows
are still open. Do not repeat this full suite during incremental development.

### Earlier runner compile consolidation evidence

`VerifyOpenSpine.py` now validates and generates one native dispatch entry from
the 37 canonical Wang probe wrappers, preserving the exact argument-count
assertion, forwarded argument indexes and numeric constants. Every scheduled
probe still has a fresh bounded process and its original unique output/scratch
paths; unknown/missing selectors, wrong arity and unsupported wrapper shapes
fail closed. All existing verifier assertions remain unchanged. On the same
1.0.10 frozen compiler, the one dispatch build was 8.31s versus 421.08s
aggregate for the 37 individual builds in the preceding full run: 37→1
native compile invocations (observed compile-only reduction about 98%).
At this earlier commit the full runner was **not** repeated. Focused actual M4 CGL tree
selection/filter, clipping (same precise 232 changed-pixel/Undo result),
solo PNG (29,319 changed mask positions), and larger atlas with literal
2048 bound (actual region 12,684/12,516 and mesh 12,539/12,482 pixels)
passed via the dispatch; invalid selectors and four malformed wrapper
forms rejected. No claim about a full-suite wall-time improvement.

## Frozen macOS comprehensive receipt (baseline 68efc0b)

One bounded, frozen-source `tools/VerifyOpenSpine.py` run exited 0 (45/45
gates; 232.36 aggregate gate seconds). Compiler SHA-256
`db1bd29530a6fbe14a5b24826282a0119bd54092045b8b7b81cfcafdb16e5210`;
GUI `3d10db2464d73973c4363d5021a43ab2bed146d3`, style
`fd6a530ae1207e884ba22adeaead95f505190073`, supervisor SHA-256
`8202aa20ee337510b1d9d4405decc585eff88a141c4e61cab0f46ff354e2c43d`.
Both strict source checks passed; VM 84/84 and native 84/84 (19 test files,
zero unsupported), seven native CLI adapter/IK/profile verifiers, installed Dev
supervisor and dual external copies, all 15 CGL native editor probes plus glass
pixel comparison. Actual glass: 7 sampled panes/1 snapshot/22 masked captions;
6,873 underlying pixels unchanged. Rigid PNG changed 29,319 mask positions,
weighted PNG 67,649; source and asset unchanged. No timeouts or failed gates.
This is a frozen scoped baseline, not original editor parity, macOS physical
input sign-off, Windows/Linux application proof, or production completion.
The remaining unchecked feature gates below remain open.

## Stage 1: core model and CLI
- [x] Versioned deterministic, bounded SPX/1 codec with strict validation.
- [x] Parent-first skeletal hierarchy, bind pose and world transform evaluation.
- [x] Time-constrained clips, absolute local transform keys and linear interpolation.
- [x] Atomic validated save and bounded load.
- [x] Native CLI create/validate/evaluate/roundtrip and original sample.
- [x] Wang 1.0.9 strict VM/native core tests (9/9 each; native no unsupported).
- [x] Native CLI sample creation, pose fixture, byte-identical roundtrip and negative exits.
- [x] Transactional CLI new/inspect/bone/clip/key editing and safe deletion, bounded core undo/redo.
- [x] Edit VM/native 6/6 each and actual native editing plus failure preserves destination bytes.

## Stage 2: editor
- [x] Shared independent Apple-inspired theme foundation (not final Liquid Glass material) with dark default and optional light session toggle, semantic palette/segmented IDs, rounded controls and checked native Modeling/Animation framebuffer. Actual M4 1280×800 registered style probe preserves model/layout.
- [x] Native wang-gui editor integrated; current compact/borrow-safe timeline/viewport/tree/material/masked-glyph plus optional Dev locked revision 3d10db2.
- [x] Strict editor/probe checks, state VM/native 3/3 each, macOS M4 OpenGL 1120×760 actual window and readback.
- [x] Setup/animation modes, selection, transform editing, playback, timeline and key insertion/update (registered controls invoked programmatically).
- [x] Explicit save/reload and change tracking (native registered-control probe).
- [x] Editor bounded snapshot undo/redo, state VM/native 5/5 and actual native registered control probe including branched edits, save, reload.
- [x] Selected-bone exact previous/next key navigation and transactional one-key deletion with undo/redo; VM/native 8/8, actual native registered-control probe.
- [x] Source-informed Modeling/Animation/Graph workspace: compact stage strip, right Tree/Inspector, dark checkerboard, clips list, bottom Dopesheet and read-only evaluated rotation graph. Strict consumer/probe checks and native 1280×800 actual captures; registered controls preserve source model.
- [x] Bounded microsecond timeline zoom/pan/Fit, 10ms optional cursor snap, exact key marker selection and transactional ±10ms time edit preserving channels/steps, collision rejection and Undo. VM/native 1/1 and actual M4 1280×800 registered-target probe.
- [x] Bounded viewport Fit, pan and cursor-anchored zoom; captured empty-space pan with focus/cancel rollback. VM/native camera state1/1 and actual M4 1280×800 registered control probe verifies +32px projected marker movement, Fit and unchanged model.
- [x] Captured timeline key drag with nonmutating candidate ghost, threshold, optional snap, focus/cancel guard and one validated release/Undo; VM/native1/1, actual native registered-marker/ghost probe.
- [x] Three bounded captured native workspace dividers, separate Modeling/Animation Tree sizes, cancel/focus guards, real registered separator hit geometry and resized M4 1280×800 screen/model isolation.
- [x] Bounded Inspector scroll with fixed header, visible thumb/track, wheel routing and hit clipping; actual M4 1280×800 registered scrollbar probe verifies lower controls accessible, upper controls clipped, selection reset/exact model.
- [x] Stable-ID hierarchical Tree with collapse/expand, ancestor-preserving UTF-8 label search, Reveal and independent tab state; max256-bone chain+leaf and edit/Undo rebuild VM/native1/1; actual M4 filtered native workspace and former edit/save/history probe passed.
- [x] Ordinary Release editor entry has no capture/agent/instance flags or one-frame capture branch; actual native negative arguments4/4 and help1/1.
- [x] Separate ordinary filesystem Dev profile/v3 typed inspector, root/Release v2 exact shared GUI/style; bounded owned source staging, actual native app-mode wrapper Release inspector false and Dev true, external CLI key edit/Undo/capture/stop and dual installed Dev session isolation/auth/stale/ambiguity.
- [x] Exact coherent GUI `82a4fc69`, style `fc03a492`, pinned supervisor SHA-256 `c725bc8b095a01c9ecddb7159b4cdf668acd23231e2b37a1f06ff81062eee9e1`. Actual M4 app-mode paired native Dev/Release and two isolated installed Dev sessions: visible semantic tree roles/labels/parent occurrences, bounded tab pagination, duplicate ordinal/stale/auth refusal, typed search digest/clear, timeline exact 500000µs, snap toggle, key edit/Undo, second instance unchanged, actual 1280×800 exact-frame BMP receipt and streamed SHA-256, close/reap. Strict Dev 31 modules/1639 functions/131 structs, ownership clean. Frozen source helper baseline `5ff93b0` + this exact Dev patch (excluding later event authoring), compiler SHA-256 `a07d69617215e8ba6902e0a78f96b1e49d2690b4ef3b164448dd558963137a06`, shared source `73370dfb1f0d8e39447ee6113b542099394cf93fb74efda43331b95022ca003c`, Dev executable `ff0a1b4e8d76361f78258cc35881aa3472b5c7e31d1fe5b2708f74f4584c4d73`, Release `905de1eb652e0ac0d5361096ac2f5c765d7d8ff24bad871be8f515900f1402e7`, capture `8bfc8c4278c4993565e1ae136796b3e33ee4717172943ca0a46b436f9f86d6cd`. Release inspector omitted and debug argv refusal 4/4, help 1/1. No OS focus/physical input or Windows app-session claim.
- [x] Earlier actual installed ordinary Release synthetic open/edit/save + exact SHA and process cleanup; final exact app-mode Launch/listener/argv/protocol negatives verified.
- [x] Explicit offscreen Dev on exact GUI `9b08d1b`, style `f4388fc`, supervisor SHA `503acba34860e9691fd4620a187bc38fca7f6fd33f8879e83bfc96c8b0f3ce32`; normal visible Windows Dev remains refused. Actual frozen DrawOrder baseline `65995e0` + this exact Dev patch (excluding later slot/import authoring) strict 32 modules/1701 functions/137 structs. M4 Metal paired app-mode Release/Dev and two real installed offscreen Dev sessions, semantic tree/query/typed search+500000µs timeline+snap, key edit/Undo, auth/duplicate/stale, B unchanged, both closed, actual 1280×800 verified BMP `78d50ae0d631e15c592bef91fa4d67229e9220ca3919615958d11ca26d861776`; Release inspector false + debug argv4/4 and help1/1. Compiler SHA `ae49dbda4c1059c1a64f41abc2c43f89a841f27a5cda39fa698b3b376abad0a9`, shared source `69493d8a6af5384d9cd3f24eb97785ebb50ab09c766e870dfca767c4610bbc77`, Dev `116bc61ac6349bf6d3b5b0da81dce7ccce61f43b965d4463daf7093b1b2e3301`, Release `797c17bb1b72dd3debf74d4086b95bf86dcd2e517eb35be684459e5b9b16d4bb`.
- [x] Actual NEKO233 Windows x64 cross-linked same frozen compiler/source app-mode DX12 offscreen Dev two private owner-DACL sessions, held token self-check and local loopback semantics, duplicate/auth/stale, search/500000µs/snap/edit/Undo/second unchanged, distinct native 1280×800 BMP exact frame receipts and SHA `d2fab80d5ad25ca8029153b45c14016e396b6796a1bda2cd9fdb2d7eac418b23` and `a4d92c884c9a3171698bff70b9dd424c9eb6e0389c719bde6db023b727779afb`, closed/reaped and own scratch removed. Release help0 + five debug/offscreen negatives exit2, Dev visible/default refused. Win Dev PE `ca602404a422e638dbfc9d960e0ef1779cde199dbc4d4e08d0139ac3d75584eb`, Release `c4a980a8f85cedbe7c6b29616a2ccd0121e22bc27ca5a85c84291c38e07e362d`. This is native actual no-window execution from cross-linked PE, not Windows host compiler/supervisor rebuild or physical input.
- [ ] Final exact app-mode physical Save replay timed out at native control access; Windows visible Dev, Windows current-compiler supervisor build/rebuild and physical/platform acceptance remain open.
- [x] Real shared GPU-sampled glass material on floating controls with CGL 7 sampled/1 snapshot, reduced 0 snapshot, real dark/light/Animation framebuffer and unchanged model/viewport samples; scoped CGL rigid and weighted PNG exact-color gates passed.
- [x] Shared transparent alpha-masked glass captions and readable floating badges, real CGL dark/light/Animation 22 masked/0 opaque, 7 sampled/1 snapshot, sampled-vs-solid pixel difference and unchanged viewport/model.
- [ ] Metal texture parity, reference pixel comparison, floating dock windows, deeper camera parity, Tree visibility and advanced hierarchy editing, curve editing and physical input acceptance.
- [x] Registered setup hierarchy controls for child creation, dependency-safe removal and parent-first parent selection preserving local transforms; VM/native 9/9 and native probe.
- [x] Setup Mesh stage direct visible vertex handles drawn topmost after bones, exact pointer-coordinate delta and frozen fit, read-only textured preview, capture release/Esc/focus-loss cancellation, stale model/deform lock, checked inverse bind retaining all weights/UV/topology, one Undo/Redo and explicit Save. Original private mesh interaction requirements consulted read-only; independent synthetic implementation, no private data. Wang1.0.10 public25a9b3cb compiler `be29526469f4c97b73ea3e7dbdd71bb639321d04e621fac9aeaaed30ddd0a042`: gesture VM/native2/2; actual M4 CGL registered handle native texture ROI 136,330 exact texture-color pixels, 13,785 changed mask positions in preview, preview→commit boundary difference0, exact Undo mask and original PNG/source unchanged. Actual registered handle plus scripted coordinate lifecycle; physical focus/pointer injection not claimed.
- [x] SPX/27 opt-in project-scoped persistent bone GUID seed/serial, deterministic snapshots and non-reused creation serial through deletion, exact GUID rename/old-name guard and full parent-first permutation (weighted influence sorting and exact deform pair remap, clip/curve/affine/slot/clipping/IK target references), runtime GUID/parentGUID manifest and BonePose, native stable hierarchy/timeline/viewport selection, typed modal and reviewed Agent GUID batch, sibling subtree and Undo/Redo. Actual frozen old CLI all26 canonical wires byte exact +52 exact cap boundary rejections, VM/native4/4, native M4 CGL zero scene viewport pixels changed across rename/reorder/Undo and exact Save; actual installed offscreen Dev semantic rename/reorder/batch verified capture/Undo/Redo/disk unchanged. Explicit migration, identical pre-migration snapshots share deterministic lineage, no random/global identity promise.
- [x] Explicit SPX/27+ rigid world-preserving setup reparent: exact enrolled GUID and expected old/new parent guard, stable parent-first permutation including later parent, inverse rigid local transform, weighted/deform and all references preserved, descendant animation retained; rejects animated moved/old/new ancestor transform keys, affine or IK anywhere, cycles and stale identity. VM/native 3/3; actual M4 CGL visible registered choice/apply/save and one Undo, exact stable GUID, CLI/batch bytes identical, runtime parent GUID and sampled region/mesh/pose delta ≤1.43e-14; 28,109 native fill mask pixels with 167 symmetric differences (connector overlays/raster edges, not pixel-identical), 274 viewport pixels changed and Undo pixel-exact. Strict packaged Dev ownership zero.
- [x] Registered rigid setup bone viewport world-translation handle `boneMove:<GUID>`: immutable model hash/selection, frozen camera and exact inverse parent translation, read-only candidate evaluates full region/weighted/deform FK, cancel/stale/focus/capture/resize refusal and one Undo; CLI world coordinates including exact hex and reviewed batch same bytes. Actual VM/native5/5 including adjacent world reparent (weighted 60% move and animated descendants), native M4 CGL registered 40×−24 pixel gesture, 28,625 geometry-mask differences and 27,238 viewport pixels changed, preview viewport=commit and Undo exactly; actual CLI=batch=Save, runtime export, strict typed Dev ownership0; adjacent reparent and GUID pixel-invariance probes pass. Explicit pointer-only Dev control, Agent uses batch, no physical pointer proof.
- [ ] Physical mouse acceptance, broader affine/animated/IK bone viewport drag and world-preserving reparent, broader hierarchy controls.

## Stage 3: complete animation authoring
- [x] Original versioned SPX/2 rigid region slots and stable per-slot IDs, bounded relative asset references, persisted evaluated corners and CLI editing.
- [x] Region VM/native 4/4 each; actual native CLI byte-identical roundtrip, traversal rejection, and SPX/1 restoration.
- [x] SPX/2 region editor selection, metadata, transactional property changes, undo/redo and animated solid-color GPU preview; state VM/native 6/6 and registered native window probe.
- [x] SPX/7 explicit unified back-to-front stable-ID attachment order, CLI permutation/reset/neighbor move; setup region/mesh Inspector Back/Front editing and Undo. VM/native 3/3, native CLI atomic validation/source unchanged, M4 CGL 24,788 overlapping fill pixels change and exact Undo. Older implicit ordering preserved.
- [x] SPX/8 bounded non-rotated PNG subrects by stable region/mesh ID; CLI image-bound checking, Inspector crop authoring, GPU rect/UV mapping, clear/remove/conversion/history and byte-identical implicit reset. VM/native3/3 each, actual M4 CGL crop 25,200 rigid and 25,021 weighted exact-color pixels, zero wrong-half colors, invalid rect/asset/project unchanged.
- [x] SPX/12 animated stable-ID complete draw-order keys (exact boundaries, setup fallback, held order, safe add/delete/convert and atlas edits); native animation Inspector Back/Front, timeline key snapshot/removal/marker, CLI and original 4.3 drawOrder slot-offset subset. VM/native targeted 4/4, actual M4 CGL 24,788 overlapping pixels switch at frame, wrap/Undo restored all; registered Save bytes equal native CLI key, source unchanged. Prior atlas/curve/event combined roundtrip.
- [x] Native SPX/13 true logical slot groups with stable setup active/hidden and exact discrete switch keys, disjoint region/mesh IDs, contiguous complete draw block movement, unsafe deletion/rebinding rejection and grouped conversion retains position/membership. VM/native3/3; actual M4 CGL GUI9b08d1b/stylef4388fc 24,768 overlap pixels region→mesh then hidden, exact wrap/Undo, actual Save byte-identical to CLI. Old native formats preserved; source alternate skin mapping separate.
- [x] Original 4.3 default-skin alternate-region/attachment timeline subset to native logical slots: deterministic hash IDs for named alternatives stable across dictionary order, same-name legacy implicit ID unchanged, hidden setup, null/missing discrete keys, f32 frame identity, logical slot draw-order offsets expanded by groups. VM/native2/2 + old importer9/9, actual M4 CGL imported alternatives 17,462 pixels switch/hide and exact Undo, real logical tree group selection; ordinary typed Dev strict32mod/1730fn/139struct. Source/companion/output unchanged on rejection; no all-skin/mesh/color compatibility claim.
- [x] SPX/17 opt-in persisted project asset GUID catalog, canonical lowercase 128-bit nonnil IDs independent of path/attachment identity/ordinal; one shared atlas GUID references distinct region and mesh IDs, lexical path/ASCII-case/file-prefix collision checks, exact revision+old path refactor guard, metadata-only plan/rename and no physical file operation. Existing legacy bytes unchanged until explicit migration; real CLI external synthetic two-pixel PNG separately moved with identical SHA-256. Asset browser adoption recorded in the next gate.
- [x] Actual Images GUID browser uses reusable Wang GUI a94f279/style d052fa8, stable semantic `asset:<guid>` independent of order, selection survives filtering/reveal/reflow and metadata rename/Undo; distinct attachment rows share moved atlas. M4 CGL actual row 1→0, red crop 69,614 and green crop 34,553 pixels. Paired same-source app-mode Release/Dev source20d100f9 compiler f9ea0fc2; Release 574156fe inspector false and 6/6 negative flags, Dev 87869f26 inspector true. Actual dual isolated native Metal offscreen Agent query/typed guarded metadata refactor (traversal refused), verified capture and exact Undo, second unchanged; default installed Dev regression separately passed. No physical file rename performed by editor; external tiny fixture move separately tested.
- [x] SPX/18 proper multi-skin identities: stable skin, logical group, placeholder and separate per-skin geometry, active override then default fallback, alternate-only name hidden in default, exact setup/held animation placeholder keys. Original bounded multi-skin region/weighted mesh source conversion, exact skin-specific deform and logical draw order, deterministic IDs independent source skin/dictionary order. Native CLI inspect/select/edit setup/key, Skins tree and timeline actual CGL: 57,265 region→mesh pixels, 52,685 fallback pixels, 17,677 exclusive hide pixels, exact Undo. Old default-only source/native files stable. Skin-required bones/constraints, linked/shared geometry and multi-track/mixing remain open; native construction landed in the next gate.
- [x] Native SPX/18 skin construction: explicit legacy migration to stable default placeholders, add/rename/clone/delete skins, add custom slot/placeholder/variant, deterministic geometry clone ID and independent geometry with atlas/meta/deform/shared asset GUID; setup and held draw blocks preserved; referenced default/last/active/deformed variant and referenced placeholder delete guards. Actual CGL registered enable/clone/independent edit then Save byte-identical to CLI, 3,891 changed GPU mask pixels, exact Undo; native empty skin default override clone/remove fallback. Added regression for insertion into implicit mixed region/mesh grouped draw order.
- [x] SPX/19 slot and attachment RGBA: setup colors, exact linear/stepped outgoing animation with separate RGB/alpha tracks, source float32 endpoints and float64 interpolation; one straight-alpha attachment×slot×texture composite. Actual M4 CGL registered Alpha key/Undo and native original subset CLI; rigid texture/solid/edited each 114,220 matching blend pixels, mesh 14,086, viewport Undo exact. Source cubic tint/dark/two-color and nonnormal blend modes remain unsupported.
- [x] Strict project-local PNG ingest: bounded canonical RGBA8 consecutive IDAT CRC/zlib/scanline decode (8 MiB encoded, 16 MiB decoded and 250M work units); exact raw SHA and held read, separate explicit binary new-only copy, no project edit or source deletion. Native Modeling Images tab typed relative path, real decoded thumbnail, exact reviewed source/GUID/revision/bone and new region ID; registered path GUID reused, dimension-sized region/one metadata Undo/Redo. CLI verify/copy/attach new-only same-folder project output; source/copy/destination bytes exact, no-overwrite/symlink parent+leaf/traversal/malformed CRC/stale digest and stale revision refused. Tiny synthetic native pre-CWANG-policy M4 CGL 32×16 thumbnail magenta/green 7225/7225 pixels, region 3996/3743, native Save=CLI, exact Undo/Redo and same GUID across two regions. Focused old compiler VM2/2, typed Dev47 modules/2519 functions/233 structs ownership0. Typed Dev capability wired/strict only (external transport and stock native gates remain separate); no OS chooser or multi-file atomic/undo-delete claim.
- [ ] Physical transactional resource moves, cross-project asset registry and source sidecars, drawOrderFolder/mixing, skin-required constraints and remaining original mesh/deform/mixed source curve/two-color/attachment type mapping; general atlas packing and broader texture formats/streaming.
- [x] Native arbitrary indexed triangle authoring: create/append/move/UV, exact 1–4 distinct bone weights totaling one million canonical units, replace/append/remove triangles, explicit unreferenced deletion and index remap, setup point-preserving rebinding. Actual CGL Inspector registered fourth-influence add, CPU setup equality/animated motion, GPU triangle mask changed 2,647 pixels and exact Undo. Exact CLI topology/refusal fixture; freeform topology mouse tools/polygon triangulation/deform/skin switching remain separate.
- [x] Original 4.3 default-skin unweighted and weighted mesh subset: exact UV/index arrays, 1–4 distinct source influence tuples with positive six-decimal weights totaling exactly 1,000,000; canonical bone ordering, source float32 local geometry; mixed region/mesh logical draw order and discrete alternatives. Actual CLI roundtrip/refusals and source/companion preservation. Native CGL imported weighted mask changed 7,732 pixels with CPU position verified, alternate rigid active mask changed 43,064. This original geometry gate excluded hull/edges/size metadata (subsequently preserved in SPX/14); linked mesh, color and multi-skin remain unsupported; bounded deform landed later in SPX/15.
- [x] SPX/14 optional original mesh hull/edge/size author metadata with exact presence mask (including null vs absent edges), raw edge order/index convention (direct or doubled), bounded validated endpoints/unique edge pairs and hull count. Explicit metadata CLI editing/clear, unsafe topology change refused until explicit clear, selected Setup overlay and Inspector. Actual CGL 618 source edge pixels disappear on registered Clear and exact Undo restores, CLI SPX/14 roundtrip and clear restores SPX/13. Rendering/triangulation semantics unchanged.
- [x] SPX/15 exact mesh deform key tracks: stable clip/mesh/time identity, bounded local scalar shape, native float64 offsets + original 4.3 unweighted absolute float32/weighted per-influence float32 offsets with canonical sparse remap, linear/stepped interpolation, before-first setup and held final. CLI set/remove/inspect, mesh Inspector local component key editing and selected timeline key hits, immutable Undo; geometry/influence changes refuse while referenced. Source synthetic CPU weighted first point X=-40 at t=.5 and rigid stepped absolute X=-10 at .75; actual same-time registered deform edit moved 1.25 units and 336 GPU mask pixels, exact Undo restored. Multi-track blending, linked/shared attachments and other vertex attachment types remain open; bounded sampled source deform curves landed later in SPX/16.
- [x] SPX/16 original sampled cubic deform progress for exact adjacent source-mode endpoints: retain raw source decimal times/controls, normalized progress and actual original nine interior float32 samples (distinct deform coefficient); six independently generated reference progress values within 1e-12, including raw decimal0.9 endpoint. Non-monotone time, out-of-range progress controls, implicit segment splitting or endpoint removal refuse. CLI inspect/set/remove; actual Inspector explicitly linearizes, real CGL 319 same-time GPU mask pixels changed and exact Undo restores model/mask. No unrestricted overshoot/mixing claim.
- [x] Bounded CPU rigid attachments and weighted mesh world positions, VM/native 7/7 each.
- [x] Bounded analytic rigid two-bone IK solver, VM/native 8/8 each.
- [x] SPX/3 bounded weighted mesh slots with canonical normalized weights, UV, topology, stable IDs and native CLI creation/inspect/evaluation.
- [x] Frozen compiler impacted Project/Edit/Region/Mesh/Skinning tests 33/33 VM and 33/33 native; native CLI sample roundtrip and failure preserves exact destination.
- [x] Standalone checked pre-evaluated mesh viewport transform; expanded Mesh VM/native 8/8.
- [x] SPX/3 actual CPU-weighted mesh preview, mesh selection and read-only inspector; state VM/native 7/7, native macOS setup/animated frame probe, region probe regression.
- [x] Opt-in selected rigid-region PNG texture preview, bounded sandbox bytes and dimensions, one host texture, native M4 OpenGL actual color/animated mask readback; VM/native PNG checks 2/2.
- [x] Opt-in selected weighted-mesh PNG projection using persisted UV and one GPU texture batch over CPU-skinned positions; actual M4 animated color mask and rigid-region regression.
- [x] Transactional setup region creation/deletion and relative region/mesh asset-path drafting (clear, cancel, Unicode codepoint backspace, validation, undo/redo); VM/native state 10/10 and registered-control native acceptance.
- [x] Setup explicit rigid region-to-mesh creation with identical ID/asset/binding and evaluated geometry, canonical four UVs/two triangles, mesh deletion and undo; VM/native 11/11 and native registered controls.
- [x] Setup Mesh viewport selected-bone add/erase swept weight brush, bounded radius/strength and deterministic max-per-stroke falloff, normalized 1–4 positive influences, unchanged setup positions/UV/topology, preview/resume/cancel and one Undo/Redo. Actual VM/native 2/2 each and native registered heatmap pixel proof; physical pointer/continuous tablet pressure remain open.
- [x] Selected mesh vertex two-bone weight authoring with exact integer units and inverse-bind setup point preservation; reject existing 3/4 influence vertices, VM/native state 12/12 + 1/1 guard and native registered controls.
- [x] Native SPX/4 one static world-target contiguous two-bone IK constraint, persisted/validated CLI edit and evaluated animation pose; old SPX/1–3 byte-exact, rejected unsupported chain/translation/cycle, undo and actual native CLI.
- [x] Setup static two-bone IK inspector: hierarchy/target selection, eligible child creation, world X/Y and bend controls, animation preview, save/reload, deletion/undo; VM/native 14/14 and actual native window.
- [x] SPX/20 normal-inheritance affine bone scale: signed nonuniform setup, separate x/y native absolute or source 4.3 setup-relative multiplier linear/stepped keys, exact hierarchy matrix/weighted deform and inverse bind, bounded path scale/world center, singular inverse bind and rigid IK/nonnormal inheritance refusal; local shear added in SPX/21. Old SPX remains byte-identical. Actual CGL reflected PNG 25,716 red/26,529 green pixels in reversed horizontal order, registered source scale-key edit changed 4,115 region and 874 mesh mask pixels, Save byte-identical CLI and exact Undo.
- [x] SPX/21 normal local shear: source 4.3 setup-relative f32 shear keys and native absolute separate axes, exact parent-first signed scale + shear matrix, weighted deformation/inverse bind, native Inspector key edits and timeline IDs. Independent frozen Wang 1.0.9 SHA `87b2e873fc9286d167cb3f1a491cc26bb6ae216989e3d7207ea7af3a5199e656`: VM/native2/2; actual M4 CGL textured red/green and weighted mesh masks changed 8,896/11,067/1,534, exact Save/Undo. Source combined/independent tracks, mixed scale+shear, singular inverse and unsupported cubic/inheritance/IK guards. Exact merged Wang 1.0.10 `35f2e625b11b2976bb646ea1b2ea1d656bec898b7ce970b9dbd0c335d49573df` focused gate: same native CGL counts/CLI Save/Undo, VM/native2/2, ordinary strict34 modules/1999 functions/170 structs, typed Dev36 modules/2079 functions/182 structs.
- [x] Opt-in full scene PNG cache (no SPX change): frontmost 16 distinct active PNG GUID/path references, shared atlas one texture/independent per-attachment crop, aggregate 64 MiB decoded RGBA accounting, at most two bounded admissions per rendered frame, inactive LRU eviction and negative admission, 1-second metadata invalidation + explicit Refresh, no directory scan or project asset writes. Actual M4 CGL scene pipeline: independent atlas red20,904/green20,636, moved red20,904 without reload, updated yellow/magenta each20,904, half-alpha tinted mesh14,468 matching blend, missing solid20,790. Missing-file recovery, forced same-stamp reread, exact tiny 12-byte 2-slot LRU and 8-byte rejection, wrong-host release refusal retains accounting then owner cleanup. Native solo PNG prior29,319 change regression passed.
- [x] SPX/22 bounded convex clipping attachment: separate stable non-asset geometry, one strict convex 3–64-point unweighted mask, exact full logical order end after named slot even when end hidden, UV-preserving CPU clipping for region/weighted mesh, straight-alpha tint; native CLI/Tree/vertex/create/remove/Undo. Exact Wang1.0.10 `35f2e625` M4 CGL: red15,180 and green0 cropped (green17,464 full after clear), half-alpha mesh5,562 vs13,321 cleared, outside yellow5,280 unchanged hidden/active/end edit/Undo. Vertex edit changed232 pixels and exact Undo; registered Save byte-identical CLI, remove/add and Undo. Reject weighted/concave/inverse/nested/animated/skin-variant masks and invalid end order; bounded generated triangle budget. Source default-skin 4.3 fixture only, source/PNGs unchanged.
- [x] SPX/24 up to 32 disjoint static two-bone IK chains, interleaved parent-first evaluation, stable constraint/target IDs, direct setup viewport drag preview with one Undo/Redo or cancel, per-chain Inspector and persisted runtime export. VM/native2/2; legacy IK5/5 each, state15/15 VM, actual M4 CGL two limb native scene 2414 changed pixels, preview=commit and Undo exact; single-chain native gate preserved. Overlapping/ancestor-coupled and affine IK refuse.
- [x] SPX/25 optional setup IK mix and independent world target X/Y/mix native linear/stepped clip tracks (mix0 exact FK, mix1 exact prior solver, partial shortest local-angle with held lengths), one dense sampling pass per clip, crossfade continuous parameters before solve, actual timeline marker/Inspector create/step/delete/Undo. VM/native3/3 each, actual M4 CGL scene 3435 changed pixels exact Undo and saved/reopened key; SPX24 ordinary bone key mask corrected. Original target-bone and other constraint modes open.
- [x] SPX/26 independent target-bone binding with parent-first FK source and local crossfade, exact stable constraint ID and guarded bone reference, static unbind at setup-world target, explicit no world X/Y key overlap or target-under-constrained-branch. Original 4.3 supported two-bone setup `constraints[]` (default mix1 or exact FK0, correct inverse bend-side mapping, independent animated target bone), source unsupported flags/modes/partial mix/constraint animation fail closed. VM/native3/3 each; existing import9/9 VM, actual native synthetic source/CLI export/region motion 3,804 scene pixels, registered candidate bind/unbind/Undo/Save; actual installed typed offscreen Dev semantic bind/unbind verified capture/Undo/Redo/disk unchanged. Runtime1.5.0. No original full constraint renderer parity.
- [ ] Full texture format/atlas packing/streaming, skin/mesh free topology and richer brush modes, wider clipping, ordered/coupled IK, unsupported source partial mix/constraint animation/softness/stretch and other constraint types.
- [x] Native SPX/6 outgoing per-component stepped interpolation with linear default; mixed source translate/rotate time-union import, explicit mask edit and key update/deletion preservation; VM/native focused step1/1, import9/9 and native actual CLI pose.
- [x] Native SPX/9 exact outgoing per-component monotone-time cubic curves (absolute control values, exact adjacent endpoints), CLI set/remove/inspect, Graph X/Y/rotation channel, exact marker selection, Ease/Linear and numeric handle authoring with Undo. VM/native3/3, native endpoints/midpoint and invalid adjacency/step rejection; actual M4 CGL 972 changed graph-line pixels and exact mask Undo. Source 4.3 sampled mode distinct (next row).
- [x] SPX/10 explicit 4.3 source sampled mode for translation X/Y and rotation arrays; raw relative endpoints/handles/bind offset and pre-narrowed times retained numerically, native key times f32 narrowed, fixed original nine-point cache/ten-segment interpolation. VM/native2/2, actual original pure reference executed privately on synthetic data (54 component samples, max abs error 3.553e-15 incl decimal .9); native CLI exact source/reset and failed mixed-split/endpoint preservation, actual CGL sampled→native conversion 2,072 graph pixels and exact Undo. Reject collapsed f32 times, union split, unsupported fields.
- [x] SPX/11 event definitions and stable occurrence IDs, inherited/default and explicit int32/float/UTF8 string override mask, chronological duplicate same-time order, bounded forward/wrap collection; event-only source clips and 4.3 event frame narrowing. CLI create/edit/remove/inspect/events-between, actual native event lane/Inspector creation + override, playback/scrub/loop and Undo. VM/native3/3 plus editor state 15/15 accumulated (14 baseline and focused zero-time resume test), actual 9,295 changed lane pixels and zero Undo residual. Packaged external semantic event definition/occurrence/int edit/3 Undo passed alongside exact verified capture and dual-isolated Dev; source receipt 886a55e6, compiler a07d6961, Release d3380c12, Dev 30ca1851, screenshot be37e372 (before narrow malformed-duration guard). Source audio/volume/balance, reverse/multi-track dispatch remain open.
- [x] Runtime 1.1 explicit two-clip crossfade: exact endpoint snapshots, local XY/signed scale/shear and shortest rotation before hierarchy, existing rigid static IK after root blend, sampled per-influence deform local positions and effective straight RGBA. Shared skin; discrete attachment/order/clip end switches at exactly 0.5, no implicit event delivery. Actual ordinary independent synthetic source VM/native consumer: 170→−170 shortest midpoint, parent affine matrix, weighted vertex analytic XY, alpha192, exact bytewise endpoint scalar/UVs, attachment/draw-order switch, source-owned event17 vs23 and invalid time/weight/identity refusal. Existing runtime clipping consumer blended UV and source unchanged; rigid IK5/5, skinning7/7 and project10/10 each VM/native (including -180 tie). Exact local Wang1.0.10 compiler SHA `7d8ee495d92a086b1e470b6ecd5a0dce64feac81827fb5529788907a0f9fc974` (scoped TLS candidate verified locally; no claim this exact compiler source was on public main). Exact cold public typed Git package install and both independent runtime/export+crossfade consumers VM/native passed at `06d07b80ee26a7d163017ac2f92d0a8f9b97b3c4`. Multi-track/additive mixing/stateful transition/root motion/custom source mixing not claimed.
- [ ] Source sampled interval splitting across independent mixed tracks, multi-selection ripple/scale/reverse retime and cross-rig clipboard workflows, audio cue playback, reverse/multi-track event dispatch, additive/multi-track blending, root motion and richer timeline.
- [x] Independent typed `openspine_runtime` package, shared editor model/CPU evaluator and geometry; SPXRBIN1 length/SHA canonical runtime-only derivative and resource GUID/path/crop manifest, new-only binary and text export via native Wang no-replace API `090eaf29`. Exact Wang compiler SHA `7866ae4d622d03709cd6bd9e8bd48910adbb2f0e8e8f006fbd7a86b84d1d3578`. Combined synthetic SPX/22 affine scale+source key/shear/tint/clipping/events corrected two missing 22 scale-reader predicates; clipping VM/native4/4 and shared actual CGL path same 232 changed mask pixels/Undo. Independent ordinary declared local package strict, VM/native actual exported 2,145-byte envelope and 944-byte resource manifest, affine matrix, exact clipped UV, weighted alpha, four GUID resources/crop, forward/wrapped event, owned snapshot and invalid/valid-hash author-only payload refusal. Source/asset/existing output unchanged, two competing publishers exactly one, no pair commit. No GUI dependency; host owns texture/renderer. Actual relocated-source app-mode Release/Dev supervisor+dual instances also passed with compiler7866ae4d, Release `b7702e3a7dcbd5790c8d42133678975e33c1b40184f6df883a701faa0b4bc6f4`, Dev `0d700ab10d92058034cd5d6ef2e7dd5dab771492fcf6c54919000388b42597a8`, shared source `368ede80a63274f8bc1b721751fb68c57348debf47d4dd95c2a358aaccfe0dff`. Verified capture retained exact prior SHA, second unchanged and closed; Release inspector absent. Exact public typed Git subpackage install and independent VM/native execution at `3ff541d77deb31b16875a01d5c9b7e508e60d579` also passed from a fresh consumer directory/explicit lock, same envelope+manifest SHA-256 `0801111ae7240956460515ed676ea3d25932392ad4cc3e097df5da37c9efd676`. No optimized binary/GPU/external engine signoff.
- [x] Native agent batch CLI v1: strict bounded 64-op/64KiB JSON, raw snapshot/batch/result SHA-256 plus reviewed plan hash, sequenced typed bone/clip/key/step/curve/GUID refactor operations, exact hex key times, no arbitrary paths/commands. Dry-run no writes and new same-directory atomic apply only; invalid later operation, duplicate/unknown fields, stale source/request/receipt, existing/symbolic output and concurrent same output exactly one, no asset move. Wang1.0.10 public25a9b3cb compiler SHA `be29526469f4c97b73ea3e7dbdd71bb639321d04e621fac9aeaaed30ddd0a042`; VM/native batch3/3 and shared original importer9/9 each, actual native reviewed result SHA and source/asset exact preservation.
- [x] Live installed Dev-only Agent batch review modal, full machine-readable plan response, registered review/apply/cancel, exact model/request/result digest revalidation and one history entry; underlying actions disabled during review, no implicit Save/file move. Fixed private staging file with POSIX helper/no-replace default/stale-guard replacement, symlink/oversize/private-mode refusal and cleanup. Exact public Wang 1.0.10 compiler `be29526469f4c97b73ea3e7dbdd71bb639321d04e621fac9aeaaed30ddd0a042`: strict Dev40 modules/2156 functions/193 structs, live history VM/native1/1, actual paired native installed Release `43630e779df22a257c6dc30a769eef64335077b41260ec5aaff4b30a0eddfbf3`, Dev `118ad5f878db77a6e98e1a126308991cdfb29aa9b5b5c836b41e1a9e496c0bee`, shared source `bbd03b52c0a192a30b15d9ef1fcd5606831a485effac5d923b9aa3ccc54cee69`. Verified native 1280×800 modal BMP `adf56ac76575bd47fc8eaee8feeba0a193eb589e6504f8ae5c541574a6bd974c`; typed cancel, staged whitespace replacement refused, re-review result `6fe4a09177a284d09b1014b67097b32a7b97763609075a58d5f303a06bd7f808`, one Undo/Redo and disk unchanged. Actual dual installed offscreen GUID two-reference batch plus bone rename/Undo/Redo, unchanged other process, closed/reaped. Same exact independently rebuilt Release no inspector or Dev batch/ingress literals, normal six debug-argument refusal. No physical input, Windows batch or production claim.
- [ ] Compact packed runtime and broader production/renderer integration.
- [ ] Windows and Linux native gates, macOS editor interaction acceptance.
- [ ] Large-project performance and memory budgets, failure handling, production sign-off.

## Stage 4: JSON editor interoperability

- [x] Distinguish JSON editor projects from native SPX/1–3; no implicit conversion.
- [x] Explicit read-only inspection and bounded single-skeleton bind-pose conversion, strict rejected unsupported data and companion state.
- [x] Synthetic VM/native 3/3 each, native Project codec regression 9/9 each, native CLI source digest unchanged and companion rejection.
- [x] Versioned read-only JSON inventory of multiple named members, active identity, known and unsupported fields, collection counts, source exact SHA-256 and author companion match/mismatch/unsupported status; VM/native 2/2, native CLI independent digest and preservation check.
- [x] Explicit activeSkeleton edit to a new same-directory original JSON project: byte-splice only selected token/insertion, preserve all other bytes incl unknown metadata/lexemes/CRLF, refuse source/destination companion and replacement; VM/native 2/2, real native CLI concurrent race acceptance.
- [x] Explicit standalone native member extraction by exact identity from multi-skeleton source, strict supported subset only, no root extensions/sidecar, same directory and atomic new destination. VM/native 2/2, actual CLI rich selected member and competing writers.
- [ ] Other lossless editable JSON envelope/unknown fields/numeric lexemes and multiple-skeleton mutation support; metadata operation and selected extraction do not imply full roundtrip.
- [x] Known 4.3 source skeleton metadata and canonical relative assetRoot/images prefix mapping; SPX/5 frozen exact metadata/root-token provenance, byte-exact old native formats and new roundtrip, unsupported metadata/path rejection. Affected VM/native import8/8, persisted IK4/4 and native CLI independent Base64 proof.
- [x] Bounded conventional original-editor 4.3 text atlas inventory plus explicit exact-name single attachment binding to native SPX/8. Multipage, bounds/xy+size, trim/rotate/index metadata and strict PNG-relative path/page dimensions; at that SPX/8 stage rotated/trimmed/unsupported/ambiguous/PMA/repeat selected regions failed closed (SPX/23 below extends supported rotation/trim). VM/native2/2 and actual imported M4 CGL rigid/weighted color-isolation. Private reference metadata read-only inventory succeeds; its page exceeds current preview cap, no private data published.
- [x] Shared 4096 dimension/64 MiB decoded RGBA selected-texture budget, current Wang bounded file-read 1 MiB encoded cap preserved. Actual 12,477-byte compressed synthetic 2048×1100 PNG (9,011,200 decoded bytes) native rigid/mesh crop/Undo/bounds, exact colors, no other half; original reference text atlas now entirely eligible in metadata inventory. Actual private image not downloaded or rendered.
- [x] Wang distinct safe held-file 8 MiB encoded read (API 3fd4e214; baseline compiler SHA 92faf8a68973c2c1338402b30b0ddc1ccd9add0aa677f4eb79cd293243945b74). Same 2048×1100 PNG dimensions: 12,477 vs 1,529,073 compressed bytes, both actual M4 CGL rigid/mesh crop, 19,635/19,511 exact-color higher-entropy pixels with zero wrong-half; previous 1 MiB API rejects higher encoded sample without replacement. Source/output/PNG/companion retained.
- [x] SPX/23 persisted rotated/trimmed atlas frames via explicit conventional atlas bind; exact physical crop/original dimensions/bottom-origin offsets/0,90,180,270 rotation; shared runtime/editor transparent-margin UV clip and packed orientation before world clipping, byte-identical plain SPX/8; actual synthetic native rigid/weighted mesh/clip 90° image and Clear/Undo/Save, VM/native 2/2 each. Original mesh outside-trim sampling, PMA/custom sampler and packing remain open.
- [ ] General resource-relative audio, streaming asset pipeline, atlas packing/sampler fidelity and other unsupported atlas semantics, portable packages, import/export fidelity, broader runtime versions and metadata semantics.
- [x] Opt-in single-file immutable migration snapshot preserving exact bounded UTF-8 source and optional opaque companion bytes with Base64 + independent SHA-256; verify and extract new inactive payloads only. VM/native 2/2 and actual native CLI independent digest/race/tamper check.
- [ ] Authoring sidecar editable semantics, coherent paired transaction/restore, revision/digest validation and recovery in actual editor sessions.
- [x] Bounded relative linear translation timeline import, native absolute key and midpoint pose validation; diagnostics on stderr.
- [x] Default skin rigid region conversion with explicit relative asset references, unchanged slot identity, dimensions and geometry; reject alternate attachments and unsupported skin fields.
- [x] Independent relative translate/rotate linear tracks merged at union key times, with hold-last and strict non-wrap angular subset. VM/native 7/7 and combined CLI pose verification; richer curves/mixing open.
- [x] Safe explicit no-overwrite destination using Wang atomic new-only publication; VM/native 6/6 and VM-run/native CLI competing writers, hard/symbolic link rejection, source/sidecar preservation and reopen. macOS only; other platforms open.
- [ ] Full runtime/animation/skin/constraint/mesh compatibility, richer graph/dopesheet and headless workflows.
- [ ] Independent representative project corpus and source-editor workflow parity acceptance.

### Workflow coverage checkpoints (not a parity percentage)

| Workflow | Current local evidence |
|---|---|
| Project lifecycle and format | Native SPX/1–27 save/load; strict selected-member migration, original inventory and immutable source snapshot |
| Skeleton setup | Core/CLI and native viewport |
| Slots and regions | Rigid regions, preview/edit controls, explicit SPX/7 static and SPX/12 animated layer order, native SPX/13 logical groups and switchable region/mesh alternatives; supported original default-skin alternate region and bounded mesh mapping; bounded multi-skin override/default fallback; SPX/22 independent convex clipping mask with hidden logical end; SPX/19 setup/linear/step RGBA; cubic/two-color tint and nonnormal blend modes open |
| Skin and mesh | Weighted mesh persistence, rigid-region conversion, arbitrary bounded indexed topology via CLI, Inspector 1–4 influences and geometry, direct viewport vertex drag and selected-bone weight brush, textured preview; bounded original weighted/unweighted mesh subset; SPX/14 hull/edge/size metadata; SPX/15 native/source linear/step deform; freeform mouse topology and other deform curves open |
| Images and atlas | Selected sandboxed PNG preview for rigid and weighted geometry; SPX/8 shared PNG nonrotated subrect authoring; bounded active scene multi-texture cache, shared atlas, LRU/refresh; SPX/23 trim and rotation 0/90/180/270 shared CPU UV geometry; packing/PMA/sampler fidelity, wider formats/streaming/Windows projected textures open |
| Constraint evaluation | Bounded persisted analytic independent two-bone IK chains (up to 32) and evaluated pose |
| Constraint editing/persistence | SPX/4 persisted one IK, SPX/24 independent multiple IK; stable target drag/Inspector/Undo; SPX/25 world target/mix animation and SPX/26 independent bone target/source subset; ordered coupled constraints, other modes open |
| Animation transform tracks | Native transform keys; conservative relative translate/rotate import, mixed outgoing linear/step SPX/6; SPX/20 signed nonuniform normal-inheritance scale and source setup-relative tracks; SPX/21 normal local shear; other inheritance modes and cubic scale/shear open |
| Curve graph and dopesheet | Actual key rows and X/Y/rotation graphs, clicked exact markers, native cubic Ease/Linear/numeric handle editing and Undo, cursor/zoom/pan/snap/time nudge/captured key drag; preserved source 4.3 sampled curve subset and explicit conversion; native direct bounded handle dragging and exact non-bone track retiming; mixed source interval splitting, multiselect ripple/cross-rig retargeting and physical input open |
| Events and richer tracks | SPX/11 native and supported source event definitions/occurrences, inherited/overridden payloads, deterministic forward/wrap dispatch and actual editor event lane; audio/reverse/multi-track richer tracks open |
| Editor history | Bounded undo/redo |
| Resource/author state | SPX/5 bounded source-profile metadata and relative asset prefix plus immutable companion snapshot; live author-state migration open |
| Import/export | Strict supported single-member/explicit selected-member native conversion; lossless active selection, snapshots; full original format fidelity open |
| Automation CLI/agent workflow | Native model editing and inspection; packaged isolated Dev inspector/supervisor and Release separation verified on Mac; wider platform/physical workflows open |
| Performance and large projects | Small scoped validation, no production performance claim |
| Cross-platform/physical interaction | macOS registered-control probes; physical/other platforms open |

### Sampled tint source compatibility stage
- [x] SPX/28 bounded 1024 outgoing source RGB/alpha/RGBA cubic intervals, exact raw numerical endpoint/control values and f32 key identities, nine interior f32 nodes per component and original ten-segment interpolation. Exact adjacency/source/monotone/control bounds; refused source version, malformed arrays and insertion/deletion/step conflicts. Explicit Inspector/CLI conversion to linear with exact Undo, sampled tint through native runtime export and crossfade evaluator. Runtime 1.7.0. Direct read-only original source `animation.go`, `slot_partial_color.go`, `bezier_sample.go` at `c6d7f424439f9c889a2365312bb36a74c8518ee6` verified semantics; only independently authored synthetic fixtures published. Focused VM/native 3/3 each, strict CLI/editor ownership clean, 26 frozen legacy fixtures and 52 cap boundaries exact; actual M4 CGL 1280×800 asymmetric sampled RGBA vs explicit linear texture blend matched 122,472 pixels in each frame, changed 122,472 and exact viewport Undo restored. Actual runtime PackProject/Parse/Sample and CLI SPXRBIN1 hash verified. Compiler 1.0.10 SHA256 `be29526469f4c97b73ea3e7dbdd71bb639321d04e621fac9aeaaed30ddd0a042`. Native-only sampled-tint gesture is a registered control action, not physical input. Arbitrary overshoot, nonmonotone intervals, two-color/complex mixing and unsupported versions remain refused.

### Direct native cubic Graph handle stage
- [x] Two native Graph handle points and connector lines with stable clip/key/channel semantic IDs, frozen graph/timeline scale, normalized monotone X and bounded visible Y, immutable bounded 49-sample preview, one checked Undoable commit on release. Cancel/no-motion/invalid coordinate/stale exact model or selection/capture/focus/Esc and geometry change refuse without committing. Source sampled handle drag refused until explicit conversion. Agent exact numeric CLI/reviewed batch retained; Dev pointer-only hits not falsely activatable, semantic operations disabled during drag. Strict Release 38 modules/2204 functions/190 structs and typed ordinary Dev 40/2292/203 ownership clean. Focused state VM/native2/2 each including exact CLI-equivalent model/runtime pack and stale cancel. Actual M4 CGL registered hit geometry/lifecycle probe: 1,434 changed graph/handle mask pixels, preview=commit exact mask, Undo exact; saved native file byte-identical CLI set-curve result and runtime export. Adjacent native cubic and source sampled graph probes passed (1,842 / 2,020 changed pixels and exact Undo; original 54 sampled values max abs error 3.553e-15). Actual physical mouse/focus capture is not claimed; synthetic registered geometry plus native application render/commit verified. Compiler 1.0.10 SHA256 `be29526469f4c97b73ea3e7dbdd71bb639321d04e621fac9aeaaed30ddd0a042`.

### Unified non-bone Dopesheet retiming stage
- [x] All nine native track kinds (event occurrence, draw order, logical attachment, skin placeholder, tint, scale, shear, deform, IK) exact marker ID inventory and collision-safe retime through common CLI/Agent reviewed batch/registered native captured Dopesheet workflow. Keeps exact payload and step/source channel modes, explicitly preserves source f32 key identity and refuses sampled tint/deform endpoint or interval split; intentional co-time distinct event occurrences retained. Bounded immutable ghost preview, one checked history edit per release; movement threshold, stale model/selection, invalid destination, resize/focus/capture/Esc cancellation. Dev semantic operations gated while drag active. Strict CLI 19 modules/730 functions/141 structs; editor 38/2220/192 and typed Dev 40/2309/205, ownership clean. Focused VM/native3/3 each covering all nine payloads, runtime source/step/value boundaries, event, source float32 and sampled adjacency rejection, batch rollback and immutable exact history. Actual M4 CGL registered draw+event marker retime, 173 ghost pixels, 24,788 overlapping fill pixels switch at same cursor time and exact Undo; native save byte-identical direct CLI and reviewed batch, native runtime envelope and event/draw boundaries, source untouched. Compiler1.0.10 SHA256 `be29526469f4c97b73ea3e7dbdd71bb639321d04e621fac9aeaaed30ddd0a042`. Physical OS pointer and multi-selection/ripple retime are not claimed.

### Simultaneous mixed-key translation stage
- [x] Exact one-clip max64 selection across native bone GUID/time identities and all nine non-bone kinds; signed decimal or exact signed float64 hex delta, raw/f32 source destination bounds, complete final collision map before owned candidate, selected vacated destination overlap valid, stable distinct co-timed events retained in defined order. One owned working clone/final model validation (not sequential checked key moves), native cubic endpoints remapped with controls unchanged, source sampled endpoint and adjacency/split refuse. Exact CLI inventory/translation + reviewed Agent batch. Native Multi select/arm/drag anchor with selected/ghost markers, frozen view and immutable candidate, one Undo, retained translated IDs, stale selection/model/focus/capture/resize/Esc guards, no fake Agent drag. Focused VM/native multi3/3 plus all nine storage/single retime4/4 each (native cubic, source split, event order, reverse-selection determinism, runtime packet and invalid collision/atomicity), KeyDrag1/1 VM. Strict CLI19/739/143, editor38/2241/194, ordinary typed Dev40/2330/207 ownership clean. Actual M4 CGL five selected keys (two bone GUID, two draw order, one event): 124 selected +96 ghost pixels, 24,788 same-time overlap pixels changed with exact Undo; saved native bytes equal signed-hex CLI and reviewed batch, runtime envelope and source unchanged. Wang1.0.10 compiler `be29526469f4c97b73ea3e7dbdd71bb639321d04e621fac9aeaaed30ddd0a042`. Synthetic registered hit lifecycle/native rendering; physical input, ripple, clipboard, cross-clip and source reparameterization remain open.

### Portable compatible selected-key clipboard stage
- [x] Canonical bounded versioned `openspine-key-clipboard/v1` packet (≤64 keys, 32 KiB), exact source clip/marker IDs/relative float64 hex, typed payload for all ten kinds and complete native cubic pairs. Animation-stripped setup SHA checks compatible stable bone GUID/slot/skin/mesh/IK/affine/resource setup (GUID display rename accepted, structural change refused), no setup rows, asset bytes, source project contents or source metadata embedded. Exact collision preflight before mutation/no silent overwrite, source float32 key identity and complete native cubic controls preserved, sampled-source endpoint/split refusal, deterministic fresh event IDs and co-timed events allowed. One owned working candidate/final codec validation; native internal Multi Copy/Paste across compatible clips, selected new keys and one Undo, no OS clipboard or raw Dev packet exposure. New-only atomic CLI packet/output, reviewed inline Agent batch and runtime export. Focused clipboard VM/native4/4 each and all track storage/clipboard VM/native5/5 each, strict CLI20/760/150/editor39/2265/201/ordinary typed Dev41/2354/214 ownership clean. Actual M4 CGL registered five mixed key Copy/Paste to compatible clip, packet 1,191 bytes, 24,788 same-time overlap pixels changed/exact Undo, actual Save=CLI=reviewed batch bytes; input and packet unchanged, existing output/refused key collision no overwrite. Exact Wang1.0.10 compiler SHA256 `be29526469f4c97b73ea3e7dbdd71bb639321d04e621fac9aeaaed30ddd0a042`. No arbitrary cross-rig mapping, source reparameterization, ripple or physical input claim.

### Independent typed stock0 self-drawn Editor consumer
- [x] Exact separate `tools/typed-preview/profiles/Editor` installed v3
  graph, shared checked runtime scene layering, actual hinted font atlas,
  stable GUID hierarchy/asset/viewport hits, source and view guards,
  synthetic WGIE draft/preedit local only and exact reviewed SPX27/28
  name splice preserving all authoring bytes except target name.
  New-only scratch output, actual one Undo/Redo and Redo image exact.
  Actual Mac stock0 native af699081, strict25/910/197 ownership0,
  CPU 800×480 whole-reference vs WGCP dirty tiled exact 28/12/17/15/15/14/14
  tiles, central viewport exact invariant. Old preview lock/4 packet
  hashes and actual Metal368 pixels unchanged. Not full original editor,
  native visible host/physical input/IME or general production acceptance.
  [Exact receipt and synthetic readback](tools/typed-preview/README.md#independent-typed-editor-profile-actual-cpu-workflow).

- [x] Independent typed Editor actual Modeling/Animation semantic
  tabs, clip-name SHA identity (not persisted GUID), exact timeline
  hit-to-time, manual endpoint, explicit bounded owner-tick wrap/pause
  and second clip selection. Actual stock0 native32d6ff2f, strict
  26/921/197 ownership0, eight800×480 CPU/WGCP frames, dirty
  28/14/17/18/18/13/18/18, direct runtime five scene packet matches,
  exact playhead pixels, setup viewport restored. Source bytes,
  project revision and Undo/Redo unchanged; adjacent rename golden
  four outputs identical. No visible/native editor parity or game
  runtime dispatch claim.
  [Receipt](tools/typed-preview/README.md#actual-typed-animation-tab-clip-selection-scrub-and-owner-tick-playback).

- [x] Independent typed EditorDev exact locked Mac stock0 native app
  dd098d25 inspector retained, paired ordinary Release e9e1454a inspector
  absent/debug flag rejects/normal golden exact. Actual two private
  authenticated loopback CPU sessions, invalid/cross tokens anonymous,
  stable GUID tree parent/duplicate/stale rejection, typed draft
  and reviewed exact apply/new-only save/Undo/Redo, external CLI numeric
  timeline and actual verified BMP/RGBA receipt, second instance exact
  unchanged, both owned native close/reap/scratch cleaned. Separate
  foreground launcher/CLI, no user project or raw Ptr reachability,
  Windows private typed ACL and integrated visible host/physical IME
  remain pending. [Receipt](tools/typed-preview/README.md#separate-stock0-typed-dev-profile-and-external-agent-cli).

### Independent typed editor verified PNG texture path
- [x] Complete bounded digest-pinned stable GUID/path image manifest, held exact project-relative file read (no scans or permission grant), existing strict RGBA8 compressed PNG decoder, decoded limits and actual runtime texture-crop preflight before upload. Real 7×5/5×3 synthetic compressed PNGs and atlas crop, 800×480 actual stock0 Mac typed editor Modeling/Animation 3 frames, full vs dirty tile equality, independent source color/crop checks, source and PNG bytes unchanged. Dirty tiles 28/14/17; strict 28/945/200 ownership clean; wrong path/digest/traversal/missing/symlink/CRC/oversize/foreign/crop rejected. Scoped `VerifyEditorAssets.py`; exact compiler/native/lock/pixel receipts in [typed preview README](tools/typed-preview/README.md#actual-digest-pinned-png-assets-in-the-typed-editor).
- [ ] General explicitly selected project opening and digest manifest admission in packaged typed Dev/Release, bounded immutable asset refresh/retirement, visible stock0 typed platform window/physical interaction. Earlier synthetic Dev, actual historical editor workflow and standalone typed GPU preview are distinct evidence, not full original parity.

### Packaged typed explicit immutable project snapshot stage
- [x] Both normal Release and authenticated Dev accept an explicit exact input manifest SHA and fixed bounded sandbox document/asset paths, no arbitrary project paths or grants. Reuse real PNG loader and selected stable GUID mapping; canonical limited SPX27/28 rigid transforms/static mesh-region/atlas subset; unsupported dynamic features refused. Maintainer-only explicit POSIX snapshot stager validates all held nofollow regular singly-linked files and exact digests before new-only materialization, seven source negatives and existing output refused. Actual stock0 Mac Release/Dev same input/texture pixels, distinct inspector profiles, two private Dev sessions with exact reviewed name edit/save/Undo/Redo/timeline and verified captures, second unchanged, old fixture intact, 7 native negatives per profile and cleanup. Real Dev Mach-O 68,726 relocations above prior 65,536 bound, actual corrected compiler 09803fa8; exact native/object/manifest/plan/RGBA hashes [receipt](tools/typed-preview/README.md#explicit-staged-real-project-in-both-stock0-dev-and-release).
- [ ] Native application-managed project selection/persistence and atomic asset refresh, broader editor authoring/skin/constraint features in typed profile, visible stock0 window/physical IME, Windows stock0 Dev and production parity remain independent. Do not infer from explicit immutable snapshot acceptance.

### Independent typed editor rigid-key retime authoring
- [x] Explicit admitted project mode: stable clip name SHA + bone GUID + raw float64 time key occurrence ID, bounded rigid key inventory, actual timeline lane marker, dense marker navigation, exact µs draft slider, candidate runtime pose/ghost with read-only source, explicit reviewed time-token-only edit and one Undo/Redo. Same-bone collision/out-of-range/stale/unreviewed refused, distinct-bone co-time retained. Actual stock0 Mac typed Dev real-PNG key 1→0.75 sec: marker/ghost pixel, Cancel exact, reviewed/raw save exact new-only, original/rebound IDs and viewport Undo/Redo; strict32/1053/218 and adjacent Release30/971/205 previous ordinary pixel golden unchanged. Only top-level Wang types; no hosted fallback, no physical UI or source sampled curve flatten. [Exact native proof](tools/typed-preview/README.md#explicit-typed-editor-rigid-key-retime-authoring).
- [ ] Typed direct transform value edit, key insertion/removal, richer channels/curve editor and multi-key operations with explicit source compatibility, physical window/input/IME, broad production authoring and original reference parity remain distinct.

### Independent typed editor exact rigid key transform value authoring
- [x] X/Y/rotation actual Inspector fields, visible ±1 step, explicit exact signed integer milliunits/millidegrees with bounds; existing non-grid source remains read-only (no rounding), one-axis raw value token draft with candidate evaluated pose, Cancel, exact reviewed plan/Apply one Undo per axis, stable key ID/time and all other tokens/asset identities unchanged. Domain-separated subordinate semantic IDs fit existing WGDL128 bytes; no cap relaxation. Actual stock0 Mac Dev strict32/1061/219, Release30/979/206 prior ordinary golden and adjacent retime exact viewport/plan/result unchanged. Real synthetic PNG X/Y/rotation 3 independent exact commits, non-grid/no-op/range/stale/unreviewed refusals, actual draft highlight and candidate/commit viewport equality, one Undo each, new-only raw save and three Undo/Redo exact full final frame, inputs unchanged. [Native evidence](tools/typed-preview/README.md#exact-selected-rigid-key-x--y--rotation-value-authoring).
- [ ] Rigid key insertion/deletion, additional track and curve authoring and native visible cross-platform/physical workflows remain separate.

### Runtime canonical local transform sampling
- [x] Additive 1.8.0 `Rig.SampleLocalTransform(clip,time,boneGuid)` delegates to existing canonical core LocalPose and independently reports preceding raw outgoing step mask, exact checked time/GUID, owned local channels before FK/IK/affine composition. Independent named path-package strict13/487/103, VM/native stock0 Mac tiny synthetic root step+linear rotation and child local vs world, setup/end/invalid/owned independence. No world-matrix reconstruction or implied sampled cubic split. [Receipt](runtime/README.md#exact-sampled-local-transform-channels-runtime-180). Typed authoring insertion/removal consumes this exact public pin in a subsequent scoped gate.

### Independent typed canonical sampled key insertion / removal
- [x] Exact public runtime 1.8.0 local channel sampler pinned only in Editor/Dev; stable GUID/clip/exact playhead insert actual canonical local sample and raw previous step mask, exact selected occurrence removal including last bone key, structural draft/actual marker/render, reviewed source/result SHA and one Undo each. Byte-range scanner and splice preserves unrelated source row bytes, no global row-array regeneration (bounded whole candidate/history still transitional). Actual stock0 Dev32/1073/220 native86be7e05 text909,764/75,000 relocs and Release30/991/207 native90703761 text808,132/65,800 relocs previous ordinary golden. Adjacent retime/value exact plan/source/result/viewport unchanged; actual tiny PNG step-root and no-track Hand insertion at same time, original endpoint and last Hand removal, off-grid/collision/Cancellation, four reviewed edits/save-copy no-overwrite/four Undo/Redo exact final pixels. [Receipt](tools/typed-preview/README.md#canonical-sampled-key-insertion-and-exact-occurrence-removal).
- [x] Separate Wang storage package `storage/` implements [large-project indexed chunk/offset/GUID and delta transaction design](docs/TypedProjectStorage.md): canonical manifest root/encoding, content-addressed immutable pages with SHA-256 verification and bounded cache, piece-table chunks with 64-bit checked offsets and sparse hole segments, generation/journal/atomic HEAD publication with four injectable fault stages, reviewed replace/remove/insert plans with stale token/neighbor/generation rejection and canonical SPX validation, bounded inverse-delta Undo/Redo, journal recovery, protected GC and bounded streaming export. `wang test tests/Storage.test.wang --strict -j 1` passes 7/7 (tiny synthetic sparse 1 TiB logical hole, high offsets, page tamper, conflicts, recovery/GC, deterministic export); VM receipts only, no native or production-scale claim. Typed editor cutover, richer tracks/curves and physical visible GUI remain separate.
- [ ] Convert typed editor/CLI authoring paths from bounded whole-snapshot buffers to the storage package (paged project admission, index-backed runtime dependency summaries, real-file streaming save/export) and add native/platform plus measured latency/memory receipts.
