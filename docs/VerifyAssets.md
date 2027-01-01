# 验证图集、贴图和多个工程的增量发布

从 OpenSpine 根目录执行。按[工具链说明](AgentGuide.md)选取锁定编译器和依赖，在相邻目录准备 [BlackEngine-Spine2D](EngineReload.md) 仓库。已构建同一版工具时可复用已有路径。

```sh
export CWANG=0
wang build src/EditorMain.wang -o build/editor
sh tools/HotReload/Build.sh ../BlackEngine-Spine2D build/reader
sh tools/HotReload/VerifyAssets.sh build/editor/openspine build/reader/relay
```

有图形会话时可在最后一步传入第三个参数，同时检查带贴图的原生多视口窗口。构建前请使用尚不存在的目标目录。

```sh
export CWANG=0
sh tools/HotReload/Build.sh ../BlackEngine-Spine2D build/viewer --window
sh tools/HotReload/VerifyAssets.sh build/editor/openspine build/reader/relay build/viewer/relay-window
```

[验收脚本](../tools/HotReload/VerifyAssets.sh)在 `build` 内创建临时工作根，游戏和预览目录初始为空。Wang 程序在 `PATH=/nonexistent` 下运行。脚本仅调度本次启动的进程、复制样例、比对原始字节与摘要、核对文件身份和回执。退出时关闭子进程并删除本次临时目录。失败时会列出阶段和近期日志。

## 通过标准

测试以 [ClockworkBirdMesh.spx](../examples/ClockworkBirdMesh.spx) 为基础，用 [Color](../examples/ColorSpace/Color.png)、[OverBlack](../examples/ColorSpace/OverBlack.png) 和 [Data](../examples/ColorSpace/Data.png) 作为不同像素的等长替换输入。Pet 有独立的贴图引用。Hero 同时向游戏目录发布 JSON 和二进制，向预览目录发布 JSON。Pet 只向游戏目录发布二进制。监视间隔 100 毫秒。

| 操作 | Hero JSON 和二进制代数 | Pet 二进制代数 | 验证重点 |
| --- | --- | --- | --- |
| 首次自动发布 | 1 | 1 | 三路都载入自动生成的图集和贴图，游戏与预览的同名输出相同 |
| 保持文件长度和修改时间替换 Hero 原图 | 2 | 1 | 仅换贴图，骨架和图集的摘要及文件身份保持不变 |
| 根骨骼向右平移 80 | 3 | 1 | 首个表面的第二个顶点 x 从 50–60 进入 130–140，贴图不变 |
| 修改 Flap 的 Wing 关键帧 | 4 | 1 | 两种骨架载荷都更新，贴图不变 |
| 损坏 Hero 原图，再替换 Pet 原图 | 4 | 2 | 监视器报告错误，Hero 最后一次完整发布保留，Pet 继续更新 |
| 恢复 Hero 原图 | 5 | 2 | 原监视器和引擎进程继续工作 |
| 为 Hero 新增使用独立贴图的网格 | 6 | 2 | 自动扩展为两页，两个三角形均载入 |
| 单独替换第二页对应的原图 | 7 | 2 | 游戏和预览只换第二页及提交标志，第一页、图集、骨架和 Pet 保持原样 |

每次更新均比对游戏进程报告的源文件、骨架、图集和按顺序排列的各页摘要。只换像素时还要求引擎报告 `texturesOnly=true`。图形模式逐代检查贴图载入数量，最终检查窗口内容变化、贴图绘制计数和窗口退出状态。该测试只覆盖小型合成网格与受控进程，不测量物理屏幕刷新率或真实游戏场景性能。

## 两个窗口同时修改，共用一张原画

使用 [并行探针](../tests/ParallelProjectsProbe.wang) 和 [VerifyEditors.sh](../tools/HotReload/VerifyEditors.sh)。在支持原生窗口的主机上构建 `CWANG=0 wang build tests/ParallelProjectsProbe.wang -o build/parallel`。从已验证的编辑器资源复制锁定字体到 `build/parallel/fonts/NotoSansSC-Regular.ttf`，其 SHA-256 为 `d45f67f0a7c0ca3f256950777ce6a61cc7ce5f9696d02900cbbaac25f8aa7d16`。

```sh
CWANG=0 sh tools/HotReload/VerifyEditors.sh build/editor/openspine build/parallel/openspine build/reader/relay
```

脚本启动两个独立的 macOS 窗口。每个窗口在独立 SPX 上改动翼骨关键帧，两份工程都引用同一张 PNG。两个窗口的草稿都发布后，脚本保持文件长度与时间戳、更换原画。引擎第三次载入时只更新贴图，编辑器分别核对旧磁盘 SPX、当前草稿摘要、场景纹理加载次数和窗口回读。第二次编辑后保存时，三个订阅均收到第 4 版。动作由探针驱动，未注入系统键鼠操作。

## 本机验收记录

macOS ARM64，Wang 1.1.0，`CWANG=0`，BlackEngine-Spine2D `c7a6157`。监视器、命令行消费者和原生窗口同时运行，三路订阅最终分别为第 7、7、2 代。窗口提交 360 帧，345 帧内容有变化，累计绘制 1632 个带贴图的三角形，首末帧分块回读匹配。内容变化次数和三角形总量随调度变化。
