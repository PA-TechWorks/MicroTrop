"""Rejoue les deux refus sur les sources d'origine puis les corrections."""
import sys
import hashlib
import tempfile
import json
import subprocess
from pathlib import Path
from fractions import Fraction as F

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from validation.instances import task, dump
ARCHIVE=ROOT/'docs/historique'


def need(condition):
    if not condition:
        raise RuntimeError('régression inattendue')


def execute(source,*files):
    cmd=[sys.executable,'-I','-S','-X','utf8','-X','int_max_str_digits=4300',str(source),*map(str,files)]
    result=subprocess.run(cmd,capture_output=True,timeout=10)
    need(result.returncode in (0,2))
    return result.returncode,json.loads(result.stdout)


def run(out):
    manifest={s[66:]:s[:64] for s in (ARCHIVE/'MT1-original.sha256').read_text().splitlines()}
    original=[ARCHIVE/'produce.py.txt',ARCHIVE/'check.py.txt']
    current=[ROOT/'src/produce.py',ROOT/'verifier/check.py']
    for src,ref in zip(original,current):
        need(hashlib.sha256(src.read_bytes()).hexdigest()==manifest[ref.relative_to(ROOT).as_posix()])
    tiny=task([[(F(1,2),0)]],[(0,F(1,10**2048-1))],[0])
    n=10**1500
    long=task([[(1,1,1,0,0),(0,0,0,10,0)]],[(-1,1)]*4,[F(1,n-1),F(1,n),F(1,n+1),0])
    rows={}
    with tempfile.TemporaryDirectory() as tmp:
        a,b=Path(tmp)/'instance',Path(tmp)/'original'
        a.write_bytes(dump(tiny))
        code,r=execute(original[0],a,b)
        need(code==0 and len(json.loads(b.read_bytes())['variation'][1])==2049)
        code,r=execute(original[1],a,b)
        need(code==2 and r['reason']=='taille rationnel')
        rows['original_2049']=r
        c=Path(tmp)/'new'
        code,r=execute(current[0],a,c)
        need(code==2 and not c.exists() and r['status']=='INCONCLUSIVE' and 'rationnel' in r['reason'])
        rows['current_2049']=dict(**r,file_created=False)
        a.write_bytes(dump(long))
        code,r=execute(original[0],a,c)
        need(code==0)
        code,r=execute(original[1],a,c)
        need(code==2 and r['verdict']=='INCONCLUSIVE' and '4300' in r['reason'])
        rows['original_4500']=r
        code,r=execute(current[1],a,c)
        need(code==0 and r['variation']=='10' and len(r['nominal'][0].split('/')[1])==4500)
        rows['current_4500']=dict(verdict=r['verdict'],bounds=r['bounds'],variation=r['variation'],
                                  nominal_denominator_digits=4500)
    out.mkdir(exist_ok=True,parents=True)
    (out/'regression.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
    print('Deux défauts reproduits sur les sources initiales et contrôlés sur la révision.')


if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'results/cross')

