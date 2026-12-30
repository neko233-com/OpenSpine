# Isolated typed stock0 preview packet tool

Independent package using exact public OpenSpine CPU runtime and Wang-GUI
pure WGDL drawlist. Does not import or alter the editor, authoring, GUI root,
project files, or private assets. `Prepare` maps actual `Rig.Sample` ordered
triangle-list frames to canonical v2 packets: exact resource GUID/key + path,
caller texture metadata/parent handle, distinct binding identity, validate
all visible resources/geometry/tint/crop/finite coordinates/bounds and
≤4096 triangles before constructing any packet. Missing/wrong-path/foreign
parent/alias/malformed/overbudget returns empty; offscreen/subpixel no-op
counts explicit. Q8 screen transform y-up→y-down, normalized Q16 crop→full
image UV; nearest inward ≤1 Q16 tick at crop edges to avoid sampling neighbor.
Explicit cropped-linear unsupported until actual crop clamp/padded resource;
no silent downgrade. Pure handle metadata is NOT authority/general renderer
and no file or GPU call. Real provider must issue/validate actual texture
handles and parent lifetime; examples use deliberate placeholder handles.

Required exact Wang 1.0.11 (`v1.0.11`), declared in `wang-toolchain.toml`.
The ordinary root package canonical aliases are `Rig` and `Paint`.
Official resolver-generated `wang.lock` exact v3 runtime
`b12ef3f39dd8daf4f10fd8ca93f21090a64367aa` and GUI drawlist
`7f4a92ae244e644515f46a5d27bddaf282774dac`, SHA256
`54ff9d0c81d19a1fe1ff465534983e273ad1ac6651e076bd4fb3a748eed933d7`.
Do not update the lock or interpret historical lowercase names as current
runtime policy.
From this directory `pwsh -NoProfile -File PrepareFixtures.ps1` copies only
existing exact public tiny fixture bytes into ignored `Fixtures/`, refuses
changed or unrelated output. Exact named packages via ordinary verified Git
install using lock commits (`--reachable` for historical ancestor if needed),
then explicit `CWANG=0 wang run .`, `CWANG=0 wang build . -o Out`, run native
binary from here. No hosted fallback. Keep fixture/source hashes and output
outside user projects.

## Current root scope and historical receipts

Only the root CPU packet package, the scene-only package-entry probe and
source checking the offscreen GPU entry are part of the current 1.0.11
checkpoint. Historical acceptance records below describe their exact older
compiler/source/lock and must not be interpreted as current editor, GPU,
Dev/Release, other-platform or physical-input qualification. No old-syntax
fallback is provided.

### Actual official 1.0.11 installed-source CPU checkpoint

The root package was resolved by the official compiler with the exact two
public Git pins listed above, with no lock update. Both installed source roots
and manifests matched the previously tested runtime/DrawList source bytes,
and both had the exact toolchain sidecar. Validation used a private Git-only
metadata PATH with all transports disabled, `CWANG=0`, no external C tools.
Compiler SHA256 `da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b`.
Root CPU Main strict ownership passed (15 modules, 721 functions); Source and
Native output matched byte-for-byte SHA256
`a0fa762857396b2b0a243cca9ec24f972f778fc0d51d243c36dc9423735b32f3`.
Actual ARM64 native SHA256
`96895bf64b2e598b90b1d0130e3194604d88619891943cf55371b8f645c5b992`.
Existing crop/GUID/animation packet digests and rejection controls below
remained exact. `GpuMain` separately passed strict ownership (15 modules,
724 functions) as a copied filesystem package entry; no GPU invocation or
current physical provider claim was performed.

The exact DrawList pin now groups the RGB24/alpha8 tint into `Paint.TextureTint`
before `TextureTriangle`. This was the sole affected caller; no geometry,
wire-record or fixture changes. The prior official lock `d1464e1d919936f79973574e846384ed3e6bfbd5553822a85a96ef56b7c68722`
(paint `9f1891461a73ce5d61e8717f1ee14c688910896c`) remains historical: Main and Scene
current Source/Native stdout are byte-identical to those previously qualified
streams. Current strict raw SHA256 Main `b533d0973eb9d062aa62df5802c92b598c05d561e639a25dd67c17a75de1badc`,
Scene `6bc9c2991610ce7414457d0cbdc953c67cdbe1f3e0e31b8fb61e698d7c337168`,
and GpuMain `9b7e5645bc5d80502d9c9bc72b55134b1b559b4d83b66bc64c3be61e5d045173`.

### Scene-only opaque matte frame export

`src/SceneExport.wang` provides a bounded owned CPU cursor over a checked
source digest, exact selected clip/skin, resource GUID/path/digest and
explicit FPS rational, frame range, geometry and pixel limits. It reads only
the caller's validated project-relative PNG resources through `EditorAssets`
and renders the same `Preview`/DrawList triangle pipeline, never the editor UI.
Frames are top-down RGBA8, EncodedRgb8, alpha255 on explicit `OpaqueMatte`.
No transparent scene/pixel-copy elimination, file writer, codec, sound,
window or GPU support is claimed. `CanRead` preflights exact current cursor
shape/rate/index/count without consumption; `Close` and EOF fail closed.

To reproduce the independent scene probe, use a new owned filesystem package
copy; retain exact root `wang.toml`, `wang.lock`, `wang-toolchain.toml`, copy
only `src/Preview.wang`, `src/EditorAssets.wang`, `src/SceneExport.wang`,
`src/SceneExportProbe.wang` and `fixture/`, and set the copy's manifest
entry to `src/SceneExportProbe.wang`. Do not run it as a single-file source
with installed Git dependencies (the compiler correctly refuses that route).
After installing the same exact reviewed public pins in a private cache, run
`CWANG=0 wang check . --ownership --json`, `CWANG=0 wang run .`, and
`CWANG=0 wang build . --target native --no-plugins -o Out` in that copy;
execute the generated `Out/openspine-typed-preview` on the admitted target.
The three `fixture/Expected*.rgba` files are independent mathematical golden
frames, not captured user pixels. Compare each printed Frame row to its
140-byte expected array. `fixture/Oracle.json` states exact hashes, 7×5 stride28,
30000/1001 FPS, and numerator timestamps0/1001/2002.

Actual official Apple ARM64 strict ownership passed (21 modules, 805 functions),
Source and Native output both matched all three independent golden byte arrays,
SHA256 `5bdbdd77269d4c17bebd41866a507b8eb7fc9296f0262798b14b9ccfd27d2dfd`,
actual ARM64 native SHA256
`e3a49b4e3c56c742342cf3198713bfc764ee6ee6419bdf854ed653a077b72b66`.
The exact same installed lock was retained; bad digest/clip/range/transparency,
EOF and close controls also passed. No WBC/other-platform, full editor or actual
physical-device claim. For the separately qualified headless JPEG, WebP and MOV
export profile, see [Media](profiles/Media/README.md). Its six-package lock is
independent of this CPU/GPU root lock; no codec dependencies are added here.

Historical Mac stock0 pure source strict15 modules/613 funcs/120 types ownership0,
VM and native exact same real runtime→WGDL packet output:
- V23 trimmed rotated atlas/mesh: 6/6 triangles, Q8 transform and crop UV
  exact, SHA `0270bb18f4b014c9b5db1e85629812aca7cc840191d8e998c34d0af670d7b5ba`.
- V17 stable GUID resource binding, SHA
  `771d044c24f6abf5c753bc88411b8a65f279c6e4eadf48a2cb0893577c532fc8`.
- Public synthetic Clockwork Bird Flap runtime samples 0/0.5 distinct
  `111aa7631d8e481b4a8c397756b78c1e065eb15cb2bb035f0f722ba5009b578c` /
  `fa9b2c7e50287d56283c3f2be03269bc1013112e3f711774f0619566e4decdce`.
- Missing/wrong path/foreign parent/alias/triangle budget rejected, explicit
  culled frame and cropped linear refusal. Compiler SHA
  `0e5cca784e06c41dea1f259b2ca2af40bf61fbf2220c4f8d932457198c9f61b9`,
  actual pure native SHA `4ae99f3d12cd3b42327b00bb89312c5de3c06736f70b4fb592d119309736ec1e`.

## Typed Metal texture preview (historical macOS arm64 stock0 evidence)

The pure packet test above uses placeholder handles. The separate `GpuMain.wang`
entry uses **actual provider-issued immutable texture handles** and no raw FFI.
Run `CWANG=0 pwsh -NoProfile -File RunGpu.ps1 -Compiler /absolute/path/to/wang`.
The script creates a private temporary package from exact checked-in source,
lock and existing public fixtures, verifies the lock remains exact, builds the
native entry and executes it, then deletes its own scratch directory. It does
not update dependencies; install the exact locked packages first with
`wang get . --install Rig --commit b12ef3f39dd8daf4f10fd8ca93f21090a64367aa --install Paint --commit 7f4a92ae244e644515f46a5d27bddaf282774dac --reachable`
(explicit `CWANG=0`). No system modal, user project, GUI root or hosted fallback.

Historical compiler core `2687a4bb978ebe3caae5696e5c030978fbe8f467`, executable
SHA `454d33da279383ff1a10bf77bdf90ec0e17f8f60696655c9139491e3f5e98a4e`.
Strict check 15 modules/616 functions/120 structs, ownership0. Native probe
SHA `fff31947fc8f2362cc7a0f78b5512a15d8dc41e0b0b1ed4e14c19985d2ac3b64`,
source SHA `d88d431626cea1560058f1af6aeb1a1c6681f390c9dcf7f09800ae4e5a9d2f76`.
Actual small synthetic Metal readback (raw RGBA SHA256):

- Rotated, trimmed V23 atlas: 368 independent interior pixel checks exact;
  surrounding magenta is excluded; transparent mesh does not obscure crop.
  `2b7fb38c85b571ec2f7584da696a3b91bd6ad784ff1bdc98a5316db745aa0676`.
- Forged foreign texture metadata can pass pure shape validation, but the
  native provider rejects the entire packet and preserves the prior RGBA.
- V17 two distinct GUID resources, region plus half-alpha mesh overlap:
  exact center RGB 127/0/128 within one channel, alpha255.
  `05d39ca90bfbf6b9fa5413bdae5b692abdb407a8c0ef8eae31c80036e3e3c0f5`.
- Public Clockwork Bird Flap t0 and t0.5 distinct actual texture frames
  `b7e718d513279e339b8de959cbd96b25b5b0925462d528e8dca13d709493de17` /
  `e4f455291a478534f816dab4482d34bc6a0f25f1eb92adaefd55bc8e1cb56db7`.
- Explicit texture/surface closure. No actual private assets or OS windows.

This proves only bounded offscreen texture preview on Apple Metal. Visible
editor/window/input, general image loading/caching, v3 sampled material,
Windows/Linux provider and physical input remain separate gates.

## Independent typed Editor profile: historical CPU workflow (migration pending)

Editor and EditorDev are separate packages. The historical profile locks,
commands and receipts below are retained as history only, not valid current
1.0.11 ordinary source or fallback. Both profiles require separate canonical
source/dependency and actual current provider qualification.

This separate `profiles/Editor` ordinary staged package does not alter
the legacy OpenSpine editor, its Dev/Release entrypoints or the exact
previous preview lock. It uses the same checked `PrepareCanvas` ordered
scene layer, texture/GUID/path validation and Q8/Q16 UV conversion, with
owned Wang self-drawn hierarchy/inspector/grid/bone overlay and timeline
shell. No new triangle/UV implementation, no private editor assets or
source, no OS widgets/window. Synthetic explicit SPX27 native project
fixture, three bones and two public synthetic GUID textures. Current
bounded view accepts up to8 bones/4 resources and explicit Latin/Han
fixture labels, not full source editor parity or general text segmentation.

![Actual synthetic CPU readback after reviewed bone rename](profiles/Editor/fixtures/After.png)

Actual 800×480 raw CPU framebuffer, not desktop screenshot or UI mockup.
The selected bone now reads 网格 while its GUID and viewport geometry
remain exactly unchanged. Hinted custom Noto Sans grayscale masks,
immutable atlas draw batches, physical label clipping; previous atlas
references remain live until the new frame commits. Stable semantic
hits use `boneGuid:<guid>` (tree/viewport separate ordinal), `asset:<guid>`,
`rename:<guid>`, and enabled Undo/Redo. Exact current view revision and
source SHA guard pointer/agent activation of the actual registered hit;
stale frame is refused. Non-interactive tabs/timeline are layout only.

The pure session validates native SPX27/28 and explicit bone/asset GUIDs
using the shared runtime codec. Rename plan binds exact source SHA,
monotonic project revision, stable bone GUID, expected old/new names and
result SHA into PlanSha. Only the validated raw name field is spliced:
all other source bytes including authoring metadata remain identical.
Synthetic WGIE preedit/commit UTF8 observations are
**local draft only**; actual fixture preedit 网, commit 网格. Applying a
wrong/stale plan refuses, exact reviewed application yields one
Undo/Redo entry with same selected bone/asset. Old raw bytes and review
restore exactly, no source overwrite. Explicit scratch output
`Renamed.spx` is new-only atomic, repeated overwrite refused. No actual
physical IME, external Agent listener or integrated visible window.

Reproducible exact typed v3 Editor lock SHA256
`36f7431eac560e8319da13e3aaf96b4b64d98c401e84d82d2fd89133ec2b11be`:
runtime `27c8cab671beb798fdf6a8b4e0ab937b9172baa3`, GUI drawlist/input/
presentation/font-engine/atlas all one exact checkout
`4db1dab82b0002c307ce73fc48542eb6dc5fd077`.
Install the exact typed packages using `wang get` in an ordinary copied
profile (do not update a lock); see checked-in manifest, exact
`--install rig --commit 27c8cab671beb798fdf6a8b4e0ab937b9172baa3`
and repeat `--install paint|input|presentation|font|atlas --commit
4db1dab82b0002c307ce73fc48542eb6dc5fd077` separately, with `--reachable`
for exact historical ancestors. Then from this directory:

```sh
CWANG=0 pwsh -NoProfile -File RunEditor.ps1 -Compiler /absolute/path/to/wang -Font /absolute/path/to/NotoSansSC-Regular.ttf
```

The existing OFL font pin is
`d45f67f0a7c0ca3f256950777ce6a61cc7ce5f9696d02900cbbaac25f8aa7d16`;
runner verifies and copies it once into private scratch, not vendored
here. Exact fixture/lock and user-supplied compiler verified, new bounded
native stock0 artifact, scratch always deleted. Optional
`-ReceiptDirectory <new-directory>` copies only actual Before/Draft/After
RGBA and renamed source no overwrite. Actual raw artifact golden hashes
when using the exact verified compiler are checked automatically.

Actual compiler SHA256
`b0b70e536c15cfb93a9718e68f0fd65470ee0edc696f9b744ae5f0246e9d0c5e`,
strict25 modules/910 funcs/197 structs ownership0, native
`af6990814c49097f612a6534c584cb5b826489bf70d1ef5d9de5179174e34eb1`.
Actual all1,536,000 direct CPU RGBA bytes correspond to exact dirty tiled
regions under WGCP/1 reference cursor. Initial28/28 tiles then 12,17,15,15,
14,14 dirty only. Actual final Redo image equals original applied After
exact bytes. Per-stage measured ~22–33ms on this small synthetic test
including actual full CPU reference render, font atlas build/upload,
tile hashes/pixel validation and commit, not sustained visible FPS.

| Evidence | Raw SHA256 |
|---|---|
| Source fixture | `aed6044da58cb487dbacd32b3365a2fb94c152289676d70cd685861850e31e96` |
| Reviewed rename result | `c23b134d1858ba15113e94cbff1f3279b09dc18d5c9bc96d3902952092cd9c2f` |
| Reviewed PlanSha | `a06827eee0f0bb4290bdc4866d5e270d88b90fb91504bf504098d0fdb3f962a4` |
| Runtime scene packet before/after exact | `34cdbd1fa2bd1b0a19ec8a73a9f5b89d40f83a95df326b7bfcf380469c44da05` |
| Before RGBA | `e770fadd704add4772cb12ab8c574c66f0a432b718f42708a45ed2d96e9b2e6b` |
| Draft RGBA | `5640abb4b7722ce8e159bac5fbb32c8a0cbf0768ac4260ceb99efbf94c82d7b1` |
| After/Redo RGBA | `96b33dd6d8cd04f7ac3889f4fc7ac22e817631be667a3617530ca9a5bc199948` |
| After PNG (lossless raw encoding) | `6dc70d8d86a18a2c194eb188d726999566b2bd1ee18f09c185ac3d88ee02ac7c` |

All central viewport ROI bytes exact before/after rename with selected
GUID unchanged; old authoring source exact afterward. The original
separately locked preview packet four SHA values above remain unchanged
after scene factory extraction, actual offscreen Metal rerun 368 exact
interior samples and old crop/GUID/Flap frame hashes all identical,
new native original probe
`3e8332dbf08f427792702991df65611ed50923aed69179c8dd231ff5f9c6427a`.
No legacy raw bridge or hosted1 fallback.

## Actual typed animation tab, clip selection, scrub and owner-tick playback

The same small self-drawn Editor profile now has actual interactive
semantic Modeling/Animation tab hits, up to4 animation hierarchy bones/
4 clip rows, selected clip, physical timeline ruler/playhead, Play/Pause
and exact click-to-time. Clip identity is explicitly a stable SHA256 of
the unchanged clip name (not a persisted clip GUID); bone/asset GUIDs
and prior source/view stamp semantics are unchanged. Numeric Agent
`Scrub` accepts finite exact time in the selected clip, including the
endpoint; pointer hit maps physical timeline pixels252..610 onto
0..duration. Model time is not wall clock. `AdvancePlayback` takes
explicit owner-provided elapsed microseconds1..1,000,000, ≤64 wraps per
call; half-open loop preview wraps through time0 without gameplay
event dispatch. Play/Pause and stage/clip selection are view-only;
scrub stops playback and rename drafts are Modeling-only. Stale view,
wrong clip, out-of-bounds time and over-limit tick refuse. No raw source
or project Undo mutations for this animation preview.

Use the same exact profile/compiler/font and optional `-InstallExact`
(first setup only; exact pinned typed Git graph, no update/bypass):

```sh
CWANG=0 pwsh -NoProfile -File RunEditor.ps1 -Compiler /absolute/path/to/wang -Font /absolute/path/to/NotoSansSC-Regular.ttf -Animation
```

`-ReceiptDirectory <new-directory>` optionally retains only the five
actual Animation RGBA outputs, default stage scratch removed. Exact
synthetic fixture `profiles/Editor/fixtures/TypedAnimation.spx` raw SHA
`177585530ef5f614d6a5ca480e85fa88ca18bc7b44eeb744e4a9ec74fe124eb8`.
The previous rename fixture/lock/expected images remain unchanged.
No visible native OS window, physical controller/input, real playback
thread or original editor pixel parity.

Actual stock0 native compiler b0b70e53 (full SHA above), strict26
modules/921 funcs/197 structs ownership0, exact animation native
`32d6ff2f4d472861bc89173f4b85d8d2e5443e995a2f3037bf54956a8a103176`.
Actual rendered timeline playhead RGBA exact at x252/431/610/342 for
Move t0/0.5/1.0/0.25; endpoint→250000µs tick wraps once to0.25,
actual pause retains sample, actual second clip Return starts t0,
then Modeling restores exact setup viewport. Root positions 0,15,30,
7.5,-20 match direct sampled runtime and five scene packets exactly.
Eight rendered 800×480 frames, direct CPU vs dirty tiled RGBA exact
and WGCP cursor revision checks, dirty28/14/17/18/18/13/18/18 of28 tiles.
Scoped ~25–32ms stage includes full CPU reference render, native font
atlas, tiled compare/hash/commit (not production FPS). Raw source,
project revision1 and empty Undo/Redo exact throughout.

| Actual frame | Direct runtime scene packet SHA256 | Raw CPU RGBA SHA256 |
|---|---|---|
| Move 0 | `34cdbd1fa2bd1b0a19ec8a73a9f5b89d40f83a95df326b7bfcf380469c44da05` | `5c8a4d7d2ff27a987ac549a78e40fbb7766807727b5adda5d6896b817d4279de` |
| Move 0.5 | `67807a780d9b82062c1b612efbfd9786e73f2f97d81ab3e632d74b0578ecb739` | `6904a3dcc6c2e80ed2095dcd169ca6eea5a8f4213ee6895c03ef9ecf8f40335d` |
| Move 1.0 | `4d2b4d6a7ab7ae071c16a02bc8707b9e6a79560f2f41349f52b47a22fcd1d511` | `2b410a023c82c5c0081396ce4c831faca7e848ee7c3482337f56720ab8a49a7f` |
| Move 0.25 wrapped | `880379cf4bbe601dcecc5a502abf58cae34b5933975d319b6514f9c7ae63c369` | `5f67c471916011302bb11c32e82ab0537dda4d774ba5ef0053d7ee83052cd64c` |
| Return 0 | `2b70d577fbb62b261fb909868f6f0bdb3a269a101a8136a0b8e163549c98f369` | `ed4e94c21290066ec5f151ff8fdb5c16ad780fdf658c175c8dcbfabb5ba7fde8` |

The adjacent prior rename runner re-executed once with extracted
shared acceptance harness: strict26 modules/919 funcs/197 structs,
native `6c359aa10160e021d63a61056852ef50f99c289c8cac4d8264a7ce1b722f7d9c`,
Before/Draft/After RGBA and Renamed.spx all four prior exact goldens
unchanged. No broad legacy regression or code modification.

## Separate stock0 typed Dev profile and external Agent CLI

The new `profiles/EditorDev` is a distinct ordinary native app package,
not imported by the normal Editor profile. It pins the same six runtime/
GUI children plus exact existing `gui_dev` at GUI commit4db1dab; v3 lock
SHA256 `a3f67466577d6e6d6da9b3acd2f06171ab67228d558c60c72bf4aae5a1b8bf74`.
No raw pointer calls in the Mac entry; unused historical Windows ACL
adapter is pruned/not invoked, not whitelisted. Stock0 native Mac only
for this scope, explicit `--offscreen` CPU frames. Windows native private
ACL requires compiler-owned typed provider and is refused; no hosted1,
visible window, physical IME/input or external Agent arbitrary file/eval.

The owned app verifies the fixed Mac POSIX private run root, data/cache/
tmp directories, exact token and fixture/font pins, no public bind:
literal loopback only. The external launcher creates 0700 owned roots and
0600 distinct tokens, checks single-link regular capability files on
held handles; credentials never printed or passed in argv. Existing
verified Wang GUI Dev protocol and Python client/capture verification
are reused, not duplicated. Entire app is a bounded synthetic
`TypedAnimation.spx` session, no user project path. Default foreground
session max120s, exact owned child closed/reaped, scratch removed and
no automatic restart.

```sh
CWANG=0 python3 RunTypedEditorDev.py --compiler /absolute/path/to/wang --font /absolute/path/to/NotoSansSC-Regular.ttf --gui-tool /absolute/path/to/wang-gui/scripts/gui_dev.py
```

Use `--install-exact` for initial exact typed graph setup only, or
`--compiler-sha256` for an independently reviewed immutable compiler.
The launcher prints only the actual private session root, instance and
initial frame/fingerprint, not the token. In another local CLI process,
set ROOT to the printed private root and TOOL to that exact GUI client
script (SHA256
`28ca4981bc116bdea9226c20b351bf820aeb9fe68599f5b1b6fc1fa202002430`):

```sh
python3 TypedEditorDevClient.py --gui-tool "$TOOL" --session-root "$ROOT" inspect
python3 TypedEditorDevClient.py --gui-tool "$TOOL" --session-root "$ROOT" query --role treeitem
# Use the freshly returned exact FRAME/FINGERPRINT and actual ID/ordinal.
python3 TypedEditorDevClient.py --gui-tool "$TOOL" --session-root "$ROOT" action --frame FRAME --fingerprint FINGERPRINT --id 'boneGuid:GUID' --ordinal 0
python3 TypedEditorDevClient.py --gui-tool "$TOOL" --session-root "$ROOT" capture --frame FRAME --fingerprint FINGERPRINT
python3 TypedEditorDevClient.py --gui-tool "$TOOL" --session-root "$ROOT" close --frame FRAME --fingerprint FINGERPRINT
```

Exact ordered, clipped semantic hits and parent links from the actual
self-drawn CPU frame; bone GUID tree/viewport duplicate ordinals retain
their real geometry instead of guessing. `rename:<guid>` activation
opens the local editable draft with explicit typed `set-text` ≤128
UTF8 bytes, no synthetic keyboard/IME. `agent:review-rename` returns
full exact PlanSha/ResultSha while source unchanged. Apply control only
exists after review and current source/view match; current authenticated
frame fingerprint includes review receipt, app recomputes reviewed
plan before one Undoable commit. `agent:cancel-rename` cancels,
`agent:save-copy` writes only fixed private `data/Reviewed.spx` new-only
and refuses any later overwrite. Undo/Redo stable GUID selections.
Actual animation timeline slider advertises exact representable integer
microsecond `set-value`; no arbitrary floats or stale frame replay.
CPU capture holds actual accepted RGBA pixels, writes one bounded owned
BGRA BMP new-only, returns exact requested-frame receipt. Existing
external capture verifier independently streams file/header/SHA and
the acceptance additionally decodes BMP back to exact RGBA. No
physical screen or GPU capture claim.

Reproduce the actual paired installed native gate:

```sh
CWANG=0 python3 VerifyTypedEditorDev.py --compiler /absolute/path/to/wang --font /absolute/path/to/NotoSansSC-Regular.ttf --gui-tool /absolute/path/to/wang-gui/scripts/gui_dev.py
```

Actual compiler b0b70e53 (full SHA above), two separate native Mac
offscreen Dev processes at once from installed app artifact
`dd098d2518075e70ee2613ecb4c9dc6bd7de870910341cb3c446b463076e8c2a`,
strict29 modules/1019 funcs/210 structs ownership0,
inspector retained, only libSystem/libc++ imported. Ordinary installed
Release artifact
`e9e1454a9ff5248367b9320b664811ec3aca6218fb9d30c9b5ad6cd5e576fbf7`,
strict27/938/197 ownership0, exact original Editor profile lock,
inspector absent, actual `--agent` rejected before IO, normal rename
golden exact source/image and no readiness or listener.

Actual external auth invalid/cross-instance anonymous response;
tree query/parent link, duplicate-ID refusal, stale frame/replay,
actual asset and bone hit selection, typed draft, review and exact apply,
new-only save/retry refusal, Undo/Redo and **separate external CLI**
inspect/numeric timeline scrub0.5/verified CPU capture passed. Second
instance exact original snapshot/fingerprint and no saved file while
first changed. Both exact authenticated close and native child reaped,
all private synthetic roots and captures deleted. No token or private
user project included in public proof.

| Actual Dev proof | SHA256 |
|---|---|
| Exact plan (synthetic animation fixture rename) | `d273a645c12ef297e43029f0b0b8f9a43405e75cdbb8b8e1ce8f400830597b5a` |
| Renamed new source | `c365676d02a2f69a7ace82fac7d18be02feef00a5bd649b154c92281f5df3f38` |
| Reviewed rename actual capture BMP | `cd7cef56af2a941b32f674d3a7e6d82c42ae40d54846de2ae21b6870a11f966d` |
| Decoded exact CPU RGBA | `2953160272b817569eae74514029f372a5e188c262b48566f171e3f36bd1bc83` |
| Timeline scrub0.5 actual verified BMP | `43ffc9fe4d9182d18e9e41b22d88e4da5d0725077580b4deae762f7dd39112e4` |
| Decoded exact CPU RGBA | `56fc33c4cb38d08dc50c8fc0e888913562f08f78bb76ffca22814b7796659b56` |

The explicit Asset-staged launcher uses the same existing tested build/
start/close functions. General supervisor generation asset staging/HMR,
user documents, integrated native window, physical/editing IME and
Windows ACL profile remain separate. Prior public original editor source
and dirty legacy rotation work were not modified or used in native build.

### Actual digest-pinned PNG assets in the typed editor

`EditorAssets.wang` replaces fixture-only checker pixels for an explicit resource
admission path, without duplicating the existing compiler's
`png_compressed.decode_rgba8`. The caller supplies a permitted canonical relative
project root, a complete asset-GUID/path/encoded SHA-256 manifest (maximum four
resources), and the exact sampled runtime resources. Manifest order is irrelevant;
foreign GUIDs, mismatching paths and duplicate identities are refused. A held
regular-file read admits at most 1 MiB encoded per resource; strict RGBA8 PNG
CRC/zlib/scanline decoding admits at most 2 MiB decoded per image, 4 MiB total and
32 million work units per decoder invocation. No directory enumeration, ambient
filesystem grant, system codec, unbounded allocation or implicit placeholder.
The same `Preview.Prepare` preflights actual image dimensions and all sampled
texture crops before uploading to either CPU surface. No file read is performed
on subsequent animation scrubs of the accepted immutable texture set.

Run on an exact stock0 compiler and existing licensed font:

```sh
python3 tools/typed-preview/VerifyEditorAssets.py --compiler /absolute/wang --font /absolute/NotoSansSC-Regular.ttf
```

Requires the existing Editor profile's installed exact v3 graph (same lock
`36f7431eac560e8319da13e3aaf96b4b64d98c401e84d82d2fd89133ec2b11be`). The runner
owns a fresh temporary directory, bounded synthetic fixtures and cleanup; it
does not read a user project, publish generated screenshots, install an SDK,
rewrite the lock or fall back to CWANG=1. The two independently authored
compressed PNGs are 7×5 and 5×3 (200 decoded bytes total). Exact fixture SHA
and RGBA SHA are pinned in the probe; Region crop (1,1,4,2) actual opaque
colors occur at 1,800 and 360 pixels, no out-of-crop opaque region source
color occurs, and a real mesh source color is present. Semi-transparent source
pixels participate in the real renderer. Independent Python pixels and actual
Wang full CPU versus dirty tiled RGBA comparison both passed.

Mac stock0 actual compiler
`b0b70e536c15cfb93a9718e68f0fd65470ee0edc696f9b744ae5f0246e9d0c5e`,
native artifact `599faf69f6ffb84690341a57a52dbb6d94f136bd3c4ba2e3cd287d5033fc3fe9`,
strict 28 modules / 945 functions / 200 structs, ownership clean. Modeling,
Animation at 0 and 0.5 s rendered 800×480 with dirty tiles 28/14/17. Modeling
RGBA SHA `67ab935cd3822f946200647e64a438fc070394c4aaf6accb88dfd32fd2655909`,
Animation midpoint `aaf9da80518512240e44eb31b1457e31925d7246b1dec0233daaf5e178f328ef`.
Source and PNG files remain byte-identical, history empty. Wrong digest/path,
lexical escape, missing, symlink, bad CRC with correctly pinned bad bytes,
1 MiB + 1 oversized input, foreign surface and actual out-of-image atlas crop
refused before accepting a new frame. This is an independent actual PNG editor
fixture and reusable admission module; the earlier authenticated Dev fixture
still uses its original deterministic checker set. General project opening,
live resource reload, wide formats, OS window/IME, Windows typed provider,
actual physical display and full original editor parity remain open.

### Explicit staged real project in both stock0 Dev and Release

Both native profiles now accept an explicit `--project-manifest-sha <64 lowercase
hex>` (not an arbitrary project path). The already-owned private sandbox contains
the fixed files:

```text
data/Document.spx
data/ProjectManifest.tsv
data/Assets/<exact asset path from SPX>
data/Font.ttf
```

The manifest is canonical UTF-8/LF; the SHA is of its **exact raw bytes**:

```text
OPENSPINE-TYPED-PROJECT/1
source	<exact SHA-256 of Document.spx>
asset	<stable 32-hex GUID>	Art/Region.png	<exact encoded PNG SHA-256>
```

One asset row per actual resource (zero to four, no guessed identity); the
manifest itself is bounded to 4 KiB, source 1 MiB, each encoded PNG 1 MiB,
decoded 2 MiB each/4 MiB aggregate (see above). The current editor snapshot
admission is deliberately narrower than the runtime: canonical SPX/27 or /28
rigid transforms, bones, region/mesh attachments, static atlas rect/frame,
fixed draw order and project provenance/GUID rows; at most 8 bones (4 if
animated), 4 clips, 16 attachments, 512 triangles. Dynamic skin/attachment
switches, clipping, affine/constraint and other track modes are refused rather
than silently hidden. Initial and clip endpoint geometry/crop is checked;
each actual frame remains checked by the shared packet builder. Text is the
current exact licensed font/atlas gate, not universal font coverage. No live
asset refresh or renderer/window/physical-input claim.

The optional **maintainer-only** POSIX wrapper admits a caller-selected,
canonical absolute snapshot directory `--snapshot-root` (the directory
containing Document.spx, ProjectManifest.tsv and Assets/) together with
`--manifest-sha`. It opens only named files using held directory descriptors
and nofollow on every component, requires bounded singly-linked regular files,
checks all exact pins before copying into the existing owned private session,
and publishes new-only. No enumeration, process-wide permission grants, source
mutation or external fetch. This wrapper is not a Python dependency of the
ordinary native app or Wang GUI runtime:

```sh
python3 tools/typed-preview/RunTypedEditorDev.py \
  --compiler /absolute/wang --font /absolute/NotoSansSC-Regular.ttf \
  --gui-tool /absolute/wang-gui/scripts/gui_dev.py \
  --snapshot-root /absolute/canonical/snapshot --manifest-sha <manifest_sha>
```

Current accepted immutable compiler SHA256 is
`09803fa81da7b752a2cfe614bfb803eafa09d39b3b8a08ba068ea1d35592686e` (default
for the paired Dev tool). Both profiles use previous exact typed locks.
Ordinary Release accepts only the explicit snapshot option or its historical
zero-argument fixture: it writes fixed `data/Preview.rgba` new-only (one
offscreen frame), has no inspector/agent listener and rejects debug flags.
Dev uses the same admitted CPU frame and opens authenticated loopback only
after valid initial presentation; its context additionally exposes exact
`assetManifestSha256`. Existing synthetic default Dev remains available.
Reviewed rename and fixed new-only private save-copy retain all non-name
source bytes; the original manifest continues to identify the input snapshot,
not newly edited authoring output. Reopening an edited copy requires its own
new reviewed manifest.

Actual scoped proof (not a full regression) on Mac stock0:

```sh
python3 tools/typed-preview/VerifyTypedProject.py \
  --compiler /absolute/wang --font /absolute/NotoSansSC-Regular.ttf \
  --gui-tool /absolute/wang-gui/scripts/gui_dev.py
```

One actual native packaged pair with unchanged exact locks, strict Release
29 modules / 950 functions / 202 structs; native
`b43ed402284c3c342d61c7c36c8f822150e9a1d7d3bf87fe18dd19762f141360` (inspector
absent). Actual emitted Release object
`400114d54008524e1c27195c584b3d3dd358952cad52bbea172d26cc0b5ca733`,
744,148 text bytes/60,383 relocations. Strict Dev 31/1031/215 and native
`5c264ae63dccceff4b2111b148dd88da83ca77e07ec1069f614999842d6a201c` (inspector
retained), actual object
`a278b0494302ac8f636735493bb3cb7826e474ace259894f4d942f5c5a9bade0`,
836,524 text bytes/68,726 relocations. Prior b0b70 compiler refused the combined
Dev at the 65,536 relocation guard; current corrected exact linker accepts
the actual larger app and executes without hosted fallback.

Actual two private Dev sessions and ordinary Release used only the previously
published asymmetric tiny synthetic PNGs and a private fixture copy. Input
manifest `4f4ed896b19b62c3fde107e2eadc38692b8d916f2a41ec2d34884df54efb9e38`;
Document `09f208cbe6049ce0b98d636b6fff8dc1ccc3ae6efb7aa21ad1a7ef2d94084fb5`.
Release and initial Dev exact RGBA
`67ab935cd3822f946200647e64a438fc070394c4aaf6accb88dfd32fd2655909`;
actual verified Dev capture BMP
`5217d9f9a20745eb2c21686d05269b7e689a43f7ff26955be7303d9c3aad801d`.
Stable asset/bone GUID selection, stale action and cross-instance auth
refused, typed rename review plan
`e2ff6f5cbff2bc2988dc533a8299858d82b1ceb349525296b67fa8243352c68a`,
exact result `16c8b37cc5c0291c592b3d7f9b75a3ad9a8e88eefcfb664a2f2c28c6712b07ce`,
save copy no-overwrite, Undo/Redo and animation scrub 0.5s verified BMP
`c175a610c42d10af2742a71f1095e950a69a5f8e5878f0ac5d7847f8f6f0c02f`/RGBA
`4d56512347b242168077ed26f561e6b8a394f6ac64789b7f77fee8511e8daa19`.
Second instance unchanged, input manifests/SPX/PNGs exact, both authenticated
closed and reaped. Seven native admission negatives in each profile refused
before listener/output: wrong manifest, path, asset digest, out-of-image crop,
missing, oversized, corrupted CRC. Maintainer materializer separately
refuses wrong manifest/path/digest/missing/oversize/symlink/hardlink and
existing destination before publication. Prior ordinary Release fixture
goldens and no-manifest synthetic Dev startup still work in the same pair.
Only owned temporary files generated and automatically cleaned. No private
original project data, actual user project reads, physical visible UI, Windows
typed Dev or platform parity assertion.

### Explicit typed editor rigid key retime authoring

An admitted explicit snapshot enables a bounded rigid transform-key inventory
(64 key records per clip; source-only unsupported animated channel, including
native/sample cubic curves, is refused for this operation). Historical
synthetic profiles keep their exact default non-authoring layout. Each
occurrence is identified by `key:<clip-name SHA-256>:<bone GUID>:<raw float64
time hex>`; clip ID is deterministic name identity, not a GUID. On retime the
new occurrence ID is returned, and the exact selected ID is rebound through
apply/Undo/Redo. Key marker geometry is one lane per bone in Animation,
selected blue, draft ghost distinct. Dense marker hit regions are not
misleadingly registered when they overlap; Previous/Next key navigation
keeps occurrences reachable in stable source-record order.

Select an exact visible marker or use Previous/Next, then set the selected
key's actual registered `key-time:<key-id>` slider (integer microseconds).
A compatible draft is drawn as a ghost and the actual runtime evaluates the
candidate pose at the current playhead, while the accepted source and history
remain unchanged. The draft rejects same-bone time collision, unchanged,
nonfinite/out-of-range/noncanonical time and unknown key; different bones may
share times. Play is refused during draft. Select a different clip/bone or
Cancel to clear the draft; Undo/Redo use exact source-history snapshots.
`agent:review-key` returns exact source/result/plan SHA-256, and
`agent:apply-key` requires a still-current reviewed state. Agent uses a fresh
frame/fingerprint after each request (transport stamps may advance after
rejection), never assumes a visual gesture or private input. Exact operation
domain `openspine-typed-retime/1\n<SOURCE SHA>\n<project revision>\n<old key ID>\n<new µs>\n<RESULT SHA>`.
Candidate changes only the selected 16-hex time token in the original key row,
all other fields/rows/asset identities and setup geometry preserved. Same
runtime evaluator; no guessed source curve conversion or history mutation from
the preview. Commit is one Undo entry; fixed private save-copy new-only.

Actual isolated Mac stock0 scoped probe:

```sh
python3 tools/typed-preview/VerifyTypedKeyRetime.py --compiler /absolute/wang \
  --font /absolute/NotoSansSC-Regular.ttf --gui-tool /absolute/wang-gui/scripts/gui_dev.py
```

Exact compiler `09803fa81da7b752a2cfe614bfb803eafa09d39b3b8a08ba068ea1d35592686e`,
unchanged typed profile locks. Dev strict 32 modules / 1053 functions / 218
structs, ownership clean, native
`0150f1f390fae93c7f8b0f7081bb616fe3f3795a70331aaaf27dce3d8a9e834c`,
actual emitted object
`7a8fb16680345ece7de03baaa3d74f26fe478bacb67d21c3cb03d82400b6c3bb`
(text 868,596 B / 71,493 relocations). Adjacent normal Release strict
30/971/205 ownership clean, native
`509177b1410250c5a055cfdb150d40e473d5419edae30a4fbd6cdd770c126379`
inspector absent; previous ordinary zero-arg rename pixel golden unchanged.
A first probe assumed the transport fingerprint could not change after a
rejected action; corrected the harness to compare exact unchanged model/view
context and reacquire fresh protocol stamps. Only the affected Dev proof was
rerun (no duplicate Release build).

Actual verified native fixture root key time 1.0→0.75 seconds, separate bone
already keyed 0.75 and retained, root time 0 collision and out-of-range
refused. Actual selected marker blue at (610,425), ghost at (521,425), changed
runtime viewport with draft, Cancel restores entire original frame. Exact
source `123792c7c139411fde57b94f956826df12b66e1c596708536a9f18a604179b18`,
input manifest `0e5fc417184e6162a8b3952c4424d062a3cafa9c1b20e67e3704244eef951e56`,
review `4b888a6a9d5bd620e8b8c8aa79b7684a5d6e056931eb8361de30954b1e5f1be0`,
result `d519ab8449936d9bdb37065c1ef3764b2e818419c763459b1a51275350c12004`.
Baseline BMP
`a6622295290c48f27ac0914713c235ebba472816da161107254ae2bcb4c5d26e`,
RGBA `a253e4e71785ad94e4a30fd7fb63434a9d76331d78e29ac1825b52b009b9d9a9`;
draft BMP `a85e1b5b87c11bafaa0e7dd0b33d12071fe3b0f1380f3191bd3becdfcb2cb5e8`,
RGBA `837e6edb98a481c544105a4c48cc878a60c57d2aa664636239e0df329d3a8e52`;
applied BMP `7dbf0b5d275d38ef6f066f8ebdc201060f332cf532f85c1b87c756d0d9bc718d`,
RGBA `741400da1e85b2b9bab592abd7e5792f4df5e3f3ab6880a17dd8bad2d0946457`.
Draft and applied viewport exact SHA
`8839f9f0b7c4a309ddf3c5527b9e89755305332f92f6230489300de7c600909f`.
Stale Apply refused, saved raw bytes exact, no overwrite, Undo selects
original ID and restores viewport; Redo restores exact full frame and new ID.
Input SPX/manifest/PNGs untouched and authenticated session closed/reaped.
Only synthetic own fixture; not visible physical pointer/IME, full graph
editing/curve insertion, multikey ripple, dynamic track authoring, general GUI
or original editor parity.

### Exact selected rigid key X / Y / rotation value authoring

The same admitted typed project key occurrence now has actual Inspector X,
Y and R fields plus human-readably labelled minus/plus buttons (step one
position unit or degree). Numeric input is exact signed integer milliunits
(position) or millidegrees (rotation): initial explicit limits ±10,000 units
and ±36,000 degrees. An existing source value must be exactly representable
on this grid; otherwise that field is visibly read-only with no mutation
capability. No hidden rounding or loss of source precision. Each accepted
draft edits one axis only. A new draft replaces the previous uncommitted
axis draft; original source/asset manifest remain unchanged. Candidate
geometry is evaluated at the current playhead, checked for finite viewport
coordinates, and drawn with the selected field's distinct draft highlight.
Cancel restores the previous frame; Play and save-copy remain refused during
draft.

The actual WGDL hit IDs are bounded to 128 bytes. To keep exact stable identity
without truncating the full 118-byte key occurrence, subordinate controls use
`H = SHA256("openspine-typed-key-control/1:" + exact key ID)`:
`key-value:<x|y|rotation>:<H>` for semantic `set-value`,
`key-step:<x|y|rotation>:<plus|minus>:<H>` for actual button hits. The numeric
field deliberately has no fake pointer activation; use buttons for physical
coordinate actions or semantic typed numeric input. Selected key ID/time
remain unchanged across value editing; no retime, extra key, step-mask or
unrelated token is changed. The same Review/Apply/Cancel controls use exact
source and result SHA-256 with distinct value-plan domain:
`openspine-typed-key-value/1\n<SOURCE SHA>\n<project revision>\n<key ID>\n<axis>\n<signed integer milli>\n<RESULT SHA>`.
One source token is replaced per commit, one Undo entry. Retime retains its
existing distinct domain and exact identity.

```sh
python3 tools/typed-preview/VerifyTypedKeyRetime.py --values \
  --compiler /absolute/wang --font /absolute/NotoSansSC-Regular.ttf \
  --gui-tool /absolute/wang-gui/scripts/gui_dev.py
```

Actual one scoped final Mac stock0 paired build on compiler
`09803fa81da7b752a2cfe614bfb803eafa09d39b3b8a08ba068ea1d35592686e`;
unchanged exact typed locks. Dev strict 32 modules / 1061 functions / 219
structs owner clean, native
`5fe55f15626ab42805351c608c66dd98184c809e176da82d55b84892980bd702`,
emitted object `4e7071c6174e9830666f0efdc94f53a9b97dd8f8e9e054acc3364d911b8131c7`,
888,452 text bytes / 73,280 relocations. Release strict 30/979/206 owner
clean, native `96dc64662a455fd9bd7cb2fa73c6bb263f8aed56e6b10e4b4edb69b77193df64`
inspector absent; historical ordinary zero-arg Release golden unchanged.
The strict ownership gate rejected a borrowed Plan return; corrected to
independent owned snapshots. Actual first field selection also caught WGDL
128-byte hit admission; corrected bounded domain-separated IDs without
increasing caps. The final coherent scoped pair ran both retime and value
sessions. Retime's prior exact source/result/plan and viewport SHA remained
identical; additional Inspector fields naturally change full-frame hashes.

Value fixture is independent synthetic real-PNG project with non-grid
secondary bone X=18.0001 (field read-only, mutation refused). Input
SPX `4903abd6dcd8e79b3c05d26b0aa13ad64d6d52f8bba45b012b1cf71c3bbf74ac`,
manifest `b12da43efcfec9e68dbc64c8cd46a27bd7d08ebb78d280a95ce62606997d01da`.
Actual visible step Y+1 creates only a local draft, Cancel restores exact
frame. No-op, out-of-range, stale and unreviewed application refused.
Actual X=42.125, Y=−8.25, rotation=35.5 each draws the actual highlighted
field and a changed candidate viewport at 0.5 s. Candidate and applied
viewport match exactly. Three independent reviewed plans and results:

| Axis | Reviewed plan SHA-256 | Result SHA-256 |
|---|---|---|
| X | `daed332279a625d982a35b826ad84b05af4c9cfe4746520700afdce6e1e310ea` | `a3e7ce80d40e98683578e344055068499d9fdfbf0575da8a34d53631f1c5ba2a` |
| Y | `2c9095f3dcd66a794be6e2289223aa5eed3dfc7f7686ebd74983452ca494f887` | `3c06896d1755833084e725ba07ca818844db2cf07ea999630333d6ffc4c7aece` |
| Rotation | `93e45d367966c9f488a9c0fd4dab36a15a1b5ad2a63d49ff18e66ccd56a31ccc` | `f7ac481c3553371daa2c88fc595ee381a2db67351775b0d5a90404934efde63a` |

Final verified capture BMP
`5e00adf62d33a0b3a6a15c596beea9faa29b298036f3209e0f0893713fb79120`,
RGBA `f2bda0980a1439fbb7cf2dce1e89689b6aff35d71d267b1759722badd9ca6283`,
viewport `6307f887cc236aa9a35f3399c2e183025f24d6de61d7d30c312bdf5af01075da`.
Fixed new-only save exact raw 3 value tokens, old SPX and all PNG/manifest
inputs byte-identical; three Undo restore original source/viewport, three
Redo exact final source/full frame and same stable key ID. Both bounded
sessions authenticated close/reaped; only own temporary fixtures used.
These are typed offscreen actual controls and CPU pixel verification, not
physical pointer/IME, visible cross-platform window, arbitrary source
curves, key insertion/removal or full original editor parity.

### Canonical sampled key insertion and exact occurrence removal

The two typed Editor/Dev locks now reference runtime 1.8.0 exact
`45f9ee3eed8c3e0d6a54dfe72c2f12bb4bc3f014`, only the rig dependency changed;
GUI remains `4db1dab82b0002c307ce73fc48542eb6dc5fd077`. Fresh sanctioned
exact lock SHA Editor
`c81c7e0dd7544ce9a19a59de267902dd5350020b5ccb5a70481e2e042e447ff8`,
Dev `0b13ddcc5ed0c79296712d2fe450d771ae7dd6eed4f2d6943e18bc9859d9b536`.
The earlier independent Preview/GPU profile lock is unchanged.

In explicit compatible Animation scope, select a stable bone GUID and an
exact microsecond playhead. `keyInsert` adds a **local** sampled transform
key (not a world inverse) using the exact existing runtime
`Rig.SampleLocalTransform`: X/Y/rotation and preceding **outgoing step
mask**, no quantization of sampled values. New key uses the exact clip,
bone GUID and time identity; different bones may share times. Same-bone
collision, unknown/missing selected bone, off-grid playhead, >64 keys/clip
or incompatible tracks refuse; no hidden approximation. The insertion
control is unavailable at a duplicate/non-exact time. The structural draft
is green on the exact timeline lane and candidate pose is validated equal
at the insertion point. `keyRemove` removes only the exact selected key
row, including last key on a bone (falls back to setup for that unkeyed
track). Its draft red marker and actual candidate pose precede review;
Cancel restores original frame. Insert/remove uses existing
`agent:review-key` + fresh current `agent:apply-key`, one Undo each; no
implicit retargeting of structural draft through the transform controls.
Insert selects new occurrence; remove clears selection. Undo/Redo
rebind previous exact identities where present.

Review plan domains (newline-separated, final field result SHA):
- `openspine-typed-key-insert/1\n<SOURCE SHA>\n<revision>\n<new key ID>\n<integer playhead µs>\n<RESULT SHA>`
- `openspine-typed-key-remove/1\n<SOURCE SHA>\n<revision>\n<old key ID>\n<RESULT SHA>`

All four key editing operations now scan one source row at a time with
checked byte offsets and splice only the target row/range, preserving
prefix/suffix bytes and original key order, appending insertion within the
exact clip's key block. Current 1 MiB source snapshot, bounded raw candidate,
runtime validation and snapshot history remain transitional. We do **not**
claim TB-scale from this. See the separate [large project indexed/delta
transaction design](../../docs/TypedProjectStorage.md).

Actual one coherent scoped pair, prior retime/value and structural test:

```sh
python3 tools/typed-preview/VerifyTypedKeyRetime.py --values --structure \
  --compiler /absolute/wang --font /absolute/NotoSansSC-Regular.ttf \
  --gui-tool /absolute/wang-gui/scripts/gui_dev.py
```

Exact stock0 Mac compiler
`09803fa81da7b752a2cfe614bfb803eafa09d39b3b8a08ba068ea1d35592686e`,
Dev strict 32 modules / 1073 functions / 220 structs, ownership clean; native
`86be7e052f237dc22e39aa603e19e6f8f57aa4878626db41d2521c1eb7e72fb9`,
object `410b970bcaaebb52191fdbaee4fe62c14cdd443ff562c68ac39b28c56024a7b8`,
909,764 text bytes / 75,000 relocations. Release strict 30/991/207 owner
clean/native `90703761222a087cfce996c288d567b626a6e4023ec1508efb4bf99954ed8026`
inspector absent, actual text 808,132 bytes / 65,800 relocations; historical
zero-arg Release golden unchanged. Adjacent previous retime and X/Y/R exact
source/result/plan and actual viewport hashes unchanged with the byte-range
splice, extra controls change full capture. Initial strict check corrected
one array return mismatch, and first structural test assumed an exact
numeric capability at off-grid scrub; corrected to the exact actual
midpoint hit, reran only structural Dev. Same exact compiled artifact.

Actual real synthetic PNG structural fixture SPX
`946808451fe79ba84e7bbe9271ef7c2ce13c5c2f6ce2ba0e8c965398e85f3cf9`,
input manifest
`6d24cb3e7c790240cf347b6c305f8e6084662b05c883aaa49f5a6694a7bcb168`.
Root insert at time 0.5 exact local X0/Y0/R10 and inherited step-mask1;
Hand insert at same time exact local X18/Y0/R15/mask0 despite animated
parent and no prior Hand track. Both actual green ghost→blue marker at
their exact lanes; actual viewport unchanged at insertion. Collision
and off-grid playhead refuse. Removing original root endpoint at playhead
0.75 changes rotation/viewport, draft red marker and Cancel exact restored.
Removing only Hand key returns setup unchanged at that sample. Four exact
reviewed raw row operations (one Undo each):

| Operation | Plan SHA-256 | Exact source result SHA-256 |
|---|---|---|
| Root insert | `436401b107bc85dcc12773ba64452091e79dbadde4ae875bb0c65a6c33b57e1e` | `e4add5aa1a0b830e5c376c594666374fa80bbe66a77daf8e9241ec8d160a3e18` |
| Hand insert | `f738199b16e3e01d688366833f99f978870f22de968013945ea2b01a8c7afb40` | `7702925f536292a64bc8869e12ad63e7f7cec95bccb47ecccf4cdd634f9554c5` |
| Root end remove | `1d4307ea143d64a9ab95db5eb2ce948fa33c1bd06f748755c46d29db9a9c098b` | `9bde33a025665d2e544df6fbe150db13566c50fd2c9fbc60495f438e2cb0b15b` |
| Hand remove | `fb5929cd76b91ca8b8c3c3e4302ce77bf1b38d81f338b2c8d7735acffc3e1fe9` | `4bbc980ca89dae79a04c1424d12241a76ed4ee2088e5780dd5183bdb4b647602` |

Final actual verified BMP
`9a4a3837e34286e70edba1e00f4bba13e006f3c9d0ee84d2a248994493a356c2`,
RGBA `cefefb33fc14d40f2b94c36ee1d8b5934bf7b57e6282257b56f5d80fd4b7c6dd`,
viewport `705afa763974b481668d57f8e2d75c47579dbf95863a29b848882dfb794c1202`.
Save copy new-only exact original row insertion/removal bytes, original
SPX/manifest/PNGs untouched, four Undo recover original source, four Redo
exact final source/full frame, authenticated close/reap/cleanup. This is
not physical OS pointer/IME, general source curve splitting, huge project
production-scale or original editor full parity.
