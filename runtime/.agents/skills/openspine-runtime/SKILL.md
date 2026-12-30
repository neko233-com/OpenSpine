---
name: openspine-runtime
description: Consume or verify OpenSpine's bounded, headless Wang CPU runtime, runtime export and matching resource manifest.
---
Use the exact `runtime/wang.toml` package and a lock-pinned typed Git subpackage
dependency with canonical key `OpenSpineRuntime`; retain the distribution name
`openspine_runtime`. Require exact Wang 1.0.11 (`v1.0.11`) per the adjacent
`wang-toolchain.toml` and verify the compiler target receipt before running.
Consult `runtime/README.md` and `runtime/src/Runtime.wang` for exact APIs.
Load only an SPXRBIN1 byte envelope (76-byte header, <=1 MiB canonical payload)
via the host's bounded binary read. Call `Parse`, check `Ok/Error`, compare
`PayloadSha256` to a matching resource manifest, then use `Sample` and
`EventsBetween` with explicit clip/time/skin. `Blend` accepts two checked absolute times and 0..1 factor; local pose/deform/tint blend, discrete slot/order switch at 0.5. Host owns event routing and clocks. Never fabricate a rig or mutate
its internal model. Resolve only validated relative paths inside the intended
resource root, validate image contents/dimensions and each crop, then submit
ordered triangle-list XY/UV and straight RGBA tint exactly once. No GUI, GPU,
texture decoder, network resolver, interpolation outside the supported subset,
or automatic copying is provided.
For a source project use explicit `export-runtime INPUT.spx NEW.spxr` and
`export-resources INPUT.spx NEW.json`; do not overwrite, silently discard
unsupported source data, or claim pair atomicity. The derivative deliberately
strips author-only metadata; original remains unchanged.
Run the tiny independent package consumer verifier with exact compiler and
optionally reviewed public runtime commit; never repeat full editor regressions
during incremental development. Use synthetic assets and clean owned scratch.
