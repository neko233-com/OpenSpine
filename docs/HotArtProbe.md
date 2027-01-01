# 用角色原画测整页发布和局部换图

[原生探针](../tests/HotArtProbe.wang)使用仓库里的四张公开素材，分别为[月狐](../examples/Atelier/Fox.png)、[星龙](../examples/Atelier/Wyrm.png)、[暮星立绘](../examples/Vesper/Portrait.png)和[暮星拆件图集](../examples/Vesper/Field.png)。四张大图和一张小图共同填充一页。测试只使用这些文件的临时副本。

## 复现

从仓库根目录使用[已核验的 Wang 和依赖锁](AgentGuide.md)。下面的命令在 macOS 上为一轮创建新的私有目录。测 4096 时修改 `edge` 后重新运行整段。

```sh
(
  set -eu
  export CWANG=0
  edge=8192
  mkdir -p build
  work=$(mktemp -d "$PWD/build/art-probe.XXXXXXXX")
  trap 'rm -r -- "$work"' EXIT
  : "${OPENSPINE_WANG:?set the checked native compiler path first}"
  "$OPENSPINE_WANG" build tests/HotArtProbe.wang -o "$work/probe"
  mkdir -m 700 "$work/art"
  cp examples/Atelier/Fox.png examples/Atelier/Wyrm.png \
     examples/Vesper/Portrait.png examples/Vesper/Field.png "$work/art/"
  (
    cd "$work/art"
    export PATH=/nonexistent
    "$work/probe/openspine" "$edge" seed
    /usr/bin/time -l "$work/probe/openspine" "$edge" bench
  )
)
```

`seed` 在透明画布中央按整数倍率复制原始 RGBA 像素，不做插值。月狐与星龙原图均为 1536×1024，暮星立绘为 1024×1536，拆件图集为 656×656。4096 档前三张用原始分辨率，拆件图放大 2 倍。8192 档前三张放大 2 倍，拆件图放大 6 倍。这样可以保留实绘纹理、透明边缘以及透明像素的 RGB。页尺寸包含透明留白和挤出边，不能按同等数量的独立原画采样点理解。

四张大图在两档的单张大小分别为 2044×1916 和 4092×3964。最下一行另放 252×252 的 `Patch.png`，从月狐中央截取。局部改图时，将它替换为星龙的同尺寸中央区域。含两圈挤出边的改动范围为 256×256，在 8192 页上占约 0.098%。

## 读数与联调

`bench` 只运行一次，依次在同一进程调用三次 `Hot.Now`。输出时间为微秒，分别对应 `coldUs` 首次发布、`patchUs` 替换一张小图后的发布和 `boneUs` 移动一根骨骼后的发布。素材准备、输入文件替换、修改 SPX 和最终独立校验均在这三个计时区间之外。查看[发布回执](HotPublish.md)区分重算与写入。

- 首次生成 `Packed.atlas`、一张方页、JSON、bytes 和热重载记录。
- 小图变更只需更新页文件及热重载记录，骨架和图集文本写入次数均为零。
- 骨骼变更应写两份骨架和热重载记录，页文件写入次数为零。检查 `packedSourceDecodes` 和 `packedPageEncodes` 可以发现重复解码和编码。
- 最后独立读回图集文本、方页及五张输入，按图集区域逐行核对全部 RGBA 字节和两像素挤出边，包括四个角。`/usr/bin/time -l` 的进程耗时和峰值 RSS 包含这次额外校验。

若要在其他进程进行[多工程联调](EngineReload.md)，保留 `seed` 步骤并省略 `bench`。在同一工作目录观察 `Rig.spx`，从引擎订阅 `Packed` 的 `Flap`。首发就绪后调用一次 `probe 8192 change`，等待引擎看到新版本，再调用 `probe 8192 verify`。这里的 `probe` 代指上面构建出的可执行文件。两次调用使用与 `seed` 相同的边长。`change` 检查 `HotArt.seed` 中的边长和两个 PNG 的摘要，不接受已被改写的输入。多路订阅共享像素预算，8192 方页占满单路上限。

## 同步发布实测

在 macOS ARM64 上使用 `CWANG=0`，原生程序运行时 `PATH=/nonexistent`。对照 OpenSpine `5d2757f`、Wang `cb2f14a7`、WangImage `b4a34153`。本次使用 [Wang 2f022681](AgentGuide.md#工具链和锁) 和 WangImage `bdbbe6a5`。同一套 8192² 原画输入，按旧、新、新、旧、旧、新交替执行，各取三次中位数。每次在一个新目录内首发、换图和修改骨骼，三步共用同一个进程。

| 同步操作 | 对照 | 本次 | 降幅 |
| --- | ---: | ---: | ---: |
| 首次发布 | 1782.43 ms | 1681.75 ms | 5.6% |
| 替换完整 252×252 贴片 | 115.06 ms | 94.92 ms | 17.5% |
| 骨骼更新 | 18.93 ms | 12.25 ms | 35.3% |
| 全过程含独立回读的峰值 RSS | 1024.92 MB | 1022.48 MB | 0.2% |

六次的最终 PNG、图集、JSON、二进制和提交标志逐字节一致。PNG 为 17,862,033 字节，SHA-256 为 `198e4be4ada99b71c309b686f235e22f1d05fd5680d4f2cf118eda4073430e8d`。这组计时不含引擎端的读取和姿势更新。持续修改时的平均延迟、存活对象和实际 RSS 见[双工程长测](VerifySoak.md#当前锁定版本实测)。

### 早期同步发布记录

macOS ARM64，显式 `CWANG=0`，执行时 `PATH=/nonexistent`。以 OpenSpine `bdc56b7`、Wang `73eba6d0`、WangImage `59bf5977` 为对照。在同一台机器上按旧、新、新、旧、旧、新顺序运行同一份原画。表中候选构建使用 Wang 开发版（基于 `f7f08aaa`，含临时值回收，编译器 SHA-256 为 `6b2536bde15cff54bf97e6cc5ddd90c7bfbeb534b3e3e6fba2ec695eb5fb7fd7`）和 WangImage `ad00a7ee`。各取三次中位数，包含工具链和依赖变化。

| 8192 方页 | 上一版 | 本轮候选 | 降幅 |
| --- | ---: | ---: | ---: |
| 首次发布 | 2.326 秒 | 1.857 秒 | 20.2% |
| 整块 252×252 贴片替换 | 124.94 毫秒 | 118.12 毫秒 | 5.5% |
| 骨骼更新 | 20.12 毫秒 | 20.01 毫秒 | 0.5% |
| 三次发布及独立校验的进程峰值 RSS | 1025.51 MB | 1024.80 MB | 0.07% |

首次直接放置五张源图。改图只解码和重绘一块，重编 256 行、复用 7936 行。改骨骼没有触发图像解码、页面编码或页面写入。六次运行的最终页面和提交标记逐字节一致。每轮独立解码核对五个区域和挤出边的全部像素。

更新变长压缩行缓存和路径绑定后，用最终的 [Wang cb2f14a7](AgentGuide.md#工具链和锁) 与 WangImage `b4a34153` 独立复核一次。首发 1.787 秒，局部发布 113.30 毫秒，骨骼更新 18.61 毫秒，进程峰值 RSS 为 1024.72 MB。JSON、二进制、图集、PNG 和标记均与对照逐字节相同。页面共 17,862,033 字节，SHA-256 为 `198e4be4ada99b71c309b686f235e22f1d05fd5680d4f2cf118eda4073430e8d`。单次复核未纳入上表。

如需分离首发内存，在新的私有目录中运行 `seed` 后，仅执行 `/usr/bin/time -l "$cli" export-now Rig.spx`。此时 `cli` 应为同版编译器构建的绝对路径。本轮候选首发进程峰值 RSS 单次实测为 352.93 MB，包含一张占 268.44 MB 的 RGBA 画布。该命令不包含后续改图和独立像素检查。

### 完整原画轮换

在上面 8192 的复现脚本中，保留 `seed`，省略 `bench`。离开 `$work/art` 子 shell 后、自动清理前运行以下命令。

```sh
"$OPENSPINE_WANG" build tests/HotSourceProbe.wang -o "$work/full"
mkdir -m 700 "$work/whole"
for name in Fox Wyrm Portrait; do
  cp "$work/art/Tile$name.png" "$work/whole/"
done
(cd "$work/whole" && PATH=/nonexistent /usr/bin/time -l "$work/full/openspine")
```

[整图探针](../tests/HotSourceProbe.wang)在一个观察器内循环三张不同的 4092×3964 原画，每次完整替换同一路径。输出为 4096×3968。24 次发布各执行一次直接解码和写页，未命中最近两版，首发后骨架写入次数始终为零。每次从磁盘重读页面，核对三个不同的 SHA-256 按原画依次复现。同一探针在此前版本耗时 19.64 秒，峰值 RSS 为 262.23 MB。上版候选耗时 14.22 秒，峰值 RSS 为 256.41 MB。Wang `2f022681` 和 WangImage `bdbbe6a5` 的一次完整运行耗时 13.72 秒，峰值 RSS 为 215.97 MB。下文和[双工程长测](VerifySoak.md)另列局部换图数据。

首次和局部打包共用 WangImage 的有界 PNG 解码器。单张 252×252、212,766 字节的普通固定块贴片连续解码 64 次，临时分配版本的进程峰值为 85.61 MB，复用版本为 3.51 MB，耗时从 5.80 秒降到 0.66 秒。复用同一解码器执行 512 次时峰值为 3.57 MB。这是隔离解码测试。完整进程仍会分配发布和读取状态，见[连续换图实测](VerifySoak.md#当前锁定版本实测)。

### 上一版基准

Apple ARM64、Wang 1.1.0、`CWANG=0`。使用 WangImage `2306f15` 的编码器（后续 `04f2911c` 增加了读取接口）测试 8192 实绘样例。一次冷发布用时 3.442 秒，首次局部换图 314.30 毫秒，骨骼更新 115.06 毫秒。只重编了 256 行，复用 7936 行。五个区域和两圈挤出边逐像素通过。

三次同步发布和最终像素检查所在进程的峰值 RSS 为 1566.57 MB，高于此前的 1396.49 MB。此处包含整页验证，不能用这个峰值推算常驻观察器每次换图的增量。参见[持续换图记录](VerifySoak.md)。

## 上版同步读数

Apple ARM64，Wang 1.1.0，`CWANG=0`，WangImage `476005db`。四张实绘原图和第五个局部区域与下方旧版对照一致。每项是一次本机读数，实际耗时受负载与 PNG 可压缩性影响。

| 方页 | 首次发布 | 局部换图 | 骨骼更新 | 重编行 / 复用行 | 进程峰值 RSS |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4096 | 5.036 秒 | 322 毫秒 | 82 毫秒 | 256 / 3840 | 663.06 MB |
| 8192 | 9.530 秒 | 448 毫秒 | 153 毫秒 | 256 / 7936 | 1396.49 MB |

两档都只解码并重绘一张变化的散图，骨骼修改时整页复用。8192 探针的进程峰值 RSS 从 3994.53 MB 降至 1396.49 MB。编码后仍要读写和校验完整 PNG。后台监视器使用常驻任务，另一次 [BlackEngine 双工程验收](VerifyAsync.md) 分开记录了合图时间与引擎采样时间。

## 后台合图期间的编辑器逻辑

在上面的 `seed` 步骤之后、首次发布前，可用 [EditorActivityProbe](../tests/EditorActivityProbe.wang) 替代 `bench`。用同一编译器构建，进入上述临时目录后无参数运行。探针实际调用桌面版后台监视器和 30 fps 逻辑步进，每轮休眠 5 毫秒。一次 8192 原画冷发布期间累计 1510 次监视器轮询、306 个逻辑步，轮询加逻辑处理的最大值为 102 微秒，含休眠和调度的最长轮询间隔为 9.77 毫秒。该次使用 WangImage `b3ed915` 的写入端。它不打开窗口，不包含选中贴图的界面解码、绘制、系统输入延迟或屏幕刷新率。

## 优化前对照

Apple ARM64，Wang 1.1.0，`CWANG=0`，OpenSpine `aeb5355` 与 WangImage `1fc3eee`。各一次原生观测，运行时 `PATH=/nonexistent`。当时的图集缓存最多容纳 8 MiB，这两组的页文件均超过限制。三次发布每次都重新解码五张输入并编码一页，即使骨骼变更没有写入页文件。

| 方页 | 首次发布 | 局部换图 | 骨骼更新 | 初始 PNG | 换图后 PNG |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4096 | 9.261 秒 | 9.702 秒 | 9.881 秒 | 11,847,003 B | 11,879,162 B |
| 8192 | 14.104 秒 | 14.643 秒 | 16.552 秒 | 17,829,114 B | 17,862,033 B |

以上读数针对本机的同步发布路径。图集内容与[稀疏边界色样](AtlasPack.md)不同。桌面输入响应、引擎收到更新的延迟和移动设备帧耗时需分别测量。
