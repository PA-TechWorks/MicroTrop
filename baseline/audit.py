"""Audit de la fiche MicroTrop. Cas synthétiques. Aucun solveur dans l'énumérateur."""
from fractions import Fraction as Q
from itertools import combinations
from functools import lru_cache
from collections import Counter
import ctypes as C
from ctypes.util import find_library
import sys, random, json, os
import numpy as np

if not __debug__:
    raise RuntimeError("Les assertions doivent être activées.")
seed = 440319
rng = random.Random(seed)
Z = Q(0)
one = Q(1)
stats = Counter()

def dot(a, x):
    return sum((u*v for u,v in zip(a,x,strict=True)), Z)

def val(f,x):
    return dot(f[:-1],x) + f[-1]

def lin(w,b,fs):
    y = [dot(w,col) for col in zip(*fs,strict=True)]
    y[-1] += b
    return tuple(y)

def unit(i,d):
    return tuple(Q(i==j) for j in range(d))

def neg(v):
    return tuple(-t for t in v)

@lru_cache(maxsize=16384)
def solve(rows):
    # Intersection de d hyperplans indépendants, lignes (a,b) avec ax <= b.
    n=len(rows)
    a=list(map(list,rows))
    for j in range(n):
        k=next((i for i in range(j,n) if a[i][j]),None)
        if k is None:
            return None
        a[k],a[j]=a[j],a[k]
        a[j]=[v/a[j][j] for v in a[j]]
        for i in range(n):
            if i!=j and a[i][j]:
                a[i]=[t-a[i][j]*s for t,s in zip(a[i],a[j])]
    return tuple(row[-1] for row in a)

def feasible(x,H):
    return all(dot(r[:-1],x)<=r[-1] for r in H)

def vertices(H,d):
    return {p for rows in combinations(H,d) if (p:=solve(rows)) is not None and feasible(p,H)}

def cells(N,H,d):
    # Les anciens sommets conservés et les intersections avec la nouvelle face suffisent.
    zero=(Z,)*(d+1)
    def layer(l,hs,vs,fs):
        pre=tuple(lin(w,b,fs) for w,b in N[l])
        if l+1==len(N):
            yield vs,pre
            return
        def step(i,h,v,out):
            if i==len(pre):
                yield from layer(l+1,h,v,out)
                return
            f=pre[i]
            a=f[:-1]+(-f[-1],)
            level={p:val(f,p) for p in v}
            face={p for p,t in level.items() if not t}
            if min(level.values())<0<max(level.values()):
                for eqs in combinations(h,d-1):
                    p=solve(eqs+(a,))
                    if p is not None and feasible(p,h):
                        face.add(p)
            for s,row,res in ((1,neg(a),f),(-1,a,zero)):
                side=face | {p for p,t in level.items() if t*s>0}
                if side:
                    yield from step(i+1,h+(row,),side,out+(res,))
        yield from step(0,hs,vs,())
    yield from layer(0,H,vertices(H,d),tuple(unit(i,d)+(Z,) for i in range(d)))

def exact(net,x):
    hist=[]
    for j,L in enumerate(net):
        x=tuple(dot(w,x)+b for w,b in L)
        if j+1<len(net):
            x=tuple(max(a,Z) for a in x)
        hist.append(x)
    return hist

def interval(net,box,p):
    hist=[]
    E=[Z]*len(box)
    for j,L in enumerate(net):
        n=len(box)
        g=Q(n+1,2**p-n-1)
        M=[max(abs(l),abs(u)) for l,u in box]
        out=[]; err=[]
        for w,b in L:
            v=[abs(t) for t in w]
            lo=b+sum(min(t*l,t*u) for t,(l,u) in zip(w,box))
            hi=b+sum(max(t*l,t*u) for t,(l,u) in zip(w,box))
            if j+1<len(net):
                lo,hi=max(lo,Z),max(hi,Z)
            out.append((lo,hi))
            err.append(dot(v,E)+g*(dot(v,M)+dot(v,E)+abs(b)))
        E,box=err,out
        hist.append((box,E))
    return hist

def rat(x):
    return Q.from_float(float(x))

def numeric(net,x,typ,reverse):
    # Produit puis addition, arrondis séparément. Le biais est ajouté en dernier.
    def conv(t):
        v=typ(float(t))
        assert rat(v)==t
        return v
    x=list(map(conv,x))
    hist=[]
    for j,L in enumerate(net):
        y=[]
        for w,b in L:
            s=typ(0)
            for i in (reversed(range(len(w))) if reverse else range(len(w))):
                t=conv(w[i])*x[i]
                s=s+t
                assert type(s) is typ and type(t) is typ
            s=s+conv(b)
            y.append(max(typ(0),s) if j+1<len(net) else s)
        x=y
        hist.append(tuple(map(rat,y)))
    return hist

# Seule dépendance du deuxième oracle : API C de libz3, sans z3py.
lib=C.CDLL(os.getenv('Z3_LIB') or find_library('z3') or 'libz3.so.4')
ptr=C.c_void_p
def bind(name,out,*args):
    f=getattr(lib,'Z3_'+name)
    f.argtypes=args; f.restype=out
    return f
mkcfg=bind('mk_config',ptr)
mkctx=bind('mk_context',ptr,ptr)
delcfg=bind('del_config',None,ptr)
delctx=bind('del_context',None,ptr)
ev=bind('eval_smtlib2_string',C.c_char_p,ptr,C.c_char_p)
version=bind('get_full_version',C.c_char_p)().decode()

def smt(t):
    if t<0:
        return '(- '+smt(-t)+')'
    return f'(/ {t.numerator} {t.denominator})' if t.denominator!=1 else str(t.numerator)

def zcheck(N,H,d,lo,hi,nom,S):
    lines=['(set-logic QF_LRA)','(set-option :timeout 10000)']
    xs=[f'x{i}' for i in range(d)]
    lines.extend(f'(declare-const {x} Real)' for x in xs)
    def affine(w,b):
        return '(+ '+smt(b)+' '+' '.join(f'(* {smt(t)} {x})' for t,x in zip(w,xs,strict=True))+')'
    for row in H:
        lines.append(f'(assert (<= {affine(row[:-1],Z)} {smt(row[-1])}))')
    for j,L in enumerate(N):
        ys=[]
        for k,(w,b) in enumerate(L):
            v=f'v{j}_{k}'; y=f'y{j}_{k}'
            lines.append(f'(define-fun {v} () Real {affine(w,b)})')
            op=v if j+1==len(N) else f'(ite (> {v} 0) {v} 0.0)'
            lines.append(f'(define-fun {y} () Real {op})')
            ys.append(y)
        xs=ys
    want=[]
    def check(prop,ans):
        lines.extend(['(push 1)',f'(assert {prop})','(check-sat)','(pop 1)'])
        want.append(ans)
    for y,l,h in zip(xs,lo,hi):
        check(f'(< {y} {smt(l)})','unsat')
        check(f'(> {y} {smt(h)})','unsat')
        check(f'(= {y} {smt(l)})','sat')
        check(f'(= {y} {smt(h)})','sat')
    for a,b,ans in [('>','<','unsat'),('>=','<=','sat')]:
        disj=' '.join(f'({a} {y} {smt(c+S)}) ({b} {y} {smt(c-S)})' for y,c in zip(xs,nom))
        check('(or '+disj+')',ans)
    cfg=mkcfg(); ctx=mkctx(cfg); delcfg(cfg)
    try:
        got=ev(ctx,'\n'.join(lines).encode()).decode().split()
        assert got==want,(got,want,lines)
    finally:
        delctx(ctx)
    stats['sat']+=want.count('sat'); stats['unsat']+=want.count('unsat')

def instance(i):
    d=1+i%3; mode=i//3%5; typ=(np.float32,np.float64)[i//15%2]
    depth=1+(i//30)%2; m=1+(i//60)%2
    box=[(-Q(rng.randint(1,8),8),Q(rng.randint(1,8),8)) for _ in range(d)]
    if mode==1:
        box[0]=(Z,Z)
    if mode==2 and d>=2:
        box[1]=box[0]
    H=tuple(row for j,(l,u) in enumerate(box) for row in (unit(j,d)+(u,),neg(unit(j,d))+(-l,)))
    if mode==2 and d>=2:
        r=(one,-one)+(Z,)*(d-1)
        H+=(r,neg(r))
    if mode==3:
        H+=((one,)*d+(Q(1,5),),)
    if mode==4:
        H+=((one,)*d+(Z,),(-one,)*d+(Z,))
    def draw():
        return rat(typ(rng.uniform(-2,2)))
    N=[]; width=d
    for new in ([2+(i//120)%3]+([2+(i//360)%2] if depth==2 else [])+[m]):
        N.append([(tuple(draw() for _ in range(width)), draw() if i%7 else Z) for _ in range(new)])
        width=new
    return N,H,box,typ

def run(i):
    N,H,box,typ=instance(i); d=len(box)
    x0=(Z,)*d; nom=exact(N,x0)[-1]
    B=interval(N,box,24 if typ==np.float32 else 53)
    values=[]; count=0
    for vertices_,fs in cells(N,H,d):
        count+=1
        for v in sorted(vertices_):
            y=tuple(val(f,v) for f in fs)
            assert feasible(v,H) and y==exact(N,v)[-1]
            for z in v+y:
                stats['bits_num_max_sommets_et_sorties']=max(stats['bits_num_max_sommets_et_sorties'],z.numerator.bit_length())
                stats['bits_den_max_sommets_et_sorties']=max(stats['bits_den_max_sommets_et_sorties'],z.denominator.bit_length())
            values.append(y)
    assert count>0
    stats['feuilles']+=count
    stats['max_feuilles']=max(count,stats['max_feuilles'])
    stats['sommets_avec_multiplicite']+=len(values)
    lo=list(map(min,zip(*values))); hi=list(map(max,zip(*values)))
    for l,h,(lb,ub) in zip(lo,hi,B[-1][0]):
        assert lb<=l<=h<=ub
        stats['sorties']+=1
        stats['sorties_intervalle_strict']+=int(lb<l or h<ub)
    S=max(max(c-l,h-c) for c,l,h in zip(nom,lo,hi))
    zcheck(N,H,d,lo,hi,nom,S)
    # Points dyadiques faisables, y compris domaines de dimension nulle.
    pts={x0}
    for _ in range(12):
        x=[l+(u-l)*Q(rng.randrange(1025),1024) for l,u in box]
        if i//3%5==2 and d>=2:
            x[1]=x[0]
        if i//3%5==4:
            x[-1]=-sum(x[:-1],Z)
        if feasible(x,H):
            pts.add(tuple(x))
    for rev in [False,True]:
        ref=numeric(N,x0,typ,rev)[-1]
        for x in sorted(pts):
            ground=exact(N,x)
            test=numeric(N,x,typ,rev)
            stats['evaluations_'+typ.__name__]+=1
            for y,q,(bounds,errs) in zip(ground,test,B):
                for a,b,(l,h),e in zip(y,q,bounds,errs):
                    assert l<=a<=h and abs(a-b)<=e
                    stats['comparaisons_scalaires']+=1
                    stats['erreurs_non_nulles']+=int(a!=b)
            for y,r,c,e in zip(test[-1],ref,nom,B[-1][1]):
                assert abs(y-r)<=S+2*e and abs(y-c)<=S+e
    stats['reseaux']+=1
    stats['dimension_'+str(d)]+=1
    solve.cache_clear()

if __name__=='__main__':
    np.seterr(all='raise')
    for i in range(int(sys.argv[1]) if len(sys.argv)>1 else 1440):
        run(i)
    print(json.dumps(dict(python=sys.version.split()[0],numpy=np.__version__,z3=version,
                          graine=seed,resultats=stats),sort_keys=True,indent=2))
