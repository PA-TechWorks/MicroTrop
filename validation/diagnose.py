"""Localiser les écarts MILP et conserver les solutions numériques pour audit."""
import csv
from fractions import Fraction as Q
import json
from pathlib import Path
import warnings
import numpy as np
from scipy.optimize import milp
from .milp import problem
from .instances import generate


def run():
    data = []
    with Path('results/milp.csv').open() as f:
        rows = [r for r in csv.DictReader(f) if r['outside_1e-7']=='1']
    for row in rows:
        i,k,side = (int(row[key]) for key in ('id','k','side'))
        t,n,b,x0,h = generate(i)
        B,C,T,L = problem(n,b,h)
        for tol in (1e-6,1e-9):
            c = np.zeros(len(T))
            c[L[k]] = 1-2*side
            with warnings.catch_warnings():
                warnings.filterwarnings('ignore', message='Unrecognized options detected.*')
                r = milp(c, integrality=T, constraints=C, bounds=B,
                         options=dict(mip_rel_gap=0, threads=1, time_limit=10, mip_feasibility_tolerance=tol))
            if r.status != 0:
                raise RuntimeError(i)
            err = np.maximum(0,np.maximum(C.lb-C.A@r.x,C.A@r.x-C.ub))
            data.append(dict(id=i,k=k,side=side,mip_feasibility_tolerance=tol,
                             val=r.fun*(1-2*side),exact=row['exact'],solution=r.x.tolist(),
                             worst_row=int(np.argmax(err)),worst_row_violation=float(np.max(err)),
                             worst_bound_violation=float(max(0,max(B.lb-r.x),max(r.x-B.ub))),
                             worst_integrality_violation=float(max([abs(round(x)-x) for x,g in zip(r.x,T) if g]+[0]))))
    print(json.dumps(data,indent=2))


if __name__ == '__main__':
    run()

