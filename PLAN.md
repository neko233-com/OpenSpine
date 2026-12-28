# OpenSpine development plan

Original Wang project. Reference repository OpenSpineEditor under the specified
owners was not accessible in the initial inventory; no proprietary code, format
or art was copied. The original SPX schema is intentionally independent.

## Stage 1: core model and CLI
- [x] Versioned deterministic, bounded SPX/1 codec with strict validation.
- [x] Parent-first skeletal hierarchy, bind pose and world transform evaluation.
- [x] Time-constrained clips, absolute local transform keys and linear interpolation.
- [x] Atomic validated save and bounded load.
- [x] Native CLI create/validate/evaluate/roundtrip and original sample.
- [x] Wang 1.0.9 strict VM/native core tests (9/9 each; native no unsupported).
- [x] Native CLI sample creation, pose fixture, byte-identical roundtrip and negative exits.
- [x] Transactional CLI new/inspect/bone/clip/key editing and safe deletion, bounded core undo/redo.
- [x] Edit VM/native 6/6 each and actual native editing plus failure preserves destination bytes.

## Stage 2: editor
- [x] Native wang-gui editor integrated against exact locked revision 3678d65.
- [x] Strict editor/probe checks, state VM/native 3/3 each, macOS M4 OpenGL 1120×760 actual window and readback.
- [x] Setup/animation modes, selection, transform editing, playback, timeline and key insertion/update (registered controls invoked programmatically).
- [x] Explicit save/reload and change tracking (native registered-control probe).
- [x] Editor bounded snapshot undo/redo, state VM/native 5/5 and actual native registered control probe including branched edits, save, reload.
- [ ] Physical input acceptance.
- [ ] Mouse-driven bone/handle creation, deletion, reparent, direct manipulation.

## Stage 3: complete animation authoring
- [x] Original versioned SPX/2 rigid region slots and stable per-slot IDs, bounded relative asset references, persisted evaluated corners and CLI editing.
- [x] Region VM/native 4/4 each; actual native CLI byte-identical roundtrip, traversal rejection, and SPX/1 restoration.
- [x] SPX/2 region editor selection, metadata, transactional property changes, undo/redo and animated solid-color GPU preview; state VM/native 6/6 and registered native window probe.
- [ ] Project-wide asset GUIDs, draw order and texture/atlas pipeline.
- [x] Bounded CPU rigid attachments and weighted mesh world positions, VM/native 7/7 each.
- [x] Bounded analytic rigid two-bone IK solver, VM/native 8/8 each.
- [x] SPX/3 bounded weighted mesh slots with canonical normalized weights, UV, topology, stable IDs and native CLI creation/inspect/evaluation.
- [x] Frozen compiler impacted Project/Edit/Region/Mesh/Skinning tests 33/33 VM and 33/33 native; native CLI sample roundtrip and failure preserves exact destination.
- [x] Standalone checked pre-evaluated mesh viewport transform; expanded Mesh VM/native 8/8.
- [x] SPX/3 actual CPU-weighted mesh preview, mesh selection and read-only inspector; state VM/native 7/7, native macOS setup/animated frame probe, region probe regression.
- [ ] Sprite textures, mesh and skin editor authoring, clipping and persisted/editor/playback IK constraints.
- [ ] Stepped/cubic curves, events, animation blending, root motion and richer timeline.
- [ ] Versioned export/runtime reader and agent batch inspection/edit workflow.
- [ ] Windows and Linux native gates, macOS editor interaction acceptance.
- [ ] Large-project performance and memory budgets, failure handling, production sign-off.
