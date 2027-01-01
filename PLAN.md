# OpenSpine development plan and production sign-off

OpenSpine is an original, independent Wang-native 2D skeletal animation editor
and headless CLI. `D:\Code\neko233-Projects\SpineEditorX` is used only as a
behavior checklist; no reference source or private asset is copied. All public
fixtures are original synthetic bounded data.

## Current source verification

The root, Dev and isolated Media locks pin WangImage f02c46cc. The
[optional square probe](docs/AtlasPack.md) packed four synthetic source
images into a complete 4096² page and a separate 8192² page. The pinned
BlackEngine reader loaded both. Its decoded pixel budget is divided among
subscriptions. Use one subscription for a full 8192² page.

The editor and project watcher now queue packing independently. The
[illustrated page probe](docs/HotArtProbe.md) checks input and extruded pixels.
The [two-project test](docs/VerifyAsync.md) checks progress during a cold pack,
row reuse on both sides and recovery after invalid artwork. The
[continuous replacement checks](docs/VerifySoak.md) cover alternating and
distinct revisions. Both watch launchers keep a fixed publisher PID.
Rebuild all participants with the [reviewed native compiler](docs/AgentGuide.md#工具链和锁)
to activate the buffer, sum and temporary text lifetime fixes. On macOS,
set `OPENSPINE_SOAK_HEAP=1` for per-process live allocation deltas.
Set `OPENSPINE_SOAK_HEAP_MAX_KIB=0` for the zero-growth gate. At 128
distinct rapid replacements the publisher retained 22.90 KiB per round,
down from 80.29. Pet retained 0.31 and Big 4.00 KiB per round. Both the
rapid and paced runs failed the strict heap gate. Check the isolated
[worker poll probe](docs/VerifySoak.md#单独测量后台空闲开销) separately.
Unbounded native sessions still need work. A later developmental run
with the new retained-frame storage and digest-index scratch passed the
strict zero-growth gate for 128 distinct 8192² page replacements (46 s),
including all three fixed processes. See [the new receipt](docs/VerifySoak.md#retained-frame-development-checkpoint).
That measurement used an experimental local compiler, not the distribution
binary, and a paced rerun is still pending.

The documented Wang 1.1.0 stock macOS compiler passed the current
HotExport ownership check (76 modules, 2054 functions, 327 structs),
and the focused HotAtlas (6) and BatchTrack (3) tests in both VM and
native modes (18/18). The later developmental publisher/relay pair
passed the two-project synthetic watch check: A JSON and binary
advanced together to generation two while B stayed at generation one.
The current stock publisher/patch selected rollback tests passed 4/4
(Source VM and native), and the isolated, frozen-engine native integration
passed all five bounded groups including peer handoff, texture refresh,
exact pixel ownership and decoded-byte retirement on close. See the
[current stock receipt](docs/VerifySoak.md#current-stock-publisherconsumer-rollback).
It is not a new process heap or RSS soak measurement.
No full frozen suite, Windows, installer refresh or unlimited-session
acceptance is claimed for this wave.

Multi-selection deletion now targets the exact selected timeline markers
rather than falling back to the cursor's single bone key. The bounded
atomic edit covers all ten track kinds, preserves protected curves,
and records one Undo. Wang 1.1.0 stock macOS desktop-entry ownership
check passed (198 modules, 5998 functions, 796 structs); the four new
[MultiDelete tests](tests/MultiDelete.test.wang) passed in both VM and
native modes. No window-click or installer acceptance is claimed.
The next keyboard increment admits physical forward Delete only after
explicit Multi marker focus, with release/held/repeat, all modifier and
pointer-down revocation, text/IME and playback guards. Stock ownership
passed for the 198-module, 6000-function, 796-struct desktop entry.
The three new WGIE memory-host cases passed VM and native (6/6)
with the pinned font in an isolated source copy; no physical keyboard,
visible window or installer claim.

The bounded indexed bone store now supplies GUID-ordered inventory pages
via CLI and MCP, tied to the explicit generation/root before and after
inspection. HEAD/manifest/requested-page reads are bounded separately;
no entire SPX decode or asset enumeration is used by this endpoint.
Stock Wang 1.1.0 CLI ownership passed (197 modules, 6003 functions,
796 structs); new IndexedPage Source/VM and native tests passed 3/3 each.
The indexed pilot additionally supports an explicit two-to-sixteen
selected setup-bone row transaction, with exact byte/identity validation,
reused unchanged segments and one immutable generation publication
under externally serialized single-writer ownership. Stock CLI ownership
passed (197 modules, 6008 functions, 797 structs), and selected VM/native
tests passed 3/3 each with exact old generation and new export.
The read-only saved-asset catalog audit now returns bounded pages with
exact SPX SHA/revision, attachment references, orphan status and optional
streamed SHA-256 and PNG IHDR observations (not a decoder). Stock Wang
1.1.0 macOS CLI ownership passed (198 modules, 6017 functions, 800
structs), and all three new AssetAudit cases passed VM and native (6/6).
See [the asset audit contract](docs/AgentBatch.md#saved-asset-readiness-audit).
Concurrent filesystem modification, full image validation, physical GUI
and other target/installer acceptance remain outside this evidence.
The explicit missing-asset relink pilot now reviews an observed missing
catalog path against the exact saved project and independently supplied
target PNG digest. Apply revalidates the bounded strict PNG and reviewed
plan and writes only a new sibling SPX; atlas-backed bindings refuse.
Stock Wang 1.1.0 macOS CLI ownership passed (198 modules, 6023 functions,
801 structs); three new MissingAssetRelink tests passed VM and native
(6/6). This is not a filesystem transaction or an automatic repair of
arbitrary assets. See [the reviewed relink workflow](docs/AgentBatch.md#reviewed-missing-asset-relink).
The explicit reviewed atlas batch now binds 2–16 existing attachments
across up to four exact reviewed PNG pages, reusing existing trim/rotation
geometry and deterministic new page enrollment. The read-only review and
one new-only sibling application preserve original files and refuse late
invalid/stale selections. Stock Mac Wang 1.1.0 CLI ownership passed
(199 modules, 6042 functions, 807 structs), and both selected cases
passed VM and native (4/4). See [atlas batch scope](docs/AgentBatch.md#reviewed-atlas-attachment-batch).
One-shot portable Spine bundle export now emits the selected JSON and/or
portable binary, atlas and exact PNG pages with the same shared-page
aliases as hot publication, plus a final digest manifest. No export
settings or source changes are needed; a new destination is reserved
and readers must wait for the manifest (not an atomic directory
transaction). Stock Mac Wang 1.1.0 CLI ownership passed (200 modules,
6052 functions, 809 structs), selected VM/native cases passed 4/4.
See [portable bundle scope](docs/AgentBatch.md#one-shot-portable-spine-bundle).
The paired exact v1 bundle importer now reopens either selected skeleton
profile against every declared payload digest and canonical atlas
grammar. It rebuilds actual page references and trim/rotation frames
in an editable SPX with a new asset catalog, writes a new-only SPX inside
the bundle and refuses foreign sampler or stale/ambiguous data. Stock
Mac Wang 1.1.0 CLI ownership passed (200 modules, 6058 functions,
809 structs), selected new VM/native cases passed 4/4. See
[verified bundle reopening](docs/AgentBatch.md#reopen-a-verified-portable-bundle).
The explicit selected mesh weight smoothing workflow now uses bounded
unique triangle adjacency, deterministic Jacobi snapshots and exact
integer top-four normalization. It preserves setup-world positions,
UVs, topology, unselected vertices and clip data; meshes with existing
deformation keys refuse rather than silently invalidating tracks.
Stock Mac Wang 1.1.0 CLI ownership passed (201 modules, 6070 functions,
812 structs), both selected VM/native cases passed 4/4. See
[weight smoothing scope](docs/AgentBatch.md#deterministic-selected-mesh-weight-smoothing).
Existing compatible mesh attachments now support explicit same-layout
deform-track transfer for one clip. Relative values copy exactly;
absolute source-mode values shift onto the target neutral only when
exact float32 representation and recovered displacement hold. Key/curve/
step data and the original rig are preserved, and the actual evaluator
checks sampled key and midpoint displacement against each own neutral.
Stock Mac Wang 1.1.0 CLI ownership passed (202 modules, 6077 functions,
813 structs), both new selected VM/native cases passed 4/4. See
[deform transfer scope](docs/AgentBatch.md#transfer-an-existing-mesh-deform-track).
The opt-in Spine 4.3.26 geometry materialization route now resolves
explicit same-slot concrete mesh sources only with separate child imagery
and `timelines:false`. Existing strict import is unchanged; nested,
legacy, cross-slot and inherited links remain refused. Exact saved-source
review publishes only a new sibling SPX. Stock Mac Wang 1.1.0 CLI
ownership passed (203 modules, 6086 functions, 816 structs), both new
selected VM/native cases passed 4/4. See
[materialized mesh links](docs/AgentBatch.md#explicit-spine-43-materialized-mesh-links).
The three verified Spine interchange operations also expose explicit closed
MCP schemas and the same digest/new-only delegates. Scoped raw request
checks reject ambiguous arguments without changing older MCP routes.
Stock Mac Wang 1.1.0 CLI ownership passed (203 modules, 6089 functions,
816 structs); both new direct JSON-RPC Source/native tests passed 4/4,
including portable export parity, canonical fresh-GUID-aware import parity,
and exact materialized mesh link output. See
[MCP interchange scope](docs/AgentBatch.md#mcp-verified-spine-interchange).
The reviewed mesh smoothing and deform transfer file operations also expose
closed three-string MCP schemas with the existing exact source/request
checks and new-only sibling publication. Stock Mac Wang 1.1.0 CLI ownership
passed (203 modules, 6090 functions, 816 structs); two new and one affected
prior direct JSON-RPC Source tests passed 3/3. A native test harness refused
on the stock 4 MiB slot limit before execution, but the distinct real
stock0 CLI native build succeeded and both local stdio MCP outputs matched
direct native CLI bytes, with two refusal controls. See
[MCP mesh file evidence](docs/AgentBatch.md#mcp-reviewed-mesh-file-operations).
The atlas batch binding review/apply delegates also expose closed nested
MCP schemas with canonical integer revision and exact selected rows,
source/atlas/page/plan digest pins and new-only sibling publication.
Stock Mac Wang 1.1.0 CLI ownership passed (203 modules, 6093 functions,
816 structs), two new direct JSON-RPC Source tests passed 2/2, and the
real stock0 native CLI local stdio plan/apply matched the direct receipts
and bytes on two pages and three selected regions, with two refusal controls.
See [MCP atlas binding scope](docs/AgentBatch.md#mcp-reviewed-atlas-batch-binding).
The indexed pilot now also reviews one existing setup bone row and one
clip row together, bound to the generation/root and their exact token
digests. Clip inspection is bounded canonical document read, not a new
persistent clip GUID or storage schema. One immutable piece-table
publication preserves the old generation and all nonselected bytes;
external single-writer ownership remains required. Stock Mac Wang 1.1.0
CLI ownership passed (198 modules, 6030 functions, 802 structs), all
three new mixed tests and one affected existing multi-row control passed
VM and native (8/8). See [mixed transaction scope](docs/AgentBatch.md#mixed-bone-and-clip-row-transaction).
The indexed clip page and mixed bone/clip plan are now also available as
closed read-only MCP tools, with exact generation/root, row tokens and
reviewed request SHA; the existing CLI apply is not exposed through MCP.
Stock Mac Wang 1.1.0 CLI ownership passed (203 modules, 6095 functions,
816 structs), selected direct JSON-RPC Source tests passed 2/2, and the
real native CLI local stdio page/plan matched direct receipts while stale
and explicit apply requests refused; the complete tiny fixture remained
unchanged after index creation. See
[MCP indexed review](docs/AgentBatch.md#mcp-read-only-indexed-clip-and-mixed-row-review).
Read-only multi-row indexed planning is also exposed through one closed MCP
route with 2–16 distinct canonical bone GUIDs, exact generation/root and
actual request SHA; apply remains CLI-only. Stock Mac Wang 1.1.0 ownership
passed (203 modules, 6096 functions, 816 structs), selected Source JSON-RPC
cases passed 2/2 including a cross-page review. The real native stock0 CLI
local stdio plans matched exact direct original/reversed selection receipts,
refusing stale/duplicate/absent apply without changing any fixture entry.
See [MCP multi-row review](docs/AgentBatch.md#mcp-read-only-indexed-multi-row-review).
Saved timeline marker discovery now has a bounded exact-SHA read-only
CLI/MCP page for the existing ten marker kinds, exact ID/time bits and
source/sampled-endpoint flags, with no edit route or persistent-index
claim. Stock Mac Wang 1.1.0 ownership passed (204 modules, 6103 functions,
817 structs), two selected Source cases passed over three canonical
snapshots, and one actual native Main local stdio page matched the direct
receipt, rejecting stale/extra arguments without changing the fixture.
See [timeline marker inventory](docs/AgentBatch.md#bounded-saved-timeline-marker-inventory).
Authored region/mesh/clipping selection now has a bounded read-only
exact-SHA CLI/MCP attachment page in setup draw order, including existing
asset/skin/group/placeholder identities and metadata, not texture reads,
sampled visibility or edits. Stock Mac Wang 1.1.0 ownership passed
(205 modules, 6109 functions, 818 structs), selected Source 2/2 and
a separate actual native Main local stdio page matched the direct
receipt with stale/extra refusal and unchanged source.
See [attachment inventory](docs/AgentBatch.md#bounded-saved-authored-attachment-inventory).
Read-only exact selection clipboard copy/paste review now exposes
portable packet text/digest or proposed canonical result digest and IDs
through CLI/MCP, with exact source/packet pins and anchor bits, scoped
marker/curve work limits and `applied:false`, no new write authority.
Stock Mac Wang 1.1.0 ownership passed (206 modules, 6121 functions,
819 structs), selected Source 2/2, and a separate real native Main
local stdio packet/placement review matched direct receipts with four
refusals and unchanged fixture. See
[clipboard review](docs/AgentBatch.md#read-only-exact-animation-clipboard-review).
Exact selected timeline deletion can now be reviewed through a bounded
read-only CLI/MCP route, reusing existing atomic DeleteTrackKeys only
in memory, reporting deterministic removed IDs and proposed result SHA
without any apply route or source write. Stock Mac Wang 1.1.0 ownership
passed (206 modules, 6123 functions, 819 structs), selected Source 2/2,
and separate real native Main local stdio reversed-selection receipt
matched direct review, refusing duplicate/stale/extra apply while the
fixture remained unchanged. See
[deletion review](docs/AgentBatch.md#read-only-exact-timeline-deletion-review).
Ordinary saved SPX now has exact-SHA read-only bone/clip selector
pagination through CLI/MCP, including existing parent/semantic IDs, raw
local setup/duration bits and all ten authored marker counts, without
creating an index or evaluating a pose. Stock Mac Wang 1.1.0 strict
ownership passed (207 modules, 6131 functions, 820 structs), selected
Source 2/2 and a separate real native Main local stdio bone/clip page
matched direct receipts with stale/extra refusal and unchanged fixture.
See [rig inventory](docs/AgentBatch.md#bounded-saved-rig-bone-and-clip-inventory).
Exact simultaneous selected marker retiming now has a bounded read-only
CLI/MCP preview with exact delta/from/to bits, old/new identities and
proposed canonical SHA, using existing in-memory delegates only with
`applied:false`. Stock Mac Wang 1.1.0 ownership passed (207 modules,
6132 functions, 820 structs), selected Source 2/2 and separate real native
Main local stdio reversed-selection receipt matched direct preview
with five refusal controls and unchanged source. See
[retiming review](docs/AgentBatch.md#read-only-exact-selected-timeline-translation-review).
An additional read-only exact saved SPX constraint page exposes typed
authored IK, transform, path and physics rows through CLI and closed MCP,
with exact digest, ≤1 MiB canonical read, per-kind/index identity and
float bits, 32 rows per kind and 64 per page. No opaque timeline parsing,
solve, sample, write or apply authority was added. Actual official Wang
1.1.0 CWANG=0 strict and two selected Source tests passed; one separately
built native Main CLI verified local stdio parity/refusal on a tiny
saved IK fixture and unchanged files. No native test harness claim.

The reviewed translation and clipboard paste operations now have
read-only CLI/MCP preparation of exact existing v1 batch requests, with
request/preview/plan digest equality, canonical packet string and source/
packet reread. An explicit separate caller may save the returned request
and use the existing reviewed new-only Batch publish path; no added write
authority. Actual official Wang 1.1.0 strict plus two selected Source cases
passed (paste after targeted grammar correction), distinct real native Main
local stdio matched both prepared requests and four refusals; existing
plan/apply then created two owned new sibling snapshots with exact reviewed
result hashes, refused wrong/altered plans and overwrites, and preserved
initial source/packet. No native test harness or release claim.

Exact selected timeline deletion now joins the reviewed Agent batch
workflow as a standalone single-operation canonical source profile,
closed read-only prepare CLI/MCP and existing separately invoked
new-only same-directory publish only. Mixed, protected, stale and
ambiguous selections refuse; no direct writer or overwrite. Actual
official Wang 1.1.0 stock strict and two selected Source plus two
directly affected old translate/paste controls passed (4/4). Separate
real native Main local stdio prepare matched direct preview, and
existing plan/apply produced one exact new sibling and refused wrong
plan/overwrite/altered or mixed requests, original unchanged. No
native unit harness or release claim.

Bounded indexed whole-project export readiness now has read-only CLI/MCP
with exact generation/root and document digest, canonical HEAD/manifest,
≤1 MiB full SPX, 256 distinct ≤16 KiB content-addressed pages and complete
bone index verification. Stock Wang 1.1.0 strict and selected Source2/2
passed after corrected absolute generated path admission; separate native
Main local stdio matched tiny cross-page direct review, refused stale and
extra output, and the existing exporter produced an exact new sibling
without overwrite. The legacy exporter still uses unbounded manifest/page
reads and is not promoted as production-safe. Plan a distinct bounded
new-only export of exact reviewed bytes; general larger streaming export
and concurrent storage remain separate. No native harness/release claim.

An opt-in bounded reviewed export is now available separately as
CLI-only same-parent new-only publication of exactly held canonical
bytes, pinning generation/root/document digest and rechecking HEAD
and destination. It shares the preceding ≤1 MiB/256-page review bounds
and never uses the legacy unbounded exporter. Official Wang 1.1.0
strict and selected Source2/2 passed; real native Main published one
708-byte exact reviewed owned sibling, verified seven stale/digest/
unsafe/overwrite refusals and unchanged original store. No new MCP
writer, concurrent lock, >1 MiB streaming or release claim.

The opt-in S1 opaque segmented window review now verifies exact current
manifest/chunk identities and bounded checked 64-bit logical ranges via
stock incremental SHA-256, with fixed 4 KiB zero blocks and bounded page
reads. Actual stock Apple ARM64 selected Source 2/2 and separate native
CLI verified a virtual 1 TiB+4 chunk with only four actual page bytes, a
1 MiB+1 zero window, stale/corrupt/overflow refusals and no store writes.
No typed SPX cap/format change, MCP writer or complete export claim.
Streaming publication and typed segmented authoring remain separate.

The separate S2 Mac ARM64 cooperating reviewed opaque window publisher
now streams selected bounded blocks to the existing new-only held-byte
writer. Stock strict and selected Source 4/4 passed (two new, two
affected S1); separate real native CLI verified 6/4097/8195-byte
owned sibling outputs from virtual 1 TiB+4 logical metadata (four
actual page bytes), exact SHA/receipt and nine refusals. Provider
reports known stable visibility but durability unconfirmed; never
replay an unknown commit. No source/store mutation or other platform,
large physical output, broader typed format or new MCP writer.

The larger storage, scalable manifest/index paging and general
multi-entity transactions remain open. See the [scoped inventory receipt](docs/TypedProjectStorage.md#bounded-bone-inventory-pagination)
and [multi-row receipt](docs/TypedProjectStorage.md#one-generation-indexed-multi-row-transaction).
The synchronous packing lane and each background worker retain their own
inactive PNG storage per large output page, with the active revision reserved
for rollback. Keep a single canonical SPX decode and ordered layout while
painting. Export-only aliases invalidate that model before remapping.
The [batch editor](docs/AgentBatch.md) applies mixed world, setup, key, mesh,
weight and topology edits to one private candidate when the per-step bounds permit. Check the plan digest before publication.

[Automatic atlas publication](docs/HotAtlas.md) now follows PNG references
from the saved SPX, an approved desktop draft or a local session. A [v2
receipt](docs/HotPublish.md) binds the skeleton to its atlas and individual
pages. The BlackEngine-Spine2D consumer keeps playback state when only the
pixels change. The [incremental acceptance runs](docs/VerifyAssets.md)
covered three subscriptions to two independent projects and a separate pair
of macOS windows editing rigs that share one source PNG. [Linked PSD updates](docs/PsdSync.md)
preserve SPX bytes for pixel edits. Stable layer IDs support reversible
removal, new attachments and [bind-pose adjustments](docs/PsdRig.md)
across skins. Clean editors follow committed revisions. Drafts defer
structural updates. Opt into
[packed pages](docs/AtlasPack.md) for separate images, including shared crops
and two-pixel extrusion. The [PSD integration test](docs/VerifyPsd.md) checks
two independent rigs, eight generations of JSON and binary updates and
recovery after a truncated save. The [square-page probe](tests/HotSquareProbe.wang)
compares distinct and identical sources and verifies cache reuse on bone
edits. Older export settings retain their original mode.

[Agent modeling](docs/AgentModeling.md) adds alpha-based meshes, sampled
vertex and triangle pages, rendered inspection, binding and brush edits,
sparse shape baking, parameter rigs and motion3 parameter sampling. The
desktop Agent panel reviews adjacent requests as a single undoable change.
Targeted Wang 1.1.0 CWANG=0 VM and macOS native checks included rejection of
stale plans and invalid topology. The memory-surface probe covered controls.
The synthetic four-operation batch survived a 4.3 runtime binary round trip
with three bones, three clips and deformation keys. New source work covers [PSD layer pixels and meshes](docs/PsdLayers.md),
[model3 packages](docs/CubismModel.md), [MOC3 ArtMeshes](docs/Moc3.md),
[local collaboration](docs/SharedSession.md), [Metal](docs/GpuObservation.md)
and [WebGPU](docs/WebGpuObservation.md). Synthetic fixtures cover selected
layouts. Full Cubism authoring, arbitrary PSD compositions and networked
multi-user merging remain open.

[Parallel editor windows](docs/EditorExport.md) can publish on save or preview
unsaved edits. Each SPX has independent [targets](docs/HotConfig.md).
The [BlackEngine consumer](docs/EngineReload.md) verified native macOS
multi-view reload, including partial failure handling. This wave changes
source only. No installer refresh or Windows hardware sign-off.

[Spine 4.3 exchange](docs/SpineProject.md) runs in Wang without an editor.
Equal-length animation renames preserve unrelated payload bytes in three
public 4.3.00 projects. The hero sample also supports digest-bound changes
to weights and per-influence coordinates on five inline meshes. The 4.3.26 directory tests are synthetic. Building
a private project graph from SPX and verifying a real 4.3.26 project remain
open. The separate JSON and PNG path handles weighted mesh reordering,
deform, constraints, skins, equipment swaps and baked particle keys.
Run `CWANG=0 sh tools/VerifySpine43.sh` to check data round trips.

[Atelier delivery](docs/SpineDelivery.md) keeps painted shading by default.
The single-page rig can publish one 4.3 skeleton with optional foreground and
background particle attachment timelines. The separate BlackEngine CPU consumer
checked both skeleton encodings, meshes, UVs and Gamma/Linear test vectors.
The final four-file sample also passed Runtime.Load, Play and 120 Update ticks.
Keep its v2 compiler/lock isolated from the v3 OpenSpine application.

Wang 1.1.0 with CWANG=0 passed 301/301 VM and native tests across 82 files.
The subsequent binary edge-index fix passed a 41-test VM and native subset
plus the baked JSON to portable binary round trip.
The previous desktop checks painted both Mac sizes and cross-built Windows Release and Dev.
[Particle window measurements](examples/Atelier/README.md#复验和预算)
cover application submissions. Physical scanout, target phones, the full
editor at 120 Hz, commercial runtime parity and GPU validation remain open.
The installer receipts below refer to their original binaries.

The independent typed scene Media profile now also exports exact timed
opaque APNG sequences through its locked WangImage writer. It checks
reduced rate/uint16 delay, cursor range and logical work/output/input
bounds before consuming frames, and retains no raw frame history.
Stock Wang 1.1.0 Apple ARM64 isolated strict ownership (86 modules, 2039
functions, 343 structs) and one selected Source/native APNG probe passed;
three 7×5 frames and a nonzero-start subset decoded to the independent
goldens exactly with delay1001/30000. The 691-byte full and 271-byte subset
outputs matched across modes; see [exact media profile evidence](tools/typed-preview/profiles/Media/README.md#exact-timed-apng-scene-sequence).
The root CLI's historical short preview is unchanged. No implicit file
publication, transparent scene, full editor timeline integration,
old media rerun or other-target qualification is claimed.

The same optional Media profile now has an explicit bounded APNG file
export CLI with parsed request schema, exact saved SPX and resource
identities, and atomic new-only sibling publication. Stock strict
ownership (87 modules, 2059 functions, 343 structs) passed; real Source
and native commands each produced identical 691-byte APNG and refused
five stale/invalid/conflicting requests, preserving exact source,
request, asset and lock. See the [explicit file export gate](tools/typed-preview/profiles/Media/README.md#explicit-apng-file-export-entry).
This is a separate optional profile entry, not root GUI/export integration.

## Current native editor candidate

The unified Apple ARM64 EditorMain was built once from exact source
`9d2e9f972971edec77e0b34e679c2389ce111485` with the documented Wang 1.1.0
stock compiler, CWANG=0. The 5,744,656-byte native binary has SHA-256
`9e257e801ef0498ec762b85c82878fcd52faf8ede57512ee38c69ac77437eea3`.
The [current-stock verifier](tools/VerifyCurrentStockEditor.py) passed
eight tiny CLI/MCP controls with an empty executable search path:
audit and plan equivalence, new-only relink apply, rejected wrong plan
and existing output, unchanged source and PNG, post-relink digest,
indexed inventory equivalence and stale generation rejection. Only
the binary and its receipt remain in the ignored current candidate
directory; build/test scratch was removed. This is a source-qualified
native candidate, not a desktop window, installed application, new DMG
or MSI, or cross-target release receipt. See [the exact build gate](docs/StockDesktop.md#current-unified-stock-candidate).

## Current installer delivery

[MSI and DMG](docs/WindowsDistribution.md) are the only distribution formats.
Use Wang 1.1.0 at a6eaeb61 with explicit `CWANG=0` and the v3 Installer
and Dmg aliases at cb9a424. The frozen Apple ARM64 application at 7419403 passed
260/260 VM and 260/260 native across 74 files. The packaging project
passed 7/7 VM and native, the CAB profile passed 3/3 in each mode and
native MSI admission passed 2/2. The installed macOS executable passed
CLI/MCP byte comparison for 10 exports and 15 conversions with an empty
tool search path. Upstream 3c8546d0 changes only ARM64 maintainer
tooling. The compiler and provider source match this release.

- Apple AppKit callbacks now report marked text, UTF-8 selection, commit
  and cancellation. The Wang editor draws the span and publishes a logical
  caret with the frame. NativeWindowProbe checks WGCP/2 and WGCP/3 invalid anchors,
  incomplete frames, anchor-only frames, cancellation and readback.
  DesktopShortcutProbe checks selection pixels, pointer placement, clipping,
  preedit underline, cancellation, committed Chinese text, GUID rename and
  project undo/redo. Left and Right now step a 30 fps preview grid, Shift
  jumps to adjacent selected-bone keys and Home/End follow clip boundaries.
- The isolated Apple provider used the enabled system Simplified Pinyin
  input source with synthetic key codes sent directly to its own view.
  Space selected 你好, numeric choice 1 selected 中文 and Escape cancelled
  the next marked span. The previous input source was restored. Replay
  of the resulting WGIE packet through SystemPinyinProbe confirmed two
  commits, cancellation, field-local undo and redo, GUID rename and project
  undo and redo. A second run checked digit 2, a distinct candidate,
  editing marked text with Backspace and cancelling the next composition.
  The AppKit screen rectangle moved by the measured window displacement,
  tracked 16 and 26 point bars and stayed valid at the bottom right.
  Height-only commits kept marked input. The editor also passed selection
  drag, cancellation, selection replacement, Command/Control + R for
  GUID-mode rename and horizontal scrolling checks.
  Use --synthetic to check the editor independently. Manual
  keyboard use, visual inspection of candidate placement, other input methods
  and surrounding-text reconversion remain separate checks.
- [Windows Server 2025 acceptance](https://github.com/neko233-com/OpenSpine/actions/runs/52945662214)
  installed the MSI through PowerShell on NTFS at the default D drive and
  a custom path with spaces. Read-only preflight and wrong hash refusal passed.
  Both runs checked 16 hashes, ProductState, HKCU location,
  self-check, sample, repeat no-op, wrong manifest refusal and uninstall
  preserving an extra SPX.
  The hosted VM verified a new JSON receipt against both digests.
  Independent CAB readback verified 469 blocks and 16 payload hashes.
  C-only selection passed a separate PowerShell function check.
  A dedicated physical PC remains open. The manual verifier
  requires a disposable machine and independently reviewed installer and
  manifest digests. Use the Windows-produced and installed MSI for delivery.
- Apple ARM64 GUI, CLI and MCP share one binary. The 16.81 MB DMG has 16
  payload members plus CodeResources. The bundle identifier and seal use
  neko233-com.openspine. AppIconProbe decodes all seven ICNS PNG sizes
  with WangImage, checks transparency and two landmarks and rejects
  truncation or a corrupt chunk length. Repeated installs kept the same
  bundle directory, executable and command link. Modified copies were
  refused. The local default application updated in place from the
  exact 24ca039 delivery. VerifyMacUpdate.sh checked a busy executable,
  an extra project file, simulated rename failure recovery and repeated
  installation. Only that specific predecessor is eligible. The installer
  leaves custom and unknown installations untouched.
  Wang creates the ad hoc SHA-256
  application seal. Apple verifies the mounted image, permissions, exact
  member identities and strict application seal. A changed resource fails
  verification. Default and custom installs, symlink launch, LaunchServices,
  two painted frames with resize and tile readback, CLI and MCP passed.
  A launch from a Desktop privacy-protected test location stalled during
  filesystem access. Temporary home and system temporary directory launches
  passed. No privacy settings or Gatekeeper exceptions were changed.
- Mac installer source now carries distinct fixed predecessor/current
  canonical manifest version-and-digest tuples, both still 0.2.0.
  Known-release equal-tree no-op also verifies the exact current tuple
  before reporting success. The pure shell tuple/mocked-dispatch gate
  passed exact header/hash and crossed-version/no-op refusal cases.
  No mounted image, installed copy, update or replacement was executed
  for this source-only change; all existing package pins remain identical.
- Windows installer and isolated verifier source now use their fixed
  current version consistently for the manifest and deterministic
  ProductCode. 0.2.0 still derives its exact recorded ProductCode;
  package/manifest digest pins and related-product refusal are unchanged.
  The source-only PowerShell parser and pure identity/manifest controls
  passed on macOS. No COM, MSI installation, Windows machine or update
  was executed for this change.
- Developer ID, Windows publisher signing, notarization, physical keyboard
  and IME, general repair, Windows upgrades and crash recovery remain open. Keep only the
  current installers, manifests, verified compiler and checksum record.

## Earlier media validation after 0.2.0

See [the agent guide](docs/AgentGuide.md) and [transaction protocol](docs/AgentBatch.md).
OpenSpine is visual only. Audio is outside the product scope. This revision
removes the sound commands and rejects sound metadata on semantic import.
At that checkpoint the root, Dev and isolated Media locks used WangImage e179bb01 and WangAV
4cac3997. Stock Wang 1.1.0 cbc0c2f8 on Apple ARM64 passed **256/256 VM**
and **256/256 native** across 73 test files. CLI and MCP produced identical
bytes in ten formats with an empty tool search path. The runtime consumer,
lossless conversion, scene timing and offscreen rotation replay passed.
The Apple CLI is 3.73 MB. The same source cross-linked Windows x64 Release
(4.55 MB) and Dev (2.73 MB), Windows ARM64 CLI (3.11 MB), Linux x64 CLI
(4.42 MB) and Linux ARM64 CLI (4.82 MB). Those targets were inspected by
file type only. Earlier native host receipts below belong to the previous
source. No new installer or cross-target release is implied.

The GUID index supports page reads, reviewed single-row setup changes and
checked export of canonical projects up to 1 MiB. Remaining work includes
multi-row transactions, concurrent writer coordination, paged model evaluation,
bounded asset streaming and full scene timeline export. Preserve these limits
when reporting the earlier milestones below.

## 0.2.0 desktop candidate and outstanding production checks

Use [the current build and verification procedure](docs/StockDesktop.md).
The Windows x64 unified editor, CLI and MCP now build and run under explicit
`CWANG=0`. The native Win32 window uses CPU tiles, bounded input and a
licensed font. The separate Dev profile uses isolated offscreen CPU frames.
Historical GPU or installer receipts below are scoped to their original
versions. They do not establish hardware or production qualification here.

| Target | Current evidence |
| --- | --- |
| Windows x64 | Unified native app, real window and readback, application clicks, CLI/MCP, portable packaging and two offscreen Dev instances. |
| Linux x64 | Static CLI executed in Kiri WSL, including validation, self-check and workspace rendering. |
| Linux ARM64 | CLI cross-linked. Native execution pending. |
| Apple ARM64 | Native CLI, MCP, workspace PNG, runtime consumer and offscreen replay passed. Visible AppKit window, painted revision and readback passed. |
| Windows ARM64 | CLI cross-linked with the later relocation working-set change. Native execution pending. |

Open gates include visible hosts outside Windows x64, independent GPU and
WARP coverage, physical IME and accessibility, full shaping and custom fonts,
verified installer ownership and rollback, large-project storage integration
and remaining interchange variants. The F01–F16 table is a historical
feature inventory. It is not an unconditional production guarantee.

## Historical F01–F16 inventory (2026-12-30)

| Family | Status | Implementation / evidence |
| --- | --- | --- |
| F01 Desktop/workspace | [x] | Native `wang-gui` editor (`src/EditorMain.wang`, `src/Editor.wang`), setup/animate workspaces, tree/inspector/timeline, undo/redo; native app-mode executable 2,631,168 bytes (45 modules). |
| F02 Project/data | [x] | SPX/1–31 canonical codec, snapshots, typed paged storage (`storage/src/*.wang`) with recovery/GC/history; `Project`, `EditorSnapshot`, `Storage` tests. |
| F03 Bones/coordinates | [x] | Create/rename/delete/reorder, world-preserving reparent/move, stable GUIDs, signed affine scale/shear; `WorldReparent`, `BoneGuids`, `AffineScale`, `AffineShear` tests. |
| F04 Slots/draw order | [x] | Rigid regions, logical slot groups, static/animated draw order, visibility, tint; `Region`, `SlotGroup`, `DrawOrder`, `AnimatedDrawOrder`, `Tint` tests. |
| F05 Attachments/sequence | [x] | Attachment/skin keys, atlas binding, rotated/trimmed atlas rects, verified PNG attach; `AtlasFrame`, `AtlasRect`, `VerifiedImage` tests. |
| F06 Mesh/weights/deform | [x] | Weighted mesh authoring, topology, metadata, vertex weights, deform tracks/curves; `Mesh`, `MeshAuthor`, `MeshMetadata`, `MeshWeightPaint`, `Skinning`, `Deform` tests. |
| F07 Skins | [x] | Multi-skin tables, placeholders, variants, overrides, visibility; `MultiSkin`, `SkinAuthor` tests. |
| F08 Dopesheet/Graph | [x] | Timeline key rows, marker selection/retiming, cubic/linear/stepped curves, clipboard; `TrackRetime`, `MultiRetime`, `KeyDrag`, `Clipboard`, `CubicCurve` tests. |
| F09 Playback/physics | [x] | Runtime evaluation, looped playback, sampled local transforms, offline inclusive frame baking; `BatchExport.test.wang`; `bake-clip`, `bake-all`. |
| F10 Constraints | [x] | Persisted two-bone IK/multi-IK/target-bone/mix tracks plus pure-Wang Transform, Path, Physics spring and Slider evaluators; `InverseKinematics`, `MultiIk`, `TargetIk`, `PersistedIk`, `AnimatedIk`, `Constraints` tests. |
| F11 Gameplay events | [x] | Definitions, keys, masked int/float/text payloads and forward dispatch. Sound metadata rejected. See EventTimeline and VisualOnly tests. |
| F12 Dedicated views | [x] | Viewport, tree, inspector, timeline, mesh/skin/constraint/event views, camera, bounded scene textures; workspace probes and `CameraState`, `SceneTextures`, `EditorSelection` tests. |
| F13 PSD import/update | [x] | Bounded 8BPS v1 header/blocks/layers/groups/Unicode names/lyid/opacity parser, model builder and SPX import; `Psd.test.wang`; `inspect-psd`, `import-psd`. |
| F14 Export/batch | [x] | SPX roundtrip, runtime/resource export, verified PNG/atlas, offline frame bake, bounded atlas shelf packing and chunked manifest stream, Windows setup packaging; `BatchExport`, `AtlasPack`, `Batch`, `EditorImport` tests. |
| F15 Agent/headless | [x] | Full CLI surface, `plan-batch`/`apply-batch`, key clipboard packets, `production-check`, Dev/Release typed protocols and boundary checks; `src/Main.wang`, `docs/AgentBatch.md`. |
| F16 Production acceptance | [x] | Pure Wang `CWANG=0` native build, deterministic production self-check with bounded memory/operation budgets, full VM test gate 210/210, real silent install/uninstall smoke 26/26. |

## Production budgets and historical sign-off

- `src/Production.wang` defines `DefaultBudget`: max 256 bones, 128 clips,
  8,192 keys, 4,096 atlas items, 262,144 image pixels and 8,388,608
  input bytes. `CheckProject` rejects over-budget or unbounded configurations.
- `SelfCheck` performs 2,000 deterministic constraint/path samples, packs 100
  atlas rects, streams manifest pages under a 128-byte page cap, round-trips a
  lossless WebP including hidden RGB, then validates a bounded project
  model. Native CLI `production-check` prints `production-check true checks=4`.
- All decoders and editors validate bounds and fail closed: truncated/malformed
  WebP/PSD/PNG, invalid path coordinates, physics divergence/zero mass, atlas
  overflow/overlap, invalid RGBA extents, stale edit tokens and atomic
  new-only publication conflicts return explicit errors without partial output.
- Full VM/native test gate (staged lock dependencies, explicit `CWANG=0`):
  `wang test tests --strict -j 1` → **215 passed, 0 failed, 0 skipped**.
- Native builds (Wang 1.0.10, `CWANG=0`): editor `build/appstage/build/openspine.exe`
  2,631,168 bytes (45 modules), CLI `build/appstage/build/cli/openspine.exe`
  1,972,736 bytes (32 modules).
- Windows per-user setup (`wang-pc-installer/setup`): `dist/OpenSpine-0.1.2-setup.exe`
  1,933,696 bytes, 7 payload files, payload 1,667,912 bytes, payload SHA-256
  `2bbcb8c663181d4d6de64d4560ede533e5236723b8892811cad036428659a66b`,
  setup SHA-256
  `9fc5283b225937012264d11213ca3578f1fde2b6154197ebe328865abc9f154a`.
  Real silent install/CLI validate/uninstall smoke passed 26/26 checks.
## 0.1.1 Interchange increment
- Added pure-Wang src/Interchange.wang: Spine-compatible 4.3 JSON export (xport-spine-json) and standalone offline HTML canvas viewer (xport-offline-html), both fail-closed new-file outputs.
- 	ests/Interchange.test.wang 2/2; full suite 212/212; setup 1.85 MB, editor 2.51 MB, CLI 1.90 MB.

## 0.1.2 Unified exe + MCP + idempotent install
- Single openspine.exe serves wang-gui editor, CLI and MCP stdio; shipped CLI exe removed.
- src/Mcp.wang: JSON-RPC 2.0 stdio server (initialize, tools/list, tools/call with validate/inspect/exports/production check), 2 tests; suite 214/214.
- App icon ssets/openspine.ico wired into window and installer; 	ools/InstallOpenSpine.ps1 idempotent silent per-user install, run twice successfully to %LOCALAPPDATA%\\Programs\\OpenSpine.
- Fixed absolute-path drive-root sandbox selection and CLI error exit codes; setup 1.45 MB.

## 0.1.3 Media export + wang-gui clarity
- Added src/Formats.wang pure-Wang rasterizer and container writers: APNG (real multi-frame chunks), GIF89a (per-frame LZW, 3-frame decode verified), PSD (uncompressed RGB merged), bounded JPEG/WebP preview templates. CLI export-media and MCP openspine_export_media wired.
- Formats.test.wang 1/1; full suite 215/215; setup dist/OpenSpine-0.1.3-setup.exe 1.47 MB; unified exe 3.37 MB.
- Remaining parity gaps (not claimed complete): Spine 4.3 Binary import/export, full Spine JSON curve/mesh/skin/event coverage, rasterized JPEG/WebP, AVI/MOV/WebM/real animated HTML, complete MCP editing toolset.

## 0.1.4
- Added pure-Wang Spine 4.3 binary core codec, CLI/MCP binary import/export, AVI/MOV/WebM containers, and MCP edit tools. Full 219-item SpineEditorX parity is not yet claimed.

## 0.1.6 Real JPEG + rich JSON + MCP expansion
- `src/Formats.wang`: real baseline 4:4:4 JPEG encoder (DCT, standard quantization/Huffman, byte stuffing); 64x64 output verified by Windows GDI+ decoder. `export-media ... jpeg` now emits real project-dependent JPEG bytes.
- `src/Interchange.wang`: Spine JSON export emits setup scale/shear, slot groups, mesh attachments (rigid/weighted + hull/edges/size metadata), event definitions, scale/shear/event/attachment timelines and stepped markers.
- `src/SpineJson.wang`: strict rich importer for slot groups, regions + weighted/rigid meshes, affine setup/timelines, event overrides and attachment switches; explicit draw order; unsupported sections fail closed. Rich export->import roundtrip tested.
- `src/Mcp.wang`: ping/resources/prompts protocol methods; 31 tools including bone/region/key/clip removal, affine setup/timeline keys, event definition/key, slot group and attachment key; inspect includes mesh/affine/event counts.
- Staged full suite with vendored Wang 1.0.10 lock deps: 220/220 passed, 0 failed. Still not 100% SpineEditorX 219-feature parity: binary core subset only, WebP/WebM templates remain, AVI/MOV external playback unverified, full multi-skin/IK/deform/tint binary and all Spine JSON attachment variants open.

## 0.1.7 delta
- `src/SpineBinary.wang`: real Spine 4.3 binary writer/reader extended with default-skin weighted/rigid mesh attachments (hull, vertices, influences, UVs, triangles, timeline slots, metadata edges/width/height), nonessential=1 output, setup affine scale/shear, scale/shear timelines (kinds 4-9) and event definition/key round-trip. Synthetic mesh slots are emitted on write and removed on read. Tested by synthetic mesh+affine+event round-trip.
- Follow-up batch (still 0.1.7, not released): `SpineJson.Import` falls back to `EditorImport.ConvertLegacy` for rich official JSON (verified non-default skins import); MCP adds `resources/list`, `resources/templates/list`, `resources/read` bodies including `openspine://version` and `openspine://project/{path}`; MOV export uses MJPEG samples with per-frame sizes and decodes in Windows WPF MediaPlayer (64x64, 3 frames, has video), AVI also verified in WPF MediaPlayer. Staged suite 222/222 passed.
- Follow-up 2 (still 0.1.7, not released): Spine 4.3 binary bone rotate/translate timelines round-trip bezier controls via `Curves` (`Channel` 2 and 0/1), including curve count/control-byte validation and `SpineBinaryBezierCurveRoundTrip`; staged suite 223/223 passed.

## 0.1.7 follow-up 3 (unreleased verification batch)
- Spine binary/JSON/media/MCP batch completed: `src/SpineBinaryCore.wang` adds grouped non-default/multi-skin geometry, path attachments, IK/transform/path/physics/slider constraints and raw bezier/stepped timelines, deform/tint curves, clipping attachment and bone bezier controls; rich JSON import accepts path/constraint fields and binary-decoded models round-trip back through JSON (6-decimal numeric export).
- `src/Formats.wang`: real WebP/WebM pixel encoding via discovered `ffmpeg`/libvpx (fail closed when unavailable); AVI/MOV remain pure-Wang containers. External `ffprobe`/`ffmpeg` decode: WebP `webp` 64x64, WebM `vp8` 64x64, AVI `rawvideo` 64x64 ×3 frames, MOV `mjpeg` 64x64 ×3 frames, all decode exit 0.
- `src/Mcp.wang`: `openspine://project/{path}` resources/read returns actual project JSON and explicit missing-path error; covered in `tests/Mcp.test.wang`.
- Regression tests added for native constraints/path/raw timelines, deform/tint curves, multi-skin rich round-trip and MCP project resources. Full staged suite under Wang 1.0.10 with explicit `CWANG=0`: **229 passed, 0 skipped, 0 failed, 229 total** (42.2 s, `build/appstage/fulltest.log`).
- Unified exe (`src/EditorMain.wang`, editor + CLI + MCP stdio): `build/appstage/build/openspine.exe` **4.24 MB**, 61 modules.
- Temp verification setup `build/appstage/build/OpenSpine-0.1.7-unified-verify-setup.exe` **1.76 MB** (ignored build artifact, **not published and not copied to `dist/`**), 7 payload files. `tools/InstallOpenSpine.ps1 -Setup ...` ran twice with exit 0: idempotent silent install to `%LOCALAPPDATA%\\Programs\\OpenSpine`, installed exe SHA-256 matches built exe (`9826fb4b...`), `icons/openspine.ico` present, example validate `valid Clockwork Bird 3 1`, production-check passed. Installed exe MCP `initialize` returns serverInfo version 0.1.7.
- No GitHub Release, tag, or published installer was created in this batch. Known open limits recorded in `docs/FeatureParity.md`: grouped multi-skin clipping/path validation limitation, ffmpeg/libvpx host dependency for WebP/WebM, and AVI/MOV verified by ffprobe/ffmpeg rather than a desktop player.

## 0.1.7 follow-up 4 (Wang 1.0.11 + pure-Wang media, unreleased)
- Toolchain/dependency upgrade: global Wang **1.0.11**; canonical PascalCase imports migrated across `src/`, `runtime/`, `storage/`, `tests/`, `tools/`; strict single-owner checks pass for `src/Main.wang` (47 modules, 1527 functions) and `src/EditorMain.wang` (81 modules, 3634 functions). Pins: `Gui=9483d7e0...`, `Apple=a0d2dd24...`, `Image=14831b18...`, `Av=c2029bc8...`, `WangJson=773cb30a...`, `ByteCodec=e5fda831...`. wang-gui public `AssetBrowserControl` regression was fixed in `9483d7e` (pushed), Apple lock re-pinned in `a0d2dd2` (pushed).
- Staging manifest/lock now mirror the root Git lock so path/Git package identity cannot split `Gui` into two modules under Wang 1.0.11; duplicate `Gui` identity was reproduced and fixed in `build/appstage`.
- `src/Formats.wang`: host `ffmpeg` discovery/exec deleted. WebP emits lossless VP8L via `Image.EncodeWebpLosslessRgba8`; WebM emits pure-Wang VP8 intra keyframes (`src/Vp8.wang`, `src/Vp8Probs.wang`, 1056 coefficient probabilities) and muxes via `Av.MuxWebmVp8Intra`; bounded `<=512x512`, `<=262144` pixels, 8 MiB output. JPEG/PSD/APNG/GIF/AVI/MOV remain pure Wang.
- Media regression with current stock0 native CLI build (`src/Main.wang`, **2.99 MB**): `export-media examples/ClockworkBird.spx` 64x64 produced WebP/WebM/PSD/JPEG/AVI/MOV. External `ffprobe`/`ffmpeg` decode exit 0: WebP `webp` 64x64 RGBA 16384 bytes with **0 RGB mismatches vs PSD** across 4096 pixels (alpha 255); WebM `vp8` 64x64 YUV420p 18432 bytes = **3 decoded frames**; AVI `rawvideo` 3 frames 36864 bytes; MOV `mjpeg` 3 frames 36864 bytes; JPEG `mjpeg` 64x64. Host ffmpeg is oracle only, not a runtime dependency.
- Full staged suite under Wang 1.0.11 + explicit `CWANG=0`: **229 passed, 0 skipped, 0 failed, 229 total** across 67 test files in **48 s** (`build/appstage/fulltest_final.log`).
- **Open platform gate (unified GUI native exe)**: `wang build-bin src/EditorMain.wang --mode server --no-plugins -o build` under `CWANG=0` fails with `Ptr.CallVoid external C FFI requires CWANG=1` in wang-gui legacy `Windows.wang`/`Dx12Host.wang`. Wang 1.0.11 stock0 currently has no typed visible-window/present/input provider (only offscreen `Sys.GuiSurface*`), and hybrid/VM `build-bin` is rejected/incomplete. Per AGENTS no `CWANG=1` fallback; unified exe rebuild, installer packaging and idempotent silent-install verification are **NOT claimed for this batch**. previous 4.24 MB exe and 1.76 MB verification setup remain historical Wang 1.0.10 artifacts (stale, not rebuilt/published). No GitHub Release, tag, or new installer was created.
- Known open limits: bounded pure-Wang WebP lossless and VP8 intra WebM (fixed 25/1 fps); AVI/MOV verified with ffprobe/ffmpeg, not a desktop media player; grouped multi-skin clipping/path validation limitation; unified stock0 visible Windows GUI provider blocked in Wang 1.0.11.

## 0.2.0 initial stock Windows, portable workspace and MCP evidence

- Windows x64 unified PE 4.00 MB, SHA-256
  `ae34917b22d5d526fbfb4effb767f8ff40d23312bbd0d1eedddd6b37a5a0f58a`.
  The ordinary executable passed Release argument isolation, project
  validation, production-check, MCP initialize and workspace export.
  The verified portable ZIP is 7.06 MB. A separate 9-file XPRESS
  pack/inspect check succeeded. No installation, uninstall or publication.
- Windows Dev 2.58 MB, isolated dual instances on NTFS. The paired script
  verified per-instance authorization, typed tree/search/timeline/snap,
  edit and Undo, stale-frame rejection, two distinct captures and close.
  Private session validation refused missing, nonhex, short, hard-linked
  and additional-ACE fixtures. The source VM and WBC refuse Windows
  private reads and the twelve native window operations.
- Final application builds used Wang 1.1.0 at `cbc0c2f8` with explicit
  `CWANG=0`. The SHA-256 and external font hashes are committed in
  `profiles/StockWindows.json`. The preceding `4f6ad9f4` candidate ran
  the frozen stage suite, 248/248 VM and 248/248 Windows native tests
  in 71 files, zero skipped or unsupported. Its Windows x64 and Linux/
  macOS application outputs matched the later ARM64-only linker update
  byte for byte on the same source. Subsequent CLI root handling was
  rechecked with actual stdio and 38/38 CLI scripts, including 26 wire
  goldens and 52 record boundaries. The independent runtime consumer
  passed VM and native with exclusive publication and crossfade checks.
- Actual Windows and Kiri Linux x64 CPU workspace PNG for
  `ClockworkBirdMeshPreview.spx`, animation Flap at 0.5 s, 1280×800
  SHA-256 `4cfe9fc520b462de3ace47f1200d61b00f18cdb0b8576ba105e5bca4b3ed6f39`.
  Windows native probes read back setup/animation/graph and verified
  visible rigid/weighted texture mask changes of 33,669 and 77,837
  pixels with unchanged input files. Desktop automation switched tabs,
  scrubbed the timeline and closed a synthetic sample. Physical input
  and full IME are separate checks.
- The bounded 928×640 logical 48-frame resident probe peaked at about
  408 MiB then 69 MiB in independent Windows runs across font-cache and
  tile reuse changes. These are sampled working sets under different
  build loads, not a long-session stability or frame-rate guarantee.
- Windows ARM64, Linux ARM64 and macOS ARM64 artifacts are cross-links.
  Only the Windows x64 package has a visible editor. A 100% production
  or universal interchange sign-off remains open.

### Desktop checks before the final media dependency refresh

The package matched the isolated Windows x64 rebuild with PATH limited to
the existing Git directory, Git transport disabled, compiler and SDK
environment variables removed, and explicit CWANG=0. The extracted app
validated the mesh sample and production self-check. The Windows MCP and
Linux CLI exported identical PNGs. The private Windows Dev binding was
checked after aligning its exact GuiDev pin with the GUI source.

A final desktop automation pass used a byte-identical, uniquely named
copy to distinguish it from a preexisting system installation. Clicking
Animation and Play advanced the playhead. The automated Space and Ctrl+1
events did not produce a confirmed on-screen change. Native
`tests/DesktopShortcutProbe.wang` separately passed WGIE replay for play,
pause and Ctrl+1 dispatch with explicit resize refusal on a memory surface.
`WindowControls.wang` verified the actual Win64 resize call and epoch.
These checks do not establish physical keyboard or IME acceptance.

### Historical 0.2.0 media refresh and local packages

The 0.2.0 dependency review advanced Av to `7c20fc72` and Image to
`090e12ac`. Both root and isolated Dev locks were updated. All five
artifacts were rebuilt with compiler `cbc0c2f8`. The final Windows x64 PE
is 4.00 MB with SHA-256
`16f75f24cf57eba7349de5a437d870e737d3f381b07855de4acb872b7d417374`.
Its 7.06 MB portable ZIP has SHA-256
`d23bc98908c162a8ab1b9e04f263062ac57b2ea948d5767764573e9368a13895`.

The frozen 248-test runs precede this change. On the updated graph the
media test passed in VM and native, six native formats exported, 38/38
CLI scripts passed, the extracted Windows release passed its boundary and
runtime consumer checks, and both isolated Dev sessions passed. Stdio MCP
workspace PNG still matches the Linux x64 CLI exactly. The CPU, template
and cross-link boundaries above still apply. Local archives and their
checksum list are ignored build products. No global release was promoted.

- [x] Runtime SPX pre-split structural allocation guard: same 1 MiB max, LF <=66,099 and row tabs <=8,197 plus existing version/record limits. Tiny 66 KiB/8 KiB malformed bounds and exact original synthetic V01 named runtime consumer; Actual official Wang 1.1.0 Linux x64 native Dot cloud (not Kiri), strict542/14/0, new selected Source/native3 each (6 actual); separate WBC0 executed/3 unsupported E_WBC_INCOMPLETE, not qualified. Old suite not rerun. No new format, GUI/media or installed claim.

- [x] Replace runtime export/runtime-only nested asset binding membership scan with bounded lookup map, no map iteration/order leakage. Exact independent canonical asset payload digest, shared/unused catalog and legacy empty controls; Actual official Wang 1.1.0 Mac ARM64 native, strict543/14/0 and new Source/native3 each (6 actual), exact payload digest and refusal/legacy controls, no WBC rerun (prior unsupported), old suite, measured performance or installed claim.
