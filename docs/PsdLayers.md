# 从 PSD 图层创建可编辑 SPX

需要在导入后继续修改原始 PSD 时，请用[关联导入与增量拆层](PsdSync.md)。以下命令适合独立编辑生成的 PNG。

使用当前源码构建的 OpenSpine。先保留原始 PSD，准备一个尚不存在的输出目录名。父目录必须可写。

```sh
export CWANG=0
wang build src/EditorMain.wang -o build/psd-cli
cli=build/psd-cli/openspine
"$cli" import-psd-layers Character.psd build/Character
"$cli" build/Character/Project.spx
```

MCP 用 `openspine_import_psd_layers`，参数 `path` 指向 PSD，`output` 指向新目录。旧命令 `import-psd` 继续按元数据创建带外部贴图引用的 SPX。`convert-image` 处理受支持的合成图。

## 直接生成网格

在命令末尾加每层的顶点预算，例如 `openspine import-psd-layers Character.psd build/Rig 128`。MCP 对应可选整数 `budget`。预算为 16–1024，最多 32 个网格，合计不超过 8192 个顶点。每个像素层从有效 Alpha 生成网格，绑定独立骨骼。纯色不透明层可用。透明度没有有效覆盖时先检查蒙版。打开 `Project.spx` 后检查重叠、枢轴和关节权重，按需[补权或增加形变](AgentModeling.md)。

## 可以编辑哪些内容

- `Project.spx` 和 `layer_<id>.png` 一起移动。默认每个非空像素层生成一个区域附件。文件名按 `lyid` 生成，缺失时用图层记录序号。重名图层仍可有不同 ID。重复 ID 拒绝导入。
- SPX 原点在 PSD 画布左下角。区域位置为图层包围盒中心，允许负坐标。底层先画。文件夹名按路径加入图层名称，Unicode 名优先。隐藏图层仍有 PNG，在 SPX 以默认空附件组保留，切换该组的附件即可显示。
- 默认 Gamma。RGB 直接来自图层，透明度通道保留直通 Alpha。图层整体不透明度作为可编辑的 SPX Tint 保存。简单用户蒙版按坐标与默认覆盖率合并到 PNG 的 Alpha，停用蒙版不生效。蒙版本身、文件夹层级、ICC 配置文件和 Photoshop 编辑历史不写入 SPX。若需转换颜色，请在作者工具中先转为目标 sRGB。
- 要单独生成某层的网格，按[建模手册](AgentModeling.md)用该层的 PNG 运行 `generate-mesh`。该命令生成独立工程。Spine 4.3 交换只适用于已支持的 SPX 内容，无法重建原始 PSD。

## 输入与安全边界

按 [Adobe Photoshop 文件格式规范](https://www.adobe.com/devnet-apps/photoshop/fileformatashtml/)解析 PSD v1、8 位 RGB、3 或 4 个合成通道。图层支持原始平面、RLE、ZIP 和带预测的 ZIP。RLE 通过锁定 WangImage 的单通道灰度 PSD 接口复用 PackBits，ZIP 用锁定 Wang Deflate。PNG 输出由 WangImage 编码并逐像素回读。

| 项目 | 限制 |
| --- | --- |
| PSD 文件 | 最多 8 MiB，最多 2048 条图层记录，256 个非空像素层，32 级组 |
| 合成图 | 最多 4,194,304 像素，ZIP 合成数据解压后最多 8 MiB |
| 单个图层或蒙版 | 每边最多 16,384，面积最多 2,090,000 像素，单张 PNG 最多 8 MiB |
| 工作量 | 图层和蒙版总计最多 8,388,608 像素。包含组路径的 SPX 名称最多 128 个 UTF-8 字节 |

只支持普通混合、完全不透明的普通组或穿透组和基础 20 字节用户蒙版。请在副本上预先栅格化文字、智能对象、调整层、效果和剪贴组。拒绝不支持的扩展、注释、全局蒙版、自定义混合范围、PSB、损坏的行表和截断文件。测试材料为合成 PSD，尚未覆盖各家绘图软件的实际导出差异。

导入程序独占创建新目录，逐文件原子新建，最后写入 `Project.spx`。消费方请以该文件出现为提交完成标志。整个目录的内容可能在导入期间可见。正常失败只尝试移除本次新建的文件和空目录。意外中断可能留下没有工程文件的目录，重试前请换用新目录。
