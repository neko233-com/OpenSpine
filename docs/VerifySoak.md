# 多工程连续换图与内存验收

[VerifySoak.sh](../tools/HotReload/VerifySoak.sh) 让一个 OpenSpine 观察器同时发布两个工程，两个 BlackEngine 读取进程保持三份订阅。脚本每轮更换两份原画，等待三个订阅都完成该代采样，再进入下一轮。只做一次换图、并发顺序与异常恢复检查时，用较短的[异步联调](VerifyAsync.md)。

## 运行

在仓库根目录按[开发手册](AgentGuide.md)校验编译器与锁定依赖。使用同一版构建出的程序可跳过构建。以下示例使用公开的小图，运行 60 轮。

```sh
set -eu
export CWANG=0
: "${OPENSPINE_WANG:?set the checked native compiler path first}"
export PATH="$(dirname "$OPENSPINE_WANG"):$PATH"
mkdir -p build
bin=$(mktemp -d "$PWD/build/soak-tools.XXXXXXXX")
trap 'rm -r -- "$bin"' EXIT
"$OPENSPINE_WANG" build src/EditorMain.wang -o "$bin/editor"
sh tools/HotReload/Build.sh ../BlackEngine-Spine2D "$bin/reader"
cli="$bin/editor/openspine"
reader="$bin/reader/relay"
sh tools/HotReload/VerifySoak.sh "$cli" "$reader" 60
```

若需要长时间观察，在同一个 shell 里执行以下命令。每次更换之间等待一秒，300 轮约五分钟以上。

```sh
OPENSPINE_SOAK_PAUSE=1 sh tools/HotReload/VerifySoak.sh "$cli" "$reader" 300
```

只有改动大页合图、内存管理或引擎读图时才追加[实绘原画探针](HotArtProbe.md)。先测 4096，按需将末尾的边长换为 8192。旧版本可能提前触发内存上限。先定位增长原因，再增加轮数。

```sh
"$OPENSPINE_WANG" build tests/HotArtProbe.wang -o "$bin/art"
sh tools/HotReload/VerifySoak.sh "$cli" "$reader" 30 "$bin/art/openspine" 4096
OPENSPINE_SOAK_HEAP=1 OPENSPINE_SOAK_PAUSE=0 sh tools/HotReload/VerifySoak.sh "$cli" "$reader" 128 "$bin/art/openspine" 8192 unique
```

| 参数 | 默认值 | 范围 |
| --- | ---: | --- |
| 第三个位置参数，换图轮数 | 60 | 6 至 1200 |
| 第四、五个位置参数 | 省略 | 同时给出原画探针和边长 4096 或 8192 |
| 第六个位置参数 | 省略 | `unique` 每轮大页对应不同内容，须指定原画探针与边长，轮数为 16、64、96 或 128 |
| `OPENSPINE_SOAK_PAUSE`，换图间隔秒数 | 0.2 | 0、0.2、0.5、1、2 |
| `OPENSPINE_SOAK_RSS_MIB`，每个进程采样上限 | 2048 | 8 至 4096 MiB |
| `OPENSPINE_SOAK_HEAP`，采集存活堆 | 0 | 1 需要 macOS 的 `/usr/bin/heap`，至少 16 轮 |
| `OPENSPINE_SOAK_HEAP_MAX_KIB`，每进程每轮平均堆净增上限 | 未设置 | 设为 0 至 9999 的整数时必须开启堆采样 |

脚本在 `build` 下独立建目录，运行 Wang 原生程序时使用 `PATH=/nonexistent`。图像制作、编解码、合图和引擎采样都由 Wang 执行。脚本只调度进程、原子替换测试输入、对比原始字节与摘要、检查日志和采样 RSS。单次等待最多轮询 1200 次，每次休眠 50 毫秒。成功、错误或手动中断都只停止此次启动的进程并清理本次工作目录。

### 区分堆增长与 RSS

开启堆采样后，脚本在三份订阅确认该代数据后短暂停顿，分别检查自己创建的三个 PID。首次取整为总轮数除以 8，末次为总轮数减首次轮号再减 2。读取 macOS `heap` 的 `All zones` 总字节数，两次差值除以轮数差和 1024 得到 KiB/轮。另行报告存活分配数的净变化。采样可能影响计时，进程本身也可能保留合法的缓存。不能把所有增加都归因于不可达对象，也不能从 RSS 下降推断已释放全部临时值。

默认启用采样只报告结果。指定上限时，任一进程超限会让脚本返回失败。以下是用于复现残余增长的严格检查。本轮小图 16 次换图在零增长要求下按预期失败。省略上限或使用非零上限都不代表已实现零增长。

```sh
OPENSPINE_SOAK_HEAP=1 OPENSPINE_SOAK_HEAP_MAX_KIB=0 OPENSPINE_SOAK_PAUSE=0 \
  sh tools/HotReload/VerifySoak.sh "$cli" "$reader" 16
```

## 如何判定

- Big 用机械鸟和 16 个同内容文件打成 520×544 页。实绘模式改用公开插画填充一张方页，默认交替放入两张 252×252 贴片，`unique` 使用下文的不重复序列。Pet 用机械鸟和两张相同尺寸的颜色测试图。每次交换都改变时间戳，可以在文件时钟较粗的系统上持续复现。
- 先启动 Pet 的 JSON 和 bytes 订阅。观察器开始打包 Big 后切换 Pet 的贴图。实绘模式要求两份 Pet 订阅都在 Big 首次提交前完成换图。小图冷打包可能短于一次引擎轮询，故只检查每代进度。
- Big 的 bytes 订阅单独运行，8192 方页会用完单个消费者的像素预算。执行 N 轮后 Big 必须到达第 N+1 代，两份 Pet 订阅必须各到达第 N+2 代。校验每一代的 SPX、骨架、图集与页面摘要、仅纹理更新标志、解码尺寸、绘制段和换页次数。骨架与图集文本必须保持原始文件标识和字节。默认模式要求 Big 的两种页面有不同的摘要并按顺序复现，`unique` 要求初始版本和每次更新的摘要互不相同，实绘模式还会在最后逐像素核对所有区域与两圈挤出边。
- `Big publishes` 来自观察器的合图开始与成功提交时间差。各订阅的 `Read and pose` 来自读取端自身的计时，包含校验和首帧采样。两个指标都排除冷启动。不要跨进程相减时间戳。这项验收没有测量显示延迟、GPU 帧率或显存。

## 读懂常驻内存

脚本用 `ps` 只读取本次启动的三个进程。首次加载并在每轮订阅确认后各采样一次，每十轮输出一次原始 KiB 数值。等待期间约每半秒也检查一次上限。任一进程超过限额或退出就中止。此限额用于及时发现增长，不能限制操作系统分配，也可能漏掉短暂的峰值。

汇总表按进程报告首次 RSS、各代采样峰值、最后一次 RSS 和两段平均值之差，单位为 MiB。取窗口长度 `floor(N / 3)`，比较最后两个连续窗口。以 60 轮为例，前 20 轮预热，比较第 41–60 轮与第 21–40 轮的平均占用。任何一个进程的后段均值增加超过 16 MiB，脚本以非零状态结束。内存门限用于发现回归。通过短测只说明本次样本在门限内，仍需结合更长窗口、实际 RSS 序列和多种素材判断长期稳定性。

系统可能在测试中压缩或回收整段冷画布。为避免负增长掩盖后续累积，脚本额外累加第 3 轮开始所有正向 RSS 差值，除以实测轮数减二。这个读数包含分配器重新使用内存和系统调页的影响，不能单独判定泄漏量。观察到稳定上升时，优先用 Wang 的 [AOT 生命周期探针](https://github.com/neko233-com/wang-lang/blob/4770007507e64c3450a5eed0d7c6b2148f4653c8/tests/AotBufferLifetimeProbe.wang) 区分文件读取、属性查询、独占写入和局部字节分配。

## 不重复的原画

```sh
sh tools/HotReload/VerifyWindow.sh "$cli" "$reader" "$bin/art/openspine" 8192 128
```

[单工程顺序换图脚本](../tools/HotReload/VerifyWindow.sh) 默认边长 4096、16 次更新，也可以选择 8192 和 64、96 或 128 次更新。该脚本通过 Watch.sh 进入原生发布程序。每 16 次更新构成一组，轮流从月狐和星龙原画选取不同位置的区域，每次仅替换贴片中连续 15 行。多工程 `unique` 模式也用同一序列。

- N 次更新要求 N+1 个不同的页面摘要，每次改图都要重绘一张源图，至少 N−2 次复用备用 PNG 缓冲。
- 骨架和图集文件的标识、内容须保持不变。末次独立解码核对五个区域、透明像素的 RGB 和两圈挤出边。
- 两个进程的 PID 全程不变。任一进程在这 N+1 代的采样峰值比首次高出 128 MiB 以上即失败。另列预热后正向差值和相邻两段均值差。双工程长测另有 16 MiB 的均值差上限。

## Retained-frame development checkpoint

The following is a bounded local development measurement, not a
distribution-toolchain or unlimited-session sign-off. All three project
locks now select WangImage `f02c46cc901e5100945ace36faab9d0788e0c2ef`.
BlackEngine-Spine2D remains pinned at `c7a615770033ba399fb0d237142d44730ad70a6d`.
The original rapid test used the same local experimental Wang developer
binary for publisher, artwork probe and relay (SHA-256
`5e1561ea847c280b37bbe9cab49584a10ef04eaf840b2e621ba0e173d57a1c58`),
with explicit `CWANG=0`, heap sampling and a strict zero-growth threshold.
It is not an immutable publicly released compiler source cut.

| 128 distinct replacements at 8192² | Actual rapid run |
| --- | ---: |
| Elapsed | 46 s |
| Big page publishing mean / max | 79.72 / 100.62 ms |
| Big read and pose mean / max | 60.87 / 79.71 ms |
| Big / Pet JSON / Pet binary verified generations | 129 / 130 / 130 |
| Distinct page digests / inactive PNG buffer reuses | 129 / 126 |

The final independent pixel checks verified five RGBA regions and
two-pixel extrusion. All PIDs were held fixed. Between rounds 16 and
110, each process retained exactly its starting measured live bytes
and allocation count.

| Process | Live bytes at both samples | Allocation count delta | RSS first / peak / last MiB | Two-window mean delta MiB |
| --- | ---: | ---: | ---: | ---: |
| Publisher | 378661632 | 0 | 335.89 / 373.31 / 288.48 | +0.03 |
| Pet | 2429232 | 0 | 5.78 / 6.11 / 5.64 | +0.00 |
| Big | 753333136 | 0 | 685.97 / 728.25 / 468.36 | +0.01 |

A paced run on these exact final sources remains pending. A subsequent
local development build kept the publisher byte-identical but rebuilt
the relay with different bytes. The separate `Verify.sh` synthetic
two-project check passed on that new pair, with A JSON and binary
generation 2 and B binary generation 1. This is not a second large-page
soak result.

The documented stock Wang 1.1.0 compiler (SHA-256
`dc88d44c4058109838ec7199960cabbd9400c867af90cddc46ca29cb2a273070`)
independently passed the current HotExport ownership check and the
current HotAtlas and BatchTrack test files in both VM and native modes
(18/18 total). The focused compatibility result does not depend on the
experimental compiler optimizations.

### Current stock publisher/consumer rollback

At source `eb7af9ec925d8d90b27355206c28ecb98cb29138`, the same
stock macOS ARM64 Wang 1.1.0 checksum above, with explicit `CWANG=0`,
passed the selected `HotPublish.RecycledPageSlotsRejectExternalEditsAndShorterRetries`
and `HotPatch.FrameDigestsDetachBorrowedSourcesAndProtectCommitOrder`
cases once each in Source VM and native mode (4/4). The existing
`sh tools/HotReload/Build.sh ../BlackEngine-Spine2D --verify` also passed:
the isolated relay checked 83 modules, 2568 functions, 414 structs and
single-owner ownership, then built with plugins off and ran with an empty
executable search path. It used only the frozen BlackEngine-Spine2D commit
`c7a615770033ba399fb0d237142d44730ad70a6d` already present locally;
no dependency fetch was required.

Actual bounded checks include rollback after invalid marker/page updates,
detached frame digests and safe commit order, independent peer pixels,
sparse RGBA updates with over 500 reused rows, stale geometry refusal,
texture-only refresh, and the 8192×5 narrow packed strip and over-budget
refusal. In the small 64×32 case the consumer's decoded-byte counter was
8192 before `Close` and zero afterwards, while the prior snapshot still
reported 8192. The A-B-A fixture reduced atlas pages 2→1, packet runs
3→1 and switches 2→0, with decoded RGBA bytes 96→448. The JSON and
binary skeleton readers both reached the expected sampled pose at 30
ticks. The isolated build directory was removed. This is a logical cache
and correctness witness, not an RSS/heap measurement, large-page soak,
GPU, physical-window or unlimited-session sign-off.

## 当前锁定版本实测

本节保留上一版锁定源码的历史结果；当前开发检查见上节。

**两组零增长验收均失败。** 在 macOS ARM64 上用 [Wang 2f022681](AgentGuide.md#工具链和锁)、WangImage `bdbbe6a5` 和 BlackEngine-Spine2D `c7a61577`，显式 `CWANG=0`。设 `OPENSPINE_SOAK_HEAP=1` 和 `OPENSPINE_SOAK_HEAP_MAX_KIB=0`。每组固定三个 PID，四张大图和一块 252×252 贴片组成 8192² 图集。128 次更新产生 129 个不同页摘要，复用 126 次非活动缓冲。每组 Big 二进制达到 129 代，Pet 两个订阅分别达到 130 代。最终读回验证五个 RGBA 区域和两圈挤出边。所有步骤保留当前缓存，无进程轮换。

| 额外间隔 | 128 轮耗时 | 大页发布均值 / 最慢 | Big 读取与姿势采样均值 | Pet JSON / 二进制均值 |
| --- | ---: | ---: | ---: | ---: |
| 0 秒 | 45 秒 | 72.38 / 82.27 ms | 56.73 ms | 0.29 / 0.18 ms |
| 1 秒 | 172 秒 | 78.07 / 90.31 ms | 55.27 ms | 0.30 / 0.19 ms |

| 间隔、进程 | 第 16 至 110 轮堆净增 KiB/轮 | 存活分配数变化 | 首次 / 峰值 / 末次 RSS MiB | 后两个 42 轮窗口均值差 MiB |
| --- | ---: | ---: | ---: | ---: |
| 0 秒，发布器 | +22.90 | +40158 | 337.08 / 377.81 / 377.81 | +1.99 |
| 0 秒，Pet | +0.31 | +932 | 5.81 / 5.97 / 5.97 | +0.03 |
| 0 秒，Big | +4.00 | +5664 | 686.06 / 728.45 / 728.45 | +0.30 |
| 1 秒，发布器 | +22.95 | +40278 | 337.33 / 377.94 / 377.94 | +0.96 |
| 1 秒，Pet | +1.20 | +3620 | 5.84 / 6.36 / 6.36 | +0.04 |
| 1 秒，Big | +4.44 | +7004 | 686.09 / 729.92 / 729.92 | +0.13 |

快速组发布端堆从 380,592,848 字节增加到 382,796,800 字节。相对上一版的 80.29 KiB/轮，净增量降低 71.5%。两种节奏下，三路 RSS 的窗口差都低于 16 MiB，三路存活堆都在增长。发布器每次修改仍净增加约 427 项分配。需要继续按图集编码、提交回执和读端姿势更新拆开追踪。

### 单独测量后台空闲开销

[HotPollProbe](../tests/HotPollProbe.wang) 用五张小图首发，随后要求同一后台任务的 1,024 次磁盘检查都没有新输出。第 64 和 1,024 次空闲检查后分别打印 `sample` 并暂停 900 毫秒。编译后只在新建的私有空目录中运行。macOS 可在两次暂停时对该进程执行 `/usr/bin/heap`，读取全部分区的节点和字节总数。

```sh
export CWANG=0
(
  set -eu
  work=$(mktemp -d "$PWD/build/poll.XXXXXXXX")
  trap 'rm -r -- "$work"' EXIT
  "$OPENSPINE_WANG" build tests/HotPollProbe.wang -o "$work/bin"
  mkdir -m 700 "$work/run"
  cd "$work/run"
  PATH=/nonexistent "$work/bin/openspine" >poll.log &
  pid=$!
  for n in 1 2; do
    while [ "$(grep -c '^sample' poll.log)" -lt "$n" ]; do
      kill -0 "$pid"
      sleep 0.04
    done
    /usr/bin/heap "$pid" | grep -E '^All zones: [0-9]+ nodes [(]'
  done
  wait "$pid"
)
```

两次独立实测都从 15,089 项、1,102,800 字节变为 15,099 项、1,103,152 字节。期间 960 轮总计增加 352 字节。该探针没有换图，不能代表上表的发布路径。

## 上一版文件属性优化记录

macOS ARM64，显式 `CWANG=0`，使用 [Wang cb2f14a7](AgentGuide.md#工具链和锁)、WangImage `b4a34153` 和 BlackEngine-Spine2D `c7a61577`。运行时 `PATH=/nonexistent`。两组都将四张实绘原画与 252×252 贴片合成 8192 方页，按下列间隔更新 128 次。每组固定三个进程。1 秒间隔组期间并行执行了另一个隔离目录中的故障恢复测试。Big 核验 129 份不同的大页，126 次复用非活动 PNG 缓冲。Pet 的 JSON 和二进制各核验 130 代，在大图首发前已收到第一次换图。每代比较摘要，最后逐像素复核五个区域和两圈挤出边。以下计时不包含 GPU 上传和屏幕呈现。连续替换三张完整原画的测试另见[整图探针](HotArtProbe.md#完整原画轮换)。

| 间隔 | 128 轮耗时 | 大页发布均值 / 最慢 | Big 读取与姿势采样均值 | Pet JSON / 二进制均值 |
| --- | ---: | ---: | ---: | ---: |
| 0 秒 | 45 秒 | 90.97 / 106.48 ms | 55.85 ms | 0.30 / 0.19 ms |
| 1 秒 | 177 秒 | 98.07 / 108.87 ms | 57.04 ms | 0.30 / 0.19 ms |

| 间隔、进程 | 16 至 110 轮堆净增 KiB/轮 | 存活分配数变化 | 首次 / 峰值 / 末次 RSS MiB | 后两个 42 轮窗口均值差 MiB |
| --- | ---: | ---: | ---: | ---: |
| 0 秒，发布器 | +80.29 | +159964 | 339.27 / 439.95 / 439.95 | +4.45 |
| 0 秒，Pet | +4.19 | +9396 | 5.75 / 6.44 / 6.44 | +0.18 |
| 0 秒，Big | +11.62 | +12528 | 686.06 / 729.81 / 729.81 | +1.02 |
| 1 秒，发布器 | +105.71 | +236292 | 338.94 / 443.88 / 443.88 | −4.97 |
| 1 秒，Pet | +5.14 | +12276 | 5.73 / 6.91 / 6.91 | +0.43 |
| 1 秒，Big | +12.10 | +13966 | 686.05 / 730.92 / 730.92 | +1.63 |

快速组发布器堆从 383,776,208 增至 391,504,480 字节。与下方旧版同口径的约 247 KiB/轮相比，净增量减少约 67.5%。仍有 159,964 个净新增分配，平均每个约 48 字节。两组均低于 16 MiB 的 RSS 窗口差门限，均有持续的堆增长。发布器、引擎采样和原生临时对象还须继续分开追踪。只比较前后两次堆大小无法证明进程可以无限运行。

## 前一版双工程记录

macOS ARM64，显式 `CWANG=0`，[Wang 73eba6d0](AgentGuide.md#工具链和锁)，WangImage `59bf5977`，BlackEngine-Spine2D `c7a61577`。运行时使用 `PATH=/nonexistent`。单工程 8192 顺序换图通过 129 代，备用 PNG 缓冲复用 126 次。完整大原画轮换另见[整图探针](HotArtProbe.md#完整原画轮换)。

### 双工程，8192 方页，128 次不同贴片更新

每轮等待 1 秒的开发验证持续 175 秒。Big 首发完成前，Pet 的两份订阅已接收更新。三个进程始终保持原 PID。Big 的 bytes 核验 129 代不同页面，其中 126 次复用备用 PNG 缓冲。Pet 的 JSON 和 bytes 各核验 130 代。每轮都检查文件标识和摘要，末次全量核对五个区域与两圈挤出像素。Big 发布平均 99.16 毫秒，最慢 112.08 毫秒。读取与采样平均 56.88 毫秒，Pet 两个订阅分别为 0.34 和 0.22 毫秒。

| 进程 | 首次 RSS | 采样峰值及末次 RSS | 后两个 42 轮窗口均值差 | 第 16 至 110 轮堆分配净增 |
| --- | ---: | ---: | ---: | ---: |
| 发布器 | 339.97 MiB | 471.23 MiB | +13.10 MiB | +29.15 MiB |
| Pet 读取器 | 5.92 MiB | 12.77 MiB | +2.25 MiB | +4.72 MiB |
| Big 读取器 | 686.06 MiB | 742.23 MiB | +4.45 MiB | +9.69 MiB |

前两次开发构建中发布器均值差为 +16.94 和 +20.77 MiB，均超过原定门限。改用独立的文件属性标量提取后，三个进程通过同一 16 MiB 门限。另在第 16、110 轮用 macOS `heap` 只采样本次启动的进程，读取 `All zones` 总字节数。发布器的整页和大块 PNG 分配数量保持一致，堆总量从 388,398,192 增至 418,962,256 字节，仍约增加 318 KiB/轮。小对象持续增长尚未解决，不能据此推断无限运行内存恒定。以上为调整页面参数所有权之前的运行记录。

### 最终构建，连续快速修改

`Inputs` 通过页索引更新自己持有的数据，独立运行的 `wang check` 已通过。使用同一组工程和素材，将 `OPENSPINE_SOAK_PAUSE` 设为 0，收到三份确认后立即发下一版。128 轮共 45 秒，三个进程全程不变。Big 的 129 个页面摘要互不重复，复用备用缓冲 126 次。Pet 的两份订阅各核验 130 代。五个区域与挤出边逐像素通过。发布平均 99.46 毫秒，单次最慢 885.96 毫秒，仍有长尾。Big 读取与采样平均 56.18 毫秒，Pet 两种订阅分别为 0.34 和 0.21 毫秒。

| 进程 | 首次 RSS | 采样峰值及末次 RSS | 后两个 42 轮窗口均值差 | 第 16 至 110 轮堆分配净增 |
| --- | ---: | ---: | ---: | ---: |
| 发布器 | 339.80 MiB | 461.41 MiB | +10.15 MiB | +22.68 MiB |
| Pet 读取器 | 5.92 MiB | 11.11 MiB | +1.69 MiB | +3.34 MiB |
| Big 读取器 | 686.09 MiB | 737.97 MiB | +3.49 MiB | +6.91 MiB |

发布器堆总量从 387,499,520 增至 411,279,984 字节，约增加 247 KiB/轮。两次观察之间的整页画布和大于 1 MiB 的 PNG 分配数量相同。两种更新间隔下的小对象增长都需要继续追踪，读取与采样数据不包含 GPU 上传与屏幕显示。

## 上版实测

macOS ARM64，`CWANG=0`，Wang `47700075`，WangImage `635bf357`，BlackEngine-Spine2D `c7a61577`。使用四张仓库内插画和一块 252×252 贴片。三项运行时探针分别构建为原生程序，执行时 `PATH=/nonexistent`。没有更换任一测试中的发布器或读取器。

**双工程与两版交替**使用 `OPENSPINE_SOAK_PAUSE=0.2` 和 8192 方页。120 轮更新用时 59 秒。Big 的 bytes 验证 121 代，Pet 的 JSON 与 bytes 各验证 122 代。发布平均 41.77 毫秒，最慢 142.22 毫秒，包含已缓存的版本切换。Big 读取与采样平均 86.79 毫秒。Pet 两种订阅分别为 0.38 和 0.26 毫秒。首次大页发布完成前，Pet 的两种订阅已接收更新。

| 进程 | 首次 RSS | 最后与采样峰值 | 后两个 40 轮窗口均值差 | 预热后每轮正向差之和除以轮数 |
| --- | ---: | ---: | ---: | ---: |
| 发布器 | 365.03 MiB | 426.25 MiB | +8.00 MiB | 218.85 KiB |
| Pet 读取器 | 5.61 MiB | 10.92 MiB | +1.61 MiB | 43.80 KiB |
| Big 读取器 | 687.61 MiB | 750.03 MiB | +2.00 MiB | 78.78 KiB |

**新内容连续换图**按上面的顺序脚本更换 16 次，收到了 17 个不同的页面摘要，14 次使用已有的非活动 PNG 缓冲。8192 发布器 RSS 从 360.97 MiB 到 458.81 MiB，读取器从 687.67 MiB 到 739.56 MiB。第 4 至第 17 代的变化分别为 +25.23 MiB 和 +11.14 MiB。逐行暂存优化前，同样的测试分别增长 42.33 和 11.31 MiB。

两项验收都通过了预设限额，仍观察到随编辑次数累积的内存。单次验证不能证明长期运行的内存上界。后续应分别分析版本切换产生的小对象、不同长度的源图、脏行和读取端备用行的生命周期。下面较慢节奏的双工程样本每轮多出约 0.8 秒空闲轮询，不能把两次结果的差值全部归因于编码器。

## 双工程固定进程实测（逐行暂存优化前）

macOS ARM64，显式 `CWANG=0`，开发编译器 [Wang 47700075](AgentGuide.md#工具链和锁)，WangImage `dc189081`，BlackEngine-Spine2D `c7a61577`。必须重新编译本次使用的三个程序。原先按工作量退出并重启的记录不参与本次比较。以下大图使用仓库内四张插画按整数倍率裁排，另加一块 252×252 贴片。

使用 `OPENSPINE_SOAK_PAUSE=1` 连续执行 120 轮实绘大页换图，更新阶段耗时 153 秒。两个工程、三个订阅全程保持同一组进程。表内 RSS 使用 MiB，最后一列按两段相邻的 40 轮窗口求均值差。

| 进程 | 首次 | 采样峰值 | 最后 | 后一段均值变化 |
| --- | ---: | ---: | ---: | ---: |
| 发布器 | 365.48 | 442.00 | 442.00 | +12.38 |
| Pet 读取器 | 5.62 | 12.36 | 12.36 | +2.10 |
| Big 读取器 | 687.64 | 754.38 | 754.38 | +3.25 |

Big 核验 121 代，Pet 的 JSON 与 bytes 各核验 122 代。大图发布平均 41.34 毫秒，最慢 190.52 毫秒，读取与采样平均 90.38 毫秒。该组包含两版交替命中。三个窗口差值都低于 16 MiB，但发布器预热后仍有约 328 KiB/轮的正向变化。不能据此认定可以无限换图而无增长。PowerShell 与 sh 启动器另在 macOS 通过带空格路径、只调用一次和退出码 75 透传检查。没有在 Windows 主机执行长测。
