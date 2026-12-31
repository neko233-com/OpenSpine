# 从原画到角色试镜

从仓库根运行，使用[锁定的 Wang](../../docs/AgentGuide.md)。以下路径都指向源码工具，当前上架的安装包未包含这些独立窗口。公开样例是为本项目生成的两张原创透明原画。动图由 Wang 的骨架求值、三角形绘制、材质和粒子合成，WangImage 编码后逐帧回读。每段 2 秒，共 20 帧，480 × 216。

| [月狐原画](Fox.png) | [星龙原画](Wyrm.png) |
| --- | --- |
| ![Ember](../../docs/Atelier/Fox.gif) | ![Astral](../../docs/Atelier/Wyrm.gif) |

## 生成和修改

```sh
export CWANG=0
sh tools/Atelier.sh auto examples/Atelier/Fox.png build/fox examples/Atelier/Ember.opfx --spine43
sh tools/Atelier.sh auto examples/Atelier/Wyrm.png build/wyrm examples/Atelier/Nova.opfx
sh tools/Atelier.sh animal examples/Atelier/Fox.png build/review examples/Atelier/Ember.opfx --mask build/fox/Mask.png
sh tools/Atelier.sh web build/fox
```

输出目录必须不存在。优先用透明 PNG 或边缘连通的单色背景。单文件最多 8 MiB，边长 64–4096，最多 4,194,304 像素。主体裁切后至少 48 × 48，宽高比 0.5–4。保持比例缩至 560 × 360 以内。

- `auto` 根据左右轮廓重合度、爪间空隙和重心选择解剖模板。对称度超过 71% 会优先尝试双翼。检测不到四个可分开的脚掌时可能拒绝。左右对称的非翼兽也会误判。
- `animal` 指定侧身朝左的四足，`right` 指定朝右，`winged` 指定展开双翼的正面单体。原画保留自身方向。按颜色边界、轮廓、连通区域与部位先验分区。只生成一段 Idle。其他拓扑请[手工分层绑定](../Motion/README.md)。
- `Mask.png` 与归一化画面同尺寸。`Parts.tsv` 记录十进制 RGB、分区框、图集原点、可见像素和补边像素。传入同尺寸、无抗锯齿的局部蒙版，透明像素沿用自动结果。原画本身透明处不能补标签。
- 同层内部像素沿最近边界向被前景挡住的区域延伸，优先镜像采样，最多 12 像素。细密纹样、完全不可见的面和较大遮挡需要人工重绘。具体审片步骤见[技能参考](../../.agents/skills/spine-character/references/atelier.md)。

## 工程、运行时与交付

保留源图、修正蒙版和发射器。用 OpenSpine 编辑 `Creature.spx`，配套 `Atlas.png`。`Creature.spxr` 和 `Resources.json` 是骨架运行时包与清单，颜色图、`Depth.png` 和 `Particles.opfx` 单独交给宿主加载。深度与粒子由 [CreatureScene](../../tools/CreatureScene.wang) 组合，普通 SPX 画布只展示骨架与图集。不要把预览图作为可编辑源。

`--spine43` 同时生成 `Creature.json`、`Creature.bytes` 和 `Creature.atlas`，共用 `Atlas.png`。此生成器将本地绝对姿势换算为相对绑定姿势，裁切交给 atlas。交换范围为本例的骨骼、加权网格和动画。粒子、深度、着色、交互和工程编辑元数据留在原生文件中。工程不需要 `.spine`。JSON 和二进制均经过本项目读取器复查，外部运行时需另验。

通用 CLI `export-spine-binary INPUT.spx NEW.bytes` 与 MCP `openspine_export_spine_binary` 都按输出后缀选择编码。`.bytes` 只写 4.3 二进制主体，旧 `.skel` 保留 OSPX 往返扩展。一般工程先核对兼容子集，保留原生源以备继续编辑。

## 粒子编辑器

![星芒爆发](../../docs/Atelier/Nova.gif)

```sh
export CWANG=0
src=examples/Atelier/Nova.opfx
sh tools/FxEditor.sh edit "$src" build/edited.opfx
sha=$(sh tools/FxEditor.sh digest "$src")
sh tools/FxEditor.sh patch "$src" "$sha" comets count 47 build/fewer.opfx
sh tools/FxEditor.sh gif build/fewer.opfx build/fewer.gif
sh tools/FxEditor.sh check "$src" build/probe.opfx
```

窗口读取本机默认安装的固定字体，或用 `OPENSPINE_FONT` 指向核验过的 NotoSansSC-Regular.ttf。选择发射器后在预览中点击定位，点击时间轴暂停并跳转。右侧点减号、加号或中间范围调值，Shift 加速十倍。支持单步撤销与重做。Save new 只写一次新路径。check 在独立窗口检查两帧、改位置、撤销和跳转。无需窗口时用摘要补丁，过期摘要、未知字段、越界值和覆盖写入均拒绝。

`.opfx` 使用空格分隔的十进制整数。首行 `opfx 1 seed durationMs`，种子 1–999999，时长 100–30000 ms。每行一个发射器，列顺序如下。

```text
id x y start span count life speed angle spread gravity radius size endSize color kind wind
```

ID 唯一，由 1–32 个英文字母、数字或下划线组成。坐标以左上为原点，Y 向下。时间为毫秒，跨度为零时齐射。速度以像素每秒表示，重力和水平风为像素每平方秒，角度用度。颜色为 RGB24 十进制，kind 0 为光晕、1 为星芒、2 为速度拖尾。精确范围见 [Particles](../../runtime/src/Particles.wang)。最多 12 个发射器，每个最多 512 个粒子，每轮总数不超过 2048。当前 GIF 及原画预览要求 2000 ms。

按绝对时间采样，同一时间可逆跳转。每个实例复用自己的有界池，跳过未出生和已消失的粒子。采样步长 1、2、4 保留相同编号的轨迹。池满、视口剔除和访问次数分别统计。修改种子或发射器顺序会改变轨迹。

## Web 试镜和材质

打开命令打印的本机地址。追加 `#check` 运行像素自检，页面底部应显示 PASS。只绑定回环随机端口，15 分钟退出，Ctrl+C 提前结束。浏览器传入有限范围的整数，原生 Wang 返回 RGBA8。浏览器负责控件、显示和自检，无上传、保存、相机或麦克风。可拖动光源、切换指针跟随、调转头和侧倾、拖时间轴、暂停和复位。焦点在页面时按空格播放，左右键按 30 fps 步进。

- [Avatar](../../runtime/src/Avatar.wang) 在每次新姿态中驱动 Head 子树。转头、抬头、侧倾为 −1 至 1。独立闭眼与下颌为 0 至 1，要求 EyeL、EyeR、Jaw 子骨。两个公开样例只有头部表演。这里没有面捕或 VRM 模型导入。
- [Relief](../../src/Relief.wang) 是固定功能 Wang CPU 着色器。原色、受光、深度、赛璐璐四种模式共用加权网格。深度来自部件边缘距离和明暗估计，白近黑远。可在独立工作副本中换成同尺寸同裁切、同透明度的灰阶 RGBA8 深度图。支持移动光源、受光、边缘光和 0–3 像素外描边。深度模式隐藏粒子。参数在本次试镜有效。

## 复验和预算

```sh
export CWANG=0
sh .agents/skills/spine-character/scripts/verify-atelier.sh
wang build tools/ParticleProbe.wang -o build/particle-probe
PATH=/nonexistent build/particle-probe/openspine examples/Atelier/Nova.opfx --window
```

无窗口时省略 `--window`。逻辑默认 30 fps，原生播放按 120 Hz 调度，错过的画面不排队。逻辑单次最多补算 250 ms。事件只在逻辑步触发。浏览器预览按请求返回最新输入，GIF 按 100 ms 采样。

| 样例 | 补边像素 | 网格 | 顶点 / 三角形 | 单张 RGBA8 字节 | 最小有向面积比 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 月狐 | 8452 | 9 | 108 / 114 | 1462272 | 0.9525 |
| 星龙 | 3986 | 7 | 106 / 122 | 1277952 | 0.9128 |

每个顶点最多两个权重。Idle 按 60 Hz 采样含首尾共 121 次。深度图另占等量纹理内存。数值不含中间缓冲和宿主资源。移动端需在目标机上另测持续帧时间、填充开销与内存。
