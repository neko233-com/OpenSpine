"""Exercise the native CLI and MCP without a tool search path. No media parsing."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = "examples/ClockworkBird.spx"
FORMATS = "png qoi webp jpeg psd apng gif avi mov webm".split()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    exe = parser.parse_args().executable.resolve(strict=True)
    (ROOT / "build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="visual-cli-", dir=ROOT / "build") as folder:
        base = Path(folder).relative_to(ROOT)
        env = dict(os.environ, CWANG="0", PATH=str(ROOT / base / "no-tools"))

        def run(*args, request=None, success=True):
            result = subprocess.run([exe, *args], cwd=ROOT, env=env, text=True,
                                    capture_output=True, timeout=45, input=request)
            assert (result.returncode == 0) == success, (args, result.stdout, result.stderr)
            return result.stdout

        def call(name, success=True, **arguments):
            message = dict(jsonrpc="2.0", id=7, method="tools/call",
                           params=dict(name=name, arguments=arguments))
            response = json.loads(run("mcp", request=json.dumps(message) + "\n"))
            assert response["id"] == 7 and response["result"]["isError"] == (not success), response

        for fmt in FORMATS:
            cli, mcp = base / ("cli." + fmt), base / ("mcp." + fmt)
            run("export-media", SAMPLE, cli, fmt)
            call("openspine_export_media", path=SAMPLE, output=str(mcp), format=fmt)
            expected = cli.read_bytes()
            assert expected and expected == mcp.read_bytes()
            run("export-media", SAMPLE, cli, "gif", success=False)
            call("openspine_export_media", False, path=SAMPLE, output=str(mcp), format="png")
            assert expected == cli.read_bytes() == mcp.read_bytes()

        for src in ("png", "qoi", "webp", "psd", "jpeg"):
            original = base / ("cli." + src)
            for target in ("png", "qoi", "webp"):
                left = base / (src + "-cli." + target)
                right = base / (src + "-mcp." + target)
                run("convert-image", original, left)
                call("openspine_convert_image", path=str(original), output=str(right))
                assert left.read_bytes() == right.read_bytes()
                if src != "jpeg" and target == "png":
                    assert left.read_bytes() == (base / "cli.png").read_bytes()

        refused = base / "refused.png"
        run("convert-image", base / "cli.gif", refused, success=False)
        run("export-media", SAMPLE, refused, "wav", success=False)
        call("openspine_export_media", False, path=SAMPLE, output=str(refused), format="wav")
        assert not refused.exists()
        print("CLI/MCP identical for 10 exports and 15 conversions. Overwrites and unsupported inputs refused.")


if __name__ == "__main__":
    main()
