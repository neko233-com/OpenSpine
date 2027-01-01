# OpenSpine Agent 开发手册

适用于当前源码。先读 [AGENTS.md](../AGENTS.md)、[项目技能](../.agents/skills/openspine/SKILL.md) 和 [PLAN.md](../PLAN.md) 的当前进度。历史版本的命令、依赖和验证记录仅用于追溯。修改前检查工作区、本地分支与上游差异，保留用户正在编辑的文件。不要从私有工程提取代码、素材、路径或日志。

## 按任务找入口

角色制作先读 [spine-character](../.agents/skills/spine-character/SKILL.md)。[暮星](../examples/Vesper/README.md) 提供[单图生成双向六组动作](../.agents/skills/spine-character/references/battle.md)、[武器更换与布娃娃倒地](../.agents/skills/spine-character/references/equipment.md)和动图审片用例。

| 任务 | 入口和约束 | 首选验证 |
| --- | --- | --- |
| 关联 PSD 和自动合图 | [按图层 ID 增量刷新](PsdSync.md)、[绑定姿势与换装](PsdRig.md)、[合图上限与实测](AtlasPack.md)、[实绘图集探针](HotArtProbe.md)、[两工程联调](VerifyPsd.md) | PsdIncremental、PsdSync、PsdRig、PsdWatch、HotPack、HotPacked。改色对比 SPX 字节，移动对比绑定坐标与引擎 UV，删除和恢复核对透明图及动画 |
| 多窗口和引擎联调 | [桌面开关](EditorExport.md)、[相对路径和 MCP](HotConfig.md)、[自动图集](HotAtlas.md)、[提交标志](HotPublish.md)、[BlackEngine 实例](EngineReload.md)、[异步合图验收](VerifyAsync.md)、[连续换图和内存](VerifySoak.md) | HotConfig、HotAtlas、HotPublish、HotInputs、HotExport、HotPatch、EditorBackground、EditorExport、EditorWatch。用[多工程验收](VerifyAssets.md)核对独立换图与共享原画 |
| PSD 与 Cubism 输入 | [逐层 PNG 和网格](PsdLayers.md)、[清单和组合导入](CubismModel.md)、[MOC3 局部修改](Moc3.md) | PsdLayers、CubismModel、Moc3。核对透明通道、引用摘要、顶点与局部形变 |
| 同机协作 | [会话协议](SharedSession.md)、[桌面审阅](EditorLive.md)。连接文件含密钥 | SharedSession、LocalSession、EditorLive。分开验证版本冲突、事件和完成保存 |
| GPU 观察 | [离屏 Metal](GpuObservation.md) 或 [WebGPU 单网格](WebGpuObservation.md) | 独立 GPU 入口、WebGpuObservation、回读和绘制边界 |
| 生成网格、顶点修权、参数动画和桌面审阅 | [Agent 建模手册](AgentModeling.md)，先固定 SPX 摘要，改权后再烘焙形变 | 按改动选择 AgentMeshes、AgentGeometry、AgentModelBatch 或 EditorAgent |
| 已有 .spine 改名与网格修改、4.3 导入数据、矢量绑定和粒子换帧 | [工程手册](SpineProject.md)，禁止调用官方编辑器，按产物类型单独验收 | SpineProject.test.wang、SpineProjectMesh.test.wang、Vector.test.wang、VerifySpine43.sh |
| Atelier 发布到普通 Spine 播放器 | [Spine43.sh 与 BlackEngine 验证](SpineDelivery.md)，仅导出受支持的单页网格，按需烘焙粒子 | verify-atelier.sh、VerifyBlackEngine.sh、CanvasTexture、Atelier |
| 工作色彩空间与宿主对接 | [Gamma、Linear 与校准](ColorSpace.md)、[运行时](../runtime/src/ColorSpace.wang)。CLI 用 set-color-space，新建输出。MCP 用 openspine_set_color_space 的 path、output 和 space | ColorSpace、Tint、Atelier。核对 sRGB 图集和数值图不变、混合差异、复位与外部引擎证据 |
| 单图四足和翼兽、粒子、深度、试镜 | [制作与验证](../examples/Atelier/README.md)、[原生参数](../runtime/src/Avatar.wang)、[粒子](../runtime/src/Particles.wang) | Atelier.test、verify-atelier.sh、Web 逐帧复位和 ParticleProbe |
| 分层动画、UI、场景模板 | [动画制作手册](../examples/Motion/README.md)、[分类入口](../.agents/skills/spine-character/SKILL.md)、[可编辑源](../tools/MotionRecipe.wang) | Motion 与 [verify.sh](../.agents/skills/spine-character/scripts/verify.sh)。核对关节方向、同名分层图、图集不变性、时刻与审片结果 |
| 单图拆件、运行时换装、抽卡和大型 UI | [星落操作手册](../examples/Starfall/README.md)、[实例与碰撞](../runtime/src/LiveBattle.wang)、[场景字段](../src/StageProject.wang) | Stage、Battle。先查源摘要，单字段写新文件。复核换装前后、接触、分块、陈旧摘要拒绝和动图回读 |
| 工程识别与迁移 | 原生 SPX/1–32 见 [Project.wang](../runtime/src/Project.wang) 和 [SPX](SPX.md)。同后缀的编辑器 JSON 先用 `inventory-editor-project`，原生文件用 `inspect` | Project、EditorImport、VersionFixtures。备份语义的原始快照不能当作已导入的模型 |
| 世界坐标编辑 | [Edit](../src/Edit.wang)、[EditorState](../src/EditorState.wang)、[Batch](../src/Batch.wang)。以 GUID 和当前父级为准，路径、数组下标和显示名不能代替身份 | WorldReparent、BoneGuids、BoneRotationReplay。检查预览、提交、撤销和失去捕获 |
| 自动化与大工程 | [批量协议](AgentBatch.md)、[IndexedProject](../src/IndexedProject.wang)、[Store](../storage/src/Store.wang) | Batch、IndexedProject、Storage。检查旧计划、坏页、跨行修改和目标冲突 |
| 骨架预览与静态转码 | [Formats](../src/Formats.wang)、[ImageConvert](../src/ImageConvert.wang)、[Main](../src/Main.wang)、[Mcp](../src/Mcp.wang) | VisualMedia、VisualOnly、VerifyVisualCli |
| 纹理、裁切、变形与动画 | [运行时](../runtime/README.md)、[编辑器](Editor.md)、[场景样例](../tools/typed-preview/profiles/Media/README.md) | AtlasFrame、SceneTextures、Deform、独立运行时消费者和场景逐帧样例 |
| 窗口与交付 | [StockDesktop](StockDesktop.md)、[Windows 编译器清单](../profiles/StockWindows.json)、独立 Dev 配置 | 分开核验普通入口、Dev 权限、内存回放、真实可见窗口及安装包 |

## 工具链和锁

连续换图的原生开发验证使用 [Wang 主线 2f022681](https://github.com/neko233-com/wang-lang/commit/2f0226811c364f4d644e8ce64bf0d7d4243e0c18)。原生代码生成器会回收可证明未逃逸的局部字节数组、临时 Option 和 Result、映射键文本、局部文本、文件属性表和只读标量的文件操作回执。字节比较右侧、增量摘要或同步写入的末尾参数可直接使用局部字节数组的切片，编译器在可证明不会逃逸的调用点借用该范围。读取容器中的结果时，如果备用表达式清空了容器，仍保留求值前的结果。需要用同一个新编译器重新构建发布器、原画探针与引擎读取器。用 `OPENSPINE_WANG` 指定绝对路径，并将该目录放在 `PATH` 最前。核对编译器来源后再跑[持续换图验收](VerifySoak.md)。本机这次开发构建的 SHA-256 为 `eb16752068c1db28ddd454140f1488d7ab50602fc12673def3bceb9b47c6f97e`，对应构建机与配置，其他构建应独立记录校验值。

安装包的工具链仍为 Wang 1.1.0 候选源码 `a6eaeb61f8f780cecf22120eb6aa56d0643beba7`。Apple ARM64 本地编译器 SHA-256 为 `dc88d44c4058109838ec7199960cabbd9400c867af90cddc46ca29cb2a273070`。独立核对目标平台、来源、版本和摘要。Windows 旧版桌面快照仍见 StockWindows.json，新打包入口需要显式提供 Windows 编译器及其独立摘要。不要替换系统工具链。

在仓库根目录的独立 shell 中执行以下命令。示例指向本机开发编译器。发行验收请显式指定 `build/stock-mac/wang` 并核对发行摘要。其他机器将 OPENSPINE_WANG 指到自行核验的同一源码版本。所有子进程继承 CWANG=0。PowerShell 先设 `$env:CWANG='0'`。

```sh
export CWANG=0
export OPENSPINE_WANG="$PWD/build/current-aot/wang"
test -x "$OPENSPINE_WANG" || exit 1
export PATH="$(dirname "$OPENSPINE_WANG"):$PATH"
"$OPENSPINE_WANG" --version
shasum -a 256 "$OPENSPINE_WANG" wang.lock profiles/Dev/wang.lock
```

根目录与 Dev 各使用自己的 v3 锁，禁止改成路径依赖。首次安装按每个包的完整 commit 获取。以下是根项目已核验的十个别名（含 Deflate 引入的 Crc）。安装前后对照锁摘要，出现漂移立即停止。后续构建复用匹配的安装缓存。

```sh
wang get . --reachable \
  --install Deflate --commit 0a5b91b310934a78c3777cf46f2e45b4d746c65a \
  --install Apple --commit f2fa951e265b5723a523fa62a8728261cd1b02f0 \
  --install Gui --commit cb86c5af4fd1cae878ac7fc9d0466a6e9d8be2cd \
  --install Input --commit cb86c5af4fd1cae878ac7fc9d0466a6e9d8be2cd \
  --install Presentation --commit cb86c5af4fd1cae878ac7fc9d0466a6e9d8be2cd \
  --install ByteCodec --commit e5fda831df8bcdfb8f518cdf58fb2223ad042fce \
  --install WangJson --commit 773cb30ac82968053c8108b3193bffce6f522b84 \
  --install Image --commit bdbbe6a58e5cd437830b14c378efcfeb9f94b795 \
  --install Av --commit 4cac3997b17d9862e779b0392f14752e440ae10b
```

更新依赖时先查共享库公开入口和验证范围，检查引擎使用的像素布局、时间基、缓冲区所有权和上限。同步复核根、Dev 和独立 Media 的相关锁项，保留各自独有的别名。Dev 复制 src、runtime、storage 到新目录，再复制 profiles/Dev 下的清单与锁。另装同版 GuiDev 并在该目录运行 `wang check .`。不要将 Dev 权限和监控协议并入 Release。

### 连续换图的增量验收

用[持续换图入口](HotConfig.md#持续换图)启动一个 `watch-exports` 进程。发布器和所有引擎消费者全程保留各自的 PID。记录编译器提交与摘要、WangImage 锁版本、实际页尺寸、代数和每个 PID 的 RSS。在 macOS 用 `OPENSPINE_SOAK_HEAP=1` 记录预热后的堆净增字节数和分配数量。先用 [VerifySoak](VerifySoak.md) 的小页检查多工程刷新，再按改动范围选择复杂原画。用 [VerifyWindow](../tools/HotReload/VerifyWindow.sh) 单独检查每次都不同的贴图，防止把撤销重做的缓存命中当成新图解码。只在显式单次诊断中使用 `watch-exports-window`，退出码 75 表示已完成预算内的工作并退出。

## 视觉链路

WangImage 提供图像编解码，WangAV 提供视觉颜色转换、视频与容器能力。只使用锁定版本的视觉 API。图片读入、光栅化、编码、封装、解封装、回读和验证都在 Wang 内完成。脚本只负责调度和对比。缺少能力时记录具体格式、像素布局和失败用例，优先在共享包补齐，不安装或探测宿主工具。

OpenSpine 不提供音频。游戏事件只用 int、float、string 及覆盖掩码。不要将文本解释为资源路径。语义导入必须拒绝声音路径、音量、平衡和相关扩展。检查 [SpineJson](../src/SpineJson.wang)、[EditorImport](../src/EditorImport.wang) 与 [二进制核心](../src/SpineBinaryCore.wang)，包括有 OSPX 扩展尾部的输入。格式要求的空占位仅维持线格式。保留事件触发、循环与跳转语义，不能为拒绝音频而删除普通事件。

### 选择输出

| 入口 | 输入和输出 | 已验证范围 |
| --- | --- | --- |
| `convert-image` | 静态 RGBA8 PNG、基线 JPEG、无损 WebP、QOI 或 PSD 合成图，输出 PNG、QOI 或无损 WebP | 输入输出各至多 8 MiB，单边不超过 4096，总计不超过 1,048,576 像素。拒绝把 APNG 当成静图。逐层像素用 `import-psd-layers`，仅元数据用 `import-psd` |
| `export-media` 静帧 | PNG、QOI、WebP VP8L、JPEG、RGB PSD | 仅第一帧。JPEG 有损。RGB PSD 不保留图层和透明度 |
| `export-media` 动图 | APNG、GIF | 每帧 7/100 秒。GIF 使用 3-3-2 索引调色板，不能承诺 RGBA 无损 |
| `export-media` 视频 | AVI RGB24、MOV JPEG、WebM VP8 帧内编码 | 单视频轨。前两者 30 fps，WebM 25 fps。对齐 16 的 VP8 路径使用 WangAV 的 BT.601 有限范围 I420。非对齐边缘仍用已有 Wang 实现，不能外推回读覆盖 |
| `export-workspace` | 原生 SPX 与指定字体生成 1280×800 PNG | CPU 工作区。modeling 使用初始姿势，animation 和 graph 需要片段名及秒数。不读取系统桌面 |
| 独立 Media 样例 | 带纹理的场景游标输出 JPEG、无损 WebP 或单轨 ARGB MOV | 7×5 合成样例，30000/1001 fps。详见 [独立流程](../tools/typed-preview/profiles/Media/README.md) |

公开 `export-media` 使用 64×64 骨架预览。无片段时取初始姿势，有片段时取第一段的起点、中点和终点。文件播放时长由上表决定。它不输出整段带纹理动画。底层帧接口要求等尺寸、从上至下的 RGBA8，长度严格等于宽×高×4。每边 1–512，最多 256 帧，累计 2,097,152 像素，结果上限 8 MiB。先检查乘法和总量，再分配。单帧预算通过不保证整段可编码。

### 从命令行和 MCP 复现

```sh
mkdir -p build
work=$(mktemp -d "$PWD/build/agent.XXXXXX")
wang check src/EditorMain.wang
(cd runtime && wang check src/Runtime.wang)
wang build src/Main.wang -o "$work/bin"
exe="$work/bin/openspine"
"$exe" validate examples/ClockworkBird.spx
"$exe" production-check
"$exe" export-media examples/ClockworkBird.spx "$work/sample.webm" webm
"$exe" export-media examples/ClockworkBird.spx "$work/still.png" png
"$exe" convert-image "$work/still.png" "$work/still.webp"
python3 tools/VerifyVisualCli.py "$exe"
```

启动 `"$exe" mcp`，每行发送一个 UTF-8 JSON-RPC 请求。以下示例使用仓库根目录，先确认目标不存在。每行上限 2 MiB，检查 JSON-RPC 的 error 和 result.isError，不能只看进程退出码。

```jsonl
{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"openspine_export_media","arguments":{"path":"examples/ClockworkBird.spx","output":"build/agent-bird.png","format":"png"}}}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"openspine_convert_image","arguments":{"path":"build/agent-bird.png","output":"build/agent-bird.qoi"}}}
```

### 变更与验收

1. 只用仓库公开的小型合成样例。新增通用视觉能力先找共享库测试。样例用 [FixturePng](../tools/FixturePng.wang) 构造。大尺寸样例按需临时生成，不能造巨型真实工程或复制全量资源。
2. 局部验证先跑 `wang test tests/VisualMedia.test.wang --strict -j 1`，再加 `--native`。按改动选 VisualOnly、SpineJson、SpineBinary、IndexedProject 或 Storage。验证无损通道与全透明像素下的 RGB、有损误差、时序、单轨、损坏输入、预算和原子发布。不能只检查魔数或进程成功。
3. [VerifyVisualCli](../tools/VerifyVisualCli.py) 清空有效工具搜索路径，逐字节对比 CLI 与 MCP 的十种导出和十五种转码，验证已有文件不变。独立运行时用 `python3 tools/VerifyRuntimeExport.py "$exe" --wang "$OPENSPINE_WANG"`。图片读写只走 Wang。
4. 旋转回放用 `wang build tests/BoneRotationReplay.wang -o "$work/replay"`，再运行 `python3 tools/VerifyBoneRotation.py "$exe" --ui "$work/replay/openspine" --replay-font "$FONT"`。FONT 指向 Gui 锁定的 NotoSansSC-Regular.ttf，校验值见 Windows 清单。回放比较预览、释放、撤销和保存。真实窗口、键鼠和输入法需单独实测。
5. 同一批功能完成后冻结源码，只执行一次完整双模式验收。在同一快照的隔离副本内运行下面两条命令，记录测试数、跳过、失败、平台、锁和编译器。失败先缩小到文件，修复后单独记录复测与冻结版本的差异。

```sh
mkdir -p "$work/frozen/build" "$work/frozen/tools"
cp -R src runtime storage tests examples wang.toml wang.lock "$work/frozen/"
cp tools/Battle*.wang tools/Adaptive.wang tools/MotionRecipe.wang tools/Creature.wang tools/Matte.wang tools/SpineAuthor.wang tools/MeshLayout.wang "$work/frozen/tools/"
(cd "$work/frozen" && wang test tests --strict -j 1)
(cd "$work/frozen" && wang test tests --strict --native -j 1)
```

## 安装包和命令行安装

遵循 [MSI 和 DMG 分发说明](WindowsDistribution.md)。交付仅包含当前 Windows x64 MSI 和 macOS ARM64 图形版 DMG。根 install.ps1 与 install.sh 使用已核验的包摘要。Windows 优先 D 盘，仅无 D 盘才使用 C 盘。任何写入失败都不得改盘重试。打包工程按已发布 v3 锁和独立核验的共享 Cabinet 源文件构建，32 MiB 载荷上限足以容纳字体和许可。复核单文件、总量、32 KiB 跨界和尾块、MSI 独立解包、Wine 和真机区别、DMG 只读挂载和卸载。每次验证后清理自己的临时目录、容器、中间安装包与过期输出。禁止旧安装器、自动迁移和未授权现场安装。

### 真实窗口和安装服务

- 桌面入口为 `src/EditorMain.wang`。无参数打开样例，`desktop-check` 只创建内存样例，在两种尺寸下等待系统绘制修订号追上当前提交，逐块比对内容后关闭。命令退出码必须为 0，且需要两条 painted 记录。不向用户窗口注入事件。
- Mac 应用内字体放在 `Contents/Resources/fonts`。在应用目录之外调用二进制，避免工作目录中的字体掩盖漏包。工作区探针必须同时产出三个新画面，文件缺失时检查字体、根目录和写入权限。屏幕使用逻辑点坐标，本轮未验收输入法组合文本。
- 使用 [Windows 验收工作流](../.github/workflows/windows-msi.yml) 在独立的 Windows Server 2025 环境构建并安装。核对两个 NTFS 目标、全部成员、HKCU 路径、样例、冲突和卸载后的额外工程。默认只记录结果。显式选择 deliver_msi 时，仅传递已通过验收的单个 MSI，保留期一天。取回后核对安装日志、清单和包摘要，清理本轮临时传递副本。分别记录源码提交、编译器摘要、安装包摘要和运行环境。
- MSI 1603 先看失败动作附近的安装服务诊断。检查 _Tables、_Columns 与业务表的编码主键顺序，特别是重复使用字符串编号的 AppSearch。只调整行序，保留每个动作原有的 Sequence 和 Condition。布局变化需更新包 GUID 种子。

## 故障处理与交付

| 现象 | 下一步 |
| --- | --- |
| 同名类型不兼容，依赖找不到 | 检查锁提交、子目录和编译器。Gui、Input、Presentation、GuiDev 共用同一源码修订。不要混用路径副本 |
| 转码失败 | 核对后缀、签名、图像子集、像素数、工作量、输出路径和父目录。保留原文件。禁止降级为只导出动画第一帧 |
| 页校验失败、计划变旧 | 停止写入，读取当前 HEAD 和目标行，保留原始 SPX。通过事务重新预审。不要手改页文件、清空目录或自动重试旧摘要 |
| 目标平台缺少窗口或链接能力 | 记录目标和具体后端。可分别验证 CLI、CPU 回放、跨平台链接。不能把这些写成可见窗口实测 |
| 准备交付 | 核对 `git diff --check`、源码范围、许可证和 SHA-256。仅保留当前产物与验证记录。清理自己创建的独立工作目录，禁止通配删除用户目录。未经授权不推送、打标签或发布 |

当前未覆盖通用整段场景视频、超大工程常驻分页求值、多写者并发、macOS Retina 原生像素密度、完整字体塑形、实体输入法及跨平台 GPU 验收。更新本页时把新通过的范围和仍然缺少的证据分开写。

### 输入法与验收边界

- 树搜索、骨骼重命名和资源路径共用 FieldEdit。选区按 UTF-8 字节记录，移动和删除使用锁定的字素分段器。预编辑只覆盖显示，确认候选后才写入草稿。资源路径变更必须撤销先前的图片检查。窗口失焦或取消不得改写工程。
- Apple ARM64 通过 WGCP/3 随完整帧提交光标与焦点。Windows 保留 WGCP/1。运行 tests/NativeWindowProbe.wang 验证帧事务，运行 tests/DesktopShortcutProbe.wang 时工作目录放置锁定的 fonts/NotoSansSC-Regular.ttf。核对选区替换、取消、重命名和撤销重做。另用系统拼音输入法检查候选位置、选词回车、失焦和重新聚焦。
- Windows 隔离验收先用 VerifyWindowsMsi.ps1 的 -PreflightOnly，再按分发文档进行双路径安装卸载。收据只证明对应摘要与运行环境，禁止把托管虚拟机、内存事件回放写成物理设备验收。

### 系统拼音、图标和重复安装

1. 在编译器维护者的独立 AppKit 窗口中使用系统简体拼音。仅向该窗口的 WangCanvas 提交由系统键码构造的测试事件，依次输入 nihao 空格、zhongwen 数字 1、ni Escape。用 wg_cpu_window_poll 读取完整 WGIE 包，关闭窗口前恢复原输入源。禁止记录用户输入，不将测试事件发布到系统事件流。
2. 用原生方式编译 tests/SystemPinyinProbe.wang。临时工作目录中提供上述 pinyin.wgie 和锁定的 fonts/NotoSansSC-Regular.ttf。测试在内存表面绘制预编辑，检查两次选词、取消、草稿撤销与重做、骨骼改名和工程历史。输入法候选排序可能因用户词典而变化，不能把其他词强行改写成预期值。
3. Mac 使用 neko233-com.openspine。tools/AppIcon.wang 生成七档 ICNS，BuildMacDmg 校验固定摘要并封印资源。重复运行安装脚本应保持已安装的相同副本。只在临时 HOME 测试改动资源后的拒绝行为。Windows 重新核算既有安装清单，更新 install.ps1 和 VerifyWindowsMsi.ps1 的两项固定摘要。

### 候选定位与升级

- WGCP/3 第 28 字节处的 32 位小端字段从低位依次记录 x、y、焦点编号、可见高度，各占 12、12、2、6 位。0 禁用。位置和高度来自裁剪后的光标，只有帧提交成功才生效。高度变化和窗口移动应保留当前拼音，切换输入框应取消。核对 16 点搜索框、26 点重命名框、移动窗口、底边、无效矩形与取消帧。AppKit 返回矩形与候选面板人工目测分别记录。
- 桌面快捷键测试覆盖正反向拖选、取消恢复、中文替换、字段历史和工程历史。旧应用原位更新只接受已固定的前代清单和当前 DMG。验证用临时 HOME，测试重复安装、占用、用户额外文件、摘要不符和切换失败恢复。禁止清理未知应用或用户文件。
