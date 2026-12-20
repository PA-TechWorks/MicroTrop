"""Profils expérimentaux des deux références. Jamais invoqué par le vérificateur."""
from fractions import Fraction as Q
import math
from collections import Counter
import json
import random
import numpy as np
from decimal import Decimal, localcontext
from baseline import audit


def dom_log(a, N=16):
    k = a.numerator.bit_length()-a.denominator.bit_length()
    if a < Q(2)**k:
        k -= 1
    v = a/Q(2)**k
    def series(v):
        z = (v-1)/(v+1)
        s = 2*sum(z**(2*i+1)/(2*i+1) for i in range(N))
        r = 2*z**(2*N+1)/((2*N+1)*(1-z*z))
        return s,s+r
    L,U = series(v)
    l,u = series(Q(2))
    return L+min(k*l,k*u), U+max(k*l,k*u)


def logs():
    rng = random.Random(448899)
    points = [Q(1),Q(2),Q(1,2),Q(1,10**40),Q(10**40)]
    points += [Q(rng.randrange(1,1000000),rng.randrange(1,1000000))*Q(2)**rng.randint(-80,80)
               for _ in range(995)]
    with localcontext() as c:
        c.prec = 100
        for p in points:
            a,b = dom_log(p)
            ref = Q((Decimal(p.numerator)/Decimal(p.denominator)).ln())
            if not (a<=ref<=b):
                raise ArithmeticError(p)
    return len(points)


def run():
    np.seterr(all='raise')
    stats = Counter()
    r = random.Random(4497)
    for i in range(1000):
        d = 1+i%4
        typ,p = (np.float32,24) if i//4%2==0 else (np.float64,53)
        base = 2**(p-1)
        def read(x):
            # Le brut rationnel est converti au format cible avant soustraction.
            return Q.from_float(float(typ(float(base+x))-typ(base)))
        def param():
            return Q.from_float(float(typ(r.uniform(-2,2))))
        x0 = tuple(Q(r.randint(-8,8),8) for _ in range(d))
        x = tuple(u+Q(r.randint(-8,8),8) for u in x0)
        v0 = tuple(map(read,x0))
        v = tuple(map(read,x))
        err = Q(1,2)
        assert all(abs(a-b)<=err for a,b in zip(x0+x,v0+v))
        # P est une boîte couvrant x0 et x. Même erreur de lecture pour les deux appels.
        B = [(min(a,b)-err,max(a,b)+err) for a,b in zip(x,x0)]
        B0 = [(a-err,a+err) for a in x0]
        network = []
        prev = d
        for n in ([4,2] if i//8%2 else [5,4,2]):
            network.append([(tuple(param() for _ in range(prev)),param()) for _ in range(n)])
            prev = n
        info = audit.interval(network,B,p)
        info0 = audit.interval(network,B0,p)
        ah = audit.numeric(network,v,typ,False)
        ah0 = audit.numeric(network,v0,typ,True)
        y = audit.exact(network,v)
        y0 = audit.exact(network,v0)
        for actual,real,bounds in ((ah,y,info),(ah0,y0,info0)):
            for layer,ground,(_,errors) in zip(actual,real,bounds):
                for a,b,e in zip(layer,ground,errors):
                    assert abs(a-b)<=e
                    stats['nonzero_errors'] += int(a!=b)
                    stats['scalar_checks'] += 1
        for k,(a,b) in enumerate(zip(ah[-1],ah0[-1])):
            lo,hi = info[-1][0][k]
            l0,h0 = info0[-1][0][k]
            e = info[-1][1][k]
            e0 = info0[-1][1][k]
            assert abs(a-b) <= max(hi-l0,h0-lo)+e+e0
            assert abs(a-b) <= max(hi-y0[-1][k],y0[-1][k]-lo)+e+e0
            assert abs(a-y0[-1][k]) <= max(hi-y0[-1][k],y0[-1][k]-lo)+e
            stats['pairs_per_output'] += 1
        stats[typ.__name__] += 1
        stats['moved_nominal'] += int(v0!=x0)
    print(json.dumps(dict(profile='sequential', counts=stats, log_checks=logs()),indent=2))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('activer les assertions')
    run()

