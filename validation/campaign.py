"""Exécuter depuis la racine avec python -m validation.campaign."""
import sys
import hashlib
import csv
import time
import json
from fractions import Fraction as F
from .instances import generate, dump, q
from src.produce import Generator, Budget
from verifier.check import check
from baseline import audit


def original_functions(net, box, extra):
    n = len(box)
    H = []
    for i, (l, h) in enumerate(box):
        v = tuple(F(i == j) for j in range(n))
        H.extend([v+(h,), tuple(-a for a in v)+(-l,)])
    for r in extra:
        H.append(tuple(-v for v in r[:-1])+(r[-1],))
    return [[(row[:-1], row[-1]) for row in layer] for layer in net], H


def one(i):
    t, net, box, x0, extra = generate(i)
    raw = dump(t)
    record = dict(id=i, d=len(box), width=len(net[0]), depth=len(net)-1, m=len(net[-1]),
                  bits=t['bits'], family=i//40%5, task_hash=hashlib.sha256(raw).hexdigest())
    start = time.perf_counter_ns()
    g = Generator(t, max_nodes=50000, max_seconds=60)
    data = g.prove()
    record['produce_ns'] = time.perf_counter_ns()-start
    record['proof_hash'] = hashlib.sha256(data).hexdigest()
    for k in ('nodes', 'splits', 'skips', 'leaves', 'farkas', 'objectives', 'bases', 'bytes'):
        record[k] = g.stats[k]
    start = time.perf_counter_ns()
    result = check(raw, data)
    record['check_ns'] = time.perf_counter_ns()-start
    for k in ('nodes', 'leaves', 'farkas'):
        assert record[k] == result['checks'][k]
    record['duals'] = result['checks']['duals']
    assert record['duals']+record['farkas'] == record['objectives']
    lo, hi = zip(*[(F(a), F(b)) for a, b in result['bounds']])
    S = F(result['variation'])
    record['S'] = str(S)
    oracle, H = original_functions(net, box, extra)
    nominal = audit.exact(oracle, x0)[-1]
    assert list(map(str, nominal)) == result['nominal']
    for k, pair in enumerate(result['witnesses']):
        for x, val in zip(pair, (lo[k], hi[k])):
            point = tuple(map(F, x))
            assert audit.feasible(point, H) and audit.exact(oracle, point)[-1][k] == val
    bl = audit.interval(oracle, box, 24 if t['bits']==32 else 53)[-1][0]
    assert all(l <= a <= b <= h for (l, h), a, b in zip(bl, lo, hi))
    record['loose'] = sum(l < a or b < h for (l, h), a, b in zip(bl, lo, hi))
    record['U'] = str(g.variation(bl))
    # Contrôles de deux demandes gelées, indépendantes du résultat.
    for op, threshold in [('BOUND', F(1)), ('THRESHOLD', F(0))]:
        if op == 'THRESHOLD' and len(lo) > 1:
            record[op] = '-'
            continue
        alt = dict(t, query=[op, q(threshold)])
        # Pour les cas hors filtre, l'arbre exact peut être réutilisé après changement de requête.
        g2 = Generator(alt)
        eligible = g2.variation(g2.ibp)<=threshold if op == 'BOUND' else (bl[0][0]>0 or bl[0][1]<=0)
        if eligible:
            packet = g2.prove()
        else:
            obj = json.loads(data)
            obj['instance'] = alt
            obj['sha256'] = hashlib.sha256(dump(alt)).hexdigest()
            packet = dump(obj)
        r = check(dump(alt), packet)
        record[op] = r['method']
        if op == 'BOUND':
            assert r['property'] == ('BORNE RESPECTÉE' if S <= threshold else 'DÉPASSEMENT PROUVÉ')
        else:
            assert r['property'] == ('STABLE signalé' if lo[0]>0 else
                                     'STABLE non signalé' if hi[0]<=0 else 'INSTABLE prouvé sur P')
    start = time.perf_counter_ns()
    audit.zcheck(oracle, H, len(box), lo, hi, nominal, S)
    record['z3_ns'] = time.perf_counter_ns()-start
    record['queries'] = 4*len(lo)+2
    return record


def run(start=0, stop=1000, stride=1):
    if not __debug__:
        raise RuntimeError('ne pas désactiver les assertions du banc')
    writer = None
    for i in range(start, stop, stride):
        try:
            row = one(i)
        except Exception:
            print('Instance interrompue', i, file=sys.stderr)
            raise
        if writer is None:
            writer = csv.DictWriter(sys.stdout, list(row))
            writer.writeheader()
        writer.writerow(row)
        sys.stdout.flush()


if __name__ == '__main__':
    run(*map(int, sys.argv[1:]))

