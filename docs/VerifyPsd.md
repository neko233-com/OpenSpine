# 从 PSD 改色到 BlackEngine 热重载

[验收脚本](../tools/HotReload/VerifyPsd.sh)用两个独立工程检查同一台机器上的连续改图、自动合图和引擎刷新。只在 OpenSpine 根目录运行。按[开发手册](AgentGuide.md)准备锁定的 Wang 编译器和依赖，按[引擎接入](EngineReload.md)准备相邻的 BlackEngine-Spine2D 源码。已有同一提交的工具时，直接复用最后一行对应的可执行文件。

```sh
export CWANG=0
wang build src/EditorMain.wang -o build/editor
sh tools/HotReload/Build.sh ../BlackEngine-Spine2D build/reader
wang build tests/PsdRelayFixture.wang -o build/psd-fixture
sh tools/HotReload/VerifyPsd.sh build/editor/openspine build/reader/relay build/psd-fixture/openspine
```

脚本在 `build` 下创建一次性目录。所有原生程序运行时使用 `PATH=/nonexistent`。[Wang 夹具](../tests/PsdRelayFixture.wang)生成 12×8 的合成 PSD，写入两张各 6×8 的图层。Arm 的 ID 为 101，Gem 的 ID 为 202。颜色的 XY 渐变和半透明边缘用于发现通道错误、翻转和跨区渗色。夹具还准备好仅改 Gem 的等长版本，以及末尾缺一个字节的损坏版本。退出时脚本停止本次启动的进程，删除测试目录。失败日志会显示出错阶段。

## 两种建链方式

Hero 通过 `import-psd-linked Hero.psd Hero 16` 直接建链。Pet 先执行 `import-psd-layers Pet.psd Pet 16`，完成绑定后执行 `link-psd Pet/Project.spx Pet.psd`。16 是每层网格顶点预算。两个工程都添加 Wrist 骨骼、75% 和 25% 的双骨权重、Wave 的三个关键帧、网格变形和带独立颜色的 Holiday 皮肤。两套皮肤共用原画，避免重复打包。

脚本检查 `Project.spx.psd.json` 中保存的相对来源，随后调用 `psd-status` 和 `sync-psd`。未改图时 SPX、两张散图和关联清单的内容与文件身份应保持不变。两个工程的导出设置分别为 `packed both ../Game/Hero` 和 `packed binary ../Game/Pet`。路径相对各自的 SPX 解析。一个 `watch-exports 100` 进程同时监视两个工程，一个 relay 进程同时播放 Hero JSON、Hero bytes、Pet bytes 三份 Wave。

## 判定结果

| 操作 | Hero JSON / bytes 代数 | Pet bytes 代数 | 验收要求 |
| --- | --- | --- | --- |
| 首次发布 | 1 / 1 | 1 | 每工程两区域合成一页，Pet 只输出二进制骨架 |
| 保持长度和修改时间换入 Hero B | 2 / 2 | 1 | 只替换 Hero 的 202 图层，对应图集页更新，两路均为 `texturesOnly` |
| 换入截断的 Hero PSD | 2 / 2 | 1 | 监视器对 Hero 报错，保留关联清单、散图和最后一组有效导出 |
| 更新 Pet B | 2 / 2 | 2 | Hero 仍损坏时 Pet 正常自动发布 |
| 恢复 Hero C | 3 / 3 | 2 | 原进程自行恢复，Pet 无写入 |

每次发布都比对 SPX、骨架、图集及页面的 SHA-256 和引擎回执。改图前后比对文件身份可发现内容相同却被重写的文件。Wang 重新读取 SPX，检查两套皮肤、网格、权重、变形和动作。再用 WangImage 解码散图和合图，对照合成输入逐像素检查 RGBA 及两圈边缘扩展。引擎首顶点 UV 乘页面尺寸应与 Arm 区域左上角一致。

该微型样例每页含 240 个像素，解码为 960 字节 RGBA。两路 Hero 订阅共用一次页面解码结果。每份动画有 36 个三角形、两个可见表面，按页和混合模式连续分成一个绘制段，纹理切换为零。指标只覆盖本次样例的布局、解码和引擎几何。手机帧率、显存峰值及实际 GPU 提交次数仍需设备测量。验证独立的骨骼和动画编辑可用[多工程验收](VerifyAssets.md)。
