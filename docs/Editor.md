# OpenSpine editor

The editor is a native Wang desktop application using `wang-gui`. The Wang CLI, project model, and editor share the original open `.spx` format. The checked package dependency uses the `main` selector and a committed exact lock revision, not a floating install: wang-gui commit `3d10db2464d73973c4363d5021a43ab2bed146d3`. It requires the canonical PascalCase/const-capable Wang compiler. The historic v0.6.0 tag remains unchanged.

## Launch and editing

```sh
wang get .
wang build-bin src/EditorMain.wang --backend native --no-plugins -o build/editor
./build/editor/openspine examples/ClockworkBird.spx
```

The ordinary Release entry accepts only a project path, `--new FILE.spx`
and `--help`; the previous one-frame `--capture` command is removed from
this entry. Native visual probes are separate build targets. The actual
Release binary rejected four debug/agent argument forms before creating a
window (`python3 tools/VerifyReleaseBoundary.py build/editor/openspine`).
The independent Dev profile is implemented below. Ordinary Release opens
and saves relative to the authorized process working/sandbox root; an
external installer/file picker must launch with the selected project's root.
No outside-root bypass or arbitrary file association is claimed.

Use an explicit new non-existing path (`--new FILE.spx`) to create from the original sample. With no path, the sample can be previewed without writing it. Save is explicit; Reload refuses while unsaved edits exist. Closing the editor does not automatically save. Use setup mode to select bones in the hierarchy or viewport and change their local X/Y, rotation, and length. In animation mode, select a clip, click the timeline to scrub, and use the X/Y/rotation +/- controls or Set key at cursor to create or update absolute local transform keys. Play/Pause or Space controls looped playback. Undo/Redo buttons operate on exact validated project snapshots (32 states / 8 MiB history, plus the independent saved-state marker); branch edits after Undo discard redo history, no-op and invalid edits preserve it. Undo/Redo is disabled during playback. Saving keeps history; the dirty marker precisely becomes clean when Undo/Redo returns to the saved project. Reload clears history only after successful validation and refuses unsaved changes. No keyboard undo shortcut is claimed. Setup framing is stable during playback; clip and property data are from the real evaluated model. No proprietary asset or runtime is bundled.


## Installed Dev and Release agent workflow

See [profile commands](../profiles/README.md) and the pinned reusable GUI
supervisor tool receipt. The two profiles compile the identical source tree
and same exact GUI/style pins; only Dev imports the standalone typed
`gui_dev` subpackage. Each Dev instance has a private root, token, isolated
data/cache/temp directories, synthetic document, and literal loopback
endpoint. Inspection reports semantic hit IDs, exact frame-local occurrence
ordinals and clipped bounds, frame revision/fingerprint, and bounded selected
bone/clip/time/dirty/model SHA state. Action validates current frame and
occurrence; ambiguous, occluded, stale, outside and unauthorized requests
are rejected. No arbitrary code execution, project-path injection, keyboard
injection or physical pointer drag is accepted by this first protocol.
Captures have fixed app-selected names and bounded dimensions/count. The
Dev entry refuses Windows until the private-session ACL gate is verified.
Release manifest/entry never imports the inspector or creates discovery,
token or listener files.

Exact actual Mac native app-mode packaged acceptance used compiler
`78d4c3a3adfe1d3e83f0101624c6ac42db0dc643cfa991bad08e19ae28d19710`,
shared source
`9a2e6ee14a1ff83694032496e9b4929d5811d9cec7403aed0843505097fa20b1`,
Release image
`7584491c4466157437f20e56604ed5ace7447dccad2fdc7110e866d841f1bdab`,
Dev image
`74706c1e0d611861c41492b1a10e1cecfabf60c055f3b5bf220db812e1a58fd6`.
The actual reusable supervisor exercised stale generation, Wing select,
500ms key edit and exact Undo, capture and stop; two external installed copies
had distinct roots/ports/tokens, auth/ambiguous/stale rejection, unchanged
second model and both closed. Capture 1280×800 SHA
`8bfc8c4278c4993565e1ae136796b3e33ee4717172943ca0a46b436f9f86d6cd`.
Release inspector retention false, Dev true, four debug argument forms
rejected and exact app-mode Release launch showed no TCP listener/discovery.
An earlier ordinary installed Release synthetic GUI acceptance selected Body,
changed X to 5 via actual native window input, saved and observed model SHA
`ba91e8805bc9b353c226bc67a3e695ed176fa0a73c54171b1272856a99af86b1`
→`29e867011735c3b201385aa28852ab7acf0268791efa4a6879d1c9832ddf8a5c`,
then terminated the exact owned process. The later final app-mode physical
Save replay timed out at desktop-control access and the watchdog cleaned it
up, so that specific replay is not claimed. Automated entry/profile, package,
external Dev and regular model edit/save acceptance are clearly separate.

## Shared desktop appearance

OpenSpine consumes the independent `wang-gui-style-apple` library (exact public main pin
`fd6a530ae1207e884ba22adeaead95f505190073`) for
semantic theme tokens, canvas checkerboard colors, rounded buttons, exact-ID
segmented stage/category controls, fields, toolbars and inset panels. This
is an original Apple-inspired compact desktop style, not copied Apple OS
artwork or controls: actual window chrome stays with the native OS. The
default is dark; the title toolbar's Light/Dark button toggles the current
session's appearance without modifying project/history. Both appearances
retain the established Modeling/Animation workspace sizes and semantic IDs.
No proprietary assets, fonts or original reference screenshots are included.

The focused native 1280×800 M4 OpenGL `EditorStyleWorkspaceProbe.wang`
renders Dark Modeling, Light Modeling and Dark Animation, changes tabs,
selects a slot, switches appearance and Animation via actual registered
controls, checks dock separator geometry and asserts exact unchanged model
bytes. This is actual framebuffer and app-action evidence, not a reference
pixel comparison or physical input/platform sign-off.

### Sampled glass material

Floating stage navigation, camera and transform controls consume the shared
style library's real sampled glass material; dense Tree/Inspector/Timeline
content remains solid and legible. Draw the underlying scene and header
backplates before the first glass request, then draw material/foreground
once. Seven nonoverlapping Modeling panes share one immutable GPU snapshot;
the style implements weighted blur, rounded mask, radial edge refraction
and rim. The Solid/Glass toolbar toggle requests reduced transparency, which
uses an explicit solid fallback with zero sampled snapshot. Unsupported
backends also fall back without reporting sampled material. Captions now use the shared GPU alpha glyph-mask rendering over the
sampled surface with a bounded translucent contrast scrim where necessary;
opaque captions remain an explicit unsupported-path fallback.

Actual native macOS M4 CGL 1280×800 `EditorGlassWorkspaceProbe.wang`
verified 7 sampled panes/0 fallback/1 snapshot and 22 alpha-masked captions
/0 opaque captions, Solid reduced
transparency 0 sampled/0 snapshot, dark Animation and light Modeling, exact
semantic actions and unchanged project bytes. `tools/VerifyGlassFrames.py`
compared real sampled/reduced framebuffers: stage 13,386, camera 8,388,
transform 13,134 changed material pixels, 6,873 unchanged underlying viewport
sample points. The affected native rigid PNG and weighted PNG probes passed
all four exact source colors and animated movement (changed masks 29,319
and 67,649; source/asset unchanged). Mac remains on its proven CGL path:
a separate experimental Metal host texture-color parity gate failed and
was not adopted. Other platforms and physical input remain independent.

```sh
wang build tests/EditorGlassWorkspaceProbe.wang -o build/GlassWorkspaceProbe
./build/GlassWorkspaceProbe/openspine examples/ClockworkBirdMeshPreview.spx build/GlassWorkspaceProbe/Glass.bmp build/GlassWorkspaceProbe/Solid.bmp build/GlassWorkspaceProbe/Animation.bmp build/GlassWorkspaceProbe/Light.bmp
python3 tools/VerifyGlassFrames.py build/GlassWorkspaceProbe/Glass.bmp build/GlassWorkspaceProbe/Solid.bmp
```

## Workspace layout (source-informed first pass)

The native desktop window defaults to 1280×800. Its independently implemented
workspace follows the reference application's layout structure: a compact
32px title toolbar, centered 38px six-stage selector (Modeling, Mesh,
Constraints, Animation, Graph, Preview), dark 24px checkerboard viewport,
right-side stacked Tree and Inspector, and an Animation workspace with a
168px clips list and full-width bottom timeline occupying 30% of the
remaining content height. The five Tree tabs display the model's bones,
attachments, native default skin entry, relative images and supported IK.
Modeling opens without a timeline. The Dopesheet shows real selected clip
transform keys, and Graph plots the evaluated selected-bone rotation (read-only
curve preview). The Animation/Graph transition preserves the cursor.

Native macOS M4 OpenGL capture with the original synthetic
`examples/ClockworkBirdMeshPreview.spx` verified Modeling, Animation and
Graph at 1280×800; the dedicated registered-control probe selects bone,
slots/mesh, clip, scrubs and switches Graph, then asserts serialized project
bytes are unchanged. It is not a physical pointer test. No reference app
pixels or private art are included. This is a source-informed layout stage,
not a pixel comparison or a claim of complete original workflow parity.
Remaining dock/workspace features, camera interaction fidelity, tree visibility toggles
editing, editable curve tangents remain open; timeline key drag is supported as described below. Zoom and pan are supported as described below.

```sh
wang build tests/EditorWorkspaceWindowProbe.wang -o build/WorkspaceProbe
./build/WorkspaceProbe/openspine examples/ClockworkBirdMeshPreview.spx build/WorkspaceProbe/Modeling.bmp build/WorkspaceProbe/Animation.bmp build/WorkspaceProbe/Graph.bmp
```

### Timeline axis and key-time editing

The Dopesheet uses the pinned toolkit's bounded integer timeline geometry,
with microsecond display mapping (existing stored key times are selected
exactly). Zoom +/- halves/doubles the visible span, pan arrows move by 25%,
Fit restores the complete clip, and mousewheel pans or Ctrl+wheel zooms
around the pointer. Snap enables a 10ms grid for cursor scrubbing; it does
not change existing key times. Click a displayed key marker to select that
bone and exact time, then use Key -10ms/+10ms or Delete. Time edits preserve
all three transform channels and outgoing SPX/6 step mask, reject a occupied
exact destination / out-of-clip time, and create a single undo transaction.
A tiny sub-microsecond clip can only display one integer unit; its precise
stored time remains intact. No physical wheel/pointer drag acceptance is
claimed. Graph sampling follows the visible span but curve tangents remain
read-only.

Scoped `KeyMove.test.wang` passed VM/native 1/1. Actual macOS M4
OpenGL 1280×800 `EditorTimelineWorkspaceProbe.wang` verified zoom,
pan, 10ms snapping, exact 500ms key selection, move to 510ms, Undo exact
model-byte restoration, selected marker rendering, and Fit. Strict editor
ownership passed. Ctrl+wheel routing exists but this registered-target
probe invokes button actions, not physical mouse wheel events.

### Captured timeline marker drag

Dopesheet markers select exact stored key times. Focused primary-down tries
native pointer capture; movement exceeding two pixels renders a teal
candidate marker and exact time preview without editing the project.
Pointer coordinates use the same visible axis and optional 10ms snap.
Release attempts one checked move; Escape, focus/capture loss, no movement
or a colliding destination leaves the project/history unchanged. This
preserves SPX/6 masks and transform values. A physical pointer acceptance test
on a focused desktop session is still required.

Tiny `KeyDrag.test.wang` passed VM/native 1/1 with no-move, cancellation,
collision, multi-update/single-transaction and exact Undo recovery.
Actual M4 native 1280×800 `EditorKeyDragWorkspaceProbe.wang` followed a
registered 500ms marker, rendered a 621.622ms preview diamond, released
through the pure transaction state and verified exact Undo. The probe
conditionally asserts capture is refused if its native window lacks focus.
It does not synthesize or claim physical mouse events.

### Viewport camera

The visible workspace now has independent camera Fit, zoom +/- and directional
pan controls. Mousewheel zooms with the nearest pointer-relative anchor
and the empty viewport allows primary-button pan using native pointer capture.
Camera zoom is bounded 12.5%–800% relative to the stable setup framing;
offsets are bounded. Capture/focus loss or Escape restores the drag's
original offset; release commits only camera state, never project data or
history. Selecting bones/regions/meshes still uses the existing higher
priority projected hits. Reload restores Fit.

The tiny `CameraState.test.wang` passed VM/native 1/1, covering anchor
geometry, bounded zoom, drag commit/cancel and exact model preservation.
Actual 1280×800 M4 native `EditorCameraWorkspaceProbe.wang` uses registered
buttons; a projected bone marker moved exactly +32 px with Pan Right, moved
again at 125% zoom, and returned exactly to its original location on Fit.
The camera framebuffer was rendered and inspected. Live physical pointer,
mousewheel and focused OS capture remain unverified, not claimed.

### Resizable workspace partitions

The reference-inspired default workspace can resize its right-side panel
stack, the Tree/Inspector horizontal divider, and the full-width Animation
timeline divider using native four-pixel captured splitters. Modeling and
Animation retain separate Tree divider positions within a session. Minimum
left/right and upper/lower sizes enforce valid layouts; native focus loss,
Escape or a resized window cancels the active drag. These sizes are view
state only, not SPX project data. Full floating/multiwindow docking remains open. The Inspector now scrolls
within the resized pane with a fixed header, wheel routing and clickable
scrollbar track. Scroll offsets are bounded and reset when selecting a new
object; only controls clipped to the visible content region register hits.
The M4 1280×800 Inspector probe shrank the panel to 200px, confirmed a lower
region-to-mesh action was inaccessible before scrolling and visible afterward,
while the upper edit-path action was clipped. Exact model bytes stayed the
same; no physical wheel event was injected.

Actual M4 native 1280×800 `EditorDockWorkspaceProbe.wang` verifies three
exact registered separator rectangles, conditional unfocused grab refusal,
and a resized layout (right panel 307→387px, upper content 507→437px,
tree 253→203px), rendering and exact model preservation. The probe uses
toolkit setters to model completed resizing; it does not inject or claim
physical pointer capture. Existing registered workspace probe also passed
with the splitter geometry. The toolkit's focused lifecycle is tested
separately in its own pure tests.

### Hierarchy expansion, search and reveal

The Tree uses the reusable Wang GUI stable-ID projection. Parent-first bones
are displayed hierarchically with rigid attachments under their bound bone,
and mesh/IK records remain separate when they do not have a single ownership
bone. Caret hits collapse/expand descendants. Search accepts bounded UTF-8
text and case-insensitively shows matching labels and their ancestors; clearing
search restores the stored collapse state. Reveal unfolds the selected path
and scrolls into view. Each of the five tabs keeps its own expansion state.
Model edits/Undo trigger a projection rebuild retaining identifiers that still
exist. Slot/mesh IDs are stored model IDs; bone identities use unique names
within the current skeleton, not persistent asset GUIDs or rename tracking.
No decorative visibility toggle is presented as working behavior.

The app-level bounded `HierarchySession.test.wang` passed VM/native 1/1
with the full 256-bone parent chain plus attached leaf (depth256), retained
collapse across setup edit/Undo and stable leaf reveal. Actual M4 native
1280×800 `EditorTreeWorkspaceProbe.wang` followed registered collapse,
search field/clear, Reveal and tab targets, rendering a filtered three-row
Body → Wing → Feather ancestor path while retaining hidden selection, and
verified exact project bytes unchanged. Search text is injected into the
registered app action, not a physical IME test. Existing native registered
edit/save/history probe passed too. Persistent GUIDs, drag reorder,
visibility editing and real keyboard/IME acceptance remain open.

## Rigid regions (SPX/2)

Open `examples/ClockworkBirdRegions.spx` in the native editor. The hierarchy includes named regions after bones; select a region row or its gold center handle in the viewport. The inspector exposes the immutable slot ID, bound bone and asset-path metadata. Setup mode supports transactional local X/Y/rotation/width/height edits using the same undo/redo and explicit save/reload path. Animation mode previews the rigid region following its bone, and does not edit region geometry. The viewport uses the same checked four-corner target-pose transform as the model: two GPU-rendered solid-color triangles with outlines and selection tint. Setup camera framing includes region bounds, and remains stable during playback. Asset paths are metadata by default; explicit Solo PNG and scene Textures preview can load checked project-relative files as described below.

![Actual rigid region preview on macOS](EditorRegionNativeMac.png)

The original two-region SPX/2 fixture contains no image files or third-party art. Real native M4 OpenGL probe loaded it, selected WingArt by a registered target (both hierarchy row and projected center handle present), edited width 65→70, undid and redid exact serialized states, saved/reloaded a new 772-byte SPX/2 file, and scrubbed to 499 ms. It verified the animated far corner changed and captured 1120×760 actual GPU output: 11,996 exact selected region fill pixels and 20,328 unselected fill pixels. Raw BMP SHA-256 `15868a108e8bba9480b386bcf7061d7b40216f15fe24cd34413367df1294726c`. State suite VM/native 6/6, editor and region probe strict ownership checks passed. Physical mouse input and sustained large-slot playback are not verified.

```sh
wang build-bin tests/EditorRegionWindowProbe.wang --backend native --no-plugins -o build/region-probe
./build/region-probe/openspine examples/ClockworkBirdRegions.spx build/region-new.spx build/region-frame.bmp
```

## Weighted meshes (SPX/3)

Open `examples/ClockworkBirdMeshPreview.spx`: the original sample combines the two rigid regions with a four-vertex / two-triangle weighted mesh. Select a mesh row or the purple first-triangle center marker. The read-only inspector displays stable ID, vertex and triangle counts, blended vertex/influence counts and asset metadata. Existing bone/region selection and property workflows remain intact. Actual CPU-skinned vertex positions come from `skin.TransformMesh` on the already evaluated poses and checked persisted indices; native wang-gui draws the two-dimensional filled triangles and their edges on GPU. The setup camera includes mesh bounds and stays stable during scrubbing. UV/path metadata is not read as an image. No GPU skinning, textured rendering, mesh authoring or atlas support is claimed.

| Original setup pose | Animated preview at 249 ms |
| --- | --- |
| ![Native setup mesh framebuffer](EditorMeshSetupMac.png) | ![Native animated mesh framebuffer](EditorMeshAnimatedMac.png) |

The exact original SPX/3 fixture is reproducible without proprietary art:

```sh
wang run tests/GenerateMeshPreview.wang -- examples/ClockworkBirdRegions.spx build/mesh-preview.spx
wang build-bin tests/EditorMeshWindowProbe.wang --backend native --no-plugins -o build/mesh-probe
./build/mesh-probe/openspine examples/ClockworkBirdMeshPreview.spx build/mesh-setup.bmp build/mesh-motion.bmp
```

Held compiler SHA-256 `dd31316fba78d8c990db11098b589ba6147e3691e6b8e23ffc1c981db18e0a22`; strict checks passed on editor, generator and probe, focused editor state VM/native 7/7. Actual Apple M4 OpenGL native registered-control probe selected the weighted mesh from two registered hit regions, switched between mesh/region/bone selection, verified the blended setup vertex at (80,-35), scrubbed at 249 ms, verified changed weighted CPU positions and unchanged serialized model. The two true 1120×760 native GPU framebuffers contained 25,238 and 27,109 exact selected mesh fill pixels respectively, with 11,951 differing fill positions. Raw BMP SHA-256 setup `12e4572213257de77c0510c333538368519bb52ab395a4b8fe4b1799dce853e5`, animated `99246ff2007c6e9f8ee922a084ac2e8dea7fa87b0eff21d9d07a0477a4b02b90`. The affected SPX/2 registered-control native probe also passed after this change. These are functional rendering receipts, not performance or GPU skinning benchmarks.

## Native evidence

![Initial real macOS native editor framebuffer](EditorNativeMac.png)

On Apple M4 macOS arm64, the authorized current Wang debug compiler built the editor with native AOT, plugins off, and the wang-gui OpenGL hardware backend. Actual window dimensions: 1120×760. The screenshot shows the original Clockwork Bird rig with Wing selected, scrubbed at 249 ms, an inserted key, and a successful explicit reload from an owned 600-byte `.spx` test file. The raw BMP SHA-256 was `aac2d4ed8555a7b07fa871b45e0fc14c685d8463a89a5ecdaa0d69412e653d21`; the PNG is a lossless conversion of that actual framebuffer, not a mockup.

Focused state tests: initial VM/native 3/3; current transactional editor VM/native 5/5 (exact snapshot restoration, invalid/no-op preservation, branching, playback guard). Strict ownership checks for editor and native probe passed. The integration probe performed the same app actions as registered button/hit targets: hierarchy selection, setup mutation, animation switch, timeline scrub, key insertion, play/pause and explicit save/reload. A second native probe added Undo/Redo of setup edits and key mutations, exact serialized-state assertions, branch truncation, save/undo/redo restoring the saved marker, and successful reload with history reset. macOS arm64 1120×760 GPU framebuffer SHA-256: `aab552cbdabd1c675df9a1341d0e4ae8ca0e5481e33fb05aae371bb76f2bc71b`. It invokes registered targets programmatically in its own native window, not physical OS mouse events.

```sh
wang test tests/EditorState.test.wang
wang test tests/EditorState.test.wang --native
wang check src/EditorMain.wang
wang check tests/EditorWindowProbe.wang
wang build-bin tests/EditorWindowProbe.wang --backend native --no-plugins -o build/editor-probe
# Use a new, non-existing scratch .spx and an explicit PNG-convertible BMP path.
./build/editor-probe/openspine build/probe-new.spx build/probe-frame.bmp
```

A separate wang-gui migration verified package/source tests VM 4/4 and native 4/4, plus a 760×500 GPU window readback. Direct strict checking of the entire underlying wang-gui source remains incomplete (563 inherited diagnostics observed). Linux/Windows native editor, physical input, sustained playback memory, constraints/IK UI, texture/image loading, mesh/weight authoring, deform and atlas editing, key dragging and proprietary Spine interoperability are not claimed by this first release.

# 中文使用说明

OpenSpine 使用纯 Wang 与 wang-gui 创建真实桌面窗口。左侧为骨骼树，中间为实时骨架，右侧可编辑局部位移、旋转与长度，底部是关键帧时间轴。Setup 修改绑定姿势，Animate 编辑关键帧；点击时间轴定位，Play/Pause 或空格播放和暂停。Save 明确保存到命令行指定的 `.spx`；未保存修改存在时拒绝 Reload；退出不会自动写入。Undo/Redo 按钮提供精确项目快照恢复，最多 32 个状态 / 8 MiB 历史。撤销后新编辑截断重做分支，非法或无变化操作保留重做；播放时禁用撤销/重做，Save 保留历史，回到已保存状态恢复干净标记；Reload 成功后清空历史。未声明键盘撤销快捷键。无路径时仅预览原创示例，`--new` 仅接受不存在的新文件。

SPX/2 刚性区域预览：打开原创 `examples/ClockworkBirdRegions.spx`，在层级中选择区域或点击视口金色中心点，查看绑定骨骼、稳定 ID 和素材路径元数据。Setup 模式可以事务式修改局部 X/Y、旋转、宽高，支持撤销/重做及保存重载；Animate 模式仅预览跟随动画的实际四角几何。原生 GPU 两个实色三角形组成四边形，未读取素材文件，不声称纹理或图集渲染。真实 M4 窗口验证宽度 65→70，保存重载、499 ms 动画实际几何，选中和未选中区域分别回读 11,996／20,328 像素。状态测试 VM/native 各 6 项。

SPX/3 加权网格预览：原创四顶点、双三角形网格与两刚性区域一起展示。选择网格行或紫色中心标记，检查稳定 ID、顶点/三角形/混合顶点/影响数。CPU 使用已验证骨骼姿势计算加权点，GPU 仅原生实色三角形与边线，不声称 GPU 蒙皮、纹理或网格权重编辑。真实 M4 窗口回读绑定及 249 ms 动画两帧，选中网格实色像素分别 25,238/27,109，11,951 个填充位置变化；状态测试 VM/native 各 7 项，受影响的 SPX/2 原生探针复验通过。

图为 macOS M4 硬件原生窗口真实回读：选择 Wing，修改姿势和动画并在 249 ms 插入关键帧，保存后重新加载。初版状态测试 VM/native 各 3 项；当前事务编辑及撤销/重做扩展后 VM/native 各 5 项，编辑器及探针严格检查通过。第二次原生探针验证绑定姿势和关键帧撤销/重做、精确序列化恢复、新分支、保存状态标记及重新加载。探针触发真实注册控件的业务逻辑，但没有声称实际鼠标/键盘硬件验收。上述其他平台、资源/网格蒙皮、约束、完整编辑操作、长时间播放和 Spine 兼容性仍待实现或验证。

## Selected-key workflow

The timeline now exposes previous/next key for the selected bone, snapping to
its exact stored time rather than a rounded pixel. Delete is enabled only
when a key exists at that exact cursor, and it records one undoable snapshot.
Navigation leaves the project clean; playback prevents navigation or deletion.
The focused editor state suite passed VM/native 8/8. Actual macOS M4 native
1120×760 OpenGL probe selected the next key, deleted it, undid and restored
exact serialized bytes, then selected the previous key and completed the
existing save/reload workflow. Frame SHA-256:
`8975dd5a848775643c2cb5b6658d96212268df135d02c717c28ac77490453298`.
Registered native controls were invoked programmatically; physical mouse
interaction and key dragging remain unverified.

时间轴新增选中骨骼上一个/下一个关键帧及精确删除，删除进入撤销历史，
播放期间禁止删除与跳帧，导航不改变文件。macOS 实际原生窗口注册控件
验证删除/撤销、跳转、保存重载；VM/native 各 8/8，尚未验证物理鼠标操作。

## Setup hierarchy authoring

In Setup, selecting a bone reveals Add child and Delete bone controls in the
hierarchy. Creation gives a unique `BoneN` name, starting at the selected
parent's tip. Deletion refuses ancestors and any bone carrying animation keys,
region slots or mesh influences; the last bone cannot be deleted. Parent
minus/plus selects an earlier bone (or root), preserving local transforms
explicitly, not the world pose. All three actions use validated transactions
and bounded snapshot undo/redo. Animation and playback disable the controls.
VM/native state tests passed 9/9. Actual registered-control macOS M4 OpenGL
probe (1120×760) added a child, changed its parent, deleted the child and
verified exact saved project bytes and the clean marker. Frame SHA-256
`28793bef89ac66535fe407af718d8cc5b915aefb125c052a9f1fdb232cba58da`.
No physical mouse, viewport drag or arbitrary reordering claim.

Setup 支持选中骨骼创建子骨、删除无依赖骨骼及切换父节点（仅前序节点或根，
保留局部变换而非世界姿势）。事务撤销/重做，阻止删除带子节点、关键帧、挂件
或网格权重的骨骼。VM/native 各 9/9，真实 macOS 注册控件验证字节精确恢复；
物理鼠标、任意重排和视口拖拽尚未验收。

## Bounded selected PNG preview

Select a rigid region in a saved/open project and click Preview PNG; this is
explicit, never automatic. Only canonical relative `.png` references, a
8 MiB explicit bounded-large sandbox read, dimensions 1–4096, max 64 MiB decoded RGBA, noninterlaced 8-bit RGB/RGBA,
IHDR/IDAT/IEND and bounded selected small ancillary chunks are accepted. This
structural gate is not a general PNG decoder or a full CRC/metadata validator.
Native decode reads an owned temporary snapshot of the checked bytes; the
snapshot is removed after upload. At most one selected host-owned texture
is retained; hiding it, selecting a different slot, reload or shutdown
releases it. A missing/unsupported file leaves the solid region; D3D12 is
explicitly rejected because projected textures are unavailable there.

Mac M4 OpenGL native registered control probe (1120×760) used an original
99-byte four-quadrant 16×16 RGBA PNG beside a copy of an original project.
Four exact expected RGB colors occupied 10,834 setup pixels and 11,131
animation pixels; 17,113 pixels differed in the color masks. Source project
and image bytes unchanged; hide and missing-image paths passed. Frame hashes:
setup `0269b40181bf927872f032641df4c6c10c634076fab67c3b755d230b0367b0c8`,
motion `81761d37bb348e694968b7bdc25758bfb68b75ace4e0207eaf41bc428a3d40ad`.
PNG structural tests 2/2 in both VM and native; strict editor ownership and
probe checks passed. Reproduce locally:

```sh
wang check src/EditorMain.wang
wang build-bin tests/EditorTextureWindowProbe.wang --backend native --no-plugins -o build/texture-probe
python3 tools/VerifyTexturePreview.py build/texture-probe/openspine
```

Scope: selected rigid region only, no atlas, automatic loading, texture
cache, weighted mesh texture, sustained throughput, physical input or
Windows/Linux renderer validation.

## Selected weighted PNG preview

The same explicit bounded PNG gate and single owned texture now support a
selected mesh. Persisted normalized UV coordinates (top-left image origin)
and checked CPU-skinned vertex positions feed a single projected GPU texture
batch per textured mesh, before outlines and solid fallback triangles. This
is CPU skinning with textured GPU rasterization, not GPU skinning. Selecting
a bone/another attachment releases the texture; no project data changes.

Actual macOS M4 OpenGL registered-control probe with the original two-triangle
weighted mesh and tiny four-color PNG: 25,078 setup exact texture pixels,
27,040 motion pixels and 12,114 changed mask pixels. Hashes setup
`48964c3f30b5710fcbdbe394fc818ee3d88811448422828c49341c44afc27ed5`, motion
`04dd4c5ec567f02a7c9d5992df67dcabf7bdeecd3fe9b3e89e4b0bc81f6ed84c`.
Source project and PNG bytes unchanged. The affected rigid PNG probe reproduced
its prior exact frame hashes and 17,113 mask delta. Strict ownership/entry
checks passed. Reproduce:

```sh
wang build-bin tests/EditorMeshTextureWindowProbe.wang --backend native --no-plugins -o build/mesh-texture-probe
python3 tools/VerifyTexturePreview.py build/mesh-texture-probe/openspine --mesh
```

No general atlas/cache, UV editing, mesh authoring, GPU skinning, sustained
large-mesh profiling or other-platform validation.

## Setup attachment authoring

With a bone selected, Add region opens a draft for a project-relative image
reference. Apply validates the complete trial model and creates a uniquely
named 40×40 region on that bone. In Setup, selected regions can be deleted or
assigned a new relative asset path; selected meshes accept asset-path edits
without altering UVs, topology or weights. Drafts support typed text,
backspace by UTF-8 code point, Clear, Cancel/Esc and Apply/Enter. Traversal or
invalid paths leave both bytes and history unchanged; no image bytes are
written or copied. Successful actions participate in exact snapshot undo/redo.

Focused editor state VM/native 10/10. Actual macOS M4 native registered-control
probe opened the Add region dialog, injected the normal text-event handler,
rejected traversal, cleared and accepted a relative path, opened and canceled
an edit, deleted the region and restored exact original bytes/clean marker.
Frame SHA-256 `6afabfd2aaeb7b93ba8d00b5f825f7bb29bb1c63883f238f342ad8d5820687a4`.
Unicode path editing was verified in state tests; physical keyboard, IME,
mouse, file picker and asset importing/copying are not claimed.

## Create a rigid mesh from a region

Setup Convert to rigid mesh transactionally replaces the selected region with
four vertices, two triangles, top-left UVs and one full-weight influence per
vertex on the original bone. ID/name/path and geometric shape are preserved;
mesh rendering is after regions by the legacy implicit convention; an explicit SPX/7 order preserves the converted ID position. The action
is explicit and undoable; selected meshes also support transactional removal.
State VM/native 11/11 compared all four animated mesh points to the original
rotated region, verified canonical weights and exact undo. Native M4
registered-control probe converted, undid, selected the original region and
deleted it, restoring exact saved source bytes and clean marker. No arbitrary
triangulation, weight painting or physical drag input claim.

## Selected vertex two-bone blend authoring

Setup mesh inspector offers exact vertex selection, a candidate second bone
for a rigid vertex, and ±10% weight steps in integer million-units. For the
selected rigid/two-bone vertex, rebind both supported influences by applying
the inverse setup transforms to the existing setup-world point. This keeps
its setup position while changing its animated deformation. Existing 3/4
influence vertices or mismatched blend pairs reject edits rather than dropping
weights. Vertex navigation does not mutate the mesh; edits are undoable and
blocked during animation/playback. This is not multi-influence weight painting.

VM/native EditorState 12/12 plus a separate 1/1 3-influence rejection fixture
per lane: exact 100,000/900,000 units, unchanged all setup positions, changed
animated position and exact undo. Actual M4 native registered-control probe
converted a region, applied a blend step, navigated vertices, undid blend and
conversion, then deleted original region restoring exact saved bytes.
Strict ownership checks passed; physical input and large-mesh authoring
performance remain unverified.

## Static two-bone IK inspector

Select a child at its parent tip in Setup to enable Add IK. The editor creates
one SPX/4 constraint with the current world end point and inferred bend,
then selects its hierarchy row. A viewport cross marks the target and can
select the constraint. The inspector edits world X/Y in 5-unit steps, flips
bend, and removes the constraint; all edits participate in exact snapshot
undo/redo. Existing animation root positions drive evaluated IK, while
constraint editing is disabled in animation/playback. Save/reload persists
SPX/4; removal restores FK and original format. More than one constraint,
mixing, animated targets, noncontiguous chain geometry and other types remain
unsupported.

State VM/native 14/14. Actual macOS M4 native registered-control probe: add
IK from Feather, change world Y, flip bend, assert solved endpoint equals
target in Setup and scrubbed animation, save/reload, remove and undo to exact
saved SPX/4 bytes. 1120×760 setup frame SHA-256
`b701ef5f68fc0e8afba3bd53150f54f3a7282aee04c8d33167d8c1cc49ac9ced`, motion
`6fcf73405adc843dab6d45a87a46cdf0092458e491872ea67d2c4c3753471fa0`.
Actual window registered controls were invoked programmatically; physical
mouse target dragging and original editor full IK parity remain unverified.


### Static attachment ordering

Modeling region/mesh Inspector displays the current layer number and exposes
Back/Front when a neighbor exists. Each action swaps two exact stable IDs in
the unified renderer list, preserves selection and model properties and is
one undoable transaction. Animation/playing/draft mode cannot mutate it.
Legacy projects render regions then meshes, unchanged unless explicit order
is chosen. The actual M4 CGL synthetic registered-control probe
`tools/VerifyDrawOrder.py` verified 24,788 overlapping mesh→region pixels
and exact Undo restoration, with source bytes unchanged. It is not physical
pointer or atlas/animated-order acceptance.


### Selected shared-PNG atlas cropping

With a selected region or mesh and an explicitly loaded PNG, Use crop sets
the full image subrectangle; the Inspector Atlas X/Y/width/height controls
make one-pixel transactional edits, Clear crop restores whole-image mapping.
Retained actual GPU image is reused on valid crop changes and Undo; a
different selected asset releases it. Out-of-bounds persisted crops refuse
preview and retain model/asset bytes. Actual M4 CGL synthetic 32×16 atlas:
25,200 rigid and 25,021 weighted exact-color pixels, zero colors from the
other half. Invalid CLI candidates leave source, output and asset intact.
This is selected preview, not multi-attachment texture caching or packing.


### Native cubic Graph authoring

Graph Inspector channel tabs select X, Y or rotation. Select an actual key
marker with a next key, use Ease cubic or Linear, adjust H1/H2 normalized
time by 5% and absolute component values by five units. Each valid edit is
one undoable transaction; invalid endpoint adjacency, conflicting step or
control order refuses mutation. Graph displays sampled native exact cubic,
includes control extrema in display range, and exact selected markers are
registered controls. Actual native M4 CGL changed 972 cyan graph-line
pixels and exact graph mask returned after Undo. Free pointer handle drag
and mixed-source interval splitting remain open.

### Source sampled Graph mode

SPX/10 preserves the source 4.3 sampled curve distinctly. Graph shows
a "4.3 sampled (preserved)" label; numeric native handles are intentionally
not offered until explicit Ease cubic converts the chosen component, or
Linear removes it. Actual native CGL conversion from imported source
sampled X to native cubic changed 2,072 graph-line pixels; Undo restored
the original sampled curve/graph mask exactly. Other source mode contexts
remain unchanged; no claim of full original runtime parity.


The selected PNG candidate now uses the distinct Wang 8 MiB bounded-large
held-file API; original default byte-read cap unchanged. Actual same-dimension
2048×1100 low/high-entropy PNGs (12,477/1,529,073 encoded bytes) both rendered
native crops and Undo while retaining source and companion data.


### Event occurrence authoring and preview dispatch

Dopesheet New event type creates a deterministic definition, the event
lane Add creates a stable ID at the cursor, and marker clicks select
occurrences by exact ID. Definition arrows affect subsequent additions;
event Inspector edits time ±10ms, int/float values, defaults, deletion
and previous/next occurrence navigation. Duplicate markers at a time
can be reached through previous/next even when visually overlapped.
Explicit text payload and custom definition names are exact CLI authoring;
audio is not played. During ordinary forward preview playback, the
event cursor dispatches exclusive-from inclusive-to including initial
zero and loop boundaries, status shows total fired and last name. Seek
does not dispatch. Actual M4 CGL registered controls, value edit,
one-wrap playback and exact model Undo changed 9,295 lane pixels and
restored all of them. The Dev semantic marker IDs remain real registered
controls; no invented OS input.


### Animated draw order authoring

Animation attachment Inspector Back/Front creates or edits a full key at the
exact cursor. Dopesheet Key order records current held order, Remove order
removes an exact key; the dedicated lane's key ID combines clip and exact
binary64 frame identity. Renderer evaluates held order independent of
region/mesh storage, and playback wrap naturally restores start. Actual
native overlap gate switched 24,788 pixels at exact time, with all pixels
restored on wrap and Undo; real registered Save and reopened bytes match
native CLI output. Source 4.3 offset import is bounded to current supported
one-region-per-slot subset.


### Native logical slot and discrete alternative switching

The independently authored SPX/13 logical slot group owns stable geometry
membership and setup active/hidden selection. Existing region/mesh rows
remain selectable even if currently hidden in the viewport; Inspector
Activate/Hide applies setup selection or an exact animation key. Dedicated
Attachments lane markers select exact group/time. Full draw-order keys retain
contiguous group members and Back/Front moves the whole logical layer.
Actual Mac M4 CGL with GUI 9b08d1b and style f4388fc:
24,768 overlapping pixels switched region→mesh then hidden; playback-wrap
and Undo restore every selected overlap pixel. Registered Save reopens
byte-identically to CLI keys. Supported source default-skin region alternatives are described below; no multi-skin claim.

### Imported logical slot hierarchy

Default-skin alternate regions import into a stable logical group while
geometry keeps its original display name and deterministic ID. Bones/Slots
Tree includes actual logical slot parent rows with selectable children;
selecting a group chooses current active member (or a hidden group's first
member for editing), and Inspector displays the readable active name.
Source-created attachment markers are exact stable IDs. Actual source-shaped
Mac M4 CGL fixture: 17,462 overlapping selected-region pixels changed on the
source switch, hidden at null, restored at later key, and source-key
replacement/Undo restored the original model and pixels. Ordinary typed Dev
strict check passes with logical group parent links/selected group context;
actual offscreen group protocol acceptance remains separate from the prior
general semantic native app proof.

## Arbitrary mesh topology and exact influence authoring

Modeling mesh Inspector (scroll below atlas/group): select the vertex, adjust
setup-world X/Y by five units and U/V by 0.1, select an influence, transfer
100,000 units (or the available positive remainder), remove it to the largest
remaining influence, or add a distinct candidate up to four. Transfers use a
deterministic largest-other tie break by bone index; all persisted weights
remain positive and total exactly 1,000,000. Rebinding preserves the setup
point while animation uses the changed weighting. Each authored change
records one Undo transaction. The earlier two-bone shortcut is retained.
Exact topology and arbitrary integer values are available through the CLI
(see [SPX mesh commands](SPX.md#arbitrary-mesh-authoring)); pointer drawing,
automatic triangulation, deform keys, and multiple source skins are not
provided by this stage.

Actual native Mac M4 CGL synthetic three-bone-to-four-bone Inspector action
verified setup point equality and animated CPU position change independently
of the GPU triangle mask. The real framebuffer changed 2,647 selected-mesh
pixels at the same animation time, and registered Undo restored the exact
mask and original encoded model. No physical pointer or GPU skinning claim.

### Original weighted mesh preview

The supported original JSON mesh subset imports directly into the same
editable native weighted representation, including unweighted mesh
alternatives and mixed region/mesh draw order. The exact original vertex
encoding/runtime was consulted privately; all public fixtures are independent
synthetic projects. Actual M4 CGL frame readback showed 7,732 changed
weighted-mesh mask pixels at the sampled motion and 43,064 changed mask pixels
when the original attachment timeline switched to its rigid alternative.
CPU positions were checked independently (the synthetic first vertex moved
from X=-70 to X=-45 at t=0.5). No arbitrary nonunit weights, hull/edges,
deform, multiple skins or bit-identical original renderer claim.

### Mesh author metadata overlay

SPX/14 preserves bounded original hull count, raw edge endpoints and index
convention, optional source size and null/absent field presence. Selected
Setup mesh displays the hull (gold) and explicit edges (cyan), plus counts
and optional dimensions in its Inspector. This is an authoring overlay,
not an inferred triangle or texture-size conversion. Clear metadata
is an explicit Undo-able action. Actual CGL framebuffer readback: 618
cyan edge pixels disappeared on Clear, and exact Undo restored the mask
and encoded model. For arbitrary metadata values or edge editing use CLI;
topology changes fail closed until explicit clearing.

### Mesh deform timeline editing

Select an active mesh in Animation mode, scrub to the desired time, scroll
the Inspector to Deform, select a vertex and its local bone influence, then
adjust X/Y in five-unit increments. The edit creates or replaces one key;
source mode and outgoing interpolation are retained, with explicit linear/
stepped toggle and removal on a keyed frame. The selected mesh has a timeline
lane with exact stable key IDs for scrubbing. Setup experience remains
separate; geometry/influence edits fail while deform keys reference the
layout. Inactive alternatives do not author through the visible Inspector.
No physical-pointer or cubic/automatic deform editing claim.

Native M4 CGL synthetic original-source test independently verified
weighted source sparse remap, CPU world X=-40 at t=.5, followed by a
registered local X+5 key edit changing the weighted world point by +1.25.
The same-time GPU selected-mesh mask changed 336 pixels. Stable timeline
hit, registered Undo, exact original encoded model/mask all verified.

### Sampled source deform curves

For a valid imported sampled cubic source segment, the Deform Inspector
offers explicit "Sampled cubic → linear" with Undo. Interior arbitrary key
edits disable until explicit linearization, avoiding implicit curve splitting.
The original pure reference progress was independently evaluated on small
synthetic samples (including a 0.9 raw endpoint); six checked values match
within 1e-12. Actual M4 CGL selected mesh at the same t=.5 changed from
X≈−41.06258 sampled to −40 linear, with 319 real framebuffer mask pixels
changed and exact Undo restored.

## Persistent asset GUID browser

Enable the catalog from Images on legacy projects (Undo-able explicit
migration) or with the CLI. The catalog uses the Wang GUI asset browser
model rather than attachment row ordinals. Select a path-independent
`asset:<guid>` row, search by GUID or path, Reveal to clear a hiding filter,
and inspect the asset's stable GUID plus distinct bound attachment IDs.
Selecting a reference opens that attachment in Slots; two references to one
atlas retain individual crop rectangles. Refactor path references opens an
explicit guarded metadata-only dialog, retains GUID/selection, and updates
all bound attachments while preserving crop data. The action does not move
files or claim a combined filesystem/project transaction.

Actual native CGL fixture: the same GUID row moved from visible index 1 to
0 after filtering, remained selected while hidden, and returned after
Reveal. Registered metadata path change and Undo preserved exact document;
the independently externally moved two-pixel atlas rendered 69,614 red
and 34,553 green pixels through its two bound attachments. Actual packaged
dual isolated offscreen Metal Dev application independently verified semantic
treeitem query, stable ID, typed guarded refactor field (traversal refused),
Undo, verified capture, and unchanged second instance. No physical pointer,
Windows current profile, or production-scale asset corpus claim.

## Multi-skin selection and placeholder timelines

The Skins tab shows distinct native skin IDs/names and current active variant
set. Selecting a skin overrides shared logical attachment placeholders with
that skin's geometry and default fallback, preserving the sole selected
skin as an Undo-able model edit. Slot tree labels append the variant skin
name to disambiguate identical attachment display names. Managed slot
Inspector's Use name/Key name selects a placeholder (not a skin-specific
geometry ID), Hide clears it, and stable skin placeholder timeline keys
support exact time selection. Source-specific deformation remains bound to
its explicit skin's geometry. Native skin construction is described below. No linked mesh, skin-required constraints or physical input claim.

Actual M4 CGL original-shaped synthetic project: registered skin selection
changed 57,265 region→mesh pixels, 52,685 default fallback pixels, and
17,677 alternate-only attachment pixels disappeared on explicit hide.
Selected skin Undo restored the exact encoded model and setup mask;
attachment/draw order and source skin-specific deform CPU results were
checked independently. The existing SPX/1–17 format remains unchanged
without skin variant tables.

### Native skin authoring

For an existing project, Skins → Enable native skins explicitly creates
managed placeholders from current attachments/groups and migrates held
selection keys. New skin creates an empty override set (default fallback);
Clone active copies explicit variants and selects the newly authored skin
in one history transaction. In Slots, managed nondefault skin Inspector
can Clone default override or Remove override (explicit fallback, subject
to referenced delete guards). Native geometry remains independently editable;
exact skin/placeholder/variant construction, custom geometry binding,
renaming and guarded delete are also available through CLI.

Actual M4 CGL registered native workflow: enable, clone, edit clone-region
width independently, Save byte-identical to equivalent CLI, 3,891 changed
framebuffer mask pixels, exact Undo. Then New skin, registered clone default
override and remove override restored fallback. No arbitrary physical file
operations or implicit remapping.

### Slot and attachment tint

Select a region or mesh and expand Tint in the Inspector (scroll if needed).
Setup supports Slot and Attachment target colors; Animation selects/evaluates
slot color and changes channels at the current cursor. Exact timeline diamonds,
outgoing step toggle, remove key and Undo are available. Actual M4 native CGL
probe verifies half-alpha PNG region compositing and unweighted mesh
texture compositing, solid preview, registered Alpha key edit and exact model/
viewport Undo: 114,220 pixels before, solid and edited each match the expected
single-alpha blend and 14,086 for the mesh. This is a synthetic small fixture, not
original editor pixel parity.

### Normal-inheritance affine scale

Select a bone, open Scale in its Inspector, edit signed X/Y in Setup; in
Animation this edits the current cursor's independent scale key and retains
source multiplier semantics. Exact scale timeline markers, outgoing step
and explicit reset/remove support Undo. Zero-setup source multipliers must
be authored through CLI since absolute Inspector values cannot invert zero.
The viewport shows the actual matrix-transformed joint axes, regions, and
weighted geometry. Native M4 CGL synthetic gate: 25,716 red and 26,529 green
texture pixels in reflected horizontal order, 4,115 region and 874 mesh mask
pixels changed by the registered source key edit, exact Save/Undo. No local
shear or nonnormal inheritance editor claim.

### Scene PNG texture cache

The toolbar **Textures** toggle is opt-in and separate from the Inspector's
**Solo PNG** workflow. Scene mode renders visible region and mesh attachments
in their checked draw order, preserving per-attachment atlas crop, weighted
deform and straight-alpha slot/attachment tint. Preview stage suppresses
region/mesh editing overlays; Modeling and Animation retain them. Existing
solo preview remains the crop-authoring path. Unsupported, missing, invalid
crop, or over-budget attachments show their usual solid tinted fallback.

- A project-relative active PNG uses persisted asset GUID when available,
  otherwise the exact normalized path; one shared atlas GPU texture, separate
  crops. Frontmost 16 distinct active references are admitted, the toolbar
  counts ready assets / **all** active unique PNG references (not attachments).
- Maximum 16 resident slots and 64 MiB aggregate decoded RGBA pixel accounting,
  each encoded read ≤8 MiB, each image ≤4096 per dimension. At most two
  checked admission attempts per rendered frame; inactive entries are evicted
  by oldest visible-use epoch, ties deterministic slot order; failed/budget
  entries retry only on relevant metadata/visibility or explicit refresh.
  These are texture accounting bounds, not a whole-process RSS/device allocation guarantee.
- Each visible reference receives a metadata recheck at most once per second
  during steady visibility, earlier on topology/path change; changed length or
  mtime invalidates the old texture. Refresh discards/reloads current entries
  even when metadata is unchanged (e.g. same-size/same-mtime replacement).
  No directory scanning, no asset writes or unbounded read; all GPU uploads
  use an owned short-lived snapshot of the held bounded checked bytes.
- Toggling off, reload, switching to Solo PNG and shutdown release the cache.
  Wrong-host release fails closed, retains accounted bytes and can be retried
  on the owning view. Verified Dev frame context includes cache revision,
  ready/requested/admitted/pending counts, byte accounting and failure state.
- macOS CGL actual native scope; existing selected Metal backend primitives
  verified independently, scene default CGL. DX12 projected-texture path
  remains explicitly refused until actual app acceptance. No animated atlas
  packing, other image formats, or unbounded resource streaming claim.

Actual synthetic M4 CGL 1280×800: shared atlas left/red 20,904 and right/green
20,636 exact pixels simultaneously, moved red 20,904 (zero reloads), changed
file yellow/magenta each 20,904 (one reload), 14,468 expected half-alpha tinted
mesh pixels, 20,790 missing solid pixels and zero old atlas colors after
refresh. Missing file recovers, forced refresh rereads unchanged stamp,
12-byte two-slot residency and one deterministic inactive eviction, 8-byte
refusal without busy retry, wrong-host release retains 12 bytes and correct
owner clears to zero. The tiny fixture project bytes, other PNGs and replacement
source are unchanged; only a synthetic test asset is intentionally replaced.

### Normal local shear

The bone Inspector has an independent Shear panel beside Scale. X/Y angle
controls edit setup degrees or insert/update the selected axis at the current
Animation cursor; source-relative keys retain source mode, exact marker IDs,
outgoing step and Remove/Reset with Undo. Native scale and source shear may
coexist; the viewport evaluates full affine columns and draws the same solid
mesh/texture geometry. No approximation to a rotation-only pose.

Independent frozen Wang 1.0.9 native CGL smoke: 7,462 red, 7,880 green and
3,199 weighted mesh mask pixels, 8,896/11,067/1,534 mask positions changed
by a registered source shear X key edit, Save byte-identical CLI, exact Undo.
All fixtures synthetic; source/PNG and original older files unchanged.

The exact merged Wang 1.0.10 compiler SHA-256
`35f2e625b11b2976bb646ea1b2ea1d656bec898b7ce970b9dbd0c335d49573df`
repeated the focused source/native CGL gate with identical counts, Save/Undo;
VM/native 2/2 each, strict ordinary and typed Dev ownership clean.

### Convex clipping attachment

Clipping has a distinct Tree row and mask outline/vertex handles in editing
workspaces, no image resource. Select Clipping to inspect end slot, choose a
vertex, adjust local X/Y with checked convexity, alter draw order, or remove;
setup bone Inspector can create an independent square mask. CLI provides exact
polygon/end/insertion authoring. Preview stage with Scene Textures shows
clipped region/mesh images without editing outlines. Save and Undo preserve
native project bytes exactly.

Actual merged Wang1.0.10 CGL synthetic gate: left red15,180 / right green0
(clipping does not remap UV), half-alpha weighted mesh5,562 expected blended
pixels, and yellow5,280 unaffected after the end slot whether hidden or active.
Mask clear exposes green17,464 and alpha mesh13,321 with independent camera
fit. Registered vertex edit changed232 masked pixel positions; exact Undo
restores the prior mask/texture pixels, registered Save equals CLI output,
remove/create/Undo returns exact prior model. No original full renderer
parity or physical pointer claim.


### Mesh setup viewport vertex drag

Select the Mesh stage and a mesh. Its visible vertices receive topmost
selectable handles, with the selected vertex highlighted. With a focused
native window, a primary pointer capture on a handle starts a screen-to-world
delta gesture; the camera fit is frozen until explicit Fit/reload, so previews
and commits do not jump when bounds change. The temporary geometry and UV
preview are rendered without modifying project or history. Release commits
the exact weighted inverse-bind move as one Undo; Esc, capture or focus
loss cancels. Deformation-bearing geometry, stale model and invalid
coordinates/inverse-bind refuse the move. The Dev registered semantic
handle action selects only, not remote OS pointer injection. Actual native
registered handle/coordinate and textured mask acceptance uses synthetic
geometry; physical focus and mouse movement remain a separate gate.

### Selected-bone setup weight brush

In the Mesh stage select a visible mesh without deform keys and choose Paint
weights. Pick the target bone, Add/Erase, radius (12–120 viewport pixels),
and strength (5–100% of one million integer units). Vertices show the
selected bone's weight, blue at zero to red at full. While a focused pointer
stroke is captured, each vertex's contribution is the maximum linear
falloff over swept segments; event frequency does not multiply strength.
The heatmap changes immediately, while model/UV/geometry/history do not.

Add transfers weight from the largest remaining influence (ties by smallest
bone index), never introduces a fifth. Erase transfers to the largest other
influence, never removes the final influence. Zero weights are removed,
positive weights sum exactly to 1,000,000, and each changed vertex is
rebound at its original setup-world location (floating evaluation tolerance).
Singular inverse-bind, changed model/deform or invalid coordinates refuse
the entire stroke. Pointer release commits all eligible vertices as one
Undo/Redo, Escape/focus/capture loss discards it. No pressure or topology
painting, automatic skinning, or physical pointer acceptance is claimed.
The Dev inspector exposes stable brush configuration controls and context;
semantic selection is not remote pointer stroke injection. For scripted
multi-edit use the reviewed Agent batch interface separately.

Actual synthetic M4 CGL native gate used registered controls and swept
coordinates with an unchanged texture: 207 heatmap pixels, 126 changed,
preview and committed heatmap exact, Undo exact and saved/reopened model.
VM/native 2/2 each and adjacent drag VM 2/2. Wang 1.0.10 compiler SHA256
`be29526469f4c97b73ea3e7dbdd71bb639321d04e621fac9aeaaed30ddd0a042`.

### Rotated and trimmed atlas frames

Bind an unambiguous conventional text atlas region to a selected attachment
through the existing CLI. SPX/23 stores physical packed crop dimensions,
original untrimmed dimensions, bottom-origin trim offsets and 0/90/180/270
rotation. Regions and meshes share runtime UV-domain clipping (transparent
trim margins, never neighboring atlas pixels), packed UV rotation, then
world-mask clipping. No change to mesh weights or original atlas/source/PNG.
The Inspector displays transformed frame metadata read-only; explicit Clear
crop and Undo remove/restore the complete binding. Rebind through the
atlas CLI for different frame metadata; do not nudge or flatten a frame
silently. Plain SPX/8 crop controls and old bytes remain exact.

Actual synthetic M4 CGL native gate used a tiny asymmetric 8×8 PNG and a
4×2 physical crop of a 2×4 trimmed region at 90°. Actual interior color
samples prove orientation, transparent margins, weighted and rigid geometry,
clipped half and exact Undo/Save; runtime package manifest/export and CPU
0/90/180/270 UV/area tests pass. PMA/repeat/index/custom sampler remain
refused. Original editor sampling outside trim, full atlas packing and
physical input/other-platform rendering are not claimed.

### Independent IK limbs and direct setup target drag

Select a contiguous child bone, then Add IK. Existing independent limbs
are retained; new IDs use the first unused Ik number. In Constraints
or Bones tree, `ikSelect:<id>` selects the exact constraint, while
`ikTarget:<id>` is the separately registered viewport crosshair.
Inspector numeric X/Y and bend changes affect only this constraint.
With the native window focused, primary-down on its crosshair captures
a drag; preview uses the shared solver's candidate world target without
editing model/history, freezes fit, and Release commits one exact change.
Escape, focus or capture loss, stale model, and invalid coordinates
discard the gesture. Semantic Dev activation selects only, not remote
physical pointer injection. Single legacy IK remains compatible; 2–32
disjoint two-bone limbs emit SPX/24. Shared/ancestor-coupled constrained
roots and affine IK reject; other original target/mix/softness/order
semantics remain open.

Actual native M4 CGL synthetic independent two-limb gate used actual
registered tree and target coordinates, preview/commit changed 2,414
viewport pixels identically, exact Undo and Save/reopen; simultaneous
solved endpoints and unaffected other target verified by CPU.
VM/native2/2 each, legacy persisted IK5/5 each, state15/15 VM, and
historical one-chain native registered inspector gate passed. Compiler
SHA256 `be29526469f4c97b73ea3e7dbdd71bb639321d04e621fac9aeaaed30ddd0a042`.
No physical input or original full constraint parity claim.

### Animated world-target IK keys

With a constraint selected in Animation, the Inspector edits sampled
World X/Y and Mix values as exact keys at cursor. Channel X/Y/Mix buttons
select a track; Set key at cursor captures the current unrounded sample.
Linear/Stepped changes outgoing interval, Remove key removes only the
exact channel/time. Three Dopesheet rows expose stable
`ikKey:<clip>:<constraint-id>:<channel>:<float64-time-hex>` markers;
activation selects that exact constraint/channel/time. In Modeling,
Mix 0–1 directly changes setup (default 1 omitted). Whole-frame sampling
uses setup before the first key, holds after the last. Midway mix
preserves lengths via local angular interpolation, not world matrix lerp.
Mix0 exact FK, mix1 legacy IK, and runtime crossfade blends target/mix
before solve. Original target-bone semantics, stretch/softness, coupled
constraint ordering and cubic IK tracks are not supported.

Actual synthetic M4 CGL registered Animation/Inspector timeline edit
at t=0.5 changed 3,435 scene pixels, exact marker selection and stepped
toggle/Undo, saved/reopened bytes; VM/native3/3 each, adjacent SPX24
ordinary key codec and disjoint IK checks passed. Compiler SHA256
`be29526469f4c97b73ea3e7dbdd71bb639321d04e621fac9aeaaed30ddd0a042`.

### Independent target-bone binding

In Setup select a constraint. Its Inspector displays the target bone
or static world target. Candidate arrows choose only eligible bones;
Bind target or Unbind makes one Undo/Redo. Binding excludes every
constrained root/descendant and existing world X/Y IK tracks; unbind
retains evaluated setup-world location. Bound target's X/Y and
viewport drag are read-only; animate/edit its bone instead. Mix is
still keyable. The actual original 4.3 supported `constraints[]`
two-bone declaration maps target reference and source child-local
bend (true → native joint side -1, false → +1); explicit setup default
full or FK0, no unsupported softness/stretch/skin/source partial mix
or constraint-specific timeline approximation. Native target animation
uses target ancestry FK and local crossfade before solving. Unknown
source fields/dependent chains refuse, no private original project data
or assets copied.

Synthetic 4.3 source actual Mac CGL native CLI import/export, registered
Inspector target candidate bind/unbind/Undo and saved identical SPX/26;
target-bone motion changed 3,804 viewport pixels with exact return.
VM/native3/3 each with source positive/negative/default bend, analytic
joint-side/parent-rotation crossfade and failure/lifecycle cases;
adjacent legacy import9/9 VM. Actual separately installed offscreen
app-mode Dev semantic bind/unbind and authenticated verified capture,
exact Undo/Redo and disk unchanged; compiler SHA
`be29526469f4c97b73ea3e7dbdd71bb639321d04e621fac9aeaaed30ddd0a042`.
Dev binary SHA `d62bde93ac4c4ba091834f938ecf551987cfccbcb6fda29d18be4b92ac64e1b7`
for the exact scoped target-binding semantic gate. No physical or full original solver parity.

### Stable bone GUID and sibling subtree reorder

In Modeling choose a bone and Enable stable bone GUIDs. This explicit
single history transaction avoids silently rewriting old projects.
The Inspector shows exact persistent ID, name rename and valid sibling
move buttons; rename opens guarded old-name review, typed name ≤128
UTF-8 bytes, Apply one Undo. Earlier/Later moves the sibling subtree
in deterministic parent-first depth-first order; every bone reference
is remapped in one checked transaction. Geometry, weights, exact
flattened deform pairs, affine/curve/clip and IK references are retained;
the renderer draws GUID-mode connectors as a common underlay and
selected bone topmost, so reorder cannot change selected overlap pixels.
Hierarchy, viewport and timeline semantic IDs use GUID rather than
index/name, stale index targets are not aliases. Undo/Redo restores
selected GUID to its current index. CLI and reviewed Agent batch
support exact complete parent-first permutations, guarded GUID rename
and GUID-addressed transforms/keys. Runtime manifest and BonePose
retain GUID/parent identity.

Actual native M4 CGL synthetic source scene rename/reorder/Undo changed
**zero** viewport pixels, exact Save/roundtrip; VM/native4/4 with
weighted native/source deform pairs, IK and separate affine/curve
references, history and serial collision/refusal. Actual separately
installed offscreen app-mode Dev typed name and sibling move,
reviewed GUID batch, stable semantic query, verified capture and
Undo/Redo/disk unchanged; Dev SHA
`bd3a842e20f8018e3d417ec1b1f15f30889510db3d3cd463ab6d6faf1d03792c`,
actual BMP SHA
`e54e4a797622702a004c2c2c551510d630cf4a25cc7a130dc5a7822ce4e87ab2`.
Compiler SHA `be29526469f4c97b73ea3e7dbdd71bb639321d04e621fac9aeaaed30ddd0a042`.
26 canonical pre-GUID schema fixtures (23,678 bytes total), 52 exact
record-cap boundaries and downgrade/invalid headers verified against
the old CLI. No physical mouse, global random identity, cross-project
registry or arbitrary source identity import claims.
