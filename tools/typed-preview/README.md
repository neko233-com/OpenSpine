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

`wang.lock` exact v3 runtime `27c8cab671beb798fdf6a8b4e0ab937b9172baa3` and
GUI drawlist `acc59c534adce5744ac3db8d078e9b91f671b7ae`, SHA256
`48bb4a5e7017f61046c2c8bd214a97eb2a535d26552c7dedf3c75319c164845a`.
From this directory `pwsh -NoProfile -File PrepareFixtures.ps1` copies only
existing exact public tiny fixture bytes into ignored `Fixtures/`, refuses
changed or unrelated output. Exact named packages via ordinary verified Git
install using lock commits (`--reachable` for historical ancestor if needed),
then explicit `CWANG=0 wang run .`, `CWANG=0 wang build . -o Out`, run native
binary from here. No hosted fallback. Keep fixture/source hashes and output
outside user projects.

Actual Mac stock0 pure source strict15 modules/613 funcs/120 types ownership0,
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

## Actual typed Metal texture preview (macOS arm64, stock0)

The pure packet test above uses placeholder handles. The separate `GpuMain.wang`
entry uses **actual provider-issued immutable texture handles** and no raw FFI.
Run `CWANG=0 pwsh -NoProfile -File RunGpu.ps1 -Compiler /absolute/path/to/wang`.
The script creates a private temporary package from exact checked-in source,
lock and existing public fixtures, verifies the lock remains exact, builds the
native entry and executes it, then deletes its own scratch directory. It does
not update dependencies; install the exact locked packages first with
`wang get . --install rig --commit 27c8cab671beb798fdf6a8b4e0ab937b9172baa3 --install paint --commit acc59c534adce5744ac3db8d078e9b91f671b7ae --reachable`
(explicit `CWANG=0`). No system modal, user project, GUI root or hosted fallback.

Actual compiler core `2687a4bb978ebe3caae5696e5c030978fbe8f467`, executable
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

## Independent typed Editor profile: actual CPU workflow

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
