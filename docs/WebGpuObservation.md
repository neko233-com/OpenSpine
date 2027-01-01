# WebGPU 单网格观察

用已构建的 OpenSpine 生成一个独立 HTML。Wang 在给定时刻求解骨骼和形变、投影顶点、裁切图集、解码 PNG 并准备顶点缓冲。浏览器只接收当前网格的纹理矩形和绘制数据。页面内置 WebGPU 宿主脚本和 WGSL 着色器，无外部依赖或网络请求。

## 从一张原画开始

从仓库根目录运行。按[工具链说明](AgentGuide.md)配置锁定的 Wang。

```sh
set -eu
export CWANG=0
wang build src/EditorMain.wang -o build/observe-cli
cli=build/observe-cli/openspine
work=$(mktemp -d build/observe.XXXXXX)
cp examples/Atelier/Fox.png "$work/Fox.png"
"$cli" generate-mesh "$work/Fox.png" "$work/Fox.spx" 256
sha=$(shasum -a 256 "$work/Fox.spx" | cut -d ' ' -f 1)
"$cli" observe-webgpu "$work/Fox.spx" "$work/Fox.html" "$sha" mesh-01 - 0
echo "$work/Fox.html"
```

最后两个参数是片段名和秒数，`- 0` 为绑定姿势。MCP 工具 `openspine_observe_webgpu` 接受 `path`、`output`、`sourceSha256`、`mesh`、`clip`、`time`。使用新文件名。更改工程后重新查询摘要。HTML 含可还原的纹理数据，按原画的权限管理。

## 核对浏览器结果

1. 在支持 WebGPU 的浏览器打开生成的页面。如果浏览器限制本地页面，请通过可信的 localhost 静态站点单独提供该 HTML。浏览器需要安全上下文和可用适配器。
2. 等待页面显示 **WebGPU · 768 × 768 read back**。移动指针可查看暗底合成后的 RGBA。**Show wireframe** 切换原始拓扑线框，每次切换重新提交和回读。
3. 展开 **Readback receipt** 或读取 `#receipt` 的文本。成功时 `ok` 为 true，`backend` 为 `webgpu`，`readbackBytes` 为 2359296。每次映射缓冲后检查左上角底色。切换可见线框时，`rgbaSha256` 应改变。摘要用于同一设备和浏览器的对照，跨 GPU 的采样边缘可能存在舍入差异。
4. `sourceSha256` 标记 SPX 文件，`textureSha256` 标记原始 PNG。两者均应与预期版本一致。`fallback` 为 true 表示浏览器报告了后备适配器，null 表示浏览器没有提供该信息。不能仅凭 HTML 生成成功或 WebGPU API 可用断言物理 GPU 型号和性能。浏览器拒绝、设备丢失和读回失败会写入 `ok=false`，不会改用 CPU 伪造回执。

## 观察边界

与[双视图 PNG](AgentModeling.md)的独立网格类似，此页面刻意隔离单个网格，保留姿态、形变和打包 UV，忽略可见性、场景遮挡、蒙版和乘色。Gamma 使用编码值，Linear 使用 sRGB 纹理和 sRGB 输出视图，Alpha 始终按线性覆盖度处理。页面呈现单个冻结时刻，不能用于证明原生窗口刷新率。HTML 不写回 SPX，不进入 Spine 或 SPXR 交换数据。

SPX 上限 1 MiB。单个 PNG 上限 8 MiB，每边最多 4096 像素，总计最多 4194304 像素。图集裁切后的绘制三角形最多 10240 个，投影包围盒累计工作量最多 16777216 像素。导出前验证源摘要、网格、片段、采样时刻及纹理范围，已有目标拒绝覆盖。

浏览器接口参见 [W3C WebGPU](https://www.w3.org/TR/webgpu/) 和 [WGSL](https://www.w3.org/TR/WGSL/)。

## 浏览器回读记录

在 macOS 的独立 Edge 测试配置中用本机 WebGPU 运行月狐单网格页面。读回 768 × 768 RGBA，共 2,359,296 字节，适配器报告 `fallback: false`。线框开启与关闭时的 SHA-256 分别为 `21dd559f21ce36d2ccb9ed3e5e4abac8e4ed0f178f361de1e125109ed0f3b8ba` 和 `5ef30fd737b54ed5cbb6a8aa88cf8ffaaf679c3a31ca897c39e86f7f2afbe76d`。不同 GPU 的边缘采样可有差异，这两个值仅记录本次观察。
