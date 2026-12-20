"""Exemple à frontière dégénérée, hors budget standard en mode global."""
from pathlib import Path
import tempfile
import sys
import json
import subprocess

sys.path.insert(0,str(Path(__file__).resolve().parent))
from compare import ROOT, py, require, sha
sys.path.insert(0,str(ROOT))
from src.produce import Generator


def run(out):
    t=(ROOT/'examples/repetitions.json').read_bytes()
    doc=json.loads(t)
    reports={}
    with tempfile.TemporaryDirectory() as tmp:
        a,b=Path(tmp)/'instance',Path(tmp)/'proof'
        a.write_bytes(t)
        for local in (True,False):
            mode='local' if local else 'base'
            blob=Generator(doc,local=local,max_nodes=150000,max_seconds=600).prove()
            b.write_bytes(blob)
            python=py.check(t,blob,nodes=150000,seconds=600)
            script="""import {readFileSync as file} from 'node:fs';
import {verify} from './cross/frame.mjs';
let args=process.argv.slice(1).map(x=>file(x));
const result=verify(...args,{maxNodes:150000,maxSeconds:600});
console.log(JSON.stringify(result));"""
            node=json.loads(subprocess.check_output(['node','--input-type=module','-e',script,str(a),str(b)],
                                                    cwd=ROOT,timeout=610))
            require(python==node and python['bounds']==[['0','64']],mode)
            require(python['checks']['leaves']==(2 if local else 65281),mode)
            if not local:
                require(python['checks']['nodes']>100000,'budget')
                for cmd in [[sys.executable,'-I','-S','verifier/check.py'],['node','cross/frame.mjs']]:
                    x=subprocess.run([*cmd,str(a),str(b)],capture_output=True,timeout=130,cwd=ROOT)
                    y=json.loads(x.stdout)
                    require(x.returncode==2 and y['verdict']=='INCONCLUSIVE' and 'budget' in y['reason'],y)
            reports[mode]=dict(same=True,checks=python['checks'],bounds=node['bounds'],variation=node['variation'],
                               bytes=len(blob),sha256=sha(blob))
    reports['global_default_rejected_by_both']=True
    out.mkdir(exist_ok=True,parents=True)
    (out/'stress.json').write_text(json.dumps(reports,indent=2)+'\n')
    print(json.dumps(reports,indent=2))


if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'results/cross')

