# OpenSpine 与 wang-pc-installer

Windows x64 日常分发使用便携包。当前源码另外支持 Windows 用户级安装预演、实验性 setup 配方，以及 macOS ARM64 命令行 DMG。两种平台都不执行安装、修复、更新、卸载、注册或启动。旧静默安装脚本会直接报告 `OwnershipAuthorityUnavailable`。

## 共用契约

独立 [打包工程](../tools/installer/wang.toml) 的 [v3 锁](../tools/installer/wang.lock) 固定 [wang-pc-installer 2a8a664](https://github.com/neko233-com/wang-pc-installer/tree/2a8a66465a1f706ecc8fd654d2326489ab5f979c) 的 Installer 与 Dmg。它们不进入编辑器或运行时。使用 [已核验的编译器](AgentGuide.md)，以仓库根目录为工作目录，所有步骤显式设置 CWANG=0。复用当前提交通过验证的二进制，先核对独立生成的 SHA-256。

- 产品 ID 为 `neko233.openspine`，版本取根 wang.toml，作用域为 user，入口为 AOT。安装候选目录必须是新路径，失败的准备目录不作为交付物。
- 仅枚举固定载荷。文件按路径忽略 ASCII 大小写排序，以 256 KiB 分块读取。校验目标架构、可执行文件摘要、字体和图标摘要。每个文件最多 16 MiB。拒绝空文件和清单路径冲突。
- `OpenSpine.manifest` 是规范清单。每个条目记录目标相对路径、字节数和原始文件 SHA-256。`empty-target.plan.json` 使用空回执、版本号 0 和全部缺失的假设观察值。它不扫描机器，也不能证明文件归属。必须保持 dryRun 为 true，executionSupported 为 false。未知文件即使内容相同也不能接管。
- 更新 pin 时同时核对两个 Git 别名、脚本中的提交以及 setup 纯解析器摘要。不要把主机绝对路径、安装配方、旧安装包、私有素材或构建缓存提交到公开仓库。

## Windows x64

在真实 Windows x64 主机执行下列命令。仅首次获取确切依赖时添加 InstallExact。

```powershell
$env:CWANG = '0'
pwsh -NoProfile -File tools/BuildWindows.ps1 -InstallExact -Portable -InstallerPlan
```

已有同一提交的交叉链接产物时，可单独运行以下预演。Windows 与 Apple ARM64 开发机都能运行此步骤。把变量指向已核验的编译器、应用和各自的摘要。Assets 目录应含 fonts 和 icons 两个子目录。

```powershell
$env:CWANG = '0'
./tools/PlanWindows.ps1 -Compiler $Wang -CompilerSha256 $CompilerHash `
  -Executable $Exe -ExecutableSha256 $ExeHash -AssetDirectory $Assets `
  -NewDirectory build/windows-plan -InstallExact
```

预演逐项生成 16 个载荷记录，包括统一的 openspine.exe、字体及 OFL、图标、许可证、双语说明、文档、Windows 配置和四个样例。Dev 版本不分发。目标路径用正斜杠。`OpenSpine.recipe` 的源路径绑定本机，只能在当前机器使用。脚本在临时目录加载锁定的纯 Wang 格式解析器，核对配方、源文件、图标、主程序和元数据。仅声明 .spx，额外支持类型和安装前后钩子均为空。禁止自动关联通用图片、视频或其他工程格式。

实验性 XPRESS 封装独立于上述流程。上游 Windows 引擎在本轮跨平台 stock 构建中因 `Ptr.Resolve` 外部 FFI 被拒绝。没有生成 Windows setup 或 MSI。只有独立验证的纯 Wang 原生引擎可供后续打包，使用 BuildWindows 的 SetupEngine 和 SetupEngineSha256 参数。只允许 pack 和 inspect，旧版引擎和外部编译器不能补位。包元数据检查不构成发布者验签或生命周期验证。

## macOS ARM64

在本机复用经过核验的 CLI。第三个参数为仓库内新目录，父目录需存在，建议位于 build 下。应用传入的摘要必须来自已核验的构建记录。下面的路径对应当前本地构建。

```sh
export CWANG=0
export OPENSPINE_WANG="$PWD/build/stock-mac/wang"
sha=$(awk '$2=="release/openspine"{print $1}' build/stock-mac/SHA256SUMS)
INSTALL_EXACT=1 tools/BuildMacDmg.sh build/stock-mac/release/openspine "$sha" build/mac-delivery
```

Wang 构造 HFSX、APM 与 UDIF，并对每个实际写入的文件分块复核摘要。使用独占的 0700 目录和只新建发布。固定 16 MiB 卷最多容纳 12 MiB 载荷。当前 13 项为 CLI、Info.plist、文档、许可和样例。CLI 与完整字体合计已超预算，使用 export-workspace 时显式传入仓库锁定的字体。没有图形桌面入口。

镜像生成后，[只读验收](../tools/VerifyMacDmg.sh) 用系统工具独立检查 CRC、挂载属性、标识、版本、文件集合、逐文件摘要、644/755 权限与卸载前后镜像摘要。系统工具只用于验收。不会启动应用，镜像未经开发者签名或公证。挂载后从终端使用 `OpenSpine.app/Contents/MacOS/openspine`，样例位于 `OpenSpine.app/Contents/Resources/examples/`。

## 回归边界

```sh
export CWANG=0
(cd tools/installer && wang test tests --strict -j 1 && wang test tests --strict --native -j 1)
wang check tools/PackageWindows.wang
wang check tools/VerifyWindowsSetup.wang
```

保留当前清单、预演、摘要及目标产物。单独记录 Windows 交叉链接、Windows 配方通过、Mac 只读挂载通过、真实安装未开放等不同结论。不要根据空目标预演写入用户目录、注册表或系统设置。
