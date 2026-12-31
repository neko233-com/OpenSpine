# OpenSpine headless Wang runtime

`openspine_runtime` is an independently consumable Wang package under this
repository's `runtime/` subdirectory. It uses the same checked model codec,
affine pose, skinning, event collection and clipping geometry as the editor,
without a GUI dependency. Required compiler: exact Wang 1.0.11 (`v1.0.11`),
see `wang-toolchain.toml`; the code-visible dependency/import key is
`OpenSpineRuntime`, while the distribution name remains `openspine_runtime`.
No file loading, image decoding, network access or renderer is performed by
the public runtime API. The host owns these services.

## Bound vector paths

Use `ParseVector(svg)` on owned text, then
`rig.SampleVector(doc, clip, seconds, leftDensity, rightDensity)` to get
ordered filled layers with directed edges in viewport coordinates. Check
`Error` on both results. Pass the same pixels-per-unit value twice for a
single viewport. A setup sample uses `"-"` and time zero. The host handles
fill rules, clipping and display. See the [SVG subset and resource
limits](../docs/SpineProject.md) and [Luna](../examples/Vector/Luna.svg).
SPXR does not embed the SVG.

## Reproduce a pinned dependency

In your game's own ordinary `wang.toml`:

```toml
[dependencies]
OpenSpineRuntime = { git_package = { origin = "https://github.com/neko233-com/OpenSpine", branch = "main", subdir = "runtime" } }
```

Install a reviewed full commit ID explicitly with a Wang compiler supporting
typed Git packages: `wang get . --install OpenSpineRuntime --commit <full-commit>`.
Keep the generated `wang.lock`; do not silently refresh it. A development
checkout can use a local `path` dependency targeting the `runtime` directory.

```wang
import OpenSpineRuntime;

fn DrawOne(binary: bytes) {
    const rig=OpenSpineRuntime.Parse(binary);
    if (!rig.Ok) { Io.Println(rig.Error); return; }
    const frame=rig.Sample("", 0.0, "");
    if (!frame.Ok) { Io.Println(frame.Error); return; }
    for i in 0..frame.Surfaces.Len() {
        const surface=frame.Surfaces[i];
        // Host submits triangle-list XY, normalized UV, texture resource.
        Io.Println(surface.Id+" "+surface.Key);
    }
}
```

`Rig.Sample(clipName, seconds, skinId)`: empty clip selects setup at time
0; empty skin selects persisted default. Explicit skin and clip names are
checked; out-of-range times refuse (no hidden clamp/wrap). Returns an owned
bone snapshot with affine matrix [A B; C D], translation X/Y, and a draw-order
triangle list per visible surface. Each surface reports attachment ID, stable
resource key, relative path, full image or integer atlas rect, straight RGBA
tint and byte RGB/opacity. UV is normalized within the reported crop; when
`Crop=false`, UV is normalized across the full image. Host uses the actual
image size and crop bounds, checks decode budgets and resolves paths relative
to the intended asset root without following untrusted redirects. Host
combines texture RGBA with tint once, uses a blending-appropriate GPU pipeline,
and does not render the mask itself. Clipping already modifies model-space
triangles and UV. A budget of 196,608 generated triangle-list vertices
(65,536 triangles) per frame produces an explicit failure rather than partial
output. Snapshot arrays are ordinary owned records, not a streaming or GPU
palette API.

`Rig.Resources()`, `Clips()`, `Skins()`, `Manifest()` return independent
data; `EventsBetween(clip, from, to, wraps)` returns bounded chronological
forward/wrapped occurrence snapshots. Game/engine controls time and dispatch.
The internal model field is implementation-only and not a stable mutation or
reflection API; callers must not construct/fabricate or mutate the private
logical state of a parsed rig.

### Two-clip crossfade (runtime 1.1)

`rig.Blend(fromName, fromTime, toName, toTime, weight, skinId)` accepts
two independently valid absolute clip times (setup is empty name/time zero)
and finite weight 0..1. At exactly 0/1, the matching ordinary `Sample`
is returned bit-for-bit. Intermediate samples evaluate each local translation,
signed scale and shear linearly and use the shortest rotation arc (exact
180-degree tie follows -180). Compose parent-first **after** local interpolation;
the supported static rigid two-bone IK solves after the blended root pose.
Each persisted mesh influence samples its source deformation (including the
source float32 addition/absolute mode) before interpolating local positions
and performing weighted skinning. Effective straight RGBA tint interpolates
once. The selected skin is shared by both clips. Attachment visibility/selection,
logical draw order and clipping end use the source time at weight <0.5 and
destination at >=0.5; clipping polygons use blended world geometry. This is
a discrete switch, not a visual dissolve for different attachments. No events
are emitted implicitly during blend: query `EventsBetween` on the
gameplay-authoritative track and manage event ownership, normalized transition
progress, clocks, interruptions and loops in the host. Blending is an explicit
runtime-native policy, not an assertion of original editor mixing behavior.

## Export and wire v1

```sh
openspine export-runtime Character.spx NewCharacter.spxr
openspine export-resources Character.spx NewCharacter.json
```

Each command is a separate, exclusive new-file atomic publication. Existing
destinations/links fail; two competing same-path publishers cannot replace one
another. This requires the canonical Wang binary no-replace API introduced in
core commit `090eaf2987b3d6d4fb599a79d82e02e745c201cf`. Source project and assets
are unchanged; no automatic asset copy or atomic pair transaction is promised.
Verify the resource manifest's `payloadSha256` against the binary's digest.
Read `rig.WorkingSpace()` and use `rig.WorkingTint(surface)` for a straight RGBA shader uniform in that space. Surface RGB itself is sRGB-encoded. The manifest declares workingSpace, textureEncoding, tintEncoding and alphaMode. Missing keys on older manifests mean gamma, srgb, srgb and straight respectively. See the [engine handoff guide](../docs/ColorSpace.md). Only Linear projects require SPX/32 support.

The host can instead obtain `PackProject(nativeSPXText)` with bytes and the
matching manifest in memory. Explicit export rejects JSON editor input; first
use the checked native conversion.

The bounded byte envelope is **not an optimized binary skeletal codec**:

| Offset | Encoding |
| --- | --- |
| 0..7 | ASCII `SPXRBIN1` |
| 8..11 | Unsigned big-endian canonical payload byte length, 1..1,048,576 |
| 12..75 | 64 lowercase ASCII hex SHA-256 of payload |
| 76..end | Canonical UTF-8 native SPX/1–32 runtime-only payload |

No trailing bytes; invalid magic/length/UTF-8/digest/schema,
noncanonical re-encoding, author records and unused asset GUID records refuse.
Source-import metadata/asset-root spelling, artist clipping display color,
mesh author hull/edge/size metadata, unused catalog entries and editor revision
counter are removed or normalized only in the derivative. Semantic geometry,
weights, resource paths/GUID bindings, retained source timing/curve data,
active skin/default, IK/affine/clip/event data remain. A resource key is
`g:<canonical32hex>` when a stable catalog GUID exists, otherwise
`p:<canonical relative path>`. Multiple attachments can share a resource
key while retaining distinct attachment IDs/crops. Manifest records
`schema="openspine-runtime/v1"`, `payloadSha256`, resources and attachment
bindings/crops; no implicit file contents, integrity proof of external image
bytes or AOT GPU pipeline is included.

Actual independent VM/native package acceptance, original synthetic source,
export fixtures and consumer are exercised by
`python3 tools/VerifyRuntimeExport.py <built-openspine> --wang <exact-compiler>`
from repository root. The optional `--runtime-commit <full-commit>` exercises
exact public Git subpackage installation rather than local source.

This is a bounded CPU runtime for the implemented source subset (normal affine
scale/shear, region and weighted meshes/deform, logical order/skin, one convex
mask, RGBA and forward events). The app's supported SPX subset is authoritative;
unsupported source constraints, clipping variants, multi-track/additive mixing, broader
texture formats, compact zero-copy packed data, GPU skinning, multithreaded
renderer integration, web/mobile/native performance and external engine
integration remain separate gates.

### Runtime atlas frames (1.2.0)

Runtime package 1.2.0 decodes SPX/23 rotation/trim while preserving the
SPXRBIN1 envelope and old payloads. Manifest crop objects add
`originalWidth`, `originalHeight`, `offsetX`, `offsetY`, `rotation`
only for atlas frames; the existing crop width/height are **physical packed**
dimensions. UVs in returned Surface vertices are already crop-local packed
coordinates, 0..1, top-origin. Apply only the physical crop transform to
sample the atlas page; do not rotate or trim a second time. The same CPU
geometry is used in editor preview and clips original UVs to transparent
trim margins prior to model-space masks. This is a bounded native policy,
not a claim of identical original-editor sampling outside the trim. PMA,
repeat, custom sampler transfer, packing and GPU runtime remain unsupported.
Use a reader supporting SPX/23 for these new payloads; older readers reject
the unfamiliar native SPX version, not silently reinterpret it.

### Independent IK constraints (1.3.0)

SPX/24 holds 2–32 independent rigid two-bone constraints. The
parent-first evaluator keeps a separate solved joint for each stable
constraint, including interleaved root/child storage. Both ordinary
sampling and local-pose crossfade use the common solver. Each ID has a
static world-space target and explicit bend. Coupled chains (shared
constrained bones or ancestor-constrained roots), affine IK and child
translation keys outside contiguous setup refuse. Earlier single-chain
native formats remain byte-exact. The SPXRBIN1 envelope is unchanged;
SPX/24 payloads require 1.3.0 or later readers supporting this version.

### Animated IK target/mix (1.4.0)

SPX/25 provides optional setup mix and independent per-clip world X/Y/mix
key tracks. Runtime sampling uses one dense key pass per clip and
linear/stepped, setup-before-first and hold-last semantics. Crossfade
blends sampled target and mix before solving. Mix zero is exact authored
FK, one is exact previous rigid solver, and partial mix interpolates
local root and child angles via shortest arc, keeping both contiguous
segment lengths. Explicit target-bone input, ordered coupled constraints,
softness, stretch and cubic tracks remain outside this contract. Earlier
valid native payloads remain readable by 1.4.0, SPX/25 requires this reader
or later; SPXRBIN1 framing unchanged.

### Independent target bone (1.5.0)

SPX/26 adds exact constraint ID to bone-index bindings. Target position
is parent-first rigid FK from an unconstrained branch, evaluated after
local pose interpolation and before IK. All target ancestors are outside
constrained roots, so target pose cannot depend on solve order; shared
unconstrained ancestors are permitted. World X/Y keys and bone binding
cannot coexist; mix still uses the shared SPX/25 contract. No affine or
ordered coupled IK, no stretch/softness. Source import supports the
documented bounded 4.3 setup subset only. Runtime output uses ordinary
BonePose/Surface with no API shape change; SPXRBIN1 framing intact,
SPX/26 requires a supporting 1.5.0+ reader.

### Persistent bone GUIDs (1.6.0)

SPX/27 optional project-scoped GUID catalog preserves native identities
through rename and parent-first storage permutations. `BonePose.Guid`
is the canonical 32-hex identity when enabled, otherwise empty. Resource
manifest adds a `bones` array only when enabled, each with `guid`,
`name` and `parentGuid` (empty root). Weights, deform offsets, animation
and supported constraint references are remapped together before export.
The runtime evaluator uses checked compact indexes internally, but
game/agent clients should resolve GUIDs rather than persist indexes or
mutable names. SPXRBIN1 framing unchanged; SPX/27 requires this reader.
Legacy manifest shape and valid SPX/1–26 bytes stay exact.

### Original sampled tint curves (1.7.0)

SPX/28 adds outgoing RGB, alpha, or RGBA sampled source curves. Each track
retains exact adjacent float32 key identities plus raw decimal-time numerical
values, raw channel endpoints and four absolute controls per channel. The
runtime uses the same nine interior float32 sample nodes / ten linear segments
as the supported original 4.3 source reader. The shader/host still receives
effective straight RGBA (including attachment tint); crossfade uses sampled
endpoint colors. Unsupported overshoot, nonmonotone/collapsed sample times,
mixed RGBA/partial overlap and unknown channel shapes refuse rather than
silently flatten. SPXRBIN1 framing is unchanged; SPX/28 needs this reader.

### Exact sampled local transform channels (runtime 1.8.0)

`Rig.SampleLocalTransform(clipName, seconds, boneGuid)` returns an independent
`LocalTransform { Ok, Error, Guid, BoneIndex, X, Y, Rotation, StepMask }`.
Stable canonical bone GUID, exact known clip and finite in-range time are
required; empty clip selects setup at precisely time zero. This calls the
same checked core LocalPose interpolator as FK. X/Y/rotation are the sampled
local transform channels **before** parent FK, IK and affine composition,
not values inferred from a world matrix. StepMask reports the raw preceding
key's outgoing mask (zero at setup/before the first key), including on the
exact key boundary. It is not permission to blindly split cubic/sampled
curve intervals. Editor callers must separately admit the compatible track
subset and validate the candidate.

Actual independent named path-package consumer
`runtime/examples/LocalTransformProbe.wang`, synthetic public
`tools/typed-preview/profiles/Editor/fixtures/TypedAnimation.spx`
SHA `177585530ef5f614d6a5ca480e85fa88ca18bc7b44eeb744e4a9ec74fe124eb8`.
Explicit stock0 Mac compiler
`09803fa81da7b752a2cfe614bfb803eafa09d39b3b8a08ba068ea1d35592686e`,
strict 13 modules / 487 functions / 103 structs owner clean, VM and native
both passed. Native SHA
`1041e8e7a39460bc6ec019509b19c296dac639b7196e3ba9addbc315abc99768`.
Exact root step X/linear rotation, child local vs transformed world,
setup/endpoint mask, invalid GUID/clip/time, owned result mutation leaves
rig unchanged. No image or user project I/O in the runtime API.


### Official Wang 1.0.11 canonical runtime checkpoint

Exact Apple ARM64 stock `CWANG=0` compiler SHA256
`da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b` from the
public target-scoped v1.0.11 release: strict runtime ownership check passed
(11 modules, 475 functions) after sixteen reviewed semantic import plans.
All three named local-path consumer examples passed strict ownership checking.
The original exact synthetic `LocalTransformProbe` fixture passed Source and
Native with identical output, including the independent returned transform,
invalid time/clip/GUID and setup/key-boundary controls. Native SHA256
`f10ecd8ff9228a773372f2cc62721ae1aaa6caa5094e82d3abd6c883180b473b`;
raw Source/Native output SHA256
`4bc5efd23b1ffe2a157b5aeb11fd549a6a96f5a348f5ef0393f040455f50fd6f`.
The full editor-driven export/consumer test remains a separate gate; its
canonical consumer key and sidecar are updated here, not claimed executed on
1.0.11. No installed Git consumer, whole-editor, GPU or other-platform claim.

### Bounded native text split fan-out (scoped actual)

The existing SPX text decoder keeps the 1 MiB UTF-8 limit and prechecks scalar length before materializing bytes. Before the newline split it refuses more than 66,099 LF delimiters (66,100 fields including the final empty line). Version-specific line limits and exact SPX/1–32 grammar remain unchanged. Header and project records admit one tab; a body row is prechecked for at most 8,197 tabs before its field split, matching the largest existing deform-key shape (8,198 fields). A structurally overwide body record returns its explicit line-numbered field-count refusal; records within the cap retain the previous grammar and diagnostics. Common short rows skip the extra byte copy. Native LF grammar remains unchanged; no CRLF or Unicode normalization. Small new named local-path runtime consumer exercises malformed delimiter fan-out plus exact public synthetic SPX payload, pose and Unicode; Scoped actual official Wang 1.1.0 Linux x64 native Dot cloud compiler SHA256 `63412b8b59ceaf38681620231b38f37ca93f5346ed38fa10aa49f06042dce6fc` (not Kiri), CWANG=0, empty PATH, one worker. Exact source Git `4c892292a470d0e8e9f1db83cd25d4f1a63e2d87`, new qualification manifest Git `0ef7af6c8057b0b1953f04fc45aac9b9b109584c`, test Git `21a748db80e922a0bee4f82d91d8a50aae1d048b`. Exact 12-file staged graph: two local packages, 14 modules; strict ownership 542 functions/14 modules/0 diagnostics. All three new selected tests passed Source and native (6 actual, zero failures/skips/unsupported in those modes). WBC attempted separately, exit 1, 0 executed/3 unsupported, `E_WBC_INCOMPLETE`: Decode is not a scalar register graph and PackProject/Parse depend on it. No WBC qualification claim. Exact V01 fixture 526B; malformed LF/tab cases and same canonical valid payload, sampled pose, Unicode and CRLF refusal passed. All non-WBC command stderr empty, owned scratch removed, prior tests not staged/rerun. No public toolchain change. No new format, GPU/media/device, installed consumer or production-scale claim.

### Runtime asset catalog membership lookup (scoped actual)

Runtime export and runtime-only admission now build one bounded membership map from the existing attachment-binding GUIDs and look up each catalog asset once, replacing the nested asset-by-binding scan. The map is never enumerated into the payload or manifest. Retain original catalog order, exact matching shared GUID semantics, canonical payload bytes, revision normalization and rejection of unused catalog entries in an SPXR envelope. Empty/no-catalog input avoids building the map. This is a work-shape reduction (one insertion per binding and one lookup per asset), not a timing or RSS benchmark or a change to the 4,096/288 limits. New tiny named local-path consumer checks exact independent expected payload digest, shared attachment binding, unused entries interleaved in source catalog, legacy no-catalog, and forged runtime-only envelope refusal. Scoped actual official Wang 1.1.0 macOS ARM64 compiler SHA256 `c91f029a0c06ccb59a06b695a1cb67923c8db8f04a6536876f4df45727f9c72c`, CWANG=0, empty PATH, one worker. Exact source Git `5a996d65815c48bcdd33d0cf153b2f53ecf0791a`, new qualification manifest Git `68cdbbfe5b33c5a35db115de383f6a3b7f3188a3`, test Git `40d31fe43b15669aad5ed4cd97f85e5c189e6197`. Exact 12-file local-path graph, 14 modules, strict ownership 543 functions/14 modules/0 diagnostics. Three new selected Source and native cases each 3/3 (6 actual, zero failed/skipped/unsupported in those modes); all four commands exit0, empty stderr, owned scratch removed. Source catalog 1,224 B to exact canonical payload 1,059 B, independently derived SHA256 `d97620c274acfe961cb052adf63b8795b716469b0fa9137b9d1ef471a14f5d4e`; shared GUID, retained asset order, manifest/resource and surface identity, forged unused envelope refusal and empty/no-catalog parity all passed. Prior WBC Decode unsupported (zero executed) remains a separate limitation and was not rerun; no WBC qualification. Old tests not staged or rerun. Historical toolchain declaration and package version unchanged. No format, GUI/media or installed consumer claim.
