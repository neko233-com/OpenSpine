# Gamma 和 Linear 怎么选

**默认 Gamma。** 先问最终游戏在哪里合成这一层。要复现已上线的老项目、定稿的 UI 和原有混色，选与它相同的模式。新做动态光、半透明烟雾和粒子，且引擎在场景里使用线性光混合时，优先 Linear。一个游戏可以在场景和最后的 UI 合成阶段使用不同目标，按素材实际落点匹配。

**左侧 Gamma，右侧 Linear**。同一张原画、同一时刻、同一组粒子。默认关闭附加光照。观察翅尖、尾部流星和画面边缘的微光。打开[原尺寸对照](Atelier/GammaLinear.png)查看。

![星龙在 800 ms 的两种工作空间](Atelier/GammaLinear.png)

| 制作任务 | 起点 | 审片时看哪里 |
| --- | --- | --- |
| 旧版战斗角色、像素画、已定稿的卡面 | Gamma | 和原游戏逐像素比对半透明边缘与旧关键帧 |
| 叠在场景上的 2D 精灵、法术、受光角色 | Linear | 逆光的边、白色粒子叠加、暗背景渐变 |
| 技能按钮、HUD、抽卡揭晓 | 匹配最终 UI 合成通道 | 在同样的背景上比较半透明蒙层，确认后处理顺序 |
| 预渲染过场、GIF 和截图 | 匹配原工程 | 输出仍是显示用 RGB。检查播放器或页面是否又做了颜色变换 |
| 深度、法线、查找表数值和区域 ID | 两种模式都按数据读 | 线性数值不经过 sRGB 解码，ID 蒙版用最近点且关闭 mipmaps |

## 动手比较

桌面编辑器第二排右侧显示工程当前的 **Gamma** 或 **Linear**。停止播放并结束拖动后点击切换，支持撤销、重做和保存。编辑器界面本身不随场景一起变色。旧 SPX 缺省为 Gamma。只有 Linear 使用 [SPX/32](SPX.md)，交给旧读取器前应检查其版本。

```sh
export CWANG=0
sh tools/Atelier.sh auto examples/Atelier/Wyrm.png build/dragon examples/Atelier/Nova.opfx --space linear --spine43
sh tools/Atelier.sh web build/dragon
```

打开终端打印的本机地址。暂停在 800 ms，在原色、光照、深度和赛璐璐之间切换。再分别切换 Gamma 与 Linear。深度模式应完全相同。复位会恢复工程选项。Web 切换仅用于试镜，保存工程用桌面按钮或下面的命令。每次生成都会输出两种模式并排的 `GammaLinear.png`。

```sh
export CWANG=0
wang build src/Main.wang -o build/color-cli
app=build/color-cli/openspine
"$app" inspect build/dragon/Creature.spx
"$app" set-color-space build/dragon/Creature.spx build/dragon/Gamma.spx gamma
"$app" export-runtime build/dragon/Gamma.spx build/dragon/Gamma.spxr
"$app" export-resources build/dragon/Gamma.spx build/dragon/Gamma.json
sh tools/FxEditor.sh gif examples/Atelier/Nova.opfx build/nova.gif --space linear
sh tools/Stage.sh examples/Starfall/Reveal.json examples/Vesper build/reveal.gif --space linear
```

所有输出均选新路径。换模式时保留相同的相对资源目录。命令不复制贴图，也不更新旧预览和运行时包。普通 `export-resources` 输出运行时骨架清单。Atelier 另在 `Resources.json` 登记深度、蒙版和粒子角色。Spine 4.3 交换文件不携带 OpenSpine 工作空间，交接时附清单与对照图。

## 为什么同一束光看起来不同

本项目采用 SDR 和 sRGB 原色。Gamma 直接对编码后的颜色值做乘色、插值和叠加。Linear 先将颜色还原为相对光强，计算后再编码。sRGB 的暗部是线性段，其余部分为幂函数。实现采用分段公式，详见 [W3C sRGB 转换](https://www.w3.org/TR/css-color-4/#color-conversion-code) 与 [Wang 实现](../runtime/src/ColorSpace.wang)。

以不透明黑底上的白色为例。令 Alpha 为 128/255，普通覆盖的输出在 Gamma 下为 128，在 Linear 下约为 188。**Alpha 仍为 128/255**。同一个 128 作为颜色采样后约为 0.216，作为深度则约为 0.502。切换到 Linear 后应先观察，再调粒子的透明度与峰值，避免用全局曝光补偿局部过亮。

| 资源或参数 | 存储与采样 |
| --- | --- |
| Atlas.png、RGB 染色、粒子首尾色、光源色 | sRGB 编码，Linear 路径解码一次 |
| 覆盖率、透明度、粒子生命周期 | 直接作为标量 |
| Depth.png、Mask.png | 数值数据。深度白近黑远，蒙版 RGB 是离散标签 |
| Frame800.png、预览、网页画布 | 已经编码的显示颜色，浏览器仅呈现 Wang 产生的像素 |

CPU 路径在 RGBA8 目标上绘制。线性混色使用 16 位查表中间值，写回时量化，连续多层结果可能和 FP16 渲染目标略有差异。项目不做 ICC 自动转换、P3、HDR、曝光补偿或色调映射。广色域原画应先在创作流程里转到 sRGB。普通图片格式转换只负责转码。

## 对接游戏引擎

1. 读取资源清单的 `workingSpace`、`textureEncoding`、`tintEncoding` 和 `alphaMode`。旧清单没有这些字段时按 Gamma、sRGB、直通 Alpha 处理。用 `Rig.WorkingSpace()` 复核实际 SPXR，确保同一版本。
2. 原生运行时提供直通 Alpha 的表面数据。需要向着色器上传工作空间颜色时调用 `rig.WorkingTint(surface)`，返回四个浮点值。若宿主材质系统已经把颜色属性从 sRGB 解码，就用原始 Surface 色值交给它。避免两次转换。
3. 线性管线对颜色纹理启用 sRGB 采样，对数据纹理关闭。光照与混合在线性目标内完成。让输出端做一次显示编码。若使用浮点中间帧，留给最后一次输出。已有硬件转换时避免重复手写幂函数。参考 [Microsoft 图形管线颜色转换](https://learn.microsoft.com/en-us/windows/win32/direct3ddxgi/converting-data-color-space)。
4. 普通直通 Alpha 混合的 RGB 使用 SrcAlpha 与 OneMinusSrcAlpha。预乘管线先在工作空间乘一次 Alpha，再使用 One 与 OneMinusSrcAlpha。若还要正确保存目标 Alpha，其源因子为 One。做 mipmaps 先在工作空间按覆盖率加权，独立过滤 Alpha，直通存储再还原。可复用 `Color.Space.Reduce2x2`。图集按区域处理，留足边距。
5. 若引擎主场景是 Linear，部分 UI 需要匹配既有 Gamma 效果，可先在独立的编码值目标内合成整层，再把结果作为 sRGB 颜色进入主场景。只切一个纹理的 sRGB 开关无法改变整层的透明混合顺序。

| 宿主 | 操作 |
| --- | --- |
| Unity | Edit → Project Settings → Player → Other Settings → Rendering → Color Space。颜色纹理勾选 sRGB，深度和蒙版取消 sRGB。见 [Unity 项目设置](https://docs.unity3d.com/6000.0/Documentation/Manual/LinearRendering-LinearOrGammaWorkflow.html) 和 [纹理设置](https://docs.unity.cn/Manual/LinearRendering-LinearTextures.html)。 |
| Unreal Engine | 颜色纹理启用 sRGB，数值贴图关闭。校准时用无光照材质，隔离曝光与后处理。见 [Epic 纹理属性](https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-properties?application_version=4.27)。 |
| Godot 4 | 自定义 Shader 的颜色采样器声明 `uniform sampler2D atlas : source_color;`，深度采样器保持 `uniform sampler2D depth_map;`。分别测试 HDR 2D 开关。见 [Godot 着色语言](https://docs.godotengine.org/en/stable/tutorials/shaders/shader_reference/shading_language.html#using-source-color)。 |
| BlackEngine 或自研 Wang 渲染器 | 以 `WorkingSpace()` 选择渲染路径。在只返回 UNORM 样本的目标上，Linear 颜色用 `Color.Decode`，输出用 `Color.Encode`。检查纹理打包器是否已做线性光过滤。后处理 gamma 滑杆不能恢复早先在错误空间做的混合。 |

### BlackEngine 回放

[实际对照步骤](SpineDelivery.md)使用 BlackEngine 的 Spine 加载器和 PBR 颜色转换。标准骨架没有 OpenSpine 的工程色彩开关。宿主自行选合成空间。普通骨架的两种模式复用原画，烘焙粒子的 `Fx.png` 会随着工作空间改变，须与该次导出的附件、裁切和图集一起替换。贴图始终保存 sRGB 颜色与直通 Alpha。

## 三张图校准

用未压缩、无 mipmaps、1:1 最近点采样。先关曝光、后处理和屏幕滤镜。取左上为原点，像素坐标从 0 开始。采样纹理时取像素中心。

1. [Color.png](../examples/ColorSpace/Color.png) 上半是灰阶，下半是白色透明度渐变。取 (128, 16)，线性着色器读到约 0.216，最终屏幕应回到 128。取 (128, 48)，Alpha 应约为 0.502。
2. [Data.png](../examples/ColorSpace/Data.png) 的 (128, 16) 直接读 0.502。若读到约 0.216，检查采样器的 sRGB 选项。
3. 将 Color.png 下半部分放到纯黑不透明底上，和 [OverBlack.png](../examples/ColorSpace/OverBlack.png) 比对。上半对应 Gamma，下半对应 Linear。若只在透明边出现暗线，检查 Alpha 预乘、透明区颜色和 mipmap 边距。

![上半 Gamma，下半 Linear](../examples/ColorSpace/OverBlack.png)

可复现校准图和 256 级读回检查。引擎接入说明供宿主配置与验收，本仓库不安装这些引擎或更改外部项目。

```sh
export CWANG=0
mkdir -p build/chart
wang build tools/ColorChart.wang -o build/color-chart
PATH=/nonexistent build/color-chart/openspine build/chart
```
