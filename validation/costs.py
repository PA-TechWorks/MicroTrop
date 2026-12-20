"""Chronométrage CPU instrumenté des calculs de bornes et du rejeu local."""
import csv
import time
import json
from collections import Counter
import hashlib
from fractions import Fraction as F
import sys
from .instances import generate, dump, q
from src.produce import Generator, product, integer_row, cart, form
import verifier.check as verifier


clock = time.process_time_ns


class Timed(Generator):
    def lower(self, rows, vertices, obj):
        start = clock()
        v = super().lower(rows,vertices,obj)
        self.stats['leaf_ns' if self.at_leaf else 'prune_ns'] += clock()-start
        return v

    def leaf(self, *args):
        self.at_leaf = True
        try:
            return super().leaf(*args)
        finally:
            self.at_leaf = False

    at_leaf = False


class NoMultipliers(Generator):
    """Uniquement pour estimer le coût. Aucun fichier produit par cette classe n'est livré."""
    def lower(self, rows, vertices, obj):
        s = integer_row(obj)
        p = min(vertices,key=lambda u:F(product(s,u),u[-1]))
        pt = cart(p)
        return form(obj,pt), pt, []


def details(tree):
    stat = Counter()
    def scan(v):
        if type(v) is list:
            if len(v)==2 and type(v[0]) is str and type(v[1]) is str:
                stat['max_bits'] = max(stat['max_bits'],*(int(k).bit_length() for k in v))
            else:
                for w in v:
                    scan(w)
    def walk(v):
        if v[0] == 'X':
            stat['farkas_bytes'] += len(dump(v[1]))
            stat['farkas_terms'] += len(v[1])
            scan(v[1])
        elif v[0] == 'L':
            for pair in v[1]:
                for pt, mul in pair:
                    stat['dual_bytes'] += len(dump(mul))
                    stat['dual_terms'] += len(mul)
                    stat['pt_bytes'] += len(dump(pt))
                    scan(pt)
                    scan(mul)
        else:
            for u in v[1:]:
                walk(u)
    walk(tree)
    return stat


def run():
    writer = None
    original = verifier.combination
    for i in range(1000):
        obj = generate(i)[0]
        raw = dump(obj)
        agg = Counter()
        def counted(H, mul, d):
            tick = clock()
            c = original(H,mul,d)
            dt = clock()-tick
            agg['combine_ns'] += dt
            return c
        verifier.combination = counted
        start = clock()
        gen = Timed(obj)
        data = gen.prove()
        agg['create_ns'] = clock()-start
        start = clock()
        r = verifier.check(raw,data)
        agg['verify_ns'] = clock()-start
        verifier.combination = original
        start = clock()
        temp = NoMultipliers(obj)
        uninterpreted = temp.prove()
        agg['no_evidence_ns'] = clock()-start
        if temp.bounds != gen.bounds:
            raise ArithmeticError('ablation')
        tree = json.loads(data)['tree']
        agg.update(details(tree))
        agg.update({k:gen.stats[k] for k in ('prune_ns','leaf_ns')})
        a = dict(obj,query=['BOUND',q(1)])
        ar = dump(a)
        start = clock()
        g = Generator(a)
        data2 = g.prove()
        decision = verifier.check(ar,data2)
        agg['bound_ns'] = clock()-start
        if (decision['property']=='BORNE RESPECTÉE') != (F(r['variation'])<=1):
            raise ArithmeticError('décision')
        row = dict(id=i, method=decision['method'], proof_hash=hashlib.sha256(data).hexdigest())
        for k in ('create_ns','verify_ns','combine_ns','no_evidence_ns','bound_ns','prune_ns',
                  'leaf_ns','farkas_bytes','dual_bytes','pt_bytes','dual_terms','farkas_terms','max_bits'):
            row[k] = agg[k]
        if writer is None:
            writer = csv.DictWriter(sys.stdout, list(row))
            writer.writeheader()
        writer.writerow(row)
        sys.stdout.flush()


if __name__ == '__main__':
    run()

