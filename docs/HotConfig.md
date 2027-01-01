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

## 检测变化

观察器只跟踪当前 SPX、相邻配置、协作状态和项目引用的源图。普通修改根据文件大小和修改时间触发。为识别同大小、同时间戳的替换，观察器还会每秒复查 SPX 和配置，并轮流核对各页内容摘要。每个工程每轮最多额外核对一页，核对间隔取 125 毫秒和 1000 毫秒除以页数两者中的较大值。实际延迟受轮询间隔、页数和解码耗时影响。没有修改时不会反复生成输出。

原画变化时观察器复用已验证的 PNG 尺寸。每个工程只缓存当前一版、合计不超过 512 KiB 的骨架输出，超出时仍可正常导出。SPX、图集别名或格式组合改变会让缓存失效。监视器回执 `skeletonReused=true` 表示复用了序列化结果。实际文件写入数量请查看[发布回执](HotPublish.md)。示例中的多个目标共用这一份内存结果。

## 修改开关

在上面的 shell 退出观察后，可直接替换全部目标，或只暂停和恢复整个工程。`assets` 作为目标列表的前缀会启用图集和 PNG，`skeleton` 只发布骨架。省略前缀时保留已有设置，命令行首次创建默认只发布骨架。已有配置可用 `assets-on` 或 `assets-off` 单独切换，不修改总开关和目标列表。

```sh
"$cli" configure-export "$hero" binary ../Game/Assets/Hero json ../Preview/Hero
"$cli" configure-export "$hero" assets-off
"$cli" configure-export "$hero" assets-on
"$cli" configure-export "$hero" off
"$cli" configure-export "$hero" on
"$cli" configure-export "$pet" skeleton both ../Game/Assets/Pet off ../Preview/Pet
"$cli" export-now "$hero"
```

MCP 工具 `openspine_configure_export` 的参数为 `path` 和 `options`。后者是字符串数组，示例为 `["assets","binary","../Game/Assets/Hero","json","../Preview/Hero"]` 或 `["assets-off"]`。用 `openspine_export_settings` 查询配置、`openspine_export_now` 立即导出，均传入 SPX 的 `path`。接收新工程前先检查其配置与解析后的全部目标，再启用观察或保存。

## 文件格式与路径

```json
{
  "schema": "openspine-auto-export/v1",
  "enabled": true,
  "assets": true,
  "targets": [
    {"stem": "../Game/Assets/Hero", "json": false, "binary": true},
    {"stem": "../Preview/Hero", "json": true, "binary": false}
  ]
}
```

- `enabled` 为总开关。每个目标可分别开启 JSON、二进制或两者。两项均关闭时保留目标但停止更新。关掉导出不会删除原来的文件。
- `assets` 是整个工程的可选布尔开关。启用后各个生效的目标同时发布[图集和 PNG 页](HotAtlas.md)，同一目标上的两种格式共用一份图集。省略时按 `false` 处理，旧工程照常使用外部图集。关闭时写入器省略此字段，方便旧版客户端继续读取。首次打开[桌面 Export 面板](EditorExport.md)且尚无配置时，预选 **Atlas + PNGs**，总开关保持关闭。
- `stem` 为不含输出扩展名的文件路径，追加 `.json` 或 `.bytes`。两个格式使用同一名称时请写成一个 `both` 目标。设置中的相对路径以 SPX 目录为基准。查询结果的 `resolved` 相对于 Wang 工作根。
- 推荐从源工程和游戏目录的共同父目录运行。允许用 `../` 在工作根内定位其他目录。根内绝对路径重新保存后转为相对路径。先建好目标目录。拒绝越根、网络地址、符号链接目录、保留设备名、带输出扩展名的 stem 和大小写折叠后冲突的目标。不要把不同工程设置成同一个输出名称。
- 配置是最多 16 KiB 的 UTF-8 严格 JSON。需要 1–8 个目标，每个 stem 最多 1024 字节。缺字段、重复字段、未知字段、非布尔开关或不可读的配置都会停止导出并返回错误。配置命令不会替换无效文件。有效设置采用单文件原子更新，多人修改同一份设置时请协调写入顺序。
- 原画路径按 SPX 附件记录定位。引擎端的 `.atlas` 通过同目录页名引用 PNG，可整体移动。不要将输出页设为输入原画，也不要把一个目标的 `.atlas`、`.page-0.png` 等文件路径用作另一个目标的目录。
- SPX 仍是可编辑源，`.opfx`、SVG、原画等配套资源独立维护。自动导出使用 [Spine 4.3 交换子集](SpineProject.md)。配置、协作历史和原生扩展不会写入便携二进制。
