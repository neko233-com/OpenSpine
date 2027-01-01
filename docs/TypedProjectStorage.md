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

## Implemented storage package (Wang-only)

`storage/src/Manifest.wang` and `storage/src/Store.wang` (package
`openspine_storage`, entry `src/Store.wang`) implement the first bounded,
verified slice of this design without changing the existing editor/runtime:

- **Manifest/indexes**: `OPENSPINE-STORAGE-MANIFEST/1` canonical UTF-8
  encoding/decoding; content root (`OPENSPINE-MANIFEST-ROOT/1`) excludes
  lineage metadata (generation/parent) so identical content has a stable
  identity across undo/redo and regeneration; sorted unique chunk/asset
  64-hex-GUID/revision/ID indexes; chunk root `openspine-chunk/1` over
  kind/length/segment table; all lengths/offsets parsed with checked 64-bit
  arithmetic, segments/bounds/ordering/root recomputed on every decode.
- **Pages and chunks**: content-addressed `<sha256>.bin` pages written via
  atomic temp+rename and digest-verified on load; bounded FIFO page cache
  (`Open(dir,cacheBytes)`, `Resident`, `Peak`, `Hits`, `Loads`, `Writes`,
  `Touched`). Chunks are piece tables of data segments (page Sha + 32-bit
  page start + length) and zero-hole segments; `ReadRange`/`ReadChunkRange`
  accept only 16 MiB-bounded spans with 64-bit checked bounds; holes allocate
  no storage. Sparse logical-huge/large-offset fixtures use a 1 TiB hole
  without allocating it.
- **Drafts/publish**: `Draft` builders (`PutText`, `PutChunkRaw`, `AddAsset`,
  `AddId`) validate identities/ranges and poison the draft on failure.
  `Publish(draft, expectedGeneration, expectedRoot)` checks optimistic
  generation+content root, verifies referenced pages, writes new pages, an
  immutable `generations/<gen>-<root>.mft` manifest, appends one journal
  record (`gen\troot\tparent`) and finally atomically replaces `HEAD`
  (`generation\t<gen>\t<root>\n`). Injectable faults (`beforePages`,
  `beforeManifest`, `beforeJournal`, `beforeHead`) cover interrupted stages;
  readers keep the old root visible until HEAD flips.
- **Reviewed edits/Undo**: `PlanEdit` handles `replace/remove/insert` against
  a base manifest, requiring exact stable ID/token digest, chunk and
  neighbor digests (left/right 32-byte content digests for inserts), rejecting
  overlap with other IDs, offset overflow and stale generations. Replacement
  bytes are re-paged and chunk/ID offsets updated; insert/remove shift
  following IDs in the same chunk. `spx` chunks ≤1 MiB are validated by the
  canonical `project.Decode` before publication (`Canonical:true`), invalid
  candidates return `canonical_document_invalid`. `History` stores bounded
  inverse spans/root references (entry/byte limits, dropped counts) and
  `Undo`/`Redo` replay against current HEAD with content-root/generation
  guards; segment boundaries may split around edited spans (chunk structure
  is not required to byte-match the original piece-table layout).
- **Recovery/GC/export**: `Pending`/`Recover` compare journal tail and HEAD;
  recovery flips HEAD to a complete journaled generation whose manifest/pages
  verify. `Collect(protectedManifests)` deletes unreferenced generation
  manifests and pages, returning reclaimed counts/bytes (caller must include
  every live root to keep). `ExportChunk` streams a chunk through
  `fs.open_writer` in ≤4 KiB blocks with an independent chained
  `openspine-stream-root/1` digest; zero holes above 16 MiB refuse with
  `hole_stream_limit` rather than unbounded materialization.

Validation: `tests/Storage.test.wang` covers canonical encode/decode/tamper,
page split/cache counters, SPX canonical validation, replace/undo/redo,
insert/remove sliding IDs, history limits, sparse 1 TiB hole with 64-bit
offsets, streaming export determinism, fault injection/journal recovery,
optimistic-writer contention, protected GC, page digest tamper detection and
asset/GUID revision indexes. VM run `wang test tests/Storage.test.wang
--strict -j 1`: 7/7 passed. This is bounded mechanism evidence, not a
compatibility, native-runtime or production-scale acceptance claim; the
typed editor's whole-snapshot paths are not yet cut over to `storage/`.


### Bounded bone inventory pagination

The indexed pilot now has a read-only, generation-bound inventory in
[AgentBatch](AgentBatch.md). It verifies the expected canonical HEAD before
and after the selected page, decodes the bounded immutable manifest, then
reads only requested bone rows in GUID order. A requested row must have
valid bounded UTF-8 fields and the exact manifest token digest. The
operation never exports or decodes the whole SPX, changes HEAD, creates a
new store or enumerates asset paths. Unrequested data pages are not certified.

This new endpoint has separate file-read bounds: HEAD ≤128 bytes, manifest
≤512 KiB with ≤4,096 nonempty records, ≤512 bytes and six tabs per record
before the manifest decoder, requested pages ≤16 KiB each, and indexed rows
≤256 bytes each, at most 64 per response. The existing compact pilot cap
of 256 bones and one ≤1 MiB SPX document is unchanged. Extra-fragmented or
larger manifests outside this narrower endpoint are refused; there is no
fallback to its older unbounded file-reading path. These bounds are not
production-scale manifest streaming or a new storage format.

The stock Wang 1.1.0 macOS ARM64 compiler checked the CLI entry's ownership
(197 modules, 6003 functions, 796 structs). Three
[IndexedPage](../tests/IndexedPage.test.wang) synthetic cases passed in each
of Source/VM and native (6/6) using explicit CWANG=0 and one worker. Actual
checks covered 2+1+empty ordered pages, exact row digests, read-only bytes,
oversized HEAD/manifest/page and corrupted page refusal, missing-store
refusal, MCP required numeric identity and a stale generation after a real
reviewed one-row publication. The CLI argument adapter was checked, not a
separate external CLI process. No large disk data, all-entity index, visible
editor integration, installer or other platform claim. The next storage
step is scalable bounded manifest/index paging and a multi-row transaction,
not loosening this pilot's limits.
