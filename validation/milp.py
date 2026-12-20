"""Comparateur optionnel. Aucun retour de cet oracle vers le chemin certifié."""
import csv
import sys
import warnings
import json
from fractions import Fraction as Q
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from .instances import generate
from verifier.check import check
from src.produce import Generator
from .instances import dump


def problem(net, box, extra):
    # Tous les paramètres du corpus de ces essais sont dyadiques.
    lo = [a for a, _ in box]
    hi = [b for _, b in box]
    itype = [0]*len(box)
    constraints = []
    def new(a, b, binary=False):
        idx = len(lo)
        lo.append(a)
        hi.append(b)
        itype.append(int(binary))
        return idx
    for row in extra:
        constraints.append((dict(enumerate(row[:-1])), -row[-1], np.inf))
    last = list(range(len(box)))
    for n, layer in enumerate(net):
        ys = []
        for row in layer:
            w = dict(zip(last, row[:-1], strict=True))
            b = row[-1]
            lower = b+sum(min(z*lo[k], z*hi[k]) for k, z in w.items())
            upper = b+sum(max(z*lo[k], z*hi[k]) for k, z in w.items())
            z = new(lower, upper)
            constraints.append(({**w, z:-1}, -b, -b))
            if n == len(net)-1 or lower >= 0:
                ys.append(z)
            elif upper <= 0:
                ys.append(new(0, 0))
            else:
                y = new(0, upper)
                a = new(0, 1, True)
                constraints.extend([({y:1,z:-1},0,np.inf),
                                    ({y:1,a:-upper},-np.inf,0),
                                    ({y:1,z:-1,a:-lower},-np.inf,-lower)])
                ys.append(y)
        last = ys
    A = np.zeros((len(constraints), len(lo)))
    L, U = [], []
    for i, (w, l, u) in enumerate(constraints):
        for j, v in w.items():
            A[i,j] = float(v)
        L.append(float(l))
        U.append(float(u))
    return Bounds(np.array(lo, float), np.array(hi, float)), LinearConstraint(A,L,U), itype, last


def run(stop=1000, tight=0):
    options = dict(mip_rel_gap=0, time_limit=10, threads=1)
    if tight:
        options["mip_feasibility_tolerance"] = 1e-9
    wr = csv.writer(sys.stdout)
    wr.writerow(['id','k','side','status','exact','approx','abs_err','outside_1e-7','witness_violation','forward_gap'])
    for i in range(stop):
        t, net, box, _, extra = generate(i)
        proof = Generator(t).prove()
        true = check(dump(t), proof)['bounds']
        bounds, C, integ, idx = problem(net, box, extra)
        for k, j in enumerate(idx):
            for side, s in enumerate((1,-1)):
                cost = np.zeros(len(integ))
                cost[j] = s
                with warnings.catch_warnings():
                    warnings.filterwarnings('ignore', message='Unrecognized options detected.*')
                    result = milp(cost, integrality=integ, bounds=bounds, constraints=C,
                                  options=options)
                v = true[k][side]
                row = [i,k,side,result.status,v]
                if result.status == 0:
                    y = result.fun*s
                    err = abs(y-float(Q(v)))
                    x = [Q.from_float(float(z)) for z in result.x[:len(box)]]
                    violations = [max(a-b, b-c, 0) for (a,c), b in zip(box,x)]
                    violations += [-sum(a*b for a,b in zip(w[:-1],x))-w[-1] for w in extra]
                    for depth, layer in enumerate(net):
                        x = [r[-1]+sum(a*b for a,b in zip(r[:-1],x)) for r in layer]
                        if depth < len(net)-1:
                            x = [max(a,0) for a in x]
                    row += [y,err,int(err>1e-7),float(max(violations)),float(abs(x[k]-Q.from_float(float(y))))]
                else:
                    row += ['']*5
                wr.writerow(row)
        sys.stdout.flush()


if __name__ == '__main__':
    run(*map(int, sys.argv[1:]))

