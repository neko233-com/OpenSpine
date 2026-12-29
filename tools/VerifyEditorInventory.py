#!/usr/bin/env python3
"""Real CLI read-only multi-member/sidecar inventory acceptance."""
import argparse
import hashlib
import json
import pathlib
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cli')
    cli = parser.parse_args().cli
    pathlib.Path('build').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='editor-inventory-', dir='build') as folder:
        folder = pathlib.Path(folder)
        source = folder / 'Original.spx'
        side = folder / 'Original.spx.spineeditorx.json'
        raw = ('{\r\n"format":"spine-editor-x-project","version":1,"activeSkeleton":"翼",'
               '"extensions":{"opaque":9007199254740993123456789},"skeletons":['
               '{"name":"A","document":{"bones":[{"name":"Root"}]}},'
               '{"name":"翼","assetRoot":"Art","previewImages":["Image.png"],'
               '"document":{"bones":[{"name":"Other"}],"unknown":{"value":1.23000000000000000001}}}]}\r\n').encode()
        source.write_bytes(raw)
        digest = hashlib.sha256(raw).hexdigest()

        def inspect():
            result = subprocess.run([cli, 'inventory-editor-project', str(source)], capture_output=True, timeout=15)
            assert result.returncode == 0 and not result.stderr, result
            assert b'9007199254740993123456789' not in result.stdout
            assert b'1.23000000000000000001' not in result.stdout
            report = json.loads(result.stdout)
            assert report['projectSha256'] == digest and report['projectBytes'] == len(raw)
            assert report['memberCount'] == 2 and report['activeSkeleton'] == '翼'
            assert report['members'][0]['standaloneSubsetConvertible']
            assert not report['members'][1]['standaloneSubsetConvertible']
            assert not report['wholeProjectConvertible']
            assert source.read_bytes() == raw
            return report

        assert inspect()['authorCompanion']['status'] == 'absent'
        companion = ('{"format":"SpineEditorX.authoring","version":1,"projectSha256":"' + digest +
                     '","skeletons":{"翼":{"opaque":1.00000000000000000001}}}').encode()
        side.write_bytes(companion)
        matched = inspect()['authorCompanion']
        assert matched['status'] == 'digest-matched' and matched['sha256'] == hashlib.sha256(companion).hexdigest()
        assert side.read_bytes() == companion
        output = folder / 'New.spx'
        denied = subprocess.run([cli, 'import-editor-project', str(source), str(output)], capture_output=True, timeout=15)
        assert denied.returncode != 0 and not denied.stdout and not output.exists()
        assert source.read_bytes() == raw and side.read_bytes() == companion
        stale = companion.replace(digest.encode(), b'0' * 64)
        side.write_bytes(stale)
        assert inspect()['authorCompanion']['status'] == 'digest-mismatch'
        assert side.read_bytes() == stale
        print('PASS: two member identities, unsupported fields, independent exact UTF-8/CRLF SHA-256, matched/stale author sidecar, no mutation or publication')


if __name__ == '__main__':
    main()
