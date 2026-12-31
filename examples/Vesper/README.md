# Vesper · 暮星

[完整战斗原画](../../docs/VesperMaster.png) · [拆件图集](Field.png) · [立绘](Portrait.png) · [角色制作技能](../../.agents/skills/spine-character/SKILL.md)

| 单图自动绑定 · 11 个网格 | 补画后精修 · 19 个网格 |
| :---: | :---: |
| ![原画自动生成的左右跳斩](../../docs/VesperDraft.gif) | ![独立分件后左右跳斩](../../docs/VesperSkill.gif) |

[观看全部六组双向动图](../../README-CN.md#暮星的六组战斗动作)

Vesper is an original duelist. The battle rig and the full-size illustration are independent. Use the source checkout with the desktop editor. Keep each SPX beside its PNG. Enable **Textures**, choose **Animation** and press **Play**. The two previews compare the same jumping slash using a single illustration and separately painted parts. The readable JSON and atlas files target Spine 4.3. Playback in an external Spine editor or game runtime has not been verified.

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
| Field.spx | MoveLeft、MoveRight | 0.8 秒 | 0.20 和 0.60 秒交换支撑脚。原地循环，位移交给游戏控制 |
| Field.spx | HitLeft、HitRight | 0.6 秒 | 0.10 秒后仰，手臂滞后，再恢复防御 |
| Field.spx | SkillLeft、SkillRight | 1.62 秒 | 0.36 秒蓄力，0.54 秒腾空，0.81 秒落地 |
| Field.spx | DeathLeft、DeathRight | 1.44 秒 | 倒地后小幅回弹，1.08 秒起保持末姿。游戏中单次播放，GIF 循环展示 |
| [Portrait.spx](Portrait.spx) | Nocturne | 3 秒 | 一张连续网格带动呼吸、头发和燕尾，鞋底保持不动 |

原画和拆件由图像生成工具创作。战斗小人先设计完整姿势，再分件补画和绑定。表情固定，刘海边缘有少量跟随。右向使用根骨水平镜像，发饰和持剑侧也会翻转。游戏里直接切换朝向，避免正负比例跨零混合。如果要求固定惯用手或服装文字朝向，需要替换相应部件。

## 移动端预算

| 工程 | 纹理 | RGBA8 像素字节 | 骨骼 | 可见网格 | 顶点 | 三角形 | 权重影响总数 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| VesperMaster 单图 | 627 × 627 | 1,572,516 | 24 | 11 | 99 | 84 | 152 |
| Field 精修 | 656 × 656 | 1,721,344 | 24 | 19 | 126 | 88 | 168 |
| Portrait | 1024 × 1536 | 6,291,456 | 6 | 1 | 180 | 308 | 227 |

每个网格顶点最多两个影响骨。战斗场景只加载 Field 页。表内仅计算一份 RGBA8 像素和单角色几何数据，不包含 mip、驱动开销、上传副本或解码峰值。未做手机实机帧率、功耗或多实例压力验收。

## 交换数据

- 战斗小人使用 [Field.json](Field.json)、[Field.atlas](Field.atlas) 和 [Field.png](Field.png)。
- 立绘使用 [Portrait.json](Portrait.json)、[Portrait.atlas](Portrait.atlas) 和 [Portrait.png](Portrait.png)。

保留同组文件名和相对位置。两组都是直通透明通道的单页图集。原生编辑始终以 SPX 为准。[交换工具](../../tools/VesperExchange.wang) 为这两份工程设置独立区域名、相对绑定姿势的位移和旋转值。通用 JSON 导出命令无法替代该工具的图集映射。未提供商业编辑器专用的 .spine 工程。

## 从原画生成

使用 [AgentGuide](../../docs/AgentGuide.md) 核验过的 Wang 和仓库锁文件。将编译器放在 PATH 首位或设置 OPENSPINE_WANG。在仓库根目录运行，使用新目录。

```sh
CWANG=0 sh tools/BuildBattle.sh docs/VesperMaster.png build/draft
CWANG=0 sh tools/BuildBattle.sh examples/Vesper/Field.png build/duelist --vesper
```

第一条接受朝左、透明底的全身战斗小人 PNG。它按透明边界和脚底位置建立连续网格，只使用已有像素，适合测试动作节奏。输入要求和调整方法见[单图战斗流程](../../.agents/skills/spine-character/references/battle.md)。第二条只接受暮星已补画的分件页，核验图集后，把 8 块画材切为 19 个网格。两条命令均输出 Field.spx、Field.png、Field.json、Field.atlas、Audit.txt、Review.jpg 和六张 GIF。运行时无需打包审片文件。

Windows 可用 PowerShell 依次运行相同的 Wang 工具。以下为单图示例，使用已核验的 Windows Wang 编译器。此路径尚未在 Windows 运行。

```powershell
$ErrorActionPreference = 'Stop'
$env:CWANG = '0'
$out = 'build/battle-draft'
New-Item -ItemType Directory -Path $out | Out-Null
foreach ($tool in 'BuildBattle','MobileRigAudit','VesperExchange','VesperShowcase') {
    wang build "tools/$tool.wang" -o "$out/$tool"
    if ($LASTEXITCODE) { throw $tool }
}
& "$out/BuildBattle/openspine.exe" docs/VesperMaster.png $out
if ($LASTEXITCODE) { throw 'rig' }
& "$out/MobileRigAudit/openspine.exe" "$out/Field.spx" --battle | Tee-Object "$out/Audit.txt"
if ($LASTEXITCODE) { throw 'audit' }
& "$out/VesperExchange/openspine.exe" Field $out $out
if ($LASTEXITCODE) { throw 'exchange' }
& "$out/VesperShowcase/openspine.exe" $out $out
if ($LASTEXITCODE) { throw 'preview' }
```

## 复核工程和动图

```sh
export CWANG=0
wang test tests/Vesper.test.wang --strict -j 1
wang test tests/Vesper.test.wang --strict --native -j 1
for ext in spx png json atlas; do
  cmp "build/duelist/Field.$ext" "examples/Vesper/Field.$ext"
done
for action in Guard Move Hit Skill Death; do
  cmp "build/duelist/$action.gif" "docs/Vesper$action.gif"
done
cmp build/duelist/Strike.gif docs/VesperDuel.gif
cmp build/draft/Skill.gif docs/VesperDraft.gif
```

[展示工具](../../tools/VesperShowcase.wang) 用真实骨骼、网格和图集裁切渲染两侧。动图 500 × 208，待机、移动、攻击、受击各 20 帧，间隔依次为 100、40、60、30 毫秒。技能和死亡各 18 帧，间隔为 90、80 毫秒。写出前用 WangImage 逐帧解码核对时间、索引与量化像素。命令 `VesperShowcase/openspine examples/Vesper 新建的空目录 字体路径` 可额外生成封面，字体为固定版本 NotoSansSC-Regular.ttf。封面取立绘 0.74 秒和左右突刺 0.48 秒。
