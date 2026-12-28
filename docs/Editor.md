# OpenSpine editor

The editor is a native Wang desktop application using `wang-gui`. The Wang CLI, project model, and editor share the original open `.spx` format. The checked package dependency uses the `main` selector and a committed exact lock revision, not a floating install: wang-gui commit `3678d652ffea76f1338e965484d4f197d49a913b`. It requires the canonical PascalCase/const-capable Wang compiler. The historic v0.6.0 tag remains unchanged.

## Launch and editing

```sh
wang get .
wang build-bin src/EditorMain.wang --backend native --no-plugins -o build/editor
./build/editor/openspine examples/ClockworkBird.spx
```

Use an explicit new non-existing path (`--new FILE.spx`) to create from the original sample. With no path, the sample can be previewed without writing it. Save is explicit; Reload refuses while unsaved edits exist. Closing the editor does not automatically save. Use setup mode to select bones in the hierarchy or viewport and change their local X/Y, rotation, and length. In animation mode, select a clip, click the timeline to scrub, and use the X/Y/rotation +/- controls or Set key at cursor to create or update absolute local transform keys. Play/Pause or Space controls looped playback. Undo/Redo buttons operate on exact validated project snapshots (32 states / 8 MiB history, plus the independent saved-state marker); branch edits after Undo discard redo history, no-op and invalid edits preserve it. Undo/Redo is disabled during playback. Saving keeps history; the dirty marker precisely becomes clean when Undo/Redo returns to the saved project. Reload clears history only after successful validation and refuses unsaved changes. No keyboard undo shortcut is claimed. Setup framing is stable during playback; clip and property data are from the real evaluated model. No proprietary asset or runtime is bundled.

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

A separate wang-gui migration verified package/source tests VM 4/4 and native 4/4, plus a 760×500 GPU window readback. Direct strict checking of the entire underlying wang-gui source remains incomplete (563 inherited diagnostics observed). Linux/Windows native editor, physical input, sustained playback memory, constraints/IK, image attachments, meshes, skin weights, deform and atlas editing, drag/key deletion and proprietary Spine interoperability are not claimed by this first release.

# 中文使用说明

OpenSpine 使用纯 Wang 与 wang-gui 创建真实桌面窗口。左侧为骨骼树，中间为实时骨架，右侧可编辑局部位移、旋转与长度，底部是关键帧时间轴。Setup 修改绑定姿势，Animate 编辑关键帧；点击时间轴定位，Play/Pause 或空格播放和暂停。Save 明确保存到命令行指定的 `.spx`；未保存修改存在时拒绝 Reload；退出不会自动写入。Undo/Redo 按钮提供精确项目快照恢复，最多 32 个状态 / 8 MiB 历史。撤销后新编辑截断重做分支，非法或无变化操作保留重做；播放时禁用撤销/重做，Save 保留历史，回到已保存状态恢复干净标记；Reload 成功后清空历史。未声明键盘撤销快捷键。无路径时仅预览原创示例，`--new` 仅接受不存在的新文件。

图为 macOS M4 硬件原生窗口真实回读：选择 Wing，修改姿势和动画并在 249 ms 插入关键帧，保存后重新加载。初版状态测试 VM/native 各 3 项；当前事务编辑及撤销/重做扩展后 VM/native 各 5 项，编辑器及探针严格检查通过。第二次原生探针验证绑定姿势和关键帧撤销/重做、精确序列化恢复、新分支、保存状态标记及重新加载。探针触发真实注册控件的业务逻辑，但没有声称实际鼠标/键盘硬件验收。上述其他平台、资源/网格蒙皮、约束、完整编辑操作、长时间播放和 Spine 兼容性仍待实现或验证。
