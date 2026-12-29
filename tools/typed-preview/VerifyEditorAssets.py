#!/usr/bin/env python3
"""Bounded, independent synthetic actual PNG editor acceptance. CWANG=0."""
import argparse
import collections
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
LOCK = "c81c7e0dd7544ce9a19a59de267902dd5350020b5ccb5a70481e2e042e447ff8"
COMPILER = "b0b70e536c15cfb93a9718e68f0fd65470ee0edc696f9b744ae5f0246e9d0c5e"
FONT = "d45f67f0a7c0ca3f256950777ce6a61cc7ce5f9696d02900cbbaac25f8aa7d16"
PNG = {
    "Region.png": bytes.fromhex("89504e470d0a1a0a0000000d4948445200000007000000050806000000899af6d80000008749444154780163508dded2e012bdfc7f72f4acff4dd1bd0d0ba31bfe1f882efe7f3f3aad8141b562cb7f970aa064c5ac86a68adeff0b2b809215c50df72bd2fe33a84e054a4e5dde903c15a8732a50726a43c381a9409d5341929b80c66e02eadc0494dc0434761350e726a0e42690b1e7813acf0325cf038d3d0fd4791e28791e68ecf9b4ff004b175656902249d10000000049454e44ae426082"),
    "Mesh.png": bytes.fromhex("89504e470d0a1a0a0000000d49484452000000050000000308060000005b36c5f80000004649444154780163906eb24f706b8af95fd8549930a769daffe34d9b1318a4e7daff779b1b935038b7f2ff9cb9d3128ecfddfc9f417a0750e50ea0ca1d40953b802a776c4e0000d05c20e31958132c0000000049454e44ae426082"),
}
GOLD = {
    "ActualTextures.rgba": "67ab935cd3822f946200647e64a438fc070394c4aaf6accb88dfd32fd2655909",
    "ActualTexturesMid.rgba": "aaf9da80518512240e44eb31b1457e31925d7246b1dec0233daaf5e178f328ef",
}

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--compiler", type=Path, required=True)
    ap.add_argument("--font", type=Path, required=True)
    args = ap.parse_args()
    compiler, font = args.compiler.resolve(strict=True), args.font.resolve(strict=True)
    assert digest(font) == FONT
    profile = HERE / "profiles/Editor"
    assert digest(profile / "wang.lock") == LOCK
    fixture = profile / "fixtures/TypedAnimation.spx"
    fixture_hash = digest(fixture)
    assert fixture_hash == "177585530ef5f614d6a5ca480e85fa88ca18bc7b44eeb744e4a9ec74fe124eb8"
    env = dict(os.environ, CWANG="0")
    with tempfile.TemporaryDirectory(prefix="openspine-real-png-") as directory:
        root = Path(directory)
        for p in ("src", "Fixtures/Art", "Fonts", "Damaged/Art", "Linked/Art", "Oversized/Art"):
            (root / p).mkdir(parents=True)
        shutil.copyfile(profile / "wang.lock", root / "wang.lock")
        manifest = (profile / "wang.toml").read_text()
        (root / "wang.toml").write_text(manifest.replace("src/EditorMain.wang", "src/EditorAssetsMain.wang"))
        for name in ("Preview", "EditorSession", "KeyTimeline", "EditorRender", "EditorProof", "EditorAssets", "EditorAssetsMain"):
            shutil.copyfile(HERE / "src" / (name + ".wang"), root / "src" / (name + ".wang"))
        shutil.copyfile(fixture, root / "Fixtures/TypedAnimation.spx")
        shutil.copyfile(font, root / "Fonts/NotoSansSC-Regular.ttf")
        for name, png in PNG.items():
            (root / "Fixtures/Art" / name).write_bytes(png)
            bad = bytearray(png)
            region = name == "Region.png"
            if region:
                bad[-1] ^= 1
            (root / "Damaged/Art" / name).write_bytes(bad)
            if region:
                (root / "Linked/Art" / name).symlink_to(root / "Fixtures/Art" / name)
            else:
                (root / "Linked/Art" / name).write_bytes(png)
            (root / "Oversized/Art" / name).write_bytes(bytes(1048577) if region else png)
        def run(*command):
            subprocess.run(command, cwd=root, env=env, check=True, timeout=120)
        run(str(compiler), "check", ".")
        run(str(compiler), "build", ".", "--target", "native", "--no-plugins", "-o", "Out")
        binary = root / "Out/openspine-typed-editor"
        run(str(binary))
        assert digest(root / "wang.lock") == LOCK
        assert digest(root / "Fixtures/TypedAnimation.spx") == fixture_hash
        assert all((root / "Fixtures/Art" / name).read_bytes() == png for name, png in PNG.items())
        print("Compiler", digest(compiler), "Native", digest(binary))
        for name, expected in GOLD.items():
            p = root / name
            assert p.stat().st_size == 800 * 480 * 4
            sha = digest(p)
            print(name, sha)
            if digest(compiler) == COMPILER:
                assert sha == expected
        # Independently count opaque source colors from actual accepted frame:
        # visible region crop colors, actual mesh colors, no uncropped opaque colors.
        data = (root / "ActualTextures.rgba").read_bytes()
        colors = collections.Counter(tuple(data[i:i+4]) for y in range(54, 356)
                                    for x in range(188, 614) for i in [(y * 800 + x) * 4])
        assert colors[(68, 120, 167, 255)] > 0 and colors[(99, 149, 154, 255)] > 0
        assert colors[(70, 130, 92, 255)] > 0
        assert not any(colors[(37+x*31, 91+y*29, 180-x*13, 255)] for y in range(5) for x in range(7)
                       if (x+y)%3 and not (1 <= x <= 4 and 1 <= y <= 2))
        print("Independent crop/opaque pixel and animation receipt PASS")

if __name__ == "__main__":
    main()
