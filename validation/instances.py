"""Corpus déterministe externe. Ne partage pas le décodage du moteur."""
from fractions import Fraction as F
import random
import struct
import json

SEED = 441917


def q(x):
    v = F(x)
    return [str(v.numerator), str(v.denominator)]


def dump(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode('ascii')


def task(net, box, x0, extra=(), bits=32, query=None, domain=None):
    def literal(x):
        fmt = '>f' if bits == 32 else '>d'
        raw = struct.pack(fmt, float(x))
        if F.from_float(struct.unpack(fmt, raw)[0]) != x:
            raise ValueError('les données de génération doivent être représentables')
        return raw.hex()
    return dict(format='MT1', model='REAL_RELU', bits=bits,
                box=[[q(a), q(b)] for a, b in box],
                D=[[q(a), q(b)] for a, b in (domain or [(-2, 2)]*len(x0))],
                x0=list(map(q, x0)), extra=[list(map(q, r)) for r in extra],
                layers=[[[literal(t) for t in r] for r in layer] for layer in net],
                query=query or ['EXACT'])


def generate(i):
    # Plan complet 4 dimensions × 5 largeurs × 2 profondeurs × 5 familles × 5 répétitions.
    d = 1+i%4
    width = 4+(i//4)%5
    depth = 1+(i//20)%2
    mode = (i//40)%5
    rep = i//200
    rng = random.Random(SEED+i)
    bits = 32 if (mode+rep+width+depth+d)%2 else 64
    m = 1+((rep+width+depth+mode)%2)
    x0 = [F(rng.randrange(-3, 4), 8) for _ in range(d)]
    box = [(t-F(rng.randint(1, 8), 8), t+F(rng.randint(1, 8), 8)) for t in x0]
    extra = []
    if mode == 1:
        box[0] = (x0[0], x0[0])
    if mode == 2:
        # Somme des écarts nulle, singleton en dimension 1.
        extra = [(F(1),)*d+(-sum(x0),), (F(-1),)*d+(sum(x0),)]
    elif mode == 3:
        for j in range(2):
            normal = tuple(F(rng.randint(-3, 3)) for _ in range(d))
            offset = F(j+1, 7)-sum(a*b for a, b in zip(normal, x0))
            extra.append(normal+(offset,))
    elif mode == 4:
        box = [(t-F(1,32), t+F(1,32)) for t in x0]
    net = []
    n = d
    for new_width in [width]*depth+[m]:
        layer = [tuple(F(rng.randint(-16, 16), 8) for _ in range(n+1)) for _ in range(new_width)]
        net.append(layer)
        n = new_width
    return task(net, box, x0, extra, bits), net, box, x0, extra

