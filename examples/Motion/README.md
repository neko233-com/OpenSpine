# 用 spine-character 制作二维动画

从仓库根目录运行 [制作脚本](../../.agents/skills/spine-character/scripts/make.sh)。[技能入口](../../.agents/skills/spine-character/SKILL.md)列出了各类对象的制作方法。[原画与粒子制作](../Atelier/README.md)使用当前默认入口。这里的五个几何样例只用于回归测试，演示绑定与时序，换成自己的分层 PNG 后可以复用动作。

| [动物 · 月下狐狸](animal.motion) | [怪物 · 守望翼兽](monster.motion) |
| :---: | :---: |
| ![小跑与尾巴摆动](../../docs/Motion/animal.gif) | ![预警、收翅与俯冲](../../docs/Motion/monster.gif) |
| [UI · 蓄能确认](ui.motion) | [特效 · 星芒爆发](vfx.motion) |
| ![按压、充能与完成](../../docs/Motion/ui.gif) | ![聚拢、爆发与消散](../../docs/Motion/vfx.gif) |
| [场景 · 灯塔黄昏](scene.motion) | [抽卡 · 星落](../Starfall/README.md) |
| ![远山、海面、船与岸边视差](../../docs/Motion/scene.gif) | ![暮星抽卡](../../docs/StarfallReveal.gif) |

## 一键生成

按[开发手册](../../docs/AgentGuide.md)使用核验过的 Wang 1.1.0 和仓库锁。所有输出选择不存在的新目录。

```sh
export CWANG=0
make_spine=.agents/skills/spine-character/scripts/make.sh
sh "$make_spine" gallery build/gallery
sh "$make_spine" human build/hero docs/VesperMaster.png
sh "$make_spine" gacha build/reveal
sh "$make_spine" battle build/impact examples/Starfall/Live.json build/hero
```

| 模式 | 可选第三、四参数 | 产物 |
| --- | --- | --- |
| animal、monster、creature | 原画 PNG、特效 .opfx。creature 必传原画 | Creature.spx、蒙版、图集、深度图、动图 |
| vfx | 特效 .opfx | Particles.opfx 和动图 |
| animal、monster、ui、vfx、scene | 显式传 .motion，可加分层 PNG 目录 | 单个 SPX 工程、图集、预览和检查报告 |
| gallery | 无 | 一次编译生成上述五个示例 |
| human、human-auto | 单张原画 | [持械或自适应人物](../Vesper/README.md)的 Field.spx、图集、交换文件与双向六组动图 |
| gacha、battle | [Stage JSON](../Starfall/README.md)、角色资产目录 | 场景副本与 Preview.gif。battle 未指定资产目录时构建默认持械示例 |

略去源路径会选仓库示例。人物与 Stage 的输入要求不同。抽卡默认读取 examples/Vesper 的 Portrait 工程。战斗需要 704 页的分层持械角色。二者需要锁定字体，必要时设置 OPENSPINE_FONT。自定义角色目录与替换 PNG 由作者保留，脚本不会复制整个外部目录。

## 五种 .motion 示例怎么改

直接打开 Motion.spx，在编辑器加载同目录 Atlas.png 并播放 Play。Source.motion 是重新生成用的源文件。若已在编辑器改过 SPX，保留该工程并用 [SPX 事务](../../docs/AgentBatch.md)继续修改，重新编译源不会合并手改内容。Frame800.png 是 800 毫秒的审片帧，Preview.gif 以 100 毫秒间隔采样 0–1900 毫秒。第 2000 毫秒由网格检查覆盖。

### 改一处动作并单帧复查

```sh
export CWANG=0
mkdir -p build
wang build tools/Motion.wang -o build/motion-tool
s=build/motion-tool/openspine
src=examples/Motion/animal.motion
base=$("$s" "$src")
"$s" "$src" patch "$base" Tail 'key 500 0 0 22' build/tail.motion
"$s" "$src" frame 500 build/before.png
"$s" build/tail.motion frame 500 build/after.png
sh "$make_spine" animal build/new-fox build/tail.motion
cmp build/gallery/animal/Atlas.png build/new-fox/Atlas.png
```

补丁按部件和原时间定位整行，保留其他行和换行格式。拒绝旧摘要、缺失的键、非法值和已存在的目标。摘要只涵盖源文件字节。修改时间点、层级或增删关键帧时直接编辑工作副本。单帧命令跳过整段 GIF 编码，仍会校验并构建整个小型工程。原生工具批量导出时可直接执行 `"$s" 输入.motion 已创建的空目录`，由调用方管理暂存和审计。

### 换手绘部件

以狐狸为例，先读 build/gallery/animal/Parts.tsv。Head 的裁切尺寸为 87 × 67，枢轴为 (49,46)。在自己的画材目录提供同尺寸的 Head.png，尽量保留枢轴周围的遮挡余量。若输入为整张动物原画，先拆分画材并对齐枢轴。没有自动识别动物身体结构的步骤。

```sh
sh "$make_spine" animal build/costume examples/Motion/animal.motion art/fox
"$s" examples/Motion/animal.motion frame 700 build/ear.png --art art/fox
```

程序仅查找已有网格同名的静态 PNG。每张最多 2 MiB，尺寸必须精确匹配。没有匹配项、尺寸错误或动画 PNG 会被拒绝。未指定的部件保留源图形。若想从头制作一套立绘，可用 box 占位并让左上角坐标等于负枢轴，宽高等于画材尺寸。保留原 PNG 目录、名称大小写与源文件，复制 Source.motion 本身无法恢复外部画材。

### 写一个新工程

```text
motion 1 Coral 191524
part Fin - 240 108
box d040a0 -8 -8 16 16
key 0 0 0 0
key 1000 38 0 50
key 2000 0 0 0
```

用 UTF-8，每行以 LF 或 CRLF 结束，包括最后一行。字段用单个空格分开。可留空行，整行注释从第一列的 # 开始。

| 行 | 含义 |
| --- | --- |
| motion 1 名称 RRGGBB | 项目标识、预览底色。底色不写入图集，需要实体背景时创建首层 |
| part 名称 父名 x y | 声明枢轴。父名为 - 表示相对 480 × 216 画布左上角，其他为相对父枢轴。向右、向下为正。父先于子，后画的层盖住先画的层。没有形状的部件可以做空父骨 |
| box 色 x y 宽 高 | 左上角和尺寸 |
| oval 色 x y rx ry | 中心和半径 |
| poly 色 x1 y1 x2 y2 … | 按边界顺序列出 3–32 个点，按奇偶规则填充 |
| key 毫秒 dx dy 顺时针角度 [横向百分比 纵向百分比] | 当前部件相对初始枢轴的位移，默认缩放 100%。每段线性插值，末键保持。动画轨从 0 开始，时间严格递增 |

形状坐标相对当前部件。使用不带前导零的整数，坐标和角度绝对值至多 2000，时间 0–2000 毫秒，缩放 1–400%。部件名使用 ASCII 字母、数字和下划线，不能以数字开头，最长 48 字符，忽略大小写时也应唯一。Root 为内部保留名。保留项目名和部件名可维持骨 GUID。

[读取器](../../tools/MotionRecipe.wang)只接受小型工程。源最多 64 KiB、1023 行、48 部件、2–256 个变换键。每个有画材的部件生成一个刚性四边形。按绘制顺序自动打包，单页上限 768 × 512。面积、顶点和层数都有限制，超预算时拆分镜头或裁小画材。剪裁、变形网格和 IK 需要转到原生工程编辑。当前工具不会将任意输入图自动变成这些模板。

## 回归与预算

```sh
CWANG=0 sh .agents/skills/spine-character/scripts/verify.sh
CWANG=0 wang test tests/Motion.test.wang --strict -j 1
CWANG=0 wang test tests/Motion.test.wang --strict --native -j 1
```

制作脚本在新暂存目录构建，重新解码 SPX 和图集，逐帧检查 GIF 索引、时长与量化像素。MobileRigAudit 以 60 Hz 含终点共 121 次检查裁切、影响数和三角形绕向。Audit.txt 的 changedSteps 表示相邻采样中像素有差异的次数。报告列出单页 RGBA 字节和未裁切面积，未测设备上的帧率、批次或显存。验收脚本另对照仓库动图、改动隔离、替换画材与失败路径。
