# 星落 · 抽卡、角色换装与大画布审片

| [抽卡亮相](Reveal.json) | [换装与击飞](Live.json) |
| --- | --- |
| ![星落抽卡](../../docs/StarfallReveal.gif) | ![战斗模拟](../../docs/StarfallLive.gif) |

这里有两个可编辑的镜头模板。场景 JSON 只保存演出参数，骨架、图集和替换纹理独立保存。修改标题或时间点无需再拆图。工具从命令行运行，桌面编辑器可打开角色 SPX。

## 从仓库根目录复现

按[开发手册](../../docs/AgentGuide.md)核对编译器并使用仓库锁。脚本读取本机默认安装的字体。其他环境把 `OPENSPINE_FONT` 设为同一份锁定的 NotoSansSC-Regular.ttf。指定的文件和输出目录须为新路径。

```sh
export CWANG=0
sh tools/Stage.sh examples/Starfall/Reveal.json examples/Vesper build/reveal.gif
sh tools/BuildBattle.sh docs/VesperMaster.png build/actor
sh tools/Stage.sh examples/Starfall/Live.json build/actor build/live.gif
```

- 抽卡读取 `Portrait.spx`、`Portrait.png` 和第一个动画。入场、星芒、斜切名牌和逐星点亮由场景绘制。标题显示范围还取决于字宽。
- 战斗读取默认分层流程生成的 `Field.spx` 和 704 × 704 的 `Field.png`。仓库里 `examples/Vesper/Field.png` 是另一张 656 × 656 的精修页。两者不能混用。
- 在生成目录放一张 `Replacement.png` 就能替换冰枪。按 `Weapon.png` 模板保留 172 × 124 尺寸和握点，最多 1 MiB。换装用同 UV 的 `Wardrobe.png`，704 × 704，最多 4 MiB。缺省效果是蓝衣，覆盖 body、skirt、mantle、train 和 fold。使用原页作为服装页、原武器作为替换页，可隔离测试换装对姿态的影响。

## 一次编译，逐个字段调试

下例只改标题，之后单独调闪光。新文件返回新的 SHA-256。提交前用 `diff -u` 查看变化。需要撤销时继续使用原输入。在受限文件环境下把字体临时放到工程内，结束后只清理本轮的临时目录。

```sh
export CWANG=0
mkdir -p build
wang build tools/Stage.wang -o build/stage
s=build/stage/openspine
src=examples/Starfall/Reveal.json
base=$("$s" "$src")
next=$("$s" "$src" patch "$base" title '"NOVA"' build/title.json)
"$s" build/title.json patch "$next" flare '[[0,0],[340,100],[510,0]]' build/flash.json
sh tools/Stage.sh build/flash.json examples/Vesper build/flash.png
```

直接调用编译好的程序可省去脚本编译。参数依次为场景、资产目录、工程内锁定字体、新文件和格式，如 `"$s" build/flash.json examples/Vesper build/font.ttf build/check.gif gif`。摘要只覆盖场景原始字节。缓存键还应含工具版本、SPX、图集、字体、替换图和输出格式。命令拒绝旧摘要、未知或重复字段、越界值、无效 JSON 和覆盖目标。失败后重新审查源差异，不自动用新摘要重试。只替换值的字节范围，曲线作为一整个值替换。骨架变更用[批量和索引编辑](../../docs/AgentBatch.md)。

### 场景字段

[读取器](../../src/StageProject.wang)要求 19 个字段齐全，文件最多 32 KiB。坐标使用左上角为原点的 960 × 432 设计空间。

| 字段 | 范围和作用 |
| --- | --- |
| schema、scene | 固定 `openspine-stage/1`。模板为 `reveal` 或 `battle` |
| title、subtitle、stars | 抽卡主标题 1–32 UTF-8 字节，副标题最多 60 字节，星数 1–7 |
| accent、seed | 十进制 RGB 0–16777215，抽卡星空种子 0–9999 |
| focusX、zoom、ground | 抽卡中心 0–640，缩放 10–240，两个模板的纵向基准 0–720 |
| entry、flare | 抽卡入场和闪光。每条 2–64 个 `[毫秒, 百分比]`，毫秒严格递增且在 0–30000，值为 0–200。段内平滑插值，两端保持 |
| swapMs、impactMs、impulse | 战斗换装和受击时刻 0–30000 毫秒，冲量 50–150%。动画只展示片长内的事件 |
| timeMs | 静帧时刻 0–30000 毫秒。动画输出从零开始 |
| magnify、tileX、tileY | 倍率 1–64，行列各从零到倍率减一 |

### 只查看大 UI 的一部分

```sh
a=$("$s" "$src" patch "$base" magnify 64 build/big.json)
b=$("$s" build/big.json patch "$a" tileX 32 build/col.json)
"$s" build/col.json patch "$b" tileY 32 build/tile.json
sh tools/Stage.sh build/tile.json examples/Vesper build/tile.png
```

64 倍时静帧逻辑画布为 30720 × 13824，单次只画一个 480 × 216 输出块，内部栅格为 960 × 432。相邻块固定同一时刻、倍率和种子。字体按原字形放大，纹理细节仍受源分辨率限制。当前没有整幅自动拼接或任意 UI 组件编排。修改文字后复查涉及的块，移动角色要覆盖新旧边界。

| 输出 | 采样 |
| --- | --- |
| PNG、JPEG/JPG、QOI、无损 WebP、合成 PSD | 480 × 216 单帧，PSD 不含可编辑分层 |
| GIF、APNG | 480 × 216，各 20 帧，每帧分别 100、70 毫秒。GIF 用全片调色板并逐帧回读时间与像素 |
| MOV、AVI、WebM | 240 × 108 单视频轨。前两种 30 fps 共 60 帧，WebM 25 fps 共 50 帧 |

## 运行时和预算

[LiveBattle](../../runtime/src/LiveBattle.wang) 的 `Create` 为每个角色创建独立实例。先加载纹理，再调用 `Dress(当前版本, 改动数组)`。每批 1–32 项，按网格 ID 寻址。重复、未知、过期或越界的修改整批拒绝。成功后版本加一。Handle 为 -1 时隐藏，0 为原页，1–255 由调用方映射到纹理。Tint 为 RGB。示例只映射 1 和 2。游戏负责资源生命周期。

在 24 骨持械模板上调用 `Launch`，再向 `Advance` 传入场地和经过的毫秒数。坐标向上为正。每步 10 毫秒，每次最多消费 100 毫秒，超过部分丢弃。九个圆形代理处理矩形场地和一个圆形障碍，关节弹簧限制转角，`Pose` 输出世界变换。CONTACTS 统计穿透修正次数，同一次碰撞可多次修正。没有角色互撞、连续碰撞检测或通用刚体求解。逐帧演出另在受击时添加旋转冲量，见 [Stage.wang](../../tools/Stage.wang)。

移动端优先复用绑定和纹理。每张 704 × 704 RGBA8 页占 1,982,464 字节，武器另占 85,312 字节。两页加武器约 4.05 MB，未计 mip、上传副本或其他对象。19 个网格共 126 顶点、88 三角形、166 个权重，每顶点至多两个。换页可能增加批次。只对需要击飞的实例推进物理。离线导出保留多帧，不能用于估算游戏帧耗。手机验收另测峰值内存、批次、过绘和帧时间。

局部回归使用 `CWANG=0 wang test tests/Stage.test.wang --strict -j 1`，并加 `--native` 再测。检查旧摘要和重复换装拒绝、角色隔离、不同帧间隔下的落点、关节长度、带障碍与空场的差异、引导线重建结果。
