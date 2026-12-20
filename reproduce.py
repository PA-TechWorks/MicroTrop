"""Rejouer les preuves livrées ou recalculer la campagne dans un dossier neuf."""
from pathlib import Path
import argparse
import hashlib
import shutil
import subprocess
import sys
import os

ROOT = Path(__file__).resolve().parent


def run(folder, arguments, output=None):
    cmd = [sys.executable,*arguments]
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1')
    print(' '.join(cmd),flush=True)
    data = subprocess.check_output(cmd,cwd=folder,env=env)
    if output is not None:
        (folder/output).write_bytes(data)
    else:
        print(data.decode('utf8').strip())
    return data


def replay(folder):
    for stem, data, mode in [('','proofs','exact'),('','local_proofs','exact'),('study_','study_proofs','study')]:
        run(folder, ['-I','-S','verifier/replay.py','results/'+stem+'expected.jsonl','results/'+data+'.jsonl',mode])


def full(folder):
    folder.mkdir(parents=True,exist_ok=False)
    for name in ('src','verifier','tests','validation','baseline'):
        shutil.copytree(ROOT/name,folder/name,ignore=shutil.ignore_patterns('__pycache__'))
    (folder/'results').mkdir()
    for name, result in [('audit','resultats'),('cas_limites','cas_limites'),('rayon','rayon')]:
        out = run(folder/'baseline',[name+'.py'],'new_'+result+'.json')
        if out!=(folder/'baseline'/(result+'.json')).read_bytes():
            print('DIFFÉRENCE DANS LE BANC INITIAL',name,flush=True)
    for args, result in [
        (['campaign'],'campaign.csv'), (['export'],None), (['paired'],None),
        (['costs'],'costs.csv'), (['milp'],'milp.csv'), (['milp','1000','1'],'milp_tight.csv'),
        (['diagnose'],'diagnose.json'), (['study'],'study.json'), (['rounding'],'rounding.json'),
        (['stress'],'stress.json'), (['summary'],'summary.json')]:
        run(folder, ['-m','validation.'+args[0],*args[1:]], 'results/'+result if result else None)
    replay(folder)
    run(folder,['-m','unittest','-v','tests.test_core'])
    different = []
    for name in ('expected.jsonl','proofs.jsonl','local_proofs.jsonl','study_expected.jsonl','study_proofs.jsonl',
                 'study.csv','study.json','rounding.json','milp.csv','milp_tight.csv'):
        if (ROOT/'results'/name).read_bytes()!=(folder/'results'/name).read_bytes():
            different.append(name)
    if different:
        raise SystemExit('Différences à analyser entre environnements : '+', '.join(different))
    print('Résultats déterministes comparés. Les temps ne sont pas comparés.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--full',type=Path,help='nouveau dossier vide à créer pour la campagne complète')
    p.add_argument('--integrity',action='store_true',help='contrôler le manifeste des fichiers distribués')
    args=p.parse_args()
    if args.integrity:
        for record in (ROOT/'SHA256SUMS').read_text(encoding='ascii').splitlines():
            h, name = record.split('  ',1)
            file = (ROOT/name).resolve()
            if not file.is_relative_to(ROOT) or hashlib.sha256(file.read_bytes()).hexdigest()!=h:
                raise SystemExit('Somme de contrôle incorrecte : '+name)
        print('Manifeste vérifié')
    if args.full:
        full(args.full.resolve())
    else:
        replay(ROOT)

