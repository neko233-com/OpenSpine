---
name: spine-character
description: 制作、调试和审查 OpenSpine 二维动画。用于人形立绘与战斗小人、动物步态、怪物和 Boss 攻击、游戏 UI 动效、技能特效、抽卡演出、视差场景。支持兼容导出 .spine 编辑器工程、SVG 曲线分层、单张人形、四足和翼兽原画拆件补边、Gamma 和 Linear 色彩空间、深度图、2D 光照、描边、粒子编辑、VTuber 参数试镜、换装、布娃娃、OpenSpine SPX 与场景局部修改、动图审片和移动端预算评估。
---

# OpenSpine 动画制作与审片

先读用户的最新意见和现有工程，找出要改的是造型、动作意图、运行开销还是交付格式。工作室名只用于描述画面目标。拆解镜头、轮廓、材质、明暗、节奏等可检查的特征。创作原创角色，使用用户提供或获准使用的资产。不要下载商业游戏的模型来换皮。

## 先选动作对象

只读本次需要的分支。已有工程优先保留原骨架、尺寸、部件名和时间基。用户没有要求重做时，先定位要动的部件和前后关键姿势。单纯网站布局、静态海报和安装器不走这个流程。

| 用户意图 | 模式和制作依据 | 第一项检查 |
| --- | --- | --- |
| 可编辑 .spine、SVG 分层、粒子换帧 | [交付和复核](../../../docs/SpineProject.md) | 骨骼、附件路径、网格内部边和时间轴回读 |
| 人物立绘、Q 版战斗、左右六动作 | [画材与人物](references/illustration.md)、[human 或 human-auto](references/battle.md) | 身体比例、手势、持械侧 |
| 宠物、四足、飞鸟、鱼、蛇 | [animal](references/animal.md) | 支撑相、关节方向、附肢延迟 |
| 怪物、Boss、蓄力、冲撞、阶段变化 | [monster](references/monster.md) | 预警与命中窗口、弱点位置 |
| 按钮、进度、确认、面板、HUD | [ui](references/ui.md) | 锚点、输入反馈、取消与重入 |
| 法阵、斩击、爆发、拖尾、环境粒子 | [vfx](references/vfx.md) | 主峰、遮挡和透明覆盖 |
| 抽卡、稀有度亮相、大 UI 分块 | [gacha](references/stage.md) | 抽取结果、可跳过节点和文字宽度 |
| 海景、视差、天气、可循环背景 | [scene](references/scene.md) | 视差次序、画外余量和接缝 |
| Gamma、Linear、透明混合、引擎导入 | [选择与校准](../../../docs/ColorSpace.md) | 先确认合成通道，旧工程默认 Gamma，独立检查深度和遮罩 |
| 深度图、光照、描边、VTuber、Web 试镜 | [角色材质与表演](references/atelier.md) | 姿态隔离、暗边、关节露底、输入复位 |
| 换装、换武器、物理击飞 | [battle](references/equipment.md) | 实例隔离和接触 |

多个对象同镜头先读[组合与交接](references/composition.md)。按主动作安排时间，再接子轨。若需求超出预设，按部件拓扑创建新的工程，明确哪些部分需要宿主实现。

## 生成、修改、验证

OpenSpine 从仓库根按 [Agent 手册](../../../docs/AgentGuide.md) 核对锁和 Wang。保持 `CWANG=0`，只走项目视觉接口。以下命令运行[制作脚本](scripts/make.sh)，示例用公开素材。处理用户素材时显式传入源路径，缺少素材时说明示例的用途。

```sh
export CWANG=0
make_spine=.agents/skills/spine-character/scripts/make.sh
sh "$make_spine" animal build/fox
sh "$make_spine" monster build/dragon
sh "$make_spine" vfx build/nova
sh tools/Atelier.sh web build/fox
```

侧身四足、正面翼兽和未知单体先读[单图制作与试镜](references/atelier.md)。用 `creature 新目录 原画.png [特效.opfx]` 试分区，按 `Parts.tsv` 检查蒙版和图集。其它结构依照解剖重新分层。禁止把几何测试图当成角色交付。五种 `.motion` 回归模板仍可按[工程手册](../../../examples/Motion/README.md)更换同名 PNG、按部件改关键帧、单帧复查。

保留 SPX、源画、蒙版和粒子参数。已有 .spine 先用 inspect-spine-project 核对版本、摘要、动作名，支持等长改名。调整 4.3.00 网格时，先用 inspect-spine-mesh 核对插槽、顶点和绑定顺序，再用 edit-spine-mesh 提交带摘要的补丁。新角色用 `CWANG=0 sh tools/SpineProject.sh --prepare build/dragon build/delivery --bake-fx`，交付 4.3 JSON 和 images/，检查前后景、隐藏帧、换装和尾帧。无需特效时省略最后一个参数。禁止调用官方编辑器或把导入材料称作新建的 .spine。

矢量图标或角色按[月蛾样例](../../../examples/Vector/Luna.svg)编写闭合路径。相邻同骨路径合成一张图，需拆开编辑时分配独立骨骼。修改曲线重绘，修改姿势只动 SPX。按目标设备投影密度选分辨率，并检查整个循环的边界。

## Spine 4.3 发布

先看[游戏交付与回放](../../../docs/SpineDelivery.md)。Atelier 角色保留原画光影，默认走普通骨架，只有需要随骨架播放特效时才加 `--bake-fx`。发布前核对附件切换、页名、Alpha、空帧、粒子遮挡和宿主空间。分别标明引擎求值、软件绘制和设备实测范围。

## 单图战斗角色入口

按 [双向战斗流程](references/battle.md) 核对背景、姿势和比例。普通单人全身图先用 `CWANG=0 sh tools/BuildBattle.sh 输入.png 新目录 --auto`，保留 Guides.json 供逐处修正。左向持械小人用默认分层模板。打开审片图和动图，对比握点、前后脚和肩关节，核对 Audit.txt 的补画量与最小面积比。只在复现暮星分件样例时用 `--vesper`。不得用样例替换用户的输入。

## 运行时与镜头制作

- 需要换装备、击飞或物理倒地时先读[装备与物理](references/equipment.md)。区分导出前换图、关键帧烘焙与游戏实例模拟。校验同屏角色互不影响。
- 抽卡、闪光、角色登场、大 UI 和单字段修改按[场景流程](references/stage.md)操作。只改镜头时保留 SPX 和图集。先审一帧，再出动态预览。记录所用模板、输入摘要、格式、分块坐标和未覆盖的验收条件。

## 明确交付对象

- 分别定义立绘和场内小人的观看距离、朝向、屏幕高度、同时出现的数量、镜头和必须读出的动作。两种比例对照发型、眼睛、道具持手、衣摆方向和标志色。优先解决缩小时脸和手势是否读得清。
- 先辨认文件和运行时。OpenSpine 原生工程用 SPX 和相对路径 PNG，按项目的 openspine 技能和锁执行。Spine 编辑器源、运行时 JSON 或二进制、图集和预览各自交付，声明实际验证的版本。通用 SPX 导出不能承诺商业编辑器无损往返。
- 给每个动作写一句能从轮廓判断的表演目标。例如“暮星压低重心，向前刺出一剑，收回到警戒姿势”。先画准备、发力、极值、缓冲和恢复，给每段标秒数、固定接触点和视线目标，再定需要的关节。循环、单次、打断和回待机分别测试。

## 制作顺序

单张原画、原画转 Spine、战斗小人、左右攻击或角色重设计先读 [原画到成品](references/illustration.md)。

1. [拆件与绑定](references/rig.md) 给每块画材分配父骨、旋转中心、遮挡顺序、隐藏区域、活动范围和远景替代。先用完整静态合成核对原画，再测试关节极值。发现露底就回补遮挡区域。
2. 动作先做重心、承重脚、髋胸反向和手持道具弧线，单独检查这些主运动。再加眼神、眨眼、头发、饰品和衣料。用逐级错开的方向变化表达惯性。刚性件保持长度，围巾根固定，末端跟随。表情替换时保持脸的基准点。
3. [性能与审片](references/review.md) 在固定镜头下导出连续帧与关键帧对照，检查小尺寸和局部放大图。按最差姿势检查资源、接缝、接触、网格和循环。修复具体故障后，重放同一动作同一时刻。给出可重复的用例。
4. 交付可编辑源、最小资源集合、预览和复现命令。预览明确说明取自哪个工程、片段、时刻及隐藏了哪些附件。硬件数据和静态预算分开。若缺少目标设备，写明未测。不要把自测通过写成美术验收或商业作品同等质量。

## OpenSpine 实例

人物用例见 [暮星](../../../examples/Vesper/README.md) 和 [角色测试](../../../tests/Vesper.test.wang)。新角色需要重新标定比例和预算。通用部件测试见 [Motion.test.wang](../../../tests/Motion.test.wang)。参考资料和适用边界见 [公开来源](references/sources.md)。
