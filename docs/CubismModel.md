# 检查和修改 Cubism 模型清单

适合给已有角色调整显示尺寸、眨眼参数、点击区域或动作淡入淡出时间。工具直接读取 `.model3.json` 和它引用的文件，写入同目录的新清单。默认新旧清单共用原始资源。需要单独交付时请保留原目录结构和全部引用。

## 选择多个 ArtMesh 导入 SPX

先按下节运行 `inspect-cubism`，再用 [inspect-moc3](Moc3.md) 核对网格序号、ID、关键形状和依赖。将选择写成 `Selection.json`。以下示例取自双网格合成测试，摘要和网格信息需要替换成实际值。

```json
{
  "schema":"openspine-cubism-import/v1",
  "expectedPackageSha256":"<packageSha256>",
  "meshes":[
    {"mesh":1,"id":"Stem","track":{"clip":"Sway","frames":[{"time":0,"keyform":0},{"time":1,"keyform":2}]}},
    {"mesh":0,"id":"Leaf","x":2}
  ]
}
```

运行 `openspine import-cubism Actor/Actor.model3.json Selection.json Actor/Actor.spx`。MCP 的 `openspine_import_cubism` 使用 `path`、`request`、`output`。输出为与清单同目录的新 SPX，复用包内贴图。选择顺序决定绘制顺序，每项独立绑定，ID 使用 `art-<原序号>`。可设置 `keyform`、正数 `scale` 和骨骼位置 `x`、`y`。同名片段需要时长一致。上限为 32 个网格、8192 个顶点和 32768 个形变标量。

有父级变形器或遮罩时只接受明确设置 `localOnly: true` 的条目。此时仅取局部几何，请另行还原遮罩和父级运动。这里未重建完整的 Cubism 参数求解、物理或原生创作工程。

## 检查

使用[当前源码工具链](AgentGuide.md)。以下示例假设已持有可用的模型包。

```sh
export CWANG=0
wang build src/EditorMain.wang -o build/model-editor
cli=build/model-editor/openspine
"$cli" inspect-cubism Actor/Actor.model3.json
```

报告为 `openspine-cubism-model/v1`。查看 `model` 中的原始组、命中区和动作名，核对 `assets` 中的相对路径、文件字节数、摘要和贴图尺寸。检查命令的 `sourceSha256` 是清单原始字节的 SHA-256，`packageSha256` 同时绑定清单及所读取资源的清单记录。换过贴图、曲线、MOC3 或清单后需重新检查。

## 生成一个新清单

建立 `Edit.json`，将两处占位符换成本次检查结果。每个修改项都可省略，只保留需要的项。示例参数 ID 和动作名必须按自己的模型调整。

```json
{
  "schema": "openspine-cubism-edit/v1",
  "expectedSourceSha256": "<sourceSha256>",
  "expectedPackageSha256": "<packageSha256>",
  "Layout": {"width": 2, "center_x": 0, "center_y": -0.1},
  "Groups": [{"Target":"Parameter","Name":"EyeBlink","Ids":["EyeL","EyeR"]}],
  "HitAreas": [{"Name":"翼","Id":"Wing"}],
  "motion": {"group":"Idle","index":0,"FadeInTime":0.25,"FadeOutTime":0.75}
}
```

- **Layout、Groups、HitAreas 每一项都会整体替换对应区块**。从检查报告复制仍要保留的项。组名和命中区名称分别唯一，组内参数 ID 唯一。布局的宽高必须为正数。
- `motion` 修改指定动作组内从 0 开始的一条记录。至少指定一个淡入或淡出时间，以非负秒数填写。数值用普通十进制，最多六位小数。模型使用的具体 ID 需要由创作者核实。
- 使用 MOC3 补丁工具生成了新文件时，可单独或同时添加 `"moc":{"file":"Revised.moc3","sha256":"<补丁报告的 resultSha256>"}`。指定相对于模型清单的现有文件，核对摘要后改写 Moc 引用，原始二进制文件保持不变。需要保留原模型与贴图、动作和参数之间的兼容关系，该步骤不会重建映射。
- 修改保留其他字段的文本、数值精度和空白。除上述显式 MOC3 替换外，其他文件引用路径保持不变。未产生修改、文件已存在、请求过期、任何引用无效时均拒绝写入。

```sh
"$cli" edit-cubism Actor/Actor.model3.json Edit.json Actor/Preview.model3.json
"$cli" inspect-cubism Actor/Preview.model3.json
```

核对写入报告的 `resultSha256` 和 `resultPackageSha256` 分别与新清单检查报告的 `sourceSha256` 和 `packageSha256` 一致。后续修改使用新检查报告的两个摘要。发布仅保证新清单文件的原子创建。并发修改配套资源不在同一文件事务中。

MCP 对应 `openspine_inspect_cubism`（`path`）和 `openspine_edit_cubism`（`path`、`request`、`output`）。`request` 是本机 JSON 文件路径。

## 兼容范围与增量测试

依据 [Live2D 公开 model3.json 结构](https://github.com/Live2D/CubismSpecs/blob/master/FileFormats/model3.json.md)。支持 Version 3、Moc、Textures、Physics、Pose、UserData、DisplayInfo、Expressions 和 Motions。拒绝 Sound、MotionSync 等声音引用、未知文件引用类型、绝对引用、越界路径和资源符号链接。

| 项目 | 检查范围 |
| --- | --- |
| 主清单与请求 | UTF-8 分别最多 256 KiB 和 64 KiB，受 JSON 深度与令牌数限制 |
| 配套资源 | 最多 128 个不同路径、合计 64 MiB。相对路径最多 256 字节和 12 层 |
| MOC3 | 最多 8 MiB。这里仅核对至少 64 字节、签名、非零版本和端序标志。报告明确标记 `header-only` |
| PNG | 最多 16 个引用，每张最多 8 MiB 和 4194304 像素。WangImage 解码静态图，总计最多 16777216 像素 |
| JSON 配套资源 | 各最多 1 MiB。检查 JSON 对象与禁用字段。动作文件还要求版本 3 和曲线数组，最多 256 条动作引用 |

清单读写不执行 Cubism Core，也不保证模型二进制内部结构、ID 绑定、物理计算或官方播放器兼容。MOC3 文件和动画曲线本身保持原样。要将部分动作映射到 SPX 骨骼，见 [motion3 参数采样](../examples/Parameters/Motion3.md)。清单扩展不会自动进入 SPX、SPXR 或 Spine 4.3 交换文件。

```sh
CWANG=0 wang test tests/CubismModel.test.wang --strict -j 1
CWANG=0 wang test tests/CubismModel.test.wang --strict --native -j 1
```

测试在临时目录生成合成 MOC3 头、含透明像素的两像素 PNG 和动作引用，验证精确局部修改、按摘要替换 MOC3 引用、重读摘要、引用拒绝及原文件保护。样本只供清单测试。
