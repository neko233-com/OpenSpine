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
Actual small synthetic Metal readback (SHA of the lowercase RGBA hex encoding):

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
