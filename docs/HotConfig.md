# 多工程自动导出配置

在同一台电脑上同时编辑角色、宠物和 UI 动画时，每份 SPX 各自管理输出路径。例如 `Hero.spx` 使用相邻的 `Hero.spx.export.json`。不存在配置时，普通保存不启用自动导出。可从[角色配置](../examples/HotReload/Hero.spx.export.json)和[宠物配置](../examples/HotReload/Pet.spx.export.json)开始。

## 试用两个工程

按[工具链手册](AgentGuide.md)设置锁定 Wang。在仓库根目录运行，两个源文件来自合成样例。示例只演示骨骼数据的发布，游戏内还需匹配的贴图和图集。

```sh
set -eu
export CWANG=0
mkdir -p build
work=$(mktemp -d build/hot.XXXXXX)
wang build src/EditorMain.wang -o "$work/editor"
cli="$work/editor/openspine"
mkdir -p "$work/Source" "$work/Game/Assets" "$work/Preview"
cp examples/ClockworkBird.spx "$work/Source/Hero.spx"
cp examples/ClockworkBirdMesh.spx "$work/Source/Pet.spx"
cp examples/HotReload/Hero.spx.export.json examples/HotReload/Pet.spx.export.json "$work/Source/"
hero="$work/Source/Hero.spx"
pet="$work/Source/Pet.spx"
"$cli" export-settings "$hero"
"$cli" export-now "$hero"
"$cli" export-now "$pet"
"$cli" watch-exports 200 "$hero" "$pet"
```

在第二个终端或编辑器中修改工程并保存。观察器每 200 毫秒查看变更提示。使用 Ctrl+C 结束观察。可以在同一个观察进程中列出 1–32 份工程，间隔 50–60000 毫秒。每个目标应由一个工程独占。游戏引擎应只加载其支持的文件，按[发布规则](HotPublish.md)确认整批数据已就绪。引擎是否自动重载由项目的资产导入器决定。

| 工程 | 游戏目录 `Game/Assets` | 调试目录 `Preview` |
| --- | --- | --- |
| Hero.spx | Hero.bytes | Hero.json |
| Pet.spx | Pet.json、Pet.bytes | 暂停 |

## 修改开关

在上面的 shell 退出观察后，可直接替换全部目标，或只暂停和恢复整个工程。

```sh
"$cli" configure-export "$hero" binary ../Game/Assets/Hero json ../Preview/Hero
"$cli" configure-export "$hero" off
"$cli" configure-export "$hero" on
"$cli" configure-export "$pet" both ../Game/Assets/Pet off ../Preview/Pet
```

MCP 工具 `openspine_configure_export` 的参数为 `path` 和 `options`。后者是字符串数组，示例为 `["binary","../Game/Assets/Hero","json","../Preview/Hero"]`。用 `openspine_export_settings` 查询配置、`openspine_export_now` 立即导出，均传入 SPX 的 `path`。接收新工程前先检查其配置与解析后的全部目标，再启用观察或保存。

## 文件格式与路径

```json
{
  "schema": "openspine-auto-export/v1",
  "enabled": true,
  "targets": [
    {"stem": "../Game/Assets/Hero", "json": false, "binary": true},
    {"stem": "../Preview/Hero", "json": true, "binary": false}
  ]
}
```

- `enabled` 为总开关。每个目标可分别开启 JSON、二进制或两者。两项均关闭时保留目标但停止更新。关掉导出不会删除原来的文件。
- `stem` 为不含输出扩展名的文件路径，追加 `.json` 或 `.bytes`。两个格式使用同一名称时请写成一个 `both` 目标。设置中的相对路径以 SPX 目录为基准。查询结果的 `resolved` 相对于 Wang 工作根。
- 推荐从源工程和游戏目录的共同父目录运行。允许用 `../` 在工作根内定位其他目录。根内绝对路径重新保存后转为相对路径。先建好目标目录。拒绝越根、网络地址、符号链接目录、保留设备名、带输出扩展名的 stem 和大小写折叠后冲突的目标。不要把不同工程设置成同一个输出名称。
- 配置是最多 16 KiB 的 UTF-8 严格 JSON。需要 1–8 个目标，每个 stem 最多 1024 字节。缺字段、重复字段、未知字段、非布尔开关或不可读的配置都会停止导出并返回错误。配置命令不会替换无效文件。有效设置采用单文件原子更新，多人修改同一份设置时请协调写入顺序。
- SPX 仍是可编辑源，`.opfx`、SVG、贴图等配套资源独立维护。自动导出使用 [Spine 4.3 交换子集](SpineProject.md)。配置、协作历史和原生扩展不会写入便携二进制。
