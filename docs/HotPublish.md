# 同一工程增量更新多个游戏目录

从美术目录和游戏目录的共同父目录启动编辑器、监视器和引擎，先建立目标目录。假设 `art/Bird.spx` 引用了项目内的 PNG。目标名相对于 SPX 所在目录，省略扩展名。

```sh
export CWANG=0
openspine configure-export art/Bird.spx assets both ../game/Assets/Bird binary ../mobile/Assets/Bird
openspine export-settings art/Bird.spx
openspine export-now art/Bird.spx
openspine watch-exports 200 art/Bird.spx
```

`json` 导出 Spine 4.3 运行时 JSON，`binary` 导出便携 `.bytes`，`both` 同时导出两者。两种格式共用一份图集。`assets` 开启[图集和 PNG 页](HotAtlas.md)。需要继续使用引擎自己的图集时可改用 `skeleton`，或运行 `openspine configure-export art/Bird.spx assets-off`。参见[配置和 MCP](HotConfig.md)、[桌面预览](EditorExport.md)与[引擎接入](EngineReload.md)。请保留 SPX、原图、矢量源和独立粒子设置。编辑器历史和原生扩展不会附加在便携二进制末尾。

## 按提交文件刷新引擎

假设目标名为 `game/Assets/Bird`。引擎订阅 `Bird.openspine-hot.json`。使用文件通知时请关注目录，原子替换可能改变文件标识。

1. 核对 `schema`、`stem` 和 `sourcePath`。两个路径都相对于 Wang 工作根。`sourceSha256` 对应本次 SPX 快照。即使此值不变，原画也可能已经更新。用完整的提交文件判断是否变化。
2. 仅读取 `jsonEnabled` 或 `binaryEnabled` 为真的所需格式。读取 `Bird.json` 或 `Bird.bytes`，核对对应的 `jsonSha256` 或 `binarySha256`。摘要均为 SHA-256 小写十六进制。
3. `openspine-hot/v1` 只登记骨架数据。`openspine-hot/v2` 增加三个字段。当 `assetsEnabled` 为真时，用 `atlasSha256` 核对 `Bird.atlas`，按 `pageSha256` 数组顺序逐个核对 `Bird.page-0.png`、`Bird.page-1.png` 等原始字节。页数、页名、尺寸必须与图集一致。引擎从目标名构造文件路径。
4. 在临时实例中完成图集解析、图片解码和骨架加载，再次读取提交文件，内容一致后再替换运行实例。文件缺失、摘要不一致或加载失败时保留上一份可用的内存实例，等待下一次刷新。

暂停整个目标时不更新文件。只关闭某一种骨架格式时保留旧文件和最后一次发布的摘要，便于后续检查归属。已发布过图集的工程改为仅导出骨架或不再引用图片时，保留 v2 的图集、页文件及摘要并标记 `assetsEnabled=false`。此时由调用方负责外部图集。若从多个贴图页缩减到较少的非零页，只移除该目标曾发布且仍与记录摘要一致的尾页。没有图片且未曾发布图集的工程使用 v1。

## 核实增量结果

`export-now` 返回的 `targets` 和 `changed` 统计生效目标和更新目标。`pageWrites`、`pageRemovals`、`atlasWrites`、`skeletonWrites` 按实际变更的文件数统计，跨所有目标求和。未变化的文件不会被重写。以上两个目录的示例如下。

| 操作 | PNG 写入 | 图集写入 | 骨架写入 |
| --- | ---: | ---: | ---: |
| 首次发布两个源 PNG | 4 | 2 | 3 |
| 仅更新一张原画，尺寸不变 | 2 | 0 | 0 |
| 仅改变导出动画的旋转键 | 0 | 0 | 3 |
| 原样重复导出 | 0 | 0 | 0 |

只编辑图集框时，若各附件的区域名保持不变，可只写图集和提交文件。多个附件共用一张图但框选不同区域时，在临时导出模型内为不同区域生成名称，必要时同步更新骨架路径。SPX 原始路径和资产目录不变。

使用 [`packed-2048` 等合图配置](AtlasPack.md)时，`pack` 表示最长边限制。逐图模式为 0。`sourcePngs` 是引用的源文件数，`pages` 是输出页数，`rgbaBytes` 和 `pngBytes` 分别统计一套纹理的解码和编码字节。合图模式下，`packedSourceDecodes` 表示本次实际解码的不同源 PNG 数。路径不同但文件内容相同的散图可共享一次解码。缓存命中时该值可以为零。`packedPageEncodes` 和 `packedPageReuses` 分别表示当次实际编码和从内存复用的图集页数。`packedPagePatches` 统计编码页中基于旧画布局部重绘的页数。`packedTileBlits` 统计实际复制的图块数。`packedRowEncodes`、`packedRowReuses` 分别统计重新编码和复用的行数，整页命中单独计入 `packedPageReuses`。只换像素时可核对 `skeletonReused`，再看 `pageWrites`、`pageRemovals`、`atlasWrites` 和 `skeletonWrites`。存在[关联原画](PsdSync.md)时，观察器会把本次拆层报告放在与 `result` 同级的 `psd` 字段，含实际写入的文件、`extracted`、`added`、`moved`、`resized`、`removed`、`restored` 和 `rigChanged`。移动图层可能只改变骨架。

对于未裁切且只需放置一次的大图，发布器可将源 PNG 直接解码到图集画布。`packedDirectDecodes` 是 `packedSourceDecodes` 中走这条路径的次数，两者不能相加。首次放置时恰好铺满一页的单图还可直接沿用解码出的像素缓冲。用 `packedRowEncodes` 和 `packedRowReuses` 判断局部更新的工作量，另行采样进程内存。

### 合图缓存与页面长度

同步发布器和每个工作任务为每张达到 262,144 像素的输出页各自维护两个提交位置。多页工程中，页号和提交位置一起确定缓冲区。准备新版本时只复用非活动位置。成功提交所有目标后才切换活动位置。若源图损坏，保留上次已验证的行数据，后续快照使用独立的全零行掩码，避免把失败时的临时像素写入文件。

- `packedBufferReuses` 统计将新页面或快照写入已有备用缓冲的次数。容量不足时分配新缓冲，预留最多 256 KiB，始终遵守 32 MiB 上限。摘要、逐字节比对、原子替换和回滚均使用实际 PNG 长度。首次创建依旧要求独占写入。
- `revisionReused` 表示已有完整版本命中。此时无需重新组装 PNG，因此 `packedBufferReuses` 可以为零。两者都不能跳过目标所有权和当前输入校验。
- 大页中只放置一次且未裁切的源图从 4,096 像素起可直接解码到画布。在 262,144 像素、1,200,000 输入字节以内，常见单 IDAT、单个固定哈夫曼块的贴片可复用页面私有的解码缓冲。按行压缩、最大 8 MiB 的源图在同一个解码器中复用一份快照，先核对各 IDAT 校验和，再向前紧凑排列数据。其他布局继续由 WangImage 校验和解码。多区域和裁切源保留共享解码路径。

工作任务保存每条输入路径最近两版的有效长度和摘要。读取第三版时只覆盖较早一版，先撤销旧摘要。所有原画缓存合计上限 36 MiB，闲置尾部合计不超过 4 MiB。文件长度、内容与摘要分别核对，尾部不参与签名或发布。相同 SPX 可复用解析结果，导出前改写区域别名会先让该结果失效。仅当边长、输入顺序对应的各矩形宽高相同，才能复用排布。裁切位置、来源和区域文本每次重新绑定。

### 空闲轮询

`watch-exports` 在有任务运行时每 8 毫秒检查完成状态，全部空闲时按最近的任务期限休眠，单次最长 50 毫秒。各工程分别保存导出配置、会话、PSD 关联文件的路径。短小 SPX 和配置仍逐字节比较。大图先检查文件类型、大小和修改时间，时间戳相同也要按轮转计划复查内容。局部 PSD 失效请求直接触发检查。

将 `Sys.FsStat` 和只读标量提取放在独立的 `Inputs.Inspect` 中。保留 `Json.AsI64(Json.Get(info,"value.size"))` 等直接读取写法。若将属性表传给其他函数、保存中间 JSON 或让后续复杂赋值混入同一作用域，编译器可能无法证明属性表的临时生命周期。请用[固定进程长测](VerifySoak.md)复核堆增长。

## 处理冲突与失败

- 每个目标由一个 SPX 独占。避免把生成的页当成原画。发布器检查本次所有输入 PNG 与输出页的路径冲突。目标旁的 `.openspine-hot.lock` 是零字节文件，系统锁在写入结束时释放。请勿在发布时移动目录或删除锁文件。
- 所有目标先通过检查，再开始写入。目录不存在、目标正忙、来源不符、提交文件损坏、已有输出不受管理或被外部修改时会拒绝更新。保留手工变更并选择新目标名。请勿直接修改提交文件或让其他工具同时写入受管理文件。
- 超过 256 KiB 的载荷按块计算 SHA-256。覆盖前以已核验的旧快照为准，写完以待发布数据为准，分块逐字节比对磁盘内容，短读、长度差异或单个字节不同都会拒绝提交。局部重绘仍会原子替换完整的标准 PNG。引擎可以直接读 PNG，不需要额外差分文件。
- 每种骨架格式每次只编码一次，单份上限 4 MiB。最多 8 个目标共享本次读入的 PNG 页。对变化或缺失的载荷逐文件原子写入并回读，最后发布提交文件。发生正常写入错误时，对仍符合本次写入结果的文件尝试逆序恢复。回滚内容只存在内存中，旧载荷总量上限 32 MiB。此机制不保证跨目录原子性或断电恢复。
- 按需执行 `CWANG=0 wang test tests/HotPublish.test.wang --strict -j 1`，原生验证另加 `--native`。核对两个目标中的页、图集和骨架，覆盖重复、暂停、恢复、缩页、源路径碰撞和外部修改拒绝。

## 撤销与重做

监视器在内存中保留最近两份可复用的发布结果。`revisionReused=true` 表示跨版本复用完整结果。命中时仍核对配置、SPX 和源图内容，并按原规则检查目标文件、回滚及最终标志。还原刚撤销的贴图时，`packedSourceDecodes` 和 `packedPageEncodes` 可同时为 0，`pageWrites` 仍会是 1。页面是完整的标准 PNG。文件没有变化时不会为了命中缓存重写它。指标属于监视器回执，游戏侧提交文件格式不变。

用[同一个发布进程](HotConfig.md#持续换图)分别测量新画面和最近版本来回切换的耗时。改动输入检查或缓存淘汰时，复核[同大小同时间换图和连续换图](VerifySoak.md)，并用[PSD 恢复](VerifyPsd.md)确认骨架、网格、权重和动画保持不变。
