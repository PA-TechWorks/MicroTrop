"""Contrôle du rayon corrigé sur P_t=t[-1,1]^d, bruit fixe,
une couche de deux ReLU. LP exacts par sommets, oracle SMT sur réseau direct."""
from itertools import product
from collections import Counter
import json, random
from audit import (Q, Z, one, unit, neg, vertices, exact, val, lin,
                   smt, mkcfg, mkctx, delcfg, delctx, ev, version)
rng=random.Random(4407)
stats=Counter()

def test(i):
    d=1+i%3
    draw=lambda:Q(rng.randint(-6,6),4)
    layer=[(tuple(draw() for _ in range(d)),draw()) for _ in range(2)]
    out=((draw(),draw()),draw())
    f0=exact([layer,[out]],(Z,)*d)[-1][0]
    eta=Q(i//3%2,8)
    margin=Q(i//6%2,16)
    tau=f0+[Z,Q(1,4),Q(-1,4),Q(1,2),Q(-1,2)][i//12%5]
    high=f0>tau
    c=tau+margin if high else tau-margin
    # ensemble mauvais = y<=c si positif, y>c sinon
    rows=[(Z,)*d+(-one,Z),(Z,)*d+(one,one)]
    for j in range(d):
        for s in (-one,one):
            rows.append(tuple(s*v for v in unit(j,d))+(-one,eta))
    all_r=[]
    for mask in product([False,True],repeat=2):
        H=rows.copy(); acts=[]
        for (w,b),flag in zip(layer,mask):
            row=w+(Z,-b)
            H.append(neg(row) if flag else row)
            acts.append(w+(b,) if flag else (Z,)*(d+1))
        a=lin(*out,acts)
        bad=a[:-1]+(Z,c-a[-1])
        vs=vertices(tuple(H+[bad if high else neg(bad)]),d+1)
        if not vs or (not high and max(val(a,v[:-1]) for v in vs)<=c):
            continue
        r=min(v[-1] for v in vs)
        closed_hit=high or any(v[-1]==r and val(a,v[:-1])>c for v in vs)
        all_r.append((r,closed_hit))
    R=min((r for r,_ in all_r),default=None)
    hit=any(hit and r==R for r,hit in all_r)
    # Oracle direct : tester l'absence de violation avant R et l'atteinte.
    # Pour l'infimum ouvert, chaque t>R admet une violation par monotonie.
    # L'élimination quantifiée demande s'il existe un t>R sans violation.
    xs=[f'x{j}' for j in range(d)]
    def linear(w,b,vs):
        return '(+ '+smt(b)+' '+' '.join(f'(* {smt(q)} {x})' for q,x in zip(w,vs))+')'
    us=[linear(w,b,xs) for w,b in layer]
    y=linear(*out,[f'(ite (> {z} 0) {z} 0.0)' for z in us])
    box=' '.join(f'(<= {s} (+ t {smt(eta)}))' for x in xs for s in [x,'(- '+x+')'])
    fail=f"(and {box} ({'<=' if high else '>'} {y} {smt(c)}))"
    txt=['(set-logic LRA)','(set-option :timeout 10000)','(declare-const t Real)',
         '(assert (and (>= t 0) (<= t 1)))']
    txt.extend(f'(declare-const {x} Real)' for x in xs)
    expected=[]
    def check(p,e):
        txt.extend(['(push 1)',f'(assert {p})','(check-sat-using (then simplify qe smt))','(pop 1)'])
        expected.append(e)
    if R is None:
        check(fail,'unsat'); stats['vide']+=1
    else:
        check(f'(and (< t {smt(R)}) {fail})','unsat')
        check(f'(and (= t {smt(R)}) {fail})','sat' if hit else 'unsat')
        check(fail,'sat')
        binders=' '.join(f'({x} Real)' for x in xs)
        check(f'(and (> t {smt(R)}) (not (exists ({binders}) {fail})))','unsat')
        stats['atteint' if hit else 'infimum_non_atteint']+=1
    cfg=mkcfg(); ctx=mkctx(cfg); delcfg(cfg)
    try:
        got=ev(ctx,'\n'.join(txt).encode()).decode().split()
        assert got==expected,(i,got,expected,txt)
    finally:
        delctx(ctx)
    stats['requetes']+=len(expected)
    stats['reseaux']+=1
    stats['positifs' if high else 'non_positifs']+=1

if __name__=='__main__':
    for i in range(120):
        test(i)
    print(json.dumps(dict(graine=4407,z3=version,resultats=stats),sort_keys=True,indent=2))
