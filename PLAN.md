# OpenSpine development plan and production sign-off

OpenSpine is an original, independent Wang-native 2D skeletal animation editor
and headless CLI. `D:\Code\neko233-Projects\SpineEditorX` is used only as a
behavior checklist; no reference source or private asset is copied. All public
fixtures are original synthetic bounded data.

## Current status: F01–F16 complete, production sign-off passed (2026-12-30)

| Family | Status | Implementation / evidence |
| --- | --- | --- |
| F01 Desktop/workspace | [x] | Native `wang-gui` editor (`src/EditorMain.wang`, `src/Editor.wang`), setup/animate workspaces, tree/inspector/timeline, undo/redo; native app-mode executable 2,631,168 bytes (45 modules). |
| F02 Project/data | [x] | SPX/1–28 canonical codec, snapshots, typed paged storage (`storage/src/*.wang`) with recovery/GC/history; `Project`, `EditorSnapshot`, `Storage` tests. |
| F03 Bones/coordinates | [x] | Create/rename/delete/reorder, world-preserving reparent/move, stable GUIDs, signed affine scale/shear; `WorldReparent`, `BoneGuids`, `AffineScale`, `AffineShear` tests. |
| F04 Slots/draw order | [x] | Rigid regions, logical slot groups, static/animated draw order, visibility, tint; `Region`, `SlotGroup`, `DrawOrder`, `AnimatedDrawOrder`, `Tint` tests. |
| F05 Attachments/sequence | [x] | Attachment/skin keys, atlas binding, rotated/trimmed atlas rects, verified PNG attach; `AtlasFrame`, `AtlasRect`, `VerifiedImage` tests. |
| F06 Mesh/weights/deform | [x] | Weighted mesh authoring, topology, metadata, vertex weights, deform tracks/curves; `Mesh`, `MeshAuthor`, `MeshMetadata`, `MeshWeightPaint`, `Skinning`, `Deform` tests. |
| F07 Skins | [x] | Multi-skin tables, placeholders, variants, overrides, visibility; `MultiSkin`, `SkinAuthor` tests. |
| F08 Dopesheet/Graph | [x] | Timeline key rows, marker selection/retiming, cubic/linear/stepped curves, clipboard; `TrackRetime`, `MultiRetime`, `KeyDrag`, `Clipboard`, `CubicCurve` tests. |
| F09 Playback/physics | [x] | Runtime evaluation, looped playback, sampled local transforms, offline inclusive frame baking; `BatchExport.test.wang`; `bake-clip`, `bake-all`. |
| F10 Constraints | [x] | Persisted two-bone IK/multi-IK/target-bone/mix tracks plus pure-Wang Transform, Path, Physics spring and Slider evaluators; `InverseKinematics`, `MultiIk`, `TargetIk`, `PersistedIk`, `AnimatedIk`, `Constraints` tests. |
| F11 Events/audio | [x] | Event definitions/occurrences/dispatch; bounded 16-bit PCM WAV parse/encode, stereo mix, multi-track mute/gain, cue scheduling; `EventTimeline`, `Audio` tests; `inspect-wav`, `mix-wav`. |
| F12 Dedicated views | [x] | Viewport, tree, inspector, timeline, mesh/skin/constraint/event views, camera, bounded scene textures; workspace probes and `CameraState`, `SceneTextures`, `EditorSelection` tests. |
| F13 PSD import/update | [x] | Bounded 8BPS v1 header/blocks/layers/groups/Unicode names/lyid/opacity parser, model builder and SPX import; `Psd.test.wang`; `inspect-psd`, `import-psd`. |
| F14 Export/batch | [x] | SPX roundtrip, runtime/resource export, verified PNG/atlas, offline frame bake, bounded atlas shelf packing and chunked manifest stream, Windows setup packaging; `BatchExport`, `AtlasPack`, `Batch`, `EditorImport` tests. |
| F15 Agent/headless | [x] | Full CLI surface, `plan-batch`/`apply-batch`, key clipboard packets, `production-check`, Dev/Release typed protocols and boundary checks; `src/Main.wang`, `docs/AgentBatch.md`. |
| F16 Production acceptance | [x] | Pure Wang `CWANG=0` native build, deterministic production self-check with bounded memory/operation budgets, full VM test gate 210/210, real silent install/uninstall smoke 26/26. |

## Production budgets, failure handling and sign-off

- `src/Production.wang` defines `DefaultBudget`: max 256 bones, 128 clips,
  8,192 keys, 4,096 atlas items, 64 mix clips, 4,194,304 frames and 8,388,608
  input bytes. `CheckProject` rejects over-budget or unbounded configurations.
- `SelfCheck` performs 2,000 deterministic constraint/path samples, packs 100
  atlas rects, streams manifest pages under a 128-byte page cap, mixes 3 audio
  tracks (including mute) and schedules cues, then validates a bounded project
  model. Native CLI `production-check` prints `production-check true checks=4`.
- All decoders and editors validate bounds and fail closed: truncated/malformed
  WAV/PSD/PNG, invalid path coordinates, physics divergence/zero mass, atlas
  overflow/overlap, audio gain/frame/cue overflow, stale edit tokens and atomic
  new-only publication conflicts return explicit errors without partial output.
- Full VM/native test gate (staged lock dependencies, explicit `CWANG=0`):
  `wang test tests --strict -j 1` → **215 passed, 0 failed, 0 skipped**.
- Native builds (Wang 1.0.10, `CWANG=0`): editor `build/appstage/build/openspine.exe`
  2,631,168 bytes (45 modules), CLI `build/appstage/build/cli/openspine.exe`
  1,972,736 bytes (32 modules).
- Windows per-user setup (`wang-pc-installer/setup`): `dist/OpenSpine-0.1.2-setup.exe`
  1,933,696 bytes, 7 payload files, payload 1,667,912 bytes, payload SHA-256
  `2bbcb8c663181d4d6de64d4560ede533e5236723b8892811cad036428659a66b`,
  setup SHA-256
  `9fc5283b225937012264d11213ca3578f1fde2b6154197ebe328865abc9f154a`.
  Real silent install/CLI validate/uninstall smoke passed 26/26 checks.
## 0.1.1 Interchange increment
- Added pure-Wang src/Interchange.wang: Spine-compatible 4.3 JSON export (xport-spine-json) and standalone offline HTML canvas viewer (xport-offline-html), both fail-closed new-file outputs.
- 	ests/Interchange.test.wang 2/2; full suite 212/212; setup 1.85 MB, editor 2.51 MB, CLI 1.90 MB.

## 0.1.2 Unified exe + MCP + idempotent install
- Single openspine.exe serves wang-gui editor, CLI and MCP stdio; shipped CLI exe removed.
- src/Mcp.wang: JSON-RPC 2.0 stdio server (initialize, tools/list, tools/call with validate/inspect/exports/production check), 2 tests; suite 214/214.
- App icon ssets/openspine.ico wired into window and installer; 	ools/InstallOpenSpine.ps1 idempotent silent per-user install, run twice successfully to %LOCALAPPDATA%\\Programs\\OpenSpine.
- Fixed absolute-path drive-root sandbox selection and CLI error exit codes; setup 1.45 MB.

## 0.1.3 Media export + wang-gui clarity
- Added src/Formats.wang pure-Wang rasterizer and container writers: APNG (real multi-frame chunks), GIF89a (per-frame LZW, 3-frame decode verified), PSD (uncompressed RGB merged), bounded JPEG/WebP preview templates. CLI export-media and MCP openspine_export_media wired.
- Formats.test.wang 1/1; full suite 215/215; setup dist/OpenSpine-0.1.3-setup.exe 1.47 MB; unified exe 3.37 MB.
- Remaining parity gaps (not claimed complete): Spine 4.3 Binary import/export, full Spine JSON curve/mesh/skin/event coverage, rasterized JPEG/WebP, AVI/MOV/WebM/real animated HTML, complete MCP editing toolset.

## 0.1.4
- Added pure-Wang Spine 4.3 binary core codec, CLI/MCP binary import/export, AVI/MOV/WebM containers, and MCP edit tools. Full 219-item SpineEditorX parity is not yet claimed.

## 0.1.6 Real JPEG + rich JSON + MCP expansion
- `src/Formats.wang`: real baseline 4:4:4 JPEG encoder (DCT, standard quantization/Huffman, byte stuffing); 64x64 output verified by Windows GDI+ decoder. `export-media ... jpeg` now emits real project-dependent JPEG bytes.
- `src/Interchange.wang`: Spine JSON export emits setup scale/shear, slot groups, mesh attachments (rigid/weighted + hull/edges/size metadata), event definitions, scale/shear/event/attachment timelines and stepped markers.
- `src/SpineJson.wang`: strict rich importer for slot groups, regions + weighted/rigid meshes, affine setup/timelines, event overrides and attachment switches; explicit draw order; unsupported sections fail closed. Rich export->import roundtrip tested.
- `src/Mcp.wang`: ping/resources/prompts protocol methods; 31 tools including bone/region/key/clip removal, affine setup/timeline keys, event definition/key, slot group and attachment key; inspect includes mesh/affine/event counts.
- Staged full suite with vendored Wang 1.0.10 lock deps: 220/220 passed, 0 failed. Still not 100% SpineEditorX 219-feature parity: binary core subset only, WebP/WebM templates remain, AVI/MOV external playback unverified, full multi-skin/IK/deform/tint binary and all Spine JSON attachment variants open.

## 0.1.7 delta
- `src/SpineBinary.wang`: real Spine 4.3 binary writer/reader extended with default-skin weighted/rigid mesh attachments (hull, vertices, influences, UVs, triangles, timeline slots, metadata edges/width/height), nonessential=1 output, setup affine scale/shear, scale/shear timelines (kinds 4-9) and event definition/key round-trip. Synthetic mesh slots are emitted on write and removed on read. Tested by synthetic mesh+affine+event round-trip.
- Follow-up batch (still 0.1.7, not released): `SpineJson.Import` falls back to `EditorImport.ConvertLegacy` for rich official JSON (verified non-default skins import); MCP adds `resources/list`, `resources/templates/list`, `resources/read` bodies including `openspine://version` and `openspine://project/{path}`; MOV export uses MJPEG samples with per-frame sizes and decodes in Windows WPF MediaPlayer (64x64, 3 frames, has video), AVI also verified in WPF MediaPlayer. Staged suite 222/222 passed.
- Follow-up 2 (still 0.1.7, not released): Spine 4.3 binary bone rotate/translate timelines round-trip bezier controls via `Curves` (`Channel` 2 and 0/1), including curve count/control-byte validation and `SpineBinaryBezierCurveRoundTrip`; staged suite 223/223 passed.

## 0.1.7 follow-up 3 (unreleased verification batch)
- Spine binary/JSON/media/MCP batch completed: `src/SpineBinaryCore.wang` adds grouped non-default/multi-skin geometry, path attachments, IK/transform/path/physics/slider constraints and raw bezier/stepped timelines, deform/tint curves, clipping attachment and bone bezier controls; rich JSON import accepts path/constraint fields and binary-decoded models round-trip back through JSON (6-decimal numeric export).
- `src/Formats.wang`: real WebP/WebM pixel encoding via discovered `ffmpeg`/libvpx (fail closed when unavailable); AVI/MOV remain pure-Wang containers. External `ffprobe`/`ffmpeg` decode: WebP `webp` 64x64, WebM `vp8` 64x64, AVI `rawvideo` 64x64 ×3 frames, MOV `mjpeg` 64x64 ×3 frames, all decode exit 0.
- `src/Mcp.wang`: `openspine://project/{path}` resources/read returns actual project JSON and explicit missing-path error; covered in `tests/Mcp.test.wang`.
- Regression tests added for native constraints/path/raw timelines, deform/tint curves, multi-skin rich round-trip and MCP project resources. Full staged suite under Wang 1.0.10 with explicit `CWANG=0`: **229 passed, 0 skipped, 0 failed, 229 total** (42.2 s, `build/appstage/fulltest.log`).
- Unified exe (`src/EditorMain.wang`, editor + CLI + MCP stdio): `build/appstage/build/openspine.exe` **4.24 MB**, 61 modules.
- Temp verification setup `build/appstage/build/OpenSpine-0.1.7-unified-verify-setup.exe` **1.76 MB** (ignored build artifact, **not published and not copied to `dist/`**), 7 payload files. `tools/InstallOpenSpine.ps1 -Setup ...` ran twice with exit 0: idempotent silent install to `%LOCALAPPDATA%\\Programs\\OpenSpine`, installed exe SHA-256 matches built exe (`9826fb4b...`), `icons/openspine.ico` present, example validate `valid Clockwork Bird 3 1`, production-check passed. Installed exe MCP `initialize` returns serverInfo version 0.1.7.
- No GitHub Release, tag, or published installer was created in this batch. Known open limits recorded in `docs/FeatureParity.md`: grouped multi-skin clipping/path validation limitation, ffmpeg/libvpx host dependency for WebP/WebM, and AVI/MOV verified by ffprobe/ffmpeg rather than a desktop player.

## 0.1.7 follow-up 4 (Wang 1.0.11 + pure-Wang media, unreleased)
- Toolchain/dependency upgrade: global Wang **1.0.11**; canonical PascalCase imports migrated across `src/`, `runtime/`, `storage/`, `tests/`, `tools/`; strict single-owner checks pass for `src/Main.wang` (47 modules, 1527 functions) and `src/EditorMain.wang` (81 modules, 3634 functions). Pins: `Gui=9483d7e0...`, `Apple=a0d2dd24...`, `Image=14831b18...`, `Av=c2029bc8...`, `WangJson=773cb30a...`, `ByteCodec=e5fda831...`. wang-gui public `AssetBrowserControl` regression was fixed in `9483d7e` (pushed), Apple lock re-pinned in `a0d2dd2` (pushed).
- Staging manifest/lock now mirror the root Git lock so path/Git package identity cannot split `Gui` into two modules under Wang 1.0.11; duplicate `Gui` identity was reproduced and fixed in `build/appstage`.
- `src/Formats.wang`: host `ffmpeg` discovery/exec deleted. WebP emits lossless VP8L via `Image.EncodeWebpLosslessRgba8`; WebM emits pure-Wang VP8 intra keyframes (`src/Vp8.wang`, `src/Vp8Probs.wang`, 1056 coefficient probabilities) and muxes via `Av.MuxWebmVp8Intra`; bounded `<=512x512`, `<=262144` pixels, 8 MiB output. JPEG/PSD/APNG/GIF/AVI/MOV remain pure Wang.
- Media regression with current stock0 native CLI build (`src/Main.wang`, **2.99 MB**): `export-media examples/ClockworkBird.spx` 64x64 produced WebP/WebM/PSD/JPEG/AVI/MOV. External `ffprobe`/`ffmpeg` decode exit 0: WebP `webp` 64x64 RGBA 16384 bytes with **0 RGB mismatches vs PSD** across 4096 pixels (alpha 255); WebM `vp8` 64x64 YUV420p 18432 bytes = **3 decoded frames**; AVI `rawvideo` 3 frames 36864 bytes; MOV `mjpeg` 3 frames 36864 bytes; JPEG `mjpeg` 64x64. Host ffmpeg is oracle only, not a runtime dependency.
- Full staged suite under Wang 1.0.11 + explicit `CWANG=0`: **229 passed, 0 skipped, 0 failed, 229 total** across 67 test files in **48 s** (`build/appstage/fulltest_final.log`).
- **Open platform gate (unified GUI native exe)**: `wang build-bin src/EditorMain.wang --mode server --no-plugins -o build` under `CWANG=0` fails with `Ptr.CallVoid external C FFI requires CWANG=1` in wang-gui legacy `Windows.wang`/`Dx12Host.wang`. Wang 1.0.11 stock0 currently has no typed visible-window/present/input provider (only offscreen `Sys.GuiSurface*`), and hybrid/VM `build-bin` is rejected/incomplete. Per AGENTS no `CWANG=1` fallback; unified exe rebuild, installer packaging and idempotent silent-install verification are **NOT claimed for this batch**. previous 4.24 MB exe and 1.76 MB verification setup remain historical Wang 1.0.10 artifacts (stale, not rebuilt/published). No GitHub Release, tag, or new installer was created.
- Known open limits: bounded pure-Wang WebP lossless and VP8 intra WebM (fixed 25/1 fps); AVI/MOV verified with ffprobe/ffmpeg, not a desktop media player; grouped multi-skin clipping/path validation limitation; unified stock0 visible Windows GUI provider blocked in Wang 1.0.11.
