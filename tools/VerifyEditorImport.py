#!/usr/bin/env python3
"""Exercise real CLI migration, including the new-only publication boundary.
Run from the project root: python3 tools/VerifyEditorImport.py build/cli/openspine
Only the per-run temporary fixture under build/ is removed.
"""
import argparse
import concurrent.futures
import json
import os
import pathlib
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="+")
    command = parser.parse_args().command

    def run(*args):
        return subprocess.run([*command, *map(str, args)], capture_output=True,
                              timeout=30, check=False)

    def rejected(*args):
        result = run(*args)
        assert result.returncode != 0 and not result.stdout and result.stderr, result

    pathlib.Path("build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="editor-import-", dir="build") as folder:
        folder = pathlib.Path(folder)
        source, output, race = (folder / name for name in ("Original.spx", "Native.spx", "Race.spx"))
        envelope = {"format": "spine-editor-x-project", "version": 1,
                    "skeletons": [{"name": "Clock", "document": {
                        "bones": [{"name": "Hub"}],
                        "slots": [{"name": "Dial", "bone": "Hub", "attachment": "Dial"}],
                        "skins": [{"name": "default", "attachments": {"Dial": {"Dial": {
                            "type": "region", "path": "Images/Dial.png", "width": 12, "height": 8}}}}],
                        "animations": {"Slide": {"bones": {"Hub": {"translate": [
                            {"x": 1}, {"time": 1, "x": 3}], "rotate": [
                            {"value": 0}, {"time": 0.5, "value": 30}, {"time": 2, "angle": 60}]}}}}}}]}
        raw = json.dumps(envelope).encode()
        source.write_bytes(raw)
        created = run("import-editor-project", source, output)
        assert created.returncode == 0 and not created.stderr, created
        native = output.read_bytes()
        assert native.startswith(b"SPX\t2\n")
        inspected = run("inspect", output)
        assert inspected.returncode == 0, inspected
        assert b"region\tDial\tDial\tHub\tImages/Dial.png" in inspected.stdout
        assert b"clip\tSlide\t2.0" in inspected.stdout
        assert b"key\tSlide\tHub\t0.5\t2.0\t0.0\t30.0" in inspected.stdout
        assert b"key\tSlide\tHub\t1.0\t3.0\t0.0\t40.0" in inspected.stdout
        pose = run("evaluate", output, "Slide", "1.5")
        assert pose.returncode == 0 and b"Hub\t3.0\t0.0\t50.0" in pose.stdout, pose
        rejected("import-editor-project", source)  # retired stdout-only command
        rejected("import-editor-project", source, source)
        rejected("import-editor-project", source, output)
        assert source.read_bytes() == raw and output.read_bytes() == native
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            jobs = [executor.submit(run, "import-editor-project", source, race) for _ in range(2)]
            results = [job.result() for job in jobs]
        assert sum(result.returncode == 0 for result in results) == 1, results
        assert race.read_bytes() == native and run("validate", race).returncode == 0
        hard = folder / "Hard.spx"
        os.link(source, hard)
        rejected("import-editor-project", source, hard)
        assert hard.read_bytes() == raw and source.read_bytes() == raw
        if os.name != "nt":  # separately test Windows symlink on a permitted host
            alias = folder / "Alias.spx"
            alias.symlink_to(source.name)
            rejected("import-editor-project", source, alias)
            assert alias.is_symlink() and source.read_bytes() == raw
            dangling = folder / "Dangling.spx"
            dangling.symlink_to("Missing.spx")
            rejected("import-editor-project", source, dangling)
            assert dangling.is_symlink() and not (folder / "Missing.spx").exists()
        alternate = folder / "other"
        alternate.mkdir()
        rejected("import-editor-project", source, alternate / "Moved.spx")
        assert not (alternate / "Moved.spx").exists()
        companion = pathlib.Path(str(source) + ".spineeditorx.json")
        companion.write_bytes(b"{}")
        rejected("import-editor-project", source, folder / "Rejected.spx")
        rejected("import-editor-project", source, output)
        assert not (folder / "Rejected.spx").exists()
        assert source.read_bytes() == raw and companion.read_bytes() == b"{}"
        assert output.read_bytes() == native
        assert not any(path.name.startswith(".tmp-") for path in folder.iterdir())
        print("PASS: native project reopen, existing/source/alias rejection, one race winner, "
              "asset directory constraint and sidecar preservation")


if __name__ == "__main__":
    main()
