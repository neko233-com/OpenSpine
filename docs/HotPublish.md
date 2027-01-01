# 同一工程更新多个游戏目录

用同一个 Wang 工作根启动各个进程。先建立目标目录。下面的例子假设作者文件为 `art/Bird.spx`，两个引擎工程都在它的上一级。目标名以 SPX 文件所在目录为起点，不带扩展名。

```sh
export CWANG=0
openspine configure-export art/Bird.spx both ../game/Assets/Bird binary ../mobile/Assets/Bird
openspine export-settings art/Bird.spx
openspine export-now art/Bird.spx
```

`json` 输出 Spine 4.3 运行时 JSON，`binary` 输出可移植的 Spine 4.3 `.bytes`，`both` 同时生成两者。不要改名为 `.spine`。自动导出只发布骨架数据。将贴图和图集放在引擎可解析的路径，保留 SPX、原图、矢量源及独立粒子设置。单独的编辑器历史和原生扩展不会附加在二进制末尾。

## 读取已提交的一版

假设目标名为 `game/Assets/Bird`。引擎订阅 `Bird.openspine-hot.json`。等它创建或被替换后，按下列步骤更新。订阅磁盘变动的引擎应关注所在目录，因为原子替换可能改变文件标识。

1. 查看 `schema` 为 `openspine-hot/v1`，确认 `stem` 与 `sourcePath`。两者均相对于 Wang 工作根。用 `sourceSha256` 识别此次 SPX 快照。
2. 读取所需格式的开关 `jsonEnabled` 或 `binaryEnabled`。仅消费启用的格式。读取 `Bird.json` 或 `Bird.bytes` 的完整字节，核对对应的 `jsonSha256` 或 `binarySha256`。摘要均为 SHA-256 小写十六进制。
3. 在临时对象中完成游戏骨架加载，再次读取提交标志并确认内容一致。成功后切换实例。文件缺失、摘要不一致、加载失败时保留上一份可用的内存实例，等待下一次刷新。

暂停整个目标时不更新磁盘。只关闭某一个格式时，旧文件保留在原路径，提交标志会把该格式标为停用，并保留最后一次发布时的摘要用于后续所有权检查。未曾生成的格式摘要为空字符串。

## 发生冲突时

- 同一工作根下的不同 SPX 各用独立目标名。每个目标的 `.openspine-hot.lock` 是零字节文件，系统锁在写入结束时释放。保留文件便于进程间协调。不要在导出时移动该目录或删除锁文件。
- 发布前统一检查各个目标。缺少目录、目标正忙、对应源路径不一致、提交标志损坏、已有文件不受管理或曾被外部编辑时会拒绝更新。保留手工变更并选择新的目标名。不要手工修改提交标志或让其他工具同时写入受管理文件。
- 每种格式只编码一次，单份上限 4 MiB。每次最多 8 个目标。只有摘要变化或文件缺失才写入。对所有载荷逐文件原子提交并回读，最后发布提交标志。正常写入失败会对仍与本次摘要一致的写入尝试逆序恢复，临时回滚内容仅存在内存，旧载荷总量上限 32 MiB。没有跨文件、跨目录的原子事务，也没有断电恢复保证。
- 检查 `export-now` 输出的 `targets` 和 `changed`，分别表示启用目标数和更新的目标数。重复导出且内容和设置均未变化时，`changed` 为 0。按需运行 `CWANG=0 wang test tests/HotPublish.test.wang --strict -j 1`，原生验证另加 `--native`。
