# OpenSpine development

Read [the OpenSpine agent skill](.agents/skills/openspine/SKILL.md), [PLAN.md](PLAN.md)
and the relevant public runtime/editor schema before changing code. Use exact
locked dependencies, synthetic bounded fixtures, scoped validation while
implementing, and a single frozen final comprehensive validation after a
coherent feature wave. No private source or assets in public commits.

## 原生工程与交换边界

- 原生创作使用 SPX 和配套资源。粒子保留独立 `.opfx`，SPXR 供运行时消费。无需 `.spine` 工程。
- Spine 4.3 JSON、二进制是可选交换目标。新增原生特性须保留可编辑源，说明交换子集和不会导出的内容。便携 `.bytes` 不能带原生扩展尾。
- 工作色彩空间默认 Gamma。Linear 用 SPX/32 持久化。颜色、透明度和数据贴图分开处理，按[引擎联调手册](docs/ColorSpace.md)核对新旧工程、直通 Alpha 和运行时输出。
- [原画与粒子流程](examples/Atelier/README.md)默认逻辑 30 fps，原生播放目标 120 Hz。逻辑事件只在固定步进触发。分开报告窗口提交、屏幕刷新与离线动图采样。

## 纯 Wang 视觉链路与无音频边界（项目所有者要求）

开始前读 [Agent 开发手册](docs/AgentGuide.md)。本节适用于编辑器、CLI、MCP、
运行时、Dev、独立预览、样例生成、验收、CI 和交付。历史记录只说明当时结果，
不得用旧脚本、旧安装器或曾经的依赖绕过当前规则。

- **只做二维骨骼动画、图片与无声视频。** 不实现音频导入、资源、事件路径、
  轨道、预览、设备、同步、混音、编解码或封装。不要增加可选开关、隐藏命令、
  MCP 工具、示例素材或相关依赖。游戏事件只传递整数、浮点和文本，不触发播放。
  对带声音语义的导入明确拒绝，禁止静默丢弃。协议要求的空占位和拒绝测试例外。
- **从像素到文件再回读均用 Wang，显式 CWANG=0。** 先查游戏引擎共用的
  `WangImage` 和 `WangAV` 锁定源码，分别通过 `Image` 与 `Av` 的视觉 API 复用。
  通用编解码能力优先在共享库补齐。OpenSpine 负责场景取样、预算、格式适配和发布。
  共享库有其他能力不代表本项目可以启用。禁止新增私有平行编解码器。
- 禁止调用、探测、下载、打包或回退到 FFmpeg、ffprobe、ImageMagick、系统媒体框架、
  C ABI、外部播放器或其他宿主编解码器。验证和样例同样适用。脚本可调度、
  比较原始字节与摘要，不得承担媒体编解码。无原生能力时返回明确错误并记录缺口。
- 新格式同步检查 CLI 与 MCP、文档和反例。验证真实像素、透明通道、帧序、
  时间基、单视频轨、尺寸与工作量上限、截断拒绝、目标不覆盖。仅检查文件头不够。
  区分缩略预览、工作区、场景和实际窗口。用无工具搜索路径的原生程序复查。
- 不保留旧版安装包、压缩包和归档副本。验证完只清理本次创建的临时文件。
  不删除用户文件、在用安装、源码、Git 历史和远端发布。优先本机验证与打包，
  跨平台复用相同提交且已核验的产物。

## Wang native toolchain policy (owner)

- All ordinary build, check, test, CI, packaging and cross-platform verification
  use **explicit `CWANG=0`**, including CLI, runtime subpackage, Desktop Release
  and typed Desktop Dev. Set the environment in the command/process scope
  (`CWANG=0 wang ...` on POSIX, `$env:CWANG = '0'` in PowerShell).
- Default native means Wang-owned standalone generation/linking without the
  user's external C/C++ compiler, system toolchain/SDK setup, or user-supplied
  toolchain environment. Never silently fall back to `CWANG=1`; an unavailable
  stock backend remains an open platform gate.
- Final first-party Wang libraries and optional standard modules, including
  TLS, HTTP/2 and HTTP/3, must all work in `CWANG=0`; an optional official
  module is not a reason to require external C. External bridge `CWANG=1` is
  only for explicitly user-supplied foreign C ABI or external providers, not
  for official libraries or normal CI. Temporarily externally supplied
  archives during migration are transition evidence only, never final
  acceptance. Preserve historical hosted receipts; do not relabel them stock.
- Use the exact verified compiler, bounded build/caches, local incremental
  validation and scoped cleanup. Never kill unrelated Wang or BlackEngine
  processes or use GitHub Actions merely to replace available local checks.
- Declare every Wang class, struct, enum and other named type at module scope;
  never declare an inner/nested type inside a class or method. Compose types
  through explicit fields and ordinary imported top-level declarations.
- Treat enormous projects as a first-class storage/identity requirement.
  Keep preview fixtures small and bounded; do not create huge real test
  files. Favor checked indexed/page-based transactions and bounded asset
  streaming over repeated complete source/asset enumeration or copies;
  distinguish finite preview acceptance from production-scale evidence.

## 动画工程交接

- 局部修改按影响范围增量验证，复用未受影响的验收结果。原生工程封装变更运行 SpineProject.test.wang，网格补丁运行 SpineProjectMesh.test.wang。共享路径变更覆盖两者，未涉及 JSON 散图、媒体或安装时不重跑相应套件。
- 按[工程手册](docs/SpineProject.md)区分已有 .spine 的保留式改写、4.3 JSON 加散图和游戏运行时资源。保留 SPX、SVG 和 .opfx。按需将粒子烘焙为附件切换。
- 全程 CWANG=0。禁止调用官方编辑器及其 CLI。已有 .spine 先检查版本、动作目录和解压载荷摘要，只在支持范围内新建副本，回读并验证改动区域。区分真实工程和合成记录测试。禁止覆盖、伪装扩展名或提交外部工程。用 `sh tools/VerifySpine43.sh` 复核导入材料。

## 持续换图和性能验证

- 对照 [AgentGuide](docs/AgentGuide.md) 中已验证的 Wang 主线修订。发布器、原画探针与引擎读取器使用相同的原生编译器与精确依赖。单独标注发行工具链，不能把开发构建当作发布包。
- 多工程监听和内存验收保持原进程。不得用自动重启或重置全部工程缓存来消除增长。定位时先用小样本隔离读块、文件属性和解码，再按需运行 [VerifySoak 和 VerifyWindow](docs/VerifySoak.md)。区分两版交替、全新贴片和骨骼编辑，分别记录预热、峰值、窗口差和回读结果。
- 复用暂存区时只覆盖非活动位置。所有目标提交完成前保留上一版，哈希、对比、写入和恢复均按实际 PNG 长度。失败后的待修复像素不能进入已验证的快照。

## 安装和交付

- 只交付 Windows x64 MSI、macOS ARM64 图形版 DMG 和当前校验信息。使用
  [分发手册](docs/WindowsDistribution.md) 和 [桌面说明](docs/StockDesktop.md)。
  不打 ZIP、独立 CAB、安装 EXE。历史 WPCI 只用于追溯，禁止用它执行安装或卸载。
- 显式 CWANG=0。打包项目使用自身的 v3 锁。Windows 独立核对
  wang-pc-installer 的 Cabinet 源码和摘要，禁止扩大 WMSI1/2 协议接收范围。
  32 MiB 总量与 16 MiB 单文件分开验证。保留锁定字体、许可、图标和样例。
  逐文件核验来源、回读 MSI、独立解包和校验，禁止直接执行载荷来判断其可信性。
  报告大小使用十进制 MB，保留两位小数。
- 一键安装入口为 install.ps1 和 install.sh。Windows 默认 D:\IDE\OpenSpine，
  仅没有 D 盘时才选 C:\IDE\OpenSpine。不可写、冲突或剩余空间不足不得改盘重试。
  使用系统 MSI 服务，禁止自定义执行动作、自动启动、强制重启、接管用户目录。
  Mac 只读挂载后核对文件、权限和卸载状态，拒绝覆盖。发布时更新脚本中的独立摘要。
- 两个平台都从 src/EditorMain.wang 构建。Mac 内置 AppKit 窗口由 Wang 提供，
  应用不链接外部桥接库。DMG 须带字体和 OFL，HFSX16 声明载荷上限 15 MiB。
  安装后运行 desktop-check，核对两次真实绘制、分块回读、尺寸变化和退出状态。
  Mac 的 16 项载荷加 CodeResources 共 17 个文件。MacSeal 仅在新暂存文件中
  将本项目 Wang 链接器生成的 ad hoc 签名绑定到 Info.plist 和资源清单。
  禁止改写其他签名。用系统 codesign 严格验证挂载和安装副本，篡改负例只改
  隔离副本。此步骤不提供开发者身份、DMG 发布签名或公证。
  Windows 按编码后的主键排序整表，保留安装失败的动作诊断，清理临时日志。
- 测试只写自有隔离目录、临时 HOME 或一次性容器。分别记录编译、Wine、真实
  Windows、Mac 验证情况。未经真实环境验证，不宣称签名、修复、升级或回滚通过。
- 维护 .gitignore。每轮验收后清理自己创建的挂载、容器、暂存、重复二进制和旧版
  安装包，禁止历史归档。只保留当前产物与校验，保留用户文件、在用工具链、
  公用缓存、Git 历史和远端发布。禁止全局清理或按通配符删除用户目录。

## 文本输入与 Windows 独立验收

- 输入字段的焦点、选区和历史由 Wang 编辑器持有。WGIE 预编辑仅用于显示，
  取消、失焦或调整窗口不得提交内容。用锁定的 Input 字素边界处理移动与删除。
  Apple WGCP/3 的候选位置随完整帧发布；Windows 保留 WGCP/1。
- 先执行 tools/VerifyWindowsMsi.ps1 -PreflightOnly。手工模式只允许明确授权的
  独立测试机，并使用 -IsolatedTestMachine 和 -PackageDirectory。升级交付时同步
  更新 install.ps1 的 MSI 摘要与验收脚本的 MSI、清单摘要对。收据写入新文件。
  托管 VM、手工隔离环境、物理硬件和输入法人工操作必须分别记录。

- Mac 标识为 neko233-com.openspine，Info.plist、CodeDirectory 和 DMG 清单一致。
  用 tools/AppIcon.wang 原生生成七档 ICNS，独立核对摘要和资源封印。保留
  Windows MSI 既有产品身份，发布者为 neko233-com。重复安装同一交付应校验
  现有内容后直接成功，禁止替换冲突副本或新建第二个默认应用。
- 系统拼音的候选确认只写入当前草稿。独立维护者窗口采集固定测试词的 WGIE，
  测试后恢复原输入源。禁止采集用户输入或在用户窗口注入按键。区分系统选词、
  确定性事件回放与人工操作记录。
- 默认安装位置的更新只接受 install.sh 固定的前代完整清单和新镜像，且命令链接
  必须指向该应用。先用 tools/VerifyMacUpdate.sh 在临时 HOME 验证占用拒绝、
  新增文件保护、改名失败恢复和重复安装。禁止停止用户进程或清理未知副本。
  每次换代同步更新镜像摘要、前后清单摘要和更新探针的前代可执行文件摘要。

- Native SPX decoder must check existing byte/line/field limits before large splits, not allocate a large malformed delimiter fan-out first. Maximum legal row is 8,198 fields; retain version-specific grammar, explicit LF and Unicode bytes, line-numbered refusal. Test small delimiter fixtures and a named runtime consumer only; no large project allocations or format widening.

- Runtime asset filtering uses bounded GUID membership, never map iteration for canonical order. Preserve exact catalog order, shared binding semantics, unused author-only refusal and old revision normalization. Tiny exact payload digest and named runtime consumer only; do not turn algorithmic work reduction into measured FPS/RSS claims.
