# OpenSpine editor

The editor is a native Wang desktop application using `wang-gui`. The Wang CLI, project model, and editor share the original open `.spx` format. The checked package dependency uses the `main` selector and a committed exact lock revision, not a floating install: wang-gui commit `3678d652ffea76f1338e965484d4f197d49a913b`. It requires the canonical PascalCase/const-capable Wang compiler. The historic v0.6.0 tag remains unchanged.

## Launch and editing

```sh
wang get .
wang build-bin src/EditorMain.wang --backend native --no-plugins -o build/editor
./build/editor/openspine examples/ClockworkBird.spx
```

Use an explicit new non-existing path (`--new FILE.spx`) to create from the original sample. With no path, the sample can be previewed without writing it. Save is explicit; Reload refuses while unsaved edits exist. Closing the editor does not automatically save. Use setup mode to select bones in the hierarchy or viewport and change their local X/Y, rotation, and length. In animation mode, select a clip, click the timeline to scrub, and use the X/Y/rotation +/- controls or Set key at cursor to create or update absolute local transform keys. Play/Pause or Space controls looped playback. Undo/Redo buttons operate on exact validated project snapshots (32 states / 8 MiB history, plus the independent saved-state marker); branch edits after Undo discard redo history, no-op and invalid edits preserve it. Undo/Redo is disabled during playback. Saving keeps history; the dirty marker precisely becomes clean when Undo/Redo returns to the saved project. Reload clears history only after successful validation and refuses unsaved changes. No keyboard undo shortcut is claimed. Setup framing is stable during playback; clip and property data are from the real evaluated model. No proprietary asset or runtime is bundled.

## Rigid regions (SPX/2)

Open `examples/ClockworkBirdRegions.spx` in the native editor. The hierarchy includes named regions after bones; select a region row or its gold center handle in the viewport. The inspector exposes the immutable slot ID, bound bone and asset-path metadata. Setup mode supports transactional local X/Y/rotation/width/height edits using the same undo/redo and explicit save/reload path. Animation mode previews the rigid region following its bone, and does not edit region geometry. The viewport uses the same checked four-corner target-pose transform as the model: two GPU-rendered solid-color triangles with outlines and selection tint. Setup camera framing includes region bounds, and remains stable during playback. Asset paths are **metadata only**; the editor does not open image files, so there is no texture loading, atlas or textured mesh claim.

![Actual rigid region preview on macOS](EditorRegionNativeMac.png)

The original two-region SPX/2 fixture contains no image files or third-party art. Real native M4 OpenGL probe loaded it, selected WingArt by a registered target (both hierarchy row and projected center handle present), edited width 65→70, undid and redid exact serialized states, saved/reloaded a new 772-byte SPX/2 file, and scrubbed to 499 ms. It verified the animated far corner changed and captured 1120×760 actual GPU output: 11,996 exact selected region fill pixels and 20,328 unselected fill pixels. Raw BMP SHA-256 `15868a108e8bba9480b386bcf7061d7b40216f15fe24cd34413367df1294726c`. State suite VM/native 6/6, editor and region probe strict ownership checks passed. Physical mouse input and sustained large-slot playback are not verified.

```sh
wang build-bin tests/EditorRegionWindowProbe.wang --backend native --no-plugins -o build/region-probe
./build/region-probe/openspine examples/ClockworkBirdRegions.spx build/region-new.spx build/region-frame.bmp
```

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

A separate wang-gui migration verified package/source tests VM 4/4 and native 4/4, plus a 760×500 GPU window readback. Direct strict checking of the entire underlying wang-gui source remains incomplete (563 inherited diagnostics observed). Linux/Windows native editor, physical input, sustained playback memory, constraints/IK UI, texture/image loading, meshes, skin weights, deform and atlas editing, drag/key deletion and proprietary Spine interoperability are not claimed by this first release.

# 中文使用说明

OpenSpine 使用纯 Wang 与 wang-gui 创建真实桌面窗口。左侧为骨骼树，中间为实时骨架，右侧可编辑局部位移、旋转与长度，底部是关键帧时间轴。Setup 修改绑定姿势，Animate 编辑关键帧；点击时间轴定位，Play/Pause 或空格播放和暂停。Save 明确保存到命令行指定的 `.spx`；未保存修改存在时拒绝 Reload；退出不会自动写入。Undo/Redo 按钮提供精确项目快照恢复，最多 32 个状态 / 8 MiB 历史。撤销后新编辑截断重做分支，非法或无变化操作保留重做；播放时禁用撤销/重做，Save 保留历史，回到已保存状态恢复干净标记；Reload 成功后清空历史。未声明键盘撤销快捷键。无路径时仅预览原创示例，`--new` 仅接受不存在的新文件。

SPX/2 刚性区域预览：打开原创 `examples/ClockworkBirdRegions.spx`，在层级中选择区域或点击视口金色中心点，查看绑定骨骼、稳定 ID 和素材路径元数据。Setup 模式可以事务式修改局部 X/Y、旋转、宽高，支持撤销/重做及保存重载；Animate 模式仅预览跟随动画的实际四角几何。原生 GPU 两个实色三角形组成四边形，未读取素材文件，不声称纹理或图集渲染。真实 M4 窗口验证宽度 65→70，保存重载、499 ms 动画实际几何，选中和未选中区域分别回读 11,996／20,328 像素。状态测试 VM/native 各 6 项。

图为 macOS M4 硬件原生窗口真实回读：选择 Wing，修改姿势和动画并在 249 ms 插入关键帧，保存后重新加载。初版状态测试 VM/native 各 3 项；当前事务编辑及撤销/重做扩展后 VM/native 各 5 项，编辑器及探针严格检查通过。第二次原生探针验证绑定姿势和关键帧撤销/重做、精确序列化恢复、新分支、保存状态标记及重新加载。探针触发真实注册控件的业务逻辑，但没有声称实际鼠标/键盘硬件验收。上述其他平台、资源/网格蒙皮、约束、完整编辑操作、长时间播放和 Spine 兼容性仍待实现或验证。
