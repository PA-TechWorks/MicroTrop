"""MT1. Producteur de preuves exactes par coupes et sommets. Python 3.11+."""
from fractions import Fraction as F
from collections import Counter
import argparse
import hashlib
import itertools as it
import json
import math
import os
from pathlib import Path
import tempfile
import time

ZERO = F(0)
ONE = F(1)
DECIMAL_LIMIT = 10**2048
NEGATIVE_LIMIT = -(DECIMAL_LIMIT//10)


class Outside(ValueError):
    pass


class Budget(Exception):
    pass


def canonical(obj):
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(',', ':')).encode('ascii')


def rational(x):
    # Le signe compte dans la limite de 2048 caractères de MT1-P.
    # Vérifier avant toute conversion décimale, même au-delà de 4300 chiffres.
    if not NEGATIVE_LIMIT < x.numerator < DECIMAL_LIMIT or x.denominator >= DECIMAL_LIMIT:
        raise Budget('rationnel de preuve trop long')
    return [str(x.numerator), str(x.denominator)]


def unpack(q):
    if type(q) is not list or len(q)!=2 or not all(type(s) is str and 0<len(s)<=2048 for s in q):
        raise ValueError('taille rationnel')
    n, d = q
    a = F(int(n), int(d))
    if rational(a) != q:
        raise ValueError('rationnel non canonique')
    return a


def read_bits(h, bits):
    if type(h) is not str or type(bits) is not int or bits not in (32, 64) or len(h) != bits // 4:
        raise ValueError('taille IEEE')
    word = int(h, 16)
    if format(word, '0%dx' % (bits//4)) != h:
        raise ValueError('codage IEEE')
    p, e = (23, 8) if bits == 32 else (52, 11)
    exp = (word >> p) & ((1 << e) - 1)
    if exp == (1 << e) - 1:
        raise Outside('non fini')
    mantissa = word % (1 << p) + (1 << p if exp else 0)
    if word >> (bits - 1):
        mantissa = -mantissa
    return F(mantissa) * F(2) ** (max(1, exp) - (1 << (e-1)) + 1 - p)


def form(row, p):
    return row[-1] + sum((a*b for a, b in zip(row[:-1], p, strict=True)), ZERO)


def add_layer(layer, old):
    columns = list(zip(*old, strict=True))
    for neuron in layer:
        y = [sum((a*b for a, b in zip(neuron[:-1], col, strict=True)), ZERO) for col in columns]
        y[-1] += neuron[-1]
        yield tuple(y)


def enclosure(row, box):
    a = b = row[-1]
    for w, (lo, hi) in zip(row[:-1], box, strict=True):
        a += w * (lo if w >= 0 else hi)
        b += w * (hi if w >= 0 else lo)
    return a, b


def negate(row):
    return tuple(-x for x in row)


def integer_row(row):
    g = math.lcm(*(x.denominator for x in row))
    return tuple(x.numerator * (g//x.denominator) for x in row)


def product(a, b):
    return sum(u*v for u, v in zip(a, b, strict=True))


def normalize(p):
    g = math.gcd(*p)
    if not p[-1]:
        raise ArithmeticError('point à l’infini')
    if p[-1] < 0:
        g = -g
    return tuple(z//g for z in p)


def cart(p):
    return tuple(F(a, p[-1]) for a in p[:-1])


def rank(rows, d):
    pivots = {}
    for row in rows:
        v = list(row[:d])
        for i in range(d):
            if v[i]:
                if i not in pivots:
                    pivots[i] = v
                    break
                b = pivots[i]
                v = [x*b[i] - v[i]*y for x, y in zip(v, b)]
    return len(pivots)


def cut(V, rows, new):
    """Coordonnées homogènes entières. V associe à chaque sommet les lignes actives."""
    d = len(new)-1
    k = len(rows)
    r = integer_row(new)
    positive, negative, out = [], [], {}
    for p, active in V.items():
        t = product(r, p)
        if t > 0:
            positive.append((p, t))
            out[p] = active
        elif t < 0:
            negative.append((p, t))
        else:
            out[p] = active | {k}
    for p, s in positive:
        for q, t in negative:
            joint = V[p] & V[q]
            if len(joint) < d-1:
                continue
            if rank((integer_row(rows[i]) for i in joint), d) != d-1:
                continue
            x = normalize(tuple(s*b-t*a for a, b in zip(p, q)))
            out[x] = joint | {k}
    return out


def resolve(rows, c):
    """Résoudre la transposée d'une base active pour les multiplicateurs."""
    d = len(c)
    M = [[r[i] for r in rows] + [c[i]] for i in range(d)]
    for j in range(d):
        k = next((i for i in range(j, d) if M[i][j]), None)
        if k is None:
            return None
        M[j], M[k] = M[k], M[j]
        M[j] = [x / M[j][j] for x in M[j]]
        for i in range(d):
            if i != j and M[i][j]:
                M[i] = [a-M[i][j]*b for a, b in zip(M[i], M[j])]
    return [line[-1] for line in M]


def encode_dual(coeffs):
    return [[i, rational(v)] for i, v in coeffs if v]


class Generator:
    def __init__(self, task, max_nodes=100000, max_seconds=120, max_bytes=16777216, local=False):
        self.local = local
        self.stats = Counter()
        self.deadline = time.monotonic_ns() + int(max_seconds * 10**9)
        self.max_nodes, self.max_bytes = max_nodes, min(max_bytes, 16777216)
        if type(task) is not dict or set(task) != {'model','format','query','x0','box','D','bits','layers','extra'}:
            raise ValueError('schéma')
        if len(canonical(task)) > 262144:
            raise Budget('taille instance')
        if any(type(task[k]) is not list for k in ('layers','box','D','extra','x0','query')):
            raise ValueError('tableau attendu')
        if not task['query'] or any(type(r) is not list for k in ('box','D','extra') for r in task[k]):
            raise ValueError('structure')
        if task['format'] != 'MT1' or task['model'] != 'REAL_RELU':
            raise ValueError('profil')
        self.task = task
        self.box = [tuple(map(unpack, pair)) for pair in task['box']]
        dom = [tuple(map(unpack, pair)) for pair in task['D']]
        self.x0 = tuple(map(unpack, task['x0']))
        self.d = d = len(self.box)
        if not (1 <= d <= 4 and len(dom) == len(self.x0) == d):
            raise ValueError('dimension')
        if not all(l <= a <= x <= b <= h for (l, h), (a, b), x in zip(dom, self.box, self.x0)):
            raise Outside('domaine')
        self.net = []
        width = d
        if not (1 <= len(task['layers']) <= 3):
            raise ValueError('profondeur')
        for layer in task['layers']:
            if (type(layer) is not list or not (1 <= len(layer) <= 8)
                    or any(type(row) is not list or len(row) != width+1 for row in layer)):
                raise ValueError('couche')
            self.net.append([tuple(read_bits(v, task['bits']) for v in row) for row in layer])
            width = len(layer)
        self.zero = (ZERO,)*(d+1)
        self.eye = [tuple(F(i == j) for j in range(d+1)) for i in range(d)]
        H = []
        for v, (a, b) in zip(self.eye, self.box):
            H += [v[:-1]+(-a,), negate(v[:-1])+(b,)]
        V = {}
        for pos in it.product((0, 1), repeat=d):
            p = tuple(self.box[i][j] for i, j in enumerate(pos))
            v = normalize(integer_row(p+(ONE,)))
            V[v] = frozenset(i for i, r in enumerate(H) if form(r, p) == 0)
        if len(task['extra']) > 16:
            raise ValueError('trop de lignes')
        for row in task['extra']:
            r = tuple(map(unpack, row))
            if form(r, self.x0) < 0:
                raise Outside('ancre')
            V = cut(V, H, r)
            H.append(r)
        self.H, self.V = H, V
        self.bounds = None
        self.nom = self.x0
        self.ibp = self.box
        for i, layer in enumerate(self.net):
            self.nom = [form(r, self.nom) for r in layer]
            self.ibp = [enclosure(r, self.ibp) for r in layer]
            if i < len(self.net)-1:
                self.nom = [max(x, ZERO) for x in self.nom]
                self.ibp = [(max(a, ZERO), max(b, ZERO)) for a, b in self.ibp]

    def tick(self):
        if time.monotonic_ns() >= self.deadline:
            raise Budget('temps')
        if self.stats['nodes'] > self.max_nodes:
            raise Budget('nœuds')

    def lower(self, rows, verts, obj):
        """Minimum, témoin et preuve de la borne inférieure."""
        self.stats['objectives'] += 1
        cr = integer_row(obj)
        p = min(verts, key=lambda x: F(product(cr, x), x[-1]))
        pt = cart(p)
        opt = form(obj, pt)
        if not any(obj[:-1]):
            return opt, pt, []
        for indices in it.combinations(sorted(verts[p]), self.d):
            self.stats['bases'] += 1
            if self.stats['bases'] % 128 == 0:
                self.tick()
            dual = resolve([rows[i] for i in indices], obj[:-1])
            if dual is not None and min(dual) >= 0:
                return opt, pt, list(zip(indices, dual))
        raise ArithmeticError('aucune base duale valide')

    def leaf(self, rows, verts, outputs):
        self.stats['leaves'] += 1
        packet, values = [], []
        for y in outputs:
            pair, bounds = [], []
            for s, obj in ((1, y), (-1, negate(y))):
                value, pt, du = self.lower(rows, verts, obj)
                bounds.append(value*s)
                pair.append([[rational(v) for v in pt], encode_dual(du)])
            values.append(bounds)
            packet.append(pair)
        if self.bounds is None:
            self.bounds = values
        else:
            self.bounds = [[min(a, c), max(b, d)] for (a, b), (c, d) in zip(self.bounds, values)]
        return ['L', packet]

    def layer(self, idx, old, rows, verts):
        pre = list(add_layer(self.net[idx], old))
        if idx == len(self.net)-1:
            self.stats['nodes'] += 1
            self.tick()
            return self.leaf(rows, verts, pre)

        def step(j, out, H, V):
            if j == len(pre):
                return self.layer(idx+1, out, H, V)
            self.stats['nodes'] += 1
            self.tick()
            z = pre[j]
            low, high = enclosure(z, self.box)
            if low >= 0 or high <= 0:
                self.stats['skips'] += 1
                return ['+' if low >= 0 else '-', step(j+1, out+[z if low >= 0 else self.zero], H, V)]
            if self.local:
                # Démontrer l'implication sur la cellule sans éliminer de point.
                normal = integer_row(z)
                signs = [product(normal, v) for v in V]
                if min(signs) >= 0 or max(signs) <= 0:
                    active = min(signs) >= 0
                    obj = z if active else negate(z)
                    margin, _, du = self.lower(H, V, obj)
                    if margin < 0:
                        raise ArithmeticError('mauvaise implication')
                    self.stats['local'] += 1
                    return ['A' if active else 'Z', encode_dual(du),
                            step(j+1, out+[z if active else self.zero], H, V)]
            tree = ['S']
            self.stats['splits'] += 1
            for r, act in ((z, z), (negate(z), self.zero)):
                sub = cut(V, H, r)
                if sub:
                    tree.append(step(j+1, out+[act], H+[r], sub))
                else:
                    self.stats['nodes'] += 1
                    self.stats['farkas'] += 1
                    self.tick()
                    gap, _, dual = self.lower(H, V, negate(r))
                    if gap <= 0:
                        raise ArithmeticError('fausse exclusion')
                    vec = [(i, u/gap) for i, u in dual] + [(len(H), ONE/gap)]
                    tree.append(['X', encode_dual(vec)])
            return tree
        return step(0, [], rows, verts)

    def variation(self, bounds):
        return max(max(c-l, h-c) for c, (l, h) in zip(self.nom, bounds, strict=True))

    def prove(self):
        self.tick()
        q = self.task['query']
        if q[0] == 'EXACT' and len(q) == 1:
            fast = False
        elif q[0] == 'BOUND' and len(q) == 2 and unpack(q[1]) >= 0:
            fast = self.variation(self.ibp) <= unpack(q[1])
        elif q[0] == 'THRESHOLD' and len(q) == 2 and len(self.nom) == 1:
            l, h = self.ibp[0]
            fast = l > unpack(q[1]) or h <= unpack(q[1])
        else:
            raise ValueError('requête inconnue')
        if fast:
            self.stats['nodes'] += 1
            self.bounds = self.ibp
            tree = ['I']
        else:
            tree = self.layer(0, self.eye, self.H, self.V)
        self.tick()
        proof = dict(schema='MT1-P', instance=self.task, sha256=hashlib.sha256(canonical(self.task)).hexdigest(),
                     bounds=[[rational(a), rational(b)] for a, b in self.bounds],
                     variation=rational(self.variation(self.bounds)), tree=tree)
        data = canonical(proof)
        self.stats['bytes'] = len(data)
        if len(data) > self.max_bytes:
            raise Budget('octets')
        self.tick()
        return data


def load_task(raw):
    def forbidden(_):
        raise ValueError('nombre non autorisé')
    if len(raw) > 262144:
        raise Budget('taille instance')
    obj = json.loads(raw.decode('ascii'),parse_float=forbidden,parse_constant=forbidden)
    if raw != canonical(obj):
        raise ValueError('instance non canonique')
    return obj


def main():
    parser = argparse.ArgumentParser(description='MT1 • production exacte, aucun verdict sans vérificateur')
    parser.add_argument('instance', type=Path)
    parser.add_argument('proof', type=Path)
    parser.add_argument('--nodes', type=int, default=100000)
    parser.add_argument('--seconds', type=int, default=120)
    parser.add_argument('--bytes', type=int, default=16777216)
    parser.add_argument('--local', action='store_true', help='prouver les signes locaux par dualité')
    args = parser.parse_args()
    tmp = None
    try:
        if args.proof.exists():
            raise ValueError('destination existante, choisir un nom neuf')
        with args.instance.open('rb') as f:
            task = load_task(f.read(262145))
        g = Generator(task, args.nodes, args.seconds, args.bytes, local=args.local)
        result = g.prove()
        with tempfile.NamedTemporaryFile(dir=args.proof.parent, delete=False) as t:
            tmp = t.name
            t.write(result)
        g.tick()
        os.link(tmp, args.proof)
        print(json.dumps(dict(status='À REJOUER', metrics=g.stats), ensure_ascii=False))
    except Exception as e:
        print(json.dumps(dict(status='HORS_DOMAINE' if isinstance(e, Outside) else 'INCONCLUSIVE',
                              reason=str(e)), ensure_ascii=False))
        return 2
    finally:
        if tmp is not None:
            Path(tmp).unlink(missing_ok=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

