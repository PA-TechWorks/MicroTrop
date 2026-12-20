"""Agréger les fichiers d'expérience après vérification des empreintes et effectifs."""
import csv
import json
import hashlib
from pathlib import Path
from statistics import median
from fractions import Fraction as Q
from collections import Counter

R = Path('results')


def read(name, n):
    with (R/(name+'.csv')).open() as f:
        rows = list(csv.DictReader(f))
    if len(rows)!=n:
        raise ValueError(name)
    return rows


def summary():
    base, cost, paired, study = [read(key,1000) for key in ['campaign','costs','paired','study']]
    tasks, proofs, local = [(R/(key+'.jsonl')).read_bytes().splitlines() for key in
                            ('expected','proofs','local_proofs')]
    def H(b):
        return hashlib.sha256(b).hexdigest()
    for i,(r,c,p,t,q,l) in enumerate(zip(base,cost,paired,tasks,proofs,local,strict=True)):
        if not (r['id']==c['id']==p['id']==str(i) and
                r['task_hash']==H(t) and H(q)==c['proof_hash']==p['base_hash']==r['proof_hash']
                and p['local_hash']==H(l) and r['BOUND']==c['method']):
            raise ValueError('incohérence '+str(i))
    if len({r['task_hash'] for r in base})!=1000:
        raise ValueError('doublon')
    def aggregate(rows,keys):
        obj={}
        for k in keys:
            v=sorted(int(r[k]) for r in rows)
            obj[k]=dict(total=sum(v),median=median(v),p95=v[949],maximum=max(v))
        return obj
    info = dict(campaign=aggregate(base, 'nodes leaves farkas objectives bytes duals produce_ns check_ns z3_ns queries m loose'.split()),
                costs=aggregate(cost, list(cost[0])[3:]),
                paired=aggregate(paired,[k for k in paired[0] if k!='id' and not k.endswith('hash')]),
                bound_rescued=sum(r['BOUND']=='EXACT' and Q(r['S'])<=1 for r in base),
                bound_filter=dict(Counter(r['BOUND'] for r in base)),
                threshold_filter=dict(Counter(r['THRESHOLD'] for r in base)),
                study_labels=dict(Counter(r['property']+' / '+r['label'] for r in study)))
    for k in ('leaves','bytes','produce_ns','check_ns'):
        info['paired_'+k] = dict(Counter('reduced' if int(r['local_'+k])<int(r['base_'+k])
                                          else 'equal' if int(r['local_'+k])==int(r['base_'+k])
                                          else 'increased' for r in paired))
    for label in ('milp','milp_tight'):
        rows=read(label,3000)
        if len(set((r['id'],r['k'],r['side']) for r in rows))!=3000:
            raise ValueError('objectifs manquants')
        for r in rows:
            expected=json.loads(proofs[int(r['id'])])['bounds'][int(r['k'])][int(r['side'])]
            if Q(r['exact'])!=Q(*map(int,expected)):
                raise ArithmeticError('mauvaise comparaison')
        info[label] = dict(status=dict(Counter(r['status'] for r in rows)),
                           errors=[int(r['id']) for r in rows if r['outside_1e-7']=='1'],
                           max_err=max(float(r['abs_err']) for r in rows if r['status']=='0'),
                           infeasible_inputs=sum(float(r['witness_violation'])>0 for r in rows if r['status']=='0'),
                           max_input_violation=max(float(r['witness_violation']) for r in rows if r['status']=='0'))
    return info


if __name__ == '__main__':
    print(json.dumps(summary(),indent=2,ensure_ascii=False))

