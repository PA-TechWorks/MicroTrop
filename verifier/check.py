"""MT1-P. Vérificateur autonome, sans solveur, sans import du producteur."""
from fractions import Fraction
import hashlib
import json
import re
import sys
import time


class Invalid(Exception):
    pass


class Outside(Invalid):
    pass


def require(ok, msg='format incorrect'):
    if not ok:
        raise Invalid(msg)


def domain(ok, msg):
    if not ok:
        raise Outside(msg)


def seq(a, n=None):
    require(type(a) is list and (n is None or len(a) == n), 'arité')
    return a


def pack(a):
    return json.dumps(a, separators=(',', ':'), sort_keys=True, ensure_ascii=True).encode('ascii')


def parse(raw, limit):
    require(type(raw) is bytes and 0 < len(raw) <= limit, 'taille')
    def no(_):
        raise Invalid('nombre non autorisé')
    def integer(s):
        require(len(s) <= 6, 'entier trop long')
        return int(s)
    obj = json.loads(raw.decode('ascii'), parse_float=no, parse_int=integer, parse_constant=no)
    # La réimpression unique rejette aussi toute clé dupliquée.
    require(type(obj) is dict and pack(obj) == raw, 'JSON non canonique')
    return obj


def number(pair):
    a, b = seq(pair, 2)
    require(all(type(x) is str and 0 < len(x) <= 2048 for x in pair), 'taille rationnel')
    require(re.fullmatch(r'0|-?[1-9][0-9]*', a) and re.fullmatch(r'[1-9][0-9]*', b), 'entier mal écrit')
    v = Fraction(int(a), int(b))
    require(v.denominator == int(b), 'fraction non réduite')
    return v


def weight(x, size):
    require(type(x) is str and len(x) == size//4 and re.fullmatch('[a-f0-9]+', x), 'mot IEEE')
    # Décodage textuel indépendant. La conversion flottante native n’intervient pas.
    bits = ''.join(format(int(ch, 16), '04b') for ch in x)
    split, bias = (9, 127) if size == 32 else (12, 1023)
    exp = int(bits[1:split], 2)
    domain(exp <= 2*bias, 'paramètre non fini')
    mantissa = int(('1' if exp else '0')+bits[split:], 2)
    power = (exp or 1) - bias - (size-split)
    mantissa *= -1 if bits[0] == '1' else 1
    return Fraction(mantissa << max(power, 0), 1 << max(0, -power))


def values(v, n):
    return tuple(number(x) for x in seq(v, n))


def linear(f, x):
    return sum((c*t for c, t in zip(f[:-1], x, strict=True)), f[-1])


def scale(f, s):
    return tuple(c*s for c in f)


def bound(f, limits):
    lo = f[-1]
    hi = f[-1]
    for a, (u, v) in zip(f[:-1], limits, strict=True):
        p, q = a*u, a*v
        lo += min(p, q)
        hi += max(p, q)
    return (lo, hi)


def direct(layers, x):
    for i, layer in enumerate(layers):
        out = tuple(linear(w, x) for w in layer)
        x = tuple(max(Fraction(), t) for t in out) if i+1 < len(layers) else out
    return x


def display_nominal(q):
    """La valeur calculée peut être plus longue que les littéraux MT1-P."""
    def decimal(n):
        sign = '-' if n < 0 else ''
        n = abs(n)
        parts = []
        block = 10**500
        while n >= block:
            n, low = divmod(n, block)
            parts.append(str(low).zfill(500))
        return sign + str(n) + ''.join(reversed(parts))
    a = decimal(q.numerator)
    return a if q.denominator == 1 else a + '/' + decimal(q.denominator)


def combination(H, sparse, dim):
    total = [Fraction()]*(dim+1)
    last = -1
    require(len(seq(sparse)) <= len(H))
    for atom in sparse:
        ix, coef = seq(atom, 2)
        require(type(ix) is int and last < ix < len(H), 'indice dual')
        last = ix
        v = number(coef)
        require(v > 0, 'multiplicateur non positif')
        for k, a in enumerate(H[ix]):
            total[k] += a*v
    return tuple(total)


def read_expected(raw):
    t = parse(raw, 262144)
    require(set(t) == {'format', 'model', 'bits', 'layers', 'x0', 'D', 'box', 'extra', 'query'})
    require(t['format'] == 'MT1' and t['model'] == 'REAL_RELU', 'profil non couvert')
    size = t['bits']
    require(type(size) is int and size in (32, 64))
    d = len(seq(t['x0']))
    require(1 <= d <= 4, 'budget dimension')
    x0 = values(t['x0'], d)
    box = tuple(values(pair, 2) for pair in seq(t['box'], d))
    D = tuple(values(pair, 2) for pair in seq(t['D'], d))
    rows, inputs = [], []
    for i, ((a, b), (L, U)) in enumerate(zip(box, D, strict=True)):
        domain(L <= a <= x0[i] <= b <= U, 'boîte ou ancre hors domaine')
        e = tuple(Fraction(int(j == i)) for j in range(d))
        rows.extend([e+(-a,), scale(e, -1)+(b,)])
        inputs.append(e+(Fraction(),))
    require(len(seq(t['extra'])) <= 16)
    for r in t['extra']:
        h = values(r, d+1)
        domain(linear(h, x0) >= 0, 'ancre hors polytope')
        rows.append(h)
    require(1 <= len(seq(t['layers'])) <= 3)
    net = []
    n = d
    for L in t['layers']:
        require(1 <= len(seq(L)) <= 8)
        net.append(tuple(tuple(weight(w, size) for w in seq(row, n+1)) for row in L))
        n = len(L)
    q = seq(t['query'])
    if q == ['EXACT']:
        target = None
    else:
        op, literal = seq(q, 2)
        target = number(literal)
        require((op == 'BOUND' and target >= 0) or (op == 'THRESHOLD' and n == 1), 'requête')
    return d, x0, box, rows, inputs, net, q[0], target


def check(raw_task, raw_proof, *, nodes=100000, seconds=120):
    end = time.monotonic_ns() + int(seconds*10**9)
    d, x0, box, root, inputs, net, op, target = read_expected(raw_task)
    doc = parse(raw_proof, 16777216)
    require(set(doc) == {'schema','instance','sha256','bounds','variation','tree'})
    require(doc['schema'] == 'MT1-P' and pack(doc['instance']) == raw_task, 'instance différente')
    require(doc['sha256'] == hashlib.sha256(raw_task).hexdigest(), 'empreinte')
    counters = dict(nodes=0, leaves=0, duals=0, farkas=0)
    m = len(net[-1])
    nominal = direct(net, x0)
    best = [[None, None] for _ in range(m)]
    zero = (Fraction(),)*(d+1)

    def visit(t, H, layer, prior, done):
        counters['nodes'] += 1
        require(counters['nodes'] <= nodes and time.monotonic_ns() < end, 'budget de rejeu')
        require(len(seq(t)) > 0)
        tag = t[0]
        if tag == 'X':
            _, mult = seq(t, 2)
            result = combination(H, mult, d)
            require(result[:-1] == zero[:-1] and result[-1] < 0, 'Farkas')
            counters['farkas'] += 1
            return
        if layer < len(net)-1 and len(done) == len(net[layer]):
            layer, prior, done = layer+1, done, []
        def substitute(row):
            a = [Fraction()]*d+[row[-1]]
            for w, y in zip(row[:-1], prior, strict=True):
                if w:
                    for k in range(d+1):
                        a[k] += w*y[k]
            return tuple(a)
        if layer == len(net)-1:
            require(tag == 'L', 'feuille attendue')
            _, data = seq(t, 2)
            counters['leaves'] += 1
            for k, pair in enumerate(seq(data, m)):
                affine = substitute(net[layer][k])
                for i, side in enumerate(seq(pair, 2)):
                    point, vector = seq(side, 2)
                    x = values(point, d)
                    require(all(linear(r, x) >= 0 for r in H), 'témoin hors cellule')
                    value = linear(affine, x)
                    require(direct(net, x)[k] == value, 'réévaluation')
                    # Le minorant est y(x)-y(x*) >= 0, le majorant son opposé.
                    expected = affine[:-1]+(affine[-1]-value,)
                    require(combination(H, vector, d) == scale(expected, 1-2*i), 'dualité')
                    counters['duals'] += 1
                    prev = best[k][i]
                    if prev is None or (value < prev[0] if i == 0 else value > prev[0]):
                        best[k][i] = (value, x)
            return
        z = substitute(net[layer][len(done)])
        if tag in ('A', 'Z'):
            _, mul, child = seq(t, 3)
            implied = z if tag == 'A' else scale(z, -1)
            lower = combination(H, mul, d)
            require(lower[:-1] == implied[:-1] and lower[-1] <= implied[-1],
                    'preuve locale de signe incorrecte')
            counters['implications'] = counters.get('implications', 0) + 1
            visit(child, H, layer, prior, done+[z if tag == 'A' else zero])
            return
        if tag == 'S':
            _, yes, no = seq(t, 3)
            visit(yes, H+[z], layer, prior, done+[z])
            visit(no, H+[scale(z, -1)], layer, prior, done+[zero])
            return
        require(tag in ('+', '-'), 'branche absente ou prématurée')
        _, child = seq(t, 2)
        lo, hi = bound(z, box)
        require((lo >= 0 if tag == '+' else hi <= 0), 'signe non prouvé')
        visit(child, H, layer, prior, done+[z if tag == '+' else zero])

    filtered = doc['tree'] == ['I']
    if filtered:
        require(op != 'EXACT' and nodes >= 1, 'filtre insuffisant')
        counters['nodes'] = 1
        limits = box
        for depth, layer in enumerate(net):
            limits = [bound(r, limits) for r in layer]
            if depth < len(net)-1:
                limits = [(max(a, Fraction()), max(b, Fraction())) for a, b in limits]
    else:
        visit(doc['tree'], root, 0, inputs, [])
        require(counters['leaves'] >= 1, 'racine déclarée vide')
        limits = [(a[0], b[0]) for a, b in best]
    require(tuple(limits) == tuple(values(p, 2) for p in seq(doc['bounds'], m)), 'bornes annoncées')
    S = max(max(h-c, c-l) for (l, h), c in zip(limits, nominal, strict=True))
    require(number(doc['variation']) == S, 'variation annoncée')
    label = 'CERTIFIÉ sous H_P'
    status = 'EXTREMA EXACTS'
    if op == 'BOUND':
        if S > target:
            require(not filtered, 'filtre indécis')
            label, status = 'RÉFUTATION SUR P', 'DÉPASSEMENT PROUVÉ'
        else:
            status = 'BORNE RESPECTÉE'
    elif op == 'THRESHOLD':
        lo, hi = limits[0]
        if lo > target:
            status = 'STABLE signalé'
        elif hi <= target:
            status = 'STABLE non signalé'
        else:
            require(not filtered, 'filtre indécis')
            label, status = 'RÉFUTATION SUR P', 'INSTABLE prouvé sur P'
    require(time.monotonic_ns() < end, 'temps de rejeu')
    return dict(verdict=label, property=status, profile='réel idéal MT1',
                hypothesis='H_P : P contient toutes les perturbations admissibles. Les témoins portent sur P.',
                instance=doc['sha256'], method='IBP' if filtered else 'EXACT',
                bounds=[[str(a), str(b)] for a, b in limits], nominal=list(map(display_nominal, nominal)),
                variation=str(S), variation_kind='majoration' if filtered else 'maximum atteint',
                witnesses=None if filtered else [[list(map(str, x)) for _, x in pair] for pair in best],
                checks=counters)


def main():
    if len(sys.argv) != 3:
        print('usage: python3 -I -S check.py INSTANCE PREUVE', file=sys.stderr)
        return 2
    try:
        with open(sys.argv[1], 'rb') as src, open(sys.argv[2], 'rb') as proof:
            report = check(src.read(262145), proof.read(16777217))
    except Exception as error:
        print(json.dumps({'verdict': 'HORS_DOMAINE' if isinstance(error, Outside) else 'INCONCLUSIVE',
                          'reason': str(error)}, ensure_ascii=False))
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())

