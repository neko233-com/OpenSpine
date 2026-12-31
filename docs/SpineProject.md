# Spine 4.3 工程与导入数据

所有生成、检查和回读都使用 Wang，显式设置 `CWANG=0`。无需安装或启动 Spine。保留 SPX、原画、蒙版、SVG 和粒子参数，后续改动仍从这些源文件开始。

| 目的 | 输入与产物 | 本轮能验证的范围 |
| --- | --- | --- |
| 改已有工程中的一个动作名 | .spine → 新 .spine | 三份 4.3.00 实际工程，4.3.26 仅合成目录。检查改动范围与重压缩回读 |
| 微调已有网格 | .spine 和 JSON 补丁 → 新 .spine | 仅 4.3.00 特定内嵌网格，按顶点修改权重及绑定局部坐标 |
| 制作新角色、换装和特效 | SPX → Project.json 与 images/ | 4.3.26 数据，Wang 导入器回读。暂不能从 SPX 构造完整的原生 .spine 对象图 |
| 发布给游戏 | [Spine 4.3 数据和图集](SpineDelivery.md) | 单页 Atelier 资源与通用 CLI 的能力分开验收 |

目标版本参照 [Spine 更新记录](https://esotericsoftware.com/spine-changelog)。[导入数据](https://esotericsoftware.com/spine-import)和[运行时 JSON 读取器](https://github.com/EsotericSoftware/spine-runtimes/blob/4.3/spine-ts/spine-core/src/SkeletonJson.ts)用于核对交换字段。运行时文件不能改扩展名充当编辑器工程。

## 已有 .spine 的局部修改

从仓库根目录运行。用[核验过的 Wang 和锁](AgentGuide.md)。以下示例假设输入含有动作 jump。

```sh
export CWANG=0
export OPENSPINE_WANG="$PWD/build/stock-mac/wang"
sh tools/SpineProject.sh rig/Hero.spine
# 将上一步的 payloadSha256 复制到变量。
hash='替换为返回的完整摘要'
sh tools/SpineProject.sh rig/Hero.spine rig/HeroNext.spine "$hash" jump Leap
sh tools/SpineProject.sh rig/HeroNext.spine
```

已编译的 CLI 用 `inspect-spine-project INPUT.spine` 和 `export-spine-project INPUT.spine NEW.spine PAYLOAD_SHA256 OLD_CLIP NEW_CLIP`。MCP 用 `openspine_inspect_spine_project` 和 `openspine_export_spine_project`。检查传入 `path`，写入再传 `output`、`payloadSha256`、`clip` 和 `newClip`。读取结果包含 `version`、`animations` 和解压后载荷的 SHA-256。后续修改用新文件及其新摘要。

- 仅识别特定单骨架头部、唯一动作目录及记录边界。压缩流和载荷分别限制 1 MiB，动作数 1 到 512。旧名限 2 到 63 字节可打印 ASCII，新名等长且仅含英文字母、数字、下划线和连字符。忽略大小写检查重名。摘要过期、尾随数据、目录歧义、未知版本或目标已存在都会拒绝。
- 输出放在原工程旁以保持图片路径。工具不复制外部资源，也不修改游戏代码里按名字查找动作的引用。发布前在内存重新解析所有动作名和位置，逐字节检查改名范围之外的载荷，再压缩、解压比对，最后原子新建。压缩流本身可能大幅变化。
- 识别规则参考 [spine233-file-parser 的公开格式观察](https://github.com/neko233-com/spine233-file-parser/tree/8d0b58b1277eefe4f452e0e8dcc635ade966449c)。动作改名只解析上述局部字段，无法证明整个私有对象图有效或所有引用都可解析。保留原有其他字节，不支持在原生工程内部新建网格、约束、皮肤或时间轴。

[公开 demo](https://github.com/neko233-com/spine233-agent-cli/tree/main/demo) 的 hero、alien 和 raptor 均保存为 4.3.00，分别识别 12、4 和 5 个动作。前两份将 jump 改为 Leap，第三份将 walk 改为 Leap。独立对照解压字节，分别只有 3、3、4 字节变化。没有提交这些外部素材。4.3.26 的[合成用例](../tests/SpineProject.test.wang)只证明给定记录布局能处理，仍需真实同版工程验证。没有在官方编辑器内打开或做外观验收。

## 修改原生工程的网格顶点

以下操作只针对已识别的 4.3.00 内嵌网格。批量处理时编译一次并复用 CLI。

```sh
CWANG=0 wang build src/Main.wang -o build/mesh-cli
cli=build/mesh-cli/openspine
"$cli" inspect-spine-mesh rig/Hero.spine
"$cli" inspect-spine-mesh rig/Hero.spine cape
"$cli" edit-spine-mesh rig/Hero.spine rig/Next.spine rig/edit.json
"$cli" inspect-spine-mesh rig/Next.spine cape
```

首条检查列出可编辑网格。指定插槽后可以查看每个顶点的 UV、权重和局部坐标。下例为 `edit.json`，使用前填入检查结果的完整 `payloadSha256`，按自己的插槽和绑定顺序调整数值。

```json
{
  "payloadSha256": "替换为解压载荷摘要",
  "edits": [
    {"slot":"cape","vertex":0,"weights":[0.2,0.52,0.22,0.06,0],"influence":2,"xy":[-22.25,-67.125]},
    {"slot":"mouth","vertex":3,"influence":0,"xy":[42.5,17.25]}
  ]
}
```

- `vertex` 与 `influence` 从零计数。每个顶点的 `weights` 按同一网格的 `boneRefs` 顺序排列，填写完整数组，权重非负且总和为 1。引用号仅对当前工程有效。检查结果的 `xy` 每两个数对应一项绑定。补丁的 `xy` 只填写选中的一对骨骼局部坐标，必须同时指定 `influence`。可单独调整权重或坐标。
- 仅列出两处名称一致、三角形与 UV、外轮廓计数、骨骼引用表和顶点记录均符合预期的网格。含负权重、未知布局和链接网格的记录不开放写入。不得用列表长度推断工程网格总数。每个可编辑网格最多 1024 顶点、每点 8 个绑定，最多 64 个网格、8192 个顶点绑定。补丁最多 64 KiB、128 个不同顶点。摘要不符、重复顶点、非法值、整批无变化或目标已存在均拒绝。所有写入使用原有 float32 字段，不变更绑定数量、三角形和动画轨。
- MCP 用 `openspine_inspect_spine_mesh`（`path` 和可选 `slot`）、`openspine_edit_spine_mesh`（`path`、`output`、`patch` 文件路径）。单次操作也可用 `CWANG=0 sh tools/SpineProject.sh --mesh rig/Hero.spine cape`，写入时将最后的插槽名换为新工程路径和补丁路径。
- 实测公开 hero 工程列出 5 个可编辑网格。示例补丁只改变了解压载荷中对应的 20 个字节，CLI 和 MCP 输出一致。检查覆盖字段和字节范围，未验证官方窗口里的视觉结果。4.3.26 的网格写入仍关闭。

## 从 SPX 生成 4.3 导入数据

每条命令都要求新的输出目录。最后两条共用第一条生成的 SPX 和图集。

```sh
export CWANG=0
sh tools/Atelier.sh auto examples/Atelier/Wyrm.png build/dragon examples/Atelier/Nova.opfx --prepare43-fx
sh tools/SpineProject.sh --prepare examples/ClockworkBird.spx build/bird
sh tools/SpineProject.sh --prepare build/dragon build/clean
sh tools/SpineProject.sh --prepare build/dragon/Creature.spx build/effects --bake-fx
```

Atelier 写入 `build/dragon/Spine/`，单独调用写入指定目录。交付 `Project.json` 及同级的 `images/`。不带特效的 Atelier 入口为 `--prepare43`。旧的 `--spine` 和 `--spine-fx` 依赖编辑器，已移除。检查 JSON 时先核对 skeleton.images 和骨骼绑定姿势，再查看动作首尾帧、换装隐藏帧以及变形峰值。

- **网格与变形**。从三角形邻接关系追踪单一外边界，支持凹边界与内部顶点。边界顶点排在前面，重映射三角形、UV、权重、边索引及每个影响骨骼的 XY 变形通道。拒绝多边界、孔洞、非流形边和未使用的顶点。SPX 网格合计最多 1024 顶点与 6144 个三角形索引，单网格导出边索引不超过 6144 个整数。
- **约束与换装**。IK 要绑定目标骨，目标位置通过骨骼轨道控制。变换约束支持六轴同名映射，源和目标局部模式须一致。路径偏移先烘入控制点。组合回归包含 IK、变换和物理约束、双皮肤、剑与杖的切换和隐藏。暂不支持全部约束映射、带色调的散图和骨骼贝塞尔曲线。
- **资源与上限**。SPX 最多 1 MiB。图片使用相对 PNG 路径，可省略后缀，路径段只用字母、数字、下划线和连字符。最多 64 个源图，单图 8 MiB、总计 32 MiB。图集只支持未旋转和未修边的裁切。图片逐张 Wang 解码、裁切、编码并回读像素。JSON 最多 256 KiB，深度 16，65536 个词元。动作末端须有支持的关键帧。
- **粒子**。保留 `Particles.opfx`，用 `--bake-fx` 在两秒单动作中每 50 毫秒采样一次。要求根骨骼静止于原点，无仿射轨和动态绘制顺序。前后景分别裁切透明边，在 `FxBehind` 和 `FxFront` 按两倍显示比例放置半分辨率图。空帧隐藏，工程帧率 60，每三帧切一次附件。保留这两个组名给烘焙器使用。加色或滤色转换为普通 Alpha 有近似误差。星龙示例含 7 张网格图和 72 张粒子图。

## 可复现验收

```sh
CWANG=0 sh tools/VerifySpine43.sh
```

[组合样例](../tests/fixtures/Exchange43.json)从 6 根骨骼和 5 个附件起步。验证脚本独立回读未烘焙的 .bytes、烘焙后的 JSON 及其再导出的 .bytes，检查 75% 与 25% 权重、内部顶点重排后的四个非零变形分量、目标骨、局部偏移、物理强度、换装及隐藏帧、77 张 PNG 和 84 个切换键。另测输出目录冲突和二进制冒充工程的拒绝路径。临时目录随脚本退出清理。

## 从矢量曲线生成可动网格

![月蛾的双翼及尾翼](Atelier/Luna.gif)

```sh
sh tools/SpineProject.sh --prepare examples/Vector/Luna.spx build/luna --vector examples/Vector/Luna.svg 3
"$OPENSPINE_WANG" build src/Main.wang -o build/vector-cli
build/vector-cli/openspine export-vector examples/Vector/Luna.spx examples/Vector/Luna.svg build/detail.svg Idle 0.5 16
build/vector-cli/openspine export-vector examples/Vector/Luna.spx examples/Vector/Luna.svg build/frame.png Idle 0.5 2
```

- **继续调动作**。在 [Luna.spx](../examples/Vector/Luna.spx) 修改关键帧。SVG 的原点在左上角，中心对应骨架世界原点。每个路径在绑定姿势下绘制。`data-bone` 指定骨骼。连续同骨骼的路径按绘制顺序合并，第一条路径的 ID 为附件名。三倍重绘得到五张透明图片和五个四顶点网格，网格世界尺寸保持不变。检查绑定姿势没有超出画布，防止裁去边缘。
- **继续调轮廓**。编辑 [Luna.svg](../examples/Vector/Luna.svg)。支持 [SVG 闭合路径](https://www.w3.org/TR/SVG/latest/paths.html) 的 M、L、H、V、Q、C、Z 及小写相对指令。使用 `viewBox="0 0 W H"`、十六进制六位填色、填充透明度、非零或奇偶填充。数值限普通十进制。先把描边转轮廓、展开变换。拒绝脚本、外部引用、位图、渐变、文字及未知属性。输入最多 128 KiB、128 路径、4096 条命令。
- **取单帧**。CLI 的最后三个参数依次为动作、秒、整数倍率 1 到 64。绑定姿势用 `- 0`。MCP 工具 `openspine_export_vector` 对应 `path, art, output, clip, time, scale`。单帧可包含无绑定的静态路径。SVG 保留曲线，取样后的文件不重复绑定骨骼。PNG 从曲线重绘，最长边 4096，总像素不超过 4194304。默认 Gamma，选择 Linear 时在工作空间内混色。
- **准备双眼渲染**。运行时 `ParseVector` 解析一次并复用，`Rig.SampleVector(doc, clip, seconds, leftDensity, rightDensity)` 以较高的每单位投影像素密度细分贝塞尔曲线。两眼共享同一份有向轮廓，宿主按图层顺序及填充规则绘制。误差目标为 0.25 投影像素，密度限 (0, 256]，总边数限 16384。超预算返回错误。手机和头显上应缓存可复用的轮廓，避免每帧软件重绘全画布。尚未接入 PICO 或 Vision Pro 实机。

SVG 源曲线可重新细分，Spine 内的图片有固定分辨率。放大检查时优先查看 SVG，透明边缘看 PNG。README 动图由 [LunaPreview.wang](../tools/LunaPreview.wang) 从原始曲线和骨架绘制，含审片底色，共 40 帧，每帧 50 毫秒。它展示源动画，未采集官方窗口。
