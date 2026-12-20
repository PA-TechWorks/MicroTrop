"""Comparaison appariée de la preuve locale et de la séparation fermée."""
import csv
import hashlib
import json
from pathlib import Path
import time
from .instances import generate, dump, task
from src.produce import Generator
from verifier.check import check

def run():
    path = Path('results')
    out = None
    with (path/'paired.csv').open('w') as f, (path/'local_proofs.jsonl').open('wb') as log:
        for i in range(1000):
            t = generate(i)[0]
            raw = dump(t)
            row = dict(id=i)
            cases = {}
            for local in ((False,True) if i%2 else (True,False)):
                start = time.process_time_ns()
                g = Generator(t,local=local)
                data = g.prove()
                middle = time.process_time_ns()
                r = check(raw,data)
                end = time.process_time_ns()
                tag = 'local_' if local else 'base_'
                cases[local] = (r['bounds'], r['variation'],r['nominal'])
                row[tag+'produce_ns'] = middle-start
                row[tag+'check_ns'] = end-middle
                row[tag+'hash'] = hashlib.sha256(data).hexdigest()
                for key in ('leaves','nodes','bytes','objectives','farkas','local'):
                    row[tag+key] = g.stats[key]
                if local:
                    log.write(data+b'\n')
            if cases[False]!=cases[True]:
                raise ArithmeticError(i)
            if out is None:
                out = csv.DictWriter(f, list(row))
                out.writeheader()
            out.writerow(row)
            f.flush()
    stress = task([[(1,0)]*8, [(1,)*8+(0,)]*8, [(1,)*8+(0,)]], [(-1,1)], [0])
    raw = dump(stress)
    g = Generator(stress,local=True)
    data = g.prove()
    r = check(raw,data)
    if r['checks']['leaves']!=2 or r['bounds']!=[['0','64']]:
        raise ArithmeticError('stress local')
    (path/'stress_local.json').write_text(json.dumps(dict(metrics=g.stats,report=r),ensure_ascii=False,indent=2))
    Path('examples/repetitions.json').write_bytes(raw)
    Path('examples/repetitions.local.proof.json').write_bytes(data)

if __name__ == '__main__':
    run()

