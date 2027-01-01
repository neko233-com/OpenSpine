# Agent transaction format

`openspine plan-batch INPUT.spx REQUEST.json` reads the bounded native
project and a bounded strict JSON request, applies the existing checked
editor operations sequentially to a private model, and returns a machine-
readable JSON report. No source, assets, output, or sidecar changes.
`openspine apply-batch INPUT.spx REQUEST.json NEW_OUTPUT.spx PLAN_SHA256`
re-evaluates the complete plan against the exact same source and request,
requires the reviewed plan digest, and atomically publishes a **new**
same-directory native SPX file. Existing destinations, symlinks and changed
source/request/result are refused; no partial model/export and no asset move.

## Request

Raw source SHA-256 is the hash of the exact native SPX bytes, not the imported
original JSON, path or name. For a live editor use the canonical model hash
from the Dev inspection (live unsaved state is authoritative). An example:

```json
{
  "schema": "openspine-agent-batch/v1",
  "expectedSourceSha256": "<64 lowercase hex SHA-256>",
  "operations": [
    {"op":"rename-bone","bone":"Wing","name":"RigWing"},
    {"op":"set-key","clip":"Flap","bone":"RigWing","timeHex":"3fe0000000000000","x":35,"y":7,"rotation":90},
    {"op":"set-step","clip":"Flap","bone":"RigWing","time":0.5,"mask":2},
    {"op":"rename-asset-reference","guid":"22222222222222222222222222222222","revision":3,"oldPath":"Art/Old.png","newPath":"Art/New.png"}
  ]
}
```

Supported exact op fields (besides `op`):

| Operation | Required fields |
| --- | --- |
| rename-mesh | id, oldName, name |
| auto-weight / bake-shapes | request (inline object) |
| apply-parameters | rig, values (inline objects) |
| set-vertex-weights | id, vertex, bindings (array of {bone or boneGuid, weightUnits}) |
| paint-weights | id, bone or boneGuid, mode (add or erase), samples (array of {vertex, weightUnits}) |
| set-vertex | id, vertex, x, y, u, v |
| append-vertex | id, bone or boneGuid, x, y, u, v |
| remove-vertex | id, vertex |
| set-triangle | id, triangle, a, b, c |
| remove-triangle | id, triangle |
| enable-bone-guids | none |
| rename-bone-guid | guid, oldName, name |
| move-bone-world | guid, parentGuid, xHex, yHex |
| rotate-bone-world | guid, parentGuid, rotationHex |
| reparent-bone-world | guid, oldParentGuid, newParentGuid |
| reorder-bones | guids (complete parent-first GUID permutation) |
| rename-bone | bone, name |
| add-bone | name, parent, x, y, rotation, length |
| set-bone | bone, name, parent, x, y, rotation, length |
| add-clip | name, duration |
| set-clip | clip, name, duration |
| set-key | clip, bone, time, x, y, rotation |
| remove-key | clip, bone, time |
| move-key | clip, bone, time, to |
| move-track-key | id, to or toHex |
| translate-track-keys | ids, delta or deltaHex |
| delete-track-keys | clip, ids; standalone one-operation canonical-source request only |
| paste-track-keys | clip, anchor or anchorHex, packet |
| set-step | clip, bone, time, mask (0..7) |
| set-curve | clip, bone, time, channel (x/y/rotation), x1, y1, x2, y2 |
| remove-curve | clip, bone, time, channel |
| rename-asset-reference | guid, revision, oldPath, newPath |

[Mesh review and modeling](AgentModeling.md) uses the same request on disk and
in the desktop Agent panel. [Bird](../examples/Agent/Bird.batch.json) combines
binding, renaming, deformation and parameter animation. At most four operations
per batch may be auto-weight, bake-shapes or apply-parameters in total. Embed
objects directly. A nested digest refers to the exact input for that step,
the original bytes at index zero and the canonical candidate thereafter.
For auto-weight, put the operation first to reuse the outer digest.

Mesh IDs stay stable across label changes. Provide the exact old label and a
distinct new name of 1–128 UTF-8 bytes without ASCII controls. Vertex and
triangle indices are zero-based and refer to the candidate at each step.
Use setup world coordinates for x/y. A new triangle uses the current triangle
count as its index. Remove incident triangles before deleting a vertex.
Existing deformation keys protect geometry and weights. Topology metadata
also prevents adding or deleting vertices or changing triangles.
[Wing](../examples/Agent/Wing.batch.json) binds 1–4 distinct bones with
positive integer weights totaling 1000000, then paints a sparse selection.
Brush amounts are 1–1000000 per distinct vertex.

Names refer to the state **after preceding operations**. A bone's numeric
parent/index references stay consistent through rename or valid parent-first
edit. Persistent GUIDs require explicit `enable-bone-guids`; no legacy
identity is silently invented. After enabling, use `rename-bone-guid` with
exact old name and `reorder-bones` with every GUID once in parent-first
order. For `set-bone` and all key/curve operations `boneGuid` is an exact
mutually exclusive alternative to `bone`; for `add-bone` / `set-bone`,
`parentGuid` is an exact alternative to `parent`. Root is `"-"` in either
parent field. Reorder remaps all supported references and flattened
weighted deform pairs atomically; no arbitrary file/content edits. Key time fields accept either a plain JSON
decimal (≤6 fractional digits) or a mutually exclusive `timeHex` / `toHex`
string with 16 lowercase hex IEEE-754 bits, for exact source float32-narrowed
key time identities. Numbers must meet native checked bounds. Catalog GUID
and expected current revision/path are mandatory; all bound geometry references
are updated together, the asset file is never touched. Unknown/duplicate/
missing fields, conflicting time representations, malformed JSON/UTF-8,
invalid operations and unsupported data refuse the whole plan. 1–64 operations,
request ≤64KiB and native source/result ≤1MiB.

## Review receipt

`plan-batch` reports `schema=openspine-agent-plan/v1`, `ok`, `error`,
`failedIndex` (zero-based; −1 outside an operation), and on success:
`sourceSha256`, `batchSha256`, `resultSha256`, `planSha256`,
`operationCount`, ordered human-readable operation descriptions and
`resultBytes`. Review changes, then pass exact `planSha256` to apply.
It is SHA-256 of UTF-8
`"openspine-agent-batch/v1\n"+sourceSha256+"\n"+batchSha256+"\n"+resultSha256`.
Even whitespace changes in the raw batch require a new review. Invalid
or unchanged complete candidate fails and returns no candidate. There is no
arbitrary code evaluation, shell, file move, arbitrary asset import or
implicit legacy conversion. This is deterministic snapshot-derived output,
not a live lock on other writers; original source is never written.

CLI usage:

```sh
openspine plan-batch Demo.spx Request.json
openspine apply-batch Demo.spx Request.json Revised.spx <reviewed-planSha256>
```

Actual focused native CLI and strict VM/native tests use synthetic inputs,
verify result hash and exact source/asset preservation, wrong digest, stale
request, late failure rollback and two competing publishers (exactly one
success). Run `python3 tools/VerifyBatch.py <built-native-openspine>`.


## Planning keyframe edits

Send related setup and timeline edits in one request, in their intended
order. You can interleave the following operations without serializing the
whole project after each change when the batch fits the limits below.

- Create, update and rename bones with `add-bone`, `set-bone`, `rename-bone`
  and `rename-bone-guid`.
- Move or rotate a rigid setup using `move-bone-world` or
  `rotate-bone-world`. Each step checks the current parent GUID, animation
  on the target and its ancestors, and the latest setup pose. If the
  operation should precede animation of that chain, put it before the
  first key on the chain.
- Create or update clips with `add-clip` and `set-clip`.
- Edit keys and interpolation with `set-key`, `set-step`, `move-key`,
  `remove-key`, `set-curve` and `remove-curve`.
- Move a bone marker or event occurrence with `move-track-key`. Use
  `translate-track-keys` for simultaneous moves across timelines.
  Single moves of other marker types keep their per-type removal checks
  and complete round trips.
- Update geometry and bindings with `set-vertex`, `append-vertex`,
  `remove-vertex`, `set-triangle`, `remove-triangle`, `set-vertex-weights`
  and `paint-weights`. A `rename-mesh` inside this run preserves the
  candidate. Use the stable mesh ID and the latest vertex indices.

For a brush stroke, group the changed vertices into a single `samples`
array. The next stroke uses the resulting integer weights. A bone edit
before a weight change updates the setup pose used for inverse binding.
Deleting a vertex compacts higher vertex indices and their triangle
references. A later request must use that new order. See the
[mixed mesh tests](../tests/BatchMesh.test.wang) for checked examples,
including a failed intermediate edit followed by an attempted repair.

The planner edits its private
candidate and checks each step. A later edit cannot repair an invalid
intermediate state. For example, with 4,096 keys already in the project,
remove a key before adding its replacement. Updating or moving a key
preserves existing step bits. A new key starts with mask 0. Changing a
mask requires an existing key. After a bone rename use its new identity.

The planner validates only the affected fields when the edit is independent.
For instance, extending a clip preserves all its key times. Shortening one
requires checking every timeline, including attachment and event keys.
The full validator also runs on potential conflicts with sampled endpoints,
curve adjacency, stepped channels, IK and affine bounds. Move or remove
curved keys only after resolving incompatible curves. An invalid intermediate
edit keeps the original error and operation index and discards the candidate.

For each remaining operation the planner reserves 256 bytes and two lines,
enough for a bone and its GUID or a four-influence vertex. It also allows
two bytes per key if the first step or curve upgrades the SPX record layout.
Brush strokes may modify many existing rows. The planner allows up to four
46-byte influence fields on each of 1,024 vertices for the entire run.
These are upper bounds on encoded size, with no advance memory allocation.
When space is tight, the affected steps retain their full per-operation
SPX round trips. Other operations break the run and trigger a fresh budget
check before the next eligible edit.
Every accepted plan passes final encoding, decoding and review digest checks.

### Moving markers and selections

Use exact IDs from the current candidate. A bone marker contains the clip
index, bone identity and the 16 hexadecimal digits of its time. A project
with bone GUIDs uses `boneGuid` in that identity. Editing a key's time
changes its ID. Positive and negative zero have distinct marker strings.
An event uses its stable occurrence ID, such as `eventKey:First`.

For example, on the sample bird these two operations first move the
Wing key at 0 seconds to 0.125, then move that key and the 0.5-second
key forward together by 0.125 seconds.

```json
[
  {"op":"move-track-key","id":"boneTrack:0:bone:1:0000000000000000","to":0.125},
  {"op":"translate-track-keys","ids":["boneTrack:0:bone:1:3fc0000000000000","boneTrack:0:bone:1:3fe0000000000000"],"delta":0.125}
]
```

Use this array as the request's `operations`. A translation accepts 1–64
distinct markers belonging to one clip. The offset can be negative and
must be finite and nonzero. For `deltaHex` use the exact binary64 bit
string. Moving into a selected key's vacated time is allowed. Stationary
and final destination collisions reject the whole batch. Events may share
a time. Moved events follow stationary ones and retain their relative
source order at a tie. Sampled endpoints must be explicitly converted
before moving. See the [mixed timeline tests](../tests/BatchTrack.test.wang)
for rollback, stale IDs, GUIDs and curve endpoints.

### Timeline planning measurements

The [native probe](../tests/BatchTimingProbe.wang) starts from 259 bone
keys. `markers` moves 32 bone markers and retimes an event occurrence 32
times. `selection` translates 32 groups of eight keys across eight clips.
Each group belongs to one clip.

| Probe | Source bytes | Plan at `1e4089e` | New plan | Previous peak RSS | New peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: |
| `markers` | 20,316 | 272.85 ms | 5.22 ms | 385.58 MB | 11.57 MB |
| `selection` | 19,702 | 178.05 ms | 6.14 ms | 273.20 MB | 12.73 MB |

Medians use five alternating runs per version on macOS ARM64 with Wang
`2f022681`, `CWANG=0` and `PATH=/nonexistent` for native execution.
Every run matched the plan SHA-256 from the original implementation.
Timing covers `Batch.Plan` only. Peak RSS includes fixture generation and
process startup. These probes do not measure editor refresh or disk I/O.

### Mesh edit measurements

[BatchTimingProbe](../tests/BatchTimingProbe.wang) includes two synthetic
259-key rigs. Each plan contains 16 groups of four edits. In `mesh`, a
group moves one vertex, replaces its bindings, paints two vertices and
edits a wing key. In `topology`, a group appends a vertex and triangle,
removes the previous triangle and deletes the freed vertex.

| Probe | SPX bytes | Plan at `5d2757f` | Current plan | Previous peak RSS | Current peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: |
| `mesh` | 21,653 | 332.48 ms | 7.62 ms | 354.32 MB | 13.17 MB |
| `topology` | 20,136 | 342.33 ms | 7.92 ms | 368.28 MB | 11.63 MB |

Medians use five runs per version with alternating execution order on
macOS ARM64, Wang `cb2f14a7`, `CWANG=0` and `PATH=/nonexistent` for
the native probes. Other development tasks were active. Only `Batch.Plan`
is timed. Peak RSS includes startup and fixture creation. Each run matched
the original plan SHA-256 pinned in the probe. Publication, undo and
editor refresh are outside the timed interval.

On the final compiler [Wang `2f022681`](AgentGuide.md#工具链和锁), both probes
matched their pinned plan digests again. The CLI transaction check also
covered stale plans, concurrent publication and rollback.

### Mixed edit measurements

[BatchTimingProbe](../tests/BatchTimingProbe.wang) builds synthetic projects
with 259 keys. Each mixed case runs 16 groups of four operations.
`setup` edits a bone, clip duration, key and rotation curve. `author` creates
a bone, clip and key, then sets the new key's step mask. Both use a
19,702-byte SPX and retain their original plan hashes from `6e53c8d`.
`world` enables persistent GUIDs on the same rig (20,396 bytes). It moves
and rotates the root, edits a wing key and sets its step mask. Its digest
was captured with the planner at `bdc56b7`.

| Probe | Plan at `bdc56b7` | Current plan | Previous peak RSS | Current peak RSS |
| --- | ---: | ---: | ---: | ---: |
| `world` | 172.66 ms | 6.00 ms | 247.92 MB | 22.50 MB |
| `setup` | 10.33 ms | 6.23 ms | 13.70 MB | 12.37 MB |
| `author` | 7.63 ms | 5.86 ms | 12.22 MB | 12.09 MB |

These are medians of five alternating runs per version on macOS ARM64
with Wang `73eba6d0` and `CWANG=0`. Only `Batch.Plan` is timed. Peak RSS
includes startup and fixture creation. Disk publication and editor refresh
are outside the probe. All six cases matched their expected plan digests.

### Earlier measurements

| Probe | Plan at `6e53c8d` | Mixed edits | Previous peak RSS | Mixed peak RSS |
| --- | ---: | ---: | ---: | ---: |
| `setup` | 323.85 ms | 13.21 ms | 346.67 MB | 13.76 MB |
| `author` | 216.66 ms | 9.89 ms | 253.35 MB | 12.22 MB |

These medians cover five alternating native runs per version on macOS ARM64
with Wang `47700075` and `CWANG=0`, during other development work. Only
`Batch.Plan` is timed. Peak RSS includes startup and fixture creation.
Disk publication and editor refresh are outside the probe.
A separate native run with Wang `73eba6d0` reproduced both original
digests. It measured 12.75 ms for `setup` and 7.91 ms for `author`,
with peak RSS of 13.76 MB and 12.24 MB respectively.

The original key-only probes still check each plan hash against `432fbf6`.
`keys` uses eight extra clips with 32 keys each. `dense` puts all 256 extra
keys on one track. Both replace 16 keys, insert 16 and set 32 masks.
`retime` uses the eight-clip project for 16 moves and 16 deletions.

| Probe | SPX bytes | Operations | Plan at `432fbf6` | New plan | Previous peak RSS | New peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `keys` | 19,702 | 64 | 9.22 ms | 5.70 ms | 12.08 MB | 12.01 MB |
| `dense` | 19,499 | 64 | 27.69 ms | 6.86 ms | 12.01 MB | 11.93 MB |
| `retime` | 19,702 | 32 | 123.06 ms | 4.52 ms | 181.58 MB | 10.94 MB |

The key-only measurements above are historical medians of five alternating
native runs per version on macOS ARM64 with Wang 1.1.0 (`a6eaeb61`) and
`CWANG=0`. Rebuilding with Wang `47700075` gave
5.78 ms, 6.92 ms and 4.59 ms respectively across three native runs
per case (medians). All three plan hashes matched the previous planner.
The earlier `keys` sample at
`014179a` took 345.00 ms with 378.50 MB peak RSS over three runs.

```sh
set -eu
export CWANG=0
mkdir -p build
work=$(mktemp -d "$PWD/build/key-plan.XXXXXXXX")
trap 'rm -r -- "$work"' EXIT
wang build tests/BatchTimingProbe.wang -o "$work/probe"
for mode in mesh topology setup author world keys dense retime; do
    PATH=/nonexistent /usr/bin/time -l "$work/probe/openspine" "$mode"
done
```

## Live Dev review and one history entry (native macOS gate)

The stock desktop Agent button reads only an adjacent request after an
explicit click. See [manual review](AgentModeling.md). The Dev inspector
remains separate. In an authenticated, isolated Dev session, inspect the current
canonical `modelSha256`, create the request using that hash, and stage only
the fixed private `data/BatchRequest.json` under the exact supervisor
`status.run` directory. The network inspector never accepts a filesystem
path, file content, arbitrary command or model mutation outside the typed
op allowlist.

```sh
python3 tools/StageAgentBatch.py --session-root "$RUN" --request Request.json
# If intentionally staging a replacement, pass the previous file hash:
python3 tools/StageAgentBatch.py --session-root "$RUN" --request Revised.json --expected-existing-sha256 "$OLD_BATCH_SHA"
```

The helper requires the exact ready private POSIX session root and owner
directory mode, stages a bounded held regular file, no symlink and no-replace
by default. Explicit replacement checks expected bytes and target identity
in the single-owner private directory; it does **not** promise a concurrent
filesystem compare-and-swap. The live editor independently rechecks exact
source/batch/result plan digest before any commit. The current Python helper
is POSIX only; actual Windows offscreen batch workflow is not signed off.

Use pinned `gui_dev.py` inspect/query and exact generation/frame/fingerprint
action for registered `devBatchReview` (visible Agent batch button). In the
native modal, review operation count, affected identities and full plan
digest. The successful action response embeds `batchPlan` (complete
machine-readable plan report); inspector context exposes batchActive,
batchReady, batchPlanSha256, batchResultSha256, batchOperationCount and
batchError. Underlying edit controls are disabled while the review is open.
`devBatchCancel` closes without changes. `devBatchApply` rereads the exact
private staging file and reevaluates the live model; a changed file or model
refuses, requiring review again. If all checks pass, the whole candidate
becomes one ordinary editor history record. One Undo restores the exact
prior model; one Redo restores the complete result. No implicit Save, no
asset copy/move, no mutation in another Dev instance. The stage file remains
in that instance's owned root until explicit replacement or ordinary
supervisor cleanup. Playing, dragging or another active asset editor
prevents batch review/commit. Source-native UI overlay is intentionally a
Dev-only workflow, not a claim of original-editor visual parity.

The actual supervisor gate captures the visible review with a verified
native frame receipt, refuses a changed staged file after review, cancels,
re-reviews, commits, asserts exact one Undo/Redo and unchanged unsaved disk,
and validates independent offscreen GUID references/second Dev untouched.
Run `tools/VerifyEditorSupervisor.py` with the exact pinned GUI tool and
compiler; optional `--batch-capture NEW.bmp` preserves the synthetic verified
modal image. `tools/VerifyStageAgentBatch.py` checks staging guard negatives.

## World edits and indexed stores

Use `inspect-bone-guids` on the exact input. Supply the current parent GUID
or `-` for a root. `rotate-bone-world INPUT OUTPUT GUID PARENT ROTATION`
sets the absolute setup angle in degrees. Use decimal degrees or `hex:`
followed by 16 lowercase binary64 digits on the CLI. Batch hex fields omit
the prefix. For example, 90 degrees is `4056800000000000`. Use a fresh path
for direct edits. Existing direct edit outputs may be replaced.

```json
{"op":"rotate-bone-world","guid":"11111111111111111111111111111111","parentGuid":"-","rotationHex":"4056800000000000"}
```

Replace the example identity. The checked world edit converts to local
rotation using the current parent pose. Reject stale ancestry, non-rigid
or constrained setups, animated ancestry and unchanged angles. A setup
edit is distinct from editing a rotation timeline key. The ring uses
`boneRotate:<guid>`. Escape or lost capture cancels the preview.

The indexed CLI is an opt-in, single-writer pilot. Use a fresh directory
beside the project so relative resources keep their meaning on export.
It accepts canonical UTF-8 SPX up to 1 MiB with persistent bone GUIDs.
For an older input, run `enable-bone-guids` to a fresh file first.
The store does not copy assets or replace the original SPX.

```sh
openspine index-project Rig.spx Rig.spxstore
openspine inspect-index Rig.spxstore
openspine inspect-index Rig.spxstore "$GUID"
openspine inspect-index-page Rig.spxstore "$GENERATION" "$ROOT" 0 16
openspine plan-indexed-batch Rig.spxstore "$GUID" Edit.json
openspine apply-indexed-batch Rig.spxstore "$GUID" Edit.json "$PLAN"
openspine export-indexed-project Rig.spxstore Next.spx "$ROOT"
openspine validate Next.spx
```

1. Set GENERATION and ROOT from creation or head inspection. Discover GUIDs
   from the new read-only `inspect-index-page` command, which returns
   `schema=openspine-indexed-bone-page/v1`, exact `generation` and
   `rootSha256`, `offset`, `total`, `nextOffset` (null at end),
   `rows` and `pagesRead`. Each row contains the exact GUID, UTF-8 bone
   row and verified `tokenSha256`. All pages share the same exact
   generation/root and are ordered by manifest GUID, not by bone-tree
   order. OFFSET is a zero-based inventory ordinal, not a byte offset or
   a public key identity. The limit is 1–64. An offset equal to total
   returns an empty page without reading data pages. If HEAD changes
   before or during inspection, start again from a fresh HEAD. CLI
   decimal arguments must be canonical non-negative integers.
   Creation reports `sourceSha256` for the request's
   `expectedSourceSha256`. Reuse the v1 request schema. Inspection
   without a GUID reads the head and manifest; with a known GUID it reads
   only the row pages and verifies the token. Page size is 16 KiB and
   page cache 256 KiB.

   The equivalent MCP tool is `openspine_inspect_index_page`, with
   required `path`, integer `generation`, `rootSha256`, integer
   `offset` and integer `limit`. Neither page endpoint writes files
   nor validates unrequested SPX content. Full validation remains an
   explicit review/export gate.
2. Review verifies the full bounded canonical document and all row tokens.
   The original one-row command still admits only its selected setup bone
   row. Renaming that bone with `rename-bone-guid` is a minimal example.
   The explicit multi-row command below can change several selected bone
   rows in one publication; changes to keys, the catalog or other rows
   still require an ordinary batch against a fresh export.
3. Check `guid`, `generation`, the nested batch, and `resultRootSha256`.
   Set PLAN to the **outer** `planSha256`. It binds the ordinary plan to
   the exact indexed edit. A token, source digest or inner digest cannot
   authorize publication. Apply re-evaluates before writing.
4. Use `published.rootSha256` for ROOT after apply, or the current
   `rootSha256` from inspection for read-only export. Export verifies the
   document again and writes a new file only. Hash its bytes for the next
   request. A changed head requires a new review.
5. Serialize writers externally. A plan digest does not lock a directory.
   On damage, retain the original SPX and diagnostic evidence. Do not
   overwrite blobs, edit HEAD by hand or discard a live generation.


### Explicit multi-row indexed edits

Use two to sixteen distinct existing bone GUIDs from the same current
indexed manifest. These are ordinary v1 batch requests, not raw offsets
or a new SPX/storage format:

```sh
openspine plan-indexed-multi-batch Rig.spxstore "$GENERATION" "$ROOT" Edit.json "$GUID1" "$GUID2"
openspine apply-indexed-multi-batch Rig.spxstore "$GENERATION" "$ROOT" Edit.json "$PLAN" "$GUID1" "$GUID2"
```

Review returns `schema=openspine-indexed-multi-batch/1`, the base identity,
the nested ordinary batch result, each selected GUID with its old/new
token digests, proposed fragments, resulting root and an outer plan
SHA-256. Selected GUID order does not affect the outer digest. Every
selected setup bone row must actually change, every other byte must
remain identical, and every final row identity/extent must match the
canonical ≤1 MiB document. A duplicate, missing or unchanged selected
row, extra edit, stale HEAD, malformed identity or plan mismatch
refuses the whole reviewed selection. Review makes no filesystem changes.

Supply the exact outer digest for apply, and serialize **all writers
externally** just as for the original indexed command. Apply rechecks the
current generation/root and reviews the exact request again before one
immutable generation publication; it does not call single-row apply
repeatedly. On success read `published.generation/rootSha256` for the next
operation. A successful publish creates only the needed row fragments and
reuses unchanged piece-table segments. An unsuccessful publication may
leave unpublished immutable orphans under the existing store policy.
There is no multiwriter CAS, crash-durability or automatic rollback claim,
and the original SPX stays unchanged. This remains a bounded setup-bone
pilot, not a general large-document or cross-entity transaction.

## Saved asset readiness audit

Audit the persisted project catalog before an import, relocation, or
export. The command admits a canonical saved SPX up to 1 MiB and an exact
lowercase SHA-256 and asset revision. No implicit imports or files are
written; the unsaved editor draft is not substituted.

```sh
openspine audit-asset-page Rig.spx "$SOURCE_SHA" "$REVISION" 0 16 stat
openspine audit-asset-page Rig.spx "$SOURCE_SHA" "$REVISION" 0 16 digest
```

MCP `openspine_audit_asset_page` accepts the same required fields:
`path`, `sourceSha256`, integer `revision`, integer `offset`,
integer `limit` and `mode`. The result schema is
`openspine-asset-audit/v1`. Catalog order is the saved order; use its
`nextOffset` until null. Limit is 1–16 and offset is at most 4096.
Rows contain GUID, relative path, attachment bindings, orphan status,
size/modified observation, optional digest and optional header. A shared
asset is one catalog row with its bindings.

The `stat` mode opens no asset content. `digest` reads only canonical
project-relative PNG paths (maximum 256 bytes), refuses observed symlink
descendants and nonregular leaves, and streams each admitted file in
windows of at most 256 KiB. Each asset is limited to 8 MiB and each page
to 32 MiB of charged logical file bytes; a denied or skipped row is not
silently decoded or retried. Check the row status, including
`missing`, `stat_error`, `unsafe_path`, `unsupported_png_path`,
`empty`, `oversize`, `page_byte_budget`, `read_error`,
`changed_during_read`, `regular`, `observed` and
`invalid_png_header`. A digest covers the same byte stream as the
first 33-byte PNG header observation. Even `observed` does not
certify CRCs, compressed chunks, pixel content or preview compatibility.

The command compares the saved SPX bytes before and after the page and
rechecks asset metadata after each read. A chosen project directory is
the caller's boundary. These checks are observations, not a filesystem
snapshot, descriptor-relative security sandbox, or concurrent-write
guarantee. A changed saved SPX requires new exact inputs. Stock Wang
1.1.0 macOS ARM64 strict CLI ownership and the three new synthetic
AssetAudit tests passed in both VM and native modes. No image decode,
real asset migration, other target or installer is claimed.

## Reviewed missing asset relink

Use the asset audit to locate an observed **missing** catalog path, then
independently identify a replacement PNG and its exact SHA-256. This
separate command is stricter than the existing reference-only refactor:

```sh
openspine plan-missing-asset-relink Rig.spx "$SOURCE_SHA" "$REVISION" "$GUID" Missing.png Art/Found.png "$TARGET_SHA"
openspine apply-missing-asset-relink Rig.spx "$SOURCE_SHA" "$REVISION" "$GUID" Missing.png Art/Found.png "$TARGET_SHA" Repaired.spx "$PLAN_SHA"
```

MCP tools `openspine_plan_missing_asset_relink` and
`openspine_apply_missing_asset_relink` use exact arguments
`path`, `sourceSha256`, integer `revision`, `guid`, `oldPath`,
`targetPath`, `targetSha256`; apply also requires `output` and
`planSha256`. Review returns the exact old/new identities, affected
attachment IDs, target SHA, bytes, dimensions, result revision and SPX
digest, and the outer `planSha256` in schema
`openspine-missing-asset-relink/v1`. The plan is read-only.

The source and result SPX are canonical and at most 1 MiB. Both local
PNG paths must be canonical; the old path is observed missing, the target
is not already enrolled, and any atlas-backed selected binding refuses.
The target is an observed regular non-symlink descendant and the existing
strict RGBA8 PNG import profile verifies its bounded bytes (8 MiB input
cap) against the supplied digest. This does not prove the replacement
looks identical to the missing artwork. All selected bindings follow
the same preserved catalog GUID; geometry and unrelated records retain
their ordinary reference-refactor semantics.

Apply reviews again and requires the exact plan digest. It publishes
only a new sibling SPX with atomic new-only create; the original project
and all asset bytes remain unchanged. It does not move, discover, replace,
or automatically repair files. Serialize source/asset edits externally.
Metadata and saved-byte rechecks are observations, not a concurrent
filesystem snapshot or descriptor-relative security sandbox. Stock
macOS ARM64 Wang 1.1.0 strict CLI ownership and the three new selected
MissingAssetRelink tests passed VM and native (6/6). No actual user
art migration, visible editor or other target acceptance is claimed.

## Mixed bone and clip row transaction

This explicit indexed-store pilot edits exactly two existing rows in
one immutable publication: a setup bone identified by its persistent
GUID and exact token SHA, and a clip identified by the selected
generation's ordinal and exact token SHA. Clips do not acquire a
persistent GUID or a new storage/manifest format. Their ordinal has
meaning only under the reviewed generation and root. The separate clip
inventory reads and revalidates the whole bounded canonical indexed
document (not partial clip pages from an index); it returns clip
name/ordinal/token SHA, total and nextOffset (null at end).

```sh
openspine inspect-index-page Rig.spxstore "$GENERATION" "$ROOT" 0 16
openspine inspect-index-clip-page Rig.spxstore "$GENERATION" "$ROOT" 0 16
openspine plan-indexed-bone-clip-batch Rig.spxstore "$GENERATION" "$ROOT" "$BONE_GUID" "$BONE_TOKEN" "$CLIP_ORDINAL" "$CLIP_TOKEN" Edit.json
openspine apply-indexed-bone-clip-batch Rig.spxstore "$GENERATION" "$ROOT" "$BONE_GUID" "$BONE_TOKEN" "$CLIP_ORDINAL" "$CLIP_TOKEN" Edit.json "$PLAN_SHA"
```

Use an ordinary reviewed `openspine-agent-batch/v1` request with its
exact expected source SHA (returned by clip inventory). For example,
a `rename-bone-guid` operation combined with `set-clip` renaming an
existing clip while retaining its keys and duration. Review must
actually change both selected rows, preserve all other bytes including
any key/mesh/slot/other clip records, and retain all persistent bone
identities. A stale root/token, invalid ordinal, third-row edit,
unchanged selection or plan digest mismatch refuses before publication.
Both old and candidate document must remain canonical and at most
1 MiB; existing manifest/row/page bounds apply. The mixed plan schema
is `openspine-indexed-bone-clip-batch/1` with both old/new token digests,
nested batch, result root and outer plan digest.

The same piece-table builder verifies the complete candidate bytes,
reuses unchanged segments and publishes exactly one generation.
Review writes nothing. Apply requires the exact outer plan digest,
and writers must remain **externally serialized** (not concurrent CAS,
crash durability or automatic rollback). The original SPX, old
generation and old immutable manifest are retained; a refused
prepublication request leaves HEAD and journal unchanged. Existing
store staged orphan policy is unchanged. This is an explicit CLI
pilot, not an arbitrary mixed-entity or general large-document API.

Actual stock Wang 1.1.0 macOS ARM64 strict CLI ownership passed, three
new mixed-generation tests passed in both Source/VM and native
modes, and the one affected previous same-page multi-row control passed
in both modes (8/8). Tiny same/cross-page documents, exact old generation
and export, stable other bone IDs/pages, selected change and stale or
third-row refusal were observed. No full old suite, other-target,
physical GUI or installer qualification is claimed.

## Reviewed atlas attachment batch

The ordinary single `bind-atlas-region` command is unchanged. To bind
multiple imported attachments together, explicitly select 2–16 distinct
existing region/mesh IDs, exact atlas region names and independently
reviewed SHA-256 digests of their PNG pages. The SPX must have an enrolled
asset catalog, exact source SHA and revision. Example:

```sh
openspine plan-atlas-batch Rig.spx "$SOURCE_SHA" "$REV" Art/Rig.atlas "$ATLAS_SHA" Arm UpperArm "$PAGE_A_SHA" Hand HandTrimmed "$PAGE_B_SHA"
openspine apply-atlas-batch Rig.spx "$SOURCE_SHA" "$REV" Art/Rig.atlas "$ATLAS_SHA" Bound.spx "$PLAN_SHA" Arm UpperArm "$PAGE_A_SHA" Hand HandTrimmed "$PAGE_B_SHA"
```

The review returns `openspine-atlas-batch/v1` with ordered selections,
source and atlas identities, page digests, page/encoded-byte/pixel counts,
result asset revision and canonical SPX SHA, and the outer plan digest.
It uses the existing atlas parser and frame binding geometry (including
trim/rotation) and strict RGBA8 PNG inspection. Ambiguous names, duplicate
attachment IDs, conflicting shared-page identities, unsupported metadata
(including PMA), unsafe descendant paths, stale observations and invalid
geometry refuse. At most four unique selected pages, 8 MiB encoded per
page, 32 MiB aggregate encoded, 16,777,216 aggregate decoded pixels and
1 MiB source/result SPX are admitted. The atlas text is at most 256 KiB.
A selected page is decoded once per review; exact bounded source, atlas
and page contents are rechecked before return/publication.

New selected page catalog records are explicitly enrolled using the
existing deterministic verified-image GUID derivation before binding.
Existing page GUIDs are preserved; collisions refuse. Ordinary binding
revision semantics apply, not a fabricated single catalog revision.
Review writes nothing; apply reviews again and checks the same plan
digest before atomic new-only publication of a sibling SPX. It never
writes atlas or PNG files, overwrites the input or an existing sibling,
or claims all imported attachments are automatically matched. Externally
serialize edits in the caller-selected project directory: non-symlink
descendant and byte rechecks are observations, not a concurrent snapshot
or descriptor-relative security sandbox.

Actual stock Apple ARM64 Wang 1.1.0 with `CWANG=0` checked the CLI
(199 modules, 6042 functions, 807 structs; single-owner ownership).
Two selected tests passed Source VM and native (4/4): three regions on
two 4×4 PNG pages, deterministic repeated plan and rotated/trimmed frame,
new-only publication, late invalid/duplicate selection, conflicting page
identity, stale atlas/page/revision and symlink refusal. No broad suite,
physical editor, other-target, or installer qualification.

## One-shot portable Spine bundle

The existing standalone JSON/binary commands, configured export-now and
hot reload remain unchanged. When sending a rig with atlas-backed regions
to another project, use the one-shot export of a reviewed canonical SPX:

```sh
openspine export-spine-bundle Rig.spx "$SOURCE_SHA" ExportedRig both
```

Choose `json`, `binary` or `both`. The source and destination must use
canonical paths within the same existing Wang filesystem root; the
destination is a new directory whose ancestors already exist and are
not observed symlinks. No export sidecar/settings, input project or
artwork are modified. No network or external codec is required.

The existing unpacked HotAtlas builder validates the referenced PNGs,
with limits of 32 pages, 8 MiB encoded per page, 32 MiB total encoded,
16,777,216 total decoded pixels, and the existing per-page dimension
and pixel limits. Source SPX is at most 1 MiB. The generated atlas is at
most 256 KiB; each portable skeleton at most 4 MiB. Distinct atlas
rectangles on a shared PNG receive the same deterministic aliases as
the configured publisher, only in the temporary export model. The
output includes `Skeleton.atlas`, `Skeleton.page-N.png`, and the selected
`Skeleton.json` and/or portable `Skeleton.bytes` (Spine 4.3.26 supported
profile). The existing codec refusals and modeling limitations remain.

The destination is reserved exclusively; every payload is published
new-only and read back. Source and referenced PNG bytes are checked before
publication and again before `Manifest.json` is written last. Its schema
`openspine-portable-spine-bundle/v1` includes source SHA, selected mode,
Spine version, page counts/budgets and every payload's filename, byte
length and SHA-256. Consumers should wait for and verify the manifest.
Failure cleanup removes only exact, successfully created matching
payloads, never recursively removes existing directories or unrelated
files. If removal is unsafe or fails, an incomplete destination may
remain without the manifest. Externally serialize edits during export:
this is not atomic directory replacement or crash recovery.

Actual Wang 1.1.0 stock macOS ARM64 CWANG=0 CLI ownership passed (200
modules, 6052 functions, 809 structs), and both selected cases passed
VM/native (4/4). The two 4×3 PNGs, JSON and portable binary readers agreed
on shared-page aliases including a rotated/trimmed mesh; manifest file
hashes and deterministic repeat matched, source and artwork retained exact
bytes. JSON-only/binary-only and late corrupt page, stale SHA, redirected
source/destination and existing destination refusal passed. No broad
historical suite, other target, physical editor or installer qualification.

## Reopen a verified portable bundle

Use the paired import to reopen an exported `openspine-portable-spine-bundle/v1`
bundle as an editable SPX with its actual PNG atlas bindings:

```sh
openspine import-spine-bundle ExportedRig "$MANIFEST_SHA" json ExportedRig/FromJson.spx
openspine import-spine-bundle ExportedRig "$MANIFEST_SHA" binary ExportedRig/FromBytes.spx
```

The supplied manifest SHA-256 is an exact identity, not a signature or
proof of authorship. The destination is a new direct sibling of the
manifest, inside the selected canonical bundle directory. The manifest
must have the exact v1 field sets (no duplicate/unknown fields), ordered
known file names and complete mode-specific payload closure. Every file
listed is bounded and hash-verified, including the alternate skeleton if
the manifest declares both. Unlisted unrelated files are not read.
The same page/array/encoded/pixel limits as the exporter apply, with a
64 KiB manifest bound. Atlas text must match the canonical grammar the
v1 exporter actually emits, including Linear/Linear sampling, straight
alpha and exact bounds/offset/rotation rows. Foreign metadata, such as a
different sampler, refuses even if the altered hash is correct. The
ordinary standalone imported-atlas parser is unchanged.

The selected skeleton uses the existing supported JSON or portable
binary parser. Every attachment path must resolve to an unambiguous
atlas region, every region/page must be used, and each referenced PNG
is validated against the declared dimensions. Restore physical page
paths and original trim/rotation metadata on one locally owned rig,
check the native model and enroll a new asset catalog. Imported models
receive new catalog identities; this is not lossless SPX serialization,
preservation of original authoring GUIDs, or universal Spine format
support. Exact manifest and payload bytes are rechecked before publishing
the new SPX with atomic new-only file creation. Existing files, including
the manifest and artwork, are not changed. As for the exporter,
externally serialize edits; no concurrent snapshot is claimed.

Actual stock Wang 1.1.0 macOS ARM64 CWANG=0 CLI check passed (200 modules,
6058 functions, 809 structs; single-owner ownership), and both newly
selected import tests passed Source VM and native (4/4). The own exported
both-profile rig reopened through either JSON or bytes with four
attachments and two exact page images, maintained rotated/trimmed mesh
geometry, and verified the resulting canonical SPX digest. Stale
alternate skeleton/page, duplicate manifest field, traversal, hash-valid
Nearest sampler, redirected source and new-only output refusals passed.
No old full suite, other target, physical editor or installer claim.

## Deterministic selected mesh weight smoothing

Use this separate opt-in operation to soften sharp bone-weight
transitions across a mesh's actual triangle neighborhood. It does not
change the existing AutoWeight segment binder or weight-paint brush.

```sh
openspine smooth-mesh-weights Rig.spx Smooth.json Smoothed.spx
```

The request is a bounded strict JSON document, for example:

```json
{
  "schema": "openspine-smooth-mesh-weights/v1",
  "expectedSourceSha256": "<exact canonical SPX SHA-256>",
  "mesh": "Wing",
  "vertices": [1, 2, 3],
  "iterations": 2,
  "strengthPermille": 500,
  "maxInfluences": 4
}
```

Explicit, distinct zero-based vertex indices are required. Iterations
are 1–8, strength 1–1000 permille, and influence limit 1–4. Existing
project bounds apply: at most 1024 mesh vertices, 6144 triangle indices
and 256 bones; canonical source/result SPX at most 1 MiB and request
at most 64 KiB. A selected isolated vertex, existing mesh deformation
keys, singular participating bones, stale source, duplicate/invalid
fields or unchanged final weights refuse. Deformation tracks address
the old influence layout; this API does not migrate those tracks.

Deduplicate undirected triangle edges. Each iteration uses a complete
previous snapshot: selected weights blend their own distribution and
the arithmetic mean of their unique neighbors, while unselected
weights remain fixed. Integer scores retain the strongest allowed
influences with lower bone-index tie breaking, normalized by exact
largest remainders to a million units, and stored in bone-index order.
No new influence outside the neighborhood is synthesized. Each changed
selected vertex is inverse-bound at its original setup-world point;
the final canonical decode is checked for at most 0.000001 scene-unit
coordinate drift. Unselected vertices, UVs, triangle order, other
geometry and clip data remain unchanged. This preserves the setup
pose, not every arbitrary animated pose (changed weights are deliberate).

Read only regular non-symlink source/request paths below the existing
Wang filesystem root and recheck their exact bytes before atomically
creating a new same-directory SPX; do not overwrite or modify inputs.
Serialize edits externally; no concurrent filesystem snapshot is
claimed.

Actual official Wang 1.1.0 macOS ARM64 `CWANG=0`: CLI ownership check
201 modules, 6070 functions and 812 structs; two new selected tests
passed both Source VM and native (4/4). Shared-edge Jacobi passes gave
666667/333333 then 888889/111111, half-strength top-two 400000/600000,
and five equal neighboring bones selected the lowest four with
250000 each. Reversed selection order produced equal bytes, affine
reflected setup positions remained invariant, and restoring the two
changed weight rows restored the complete original canonical project.
Isolated, stale, singular, deform, malformed and new-only file refusal
controls passed. No full suite, physical editor brush, other target or
installer claim.

## Transfer an existing mesh deform track

This separate operation transfers one existing clip's deform track
between two already authored compatible mesh attachments, for example
two skin variants with different neutral geometry or artwork. It
does not change ordinary skin cloning, weight editing or deformation
retargeting.

```sh
openspine transfer-mesh-deform Rig.spx Transfer.json Variant.spx
```

```json
{
  "schema": "openspine-transfer-mesh-deform/v1",
  "expectedSourceSha256": "<exact canonical SPX SHA-256>",
  "sourceMesh": "BaseWing",
  "targetMesh": "AlternateWing",
  "clip": "Flap"
}
```

Both distinct mesh IDs and the exact existing clip name are required.
Vertex order, triangle indices, per-vertex influence counts, ordered
bone indices and integer weight units must match exactly. UVs and
neutral local coordinates may differ intentionally. The selected target
clip must not already have a deform track. Copy up to 64 source keys and
16,384 scalars within the existing 32,768 project scalar and 1024
key/curve budgets; source/result SPX at most 1 MiB, strict request at
most 64 KiB.

Relative mode 0 copies exact local deltas and preserves key time, step
and curve records. Absolute mode 1 copies the displacement from the
source neutral onto the target neutral; every resulting absolute value
must be exactly representable as float32 and recover the same numeric
displacement without rounding. Mode 2 and mismatched influence layouts
are not admitted. After canonical encoding and decoding, check the
existing evaluator's world displacement relative to each mesh's own
neutral at every copied key and every adjacent midpoint, within
0.000001 scene units. The source absolute-mode float32 interpolator can
round differently with a different neutral; sampled drift refuses.
This is bounded sampled displacement parity, not a proof of identical
absolute silhouettes, exact interpolation at every possible time, or
arbitrary topology/weight retargeting.

The operation adds only the selected target track, preserving existing
keys, curves, geometry, UVs, assets and other clip data. It reads only
regular non-symlink source/request paths under the existing Wang
filesystem root and rechecks their exact bytes, then atomically creates
a new same-directory SPX. No input overwrite; externally serialize edits
during review and publication (not a concurrent filesystem snapshot).

Actual official Wang 1.1.0 macOS ARM64 `CWANG=0` CLI ownership passed
(202 modules, 6077 functions, 813 structs); two new selected Source VM
and native cases passed (4/4). The weighted relative and unweighted
absolute rigs transferred three keys, a sampled curve and a stepped
segment. Actual world displacements agreed at key/midpoint and clip-end
samples, and removing the appended relative track restored exact
original canonical bytes. Unrepresentable Float32 shift, incompatible
topology/weights, existing target track, stale source, redirected
request and existing output refused. No broad suite, physical editor,
other platform or installer claim.

## Explicit Spine 4.3 materialized mesh links

`openspine import-spine-materialized-links INPUT.json SOURCE_SHA256 NEW.spx`
opts into a narrow Spine 4.3.26 JSON profile. A linked mesh must declare
its own safe relative image path, the concrete parent skin and `source`
attachment name in the same slot, and `timelines:false`. Up to 16 links
are accepted within 32 skins, 256 slots, 288 attachments and a 256 KiB
source and expanded-document budget. Geometry is independently materialized
from the concrete source mesh; separate child deform timelines authored in
the input may be converted by the existing strict rich importer. Parent
color is not inherited. Cross-slot links, legacy parent fields, missing or
chained sources, cycles, unsupported linked fields, and inherited/implicit
timelines refuse. This is not a live link or a general Spine importer change.

The operation verifies the exact input SHA-256, bounded regular non-symlink
source under the existing Wang filesystem root, and canonical SPX output
(up to 1 MiB). It rechecks source bytes and only publishes a new sibling
SPX. It does not read or copy image files and leaves the source unchanged;
externally serialize concurrent filesystem edits.

Actual official Wang 1.1.0 macOS ARM64 `CWANG=0` CLI ownership passed
(203 modules, 6086 functions, 816 structs); two selected Source VM/native
cases passed (4/4). The independent concrete weighted mesh oracle matched
canonical output exactly; alternate skin imagery, identical ordered
influences/UV/topology, and child-only deformation displacement were verified.
Both supported mesh type spellings produced identical output. Stale source,
legacy/unsupported/inherited/cyclic links, redirected input and existing
output refused with original bytes unchanged. No broad suite, physical
editor, other platform or installer claim.

## MCP verified Spine interchange

Three additive MCP tools reuse the corresponding checked CLI delegates:

| Tool | Exact arguments (all strings) |
| --- | --- |
| `openspine_export_spine_bundle` | `path`, `sourceSha256`, `output`, `mode` (`json`, `binary` or `both`) |
| `openspine_import_spine_bundle` | `path` (bundle directory), `manifestSha256`, `output`, `mode` (`json` or `binary`) |
| `openspine_import_spine_materialized_links` | `path` (Spine JSON), `sourceSha256`, `output` |

The three routes list closed schemas. Exact raw request envelopes, params
and argument objects reject duplicate or unknown fields, non-string
arguments and requests exceeding 32 KiB; notifications do not perform
edits. All existing digest, path, bounded asset, new-only output and
publication rules of each delegate apply. No additional filesystem
permission, runtime interchange profile or external process is introduced.
The older MCP routes are unchanged.

Actual official Wang 1.1.0 macOS ARM64 `CWANG=0` CLI ownership passed
(203 modules, 6089 functions, 816 structs). Two selected Source VM/native
cases passed (4/4) on direct JSON-RPC dispatch: listing exact schemas,
portable manifest/payload byte parity with direct export, canonical import
parity after accounting for the one independently generated asset GUID and
its corresponding binding (each receipt SHA checked against its own raw
result), and exact materialized-link SPX parity. The initial test assumed
independent fresh asset GUIDs were identical; the fixture was corrected
without changing the product. Stale digest, invalid mode, out-of-directory
output, notification, duplicate/extra/wrong-type args and existing output
refused without additional publication. Owned fixtures were cleaned.
No external stdio client session, physical editor, full suite, installer or
other-platform claim.

## MCP reviewed mesh file operations

The two existing deterministic mesh-edit file workflows are also available
through MCP:

- `openspine_smooth_mesh_weights`
- `openspine_transfer_mesh_deform`

Each takes exactly the three string fields `path` (saved SPX), `request`
(the corresponding reviewed JSON file described above), and `output`
(new sibling SPX). The same closed raw JSON-RPC envelope and 32 KiB request
limit used by the verified interchange tools apply, plus the 4096-byte
individual path bound. The existing delegates validate the explicit
expected source SHA-256 inside the request, bounded source/request bytes,
selection, geometry and timeline constraints and canonical output; they
recheck source and request bytes before an atomic new-only publication.
No extra filesystem permission, external command, new geometry algorithm
or new file format is introduced. The previous MCP interchange routes retain
their original schemas and behavior.

Actual official Wang 1.1.0 macOS ARM64 `CWANG=0` CLI ownership passed
(203 modules, 6090 functions, 816 structs). Two new direct JSON-RPC Source
VM cases and one affected prior linked-mesh envelope case passed (3/3).
The weight test matched direct and planned canonical SPX bytes with integer
weights 888889/111111; transfer matched both direct and planned bytes with
three appended relative keys and the copied curve. Stale, duplicate/extra,
notification, redirected paths, another output directory and existing output
refused as applicable. The first selected native test harness exceeded the
stock Apple Mach-O 4 MiB per-slot capacity before execution; subsequent
native test harness cases were not run.

A separate actual production `src/Main.wang` native CLI build with
`--mode server --no-plugins` succeeded using the same verified compiler
(5,369,072 bytes; SHA-256
`d329f37274fea3d627a6e62e6767a13a7e426796f829d43912fcb263aec1f07e`).
On one small synthetic three-mesh rig, the real native CLI's local stdio MCP
responses for both mesh edits produced bytes identical to the respective
native direct CLI output. Two extra-argument refusal calls produced no
output files; source and request bytes remained unchanged. The isolated
native binary and fixture directory were removed. This is native product
CLI/stdio evidence, not a passed native test harness, native editor window,
installer, multi-platform qualification or changed compiler capacity.

## MCP reviewed atlas batch binding

`openspine_plan_atlas_batch` takes the exact fields `path`,
`sourceSha256`, `revision` (integer 1–2147483614), `atlasPath` (relative
atlas), `atlasSha256`, and `selections`. The last is an ordered array of
2–16 objects with exactly `id`, `region`, and `pageSha256` string fields.
`openspine_apply_atlas_batch` requires the same arguments plus `output`
(new sibling SPX) and the reviewed `planSha256`. The raw JSON-RPC request
is bounded to 32 KiB; nested row and envelope key duplicates, unknown
fields, noncanonical or out-of-range revision lexemes, invalid field types,
lengths, digests and row counts refuse before the existing delegate.

Plan and apply call the same verified deterministic atlas binding routines
as the CLI, retaining exact source/revision/atlas/PNG page pins and
rechecks, existing rotation and trim handling, page and pixel budgets,
read-only plan, and new-only apply. The caller-selected project directory
remains the trust boundary; no permission, profile, file format, external
command or concurrent filesystem guarantee is added. Older MCP routes
retain their closed schemas and behavior.

Actual official Wang 1.1.0 macOS ARM64 `CWANG=0` CLI ownership passed
(203 modules, 6093 functions, 816 structs) after a raw string literal-only
correction to the two schema concatenations. Two selected direct JSON-RPC
Source VM cases passed (2/2): exact deterministic plan/apply and result
bytes matched the existing delegate on two pages/three regions, including
rotated/trimmed frame and untouched attachment. Malformed nested objects,
noncanonical revisions, selection count, stale plan/page and notification
refused without a new SPX. Original source and atlas/PNG bytes were intact.

A separate actual native stock CLI `src/Main.wang --mode server --no-plugins`
build succeeded (5,369,072 bytes; SHA-256
`6888cfc28e72c2152cb2e9011bd355f89f32868ef52da68e2a11facda34419ad`).
On a tiny synthetic rig with two 4×3 PNG page paths and three selected
regions, actual local stdio MCP plan and apply receipts matched the real
native direct CLI results, including identical canonical output bytes and
result SHA. Extra nested fields and fractional revision lexemes refused
without output; input source/catalog, atlas and both pages were unchanged.
The owned binary and fixture were removed. The known native test harness
slot-capacity issue was not rerun. No visible editor, listener/network,
installer, broader native test harness or other-platform claim.

## MCP read-only indexed clip and mixed row review

Two explicit MCP routes extend the existing indexed bone inventory without
adding any MCP generation writer:

- `openspine_inspect_index_clip_page`: `path` (existing .spxstore),
  `generation`, `rootSha256`, `offset` (0–128), `limit` (1–64).
- `openspine_plan_indexed_bone_clip_batch`: `path`, `generation`,
  `rootSha256`, `boneGuid`, `boneTokenSha256`, `clipOrdinal` (0–127),
  `clipTokenSha256`, `request` (JSON file), and `requestSha256`.

Each uses the closed raw JSON-RPC envelope and 32 KiB request cap, exact
canonical integer lexemes and field types, bounded paths, and existing
canonical GUID/digest checks. Clip pages retain the existing bounded
canonical document read (not independently indexed persistent clip IDs).
The mixed review calls the existing two-row planner with application
explicitly disabled; it verifies the returned receipt's `applied:false`
and actual batch request digest before returning the plan. It does not
publish a new generation, edit HEAD, write a page, or provide an apply
MCP route. The existing explicit CLI apply workflow and externally
serialized writer contract are unchanged.

Actual official Wang 1.1.0 macOS ARM64 `CWANG=0` CLI ownership passed
(203 modules, 6095 functions, 816 structs); two selected direct JSON-RPC
Source VM cases passed (2/2). Clip page/end and mixed review receipts
matched the direct reader/planner exactly. Stale generation, root, row
token and request digest, malformed numeric/duplicate/extra arguments and
an absent apply tool refused. HEAD, journal, original manifest/page and
source/request bytes stayed unchanged; the proposed next manifest was
absent.

A separate actual native stock CLI `src/Main.wang --mode server --no-plugins`
build succeeded (5,402,096 bytes; SHA-256
`a44de5a326a23631909944307811f551b00d579ac284253ace746b7178a1053e`).
In one owned synthetic local stdio session, the page and plan returned
exactly the direct native CLI receipts; stale request digest, injected
apply flag and the absent apply tool refused. All nine owned fixture file
and directory entries, including source/request and store HEAD, journal,
manifest and pages, were unchanged after initial index creation. The
owned binary and fixture were removed. No native test harness rerun,
network listener, visible editor, installer or other-platform claim.

## MCP read-only indexed multi-row review

`openspine_plan_indexed_multi_batch` reviews 2–16 distinct existing bone
GUID rows at an exact generation and root. It takes exactly `path`,
`generation` (canonical positive integer), `rootSha256`, `boneGuids`
(array of canonical distinct GUID strings), `request` (JSON file), and
`requestSha256`. It uses the same bounded raw JSON-RPC envelope, duplicate
key, field type, array and path checks as the previous indexed review.
The existing multi-row planner determines the canonical manifest-order
selection and rejects nonselected edits. The actual batch receipt request
SHA is checked and `applied:false` is required before returning a plan.
No MCP apply route, generation publication, HEAD update or broader file
permission is added. The existing explicit CLI apply and external
single-writer contract are unchanged.

Actual official Wang 1.1.0 macOS ARM64 `CWANG=0` CLI ownership passed
(203 modules, 6096 functions, 816 structs); two selected direct JSON-RPC
Source VM cases passed (2/2). A genuine synthetic document across multiple
16 KiB pages reviewed two nonadjacent bone rows, including reversed
selection order, returning the exact direct planner receipt. The source,
request, HEAD, journal, original manifest and pages stayed byte-identical;
the proposed next manifest was absent. Invalid/duplicate/count selections,
stale generation/request, malformed/extra arguments, nonselected edit and
an absent apply tool refused.

Separate actual native stock CLI `src/Main.wang --mode server --no-plugins`
build passed (5,402,096 bytes; SHA-256
`a2eb660fc42f9a295912081ac6c15e38920e999fc05ecd5fe391cbf0633eaafa`). A
small three-bone fixture checked actual native local stdio MCP original and
reversed selection receipts against the direct native CLI plan. Duplicate
GUID, stale request digest and the absent apply tool refused; all nine
owned fixture file/directory entries remained unchanged after initial index
creation. Owned binary/fixture cleanup completed. No native test harness
rerun, listener/network, visible editor, installer or other-platform claim.


## Bounded saved timeline marker inventory

`inspect-track-page INPUT.spx SOURCE_SHA256 CLIP all|0..9 OFFSET LIMIT`
and `openspine_inspect_track_page` expose the same read-only page. The MCP
tool takes exactly `path`, `sourceSha256`, `clip`, `kind` (the string
`all` or canonical `0`–`9`), `offset` and `limit`. The reader requires
a canonical regular nonredirected saved SPX within the working root,
at most 1 MiB, exact source SHA and an existing clip. It bounds the
selected kind scan to 16,384 rows and each page to 1–64 rows. It orders
rows by marker kind and existing model array order, returns total and
next offset (null at end), and verifies each returned marker against
the existing editor identity resolver. Rows include the existing ID,
kind/label, model index, numeric time and exact float64 time bits, scope,
source and sampled-endpoint flags. The original bytes are reread before
return. This is a bounded whole-canonical-document read, not persistent
index paging, a concurrent snapshot guarantee, or a promise that each
marker is independently editable; it adds no write route or permissions.

Actual official Wang 1.1.0 macOS ARM64 `CWANG=0` CLI ownership passed
(204 modules, 6103 functions, 817 structs); selected direct Source VM
tests passed 2/2. The three canonical fixtures cover all ten kinds:
the existing affine/legacy markers, converted native skin markers, and
a separate contiguous rigid IK chain. The first fixture-only attempt
was refused by existing IK constraints; the corrected fixture separates
incompatible affine and rigid IK state without changing product code.
Pagination, same-time event identity, sampled endpoints, exact marker
identity/time and MCP/direct receipt parity passed. Stale digest,
invalid bounds/kind/clip, malformed/extra/duplicate fields and redirect
refused; source bytes remained unchanged.

A separate real native stock CLI `src/Main.wang --mode server --no-plugins`
build succeeded (5,435,120 bytes; SHA-256
`250b55ff67a25a99ef91e0aa4bb2e8add5348de3c2d8605016df33fde6391bfc`).
The tiny three-bone fixture returned two exact direct/native local stdio
MCP page rows with total 3 and next offset 2; stale source SHA and an
extra apply field refused, and the original fixture stayed unchanged.
Owned binary/fixture cleanup completed. No native unit harness rerun,
visible editor, listener/network, installer or other-platform claim.


## Bounded saved authored attachment inventory

`inspect-attachment-page INPUT.spx SOURCE_SHA256 OFFSET LIMIT` and
`openspine_inspect_attachment_page` return the same read-only page,
with exactly four MCP arguments: `path`, `sourceSha256`, `offset`,
`limit`. The reader requires a canonical regular nonredirected saved
SPX within the working root (≤1 MiB), exact SHA, a maximum 4,096 authored
draw-order entries and 1–64 rows per page. Existing region, mesh and
clipping identities are presented in authored setup draw order, not the
sampled visible order. The receipt gives total, next offset or null, and
asset revision. Rows include attachment ID/name/kind, exact draw ordinal
and model index, region/clipping bone semantic ID (null for a mesh,
which has no single owner bone), declared asset GUID/path metadata,
vertex/triangle count (zero where not applicable), clipping end kind/ID,
group ID and exact native skin/placeholder identity where present.
Separate non-draw path attachments are not included. Missing catalog
or binding fields are empty; clipping end kind -1 means not a clipping
row. No texture file is read or decoded, no geometry is evaluated, and
original SPX bytes are reread before return. This is a bounded canonical
document read with no write route or new permission, not a concurrent
snapshot or complete persistent project index.

Actual official Wang 1.1.0 macOS ARM64 `CWANG=0` CLI ownership passed
(205 modules, 6109 functions, 818 structs); two selected Source VM
cases passed (2/2). A canonical mask, region and triangle mesh with
native skin and asset catalog checked exact authored order, semantic
bone ID, texture declarations, distinct placeholders, geometry counts,
direct/MCP page parity and end page. Empty inventory, stale digest,
out-of-range or malformed/duplicate/extra arguments and redirected
source were verified; original bytes stayed unchanged.

A separate real stock native CLI `src/Main.wang --mode server --no-plugins`
build passed (5,435,120 bytes; SHA-256
`bd5d7a0d9878983e75b3cf7ec306845c85ef5575d5995ca8a49e8afd0df9aee8`).
One owned two-attachment native fixture checked exact direct and local
stdio MCP first-page receipt (total 2, next offset 1), stale SHA and an
injected apply field refused, original fixture bytes and directory entries
unchanged. The owned binary and fixture were removed. No native unit
harness rerun, listener/network, visible editor, installer or
other-platform claim.


## Read-only exact animation clipboard review

`review-copy-track-keys INPUT.spx SOURCE_SHA256 KEY_ID...` and
`openspine_review_copy_track_keys` accept an exact canonical saved
project and 1–64 distinct existing marker IDs. They return the existing
portable clipboard packet as exact JSON text, key count and packet SHA.
The MCP shape is exactly `path`, `sourceSha256`, `ids`. For explicit
target placement, `review-paste-track-keys INPUT.spx SOURCE_SHA256 CLIP
ANCHOR_HEX PACKET.json PACKET_SHA256` and the corresponding
`openspine_review_paste_track_keys` require exact target source digest,
canonical float64 anchor bits, clip and packet file/digest. The MCP
shape is exactly `path`, `sourceSha256`, `clip`, `anchorHex`, `packet`,
`packetSha256`. Both use the existing compatible-setup, track identity,
sampled endpoint, native curve-pair and destination collision rules.
Paste uses the existing in-memory clipboard delegate and returns only
the proposed canonical result SHA and exact new marker IDs/count. Both
receipts state `applied:false`; neither saves a packet, model, or index
generation. Existing clipboard/Batch writing behavior is unchanged.

The new review profile requires regular nonredirected canonical working
root paths, source ≤1 MiB and canonical clipboard JSON ≤32 KiB, at most
4,096 existing markers, 256 native curves and 1,048,576 native curve ×
bone-key endpoint pairs, plus a ≤1 MiB proposed result. Input source and
packet bytes are reread before returning. This tighter read-only profile
does not change the old clipboard API or claim concurrent snapshot
semantics.

Actual official Wang 1.1.0 macOS ARM64 `CWANG=0` strict ownership passed
(206 modules, 6121 functions, 819 structs); selected direct Source VM
tests passed 2/2. Native curve-pair/event packet and proposal receipts
matched the direct existing clipboard delegate including reversed copy
selection, exact proposed IDs and canonical result digest. Duplicate
selection, incomplete native curve pair, stale hashes, exact-anchor
validation, occupied destination, redirected packet and extra arguments
refused; original source and packet bytes stayed unchanged.

A separate real stock native CLI `src/Main.wang --mode server --no-plugins`
build passed (5,451,632 bytes; SHA-256
`06f959c1cbb09e6089d2e40bc9bf64e8db736da2a1934df295ead5a9bd31ea5b`).
One owned tiny fixture selected two existing bone keys, reviewed their
packet and proposed placement in a separate clip. Native local stdio MCP
copy/paste receipts matched the direct CLI; duplicate selection, stale
packet digest, extra apply field and occupied destination refused. The
source, packet and fixture directory entries stayed unchanged after
fixture preparation. The owned binary and fixture were removed. No
native unit harness rerun, listener/network, visible editor, installer
or other-platform claim.


## Read-only exact timeline deletion review

`review-delete-track-keys INPUT.spx SOURCE_SHA256 CLIP KEY_ID...` and
`openspine_review_delete_track_keys` review an explicit selection of
1–64 distinct existing marker IDs in one exact saved clip. The MCP shape
is exactly `path`, `sourceSha256`, `clip`, `ids`. The source must be a
regular nonredirected canonical SPX within the working root, at most
1 MiB, with exact SHA; this review additionally caps all existing marker
rows at 4,096 and combined curve rows at 1,024. Selection is put into
canonical existing kind and array order independent of request order.

The existing atomic `Edit.DeleteTrackKeys` runs only on an in-memory
candidate. Unknown/foreign keys, duplicates, protected sampled endpoints
and orphaned native curve endpoints refuse the whole review. Successful
receipt `openspine-delete-track-review/v1` includes source/clip, proposed
canonical result SHA (≤1 MiB), exact removed IDs/count and `applied:false`.
The resulting marker count difference and absence of every removed
identity are checked, and exact source bytes are reread. No file, index,
history, editor state or batch apply route is written; the existing
editor delete and Batch semantics are unchanged. This is not a
concurrent snapshot guarantee.

Actual official Wang 1.1.0 macOS ARM64 `CWANG=0` strict ownership passed
(206 modules, 6123 functions, 819 structs); two selected Source VM cases
passed (2/2). Mixed event/bone selection with same-time event occurrences
matched the exact direct in-memory candidate, reversed MCP selection and
canonical removal order, preserving unselected events and the other clip.
Protected native and sampled endpoints, foreign/missing/duplicate IDs,
stale digest, redirected source and extra apply argument refused without
changing original source bytes.

A separate real stock native CLI `src/Main.wang --mode server --no-plugins`
build passed (5,468,144 bytes; SHA-256
`4293d5f524839261be54f333f898ed80efa7f17bd383bd428718534aa606c64e`).
One owned tiny fixture selected two existing bone markers and the local
stdio MCP reversed-order proposal matched the direct native CLI exact
receipt, including proposed digest and ordered IDs. Duplicate selection,
stale source SHA and extra apply field refused; source and fixture
directory entries stayed unchanged. The owned binary and fixture were
removed. No native unit harness rerun, listener/network, visible editor,
installer or other-platform claim.


## Bounded saved rig bone and clip inventory

`inspect-rig-page INPUT.spx SOURCE_SHA256 bone|clip OFFSET LIMIT` and
`openspine_inspect_rig_page` return exact read-only selector pages directly
from a saved SPX, without creating an indexed store. The MCP shape is
exactly `path`, `sourceSha256`, `kind`, `offset`, `limit`. The reader
requires a regular nonredirected canonical source inside the working
root, ≤1 MiB, and the exact SHA. Existing source model order is preserved,
with 1–64 rows per page, total and next offset or null at end.

Bone rows include original ordinal, name, existing semantic ID/GUID
(empty GUID for the index-based profile), parent ordinal and identity
(null parent ID/name for a root). Local setup X/Y/rotation/length and
effective setup scale/shear are returned as numeric values and exact
float64 bits; separate flags distinguish explicitly authored scale/shear
from defaults. Clip rows include original ordinal, name, duration and
exact bits, and counts for each of the existing ten authored marker
kinds plus total. Clip count review bounds the whole underlying marker
scan to 16,384 rows. This counts authored keys, not sampled or evaluated
poses. The original bytes are reread before return. The exact source SHA
anchors the selector identity; no persistent-index, concurrent snapshot,
new permission, source edit or global discovery is claimed.

Actual official Wang 1.1.0 macOS ARM64 `CWANG=0` strict ownership passed
(207 modules, 6131 functions, 820 structs); two selected Source VM cases
passed (2/2). Canonical index-based and GUID-based bone snapshots checked
exact parent identity, local affine setup bits/presence, end/continuation
and authored clip counts including same-time events, scale keys and an
independent other clip, along with direct/MCP parity. Stale digest,
invalid kind/offset/limit, malformed/duplicate/extra fields and redirected
source refused with original bytes unchanged.

A separate real native stock CLI `src/Main.wang --mode server --no-plugins`
build passed (5,484,656 bytes; SHA-256
`7d6cce05951722c963147c3b947587bae0790364e58a196643f873e3bc166ccc`).
One owned tiny three-bone GUID fixture and one saved clip returned exact
direct and local stdio MCP hierarchy/clip-count receipts, stale digest and
extra apply field refused, source and fixture directory entries unchanged.
Owned fixture and binary cleanup completed. No native unit harness rerun,
pose evaluation, index creation, listener/network, editor, installer or
other-platform claim.


## Read-only exact selected timeline translation review

`review-translate-track-keys INPUT.spx SOURCE_SHA256 CLIP DELTA_HEX
KEY_ID...` and `openspine_review_translate_track_keys` review simultaneous
timing translation of 1–64 distinct existing markers in one exact saved
clip. The MCP shape is exactly `path`, `sourceSha256`, `clip`,
`deltaHex`, `ids` with the finite nonzero delta's canonical float64
bits, not decimal approximation. Source must be a canonical regular
nonredirected SPX within the working root, ≤1 MiB, at the exact SHA.
This review caps all existing markers at 4,096 and combined curve
rows at 1,024, and orders the selection by existing kind and array
order independent of request order.

The existing `PlanTrackTranslation`, `TranslateTrackKeys` and
`TranslatedSelection` run on in-memory data only. Successful
`openspine-translate-track-review/v1` receipts return each original and
proposed exact marker ID, kind, semantic scope, source flag and both
original and final exact time bits (including existing source float32
normalization), exact candidate SHA (≤1 MiB), count and `applied:false`.
The proposed marker count and each resulting identity, scope, source
flag and normalized time are checked. The original bytes are reread.
Existing simultaneous vacancy, collision, curve and protected sampled
endpoint rules stay intact; no file, history, editor state, index,
Batch apply route or permission is added. This is not a concurrent
snapshot guarantee.

Actual official Wang 1.1.0 macOS ARM64 `CWANG=0` strict ownership passed
(207 modules, 6132 functions, 820 structs); selected Source VM tests
passed 2/2. A simultaneous vacated native curve pair and same-time event
selection produced exact direct candidate digest, old/new marker IDs and
raw times, and reversed MCP input returned the same receipt. A source
scale key produced the existing float32-normalized final time; occupied,
foreign/duplicate, sampled endpoint, out-of-range, malformed delta,
stale source and extra apply arguments refused. Original source bytes
stayed unchanged.

A separate real stock native CLI `src/Main.wang --mode server --no-plugins`
build passed (5,517,680 bytes; SHA-256
`89167224974c6096ac012ff7561afac546dcea3ea84b824d9ca62b5beec21b9e`).
One tiny owned two-marker saved fixture checked exact reversed-order
local stdio MCP proposal against direct native CLI, including both old
and new IDs and exact from/to times. Duplicate selection, stale SHA,
extra apply field, malformed delta and occupied destination refused;
original source and fixture directory entries stayed unchanged. Owned
fixture and binary cleanup completed. No native unit harness rerun,
listener/network, visible editor, installer or other-platform claim.


## Read-only exact authored constraint inventory

`inspect-constraint-page INPUT.spx SOURCE_SHA256 all|ik|transform|path|physics
OFFSET LIMIT` and `openspine_inspect_constraint_page` return a bounded
saved-project typed constraint page. MCP fields are exactly `path`,
`sourceSha256`, `kind`, `offset`, and `limit`. The source must be
canonical SPX at the exact digest, a regular nonredirected file within
the working root and at most 1 MiB. Each typed kind is capped at 32 rows,
and a page is 1–64 entries. Selected kind order, or all of IK,
transform, path and physics, retains the existing authored array
order per kind, with per-kind index, ID, total and next offset.

`openspine-constraint-page/v1` receipts contain authored target/root/
child or affected-bone references using existing exact bone semantic
IDs and indices, IK fixed target bits, optional target bone, bend and
setup mix (with explicit authored flag), transform mixes/offsets and
flags, path raw slot name/index and target offsets, position, spacing,
mixes, modes, closed flag and authored point count (not sampled
geometry), and typed physics values. All returned float values have
their exact float64 hex bits. The existing canonical SPX decoder
validates the model, and the source is reread unchanged before success.
The route does not solve or sample constraints, interpret opaque
constraint/animation data, discover arbitrary path geometry, write
files, add an apply operation or guarantee concurrent snapshots.

Actual official Wang 1.1.0 macOS ARM64 `CWANG=0` strict ownership
passed (208 modules, 6145 functions, 821 structs), and two selected
Source tests passed 2/2. An independent rigid contiguous IK fixture
and a rich typed transform/path/physics fixture checked identities,
raw bits, optional binding, pagination and exact direct/MCP parity.
Stale hashes, invalid kind/bounds, redirect and malformed or extra
arguments refused without source changes.

A separate real stock native CLI `src/Main.wang --mode server
--no-plugins` build passed (5,534,192 bytes; SHA-256
`bbcaf58248282411362ce970ead5a910fc96575db4baf22588a87bc41da5fb1f`).
A tiny owned saved IK fixture checked exact direct and local stdio
MCP all-kind and empty physics receipts, stale digest and extra
apply field refusals. Source and fixture directory entries stayed
unchanged after preparation; owned fixture and binary cleanup passed.
No native unit harness rerun, listener/network, constraint evaluation,
visible editor, installer or other-platform claim.


## Read-only timeline review to executable batch request

`prepare-translate-track-batch INPUT.spx SOURCE_SHA256 CLIP DELTA_HEX
KEY_ID...` and `prepare-paste-track-batch INPUT.spx SOURCE_SHA256 CLIP
ANCHOR_HEX PACKET.json PACKET_SHA256` bridge the prior read-only
timeline previews to the existing reviewed v1 Batch transaction.
Their closed MCP equivalents are `openspine_prepare_translate_track_batch`
with exactly `path,sourceSha256,clip,deltaHex,ids` and
`openspine_prepare_paste_track_batch` with exactly
`path,sourceSha256,clip,anchorHex,packet,packetSha256`.
The same canonical regular saved source (≤1 MiB), selection, exact
float64 bits, marker/curve budgets and packet (≤32 KiB) checks apply.

The successful `openspine-prepared-timeline-batch/v1` report includes
the exact JSON request text and its SHA-256, the existing
`openspine-agent-plan/v1` receipt, the original read-only timeline
preview, and `applied:false`. There is exactly one existing Batch
operation: translate with canonical ordered selected old IDs and exact
delta bits, or paste with the exact canonical packet JSON embedded as
a string (the existing Batch grammar) and exact anchor bits. The outer
request is bounded by the existing 64 KiB Batch limit. The existing
in-memory `Batch.Plan` must agree with the original preview's proposed
result digest; source, request, result and plan digests are checked.
The source and any packet are reread unchanged. Preparing emits no
file, applies nothing, and adds no new write authority or operation.
It is not a concurrent snapshot guarantee.

After separate review, the caller can save the exact returned
`request` string as a new request file, run the existing `plan-batch`
and check its receipt, then deliberately invoke the existing
`apply-batch` with the exact reviewed plan SHA to create a new same-dir
SPX. No new apply route is added. Changing request whitespace requires
a new plan; a stale or wrong plan and an existing destination refuse.

Actual official Wang 1.1.0 Apple ARM64 `CWANG=0` strict ownership
passed (209 modules, 6152 functions, 822 structs). The selected
translation Source case passed, followed by a paste Source refusal
caused by using an object instead of the existing string packet
grammar. The targeted string-only correction retained all guards and
the previously passed translation case, and the affected selected
paste case passed. Together these two direct Source cases confirmed
exact request/preview/plan and new-output bytes, with refusal controls.

A separate real native stock Main CLI build passed (5,550,704 bytes;
SHA-256 `fe316b88603f11b5ec81c90332432d03c40c0c94e6762db4ecf918ede4e5a9fb`).
One owned tiny fixture checked both direct/local stdio prepared
requests and four malformed, stale or extra-field refusals; preparation
left source, packet and all fixture entries unchanged. A separate
caller wrote each exact request and exercised existing native
`plan-batch` and `apply-batch`, verifying both new SPX hashes against
the preview and plan. Wrong plan, existing output and altered request
each refused on both paths. Original source and packet were unchanged;
owned test scratch and native binary cleanup passed. No native unit
harness rerun, user files, listener/network, UI, installer or
other-platform qualification.


## Standalone exact selected deletion review and existing Batch publish

`prepare-delete-track-batch INPUT.spx SOURCE_SHA256 CLIP KEY_ID...`
and closed `openspine_prepare_delete_track_batch` MCP (exact fields
`path,sourceSha256,clip,ids`) bridge the existing read-only selected
marker deletion review to one explicit new v1 Batch operation. They
prepare the exact request text/digest and existing plan receipt only;
no file is created by preparation and the result remains
`applied:false`. The previous review's canonical source digest, clip,
ordered existing IDs and candidate result digest must match, and the
source is reread before success.

The added `delete-track-keys` Batch profile accepts exactly
`op,clip,ids`, one operation only on a canonical SPX with the exact
existing v1 source SHA. Mixed requests refuse before edit candidates,
and no legacy delete/retime/paste semantics are changed. Clip and
1–64 distinct exact IDs are mandatory, with ≤4,096 total markers,
≤1,024 native/affine curve rows and existing 1 MiB source/result and
64 KiB batch budget. The existing atomic `Edit.DeleteTrackKeys`
validates all IDs/clip/sampled endpoints/retained curve constraints;
the result count and absence of all selected marker identities are
rechecked. No cursor inference or implicit curve deletion. A caller
can separately save the exact request, review the existing
`plan-batch` report and explicitly invoke the existing new-only
same-directory `apply-batch` with the reviewed plan SHA. No source
overwrite, direct delete writer, new permission or index/HEAD
operation is added. No concurrent snapshot claim.

Actual official Wang 1.1.0 Apple ARM64 `CWANG=0` strict ownership
passed (209 modules, 6155 functions, 822 structs). Two new selected
Source cases passed (mixed same-time events/bone and exact candidate/
receipt, protected curve endpoint, foreign, duplicate, stale,
unknown and mixed-operation refusals), plus the two directly affected
prior translate/paste preparation Source controls (4/4 total). The
separate real stock Main native CLI build passed (5,550,704 bytes;
SHA-256 `77e2067a3ac8b1f4ea041454024a83a060889b19c4dcb6acf3d7c4d68601757f`).
An owned tiny saved two-marker fixture matched reversed-selection
local stdio preparation against direct CLI, refusing duplicate,
stale and extra apply arguments without writing. A separate caller
saved the returned request, verified the existing plan and invoked
the existing new-only publish, producing the exact reviewed result
SHA-256 `f87ec261c21c0c5e6230a2e73792b8bd56de0fce95534cebd3808f4afba136fd`.
Wrong plan, existing output, altered request and mixed operations
refused. Original source and all preparation entries remained
unchanged, owned scratch and binary cleanup completed. No native
unit harness rerun, user files, listener/network, GUI, installer or
other platform qualification.


## Bounded indexed project export readiness (read-only)

`review-indexed-project-export STORE GENERATION ROOT_SHA256` and the
closed `openspine_review_indexed_project_export` MCP route accept exactly
`path`, `generation`, `rootSha256`. This review accepts only an exact
canonical root-bound store and existing generation/root. It verifies
ordinary no-redirect parent and file paths, reads HEAD within 128 bytes,
and reads a canonical manifest within 512 KiB/4,096 rows/512 bytes per
line. The existing indexed bone-row identity/token checks apply to the
entire canonical SPX document, not merely one requested page.

This pilot admits one SPX document ≤1 MiB, ≤256 bone rows,
≤4,096 ordinary non-hole segments, and ≤256 distinct content-addressed
pages of at most 16 KiB each. A 4 MiB page cache and the existing digest
checks require exactly one read per distinct page. The bounded document
reader verifies the canonical SPX and recomputes every indexed bone
row identity, offset and digest. The HEAD and exact raw manifest are
checked again before return; paths are checked for redirects again.
The `openspine-indexed-export-review/v1` receipt exposes generation,
manifest/root/chunk/source digests, exact document extent, indexed bone
count, segment count, distinct pages and actual page reads plus
`applied:false`. The endpoint never writes a file, updates HEAD,
publishes a generation or grants a new export authority. Checks are
cooperative, not a race-free filesystem or concurrent snapshot promise.

The existing separate `export-indexed-project` CLI was deliberately
left unchanged. The old exporter reads the manifest through
`Store.LoadHead` / legacy `Store.Bind` and does not enforce this
review's bounded manifest/page-read admission. Its correct tiny-fixture
output does not prove production-safe hostile-input or larger-scale
export. The next step is opt-in reviewed bounded export passing exact
generation/root and expected document digest, validating and publishing
only the already bounded canonical bytes to a new destination. A
larger streaming export contract and equivalent verification are a
separate planned stage; do not silently substitute the legacy writer
as a bounded or streaming exporter.

Actual official Wang 1.1.0 Apple ARM64 `CWANG=0` strict ownership
passed (209 modules, 6159 functions, 822 structs), followed by two
selected Source cases passing 2/2 after a narrow correction:
`FileSystem.join` returns rooted absolute Store paths that require
canonical root-relative conversion before the existing no-follow parent
and file checks. Source fixtures exercised a 110-bone cross-page
project, exact legacy new-output tiny parity and refusal, malformed
oversized manifest/HEAD, corrupt page, stale root/generation, alias and
ambiguous raw MCP inputs. The original R1 absolute-path refusal is
retained as evidence; no check was removed.

A separate real stock Main native CLI build passed (5,550,704 bytes;
SHA-256 `fa846e91bdb7aa2de9588fc63e78c34b1066bad24815fe74e62b39ef4eedccca`).
A tiny owned 110-bone, 24,396-byte cross-page fixture used two distinct
pages read once each. Direct and local stdio MCP review matched exact
receipt and source SHA-256
`583df3b4116111d0a77d48f6693ffa3bfc762db55ecbce8aa3033bf29e65cd84`;
stale generation/root and extra output field refused. A separate
explicit old CLI export produced the identical new sibling and refused
overwrite; all previous fixture entries stayed unchanged. Owned scratch
and native binary cleanup passed. No native unit harness, >1 MiB,
general large-project, new writer, listener/network, GUI, installer or
other-platform qualification.


## Explicit bounded reviewed indexed export (CLI only)

`export-reviewed-indexed-project STORE GENERATION ROOT_SHA256
DOCUMENT_SHA256 NEW.spx` is the new opt-in partner of the preceding
read-only export readiness receipt. The caller supplies the exact
`sourceSha256` of the reviewed standalone document. The existing
metadata, canonical document, index, path and page budgets of that
review are shared unchanged in a private in-memory held document.
The destination must be an explicitly named canonical SPX sibling of
the store in the same existing parent, with ordinary nonredirected
parents and an absent output. Inside-store, noncanonical, redirected
or existing paths refuse.

The route verifies the exact generation/root and document digest,
checks HEAD and destination again, and passes only the already
bounded validated canonical bytes to the existing atomic new-only
file writer. It does not call the legacy exporter or read again via
any unbounded API. Success returns
`openspine-indexed-export-publish/v1`, preserving the existing review's
generation/source/manifest/chunk/page identities with `applied:true`,
canonical output path and SHA-256 of the exact bytes submitted for
publication; the fixture independently reread those bytes. No MCP
writer, implicit output, overwrite, HEAD/generation or other store
mutation. The old review receipt and separate legacy export remain
unchanged. Path/head checks are cooperative rather than a concurrent
snapshot/transaction lock guarantee. The legacy unbounded exporter is
still not qualified by this profile, and larger than 1 MiB streaming
export remains separate.

Actual official Wang 1.1.0 Apple ARM64 `CWANG=0` strict ownership
passed (209 modules, 6164 functions, 823 structs), and two selected
Source cases passed 2/2. The owned tiny fixture verified exact held
bytes and unchanged review/store/source, stale generation/root, wrong
digest, inside-store, noncanonical, symlink/existing destination,
corrupt page and oversized manifest refusals. The MCP tools list has
no new writer.

A separate real stock Main CLI native build passed (5,583,728 bytes;
SHA-256 `b10c8bdca3ef365c0c2a7f99d2a4b13b281598a6270c43442b62fa2fd585d527`).
An owned three-bone 708-byte project published one exact reviewed
new sibling, read back SHA-256
`50510059f3ba204a7cf56ede66eec072961c654fb8ed8320fc6dc5a28cae4aeb`.
Seven stale generation/root, wrong hash, inside-store, noncanonical
alias, symlink and overwrite refusals were observed. Review receipt
was unchanged after successful export; original SPX and every
preexisting store/fixture entry remained unchanged; owned scratch
and binary cleanup passed. No native unit harness rerun, native MCP
writer, user file, GUI, installer, other platform or general streaming
publication qualification.

### Opaque segmented chunk window review (S1)

`review-opaque-chunk-window STORE GENERATION ROOT_SHA256 CHUNK_ID CHUNK_ROOT_SHA256 OFFSET LENGTH`
is an opt-in CLI-only read-only receipt for an opaque `data` chunk in
the existing manifest/1 store. The explicit identities pin current HEAD,
exact canonical manifest and chunk root. Signed 64-bit nonnegative
offset/length and checked end must fit the logical chunk, with length
at most 16 MiB. HEAD is bounded to 128 bytes; canonical manifest to
512 KiB, 4096 lines and 512 bytes per line; the declared page extent
and each data segment are bounded to 16 KiB. A window reads at most
256 selected unique content-addressed pages using the existing 4 MiB
bounded cache, verifies their exact SHA and selected segment slices, and
does not read preceding or unrelated pages. Holes supply zero bytes in
4 KiB blocks; preceding logical holes are skipped by checked extents.
The stock root-owned incremental SHA-256 session accepts exact sequential
offsets, aborts on invalid bytes and finishes only the requested window.

The `openspine-opaque-chunk-window-review/v1` receipt identifies
generation/root/manifest/chunk root, exact logical chunk bytes, window
offset and length, window SHA, selected segments and pages/cache counters,
with `applied:false`. An empty in-range window hashes the empty byte
sequence without page reads. No typed SPX decoding, new format, larger SPX
admission, output, writer, MCP route or full-chunk digest claim. Canonical
root-relative and nonredirected path checks plus exact metadata reread are
cooperative, not concurrent snapshot or hostile same-UID guarantees.
The earlier legacy export and bounded SPX review/publication are unchanged.

Actual official Wang 1.1.0 Apple ARM64 `CWANG=0` strict ownership
passed (209 modules, 6169 functions, 823 structs), and the two selected
Source cases passed 2/2. Independent byte goldens matched the virtual
1 TiB hole/tail, 1 MiB+1 zero-only window, and mixed data/hole/data
window; selected corrupt and oversized metadata, overflow, stale,
typed and redirected inputs refuse. The unselected corrupt page was
not read. A separate real stock Main CLI native build passed
(5,583,728 bytes; SHA-256
`69f44fdd5f9e7baacccde455077f109f1e66e1b5b4a9b375164db17b40b51ae4`).
An owned virtual 1 TiB+4 logical chunk contained only four actual page
bytes. At offset 1099511627774, length 6, the actual SHA-256 was
`3f5c01e030274d521ed60170b7af550f646dc6113328ca33565dd03d8a5838cd`,
one page read and four peak cached bytes. The 1 MiB+1 zero window
matched `2cb74edba754a81d121c9db6833704a8e7d417e5b13d1a19f4a52f007d644264`
without any page read. Four native refusal controls passed, every
fixture entry remained unchanged, and owned scratch cleanup passed.
No large actual file, general streaming publication, other platform,
native unit harness, installation or release qualification.

### Explicit cooperating opaque window publication (S2)

`publish-opaque-chunk-window STORE GENERATION ROOT_SHA256 CHUNK_ID CHUNK_ROOT_SHA256 OFFSET LENGTH WINDOW_SHA256 NEW.bin macos-cooperating`
is a separate CLI-only opt-in on the existing Mac ARM64 cooperating
held-byte writer profile. Caller supplies the exact S1 reviewed window
digest and an absent canonical .bin sibling in the same existing
parent as the store. No implicit directory, root/capability expansion,
MCP write route, store or source mutation, legacy exporter call,
overwrite or fallback to a different writer. The existing provider
enforces owner-private directories. This is not an anonymous descriptor
only or hostile same-UID guarantee.

The first bounded S1 review must match the caller's digest before
opening any writer. A fresh second pass uses the same exact manifest
SHA and identity/bounds, checks selected paths, then hashes and appends
the same sequential data or zero blocks (at most 16 KiB/4 KiB).
Each pass retains the existing page and manifest budgets; no full
window allocation or unselected page read. The second digest must
match the first; final metadata and destination checks occur before
one consumptive commit. Live uncommitted handles are aborted on
precommit failure. A rejected append consumes the writer, and an
unconfirmed cleanup is reported without path-based deletion or retries.

Success returns `openspine-opaque-chunk-window-publish/v1` with
exact submitted window SHA, identity and counters, canonical output,
profile, actual provider receipt and `applied:true`. Only a typed
receipt establishing committed, visibilityKnown, pathStable and exact
decimal acceptedBytes is accepted; this cooperating profile explicitly
returns durable:false and DurabilityUnconfirmed. Unknown, unstable,
malformed or otherwise unconfirmed commit is reported with the actual
receipt, `applied:false` and nonzero exit, not a claim of absence or
authorization for replay, overwrite or deletion. The checks are
cooperative, not a concurrent source snapshot or crash durability
guarantee. No Linux/Windows provider qualification or typed SPX limit
change. S1's existing read-only receipt remains unchanged.

Actual official Wang 1.1.0 Apple ARM64 `CWANG=0` strict ownership
passed (209 modules, 6177 functions, 823 structs). Two new Source
cases and both directly affected earlier S1 cases passed 4/4. The
initial fixture-only attempt failed before any writer because stock
Source test host environment is isolated; the corrected fixture uses
its unique owner-private temporary directory under process-local
umask 077, with exact canonical and permission checks.
Production source was unchanged by the correction. Pure inert receipt
controls include unknown and unstable commit, short acceptance,
unexpected durability and malformed receipt, without actual uncertain
publication or replay.

A separate real stock Main CLI native build passed (5,600,240 bytes;
SHA-256 `158ca9ab07761d0d2fd677a13496cd92d4b9bb3a2b53be09e7bdeb33aa5169c9`).
A virtual 1 TiB+4 logical chunk contained just four physical page
bytes. Three owned new siblings were independently reread:
6 bytes (SHA-256 `3f5c01e030274d521ed60170b7af550f646dc6113328ca33565dd03d8a5838cd`),
4097 zeros (SHA-256 `b587fa297299ce9c602e58292b51379402bf7b1074f6b18679c2fb871c917ca8`),
and 8195 mixed bytes (SHA-256 `99db2ff9536f8fa9977bbf8420b268f9bff2523c7c4f930d09171b55ed93a641`).
All three actual provider receipts confirmed known stable publication,
exact accepted byte counts and durable:false. Nine native refusal
controls, unchanged original store and preexisting fixture entries,
no remaining named stage, and owned scratch cleanup passed.
No user-file output, large physical output, native unit harness,
other platform, installer, general streaming export or release claim.
