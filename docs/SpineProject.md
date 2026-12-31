# 把动画交给 Spine 动画师

交付 **同一目录中的 `.spine` 和 `images/`**。双击工程，在动画模式循环播放 `Idle`，可调整骨骼、网格和插槽时间轴。移动工程时连同图片文件夹一起移动。保留 OpenSpine 的 SPX、原画和发射器参数，以便重新拆件、改曲线或重做粒子。

## 从原画导出

在仓库根目录使用[已核对的 Wang](AgentGuide.md)。脚本只创建新目录。示例需要已安装、已授权且可运行 **Spine Professional 4.2.43** 的机器。本机的启动器和实际编辑器版本不同，脚本用 `-u 4.2.43` 指定后者。可以把 `SPINE_EDITOR` 设为另一个受信任的官方可执行文件绝对路径。当前验证环境为 macOS ARM64。

```sh
export CWANG=0
export OPENSPINE_WANG="$PWD/build/stock-mac/wang"
sh tools/Atelier.sh auto examples/Atelier/Wyrm.png build/dragon examples/Atelier/Nova.opfx --spine-fx
```

打开 `build/dragon/Spine/Creature.spine`。星龙含 8 根骨骼、7 个网格和两个特效插槽，共 79 张散图。不带特效时改用 `--spine`，月狐示例有 10 根骨骼和 9 张散图。

已有 Atelier 目录时可以跳过拆件。每次生成选择新目录，避免覆盖动画师已有的手工修改。

```sh
sh tools/SpineProject.sh build/dragon build/dragon-editor --bake-fx
sh tools/SpineProject.sh build/dragon build/dragon-clean
sh tools/SpineProject.sh examples/ClockworkBird.spx build/rig-only
```

前两条输出 `Creature.spine`。第三条仅交接骨骼和动画，输出 `Project.spine`，没有贴图。脚本不修改输入工程，也不向已有的官方项目追加骨架。纯骨架输入限 SPX/1 的局部位移和旋转关键帧，可选 Linear 工作空间。支持的 Atelier 输入为单页、未旋转、未裁边的方形规则网格拓扑，网格覆盖的原画可为任意长宽比。骨骼、动画和输出图片名使用 ASCII 字母、数字、下划线或短横线，最长 64 字节。要求单根骨架、60 fps 整帧关键帧和片尾关键帧。多皮肤、变形轨、约束、自定义曲线、任意已有工程合并仍未覆盖。

## 没有安装官方编辑器

```sh
sh tools/SpineProject.sh --prepare build/dragon build/import --bake-fx
```

此模式只生成 `Creature.json` 和 `images/`，全部由 Wang 完成。在有授权的机器上选择 [Import Data](https://esotericsoftware.com/spine-import)，选中 JSON，按比例 1 导入新工程，确认图片目录后另存。这里的 JSON 面向编辑器。游戏端的 [4.3 JSON、bytes、skel 和图集](SpineDelivery.md) 另行生成。

## 在 Spine 里调粒子

1. 在源工程改 `Particles.opfx` 的发射时机、速度与寿命。先检查角色动作和特效主峰的关系。
2. 用 `--bake-fx` 把两秒单动作采样为每秒 20 帧。要求根骨骼静止于原点。前后景分开裁透明边，以两倍显示比例放置半分辨率贴图。工程帧率为 60，每隔三帧切一次附件。
3. 在 `FxBehind` 和 `FxFront` 插槽拖动、复制或删除附件关键帧。无粒子的帧保持隐藏。骨骼仍可独立打关键帧。用一深一浅两个背景检查半透明边缘。加色或滤色转普通 Alpha 有近似误差。

播放成品无需额外粒子系统、灯光或自定义 Shader。换武器后需要重新跟随发射点、修改分布或调整随机种子时回到源工程。移动端先检查透明覆盖和纹理占用，按实际游戏图集核算显存。

## 从矢量曲线生成可动网格

![月蛾的双翼及尾翼](Atelier/Luna.gif)

```sh
sh tools/SpineProject.sh examples/Vector/Luna.spx build/luna --vector examples/Vector/Luna.svg 3
"$OPENSPINE_WANG" build src/Main.wang -o build/vector-cli
build/vector-cli/openspine export-vector examples/Vector/Luna.spx examples/Vector/Luna.svg build/detail.svg Idle 0.5 16
build/vector-cli/openspine export-vector examples/Vector/Luna.spx examples/Vector/Luna.svg build/frame.png Idle 0.5 2
```

- **继续调动作**。在 [Luna.spx](../examples/Vector/Luna.spx) 修改关键帧。SVG 的原点在左上角，中心对应骨架世界原点。每个路径在绑定姿势下绘制。`data-bone` 指定骨骼。连续同骨骼的路径按绘制顺序合并，第一条路径的 ID 为附件名。三倍重绘得到五张透明图片和五个四顶点网格，网格世界尺寸保持不变。检查绑定姿势没有超出画布，防止裁去边缘。
- **继续调轮廓**。编辑 [Luna.svg](../examples/Vector/Luna.svg)。支持 [SVG 闭合路径](https://www.w3.org/TR/SVG/latest/paths.html) 的 M、L、H、V、Q、C、Z 及小写相对指令。使用 `viewBox="0 0 W H"`、十六进制六位填色、填充透明度、非零或奇偶填充。数值限普通十进制。先把描边转轮廓、展开变换。拒绝脚本、外部引用、位图、渐变、文字及未知属性。输入最多 128 KiB、128 路径、4096 条命令。
- **取单帧**。CLI 的最后三个参数依次为动作、秒、整数倍率 1 到 64。绑定姿势用 `- 0`。MCP 工具 `openspine_export_vector` 对应 `path, art, output, clip, time, scale`。单帧可包含无绑定的静态路径。SVG 保留曲线，取样后的文件不重复绑定骨骼。PNG 从曲线重绘，最长边 4096，总像素不超过 4194304。默认 Gamma，选择 Linear 时在工作空间内混色。
- **准备双眼渲染**。运行时 `ParseVector` 解析一次并复用，`Rig.SampleVector(doc, clip, seconds, leftDensity, rightDensity)` 以较高的每单位投影像素密度细分贝塞尔曲线。两眼共享同一份有向轮廓，宿主按图层顺序及填充规则绘制。误差目标为 0.25 投影像素，密度限 (0, 256]，总边数限 16384。超预算返回错误。手机和头显上应缓存可复用的轮廓，避免每帧软件重绘全画布。尚未接入 PICO 或 Vision Pro 实机。

SVG 源曲线可重新细分，Spine 内的图片有固定分辨率。放大检查时优先查看 SVG，透明边缘看 PNG。README 动图由 [LunaPreview.wang](../tools/LunaPreview.wang) 从原始曲线和骨架绘制，含审片底色，共 40 帧，每帧 50 毫秒。它展示源动画，未采集官方窗口。

## 导出验收

Wang 在无工具搜索路径下进行建模、网格重排、分图、PNG 回读比对、JSON 生成与结构验证。使用[官方命令行](https://esotericsoftware.com/spine-command-line-interface)导入新项目，再启动一次编辑器只导出 JSON。未调用其图像、视频、图集打包或解包功能。日志可能含本地授权信息，只保留在临时目录。出现导入警告或回读不一致时停止发布。

[校验器](../tools/CheckSpineProject.wang)检查相对图片路径、骨骼层级、槽位、附件、UV、三角形、网格边、权重和时间轴。允许官方重排三角形、按权重排序影响骨骼及导出小数舍入。回读是工程数据级检查，最终合成仍需动画师复核。变更导出器时还要检查目标已存在、失效符号链接、编辑器缺失、错误绑定和尺寸超限。仅在本次新建的测试目录中验证。
