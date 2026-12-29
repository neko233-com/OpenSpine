# OpenSpine development plan

Original Wang project. Later compatibility work is guided by the source
editor's workflow and JSON envelope. This is an independently implemented
native SPX schema, with original synthetic tests; no proprietary implementation
or art was copied.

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
- [ ] Metal texture parity, reference pixel comparison, floating dock windows, deeper camera parity, persistent bone GUID/rename, Tree visibility/reorder, curve editing and physical input acceptance.
- [x] Registered setup hierarchy controls for child creation, dependency-safe removal and parent-first parent selection preserving local transforms; VM/native 9/9 and native probe.
- [ ] Physical mouse acceptance, viewport handle drawing/dragging, arbitrary hierarchy reorder and world-preserving reparent.

## Stage 3: complete animation authoring
- [x] Original versioned SPX/2 rigid region slots and stable per-slot IDs, bounded relative asset references, persisted evaluated corners and CLI editing.
- [x] Region VM/native 4/4 each; actual native CLI byte-identical roundtrip, traversal rejection, and SPX/1 restoration.
- [x] SPX/2 region editor selection, metadata, transactional property changes, undo/redo and animated solid-color GPU preview; state VM/native 6/6 and registered native window probe.
- [x] SPX/7 explicit unified back-to-front stable-ID attachment order, CLI permutation/reset/neighbor move; setup region/mesh Inspector Back/Front editing and Undo. VM/native 3/3, native CLI atomic validation/source unchanged, M4 CGL 24,788 overlapping fill pixels change and exact Undo. Older implicit ordering preserved.
- [x] SPX/8 bounded non-rotated PNG subrects by stable region/mesh ID; CLI image-bound checking, Inspector crop authoring, GPU rect/UV mapping, clear/remove/conversion/history and byte-identical implicit reset. VM/native3/3 each, actual M4 CGL crop 25,200 rigid and 25,021 weighted exact-color pixels, zero wrong-half colors, invalid rect/asset/project unchanged.
- [x] SPX/12 animated stable-ID complete draw-order keys (exact boundaries, setup fallback, held order, safe add/delete/convert and atlas edits); native animation Inspector Back/Front, timeline key snapshot/removal/marker, CLI and original 4.3 drawOrder slot-offset subset. VM/native targeted 4/4, actual M4 CGL 24,788 overlapping pixels switch at frame, wrap/Undo restored all; registered Save bytes equal native CLI key, source unchanged. Prior atlas/curve/event combined roundtrip.
- [x] Native SPX/13 true logical slot groups with stable setup active/hidden and exact discrete switch keys, disjoint region/mesh IDs, contiguous complete draw block movement, unsafe deletion/rebinding rejection and grouped conversion retains position/membership. VM/native3/3; actual M4 CGL GUI9b08d1b/stylef4388fc 24,768 overlap pixels region→mesh then hidden, exact wrap/Undo, actual Save byte-identical to CLI. Old native formats preserved; source alternate skin mapping separate.
- [x] Original 4.3 default-skin alternate-region/attachment timeline subset to native logical slots: deterministic hash IDs for named alternatives stable across dictionary order, same-name legacy implicit ID unchanged, hidden setup, null/missing discrete keys, f32 frame identity, logical slot draw-order offsets expanded by groups. VM/native2/2 + old importer9/9, actual M4 CGL imported alternatives 17,462 pixels switch/hide and exact Undo, real logical tree group selection; ordinary typed Dev strict32mod/1730fn/139struct. Source/companion/output unchanged on rejection; no all-skin/mesh/color compatibility claim.
- [ ] Project-wide asset GUIDs, drawOrderFolder/mixing, multi-skin and original mesh/weighted/deform/tint/attachment type mapping; general atlas packing/rotation/trim/texture cache pipeline.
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
- [x] Selected mesh vertex two-bone weight authoring with exact integer units and inverse-bind setup point preservation; reject existing 3/4 influence vertices, VM/native state 12/12 + 1/1 guard and native registered controls.
- [x] Native SPX/4 one static world-target contiguous two-bone IK constraint, persisted/validated CLI edit and evaluated animation pose; old SPX/1–3 byte-exact, rejected unsupported chain/translation/cycle, undo and actual native CLI.
- [x] Setup static two-bone IK inspector: hierarchy/target selection, eligible child creation, world X/Y and bend controls, animation preview, save/reload, deletion/undo; VM/native 14/14 and actual native window.
- [ ] General texture/atlas/cache pipeline, skin/mesh free geometry and multi-influence weight painting, clipping, multiple IK constraints/mix/animated target and other constraint types.
- [x] Native SPX/6 outgoing per-component stepped interpolation with linear default; mixed source translate/rotate time-union import, explicit mask edit and key update/deletion preservation; VM/native focused step1/1, import9/9 and native actual CLI pose.
- [x] Native SPX/9 exact outgoing per-component monotone-time cubic curves (absolute control values, exact adjacent endpoints), CLI set/remove/inspect, Graph X/Y/rotation channel, exact marker selection, Ease/Linear and numeric handle authoring with Undo. VM/native3/3, native endpoints/midpoint and invalid adjacency/step rejection; actual M4 CGL 972 changed graph-line pixels and exact mask Undo. Source 4.3 sampled mode distinct (next row).
- [x] SPX/10 explicit 4.3 source sampled mode for translation X/Y and rotation arrays; raw relative endpoints/handles/bind offset and pre-narrowed times retained numerically, native key times f32 narrowed, fixed original nine-point cache/ten-segment interpolation. VM/native2/2, actual original pure reference executed privately on synthetic data (54 component samples, max abs error 3.553e-15 incl decimal .9); native CLI exact source/reset and failed mixed-split/endpoint preservation, actual CGL sampled→native conversion 2,072 graph pixels and exact Undo. Reject collapsed f32 times, union split, unsupported fields.
- [x] SPX/11 event definitions and stable occurrence IDs, inherited/default and explicit int32/float/UTF8 string override mask, chronological duplicate same-time order, bounded forward/wrap collection; event-only source clips and 4.3 event frame narrowing. CLI create/edit/remove/inspect/events-between, actual native event lane/Inspector creation + override, playback/scrub/loop and Undo. VM/native3/3 plus editor state 15/15 accumulated (14 baseline and focused zero-time resume test), actual 9,295 changed lane pixels and zero Undo residual. Packaged external semantic event definition/occurrence/int edit/3 Undo passed alongside exact verified capture and dual-isolated Dev; source receipt 886a55e6, compiler a07d6961, Release d3380c12, Dev 30ca1851, screenshot be37e372 (before narrow malformed-duration guard). Source audio/volume/balance, reverse/multi-track dispatch remain open.
- [ ] Source sampled interval splitting across independent mixed tracks, free handle dragging, audio cue playback, reverse/multi-track event dispatch, animation blending, root motion and richer timeline.
- [ ] Versioned export/runtime reader and agent batch inspection/edit workflow.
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
- [x] Bounded conventional original-editor 4.3 text atlas inventory plus explicit exact-name single attachment binding to native SPX/8. Multipage, bounds/xy+size, trim/rotate/index metadata and strict PNG-relative path/page dimensions; rotated/trimmed/unsupported/ambiguous/PMA/repeat selected regions fail closed. VM/native2/2 and actual imported M4 CGL rigid/weighted color-isolation. Private reference metadata read-only inventory succeeds; its page exceeds current preview cap, no private data published.
- [x] Shared 4096 dimension/64 MiB decoded RGBA selected-texture budget, current Wang bounded file-read 1 MiB encoded cap preserved. Actual 12,477-byte compressed synthetic 2048×1100 PNG (9,011,200 decoded bytes) native rigid/mesh crop/Undo/bounds, exact colors, no other half; original reference text atlas now entirely eligible in metadata inventory. Actual private image not downloaded or rendered.
- [x] Wang distinct safe held-file 8 MiB encoded read (API 3fd4e214; baseline compiler SHA 92faf8a68973c2c1338402b30b0ddc1ccd9add0aa677f4eb79cd293243945b74). Same 2048×1100 PNG dimensions: 12,477 vs 1,529,073 compressed bytes, both actual M4 CGL rigid/mesh crop, 19,635/19,511 exact-color higher-entropy pixels with zero wrong-half; previous 1 MiB API rejects higher encoded sample without replacement. Source/output/PNG/companion retained.
- [ ] General resource-relative audio, streaming asset pipeline, rotated/trimmed atlas conversion/packing/sampler fidelity, portable packages, import/export fidelity, broader runtime versions and metadata semantics.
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
| Project lifecycle and format | Native SPX/1–16 save/load; strict selected-member migration, original inventory and immutable source snapshot |
| Skeleton setup | Core/CLI and native viewport |
| Slots and regions | Rigid regions, preview/edit controls, explicit SPX/7 static and SPX/12 animated layer order, native SPX/13 logical groups and switchable region/mesh alternatives; supported original default-skin alternate region and bounded mesh mapping; multi-skin/color and unsupported deform curves open |
| Skin and mesh | Weighted mesh persistence, rigid-region conversion, arbitrary bounded indexed topology via CLI, Inspector 1–4 influences and geometry, textured preview; bounded original weighted/unweighted mesh subset; SPX/14 hull/edge/size metadata; SPX/15 native/source linear/step deform; freeform mouse topology/skins/deform curves open |
| Images and atlas | Selected sandboxed PNG preview for rigid and weighted geometry; SPX/8 shared PNG nonrotated subrect authoring; atlas packing/rotation/trim and multi-texture cache open |
| Constraint evaluation | Bounded persisted analytic two-bone IK and evaluated pose |
| Constraint editing/persistence | SPX/4 persisted IK, native editor target controls, undo/redo; richer constraints open |
| Animation transform tracks | Native transform keys; conservative relative translate/rotate import, mixed outgoing linear/step SPX/6 |
| Curve graph and dopesheet | Actual key rows and X/Y/rotation graphs, clicked exact markers, native cubic Ease/Linear/numeric handle editing and Undo, cursor/zoom/pan/snap/time nudge/captured key drag; preserved source 4.3 sampled curve subset and explicit conversion; mixed source interval splitting/free handle dragging/physical input open |
| Events and richer tracks | SPX/11 native and supported source event definitions/occurrences, inherited/overridden payloads, deterministic forward/wrap dispatch and actual editor event lane; audio/reverse/multi-track richer tracks open |
| Editor history | Bounded undo/redo |
| Resource/author state | SPX/5 bounded source-profile metadata and relative asset prefix plus immutable companion snapshot; live author-state migration open |
| Import/export | Strict supported single-member/explicit selected-member native conversion; lossless active selection, snapshots; full original format fidelity open |
| Automation CLI/agent workflow | Native model editing and inspection; packaged isolated Dev inspector/supervisor and Release separation verified on Mac; wider platform/physical workflows open |
| Performance and large projects | Small scoped validation, no production performance claim |
| Cross-platform/physical interaction | macOS registered-control probes; physical/other platforms open |
