# 多张散图合并与增量发布

在桌面 **Export** 面板打开 **Pack**，选择最长边并点 **Apply settings**。命令行可以为多个工程指定不同的图集尺寸，自动发布到游戏资产目录。请先在工作根目录中准备好目标文件夹，每个工程使用独立的输出前缀。

```sh
export CWANG=0
openspine configure-export Art/Hero.spx packed-2048 binary ../Game/Assets/Hero json ../Preview/Hero
openspine configure-export Art/Pet.spx packed-1024 both ../Game/Assets/Pet
openspine export-now Art/Hero.spx
openspine watch-exports 200 Art/Hero.spx Art/Pet.spx
```

`packed` 等同于 `packed-2048`。可选边长为 512、1024、2048、4096 和 8192 像素。边长是上限，实际页宽和页高裁至内容和挤出边缘。用 `openspine configure-export Art/Hero.spx pack-off` 可恢复[逐图输出](HotAtlas.md)，保留已有目标和格式。详见[配置文件及 MCP](HotConfig.md)。

## 验收一次改图

1. 在 `Hero.spx` 中给区域附件或网格指定项目相对路径，例如 `Images/Body.png` 和 `Images/Wing.png`。引擎从 `Hero.atlas` 获取各区域的实际页名和坐标。
2. 保持图片尺寸，修改其中一张原画。观察[发布回执](HotPublish.md)。骨架、区域、其他页面均未变化时，只有像素发生变化的页需要改写。修改骨骼或动画也无需重写未变的 PNG。
3. 在[BlackEngine 预览](EngineReload.md)中同时订阅两个前缀，确认 Hero 刷新时 Pet 仍使用自己的版本。游戏应在同一版本的文件全部就绪后切换，避免读到新页搭配旧坐标。区域增删、图片尺寸或裁切变化可能改变页号。

原始 SPX、GUID、骨骼、网格、权重和关键帧保持不变。合并仅影响导出副本。未被附件引用的目录条目不参与打包。换装部件即使当前不可见也会打包。

## 像素和区域约定

- 保留原始路径和子目录。共享同一 PNG 及相同裁切框的附件共用像素。不同的裁切、旋转或还原参数通过避开同名文件的 `openspine-frame-N.png` 别名区分。别名是区域名。
- 源图左上角为像素坐标原点。对已有 SPX 矩形，只复制物理裁切区域并平移。保留原始宽高、左下偏移、旋转角。90° 和 270° 的图集区域尺寸仍按未旋转方向记录。不会缩放或重新旋转原画。
- 使用直通 Alpha、线性纹理过滤和边界钳制。每边向外复制两像素，包括角点和透明像素下的 RGB。接近页宽或页高时沿该轴缩减留边，该轴放不下相邻图块。区域坐标始终排除挤出边。若引擎自行生成多级渐远纹理，深层采样可能越过两像素，需单独实测。
- 按 PNG 内容摘要共享解码结果。不同路径仍保留独立的区域名和排版位置。每种内容在一次合图中最多解码一次，最后一个图块复制结束即可释放解码缓冲。单张铺满无边距整页时直接用源像素作为画布。合并后的页经 WangImage 编码，再回读全部 RGBA 字节，包括透明像素下的 RGB。大页的快速路径逐行核对，避免再分配整张画布。进程按源内容摘要、裁切、留边和实际落点复用已验证的 PNG，合计最多 32 个条目、8 MiB。改名或只改还原参数可以复用相同像素。更改共享源图时，涉及该源图的页会重新计算，最终以输出摘要判断是否写盘。

## 移动端预算

排版按含边缘的高度、宽度降序，同尺寸保持附件顺序。在最多九种行宽下逐行排入现有页面。优先限制长条素材组合产生的空白，再按页数、总面积和总周长选择方案。排版不读取颜色和压缩率，同尺寸换画能保持坐标。

| 项目 | 合并模式上限 |
| --- | --- |
| 源文件 | 256 个项目相对 PNG 路径，合计 288 个附件 |
| 单个源 | 8 MiB，静态非交错直通 RGBA8，最长边 8192 |
| 输出 | 32 页，图集文本 256 KiB |
| 像素预算 | 输入合计和版面规划各 67,108,864 像素，输出计入空白和留边 |
| 编码预算 | 输入、输出各合计 32 MiB，仍受编解码器及发布端单文件上限约束 |

最长边 8192 来自当前 BlackEngine-Spine2D 的图集尺寸限制。从 262,144 像素开始，合图采用锁定的 WangImage 大图接口。更小的页继续用普通接口。单个页和整套输出分别校验 32 MiB 编码上限。一张 8192 方页即使能排下，也可能因为噪点多、压缩后过大而被拒绝。这时请降低 Pack 的边长。程序不会自动缩放画面或发布不完整的页。

压缩后的单页超过 8 MiB 时使用有界分段读取。大页首次独占写入在 macOS 上要求已有的本地私有目录（权限 0700，无扩展 ACL）。可为新的发布目标准备 `mkdir -m 700 Game/Large`。Windows 路径要求本地 NTFS。请不要为此更改共享目录的权限。macOS 原生另用 8,388,609 字节的合成文件验证了跨段读取、首发、重名拒绝和替换。Windows x64 本轮仅验证交叉编译。

选择尺寸时对比 `export-now` 回执中的 `sourcePngs`、`pages`、`rgbaBytes` 和 `pngBytes`。移动端关注解码后的显存和绘制顺序。两张 4×3 的合成图在 A、B、A 顺序下可从两页合至一页，纹理切换从两次减至零次，绘制批次从三次减至一次，但挤出后 RGBA 占用从 96 字节升至 448 字节。这个小样例只表明可能的取舍。目标机帧耗时、实际显存和最大纹理尺寸需按设备测量。

## 大页从合并到引擎的实测

Apple ARM64，Wang 1.1.0，`CWANG=0`，运行时 `PATH=/nonexistent`。用[独立探针](../tests/HotSquareProbe.wang)在空目录内生成四张直通 Alpha 图。每张边长是页边长的一半减四像素，加上挤出刚好铺满一页。两组输入各有四个不同文件名。`--repeat` 使用相同内容的边界色样，`--distinct` 逐张添加不同的斜线。两组都先冷发布，再只改一根骨骼的 X 坐标，第二次同时更新 JSON 和 bytes。两次之间不重启进程。

| 方页 | 输入内容 | 首次发布 | 骨骼更新 | 进程总耗时 | 峰值 RSS | 导出 PNG |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 4096 | 相同 | 0.482 秒 | 8.58 毫秒 | 0.86 秒 | 123.86 MB | 581,690 B |
| 4096 | 四张不同 | 1.423 秒 | 11.38 毫秒 | 2.29 秒 | 190.84 MB | 750,786 B |
| 8192 | 相同 | 1.939 秒 | 24.16 毫秒 | 2.33 秒 | 465.06 MB | 2,007,387 B |
| 8192 | 四张不同 | 5.436 秒 | 29.81 毫秒 | 7.62 秒 | 704.94 MB | 2,355,274 B |

首次发布包含读取、排版、合图、逐像素回读和写入。第二次的 `packedSourceDecodes`、`packedPageEncodes` 和 `pageWrites` 均为零。进程总耗时与峰值 RSS 来自 `/usr/bin/time -l`，包含合成原画和两次发布。均为本机单次观测。这里的稀疏图比有大量纹理和噪点的游戏美术容易压缩。

上版相同内容探针的两档历史耗时为 17.76 秒和 77.70 秒，峰值 RSS 为 635.26 MB 和 1695.24 MB。为排除素材生成差异，本次另用 `bf641ff` 和原依赖锁复测 8192，旧探针总计 66.73 秒，其中发布 56.75 秒。保留它生成的四张输入和原 SPX，在空目录用新版 `export-now` 发布用时 1.95 秒，峰值 RSS 为 377.72 MB。输出与新版相同内容探针的 PNG 逐字节相同。编码速度的取舍是这个色样的页文件从 1,950,295 增至 2,007,387 字节。

BlackEngine 单独读取相同内容探针的发布记录、图集、页和骨架并采样。4096 页共 64 MiB，JSON 和 bytes 两路只解码一次。8192 页共 256 MiB，占满单路像素预算，bytes 冷加载和采样用时 0.32 秒，峰值 RSS 为 285.66 MB。两组均为四个区域、八个三角形、一个绘制段、零次换页。这里没有测手机帧率或 GPU 显存。首次大页发布仍会占用轮询线程，交互编辑时可先用较小的页。

常规增量测试只用小图和窄条。需要单独复现方页时，先按[引擎接入](EngineReload.md)构建 `build/reader/relay`，在仓库根目录执行以下步骤。将最后一行换成 `verify_square 8192 --distinct` 可单独运行四张不同输入的最大档。探针只在临时目录创建文件。

```sh
set -eu
export CWANG=0
root="$PWD"
work=$(mktemp -d "$root/build/square.XXXXXXXX")
trap 'rm -r -- "$work"' EXIT
wang build tests/HotSquareProbe.wang -o "$work/probe"
verify_square() (
  mkdir -m 700 "$work/art"
  cd "$work/art"
  export PATH=/nonexistent
  /usr/bin/time -l "$work/probe/openspine" "$@"
  if [ "${1:-4096}" = 4096 ]; then
    "$root/build/reader/relay" 1 Packed json Flap Packed bytes Flap
  else
    "$root/build/reader/relay" 1 Packed bytes Flap
  fi
)
verify_square 4096 --repeat
```

## 增量验证

```sh
CWANG=0 wang test tests/HotPack.test.wang --strict -j 1 --native
CWANG=0 wang test tests/HotPacked.test.wang --strict -j 1 --native
```

覆盖透明边缘与角点、同源共享裁切、旋转还原、等尺寸换画、缓存独立性、损坏输入、超过 32 张散图、页数与大尺寸边界。若改变逐图与合并共用的路径或区域处理，再运行 `tests/HotAtlas.test.wang`。
