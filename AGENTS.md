# OpenSpine development

Read [the OpenSpine agent skill](.agents/skills/openspine/SKILL.md), [PLAN.md](PLAN.md)
and the relevant public runtime/editor schema before changing code. Use exact
locked dependencies, synthetic bounded fixtures, scoped validation while
implementing, and a single frozen final comprehensive validation after a
coherent feature wave. No private source or assets in public commits.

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

## Windows local install and unified executable (owner workflow)

- `build\appstage\build\openspine.exe` is the single unified executable: no arguments / `.spx` / `--new FILE.spx` opens the wang-gui editor; any other arguments dispatch to the CLI; `mcp` runs the stdio JSON-RPC MCP server. There is no separate shipped CLI executable.
- Build from `build\appstage` with `$env:CWANG='0'` and `wang build-bin src\EditorMain.wang --mode server --no-plugins -o build`; use the staged copy after syncing `src/`, `runtime/`, `tests/`, `examples/`, `storage/`.
- Package with `wang run tools\PackageWindows.wang -- --setup-engine <wang-pc-installer setup.exe> --output dist\OpenSpine-<version>-setup.exe`. The setup bundles `openspine.exe`, `icons\openspine.ico`, LICENSE, README and examples.
- Idempotent local install: `powershell -ExecutionPolicy Bypass -File tools\InstallOpenSpine.ps1` (optional `-Setup <setup.exe>` / `-Dir <dir>`). It inspects the newest `dist\OpenSpine-*-setup.exe`, runs `install --silent --no-launch`, then verifies the icon, bundled example validation, and `production-check`. Re-running with the same or newer setup is safe.
- Window icon is loaded from `icons/openspine.ico` (installed), falling back to `assets/openspine.ico` (repo) or `openspine.ico`.
- Report binary sizes in MB with 2 decimals; increment patch versions only for small releases.
