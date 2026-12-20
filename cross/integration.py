"""Vérification des refus du superviseur et injection de deux modèles SMT."""
from pathlib import Path
import tempfile, sys, json, subprocess
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import consensus
from compare import ROOT, dump, require
sys.path.insert(0,str(ROOT))
from validation.instances import task, q
from src.produce import Generator


def run(out):
    out.mkdir(exist_ok=True,parents=True)
    records={}
    def trial(name,args,want,timeout=130):
        code,y=consensus.verify(*args,timeout=timeout)
        require(y['verdict']==want and code==(0 if want in consensus.ACCEPT else 2),(name,y))
        records[name]=dict(code=code,verdict=y['verdict'],info=y.get('reason',y.get('property')))
        return y
    def demo(name):
        return [ROOT/'examples'/(name+'.json'),ROOT/'examples'/(name+'.proof.json')]
    a,b=demo('farkas')
    ref=trial('optimal',[a,b],'CERTIFIÉ sous H_P')
    trial('intervalle',demo('filtre'),'CERTIFIÉ sous H_P')
    trial('depassement',demo('refutation'),'RÉFUTATION SUR P')
    trial('mauvaise_instance',[demo('affine')[0],b],'INCONCLUSIVE')
    trial('delai_nul',[a,b],'INCONCLUSIVE',0)
    with patch.object(consensus.shutil,'which',return_value=None):
        trial('second_lecteur_absent',[a,b],'INCONCLUSIVE')
    def fake(code,doc):
        return subprocess.CompletedProcess(args=[],returncode=code,stdout=dump(doc))
    for label,second in [
        ('desaccord_valeur',fake(0,dict(ref,variation='0'))),
        ('desaccord_verdict',fake(0,dict(ref,verdict='RÉFUTATION SUR P'))),
        ('une_seule_exclusion',fake(2,dict(verdict='HORS_DOMAINE'))),
        ('code_erreur',fake(2,ref)),('processus_interrompu',fake(-9,ref)),
        ('reponse_tronquee',subprocess.CompletedProcess(args=[],returncode=0,stdout=b'{'))]:
        with patch.object(consensus.subprocess,'run',side_effect=[fake(0,ref),second]):
            trial(label,[a,b],'INCONCLUSIVE')
    with tempfile.TemporaryDirectory() as tmp:
        a,b=Path(tmp)/'t',Path(tmp)/'p'
        t=json.loads(demo('farkas')[0].read_bytes())
        t['layers'][0][0][0]='7f800000'
        a.write_bytes(dump(t))
        b.write_bytes(demo('farkas')[1].read_bytes())
        trial('non_fini',[a,b],'HORS_DOMAINE')
        # Les valeurs suivantes sont les deux premiers modèles de controls.txt.
        # Min de -ReLU ou max de ReLU forcé à zéro par un témoin non optimal.
        for s,side,multipliers in [(-1,0,[[0,q(1)],[1,q(2)]]),(1,1,[[1,q(1)]])]:
            t=task([[(1,0)],[(s,0)]],[(-1,1)],[0],query=['BOUND',q(0)])
            p=Generator(t).prove()
            a.write_bytes(dump(t))
            b.write_bytes(p)
            trial('original_'+str(s),[a,b],'RÉFUTATION SUR P')
            d=json.loads(p)
            d['tree'][1][1][0][side]=[[q(0)],multipliers]
            d.update(bounds=[[q(0),q(0)]],variation=q(0))
            b.write_bytes(dump(d))
            trial('faux_zero_'+str(s),[a,b],'INCONCLUSIVE')
            reasons=[]
            for cmd in [[sys.executable,'-I','-S','-X','utf8','verifier/check.py'],['node','cross/frame.mjs']]:
                result=subprocess.run([*cmd,str(a),str(b)],capture_output=True,timeout=10,cwd=ROOT)
                rep=json.loads(result.stdout)
                require(result.returncode==2 and rep['verdict']=='INCONCLUSIVE',rep)
                reasons.append(rep['reason'])
            require(reasons==['dualité','complémentarité'],reasons)
            records['faux_zero_'+str(s)]['details']=reasons
    (out/'integration.json').write_text(json.dumps(records,indent=2,ensure_ascii=False)+'\n')
    print(len(records),'contrôles du superviseur réussis')


if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'results/cross')

