# 修改 PSD 后只更新受影响的贴图

每个角色使用单独的工程目录和导出文件名。PSD 可以放在工程目录外，所有路径都应落在同一个 Wang 工作根目录内。运行命令时使用工作根目录相对路径。写入工程旁的来源记录和导出配置时，OpenSpine 会将路径转换为相对 SPX 的形式。

## 从一张原画开始

按[开发手册](AgentGuide.md)准备锁定的工具链。在工作根目录准备 `Art/Hero.psd`，将 `cli` 指向本次从源码构建的 OpenSpine。首次导入要求 `Source/Hero` 不存在。下面按每层 64 个顶点的预算创建网格。省略末尾的 64 可创建区域附件。

```sh
export CWANG=0
mkdir -p Source Game/Assets
hero=Source/Hero/Project.spx
"$cli" import-psd-linked Art/Hero.psd Source/Hero 64
"$cli" psd-status "$hero"
"$cli" configure-export "$hero" packed-1024 both ../../Game/Assets/Hero
"$cli" watch-exports 200 "$hero"
```

在绘图软件里只改一层的颜色并保存。观察 `Source/Hero/layer_<id>.png` 和 `Game/Assets/Hero.openspine-hot.json`。引擎端按[发布记录](HotPublish.md)验证它要读取的骨架、图集和页面。游戏只读二进制时将 `both` 换成 `binary`，仅调试 JSON 时可用 `json`。换用 [BlackEngine 预览](EngineReload.md)时同样用每个角色自己的文件名。

开启编辑器、观察器或本机协作会话后会持续检查关联来源。导出总开关仅控制引擎输出，暂停自动拆层请用 `unlink-psd`。未运行观察器时可先用 `"$cli" sync-psd "$hero"` 手动刷新原图。该命令只处理来源记录和工程目录里的受管 PNG。配置[自动导出](HotConfig.md)后，用 `"$cli" export-now "$hero"` 发布一次，或启动观察器持续发布。同时观察多个工程可把命令改为 `"$cli" watch-exports 200 "$hero" Source/Pet/Project.spx`。请给 Pet 配置自己的输出位置。

新建和关联分两步执行。若看到 `offline import saved`，目录中的 SPX 和散图已经可用。排除关联错误后直接执行 `link-psd`，不要向原目录重复导入。

## 给已调好权重的工程补建关联

已有[图层导入](PsdLayers.md)产生的 SPX 和散图时，用与当前散图一致的 PSD 执行下列命令。关联期间可保留编辑后的骨骼、网格、权重、动画、形变、换装与绘制顺序。

```sh
"$cli" link-psd Source/Hero/Project.spx Art/Hero.psd
"$cli" psd-status Source/Hero/Project.spx
```

建立关联前会核对 SPX 中每个 `layer_<id>` 区域或网格与同名 PNG 的绑定，并将当前图片逐一与原画拆层后的编码字节校验。原画已修改而原图尚未关联时，应先找到与现有 PNG 匹配的底稿建立关联。没有匹配底稿时可把新原画导入另一个新目录，逐层对照。批量替换现有 SPX 会丢失调权工作，请保留作者工程。

| 操作 | CLI | MCP |
| --- | --- | --- |
| 新建并关联 | `import-psd-linked INPUT.psd NEW_DIR [VERTICES_PER_LAYER]` | `openspine_import_psd_linked(path, output, budget?)` |
| 校验并关联现有工程 | `link-psd PATH.spx SOURCE.psd` | `openspine_link_psd(path, source)` |
| 查看上次接受的来源记录 | `psd-status PATH.spx` | `openspine_psd_status(path)` |
| 校验当前工程并增量刷新 | `sync-psd PATH.spx` | `openspine_sync_psd(path)` |
| 解除关联 | `unlink-psd PATH.spx` | `openspine_unlink_psd(path)` |

## 如何读同步结果

```json
{"action":"sync","source":"../../Art/Hero.psd","sourceSha256":"0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef","layers":2,"pending":["33"],"changed":1,"files":["layer_22.png"],"extracted":2}
```

上例有两个受管层，修改了一层并新增独立层 33。程序解码了两层像素，实际只写入一个 PNG。新增层留在 `pending`，未生成 PNG、骨骼或附件。需要绑定新层时，将同一 PSD 导入新目录，核对新层的 PNG、位置和权重，在主工程完成相应的附件和贴图绑定后再解除旧关联、重新关联。无像素改动的稳定 ID 层重命名可能触发解码，PNG 摘要相同就不会写入。只有来源记录变化时 `changed` 仍为 0。

- `Project.spx.psd.json` 保存 SPX 文件名、PSD 相对路径、整份来源摘要、画布大小和图层记录。每层记录含 ID、是否有稳定 `lyid`、名称、PSD 左上角坐标、宽高、可见性、不透明度、源记录指纹与 PNG 摘要。待绑定层的 PNG 摘要为空。随项目一起管理这个文件，保留校验和原始格式。路径或内容发生手工改动时会拒绝操作。
- 程序先校验所有已绑定 PNG、SPX 引用与来源记录。PSD 内容有变化时再检查图层头、通道数据和组信息。指纹未变的层跳过像素解码和 PNG 编码。仍会读取来源并校验合成图。新图按直通 Alpha 编码并逐像素回读，默认 Gamma。同步不改写任何 SPX 字节。
- 有唯一 `lyid` 的层可调整 PSD 顺序或改名。SPX 里的名称与绘制顺序由动画作者决定。没有 `lyid` 时仅允许明确、唯一的图层路径和相同的记录序号。无名、重名或身份不明时先在绘图软件中整理底稿。
- 已绑定层消失、ID 改变、移动、裁切、改变整体不透明度或显隐、画布改变、SPX 不再引用原路径时，整批停止。需要保持原有骨架时可将像素放回相同尺寸和原点的层内，位置和透明度动画在 SPX 中调整。独立手绘过的 PNG 也会阻止整批刷新。要保留该版本，可以先停止观察并解除关联，改为直接维护散图。
- `unlink-psd` 仅移除校验通过的来源记录。PSD、PNG、SPX 和导出配置都保留。源文件被移动或误删后仍可解除关联。遇到损坏的来源记录，请先从可信版本恢复该文件。

## 写入边界与验证

`Project.spx.psd.lock` 是同一工程各写入者共用的空锁文件。不要在运行中删除它。不同工程使用独立目录，避免不同 SPX 发布到同名贴图。更新前备妥受影响的旧 PNG，写入时再次核对摘要。每张图单独原子替换，核对结果后最后写入来源记录。普通失败会按相反顺序恢复本批已写入的图片，检测到外部再次改写时停止覆盖该图并报告冲突。跨文件更新没有断电原子性，进程中断或回滚未完成时需核对来源记录和 PNG。外部程序请勿并发改写这些图片。

沿用[PSD 输入限制](PsdLayers.md)。来源记录最多 256 KiB，本批新编码 PNG 总计最多 36 MiB，回滚所需的旧图总计最多 32 MiB。来源记录和锁只供创作工具使用，不进入 Spine 4.3 JSON、二进制、图集或运行时资源。

```sh
CWANG=0 wang test tests/PsdSync.test.wang --strict --native -j 1
CWANG=0 wang test tests/PsdWatch.test.wang --strict --native -j 1
```

用例使用小型合成 PSD，检查调权和关键帧后 SPX 逐字节不变、直通 Alpha、单层刷新、稳定 ID 重排和重命名、新增层待绑定、缺失 ID 的歧义拒绝、冲突和锁保护。
