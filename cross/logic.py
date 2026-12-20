"""Calcul symbolique local. Hors du chemin certifié. Aucun z3py requis."""
from pathlib import Path
import ctypes as C
from ctypes.util import find_library
import os, json, sys, csv
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
lib=C.CDLL(os.getenv('Z3_LIB') or find_library('z3') or 'libz3.so.4')
ptr=C.c_void_p
def bind(name,out,*args):
    f=getattr(lib,'Z3_'+name)
    f.argtypes=args
    f.restype=out
    return f
mkcfg=bind('mk_config',ptr)
mkctx=bind('mk_context',ptr,ptr)
delcfg=bind('del_config',None,ptr)
delctx=bind('del_context',None,ptr)
ev=bind('eval_smtlib2_string',C.c_char_p,ptr,C.c_char_p)
version=bind('get_full_version',C.c_char_p)().decode()

def one_relu(side,tight):
    """Requête d'extremum complète pour a ReLU(x-k)+b sur [-1,1].
    Un seul témoin local w à droite. À gauche, la valeur constante b
    est atteinte en k. Trois multiplicateurs pour x+1, 1-x et x-k."""
    variables='a b k x w u v r m'
    def obj(y):
        return y if side=='min' else f'(- {y})'
    y='(+ (* a (- w k)) b)'
    def network(at):
        return f'(+ (* a (R (- {at} k))) b)'
    hyp=['(<= (- 1) k 1)','(<= (- 1) x 1)','(<= k w 1)',
         '(>= u 0)','(>= v 0)','(>= r 0)',f'(= {obj("a")} (+ u (- v) r))',
         f'(<= {obj("m")} {obj("b")})',f'(<= {obj("m")} {obj(y)})',
         f'(or (= m b) (= m {y}))']
    if tight:
        hyp+=['(= (* u (+ w 1)) 0)','(= (* v (- 1 w)) 0)','(= (* r (- w k)) 0)']
    witness='(ite (= m b) k w)'
    goal=f'(and (<= {obj("m")} {obj(network("x"))}) (<= (- 1) {witness} 1) (= m {network(witness)}))'
    return 'reseau_relu_'+side+('' if tight else '_sans_saturation'),variables,' '.join(hyp),goal


def lemmas():
    # Nom, variables réelles libres, conjonction des hypothèses, conclusion.
    yield 'cone_induction','s r w','(>= s 0) (>= r 0) (>= w 0)','(>= (+ s (* w r)) 0)'
    yield 'cone_zero_induction','s r w','(= s 0) (= r 0) (> w 0)','(= (+ s (* w r)) 0)'
    yield 'complementarite_reciproque','s r w','(>= s 0) (>= r 0) (> w 0) (= (+ s (* w r)) 0)','(= r 0)'
    yield 'farkas_point_possible','s c','(>= s 0) (= s c)','(not (< c 0))'
    yield 'implication_locale','v s b','(>= s 0) (= v (+ s b)) (>= b 0)','(>= v 0)'
    yield 'minimum_atteint','y m g k','(>= g 0) (= (- y g) k) (= (- m 0) k)','(>= y m)'
    yield 'maximum_atteint','y m g k','(>= g 0) (= (- (- y) g) k) (= (- (- m) 0) k)','(<= y m)'
    yield 'scission_relu','z','true','(and (or (>= z 0) (<= z 0)) (=> (>= z 0) (= (R z) z)) (=> (<= z 0) (= (R z) 0)))'
    yield 'intervalle_produit','w l h x','(<= l x) (<= x h)','(<= (absq (- (* w x) (* w (/ (+ h l) 2)))) (* (absq w) (/ (- h l) 2)))'
    yield 'intervalle_somme','a b c d p q','(<= (absq (- a b)) p) (<= (absq (- c d)) q)','(<= (absq (- (+ a c) (+ b d))) (+ p q))'
    yield 'monotonie_relu','l x h','(<= l x) (<= x h)','(and (<= (R l) (R x)) (<= (R x) (R h)))'
    yield 'variation_majoree','l x h c','(<= l x) (<= x h)','(<= (absq (- x c)) (M (- h c) (- c l)))'
    yield 'variation_atteinte','l h c','(<= l c) (<= c h)','(= (M (- h c) (- c l)) (M (absq (- h c)) (absq (- l c))))'
    yield 'agregation_min','u m x w','(<= u m) (<= m x) (= u w)','(and (<= u x) (= w u))'
    yield 'agregation_max','u m x w','(>= u m) (>= m x) (= u w)','(and (>= u x) (= w u))'
    yield 'seuil_trichotomie','l h x t','(<= l x) (<= x h)','(and (=> (> l t) (> x t)) (=> (<= h t) (<= x t)) (=> (not (or (> l t) (<= h t))) (and (not (> l t)) (> h t))))'
    for d in range(1,5):
        names=[f'{p}{i}' for p in ['f','g'] for i in range(d+1)]+[f'x{i}' for i in range(1,d+1)]
        def affine(p):
            return '(+ '+p+'0 '+' '.join(f'(* x{i} (- {p}{i} {p}0))' for i in range(1,d+1))+')'
        hypothesis=' '.join(f'(= (- f{i} g{i}) (- f0 g0))' for i in range(1,d+1))
        yield 'repere_'+str(d),' '.join(names),hypothesis,f'(= (- {affine("f")} {affine("g")}) (- f0 g0))'
    for side in ('min','max'):
        yield one_relu(side,True)
    # Les règles suivantes sont hors MT1. Les hypothèses de plage et le graphe
    # de calcul effectif ne sont jamais déduits d'un résultat UNSAT.
    yield 'ext_gamma_pas','t u p e','(>= t 0) (>= u 0) (< (+ t u) 1) (<= (absq e) u) (<= (* (- 1 t) (absq (- p 1))) t)','(<= (* (- 1 (+ t u)) (absq (- (* p (+ 1 e)) 1))) (+ t u))'
    yield 'ext_gamma_croissant','t s','(>= t 0) (<= t s) (< s 1)','(<= (* t (- 1 s)) (* s (- 1 t)))'
    yield 'ext_entre_calculee','a b m e','(<= (absq a) m) (<= (absq (- b a)) e)','(<= (absq b) (+ m e))'
    yield 'ext_propagation','a b w e','(<= (absq (- a b)) e)','(<= (absq (- (* w a) (* w b))) (* (absq w) e))'
    yield 'ext_erreur_terme','p g a m','(<= (absq (- p 1)) g) (<= (absq a) m)','(<= (absq (- (* p a) a)) (* g m))'
    yield 'ext_relu','a b','true','(<= (absq (- (R a) (R b))) (absq (- a b)))'
    yield 'ext_deux_evaluations','a b c d l h p q u v','(<= l a) (<= a h) (<= p b) (<= b q) (<= (absq (- c a)) u) (<= (absq (- d b)) v)','(<= (absq (- c d)) (+ (M (- h p) (- q l)) u v))'
    yield 'ext_peff_pas','g e d s b','(<= s b) (<= (absq e) d)','(<= (+ s (* g e)) (+ b (* (absq g) d)))'
    yield 'ext_log_integrande','d z r','(>= d 0) (< d 1) (<= (absq z) d) (= (* (+ 1 z) r) 1)','(and (> r 0) (<= (* (- 1 d) r) 1))'
    yield 'ext_homothetie_ligne','t a v h q','(> t 0) (= q (+ a (* t (- v a))))','(= (<= (- q a) (* t (- h a))) (<= v h))'
    yield 'ext_homothetie_zero_boite','x a t l h','(= t 0) (<= (* t (- l a)) (- x a)) (<= (- x a) (* t (- h a)))','(= x a)'
    yield 'ext_strict_interpolation','v w t r','(>= v t) (> w t) (> r 0) (<= r 1)','(> (+ (* (- 1 r) v) (* r w)) t)'


def controls():
    # Versions volontairement fausses dont on demande un contre-exemple.
    for side in ('min','max'):
        yield one_relu(side,False)
    yield 'signe_multiplicateur_omis','s w r','(>= s 0) (>= r 0)','(>= (+ s (* w r)) 0)'
    yield 'Farkas_large','s c','(>= s 0) (= s c)','(not (<= c 0))'
    yield 'constante_oubliee','v s b','(>= s 0) (= v (+ s b))','(>= v 0)'
    yield 'saturation_oubliee','m g y k p','(>= g 0) (>= p 0) (= (- y g) k) (= (- m p) k)','(>= y m)'
    yield 'atteinte_oubliee','x m l','(<= l m) (<= m x)','(= m l)'
    yield 'couverture_stricte','z','true','(or (> z 0) (< z 0))'
    yield 'seuil_large','l x t','(>= l t) (>= x l)','(> x t)'
    yield 'IBP_refutation','l h y t','(<= l t) (> h t) (<= l y) (<= y h)','(> y t)'
    yield 'ext_un_seul_arrondi','a b c d e','(= a b) (> e 0) (<= (absq (- c a)) e) (<= (absq (- d b)) e)','(<= (absq (- c d)) e)'
    yield 'ext_bruit_homothetique','t e d','(= t 0) (> d 0) (<= (absq e) d)','(<= (absq e) (* t d))'
    yield 'ext_produit_sans_E','a b m e p g','(<= (absq a) m) (<= (absq (- a b)) e) (<= (absq (- p 1)) g) (< g 1)','(<= (absq (- (* b p) b)) (* g m))'


def run(out):
    out.mkdir(exist_ok=True,parents=True)
    stats=Counter()
    alltext=[]
    models=[]
    def case(group,ident,variables,hyp,goal,expected):
        smt=['(set-logic QF_NRA)','(set-option :timeout 10000)',
             '(define-fun absq ((x Real)) Real (ite (< x 0) (- x) x))',
             '(define-fun M ((x Real) (y Real)) Real (ite (< x y) y x))',
             '(define-fun R ((x Real)) Real (M 0 x))']
        smt.extend('(declare-const '+k+' Real)' for k in variables.split())
        smt.append('(assert (and true '+hyp+'))')
        if goal:
            smt.append('(assert (not '+goal+'))')
        smt.append('(check-sat)')
        source='\n'.join(smt)+'\n'
        alltext.append('; '+group+' '+ident+' -> '+expected+'\n'+source+'(reset)\n')
        cfg=mkcfg()
        ctx=mkctx(cfg)
        delcfg(cfg)
        try:
            result=ev(ctx,source.encode('ascii')).decode('ascii').strip()
            if group=='negative_control_sat' and result=='sat':
                query=f'(get-value ({variables}))\n'
                values=ev(ctx,query.encode('ascii')).decode('ascii').strip()
                if not values.startswith('((') or 'error' in values:
                    raise RuntimeError(values)
                models.append(ident+'\n'+values+'\n')
        finally:
            delctx(ctx)
        if result!=expected:
            raise RuntimeError((ident,result,expected))
        writer.writerow([group,ident,expected,result])
        stats[group]+=1
    with (out/'logic.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['kind','name','expected','observed'])
        for name,vars_,assumptions,goal in lemmas():
            case('premises_sat',name,vars_,assumptions,None,'sat')
            case('extension_unsat' if name.startswith('ext_') else 'mt1_unsat',name,vars_,assumptions,goal,'unsat')
        for name,vars_,assumptions,goal in controls():
            case('negative_control_sat',name,vars_,assumptions,goal,'sat')
    (out/'logic.smt2').write_text(''.join(alltext),encoding='ascii')
    (out/'controls.txt').write_text('\n'.join(models),encoding='ascii')
    summary=dict(z3=version,logic='QF_NRA',counts=stats,queries=sum(stats.values()))
    (out/'logic.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'results/cross')

