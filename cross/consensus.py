"""Double lecture des mêmes octets. Exécuter avec python3 -I -S."""
from pathlib import Path
import tempfile
import json
import hashlib
import subprocess
import sys
import shutil
import os

ROOT=Path(__file__).resolve().parents[1]
ACCEPT={'CERTIFIÉ sous H_P','RÉFUTATION SUR P'}
LIMITS=(262144,16777216)


def require(ok,detail):
    if not ok:
        raise ValueError(detail)


def read(path,limit):
    path=Path(path)
    require(path.is_file(),'fichier ordinaire requis')
    with path.open('rb') as f:
        b=f.read(limit+1)
    require(0<len(b)<=limit,'taille')
    return b


def decide(reports,expected):
    require(len(reports)==2,'rapport manquant')
    if all(code==2 and doc.get('verdict')=='HORS_DOMAINE' for code,doc in reports):
        return 2,dict(verdict='HORS_DOMAINE',reason='instance hors domaine selon les deux lecteurs')
    for code,doc in reports:
        require(code==0 and doc.get('verdict') in ACCEPT,'au moins un lecteur refuse ou échoue')
        require(doc.get('instance')==expected and doc.get('profile')=='réel idéal MT1','liaison au profil')
    a,b=[json.dumps(row,sort_keys=True,allow_nan=False) for _,row in reports]
    require(a==b,'rapports divergents')
    return 0,reports[0][1]


def verify(task,proof,timeout=130):
    try:
        # Deux instantanés privés et un temps maximal distinct par lecteur.
        instance=read(task,LIMITS[0])
        certificate=read(proof,LIMITS[1])
        node=shutil.which('node')
        require(node is not None,'Node.js absent')
        cmds=([sys.executable,'-I','-S','-X','utf8',str(ROOT/'verifier/check.py')],
              [node,str(ROOT/'cross/frame.mjs')])
        reports=[]
        env={k:v for k,v in os.environ.items() if not k.startswith('NODE_')}
        with tempfile.TemporaryDirectory() as tmp:
            a,b=Path(tmp)/'instance',Path(tmp)/'proof'
            a.write_bytes(instance)
            b.write_bytes(certificate)
            for cmd in cmds:
                proc=subprocess.run([*cmd,str(a),str(b)],capture_output=True,timeout=timeout,env=env)
                require(proc.returncode in (0,2),'lecteur interrompu')
                reports.append((proc.returncode,json.loads(proc.stdout.decode('utf8'))))
        return decide(reports,hashlib.sha256(instance).hexdigest())
    except subprocess.TimeoutExpired:
        return 2,dict(verdict='INCONCLUSIVE',reason='délai de lecture écoulé')
    except Exception as e:
        return 2,dict(verdict='INCONCLUSIVE',reason=str(e))


if __name__=='__main__':
    if len(sys.argv)!=3:
        sys.exit('usage: python3 -I -S cross/consensus.py INSTANCE PREUVE')
    code,report=verify(*sys.argv[1:])
    print(json.dumps(report,indent=2,ensure_ascii=True))
    sys.exit(code)

