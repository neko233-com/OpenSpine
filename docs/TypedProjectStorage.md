# Typed authoring storage beyond the bounded preview

The independent typed editor currently accepts a **bounded 1 MiB SPX snapshot,
64 rigid keys per clip**, 4 PNG resources and a bounded undo snapshot budget.
This is a safe increment of real functionality, not the production size target.
The new key inventory retains byte offsets and scans one source row at a time;
retime/value/insert/remove splice one exact byte range with prefix/suffix copies
rather than rebuilding all source rows. Current immutable strings, candidate
validation, runtime pack/sample, SHA and undo history still materialize bounded
whole snapshots. Do not extrapolate this mechanism to 100 GB or TB projects.

## Production direction and acceptance

- Separate the project transaction store, runtime evaluation/animation chunks,
  and immutable external assets. Asset GUIDs resolve via a paged index keyed by
  identity and revision (not path enumeration). Store content digest, size,
  type and relative locator; resolve or stream only requested assets. Atlas and
  mesh data are separate bounded chunks; never decode/cache the entire project.
- Use versioned persistent chunk/page or piece-table source representation
  with 64-bit checked offsets and bounded page cache. Stable logical clip,
  bone, slot, attachment, event, key/asset IDs map to row/chunk locations;
  GUID and exact track/time indexes make lookups and edits proportional to
  affected records. Avoid offset identity as a public key. Maintain child
  dependency/clip-track summaries incrementally, no repeated global string
  splitting, root directory walks or all-project reloads for a one-key edit.
- A reviewed edit plan names expected generation/source-root digest, stable
  identities, expected old token/row digests and replacement bytes. Insertion
  records a bounded exact span/track neighbor, removal a precise inverse
  span, and rename stays identity-based. Validate touched chunks plus
  dependency invariants through the canonical evaluator; projected/preview
  metadata is immutable, no mutation before explicit current review.
  Publish changed pages and new index root under one journal/manifest
  generation. Readers hold previous immutable roots until commit; an
  interrupted write cannot expose a partially updated graph. No implicit
  multi-file atomic claim until actual crash/recovery evidence.
- Undo/Redo stores bounded inverse deltas/root references rather than whole
  documents; reclaim only unreferenced generations, atomically preserving
  ownership. Agent API returns bounded page/cursor/revision receipts, exact
  stable references and conflict reasons. Save/export performs explicit
  streaming canonical publication with bounded memory and independent
  content digest, no in-place source overwrite by default.
- Validate with tiny synthetic sparse/logical huge stores, synthetic high
  offsets and page/transaction/collision/recovery faults, not actual
  hundreds-of-gigabytes or TB allocations. Measure touched page counts,
  resident memory, update/lookup latency, incremental compiler/runtime
  dependency work, contention and exact deterministic outcomes. Preserve
  ordinary compact SPX import/export semantics separately. No claimed
  production scale until measured actual bounded storage mechanisms and
  platform acceptance are implemented.

This design is separate from the current verified editor/runtime functionality.
