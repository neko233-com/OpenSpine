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
