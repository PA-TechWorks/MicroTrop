"""Démonstration C, score scalaire idéal. Entraînement et évaluations hors noyau."""
import csv
import json
from pathlib import Path
from collections import Counter
from fractions import Fraction as F
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import IsolationForest
from sklearn.metrics import average_precision_score
from .instances import q,dump,task
from .campaign import original_functions
from baseline import audit
from src.produce import Generator
from verifier.check import check

SEED = 445100
OUT = Path('results')
RAD = F(1,32)


def population(seed,n):
    rng = np.random.default_rng(seed)
    y = np.arange(n) < n//10
    x = rng.normal(0,0.22,(n,2))
    x[:,0] += rng.choice([-0.43,0.43],size=n)
    x[:n//10] += rng.choice([-1.,1.],size=(n//10,2))*np.array([0.38,0.73])
    # La grille dyadique fait partie du générateur.
    x = np.rint(1024*x)/1024
    idx = rng.permutation(n)
    return x[idx],y[idx].astype(int)


def train(x,y):
    # Une couche de huit ReLU, perte logistique pondérée et gradient par lot complet.
    rng = np.random.default_rng(SEED+10)
    W = rng.normal(0,0.65,(2,8))
    b = rng.normal(0,0.15,8)
    w = rng.normal(0,0.35,8)
    c = 0.
    weights = np.where(y>0,9.,1.)
    weights /= weights.sum()
    for _ in range(1200):
        act = np.maximum(0,x@W+b)
        val = act@w+c
        ds = weights*(1/(1+np.exp(-val))-y)
        dz = ds[:,None]*w[None,:]*(act>0)
        W -= 0.25*(x.T@dz)
        b -= 0.25*dz.sum(0)
        w -= 0.25*(act.T@ds)
        c -= 0.25*ds.sum()
    def f(v):
        return F.from_float(float(np.float32(v)))
    return [[(f(u),f(v),f(t)) for (u,v),t in zip(W.T,b)], [tuple(map(f,w))+(f(c),)]]


def score_net(net,x):
    return [audit.exact(net, tuple(map(F,row)))[-1][0] for row in x]


def threshold(s,y):
    # F1 maximal sur validation pour score > seuil. À égalité, seuil le plus haut.
    blocks = Counter(s)
    counts = Counter(t for t, label in zip(s,y) if label)
    tp = total = 0
    positives = int(sum(y))
    candidates = []
    for t in sorted(blocks,reverse=True):
        candidates.append((F(2*tp,positives+total),t))
        tp += counts[t]
        total += blocks[t]
    candidates.append((F(2*tp,positives+total),min(blocks)-1))
    return max(candidates)[1]


def evaluate(y,s,t):
    v = [a>t for a in s]
    tp = int(sum(flag and label==1 for flag,label in zip(v,y)))
    marked = int(sum(v))
    n = int(sum(y))
    return dict(threshold=str(t), positives=marked, tp=tp,
                precision=tp/marked if marked else None, recall=tp/n, F1=2*tp/(n+marked),
                AP=float(average_precision_score(y,list(map(float,s)))))


def run():
    x,y = population(SEED,3000)
    xv,yv = population(SEED+1,1000)
    normal = x[y==0]
    center = np.median(normal,axis=0)
    mad = np.median(abs(normal-center),axis=0)
    mad[mad==0] = 1
    tree = DecisionTreeClassifier(max_depth=3,random_state=SEED).fit(x,y)
    forest = IsolationForest(n_estimators=100,random_state=SEED,n_jobs=1).fit(normal)
    score = dict(univarie=lambda a:abs(a[:,1]),MAD=lambda a:np.max(abs(a-center)/mad,axis=1),
                 arbre=lambda a:tree.predict_proba(a)[:,1],isolation=lambda a:-forest.score_samples(a))
    def asrat(ls):
        return [F.from_float(float(a)) for a in ls]
    cut = {key:threshold(asrat(fun(xv)),yv) for key,fun in score.items()}
    mlp = train(x,y)
    oracle, _ = original_functions(mlp,[(-1,1)]*2,[])
    tau = threshold(score_net(oracle,xv),yv)
    # Gel des choix avant le test. Aucune exclusion de points.
    xt,yt = population(SEED+2,1000)
    metrics = {k:evaluate(yt,asrat(fn(xt)),cut[k]) for k,fn in score.items()}
    vals = score_net(oracle,xt)
    metrics['MLP'] = evaluate(yt,vals,tau)
    counters = Counter()
    with (OUT/'study.csv').open('w') as f, (OUT/'study_expected.jsonl').open('wb') as tasks, (OUT/'study_proofs.jsonl').open('wb') as proofs:
        writer = csv.writer(f)
        writer.writerow(['id','x','y','label','logit','lo','hi','property','method','proof_bytes'])
        for i,point in enumerate(xt):
            z = tuple(map(F,point))
            box = [(t-RAD,t+RAD) for t in z]
            t = task(mlp,box,z,domain=[(-4,4)]*2)
            result = check(dump(t),Generator(t).prove())
            lo,hi = map(F,result['bounds'][0])
            _,H = original_functions(mlp,box,[])
            audit.zcheck(oracle,H,2,[lo],[hi],[vals[i]],F(result['variation']))
            req = dict(t,query=['THRESHOLD',q(tau)])
            raw = dump(req)
            data = Generator(req).prove()
            decision = check(raw,data)
            expect = 'STABLE signalé' if lo>tau else 'STABLE non signalé' if hi<=tau else 'INSTABLE prouvé sur P'
            if decision['property']!=expect:
                raise RuntimeError(i)
            counters[expect]+=1
            counters[decision['method']]+=1
            writer.writerow([i,*z,yt[i],vals[i],lo,hi,expect,decision['method'],len(data)])
            tasks.write(raw+b'\n')
            proofs.write(data+b'\n')
    print(json.dumps(dict(metrics=metrics,decision_counts=counters,seed=SEED,queries=audit.stats,epsilon=str(RAD)),indent=2,ensure_ascii=False))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('activer les assertions du banc Z3')
    run()

