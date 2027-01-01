# 让 PSD 的增删、移动和改图跟随已绑定的工程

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

开启编辑器、观察器或本机协作会话后会持续检查关联来源。导出总开关仅控制引擎输出，暂停自动拆层请用 `unlink-psd`。未运行观察器时可先用 `"$cli" sync-psd "$hero"` 手动刷新原图。该命令在新增、移动或缩放时也会局部更新 SPX。配置[自动导出](HotConfig.md)后，用 `"$cli" export-now "$hero"` 发布一次，或启动观察器持续发布。同时观察多个工程可把命令改为 `"$cli" watch-exports 200 "$hero" Source/Pet/Project.spx`。请给 Pet 配置自己的输出位置。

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

## 保存原画后会发生什么

建议使用带唯一 `lyid` 的 RGB8 PSD。OpenSpine 使用这个数字 ID 查找已绑定附件，重命名或调整 PSD 顺序不改变 SPX 的名称与绘制顺序。没有 `lyid` 时，必须保持图层路径唯一、记录序号和几何一致，才可以刷新像素。

| 原画修改 | 工程行为 |
| --- | --- |
| 改色或重新绘制 | 比较每层的记录指纹和 PNG 摘要，只有实际变化的图片会写回。SPX 字节不变 |
| 新增稳定 ID | 生成 `layer_<id>.png`，向 SPX 追加一个绑定根骨骼的区域附件和绘制顺序项，适用于已有网格的工程 |
| 移动或调整图层矩形 | 更新区域中心和尺寸，或按 UV 和世界位移调整每个网格影响点。保留骨骼、网格拓扑、权重和动画。移动未改变像素时，PNG 保持原样 |
| 删除稳定 ID | 将受管 PNG 换成同尺寸、全通道为零的透明图。保留原附件、权重、绘制顺序和关键帧，标记该 ID 已停用，仍占用图集空间 |
| 恢复相同 ID | 强制重新从 PSD 解码，沿用原绑定和动画，必要时同步新的位置与尺寸 |

例如 PSD 中的徽章 33 被移除，又从原图层恢复，原有动画会再次生效。如果只是新建一个同名图层，绘图软件通常会分配新 ID，旧 ID 继续停用。删除操作不会另存历史图片。请在 PSD 中保留需要恢复的原画。

[绑定姿势映射](PsdRig.md)说明新增层顺序、手调坐标、形变关键帧和换装的处理方式。新增层默认用区域附件，后续可以单独编辑网格和权重。变更尺寸仍保留原网格轮廓，画面超出轮廓时请复查边缘。

## 如何读同步结果

下例截取一次 `sync-psd` 输出。两个受管层中，22 改色，另新增 33。现在有三个活动图层、两个 PNG 发生变化，SPX 增加了一个附件。

```json
{
  "action": "sync",
  "source": "../../Art/Hero.psd",
  "layers": 3,
  "added": ["33"],
  "removed": [],
  "restored": [],
  "moved": [],
  "resized": [],
  "disabled": [],
  "pending": [],
  "changed": 2,
  "files": ["layer_33.png", "layer_22.png"],
  "extracted": 2,
  "structureChanged": true,
  "rigChanged": true
}
```

- `layers` 只统计活动受管层，`disabled` 列出所有停用 ID。其余变更数组只含本次操作的数字字符串 ID。若同一层同时移动和缩放，两个数组都会包含该 ID。
- `extracted` 是本次重新解码的 PSD 图层数。删除产生的透明图不计入。重命名可能引起解码，但 PNG 摘要相同就不会写盘。具有稳定 ID 且无蒙版的图层仅平移时，图层指纹排除原点，尺寸和通道不变即可复用像素。带蒙版的图层按新坐标重算覆盖范围。旧指纹升级后首次改图可能重拆一次。仅平移时可能得到 `changed=0` 和 `rigChanged=true`。
- `beforeSpxSha256` 与 `afterSpxSha256` 在关联和同步时记录实际 SPX 摘要。检查或解除关联时为空。来源摘要保存在 `sourceSha256`。只改像素不会更新 `rigSha256`，它记录最后一次由结构同步写出的 SPX 摘要，首次写出前为空。
- `Project.spx.psd.json` 使用 `openspine-psd-link/v2`，记录相对来源、画布、图层矩形、ID、名称、可见性、不透明度、指纹、受管 PNG 摘要和停用状态。请保留这份记录及其原始格式。仍可读取 v1，旧的 `pending` 项即使 PSD 摘要没变也会尝试补建，成功后保存 v2。若新图目标文件已存在，请先确认来源，程序不会覆盖。

## 冲突与写入边界

- 请先保存当前编辑并退出协作会话再同步结构。监视器在没有安全写回条件时会保留上次成功版本，避免只应用同一份 PSD 的一部分。仅像素变化仍可同步。调用 Wang API 时用 `SyncRevision(path,expected)` 绑定已核对的 SPX 摘要。空值或不匹配时仅允许像素刷新，效果与 `SyncBound(path,false)` 相同。独立磁盘同步使用 `Sync(path)`。
- 若画布尺寸、已绑定图层的整体不透明度或可见性变化，或 PSD 不再包含可绘制层，本批停止。技术限制见 [PSD 输入范围](PsdLayers.md)。若受管 PNG 被手工改过、SPX 的附件不再绑定同名路径、签入的来源记录被修改，先核对工程。需要自行维护散图时使用 `unlink-psd`，它仅移除校验通过的来源记录，保留 SPX、PNG、PSD 和导出设置。
- `Project.spx.psd.lock` 是空的互斥锁文件，发布时请勿移动。同一工程先计算候选图层和 SPX，在内存里校验完整模型。重新核对原画、旧 SPX、PNG 和来源记录后逐个原子发布 PNG，再写有变化的 SPX，最后更新来源记录。普通失败时仅回滚仍与本批写入结果一致的文件，已被其他程序再次修改的文件会保留并报告。此流程无法保证跨文件断电原子性。
- 含停用层合计上限为 256 层和 8,388,608 像素，保留 SPX 自身的附件和动画预算。来源记录最大 256 KiB，本批 PNG 输出最多 36 MiB，旧 PNG 回滚缓冲最多 32 MiB。锁、来源记录和停用 ID 详情留在创作侧。引擎读到的是正常的 Spine 4.3 骨架、图集和纹理。

## 增量验收

```sh
CWANG=0 wang test tests/PsdSync.test.wang --strict --native -j 1
CWANG=0 wang test tests/PsdWatch.test.wang --strict --native -j 1
```

[结构测试](../tests/PsdSync.test.wang)用合成 PSD 检查新旧关联、移动及尺寸往返、停用和恢复、权重及动画保留、外部改写拒绝和旧版本冲突。实际双工程验证见 [BlackEngine 联调](VerifyPsd.md)。
