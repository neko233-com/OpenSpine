# 把 Atelier 角色交给游戏

动画师继续制作时，请先看[兼容导出 .spine 工程](SpineProject.md)。本页只讲游戏运行时。

日常角色直接用原画。默认不打额外的光，也不要求游戏接入自定义 Shader。用普通带透明度的骨骼材质，先检查原画轮廓、贴图边缘和动作。只有游戏确实需要昼夜切换、受击描边或场景光源时，才由宿主选配材质。

![星龙导出后的二进制网格回放，含前后层附件](Atelier/Spine43.gif)

这段回放采自下方星龙示例。BlackEngine 分别读取 JSON 和二进制，OpenSpine 用二进制求值后的三角形绘制。背景用于审片，游戏可换自己的背景。动图经过调色板量化，查透明度请看原始 PNG。

## 从一张图开始

在源码根目录用[已核对的 Wang](AgentGuide.md)。下列命令只写新目录。项目留在 `build/dragon`，游戏目录不需要源图、深度图、预览或发射器文件。

```sh
export CWANG=0
sh tools/Atelier.sh auto examples/Atelier/Wyrm.png build/dragon examples/Atelier/Nova.opfx --spine43-fx
sh tools/Spine43.sh build/dragon build/dragon-game skel --bake-fx
```

第一条生成可修改的工程和两种交换骨架。只想要普通角色时，第一条改用 `--spine43`，第二条省去 `--bake-fx`。已有 Atelier 工程只需运行第二条。修改 `Particles.opfx` 后重新发布到新目录即可，角色不用重新拆分。发布保留 `Creature.spx` 和原图集。

| 游戏读取什么 | 发布参数 | 一起交付 |
| --- | --- | --- |
| JSON，方便调试 | `json` | Creature.json、Creature.atlas、Atlas.png |
| 二进制字节资源 | `bytes` | Creature.bytes、Creature.atlas、Atlas.png |
| BlackEngine 的文件加载入口 | `skel` | Creature.skel、Creature.atlas、Atlas.png |
| 上述任一格式带粒子 | 追加 `--bake-fx` | 再带同次生成的 Fx.png |

把文件放在同一目录，区分大小写。按 Spine 4.3 加载，播放 `Idle`，开启循环。BlackEngine 的 `Runtime.Load` 识别 .skel 和 .json。直接传内存可用 `Runtime.Parse(data,"skel",atlasText)` 读取 .bytes。这个发布脚本的 .skel 和 .bytes 内容相同，都只含骨架主体。通用 CLI 的 .skel 另带 OpenSpine 往返扩展，交换时用 CLI 的 .bytes 或上述脚本。制作源文件保留 SPX。有关目标运行时的数据版本和文件类型见 [Spine 导出手册](https://esotericsoftware.com/spine-export)和[运行时资源说明](https://en.esotericsoftware.com/spine-cpp)。

这是 Atelier 单页网格导出器。支持骨骼、绑定网格、裁切和本地变换关键帧，导出时转换到相对绑定姿势。需要在片尾留一个关键帧。多皮肤、约束、变形或染色等超出这个脚本的范围。一般 SPX 工程另见 [CLI](../README.md)，须按实际数据检查兼容子集。带多皮肤、权重变形和约束的导入数据见 [4.3 交换手册](SpineProject.md)。

## 粒子怎么选

- **要跟随武器、碰撞或动态改变密度**，选普通版，游戏单独驱动原生发射器。发射初值按实例缓存。移动端先用步长 2 或 4，对比同编号粒子轨迹和技能提示。保留源 .opfx 便于修改。
- **要在普通 Spine 播放器里一次播完**，用烘焙版。两秒单动作、固定原点、无根运动。前后景分别在 `FxFront` 和 `FxBehind` 插槽，空帧隐藏，角色骨架连续运动，粒子按 20 fps 切换。运行时不要再叠原生粒子。调整源文件后重新生成整套交付，不能单换贴图。
- **移动端限制纹理时**，优先普通版。星龙原图集解码占 1.28 MB。Gamma 烘焙版另加 2016 × 757 的 RGBA8 图集，约 6.10 MB，最多同时增加两个四边形和两次切页。数字未计 mipmap、驱动和中间缓冲。只在目标机确认过显存和填充后才批量使用。

烘焙按 480 × 216 构图，在黑白两种底色上求值，按工作空间做 2 × 2 过滤，拟合直通 Alpha。逐帧裁去透明区，做一像素边缘扩色，在一张宽 2016、高至多 1024 的页内排列。超页或超过 512 个同时在池中的粒子会停止导出。普通透明混合无法在任意背景上精确还原加色和滤色，亮底上尤其明显。对细丝、文字和大幅放大镜头应单独审查。颜色图为 sRGB，Alpha 独立，`pma: false`。宿主应匹配[工程使用的 Gamma 或 Linear](ColorSpace.md)。

## 用 BlackEngine 复查

```sh
export CWANG=0
# BE_WANG 指向独立且已核对的 BlackEngine Wang 1.0.10 macOS arm64 编译器
sh tools/VerifyBlackEngine.sh ../BlackEngine build/dragon build/dragon-review
cmp build/dragon-review/Replay.gif docs/Atelier/Spine43.gif
```

该检查针对第一步生成的完整目录，需同时有 SPX、JSON、.bytes 和图集。第二次生成加 `--space linear`，指定新的工程与回放目录。对比两份 Frame801.png。固定在每个附件持有区间内 1 ms 取样，避开浮点边界。

- [验证脚本](../tools/VerifyBlackEngine.sh) 从本地 BlackEngine 的 07ac032d 读取 Runtime、Equipment 和 PBR 模块。使用其独立 v2 锁中的 Spine2D c7a61577 与 wang-json e0625eab。引擎模块使用小写别名，OpenSpine 的 Wang 1.1.0 会拒绝。在 Apple ARM64 上显式提供 1.0.10 编译器，脚本核对 SHA-256，依赖须能按锁解析。OpenSpine 端仍用锁定的 1.1.0 与 v3 锁。两端均用 CWANG=0，未改引擎仓库。
- [引擎端](../tools/blackengine/Probe.wang) 比较 40 帧的插槽、页号、顶点、UV 和索引。[回放端](../tools/EngineReplay.wang) 用原始 SPX 核对世界位置和图集 UV，用 WangImage 读取贴图并逐帧回读 GIF。星龙 Gamma 和 Linear 各检查 256 个色阶和 8192 个半透明样点。Gamma 按编码值计算，Linear 调用 BlackEngine PBR 的分段 sRGB 转换，分别要求精确相等和最多相差一个码值。白色以 128 Alpha 叠在黑色上应得到 128 和 188。
- 这是 CPU 运行时对照。BlackEngine 的 GPU 材质、屏幕扫描率和移动真机另行验收。独立窗口测试见[粒子基准](../examples/Atelier/README.md#复验和预算)。
