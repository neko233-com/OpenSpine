# OpenSpine 安装与打包

只分发 Windows x64 MSI 和 Apple ARM64 DMG。两种安装包都没有发布者签名，DMG 未公证。先从可信来源取得对应的安装包和脚本。脚本默认核对本次交付的 SHA-256。重新构建时，必须独立核对新摘要并显式传给脚本。不要用未知文件自己计算的散列代替可信摘要。

## 一键安装

将安装包放在仓库根目录的脚本旁，或使用下文的本地交付目录。命令不下载依赖，不修改系统执行策略，不请求重启。

| 环境 | 命令 | 默认位置 |
| --- | --- | --- |
| Windows PowerShell 5.1 或 PowerShell 7 | `.\install.ps1` | `D:\IDE\OpenSpine`，仅无 D 盘时选择 `C:\IDE\OpenSpine` |
| Git Bash、MSYS、Cygwin、启用 Windows 互操作的 WSL | `sh ./install.sh` | 转交同一 PowerShell 入口 |
| macOS ARM64 | `sh ./install.sh` | `~/Applications/OpenSpine.app`，命令链接位于 `~/.local/bin/openspine` |

Windows 入口检查逻辑驱动器列表，无论 D 盘只读、已满或不可访问都不会重试到 C 盘。拒绝驱动器根和重解析点。已注册的同路径安装须通过 16 项文件清单核验，完全匹配时原样返回。显式传入 -Sha256 时重复验证还须传入同一构建的 -ManifestSha256。其他冲突均停止。新安装调用系统 Windows Installer，显式传递 INSTALLDIR。支持双击 MSI。直接打开时 MSI 通过 AppSearch 和 DrLocator 查找 D 盘根目录，未找到时使用 C 盘。盘符已分配但设备离线时请用脚本，避免 Windows Installer 把离线设备判为未找到。安装后从目标目录运行 `openspine.exe`。开始新版本安装前先备份自己的工程并在系统“已安装的应用”中移除旧版本。安装器管理清单内文件，不要把自己的内容写进随附样例和资源。

```powershell
.\install.ps1 -Plan
.\install.ps1 -Dir 'E:\Tools\OpenSpine' -Msi $Package -Sha256 $ReviewedHash
```

macOS 提供图形编辑器、CLI 和 MCP。双击 OpenSpine.app 进入编辑器。脚本只读挂载镜像，检查应用标识和可执行权限，复制到同一父目录中的临时目录，逐文件比对，卸载镜像后发布。自定义目录时不创建链接。同一应用重复安装时校验签名和全部文件，完全一致则保留原目录，仅在缺少命令链接时补齐。默认目录只允许从安装脚本固定的前一版原位更新到固定摘要的新 DMG。更新前关闭 OpenSpine。核对原应用的文件集合、独立清单摘要、签名完整性、命令链接和使用状态。先验证新副本再切换，保留原命令位置。已有额外文件、未知版本、正在运行、目录冲突或命令冲突时停止。自定义位置不自动更新。也可以直接打开 DMG，手动将应用拷贝到自有目录，从终端调用内部命令。不要关闭 Gatekeeper。

```sh
sh ./install.sh --plan
sh ./install.sh --package "$DMG" --sha256 "$REVIEWED_SHA" --dir "$HOME/Tools/OpenSpine.app"
"$HOME/Applications/OpenSpine.app/Contents/MacOS/openspine" desktop-check
```

最后一行适用于默认安装位置。移除时仅处理自己确认的应用和对应命令链接。先移走其中的自有工程。Linux 当前没有安装包。

## 构建约定

在仓库根目录使用[已核验的 Wang 编译器](AgentGuide.md)与显式 CWANG=0。复用同一源码已验证的 Release，禁止 Dev、其他工具链、媒体工具或外部 C。程序和校验信息保留在 build 下，Git 不收录二进制。不要归档旧版本。仓库中历史收据只用于追溯。

[独立打包工程](../tools/installer/wang.toml) 通过 [v3 锁](../tools/installer/wang.lock) 固定 wang-pc-installer 的 Installer 和 Dmg 到 cb9a424e23835731bbcb5dc4d5a13f923e4a146a。它们不进入应用依赖图。Windows 另需同级 wang-pc-installer 的 同一提交，或用 InstallerSource 指到该检出目录。BuildWindowsMsi 在新建的隔离工程中核对 msi/src/Cabinet.wang 原始 SHA-256，保持已发布依赖锁不变。首次获取锁定依赖时才加 InstallExact。

## Windows x64

在 Windows x64 上从源码构建并生成安装包，使用 PowerShell 7。指定经过独立校验的编译器路径和哈希。

```powershell
$env:CWANG = '0'
./tools/BuildWindows.ps1 -Compiler $Wang -CompilerSha256 $CompilerHash -Msi -PackageDirectory build/windows-msi
```

在 Mac 或 Windows 复用已核验的 x64 Release 和包含 fonts、icons 的目录。输入和新输出目录均在仓库内。本机脚本默认识别 build/stock-mac/windows-msi 下的本次安装包。

```powershell
$env:CWANG = '0'
./tools/BuildWindowsMsi.ps1 -Compiler $Wang -CompilerSha256 $CompilerHash `
  -Executable $Exe -ExecutableSha256 $ExeHash -AssetDirectory $Assets `
  -NewDirectory build/stock-mac/windows-msi
```

1. PlanWindows 计算 16 个成员的规范清单。检查 x64 PE、字体、OFL、图标、文档、配置和四个样例。预演不会授权对用户安装执行操作。独立调用 InstallerPlan 仅在需要诊断本机配方时使用。
2. Wang 对每个输入持有读取句柄，按 32 KiB 数据块边界读取并与清单摘要比对。共享 Cabinet 模块写入一个内嵌 CAB，逐块填入校验和。普通和本地化 CAB 计划的总量上限为 32 MiB。旧 WMSI1/2 请求的 4 MiB 限制不参与该流程。应用单个成员另限 16 MiB。
3. MsiDatabase 写入 15 张安装表、字符串池和摘要。[AppSearch](https://learn.microsoft.com/en-us/windows/win32/msi/appsearch-action) 依赖 Signature 表结构，目录搜索不添加同名文件行。Compound 写入 CFB v3、MiniFAT、FAT 与 DIFAT。用确定的产品、组件和包标识。布局变动时更新包标识种子。逐块回读全部 MSI 后才发布新目录。禁止另发 CAB、便携压缩包或安装 EXE。
4. Windows Installer 负责当前用户安装、产品登记、HKCU 安装路径和卸载。仅用标准动作，不注册文件关联，不自动启动，不强制升级。旧 WPCI 的安装、卸载继续关闭。不得把空目标预演、无签名收据或 Wine 测试当作 Windows 真机验收。

## macOS ARM64

```sh
export CWANG=0
export OPENSPINE_WANG="$PWD/build/stock-mac/wang"
"$OPENSPINE_WANG" build-bin src/EditorMain.wang --no-plugins -o build/stock-mac/release
tools/BuildMacDmg.sh build/stock-mac/release/openspine "$EDITOR_SHA256" build/stock-mac/macos-arm64
```

EDITOR_SHA256 是经核验的编辑器摘要。脚本从根锁取得字体，打包器独立核对字体和许可摘要。打包完成并验收后清理该临时输入。Wang 写入 HFSX、APM 和 UDIF。16 MiB 卷最多容纳 15 MiB 载荷。Mac 应用标识为 neko233-com.openspine。tools/AppIcon.wang 用 WangImage 为原有关节图案生成 16 至 1024 像素七档 ICNS。当前 16 项载荷及 CodeResources 共 17 个文件，包括图标、桌面程序、Info.plist、字体、文档、许可和样例。样例在 Contents/Resources/examples。VerifyMacDmg 独立检查 CRC、只读挂载、标识、版本、文件集合、逐文件摘要、644/755 权限和卸载后摘要。

Mac 安装脚本的前代、当代规范清单版本和摘要是两组独立固定值。
当前两者仍是 0.2.0，旧镜像、前代清单和当代清单摘要保持不变。
已知发行镜像的重复安装即使目录逐字节相同，仍需核对当代固定清单。
自定义显式镜像摘要路径的既有验证边界不变。维护者可运行
`python3 tools/VerifyMacManifestTuple.py`，仅在合成清单上验证版本、
摘要和拒绝传播（调度桩不验证真实签名）。本次仅为源码级验收，
未挂载镜像、安装、更新或替换任何真实应用。

Windows 安装入口和独立验收脚本的固定发行版本同时约束规范清单和
确定性 ProductCode；0.2.0 仍生成原值
`{C383E696-25EE-846A-A257-1269C9C5E627}`。
既有 MSI 和清单摘要、UpgradeCode 生成规则及关联旧版拒绝条件均不变。
`pwsh -NoProfile -File tools/VerifyWindowsProductIdentity.ps1`
只解析两个入口并执行纯标识及合成清单校验；本次在 macOS 上通过四项
GUID 向量、每入口十项非法版本和交叉版本/修改成员拒绝。没有 COM、
MSI 安装或 Windows 真机验收。新版本仍需独立实际 MSI 资格验证，
不能将此处计算出的 GUID 视为新包授权。

## Windows 独立测试机

使用 PowerShell 7 和当前仓库脚本。只在允许安装和卸载的独立 Windows x64 测试机上运行。将本次 MSI 和 OpenSpine.manifest 放入同一目录。脚本默认采用仓库中独立核验的摘要对。测试其他构建必须同时指定 `-ExpectedMsi` 和 `-ExpectedManifest`，从可信构建记录获取，禁止直接从待测文件推导。

```powershell
$env:CWANG = '0'
$test = @{ IsolatedTestMachine = $true; PackageDirectory = '.\windows-msi' }
./tools/VerifyWindowsMsi.ps1 @test -PreflightOnly
# 预检通过且允许在此机器安装和卸载时执行下一条
./tools/VerifyWindowsMsi.ps1 @test -ReceiptPath .\OpenSpine.msi-acceptance.json
```

预检只读，检查架构、摘要、16 项规范清单、产品注册、HKCU、目标盘 NTFS、目录占用及父目录重解析点。已有产品、已有路径或 D 盘不可用时停止。预检不生成安装收据。实际验收在默认目录和带空格的临时目录各安装一次，逐文件比对，运行自检和样例，检查同一安装重复执行和错误清单拒绝，再卸载并核对产品注销和额外工程保留。收据必须是新文件，只有两轮通过才写入。失败时检查现场，禁止自动递归删除安装目录。

托管虚拟机执行相同的安装与卸载检查并记录 github-hosted-vm。隔离主机记录 isolated-manual，不自动判定硬件类型。物理机验收需要操作员单独记录设备类型和实际桌面交互结果。收据没有签名，不作为发布者身份凭据。

## 验收和清理

```sh
export CWANG=0
(cd tools/installer && wang test tests --strict -j 1 && wang test tests --strict --native -j 1)
```

额外检查打包阶段的 MsiAdmission、错误摘要和已有目标拒绝。独立解出 MSI 全部文件，按清单逐一核对。在隔离环境分别测试 D 盘存在和缺失、自定义带空格路径、冲突、production-check、样例验证和卸载保留自有文件。单独记录真实 Windows NTFS、签名、修复、升级和回滚结果。DMG 使用临时 HOME 验证脚本，禁止测试写入用户实际应用目录。验收后只保留本次安装包和校验记录，清理自建测试容器、挂载点、重复输出、旧包和私有暂存目录，保留在用工具链和用户原有文件。
