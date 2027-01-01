# OpenSpine

![暮星的全身立绘与左右突刺姿势](docs/Vesper.jpg)

OpenSpine 用 Wang 实现二维动画编辑、运行和命令行工具。源工程用 [SPX](docs/SPX.md) 保存。[Spine 4.3 交换工具](docs/SpineProject.md) 可对部分已有 `.spine` 做等长动作改名，也能局部调整 4.3.00 工程中的网格权重和绑定坐标。新角色可导出 JSON、便携二进制、图集和 PNG，暂不能从 SPX 新建原生 `.spine`。

## 同时编辑多个角色，直接在游戏中看改动

从美术目录和游戏目录的共同父目录启动[当前源码构建](docs/AgentGuide.md)。假设 `Art/Hero.spx` 和 `Art/Pet.spx` 已存在，以下命令会打开两个独立窗口。Hero 发布游戏用的 JSON、二进制和预览用的 JSON，Pet 的骨架只发二进制。两个角色都自动发布配套图集和贴图。

```sh
export CWANG=0
mkdir -p Game/Assets Preview
openspine configure-export Art/Hero.spx packed both ../Game/Assets/Hero json ../Preview/Hero
openspine configure-export Art/Pet.spx packed-1024 binary ../Game/Assets/Pet
sh tools/OpenProjects.sh openspine Art/Hero.spx Art/Pet.spx
```

**Pack** 把多张散图合成一张或多张[移动端图集](docs/AtlasPack.md)。默认开启时选 2048，可选 512、1024、2048、4096 和 8192。页边长是上限，实际页面会裁到内容边缘。完整的 4096 方页需要 64 MiB RGBA8 内存，8192 方页需要 256 MiB。建议先从 1024 或 2048 开始，用引擎回执比较绘制段和纹理切换次数。

桌面编辑器和 `watch-exports` 在后台合图。布局不变时，仅重绘有变化的区域和边缘。用仓库中的四张[角色原画](docs/HotArtProbe.md)制作 8192 方页，替换 252×252 贴片时，写入端和读取端均复用 7936 行。另一个工程在大页首次打包期间已完成[双格式热重载](docs/VerifyAsync.md)。

长时间换图可用 [Watch.sh 或 Watch.ps1](docs/HotConfig.md#持续换图) 启动一个 `watch-exports` 进程监视多个工程。连续编辑期间发布进程的 PID 保持不变。新贴图未通过校验时，BlackEngine 继续播放上一份有效版本。[连续换图验收](docs/VerifySoak.md) 分开记录新画面、撤销重做和各进程内存。

从 PSD 新建工程时，运行 `openspine import-psd-linked Art/Kite.psd Art/Kite 64`。打开 `Art/Kite/Project.spx` 或运行 `openspine watch-exports 200 Art/Kite/Project.spx` 即可监听原画。带稳定 ID 的图层新增时自动创建附件，移动和缩放会同步到各皮肤，保留骨骼、网格拓扑、权重、形变和动画。删除时用透明图保留绑定，恢复相同 ID 就能沿用原动画。已有拆层工程可[补建关联](docs/PsdSync.md)。参见 [BlackEngine 双工程验收](docs/VerifyPsd.md)和 [4096、8192 图集实测](docs/AtlasPack.md)。

在工具栏 **Export** 中打开 **Export on save** 和 **Atlas + PNGs**。每个目标可单独选择 **JSON**、**Binary (.bytes)** 或两者。再打开 **Preview edits**，编辑停下 350 毫秒后，当前窗口会发布尚未保存的骨骼和动画改动。SPX 仍由你保存。

替换 SPX 引用的原始 PNG 后，窗口自动更新[图集与变化的贴图页](docs/HotAtlas.md)。只换像素时，[BlackEngine 多视口预览](docs/EngineReload.md)保留当前骨架和播放进度。关闭编辑器后也可以运行 `openspine watch-exports 200 Art/Hero.spx Art/Pet.spx`。其他引擎可订阅[每个目标的提交文件](docs/HotPublish.md)。查看[双工程热重载实测](docs/VerifyAssets.md)。

[窗口和 PowerShell 启动器](docs/EditorExport.md) · [批量监视与 MCP](docs/HotConfig.md) · [同机协作](docs/SharedSession.md) · [桌面审阅](docs/EditorLive.md)

## 分层导入和 GPU 检查

[PSD](docs/PsdLayers.md) 可导入逐层透明 PNG，按需自动生成骨骼和网格。[Cubism 模型包](docs/CubismModel.md)支持清单修改、选取多个 ArtMesh 和局部形变。可对受支持的 [MOC3](docs/Moc3.md) 版本局部调整坐标和 UV。下图是[原生 Metal 离屏回读](docs/GpuObservation.md)的月狐，单片网格还可以用 [WebGPU](docs/WebGpuObservation.md) 查看三角线框。

![月狐的 Metal 离屏绘制结果](docs/MetalFox.png)

## 从一张原画到可编辑的角色

| [月狐 · 九层原画](examples/Atelier/Fox.png) | [星龙 · 七层原画](examples/Atelier/Wyrm.png) |
| :---: | :---: |
| ![月狐呼吸、摆尾，周围萤火浮动](docs/Atelier/Fox.gif) | ![星龙悬停、振翅，胸前星芒爆发](docs/Atelier/Wyrm.gif) |

两张动图使用绑定网格和原生粒子，保留原画明暗。自动拆件目前适合侧身四足和正面双翼，发布前需复查分区和遮挡补边。

```sh
CWANG=0 sh tools/Atelier.sh auto examples/Atelier/Fox.png build/fox examples/Atelier/Ember.opfx --prepare43
CWANG=0 sh tools/Atelier.sh web build/fox
```

导入数据位于 `build/fox/Spine/Project.json`，图片在同级的 `images/` 中。需要粒子换帧时改用 `--prepare43-fx`。两种方式都由 Wang 完成，无需安装官方编辑器。[原生工程命令与限制](docs/SpineProject.md)。

[单图制作、粒子编辑与 Web 试镜](examples/Atelier/README.md) · [制作技能](.agents/skills/spine-character/SKILL.md) · [UI 与场景模板](examples/Motion/README.md)

![单独预览星芒的粒子发射器](docs/Atelier/Nova.gif)

可在独立粒子编辑器里调节[星芒](examples/Atelier/Nova.opfx)。Web 试镜将姿态与材质参数发给本机 Wang 渲染器。以上工具从当前源码运行。

## 查看网格并局部修权

![月狐的整体预览与单独显示的纹理线框](docs/MeshReview.png)

当前源码从[月狐原画](examples/Atelier/Fox.png)生成了 237 个顶点和 406 个三角形，顶点预算为 256。可以按动画时间查看顶点、修正局部权重、烘焙表情和参数动画。桌面 **Agent** 面板支持逐页审阅并一次撤销整批修改。

[用 CLI 或 MCP 复现](docs/AgentModeling.md) · [四步组合示例](examples/Agent/Bird.batch.json) · [事务字段](docs/AgentBatch.md)

## 从矢量原画生成 Spine 4.3 导入数据

![月蛾的翅膀、尾翼随骨骼摆动](docs/Atelier/Luna.gif)

上图由 Wang 从 [SVG 曲线](examples/Vector/Luna.svg) 和 [5 根骨骼的关键帧](examples/Vector/Luna.spx) 实际采样。最后的 `3` 表示从曲线按三倍密度重绘。`build/luna/Project.json` 包含左右翅膀、尾翼和身体的五个网格。继续放大时回到 SVG 源稿重新出图。

```sh
CWANG=0 sh tools/SpineProject.sh --prepare examples/Vector/Luna.spx build/luna --vector examples/Vector/Luna.svg 3
```

## 导出 Spine 4.3 游戏资源

**角色不需要额外打光或自定义 Shader。** 从上面的月狐工程导出一个游戏目录。普通版本只带骨架、图集和原画贴图。带粒子版多一张透明贴图，用前后两条附件切换轨播放，骨骼仍可动画。

```sh
CWANG=0 sh tools/Spine43.sh build/fox build/fox-game json
CWANG=0 sh tools/Spine43.sh build/fox build/fox-fx skel --bake-fx
```

![星龙的 Spine 二进制在 BlackEngine 求值后由 Wang 绘制，包含前后景粒子](docs/Atelier/Spine43.gif)

上图取自星龙的实际导出回放。BlackEngine 读取骨架并计算网格，OpenSpine 绘制贴图和审片背景。可选 `json`、`bytes` 或 `skel`。需要实时改发射器时保留原生 `.opfx`。见[导出、移动端成本与引擎验证](docs/SpineDelivery.md)。

## 色彩、光照与粒子

**默认 Gamma**，匹配原有 2D 工程。引擎采用线性光合成时可选 **Linear**。同一张图的颜色、Alpha、深度和 ID 蒙版需要分别处理。打开[色彩空间教程和校准图](docs/ColorSpace.md)查看 Unity、Unreal、Godot 和自研 Wang 引擎的配置步骤。

![相同姿势和原画，左 Gamma，右 Linear](docs/Atelier/GammaLinear.png)

在 Web 试镜中调整主光和轮廓光，也可以在[粒子编辑器](examples/Atelier/README.md)里控制前后景、渐变、脉冲、旋绕和滤色。上方动图使用 20 fps 实际采样。

## 星落 · 抽卡亮相与实时换装

| 六星亮相 | 换武器、换装与击飞 |
| :---: | :---: |
| ![星芒展开，暮星入场，六颗星依次点亮](docs/StarfallReveal.gif) | ![暮星换上蓝衣与冰枪，受击后碰撞倒地](docs/StarfallLive.gif) |

动图取自 [Reveal.json](examples/Starfall/Reveal.json) 和 [Live.json](examples/Starfall/Live.json)。按[场景制作手册](examples/Starfall/README.md)可以调整闪光曲线、校验摘要后只改一个字段，或单独查看大画布的一块。战斗演示按角色实例换装，物理模拟每 10 毫秒推进一次。

普通透明底或纯色底单人全身图可试跑 `CWANG=0 sh tools/BuildBattle.sh examples/Vesper/Portrait.png build/portrait --auto`。先审查十块拆件的关节，再调 `Guides.json` 中的六条分界，用 `--guides` 重建。实时换装演示使用下方的 19 网格持械模板。

## 暮星的六组战斗动作

每张 GIF 同时播放向右和向左的两个片段。动图取自 [Field.spx](examples/Vesper/Field.spx) 的 19 个网格，12 段动画共用一张 656 × 656 图集。

| 待机 · 呼吸和发尾跟随 | 移动 · 交替抬脚 |
| :---: | :---: |
| ![左右待机](docs/VesperGuard.gif) | ![左右移动](docs/VesperMove.gif) |
| **攻击 · 蓄力突刺** | **受击 · 后仰回稳** |
| ![左右突刺](docs/VesperDuel.gif) | ![左右受击](docs/VesperHit.gif) |
| **技能 · 跃起下斩** | **死亡 · 倒地停留** |
| ![左右跳斩](docs/VesperSkill.gif) | ![左右倒地](docs/VesperDeath.gif) |

用 `openspine examples/Vesper/Field.spx` 打开工程，点 **Textures** 加载图集，切到 **Animation**，用 **Clip >** 和 **Play** 播放。立绘 [Portrait.spx](examples/Vesper/Portrait.spx) 单独加载。

## 从一张原画到可换武器的战斗小人

下面三张动图都从[同一张原画](docs/VesperMaster.png)生成。程序拆出 9 块画材，用相邻像素补齐关节遮挡，再绑定到 19 个网格。冰蓝短枪与原剑共用握点。

| 自动拆件 · 原剑 | 换装 · 冰蓝短枪 | 布娃娃倒地 |
| :---: | :---: | :---: |
| ![单图生成跳斩](docs/VesperDraft.gif) | ![换装后跳斩](docs/VesperFrost.gif) | ![触地回弹与停稳](docs/VesperRagdoll.gif) |

用[已核验的 Wang](docs/AgentGuide.md) 在仓库根目录运行以下命令，输出目录须为新路径。

```sh
CWANG=0 sh tools/BuildBattle.sh docs/VesperMaster.png build/my-duelist
CWANG=0 sh tools/BuildBattle.sh docs/VesperMaster.png build/frost --weapon frost --ragdoll
```

默认模板适合透明底、朝左、双脚分开、持剑前伸、后发飘向右侧的小人。换角色时请检查 `Review.jpg` 的肩膀和手部。遮挡处由局部像素推断。用 `--weapon 自定义.png` 换上自己的 172 × 124 武器，用 `--weapon none` 卸下。布娃娃模拟结果写入死亡片段。704 × 704 单页 RGBA8 占 1.98 MB，手机帧率和功耗尚未实测。

[两个版本的对照和复现](examples/Vesper/README.md) · [战斗原画](docs/VesperMaster.png) · [角色制作技能](.agents/skills/spine-character/SKILL.md)

当前源码只处理图像与无声动画。编解码、封装、回读和样例生成均使用 Wang。
游戏事件只传递整数、浮点和文本。含音频语义的导入会明确失败。
详见 [Agent 开发手册](docs/AgentGuide.md) 和[批量与分页编辑协议](docs/AgentBatch.md)。

用当前源码构建后，可用 `openspine export-media examples/ClockworkBird.spx Bird.webm webm`
导出三帧骨架预览，或用 `openspine convert-image Input.png New.webp` 做无损转码。输出必须是新路径。

## 安装 OpenSpine

Windows x64 使用 MSI。把安装包放在脚本旁，运行 `.\install.ps1`，默认安装到 `D:\IDE\OpenSpine`，仅没有 D 盘时使用 `C:\IDE\OpenSpine`。Git Bash 也可运行 `sh ./install.sh`。macOS ARM64 使用 DMG，运行 `sh ./install.sh` 安装图形编辑器和命令行程序。打开 `~/Applications/OpenSpine.app` 即可编辑，运行 `~/.local/bin/openspine desktop-check` 可检查窗口绘制和缩放。两种安装包尚未签名。详见[安装和打包说明](docs/WindowsDistribution.md)。

## 直接使用 0.2.0

进入 Windows 安装目录，双击 `openspine.exe` 即可打开样例。选择 **Animation**，点击时间线或按空格播放。切到 **Modeling** 编辑骨骼，保存前可以撤销。指定 `--new` 可以在新路径创建工程。关闭窗口不会自动保存。

```powershell
./openspine.exe examples/ClockworkBirdMeshPreview.spx
./openspine.exe --new Drawing.spx
./openspine.exe production-check
./openspine.exe export-workspace examples/ClockworkBirdMeshPreview.spx Frame.png fonts/NotoSansSC-Regular.ttf animation Flap 0.5
./openspine.exe mcp
```

Windows x64 和 macOS ARM64 的窗口、CLI 和 MCP 共用同一入口。Linux 构建使用无窗口入口，可用同一套 CPU 绘制代码导出工作区 PNG。两种安装包内的 Noto Sans SC 附有 OFL 许可。

从源码构建请使用已核验的 Wang 1.1.0 候选编译器和仓库的 v3 依赖锁，详见[构建说明](docs/StockDesktop.md)。

参见 [英文 README](README.md)、[格式规范](docs/SPX.md) 与 [开发计划](PLAN.md)。

```sh
export CWANG=0
wang run src/Main.wang -- create examples/NewProject.spx
wang run src/Main.wang -- validate examples/ClockworkBird.spx
wang run src/Main.wang -- evaluate examples/ClockworkBird.spx Flap 0.25
wang run src/Main.wang -- roundtrip examples/ClockworkBird.spx examples/Copy.spx
wang build src/Main.wang -o build/CoreCli
```

create 生成原创三骨骼样例；create 和 roundtrip 使用用户指定目标路径原子写入，
若存在则替换。evaluate 无写入，输出 TSV 世界坐标、角度、骨骼长度。文件访问受
Wang 文件系统沙箱限制，读取后完整校验。当前格式支持绑定姿势、父子链、绝对局部
变换关键帧及线性插值（角度不自动取最短路径，允许多圈）。

macOS arm64 Wang 1.0.9 定向 VM/native 各 9/9 通过，原生 CLI 创建、验证、
求值、逐字节往返和错误退出已实测；不等于跨平台或生产级签收。

Agent CLI 已支持 add-bone、set-bone、add-clip、set-key、remove-key；
具体参数见英文 README 和 help。先复制并验证工程，再对指定路径原子写入，
允许输入输出路径一致，不合法操作不改变原文件。核心提供 32 个快照、
最多 8 MiB 序列化数据的内存撤销/重做（不持久化）；定向 VM/native 各 4/4，
原生 CLI 骨骼、动画片段、关键帧编辑及失败保留原文件已验证。

`runtime/src/Skinning.wang` 提供刚性点/矩形挂件与 CPU 蒙皮顶点计算：最多 16,384
顶点、每顶点四个不同骨骼影响、98,304 三角形索引；权重归一化并拒绝非有限数、
零权重和非法索引，不返回部分结果。定向 VM/native 各 7/7。当前是几何计算，
不包括贴图、GPU 渲染、SPX 蒙皮存储、缩放与剪切及编辑器创作流程。

桌面编辑器已完成基础窗口、Setup/Animate 切换、骨骼选择和属性编辑、
时间轴定位、插帧、循环播放及明确保存/重载。
参见 [编辑器使用说明与真实原生画面](docs/Editor.md)。GUI 使用当前编译器，
并锁定指定 wang-gui 提交；真实实体鼠标、其他平台和持续播放验收仍未完成。

另支持 new 新建单根工程，inspect 输出工程和动画明细，set-clip 改名/
调整时长，remove-clip 删除指定片段，remove-bone 仅允许删除无子节点且无
动画关键帧的非最后骨骼并正确调整保留索引。原生 CLI 和定向 VM/native 6/6
验证这些操作，失败保持原文件。

新 SPX/2 支持持久化刚性 region：稳定 ID、骨骼引用、名字、相对资产路径、
局部矩形中心/旋转/宽高。拒绝绝对路径和目录穿越，记录不读取/内嵌贴图。
原无挂件 SPX/1 样例逐字节保持不变。CLI set-region/evaluate-region/
remove-region 已支持，求值四个世界坐标角点；定向 VM/native 各 4/4，
原生 CLI 往返、非法路径失败保护与删除后恢复 SPX/1 已验证。仍未实现贴图
渲染、加权网格工程存储、完整创作编辑。最新 CLI 需要支持 const 的当前编译器。

编辑器已接入核心有界撤销/重做历史；绑定姿势、关键帧、分支编辑、脏状态及
保存/重载流程经 VM/native 各 5/5 与真实 macOS 注册控件探针验证。
实体输入仍单独待验。

双骨骼解析 IK 已有独立核心求解器（明确弯曲方向、可达范围夹取、退化和
非有限输入处理），返回关节/末端世界位置及角度，定向 VM/native 各 8/8。
尚未接入工程约束持久化、编辑器和自动动画回放。

SPX/3 加权网格工程持久化已接入真实 CPU 蒙皮：项目总量最多 32 网格、
1,024 顶点、6,144 索引；每顶点 1–4 个按骨骼编号升序的不同影响，权重
使用总和为 1,000,000 的正整数百万分比，稳定 ID 与 region 共用命名空间。
CLI set-mesh-sample 生成原创三顶点网格样例，inspect、
evaluate-mesh、remove-mesh 可检查、求值、删除；通用 Edit.SetMesh API
接收自定义拓扑。真实 CLI 输出混合顶点 (27.5490381,-0.25)，非法输入
不修改原文件，保留原 SPX/1、SPX/2 语义。贴图不读取，GPU 渲染与网格编辑器
创作仍待完成。

本轮冻结编译器定向验证 Project 9、Edit 6、Region 4、Mesh 7、Skinning 7，
VM/native 各 33/33，原生无 unsupported，Main 所有权检查通过。

SPX/2 编辑器刚性挂件预览已验证：层级/视口选中、属性检查、局部几何事务编辑、
撤销/重做、动画跟随及真实原生实色三角形回读；参见编辑器文档。未加载纹理。

SPX/3 加权网格编辑器预览已落地：真实 CPU 蒙皮坐标投影为 GPU 实色三角形，
四顶点/双三角样例、层级/中心点选择与只读属性检查。macOS 真实设定/动画帧
选中网格掩码差异 11,951 像素，实际加权坐标变化而工程序列化不变。
状态 VM/native 各 7/7，原 region 原生控件探针回归通过。纹理读取、GPU
蒙皮及网格权重编辑仍未实现，不声称物理鼠标验收。

### JSON 编辑器工程转换

两种不同格式共用 .spx 后缀：本工程 SPX/1–31 与 JSON 编辑器工程 v1
不可混用，普通打开/验证会拒绝 JSON。显式 inspect-editor-project 检查
可转换性，import-editor-project 将受限绑定姿势、刚性挂件与线性平移/旋转轨道转换为新的目标文件，不写源文件。
`wang run src/Main.wang -- import-editor-project Original.spx NewNative.spx`
先完整验证，然后原子发布新文件；拒绝覆盖任何已有目标，不使用 shell 重定向。
错误输出到 stderr；包含资源引用的工程必须使用相同的目录路径前缀。

仅支持单骨架、父节点先出现、局部位置/旋转/长度、最多六位小数的有界
普通十进制；不支持的插槽/皮肤/动画、未知字段、重复键、缩放/剪切、资源关联、
伴随作者状态等一律拒绝。刚性挂件仅允许单 default 皮肤、每插槽同名唯一挂件、
相对图片路径与显式尺寸；不加载图片字节，输出应保留在源目录以保持相对路径。平移与旋转轨道从 0 秒开始，关键帧时间严格递增，
相对绑定姿势；按各轨道时间并集合并，较短轨道保持最后值。旋转使用 angle 或 value（不可同时），
角度限定 ±180°，相邻变化小于 180°；拒绝绕圈歧义、混合、其他轨道和三次曲线；支持线性/阶跃。不是完整兼容、原样往返或无损迁移。原文件及
伴随文件不修改，不能代替源编辑器的并发保存协议。定向转换 VM/native 各
3/3，原生工程格式回归各 9/9；原生 CLI 实测合成输入转换及 SHA 不变。

显式目标迁移 VM/native 各 7/7；macOS 实际 VM/native CLI 验证重开、并发两次仅一份成功、
拒绝已有文件/硬链接/符号链接（含悬空链接），源文件及伴随状态不变、无暂存残留。
需要支持 `Sys.FsWriteTextNewAtomic` 的 Wang 编译器（公开核心提交 `f01a2e3831a0dc51ea2b4bb965885cabc49b4324` 或更新）；其他平台尚未验收。

时间轴支持选中骨骼精确上一个/下一个关键帧与可撤销删除；参见
[编辑器验收](docs/Editor.md#selected-key-workflow)，VM/native 各 8/8。

时间轴 Dopesheet 的 **Multi** 模式中，选同一动画内 1～64 个不同轨道的精确关键帧，
点击 **Del N** 一次删除并可一次撤销。空选、已进入拖动准备状态都不会退回删除光标所在
骨骼帧；标记过期、重复、跨动画或删除后曲线失去端点时整批拒绝，原模型、选区及撤销记录
不变。受保护源采样曲线需先显式转换，删除不会自动重写曲线。非 Multi 模式保留原单帧删除。

Multi 模式也支持键盘操作：先点击时间轴标记明确聚焦选区，再按物理向前删除键
**Delete**（不是 Backspace）。只接受无修饰键的首次按下，长按重复或重复按下不会再删。
其他鼠标按下、修饰键、文本编辑/输入法、弹窗、捕获、播放、拖动准备或失焦会撤销此焦点，
不把普通选区当成全局删除目标。文本字段及非 Multi 模式行为不变。
[WGIE 内存回放](tests/MultiDeleteShortcut.test.wang) 在带锁定字体的隔离目录通过
VM/native 各 3/3，本轮不涉及真实物理键盘或窗口。
[定向测试](tests/MultiDelete.test.wang) 使用文档中的 Wang 1.1.0 正式工具链，VM/native
各 4/4，桌面入口所有权检查通过；本轮未运行真实窗口点击回放或重新打包。

Setup 骨骼树支持事务式创建子骨、依赖保护删除与局部变换保持的父节点切换，
见[编辑器验收](docs/Editor.md#setup-hierarchy-authoring)。

选中刚性挂件后可显式 Preview PNG，最多 8 MiB／4096×4096、64 MiB 解码 RGBA、非交错 8-bit RGB/RGBA，
沙箱读入并移除私有暂存文件，仅保留一个宿主纹理。macOS OpenGL 实际像素回读验证
动画纹理随骨骼移动；不声明图集/网格纹理或其他平台。详见[验收](docs/Editor.md#bounded-selected-png-preview)。

加权网格也支持选中 PNG 预览：持久化 UV＋CPU 蒙皮顶点＋单次 GPU 纹理批次。
真实 M4 纹理动画掩码变化 12,114 像素，刚性预览回归帧哈希完全一致；
不是 GPU 蒙皮，未声明图集、权重创作及其他平台。

Setup 支持新建/删除挂件、挂件/网格相对素材路径编辑弹窗、取消与撤销。非法路径不修改
原状态，VM/native 状态各 10/10，M4 注册控件及文本事件处理验证；不声明物理键盘/IME。

Setup 选中挂件可事务式转换为同 ID、素材、骨骼与四角几何的双三角刚性权重网格，
支持网格删除、撤销；VM/native 11/11，原生注册控件验证，不声明自由三角剖分或权重绘制。

Setup 网格支持精确顶点选择和双骨骼整数权重 ±10% 调整，逆绑定保持 setup 世界点、实际动画变形，
禁止静默丢弃 3/4 骨影响；支持撤销。VM/native 12/12＋各 1 项拒绝用例，真实原生注册控件验证。

SPX/4 支持单一静态世界目标双骨 IK，CLI `set-ik`/`remove-ik`，实际原生验证动画 0、0.5、1 秒
末端保持目标 (10,10)，不兼容父子/平移关键帧拒绝且原输出字节不变；移除恢复原 SPX/1。
持久化 3/3、纯求解 8/8、受影响转换 7/7（VM/native）；未声明多约束、混合、原编辑器 IK 导入。

Setup 双骨 IK 检查器：选择连续子骨创建，层级/视口目标选中、世界 X/Y 调整、翻转弯曲，
动画预览、保存重载与可撤销删除；VM/native 14/14，真实 M4 窗口注册控件验证目标命中，
不声明物理拖拽、多约束、混合及原编辑器全部 IK 兼容。

原编辑器只读盘点：`wang run src/Main.wang -- inventory-editor-project Original.spx`，输出版本化 JSON
包括准确源字节 SHA256、多骨架名称和活动骨架、已知/不支持字段、集合数量及伴随文件摘要匹配状态。
各成员独立候选兼容不等于全工程转换；未知值和数字字面量留在原文件，不写源文件，不应用作者状态。
局部盘点上限每文件 1MiB／64 成员／32 层／8192 tokens，并非源格式限制。VM/native 各 2/2，
实际原生 CLI 独立 SHA256 验证 Unicode＋CRLF、多成员、巨型数字和匹配/失配伴随，源文件不变。

无损活动骨架切换：`wang run src/Main.wang -- select-editor-skeleton Original.spx Selected.spx MEMBER`，
仅替换或插入 activeSkeleton 字符串 token，其他字节（未知字段、数值字面量、CRLF）原样，
输出仍是原 JSON 工程而非原生 SPX。仅同目录新文件，任一端存在作者伴随、目标已存在、身份不存在均拒绝，
不重新绑定摘要，不写原文件，不宣称源编辑器事务协调。VM/native 各 2/2，实际原生并发只一份成功。

多骨架显式单成员转换：`wang run src/Main.wang -- import-editor-member Original.spx Native.spx MEMBER`，
精确指定成员（可非当前活动），严格支持子集才写同目录原生新文件，其他成员明确不包含于独立产物，原工程不变。
项目未知扩展、目标成员不支持内容、任一端作者伴随或已存在目标拒绝；不宣称整个工程转换。
VM/native 各 2/2，实际原生 CLI 非活动 Unicode 成员挂件＋动画、并发仅一份成功。

不可变源迁移快照：`snapshot-editor-project Original.spx Backup.spx.snapshot.json`，单个新文件原子发布，
精确 UTF-8 主文件及可选伴随字节 Base64＋独立 SHA256。未知作者版本仅原样封存，不应用、不重绑、不宣称配对一致。
`inspect-editor-snapshot` 验摘要；`extract-editor-snapshot INPUT NEW_OUTPUT.payload project|companion` 仅新非活动 payload，
暂不进行双文件恢复或资源复制。总输入局部上限 512 KiB，快照 1MiB；VM/native 各 2/2，
实际原生独立摘要与 Base64、并发一份成功、篡改/活动路径拒绝，源文件不变。

SPX/5 可选保存源元数据快照：原 assetRoot 解码路径及精确字符串 token、原 skeleton 对象 token（数字字面量保留），
支持 4.3/4.3.patch、images、hash、bounds/FPS；仅冻结来源，不是编辑后当前语义。规范相对资源根＋images 前缀
映射显式相对挂件路径，不加载、移动或复制资源，绝对/遍历/未知元数据拒绝，同目录新输出。VM/native 导入各 8/8、
持久化 IK 各 4/4，针对 profile 各 1/1；实际 CLI 独立解码原始 token、路径与字节精确 SPX/5。

SPX/6 出向分量阶跃 mask：X=1、Y=2、旋转=4，0–7。CLI `set-step` 精确已有关键帧；源线性/阶跃
相互独立时序合并，不错误插值保持分量。VM/native step1/1、导入9/9，实际原生混合姿势及非法 mask 拒绝。

### SPX/7 静态绘制顺序

`inspect-draw-order INPUT` 检查从后到前的附件 ID；`set-draw-order INPUT OUTPUT ID...`
必须提供所有附件的无重复排列；`move-draw-order INPUT OUTPUT ID earlier|later`
交换相邻层，`reset-draw-order INPUT OUTPUT` 恢复旧隐式顺序。建模 Inspector
Back/Front 操作可撤销，刚性区域与加权网格可混排。Mac M4 CGL 实际重叠
24,788 像素改变，Undo 全部恢复，原始工程不变。动态绘制顺序、图集仍待实现。

### SPX/8 PNG 图集子矩形

支持多个附件引用同一相对 PNG，根据稳定 ID 指定左上角 X/Y/宽/高。
`set-atlas-rect INPUT OUTPUT ID X Y WIDTH HEIGHT` 检查输出工程的 PNG 尺寸；
`inspect-atlas-rects INPUT` / `remove-atlas-rect INPUT OUTPUT ID` 查询和移除。
Inspector 预览后可启用裁剪、逐像素微调、清除以及 Undo，刚性区域与加权
网格共用真实 GPU 子矩形。M4 CGL 实测刚性 25,200、网格 25,021 个精确
像素，无错误区颜色。自动打包、旋转/裁边和多纹理缓存仍未完成。

### 原编辑器兼容文本图集（4.3 子集）

`inspect-atlas Art/Pack.atlas` 查看图集页、区域和不支持原因。
`bind-atlas-region INPUT OUTPUT Art/Pack.atlas ATTACHMENT_ID EXACT_REGION`
显式选择唯一名称，图集路径以输出工程为基准，真实 PNG 候选尺寸须与声明
一致，原工程/图集/PNG 不修改。支持 bounds 和 xy/size；旋转、裁边、序列、
PMA、repeat 或歧义区域拒绝绑定。仅迁移图集矩形，不保留采样器设置。

选中 PNG 的安全预算：8 MiB 压缩输入（Wang 显式大型有界读取契约）、4096 单边、
64 MiB 解码 RGBA，最多一张选中纹理。实际 2048×1100 合成图集仅 12,477
字节压缩，解码 9,011,200 字节，刚性 / 加权网格裁剪真实帧、越界与 Undo
验证通过，不保留大型测试素材。

### SPX/9 原生三次曲线

`set-curve INPUT OUTPUT CLIP BONE TIME x|y|rotation X1 Y1 X2 Y2`
针对相邻准确关键帧的出向分量，X 控制为归一化时间，Y 控制是绝对局部值。
`inspect-curves INPUT` 查询，`remove-curve` 恢复线性；Graph Inspector
支持 X/Y/Rotation、精确关键帧点击、Ease/Linear 和控制柄数值微调/Undo。
M4 实际 Graph 线变化 972 像素，Undo 完全恢复；原编辑器 4.3
十段 float32 采样曲线为不同语义，由 SPX/10 独立保留。

### SPX/10 源编辑器采样曲线

显式迁移 4.3 JSON translate/rotate Bézier 数组子集，保留原始数值控制柄、
相对关键值、原始时间及绑定偏移；本地帧标识按源 float32 收窄。实际原源
纯采样函数的合成数据参考 54 个分量，最大绝对误差 3.553e-15（含 0.9
十进制终点）。Graph 可显示源模式，明确 Ease cubic/Linear 才会替换；
实际图线变化 2,072 像素，Undo 完全恢复。混合独立关键时刻拆分采样区间、
float32 时间重合及不支持旋转/字段均拒绝，不覆盖源文件或现有输出。


新 Wang 独立 8 MiB 有界读接口不改变默认 1 MiB 契约。同尺寸 2048×1100
低/高熵 PNG 压缩 12,477 / 1,529,073 字节，均通过实际 GPU 裁剪；
旧 1 MiB 读接口拒绝高熵样本且不覆盖现有输出。不保留大型用例。

### SPX/11 游戏动画事件

定义与稳定事件 ID 支持 int32、float、UTF-8 字符串，mask 位 1/2/4
控制覆盖默认值，保留同时刻重复事件。CLI `set-event-definition`、
`set-event-key`、`inspect-events`、`events-between` 等；播放前向
(from,to]，-1 初始含零点，可限定 0–4 次环绕，拖动时间轴不触发。
Dopesheet 可新建事件类型、添加和选择事件，Inspector 调节时间/整数/浮点、
清除覆盖、删除与 Undo；文本使用精确 CLI。Mac M4 CGL 事件区变化
9,295 像素，Undo 完全恢复。支持源事件独立动画与默认/覆盖值，音频、
逆向、多轨混合仍待完成。

### SPX/12 动画绘制顺序

`set-draw-key INPUT OUTPUT CLIP TIME ID...` 精确帧完整 ID 排列；
`move-draw-key` 邻层交换，`inspect-draw-at` 查询，`remove-draw-key`
移除。动画 Inspector Back/Front 自动记录当前帧；时间轴 Key order /
Remove order 与稳定标记便于精确编辑。第一帧前 setup、之后保持最近帧、
循环恢复起点。支持源 4.3 drawOrder 插槽偏移子集，冲突/越界/重复帧拒绝。
实际 M4 CGL 重叠 24,788 像素切换，循环与 Undo 全部恢复，真实 Save
与 CLI 精确一致；drawOrderFolder/混合及动画挂件切换仍待实现。

### SPX/13 逻辑插槽和挂件切换

逻辑 SlotGroup 稳定 ID 与刚性区域/网格 ID 分离，成员只允许一个激活，
空字符串隐藏。CLI `set-slot-group`、`set-attachment-key`、
`inspect-visible` 等，Inspector Activate/Hide、时间轴离散切换和 Undo。
同一插槽的挂件必须连续于所有绘制排列，整体移动，不允许拆散或不安全删除。
M4 实际重叠 24,768 像素切换、隐藏，循环/Undo 全恢复；真实 Save 精确等于
CLI。已支持源默认皮肤刚性区域替代挂件子集，多皮肤与网格源迁移仍未完成。

### 原编辑器默认皮肤替代挂件

显式迁移一个 default skin 下同插槽的多个刚性 region，逻辑源插槽名称与
确定性 hash 几何 ID 分离，字典重排不变；旧同名独立区域保持原字节。
动画 slots/attachment 中精确名称激活，null/缺失名称隐藏，原 drawOrder
按逻辑插槽偏移再展开连续成员。未知/显式空名称、多个皮肤、源网格/颜色
时间轴或者 float32 帧重合拒绝。真实源形态合成工程实际 M4
17,462 像素切换/隐藏，Undo 完全恢复，源文件和 companion 不动。

### 网格编辑
原生 SPX 支持 CLI 创建任意有界三角网格、顶点位置/UV、1–4 骨骼精确权重、
增删三角形和安全删除未引用顶点。建模 Inspector 支持增加、转移、删除权重
及几何编辑，支持 Undo。详见 [命令和限制](docs/SPX.md#arbitrary-mesh-authoring)。

原版 4.3 默认皮肤无权重和 1–4 骨骼权重网格的受限导入已支持，保留混合绘制顺序
和离散附件切换；非单位总权重、未识别的网格元数据、暂不支持的形变曲线和多皮肤拒绝转换，
不会静默丢失。详见 [兼容范围](docs/SPX.md#bounded-original-43-mesh-source-conversion)。

SPX/14 保留原版可选 hull、边索引顺序和约定、原始尺寸。建模模式显示轮廓和显式边，
支持清除后 Undo；含元数据的拓扑变更需显式清除，防止静默错位。

SPX/15 支持原生及受限原版 4.3 网格形变关键帧，区分无权重绝对坐标和加权局部偏移，
支持线性/阶梯插值、时间线选择、Inspector 局部 X/Y 编辑及 Undo。

SPX/16 保留原版受限采样三次贝塞尔形变插值和原始时间控制点，支持显式线性化、
Undo，并拒绝静默拆分采样曲线。

SPX/17 支持显式启用持久化资产 GUID，同一图集由不同附件共享一个资产 GUID，
路径重构需匹配原路径和版本号；仅修改工程引用，不会擅自移动实际文件。

Images 资产浏览器已使用稳定 GUID 行和独立附件引用，支持按路径/GUID 检索、
过滤隐藏后保留选择、Reveal、受保护的引用路径重构和 Undo。Dev Agent 支持实测的语义操作，
不会移动实际资源。

SPX/18 支持受限原版多皮肤区域/网格变体，独立稳定皮肤、挂件占位名、几何 ID，
缺失覆盖时回退默认皮肤，动画切换依赖占位名而非具体几何；支持 Skins 选择和 Undo。

原生皮肤支持显式迁移、创建/克隆/改名、挂件占位和变体绑定、引用保护删除。
Skins/Slots 可完成克隆一套皮肤、独立编辑几何、创建/清除覆盖，支持保存与 Undo。

SPX/19 支持挂件槽与附件 RGBA、线性/阶梯颜色关键帧（完整 RGBA 或独立 RGB/Alpha），
纹理和网格使用实际直通 Alpha 混合，不重复乘纹理透明度。Tint Inspector 支持编辑、关键帧和 Undo。
原版三次颜色曲线、双色染色、非普通混合模式仍未支持。

SPX/20 支持有符号非均匀骨骼缩放、Normal 仿射继承矩阵、X/Y 独立缩放动画关键帧
（原生绝对值或原版 4.3 相对倍率）、加权形变与准确的逆绑定；实测镜像纹理、
保存和 Undo。暂不兼容非 Normal 继承和带仿射的 IK；SPX/21 补充局部剪切。

工具栏 **Textures** 可显式开启整场景 PNG 预览，同一个 GUID/路径图集只解码一份，
每个附件独立裁剪和染色。**Preview** 隐去骨骼及网格编辑辅助线，显示完整场景。
支持有限缓存、自动元数据失效、手动刷新、释放及缺图回退，不扫描资源目录。

SPX/21 支持 Normal 继承下 X/Y 独立局部剪切角度、原生绝对值或原版 4.3
相对 Setup 的线性/阶梯动画，和有符号缩放共同组成真实仿射矩阵，
加权形变和逆绑定沿用同一矩阵。其他继承模式及仿射 IK 仍显式拒绝。

SPX/22 支持真正独立的凸多边形裁剪附件，即使结束 Slot 的附件被隐藏，
仍会准确结束裁剪。CPU 裁剪保留区域/加权网格 UV 与直通 Alpha 染色，
支持树选择、顶点修改、创建/删除和 Undo；暂不支持加权/凹多边形/反向/嵌套裁剪及动态切换裁剪。

## 无界面游戏运行时

独立 [Wang 运行时库](runtime/README.md)，使用 `export-runtime INPUT.spx NEW.spxr`
和 `export-resources INPUT.spx NEW.json` 显式导出带版本、长度和 SHA-256 校验的
SPXRBIN1 包及资源 GUID 清单；与编辑器共享仿射姿态、骨骼蒙皮、裁剪和事件求值。
纯 CPU 快照，不依赖 GUI，不自动复制资源，也不代表已完成 GPU 蒙皮或外部引擎集成。

## Agent 批量事务

使用 `plan-batch` 只读预审，再以计划 SHA-256 调用 `apply-batch`，
所有受检操作必须全部成功才生成一个同目录新 SPX 文件；旧项目及资源不改动。
详见 [严格 JSON 事务格式](docs/AgentBatch.md)。

Dev 现有可见原生 Agent batch 窗口：固定私有待审文件、查看受检事务与摘要，
取消或一次性提交为一个 Undo/Redo，不隐式保存，旧请求及过期模型会拒绝。
当前实际 macOS 验证，Windows 的批量流程尚未验收；Release 无该调试入口。
