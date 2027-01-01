# OpenSpine

![Vesper, a duelist in a wine-red coat, alongside her left and right battle poses](docs/Vesper.jpg)

OpenSpine is a Wang-native 2D animation editor, runtime and CLI. Keep the editable [SPX](docs/SPX.md), artwork and effects together. [Spine 4.3 exchange](docs/SpineProject.md) supports equal-length animation renames and targeted 4.3.00 mesh weight and coordinate edits in selected existing `.spine` files. New rigs export to JSON or portable binary with an atlas and PNG pages. Creating a native `.spine` from SPX remains open.

[简体中文](README-CN.md) · [Development plan](PLAN.md) · [SPX format](docs/SPX.md)

[Agent guide](docs/AgentGuide.md) · [Batch and indexed edits](docs/AgentBatch.md)

## Edit multiple rigs and preview them in the engine

Run the [current source build](docs/AgentGuide.md) from the common parent of the art and game folders. With two existing SPX projects, this opens independent editor windows. Saving Hero updates both game formats and a separate JSON preview. Pet uses a binary skeleton. Both projects publish their own atlas and PNG pages.

```sh
export CWANG=0
mkdir -p Game/Assets Preview
openspine configure-export Art/Hero.spx packed both ../Game/Assets/Hero json ../Preview/Hero
openspine configure-export Art/Pet.spx packed-1024 binary ../Game/Assets/Pet
sh tools/OpenProjects.sh openspine Art/Hero.spx Art/Pet.spx
```

**Pack** combines referenced images into [texture pages](docs/AtlasPack.md). Pick a maximum edge of 512, 1024, 2048, 4096 or 8192 pixels. Packed mode defaults to 2048 and trims pages to fit. A full 4096² RGBA8 surface takes 64 MiB. An 8192² surface takes 256 MiB. Start with 1024 or 2048 on mobile and compare draw runs, texture switches and decoded bytes.

The editor and `watch-exports` pack in the background. With a stable layout they redraw changed regions and their padded edges. In the [illustration benchmark](docs/HotArtProbe.md), replacing a 252×252 tile on an 8192² page reused 7936 rows at both ends. [A second project](docs/VerifyAsync.md) refreshed in BlackEngine during the first project's initial pack.

For long CLI sessions, [Watch.sh and Watch.ps1](docs/HotConfig.md#持续换图) run one `watch-exports` process for all selected projects. The publisher keeps the same PID through successive edits. If a new texture fails validation, BlackEngine keeps playing the last valid version. The [continuous reload checks](docs/VerifySoak.md) track memory per process and distinguish new artwork from undo and redo.

To start from layered artwork, run `openspine import-psd-linked Art/Kite.psd Art/Kite 64` and open `Art/Kite/Project.spx` or run `openspine watch-exports 200 Art/Kite/Project.spx`. For layers with stable IDs, the watcher adds new attachments and follows moves and resizes across skins. It keeps bones, topology, weights, deformations and animation. Deleting a layer turns its PNG transparent so restoring the same ID recovers the binding. [Atlas benchmarks](docs/AtlasPack.md) cover first publication and bone-only edits at 4096 and 8192. See [linking an existing rig](docs/PsdSync.md) and the [two-project PSD test](docs/VerifyPsd.md).

In **Export**, enable **Export on save** and **Atlas + PNGs**. Choose JSON, binary or both for each target. Enable **Preview edits** to publish unsaved bone and animation edits after a 350 ms pause. Save the SPX separately.

Replace a PNG referenced by the SPX to refresh the [affected texture pages](docs/HotAtlas.md). For pixel-only changes, the [BlackEngine multi-view preview](docs/EngineReload.md) keeps the rig and playback position. Without the editor, run `openspine watch-exports 200 Art/Hero.spx Art/Pet.spx`. Other engines can subscribe to the [commit marker](docs/HotPublish.md). See the [two-project acceptance test](docs/VerifyAssets.md).

[Desktop and PowerShell](docs/EditorExport.md) · [Watch projects and MCP](docs/HotConfig.md) · [Local sessions](docs/SharedSession.md) · [Review changes](docs/EditorLive.md)

## Import layers and inspect the result

[PSD import](docs/PsdLayers.md) extracts transparent layer images and can generate a bone and mesh for each one. [Cubism package tools](docs/CubismModel.md) edit manifests and assemble selected ArtMeshes with local deformation tracks. [MOC3 tools](docs/Moc3.md) can patch positions and UVs in supported layouts. This frame comes from [Metal readback](docs/GpuObservation.md). Use [WebGPU](docs/WebGpuObservation.md) to inspect individual mesh edges.

![Ember rendered offscreen with Metal](docs/MetalFox.png)

## From painted creatures to animated rigs

| [Ember · nine layers](examples/Atelier/Fox.png) | [Astral · seven layers](examples/Atelier/Wyrm.png) |
| :---: | :---: |
| ![Fox breathing and sweeping its tail among fireflies](docs/Atelier/Fox.gif) | ![Dragon hovering and flexing its wings around a nova](docs/Atelier/Wyrm.gif) |

These loops use weighted meshes and native particles with the original painted shading. The single-image workflow targets side-view quadrupeds and front-facing winged creatures. Review the masks and hidden edges before shipping.

```sh
CWANG=0 sh tools/Atelier.sh auto examples/Atelier/Fox.png build/fox examples/Atelier/Ember.opfx --prepare43
CWANG=0 sh tools/Atelier.sh web build/fox
```

The import data is in `build/fox/Spine/Project.json` with a sibling `images/` folder. Choose `--prepare43-fx` to include editable particle attachment keys. Both modes run entirely in Wang. [Native project commands and limits](docs/SpineProject.md).

[Authoring and Web preview](examples/Atelier/README.md) · [Agent skill](.agents/skills/spine-character/SKILL.md) · [UI and scene recipes](examples/Motion/README.md)

![Nova particle emitters rendered in isolation](docs/Atelier/Nova.gif)

Edit [Nova](examples/Atelier/Nova.opfx) in the standalone particle inspector. The browser preview sends pose and material controls to a local Wang renderer. These tools run from source.

## Review a mesh before editing it

![Moon fox in context and as an isolated textured wireframe](docs/MeshReview.png)

The current source builds this mesh from [one PNG](examples/Atelier/Fox.png) with
237 vertices and 406 triangles under a 256-vertex budget. Inspect a sampled pose,
adjust individual weights and bake expressions or parameter motion. The desktop
**Agent** panel lets you review a batch and undo it in one step.

[Reproduce the review with the CLI or MCP](docs/AgentModeling.md) · [Example batch](examples/Agent/Bird.batch.json) · [Transaction format](docs/AgentBatch.md)

## From vector artwork to Spine 4.3 import data

![Luna, a gold and turquoise moth animated from bound Bézier paths](docs/Atelier/Luna.gif)

The Wang renderer sampled this loop from [SVG paths](examples/Vector/Luna.svg) and [five animated bones](examples/Vector/Luna.spx). Change the final density to regenerate sharper PNGs from the curves. Spine receives five meshes, with their animation intact. The SVG stays editable in the source project.

```sh
CWANG=0 sh tools/SpineProject.sh --prepare examples/Vector/Luna.spx build/luna --vector examples/Vector/Luna.svg 3
```

## Spine 4.3 runtime export

Keep the painted character unlit. No custom shader is required. Publish one skeleton, a text atlas and the referenced PNGs from the Atelier project above. Choose `json`, `bytes` or `skel`. Optional baked particles add one page and up to two attachment timelines. Keep the original `.opfx` for live emitters.

```sh
CWANG=0 sh tools/Spine43.sh build/fox build/fox-game json
CWANG=0 sh tools/Spine43.sh build/fox build/fox-fx skel --bake-fx
```

![Spine 4.3 binary replay with animated wings and baked foreground and background particles](docs/Atelier/Spine43.gif)

This replay uses the exported dragon. BlackEngine evaluated the binary skeleton and OpenSpine drew the resulting triangles over a review backdrop. [Export recipe, mobile costs and engine checks](docs/SpineDelivery.md).

## Color and lighting

**Gamma is the default.** Choose Linear when matching a linear-light render pass. Compare the same frame below with Gamma on the left and Linear on the right. See the [color guide and engine calibration textures](docs/ColorSpace.md) for texture roles, alpha and engine setup.

![Gamma and Linear at 800 ms with the same pose and particle seed](docs/Atelier/GammaLinear.png)

The Web preview has adjustable key and rim lights. The [particle inspector](examples/Atelier/README.md) supports foreground and background emitters, color ramps, screen and additive blending, orbital motion and pulsing. The clips above are sampled at 20 fps.

## Starfall · reveal and live equipment

| Six-star reveal | Weapon, outfit and knockback |
| :---: | :---: |
| ![Vesper enters through a starburst as the six stars light up](docs/StarfallReveal.gif) | ![Vesper swaps her sword and coat before a simulated impact](docs/StarfallLive.gif) |

These clips come from [Reveal.json](examples/Starfall/Reveal.json) and [Live.json](examples/Starfall/Live.json). [Rebuild or edit a scene](examples/Starfall/README.md) to retime the flash, change a single value by digest, or inspect one tile of a large UI. The battle sample changes equipment per actor and advances the physics simulation in 10 ms steps.

For a full-body drawing on a transparent or flat background, try `CWANG=0 sh tools/BuildBattle.sh examples/Vesper/Portrait.png build/portrait --auto`. Review the ten sections, adjust the six cuts in `Guides.json`, then pass it back with `--guides`. This draft needs review at the joints. The live equipment demo uses the separate 19-mesh duelist rig.

## Vesper in motion

Each GIF plays two clips from [Field.spx](examples/Vesper/Field.spx), facing right and left. All twelve clips share one 656 × 656 page and 19 weighted meshes.

| Idle · breathing | Move · alternating steps |
| :---: | :---: |
| ![Vesper on guard](docs/VesperGuard.gif) | ![Vesper steps in place](docs/VesperMove.gif) |
| **Attack · thrust** | **Hit · recoil** |
| ![Vesper lunges](docs/VesperDuel.gif) | ![Vesper recoils](docs/VesperHit.gif) |
| **Skill · jumping slash** | **Death · fall and hold** |
| ![Vesper leaps and cuts down](docs/VesperSkill.gif) | ![Vesper falls and settles](docs/VesperDeath.gif) |

Run `openspine examples/Vesper/Field.spx`. Click **Textures**, select **Animation**, then use **Clip >** and **Play**. [Portrait.spx](examples/Vesper/Portrait.spx) loads separately.

## From one illustration to a battle rig

These previews start with the same [single PNG](docs/VesperMaster.png). The generator separates nine painted parts, extends hidden edges at joints and binds 19 meshes. The original sword and the ice lance use the same grip.

| Original sword | Swap to the ice lance | Ragdoll fall |
| :---: | :---: | :---: |
| ![Automatically layered jump](docs/VesperDraft.gif) | ![Jump with replacement weapon](docs/VesperFrost.gif) | ![Baked fall and rebound](docs/VesperRagdoll.gif) |

Use the [verified Wang toolchain](docs/AgentGuide.md) at the repository root. Choose new output directories.

```sh
CWANG=0 sh tools/BuildBattle.sh docs/VesperMaster.png build/my-duelist
CWANG=0 sh tools/BuildBattle.sh docs/VesperMaster.png build/frost --weapon frost --ragdoll
```

The default profile expects a transparent, left-facing duelist with spread feet, an extended blade and trailing hair. Check the shoulders and hands in `Review.jpg` before using a new design. Hidden material is estimated from adjacent pixels. Use `--weapon path/to/Weapon.png` for your own 172 × 124 blade or `--weapon none` to unequip. The optional fall simulation is baked into the death clips. The single 704 × 704 page costs 1.98 MB in RGBA8. Phone frame time and power remain unmeasured.

[Compare both rigs and reproduce the renders](examples/Vesper/README.md) · [Original pose](docs/VesperMaster.png) · [Rigging skill](.agents/skills/spine-character/SKILL.md)

Current source supports visual media only. The Wang CLI and MCP can export
short silent skeleton previews in ten formats and convert still images.
Use `export-media examples/ClockworkBird.spx Bird.webm webm` for a sample
or `convert-image Input.png New.webp` for lossless WebP. Use new paths.

## Try 0.2.0 on Windows x64 or Apple ARM64

Place the x64 MSI beside `install.ps1` and run `.\install.ps1`. It uses
`D:\IDE\OpenSpine` and selects `C:\IDE\OpenSpine` only if D is absent.
On Apple ARM64 place the DMG beside `install.sh` and run `sh ./install.sh`.
Both packages are unsigned. See [installation instructions](docs/WindowsDistribution.md).

On macOS open `~/Applications/OpenSpine.app`. To verify the installed window,
run `~/.local/bin/openspine desktop-check`. On Windows open the installation directory and double-click
`openspine.exe` for a sample, select **Animation**, then click the ruler
or press Space. Use **Modeling** to edit the setup pose. Saving is explicit.
The same executable serves desktop, CLI and newline-delimited MCP.

```powershell
./openspine.exe examples/ClockworkBirdMeshPreview.spx
./openspine.exe --new Drawing.spx
./openspine.exe production-check
./openspine.exe export-workspace examples/ClockworkBirdMeshPreview.spx Frame.png fonts/NotoSansSC-Regular.ttf animation Flap 0.5
./openspine.exe mcp
```

For a source build see [stock desktop setup](docs/StockDesktop.md).
Windows x64 and Apple ARM64 use the same self-drawn CPU editor. Linux
uses the headless entry with CPU workspace PNG export. The supplied
Noto Sans SC font is distributed with its OFL license.

## Core CLI

Use the reviewed Wang 1.1.0 candidate and the committed v3 package graph.

```sh
export CWANG=0
wang run src/Main.wang -- create examples/NewProject.spx
wang run src/Main.wang -- validate examples/ClockworkBird.spx
wang run src/Main.wang -- evaluate examples/ClockworkBird.spx Flap 0.25
wang run src/Main.wang -- roundtrip examples/ClockworkBird.spx examples/Copy.spx
wang build src/Main.wang -o build/CoreCli
```

Create writes a minimal original three-bone example. Create and roundtrip write
the explicitly supplied output path atomically, replacing it if present.
Evaluate emits a TSV header and one row per bone (world X/Y, unwrapped degrees,
length), rejects unknown clips and out-of-clip times, and does not write files.
Paths are restricted by Wang's filesystem sandbox. All file operations
validate complete projects first. No network or editor is required for the
core CLI.

The original included sample is `examples/ClockworkBird.spx`. At 0.25 seconds in
Flap, Wing is 15 degrees, Feather is -10 degrees in world space, and Feather's
origin is approximately (97.78518, 16.82324).

## Desktop distribution

Use the Windows x64 MSI for the unified editor, CLI and MCP.
[Distribution instructions](docs/WindowsDistribution.md) describe the pure
Wang installer build, MSI tests and Apple ARM64 DMG.

## Development and evidence

Agent workflow: [OpenSpine skill](.agents/skills/openspine/SKILL.md).
[Desktop Dev/Release profiles and reusable supervisor](profiles/README.md).

```sh
wang test tests/Project.test.wang --strict -j 1
wang test tests/Project.test.wang --strict --native -j 1
```

Both modes passed 9/9 (native 0 unsupported); native CLI creation, validation,
pose evaluation and byte-identical roundtrip passed, plus missing file and
unknown clip exit failures. These are local macOS arm64 receipts, not a
cross-platform or production certification. See PLAN for outstanding editor,
skin/mesh, animation and platform functionality.

### Transactional agent editing

Each command validates an independently edited project before writing the
explicit output file; the same input/output path is permitted for atomic
in-place edits. Failed edits leave the existing file unchanged.

```sh
wang run src/Main.wang -- add-bone examples/ClockworkBird.spx examples/Edited.spx Tip Feather 40 0 45 15
wang run src/Main.wang -- set-bone examples/Edited.spx examples/Edited.spx Tip Tail Feather 40 0 -45 20
wang run src/Main.wang -- add-clip examples/Edited.spx examples/Edited.spx Glide 2
wang run src/Main.wang -- set-key examples/Edited.spx examples/Edited.spx Glide Tail 0.5 40 0 90
wang run src/Main.wang -- remove-key examples/Edited.spx examples/Edited.spx Glide Tail 0.5
```

Parent argument `-` specifies a root. Decimal CLI numbers are finite, bounded
and non-exponent notation. Key operations use the bone/clip names and the same
time value to identify an existing key. Core `src/Edit.wang` API also offers
bounded snapshot undo/redo (32 states/8 MiB serialized data; runtime memory
overhead not measured). A new edit after undo discards the redo branch.
This history is in-memory only, not persisted to SPX.

Targeted edit tests 4/4 VM/native; native executable added/renamed a bone,
added a clip, set and removed a key, produced expected poses, and rejected
invalid hierarchy and malformed time without changing the destination bytes.

### Runtime geometry primitives

`runtime/src/Skinning.wang` provides rigid point/rectangular region attachments and
CPU weighted mesh positions using evaluated world poses. Inputs are bounded to
16,384 vertices, at most four distinct bone influences each and 98,304 triangle
indices; positive weights are normalized by relative scaling. Invalid inputs
(including NaN/infinity, zero total weight and invalid indices) return an empty
failed result, not partial geometry. Seven focused VM/native tests passed,
including an original triangle and integration with the evaluated sample.
This is now backed by native mesh/weight/deform authoring, scale/shear,
atlas/PNG verification, PSD import, still conversion, and offline batch frame baking.
See `docs/FeatureParity.md` for the F01–F16 implementation/test matrix.

### Desktop editor

See [Editor guide and actual macOS framebuffer](docs/Editor.md).
The editor includes setup/animation modes, six-stage workspace, tree/inspector/timeline, timeline cursor/key insertion, looped playback, explicit save/reload, and bounded undo/redo. Native workspace probes, scene textures, camera state, and macOS/window receipts are recorded in `docs/Editor.md` and `PLAN.md`; Windows packaging and install smoke receipts are in `docs/WindowsDistribution.md`.

`new PATH.spx PROJECT ROOT LENGTH` creates a named one-root empty animation
project. `inspect PATH.spx` returns readable decimal TSV records for project,
bones, clips and keys. `set-clip INPUT OUTPUT OLD_NAME NAME DURATION` renames
or adjusts duration but rejects any existing key outside the new duration.
`remove-clip INPUT OUTPUT CLIP` explicitly deletes that clip and all its keys.
`remove-bone INPUT OUTPUT BONE` removes only a non-last leaf with no animation
keys, remapping retained indices; dependencies must first be explicitly edited.
CLI and focused VM/native 6/6 verified these flows.

### Persisted rigid slots (SPX/2)

```sh
wang run src/Main.wang -- set-region examples/ClockworkBird.spx examples/Region.spx wing-01 "Wing Art" Wing Art/Wing.png 5 0 0 4 2
wang run src/Main.wang -- evaluate-region examples/Region.spx wing-01 Flap 0.25
wang run src/Main.wang -- remove-region examples/Region.spx examples/Region.spx wing-01
```

The relative asset reference is metadata, never fetched or embedded. The
registered region ID stays stable on update and bone renaming; leaf deletion
rejects references and remaps retained bone indices. Output: four evaluated
world corners, not texture pixels. Version 2 is canonical when regions exist;
the original no-region sample stays byte-identical version 1. Four focused
region tests passed VM/native, and native CLI save/evaluate/roundtrip and
traversal rejection preserving the destination were verified. Latest CLI
including geometry requires the current const-capable Wang compiler.

Editor undo/redo now uses the bounded core snapshot history: setup and key
changes, branch edits, saved/dirty state, save/reload semantics are exercised by
five state tests in both VM and native and a real macOS registered-control
window probe. Physical input remains a separate check.

`src/InverseKinematics.wang` adds a bounded analytic rigid two-bone solver:
explicit bend sign, nearest reachable endpoint, stable degeneracy handling and
finite input validation. Returns joint/end positions and root/child angles;
eight VM/native tests passed. IK constraints are not yet persisted, editable
or applied automatically to project animation playback.

### Persisted weighted meshes (SPX/3)

```sh
wang run src/Main.wang -- set-mesh-sample examples/ClockworkBird.spx examples/MyMesh.spx mesh-01 Triangle Art/Triangle.png Body Wing
wang run src/Main.wang -- inspect examples/ClockworkBirdMesh.spx
wang run src/Main.wang -- evaluate-mesh examples/ClockworkBirdMesh.spx mesh-01 Flap 0
wang run src/Main.wang -- remove-mesh examples/MyMesh.spx examples/MyMesh.spx mesh-01
```

The sample command requires two different existing bones and creates precisely
one tiny original triangle, not a general mesh generator. The transactional
`Edit.SetMesh` API accepts user-authored bounded topology, UV and normalized
integer weight millionths. Shared stable slot IDs and bone-reference remapping
preserve edit behavior; traversal and invalid geometry fail without modifying
the destination. At Flap 0, the blended vertex is approximately (27.5490381,
-0.25); in bind pose it is exactly (27.75,0.5). The original SPX/1 and region
SPX/2 remain unchanged; a mesh adds SPX/3. Mesh texture paths are metadata
only, and neither GPU rendering nor mesh editor authoring is claimed.

Frozen compiler SHA-256 `9a29ea06c3687eaf88905c79f62195a5504a54e484c7c1507248a4c8641eb81f`:
affected Project 9, Edit 6, Region 4, Mesh 7 and Skinning 7 tests, **33/33
VM and 33/33 native**, no unsupported tests. Strict Main ownership check passed.

The [editor guide](docs/Editor.md#rigid-regions-spx2) now includes real SPX/2
rigid region preview: hierarchy/viewport selection, metadata inspection,
transactional setup geometry editing, undo/redo, animated attachment movement
and native solid-color triangle framebuffer evidence. Texture files remain
unread.

`Skinning.TransformMesh` also accepts pre-evaluated world poses, validates
standalone mesh limits, canonical weights and topology, and returns identical
positions without revalidating the whole project. The expanded mesh test file
passes 8/8 VM/native.

The [native editor guide](docs/Editor.md) also includes SPX/3 weighted mesh
preview (four vertices/two triangles). Checked CPU skinning positions are
projected to actual GPU solid-color triangles, with mesh hierarchy/center
selection and read-only metadata inspection. The native macOS setup/animated
frames differed by 11,951 selected-mesh mask pixels; tested animation changed
the real CPU-weighted positions while the serialized project remained
unchanged. State VM/native 7/7; region native registered-control probe also
passed. The earlier mesh preview gate did not load texture files. The GUI does not author mesh vertices/weights,
perform GPU skinning or validate physical mouse input.

### Explicit JSON editor project conversion

Two different project families currently use the `.spx` extension. Native
OpenSpine SPX/1–31 is tab-separated; JSON editor-project version 1 is a different
format. Ordinary open/validate rejects JSON rather than confusing the formats.
A separately invoked converter accepts a deliberately narrow bind-pose, rigid region, and linear translation/rotation subset:

```sh
wang run src/Main.wang -- inspect-editor-project Original.spx
# Choose a new destination; the converter refuses replacement:
wang run src/Main.wang -- import-editor-project Original.spx NewNative.spx
wang run src/Main.wang -- validate NewNative.spx
```

The converter validates the complete encoded native project before using a
new-only atomic file publication primitive. It refuses an existing destination
(including aliases to the source); errors go to stderr and success reports the
new path. Do not use shell redirection. A platform without safe publication must
return an error rather than replace a file. For resource-bearing models the
output must use the same literal directory prefix as the input; no resource
remapping or coordination with a live authoring session is implemented.

Supported input: one JSON skeleton, parent-first named bones, finite bounded
plain decimal local X/Y/rotation/length (up to six fractional digits); no
unsupported images, slots, skins, animations, resource or author state, unknown
fields, duplicate names/keys, alternate versions, scale/shear, exponent
numbers, or multi-skeleton projects. Empty supported optional collections
are allowed, canonical relative resource roots and image prefixes are supported
for known 4.3 source metadata (see source profile below). Rigid region support
requires one default skin, one attachment per slot with the same identity,
explicit relative image references and dimensions. Texture bytes, alternative
attachments, blending and other skin data are not imported. Keep the output
in the source directory to preserve relative asset references. Animation support is
limited to relative linear translate and rotate tracks beginning at time zero,
with strictly increasing key times and positive clip duration. Independently
timed tracks are merged at the union of their key times; shorter tracks hold
their final value. Rotation accepts angle or value (not both), only bounded
angles within ±180° and consecutive changes strictly below 180° to avoid
wrap/mixing ambiguity. Linear and stepped outgoing segments are supported; cubic curves, scale, events, mixing, and all other
tracks reject the conversion. Numeric values
are converted to native binary64, not original JSON lexical preservation.
A companion author-state file, or inability to verify its absence, rejects
conversion. The 1 MiB tool input and 256-bone native-model limits are local
converter bounds, not limits of the source format. Concurrent authoring
sessions are not coordinated; choose a closed/snapshotted project.

The original synthetic tests passed 3/3 VM/native, native Project codec
regression 9/9 each. Actual native CLI inspected and converted a tiny original
synthetic project, verified source SHA unchanged, refused ordinary format
confusion and refused conversion with an author-state companion without
changing either file. Source snapshots, explicit member selection/import, PSD layer import, native SPX authoring and Windows setup packaging are implemented; see `docs/FeatureParity.md` for the current F01–F16 matrix.

The explicit destination migration additionally passes seven focused VM and
native tests per lane; the actual macOS VM-run and native CLI acceptance verifies reopening,
unchanged source/companion/existing destination, one concurrent publication
winner, hard-link and symlink rejection (including dangling aliases), and no
leftover staging files. Re-run with `python3 tools/VerifyEditorImport.py
build/cli/openspine` after building the CLI into `build/cli`. This requires a
Wang compiler providing `Sys.FsWriteTextNewAtomic` (public Wang core commit
`f01a2e3831a0dc51ea2b4bb965885cabc49b4324` or later); older compilers cannot
build the new command. Windows native staged acceptance is recorded in `docs/WindowsDistribution.md`.

The native timeline supports exact selected-bone previous/next key navigation
and undoable deletion; see [Editor](docs/Editor.md#selected-key-workflow) for
focused VM/native and actual registered-control probe evidence.

Setup hierarchy now includes transactional add-child, dependency-safe deletion,
and local-preserving parent selection. See [setup authoring](docs/Editor.md#setup-hierarchy-authoring).

Selected rigid regions have an explicit **Preview PNG** control using a bounded
sandboxed read (8 MiB, noninterlaced 8-bit RGB/RGBA, up to 4096×4096 and 64 MiB decoded RGBA), a
private temporary copy for native decode, and one released host-owned texture.
Actual macOS OpenGL readback proves animated texture pixels, not just upload.
See [PNG preview](docs/Editor.md#bounded-selected-png-preview); unsupported
backends and formats fall back to solid regions.

The selected weighted mesh can also preview a bounded PNG using persisted UVs,
CPU-skinned positions and one GPU texture batch. See [mesh texture evidence](docs/Editor.md#selected-weighted-png-preview).

Setup attachment authoring adds a modal relative-asset-path draft, region
creation/deletion, and region/mesh asset reference editing. See
[registered-control and state acceptance](docs/Editor.md#setup-attachment-authoring).

Setup regions can now convert into an undoable rigid-weight two-triangle mesh
with persisted UVs; [acceptance](docs/Editor.md#create-a-rigid-mesh-from-a-region).

The mesh inspector supports selected-vertex two-bone blend edits with preserved
setup position and reversible exact weight units. [Acceptance](docs/Editor.md#selected-vertex-two-bone-blend-authoring).

Native SPX/4 persists one explicit static two-bone IK constraint. Use
`set-ik INPUT OUTPUT ID ROOT CHILD TARGET_X TARGET_Y BEND` where BEND is 1 or -1,
and `remove-ik INPUT OUTPUT ID`. Actual native CLI setup/animation target
(10,10) held at times 0, 0.5 and 1; invalid cycle and translation keys leave
exact existing output bytes, and removal returns original SPX/1. Persisted IK
3/3, solver 8/8, affected import 7/7 in VM/native.
[Format scope](docs/SPX.md#spx-version-4-one-static-two-bone-ik-constraint).

Setup includes the static IK inspector with direct hierarchy/target selection,
world-coordinate and bend controls, playback preview, persisted save/reload
and reversible removal. [Native acceptance](docs/Editor.md#static-two-bone-ik-inspector).

### Original editor inventory (read-only)

`wang run src/Main.wang -- inventory-editor-project Original.spx` emits
`openspine-editor-inventory/1` JSON: exact source SHA-256/bytes, ordered member
identities and active skeleton, root/member/document field names and unsupported
field names, collection counts, and strict standalone compatibility checks.
The latter are temporary candidates only, not whole-project conversion.
An authoring companion is read boundedly and reported as absent, inaccessible,
malformed, unsupported, unbound, digest-matched or digest-mismatched; no
author values are applied. Matched digest is not full companion validation.
Unknown values and numeric lexemes remain in the untouched original source;
no lossy edit, extraction or rewrite is attempted. Inventory caps are 1 MiB
per file, 64 members, 32 nested levels and 8,192 scan tokens, not source-format
limits. Multi-member/metadata/sidecar conversion remains fail-closed. Actual
VM/native inventory 2/2 plus a native CLI independent SHA-256 check of Unicode
CRLF source, unknown large numeric lexemes, two members and matched/stale
companion; original bytes unchanged and attempted import produced no output.
Reproduce: `python3 tools/VerifyEditorInventory.py build/cli/openspine`.

### Lossless active-member new copy

`wang run src/Main.wang -- select-editor-skeleton Original.spx Selected.spx MEMBER`
uses exact case-sensitive identity and creates a new **original JSON** project,
not a native SPX conversion. It syntax-scans the entire source, validates
envelope/member identities and revalidates the complete output. Only the
`activeSkeleton` string token is replaced (or inserted when absent); all other
bytes, including unknown metadata, exact numeric lexemes, whitespace and CRLF,
remain unchanged. Existing targets and source aliases reject atomically.
Source and destination must have the same literal directory prefix and neither
may have an author companion, even an orphan companion; no digest rebinding
or resource move is attempted. This is a new snapshot from a closed source,
not a coordinated source-editor transaction or arbitrary member edit.
VM/native 2/2 plus real native CLI independent byte comparisons, concurrent
new-only race (one winner), companion and directory guards. Reopening via
`inventory-editor-project` confirms the selected identity; source untouched.
Reproduce: `python3 tools/VerifyEditorSelection.py build/cli/openspine`.

### Explicit standalone member extraction

`wang run src/Main.wang -- import-editor-member Original.spx Native.spx MEMBER`
selects one exact identity (including a non-active member) and writes a new
**native** project only when that member passes the strict supported subset.
Other members are deliberately not included in this standalone artifact;
original source remains untouched. Project-level unknown fields/extensions,
unsupported selected-member fields, or author companions at either endpoint
(including an orphan destination companion) reject. Same literal parent
directory and atomic new-only publication required. The inventory report's
`memberExtractionBlockedByRootOrCompanion` distinguishes project-wide guards
from standalone candidate support. No whole-project conversion, member
merge, companion copy or resource remap. VM/native 2/2; real native CLI
non-active Unicode member with rigid region+animation, unknown member/root
rejection and concurrent destination one-winner tested. Reproduce with
`python3 tools/VerifyEditorMember.py build/cli/openspine`.

### Immutable original migration snapshot

```sh
wang run src/Main.wang -- snapshot-editor-project Original.spx Backup.spx.snapshot.json
wang run src/Main.wang -- inspect-editor-snapshot Backup.spx.snapshot.json
wang run src/Main.wang -- extract-editor-snapshot Backup.spx.snapshot.json Original.payload project
wang run src/Main.wang -- extract-editor-snapshot Backup.spx.snapshot.json Author.payload companion
```

A snapshot is one versioned atomic **new-only** file with canonical Base64 and
independent SHA-256 for exact original UTF-8 project plus optional companion
bytes. Unknown/mismatched companion formats may be retained opaquely, never
applied or rebound; matching archive digests do not certify a coherent source
project/companion pair. Bounded capture rechecks both files before publication
(no cross-process original-editor transaction or paired crash recovery).
Combined input cap 512 KiB, archive cap 1 MiB, not source-format limits.
Extraction verifies the complete archive and writes new `.payload` files only
(inactive byte snapshots, not active `.spx`/author sidecar paths). No resource
copy or paired restore. VM/native 2/2; actual CLI independent Base64, SHA-256,
unknown companion exact bytes, competing output one winner and tamper/active
path refusal. Reproduce: `python3 tools/VerifyEditorSnapshot.py build/cli/openspine`.

### Known source metadata and relative resources

Native SPX/5 optionally stores a frozen original source profile: decoded
canonical `assetRoot`, its exact original JSON string token when present,
and exact raw `document.skeleton` object token (including number lexemes and
whitespace). Supported metadata fields are `spine` (4.3 or 4.3.patch),
`images`, `hash`, `x`, `y`, `width`, `height`, and `fps`; metadata is historical
provenance, not authoritative current edited-model settings. Relative
`assetRoot` and images prefix map explicit relative region asset paths into
native project-relative references; no files are loaded/copied/moved during
conversion. Absolute, traversal, noncanonical roots/paths, unknown metadata
and other runtime versions reject. Output stays in the source directory.
Affected import VM/native 8/8, codec/IK 4/4; final targeted provenance tests
again 1/1 each lane. Actual native CLI independently decoded exact escaped
root token and opaque numeric metadata, verified `Art/Images/Dial.png` path,
byte-exact SPX/5 roundtrip, absent-root case and unsupported-input rejection.
[Format](docs/SPX.md#spx-version-5-frozen-source-profile),
`python3 tools/VerifySourceProfile.py build/cli/openspine`.

Native SPX/6 adds outgoing per-component step masks (X=1, Y=2, rotation=4; sum
0–7, default linear). `set-step INPUT OUTPUT CLIP BONE TIME MASK` edits an
existing key; source translate/rotate curves marked `stepped` are merged at
union key times without interpolating a held component. Cubic curves and
last-source-key outgoing curves reject. VM/native step1/1, importer9/9; actual
native CLI mixed pose at 0.5/1.5/2.5/3 and invalid mask leaves exact output.

### Static attachment ordering (SPX/7)

```sh
openspine inspect-draw-order Model.spx
openspine set-draw-order Model.spx Ordered.spx BackId FrontId
openspine move-draw-order Ordered.spx Edited.spx BackId later
openspine reset-draw-order Edited.spx Implicit.spx
```

Specify every existing attachment ID exactly once, back to front, or use
the setup Inspector Back/Front buttons. Preserves rigid/weighted geometry,
metadata and outgoing step channels. Legacy SPX/1–6 implicit ordering stays
byte-exact. Actual native macOS overlapping fill gate and Undo verify 24,788
pixels; animated draw-order SPX/12 and atlas SPX/23 are separate verified features.

### PNG atlas cropping (SPX/8)

```sh
openspine set-atlas-rect Model.spx Cropped.spx Wing 0 0 16 16
openspine inspect-atlas-rects Cropped.spx
openspine remove-atlas-rect Cropped.spx Whole.spx Wing
```

Point each attachment's existing relative AssetPath at a shared PNG; assign
a nonrotated top-left pixel rectangle. CLI verifies output project's PNG
candidate dimensions, while the selected native PNG preview verifies decode
and actual size. The Modeling Inspector supports Use crop/Clear crop and
one-pixel edits with Undo. Native M4 CGL verified 25,200 rigid and 25,021
weighted exact-color pixels, zero wrong-half colors. Packing, trimmed/rotated
regions, bounded `AtlasPack` shelf packing/chunked streaming, and multi-texture `SceneTextures` caches are implemented.

### Conventional text atlas (4.3 rectangle/frame subset)

```sh
openspine inspect-atlas Art/Pack.atlas
openspine bind-atlas-region Model.spx Bound.spx Art/Pack.atlas Wing WingImage
```

The explicit bind resolves the atlas relative to the output project, selects an
unambiguous region name, checks the associated relative PNG candidate dimensions
against the declared page, and atomically updates only that exact attachment's
PNG reference and SPX/8 crop or SPX/23 frame. Both modern bounds/offsets and
older xy/size/orig/offset syntax are recognized. Nonindexed, straight-alpha,
nonrepeating regions within the preview budget are eligible, including
0/90/180/270-degree rotation and bounded trim. Frame rows store physical crop,
original dimensions, bottom-origin offsets and rotation. The shared CPU
geometry maps original-image UVs to crop-local packed UVs, clipping transparent
trim margins before world clipping. For plain rectangles the old wire is exact. Unsupported metadata is
reported; no implicit conversion or atlas/source write. Linear/Nearest page
filters are recognized for rectangle binding but are not persisted as a
sampler setting. No claim of complete source-editor rendering fidelity.

The selected PNG budget is 8 MiB compressed input (Wang's explicit larger
held-file bounded read), dimensions up to 4096, and at most 64 MiB decoded RGBA; at most one
selected native texture. Actual synthetic 2048×1100 atlas compressed to
12,477 bytes and decoded to 9,011,200 RGBA bytes, both rigid/mesh cropped
frames and bounds/Undo verified. No large fixture retained.

### Native cubic curve authoring (SPX/9)

```sh
openspine set-curve Model.spx Curved.spx Flap Wing 0 rotation 0.25 -30 0.75 60
openspine inspect-curves Curved.spx
openspine remove-curve Curved.spx Linear.spx Flap Wing 0 rotation
```

Select X/Y/rotation in Graph Inspector, click an exact key marker, apply Ease,
restore Linear, or nudge normalized handle times and absolute handle values.
Undo is exact. Curves require adjacent exact keys, monotone time handles and
no conflicting step channel. Actual M4 native Graph line changed 972 pixels,
then Undo restored its exact mask; CLI midpoint and endpoints within 1e-6.
Native cubic is mathematical; original 4.3 sampled-runtime semantics are
distinct; supported 4.3 source curves are kept separately in SPX/10.

### Source 4.3 sampled curve compatibility (SPX/10)

Explicit JSON member/project conversion now supports the bounded 4.3
translate/rotate Bézier array subset with a distinct sampled mode, not
native cubic substitution. Raw source numeric handles/endpoints and setup
offset are retained; native frame identities use source float32 time.
Inspect-curves labels these preserved curves spine43-sampled. Graph
displays preserved sampled values; explicit Ease cubic or Linear replaces
the mode, while handle edits/retiming that would implicitly change it
refuse. Actual original pure sample-table oracle on synthetic data: 54
components, maximum absolute error 3.553e-15; native Graph explicit
conversion changed 2,072 line pixels and Undo restored exact mask.
Mixed independent key times which split a sampled interval, collapsed
float32 times and rotation wrapping are guarded by fail-closed validation; supported tracks are covered by `TrackRetime` and `CurveHandle` tests.


The newer Wang bounded-large reader allows 8 MiB without relaxing the default
1 MiB API. At the same 2048×1100 dimensions, synthetic compressed 12,477-byte
and 1,529,073-byte PNGs both reached the actual native texture/crop renderer;
the former 1 MiB reader rejects the larger compressed input without replacing
existing output. No large fixtures retained.

### Gameplay event cues (SPX/11)

```sh
openspine set-event-definition Model.spx WithEvents.spx Hit 5 1.0 "impact"
openspine set-event-key WithEvents.spx Keyed.spx Hit01 Flap 0.5 Hit 0 0 0 ""
openspine events-between Keyed.spx Flap 0 0.5 0
openspine inspect-events Keyed.spx
```

Definitions inherit by occurrence unless int/float/text override bits 1/2/4
are set. IDs distinguish duplicates at the same time. Forward collection
uses (from,to], -1 initial includes zero, wraps 0–4 with bounded result.
Dopesheet New event type and Add create stable occurrence; Inspector
moves time, adjusts integer/float, uses defaults or deletes it. Exact text
payload authoring is available via CLI. Playback fires forward/wrapped
events once; seeking does not fire. Actual M4 CGL event lane changed 9,295
pixels, Undo restored original lane fully. Supported source event-only
timeline migration retains default/override and float32 frame semantics;
events carry integer, float and text data only. Sound metadata is rejected.

### Held animated draw ordering (SPX/12)

```sh
openspine set-draw-key Model.spx Keyed.spx Flap 0.5 BackId FrontId
openspine move-draw-key Keyed.spx Edited.spx Flap 0.5 BackId later
openspine inspect-draw-at Edited.spx Flap 0.5
openspine remove-draw-key Edited.spx ModelAgain.spx Flap 0.5
```

Animation Inspector Back/Front keys the exact cursor order; the Dopesheet
Key order/Remove order and exact markers edit complete stable-ID permutations.
Before first key use setup; after key hold, wrap restores start. Source 4.3
drawOrder offset subset recognized, invalid collisions/unknown slots rejected.
Actual macOS native overlap 24,788 pixels switched, exact wrap and Undo
restored all; registered Save matches CLI bytes. Animated attachment switching SPX/13 is implemented; unsupported folder/mixing inputs fail closed.

### Logical attachment slots (SPX/13)

```sh
openspine set-slot-group Model.spx Grouped.spx BodySlot BodyA BodyA BodyB
openspine set-attachment-key Grouped.spx Animated.spx Flap 0.5 BodySlot BodyB
openspine set-attachment-key Animated.spx Hidden.spx Flap 0.75 BodySlot ""
openspine inspect-visible Hidden.spx Flap 0.5
```

Stable logical slot IDs group existing native region/mesh alternatives
without conflating geometry IDs. One setup active or hidden; discrete
animation keys hold selected attachment. Members remain contiguous in
every layer order and move as a whole block; unsafe splits, deletion or
rebinding refuse. Inspector Activate/Hide, attachment timeline and key
removal preserve exact Undo. Real native overlap 24,768 pixels switched
then hidden, wrap/Undo exact and saved bytes match CLI. Supported source default-skin alternative region mapping now shares this native model.

### Original source attachment subset

Explicit source conversion accepts multiple rigid region alternatives in
one original default skin, plus animation slots/attachment keys. Stable
logical source slots and deterministic alternate IDs remain separate; the
same legacy single named region still uses its previous implicit ID.
Null/missing key name hides; unknown or explicit empty names, unsupported
skin/type/tint, and collapsed frame times fail closed. Source drawOrder
offsets move logical slots, expanding member blocks. Actual imported
fixture: 17,462 pixels switch/hide and exact Undo, logical group rows and
readable active names. No multi-skin or full weighted-mesh source conversion claim; see the bounded subset below.

### Exact mesh authoring
Native SPX indexed triangles now support arbitrary bounded creation, vertex
position/UV edits, exact 1–4 influence weights, triangle replacement/removal
and safe unreferenced vertex deletion through the CLI. Modeling Inspector
supports full influence addition/transfer/removal and vertex geometry with
Undo. [Commands and limits](docs/SPX.md#arbitrary-mesh-authoring).

Original 4.3 default-skin mesh conversion now supports bounded unweighted
and one-to-four-influence weighted mesh geometry, mixed draw order and
discrete attachment alternatives. Unsupported authoring metadata and
nonunit weights fail closed. [Source compatibility](docs/SPX.md#bounded-original-43-mesh-source-conversion).

SPX/14 preserves optional original mesh hull, edge convention/order, and
source size metadata. Setup displays exact edge/hull overlays; explicit
metadata edits and Clear are supported without silent topology loss.
[Metadata commands](docs/SPX.md#spx-version-14-mesh-authoring-metadata).

SPX/15 supports native and bounded original 4.3 mesh deform keys, correctly
distinguishing unweighted absolute versus weighted local offsets. Animation
Inspector edits local per-influence X/Y with Undo and exact timeline selection.
[Deform contract](docs/SPX.md#spx-version-15-deform-key-tracks).

SPX/16 retains original sampled cubic deform progress and exact raw timing,
with explicit linearization and Undo rather than silent native substitution.
[Sampled deform contract](docs/SPX.md#spx-version-16-source-sampled-cubic-deform-progress).

SPX/17 offers opt-in persisted asset GUIDs, shared atlas references and exact
metadata-only refactor guards independent of attachment IDs and paths.
[Asset catalog commands](docs/SPX.md#spx-version-17-persistent-asset-guid-catalog).

Images now browses persisted GUIDs using stable Agent semantic rows and
references; filtering/reveal and metadata-only path refactor preserve
selection, with Undo. [Native/Agent evidence](docs/Editor.md#persistent-asset-guid-browser).

SPX/18 supports bounded original multi-skin region/mesh variants with separate
stable skin, placeholder and geometry identities, default fallback and exact
animation placeholder keys. Skins selection and placeholder editing support
Undo. [Native/source skin contract](docs/SPX.md#spx-version-18-named-skin-variants-and-stable-placeholders).

Native skin construction now supports explicit migration, add/rename/clone,
custom placeholder/variant binding and guarded deletion; Skins and Slots
offer actual clone/override authoring and Undo. [Native skin commands](docs/SPX.md#native-skin-and-variant-authoring).

SPX/19 supports normalized slot and attachment RGBA, native/source linear and
stepped color animation (full RGBA or independent RGB and alpha), and actual
straight-alpha texture/solid mesh compositing. Tint Inspector and exact keys
support Undo. [Tint contract](docs/SPX.md#spx-version-19-slot-and-attachment-tint).

SPX/20 supports signed nonuniform bone scale with normal affine inheritance,
independent native absolute or original 4.3 relative scale keys (linear/step),
weighted geometry, reflected textures, exact matrix inspection and Undo. Other
inheritance modes and scaled IK are explicitly unsupported; local shear follows
in SPX/21.
[Affine scale contract](docs/SPX.md#spx-version-20-affine-bone-scale).

Opt in to **Textures** to render visible region and mesh PNG attachments
together. A shared GUID/path atlas is decoded once, per-attachment crops and
tints remain independent, and **Preview** presents a clean scene. The bounded
cache handles metadata changes, explicit refresh, eviction and solid fallback.
[Scene PNG cache contract](docs/Editor.md#scene-png-texture-cache).

SPX/21 adds normal-inheritance local shear X/Y in degrees, independent native
absolute or original 4.3 setup-relative linear/stepped animation and matrix
composition with signed nonuniform scale, weighted geometry and exact Undo.
[Local shear contract](docs/SPX.md#spx-version-21-normal-local-shear).

SPX/22 supports a true independent convex clipping attachment, including a
logical end slot whose attachment may be hidden. CPU clipping preserves UV
and straight-alpha tint for regions and weighted meshes; Tree, validated
vertex edits, create/remove and Undo. One unweighted convex mask is supported;
weighted/concave/inverse/nested and animated mask switching remain explicit
unsupported cases. [Clipping contract](docs/SPX.md#spx-version-22-convex-clipping-attachment).

## Headless game runtime

Use the independent [Wang runtime package](runtime/README.md) and explicit
`export-runtime INPUT.spx NEW.spxr` / `export-resources INPUT.spx NEW.json`
for a versioned canonical bounded SPXRBIN1 envelope, resource GUID manifest,
affine CPU bone/triangle snapshots and events. It uses the editor's same checked
model/geometry; no GUI dependency, image loader or GPU API.

## Agent-native atomic batch

See [strict transactional JSON request and reviewed plan](docs/AgentBatch.md)
for `plan-batch` and exclusive `apply-batch` with exact source/batch/result
digests, typed edits, and no partial output or asset move.

### Multiple independent two-bone constraints (SPX/24)

`set-ik INPUT OUTPUT ID ROOT CHILD TARGET_X TARGET_Y BEND` inserts or
updates the exact stable ID; `inspect-ik INPUT` lists every ID, root/child
bone name, static world target and bend; `remove-ik INPUT OUTPUT ID`
removes only that ID. A single chain retains earlier native wire
versions; 2–32 independent static chains select SPX/24. Distinct limbs
may share an unconstrained ancestor, but shared/ancestor-coupled
constrained roots and affine transforms refuse. Target is world-space,
not an animated target bone. The Constraints tree and viewport target
crosshairs have separate stable IDs; captured setup target drag updates
the solved pose in preview before a single checked history transaction.
No claim of original constraint ordering, softness/stretch/mix,
target-bone animation, or full renderer parity.

### Animated world-space IK target/mix tracks (SPX/25)

```sh
openspine set-ik-mix Model.spx Model.spx Aim 0.5
openspine set-ik-key Model.spx Model.spx Walk Aim x 0.25 linear 40
openspine set-ik-key Model.spx Model.spx Walk Aim mix 0.25 stepped 0.75
openspine inspect-ik-keys Model.spx
openspine remove-ik-key Model.spx Model.spx Walk Aim mix 0.25
```

Setup mix is 0..1 (1 default, omitted in old wire). A clip can key
world X, world Y or mix independently with outgoing linear/step and
setup before the first key, hold after the last. Mix 0 is exact FK,
mix 1 is the original rigid IK solution, partial mix interpolates local
angles via shortest arc while preserving each contiguous segment length.
Crossfade interpolates target/mix parameters before solving. Inspector
supports setup mix and animation channel keys; the selected constraint
has three stable exact timeline rows. This is native world-target
animation, not original target-bone constraint import or stretch,
softness, arbitrary ordering or other constraint modes.

### Independent target-bone IK and supported original 4.3 setup (SPX/26)

```sh
openspine bind-ik-target Model.spx Model.spx Aim Target
openspine inspect-ik-targets Model.spx
openspine unbind-ik-target Model.spx Model.spx Aim
```

An IK can bind to a bone in an unconstrained branch (including a shared
unconstrained ancestor). World target tracks X/Y and bound targets are
mutually exclusive; mix remains keyable. Target FK is sampled after
local pose/crossfade and before the independent IK solver. Bound target
markers follow animation; edit the target bone, not the static crosshair.
Unbind retains evaluated setup-world target. Bone deletion/protected
reparent and overlapping/coupled target chains reject transactionally.

The original 4.3 JSON `constraints[]` adapter accepts independent
contiguous rigid two-bone IK, explicit target bone, default mix1 or
exact zero FK, default zero softness and false compress/stretch/skin.
Source positive child bend maps to native negative joint-side bend.
Canonical stable constraint IDs required. Constraint-specific animation,
source partial mix, unsupported scaleY/custom fields, other constraint
types or coupled ordering refuse; ordinary target-bone animation in
supported bone tracks works. Original file/sidecar/assets are never
modified, no full original solver or visual parity claim.

### Persistent bone GUIDs (SPX/27)

```sh
openspine enable-bone-guids Model.spx Guided.spx
openspine inspect-bone-guids Guided.spx
openspine resolve-bone-guid Guided.spx GUID
openspine rename-bone-guid Guided.spx Renamed.spx GUID OldName NewName
openspine reorder-bones Guided.spx Reordered.spx GUID1 GUID2 ...
openspine reparent-bone-world Guided.spx Reparented.spx GUID OLD_PARENT_GUID_OR_- NEW_PARENT_GUID_OR_-
```

Explicit migration creates canonical project-scoped lowercase 128-bit
GUIDs from a persisted deterministic lineage seed (the pre-migration
canonical snapshot) and creation serial; identical snapshots intentionally
share lineage. No random/global collision-free namespace is claimed.
Name changes do not change IDs. Creation serial advances past deletions;
Undo/Redo preserve exact historical snapshots. Legacy files stay
unchanged until enabling. Complete permutation must list every GUID
once, parent before child, with all dependent numeric references remapped
(including sorted weighted influences and their exact deform offset pairs).
Native UI GUID-mode hierarchy, viewport and timeline preserve selection
through rename/reorder; typed Dev and reviewed Agent operations use exact
stable IDs. Existing name-based APIs are still explicit; no index/name
alias in GUID-mode semantic controls. Runtime export retains GUIDs and
parent GUIDs; no silent private source or sidecar identity migration.

### Sampled original tint curves (SPX/28)

Original 4.3 slot RGB, alpha and RGBA cubic arrays now retain all independent
channel control values and raw numerical times/endpoints. Playback follows the
original ten-segment float32 sample cache rather than the native exact cubic
solver. The editor's tint Inspector shows **Sampled → Linear** at the exact
outgoing key. This explicit conversion is Undoable; editing or deleting an
endpoint or inserting a key inside a sampled interval refuses until conversion.
Agent CLI: `inspect-tint-curves INPUT` and
`remove-tint-curve INPUT OUTPUT CLIP KIND ID START MASK`. Invalid curve shape,
out-of-range controls, nonmonotone/collapsed sampled times, unsupported source
version and overlapping full/partial tracks fail closed. This is not arbitrary
source curve mixing or two-color shader support. Runtime package 1.7.0.

### Direct native Graph handles

In Graph, select a bone key and choose native **Ease** if no cubic exists.
The outgoing curve's two visible control points can be dragged while both
segment endpoints are in the timeline view. Horizontal movement is constrained
to monotone normalized time; vertical movement uses the frozen visible value
range. The graph previews the candidate without changing the project, release
commits one Undoable edit, and Escape/capture/focus/geometry loss cancels.
Original sampled source curves are not draggable until explicit native
conversion. Agents use the existing `set-curve` command or reviewed
`set-curve` batch for exact numeric edits; pointer-only handle IDs are
reported by Dev but not exposed as fake click actions.

### Exact Dopesheet track retiming

In Animation/Dopesheet, drag a registered non-bone key: event occurrence,
draw order, logical attachment, skin placeholder, RGB/A tint, scale, shear,
mesh deform or IK. A ghost marks the proposed time while the model remains
unchanged. Release applies one checked edit; Escape, focus/capture loss,
view resize or stale selection/model cancels. Source-marked key times retain
their float32 identity. Discrete event occurrences may intentionally coexist at
one timestamp; other same-track destination collisions reject. Sampled source
curve endpoints or insertions that would split an interval refuse until the
curve is explicitly converted/removed, never silently flatten.

Agents use `inspect-track-keys INPUT` (exact marker ID, clip name, time,
source-float32 flag), then `move-track-key INPUT OUTPUT KEY_ID NEW_TIME`
or a reviewed batch operation `{"op":"move-track-key","id":"<exact marker ID>","to":0.5}`.
Batch also accepts the existing exact `toHex` form. One retime per operation;
full batch is atomic. This is not a multi-selection/ripple or arbitrary
source-curve retiming solver.

### Simultaneous mixed-track translation

Dopesheet **Multi** toggles an explicit selection (up to 64 visible key
identities in one clip). Click marker(s) to select/deselect, choose **Move N**,
then drag a selected marker as the anchor. All visible selected keys display
candidate ghost positions and nothing mutates until release. A successful
release applies one uniform offset as one Undo; the translated IDs remain
selected. Ordinary single-key drags remain available when Multi is off.

In Multi mode, **Del N** deletes exactly the 1–64 selected keys in one
clip as one Undoable edit, including mixed track types. An empty
selection or armed drag cannot delete the cursor's bone key. The original
project, selection and history remain intact on invalid/stale or duplicate
IDs, cross-clip selections, protected sampled endpoints or orphaned curves.
Resolve the protected curve explicitly first; deletion never silently
rewrites curves. Single-key Delete retains its ordinary behavior outside Multi.

With Multi active, click a timeline marker first to explicitly focus the
selection, then press physical forward **Delete** (not Backspace).
Only its first unmodified down event is accepted; held, repeated, or
duplicate-down input cannot delete again. Other pointer-downs, modifiers,
text/IME, modal panels, capture, playback, armed drag and focus loss
retire that intent. An unfocused selection never becomes a global Delete
target. Existing text-field and non-Multi behavior stay unchanged.
[WGIE memory replay](tests/MultiDeleteShortcut.test.wang) passed three
VM and three native cases with the pinned font in an isolated directory;
no real OS keyboard or visible window was used.
The [focused regression](tests/MultiDelete.test.wang) passed four VM and
four macOS native cases using the documented stock Wang 1.1.0 compiler;
the desktop entry passed strict ownership checking. Visible-window click
replay and installer qualification are separate gates.

Agent CLI `inspect-track-keys` now includes exact `boneTrack:<clip>:<bone identity>:<time hex>` IDs as well as the nine non-bone tracks.
`translate-track-keys INPUT OUTPUT DELTA KEY_ID...` accepts signed decimal
offsets or exact `hex:<16 lowercase IEEE754 float64 hex digits>`. Reviewed
batch operation: `{"op":"translate-track-keys","ids":["<exact key ID>"],"delta":0.25}`
(or mutually exclusive `deltaHex`). All final destination collisions are checked
across selected and stationary records before mutation, so a selected key may
occupy another selected key's vacated time. Distinct co-timed event occurrences
remain legal (stationary first, translated equal-time occurrences in original
order). Native cubic endpoint identities translate without changing controls;
sampled source endpoints/interval splitting refuse until explicit conversion,
and the final model must validate. This is not ripple editing, copy/paste,
multi-clip retiming or arbitrary source sampled curve reparameterization.

### Portable compatible timeline clipboard

Dopesheet **Multi** → select keys → **Copy N**, choose a compatible target
clip and cursor time, then **Paste at cursor**. The internal clipboard keeps
only exact selected key payloads and related complete native cubic curves;
it does not change the project on copy, access the OS clipboard or export
assets/source metadata. Paste is one Undoable edit, retains the new selected
IDs, and rejects existing destination collisions rather than silently
overwriting them. Copied distinct events get deterministic fresh occurrence
IDs; repeated event-only paste at the same timestamp remains legal.

The versioned `openspine-key-clipboard/v1` JSON is bounded to 64 keys and
32 KiB. It carries source clip, exact relative float64 hex offsets, stable
source IDs, typed target references and a SHA-256 compatibility digest of
animation-stripped setup. GUID bone display renames are compatible, but
incompatible structural setup/legacy identity changes refuse; this is not
arbitrary cross-rig retargeting. Copy both endpoints of a native cubic to
retain it. Sampled source endpoints or paste into a sampled interval refuse
until explicitly converted. Float32 source key identity and exact payload
are retained. No source project contents, asset bytes or setup rows are
embedded in the packet.

Agent CLI:
```
openspine copy-track-keys INPUT NEW_PACKET.json KEY_ID...
openspine paste-track-keys INPUT NEW_OUTPUT.spx CLIP ANCHOR_OR_hex:FLOAT64 PACKET.json
```
Both derivatives use new-only atomic file publication. A reviewed Agent
batch can inline the exact packet string in
`{"op":"paste-track-keys","clip":"Target","anchor":0.5,"packet":"<exact packet JSON text>"}`
(or exact `anchorHex`). Input is unchanged; final checked model is published
only after review. The packet can be inspected without opening the editor.

### Explicit rigid world-preserving setup reparent

Choose a new parent by enrolled GUID and the expected current parent (`-` means root). The editor's separate **World parent** choice/apply controls or reviewed batch operation `reparent-bone-world` preserve setup world transforms, region and weighted geometry; later-parent selection applies a deterministic parent-first permutation and remaps weighted/deform references. One Undo restores the exact original bytes. The existing local-preserving parent controls remain separate. The world operation fails closed for any affine/IK model or animation transform keys on the moved bone or old/new ancestors; animated descendants remain supported. No general animated reparent, affine decomposition or exact pixel-identical connectors promise.

### Direct setup bone world translation

Select a GUID-enrolled bone in Modeling, then drag its green plus handle. The camera stays fixed so the candidate world delta maps to the selected bone's local parent frame; preview evaluates its descendants, attached regions, and weighted mesh without editing the document. Release commits one Undo; Esc, lost capture/focus, resized window, changed source or selection refuse the edit. Reset Fit restores automatic framing. Rigid, single-owner, unconstrained setup only; transform keys on the moved bone/ancestors, affine transforms and IK are explicitly refused.

`openspine move-bone-world INPUT OUTPUT GUID PARENT_GUID_OR_- X Y` accepts bounded signed decimals or `hex:<16 exact float64 hexadecimal digits>` for each world coordinate. Reviewed batch operation `move-bone-world` uses `guid`, `parentGuid`, `xHex`, and `yHex`. Native Dev publishes this handle as pointer-only; Agent uses reviewed batch rather than pretending an activate is a drag.

### Verified local PNG import and region creation

The Modeling **Images** tab supports explicit `Attach verified PNG` after the
bone and asset GUID catalogs are enabled. Select the target bone, open Images,
choose an existing registered image or type a canonical project-relative PNG
path, then Inspect. A real decoded thumbnail, dimensions, stable asset GUID
and digest are reviewed before a new dimension-sized region is attached.
Existing catalog paths reuse the same GUID; a new path is deterministically
enrolled for the current project lineage. One Undo/Redo changes metadata
only; no file is removed. The original unverified reference path editor
remains separate.

The strict ingest profile accepts noninterlaced RGBA8 with consecutive
IDAT chunks, verified CRC, zlib and scanline length/filter; maximum 8 MiB
encoded, 16 MiB decoded and 250 million decoder work units. The broader
ordinary texture preview is not this ingest validator. Files are read only
beneath the selected project folder through checked canonical relative paths
and the bounded held-file reader. There is no directory scan, external
chooser or symlink following. A later external file edit is not prevented.

```text
openspine verify-local-png Project.spx Incoming/Character.png
openspine copy-local-png Project.spx Incoming/Character.png Art/Character.png EXPECTED_SHA256
openspine attach-local-png Project.spx NewProject.spx Art/Character.png EXPECTED_SHA256 ASSET_GUID REVISION BONE_GUID REGION_ID
```

The copy command explicitly publishes a new binary only and never replaces
a destination or deletes the source. The attach command revalidates exact
content and creates a new project in the same folder with no replacement.
These are distinct operations, not a two-file atomic transaction. A native
Dev typed path and explicit inspect/attach controls use the same file guard.
