"""Fichiers témoins autonomes et jeux de preuves. Aucun outil tiers."""
from pathlib import Path
import hashlib
import csv
import json
from fractions import Fraction as Q
from src.produce import Generator
from verifier.check import check
from .instances import task, generate, dump, q


def examples():
    # Premier actif et second inactif est infaisable, mais le test de boîte ne le détecte pas.
    half = Q(1, 2)
    a = task([[(1, -half), (1, half)], [(1, -2, 1)]], [(-1, 1)], [0])
    z = task([[(1, 0), (1, 0)], [(1, -1, 0)]], [(-1, 1)], [0])
    yield 'farkas', a
    yield 'annulation', z
    yield 'filtre', dict(z, query=['BOUND', q(1)])
    yield 'plateau', dict(z, query=['THRESHOLD', q(0)])
    yield 'bascule', dict(a, query=['THRESHOLD', q(0)])
    yield 'refutation', dict(a, query=['BOUND', q(1)])
    yield 'segment', task([[(1, -1, 0), (1, 1, 0)], [(1, 1, 0), (0, -1, 0)]],
                          [(-1,1)]*2, [0,0], [(1,-1,0),(-1,1,0)], bits=64)
    yield 'affine', task([[(-3, 2)]], [(Q(-1, 3), Q(4, 5))], [0])
    yield 'quatre_dimensions', generate(639)[0]
    yield 'ecart_milp', generate(85)[0]


def run():
    ex = Path('examples')
    ex.mkdir(exist_ok=True)
    for name, obj in examples():
        raw = dump(obj)
        data = Generator(obj).prove()
        report = check(raw, data)
        (ex/(name+'.json')).write_bytes(raw)
        (ex/(name+'.proof.json')).write_bytes(data)
        (ex/(name+'.report.json')).write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n', encoding='utf8')
    results = Path('results')
    with (results/'campaign.csv').open() as f:
        source = list(csv.DictReader(f))
    if len(source)!=1000:
        raise ValueError('campagne incomplète')
    with (results/'expected.jsonl').open('wb') as inst, (results/'proofs.jsonl').open('wb') as proofs:
        for i, row in enumerate(source):
            obj = generate(i)[0]
            raw = dump(obj)
            packet = Generator(obj).prove()
            if (row['id'] != str(i) or hashlib.sha256(raw).hexdigest() != row['task_hash']
                    or hashlib.sha256(packet).hexdigest() != row['proof_hash']):
                raise ValueError('empreinte divergente '+str(i))
            inst.write(raw+b'\n')
            proofs.write(packet+b'\n')


if __name__ == '__main__':
    run()

