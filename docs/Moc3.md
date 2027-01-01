# Cubism MOC3 的 ArtMesh 读写

从二进制中选一张 ArtMesh，取出可编辑的顶点、三角形和 UV，绑定到 SPX 的单根骨骼。要做动作，可指定一组形态和时间，把它们转成 SPX 的形变轨。也可以在已有 MOC3 上修改指定形态的局部坐标或整张网格的 UV，另存一份新文件。全程使用 Wang，无需 Cubism Core。

保留原始 MOC3、模型描述文件、贴图和用于转换的 JSON。MOC3 是运行时数据，Cubism 编辑器的创作源文件为 CMO3。[Live2D 文件类型说明](https://docs.live2d.com/en/cubism-editor-manual/file-type-and-extension/)

## 选网格和形态

以下命令使用当前源码编译的 `openspine`，输出文件须不存在。

```sh
openspine inspect-moc3 Tiny.moc3
openspine inspect-moc3 Tiny.moc3 1 1 "$sha"
openspine import-moc3 Tiny.moc3 import.json Stem.spx
openspine query-meshes Stem.spx Sway 0.25 0 3 - mesh-01
openspine patch-moc3 Tiny.moc3 patch.json Edited.moc3
openspine inspect-moc3 Edited.moc3
```

第一次检查后将 `sourceSha256` 记为 `sha`，并在请求里填写相同值。每页 1–32 行，续页须给出原始文件摘要，`nextOffset` 为空表示结束。各索引从 0 开始。分页检查读取表和当前页目录，选中网格导入时才核对具体顶点和三角形。

`mesh` 是网格序号，`id` 是原始名称，`keyform` 是该网格内的形态序号。`defaultKeyform` 只在单形态或单轴参数默认值恰好命中已存键时给出。其他情况请明确选键。报告中的 `parentDeformer` 和 `masks` 提示哪些网格还依赖外部结构。

### 导入请求

以下 `import.json` 使用[合成夹具](../tests/Moc3.test.wang)的第二个网格。将摘要占位替换为检查结果，实际工程按自己的模型替换网格和贴图。

```json
{
  "sourceSha256": "<64 lowercase hex digits>",
  "mesh": 1,
  "id": "Stem",
  "keyform": 1,
  "textureIndex": 0,
  "texture": "Page.png",
  "scale": 1,
  "track": {
    "clip": "Sway",
    "frames": [
      {"time": 0, "keyform": 0},
      {"time": 0.5, "keyform": 2, "step": true},
      {"time": 1, "keyform": 1}
    ]
  }
}
```

- `textureIndex` 必须匹配二进制。按模型描述中 `FileReferences.Textures` 的顺序选择对应 PNG。`texture` 是相对于新 SPX 的路径。该操作只写入引用，贴图内容请用模型包检查工具验证。
- 网格 ID 固定为 `mesh-01`，名称保留原 ID。X、Y 为已存局部坐标，乘以可选正数 `scale`，默认 1。SPX 纹理坐标取 `(u, 1-v)`。
- 省略 `track` 得到静态网格。形态没有固有播放时间，提供 `track` 时按秒填写从 0 开始严格递增的 2–256 个键。默认线性插值，`step` 使该键保持到下一键。形变量总计最多 32768 个标量。
- 生成的形变键是普通 SPX 数据。要重编拓扑或先配权，请从无轨道的静态网格开始。

### 局部写回请求

以下 `patch.json` 在第一个网格的首个形态上只修改顶点 1 的局部位置。填写 MOC3 的原始单位，已放大的 SPX 坐标须先除以 `scale`。

```json
{
  "sourceSha256": "<64 lowercase hex digits>",
  "mesh": 0,
  "id": "Leaf",
  "keyform": 0,
  "vertices": [{"index": 1, "x": 12, "y": 2}]
}
```

UV 影响该网格的全部形态。需要修改时，在同一对象中添加或用下列字段替换 `vertices`，保留 `keyform` 供读回核对。这里的 `v` 是 MOC3 原值，等于 1 减去 SPX 的 V。

```json
{
  "allKeyforms": true,
  "uv": [{"index": 2, "u": 0.25, "v": 0.75}]
}
```

写入前检查所有 ArtMesh 和 Warp 形态的位置区间归属，写 UV 时额外检查其他网格的 UV 是否重叠。补丁只更改选中坐标对的 float32 字节，其他字段原样保留。重新解析目标几何后以独占方式发布新文件，记录 `resultSha256`。不支持拓扑增删、重复索引、越界值、未变化的坐标对或过期摘要。单份请求至多 64 KiB，数值使用普通十进制，最多六位小数。

## 能力与验收范围

- 读取小端版本字节 1–5 的公共网格字段，只允许回写 1–3。后续版本的额外形态使用者尚未全部验证。MOC3 上限 8 MiB、4096 张网格、65536 个 ArtMesh 形态。单次导入或修改至多 1024 个顶点、6144 个索引。
- 不执行父级变形、参数混合求值、遮罩、图层合成、物理或贴图渲染。局部网格不能代表完整角色的最终姿势。无从零生成 MOC3 或 CMO3 的入口。需要 Spine 交换时按 SPX 的网格和形变导出范围另行核验。
- 依据[公开的 MOC3 表布局](https://github.com/vtubing/moc3/tree/main/src/v3_00_00)独立实现。针对[公开样本目录](https://github.com/Live2D/CubismWebSamples/tree/develop/Samples/Resources)仅核对表头、区间与计数字段。完整读写使用独立合成的双网格记录，验证默认键、形变插值、UV 范围、字节保留、摘要冲突、截断和禁止覆盖。未用官方运行时加载验证。
