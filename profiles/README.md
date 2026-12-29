# Desktop package profiles

OpenSpine has three independent entrypoints:

| Purpose | Manifest | Lock | Entry |
|---|---|---|---|
| Model CLI and ordinary source tests | `wang.toml` | `wang.lock` | `src/Main.wang` |
| Desktop Release | `profiles/Release/wang.toml` | `wang.lock` | `src/EditorMain.wang` |
| Desktop Dev | `profiles/Dev/wang.toml` | `profiles/Dev/wang.lock` | `src/EditorDevMain.wang` |

Release and Dev share exactly the same `src/` tree, compiler, `gui` and
`apple` commit pins. Only Dev declares the typed `gui_dev` subpackage,
the loopback inspector. The root ordinary project uses a legacy exact lock
so direct fixture checks/tests remain supported. The typed installed Git
Dev subpackage is deliberately built as an **ordinary staged filesystem
package**: bounded copy of `src/` plus the Dev manifest/lock, and
`wang build <candidate-directory>`. Do not invoke the typed Dev entry as
a standalone file or bypass the compiler's package-scope contract.

Use the reusable Wang GUI `scripts/gui_dev.py` at the exact Git commit
/content hash in `GuiDevTool.json` (the app verification tools enforce this
pin), not an ad hoc
debug listener or global process-name kill. Its separate Release/Dev receipt
records source/manifest/lock/compiler and executable SHA-256, native app mode,
and Dev inspector module retention. The process supervisor is verified on
POSIX macOS; Windows DACL supervisor admission intentionally fails closed
until its security path is validated. Package output retains only the published
candidate executable and receipts; temporary source/caches remain scoped
and disappear after successful publication. An explicit batch rebuild keeps
the previous runnable Dev generation if compilation/readiness fails.

With exact compiler and tool paths, create each package in a new private
output root. The following commands are an example for a sibling Wang/GUI
checkout; substitute existing exact paths and compute the actual compiler SHA.

```sh
WANG=../wang/target/debug/wang
GUI_TOOL=../wang-gui/scripts/gui_dev.py
COMPILER_SHA=$(shasum -a 256 "$WANG" | cut -d ' ' -f 1)
python3 "$GUI_TOOL" build --project . --compiler "$WANG" --compiler-sha256 "$COMPILER_SHA" --profile release --manifest profiles/Release/wang.toml --lock wang.lock --entry src/EditorMain.wang --source src --output-root build/InstalledRelease
python3 "$GUI_TOOL" dev --project . --compiler "$WANG" --compiler-sha256 "$COMPILER_SHA" --profile dev --manifest profiles/Dev/wang.toml --lock profiles/Dev/wang.lock --entry src/EditorDevMain.wang --source src --output-root build/InstalledDev --instance editor-a
```

The `dev` supervisor stays in the foreground (use a separate shell for
client commands). The process runs with a fresh private session root,
separate data/cache/temp roots and a local capability token read from the
fixed file (never argv). Dev initially owns only a synthetic Clockwork Bird
document under the private data directory; cache/temp roots are distinct,
and it does not automatically discover or load a real user project. The
Windows Dev entry also fails closed until the private-session ACL gate is
verified; Release is independent.

```sh
python3 "$GUI_TOOL" inspect --output-root build/InstalledDev
python3 "$GUI_TOOL" status --output-root build/InstalledDev
# Copy exact generation, frame, fingerprint and occurrence ordinal from inspect.
python3 "$GUI_TOOL" action --output-root build/InstalledDev --generation GENERATION --frame FRAME --fingerprint FINGERPRINT --id bone:1 --ordinal ORDINAL
python3 "$GUI_TOOL" capture --output-root build/InstalledDev --generation GENERATION --frame FRAME --fingerprint FINGERPRINT
python3 "$GUI_TOOL" rebuild --output-root build/InstalledDev
python3 "$GUI_TOOL" stop --output-root build/InstalledDev
```

A capture is an actual native framebuffer in the private session root; copy
only the explicitly requested capture before stop. Dev frame/occurrence
validation rejects ambiguous, occluded, outside, stale-frame and stale-generation
actions. Dev is not a public remote service or arbitrary evaluate/file API.
Release has neither Dev import nor discovery/listener/inspector launch
arguments.

For a bounded actual package acceptance from an exact source snapshot:

```sh
python3 tools/VerifyEditorSupervisor.py --gui-tool "$GUI_TOOL" --wang "$WANG"
```

After planned functionality is frozen, the comprehensive runner executes
strict model/GUI and ordinary Dev checks, full VM/native test groups, core
CLI compatibility checks, actual app-mode packaged Dev/Release gates, and all
native UI/PNG/material probes with owned temporary files and process cleanup:

```sh
python3 tools/VerifyOpenSpine.py --gui-tool "$GUI_TOOL" --wang "$WANG"
```

This matches the tiered headless/static/real-window agent workflow described
in the user's public MyGo skill reference (commit
`32395cfdae08cc98821c779d041861368e41add5`), while using Wang's actual
native toolchain and bounded local tests. Other OS acceptance remains explicit;
no GitHub Actions, system install or physical input claim is implied by a
native registered-target probe.
