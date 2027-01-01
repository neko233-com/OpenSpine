# 在多个窗口中保存并自动导出

每份 SPX 使用独立窗口和独立设置。桌面窗口使用单独的 Wang 后台任务处理来源检查、PSD 同步、合图和发布。保存 SPX 后即可继续编辑。请等引擎提交文件更新或查看状态栏提示再使用导出结果。任务忙时只保留最近的保存请求，预览草稿遵守 350 毫秒的停顿时间。切换预览授权或设置后，旧草稿会在提交前重新核对。关闭窗口会等待在途任务安全结束。参见[编辑器逻辑探针](HotArtProbe.md)和[多工程联调](VerifyAsync.md)。

按[桌面说明](StockDesktop.md)准备编辑器和字体，从美术目录与游戏目录共同的父目录启动。假设已有两个工程，在支持后台进程的终端中运行

```sh
openspine Art/Hero.spx &
openspine Art/Monster.spx &
```

窗口标题显示工程文件名。给每个工程分配不同的输出名，例如 `../Game/Assets/Hero` 和 `../Game/Assets/Monster`。这些路径都从 `Art/` 起算。先创建好 `Game/Assets/`。接手他人项目时，先检查 SPX 旁的 `.spx.export.json` 是否指向预期位置。

也可用启动器一次打开 1–32 份已存在的工程。先完成[源码构建](AgentGuide.md)，将下面的 `openspine` 换成新构建的编辑器路径。启动器等待本批窗口退出。

```sh
sh tools/OpenProjects.sh openspine Art/Hero.spx Art/Monster.spx
```

```powershell
.\tools\OpenProjects.ps1 openspine.exe Art\Hero.spx Art\Monster.spx
```

每个进程使用自己的历史、播放位置、选择和导出设置。同一文件的多人修改请使用[本机协作](SharedSession.md)。

## 配置一个工程

1. 新工程先点 **Save**，暂停播放，结束当前编辑。点工具栏 **Play** 右侧的 **Export**。
2. 打开 **Export on save**。新配置默认关闭总开关，首个目标预选 JSON，默认输出名为工程名加 `.spine-data`。
3. 输入相对路径和文件名，省略输出扩展名。按需要分别开启 **JSON** 和 **Binary (.bytes)**。可以同时开启。两项都关闭会暂停该目标。
4. 用 **Add target** 添加路径，用 **Previous** 和 **Next** 切换目标。最多八个目标。例如给游戏目录只写二进制，给 `../Preview/Hero` 只写 JSON。
5. 打开 **Atlas + PNGs**，所有启用的目标都会接收图集和 PNG 页。新配置默认预选，旧工程可手动开启。使用已有手工图集时保持关闭。
6. 点 **Apply settings** 写入配置。总开关和图集开关都开启时，桌面开始监视已保存的 SPX 和它引用的 PNG，也会尝试首次发布。仅发布骨架时点 **Save** 触发。

**Cancel** 或 Esc 放弃草稿。若另一窗口已修改配置，应用时会提示冲突。点 **Reload settings** 放弃草稿并读取磁盘版本。编辑框最多接收 512 个 UTF-8 字节。更长路径和命令行批量配置见[多工程自动导出配置](HotConfig.md)。

关闭总开关、暂停目标或用 **Remove** 移除目标都会保留现有输出。看到 `Saved .spx. Export failed` 时，源工程已保存。检查目标目录、文件归属和错误提示，修复后再次保存。

## 预览尚未保存的修改

打开 **Export on save** 和 **Preview edits**，至少选中一个目标格式，再点 **Apply settings**。预览授权仅在当前窗口有效，不写入共享配置。已有未保存改动也会进入预览。完成编辑、撤销或重做并停下 350 毫秒后，窗口将最新姿态所属的整份骨架发布到选中的目标。拖动未结束、设置面板打开或播放期间会推迟处理。手动保存会优先发布并取消待处理的同版预览。遇到外部配置变化或本机协作接管时，预览会暂停。

**预览会更新游戏目录中的真实资源。** SPX 和撤销记录不受影响。关闭预览或退出窗口后，已发布的文件仍在。如果要让引擎恢复为已保存版本，退出预览后执行 `openspine export-now Art/Hero.spx`。建议开发预览目录和正式发布目录分开。

## 游戏引擎预览

在 **Export** 面板点击 **Pack**，选择 512、1024、2048、4096 或 8192，再点 **Apply settings**。首次开启选 2048。**Off** 使用逐图布局。相对路径和两种格式的开关保持独立。查看[合图预算](AtlasPack.md)和[关联 PSD](PsdSync.md)。面板关闭后，已关联的图层即使未开启自动导出也会跟随 PSD 更新。

当 PSD 新增、移动或缩放图层时，已保存且空闲的窗口校验关联记录中的 SPX 摘要，再加载变更。尽量保留选择、镜头、时间和播放状态。结构同步以新模型重新开始撤销历史，避免撤销到不再匹配的旧绑定。只改像素不会重置历史。

有未保存修改或正在拖动时，本窗口延后结构更新。先保存修改，再检查更新结果。另一个进程已改写同一份 SPX 时，旧窗口会拒绝覆盖磁盘上的工程，请先把草稿另存后再重新加载。协作会话中可以改色，结构更新请在保存并关闭会话后进行。

[自动图集](HotAtlas.md)与 Spine 4.3 JSON 和二进制配套。各页使用目标名和页序号，逐图模式下引用同一张源图的附件会共享一页。替换原始 PNG 后，打开的编辑器每 200 毫秒检查变更提示。仅保存模式采用磁盘骨架，未保存预览模式沿用当前已确认的草稿。开启 **Textures** 后，编辑器同步刷新对应的场景贴图。支持热重载的导入器可监视每个目标的 `.openspine-hot.json`，按[发布规则](HotPublish.md)核对摘要后再替换运行中的实例。保存触发导出，拖动关键帧期间不会持续写盘。

[BlackEngine 多视口示例](EngineReload.md)展示如何绑定多个独立实例。支持相同工程的不同格式。第三方编辑器、脚本或 Agent 也可从同一工作根运行 `openspine watch-exports 200 Art/Hero.spx Art/Monster.spx`，每隔 200 毫秒检查一次外部保存。可选间隔为 50–60000 毫秒，一次接受 1–32 个工程。按 Ctrl+C 停止。桌面直接发布时无需另开监视器。预览窗口通过相邻的零字节 `.spx.preview.lock` 持有独占锁。已有命令行监视器让出该工程，其他工程继续运行。关闭预览时释放锁，文件保留以供复用。禁止在窗口运行期间移动锁文件。[配置手册](HotConfig.md)列出命令行、MCP 和相对路径约定。

## 双窗口共享原画

按[引擎验收手册](VerifyAssets.md)准备 CLI 与 relay。用下方的构建命令生成并行探针，在它旁边放置锁定字体，运行 `CWANG=0 sh tools/HotReload/VerifyEditors.sh build/editor/openspine build/parallel/openspine build/reader/relay`。脚本在独立目录创建两个共享同一 PNG 的合成网格。双方发布各自的草稿后，再替换共享原画，最后分别保存下一次改动。实测两个 macOS 原生窗口各绘制并回读三次，三个订阅均依次收到初始、草稿、仅换图和最终保存共四版。

## 手工图集模式下的几何探针

[并行探针](../tests/ParallelProjectsProbe.wang)只用于隔离目录。用 `CWANG=0 wang build tests/ParallelProjectsProbe.wang -o build/parallel` 构建，在可执行文件旁放置锁定的 `fonts/NotoSansSC-Regular.ttf`。在新的工作根建立空标记文件 `parallel-probe-only` 和 `Art`、`Engine`、`Preview` 三个目录。把原始 LF 版 [ClockworkBirdMesh.spx](../examples/ClockworkBirdMesh.spx) 分别复制为 `Art/Hero.spx` 和 `Art/Pet.spx`。准备两个同内容的引擎图集 `Engine/Hero.atlas` 和 `Engine/Pet.atlas`，仅几何探针使用以下文本。

```text
Sheet.png
size: 128,128
Art/Triangle.png
bounds: 0,0,128,128
```

用新构建的 CLI 配置 Hero 为 `both ../Engine/Hero json ../Preview/Hero`，Pet 为 `binary ../Engine/Pet`，各执行一次 `export-now`。启动 [relay](EngineReload.md) 并传入 `100 Engine/Hero json Flap Engine/Hero bytes Flap Engine/Pet bytes Flap`。确认三路载入后，从相同目录用 OpenProjects.sh 启动探针可执行文件和这两个 SPX。探针会修改两份合成副本，请勿指向日常工程。

macOS ARM64 实测两个 AppKit 窗口各提交两次并核对每个分块。三路订阅先后收到初始、未保存改动和再次编辑后保存的版本。预览时磁盘 SPX 字节保持不变。最终两份 Hero JSON 逐字节相同，Pet 没有产生 JSON。该探针用 Wang 调用编辑动作，未采集真实用户输入。
