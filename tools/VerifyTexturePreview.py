#!/usr/bin/env python3
"""A tiny original PNG and owned native framebuffer acceptance. Run from repo root.
Usage: python3 tools/VerifyTexturePreview.py build/texture-probe/openspine
"""
import argparse
import binascii
import collections
import hashlib
import pathlib
import struct
import subprocess
import sys
from NativeProbeCommand import probe_command
import tempfile
import zlib

COLORS = [(255, 20, 147), (20, 252, 31), (245, 220, 1), (20, 173, 255)]


def png():
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF)

    raw = b"".join(b"\0" + bytes(c for x in range(16) for c in (*COLORS[(y // 8) * 2 + x // 8], 255)) for y in range(16))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 16, 16, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def expected_extent():
    if sys.platform != "win32":
        return 1120, 760
    # Match the window owner's scoped DPI context and logical client size.
    import ctypes
    user = ctypes.WinDLL("user32", use_last_error=True)
    scope = user.SetThreadDpiAwarenessContext
    scope.argtypes = [ctypes.c_void_p]
    scope.restype = ctypes.c_void_p
    prior = scope(-4) or scope(-3)
    if not prior:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        dpi = user.GetDpiForSystem()
        assert 48 <= dpi <= 960
        return tuple((value * dpi + 48) // 96 for value in (1120, 760))
    finally:
        if not scope(prior):
            raise ctypes.WinError(ctypes.get_last_error())


def readback(path):
    data = path.read_bytes()
    offset = struct.unpack_from("<I", data, 10)[0]
    width, height = struct.unpack_from("<ii", data, 18)
    bits = struct.unpack_from("<H", data, 28)[0]
    assert (width, abs(height)) == expected_extent(), (width, height)
    assert bits == (24 if width * abs(height) * 4 + 54 > 8388608 else 32)
    pixel = bits // 8
    stride = (width * pixel + 3) & ~3
    assert data[:2] == b"BM" and offset == 54 and len(data) == offset + stride * abs(height)
    mask, hits = set(), collections.Counter()
    for y in range(abs(height)):
        for x in range(width):
            at = offset + y * stride + x * pixel
            rgb = tuple(data[at:at + 3][::-1])
            if rgb in COLORS:
                hits[rgb] += 1
                mask.add((x, y))
    assert all(hits[color] > 100 for color in COLORS), hits
    print(path.name, len(mask), hits, hashlib.sha256(data).hexdigest())
    return mask


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("probe")
    parser.add_argument("--mesh", action="store_true", help="Verify weighted mesh probe")
    args = parser.parse_args()
    probe = args.probe
    pathlib.Path("build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="texture-preview-", dir="build") as directory:
        folder = pathlib.Path(directory)
        texture = folder / "Art" / ("WeightedWing.png" if args.mesh else "Wing.png")
        texture.parent.mkdir()
        texture.write_bytes(png())
        input_path = folder / "Input.spx"
        project = pathlib.Path("examples/ClockworkBirdMeshPreview.spx" if args.mesh else "examples/ClockworkBirdRegions.spx").read_bytes()
        input_path.write_bytes(project)
        setup, motion = folder / "Setup.bmp", folder / "Motion.bmp"
        result = subprocess.run(probe_command(probe, input_path, setup, motion), timeout=30, capture_output=True)
        assert result.returncode == 0, result
        print(result.stdout.decode(), end="")
        a, b = readback(setup), readback(motion)
        assert len(a ^ b) > 100
        assert input_path.read_bytes() == project
        assert texture.read_bytes() == png()
        print("Changed texture mask pixels:", len(a ^ b), "source and asset unchanged")


if __name__ == "__main__":
    main()
