# 从原画到可审阅的局部编辑

以下命令用当前源码构建的 OpenSpine，旧安装包没有这些入口。从仓库根目录运行，沿用[锁定工具链](AgentGuide.md)。示例只写入新目录。SPX 引用相对路径，移动时需带上贴图。

## 看图、查顶点、给网格命名

```sh
set -eu
export CWANG=0
wang build src/EditorMain.wang -o build/model-cli
cli=build/model-cli/openspine
work=$(mktemp -d build/review.XXXXXX)
cp examples/Atelier/Fox.png "$work/Fox.png"
fox="$work/Fox.spx"
"$cli" generate-mesh "$work/Fox.png" "$fox" 256
"$cli" query-meshes "$fox"
sha=$(shasum -a 256 "$fox" | cut -d ' ' -f 1)
"$cli" observe-mesh "$fox" "$work/Review.png" "$sha" mesh-01 - 0
"$cli" query-meshes "$fox" - 0 0 8 "$sha" mesh-01
"$cli" query-triangles "$fox" mesh-01 0 8 "$sha"
"$cli" mesh-worksheet "$fox" "$fox.agent.json" "$sha"
```

![左侧为整体，右侧显示月狐网格的线框和纹理](MeshReview.png)

- `generate-mesh` 从非透明像素生成一个根骨骼和一个网格。预算为 16–1024 个顶点。这里的 256 是上限，实测 237 个顶点、406 个三角形。透明孔洞沿用贴图透明度。多个分离的部件请先分层，生成器不会猜测肢体或补绘被遮挡的内容。
- `observe-mesh` 输出 896 × 512 的 PNG。左侧按当前皮肤、绘制顺序和裁剪显示场景，右侧单独显示选中网格。青色代表参与绘制，琥珀色代表未进入绘制序列。实测画面由 Wang 软件渲染。摘要只锁定 SPX，贴图从当前磁盘读取，比较前应单独确认贴图一致。
- `query-meshes INPUT.spx [CLIP_OR_- SECONDS OFFSET LIMIT SHA256_OR_- [MESH_ID]]` 省略网格 ID 时列出网格。指定 ID 后返回各顶点的世界坐标、UV、骨骼、绑定坐标和权重。用 `- 0` 查看绑定姿势，指定动画名和秒数查看变形后的结果。`query-triangles INPUT.spx MESH_ID OFFSET LIMIT SHA256_OR_-` 返回三角形索引及拓扑保护状态。
- 每页 1–32 条。翻页使用上一页的 `nextOffset` 和 `sourceSha256`，保持网格、片段和时间一致。遇到 `null` 结束，摘要失效就重新查询。顶点与三角形编号从 0 开始，拓扑变化后重新取样。
- 工作表最多 64 行。把要改的 `name` 填为新名称，例如“月狐”，删除其他行，保留原有 ID 和 `oldName`。空名无法提交。显示名与稳定 ID 分开，Spine JSON 附件可能仍显示为 `mesh-01`。

## 选一种方式提交

**桌面**　使用本次构建的图形程序打开 SPX，资源和字体按[桌面手册](StockDesktop.md)准备。请求须位于 `<文件名>.spx.agent.json`。暂停播放并结束当前编辑，点工具栏 **Agent**，逐页查看操作、字段和摘要。用左右键翻页，到最后一页才可 **Apply**。Esc 取消。应用前会重读磁盘和请求并复核当前模型。整批只占一条撤销记录，可重做。应用后手动保存，程序不会删除请求或自动覆盖工程。已保存且与磁盘一致时可用文件的原始摘要，未保存的修改需匹配实时模型的规范化摘要，磁盘查询里的 `modelSha256` 只描述磁盘内容。

**CLI / MCP**　先查看 [Bird.batch.json](../examples/Agent/Bird.batch.json)。它在同一个事务中给两个顶点配权、改名、创建形变动画 Flutter，再创建参数动画 Gesture。下面的合成鸟只用于数据测试，无需它引用的纹理。

```sh
bird="$work/ClockworkBirdMesh.spx"
cp examples/ClockworkBirdMesh.spx "$bird"
cp examples/Agent/Bird.batch.json "$bird.agent.json"
"$cli" plan-batch "$bird" "$bird.agent.json"
# 阅读上一步的操作和摘要，再粘贴该次 planSha256
read -r plan
"$cli" apply-batch "$bird" "$bird.agent.json" "$work/Rig.spx" "$plan"
"$cli" query-meshes "$work/Rig.spx" Flutter 0.5 0 3 - mesh-01
"$cli" export-spine-binary "$work/Rig.spx" "$work/Rig.bytes"
"$cli" import-spine-binary "$work/Rig.bytes" "$work/RoundTrip.spx"
```

局部修权时可在原始鸟工程上改用 [Wing.batch.json](../examples/Agent/Wing.batch.json)。第一个顶点先设为 70% Body、30% Wing，再为 Wing 加 5%，结果为 65% 和 35%。已带形变关键帧的网格会拒绝改变绑定。应先修权，再烘焙形变。任一步失败整批都不发布。CLI 输出为同目录新文件，桌面历史只记录在编辑器内应用的操作。详见[事务字段和摘要](AgentBatch.md)。

## 独立命令和输入

以下命令从各自的原始工程开始，生成新文件。组合事务内嵌同样的 JSON 对象，避免审阅后再读取可变的外部参数。

```sh
"$cli" auto-weight "$bird" examples/AutoWeight/Bird.json "$work/Bound.spx"
"$cli" bake-shapes "$bird" examples/BlendShapes/Bird.json "$work/Morph.spx"
rig=examples/Parameters/Bird.rig.json
"$cli" apply-parameters examples/ClockworkBird.spx "$rig" examples/Parameters/Bird.pose.json "$work/Pose.spx"
"$cli" import-motion3 examples/Parameters/Bird.motion3.json "$work/Frames.json" Gesture 30
"$cli" apply-parameters examples/ClockworkBird.spx "$rig" "$work/Frames.json" "$work/Gesture.spx"
```

| 功能 | 可调整的内容 | 保护条件 |
| --- | --- | --- |
| [自动配权](../examples/AutoWeight/Bird.json) | `bones` 或 `boneGuids`、可选 `vertices`、平滑半径 `radius`、`maxInfluences` | 必填 `expectedSourceSha256`。按骨段距离分配，每顶点 1–4 个影响，归一化至 1000000。绑定姿势各轴误差超过 0.000001 会拒绝 |
| [表情和形变](../examples/BlendShapes/Bird.json) | 多网格稀疏增量、每点遮罩、指定影响、时间和阶梯插值 | 最多 64 个形状、2–256 帧，受现有形变总量限制。结果为 SPX 形变关键帧。保留 JSON 供下次调整 |
| [参数映射](../examples/Parameters/Bird.rig.json) | 范围、默认值、骨骼平移或旋转的分段映射。可输入[静态姿态](../examples/Parameters/Bird.pose.json)或[动画](../examples/Parameters/Bird.motion.json) | 最多 32 个参数、64 条绑定、每条 2–16 个控制点、128 个输入帧。跨越分段边界时插入对应键 |
| [motion3 导入](../examples/Parameters/Motion3.md) | Parameter 曲线按整数 1–120 fps 采样，线性、贝塞尔、阶梯和反向阶梯 | 最多 128 帧。拒绝不支持的循环、淡入淡出和事件。需要映射表和已有骨架 |

## MCP 调用

启动 `openspine mcp`，用 `tools/list` 查询。表中均省略 `openspine_` 前缀。方括号内为可选字段。独立工具的 request、rig、values 为本机文件路径。生成文件前选择未占用的输出路径。

| 工具 | 参数 |
| --- | --- |
| generate_mesh | path, output, budget |
| query_meshes | path, [mesh, clip, time, offset, limit, sourceSha256] |
| query_triangles | path, mesh, [offset, limit, sourceSha256] |
| observe_mesh | path, output, sourceSha256, mesh, clip, time |
| mesh_worksheet | path, output, sourceSha256 |
| auto_weight / bake_shapes | path, request, output |
| apply_parameters | path, rig, values, output |
| import_motion3 | path, output, clip, fps |
| plan_batch | path, request |
| apply_batch | path, request, output, planSha256 |

## 兼容范围

本轮参考 [Zipzi 2D](https://github.com/getzipzi/zipzi-2d/) 的[公开能力说明](https://github.com/getzipzi/zipzi-2d/blob/main/crates/zipzi-python/CAPABILITIES.md)，用 Wang 独立实现。桌面显式审阅、文件事务和软件观察图已经可用。可进一步使用[本机会话与事件订阅](SharedSession.md)、[离屏 GPU](GpuObservation.md)、[WebGPU](WebGpuObservation.md)、[PSD 逐层像素](PsdLayers.md)和 [Cubism 包读写子集](CubismModel.md)。多个工程同时接入游戏时参见[自动导出](EditorExport.md)。Spine 4.3 运行时 JSON、二进制和原生工程各有独立的[兼容范围](SpineProject.md)。当前无法从任意 SPX 新建 4.3.26 原生工程。
