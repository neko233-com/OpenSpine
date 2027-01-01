# 在 BlackEngine-Spine2D 里热重载多个角色

[Watcher.wang](../tools/HotReload/Watcher.wang) 将编辑器的[提交标志](HotPublish.md)接入 BlackEngine-Spine2D 的 `Rig`。每份订阅独立持有动画时间、解析后的骨架和当前的绘制表面。它能直接读取 Spine 4.3 JSON 和便携 `.bytes`。命令行消费者 `relay` 输出几何数据，可选的 `relay-window` 在一个原生窗口中分格显示引擎实时生成的网格。

## 局部更新大页

[联调适配器](../tools/HotReload/Watcher.wang)对 262,144 像素及以上的页启用独立的 WangImage 行缓存。收到完整标准 PNG 后仍校验文件摘要，再用已验证的行恢复像素。压缩块相同且预测上下文相同才可复用。普通编码按需完整解码，所有页与最终提交文件一致后才切换显示。用 `OPENSPINE_PACK_TRACE=1` 运行 relay 时可看 `decodedRows`、`reusedRows` 和 `pollUs`。见[多工程验收](VerifyAsync.md)。

每页追踪两份最近的压缩数据，按订阅限制保留容量。命中旧摘要仍会分块核对磁盘内容。新画面优先覆盖备用缓冲，解码只接受文件的有效长度。小页可复用本订阅已解码的像素。每份订阅独立验证文件，确认整批页面和提交标志后才把结果复制到同尺寸的活动纹理。损坏的候选文件不能污染正在播放的像素。见[连续换图验收](VerifySoak.md)。

桌面读取端的历史行保留额外的压缩数据和 RGBA 副本。8192 方页仅这一份像素缓存就占 256 MiB，还需活跃纹理和更新期间的临时像素。移动设备请按实际内存和最大纹理尺寸选择更小的页，内存敏感的单次读取可直接使用无状态解码。

## 准备

从 OpenSpine 根目录运行，先按[开发手册](AgentGuide.md)配置锁定的 Wang 1.1.0。在相邻目录准备本地 [BlackEngine-Spine2D](https://github.com/neko233-com/BlackEngine-Spine2D/tree/c7a615770033ba399fb0d237142d44730ad70a6d) 仓库，包含所链接提交即可。构建不联网，不切换外部仓库的分支。脚本按提交读取源文件，在临时目录将旧版 Wang 模块别名改为新编译器接受的大小写，结束后清除临时目录。只保留指定目录里的消费者。

```sh
export CWANG=0
wang build src/EditorMain.wang -o build/editor
sh tools/HotReload/Build.sh ../BlackEngine-Spine2D build/reader
```

确保编辑器、监视器和引擎使用相同的工作根目录。以下例子假设已有两个可用的 SPX、匹配的动画片段以及各自引用的 PNG 原画，且 `Game/Assets` 目录存在。

```sh
cli=build/editor/openspine
"$cli" configure-export Art/Hero.spx packed-2048 both ../Game/Assets/Hero
"$cli" configure-export Art/Fox.spx assets binary ../Game/Assets/Fox
"$cli" watch-exports 100 Art/Hero.spx Art/Fox.spx
```

也可用 [Watch.sh 或 Watch.ps1](HotConfig.md#持续换图) 执行最后一条命令。两份工程共用一个发布进程，脚本不自动重启。做长时间联调时，把下方的轮询次数调到足以覆盖整段测试，并分别记录发布器和每个 `relay` 的 PID 与 RSS。

在另一终端订阅这两个角色。桌面保存已触发自动导出时可以直接订阅。配置中的相对位置以 SPX 的目录为起点，消费者命令则使用[解析后的路径](HotConfig.md)，不含扩展名。

```sh
build/reader/relay 600 Game/Assets/Hero json Run Game/Assets/Fox bytes -
```

- 每组参数依次是目标路径前缀、格式 `json` 或 `bytes`、动画名。用 `-` 选择引擎默认动画。最多 16 组，可用不同格式同时订阅同一目标。
- 格式开关里的 `binary` 对应消费者里的 `bytes`。引擎还需要同名前缀的 UTF-8 `.atlas`，如 `Game/Assets/Fox.atlas`。使用 `assets` 由 OpenSpine 自动生成图集及配套页面，如 `Game/Assets/Fox.page-0.png`。已有独立打包流程的项目可用 `skeleton`，自行维护匹配附件路径的图集和贴图。
- 600 表示轮询次数，范围 1–864000。相邻两轮之间等待 100 ms。每轮调用引擎的 `Update(6)`，用于固定步长几何验证。命令输出变化和最后一轮的 JSON，包含成功载入次数 `generation`、摘要、三角形数、动画时间，以及首个可见表面的第二个顶点坐标（存在时）。最后一轮仍有错误时退出码为 1。

### 接入实时纹理

`Watcher` 持有活动页。调用方只读 `Pages[i].Pixels`，需编辑时先复制。大页第一次或换用同伴数据后会完整填充，随后只复制自上次成功提交以来变化的行。一次多页更新失败时，保留已显示的像素，累计待提交行。小页复用订阅私有解码器，读取压缩文件时只认有效长度。活动分页、骨架与播放状态等到提交标记复查通过才一起更新。

在原生小图对照中，同一版 Wang 编译器和同一输入下，128×128 的 64 个合成版本循环八遍。每次必须实际解码并核对采样，512 次 Poll 累计从 1093.40 降到 306.36 毫秒，进程峰值从 200.56 降到 10.06 MB。这是读取与采样测试，未测 GPU 上传和屏幕刷新。

## 对比打包前后的移动端开销

上例把 Hero 的多张散图合并到最大边长 2048 的图集，Fox 保留逐图输出。选用 `packed-512`、`packed-1024`、`packed-2048`、`packed-4096` 或 `packed-8192` 时，最后一页随实际内容收紧。客户端会根据图集里的区域重新计算 UV。同一工程改为 `pack-off` 再次发布，即可在同一动作和时间点对比以下字段。

| 订阅器 JSON 字段 | 含义 |
| --- | --- |
| `atlasPages`、`regions` | BlackEngine 实际读到的图集页数和命名区域数 |
| `decodedBytes` | 本订阅自动载入的直通 Alpha RGBA8 字节数。手工图集为 0。未计压缩文件、更新时的暂存、窗口副本和 GPU 存储 |
| `pageDecodes`、`reusedDecodes`、`cachedDecodes` | 最近成功换代时新解码、复用同目标其他订阅、恢复本订阅已解码小页的页数。沿用当前未变页面时三者均不增加 |
| `surfaces`、`textureSwitches` | 当前姿势含三角形的表面数，以及相邻表面之间切换贴图页的次数。首次绑定不计入 |
| `drawRuns` | 按引擎绘制顺序，连续使用相同页面和混合模式的段数。游戏材质或裁剪还可能拆批 |
| `firstU`、`firstV` | 首个绘制表面的第一个顶点在整张贴图中的 UV，原点为左上角 |

移动端先根据设备支持的纹理边长和内存选页，优先比较常用动作的 `textureSwitches` 和 `decodedBytes`。4096×4096 的完整 RGBA8 页占 64 MiB，8192×8192 占 256 MiB。合图可以减少切换，也会增加边缘扩展和空白像素的成本。只把经常一起出现的附件放在同一工程里，并用目标设备测量上传时间、内存峰值和帧率。

## 原画、图集和动作各自怎样刷新

1. 在美术目录替换 SPX 引用的原始 PNG。若尺寸、裁切和骨架数据不变，运行中的 `Rig`、播放时间、换装、物理和窗口构图都会保留。控制台记录 `texturesOnly: true`。对比 `pageSha256` 数组中各页的摘要可以定位改动。
2. 在 SPX 修改骨骼或关键帧。引擎解析新的骨架并尝试回到原播放时间。检查 `assetSha256`、三角形和顶点数据。即使项目启用了多种格式，每个订阅只消费自己选择的格式。
3. 修改裁切、改变图像尺寸或增减页面。用 `atlasSha256` 核对图集变化，检查各页顺序和名称。任何一页缺失、摘要错误、尺寸不符或无法解码，整个候选版本会被拒绝。其他工程继续刷新。修复后由下一次轮询重新验证。

引擎在 `<stem>.openspine-hot.json` 变化时检查资源。请修改原始文件并让编辑器或观察进程发布，不要直接替换游戏目录下的输出文件。无改动时只读取提交文件。新提交会复查该格式的骨架、图集和各页文件摘要，复用尺寸和摘要均未变化的解码像素。验证过程结束时再次检查提交版本。骨架和图集不变且所有页面都相同时，更新订阅记录并跳过重复换代。

## 实时看多个角色

单独构建 [relay-window](../tools/HotReload/Preview.wang)，依赖与编辑器相同的锁文件。两种消费者使用相同的参数。

```sh
export CWANG=0
sh tools/HotReload/Build.sh ../BlackEngine-Spine2D build/viewer --window
build/viewer/relay-window 600 Game/Assets/Hero json Run Game/Assets/Fox bytes -
```

窗口按参数顺序从左到右、从上到下排布。每次成功载入后根据首个可见姿势固定镜头，后续移动保留位移。每轮画三帧，每帧按经过时间推进引擎，单帧最多追赶 30 个引擎步。窗口以约 30 帧每秒为目标，600 轮约一分钟，解码或绘制耗时长时会延长。按 Esc 或关闭窗口可提前退出。

- 每个格子使用引擎的 `xyuv`、`indices`、绘制顺序、颜色和透明度，由 Wang 的 CPU 画布在 Gamma 空间绘制。图集页需要是与 `.atlas` 同目录的直通 Alpha PNG，尺寸必须匹配。自动资源模式直接使用已校验的 RGBA8 像素。控制台中 `textures=1/2` 表示两页中成功加载一页。
- 非普通混合或采样超预算时，相关三角形用青色线框展示。手工图集模式下缺图、解码失败或预乘 Alpha 的页面也会显示线框。未还原双色着色。手工图集窗口仍限制单边 4096、单张 PNG 8 MiB，并按订阅数平分 16,777,216 个像素。自动模式支持 1–32 页，单张 PNG 和合计都限制为 32 MiB，单边最多 8192。超过 8 MiB 的页面由同一文件句柄分段读取。首次创建这类大页时，macOS 要求本地存储中已有权限为 `0700` 的专用父目录，Windows 要求 NTFS。两种消费者按订阅数平分自动模式的 67,108,864 个解码像素，超限时可降低合图边长或减少订阅数量。每格每帧限制 8,192 个三角形，贴图采样的三角形包围盒总面积限制为该格面积的八倍。
- 红色顶边提示读取或姿势异常、空姿势或网格超限。提交失败会继续显示上一个能播放的骨架。窗口未接入游戏的 GPU 材质、完整场景和显示器刷新率测量。

## 游戏内接入

在两个渲染帧之间调用 `Watcher.Open(stem,format,clip)` 返回对象的 `Poll()`。返回 true 时读取 `Current[0]` 和 `Pages`。若 `TexturesOnly` 为真，骨架实例未变，游戏只需更新摘要变化的纹理。自动模式的 `Pages[i]` 含 `Width`、`Height`、`Hash` 和直通 Alpha 的 `Pixels`，与引擎图集页次序对应。按只读数据使用，提交至 GPU 前自行管理异步上传和资源生命周期。返回 false 且 `Error` 为空表示没有变化。首次加载失败时 `Current` 为空。更新失败时保留原有角色，继续用 `Tick(steps)` 推进播放，并在下一轮重试。按宿主的时间累积器提供每秒 60 个引擎步进。实际引擎帧循环不需要调用命令行程序。离开场景时调用 `Close()`。

游戏同屏订阅多份资源时，可以逐项调用 `Watcher.PollAt(watches,i)`。同一路径前缀下最先接受当前提交的订阅可向其他订阅提供解码结果。每个订阅仍独立读取文件并核对摘要、尺寸、像素预算和最终提交标志，成功后保留自己的像素副本。先关闭任意角色都不影响其余角色。游戏接入时请自行设置每份订阅的 `PixelBudget`，并把 `Pages` 视为只读。命令行和窗口已按订阅数分配预算。

未变化时仅读取小型提交文件，不重复解析骨架。更新时检查目标、来源、格式开关和所选数据文件的 SHA-256。数据文件上限 4 MiB，图集文本上限 1 MiB。通过 OpenSpine 的视觉交换检查后，原始数据直接交给 BlackEngine-Spine2D 解析。候选实例选择动画、恢复原时间并成功生成首帧后，再次核对提交文件，然后替换实例。各目标可以独立成功或失败。订阅路径和来源变化时需重新建立订阅。手工图集模式兼容旧版 v1 标志及 `assetsEnabled` 关闭的 v2 标志。此时 `Pages` 为空，窗口从本地加载同目录图片，手工资产本身不会触发刷新。切换实例会重置物理状态和临时换装，游戏应按需要重新施加自定义状态。同步解码的耗时受资源大小影响。

## 增量验收

```sh
export CWANG=0
sh tools/HotReload/Build.sh ../BlackEngine-Spine2D --verify
sh tools/HotReload/Verify.sh build/editor/openspine build/reader/relay
```

第一项用合成的[机械鸟](../examples/ClockworkBirdMesh.spx)验证同一进程中的两份工程和三份订阅。改变翅膀的旋转键后，30 个引擎步时的顶点 x 从约 53.25 变为 54.00，JSON 和二进制结果一致。还检查了文件不完整、来源变更、禁用格式和目标动画消失时的保留行为。第二项同时运行 OpenSpine 文件监视和独立消费者进程，用 `set-key` 改动一份隔离副本。实测两份订阅进入第 2 代，另一份工程仍在第 1 代。两项均在 macOS ARM64、`CWANG=0`、原生程序无工具搜索路径下验证。未验证 Windows、完整商业角色或跨机同步。

`--verify` 还会用两个独立的合成页面检查 v2。转动翅膀后只更换一张贴图，核对动画时间和循环开关保留，实际光栅化检查红、绿和半透明像素。输出页被替换后，已加载像素仍保持不变。错误页面、损坏图集、尺寸冲突、非预期文件名和截断 PNG 都会保留上次成功版本。最后把两页缩为一页，再增回两页，核对首张贴图颜色不变、新页摘要匹配。

合图用两张各 4×3 的合成图片按 A、B、A 顺序绘制。脚本对照 BlackEngine 的 `UpdateGpu(0)` 生成的实际绘制数据包和同一姿势的 `CpuMesh()`，逐顶点比对 UV，在像素中心检查全部颜色和 Alpha。JSON 与二进制都读到两个命名区域。页数从 2 降至 1，绘制段从 3 降至 1，换页从 2 降至 0。扩边使这组极小样例的 RGBA 数据从 96 增至 448 字节。改图后，第二份订阅遇到被截断的文件会保留旧像素，恢复文件后复用第一份的解码结果。另用真实 8192×1 PNG 回读最远端像素并拒绝超预算和 8193 边长。将这张窄条以 `packed-8192` 导出后实际生成 8192×5 页，按引擎 UV 定位后整行字节与原画一致。另用[完整方页探针](AtlasPack.md)实测 4096 方页双格式和 8192 方页单路二进制加载。验收覆盖引擎数据包，未做设备 GPU 提交或帧率测量。

[PSD 多工程实时更新](VerifyPsd.md)覆盖源图分层、合图和双格式订阅。验证 [PNG、骨骼和动画连续发布](VerifyAssets.md)可运行以下命令。末尾窗口参数可省略。

```sh
CWANG=0 sh tools/HotReload/VerifyAssets.sh build/editor/openspine build/reader/relay build/viewer/relay-window
```

要检验手工图集模式下的窗口显示和更新，在有图形会话的 Mac 上使用以下命令。测试程序仅打开自己的限时验收窗口。

```sh
CWANG=0 sh tools/HotReload/Verify.sh build/editor/openspine build/viewer/relay-window --window
```

本次测试同时观察 A 的 JSON、A 的二进制和 B 的二进制。A 使用[颜色测试页](../examples/ColorSpace/Color.png)，B 故意缺页以检查线框。改动 A 后前两格都进入第 2 代，第三格保持第 1 代。在 105 次窗口提交中有 99 次内容变化，累计绘制 210 个带贴图的三角形，首末帧所有分块均从窗口回读并逐字节比较。帧内容变化次数随调度而异。另测仓库图标 `assets/openspine.png` 在当前画布解码器中未能载入，窗口显示线框。请以实际图集页的载入数和画面为准。
