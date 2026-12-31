# SPX version 1 (OpenSpine original format)

SPX is an original format, not Spine JSON or binary. Its first version is
UTF-8, LF-delimited, tab-separated, with a required trailing LF. It preserves
source order and exactly preserves accepted IEEE-754 binary64 fields (including
negative zero) with fixed-width lowercase hex. Hex is chosen instead of
locale-dependent decimal serialization; humans can inspect evaluation via CLI.

| Record | Fields after tag |
|---|---|
| SPX | literal `1` |
| project | nonempty name |
| bone | name, parent index, X, Y, rotation, length |
| clip | name, duration |
| key | bone index, time, X, Y, rotation |
| end | none |

The first two records are SPX and project. Bone records precede all clip
records. Each key belongs to the most recent clip. A project ends with one end
record and LF. Unknown records/versions, unexpected fields, extra lines and
missing terminators fail; no partial model is returned. Names are case
sensitive, 1–128 UTF-8 bytes, no ASCII control characters, unique among their
own bone/clip namespace. Parent indices are canonical decimal integers; -1
denotes a root, otherwise a parent precedes its child. Multiple roots are legal.
The 0-based bone index refers to the same file's bone order, not a persistent
GUID. Key indices must be valid; duplicate bone/time pairs within a clip
are rejected. Key order need not be sorted.

Binary64 values are exactly 16 lower-case hex digits, most-significant nibble
first; e.g. 1.0 = `3ff0000000000000`. Numeric values must be finite and in
[-1,000,000, 1,000,000]; bone length nonnegative, duration positive,
time in [0,duration]. Coordinates are +X right, +Y up and rotations in
counterclockwise degrees. Child translations are in parent-local coordinates;
parent length does not implicitly affect child origin. Local rotations sum along
the hierarchy. Animation keys replace local X/Y/rotation. Before the first key,
interpolate from bind pose at time zero; after last key hold. Interpolation is
linear, rotation unwrapped; playback itself clamps to the clip range.

Limits: 1 MiB UTF-8 input; 1–256 bones; 0–32 clips; 4,096 keys total.
Bounded reading, UTF-8 validation, decode and model validation happen before
use, and write validation precedes atomic replacement. Unknown project
versions are rejected rather than silently migrating.

Version 1 does not yet contain image attachments, meshes, curves, physics,
skin definitions, draw order, deformation or event tracks. Those require a
versioned schema extension, not an undocumented opaque field.

## SPX version 2: rigid region slots

SPX/2 retains the same records and numeric representation. It adds one or more
`region` records after the last bone/clip/key, before `end`:

`region<TAB>ID<TAB>NAME<TAB>BONE_INDEX<TAB>ASSET_PATH<TAB>X<TAB>Y<TAB>ROTATION<TAB>WIDTH<TAB>HEIGHT`

At most 256 regions. ID is unique, 1–64 ASCII alphanumeric, underscore or
hyphen characters, and independent of display name; edits use the ID and
preserve record position. NAME uses normal name rules; bone index must exist.
Removing a referenced bone is rejected; removing another leaf remaps indices
transactionally. Asset paths are relative normalized UTF-8 virtual paths,
1–512 bytes, forward slashes; absolute, drive, traversal, repeated separators,
Windows reserved components and control characters are rejected. No file is
read or embedded by a region record. Geometry is finite and bounded as above;
width/height strictly positive. Coordinates and rotation locate the rectangle's
center and angle in bone-local space. Region order is retained.

SPX/1 remains canonical for models without regions; adding the first region
automatically upgrades to SPX/2. Deleting the final region writes SPX/1 again.
SPX/2 with no region is rejected as noncanonical. The existing original sample
remains byte-identical SPX/1 and both versions are fully decoded/validated.
Region asset references do not imply a texture loader; weighted mesh persistence,
mesh authoring and rendering are future stages.

## SPX version 3: weighted mesh slots

Version 3 extends the same deterministic format. Any project containing at
least one mesh writes version 3; regions may coexist and retain their version
2 representation, preceding all meshes. If the final mesh is removed, encode
writes version 2 when regions remain or version 1 otherwise.

Each mesh contains these records, in this order:

- `mesh<TAB>ID<TAB>NAME<TAB>ASSET_PATH`
- One `vertex<TAB>U<TAB>V<TAB>BONE_INDEX<TAB>X<TAB>Y<TAB>WEIGHT_UNITS[...]` per vertex.
  Repeat the four influence fields 1–4 times. UV is normalized [0,1] from image top-left; X and Y
  are bone-local, with inverse bind transformation already applied.
- One `triangle<TAB>A<TAB>B<TAB>C` per triangle. Indices are local zero-based
  vertex indices, distinct within each triangle.

Mesh and region IDs share one namespace. Mesh IDs and relative asset references
follow region restrictions; changing a mesh by ID retains its position. Bone
influences are in strictly ascending bone-index order (no duplicates), using
positive canonical decimal integer weight millionths. Each vertex must sum to
exactly 1,000,000, so the stored weights are deterministically normalized,
without serializing rounded floating-point weight sums. Binary64 U/V and
local positions use the same finite exact hex encoding as the previous
versions. Geometry limit across the project: 32 meshes, 1,024 vertices and
6,144 indices (2,048 triangles), a minimum of three vertices and three indices
per mesh. This intentionally small persistence limit is separate from the
larger runtime skinning batch limits. Overall 1 MiB file limit still holds.
Empty/noncanonical sections, vertices after triangles, invalid references,
weights, nonfinite coordinates and repeated/out-of-range triangle indices
are rejected.

No asset files are fetched, embedded or decoded. This is indexed topology
and weighted world-position evaluation, not manifold validation, UV packing,
GPU rendering, or mesh deformation authoring. `examples/ClockworkBirdMesh.spx`
is the original 877-byte three-vertex sample with deliberately metadata-only
asset path.

## SPX version 4: one static two-bone IK constraint

Version 4 requires exactly one `ik` record after all bones, clips, regions
and meshes. Removing it emits the otherwise canonical version 1, 2 or 3.
Record: `ik<TAB>ID<TAB>ROOT_INDEX<TAB>CHILD_INDEX<TAB>TARGET_X_BITS<TAB>TARGET_Y_BITS<TAB>BEND`.
ID follows stable native IDs; root/child are parent-first indices with a
contiguous direct parent-child chain (child local X equals root length, local
Y zero); both lengths must be at least 1e-6. Child translation keys must
keep those offsets. World-space target is bounded binary64 with the existing
finite/1e6 checks; bend is exactly +1 or -1. Additional constraints, cycles,
invalid geometry, incompatible edits or alternative record order reject.

Evaluate applies the analytic two-bone solver when the root's world pose is
resolved, overriding root/child rotations and child joint position; descendants
inherit the solved poses. Root position keys still apply; root/child rotation
keys are retained but overridden by the active constraint. Removing the
constraint restores FK without dropping keys. `LocalPose` remains unconstrained
local animation data. Out-of-reach target is clamped by the analytic solver.
No animation of targets, mix, arbitrary hierarchy geometry, extra constraints,
original editor IK import or scale/shear. Existing SPX/1–3 examples roundtrip
byte-exactly.

## SPX version 5: frozen source profile

Version 5 requires one `source-profile` final record, after optional SPX/4
IK and all other supported records. The payload has three canonical Base64
fields: decoded canonical source `assetRoot` (maximum 512 bytes, `.` for
absent), its original exact JSON string token (maximum 2048 bytes, empty
when absent), and exact raw source `document.skeleton` JSON object token
(maximum 8192 bytes). The codec validates UTF-8, object syntax and matching
root lexeme without interpreting the frozen metadata. Older project formats
are emitted unchanged when the profile is absent. IK and profile can coexist.

The original conversion adapter supports only known 4.3 source settings:
`spine`, `images`, `hash`, bounding metadata and `fps`. Unknown fields or
other versions reject rather than lose data. Relative asset root and image
prefix are mapped to canonical project-relative region asset paths, with
explicit new output in the original directory; no absolute path, traversal,
implicit resource lookup, asset moving or copying. This profile is historical
source provenance, not a live source mirror; native edits do not rewrite it
or imply source-format export/reconstruction.

## SPX version 6: outgoing component step mask

When any key has a nonzero step mask, version 6 writes all `key` records with
a final decimal mask field: X=1, Y=2, rotation=4, sum 0–7. A masked component
holds its left key value until the next exact key; unmasked components remain
linear. Zero masks everywhere emit prior canonical version (1–5); version 6
requires at least one nonzero mask. IK and source profile may coexist.
Updating existing key values retains mask; deleting keys deletes their masks.
Source importer supports `curve:"stepped"` or absent linear curves and
merges independent translation/rotation times preserving outgoing modes;
unsupported curves and step on final source key reject. No Bézier or mixer semantics.

## SPX version 7: explicit attachment layer order

SPX/7 adds a complete, nonempty permutation of existing stable region and mesh
IDs in back-to-front order. Append `draw-order<TAB>ID` once per attachment,
after every other record and before `end`. Every attachment occurs exactly
once; unknown, duplicate, missing or out-of-order records fail validation.
At most 288 records (256 regions + 32 meshes). Like SPX/6, every key contains
an outgoing step mask (including zero); optional existing IK and provenance
records are preserved. Decoder line cap for SPX/7 is 8,300 and the 1 MiB cap
remains unchanged. Older files use implicit regions followed by meshes,
preserving exact bytes. Explicit order survives attachment edits, append,
deletion and region-to-mesh conversion; newly added attachments append at
the front. Reset removes the explicit order and selects the lowest applicable
older schema. Order is static setup state, not an animation track.

`inspect-draw-order INPUT` prints zero-based back-to-front ID rows.
`set-draw-order INPUT OUTPUT ID...` applies a complete permutation;
`move-draw-order INPUT OUTPUT ID earlier|later` swaps a neighbor;
`reset-draw-order INPUT OUTPUT` restores implicit order. Rejected edits do
not replace the destination. Native editor Inspector Back/Front controls
perform one undoable transaction. No atlas, animated draw-order conversion
or original JSON export is implied.

## SPX version 8: PNG atlas subrectangles

SPX/8 retains SPX/7 key masks and optional explicit draw-order, IK and source
profile. One or more records `atlas-rect<TAB>ID<TAB>X<TAB>Y<TAB>WIDTH<TAB>HEIGHT`
follow all other records. Each ID identifies an existing region or mesh whose
relative AssetPath is a PNG. At most one record per attachment; pixels are
top-left based canonical decimal integers. X/Y nonnegative, width/height
positive, right/bottom ≤4096. At least one rect required. Total record cap
8,600; unchanged 1 MiB file cap. The actual image is not loaded by the model
codec; CLI setting checks the bounded PNG candidate relative to OUTPUT, and
native preview checks the complete decoded texture dimensions before
publication. Invalid rectangles fail closed. The texture uses only the
specified subrect with existing rigid geometry/mesh normalized UVs.

Use `set-atlas-rect INPUT OUTPUT ID X Y WIDTH HEIGHT`,
`inspect-atlas-rects INPUT`, or `remove-atlas-rect INPUT OUTPUT ID`.
Removing the last rect selects the lowest applicable older schema. When a
rect exists, changing its PNG path requires explicit removal first, rather
than silently applying a stale crop. Region-to-mesh conversion preserves the
same ID and crop, deletion removes it. Static crops are not rotated/trimmed
atlas imports, animation tracks, or an atlas packing/cache system.


## Conventional text atlas adapter (external, explicit)

The native codec never guesses external atlas names. The separate bounded
reader understands conventional 4.3 page metadata and either bounds or
xy/size region coordinates, plus offsets/orig/rotate/index for validation
and eligibility. Limit 256 KiB UTF-8 text, 8,192 lines, 64 pages, 1,024
regions. CRLF accepted; duplicate or conflicting fields fail. Page paths
must be normalized relative PNG paths. Unknown metadata is reported as
unsupported for that page/region. Explicit binding checks an exact unique
region, page eligibility, and the output-relative associated PNG dimensions;
it then performs one atomic native edit of the chosen attachment asset path
and crop. Other attachments and all source/atlas/image bytes remain unchanged.
Current rectangle subset requires unrotated, untrimmed, nonindexed, straight
alpha, nonrepeating PNG. Linear/Nearest page sampler settings are recognized
but not transferred to runtime. Full visual/atlas interoperability remains
a separate gate.


## SPX version 9: outgoing component cubic curves

After all other records, one or more `curve<TAB>CLIP_INDEX<TAB>BONE_INDEX<TAB>START<TAB>END<TAB>CHANNEL<TAB>X1<TAB>Y1<TAB>X2<TAB>Y2`
records. CLIP_INDEX, BONE_INDEX and CHANNEL are canonical decimal indices
(0 X, 1 Y, 2 rotation); all times and controls are binary64 hex as before.
START and END identify existing adjacent keys on that bone exactly; no
duplicate component, step-mask overlap, or IK-child translation. X1/X2
are normalized time controls, 0 ≤ X1 ≤ X2 ≤ 1; Y1/Y2 are absolute local
component values, including overshoot within the finite project bounds.
Curve count ≤4,096; line cap 12,700, byte cap unchanged. SPX/9 retains previous
optional records and outgoing key masks. Removing the last curve restores
the lowest applicable native format byte-for-byte.

Evaluation is native mathematical cubic: invert monotone time with 36 fixed
bisection iterations, evaluate Bernstein cubic value, preserving exact
key endpoints. It is not the original Spine 4.3 runtime's sampled float32
ten-segment approximation; that uses the distinct SPX/10 import mode below.
Moving an endpoint updates exact identity while preserving normalized time
and absolute value handles if adjacency remains valid. Inserting/removing
a key that invalidates a curve, or applying a conflicting step mask, fails
closed; explicitly remove the curve first.

CLI: `set-curve INPUT OUTPUT CLIP BONE TIME x|y|rotation X1 Y1 X2 Y2`,
`remove-curve INPUT OUTPUT CLIP BONE TIME x|y|rotation`,
`inspect-curves INPUT`. Existing atomic edit/destination validation applies.

## SPX version 10: preserved source sampled interpolation

SPX/10 retains every prior optional record and native exact cubic
`curve` records. At least one `sampled-curve` record is required. Fields
after tag: clip index, bone index, START, END, channel, raw relative
start/end component values, raw absolute timeline time handle 1, its
raw relative value, raw absolute timeline time handle 2, its raw relative
value, setup/bind component offset, raw source start/end times. Index
fields canonical decimal; all real fields use binary64 hex. START/END
match native adjacent keys at the source float32-narrowed frame times.
The source raw times and numeric controls are stored separately, not
reconstructed from narrowed values. The original JSON file/lexemes are
untouched; this is not editable lossless JSON reserialization.

The explicit 4.3 adapter stores nine interior forward-difference sample
points rounded to float32 and interpolates their ten segments at the
float32 query time, then adds the frozen relative-to-setup offset. Samples
are deterministically regenerated from retained raw values. Curved
translation arrays require eight controls (four each axis), rotation
four. Source 4.3 metadata is required. Existing independent key unions
that split a sampled segment refuse conversion rather than silently
substituting native cubic or approximating a split. Source frame times
which collapse after float32 narrowing, nonmonotone handles/sample times,
unsupported rotation-wrap cases and step conflicts are rejected.
Removing or explicitly replacing a sampled curve with native cubic is
allowed; implicit retiming/value edits on its endpoints refuse mutation.
The old SPX/1–9 schema remains byte-exact.

54 synthetic component samples including raw decimal end 0.9 were
verified against the privately executed original pure sample-table
algorithm plus its interpolation contract (max absolute error
3.553e-15). This is a sampled component subset, not whole source playback,
mixing, pose or original-project parity.


## SPX version 11: timed gameplay events

After all optional geometry/profile/curve records, one or more definitions:

`event-def<TAB>NAME<TAB>INT32<TAB>FLOAT_HEX<TAB>BASE64_UTF8_TEXT`

and zero or more occurrences:

`event-key<TAB>ID<TAB>CLIP_INDEX<TAB>TIME_HEX<TAB>NAME<TAB>MASK<TAB>INT32<TAB>FLOAT_HEX<TAB>BASE64_UTF8_TEXT`

Definition names are unique validated UTF-8 names; occurrence stable IDs
are globally unique in the event namespace, ASCII alphanumeric/underscore/
hyphen. Clip indices and mask 0–7 canonical decimal. Override bits int=1,
float=2, text=4; unset fields must hold canonical zero/empty and resolve
from the referenced definition. Empty explicit overridden string is distinct
from inheritance. Int supports the full signed int32 range; finite binary64
float magnitude ≤1M; text ≤1,024 UTF-8 bytes without NUL, Base64 preserves
tabs/newlines. Source event definitions and events with audio or volume/
balance semantics are rejected until supported. Same-time duplicates remain
distinct by stable ID and stored insertion order; occurrence records are
chronological by clip and time. Definitions ≤256, occurrences ≤4,096,
line cap 17,100 and total 1 MiB. SPX/11 retains prior optional sampled/native
curve and atlas records; removing all definitions/occurrences selects the
lowest applicable prior format.

`CollectEvents(model,clip,from,to,wraps)` gathers exclusive-from inclusive-to
on a forward playhead. Initial from=-1 includes time zero; on a wrap dispatch
tail through duration, then head from zero, preserving exact duplicate order.
Wrap count 0–4 and batch limit 8,192, rejection returns no partial list.
A seek or scrub does not dispatch. The CLI `events-between INPUT CLIP FROM TO WRAPS`
prints loop ordinal, occurrence ID, time, name, resolved integer/float/text
(base64) as TSV. Definitions/keys may be edited via set-event-definition,
set-event-key, remove-event-key and remove-event-definition, or queried with
inspect-events. Referenced definitions refuse removal until occurrences
removed. Source 4.3 event-only clips/defaults/overrides and narrow float32
event frame time are imported explicitly; raw source bytes unchanged.
No source audio, reverse playhead, multi-track mixing or arbitrary event
callback execution is asserted.


## SPX version 12: animated attachment draw order

After all prior records (including optional event records), append one or
more `draw-key<TAB>CLIP_INDEX<TAB>TIME_HEX<TAB>ID...` records. Each key
contains a complete back-to-front stable-ID permutation of every existing
attachment, exact clip/time, no duplicates or missing/unknown IDs. Keys
chronological with unique time per clip; ≤1,024 keys and ≤16,384 total ID
references; line cap 18,200, 1 MiB byte cap unchanged. Evaluation holds the
latest key at/before the clip time; before first key use static setup order,
and wrap to start naturally restores setup or time-zero key. Attachment add
appends its ID to every existing key, remove deletes it from all, explicit
region-to-mesh conversion preserves its position; removing the final
attachment removes now-empty keys. Last key removal selects prior schema.

CLI set-draw-key INPUT OUTPUT CLIP TIME ID..., remove-draw-key INPUT OUTPUT
CLIP TIME, move-draw-key INPUT OUTPUT CLIP TIME ID earlier|later,
inspect-draw-keys INPUT, inspect-draw-at INPUT CLIP SECONDS (clamped).
The native animation Inspector Back/Front swaps neighbors in a full key
at the exact cursor; timeline Key order, Remove order and exact key marker
enable explicit editing. No interpolated blending of ordering.

The explicit source 4.3 drawOrder adapter supports the current one-default-
attachment-per-slot region subset. Source offset records must refer to
ascending unique source slots and distinct in-bounds target positions;
unmoved slots fill remaining positions in setup order. Missing/empty/null
offsets restore setup; source frame time f32-narrowed and duplicate/collapsed
times rejected. Source drawOrderFolder, mixed skin/attachment switching,
per-track draw-order mixing and other unsupported fields remain separate.


## SPX version 13: logical slots with switchable native attachments

After all earlier optional records, add one or more logical slot groups:
`slot-group<TAB>GROUP_ID<TAB>SETUP_ACTIVE_OR_EMPTY<TAB>ATTACHMENT_ID...`.
A group ID is stable ASCII; it is a distinct namespace from geometry
attachment IDs. Members are existing, disjoint stable region/mesh IDs,
one or more, and groups must be contiguous blocks in every complete setup
and animated draw order. Exactly one setup member is chosen, or empty hides
the group. Ungrouped geometry remains independently visible. Group block
moves preserve internal order; splitting a group permutation is rejected.
Removing a grouped attachment requires explicit membership change first;
ungrouping requires removing its switch keys. Region-to-mesh conversion
preserves the same ID, setup/key membership and explicit layer position.

After groups, optional stepped keys:
`attachment-key<TAB>CLIP_INDEX<TAB>TIME_HEX<TAB>GROUP_ID<TAB>ACTIVE_ID_OR_EMPTY`.
One key for each exact clip/time/group; chronological across clips/time.
Before first key use group setup; hold latest value, empty means hidden.
At wrap, current playhead start determines visible member. The renderer
filters the full layer order to active alternatives (or none), rather than
moving the logical layer. ≤288 groups, ≤4,096 switch keys, line cap 22,600,
total 1 MiB unchanged. SPX/13 requires at least one group and preserves
all prior independent geometry/animation records.

Explicit CLI set-slot-group INPUT OUTPUT GROUP ACTIVE_OR_EMPTY ID...,
remove-slot-group INPUT OUTPUT GROUP, set-attachment-key INPUT OUTPUT CLIP
TIME GROUP ACTIVE_OR_EMPTY, remove-attachment-key INPUT OUTPUT CLIP TIME
GROUP, inspect-slot-groups, inspect-attachment-keys, inspect-visible INPUT
[CLIP SECONDS]. Use empty argument "" for hidden, not a magic attachment
ID. Native groups support the explicit default-skin source subset below; multiple skins, color and broader mesh source features remain open.


### Original default-skin region alternatives and attachment keys

The explicit wrapper-v1/4.3 importer now accepts one default skin with one or
more rigid-region alternatives per original slot. Source slot names (native
valid ASCII IDs) identify logical groups when alternatives, hidden setup or
attachment timelines need them. Existing one-region same-name nonanimated
slots retain prior implicit geometry IDs/bytes. The source attachment name
remains its geometry display name. When it differs from the slot name,
a deterministic bounded hash of slot/name plus collision salt creates the
geometry ID; dictionary reordering does not change it. Group membership
retains source logical slot order, original drawOrder offsets apply to
logical slots, and expand every group contiguously.

Source attachment keys under animation slots/attachment accept exact
existing default-skin names, or null/missing name for hidden. Explicit
empty key names, unknown names, malformed or collapsed float32 frame times,
unsupported slot timelines (e.g. tint), nondefault/multiple skins, source
mesh/other attachment kinds, and unsafe relative assets fail closed.
No published private source/asset/fixture. Actual independently authored
source-shaped fixture demonstrated 17,462 overlapping native pixels
switching/hiding, restored source-key Undo and semantic logical group
hierarchy; source/companion untouched. This is a supported region subset,
not complete Spine/skin/export/runtime fidelity.

## Arbitrary mesh authoring

SPX/3 and later already represent up to 1,024 project mesh vertices and 2,048
triangles with 1–4 ordered, distinct positive bone influences per vertex
(total exactly 1,000,000 units). No format version change is needed.

Commands take INPUT OUTPUT before the remaining arguments:
* `new-mesh-triangle ID NAME ASSET BONE X0 Y0 X1 Y1 X2 Y2`: new ID only; fixed initial UVs.
* `set-vertex-weights ID VERTEX BONE UNITS [BONE UNITS...]`: unsorted distinct bone names accepted, canonicalized by index, exact integer units required; preserve current setup-world point.
* `set-mesh-vertex ID VERTEX X Y U V`: change setup-world point and normalized UV while preserving weight units.
* `append-mesh-vertex ID X Y U V BONE`: initially rigid, unconnected vertex.
* `set-mesh-triangle ID TRIANGLE A B C`: zero-based indices; replace existing triangle or append at count.
* `remove-mesh-triangle ID TRIANGLE`: cannot remove last triangle.
* `remove-mesh-vertex ID VERTEX`: must be unreferenced; remaining indices remapped, at least three vertices retained.

All modifications validate and publish through the existing transactional
model and atomic save. Invalid references, duplicate bones, nonpositive units,
incorrect total, invalid UV, malformed/duplicate triangle indices, and
referenced deletion fail closed. No automatic geometry generation, winding,
manifold, or non-self-intersection guarantee. Input is unchanged on failure.

### Bounded original 4.3 mesh source conversion

The explicit original-editor JSON conversion now accepts default-skin
attachments with `type: "mesh"`, checked relative `path`, normalized
`uvs` pairs, `triangles` indices and `vertices`. Unweighted vertices
contain exactly two slot-bone-local coordinates per UV pair. Weighted records
contain a count followed by distinct `boneIndex,x,y,weight` tuples, with
one to four influences. The source reader accepts bounded plain decimals
up to six fractional digits, canonicalizes bone order and requires exactly
one million integer weight units per vertex. The referenced original runtime
uses float32 local vertices/UV/weight and directly sums weighted world
coordinates; we narrow local geometry/UV to float32 but use exact integer
normalization, so do not claim bit-identical source float32 accumulation
for arbitrary weight decimals. Nonunit totals are refused instead of
renormalized and silently altering source shape. Mesh groups, setup and
animated active/hidden choice, and mixed region/mesh draw order are preserved
with the existing SPX/3–13 representation as appropriate; optional metadata uses SPX/14. No implicit image
or atlas loads. Hull, edges, width/height metadata use the SPX/14 extension below. Linear/stepped mesh deform is described in SPX/15 below. Linked mesh,
animated color, multi-skin and unrecognized fields are rejected rather than
discarded. Original source/companion never changed; new output only.

## SPX version 14: mesh authoring metadata

A `mesh-meta ID MASK HULL EDGE_SCALE WIDTH_HEX HEIGHT_HEX [EDGE...]`
record follows legacy attachment key records. Presence bits: hull=1,
edges=2, width=4, height=8. Absent fields use zero values; explicit edges
null has scale 0 and no endpoints, explicit empty array scale 1. Edge scale
1 stores vertex indices and 2 stores coordinate-pair offsets. Raw edge
direction/order and convention are preserved; edge endpoints are validated
in range/divisible by scale, undirected pairs unique and non-self. Hull is
zero or at least three and no larger than vertex count. Size is bounded
nonnegative authoring metadata, not a live texture size or geometry scale.
No automatic triangulation or polygon-convexity assumption. At most 6,144
edge endpoints per project and original 1 MiB native file limit.
Original reference supports two index conventions: hull coverage
disambiguates, else direct indices win if valid, otherwise validated doubled.
Source null edges are preserved; unknown or invalid metadata fails.
Older SPX/1–13 without metadata encode unchanged, and SPX/14 requires a
metadata record.

CLI: `inspect-mesh-metadata INPUT`, `set-mesh-metadata INPUT OUTPUT ID MASK HULL EDGE_SCALE WIDTH HEIGHT [EDGE...]` and `clear-mesh-metadata INPUT OUTPUT ID`.
Topology edits are intentionally blocked while metadata remains, rather than
silently remapping original authoring intent. Vertex positions/UV/weights may
change without changing vertex indexing. Explicit clear is required before
topology changes. Deleting a mesh also deletes its attached metadata.

## SPX version 15: deform key tracks

Each `deform-key CLIP_INDEX MESH_ID TIME_HEX MODE STEP VALUE_HEX...`
stores an exact key with one pair of local components per canonical mesh
influence (including one rigid influence per unweighted vertex). Clip/mesh
stable identity and strictly increasing times per track; a track cannot mix
representations. Mode 0 is native float64 local additive offsets. Mode 1 is
source unweighted absolute local float32 values (source adds sparse offsets
to setup values at key construction). Mode 2 is source weighted per-influence
float32 additive offsets, reordered from the source record's original bone
order to native canonical order. Source time and values preserve float32
identity; linear interpolation uses float32 in source modes and float64 in
native mode. Before first key use setup; exact key/outgoing stepped or
linear segment and final held key. CPU skinning adds offsets in local space
before bone transform/weighting; no arbitrary GPU skinning or original
renderer bit-identical claim. Source original weighted geometry/weight
storage remains subject to the bounded mesh conversion contract.

Original JSON uses
`animations.<clip>.attachments.default.<slot>.<mesh>.deform`.
Sparse `offset` (scalar index) and `vertices` are expanded with zero
relative offsets, including omitted vertices at setup. Out-of-bounds shapes,
collapsed times, unknown/mixed targets, unsupported curve shapes and
other attachment timeline types refuse. Source unweighted keys are expanded
to absolute local positions, not treated as weighted offsets. At most 1,024
keys and 32,768 values per project; original 1 MiB encoded file cap.

CLI: `set-deform-key INPUT OUTPUT CLIP MESH TIME MODE linear|stepped VALUES...`,
`remove-deform-key INPUT OUTPUT CLIP MESH TIME`, `inspect-deform-keys INPUT`.
Modes 1/2 use float32 narrowed values. Geometry, topology, influence edits
and mesh deletion refuse while deform keys reference the mesh. Explicit clip
deletion removes its attached keys and remaps remaining clip indices. Clear
all deform keys to return to the appropriate previous SPX format; old
SPX/1–14 encode unchanged. No automatic deform remap, unrestricted source curves,
linked/shared attachment interpolation or multi-track blending.

## SPX version 16: source sampled cubic deform progress

`deform-curve CLIP MESH START_HEX END_HEX RAW_START_HEX RAW_END_HEX X1_HEX Y1_HEX X2_HEX Y2_HEX`
is an outgoing original-mode segment after deform key records. Original
4.3 deform cubic curves use normalized progress (0–1), not per-channel
absolute transform values. The native reader stores raw plain-decimal source
endpoint times and handles, preserves their float32 frame identity, computes
the original nine interior float32 progress/time samples using the distinct
deform coefficient, and linearly interpolates their ten spans. Time controls
must be monotone within raw endpoints, progress handles/nodes restricted to
0–1, sample times strictly increasing. Existing exact adjacent keys required
and no stepped conflict; implicit insertion within a sampled segment or
endpoint removal is rejected. Endpoint values can change without changing
the progress curve. No unrestricted overshoot or linked/multitrack promise.

CLI `inspect-deform-curves INPUT`,
`set-deform-curve INPUT OUTPUT CLIP MESH RAW_START RAW_END X1 Y1 X2 Y2`,
`remove-deform-curve INPUT OUTPUT CLIP MESH START`.
Explicit remove linearizes the segment and restores SPX/15 if the last
sampled curve; previous format bytes remain unchanged without curves.

## SPX version 17: persistent asset GUID catalog

Opt in with `enable-asset-catalog INPUT OUTPUT`. Existing SPX/1–16 bytes
remain unchanged without migration; the catalog persists even if empty.
Each canonical 32 lowercase hexadecimal nonzero GUID identifies an asset,
not a relative path, region/mesh ID, row ordinal or skin. Migration allocates
one GUID per distinct existing path and creates a binding for every
attachment. Two attachments using the same atlas share one GUID but retain
distinct attachment IDs and crop rectangles. Catalog rows (`asset-catalog
REVISION`, `asset GUID PATH`, `asset-binding ATTACHMENT_ID GUID`) follow
existing records. All binding paths must match their referenced catalog
record. Maximum 4,096 assets, native model attachment limit 288, original
1 MiB file budget. Wang's lexical index rejects path aliases, ASCII case
inconsistency and file/directory-prefix collisions; no filesystem scan or
automatic moves. New attachments bind an existing matching path or allocate
a new GUID; removing attachment leaves its asset registered.

CLI `inspect-assets INPUT`, `resolve-asset INPUT GUID`,
`register-asset INPUT OUTPUT GUID PATH EXPECTED_REVISION`,
`plan-asset-refactor INPUT GUID EXPECTED_REVISION OLD_PATH NEW_PATH`, and
`rename-asset-reference INPUT OUTPUT GUID EXPECTED_REVISION OLD_PATH NEW_PATH`.
The read-only plan validates the candidate, reports exact affected attachment
IDs and old revision. Apply updates catalog path and every bound attachment
in that project snapshot, preserving stable GUID/crops, and increments
catalog revision. It does not move a filesystem path or inspect file bytes;
a separately authorized move is required. A stale revision, old path mismatch,
unknown GUID, path collision or invalid reference refuses before publication.
Undo restores the previous exact snapshot and revision; revision is a
persisted snapshot guard, not an external monotonic clock. External agents
must use their current document/frame identity where simultaneous writers
matter.

## SPX version 18: named skin variants and stable placeholders

Skin identity (stable ID and display name), logical slot group identity,
placeholder identity (stable ID, group, display name), and actual geometry
identity are distinct. A skin variant maps one skin + placeholder to one
geometry member of that slot group. Every managed geometry is mapped once,
every placeholder has a variant, and groups remain contiguous in setup and
all draw orders. `default` is mandatory; selected active skin overrides
the named placeholder, falling back to the default skin if absent, hiding
when neither binds it. Source skins with restrictions requiring bones or
constraints are not implemented: absent/null/empty lists are accepted,
nonempty lists refuse. Skin-managed slots have separate setup placeholder
and exact held clip/time placeholder keys, not legacy geometry switch keys.
Empty placeholder hides. Existing legacy groups continue independently.

Records follow earlier records, in order:
`active-skin SKIN_ID`, `skin ID NAME`, `skin-slot GROUP SETUP_PLACEHOLDER`,
`skin-placeholder ID GROUP NAME`, `skin-variant SKIN_ID PLACEHOLDER_ID GEOMETRY_ID`,
`skin-key CLIP_INDEX TIME_HEX GROUP PLACEHOLDER_ID`. Limits: 32 skins,
288 slots/placeholders/variants, 4,096 skin keys; same 1 MiB file budget.
Names and IDs validated, unique per declared scope. Original multi-skin
4.3 regions and bounded mesh variants use deterministic IDs derived from
skin/slot/attachment names (not declaration order). Original slot attachment
timelines resolve name to shared placeholder, and original deform tracks
resolve exact explicit skin geometry, never fallback to another skin's
deform. Skin-specific clipping, linked/shared meshes, sequence, tint, required
bones/constraints, multi-track/mixing and unsupported fields fail closed.
Default-only original conversion stays in its prior native format.

CLI `inspect-skins INPUT`, `inspect-skin-keys INPUT`,
`set-active-skin INPUT OUTPUT SKIN_ID`,
`set-skin-setup INPUT OUTPUT GROUP PLACEHOLDER_OR_EMPTY`,
`set-skin-key INPUT OUTPUT CLIP TIME GROUP PLACEHOLDER_OR_EMPTY`,
`remove-skin-key INPUT OUTPUT CLIP TIME GROUP`,
`inspect-visible-skin INPUT SKIN_ID [CLIP SECONDS]` (read-only explicit
runtime skin choice). Native model does not implicitly remap or split managed groups; explicit native construction commands below build and edit the complete validated model.

### Native skin and variant authoring

`enable-native-skins INPUT OUTPUT` converts existing geometry/group
selection and held attachment keys to default skin placeholders without
changing render selection. Ungrouped geometry becomes a singleton managed
slot. Placeholder IDs are stable hashes of native group + geometry identity;
new skin IDs and placeholder IDs are explicit. Native skin construction
retains exact existing draw blocks when adding geometry (an explicit
permutation is materialized when required).

* `add-skin INPUT OUTPUT ID NAME`, `rename-skin INPUT OUTPUT ID NAME`,
  `clone-skin INPUT OUTPUT SOURCE_ID NEW_ID NAME`, `remove-skin INPUT OUTPUT ID`.
* `add-skin-slot INPUT OUTPUT SKIN GROUP PLACEHOLDER NAME UNGROUPED_GEOMETRY`
  creates a managed singleton slot; `add-skin-placeholder INPUT OUTPUT SKIN GROUP PLACEHOLDER NAME UNGROUPED_GEOMETRY`
  extends an existing managed group. `rename-skin-placeholder` changes
  display name, not stable ID; `remove-skin-placeholder INPUT OUTPUT ID`
  requires no setup/key references and cannot remove the last slot geometry.
* `bind-skin-variant INPUT OUTPUT SKIN PLACEHOLDER UNGROUPED_GEOMETRY`,
  `clone-skin-variant INPUT OUTPUT TARGET_SKIN PLACEHOLDER SOURCE_SKIN`,
  `remove-skin-variant INPUT OUTPUT SKIN PLACEHOLDER`.

Full skin clone duplicates explicit source variants only (missing names
remain default fallback); override clone copies resolved source geometry,
including fallback. The deterministic new geometry ID depends on target
skin + stable placeholder and remains stable across remove/reclone,
independent of display name. Geometry/influences/UV, atlas rectangle,
mesh author metadata, deform keys/curves and existing asset GUID binding
are independently preserved. New member joins the same contiguous block
in every setup/animated draw permutation. Clone fails atomically on
collision or existing geometry/resource budget. Active/default skin delete,
last or referenced default variant, referenced placeholder and geometry
with deform keys all refuse; deleting a valid alternate override exposes
default fallback if present. No silent source or asset file mutation,
no implicit topology/deform remap; Undo restores exact prior model.

### SPX version 19: slot and attachment tint

- `inspect-tints INPUT`, `inspect-tint-keys INPUT`, `evaluate-tint INPUT GEOMETRY [CLIP TIME]`.
- `set-tint INPUT OUTPUT KIND ID HEX`, `clear-tint INPUT OUTPUT KIND ID`. `KIND`
  0 is an independent geometry-as-slot, 1 is a logical slot group, 2 is an
  attachment-local static tint. HEX is RGB/RGBA, six/eight hex digits, default alpha 255.
- `set-tint-key INPUT OUTPUT CLIP KIND ID TIME MASK linear|stepped native|source R G B A`
  and `remove-tint-key INPUT OUTPUT CLIP KIND ID TIME MASK`. Mask 1 RGB (A=0),
  2 alpha (RGB=0), 3 RGBA; channels finite normalized 0..1. Keys are slot/group
  only, outgoing curves; full RGBA cannot coexist with independent RGB/alpha.
  Setup values hold before each first channel key and final keys hold after.
  Source key frames/endpoint values are float32, interpolation float64. Source
  tint subset preserves original 4.3 setup slot/region/mesh color and linear/step
  rgba, rgb and alpha tracks; cubic tint, dark/two-color and nonnormal blend
  modes refuse conversion. No implicit color or mode loss.

Slot tint multiplies attachment RGBA once; texture shader combines straight-alpha
texture coverage with that opacity once. Debug fills use their base color multiplied
by RGB and effective opacity; editing outlines/handles remain visible intentionally.
Old untinted SPX wire stays unchanged. Skin cloning preserves independent attachment
color; former standalone slot setup/key color moves explicitly when enabling native
skins. Removing a tinted standalone geometry requires explicit clear. All edits
are transactional.

### SPX version 20: affine bone scale

- `set-bone-scale INPUT OUTPUT BONE X Y`: signed setup scale, ±32 inclusive,
  omitted setup is 1,1. Setting 1,1 removes its record. Zero scale is allowed
  for render/pose, but ill-conditioned or singular inverse bind refuses.
- `set-scale-key INPUT OUTPUT CLIP BONE x|y TIME linear|stepped native|source VALUE`,
  `remove-scale-key INPUT OUTPUT CLIP BONE x|y TIME`, `inspect-bone-scales INPUT`,
  `inspect-scale-keys INPUT`, `evaluate-matrix INPUT CLIP_OR_- TIME` (setup uses `- 0`).
  Per-axis native points are absolute; source points retain float32 time/value
  as setup-relative multipliers, double interpolation and multiplication.
  Before-first uses setup; outgoing step/linear and held final, no mixed mode
  within the same axis. Combined original `scale` and independent `scalex`/
  `scaley` are supported but overlapping combined/independent tracks refuse.
- Normal inheritance composes local R×diag(scale) matrices and transformed
  translation parent-first. Nonuniform parent scale and child rotation may
  produce shear in the world matrix. Local shear is added separately by SPX/21. Rigid old evaluations retain the original rotation-only path,
  and old files encode the same bytes. For affine, `evaluate` reports the
  angle of the actual world X axis, while `evaluate-matrix` is authoritative.
- Region local corners, weighted local influence points, source deform offsets
  and mesh rebind use the full world matrix; no GPU skinning claim. Conservative
  maximum matrix path norm ≤1,000,000 and center bound ≤990,000,000, cumulative
  across all clip endpoints/curve handles. Setup scale/keys prevent silent bone
  removal; index changes remap remaining records, clip removal removes its keys.
  SPX/20 original explicit 4.3, normal inheritance, zero shear required. Source
  sampled cubic scale, region-local scale fields, nonnormal inheritance and
  any rigid IK plus affine record explicitly refuse.

### SPX version 21: normal local shear

- `set-bone-shear INPUT OUTPUT BONE X Y` (signed degrees ±3600; setup zero/zero
  clears the record), `set-shear-key INPUT OUTPUT CLIP BONE x|y TIME
  linear|stepped native|source VALUE`, `remove-shear-key INPUT OUTPUT CLIP
  BONE x|y TIME`, `inspect-bone-shears INPUT`, `inspect-shear-keys INPUT`.
  `evaluate-matrix` is the same authoritative world matrix inspection.
- Native shear keys are absolute, source 4.3 keys retain float32 endpoint
  values/time and sample setup-relative additive angles, before-first setup,
  outgoing linear/step and held final. Combined `shear` or independent
  `shearx`/`sheary`; overlapping forms, unsupported cubic, invalid axis/order
  and mixed source modes refuse. Independent scale and shear tracks coexist.
- Normal local columns use angle rotation+shearX (signed ScaleX),
  rotation+90+shearY (signed ScaleY), parent-first composition. Region corners,
  weighted local influence points, deform offsets and inverse bind use the
  same full matrix. A singular/ill-conditioned inverse refuses; rendering
  zero-area geometry is valid. Conservative path norm includes both column
  magnitudes when any nonzero authored shear is possible. Legacy zero-shear
  and rotation-only paths retain exact original wire and evaluation.
- Non-normal inheritance, source sampled cubic shear, original region-local
  scale fields and affine + rigid IK remain unsupported, not silently dropped.

### SPX version 22: convex clipping attachment

- `set-clipping INPUT OUTPUT ID NAME BONE END_KIND END_ID_OR_- COLOR_OR_-
  BEFORE_ID_OR_- X Y X Y X Y ...`, `inspect-clipping INPUT`,
  `remove-clipping INPUT OUTPUT ID`. Clipping has its own stable ID and
  nontextured local polygon, never a fake region/mesh/asset GUID. Exactly one
  strict convex polygon of 3–64 vertices, finite checked local coordinates;
  duplicate/collinear/concave/self-crossing polygons fail closed.
- End kind0 skeleton end (`-`), 1 independent drawable attachment ID, 2 logical
  group ID. Start is the clipping's independent full draw order entry. The end
  marker is checked after the full logical slot (including hidden/inactive
  attachments), not merely rendered geometry. End must follow the mask in setup
  and held animated permutations. A new native clipping inserts before exact ID
  or at end; existing edits use `-` and explicit draw-order commands to move.
  Removing mask removes only its own order entry; Undo restores prior exact
  bytes. Bone/end deletion/group conflicts refuse; if enabling native skins
  migrates a former standalone end into a logical group its end identity follows.
- Original single default-skin 4.3 clipping attachment, always active with
  matching setup name, unweighted vertex pairs narrowed to source float32,
  exact `end` name and optional attachment author color preserved. Convex true/
  false and inverse false accepted only for a genuinely strict convex polygon.
  Weighted, concave, inverse, nested, skin variants/alternatives, animated start
  or clipping deformation, clipping-slot tint/blend explicitly refuse. Original
  project bytes/companion untouched; no lossless original schema claim.
- Actual clipping transforms its polygon by the same checked affine bone and
  clips each rendered triangle in model space using half-plane intersection;
  crossings linearly interpolate UV. Reflection flips winding; degenerate
  transformed polygon clips all. Textured and solid pieces retain effective
  color/straight alpha; no unclipped fallback after a clipping failure.
  Whole-project conservative generated fan limit 65,536 triangles. No GPU
  stencil, inverse/concave or general clipping performance claim.

### SPX version 23: atlas frame
`atlas-frame ID X Y PACKED_WIDTH PACKED_HEIGHT ORIGINAL_WIDTH
ORIGINAL_HEIGHT OFFSET_X OFFSET_Y ROTATION` (tab-separated, canonical
integers). Rotation 0/90/180/270; 90/270 swap packed physical dimensions
to recover trimmed original orientation. Offsets are bottom-origin.
Untransformed full rectangles remain legacy `atlas-rect` rows. Frame
rows are only necessary for actual rotation or trim; reject invalid
crop, offset, original size, duplicate or unknown attachment. Shared
runtime/editor UV-domain transparent trim then packed orientation
before world clipping. Bind command resolves relative atlas and page
PNG from output project, no source/asset write. Reader 1.2.0+.

### SPX version 24: independent multi-IK
Two to 32 existing `ik ID ROOT CHILD TARGET_X TARGET_Y BEND` records
in insertion order, stable IDs and parent-first contiguous disjoint
rigid two-bone chains, no constrained ancestor overlap, no affine.
Single chain still emits prior schema. V24 bone-key rows include the
outgoing mask like later native versions. Removing only one constraint
can reduce to earlier wire. Reader 1.3.0+.

### SPX version 25: optional IK mix/keys
`ik-mix ID FLOAT64_HEX` (nondefault setup 0..1, 1 omitted);
`ik-key CLIP_INDEX ID CHANNEL FLOAT64_TIME_HEX STEP FLOAT64_VALUE_HEX`.
Channel 0 world target X, 1 world target Y, 2 mix; independent
strictly ascending exact times, step0 linear, step1 held. Setup before
first and hold last. Known constraint ID required, 4096 key cap and
32 setup mixes. Mix0 exact FK, mix1 rigid solver, partial local-angle
shortest interpolation with contiguous lengths; target/mix crossfade
before solve. Remove clip remaps indexes, remove constraint removes
its own keys/mix. Reader 1.4.0+, unchanged SPXRBIN1 envelope. No
source target-bone, softness/stretch/ordered constraints or cubic
IK interpolation in this schema.

### SPX version 26: independent IK target bone
`ik-target-bone ID BONE_INDEX` row follows optional IK setup mix/keys.
Canonical known stable constraint ID, parent-first bone index, cap32.
The target is not under any constrained root (including the same chain).
No world target X/Y keys for the bound ID; mix remains valid. Unbinding
sets the static target to the current setup FK world location; reparent,
delete, and conflicting chain authoring refuse or update checked indexes.
Local crossfade before target FK and independent solver; original 4.3
target-bone setup adapter preserves supported full/FK0 and inverted
bend semantics, not general source constraints. Reader runtime1.5.0+,
older versions unchanged.

### SPX version 27: persistent bone GUID catalog
`bone-guids SEED NEXT_SERIAL` at end of project records, then one
`bone-guid GUID` row per bone in exact storage order. Seed/GUID canonical
32 lowercase nonnil hex, unique GUIDs, bounded positive canonical
serial up to 2147483646 strictly greater than active count. Explicit
migration derives seed from the exact canonical pre-GUID snapshot
with a separate domain; each created bone gets SHA-256 prefix of
seed, advancing serial and initial name. Persisted seed/IDs are not
recomputed from mutable names. Identical pre-migration snapshots share
lineage intentionally; no globally random or cross-project identity
claim. Deletion retains next serial; restoring historical snapshot
restores that serial/canonical content. Full exact GUID permutation
requires parent-first and remaps all checked references, including
weighted bone ordering and corresponding flattened deform pairs.
Reader runtime1.6.0+. Earlier schema readers reject unknown 27.
The parser uses canonical numeric version and exact established
per-version record caps/feature minima, encoder emits key masks
from actual wire version. 26 old golden schemas and 52 cap boundaries
verified against frozen pre-GUID CLI; no old accepted wire flattening.

### SPX versions 28–31

The authoritative reader and writer are in [Project.wang](../runtime/src/Project.wang).
Choose the highest required version from model content. Do not bump the header
by hand, flatten curves, or discard preserved sections to force an older version.

| Version | Required content and wire additions |
| --- | --- |
| 28 | Sampled tint curves. Each `tint-curve` records the clip index, target kind and ID, mask, normalized start/end, source start/end and channel data. Preserve the exact binary64 fields. |
| 29 | Preserved constraint JSON in `constraints-raw`. The single encoded UTF-8 payload decodes within 65,536 bytes. It is the final record before `end` when present. |
| 30 | Typed transform, path and physics constraints, affine scale/shear curves or path attachments. Typed records have separate bounds and validation. Preserved source data may coexist. |
| 31 | Path constraint slot names or preserved extra animation data. A `path-constraint-slot` binds a declared constraint ID to its slot. The optional `animations-raw` JSON decodes within 65,536 bytes and precedes any `constraints-raw`. |

The native model remains bounded to 1 MiB when encoded. A preserved source
section alone proves no evaluation or editing parity. The optional
[GUID index](AgentBatch.md#world-edits-and-indexed-stores) stores canonical
SPX bytes with a separate head and page manifest. It adds no SPX version.

## SPX version 32 · Linear working color space

SPX/1–31 implicitly use Gamma. A Linear project uses version 32 and one
mandatory third row, immediately after the project name. The separator is
a single tab and the row ends with LF.

```text
SPX	32
project	Example
color-space	linear
```

Other records obey the same limits and ordering as in the earlier cumulative
versions. The row limit is 66,001, including the trailing empty line. Missing,
duplicate, misplaced or unknown modes fail decoding. To switch back to Gamma,
use the encoder to emit the lowest native version that represents the model.
Removing the row by hand would leave an invalid header and potentially the
wrong key layout.

The flag chooses RGB calculations for tint interpolation, multiplication,
compositing and shading. Texture and tint RGB stay sRGB-encoded. Coverage,
alpha keys, depth and identifiers remain scalar data. Source curves preserve
their stored control values. The Linear sampler converts RGB controls before
interpolating. A runtime pack carries the setting in its canonical SPX payload.
See [engine setup and calibration](ColorSpace.md) for the manifest and examples.
