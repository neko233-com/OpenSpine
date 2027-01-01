# 原生 GPU 离屏观察

从仓库根目录按[手册](AgentGuide.md)选用锁定 Wang 1.1.0。当前编译器把 CPU 窗口和离屏 GPU 分成两个链接配置，同时引用会报 `combined Windows CPU window and offscreen GUI profiles not bundled`，在 macOS 也会遇到。GPU 观察有单独的可执行入口和 MCP 服务，沿用根目录的依赖锁。无需安装 SDK、插件或外部编译器。

## 用月狐复现

```sh
set -eu
export CWANG=0
work=$(mktemp -d build/gpu.XXXXXX)
wang build src/Main.wang -o "$work/cli"
wang build tools/GpuObservation/Main.wang -o "$work/gpu"
cp examples/Atelier/Fox.png "$work/Fox.png"
"$work/cli/openspine" generate-mesh "$work/Fox.png" "$work/Fox.spx" 256
sha=$(shasum -a 256 "$work/Fox.spx" | cut -d ' ' -f 1)
env PATH=/nonexistent "$work/gpu/openspine" observe-gpu "$work/Fox.spx" "$work/Review.png" "$sha" - 0 600 400
```

`observe-gpu INPUT.spx NEW.png SOURCE_SHA256 CLIP_OR_- SECONDS WIDTH HEIGHT` 支持绑定姿势 `- 0` 和动画片段内的采样时间。宽高为 8–2048 整数，像素总量不超过 2,097,152。时间使用最多六位小数的非负十进制。CLI 成功后输出单行 JSON，包含源文件摘要、实际使用的每张 PNG 路径与摘要、色彩空间、后端、提交三角形数、原始读回值与最终 PNG 的 SHA-256。源摘要只绑定 SPX，复现时另核对贴图摘要。

用 `"$work/gpu/openspine" mcp` 启动独立的标准输入输出服务。每行一条 JSON-RPC 请求，最大 64 KiB。把以下示例中的路径和摘要换为实际值。

```json
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"openspine_observe_gpu","arguments":{"path":"Fox.spx","output":"Review.png","sourceSha256":"c2b907f5b6106b3bee6cfe81ca032ff3debee82f9f1a6377f24c6748c4744bf4","clip":"-","time":0,"width":600,"height":400}}}
```

## 绘制范围

- Wang CPU 侧通过 SPXR 采样当前皮肤、骨骼、变形、裁剪、绘制顺序和着色。以当前可见几何的边界居中适配视窗，每边至少留 5%。镜头随姿势改变。独立粒子与编辑器界面不在这张图中。
- WangImage 解码相对路径的静态 PNG。最多 16 张，每张不超过 8 MiB 和 2,097,152 像素，合计不超过 32 MiB 编码数据和 32 MiB RGBA8。每帧最多 4096 个三角形。WGDL/v2 使用 Q8 像素坐标和 Q16 UV。整张纹理用带透明度处理的双线性采样，图集子矩形用向内约束的最近邻，避免越界取色。
- Wang 原生硬件接口上传不可变纹理，GPU 光栅化、调色和混合，再同步读回 RGBA8。底色为不透明黑色。默认 Gamma 直接混合。Linear 先在 CPU 将 RGB 转成 8 位线性值，读回后重新编码为 sRGB，Alpha 保持不变。线性模式暗部有 8 位量化误差。WangImage 编码 PNG 后再次解码，逐字节核对像素，成功才原子新建输出。无硬件、资源越界、源摘要过期和目标已存在都返回错误。
- 已在 macOS ARM64 验证 Metal。月狐 406 个纹理三角形的 600 × 400 读回摘要为 `e864aee076db273923cf8983f928c2919b78f3cae2a14409ad335ec5f8025d6b`，CLI 与 MCP 产物逐字节一致。跨设备可能有舍入差异。Windows 请求 D3D12 硬件，尚未验证。其他平台明确拒绝。无 CPU 绘制回退。离屏结果不能证明屏幕刷新率。

定向验收用 `CWANG=0 wang test tools/GpuObservation/Surface.test.wang --strict --native -j 1`。该用例需要硬件，验证红底半透明蓝色网格在 Gamma 和 Linear 下的像素，另覆盖贴图缺失后重新打开、过期摘要、超预算和拒绝覆盖。VM 无原生 GPU，不能用于这项验收。
