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
| rename-bone | bone, name |
| add-bone | name, parent, x, y, rotation, length |
| set-bone | bone, name, parent, x, y, rotation, length |
| add-clip | name, duration |
| set-clip | clip, name, duration |
| set-key | clip, bone, time, x, y, rotation |
| remove-key | clip, bone, time |
| move-key | clip, bone, time, to |
| set-step | clip, bone, time, mask (0..7) |
| set-curve | clip, bone, time, channel (x/y/rotation), x1, y1, x2, y2 |
| remove-curve | clip, bone, time, channel |
| rename-asset-reference | guid, revision, oldPath, newPath |

Names refer to the state **after preceding operations**. A bone's numeric
parent/index references stay consistent through rename or valid parent-first
edit; no persistent bone GUID is invented. Parent `"-"` means root; otherwise
resolve an exact existing bone name. Key time fields accept either a plain JSON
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
