"""Contrôles ciblés. Exécuter avec python cas_limites.py, sans -O."""
import json
from audit import Q, Z, one, interval, exact, numeric, np, dot, vertices, rat, cells
from itertools import product

res={}
# Le même neurone est compté deux fois par IBP, puis se retranche.
f=[ [((one,),Z),((one,),Z)], [((one,-one),Z)] ]
H=((one,one),(-one,one))
leaves=list(cells(f,H,1))
assert len(leaves)==4
assert all(a[0]*x+a[1]==0 for vs,(a,) in leaves for (x,) in vs)
assert {a[0] for _,(a,) in leaves}=={-one,Z,one}
assert interval(f,[(-one,one)],24)[-1][0]==[(-one,one)]
res['annulation']={'S':0,'U':1,'feuilles_fermees':4}

# Prétraitement binaire32, arrondi à la parité, puis soustraction exacte.
idnet=[[((one,),Z)],[((one,),Z)]]
def preprocess(x):
    return rat(np.float32(2**23+float(x))-np.float32(2**23))
x0=Q(1,2); x1=Q(3,2)
assert (preprocess(x0),preprocess(x1))==(Z,Q(2))
D=interval(idnet,[(Z,Q(2))],24)[-1][1][0]
claimed=Q(3,2)+2*D
actual=abs(numeric(idnet,(preprocess(x1),),np.float32,False)[-1][0]-
           numeric(idnet,(preprocess(x0),),np.float32,False)[-1][0])
assert claimed < actual == 2
res['reference']={'delta_fp':str(D),'ancienne_borne':str(claimed),'variation':str(actual)}

# Une perte du signe est couverte. 1 + 2^-24 - 1 s'annule en binaire32.
g=[[((one,one,-one),Z)],[((one,),Z)]]
xx=(one,Q(1,2**24),one)
E=interval(g,[(x,x) for x in xx],24)
a=exact(g,xx)[-1][0]; b=numeric(g,xx,np.float32,False)[-1][0]
assert 0==b<a and a-b<=E[-1][1][0]
res['annulation_binaire32']={'ideal':str(a),'execute':str(b)}

# Sous-dépassement hors contrat : la borne purement relative échoue.
tiny=Q(1,2**149)
net=[[((Q(1,2),),Z)]]
with np.errstate(under='ignore'):
    v=numeric(net,(tiny,),np.float32,False)[0][0]
err=abs(exact(net,(tiny,))[0][0]-v)
assert v==0 and err>interval(net,[(tiny,tiny)],24)[0][1][0]
res['hors_contrat_sous_depassement']='contre-exemple reproduit'

# Rayon, variables (x,t). P_t=[0,t], tau=1/2, score=x.
K=((one,-one,Z),(-one,Z,Z),(Z,one,one),(Z,-one,Z))
limit=Q(1,2)
v=vertices(K+((-one,Z,-limit),),2)
assert min(t for x,t in v)==limit
assert max(x for x,t in v if t==limit)==limit
assert max(x for x,t in v)>limit
# score constant égal au seuil, test fermé donne zéro, strict impossible.
assert min(t for x,t in vertices(K,2))==0
assert all(Z*x+limit<=limit for x,t in vertices(K,2))
res['rayon']={'lineaire':'1/2 non atteint','constant':'aucune bascule'}

# P={|x|+|y|<=1}, delta=(1,1). (3,0) dans la relaxation, hors somme.
diamond=[(Q(i),Q(j),one) for i,j in product((-1,1), repeat=2)]
inflated=tuple((a,b,c+abs(a)+abs(b)) for a,b,c in diamond)
assert (Q(3),Z) in vertices(inflated,2)
assert max(x for x,y in vertices(diamond,2))+one==2
res['P_eff']='écart strict sur le losange'

# Comptage de chemins pour le pré-test global de la v4.3.
# Pour chaque signe de la 1re couche, la 2e reçoit z=k*x. Tous les chemins
# gardent le témoin zéro. Si k=0, le pré-test ne branche jamais.
n=0
for mask in product((0,1),repeat=8):
    k=sum(mask)
    n+=1 if k==0 else sum(1 for _ in product((0,1),repeat=8))
assert n==65281
res['comptage_combinatoire']=n

# Règles algébriques élémentaires, sans parseur ni vérificateur de fichier.
def terms(A,h,mul):
    assert len(A)==len(h)==len(mul)
    return tuple(dot(col,mul) for col in zip(*A,strict=True)),dot(h,mul)
def farkas(A,h,mul):
    a,t=terms(A,h,mul)
    return min(mul)>=0 and not any(a) and t<0
def dual(A,h,mul,a,c,bnd,witness):
    v,t=terms(A,h,mul)
    return (min(mul)>=0 and v==a and t+c==bnd and
            all(dot(row,witness)<=r for row,r in zip(A,h)) and dot(a,witness)+c==bnd)
A=((one,),(-one,))
assert farkas(A,(Z,-one),(one,one)) and farkas(A,(Z,-one),(Q(2),Q(2)))
assert not farkas(A,(Z,Z),(one,one))
assert not farkas(A,(Z,-one),(one,Z))
assert not farkas(A,(one,one),(-one,-one))
assert dual(A,(one,one),(one,Z),(one,),Z,one,(one,))
assert dual(A,(one,one),(Z,one),(-one,),Z,one,(-one,))
assert not dual(A,(one,one),(one,Z),(one,),Z,Z,(Z,))
assert not dual(A,(one,one),(Q(2),one),(one,),Z,Q(3),(Q(3),))
res['farkas_et_duaux']='8 assertions locales réussies'
print(json.dumps(res,ensure_ascii=False,indent=2))
