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
