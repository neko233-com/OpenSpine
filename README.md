# OpenSpine

A native Wang 2D skeletal animation editor and agent-friendly CLI. The first local
milestone is an original, editable skeletal project model, not an importer for
Spine's proprietary projects. No third-party art is bundled.

[简体中文](README-CN.md) · [Development plan](PLAN.md) · [SPX format](docs/SPX.md)

## Core CLI

Use a Wang compiler that supports the current project sources (tested with
Wang 1.0.9, macOS arm64):

```sh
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

## Development and evidence

```sh
wang test tests/Project.test.wang --strict -j 1
wang test tests/Project.test.wang --strict --native -j 1
```

Both modes passed 8/8 (native 0 unsupported); native CLI creation, validation,
pose evaluation and byte-identical roundtrip passed, plus missing file and
unknown clip exit failures. These are local macOS arm64 receipts, not a
cross-platform or production certification. See PLAN for outstanding editor,
skin/mesh, animation and platform functionality.
