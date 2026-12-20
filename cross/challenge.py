"""Falsifications, témoins de contrôle, famille finie et cas de taille MT1."""
from collections import Counter
import csv
import json
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
import subprocess
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from compare import ROOT, Frame, py, read_pairs, require, dump, sha
sys.path.insert(0,str(ROOT))
from src.produce import Generator, Budget, rational, load_task
from validation.instances import task, q
from validation.export import examples


def Q(pair):
    return F(int(pair[0]),int(pair[1]))


def bind(t,doc):
    return dump(dict(doc,instance=t,sha256=sha(dump(t))))


def nodes(n):
    yield n
    if n[0]=='S':
        yield from nodes(n[1])
        yield from nodes(n[2])
    if n[0] in ('+','-','A','Z'):
        yield from nodes(n[-1])


def corrupt(p,i):
    a=json.loads(p)
    tree=a['tree']
    all_nodes=list(nodes(tree))
    if tree==['I']:
        if i%2:
            a['bounds'][0][0]=q(Q(a['bounds'][0][0])-1)
            return 'IBP_borne_changee',dump(a)
        # Requête stricte au bord inférieur de l'enveloppe (si non ponctuelle).
        # IBP doit s'abstenir. Ré-ancrer volontairement aussi l'empreinte.
        lo,hi=a['bounds'][0]
        if lo!=hi:
            t=dict(a['instance'],query=['THRESHOLD',lo])
            return 'IBP_seuil_ambigu',bind(t,a)
        a['variation']=q(Q(a['variation'])+1)
        return 'IBP_variation',dump(a)
    for n in all_nodes:
        if n[0]=='X' and i%3!=0:
            n[1]=[]
            return 'Farkas_nul',dump(a)
        if n[0] in ('A','Z') and i%3!=0 and n[1]:
            # L'optimisation locale n'est lancée par le producteur que si
            # la forme change de signe sur la boîte. Pente non nulle.
            n[1]=[]
            return 'implication_sans_pente',dump(a)
    for n in all_nodes:
        if n[0]=='S' and i%4==0:
            n.pop()
            return 'branche_absente',dump(a)
        if n[0]=='L' and i%4==1:
            upper=Q(a['instance']['box'][0][1])
            n[1][0][0][0][0]=q(upper+1)
            return 'temoin_exterieur',dump(a)
    for n in all_nodes:
        if n[0]=='L':
            for pair in n[1]:
                for _,v in pair:
                    if v:
                        # Un vecteur non vide produit par Generator.lower
                        # représente une pente non nulle. Doubler tout la change.
                        for j in v:
                            j[1]=q(2*Q(j[1]))
                        return 'pente_doublee',dump(a)
    a['bounds'][0][1]=q(Q(a['bounds'][0][1])+1)
    return 'majorant_non_atteint',dump(a)


def predict(t,p):
    try:
        return py.check(t,p)
    except py.Outside as e:
        return dict(verdict='HORS_DOMAINE',reason=str(e))
    except (py.Invalid,ValueError) as e:
        return dict(verdict='INCONCLUSIVE',reason=str(e))


def run(out):
    out.mkdir(exist_ok=True,parents=True)
    stats=Counter()
    records=Counter()
    families=Counter()
    generated=Counter()
    ex=dict(examples())
    with Frame() as reader,(out/'challenges.csv').open('w',newline='',encoding='utf8') as f:
        csvout=csv.writer(f)
        csvout.writerow(['group','case','expected','instance_sha256','proof_sha256','python','js','info_python','info_js'])
        def test(group,case,t,p,want='INCONCLUSIVE'):
            a=predict(t,p)
            b=reader.request(t,p)
            hit=want=='admis'
            va,vb=a['verdict'],b['verdict']
            csvout.writerow([group,case,want,sha(t),sha(p),va,vb,a.get('reason',a.get('property')),b.get('reason',b.get('property'))])
            if hit:
                require(a==b and va in ('CERTIFIÉ sous H_P','RÉFUTATION SUR P'),(group,case,va,vb,a.get('reason'),b.get('reason')))
            else:
                require(va==vb==want,(group,case,va,vb,want))
            stats[want]+=1
            records[group]+=1
            return a
        for group,i,t,p in read_pairs(ROOT/'results'):
            # Une seconde production à partir de l'instance archivée.
            require(Generator(json.loads(t),local=group=='local').prove()==p,('production',group,i))
            generated[group]+=1
            label,bad=corrupt(p,i)
            if label=='IBP_seuil_ambigu':
                t=dump(json.loads(bad)['instance'])
            test('corpus_'+group,f'{i}-{label}',t,bad)
            families[label]+=1
        def ok(name,t,doc=None):
            p=Generator(t).prove() if doc is None else dump(doc)
            return test('positif',name,dump(t),p,'admis')
        def reject(name,t,p):
            return test('faux',name,dump(t),p)
        for k,t in ex.items():
            ok(k,t)
        m=ex['farkas']
        p=Generator(m).prove()
        a=json.loads(p)
        for i in a['tree'][1][2][1]:
            i[1]=q(7*Q(i[1]))
        ok('Farkas_x7',m,a)
        a['tree'][2][2][1][0][0][0]=[q(F(-3,4))]
        ok('autre_temoin_plateau',m,a)
        for name,data in [('doublon',p.replace(b'"schema":',b'"schema":"MT1-P","schema":')),
                          ('lf',p+b'\n'),('tronque',p[:-1]),('NaN',p.replace(b'"bits":32',b'"bits":NaN')),
                          ('decimal',p.replace(b'"bits":32',b'"bits":32.0')),('unicode',p.replace(b'MT1-P',b'MT1-\\u0050'))]:
            reject(name,m,data)
        for name,obj in [('schema',dict(a,schema='MT2-P')),('instance',dict(a,instance=ex['affine'])),
                         ('empreinte',dict(a,sha256='0'*64)),('verdict_forge',dict(a,verdict='CERTIFIÉ')),
                         ('non_reduit',dict(a,variation=['6','4'])),('trop_long',dict(a,variation=['1'*2049,'1'])),
                         ('moins_zero',dict(a,variation=['-0','1'])),('denom_zero',dict(a,variation=['3','0'])),
                         ('mauvais_ordre',dict(a,tree=['S',a['tree'][2],a['tree'][1]])),
                         ('IBP_exact',dict(a,tree=['I']))]:
            reject(name,m,dump(obj))
        for bad in [True,False,4,-1,0.0,'2',3]:
            obj=json.loads(p)
            obj['tree'][1][2][1][0][0]=bad
            reject('indice_'+repr(bad),m,dump(obj))
        # La pente est juste pour x+1/2, mais x+1 ne justifie pas le signe.
        a=json.loads(Generator(m,local=True).prove())
        a['tree'][1][1]=[[0,q(1)]]
        reject('constante_locale',m,dump(a))
        # Pente correcte, témoin réalisable, mais contrainte non saturée.
        t=task([[(1,0)]],[(-1,1)],[0],query=['BOUND',q(F(1,2))])
        a=json.loads(Generator(t).prove())
        a['tree'][1][0][0][0][0]=q(F(-1,2))
        a['tree'][1][0][1][0][0]=q(F(1,2))
        a.update(bounds=[[q(F(-1,2)),q(F(1,2))]],variation=q(F(1,2)))
        reject('KKT_borne_retrecie',t,dump(a))
        # Un faux certificat S=0 pour ReLU sur [-1,1].
        t=task([[(1,0)],[(1,0)]],[(-1,1)],[0],query=['BOUND',q(0)])
        a=json.loads(Generator(t).prove())
        w=[[q(0)],[]]
        leaf=['L',[[w,w]]]
        a.update(tree=['-',leaf],bounds=[[q(0),q(0)]],variation=q(0))
        reject('signe_faux',t,dump(a))
        a['tree']=['S',['X',[]],leaf]
        reject('vide_sans_contradiction',t,dump(a))
        a['tree']=['Z',[[1,q(1)]],leaf]
        reject('signe_local_faux',t,dump(a))
        # L'IBP perd la corrélation entre deux copies de la même ReLU.
        a=json.loads(Generator(ex['filtre']).prove())
        for op in ('BOUND','THRESHOLD'):
            t=dict(ex['filtre'],query=[op,q(0)])
            reject('filtre_indecis_'+op,t,bind(t,a))
        for op,v,prop in [('BOUND',1,'BORNE RESPECTÉE'),('THRESHOLD',1,'STABLE non signalé'),
                          ('THRESHOLD',-1,'INSTABLE prouvé sur P'),('THRESHOLD',-2,'STABLE signalé'),
                          ('BOUND',F(999,1000),'DÉPASSEMENT PROUVÉ')]:
            t=task([[(1,0)]],[(-1,1)],[0],query=[op,q(v)])
            require(ok(op+'_'+str(v),t)['property']==prop,prop)
        # Les points du repère ne sont pas dans P.
        t=task([[(-1,0)],[(1,0)]],[(-2,-1)],[-1])
        require(ok('hors_repere',t)['bounds']==[['1','2']],t)
        t=task([[(0,1,1),(1,0,0)],[(1,-1,0)]],[(-1,1)]*2,[0,0],[(1,-1,0),(-1,1,0)])
        require(ok('dimension_relative',t)['bounds']==[['0','1']],t)
        for bits,params in [(32,(23,127)),(64,(52,1023))]:
            b,e=params
            for sign in [1,-1]:
                for name,word,y in [('zero',0,F(0)),('sub',1,F(2)**(1-e-b)),
                                   ('submax',2**b-1,(2**b-1)*F(2)**(1-e-b)),
                                   ('normal',2**b,F(2)**(1-e)),
                                   ('max',((2*e+1)<<b)-1,(2-F(1,2**b))*2**e)]:
                    t=task([[(0,0)]],[(-1,1)],[0],bits=bits)
                    t['layers'][0][0][0]=format(word+(sign<0)*2**(bits-1),f'0{bits//4}x')
                    z=ok(f'{bits}_{sign}_{name}',t)
                    require(z['bounds']==[[str(-y),str(y)]] and z['variation']==str(y),name)
                    if y: require(z['witnesses']==[[[str(-sign)],[str(sign)]]],name)
            for x in [0,1,1<<(b-1),1<<(bits-1)]:
                t=task([[(0,0)]],[(-1,1)],[0],bits=bits)
                t['layers'][0][0][0]=format(((2*e+1)<<b)+x,f'0{bits//4}x')
                test('hors_domaine',f'{bits}_{x}',dump(t),bind(t,a),'HORS_DOMAINE')
        for k,v in [('x0',[q(2)]),('extra',[[q(0),q(-1)]]),('D',[[q(0),q(1)]])]:
            t=dict(m,**{k:v})
            test('hors_domaine',k,dump(t),bind(t,a),'HORS_DOMAINE')
        for k,v in [('bits',True),('bits',32.0),('model','FLOAT32'),('model','INT8'),
                    ('query',['BOUND',q(-1)]),('query',['LOG']),('query',['EXACT',''])]:
            t=dict(m,**{k:v})
            reject(k+'_'+str(v),t,bind(t,json.loads(p)))
        # Gabarit de grande taille, conforme à l'entrée.
        def tiny(d):
            return task([[(F(1,2),0)]],[(0,F(1,10**d-1))],[0])
        r=ok('limite_2048',tiny(2047))
        require(len(r['variation'].split('/')[1])==2048,'limite')
        n=10**1500
        t=task([[(1,1,1,0,0),(0,0,0,10,0)]],[(-1,1)]*4,[F(1,n-1),F(1,n),F(1,n+1),0])
        r=ok('nominal_long',t)
        num,den=r['nominal'][0].split('/')
        require(den=='9'*3000+'0'*1500 and num=='2'+'9'*3000 and r['variation']=='10','nominal')
        for arg in [F(1,10**2048),F(-10**2047),F(10**2048),F(10**5000),F(1,10**5000)]:
            try: rational(arg)
            except Budget: continue
            raise RuntimeError('limite mal vérifiée')
        for arg in [F(-(10**2047-1)),F(10**2048-1),F(1,10**2048-1)]:
            require(rational(arg)==q(arg),'entier frontière')
        for obj in [tiny(2049),dict(m,bits=32.0),dict(m,bits=True),dict(m,extra={})]:
            try: Generator(load_task(dump(obj))).prove()
            except ValueError: continue
            raise RuntimeError('instance non conforme')
        with tempfile.TemporaryDirectory() as tmp:
            inp,proof=Path(tmp)/'t',Path(tmp)/'p'
            inp.write_bytes(dump(tiny(2048)))
            run=subprocess.run([sys.executable,'-I','-S',str(ROOT/'src/produce.py'),str(inp),str(proof)],capture_output=True)
            require(run.returncode==2 and json.loads(run.stdout)['status']=='INCONCLUSIVE'
                    and 'rationnel' in json.loads(run.stdout)['reason'] and not proof.exists(),'publication partielle')
        # Oracle analytique pour les 3^7 réseaux. Les cassures sont dans {-1,0,1}.
        for i,(a,b,c,d,e,g,h) in enumerate(product((-1,0,1),repeat=7)):
            def value(x):
                return e*max(0,a*x+b)+g*max(0,c*x+d)+h
            y=list(map(value,range(-2,3)))
            lo,hi=min(y),max(y)
            expect=str(max(value(0)-lo,hi-value(0)))
            t=task([[(a,b),(c,d)],[(e,g,h)]],[(-2,2)],[0])
            for local in (False,True):
                r=test('grille_locale' if local else 'grille_base',str(i),dump(t),Generator(t,local=local).prove(),'admis')
                require(r['bounds']==[[str(lo),str(hi)]] and r['variation']==expect and r['nominal']==[str(value(0))],('oracle',i,local))
    summary=dict(totals=stats,groups=records,mutations=families,regenerated=generated,
                 long_nominal_denominator=len(den),producer_oversize='INCONCLUSIVE, no file')
    (out/'challenges.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'results/cross')

