# Typed scene media profile

Independent optional build profile of `openspine-typed-preview` (not a second
distributed package), using one source authority under `../../src/`. The exact
tested manifest keeps the root build identity but selects `MediaExportProbe.wang`
and six locked Git packages. Ordinary CPU Main and GPU source-only profiles
keep their original two-package graph; never copy codecs into OpenSpine.

`MediaExport.wang` consumes bounded owned scene frames (top-down RGBA8,
EncodedRgb8, explicit alpha255 opaque matte), explicit reduced rational rate
and exact clip cursor range. `EncodeJpegFrame` (RGB24 baseline JPEG),
`EncodeWebpFrame` (VP8L literal lossless WebP), and `EncodeMovSequence`
(raw ARGB32 QuickTime) return bounded bytes and metadata, not an implicit file
write. MOV is a bounded batch, not streaming or compressed video. Source clip
PTS is absolute; a MOV subset starts at relative zero and records its first
clip index separately. No audio, transparent scene, physical GPU/window,
recording, codecs beyond these exact subsets, or user-project parity is claimed.

Before any MOV frame read, validate cursor/rate/range, frame/output/payload
budgets and sample duration. Preview output data stays owned; the wrapper does
not retain a caller-borrowed payload or add an intentional full-frame copy.
A failed request preflight changes no cursor; a failed mid-read may consume
previous frames and publishes no movie. The caller owns and closes the cursor.

## Exact official source graph

Required Wang 1.0.11 / v1.0.11, CWANG=0. The official generated v3 lock SHA256
`dc6d26a93b9c78b1d4ececd668021b6ea1e6c4d874b0b53312f0d28f7aea1456` binds:

- Rig: OpenSpine/runtime `b12ef3f39dd8daf4f10fd8ca93f21090a64367aa`.
- Paint: wang-gui/drawlist `7f4a92ae244e644515f46a5d27bddaf282774dac`.
- Image: wang-image `14831b180b402fad9a7f428cc12e1044a72c16c8`.
- Av: wang-av `e843ce7ccf262a7f1eb9258a272d1bd99e640ee5`.
- ByteCodec: wang-bytes `e5fda831df8bcdfb8f518cdf58fb2223ad042fce` and
  WangJson: wang-json `2251a7db0924db050484e8675f1cb55cd154744f` are the
  already-locked transitive revisions (historical source pins before the
  sidecar convention, not floated or rewritten).

All six installed Git origins and exact clean checkout commits were verified.
New profile and direct dependency toolchain sidecars declare 1.0.11. Resolve
the exact graph in a private cache, not a global update. On this compiler,
ensure the immutable transitive sources are installed first: from a clean
verified checkout of the pinned Av package, run

```sh
CWANG=0 wang get . --install ByteCodec --commit e5fda831df8bcdfb8f518cdf58fb2223ad042fce --install WangJson --commit 2251a7db0924db050484e8675f1cb55cd154744f --reachable
```

The Av lock must remain byte-identical. Stage this profile into a new owned
filesystem project directory with its `wang.toml`, `wang.lock`,
`wang-toolchain.toml`, and copy the five exact shared sources into `src/`:
`Preview.wang`, `EditorAssets.wang`, `SceneExport.wang`, `MediaExport.wang`,
`MediaExportProbe.wang`, plus the public tiny `fixture/` directory. No other
source or private asset is needed. Use the staged package directory (not a
single file). Install only exact root dependencies using the profile lock:

```sh
CWANG=0 wang get . --install Rig --commit b12ef3f39dd8daf4f10fd8ca93f21090a64367aa --install Paint --commit 7f4a92ae244e644515f46a5d27bddaf282774dac --install Image --commit 14831b180b402fad9a7f428cc12e1044a72c16c8 --install Av --commit e843ce7ccf262a7f1eb9258a272d1bd99e640ee5 --reachable
CWANG=0 wang check . --ownership --json
CWANG=0 wang run . > source.out
CWANG=0 wang build . --target native --no-plugins -o Out
./Out/openspine-typed-preview > native.out
cmp source.out native.out
```

The final lock must remain exact. The actual gate used Git-only metadata PATH
with all Git transports disabled after the explicit source acquisition.
For independent verification use `../../VerifySceneMedia.py` from this checkout
with actual VM stdout and SHA256, the staged fixture directory, and exact
published verifier files `scripts/verify-jpeg-fixture.py` from the pinned
Image package and `scripts/verify-mov-fixture.py` from the pinned Av package.
Supply explicit existing FFmpeg (and optional ffprobe) executables; this is a
maintainer-only decoder oracle, not a shipped runtime dependency. Example
(arguments are absolute paths in the staged/installed roots):

```sh
python3 VerifySceneMedia.py source.out SOURCE_STDOUT_SHA256 fixture JPEG_VERIFIER MOV_VERIFIER --ffmpeg /absolute/path/to/ffmpeg --structure-only-timing
```

The verifier requires exact published helper hashes. It independently checks
all three mathematical golden RGBA frames, JPEG entropy and decoded RGB
tolerance, WebP RIFF/VP8L literal tree and exact decoded RGBA, MOV atoms/raw
ARGB sample timing and independently observed FFmpeg frame PTS/duration.
Use `--ffprobe /absolute/path/to/ffprobe` instead of `--structure-only-timing`
if that tool is actually available.

## Actual scoped receipt

Official Wang 1.0.11 Mac ARM64, stock0 compiler SHA256
`da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b`.
Strict ownership zero diagnostics, 28 modules / 924 functions (raw SHA256
`c4e83e77a6adf1dc82772f3f05be91cdd669cbc846bfccfc201f7d4658695b32`).
Source and native emitted identical 6707 bytes, SHA256
`9c073ecd5033f803e9d1bc930a2afecac248b531d7adcab649f587b40d2a3009`;
actual ARM64 native SHA256
`e5d1a9467d1e665907affe8b9ae5430d7d428f6f779c1c5180a5ad42b1f79b03`.
All three independent 7×5 RGBA frames match exactly. JPEG quality100: 745B,
mean absolute RGB error 0.657 and max3. WebP318B exact RGBA. MOV1055B 3
frames and subset775B 1 frame, exact decoded RGBA. Sample delta1001 and
PTS0/1001/2002 in the full clip; relative PTS0 in subset; timebase1/30000.
Exact invalid cursor/rate/index/count/byte budget, alpha and geometry refusal
controls in the probe passed, including no consumption on bad request.
Independent structural/FFmpeg showinfo and pixel oracle SHA256
`f1e38c713ef997089021ea76a2b26419d115c2526eaf76d0aff10e07cbd03d44`.
Actual existing FFmpeg SHA256
`591260c945d0eef150e3bf82b0ef988bd36a9cecc18ff05d6679617159f0a95e`;
ffprobe not run. No WBC/full editor/other-target/hardware or audio claim.
