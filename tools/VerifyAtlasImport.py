"""Native explicit selected binding of conventional .atlas text; synthetic assets only."""
from __future__ import annotations
import argparse
from pathlib import Path
import tempfile
from VerifyAtlasRect import png, fixture, COLORS
from VerifyDrawOrder import ROOT, run
from VerifyGlassFrames import pixels

TEXT = """Atlas.png
size: 32,16
format: RGBA8888
filter: Linear,Linear
repeat: none
pma: false
Left
  bounds: 0,0,16,16
  offsets: 0,0,16,16
  rotate: false
  index: -1
Right
  xy: 16,0
  size: 16,16
  orig: 16,16
  offset: 0,0

Other.png
size: 20,20
pma: true
Other
  bounds: 0,0,8,10
  rotate: 90
  offsets: 1,2,12,14
"""


def main():
    p = argparse.ArgumentParser()
    p.add_argument("core", type=Path)
    p.add_argument("--ui", type=Path)
    args = p.parse_args()
    core = args.core.resolve()
    (ROOT / "build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="atlas-import-", dir=ROOT / "build") as temp:
        f = Path(temp).relative_to(ROOT)
        (f / "Art").mkdir()
        atlas, image = f / "Art/Sheet.atlas", f / "Art/Atlas.png"
        original_atlas = TEXT.replace("\n", "\r\n").encode()
        atlas.write_bytes(original_atlas)
        image.write_bytes(png())
        source, original, output, expected = [f / name for name in ("Source.spx", "Original.spx", "Bound.spx", "Expected.spx")]
        source.write_bytes(fixture().replace(b"Art/Atlas.png", b"Art/Unpacked.png"))
        original.write_bytes(fixture())
        original_bytes = source.read_bytes()
        inventory = run(core, "inspect-atlas", atlas)
        assert "region\tAtlas.png\tLeft\t0\t0\t16\t16\t" in inventory
        assert "region\tAtlas.png\tRight\t16\t0\t16\t16\t" in inventory
        assert "premultiplied alpha" in inventory and "rotated region;trimmed region" in inventory
        run(core, "bind-atlas-region", source, output, "Art/Sheet.atlas", "Region", "Left")
        run(core, "bind-atlas-region", output, output, "Art/Sheet.atlas", "Mesh", "Right")
        run(core, "set-atlas-rect", original, expected, "Region", 0, 0, 16, 16)
        run(core, "set-atlas-rect", expected, expected, "Mesh", 16, 0, 16, 16)
        expected_bytes = expected.read_bytes()
        assert output.read_bytes() == expected_bytes
        for region in ("Other", "Unknown"):
            run(core, "bind-atlas-region", source, output, "Art/Sheet.atlas", "Region", region, success=False)
            assert output.read_bytes() == expected_bytes
        run(core, "bind-atlas-region", source, output, "../Sheet.atlas", "Region", "Left", success=False)
        for text in [TEXT.replace("Other\n", "Left\n"), TEXT.replace("size: 32,16", "size: 64,16"),
                     TEXT.replace("rotate: false", "rotate: true"), TEXT.replace("offsets: 0,0,16,16", "offsets: 1,0,17,16")]:
            alternate = f / "Art/Alternate.atlas"
            alternate.write_text(text)
            run(core, "bind-atlas-region", source, output, "Art/Alternate.atlas", "Region", "Left", success=False)
            assert output.read_bytes() == expected_bytes
        assert source.read_bytes() == original_bytes and atlas.read_bytes() == original_atlas and image.read_bytes() == png()
        print("native exact atlas→SPX/8 bind; CRLF source, PNG, existing output unchanged; missing/ambiguous/rotated/trimmed/PMA/traversal/dimension mismatch rejected")
        if args.ui:
            invalid = f / "Invalid.spx"
            invalid.write_bytes(expected_bytes.replace(b"atlas-rect\tRegion\t0\t0", b"atlas-rect\tRegion\t40\t0"))
            frames = [f / "Region.bmp", f / "Mesh.bmp"]
            print(run(args.ui.resolve(), output, invalid, *frames).strip())
            for index, frame in enumerate(frames):
                sample = pixels(frame)
                counts = [0] * 4
                lookup = {bytes(c[::-1]): i for i, c in enumerate(COLORS)}
                for y in range(120, 710):
                    for x in range(10, 900):
                        i = lookup.get(sample(x, y))
                        if i is not None: counts[i] += 1
                assert min(counts[index * 2:index * 2 + 2]) > 500
                assert sum(counts[(1 - index) * 2:(1 - index) * 2 + 2]) == 0
                print(frame.name, counts, "actual native imported atlas crop")
            assert output.read_bytes() == expected_bytes


if __name__ == "__main__":
    main()
