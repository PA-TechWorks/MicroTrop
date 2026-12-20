"""Rejouer les 1 000 preuves avec python -I -S, depuis un répertoire isolé."""
from pathlib import Path
import importlib.util
import sys
import json
from collections import Counter

spec = importlib.util.spec_from_file_location('mt_verify', Path(__file__).with_name('check.py'))
independent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(independent)


def replay(expected, candidates, mode='exact'):
    if mode not in ('exact', 'study'):
        raise ValueError('mode')
    counts = Counter()
    with open(expected, 'rb') as tasks, open(candidates, 'rb') as proofs:
        for i in range(1000):
            a = tasks.readline(262146)
            b = proofs.readline(16777218)
            if not (a.endswith(b'\n') and b.endswith(b'\n')):
                raise ValueError('ligne absente, tronquée ou trop longue')
            answer = independent.check(a[:-1], b[:-1])
            if mode == 'exact' and answer['property'] != 'EXTREMA EXACTS':
                raise ValueError('requête inattendue')
            if mode == 'study':
                if answer['property'] not in ('INSTABLE prouvé sur P','STABLE signalé','STABLE non signalé'):
                    raise ValueError('étude')
                counts[answer['property']] += 1
            counts.update(answer['checks'])
            counts['accepted'] += 1
        if tasks.read(1) or proofs.read(1):
            raise ValueError('données surnuméraires')
    return counts


if __name__ == '__main__':
    try:
        print(json.dumps(replay(*sys.argv[1:]), sort_keys=True))
    except Exception as e:
        print(json.dumps({'verdict':'INCONCLUSIVE', 'reason':str(e)}))
        sys.exit(2)

