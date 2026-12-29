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
POSIX macOS (normal and explicit offscreen). The shared supervisor's Windows owner-DACL/Job Object adapter and actual OpenSpine cross-linked Windows private offscreen app sessions have scoped native proof. Current-compiler Windows host build/rebuild through the supervisor and visible/physical input remain separate. Release remains independent. Package output retains only the published
candidate executable and receipts; temporary source/caches remain scoped
and disappear after successful publication. An explicit batch rebuild keeps
the previous runnable Dev generation if compilation/readiness fails.

All normal profile builds, tests, checks and packaging explicitly use `CWANG=0` (POSIX `export CWANG=0` or PowerShell `$env:CWANG = '0'`). No external C/C++ compiler/SDK environment or silent fallback to `CWANG=1`. All first-party modules, including optional TLS/HTTP2/HTTP3, must ultimately work in mode0. Mode1 is only for explicit user-supplied foreign C ABI/external providers; temporarily supplied archives are migration evidence, not final stock acceptance. Historical hosted receipts are not stock native evidence.

With exact compiler and tool paths, create each package in a new private
output root. The following commands are an example for a sibling Wang/GUI
checkout; substitute existing exact paths and compute the actual compiler SHA.

```sh
WANG=../wang/target/debug/wang
GUI_TOOL=../wang-gui/scripts/gui_dev.py
COMPILER_SHA=$(shasum -a 256 "$WANG" | cut -d ' ' -f 1)
python3 "$GUI_TOOL" build --project . --compiler "$WANG" --compiler-sha256 "$COMPILER_SHA" --profile release --manifest profiles/Release/wang.toml --lock wang.lock --entry src/EditorMain.wang --source src --source runtime/src --output-root build/InstalledRelease
python3 "$GUI_TOOL" dev --project . --compiler "$WANG" --compiler-sha256 "$COMPILER_SHA" --profile dev --manifest profiles/Dev/wang.toml --lock profiles/Dev/wang.lock --entry src/EditorDevMain.wang --source src --source runtime/src --output-root build/InstalledDev --instance editor-a
# Explicit native no-window Dev (required on Windows, optional on Mac): append --offscreen to the above dev command, with a separate owned output root.
```

The `dev` supervisor stays in the foreground (use a separate shell for
client commands). The process runs with a fresh private session root,
separate data/cache/temp roots and a local capability token read from the
fixed file (never argv). Dev initially owns only a synthetic Clockwork Bird
document under the private data directory; cache/temp roots are distinct,
and it does not automatically discover or load a real user project. The
Windows Dev requires explicit `--offscreen`; otherwise it refuses before rendering. The application must independently verify its fixed session root, private NTFS/DACL owner and held token via Dev-only native admission. On Mac the same explicit flag uses Metal; without it the existing CGL desktop default remains. Unsupported platforms/backends fail closed without a window. Release does not accept this flag.

```sh
python3 "$GUI_TOOL" inspect --output-root build/InstalledDev
python3 "$GUI_TOOL" status --output-root build/InstalledDev
# Copy exact generation, frame, fingerprint and occurrence ordinal from inspect.
python3 "$GUI_TOOL" query --output-root build/InstalledDev --role treeitem --limit 16
python3 "$GUI_TOOL" children --output-root build/InstalledDev --id bone:0 --ordinal ORDINAL --limit 16
python3 "$GUI_TOOL" action --output-root build/InstalledDev --generation GENERATION --frame FRAME --fingerprint FINGERPRINT --id bone:1 --ordinal ORDINAL
# Reinspect after every admitted mutation; enter Animation before using timeline.
python3 "$GUI_TOOL" action --output-root build/InstalledDev --generation GENERATION --frame FRAME --fingerprint FINGERPRINT --id timeline --action set-value --value 500000
python3 "$GUI_TOOL" action --output-root build/InstalledDev --generation GENERATION --frame FRAME --fingerprint FINGERPRINT --id treeSearch --action set-text --value Wing
python3 "$GUI_TOOL" action --output-root build/InstalledDev --generation GENERATION --frame FRAME --fingerprint FINGERPRINT --id timelineSnap --action toggle
python3 "$GUI_TOOL" capture --verified --output-root build/InstalledDev --generation GENERATION --frame FRAME --fingerprint FINGERPRINT
python3 "$GUI_TOOL" rebuild --output-root build/InstalledDev
python3 "$GUI_TOOL" stop --output-root build/InstalledDev
```

Semantic queries publish bounded pages of actually visible clipped controls. Stage and hierarchy tabs, tree rows, clip list, viewport markers, and selected model items have app-authored roles/labels/states. Explicit visible row parent links are separate from duplicate viewport marker IDs; a hidden/collapsed/offscreen parent cannot be inferred. Integer slider values are microseconds (500000 = 0.5s), not coordinates; typed search is a bounded non-sensitive field and only its digest appears in context, and snap has explicit checkbox state. No arbitrary OS text input, OS focus, or hidden controls are advertised. A separately scoped, bounded set-text capability is exposed only in an active GUID metadata refactor modal, not general asset path editing; it validates canonical relative path syntax and uses the already captured revision/old-path guard on Apply. It never moves files.

Capture opt-in returns a verified receipt for the admitted exact frame/fingerprint, after native framebuffer readback and unchanged complete semantic publication. Host checks the private regular BMP, dimensions, size and streams SHA-256 against the returned file. This is a receipt of the drawn frame at capture, not a promise that all earlier visual pixels remained unchanged. Copy only the explicitly requested capture before stop. Dev frame/occurrence
validation rejects ambiguous, occluded, outside, stale-frame and stale-generation
actions. Dev is not a public remote service or arbitrary evaluate/file API.
Release has neither Dev import nor discovery/listener/inspector launch
arguments.

For a bounded actual package acceptance from an exact source snapshot:

```sh
python3 tools/VerifyEditorSupervisor.py --gui-tool "$GUI_TOOL" --wang "$WANG"
# Same actual packaged proof without an OS window:
python3 tools/VerifyEditorSupervisor.py --gui-tool "$GUI_TOOL" --wang "$WANG" --offscreen
```

For exact reviewed Windows x64 native app-mode PEs (host or Mac cross-built with the same frozen source/compiler/locks), invoke the bounded actual two-instance external proof on Windows without an OS window.

```powershell
pwsh -File tools/VerifyWindowsOffscreenDev.ps1 -DevExe <exact-dev.exe> -DevSha256 <sha256> -ReleaseExe <exact-release.exe> -ReleaseSha256 <sha256>
```

The probe creates only synthetic private roots and fixed token files, direct hidden child processes, local authenticated semantic queries/typed actions, actual distinct DX12 BMP frame receipt/hashes and exact close/cleanup. The current Windows app gate is actual cross-linked PE execution, not current-compiler host build/rebuild. Native visible input remains separate.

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


### Asset-specific isolated Dev fixture

An explicit packaged Dev-only `--asset-fixture` opt-in creates a deterministic
synthetic project with two registered asset GUIDs and two distinct attachment
references to one atlas. It never reads a real project or loads asset files.
The default Dev fixture is unchanged, and Release rejects this flag.
`tools/VerifyEditorAssetBrowserDev.py DEV_EXECUTABLE` installs a byte-identical
copy and launches two fresh private offscreen Mac sessions; it tests actual
semantic asset row query, search reflow, hidden selection/reveal, strict typed
path guard, refactor/Undo and verified capture. The final supervisor runner
invokes this focused gate against its already-built exact Dev artifact on
Mac. Same-source paired app-mode proof: source 20d100f97d3ab0ef4298e9b6090a9905a8a6a10439c92ccb7ad1cf0e1985c223,
compiler f9ea0fc28a1f58e8e5eb2f7cd89ec2563f19428b0724673b7f190b3a569d0504,
Release 574156fe1da944ae5aed0633916e6324ab0c4c90ce94647c9391cc8508f521dc
(inspector false, six negative flags), Dev
87869f26bfe0f906a8452c85072c8244b740ceb013dd9619f34cf5086e17c434
(inspector true). Default installed two-session offscreen regression also
passed verified capture, semantic tree, typed search/slider/toggle,
auth/stale/ambiguity and edit/Undo. No new physical input acceptance.
