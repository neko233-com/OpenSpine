# 多工程自动导出配置

在同一台电脑上同时编辑角色、宠物和 UI 动画时，每份 SPX 各自管理输出路径。例如 `Hero.spx` 使用相邻的 `Hero.spx.export.json`。不存在配置时，普通保存不启用自动导出。可从[角色配置](../examples/HotReload/Hero.spx.export.json)和[宠物配置](../examples/HotReload/Pet.spx.export.json)开始。

## 试用两个工程

按[工具链手册](AgentGuide.md)设置锁定 Wang。在仓库根目录运行。两份角色共用同一套合成动作，在各自的相对路径上读取原画。示例使用颜色校准图演示贴图更新。

```sh
set -eu
export CWANG=0
mkdir -p build
work=$(mktemp -d build/hot.XXXXXX)
wang build src/EditorMain.wang -o "$work/editor"
cli="$work/editor/openspine"
mkdir -p "$work/Source/Art" "$work/Game/Assets" "$work/Preview"
hero="$work/Source/Hero.spx"
pet="$work/Source/Pet.spx"
cp examples/ClockworkBirdMesh.spx "$hero"
"$cli" set-mesh-sample "$hero" "$pet" mesh-01 Pet Art/Pet.png Body Wing
cp examples/ColorSpace/Color.png "$work/Source/Art/Triangle.png"
cp examples/ColorSpace/Color.png "$work/Source/Art/Pet.png"
"$cli" configure-export "$hero" assets binary ../Game/Assets/Hero json ../Preview/Hero
"$cli" configure-export "$pet" assets both ../Game/Assets/Pet off ../Preview/Pet
"$cli" export-settings "$hero"
echo "$work"
"$cli" watch-exports 200 "$hero" "$pet"
```

在第二个终端或编辑器中修改工程并保存。观察器每 200 毫秒查看变更提示。使用 Ctrl+C 结束观察。可以在同一个观察进程中列出 1–32 份工程，间隔 50–60000 毫秒。每个目标应由一个工程独占。游戏引擎应只加载其支持的文件，按[发布规则](HotPublish.md)确认整批数据已就绪。引擎是否自动重载由项目的资产导入器决定。

| 工程 | 游戏目录 `Game/Assets` | 调试目录 `Preview` |
| --- | --- | --- |
| Hero.spx | Hero.bytes、Hero.atlas、Hero.page-0.png | Hero.json、Hero.atlas、Hero.page-0.png |
| Pet.spx | Pet.json、Pet.bytes、Pet.atlas、Pet.page-0.png | 暂停 |

用第二个终端将 `examples/ColorSpace/OverBlack.png` 复制到刚打印的工作目录下的 `Source/Art/Triangle.png`。两份 Hero 贴图页会随之更新。两张校准图尺寸相同，骨架和图集内容保持不变，Pet 继续使用自己的原图。用[多视口预览](EngineReload.md)观察各自订阅。结束测试后只清理本次创建的临时目录。

## 后台调度

`watch-exports` 为每个工程创建独立的 Wang 任务。同一工程只允许一次检查在途，期间的多次改动由下一次检查读取最新状态。按工程轮转，每次最多三个工程并行检查或发布，避免大图处理长时间占用其他工程的轮询机会。三个名额都被占用时，后续任务要等一个名额释放。

空闲工程的合图缓存估算合计超过 384 MiB 后，优先淘汰最久未发布的工程缓存。这个限制不包含工作中的工程、临时画布、文件校验或引擎实例，不能据此推断整个进程的峰值。关闭观察器后不留下缓存文件。

使用 `OPENSPINE_PACK_TRACE=1` 输出 `pack-start` 和 `timeUs`。按 `project` 分组读取结果，不依赖多个工程输出的先后次序。参见[实测与脚本](VerifyAsync.md)。`export-now` 和 MCP 的单次导出仍等到校验与提交完成才返回。

## 检测变化

观察器按工程跟踪 SPX、相邻配置、协作状态和工程引用的源图。普通修改根据文件大小和修改时间触发。为识别同大小、同时间戳的替换，观察器还会每秒复查 SPX 和配置，并轮流核对源图内容摘要。每次轮查从下一张开始，最多核对源图数量的八分之一（向上取整）。先核对一张，再在本轮 512 KiB 内继续。间隔取 125 毫秒与 1000 毫秒除以源图数量中的较大值。对超过 512 KiB 且大小和修改时间都不变的 PNG，将文件大小除以 256 KiB 后向上取整，以该数值作为下一次摘要轮查的最短间隔秒数。例如，4 MiB 文件的摘要复查间隔至少为 16 秒。若外部工具刻意保留文件长度与时间戳，更新需等该文件下次轮查。大小或时间发生变化、关联 PSD 显式标记的改图都在下一轮直接检查。已[关联的 PSD](PsdSync.md) 另按秒核对内容，即使关闭引擎导出也会更新受管散图，并在安全时同步 SPX 图层结构。单次 `export-now` 在启用目标后也会先同步，再读取最新的 SPX。遇到图层同步冲突或损坏的原画时，观察器保留上次有效输出。原画、来源记录和编辑状态未变时，失败的拆层每秒最多重试一次。实际延迟受轮询间隔、页数和解码耗时影响。没有修改时不会反复生成输出。

原画变化时，逐图导出模式可复用已验证的 PNG 尺寸。每个工程只缓存当前一版、合计不超过 512 KiB 的骨架输出，超出时仍可正常导出。SPX、图集别名或格式组合改变会让缓存失效。监视器回执 `skeletonReused=true` 表示复用了序列化结果。实际文件写入数量请查看[发布回执](HotPublish.md)。示例中的多个目标共用这一份内存结果。

## 修改开关

在上面的 shell 退出观察后，可替换全部目标，或只暂停和恢复整个工程。设置新目标列表时会开启总开关。可在首个目标之前指定资源模式，省略时保留已有设置。命令行首次创建配置且未指定模式时，只发布骨架。

| 模式 | 所有已启用目标的输出 |
| --- | --- |
| `skeleton` | 只发布选择的骨架格式 |
| `assets` | 同时发布图集，一个源 PNG 对应一页 |
| `packed` 或 `packed-2048` | 将工程引用的多张散图合并为图集页，每边最多 2048 像素 |
| `packed-1024` 或 `packed-512` | 合并散图，每边最多 1024 或 512 像素 |
| `packed-4096` 或 `packed-8192` | 合并散图，每边最多 4096 或 8192 像素，须同时满足像素预算 |

已有配置可用单个开关调整资源模式，保留总开关和目标列表。`pack-on` 开启图集并沿用已配置的合并尺寸，未合并时选用 2048。`pack-off` 停止合并，保留图集开关。`assets-off` 关闭图集并清除合并尺寸，随后 `assets-on` 恢复逐图输出。

```sh
"$cli" configure-export "$hero" binary ../Game/Assets/Hero json ../Preview/Hero
"$cli" configure-export "$hero" packed-1024 binary ../Game/Assets/Hero json ../Preview/Hero
"$cli" export-now "$hero"
"$cli" configure-export "$hero" pack-off
"$cli" configure-export "$hero" pack-on
"$cli" configure-export "$hero" assets-off
"$cli" configure-export "$hero" assets-on
"$cli" configure-export "$hero" off
"$cli" configure-export "$hero" on
"$cli" configure-export "$pet" skeleton both ../Game/Assets/Pet off ../Preview/Pet
"$cli" export-now "$hero"
```

在[桌面 Export 面板](EditorExport.md)点 **Pack**，依次切换 Off → 2048 → 1024 → 512 → 8192 → 4096 → Off。选中尺寸会同时开启 **Atlas + PNGs**，关掉 **Atlas + PNGs** 会将 Pack 复位为 Off。点 **Apply settings** 后，保存、原画更新和已授权的未保存修改预览使用同一合并尺寸。点 **Cancel** 不会改变上次确认的预览设置。

选尺寸时用 `export-now` 回执中的 `sourcePngs`、`pages`、`rgbaBytes` 和 `pngBytes` 对比源图数量、输出页数、解码后 RGBA8 字节数和 PNG 文件字节数。这些统计按同一工程的一套图集页计算，不重复计入多个目标。先选能容纳最大图块及其边缘留白的尺寸，再用目标设备验证页切换和显存占用。详见[移动图集](AtlasPack.md)。

MCP 工具 `openspine_configure_export` 的参数为 `path` 和 `options`。后者是字符串数组，示例为 `["packed-1024","binary","../Game/Assets/Hero","json","../Preview/Hero"]` 或 `["pack-off"]`。用 `openspine_export_settings` 查询配置、`openspine_export_now` 立即导出，均传入 SPX 的 `path`。接收新工程前先检查其配置与解析后的全部目标，再启用观察或保存。

## 文件格式与路径

```json
{
  "schema": "openspine-auto-export/v1",
  "enabled": true,
  "assets": true,
  "pack": 1024,
  "targets": [
    {"stem": "../Game/Assets/Hero", "json": false, "binary": true},
    {"stem": "../Preview/Hero", "json": true, "binary": false}
  ]
}
```

- `enabled` 为总开关。每个目标可分别开启 JSON、二进制或两者。两项均关闭时保留目标但停止更新。关掉导出不会删除原来的文件。
- `assets` 是整个工程的可选布尔开关。启用后各个生效的目标同时发布[图集和 PNG 页](HotAtlas.md)，同一目标上的两种格式共用一份图集。省略时按 `false` 处理，旧工程照常使用外部图集。关闭时写入器省略此字段，方便旧版客户端继续读取。首次打开[桌面 Export 面板](EditorExport.md)且尚无配置时，预选 **Atlas + PNGs**，总开关保持关闭。
- `pack` 是工程级整数，表示合并图集每页的最大边长。值为 512、1024、2048、4096 或 8192 时必须同时设置 `"assets": true`。省略或写 0 表示不合并，写入器会省略零值。所有目标共享这项设置。需要与只识别旧版字段的客户端共用配置时，先用 `pack-off` 关闭合并。
- `stem` 为不含输出扩展名的文件路径，追加 `.json` 或 `.bytes`。两个格式使用同一名称时请写成一个 `both` 目标。设置中的相对路径以 SPX 目录为基准。查询结果的 `resolved` 相对于 Wang 工作根。
- 推荐从源工程和游戏目录的共同父目录运行。允许用 `../` 在工作根内定位其他目录。根内绝对路径重新保存后转为相对路径。先建好目标目录。拒绝越根、网络地址、符号链接目录、保留设备名、带输出扩展名的 stem 和大小写折叠后冲突的目标。为保护 PSD 联动配置，`.spx.psd` 结尾的 stem 也会被拒绝。不要把不同工程设置成同一个输出名称。
- 配置是最多 16 KiB 的 UTF-8 严格 JSON。需要 1–8 个目标，每个 stem 最多 1024 字节。缺字段、重复字段、未知字段、非布尔开关或不可读的配置都会停止导出并返回错误。配置命令不会替换无效文件。有效设置采用单文件原子更新，多人修改同一份设置时请协调写入顺序。
- 原画路径按 SPX 附件记录定位。引擎端的 `.atlas` 通过同目录页名引用 PNG，可整体移动。不要将输出页设为输入原画，也不要把一个目标的 `.atlas`、`.page-0.png` 等文件路径用作另一个目标的目录。
- SPX 仍是可编辑源，`.opfx`、SVG、原画等配套资源独立维护。自动导出使用 [Spine 4.3 交换子集](SpineProject.md)。配置、协作历史和原生扩展不会写入便携二进制。

## 持续换图

在共同工作目录中启动一个监视器，可同时指定多个 SPX。先用 `export-settings` 确认它们各自指向独立的目标。下面两种入口任选一种。

```sh
CWANG=0 OPENSPINE_WATCH_MIB=384 sh tools/HotReload/Watch.sh build/editor/openspine 100 Source/Hero.spx Source/Pet.spx
```

```powershell
$env:CWANG = '0'
$env:OPENSPINE_WATCH_MIB = '384'
pwsh -NoProfile -File tools/HotReload/Watch.ps1 build/editor/openspine.exe 100 Source/Hero.spx Source/Pet.spx
```

脚本只负责调度。Wang 命令 `watch-exports-window WORK_MIB INTERVAL_MS INPUT.spx [MORE.spx ...]` 允许 1 至 2048 MiB，脚本默认 384。每个工程首次轮询单独预热，之后按检查次数、源图数、发布的页尺寸、压缩数据和失败重试估算工作量。达到预算后停止派发，等待已经开始的任务结束，再以 75 退出。脚本只为该退出码重启监视器。其他退出码原样返回。预算独立于合图缓存上限，无法限制单次冷发布或进程的实际 RSS。

换进程后会冷启动。此时引擎保留最后一份有效资源，重新检查源文件后继续发布。换代期间多次保存可能合并为最终状态。直接运行 `watch-exports`、桌面窗口和引擎不会自动重启。需要固定进程测量时使用[连续换图验收](VerifySoak.md)。

磁盘工程不超过 64 KiB 且未关联 PSD 或协作会话时，空闲轮询直接对照已核验的 SPX 和配置字节。检测到任何变化、上次出错或到了周期审计时间，恢复完整检查。已缓存且不超过 256 KiB 的源图每次轮询可直接比较字节，每次合计最多 512 KiB。缓存未命中、图片更大或本轮额度不足时继续执行前述轮查。同大小、同修改时间的替换仍会被识别。
