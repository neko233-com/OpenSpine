# OpenSpine 0.2.0 stock desktop build

Wang 1.1.0 a6eaeb61 supplies the Apple ARM64 AppKit CPU window and the
Windows x64 Win32 CPU window. Both use the same Wang editor, 128/256 pixel
tiles and bundled Noto Sans SC. Follow [installer builds](WindowsDistribution.md)
for the exact package procedure. Run `openspine desktop-check` on the installed
executable for two native paints, a resize and complete tile readback.
The second paint exercises a Chinese search field. On Apple ARM64, WGCP/3
commits the focus owner, x, y and visible caret height with the frame.
The search and rename bars are 16 and 26 logical points high before
clipping. Moving the window invalidates the input context coordinates.
Height-only updates keep marked text. Empty or fully clipped bars are
inactive. AppKit sends marked
text, selection, commit and cancellation through WGIE. Windows uses WGCP/1.
Manual IME interaction, reconversion, full shaping and Retina
backing scale remain unverified.

Use Command or Control + F to select the tree filter. Shift + arrows selects
whole graphemes. Home and End move to the field edges. Backspace and Delete
remove the selection or a neighboring grapheme. Select all with Command or
Control + A. A marked span temporarily overlays the selection. Confirming
a candidate changes the draft. Press Return separately to accept a rename.
Outside a field or drag, Command or Control + Z undoes a project transaction,
Shift + Z with the same modifier redoes it and the modifier + S saves to
the open project path.

Drag through a field to select whole graphemes. Escape or focus loss
during selection restores the original range. Long fields scroll as the
caret reaches an edge. Command or Control + R selects the current name
for replacement on an editable setup bone with a persistent GUID.
Within a field, undo and redo restore text and selection for up to 32
changes. Candidate confirmation counts as one change. Escape during
composition drops the marked text. Once the field loses focus, project
undo resumes. On the animation timeline use Left and Right for 30 fps
preview steps, Shift with an arrow for adjacent rigid keys on the selected
bone, and Home or End for the clip boundaries. Seeking keeps a zoomed
playhead visible. The preview grid does not retime stored keys.

Use PowerShell 7 for the Windows steps. The historical Windows desktop snapshot uses the exact
Wang 1.1.0 local candidate identified by [StockWindows.json](../profiles/StockWindows.json).
The source revision is `cbc0c2f80b5b16fc73388fc451912b3cd1f9c2ad` in the
Wang repository. This is a candidate build. It does not change the global
Wang channel or require an external C compiler to build OpenSpine.

For the current pure Wang media policy, exact CLI pins, Apple ARM64
evidence, unsupported inputs and regression commands, see the
[agent guide](AgentGuide.md). The Windows receipts below apply to their
original build. A cross-linked PE requires independent Windows execution.

## Current unified stock candidate

To qualify one clean current source snapshot (locked cache already
installed), run the maintainer verifier:

```sh
python3 tools/VerifyCurrentStockEditor.py build/stock-mac/wang "$(git rev-parse HEAD)"
```

The verifier pins the official Apple ARM64 compiler SHA-256, checks the
tracked source and lock before and after one CWANG=0 native unified build,
then runs a 117-byte tracked original Wang-generated PNG fixture, a
two-reference missing asset repair and a generation-pinned bone inventory
through the actual CLI/MCP executable. Python only transports and checks
bytes/JSON; it does not generate or decode media. An empty PATH prevents
external tool fallback during the executable smoke. The scope is eight
positive/refusal controls, not a comprehensive desktop regression.
The new-only ignored candidate directory retains one binary and
receipt; temporary build and fixture files are removed.

The actual checkpoint used OpenSpine `9d2e9f972971edec77e0b34e679c2389ce111485`
(tree `a12fb8fb70c47893be7c8a6e8fa00db10a37c854`), Wang compiler
`dc88d44c4058109838ec7199960cabbd9400c867af90cddc46ca29cb2a273070`
and root lock SHA `8df96a5db5ba7e69b6313ff03bbd064f0622b81937f73e24ab2d30d039bae16c`.
Native output: 5,744,656 bytes,
SHA-256 `9e257e801ef0498ec762b85c82878fcd52faf8ede57512ee38c69ac77437eea3`,
receipt `177a206089712bbb124ad9b57d9fc40c85ddaf80e135b0a3426cfc88480cf8bd`.
All eight smoke controls passed. This qualifies a packaging input, not
a visible window, real keyboard/IME, installed application, DMG/MSI,
Windows target or public release. Do not substitute this binary for the
existing installer or change historical package pins without a new
reviewed package and verification.

## Reproduce the build

```powershell
$env:CWANG = '0'
./tools/BuildWindows.ps1 -Compiler $Wang -CompilerSha256 $CompilerHash -InstallExact -Dev -Msi
```

The script uses the frozen local snapshot if present, then the sibling
`../wang/target/release/wang.exe`. An explicit `-Compiler` path takes priority.
For a separately reviewed build of the same version, supply its independently
verified `-CompilerSha256` as well. Stop on mismatches. The script uses Git
for exact named dependency acquisition only when `-InstallExact` is set.
The root includes the byte codec and JSON aliases for explicit fresh-cache
provisioning. The exact branch ancestry option admits only the reviewed
lock commit. Later runs can omit acquisition. GUI, input, presentation and
the Dev inspector share one source revision.

- `-StageOnly` prepares the isolated source, lock, icon, OFL license and pinned
  font. The stage uses the Git lock so type identities agree with Apple.
- The standard build runs `wang build-bin src/EditorMain.wang --mode server --no-plugins -o build`
  under `build/appstage`. The only shipped Windows x64 app is
  `build/appstage/build/openspine.exe`. Validate and production-check run on it.
- `-Dev` builds a separate, unshipped `build/devstage/build/openspine-dev.exe`.
  Its private NTFS session must receive the same verified font.
- `-Msi` produces the Windows x64 installer with embedded CAB and exact
  asset checks. The output must be new. Set `-PackageDirectory` to select
  the destination under build/. Use `-InstallerPlan` alone for a dry run.
  See [MSI and DMG instructions](WindowsDistribution.md) for the current
  installer module pin, per-user directory rules and host verification.

## Rendering and data boundaries

The CPU painter uses 128 or 256 pixel tiles and WGW1 metrics. WGCP writes
only changed tiles, retains the last committed snapshot on cancellation
and verifies actual client readback in native probes. The provider accepts
at most 4096 backing pixels per dimension, 8,388,608 pixels and 256 tiles.
Ctrl+1 through Ctrl+4 request logical sizes. A request can fail when current
DPI, a maximized window or a device budget prevents the requested extent.

The editor uses original Apple style tokens and explicit opaque CPU chrome.
It cannot claim D3D12, WARP, sampled glass or full Unicode shaping. The
bundled Noto Sans SC face is verified page by page. Scalar glyphs are
unhinted. Native Windows text commits are distinct from IME preedit.
PNG textures use the checked noninterlaced RGBA8 path with consecutive IDAT.
An unavailable preview keeps the existing solid scene representation.
Project assets are read only on explicit admission. The application
directory is a path hint, never authority to edit the asset directory.

## Portable workspace PNG and MCP

```sh
export CWANG=0
wang build-bin src/Main.wang --mode server --target linux --no-plugins -o build/linux
./build/linux/openspine export-workspace examples/ClockworkBirdMeshPreview.spx Frame.png fonts/NotoSansSC-Regular.ttf animation Flap 0.5
```

Run the second command on the corresponding target, from the extracted
package directory using its executable path. Supply a new PNG output and
an explicit copy of the pinned font. Choose `modeling` without clip or time,
or `animation` or `graph` with an exact clip and in-range decimal seconds.
The frame is a new 1280 by 800 CPU rendering. It fits the selected pose,
leaves scene texture admission off and does not capture the OS desktop.
The persistent interactive camera stays anchored to setup while scrubbing.

MCP adds `openspine_export_workspace` with path, output, font, mode and
optional clip and time. `openspine_production_check` executes the CLI's
four bounded checks. The transport limits one request to 2 MiB, validates
UTF-8 after reassembly and discards an oversized line through its newline.
New binary, media, runtime and image-copy destinations use exclusive atomic
publication. An existing output remains unchanged.

## Verification

Run `wang test tests --strict -j 1` and its `--native` counterpart on a
single frozen stage. The targeted `tests/NativeWindowProbe.wang` covers
real Win64 dirty updates, failure recovery and event replay. The optional
`--memory` argument isolates replay and CPU transactions. The bounded
`tests/ResidentProbe.wang` exercises 48 animation frames without user input.
The release boundary verifier rejects debug arguments before window creation.

For the Windows Dev probe pass the exact independently reviewed Dev and
Release PE hashes to `tools/VerifyWindowsOffscreenDev.ps1`. It uses
fresh, owner-only NTFS roots, per-instance local authentication and
synthetic projects. ReFS, redirects, extra ACL entries, malformed tokens
and multiple hard links are refused. No physical keyboard, IME, GPU,
Mac or Linux native window evidence follows from the Dev probe.
