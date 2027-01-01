# 在 BlackEngine-Spine2D 里热重载多个角色

[Watcher.wang](../tools/HotReload/Watcher.wang) 将编辑器的[提交标志](HotPublish.md)接入 BlackEngine-Spine2D 的 `Rig`。每份订阅独立持有动画时间、解析后的骨架和当前的绘制表面。它能直接读取 Spine 4.3 JSON 和便携 `.bytes`。命令行消费者 `relay` 输出几何数据，可选的 `relay-window` 在一个原生窗口中分格显示引擎实时生成的网格。

## 准备

从 OpenSpine 根目录运行，先按[开发手册](AgentGuide.md)配置锁定的 Wang 1.1.0。在相邻目录准备本地 [BlackEngine-Spine2D](https://github.com/neko233-com/BlackEngine-Spine2D/tree/c7a615770033ba399fb0d237142d44730ad70a6d) 仓库，包含所链接提交即可。构建不联网，不切换外部仓库的分支。脚本按提交读取源文件，在临时目录将旧版 Wang 模块别名改为新编译器接受的大小写，结束后清除临时目录。只保留指定目录里的消费者。

```sh
export CWANG=0
wang build src/EditorMain.wang -o build/editor
sh tools/HotReload/Build.sh ../BlackEngine-Spine2D build/reader
```

确保编辑器、监视器和引擎使用相同的工作根目录。以下例子假设已有两个可用的 SPX、匹配的动画片段和图集，且 `Game/Assets` 目录存在。

```sh
cli=build/editor/openspine
"$cli" configure-export Art/Hero.spx both ../Game/Assets/Hero
"$cli" configure-export Art/Fox.spx binary ../Game/Assets/Fox
"$cli" watch-exports 100 Art/Hero.spx Art/Fox.spx
```

在另一终端订阅这两个角色。桌面保存已触发自动导出时可以直接订阅。配置中的相对位置以 SPX 的目录为起点，消费者命令则使用[解析后的路径](HotConfig.md)，不含扩展名。

```sh
build/reader/relay 600 Game/Assets/Hero json Run Game/Assets/Fox bytes -
```

- 每组参数依次是目标路径前缀、格式 `json` 或 `bytes`、动画名。用 `-` 选择引擎默认动画。最多 16 组，可用不同格式同时订阅同一目标。
- 格式开关里的 `binary` 对应消费者里的 `bytes`。引擎还需要同名前缀的 UTF-8 `.atlas`，如 `Game/Assets/Fox.atlas`。图集区域名须匹配附件的贴图路径。导出开关仅控制骨架数据，不生成图集或更新贴图。正式游戏需由宿主维护贴图页、采样与渲染。
- 600 表示轮询次数，范围 1–864000。相邻两轮之间等待 100 ms。每轮调用引擎的 `Update(6)`，用于固定步长几何验证。命令输出变化和最后一轮的 JSON，包含成功载入次数 `generation`、摘要、三角形数、动画时间，以及首个可见表面的第二个顶点坐标（存在时）。最后一轮仍有错误时退出码为 1。

## 实时看多个角色

单独构建 [relay-window](../tools/HotReload/Preview.wang)，依赖与编辑器相同的锁文件。两种消费者使用相同的参数。

```sh
export CWANG=0
sh tools/HotReload/Build.sh ../BlackEngine-Spine2D build/viewer --window
build/viewer/relay-window 600 Game/Assets/Hero json Run Game/Assets/Fox bytes -
```

窗口按参数顺序从左到右、从上到下排布。每次成功载入后根据首个可见姿势固定镜头，后续移动保留位移。每轮画三帧，每帧按经过时间推进引擎，单帧最多追赶 30 个引擎步。窗口以约 30 帧每秒为目标，600 轮约一分钟，解码或绘制耗时长时会延长。按 Esc 或关闭窗口可提前退出。

- 每个格子使用引擎的 `xyuv`、`indices`、绘制顺序、颜色和透明度，由 Wang 的 CPU 画布在 Gamma 空间绘制。图集页需要是与 `.atlas` 同目录的直通 Alpha PNG，尺寸必须匹配。每次骨架换代时重读图集页。控制台中 `textures=1/2` 表示两页中成功加载一页。
- 缺图、解码失败、预乘 Alpha、非普通混合或采样超预算时，相关三角形用青色线框展示。未还原双色着色。单张 PNG 编码上限 8 MiB，所有格子均分 16,777,216 个解码像素。每格每帧限制 8,192 个三角形，贴图采样的三角形包围盒总面积限制为该格面积的八倍。
- 红色顶边提示读取或姿势异常、空姿势或网格超限。提交失败会继续显示上一个能播放的骨架。窗口未接入游戏的 GPU 材质、完整场景和显示器刷新率测量。

## 游戏内接入

在两个渲染帧之间调用 `Watcher.Open(stem,format,clip)` 返回对象的 `Poll()`。返回 true 时换用 `Current[0]` 的新 `Rig`。返回 false 且 `Error` 为空表示没有变化。首次加载失败时 `Current` 为空。更新失败时保留原有角色，继续用 `Tick(steps)` 推进播放，并在下一轮重试。按宿主的时间累积器提供每秒 60 个引擎步进。实际引擎帧循环不需要调用命令行程序。离开场景时调用 `Close()`。

未变化时仅读取小型提交文件，不重复解析骨架。更新时检查目标、来源、格式开关和所选数据文件的 SHA-256。数据文件上限 4 MiB，图集文本上限 1 MiB。通过 OpenSpine 的视觉交换检查后，原始数据直接交给 BlackEngine-Spine2D 解析。候选实例选择动画、恢复原时间并成功生成首帧后，再次核对提交文件，然后替换实例。各目标可以独立成功或失败。订阅路径和来源变化时需重新建立订阅。单独修改图集不会触发重载。切换实例会重置物理状态和临时换装，游戏应按需要重新施加自定义状态。同步解码的耗时受资源大小影响。

## 增量验收

```sh
export CWANG=0
sh tools/HotReload/Build.sh ../BlackEngine-Spine2D --verify
sh tools/HotReload/Verify.sh build/editor/openspine build/reader/relay
```

第一项用合成的[机械鸟](../examples/ClockworkBirdMesh.spx)验证同一进程中的两份工程和三份订阅。改变翅膀的旋转键后，30 个引擎步时的顶点 x 从约 53.25 变为 54.00，JSON 和二进制结果一致。还检查了文件不完整、来源变更、禁用格式和目标动画消失时的保留行为。第二项同时运行 OpenSpine 文件监视和独立消费者进程，用 `set-key` 改动一份隔离副本。实测两份订阅进入第 2 代，另一份工程仍在第 1 代。两项均在 macOS ARM64、`CWANG=0`、原生程序无工具搜索路径下验证。未验证 Windows、完整商业角色或跨机同步。

要检验窗口显示和更新，在有图形会话的 Mac 上使用以下命令。测试程序仅打开自己的限时验收窗口。

```sh
CWANG=0 sh tools/HotReload/Verify.sh build/editor/openspine build/viewer/relay-window --window
```

本次测试同时观察 A 的 JSON、A 的二进制和 B 的二进制。A 使用[颜色测试页](../examples/ColorSpace/Color.png)，B 故意缺页以检查线框。改动 A 后前两格都进入第 2 代，第三格保持第 1 代。在 105 次窗口提交中有 99 次内容变化，累计绘制 210 个带贴图的三角形，首末帧所有分块均从窗口回读并逐字节比较。帧内容变化次数随调度而异。另测仓库图标 `assets/openspine.png` 在当前画布解码器中未能载入，窗口显示线框。请以实际图集页的载入数和画面为准。
