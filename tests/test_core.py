"""Tests déterministes MT1. Uniquement la bibliothèque standard."""
import copy
import hashlib
import itertools
import json
from pathlib import Path
import struct
import random
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F
from src.produce import Generator, Budget, read_bits
from validation.instances import dump, q, task, generate
from validation.export import examples
from verifier.check import check, Invalid, Outside, weight


DEMO = dict(examples())
BASE = Path(__file__).resolve().parents[1]


def validate(t):
    return check(dump(t), Generator(t).prove())


class Tests(unittest.TestCase):
    def test_examples(self):
        for name, t in DEMO.items():
            raw = dump(t)
            p = Generator(t).prove()
            self.assertEqual(p, (BASE/'examples'/(name+'.proof.json')).read_bytes())
            self.assertEqual(check(raw,p), json.loads((BASE/'examples'/(name+'.report.json')).read_bytes()))
        self.assertEqual(validate(DEMO['farkas'])['bounds'], [['-3/2','1']])
        self.assertEqual(validate(DEMO['affine'])['bounds'], [['-2/5','3']])
        self.assertEqual(validate(DEMO['segment'])['bounds'], [['0','2'],['-2','0']])
        self.assertEqual(validate(DEMO['annulation'])['variation'], '0')
        r = validate(DEMO['filtre'])
        self.assertEqual((r['method'],r['variation'],r['witnesses']), ('IBP','1',None))
        self.assertEqual(validate(DEMO['plateau'])['property'], 'STABLE non signalé')
        self.assertEqual(validate(DEMO['bascule'])['property'], 'INSTABLE prouvé sur P')
        self.assertEqual(validate(DEMO['refutation'])['verdict'], 'RÉFUTATION SUR P')
        self.assertEqual(validate(dict(DEMO['farkas'],query=['THRESHOLD',q(-2)]))['method'], 'EXACT')
        self.assertEqual(validate(dict(DEMO['farkas'],query=['THRESHOLD',q(-4)]))['method'], 'IBP')

    def test_local(self):
        for name, obj in DEMO.items():
            raw = dump(obj)
            alt = check(raw, Generator(obj, local=True).prove())
            ref = validate(obj)
            for key in ('variation','bounds','property'):
                self.assertEqual(ref[key], alt[key])
        t = DEMO['farkas']
        data = Generator(t,local=True).prove()
        a = json.loads(data)
        self.assertEqual(a['tree'][1][0],'A')
        # Justification locale de x + 1/2 >= 0 sur x >= 1/2.
        for mult in ([],[[2,q(-1)]],[[1,q(1)]],[[2,q(2)]]):
            b = copy.deepcopy(a)
            b['tree'][1][1] = mult
            with self.assertRaises(Invalid):
                check(dump(t),dump(b))
        # Une pente correcte sans domination de la constante ne suffit pas.
        e = copy.deepcopy(a)
        e['tree'][1][1] = [[0,q(1)]]
        with self.assertRaises(Invalid):
            check(dump(t),dump(e))
        a['tree'][1][0] = 'Z'
        with self.assertRaises(Invalid):
            check(dump(t),dump(a))

    def test_strict_proof(self):
        t = DEMO['farkas']
        raw = dump(t)
        data = Generator(t).prove()
        def invalid(mutator):
            doc = json.loads(data)
            mutator(doc)
            with self.assertRaises(Invalid):
                check(raw, dump(doc))
        for key in ('sha256','instance','tree','variation','schema','bounds'):
            invalid(lambda a:a.pop(key))
        invalid(lambda a:a.update(unsupported=True))
        invalid(lambda a:a.update(sha256='0'*64))
        invalid(lambda a:a.update(variation=q(1)))
        invalid(lambda a:a.update(bounds=[[q(-1),q(1)]]))
        invalid(lambda a:a.update(variation=['6','4']))
        invalid(lambda a:a.update(variation=['3','0']))
        invalid(lambda a:a.update(variation=['+3','2']))
        invalid(lambda a:a.update(variation=['3','02']))
        invalid(lambda a:a.update(variation=['3'*2049,'1']))
        invalid(lambda a:a.update(variation=[3,2]))
        invalid(lambda a:a.update(tree=['I']))
        invalid(lambda a:a['tree'].pop())
        invalid(lambda a:a['tree'].append(['I']))
        invalid(lambda a:a.update(tree=['+',a['tree'][1]]))
        invalid(lambda a:a.update(tree=['-',a['tree'][2]]))
        invalid(lambda a:a.update(tree=['X',[]]))
        invalid(lambda a:a.update(tree=['L',[]]))
        invalid(lambda a:a.update(tree=['S',a['tree'][2],a['tree'][1]]))
        invalid(lambda a:a['tree'][1][2][1].pop())
        invalid(lambda a:a['tree'][1][2][1][0].__setitem__(1,q(-1)))
        invalid(lambda a:a['tree'][1][2][1][1].__setitem__(0,2))
        invalid(lambda a:a['tree'][1][2][1][0].__setitem__(0,90))
        invalid(lambda a:a['tree'][1][2][1][0].__setitem__(0,True))
        def leaf(a):
            return a['tree'][1][1][1][0][0]
        invalid(lambda a:leaf(a)[0].__setitem__(0,q(2)))
        invalid(lambda a:leaf(a)[0].__setitem__(0,q(F(3,4))))
        invalid(lambda a:leaf(a)[1][0].__setitem__(1,q(2)))
        invalid(lambda a:leaf(a)[1][0].__setitem__(0,0))
        invalid(lambda a:leaf(a)[1].clear())
        invalid(lambda a:leaf(a)[1][0].__setitem__(1,q(0)))
        invalid(lambda a:leaf(a)[1][0].__setitem__(1,q(-1)))
        invalid(lambda a:a['tree'][1][1][1][0].reverse())
        for wrong in (data+b'\n', data[:-1], data.replace(b'"schema":',b'"schema":"MT1-P","schema":'),
                      data.replace(b'"bits":32',b'"bits":32.0'), data.replace(b'"bits":32',b'"bits":NaN')):
            with self.assertRaises((Invalid, ValueError)):
                check(raw,wrong)
        # Homothétie positive de Farkas, une véritable autre preuve.
        doc = json.loads(data)
        for atom in doc['tree'][1][2][1]:
            atom[1] = q(7)
        self.assertEqual(check(raw,dump(doc)),check(raw,data))

    def test_outside_and_instance_substitution(self):
        t = DEMO['farkas']
        proof = Generator(t).prove()
        for field, corrupt in [('D',[[q(0),q(1)]]), ('x0',[q(2)]), ('extra',[[q(0), q(-1)]])]:
            with self.assertRaises(Outside):
                check(dump(dict(t, **{field:corrupt})),proof)
        for val in ('7f800000','7fc00000','ff800000'):
            bad = copy.deepcopy(t)
            bad['layers'][0][0][0] = val
            with self.assertRaises(Outside):
                check(dump(bad),proof)
        for key, v in [('model','INT8'),('model','FLOAT32'),('format','MT2'),('query',['E1']),
                       ('box',[[q(0),q(1)]]),('query',['THRESHOLD',q(0)]),('x0',[q(1)]),
                       ('D',[[q(-1),q(1)]]), ('extra',[[q(1),q(0)]])]:
            changed = dict(t, **{key:v})
            with self.assertRaises(Invalid):
                check(dump(changed),proof)
        with self.assertRaises(Invalid):
            check(dump(t),Generator(DEMO['annulation']).prove())
        for bad in (dict(t, query=['EXACT']), dict(t, query=['BOUND',q(0)])):
            doc = json.loads(Generator(DEMO['filtre']).prove())
            doc.update(instance=bad, sha256=hashlib.sha256(dump(bad)).hexdigest())
            with self.assertRaises(Invalid):
                check(dump(bad),dump(doc))

    def test_undecided_filter_cannot_refute(self):
        # La valeur annoncée dans une enveloppe exacte d'intervalles peut dépasser R sans réfutation.
        t = dict(DEMO['filtre'],query=['BOUND',q(0)])
        doc = json.loads(Generator(DEMO['filtre']).prove())
        doc.update(instance=t, sha256=hashlib.sha256(dump(t)).hexdigest())
        with self.assertRaises(Invalid):
            check(dump(t),dump(doc))
        self.assertEqual(validate(t)['property'],'BORNE RESPECTÉE')

    def test_caps(self):
        t = DEMO['farkas']
        for field in ('max_nodes', 'max_seconds', 'max_bytes'):
            with self.assertRaises(Budget):
                Generator(t, **{field:0}).prove()
        for arg in ('seconds','nodes'):
            with self.assertRaises(Invalid):
                check(dump(t),Generator(t).prove(),**{arg:0})
        with tempfile.TemporaryDirectory(dir=BASE) as folder:
            f = Path(folder)/'new.json'
            cli = [sys.executable,'-I','-S',str(BASE/'src/produce.py'),str(BASE/'examples/farkas.json'),str(f)]
            for flag in ('--nodes', '--seconds', '--bytes'):
                p = subprocess.run(cli+[flag,'0'],capture_output=True)
                self.assertEqual(p.returncode,2)
                self.assertFalse(f.exists())
            subprocess.run(cli,check=True,capture_output=True)
            saved = f.read_bytes()
            self.assertEqual(subprocess.run(cli,capture_output=True).returncode,2)
            self.assertEqual(saved, f.read_bytes())
            cmd = [sys.executable,'-I','-S','-O',str(BASE/'verifier/check.py'),str(BASE/'examples/farkas.json'),str(f)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            f.write_bytes(saved[:-1])
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)

    def test_empty_interior(self):
        t = task([[(1,0),(-1,0)],[(1,1,0)]], [(0,0)],[0])
        self.assertEqual(validate(t)['variation'],'0')
        t = task([[(1,0),(-1,0)],[(1,1,0)]], [(-1,1)],[0],[(1,0),(-1,0)])
        ans = validate(t)
        self.assertEqual(ans['checks']['leaves'],4)
        self.assertEqual(ans['variation'],'0')

    def test_bits(self):
        rng = random.Random(4499)
        for size, name, frac in ((32,'>f',23),(64,'>d',52)):
            mask = (1 << (size-1))-1
            cases = [0,1, 2**frac-1,2**frac,mask-2**frac]
            cases += [n+mask+1 for n in cases]
            cases += [rng.getrandbits(size) for _ in range(5000)]
            for n in cases:
                raw = n.to_bytes(size//8, 'big')
                f = struct.unpack(name, raw)[0]
                try:
                    v = F.from_float(f)
                except (ValueError, OverflowError):
                    with self.assertRaises(Outside):
                        weight(raw.hex(),size)
                    with self.assertRaises(ValueError):
                        read_bits(raw.hex(),size)
                else:
                    self.assertEqual(v, weight(raw.hex(),size))
                    self.assertEqual(v, read_bits(raw.hex(),size))

    def test_exhaustive_1d(self):
        # 3**7 réseaux possibles pour ce gabarit. Optimum par abscisses des plis.
        for a,b,c,d,p,r,s in itertools.product((-1,0,1), repeat=7):
            t = task([[(a,b),(c,d)],[(p,r,s)]], [(-2,2)], [0])
            xs = {-2,0,2}
            if a:
                xs.add(F(-b,a))
            if c:
                xs.add(F(-d,c))
            def f(x):
                return p*max(0,a*x+b)+r*max(0,c*x+d)+s
            vals = list(map(f,xs))
            out = validate(t)
            self.assertEqual(out['bounds'],[[str(min(vals)),str(max(vals))]])
            self.assertEqual(F(out['variation']),max(abs(y-f(0)) for y in vals))
            self.assertEqual(check(dump(t),Generator(t,local=True).prove())['bounds'],out['bounds'])

    def test_mutations_across_corpus(self):
        for i in range(1000):
            t = generate(i)[0]
            raw = dump(t)
            doc = json.loads(Generator(t).prove())
            a,b = doc['variation']
            doc['variation'] = q(F(int(a),int(b))+1)
            with self.assertRaises(Invalid):
                check(raw,dump(doc))


if __name__ == '__main__':
    unittest.main()

