"""Compare actual OpenSpine native sampled and reduced-transparency BMP frames."""

import argparse
from pathlib import Path
import struct


def pixels(path: Path):
    data = path.read_bytes()
    if data[:2] != b"BM":
        raise ValueError(f"Not BMP: {path}")
    offset = struct.unpack_from("<I", data, 10)[0]
    width, signed_height = struct.unpack_from("<ii", data, 18)
    height = abs(signed_height)
    bits = struct.unpack_from("<H", data, 28)[0]
    if (width, height, bits) != (1280, 800, 32) or len(data) < offset + width * height * 4:
        raise ValueError(f"Unexpected framebuffer dimensions: {path}")

    def at(x: int, y: int) -> bytes:
        row = y if signed_height < 0 else height - 1 - y
        pos = offset + (row * width + x) * 4
        return data[pos : pos + 3]

    return at


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sampled", type=Path)
    parser.add_argument("solid", type=Path)
    args = parser.parse_args()
    a, b = pixels(args.sampled), pixels(args.solid)
    regions = {
        "stage strip": (328, 38, 952, 64),
        "camera group": (635, 75, 965, 103),
        "transform group": (249, 754, 719, 784),
    }
    for label, (x1, y1, x2, y2) in regions.items():
        changes = sum(a(x, y) != b(x, y) for y in range(y1, y2) for x in range(x1, x2))
        if changes < 200:
            raise AssertionError(f"{label}: too little visible material difference ({changes})")
        print(f"{label}: {changes} changed material pixels")
    # Project viewport outside the material overlays must be untouched.
    outside = [(x, y) for y in range(150, 700, 7) for x in range(0, 950, 11)]
    if any(a(x, y) != b(x, y) for x, y in outside):
        raise AssertionError("Sampled vs reduced material altered underlying viewport content")
    print(f"Underlying viewport unchanged at {len(outside)} points")


if __name__ == "__main__":
    main()
