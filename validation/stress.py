"""Le cas combinatoire est en 1D pour isoler les frontières et la largeur."""
import time
import json
from src.produce import Generator, Budget
from verifier.check import check, Invalid
from .instances import task, dump

def run():
    t = task([[(1,0)]*8, [(1,)*8+(0,)]*8, [(1,)*8+(0,)]], [(-1,1)], [0])
    # Contrôler l'arrêt avant de lancer le calcul à budget relevé.
    try:
        Generator(t,max_nodes=500).prove()
        raise RuntimeError('limite ignorée')
    except Budget:
        pass
    start = time.perf_counter()
    g = Generator(t, max_nodes=150000, max_seconds=600)
    data = g.prove()
    duration = time.perf_counter()-start
    start = time.perf_counter()
    r = check(dump(t),data,nodes=150000,seconds=600)
    check_s = time.perf_counter()-start
    if r['checks']['leaves']!=65281 or r['bounds']!=[['0','64']]:
        raise RuntimeError('désaccord')
    print(json.dumps(dict(metrics=g.stats, report=r, generation_s=duration, check_s=check_s,
                          stopped_at_500=True),ensure_ascii=False,indent=2))

if __name__ == '__main__':
    run()

