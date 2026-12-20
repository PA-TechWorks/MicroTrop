"""Comparaison des deux lecteurs MT1 sur les données gelées. Aucun solveur."""
import base64
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('reference_MT1',ROOT/'verifier/check.py')
py=importlib.util.module_from_spec(spec)
spec.loader.exec_module(py)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def dump(value):
    return json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')


class Frame:
    def __enter__(self):
        self.p=subprocess.Popen(['node',str(ROOT/'cross/frame.mjs'),'--lab'],
                                stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        return self

    def request(self,t,p):
        msg=dump([base64.b64encode(b).decode('ascii') for b in (t,p)])
        self.p.stdin.write(msg+b'\n')
        self.p.stdin.flush()
        result=self.p.stdout.readline()
        if not result:
            raise RuntimeError('lecteur interrompu')
        return json.loads(result)

    def __exit__(self,typ,val,tb):
        self.p.stdin.close()
        self.p.stdout.close()
        code=self.p.wait(timeout=10)
        if code and not typ:
            raise RuntimeError('arrêt anormal du processus JavaScript')


def require(ok,info):
    if not ok:
        raise RuntimeError(info)


def read_pairs(path):
    groups=[('base','expected','proofs'),('local','expected','local_proofs'),
            ('study','study_expected','study_proofs')]
    for series,x,y in groups:
        with (path/(x+'.jsonl')).open('rb') as raw, (path/(y+'.jsonl')).open('rb') as certs:
            for i in range(1000):
                a, b = raw.readline(262146), certs.readline(16777218)
                require(a.endswith(b'\n') and b.endswith(b'\n'), 'ligne incomplète')
                yield series,i,a[:-1],b[:-1]
            require(not raw.read(1) and not certs.read(1),'lignes supplémentaires')


def campaign(output):
    output.mkdir(exist_ok=True,parents=True)
    stats={}
    count=0
    with Frame() as reader, (output/'crosscheck.csv').open('w',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(['series','id','instance_sha256','proof_sha256','result_sha256',
                         'method','property','nodes','leaves','py_ns','node_ipc_ns'])
        for group,i,t,p in read_pairs(ROOT/'results'):
            start=time.perf_counter_ns()
            old=py.check(t,p)
            mid=time.perf_counter_ns()
            new=reader.request(t,p)
            end=time.perf_counter_ns()
            require(old==new,(group,i,old,new))
            require(new['verdict'] in ('CERTIFIÉ sous H_P','RÉFUTATION SUR P'),(group,i))
            if group!='study':
                require(old['property']=='EXTREMA EXACTS',(group,i))
            else:
                require(old['property'] in ('STABLE non signalé','STABLE signalé','INSTABLE prouvé sur P'),(group,i))
            writer.writerow([group,i,sha(t),sha(p),sha(dump(old)),old['method'],old['property'],
                             old['checks']['nodes'],old['checks']['leaves'],mid-start,end-mid])
            count += 1
            g=stats.setdefault(group,Counter())
            g.update(old['checks'])
            g.update(['equal',old['property'],old['method']])
            g.update({'python_ns':mid-start,'node_with_ipc_ns':end-mid})
    require(count==3000,count)
    summary=dict(agreements=count,series=stats,python=sys.version.split()[0],
                 node=subprocess.check_output(['node','--version'],text=True).strip(),
                 checker_python=sha((ROOT/'verifier/check.py').read_bytes()),
                 checker_node=sha((ROOT/'cross/frame.mjs').read_bytes()))
    (output/'crosscheck.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__=='__main__':
    campaign(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'results/cross')

