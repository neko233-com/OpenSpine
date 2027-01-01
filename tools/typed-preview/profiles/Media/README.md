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

### Exact timed APNG scene sequence

The additive `EncodeApngSequence` uses the same opaque matte scene cursor
and the locked WangImage full-canvas lossless stored APNG writer. It
returns bytes, dimensions, frame count, first source clip index and
reduced rational rate; the caller supplies the loop count. The delay
is the exact reciprocal of the frame rate, and both positive APNG
delay fields must fit uint16. APNG starts its sequence at the supplied
first clip frame and records no absolute clip timestamp in the file.
Before reading a scene frame, the helper checks the requested cursor
range/rate/shape, max 256 frames, aggregate logical RGBA reads up to
32 MiB, output up to 32 MiB and the image writer's abstract work cap.
The writer preflights its exact stored output size and work.
The wrapper consumes one owned scene frame at a time and does not retain
a raw frame history. This is not direct-to-file streaming or a process
RSS guarantee. If a read or encode fails after preflight, prior cursor
frames may have been consumed; discard/close the cursor. No partial
output, transparent scene, audio or other codec is implied.

To run just the new probe, use the same isolated Media copy below,
replace its manifest entry with `src/ApngSceneExportProbe.wang` and copy
that source in place of MediaExportProbe. Use the existing exact six
installed dependencies when available, without acquisition or lock
changes. The actual fixture used only Scene.spx, the original 117-byte
Art/Scene.png and the three 140-byte Expected RGBA files.

Actual stock Wang 1.1.0 Apple ARM64, explicit CWANG=0, exact Media lock
unchanged: strict ownership 86 modules, 2039 functions, 343 structs.
Source and native APNG-only probe stdout matched exactly (1973 bytes,
SHA-256 `de4c5eea4755a565b113a0ab8a3be317ac1f71e46301788daadce8c136cb8135`).
The locked APNG decoder produced all three 7×5 independent expected
frames and a one-frame nonzero-start subset byte-exactly. Each frame
reported delay 1001/30000, with loop 2 for the full sequence and
loop 0 for the subset. Output SHA-256:
- full 691 bytes: `5e2c26fbbefc1aa923419688a0bb324cc74c67ab8f377d13ad2b58996871caa1`
- subset 271 bytes: `c06dc48bcdf8fd09ff8e4479fed14ce62afc81b2b8b40f60cae2d90c99c69b79`

Exact small input/output/work boundaries, invalid loop, unreduced rate,
wrong range and an otherwise admissible scene rate outside APNG's uint16
range were refused without consuming frames. Owned staging cleaned up.
No historical JPEG/WebP/MOV probe rerun, external codec, root CLI
integration, file publication, GUI or other target claim.


## Exact source and reproducible gate

Use the Wang 1.1.0 candidate from [the agent guide](../../../../docs/AgentGuide.md).
This profile is independent of the older CPU/GPU root profile. Its v3 lock
SHA-256 is `44c15e43010d03d08d1125fc49c8d162d40269e1ad5cc335100cece56a0f5f59`.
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
    --install Image --commit f02c46cc901e5100945ace36faab9d0788e0c2ef \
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
