"""Negative launch acceptance for the actual native OpenSpine Release editor."""

import argparse
from pathlib import Path
import subprocess
import tempfile


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    executable = parser.parse_args().executable.resolve(strict=True)
    if not executable.is_file():
        raise ValueError("Release executable must be a file")
    with tempfile.TemporaryDirectory(prefix="openspine-release-boundary-") as scratch:
        capture = Path(scratch) / "debug.bmp"
        cases = [
            (["--help"], 0),
            (["--capture", str(capture)], 2),
            (["--agent"], 2),
            (["--asset-fixture"], 2),
            (["--offscreen"], 2),
            (["--instance", "dev"], 2),
            (["--new", "--agent"], 2),
        ]
        for args, expected in cases:
            result = subprocess.run(
                [str(executable), *args],
                cwd=scratch,
                capture_output=True,
                text=True,
                timeout=3,
                check=False,
            )
            if result.returncode != expected or "Usage:" not in result.stdout:
                raise RuntimeError(f"Unexpected Release argument result: {args!r}, exit={result.returncode}")
        if capture.exists():
            raise RuntimeError("Release created a debug framebuffer")
    print("Release unknown/debug launch arguments rejected before GUI: 6/6; help 1/1")


if __name__ == "__main__":
    main()
