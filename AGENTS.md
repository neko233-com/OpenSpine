# OpenSpine development

Read [the OpenSpine agent skill](.agents/skills/openspine/SKILL.md), [PLAN.md](PLAN.md)
and the relevant public runtime/editor schema before changing code. Use exact
locked dependencies, synthetic bounded fixtures, scoped validation while
implementing, and a single frozen final comprehensive validation after a
coherent feature wave. No private source or assets in public commits.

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

## wang-pc-installer delivery

- Follow [distribution instructions](docs/WindowsDistribution.md). Use the
  isolated tools/installer lock and the reviewed stock compiler. Keep Installer
  and Dmg out of the shipped app graph. Reuse verified binaries by SHA-256.
- Windows setup recipes are local only. Verify the exact upstream parser,
  canonical slash paths, .spx only and empty hooks. The plan assumes a missing
  target. No unsigned receipt grants ownership. Never run install, uninstall,
  registry edits or auto-launch. Keep legacy lifecycle entry points closed.
- Apple ARM64 CLI DMGs require per-file streaming integrity, a fresh private
  destination and independent read-only mount, checksum and detach checks.
  Do not claim a GUI, signature, notarization or managed installation.

## Windows delivery

- Use [StockDesktop](docs/StockDesktop.md) and the pinned Windows profile.
  Build the unified editor/CLI/MCP executable from the isolated release stage.
  Keep Dev inspection separate. Use the portable distribution with fonts,
  OFL, icon, license and examples. The experimental setup engine disables
  installation until ownership and rollback are verified. Never substitute
  an older installer. Report binary sizes in MB with two decimal places.
