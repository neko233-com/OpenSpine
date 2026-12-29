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
- The optional external bridge mode `CWANG=1` is a separate explicit experiment
  only if requested, not part of normal CI or a substitute for stock native
  evidence. Preserve exact historical hosted artifacts/receipts as historical;
  do not relabel them as stock mode.
- Use the exact verified compiler, bounded build/caches, local incremental
  validation and scoped cleanup. Never kill unrelated Wang or BlackEngine
  processes or use GitHub Actions merely to replace available local checks.
