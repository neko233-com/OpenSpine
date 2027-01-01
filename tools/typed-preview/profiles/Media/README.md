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

## Exact source and reproducible gate

Use the Wang 1.1.0 candidate from [the agent guide](../../../../docs/AgentGuide.md).
This profile is independent of the older CPU/GPU root profile. Its v3 lock
SHA-256 is `caf10e2b8ee0dea0527e6f0c0dd7ec2b7ef76f4c3953a128483545d1774c6fa6`.
Use the exact six Git revisions in the lock. Install ByteCodec and WangJson from
the root graph first if a fresh cache needs the transitive sources. Only
the four direct aliases below are accepted by the profile installer.
Keep the pinned Rig and Paint subpackages separate from editor dependencies.

Start at the OpenSpine root with the verified compiler first on PATH.
Use a new owned directory. The commands below run the same source through
both Wang execution modes without any system codec or player.

```sh
export CWANG=0
mkdir -p build
stage=$(mktemp -d "$PWD/build/media.XXXXXX")
profile=tools/typed-preview
mkdir "$stage/src"
cp "$profile/profiles/Media/"*.toml "$profile/profiles/Media/wang.lock" "$stage/"
cp -R "$profile/fixture" "$stage/"
for module in Preview EditorAssets SceneExport MediaExport MediaExportProbe
do
  cp "$profile/src/$module.wang" "$stage/src/"
done
(
  set -e
  cd "$stage"
  wang get . --reachable \
    --install Rig --commit b12ef3f39dd8daf4f10fd8ca93f21090a64367aa \
    --install Paint --commit 7f4a92ae244e644515f46a5d27bddaf282774dac \
    --install Image --commit 635bf35761dbc6ffb833d1de05c202a08ef1dbb2 \
    --install Av --commit 4cac3997b17d9862e779b0392f14752e440ae10b
  shasum -a 256 wang.lock
  wang check .
  wang run . > source.out
  wang build . --target native --no-plugins -o Out
  ./Out/openspine-typed-preview > native.out
  cmp source.out native.out
  shasum -a 256 native.out
)
```

[MediaExportProbe](../../src/MediaExportProbe.wang) performs the checks
inside Wang. It compares to the public 7×5 reference frames, checks the
JPEG error bound, requires exact lossless WebP pixels and verifies the raw
ARGB MOV samples, track type, timebase, sample table, range and subset.
The fixed layout assertions apply only to this writer. The movie uses
30000/1001 fps. Test preflight failures leave the cursor unconsumed.
This is separate from the 30 fps JPEG MOV in the public CLI.

On Apple ARM64 the two outputs matched at 6,707 bytes, SHA-256
`9c073ecd5033f803e9d1bc930a2afecac248b531d7adcab649f587b40d2a3009`.
After verification remove only the fresh stage created by this run.
