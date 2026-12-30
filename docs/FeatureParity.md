# SpineEditorX F01–F16 parity matrix (OpenSpine, Wang-native)

OpenSpine is an independent Wang implementation. The reference project
`SpineEditorX` was used as a behavior checklist only; no reference source or
private assets are copied. Synthetic bounded fixtures are used for all tests.

| Family | Capability | OpenSpine implementation and evidence |
| --- | --- | --- |
| F01 Desktop/workspace | Native Windows desktop editor, setup/animate modes, tree/inspector/timeline, undo/redo | `src/Editor.wang`, `src/EditorState.wang`, `src/EditorMain.wang`, `wang-gui`; editor probes in `tests/Editor*Probe.wang`; Windows native AOT build |
| F02 Project/data | SPX/1–28 canonical load/save/validate, roundtrip, snapshots, typed storage, recovery | `runtime/src/Project.wang`, `storage/src/*.wang`, `tests/Project.test.wang`, `tests/Storage.test.wang`, `tests/EditorSnapshot.test.wang` |
| F03 Bones/coordinates | Create/rename/delete/reparent/reorder, world-preserving moves, GUIDs, affine scale/shear | `src/Edit.wang`, `src/EditorState.wang`; `Add/Set/Reorder/Reparent/WorldReparent/AffineScale/AffineShear/BoneGuids` tests |
| F04 Slots/draw order | Rigid regions, slot groups, static/animated draw order, visibility, tint | `src/Edit.wang`, `src/Main.wang`; `Region/SlotGroup/DrawOrder/AnimatedDrawOrder/Tint` tests |
| F05 Attachments/sequence | Attachment keys, skin switching, atlas bind/rects, drawing order keys | `src/Main.wang`, `src/AtlasImport.wang`; `AtlasFrame/AtlasRect/AnimatedDrawOrder/SlotGroup` tests |
| F06 Mesh/weights/deform | Weighted mesh authoring, topology edits, metadata, vertex weights, deform tracks/curves | `src/Edit.wang`; `Mesh/MeshAuthor/MeshMetadata/MeshWeightPaint/Skinning/Deform` tests |
| F07 Skins | Multi-skin tables, placeholders, variants, skin keys, visibility | `src/Edit.wang`; `MultiSkin/SkinAuthor/EditorSkinAuthorWindowProbe` |
| F08 Dopesheet/Graph | Timeline keys, marker selection, retiming, clip selection, graph handles/curves | `src/EditorState.wang`; `TrackRetime/KeyDrag/KeyMove/MultiRetime/SampledCurve/CurveHandle/CubicCurve` tests |
| F09 Playback/physics | Clips, sampled local transforms, tint/deform curves, batch frame baking | `runtime/src/Project.wang`, `src/BatchExport.wang`; `BatchExport.test.wang`; `bake-clip`, `bake-all` |
| F10 Constraints | Two-bone IK with mix/target bones and per-key tracks; Transform, Path, Physics spring and Slider evaluators | `runtime/src/IkSolver.wang`, `src/InverseKinematics.wang`, `src/Constraints.wang`; `InverseKinematics/MultiIk/TargetIk/PersistedIk/AnimatedIk/Constraints` tests |
| F11 Events/audio | Event definitions/keys/dispatch, bounded 16-bit PCM WAV parse/encode, multi-track mute/gain mix, cue scheduling, clamps | `src/Edit.wang`, `src/Audio.wang`; `EventTimeline.test.wang`, `Audio.test.wang` (4/4); `inspect-wav`, `mix-wav` |
| F12 Dedicated views | Viewport, tree, inspector, timeline, constraint/mesh/skin views, camera | `src/Editor.wang`, `src/SceneTextures.wang`, `src/PngPreview.wang`; window probes and `CameraState/EditorSelection/SceneTextures` tests |
| F13 PSD import/update | Bounded 8BPS v1 parse (header/blocks/layers/groups/Unicode names/lyid/opacity), model build, SPX import | `src/Psd.wang`; `tests/Psd.test.wang`; `inspect-psd`, `import-psd` |
| F14 Export/batch | SPX roundtrip, runtime/resource export, atlas/PNG verification, clip frame bake, project batch bake, bounded atlas shelf packing + chunked manifest stream, Windows setup packaging | `src/BatchExport.wang`, `src/AtlasPack.wang`, `tools/PackageWindows.wang`, `src/Main.wang`; `BatchExport.test.wang`, `AtlasPack.test.wang`, `Batch/EditorImport/VerifiedImage` tests |
| F15 Agent/headless | Full CLI command surface, `plan-batch`/`apply-batch`, clipboard packet, inspector/supervisor protocol and Dev/Release boundary | `src/Main.wang`, `src/Batch.wang`, `src/Clipboard.wang`, `docs/AgentBatch.md`, `tools/*` |
| F16 Production acceptance | Pure Wang native builds, production budgets + bounded self-check (`production-check`), 215/215 VM tests, installer smoke, storage recovery, Windows package | `src/Production.wang`, `tests/Production.test.wang`, `build/appstage/build/openspine.exe`, `dist/OpenSpine-0.1.3-setup.exe`, `tools/VerifyWindowsSetup.wang` |

## Latest verified commands

```sh
# parse and import PSD layers into a fresh SPX project
wang run src/Main.wang -- inspect-psd layers.psd
wang run src/Main.wang -- import-psd layers.psd Imported.spx
wang run src/Main.wang -- validate Imported.spx

# inspect and mix PCM WAV clips
wang run src/Main.wang -- inspect-wav one.wav
wang run src/Main.wang -- mix-wav mixed.wav 8000 6 one.wav 1 0.5

# offline frame baking
wang run src/Main.wang -- bake-clip examples/ClockworkBird.spx Flap 2 0 1 build/flap.txt
wang run src/Main.wang -- bake-all examples/ClockworkBird.spx 2 build/all.txt
```

All new modules are pure Wang and each has dedicated VM tests (`tests/Psd.test.wang`,
`tests/Audio.test.wang`, `tests/BatchExport.test.wang`, 3/3 each).
## Interchange increment (0.1.1)
- F03/F04/F15/F16: pure-Wang Spine-compatible 4.3 JSON export and standalone offline HTML viewer added in src/Interchange.wang, tested 2/2; full suite 212/212.

## 0.1.3 increment (honest status)
- Added `src/Formats.wang` and `export-media` / MCP `openspine_export_media`: APNG/GIF multi-frame raster exports, PSD merged RGB, bounded JPEG/WebP preview templates.
- Not yet at 219-feature parity: official Spine 4.3 JSON remains partial; Binary import/export absent; JPEG/WebP are template previews; AVI/MOV/WebM absent; MCP has 6 tools, not full editor toolset.

## 0.1.4 delta
- Official Spine 4.3 binary core codec (`src/SpineBinary.wang`), CLI + MCP import/export; unsupported rich sections fail closed.
- Media containers extended with AVI, MOV, WebM.
- MCP adds bone/clip/key/region edit tools and binary export/import (10 tools total).
## 0.1.5 delta
- Official Spine JSON core importer (src/SpineJson.wang) wired to CLI + MCP; JSON export default-skin region attachments fixed and JSON-validated.

## 0.1.6 delta
- Real baseline JPEG encoder in `src/Formats.wang` (standard DCT/quantization/Huffman + 0xFF stuffing), decoded cleanly by Windows GDI+; `export-media ... jpeg` now uses real project frames.
- Spine JSON export covers setup affine, slot groups, default-skin region + mesh attachments (rigid/weighted, metadata), events, scale/shear/event/attachment timelines and stepped curves.
- Spine JSON import covers the same rich subset: slot groups, weighted/rigid meshes, affine timelines, event overrides, attachment switching, explicit draw order; unsupported sections remain fail-closed.
- MCP: `ping`, resources/prompts capability endpoints, 31 tools including affine/event/slot-group/attachment editing; inspect adds mesh/affine/event counts.
- Honest gaps remain: binary codec still core subset (no mesh/IK/multi-skin/deform/tint/scale/shear/bezier), WebP/WebM are templates, AVI/MOV not externally played, full 219-item parity not claimed.

## 0.1.7 delta
- `src/SpineBinary.wang`: real Spine 4.3 binary writer/reader extended with default-skin weighted/rigid mesh attachments (hull, vertices, influences, UVs, triangles, timeline slots, metadata edges/width/height), nonessential=1 output, setup affine scale/shear, scale/shear timelines (kinds 4-9) and event definition/key round-trip. Synthetic mesh slots are emitted on write and removed on read. Tested by synthetic mesh+affine+event round-trip.
- Still open in binary/JSON/export parity: non-default skins, IK/transform/path/physics constraints, deform/tint/draw-order/attachment timelines, clipping attachments, full JS bezier curves, real WebP/WebM pixels, external AVI/MOV playback verification, complete MCP resource bodies.
