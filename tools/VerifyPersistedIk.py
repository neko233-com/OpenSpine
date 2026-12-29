#!/usr/bin/env python3
"""Real native CLI acceptance for a small persisted IK constraint.
Run from project root: python3 tools/VerifyPersistedIk.py build/cli/openspine
"""
import argparse
import pathlib
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cli')
    cli = parser.parse_args().cli

    def run(*args, ok=True):
        r = subprocess.run([cli, *map(str, args)], capture_output=True, timeout=10)
        assert (r.returncode == 0) == ok, r
        return r.stdout.decode()

    pathlib.Path('build').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='persisted-ik-', dir='build') as folder:
        folder = pathlib.Path(folder)
        source, target, removed = (folder / n for n in ('Source.spx', 'IK.spx', 'Removed.spx'))
        run('new', source, 'Chain', 'Root', '10')
        run('add-bone', source, source, 'Child', 'Root', '10', '0', '0', '10')
        run('add-bone', source, source, 'Tip', 'Child', '10', '0', '0', '1')
        run('add-clip', source, source, 'Move', '1')
        run('set-key', source, source, 'Move', 'Root', '0', '0', '0', '0')
        run('set-key', source, source, 'Move', 'Root', '1', '4', '0', '90')
        original = source.read_bytes()
        run('set-ik', source, target, 'Aim', 'Root', 'Child', '10', '10', '1')
        ik = target.read_bytes()
        assert ik.startswith(b'SPX\t4\n')
        assert 'ik\tAim\tRoot\tChild\t10.0\t10.0\t1' in run('inspect', target)
        for t in ('0', '0.5', '1'):
            tip = run('evaluate', target, 'Move', t).splitlines()[-1].split('\t')
            assert tip[0] == 'Tip' and abs(float(tip[1]) - 10) < 1e-6 and abs(float(tip[2]) - 10) < 1e-6
            print(t, tip)
        run('set-ik', target, target, 'Aim', 'Child', 'Root', '10', '10', '1', ok=False)
        assert target.read_bytes() == ik
        run('set-key', target, target, 'Move', 'Child', '0.5', '9', '0', '0', ok=False)
        assert target.read_bytes() == ik
        run('remove-ik', target, removed, 'Aim')
        assert removed.read_bytes() == original and source.read_bytes() == original
        print('PASS: persisted target, failed edits preserve bytes, removal restores original SPX/1')


if __name__ == '__main__':
    main()
