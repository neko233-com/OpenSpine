"""Same-dimension low/high-entropy synthetic 2048×1100 actual GPU crops."""
from __future__ import annotations
import argparse
import binascii
import struct
import tempfile
import random
import zlib
from pathlib import Path
from VerifyDrawOrder import ROOT, run
from VerifyAtlasRect import COLORS, fixture
from VerifyGlassFrames import pixels

WIDTH, HEIGHT = 2048, 1100


def png(large=False):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", binascii.crc32(tag + data) & 0xffffffff)
    def row(y):
        return b"\0" + bytes((*COLORS[y], 255)) * (WIDTH // 2) + bytes((*COLORS[y + 2], 255)) * (WIDTH // 2)
    if large:
        # Same dimensions and bottom palette, deterministic opaque dark
        # high-entropy top rows push encoded bytes just above one MiB.
        noise_rows=240
        rng=random.Random(629)
        rgb=bytes(v & 127 for v in rng.randbytes(WIDTH*noise_rows*3))
        rgba=bytearray(WIDTH*noise_rows*4)
        rgba[0::4]=rgb[0::3];rgba[1::4]=rgb[1::3];rgba[2::4]=rgb[2::3]
        rgba[3::4]=b"\xff"*(WIDTH*noise_rows)
        stride=WIDTH*4
        raw=b"".join(b"\0"+rgba[y*stride:(y+1)*stride] for y in range(noise_rows))+row(0)*(HEIGHT//2-noise_rows)+row(1)*(HEIGHT//2)
    else:
        raw = row(0) * (HEIGHT // 2) + row(1) * (HEIGHT // 2)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("core", type=Path)
    p.add_argument("--ui", type=Path)
    p.add_argument("--encoded-large",action="store_true")
    p.add_argument("--legacy-core",type=Path)
    args = p.parse_args()
    core = args.core.resolve()
    (ROOT / "build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="large-atlas-", dir=ROOT / "build") as temp:
        f = Path(temp).relative_to(ROOT)
        (f / "Art").mkdir()
        atlas = f / "Art/Sheet.atlas"
        image = f / "Art/Atlas.png"
        raw = png(args.encoded_large)
        if args.encoded_large:assert 1048576<len(raw)<2097152
        else:assert len(raw)<65536
        image.write_bytes(raw)
        metadata = f"Atlas.png\nsize: {WIDTH},{HEIGHT}\nfilter: Linear,Linear\npma: false\nLeft\nbounds: 0,0,{WIDTH//2},{HEIGHT}\nRight\nbounds: {WIDTH//2},0,{WIDTH//2},{HEIGHT}\n"
        atlas.write_text(metadata)
        source, result, invalid = [f / n for n in ("Source.spx", "Bound.spx", "Invalid.spx")]
        source.write_bytes(fixture())
        sidecar=f/"Source.spx.spineeditorx.json";companion=b"synthetic untouched companion";sidecar.write_bytes(companion)
        assert "page exceeds preview limit" not in run(core, "inspect-atlas", atlas)
        if args.legacy_core and args.encoded_large:
            legacy=f/"Legacy.spx";legacy.write_bytes(b"keep unchanged")
            run(args.legacy_core.resolve(),"bind-atlas-region",source,legacy,"Art/Sheet.atlas","Region","Left",success=False)
            assert legacy.read_bytes()==b"keep unchanged"
            print("prior 1MiB reader refused same-dimension encoded-large input without replacement")
        run(core, "bind-atlas-region", source, result, "Art/Sheet.atlas", "Region", "Left")
        run(core, "bind-atlas-region", result, result, "Art/Sheet.atlas", "Mesh", "Right")
        before = result.read_bytes()
        run(core, "set-atlas-rect", result, result, "Region", WIDTH - 1, 0, 2, HEIGHT, success=False)
        assert result.read_bytes() == before and image.read_bytes() == raw and source.read_bytes() == fixture() and sidecar.read_bytes()==companion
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
            assert result.read_bytes() == before and image.read_bytes() == raw and sidecar.read_bytes()==companion


if __name__ == "__main__":
    main()
