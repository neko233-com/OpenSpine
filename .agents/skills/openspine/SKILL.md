---
name: openspine
description: Develop or automate the OpenSpine Wang-native 2D skeleton editor and SPX project CLI; choose safe format inspection, mechanical editing/migration, native visual probes, and scoped validation.
---

# OpenSpine agent workflow

## Start here

1. Read [the active agent guide](../../../docs/AgentGuide.md), root policy and
   PLAN first. Current gates supersede version-specific receipts below.
   Use CWANG=0 and v3 Git locks. For continuous native artwork edits build
   publisher, art probe and reader with reviewed [Wang 2f022681](../../../docs/AgentGuide.md#工具链和锁).
   Use [unique edits](../../../docs/VerifySoak.md#不重复的原画) to exercise real
   repacking. For a cache test alternate two revisions separately. Keep process
   IDs fixed. Use OPENSPINE_SOAK_HEAP=1 on macOS for at least 16 rounds.
   Add `OPENSPINE_SOAK_HEAP_MAX_KIB=0` to require zero live byte growth.
   Record every PID's retained bytes and allocation count separately from RSS.
   A passing RSS gate cannot override a failed heap gate. Never restart
   workers or evict live caches to pass either gate. Only the active
   PNG prefix is valid. Treat published engine pixel buffers as read-only.
   Keep the separate Wang 1.1.0 distribution gate a6eaeb61 for installers.
   Windows x64 and macOS arm64 use the typed CPU window. Run desktop-check
   on the installed binary and check both painted frame receipts. Historical CGL, setup and hosted runs cannot qualify this build.
2. Visual only, including tools, experiments and tests. No audio features,
   event sound paths, devices or sound tracks. Reject such imports explicitly.
   Use only WangImage and WangAV visual APIs or existing bounded Wang adapters.
   Never probe or run host media tools, even as an independent verifier.
   Run VisualOnly and VisualMedia for pixels, timing and refusal behavior.
3. For still conversion use convert-image. For short skeleton samples use
   export-media. For workspaces use export-workspace. For the separate scene
   cursor see [Media](../../../tools/typed-preview/profiles/Media/README.md).
   All write new outputs. Generate synthetic PNGs via tools/FixturePng.wang.
4. Follow [transaction rules](../../../docs/AgentBatch.md). Match the current
   parent and world angle for rotate-bone-world. Inspect indexed stores by GUID,
   use one writer and the outer plan digest, then export by the published root.
   A bounded one-row pilot does not qualify general multi-page authoring.
5. Test the affected Wang files first. Freeze one exact stage for the final VM
   and native passes. Record target, lock, compiler, positive and negative
   checks, scope and open gates. Keep local delivery and checksums only.

6. For distribution use [wang-pc-installer](../../../docs/WindowsDistribution.md)
   from the isolated v3 lock. Run PlanWindows for an existing verified x64
   build, BuildWindowsMsi for the MSI, or BuildMacDmg for the Apple ARM64 editor. Never use a dry-run plan
   to authorize a write to a real installation. Verify every published byte.
   The Mac image contains 16 payload members plus the CodeResources seal.
   Keep the original linker output immutable. Verify with codesign --strict
   before and after copying, then reject a modified resource in a disposable
   copy. A local ad hoc seal supplies no publisher identity or notarization.
   Ship only the NTFS-tested Windows MSI. Cross-host PE digests may differ.

## Multiple projects, live editing and inspection

- Use [one window per SPX](../../../docs/EditorExport.md). From the common working root, review `export-settings` and [relative stems](../../../docs/HotConfig.md) before writing any engine files. Never target the same stem from different sources. Preview edits publishes unsaved work to disk with per-window consent. Keep it off for release assets. Check the [commit marker](../../../docs/HotPublish.md) and test [independent engine subscriptions](../../../docs/EngineReload.md).
- For [linked PSD](../../../docs/PsdSync.md), use `import-psd-linked Art/Kite.psd Source/Kite 64` for a fresh directory. For a previous import, compare the original PSD and layer PNGs before `link-psd`. Keep `.spx.psd.json` with the editable sources, check `psd-status`, and edit only the PSD for linked layers. Never regenerate a tuned rig to fix a conflict. Review [binding changes](../../../docs/PsdRig.md) before syncing. Stable layer IDs permit additions, moves and resizes. Removal keeps a transparent texture and the original binding. Save drafts and close collaboration before structural updates. Check the accepted SPX digest, affected IDs, changes to opacity or visibility and manual edits to managed PNGs. Test PsdIncremental, PsdSync, PsdRig and PsdWatch as affected.
- Pick a [packed page limit](../../../docs/AtlasPack.md) such as `configure-export Source/Kite/Project.spx packed-2048 both ../../Game/Kite`. Measure `packedSourceDecodes`, `packedPageEncodes`, draw runs, switches and decoded bytes. A bone edit with warm pages should reuse them. Reserve the native square probe for boundary changes and report whether inputs were identical or distinct. An 8192² RGBA8 page consumes 256 MiB alone. Keep unmodified ordinary PNG limits. Test HotPack and HotPacked for packing changes, then [verify two projects](../../../docs/VerifyPsd.md) when the shared chain changes.
- Opt into [atlas and PNG pages](../../../docs/HotAtlas.md) with `configure-export Art/Hero.spx assets both ../Game/Hero` or use `assets-on` with existing targets. Check references and working root first. Use `skeleton` with externally managed atlases. Never write to generated pages directly. Check v2 page and atlas digests even if the SPX digest is unchanged. Edit the SPX-referenced PNGs for pixel updates. A desktop preview or a live host owns the current in-memory revision.
- When changing background packing, run EditorBackground and the affected HotInputs, HotPatch or HotPacked groups. Use the [two-project check](../../../docs/VerifyAsync.md) for concurrent publishing and BlackEngine row reuse. Set `OPENSPINE_PACK_TRACE=1` on the watcher and relay to separate worker and reader timings. Reserve the [4096/8192 illustration probe](../../../docs/HotArtProbe.md) for changes to the large-page path. Record cold, patch, bone-only and process memory separately. The cache budget excludes allocator retention and transient buffers.
- For repeated swaps use [Watch.sh or Watch.ps1](../../../docs/HotConfig.md#持续换图) to run one `watch-exports` process. Reserve `watch-exports-window` for an explicit one-shot diagnostic that exits with status 75 after draining. Never relaunch a publisher during a memory test.
- Run affected HotInputs tests and [VerifySoak](../../../docs/VerifySoak.md) with a small page first. Use VerifyWindow for distinct paintings. Keep all publisher and engine PIDs fixed, validate every generation and compare middle and final RSS windows per PID. Report fresh edits separately from `revisionReused` hits and estimated budgets separately from measured RSS.
- For [asset acceptance](../../../docs/VerifyAssets.md), scope validation to HotInputs and HotExport for dependency changes, HotPublish and HotAtlas for layout or output changes, EditorWatch for preview ownership. Use VerifyAssets.sh for independent projects and VerifyEditors.sh for shared source art. Compare file identities as well as bytes, engine generations, visible texture sampling and rejection of broken inputs.
- For concurrent changes to one document use [session-host](../../../docs/SharedSession.md) and [review](../../../docs/EditorLive.md). Keep descriptors private. Verify version, plan hash and request ID. On conflict refresh the snapshot before planning again. Check exportError separately from a successful revision.
- Import [PSD pixels](../../../docs/PsdLayers.md) into a new folder. For [Cubism](../../../docs/CubismModel.md) bind the package digest and verify the [MOC3](../../../docs/Moc3.md) selection. Require explicit localOnly when discarding a parent deformer or mask.
- Distinguish [Metal readback](../../../docs/GpuObservation.md), [WebGPU mesh inspection](../../../docs/WebGpuObservation.md) and CPU desktop window output. Keep original art and test with synthetic fixtures.

## Agent mesh and parameter edits

Read [Agent modeling](../../../docs/AgentModeling.md) and
[batch fields](../../../docs/AgentBatch.md). Start with query-meshes, then
page only the needed vertices or query-triangles against the same sourceSha256.
Inspect observe-mesh at the target pose before editing. Recheck the texture
separately. Keep mesh IDs stable. Bind and paint before baking shapes.
Use the adjacent .spx.agent.json for manual desktop review or plan-batch
and apply-batch for a new sibling file. Never auto-approve a changed digest.
Test only the affected modules and the relevant transaction or export path.
For a shape key change compare sampled positions, not just a count of keys.

## Editable Spine handoff

Follow the [project guide](../../../docs/SpineProject.md). Use CWANG=0 without
the official editor or its CLI. Inspect a supported source .spine and bind
the new equal-width animation name to its payload digest. For inline 4.3.00
mesh edits, inspect the slot and boneRefs, then use edit-spine-mesh with
a digest-bound JSON patch. Run SpineProjectMesh.test.wang. Verify untouched
bytes and keep relative images. SPX, SVG and particle sources stay editable.
Use --prepare for 4.3 JSON and loose images. Test with VerifySpine43.sh.
Report synthetic records separately from verified native project samples.
Never present import data as a newly authored .spine.

## Atelier game delivery

For a generated Creature.spx follow [Spine delivery](../../../docs/SpineDelivery.md).
Spine43.sh publishes one JSON or portable binary plus its atlas pages.
Keep lighting optional and use --bake-fx only for fixed attachment playback.
VerifyBlackEngine.sh is a separate CPU consumer with its own pinned compiler
and v2 graph. Do not merge its dependencies into the application.

## Schema and editing reference

- Follow root `AGENTS.md`: ordinary builds/checks/tests/CI/packaging for runtime, Release and Dev explicitly set `CWANG=0`; never rely on a user external C/C++ toolchain, SDK/env or silently fall back to `CWANG=1`. All first-party Wang libraries (including optional TLS/HTTP2/HTTP3) must finally work in mode0; mode1 is only for explicit user-supplied foreign C ABI/external providers. Temporary external archives are migration evidence only. Do not relabel historical hosted native receipts as stock.
- Use the repository's exact `wang.lock` and PascalCase/const-capable canonical Wang compiler. Start with `PLAN.md` for current production status, `README.md` for CLI forms, `docs/Editor.md` for actual native editor evidence. Consult `runtime/src/Project.wang`, `src/Edit.wang` and `src/Main.wang` for exact schema or verb semantics, rather than inventing fields.
- The native deterministic `.spx` format is SPX/1–32 (Gamma default, SPX/32 Linear); original-editor JSON also uses the extension but is **not** the same format. Run `wang run src/Main.wang -- inventory-editor-project ORIGINAL.spx` on a suspected original JSON project, or `wang run src/Main.wang -- inspect NATIVE.spx` on a native project. Read-only inspection must not modify source, companion or existing output. Static SPX/7 attachment order uses exact stable IDs (inspect-draw-order, set-draw-order, move-draw-order, reset-draw-order); do not infer render precedence from storage arrays, and animated SPX/12 keys (set-draw-key, move-draw-key, remove-draw-key, inspect-draw-at) are exact held full permutations; source drawOrder offsets only supported slot subset, no folder/mixing. SPX/8 per-ID PNG atlas rectangles have exact nonrotated integer bounds (set-atlas-rect / inspect-atlas-rects / remove-atlas-rect); changing asset paths requires explicit crop removal. Actual PNG preview checks bounds; do not infer packing is available. Conventional 4.3 text atlas read-only inspect-atlas and bind-atlas-region are explicit unique-name binding only; SPX/23 supports bounded 0/90/180/270 rotation and trim offsets/original dimensions, actual shared packed UV geometry before world clipping. No source write, PMA/repeat/index binding, or sampler transfer. Runtime Surface UVs already packed crop-local; do not rotate twice. Transformed frame Inspector metadata read-only, clear/rebind explicitly (Undo retains entire frame). Atlas path is relative to OUTPUT. Selected PNG budget: 8 MiB encoded via explicit bounded-large file read (default Wang API remains 1 MiB), ≤4096 per dimension and ≤64 MiB RGBA decoded; one selected texture. Do not replace the bounded read with an unbounded workaround. Native SPX/9 cubic channels (set-curve, inspect-curves, remove-curve) use exact adjacent key identities, normalized time/absolute value handles, no step conflict; original 4.3 sampled runtime interpolation is distinct and preserved as SPX/10 for explicit supported translate/rotate imports; inspect-curves labels spine43-sampled. Explicit native conversion or removal is required before implicit endpoint/handle edits, and mixed union splits refuse conversion. SPX/11 gameplay events use exact occurrence IDs, inherited masked payload bits (int1/float2/text4), inspect-events/set-event-definition/set-event-key/events-between. Forward (from,to], initial -1 includes zero, wraps ≤4, no reverse/audio/multi-track claim; do not dispatch on seek. SPX/13 logical slot groups have IDs distinct from member geometry; set-slot-group/set-attachment-key/inspect-visible, empty active hides. Group members remain contiguous in every order and move as block. Do not delete or split grouped geometry or drop switch keys; source default-skin alternate rigid regions and slots/attachment keys now map into SPX/13, deterministic alternate IDs and actual logical group rows. Use exact group IDs; null/missing hides, explicit empty source name rejects. Bounded original default-skin mesh conversion accepts path/uvs/triangles/vertices (unweighted or 1–4 distinct positive bone influences, exact normalized six-decimal units), mixed region/mesh order and discrete alternatives; preserves hull/edges/size metadata in SPX/14; rejects nonunit totals, linked mesh, unsupported skin-required constraints, unsupported tint/curve variants and other unsupported attachment fields. No source renderer bit equality claim.
- For native edits, choose explicit source/new staging output then `validate`, `inspect` or `evaluate`; use the exact verb argument order from README/Main. Native edit/save permits explicit output replacement, so avoid accidental source edits. Original JSON migration verbs `import-editor-project`, `import-editor-member`, `select-editor-skeleton`, `snapshot-editor-project` use new-only atomic output; reject unsupported semantics rather than silently dropping data. A snapshot preserves raw bounded source and companion payloads, not a live editable author-state migration.
- SPX/18 named multi-skin variant tables: stable skin/slot/placeholder/geometry IDs, exact override then default fallback or hidden, explicit skin-specific deform targets. inspect-skins/inspect-skin-keys/set-active-skin/set-skin-setup/set-skin-key/remove-skin-key/inspect-visible-skin. Use placeholder ID (not variant geometry) for managed slot keys; old geometry switch API rejects managed slots. Skin selection undoable and actual Skins tree/timeline controls; native enable/add/clone/rename/delete, add slot/placeholder, bind/clone/remove variant are explicit guarded CLI commands; Skins Clone and Slots override actions are Undo-able. Preserve independent geometry identity and shared asset GUID, do not delete referenced/default/active/last or deformed variants. No skin-required constraints/linked/multitrack claims.
- SPX/17 opt-in persistent asset catalog: enable-asset-catalog, inspect/resolve-assets (resolve-asset exact GUID), register-asset, plan-asset-refactor (read-only), rename-asset-reference (metadata-only exact revision/old path guard). Keep asset GUID distinct from attachment ID, path and ordinal; same atlas may share one GUID across attachments. Do not infer real filesystem move. Images tab after explicit catalog enable exposes `asset:<guid>` and `assetRef:<attachmentId>` semantic rows, stable filtering/reveal/selection. Guarded refactor modal supports bounded typed relative-path field in Dev only; Apply updates metadata, Undo exact. Dev-only synthetic --asset-fixture is for isolated package testing; Release rejects. Use actual VerifyEditorAssetBrowserDev.py on packaged artifact, no real project paths.
- SPX/15 mesh deform tracks: set/remove/inspect-deform-key; exact canonical local pairs, mode0 native additive float64, mode1 original unweighted absolute float32, mode2 original weighted offsets float32; source sparse remap follows original influence order. Linear/stepped plus SPX/16 bounded source sampled cubic progress (inspect/set/remove-deform-curve, exact raw endpoint controls, explicit linearize; no implicit splitting or endpoint removal). Topology/weight/geometry edits require removal of deform keys, no silent remap. Animation selected active mesh Inspector and stable timeline key IDs support Undo.
- SPX/14 mesh metadata: validated exact presence, hull, edge scale (direct or doubled with raw order), optional width/height, inspect/set/clear-mesh-metadata. Topology modifications require explicit clear; Setup overlay and metadata Clear Undo are actual, not auto triangulation.
- Native mesh authoring: new-mesh-triangle, set-vertex-weights (1–4 distinct bone names, exact positive units total 1,000,000), set-mesh-vertex, append-mesh-vertex, set-mesh-triangle, remove-mesh-triangle, remove-mesh-vertex (unreferenced only, explicit index remap). Inspector supports geometry and weight transfers with Undo. Do not infer automatic topology or unrestricted original mesh/deform import.
- Native skeletal model bounds include 256 parent-first bones, bounded clips/keys and finite transforms. Region and weighted mesh IDs are persistent in the model; bone unique names are tree identities within the session, not persistent GUIDs across rename. Keep relative asset paths checked; no absolute/traversal paths or automatic remote asset loads. PNG previews are selected, bounded, sandboxed; no general atlas or imported sidecar editing fidelity claim.
- Use `wang check src/EditorMain.wang` for strict editor type/ownership, `wang test tests/File.test.wang --strict -j 1` and `--native` for affected small groups. Ordinary Release entry `src/EditorMain.wang` intentionally rejects debug capture/agent/instance flags. Use [profile workflow](../../../profiles/README.md) from the repository for separate Dev/Release ordinary-package builds, the exact `profiles/GuiDevTool.json` pinned supervisor, and the bounded Dev loopback inspect/query/children/action/capture/stop API (explicit visible role/parent/ordinal and typed non-sensitive search, timeline microseconds, snap toggle; use `capture --verified` and exact generation/frame/fingerprint, no physical-input claim). Dev v3 typed installed scope requires an ordinary staged package (not direct-file check/build); root/Release v2 share the same GUI/style pins. Never use Dev on a real project without explicit isolated data copy; do not send tokens in argv/logs. Release negative verification is `tools/VerifyReleaseBoundary.py`. Use `tools/VerifyOpenSpine.py` only for the frozen final comprehensive local gate. Full regression is a separate final gate; do not repeatedly rebuild all platforms or use GitHub Actions for incremental work. Native editor probes use the exact dependency pin with `wang build tests/EditorWorkspaceWindowProbe.wang -o build/WorkspaceProbe` and run the executable on original synthetic `examples/ClockworkBirdMeshPreview.spx` with three explicit BMP capture paths. Inspect actual frame output and clearly distinguish real framebuffer/registered-target evidence from physical OS input, capture focus, cross-platform or full production sign-off.
- Preserve the Modeling/Animation workspace and stable semantic hit IDs when changing UI. Use the pinned shared Apple-inspired theme library for chrome, exact-ID segments and fields; do not introduce private Apple assets or hardcoded duplicated palettes. Glass draws must follow underlying scene/header backplates, share one immutable snapshot and never stack material on material. Use explicit sampled/fallback and masked/opaque-caption evidence; preserve CGL texture parity; Metal texture color parity is a separate open gate. `Editor.wang` owns native rendering/Action routing; `EditorState.wang` owns mutable editor state and single-transaction history. Dopesheet drag previews must never touch the persisted model until validated release; invalid collision/lost focus/cancel leaves bytes and history unchanged. Dock/camera/search state is session view state. Visual tests use actual rendered synthetic content, not private source assets or fabricated screenshots.
- Use bounded temporary scratch under ignored `build/` only, clean your own artifacts/processes after probes, preserve reusable dependency/compiler caches and unrelated user project processes. Update the evidence/plans and this skill when a verified contract changes; commit stable increments to the assigned branch, only push when authorized.

- Explicit `gui_dev.py dev ... --offscreen` uses actual bounded native no-window M4 Metal or Windows DX12. Windows Dev refuses the visible/default launch; private NTFS owner-DACL token self-check is mandatory. Use exact frozen compiler/pins and `tools/VerifyEditorSupervisor.py ... --offscreen` on Mac or `tools/VerifyWindowsOffscreenDev.ps1` against reviewed app-mode PE hashes on native Windows. Actual Win cross-linked app-mode dual-instance semantics and frame receipts passed; current-compiler Windows host rebuild, visible editor and physical input remain separate. Never pass tokens in argv, open actual user projects or delete other project data.

- SPX/19 tint: inspect-tints/inspect-tint-keys/evaluate-tint, set-tint/clear-tint, set-tint-key/remove-tint-key. Slot kind0 independent geometry, kind1 logical group, kind2 static attachment. Key mask1 RGB, 2 alpha, 3 RGBA; unused channels zero; no full+partial track overlap. Setup and source linear/stepped keys retain exact source float32 endpoints and float64 interpolation. Unsupported source cubic tint/dark/two-color/nonnormal blend refuse. Texture opacity multiplies once; Inspector and exact keys Undo.

- SPX/20 normal-inheritance affine scale: `set-bone-scale`, `set-scale-key`/`remove-scale-key`, `inspect-bone-scales`, `inspect-scale-keys`, `evaluate-matrix INPUT CLIP_OR_- TIME` (setup `- 0`). Independent x/y, native absolute vs source float32 setup-relative multiplier, outgoing linear/step. Signed scale and reflected textures, weighted local offsets, true inverse bind; zero scale renders but singular inverse bind refuses. SPX/21 adds authored normal shear; nonnormal inheritance, sampled cubic scale and affine+rigid IK refuse. Preserve old wire and do not guess a rotation-only approximation.

- Scene Textures toolbar: explicit opt-in, project-relative active PNG refs only, GUID/path dedup and separate crop/tint. 16 resident slots/64 MiB decoded RGBA accounting, at most 2 bounded admissions/frame, visible metadata invalidation + explicit Refresh for same-size/same-mtime edits, inactive LRU, clear/solo/reload/shutdown release; unsupported/missing/budget/crop fallbacks solid. Preview stage hides editing overlays. Dev context includes texture revision, requested/admitted/ready/pending/bytes/fault. No directory scan, no asset file mutation, no unbounded reads, DX12 projected path refused.

- SPX/21 normal local shear: set-bone-shear, set-shear-key/remove-shear-key, inspect-bone-shears/inspect-shear-keys; degrees, native absolute or original f32 relative additive source keys, outgoing linear/step, exact matrix columns combine signed scale and shear. Setup zero/zero clears; singular inverse-bind refuses; other inheritance, cubic shear and affine+IK refuse. Shear Inspector/timeline/Undo.

- SPX/22 `set-clipping INPUT OUTPUT ID NAME BONE END_KIND END_ID_OR_- COLOR_OR_- BEFORE_ID_OR_- X Y ...`, `inspect-clipping`, `remove-clipping`. One separate non-asset convex 3–64-point unweighted mask; end kind0 skeleton,1 independent geometry,2 logical group. End checked after full logical slot even hidden. New insert before exact ID, existing edit `-`; use draw-order move separately. UV/straight-alpha CPU clip; degenerate transformed mask hides all. Tree semantic `clipMask:<id>`, vertex/create/remove controls and Undo. Weighted/concave/inverse/nested/animated/variant clipping unsupported, reject rather than silently flatten.

- For a game runtime derivative, consult `runtime/README.md`; use separate new-only `export-runtime` / `export-resources` and match payload SHA. Independent bounded CPU runtime package; no GUI dependency or GPU/engine claim. The editor shares the evaluator and geometry under `runtime/src`.

- For multi-operation edits use `plan-batch` and `apply-batch` as documented in `docs/AgentBatch.md`. Exact raw source/batch/result SHA and reviewed plan, ≤64 ops, same-directory new output. No partial state, arbitrary shell/file move or implicit legacy conversion.

- In isolated Dev inspect exact canonical model SHA, use StageAgentBatch.py to the current supervisor status.run root fixed private request, then registered devBatchReview (full report), devBatchApply or devBatchCancel using exact generation/frame/fingerprint. Apply rereads/revalidates model and request and makes one Undo; no implicit Save. Never send an arbitrary filesystem path via the inspector. POSIX helper/native Mac proven, not Windows batch acceptance.

- Mesh stage: actual selected visible mesh setup handles support vertex drag and Paint weights mode, registered `paintMode`, `paintBonePrev/Next`, `paintRadius-/+`, `paintStrength-/+`, `paintErase`. Swept pointer brush uses deterministic maximum falloff per vertex, exact integer 1–4 positive normalized influences, setup-world position/UV/topology preservation, preview only then one Undo/Redo or cancel. Deform/hidden/singular/stale invalid refuse; fifth and last influence are not silently dropped. Dev context exposes configuration, but semantic activation does not inject physical pointer strokes; use reviewed Agent batch for scripted edits.

- SPX/24: `inspect-ik`, `set-ik`, `remove-ik` exact stable ID. 2–32 disjoint static rigid two-bone chains, old single constraint wire unchanged; shared/ancestor-coupled and affine IK refuse. Constraints tree `ikSelect:<id>`, viewport `ikTarget:<id>`, per-chain Inspector. Setup pointer drag preview uses common solver without stored model mutation, target release one Undo/Redo, cancelled/stale interaction leaves bytes. Semantic action selects only, not remote pointer movement. Runtime 1.3.0 required for SPX/24.

- SPX/25: `set-ik-mix` setup 0..1; `set-ik-key/inspect-ik-keys/remove-ik-key` exact Clip/constraint ID/x|y|mix/time, linear/stepped. Setup before first, hold-last; mix0 authored FK, mix1 legacy IK, partial local-angle length preservation; runtime crossfade target/mix sampled before solve. Selected constraint Dopesheet `ikKey:<clip>:<id>:<channel>:<timehex>`, Inspector `ikChannelX/Y/Mix`, `ikKeySet/Step/Remove`, `ikMix-/+`. Actual runtime 1.4.0 required for SPX/25; native world target, no original target-bone/stretch/softness/coupled ordering claims.

- SPX/26: `bind-ik-target INPUT OUTPUT ID BONE`, `inspect-ik-targets INPUT`, `unbind-ik-target INPUT OUTPUT ID`. A target bone cannot be within any constrained root's branch or coexist with world X/Y key tracks; unbind retains setup-world location. Inspector `ikTargetPrev/Next`, `ikTargetBind/Unbind`, Dev state `ikTargetBone/ikTargetCandidate`; bound crosshair/world values read-only, animate the actual bone, mix keyable. Source explicit4.3 independent rigid two-bone setup through `constraints[]` accepts default full or exact FK0, true source child bend→native -1, false→+1; unsupported flags/partial mix/constraint animation/coupled targets reject. Runtime1.5.0+; no original full visual/solver equivalence.

- SPX/27: explicit `enable-bone-guids`, `inspect-bone-guids`, `resolve-bone-guid`, `rename-bone-guid INPUT OUTPUT GUID OLD_NAME NEW_NAME`, `reorder-bones INPUT OUTPUT GUID...` complete exact parent-first permutation. Namespace/serial deterministic project lineage, identical snapshots intentionally share, no random/global GUID claim. Rename preserves identity, reorder all indexes including influence/deform pairs. Runtime1.6.0+ `BonePose.Guid` and manifest parentGuid. Native GUID-mode `boneGuid:<guid>`, `timelineBoneGuid:<guid>`, key IDs include clip/GUID/time hex. `enableBoneGuids`, `boneRename` scoped typed modal `assetDraft` in mode5, `boneSiblingEarlier/Later`; selectedBoneGuid stable. Agent batch `rename-bone-guid`, `reorder-bones`, optional exact alternative boneGuid/parentGuid for transforms/keys. Never silently migrate legacy or use stale numeric aliases.
- SPX/28 source sampled tint curves: `inspect-tint-curves INPUT` lists clip, kind, target, mask, exact start/end identity, raw start/end and six scalars per channel (raw endpoint pair, four absolute controls). Explicit `remove-tint-curve INPUT OUTPUT CLIP KIND ID START MASK` converts the outgoing sampled interval to its existing linear endpoints; endpoint edits/splits otherwise reject. The Inspector's Sampled → Linear action is one Undo. Runtime 1.7.0 consumes the same sampled data.
- Native Graph direct handles: select exact bone key and native Ease. Pointer-only `curveHandle:<clip>:<graph-key-id>:<channel>:<1|2>` registered when both endpoints visible; typed Dev does not pretend click is a drag. Agents use exact `set-curve` or reviewed `set-curve` batch (all four scalar controls). Imported sampled handles require explicit native conversion first. Preview immutable, one Undo on release, stale/capture/focus/Esc cancels.
- Non-bone Dopesheet retiming: `inspect-track-keys INPUT` emits the same exact native marker IDs (event, draw, attachment, skin, tint, scale, shear, deform, IK) with clip/time/source-f32; `move-track-key INPUT OUTPUT KEY_ID NEW_TIME` or reviewed `move-track-key` batch with exact `id` and `to`/ `toHex`. Destination normalized for source-mode keys; co-timed events legal, other same-track collisions reject; sampled adjacency must survive unchanged so endpoints/split insertion refuse until explicit conversion. Native ghost preview immutable, one Undo/release and stale/focus/capture/resize/Esc cancellation. Agent uses exact batch, not fake physical drag.
- Simultaneous one-clip selection up to 64 keys: `inspect-track-keys` includes exact `boneTrack:<clip>:<bone identity>:<time hex>` and nine nonbone marker IDs; CLI `translate-track-keys INPUT OUTPUT DELTA KEY_ID...` (signed decimal or `hex:<16 lowercase float64 hex>`), reviewed batch `translate-track-keys` with exact `ids` and mutually exclusive `delta`/ `deltaHex`. Uniform final-time plan checks selected+stationary collisions together, supports selected vacated destination, keeps distinct co-timed events, remaps native cubic endpoints and rejects sampled source endpoints/splits. Native Multi → select markers → Move N → drag selected anchor gives immutable ghosts and one Undo. Translated IDs retained; exact Agent batch is preferable to fake drag. No ripple/clipboard/multi-clip promise.
- Portable clipboard: Multi selection → Copy N → target clip/cursor → Paste at cursor (one Undo, copied selection retained). CLI `copy-track-keys INPUT NEW_PACKET.json KEY_ID...`, `paste-track-keys INPUT NEW_OUTPUT.spx CLIP ANCHOR_OR_hex:FLOAT64 PACKET.json` both exclusive new-only writes. Bounded schema `openspine-key-clipboard/v1` ≤64 keys/32KiB; exact source ID, relative hex times/typed payload, setup SHA compatibility (GUID display rename compatible, no arbitrary cross-rig mapping), complete native cubic pair or explicit removal/convert, sampled source endpoint/split reject, same-track collision never overwrite, deterministic fresh stable event occurrence IDs. Reviewed batch `paste-track-keys` with clip, anchor/anchorHex, exact packet JSON string. Internal clipboard never accesses OS clipboard or exposes contents via Dev context. No embedded setup rows/assets/private source metadata.

- World-preserving setup reparent: `reparent-bone-world INPUT OUTPUT GUID OLD_PARENT_GUID_OR_- NEW_PARENT_GUID_OR_-`; reviewed batch `{"op":"reparent-bone-world","guid":...,"oldParentGuid":...,"newParentGuid":...}` uses exact current identity. Native `worldParentPrev/Next/Apply` previews a candidate before one Undo. Rigid GUID model only; rejects affine/IK and moved/old/new ancestor transform keys or cycles; never silently falls back to parent-local. Animated descendants and weighted/deform remaps remain supported.

- Direct setup world translation: `move-bone-world INPUT OUTPUT GUID PARENT_GUID_OR_- X Y` (signed decimal or exact `hex:<16 float64 hex digits>`). Reviewed batch `{"op":"move-bone-world","guid":...,"parentGuid":...,"xHex":...,"yHex":...}`; exact source SHA and plan review required. Native `boneMove:<guid>` is registered pointer-only, not activatable; Agent uses batch. One Undo, immutable candidate and frozen camera, rigid unconstrained setup only; affine/IK or animated moved bone/ancestor refused.

- Verified local image import: `verify-local-png INPUT RELATIVE_PNG` yields exact raw SHA-256 + dimensions. `copy-local-png INPUT SOURCE_RELATIVE NEW_RELATIVE EXPECTED_SHA256` new-only binary publication, separate from `attach-local-png INPUT NEW_OUTPUT RELATIVE_PNG EXPECTED_SHA256 ASSET_GUID REVISION BONE_GUID REGION_ID` new-only same-folder SPX. Strict consecutive-IDAT RGBA8 bounded CRC/deflate/scanline decode; no absolute, traversal or redirect, no directory scan, no overwrite/deletion. Native Images `assetAttachVerified` → typed `assetDraft` → `assetInspect` → reviewed `assetCommit`, exact selected bone/current revision/digest; asset GUID reuse and metadata-only one Undo/Redo. Old permissive reference editor and preview are distinct; no external file chooser or joint file/model transaction.

- Independent stock0 typed editor proof: `tools/typed-preview/RunEditor.ps1 -Compiler <absolute wang> -Font <exact OFL NotoSansSC-Regular.ttf>` with explicit CWANG=0, separate exact profile manifest/lock and bounded private staged source, no legacy editor changes. Shared `PrepareCanvas` runtime scene + owned layers; actual 800×480 CPU/WGCP, stable boneGuid/asset/rename/Undo/Redo hits, exact source/view stamp, synthetic WGIE local draft; review exact SourceSha/ResultSha/PlanSha then single raw name splice preserving other metadata, new-only scratch output, actual Undo/Redo and scene/ROI exact. No physical IME, visible window or full original parity. [Receipt](../../../tools/typed-preview/README.md#independent-typed-editor-profile-actual-cpu-workflow).

- Independent typed animation acceptance uses `tools/typed-preview/RunEditor.ps1 ... -Animation`, exact lock, optional `-InstallExact` first setup. Modeling/Animation, stable clip-name SHA (not GUID), exact finite Scrub/actual timeline physical hit, Play/Pause and bounded explicit owner delta1..1,000,000µs; half-open wrap no gameplay dispatch, no project mutation. Actual native32d6ff2f eight CPU/WGCP frames direct runtime sampled scene match, playhead pixels, stale/out-of-range rejected, setup viewport restored. Adjacent rename goldens exact; no physical input/visible host. [Receipt](../../../tools/typed-preview/README.md#actual-typed-animation-tab-clip-selection-scrub-and-owner-tick-playback).

- Independent Mac stock0 typed Dev: `tools/typed-preview/RunTypedEditorDev.py --compiler ... --font ... --gui-tool <verified script>` explicit bounded offscreen synthetic session, token private, separate profile/lock, actual existing GUI protocol. `TypedEditorDevClient.py --gui-tool ... --session-root <printed root> inspect/query/action/capture/close`; use exact fresh frame/fingerprint and stable semantic ID/ordinal, typed set-text draft, Review returns exact plan/result, Apply only after reviewed frame; fixed private save-copy new-only, Undo/Redo, timeline integer microseconds, verified actual CPU BMP. `VerifyTypedEditorDev.py` actual native two-instance + paired Release inspector absent/debug flag refusal and golden normal path. Mac scope only, no Windows raw ACL fallback, visible/native input, user documents or secret output. [Receipt](../../../tools/typed-preview/README.md#separate-stock0-typed-dev-profile-and-external-agent-cli).

- Independent actual typed PNG editor: `tools/typed-preview/VerifyEditorAssets.py --compiler <absolute wang> --font <exact NotoSansSC-Regular.ttf>`; explicit CWANG=0 exact existing Editor lock, bounded synthetic temporary assets, strict GUID/path/encoded digest manifest and actual crop admission with existing compressed RGBA8 decoder. Actual full-vs-dirty CPU pixels prove texture/animation reuse, not general opening or visible host; no real user asset scan/permission grants/placeholder/rewrite. [Receipt](../../../tools/typed-preview/README.md#actual-digest-pinned-png-assets-in-the-typed-editor).

- Explicit typed project snapshot: `--project-manifest-sha <raw SHA256>` in native Dev/Release; fixed private `data/Document.spx`, `data/ProjectManifest.tsv`, `data/Assets/<canonical path>`, exact font. Canonical manifest `OPENSPINE-TYPED-PROJECT/1`, source SHA line, one GUID/path/encoded SHA row per actual resource. Optional maintainer `RunTypedEditorDev.py --snapshot-root <explicit canonical absolute source> --manifest-sha <exact>` uses held nofollow bounded regular inputs, new-only private staging; no discovery/grants. Normal Release produces fixed new-only offscreen Preview.rgba, no agent. Dev input manifest identity remains after reviewed rename/save-copy, reopen edited source with new manifest. Actual paired native `VerifyTypedProject.py` current corrected stock0 compiler09803fa8, stable ids and capture, exact 7 negatives per profile; previous synthetic mode retained. Bounded static geometry/rigid subset only; no private assets, native visible window/IME or universal parity. [Receipt](../../../tools/typed-preview/README.md#explicit-staged-real-project-in-both-stock0-dev-and-release).

- Explicit typed rigid-key retime: Animation actual stable `key:<clip-name-sha>:<bone-guid>:<raw-time-hex>` marker (dense hit overlap uses Prev/Next); set `key-time:<key-id>` integer µs, preview ghost/actual runtime pose without source edit, `agent:review-key` exact plan/result then current `agent:apply-key`, or Cancel. Same-bone collision/out-of-range/stale refused; distinct-bone co-time valid. Time-token-only exact source splice, one Undo, stable occurrence rebind, new-only save-copy. `VerifyTypedKeyRetime.py` exact stock0 actual native, prior Release golden; scope rigid subset, no physical pointer/Pinyin or broad curve parity; use fresh protocol stamps. All Wang types top-level, never inner/nested. [Receipt](../../../tools/typed-preview/README.md#explicit-typed-editor-rigid-key-retime-authoring).

- Explicit typed rigid key values: actual selected key `H=SHA256("openspine-typed-key-control/1:"+exact-key-id)`; `key-value:<x|y|rotation>:<H>` semantic set-value signed integer milliunits/millidegrees, `key-step:<axis>:<plus|minus>:<H>` actual ±1 button. Bounds position ±10,000 units/rotation ±36,000°, exact existing milli-grid only; non-grid read-only. One-axis immutable candidate pose draft, exact reviewed `openspine-typed-key-value/1` plan and current Apply/Cancel, raw value token-only commit/one Undo with same key identity/time, source/manifest untouched, fixed new-only save. `VerifyTypedKeyRetime.py --values` real native stock0 paired alongside prior retime/Release golden; not arbitrary source curves/physical GUI. [Receipt](../../../tools/typed-preview/README.md#exact-selected-rigid-key-x--y--rotation-value-authoring).

- Runtime 1.8.0 `Rig.SampleLocalTransform(clip,time,boneGuid)` returns exact canonical sampled local X/Y/rotation and preceding raw outgoing step mask, owned and checked; empty clip only setup time0; not world inverse or post-FK/IK affine matrix and not permission to split source cubic tracks. [Actual VM/native receipt](../../../runtime/README.md#exact-sampled-local-transform-channels-runtime-180).

- Explicit typed structural key edits: Animation select stable bone + exact µs playhead, `keyInsert` samples canonical local X/Y/R and previous outgoing step mask using exact runtime1.8.0; `keyRemove` selected exact occurrence. Green insert/red remove draft and actual candidate, current `agent:review-key`/Apply or Cancel, one Undo and exact range splice; same-bone collision/off-grid/unsupported curves refuse, co-time distinct bones valid, last bone key removal supported. `VerifyTypedKeyRetime.py --values --structure` scoped actual stock0 paired, prior retime/value/Release golden; exact updated Editor/Dev locks and proof [here](../../../tools/typed-preview/README.md#canonical-sampled-key-insertion-and-exact-occurrence-removal). Current 1MiB/64-key fixture transitional, follow [indexed storage design](../../../docs/TypedProjectStorage.md), no huge real test allocations.
- Independent Wang storage package `storage/src/{Manifest,Store}.wang` (package `openspine_storage`): run `wang check storage/src/Store.wang` and `wang test tests/Storage.test.wang --strict -j 1`. Canonical `OPENSPINE-STORAGE-MANIFEST/1` indexes (chunks/assets by GUID+revision/stable IDs), content-addressed SHA-256 pages with bounded cache, piece-table chunks with checked 64-bit offsets and sparse holes, optimistic generation+content-root `Publish` via immutable manifest/journal/atomic HEAD, injectable fault stages and `Pending`/`Recover`, `PlanEdit` replace/remove/insert with stale token/neighbor rejection and canonical SPX validation, bounded inverse-delta `History`/`Undo`/`Redo`, protected `Collect` GC, bounded streaming `ExportChunk`. Content root excludes generation/parent; undo replay verifies against current content root and updates history roots. Draft builders poison on invalid call. Storage is independent and not yet wired into typed editor/runtime; no production-scale or native claim.
- PSD and baking use inspect-psd, import-psd, bake-clip and bake-all. Keep outputs new-only. See Psd, VisualMedia and BatchExport tests.
- Batch bake frame-row boundary (`a51cdf6baa6ec7338e5341d3b143dac1623b9c71`): valid clip names such as `frame` and `Keyframe` must not be mistaken for frame records; preserve existing `OPENSPINE-BATCH/1` wire and inclusive sampling. [Scoped stock Wang 1.1.0 Linux x64 witness](https://github.com/neko233-com/OpenSpine/actions/runs/53211478433) passed strict entry/test ownership checks (10/463/97 and 11/464/97 modules/functions/structs) and the new tiny exact-wire case in Source and Native (1/1 each), covering those two names plus `Flap`. The unchanged Project `Decode`/`Load` graph reports `E_WBC_INCOMPLETE` on this compiler; the WBC case did not execute. Do not claim WBC pass, installed/full application, physical GUI, media or other-target qualification.
- Opt-in generated batch file streaming (`549c229f1dbc9648ce2c34775f47946e6f4d363d`): import `src/BatchExport.wang` by relative source and use `BakeProjectAllToNewFile(model, fps, maxFrames, maxPoses, maxUtf8Bytes, path, "macos-cooperating", maxBlockBytes)` only with the stock Mac ARM64 cooperating held-writer profile, a canonical new relative output path, and a stable validated model (no concurrent mutation). Pass explicit nonnegative int64 work/wire limits and fps 1–240; `PlanProjectAll` provides exact inclusive `FrameCount`, `PoseCount` and canonical `Utf8Bytes` (with the off-grid terminal sample) before evaluation. The stream refuses an extent above 1 TiB and a block limit outside 256–1,048,576 bytes; it evaluates one frame's poses and emits bounded canonical `OPENSPINE-BATCH/1` rows, not one complete batch text. Choose realistic limits: plan bytes are logical wire bytes; `AcceptedBytes` counts fully acknowledged blocks only, `BlockCount` and `PeakBlockBytes` describe submitted blocks, and none is a total-memory, CPU, allocation-success or physical-partial-write bound. Inspect `Ok`, `Error`, `PublicationState`, `SubmittedSha256` and `ProviderReceipt`. A confirmed `Committed` result is new-only publication with `durable=false`, not crash durability; never automatically replay, delete or overwrite a destination after uncertain commit/cleanup. There is no alternate writer/profile fallback. Scoped actual stock Wang 1.1.0 CWANG=0 Mac ARM64 validation: both direct strict ownership checks passed (11/510/102 and 12/514/102 modules/functions/structs); `BatchStreamPrivateAbortLifecycle` and `BatchGeneratedCooperatingStreamBoundaries` passed in Source and Native (2/2 each). The tiny 2-bone/2-clip/6-frame case independently produced exact and off-grid 1,191-byte outputs with matching SHA-256 in both modes, five acknowledged blocks, peak 252 bytes; a live private abort after four acknowledged bytes left no publication and no staging entry. Receipt-classifier controls are pure checks, not injected uncertain commit tests. Existing `BakeProjectAll`, CLI default and wire format remain unchanged; WBC, public cancellation, GUI, crash/power-loss durability, hostile same-user interference and other platforms are not qualified by this evidence.
- Standalone agent source CLI (`e1c74a53865cf644da5abca3610e61ba9c1b12ac`, not the installed or packaged Main): from an explicitly owned Wang sandbox use `CWANG=0 wang run tools/BakeAllStream.wang -- bake-all-stream INPUT.spx FPS NEW.bake macos-cooperating MAX_FRAMES MAX_POSES MAX_UTF8_BYTES MAX_BLOCK_BYTES`. All limits are explicit canonical unsigned decimal strings; FPS 1–240, block 256–1,048,576 bytes. Use canonical relative `.spx` and new `.bake` paths (no drive, absolute path, alias or root change); the existing `Project.Load` admission remains 1 MiB. Stdout is one `openspine-batch-stream-result/v1` JSON line with decimal-string acknowledged counters, `publicationState`, submitted SHA-256 and projected provider receipt. Exit 0 means confirmed `Committed` with `durable=false`, exit 2 means refusal; do not replay, overwrite or delete on uncertainty. Stock Mac ARM64 Wang 1.1.0 CWANG=0 actual strict standalone/test checks and exactly `BatchStreamCliBoundaries` (Source 1/1) passed; direct source processes independently produced 283 bytes from a 130-byte SPX, two acknowledged blocks (peak 208 bytes), and refused an occupied target with `CleanupUnconfirmed`/`AlreadyExists`, preserving the 8-byte sentinel and prior output. This is a standalone Source utility only; Main, Native/WBC, installed/packaged CLI, GUI, cancellation, crash durability and other platforms are not qualified.
- Source-pinned batch review (`cd1e94ca229a425db016fd065d9e74a41edb1d14`): use `CWANG=0 wang run tools/BakeAllStream.wang -- plan-bake-all-stream INPUT.spx FPS MAX_FRAMES MAX_POSES MAX_UTF8_BYTES` for read-only planning (one `openspine-batch-stream-plan/v1` JSON line; canonical decimal-string source bytes, frame/pose counts, UTF-8 wire bytes, and raw source SHA-256). The planner evaluates no frames and writes no output. A valid snapshot with rejected budgets retains its source hash but returns zero counters. Then explicitly use `CWANG=0 wang run tools/BakeAllStream.wang -- bake-all-stream-reviewed INPUT.spx SOURCE_SHA256 FPS NEW.bake macos-cooperating MAX_FRAMES MAX_POSES MAX_UTF8_BYTES MAX_BLOCK_BYTES`. It rereads a single bounded source snapshot, checks the exact lower-hex SHA-256 before decoding and exports that decoded model without reopening input. The pin covers source bytes, not authorization of FPS or budgets; those are independently supplied and checked. A stale hash returns exit 2, `PreflightRefused`, and no destination; a successful reviewed stream returns exit 0 and `openspine-batch-stream-reviewed-result/v1` with the source hash plus existing publication fields (`durable=false`). The 1 MiB source admission, explicit new-only path, profile, and no automatic retry after uncertain publication remain. Scoped stock Mac ARM64 Wang 1.1.0 CWANG=0 strict standalone/test checks and `BatchStreamReviewedSnapshot` (Source 1/1) passed; three direct source CLI processes verified plan 131-byte input / 2 frames / 2 poses / 284 wire bytes, old hash refusal after same-size replacement, and new hash success (independent 284-byte output SHA-256, 2 acknowledged blocks, peak 209 bytes). This is not an installed Main, native/WBC, GUI, large-input, cancellation, or crash-durability qualification.
- Run production-check for bounded constraints, atlas, lossless image round trip and model admission. See src/Production.wang and PLAN.md for limits.

## Historical 0.1.1 Interchange export
- export-spine-json INPUT.spx NEW.json: Spine-compatible 4.3 JSON skeleton/bones/slots/animations export.
- export-offline-html INPUT.spx NEW.html [CLIP]: standalone offline HTML canvas viewer.
- Tests: tests/Interchange.test.wang; suite 212/212; setup dist/OpenSpine-0.1.1-setup.exe 1.85 MB.


## Historical 0.1.2 Unified exe and MCP
- Single exe: no args or .spx or --new opens editor; other args run CLI; 'mcp' runs stdio JSON-RPC (newline-delimited).
- The previous local install procedure is retired. See the current stock workflow below.
- Tests 214/214; setup dist/OpenSpine-0.1.2-setup.exe 1.45 MB; unified exe 3.30 MB.


## Historical 0.1.3 Media export
- `openspine.exe export-media INPUT.spx NEW_OUTPUT apng|gif|psd|jpeg|webp` and MCP `openspine_export_media`.
- Formats: APNG/GIF multi-frame real; PSD merged RGB; JPEG/WebP are bounded 8x8/64x64 preview templates, not project rasterizations. AVI/MOV/WebM and Spine Binary remain unimplemented.
- Tests 215/215; setup dist/OpenSpine-0.1.3-setup.exe 1.47 MB; unified exe 3.37 MB.

## Historical 0.1.4 Binary core + richer MCP
- `export-spine-binary INPUT.spx NEW.skel` / `import-spine-binary INPUT.skel NEW.spx` plus MCP `openspine_export_spine_binary` / `openspine_import_spine_binary` (official Spine 4.3 core subset: header/strings/bones/slots/default-skin regions/events/bone rotate+translate linear+stepped; fail-closed for mesh/IK/multi-skin/deform/tint/scale/shear/bezier/assets).
- `export-media` now also accepts `avi|mov|webm`.
- MCP added editing tools: `openspine_add_bone`, `openspine_add_clip`, `openspine_set_key`, `openspine_set_region` (use absolute paths; writes a new `.spx`).
- Tests 216/216; setup `dist/OpenSpine-0.1.4-setup.exe` 1.52 MB; unified exe 3.50 MB.
## Historical 0.1.5 JSON core import
- import-spine-json INPUT.json NEW.spx and MCP openspine_import_spine_json (bones + affine setup, region slots from default skin, events, bone translate/rotate linear keys; fail-closed for rich timelines/attachments).
- JSON export now emits valid default-skin region attachments instead of empty skin data.
- Tests 218/218.

## Historical 0.1.6 real JPEG + rich JSON + MCP
- `export-media ... jpeg` uses a real pure-Wang baseline JPEG encoder (3 components 4:4:4, standard tables, valid SOI/SOF0/SOS/EOI); GDI+ decodes 64x64 sample cleanly.
- export-spine-json emits setup scale/shear, slot groups, region+mesh attachments (rigid/weighted + metadata), events and scale/shear/event/attachment timelines with stepped curves.
- import-spine-json accepts that rich subset (slot groups, weighted/rigid meshes, affine timelines, event overrides, attachment switches) and still fails closed on unsupported sections.
- MCP protocol: initialize/ping/resources/list/resources/templates/list/prompts/list/tools/list/tools/call; 31 tools (adds bone/region/key/clip removal, affine setup/timeline keys, event def/key, slot group, attachment key).
- Staged full suite with Wang 1.0.10 lock deps: 220/220 passed; historical `build\appstage\wang.toml` path deps were replaced in 1.0.11 by mirroring the root exact Git lock (avoids duplicate `Gui` module identity).
- Still open: full official binary seam, real WebP/WebM, external AVI/MOV playback, multi-skin/IK/deform/tint binary and full Spine 4.3 JSON variants. Do not claim 219/219 parity.
## Historical 0.1.7 delta
- `src/SpineBinaryCore.wang`: real Spine 4.3 binary core with grouped non-default/multi-skin geometry, path attachments, IK/transform/path/physics/slider constraints, slider mix/time curves, transform/path/physics/slider raw timelines (bezier/stepped/reset/mix), deform/tint curves, clipping attachment, setup affine scale/shear, scale/shear/event/attachment/draw-order timelines and bone bezier controls.
- `src/Formats.wang`: pure-Wang media encoding, no host `ffmpeg` runtime dependency. WebP uses lossless VP8L via `Image.EncodeWebpLosslessRgba8`; WebM uses pure-Wang VP8 intra keyframes (`src/Vp8.wang` + `src/Vp8Probs.wang`) muxed with `Av.MuxWebmVp8Intra`; bounded `<=512x512` / `<=262144` pixels / 8 MiB. JPEG/PSD/APNG/GIF/AVI/MOV remain pure Wang. `export-media ... apng|gif|psd|jpeg|webp|webm|avi|mov` (`src/Mcp.wang` unchanged: `resources/read` serves real project JSON for `openspine://project/{path}` and explicit missing-path errors).
- Wang 1.0.11 migration: canonical PascalCase imports across src/runtime/storage/tests/tools; strict single-owner `wang check src/Main.wang` (47/1527) and `src/EditorMain.wang` (81/3634) pass. Root lock pins: Gui `9483d7e0...` (public `AssetBrowserControl` restore), Apple `a0d2dd24...` (re-pinned to that Gui), Image `14831b18...`, Av `c2029bc8...`, WangJson `773cb30a...`, ByteCodec `e5fda831...`. Staging `build/appstage` manifest/lock mirror root exact Git lock to avoid duplicate `Gui` identities.
- Verification (upgraded batch): staged full suite **229/229** under Wang 1.0.11 + explicit `CWANG=0` in 48 s (67 files); stock0 native CLI `src/Main.wang` build **2.99 MB**; retired external decode of 64x64 outputs exit 0: WebP lossless RGBA exact RGB match vs PSD (0 mismatches/4096), WebM VP8 3 frames 18432 bytes, AVI rawvideo 3 frames, MOV MJPEG 3 frames, JPEG 64x64. ffmpeg/ffprobe are external oracles only, not runtime dependencies.
- **Open platform gate**: Wang 1.0.11 stock0 native AOT of `src/EditorMain.wang` fails at `Ptr.CallVoid external C FFI requires CWANG=1` from wang-gui legacy `Windows.wang`/`Dx12Host.wang` (Wang 1.0.11 has no typed visible-window/present/input stock0 provider; hybrid/VM build-bin rejected/incomplete). Do **not** fall back to `CWANG=1`. Unified exe build, installer packaging and idempotent silent-install verification are NOT verified for this batch; old 4.24 MB exe / 1.76 MB verification setup are historical Wang 1.0.10 artifacts only. No Release/tag/new installer created.
- Known open limits (do not claim full 219-item parity): grouped multi-skin clipping/path validation limitation; bounded pure-Wang WebP VP8L / WebM VP8 intra (25/1 fps); AVI/MOV historically checked with host tools, not a desktop media player; unified stock0 visible Windows GUI provider blocked in Wang 1.0.11.

## 0.2.0 current stock workflow

- Use the reviewed Wang 1.1.0 candidate in `profiles/StockWindows.json`.
  Run `pwsh -NoProfile -File tools/BuildWindows.ps1 -InstallExact -Dev`
  with CWANG=0. The v3 root and Dev locks share Gui cb86c5a and Apple
  f2fa951. Keep the exact installed graph. No path copies of packages.
  [Stock desktop procedure](../../../docs/StockDesktop.md).
- The unified Windows x64 entry uses Desktop, NativeWindow, Raster,
  DesktopText, CanvasTexture and opaque Chrome. Real WGCP and WGIE
  controls are independent of the Dev protocol. The Windows Dev test
  uses paired hashes and an isolated NTFS owner-only sandbox with explicit
  offscreen CPU. Keep the private token out of arguments and logs.
- `export-workspace INPUT.spx NEW.png FONT.ttf modeling` or
  `animation|graph CLIP SECONDS`, MCP `openspine_export_workspace`.
  1280x800 CPU only, new-only publication, no arbitrary OS capture.
  Scalar pinned font, RGBA8 texture limits, no GPU or IME parity claim.
- Validate the staged VM and native suites, the release and Dev boundaries
  and actual outputs. Deliver only Windows x64 MSI and Apple ARM64 editor DMG.
  Use the isolated Installer and Dmg lock. Stage the digest-pinned Cabinet
  module from wang-pc-installer cb9a424. Check 32 MiB aggregate admission,
  cross-file blocks, timestamps, compound streams, independent extraction and
  target lifecycle separately. The WMSI1/2 wire budget remains 4 MiB.
- Use install.ps1 or install.sh with the verified installer digest. Windows
  defaults to D:\IDE\OpenSpine, with C:\IDE\OpenSpine only when D is absent.
  Refuse conflicts without retries. Test in an isolated guest or temporary
  HOME. Separate Wine, hosted Windows and physical Windows. Recheck the Mac image
  read-only, detach it and clean only the current task's scratch. Retain
  current installers and checksums, no historical archives or ZIP output.

### Current desktop input and acceptance

Run NativeWindowProbe for anchor-only frames and DesktopShortcutProbe with the
pinned font under fonts/ for WGIE selection, composition, rename and undo.
Check system candidate placement separately. See WindowsDistribution for the
non-writing preflight and the two-install NTFS test. Preserve the installer
and manifest digest pair, update both reviewed pins and distinguish hosted VM
evidence from physical operator evidence.

Run SystemPinyinProbe on the temporary WGIE sample from the isolated Apple
provider check. Verify field-local undo independently of project history.
Check the sealed ICNS, neko233-com.openspine identity, repeat install and
modified target refusal. Pair the Windows MSI and manifest pins in both
PowerShell entry points. Keep only the current installers and their records.

SystemPinyinProbe --synthetic needs only the locked font under fonts/.
Its default mode requires the temporary isolated provider pinyin.wgie.
Never substitute the synthetic mode as proof of a system input method.
Build tests/AppIconProbe.wang and pass the installed Resources/OpenSpine.icns
path relative to the selected working root. Check seven decoded PNG levels,
the transparent corners, white joints and blue bars and two malformed inputs.

### Candidate placement and installed updates

Use the WGCP/3 visible caret rectangle. Reproduce the ordinary Pinyin run
and a second fixture with nihao digit 2, zhongwen Backspace n Space and
ni Escape. Pass --second for second.wgie. Preserve the actual dictionary
choice. Check a height-only change while composing and the screen offset
after a window move. Do not infer physical panel placement from a rectangle.

Before a local update run tools/VerifyMacUpdate.sh PRIOR.app NEW.dmg against
the exact reviewed predecessor. It uses a temporary HOME. Check that the
prior and current canonical manifest digests in install.sh match the two
deliveries and that release matches the new DMG. Check the executable pin
in the update probe. Do not retain a copy of the prior application.

### Saved catalog readiness

Before relocating or exporting saved assets, use
`audit-asset-page INPUT.spx SOURCE_SHA256 REVISION OFFSET LIMIT stat|digest`
or MCP `openspine_audit_asset_page`. Follow nextOffset with the exact
saved identity, inspect status and bindings, and do not interpret a
header-only observation as decoded PNG validity. The route never writes
assets, is limited to 16 entries, 8 MiB per file and 32 MiB charged per
page, and does not claim concurrent filesystem snapshot semantics.
See docs/AgentBatch.md#saved-asset-readiness-audit.

### Reviewed missing-asset repair

The optional plan/apply-missing-asset-relink CLI pair (MCP:
`openspine_plan_missing_asset_relink`, `openspine_apply_missing_asset_relink`)
requires exact saved SPX SHA/revision, catalog GUID and old/target path,
plus independently identified target PNG SHA. Review first; apply with the
outer plan digest to a new sibling SPX only. Never guess the replacement,
overwrite source artwork or treat atlas-backed references as admitted.
See docs/AgentBatch.md#reviewed-missing-asset-relink.

### Exact mixed indexed transaction

For one existing setup bone and one clip row, inspect the bone GUID page
and `inspect-index-clip-page` using the same current generation/root.
Use the explicit plan/apply-indexed-bone-clip-batch commands with both
exact token digests and generation-local clip ordinal. Require actual
changes to both selected rows, exact nonselected bytes and the outer
plan digest. Review writes nothing; serialize all writers externally.
The clip ordinal is not a persistent GUID. See
docs/AgentBatch.md#mixed-bone-and-clip-row-transaction.
