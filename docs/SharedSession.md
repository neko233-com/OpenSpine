# 多客户端编辑同一份 SPX

一个会话持有一份 SPX、当前解码模型和公共历史。宿主按顺序处理请求。两人可以同时准备改动，先提交的一方推进版本，后提交的一方需要读取新内容，再检查自己的改动。会话内没有自动冲突合并。只与可信本机用户共享连接，`client` 是操作署名，身份验证由宿主负责。

## 启动和收尾

在仅可信用户可访问的工作目录运行。第一条命令占用独立终端。看到 `session ready` 后，在同一工作根目录的另一终端调用下两条命令。

```sh
openspine session-host Rig.spx Published.spx
openspine session-call Rig.spx.session attach.json
openspine session-wait Rig.spx.session alice 0 5000
```

将下节第一条请求保存成 `attach.json`，每个请求文件只放一个对象。宿主仅监听本机回环地址的动态端口。`Rig.spx.session` 包含连接凭据，不要展示、提交或通过网络分享。可用[桌面 Live 面板](EditorLive.md)加入。MCP 的 `openspine_session_call` 用 `path` 指向连接文件、`request` 指向请求文件。`openspine_session_wait` 接受 `path`、`client`、`cursor` 和 `waitMs`（0–30000）。每个调用者维护自己的游标，等待期间宿主仍可响应其他用户。

已启用[自动导出](EditorExport.md)时，宿主在 publish、undo 和 redo 推进版本后发布内存快照。检查回执中的 `export` 或 `exportError`。导出失败时协作改动仍生效，先核对版本再处理错误。其他窗口不要向同一 SPX 写入。

若工程启用 `assets`，宿主每 250 毫秒检查一次源图变化提示，轮流比对内容摘要。没有协作请求时也能换图。当前会话的内存骨架参与发布，换图本身不增加会话版本。宿主终端输出增量回执或错误。此时后台文件监视器让出该工程。已检测到该会话的监视器在宿主退出后仍等待磁盘 SPX 或配置变更，避免下一次改图把旧骨架重新发给游戏。要继续以新副本制作，请为它单独配置输出前缀。

最后让其他客户端执行 detach。唯一仍在线的客户端用 info 核对当前版本和摘要，将以下对象里的值替换成实际结果后通过 session-call 提交。

```json
{"op":"finish","client":"alice","version":3,"sourceSha256":"<info.sourceSha256>"}
```

成功后宿主在原文件旁新建启动时指定的 `Published.spx`，移除本次连接文件并退出，保留 `Rig.spx`。新副本不继承自动导出配置。输出路径已存在时拒绝覆盖并保留会话。异常中断会丢失内存中未落盘的改动，先确认旧宿主状态，再处理残留连接文件。

## 最小流程

下列 JSON 是发给[会话核心](../src/SharedSession.wang)的请求体。连接和保存由宿主处理。每个用户选择独立的 `client`。初始文档版本为 0。

```json
{"op":"attach","client":"alice"}
{"op":"attach","client":"bob"}
{"op":"sample","client":"alice","version":0,"bone":"Wing","clip":"Flap","time":0.5}
```

以 [ClockworkBirdMesh.spx](../examples/ClockworkBirdMesh.spx) 为例，Wing 在第 0.5 秒的世界旋转为 60 度。用 `attach` 返回的 `sourceSha256` 填入[批次](AgentBatch.md)的 `expectedSourceSha256`。预览只计算计划。

```json
{"op":"preview","client":"alice","version":0,"batch":{"schema":"openspine-agent-batch/v1","expectedSourceSha256":"401159081058e2c995bbe62422f359a94113ef47d7c303dac2d3ee0d70802d60","operations":[{"op":"rename-bone","bone":"Wing","name":"LeftWing"}]}}
```

检查 `operations` 与 `resultSha256`。保留原有 `batch` 对象的字段顺序和内部空白，将操作改为 `publish`，在外层补上新的 `requestId` 和刚才返回的 `planSha256`。发布时重新检查版本、源摘要和计划。一次成功的发布只增加一条公共历史记录。

```json
{"op":"events","client":"bob","cursor":0}
{"op":"undo","client":"bob","version":1,"requestId":"undo-1"}
{"op":"redo","client":"alice","version":2,"requestId":"redo-2"}
{"op":"snapshot-page","client":"bob","version":3,"offset":0,"limit":4096}
{"op":"detach","client":"bob"}
```

## 协议与恢复

每次调用都传入 `op` 和 `client`。下表列出其他必填字段。未知字段或重复字段会被拒绝。响应包含 `ok`、`error`、`version` 和 `sourceSha256`。检查 `ok` 后再处理结果。

| 操作 | 额外字段 | 用法 |
| --- | --- | --- |
| attach / info / detach | 无 | 获取参与者列表、源字节数、可撤销和重做状态。重复加入同一 ID 只占一个席位。退出后文档仍由宿主持有 |
| events | cursor | 从指定版本之后读取变更。每条包含版本、操作、操作者、请求 ID 和新摘要 |
| snapshot | 无 | 取当前完整源文本 `source` |
| snapshot-page | version, offset, limit | 按 UTF-8 字节偏移读取，limit 为 4–16384。沿用同一版本和响应给出的 `nextOffset`，为 null 时结束。拼接后复核摘要 |
| sample | version, bone, clip, time | 按骨名查看当前 SPX 的世界坐标 x、y 和旋转角 rotation。time 单位为秒，绑定姿势用 `"-"` 和 0 |
| preview | version, batch | 内嵌一个批次对象，返回完整计划。禁止传文件路径 |
| publish | version, batch, planSha256, requestId | 整批原子提交。有任一步失败时，历史、文档和版本均保持原值 |
| undo / redo | version, requestId | 对公共文档执行一步撤销或重做。每次成功都会增加版本号。撤销后提交新修改会清除此前的重做分支 |

- 各读者独立记录 cursor。仅在处理完每条变更后推进。最近 32 次成功修改可查。更早的游标收到 `gap=true` 和空事件列表，请先重新获取快照，再从该快照版本继续。未来游标会被拒绝。
- 对提交、撤销和重做，每个客户端每次写入都使用新的请求 ID。丢失回复时，在最近 32 次修改内重发**完全相同的请求内容**，会得到原始回执。回执中的版本属于该次提交，查询当前版本请用 `info`。同 ID 配不同请求会被拒绝。过期重试仍受版本检查保护。重启宿主后应重新连接并核对源文件。
- `version conflict` 表示文档已变化。先读快照并重新核对各项操作，再创建新的预览。即使撤销恢复了相同的源摘要，旧版本也不能继续写入。
- 源文件上限 1 MiB。历史沿用编辑器的 32 个状态和 8 MiB 总预算。会话最多 16 名参与者。客户端名和请求 ID 仅限 1–48 个 ASCII 字母、数字、下划线和连字符。单个请求上限 69632 字节，内嵌批次仍受 64 KiB 限制。
- 协作历史仅存在于当前进程。保存 SPX 时保留工程数据，客户端列表、请求回执和历史不进入 SPX、SPXR 或 Spine 交换格式。会话核心不接受任何保存路径，也不会覆盖原文件。
