"""Synthetic native SPX/7 CLI and framebuffer gate, no external assets."""
from __future__ import annotations

import argparse
from pathlib import Path
import struct
import subprocess
from NativeProbeCommand import probe_command
import tempfile
from VerifyGlassFrames import pixels

ROOT = Path(__file__).resolve().parent.parent


def source_text():
    def hx(n):
        return struct.pack(">d", n).hex()
    def row(*values):
        return "\t".join(str(x) for x in values)
    rows = [
        row("SPX", 3), row("project", "Synthetic draw order"),
        row("bone", "Root", -1, hx(0), hx(0), hx(0), hx(10)),
        row("region", "Region", "Region", 0, "Art/Region.png",
            hx(0), hx(0), hx(0), hx(40), hx(40)),
        row("mesh", "Mesh", "Mesh", "Art/Mesh.png"),
    ]
    for x, y, u, v in [(-20, 20, 0, 0), (20, 20, 1, 0), (20, -20, 1, 1), (-20, -20, 0, 1)]:
        rows.append(row("vertex", hx(u), hx(v), 0, hx(x), hx(y), 1000000))
    rows += [row("triangle", 0, 1, 2), row("triangle", 0, 2, 3), "end"]
    return "\n".join(rows) + "\n"


def run(binary, *args, success=True):
    result = subprocess.run(probe_command(binary, *args), cwd=ROOT,
                            text=True, capture_output=True, timeout=30)
    if (result.returncode == 0) != success:
        raise AssertionError(result.stdout + result.stderr)
    return result.stdout


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("core", type=Path)
    p.add_argument("--ui", type=Path)
    args = p.parse_args()
    core = args.core.resolve()
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="draw-order-", dir=build) as temp:
        directory = Path(temp).relative_to(ROOT)
        source = directory / "Source.spx"
        result = directory / "Ordered.spx"
        reset = directory / "Reset.spx"
        original = source_text().encode()
        source.write_bytes(original)
        assert run(core, "inspect-draw-order", source).strip() == "0\tRegion\n1\tMesh"
        run(core, "move-draw-order", source, result, "Region", "later")
        encoded = result.read_bytes()
        assert encoded.startswith(b"SPX\t7\n") and encoded.endswith(b"draw-order\tMesh\ndraw-order\tRegion\nend\n")
        assert run(core, "inspect-draw-order", result).strip() == "0\tMesh\n1\tRegion"
        for permutation in [("Mesh",), ("Mesh", "Mesh"), ("Missing", "Region")]:
            run(core, "set-draw-order", source, result, *permutation, success=False)
            assert result.read_bytes() == encoded
        run(core, "reset-draw-order", result, reset)
        assert reset.read_bytes() == original
        assert source.read_bytes() == original
        print("native CLI permutation, negative preservation, source bytes and reset passed")
        if args.ui:
            frames = [directory / name for name in ("Before.bmp", "After.bmp", "Undo.bmp")]
            print(run(args.ui.resolve(), source, *frames).strip())
            a, b, undo = map(pixels, frames)
            lower = bytes.fromhex("704659") # BGR for unselected mesh
            upper = bytes.fromhex("5E663B") # BGR for selected region
            changed = [(x, y) for y in range(140, 710) for x in range(10, 900)
                       if a(x, y) == lower and b(x, y) == upper]
            assert len(changed) > 1000, f"Expected native overlap color transition, got {len(changed)}"
            assert all(undo(x, y) == lower for x, y in changed)
            assert source.read_bytes() == original
            print(f"Actual {len(changed)} overlapping fill pixels changed mesh→region; exact Undo restored all, source unchanged")


if __name__ == "__main__":
    main()
