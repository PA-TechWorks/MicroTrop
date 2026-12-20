"""Recalcul des contrôles de la révision MT1 dans un dossier neuf."""
import argparse, csv, json, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
GOLD=ROOT/'results/cross'


def rows(path):
    with path.open(encoding='utf8',newline='') as stream:
        return [r[:-2] for r in list(csv.reader(stream))[1:]]


def run(folder,with_logic,stress):
    folder.mkdir(exist_ok=False,parents=True)
    scripts=['integration','regression','compare','challenge']
    if with_logic:
        scripts.append('logic')
    if stress:
        scripts.append('stress')
    for s in scripts:
        print('Recalcul',s,flush=True)
        subprocess.run([sys.executable,'-I','-S','-B',str(ROOT/'cross'/(s+'.py')),str(folder)],
                       check=True,cwd=ROOT)
    def same(ok,reason):
        if not ok:
            raise RuntimeError('divergence '+reason)
    for n in ('crosscheck.csv','challenges.csv'):
        # Horodatages pour crosscheck, messages de diagnostic pour challenges.
        same(rows(GOLD/n)==rows(folder/n),n)
    for n in ['challenges.json']+(['stress.json'] if stress else []):
        same(json.loads((GOLD/n).read_text())==json.loads((folder/n).read_text()),n)
    if with_logic:
        for n in ['logic.csv','logic.smt2']:
            same((GOLD/n).read_bytes()==(folder/n).read_bytes(),n)
    print('Vérifications terminées. Les résultats déterministes concordent.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dossier',type=Path)
    p.add_argument('--logic',action='store_true',help='ajouter les formules SMT, libz3 requise')
    p.add_argument('--stress',action='store_true',help='ajouter le réseau à 130 569 nœuds')
    args=p.parse_args()
    run(args.dossier.resolve(),args.logic,args.stress)

