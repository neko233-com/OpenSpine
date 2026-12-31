# Vesper · 暮星

[完整战斗原画](../../docs/VesperMaster.png) · [拆件图集](Field.png) · [立绘](Portrait.png) · [角色制作技能](../../.agents/skills/spine-character/SKILL.md)

![左右方向的暮星同时完成蓄力、突刺和收剑](../../docs/VesperDuel.gif)

Vesper is an original duelist. The battle rig and the full-size illustration are independent. Use the source checkout with the desktop editor. Keep each SPX beside its PNG. Enable **Textures**, choose **Animation** and press **Play**. The animated preview samples both strike clips at 60 ms intervals. The readable JSON and atlas files target Spine 4.3. Playback in an external Spine editor or game runtime has not been verified.

## 先看动作

这套示例随源码提供。安装包中的默认样例仍是 Clockwork Bird。在仓库根目录运行以下任一命令。Windows 可以把 openspine 替换为安装目录下的 openspine.exe。

```sh
openspine examples/Vesper/Field.spx
openspine examples/Vesper/Portrait.spx
```

点击 **Textures** 加载纹理，切换到 **Animation**，用 **< Clip** 和 **Clip >** 选片段。拖动时间线或按空格播放。

| 工程 | 片段 | 时长 | 观察点 |
| --- | --- | --- | --- |
| [Field.spx](Field.spx) | GuardLeft、GuardRight | 2 秒 | 髋部下沉时鞋底固定，马尾与衣摆错开换向 |
| Field.spx | StrikeLeft、StrikeRight | 1.2 秒 | 0.30 秒蓄力，0.48 秒剑尖最远，0.78 秒收势，1.20 秒回到起点 |
| [Portrait.spx](Portrait.spx) | Nocturne | 3 秒 | 一张连续网格带动呼吸、头发和燕尾，鞋底保持不动 |

原画和拆件由图像生成工具创作。战斗小人先设计完整姿势，再分件补画和绑定。表情固定，刘海边缘有少量跟随。右向使用根骨水平镜像，发饰和持剑侧也会翻转。游戏里直接切换朝向，避免正负比例跨零混合。如果要求固定惯用手或服装文字朝向，需要替换相应部件。

## 移动端预算

| 工程 | 纹理 | RGBA8 像素字节 | 骨骼 | 可见网格 | 顶点 | 三角形 | 权重影响总数 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Field | 656 × 656 | 1,721,344 | 20 | 8 | 104 | 88 | 134 |
| Portrait | 1024 × 1536 | 6,291,456 | 6 | 1 | 180 | 308 | 227 |

每个网格顶点最多两个影响骨。战斗场景只加载 Field 页。表内仅计算一份 RGBA8 像素和单角色几何数据，不包含 mip、驱动开销、上传副本或解码峰值。未做手机实机帧率、功耗或多实例压力验收。

## 交换数据

- 战斗小人使用 [Field.json](Field.json)、[Field.atlas](Field.atlas) 和 [Field.png](Field.png)。
- 立绘使用 [Portrait.json](Portrait.json)、[Portrait.atlas](Portrait.atlas) 和 [Portrait.png](Portrait.png)。

保留同组文件名和相对位置。两组都是直通透明通道的单页图集。原生编辑始终以 SPX 为准。[交换工具](../../tools/VesperExchange.wang) 为这两份工程设置独立区域名、相对绑定姿势的位移和旋转值。通用 JSON 导出命令无法替代该工具的图集映射。未提供商业编辑器专用的 .spine 工程。

## 复现

使用 [AgentGuide](../../docs/AgentGuide.md) 中的固定工具链和依赖。在仓库根目录运行。下例使用 macOS 上已安装的字体，输出到新目录。两个导出工具都要求新文件名。

```sh
export CWANG=0
mkdir -p build
work=$(mktemp -d build/vesper.XXXXXXXX)
cp "$HOME/Applications/OpenSpine.app/Contents/Resources/fonts/NotoSansSC-Regular.ttf" "$work/font.ttf"
wang test tests/Vesper.test.wang --strict -j 1
wang test tests/Vesper.test.wang --strict --native -j 1
wang build tools/MobileRigAudit.wang -o "$work/audit"
wang build tools/VesperExchange.wang -o "$work/export"
wang build tools/VesperShowcase.wang -o "$work/render"
for name in Field Portrait
do
  "$work/audit/openspine" "examples/Vesper/$name.spx"
  "$work/export/openspine" "$name" "$work"
  cmp "$work/$name.json" "examples/Vesper/$name.json"
  cmp "$work/$name.atlas" "examples/Vesper/$name.atlas"
done
"$work/render/openspine" "$work/font.ttf" "$work/cover.jpg" "$work/duel.gif"
```

[展示工具](../../tools/VesperShowcase.wang) 用 OpenSpine 实际姿势、网格、图集裁切与 WangImage 渲染。封面中 Nocturne 取 0.74 秒，左右突刺均取 0.48 秒。GIF 为 500 × 208、20 帧，每帧 60 毫秒，逐帧解码后核对索引、时间和量化后的像素。运行后可删除本次生成的临时目录。
