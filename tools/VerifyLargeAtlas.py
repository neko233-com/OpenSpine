"""A <64KiB compressed synthetic 2048x1100 texture, real selected GPU crops."""
from __future__ import annotations
import argparse
import binascii
import struct
import tempfile
import zlib
from pathlib import Path
from VerifyDrawOrder import ROOT, run
from VerifyAtlasRect import COLORS, fixture
from VerifyGlassFrames import pixels

WIDTH, HEIGHT = 2048, 1100


def png():
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", binascii.crc32(tag + data) & 0xffffffff)
    def row(y):
        return b"\0" + bytes((*COLORS[y], 255)) * (WIDTH // 2) + bytes((*COLORS[y + 2], 255)) * (WIDTH // 2)
    raw = row(0) * (HEIGHT // 2) + row(1) * (HEIGHT // 2)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("core", type=Path)
    p.add_argument("--ui", type=Path)
    args = p.parse_args()
    core = args.core.resolve()
    (ROOT / "build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="large-atlas-", dir=ROOT / "build") as temp:
        f = Path(temp).relative_to(ROOT)
        (f / "Art").mkdir()
        atlas = f / "Art/Sheet.atlas"
        image = f / "Art/Atlas.png"
        raw = png()
        assert len(raw) < 65536
        image.write_bytes(raw)
        metadata = f"Atlas.png\nsize: {WIDTH},{HEIGHT}\nfilter: Linear,Linear\npma: false\nLeft\nbounds: 0,0,{WIDTH//2},{HEIGHT}\nRight\nbounds: {WIDTH//2},0,{WIDTH//2},{HEIGHT}\n"
        atlas.write_text(metadata)
        source, result, invalid = [f / n for n in ("Source.spx", "Bound.spx", "Invalid.spx")]
        source.write_bytes(fixture())
        assert "page exceeds preview limit" not in run(core, "inspect-atlas", atlas)
        run(core, "bind-atlas-region", source, result, "Art/Sheet.atlas", "Region", "Left")
        run(core, "bind-atlas-region", result, result, "Art/Sheet.atlas", "Mesh", "Right")
        before = result.read_bytes()
        run(core, "set-atlas-rect", result, result, "Region", WIDTH - 1, 0, 2, HEIGHT, success=False)
        assert result.read_bytes() == before and image.read_bytes() == raw and source.read_bytes() == fixture()
        print(f"Compressed {len(raw)} bytes, bounded decoded RGBA {WIDTH*HEIGHT*4} bytes, actual 1024+ crop accepted")
        if args.ui:
            invalid.write_bytes(before.replace(b"atlas-rect\tRegion\t0\t0", b"atlas-rect\tRegion\t2048\t0"))
            frames = [f / "Region.bmp", f / "Mesh.bmp"]
            print(run(args.ui.resolve(), result, invalid, *frames).strip())
            for index, frame in enumerate(frames):
                sample = pixels(frame)
                counts = [0] * 4
                lookup = {bytes(c[::-1]): i for i, c in enumerate(COLORS)}
                for y in range(120, 710):
                    for x in range(10, 900):
                        i = lookup.get(sample(x, y))
                        if i is not None: counts[i] += 1
                assert min(counts[index * 2:index * 2 + 2]) > 500
                assert sum(counts[(1-index)*2:(1-index)*2+2]) == 0
                print(frame.name, counts, "actual larger native sampled PNG crop")
            assert result.read_bytes() == before and image.read_bytes() == raw


if __name__ == "__main__":
    main()
