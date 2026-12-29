#!/usr/bin/env python3
"""Verify original JSON active-member editing is a byte splice, never rewrite."""
import argparse
import concurrent.futures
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
    with tempfile.TemporaryDirectory(prefix='editor-selection-', dir='build') as folder:
        folder = pathlib.Path(folder)
        source, out, race, absent = (folder / name for name in ('Source.spx', 'Selected.spx', 'Race.spx', 'Inserted.spx'))
        raw = ('{\r\n"format":"spine-editor-x-project","version":1,"activeSkeleton":"A",'
               '"extensions":{"unknown":9007199254740993123456789},"skeletons":['
               '{"name":"A","document":{"bones":[{"name":"Root"}]}},'
               '{"name":"翼","assetRoot":"Art","document":{"bones":[{"name":"Other"}],'
               '"opaque":1.23000000000000000001}}]}\r\n').encode()
        source.write_bytes(raw)
        expected = raw.replace(b'"activeSkeleton":"A"', '"activeSkeleton":"翼"'.encode())

        def run(dest, member):
            return subprocess.run([cli, 'select-editor-skeleton', str(source), str(dest), member], capture_output=True, timeout=15)

        def rejected(dest, member):
            result = run(dest, member)
            assert result.returncode != 0 and not result.stdout and result.stderr, result

        result = run(out, '翼')
        assert result.returncode == 0 and out.read_bytes() == expected, result
        assert hashlib.sha256(source.read_bytes()).digest() == hashlib.sha256(raw).digest()
        report = subprocess.run([cli, 'inventory-editor-project', str(out)], capture_output=True, timeout=15)
        assert report.returncode == 0 and json.loads(report.stdout)['activeSkeleton'] == '翼'
        rejected(out, 'A')
        rejected(source, '翼')
        assert out.read_bytes() == expected and source.read_bytes() == raw
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            jobs = [executor.submit(run, race, member) for member in ('A', '翼')]
            results = [job.result() for job in jobs]
        assert sum(r.returncode == 0 for r in results) == 1, results
        assert race.read_bytes() == (raw if results[0].returncode == 0 else expected)
        orphan_destination = folder / 'Orphan.spx'
        orphan_companion = pathlib.Path(str(orphan_destination) + '.spineeditorx.json')
        orphan_companion.write_bytes(b'{}')
        rejected(orphan_destination, '翼')
        assert not orphan_destination.exists() and orphan_companion.read_bytes() == b'{}'
        source_companion = pathlib.Path(str(source) + '.spineeditorx.json')
        source_companion.write_bytes(b'{"opaque":1}')
        rejected(absent, '翼')
        assert not absent.exists() and source_companion.read_bytes() == b'{"opaque":1}'
        source_companion.unlink()
        alternate = folder / 'other'; alternate.mkdir()
        rejected(alternate / 'Moved.spx', '翼')
        missing = raw.replace(b'"activeSkeleton":"A",', b'')
        source.write_bytes(missing)
        result = run(absent, '翼')
        assert result.returncode == 0, result
        assert absent.read_bytes() == '{"activeSkeleton":"翼",'.encode() + missing[1:]
        assert source.read_bytes() == missing
        assert not any(path.name.startswith('.tmp-') for path in folder.iterdir())
        print('PASS: exact UTF-8/CRLF source splicing, one race winner, unknown values untouched, both companion guards, same directory and no staging')


if __name__ == '__main__':
    main()
