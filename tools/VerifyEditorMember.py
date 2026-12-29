#!/usr/bin/env python3
"""Actual native CLI explicit selected-member extraction acceptance."""
import argparse
import concurrent.futures
import json
import pathlib
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cli')
    cli = parser.parse_args().cli
    pathlib.Path('build').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='editor-member-', dir='build') as folder:
        folder = pathlib.Path(folder)
        source, target, race, refused = (folder / name for name in ('Original.spx', 'Native.spx', 'Race.spx', 'Refused.spx'))
        envelope = {'format':'spine-editor-x-project','version':1,'activeSkeleton':'B','skeletons':[
            {'name':'翼','document':{'bones':[{'name':'Root'}], 'slots':[{'name':'Dial','bone':'Root','attachment':'Dial'}],
              'skins':[{'name':'default','attachments':{'Dial':{'Dial':{'type':'region','path':'Images/Dial.png','width':12,'height':8}}}}],
              'animations':{'Move':{'bones':{'Root':{'translate':[{'x':1},{'time':1,'x':3}]}}}}}},
            {'name':'B','document':{'bones':[{'name':'Other'}],'opaque':1}},
            {'name':'C','document':{'bones':[{'name':'Third'}]}}]}
        raw = json.dumps(envelope,ensure_ascii=False).encode(); source.write_bytes(raw)

        def run(*args,ok=True):
            result = subprocess.run([cli,*map(str,args)],capture_output=True,timeout=15)
            assert (result.returncode==0)==ok,result
            return result.stdout.decode()

        run('import-editor-project', source, refused, ok=False)
        run('import-editor-member', source, target, '翼')
        native = target.read_bytes(); assert native.startswith(b'SPX\t2\n')
        inspect = run('inspect', target)
        assert 'project\t翼' in inspect and 'region\tDial\tDial\tRoot\tImages/Dial.png' in inspect and 'clip\tMove\t1.0' in inspect
        assert 'Other' not in inspect and 'Third' not in inspect
        run('import-editor-member', source, refused, 'B', ok=False)
        run('import-editor-member', source, refused, 'Missing', ok=False)
        assert not refused.exists()
        run('import-editor-member', source, target, '翼', ok=False)
        assert target.read_bytes() == native and source.read_bytes() == raw
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            jobs = [executor.submit(subprocess.run,[cli,'import-editor-member',str(source),str(race),member],capture_output=True,timeout=15) for member in ('翼','C')]
            results = [job.result() for job in jobs]
        assert sum(result.returncode==0 for result in results)==1,results
        winner = run('inspect',race)
        assert ('project\t翼' if results[0].returncode==0 else 'project\tC') in winner
        envelope['extensions']={'opaque':1};extended=json.dumps(envelope).encode();source.write_bytes(extended)
        run('import-editor-member',source,refused,'翼',ok=False);assert source.read_bytes()==extended
        source.write_bytes(raw)
        side=pathlib.Path(str(source)+'.spineeditorx.json');side.write_bytes(b'{}')
        run('import-editor-member',source,refused,'翼',ok=False);assert side.read_bytes()==b'{}'
        side.unlink();orphan=pathlib.Path(str(refused)+'.spineeditorx.json');orphan.write_bytes(b'{}')
        run('import-editor-member',source,refused,'翼',ok=False)
        assert source.read_bytes()==raw and orphan.read_bytes()==b'{}' and not refused.exists()
        assert not any(p.name.startswith('.tmp-') for p in folder.iterdir())
        print('PASS: explicit non-active member, rich supported native output, other members untouched, unknown/root/sidecar rejection, one race winner')


if __name__ == '__main__':
    main()
