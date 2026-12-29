"""Original tiny atlas, native CLI cropping, and actual rigid/mesh readback."""
from __future__ import annotations
import argparse
import binascii
from collections import Counter
from pathlib import Path
import struct
import tempfile
import zlib
from VerifyDrawOrder import ROOT, run, source_text
from VerifyGlassFrames import pixels

COLORS = ((255, 20, 147), (20, 252, 31), (245, 220, 1), (20, 173, 255))


def png():
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", binascii.crc32(tag + data) & 0xffffffff)
    raw = b"".join(b"\0" + bytes(c for x in range(32) for c in (*COLORS[(x // 16) * 2 + y // 8], 255)) for y in range(16))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 32, 16, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def fixture():
    def hx(x):
        return struct.pack(">d", x).hex()
    lines = []
    for row in source_text().splitlines():
        items = row.split("\t")
        if items[0] == "region":
            items[4] = "Art/Atlas.png"
            items[5] = hx(-40)
        elif items[0] == "mesh":
            items[3] = "Art/Atlas.png"
        elif items[0] == "vertex":
            items[4] = hx(struct.unpack(">d", bytes.fromhex(items[4]))[0] + 40)
        lines.append("\t".join(items))
    return ("\n".join(lines) + "\n").encode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("core", type=Path)
    p.add_argument("--ui", type=Path)
    args = p.parse_args()
    core = args.core.resolve()
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="atlas-rect-", dir=build) as temp:
        folder = Path(temp).relative_to(ROOT)
        (folder / "Art").mkdir()
        image = folder / "Art/Atlas.png"
        atlas = png()
        image.write_bytes(atlas)
        source = folder / "Source.spx"
        source.write_bytes(fixture())
        one, two, reset, invalid = [folder / name for name in ("One.spx", "Two.spx", "Reset.spx", "Invalid.spx")]
        run(core, "set-atlas-rect", source, one, "Region", 0, 0, 16, 16)
        run(core, "set-atlas-rect", one, two, "Mesh", 16, 0, 16, 16)
        expected = two.read_bytes()
        assert expected.startswith(b"SPX\t8\n")
        assert run(core, "inspect-atlas-rects", two).strip() == "Region\t0\t0\t16\t16\nMesh\t16\t0\t16\t16"
        for rect in [(31, 0, 2, 16), (-1, 0, 1, 1), ("01", 0, 1, 1), (0, 15, 8, 2)]:
            run(core, "set-atlas-rect", two, two, "Region", *rect, success=False)
            assert two.read_bytes() == expected
        run(core, "remove-atlas-rect", two, reset, "Mesh")
        run(core, "remove-atlas-rect", reset, reset, "Region")
        assert reset.read_bytes() == source.read_bytes() == fixture()
        assert image.read_bytes() == atlas
        print("native atlas CLI actual PNG bound rejection, exact source/reset and destination unchanged")
        if args.ui:
            # Structurally valid crop in the model, incompatible with actual image.
            invalid.write_bytes(expected.replace(b"atlas-rect\tRegion\t0\t0", b"atlas-rect\tRegion\t40\t0"))
            frames = [folder / "Region.bmp", folder / "Mesh.bmp"]
            print(run(args.ui.resolve(), two, invalid, *frames).strip())
            for index, path in enumerate(frames):
                sample = pixels(path)
                palette = {bytes(c[::-1]): i for i, c in enumerate(COLORS)}
                counts = Counter(palette[pixel] for y in range(120, 710) for x in range(10, 900) if (pixel := sample(x, y)) in palette)
                assert all(counts[c] > 500 for c in (index * 2, index * 2 + 1)), counts
                assert all(counts[c] == 0 for c in ((1 - index) * 2, (1 - index) * 2 + 1)), counts
                print(path.name, dict(counts), "only expected atlas half")
            assert source.read_bytes() == fixture() and two.read_bytes() == expected and image.read_bytes() == atlas


if __name__ == "__main__":
    main()
