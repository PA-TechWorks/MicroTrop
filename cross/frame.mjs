#!/usr/bin/env node
// MT1-P : deuxième implémentation. Aucune importation du producteur ou du lecteur Python.
// Les valeurs d'une affine sur un repère de d+1 points décrivent toute son extension.
// Ces points ne sont jamais présumés appartenir à la cellule.
import { openSync, closeSync, readSync, fstatSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { createInterface } from 'node:readline';

const MAX_TASK = 262144, MAX_PROOF = 16777216;
function must(v, msg = 'champ invalide') {
  if (!v) throw new Error(msg);
}
class Outside extends Error {}
function domain(v, msg) { if (!v) throw new Outside(msg); }
function array(a, n) {
  must(Array.isArray(a) && (n === undefined || a.length === n), 'arité');
  return a;
}
function keys(a, expected) {
  must(a !== null && typeof a === 'object' && !Array.isArray(a));
  const names = Object.keys(a);
  must(names.length === expected.length && names.every((k, i) => k === expected[i]), 'clés ou ordre');
}
function decode(buf, limit) {
  must(Buffer.isBuffer(buf) && buf.length > 0 && buf.length <= limit, 'taille');
  const raw = buf.toString('latin1');
  // Aucune chaîne valide de MT1 n'a besoin d'échappements.
  must(!/[^\x20-\x7e]|\\/.test(raw), 'ASCII canonique');
  const v = JSON.parse(raw);
  must(JSON.stringify(v) === raw, 'sérialisation non canonique');
  return v;
}

// Toutes les opérations qui déterminent les signes, les bornes ou les témoins
// sont faites en BigInt. Les Number ne servent qu'aux dimensions et indices.
const ZERO = {n: 0n, d: 1n}, ONE = {n: 1n, d: 1n}, HALF = {n: 1n, d: 2n};
function gcd(a, b) {
  if (a < 0n) a = -a;
  while (b !== 0n) [a, b] = [b, a%b];
  return a;
}
function rat(n, d = 1n) {
  must(d > 0n, 'dénominateur');
  if (n === 0n) return ZERO;
  const g = gcd(n, d);
  return {n: n/g, d: d/g};
}
function literal(t) {
  const [a,b] = array(t, 2);
  must(typeof a === 'string' && typeof b === 'string' && a.length <= 2048 && b.length <= 2048);
  must(/^(0|-?[1-9][0-9]*)$/.test(a) && /^[1-9][0-9]*$/.test(b), 'entier non canonique');
  const n = BigInt(a), d = BigInt(b);
  must(gcd(n,d) === 1n, 'fraction non réduite');
  return {n,d};
}
function str(x) { return x.d === 1n ? String(x.n) : String(x.n)+'/'+String(x.d); }
function eq(a,b) { return a.n === b.n && a.d === b.d; }
function less(a,b) { return a.n*b.d < b.n*a.d; }
function min(a,b) { return less(a,b) ? a : b; }
function max(a,b) { return less(a,b) ? b : a; }
function neg(a) { return {n:-a.n, d:a.d}; }
function abs(a) { return a.n < 0n ? neg(a) : a; }
function add(a,b) {
  if (!a.n) return b;
  if (!b.n) return a;
  return rat(a.n*b.d+b.n*a.d, a.d*b.d);
}
function sub(a,b) { return add(a,neg(b)); }
function mul(a,b) {
  if (!a.n || !b.n) return ZERO;
  return rat(a.n*b.n, a.d*b.d);
}
function ieee(s, width) {
  must(typeof s === 'string' && s.length === width/4 && /^[0-9a-f]+$/.test(s), 'mot IEEE');
  const word = BigInt('0x'+s);
  const fraction = width === 32 ? 23n : 52n;
  const sign = 1n << (BigInt(width)-1n);
  const base = 1n << fraction;
  const limit = sign / base - 1n;
  const exp = (word % sign) / base;
  domain(exp !== limit, 'paramètre non fini');
  const significand = ((word % base) + (exp === 0n ? 0n : base)) * (word < sign ? 1n : -1n);
  const power = (exp === 0n ? 1n : exp) - limit/2n - fraction;
  return power < 0n ? rat(significand,1n << (-power)) : rat(significand << power);
}

function dot(row, point) {
  must(row.length === point.length + 1, 'dimension');
  return point.reduce((v,t,i) => add(v,mul(t,row[i])), row.at(-1));
}
function direct(net, p) {
  for (let l = 0; l < net.length; ++l) {
    const next = net[l].map(row => dot(row,p));
    p = l === net.length-1 ? next : next.map(x => max(ZERO,x));
  }
  return p;
}
function vec(v,n) { return array(v,n).map(literal); }
function slopes(f) { return f.slice(1).map(a => sub(a,f[0])); }
function evaluate(f, p) { return dot([...slopes(f), f[0]], p); }
function sameSlope(a,b) {
  // Les deux affines diffèrent d'une constante si l'écart est le même
  // sur l'origine et chacun des vecteurs de la base.
  const k = sub(a[0], b[0]);
  must(a.length === b.length && a.every((v,i) => eq(sub(v,b[i]),k)), 'pentes incompatibles');
  return k;
}
function interval(row, ranges) {
  // Centre et demi-largeur, arithmétique rationnelle.
  let center = row.at(-1), radius = ZERO;
  must(row.length === ranges.length+1);
  ranges.forEach(([a,b],j) => {
    center = add(center, mul(row[j], mul(HALF,add(a,b))));
    radius = add(radius, mul(abs(row[j]), mul(HALF,sub(b,a))));
  });
  return [sub(center,radius),add(center,radius)];
}
function ibp(net, box) {
  let prev = box;
  net.forEach((layer,l) => {
    prev = layer.map(w => {
      const pair = interval(w,prev);
      return l === net.length-1 ? pair : pair.map(z => max(z,ZERO));
    });
  });
  return prev;
}

function instance(buf) {
  const t = decode(buf,MAX_TASK);
  keys(t,['D','bits','box','extra','format','layers','model','query','x0']);
  must(t.format === 'MT1' && t.model === 'REAL_RELU' && (t.bits === 32 || t.bits === 64), 'profil');
  const d = array(t.x0).length;
  must(1 <= d && d <= 4);
  const nominal = vec(t.x0,d);
  const box = array(t.box,d).map(v => vec(v,2));
  const D = array(t.D,d).map(v => vec(v,2));
  // Repère affine dans l'espace ambiant, même si P est un singleton.
  const probes = Array.from({length:d+1},(_,i) =>
    Array.from({length:d},(_,j) => i === j+1 ? ONE : ZERO));
  const root = [];
  box.forEach(([a,b],j) => {
    domain(!less(a,D[j][0]) && !less(D[j][1],b) &&
           !less(nominal[j],a) && !less(b,nominal[j]), 'boîte ou ancre hors domaine');
    root.push(probes.map(p => sub(p[j],a)), probes.map(p => sub(b,p[j])));
  });
  must(array(t.extra).length <= 16);
  for (const r of t.extra) {
    const w = vec(r,d+1);
    domain(dot(w,nominal).n >= 0n, 'ancre hors polytope');
    root.push(probes.map(p => dot(w,p)));
  }
  must(array(t.layers).length >= 1 && t.layers.length <= 3);
  let length = d;
  const net = t.layers.map(layer => {
    must(array(layer).length >= 1 && layer.length <= 8);
    const rows = layer.map(w => array(w,length+1).map(s => ieee(s,t.bits)));
    length = rows.length;
    return rows;
  });
  const op = array(t.query)[0];
  must(op === 'EXACT' || op === 'BOUND' || (op === 'THRESHOLD' && length === 1), 'requête');
  array(t.query, op === 'EXACT' ? 1 : 2);
  const target = op === 'EXACT' ? null : literal(t.query[1]);
  if (op === 'BOUND') must(target.n >= 0n);
  return {net, root, d, m:length, probes, box, op, target, nominal:direct(net,nominal)};
}

// Chaque ligne est le tableau de ses valeurs sur les points du repère.
function combine(rows, data, tightAt = null) {
  must(array(data).length <= rows.length);
  const result = rows[0].map(() => ZERO);
  let prior = -1;
  for (const item of data) {
    const [i,raw] = array(item,2);
    must(Number.isSafeInteger(i) && i > prior && i < rows.length, 'indice de ligne');
    prior = i;
    const w = literal(raw);
    must(w.n > 0n, 'coefficient non positif');
    if (tightAt !== null) must(tightAt[i].n === 0n, 'complémentarité');
    for (let k=0; k<result.length; ++k) result[k] = add(result[k],mul(w,rows[i][k]));
  }
  return result;
}

export function verify(taskBytes, proofBytes, {maxNodes = 100000, maxSeconds = 120} = {}) {
  must(Number.isSafeInteger(maxNodes) && maxNodes > 0 &&
       Number.isSafeInteger(maxSeconds) && maxSeconds > 0, 'budget');
  const end = process.hrtime.bigint() + BigInt(maxSeconds)*1000000000n;
  const {net, root, d, m, probes, box, op, target, nominal} = instance(taskBytes);
  const proof = decode(proofBytes,MAX_PROOF);
  keys(proof,['bounds','instance','schema','sha256','tree','variation']);
  must(proof.schema === 'MT1-P' && JSON.stringify(proof.instance) === taskBytes.toString('latin1'),
       'instance attendue différente');
  const hash = createHash('sha256').update(taskBytes).digest('hex');
  must(proof.sha256 === hash, 'empreinte');
  const declared = array(proof.bounds,m).map(b => vec(b,2));
  const variation = literal(proof.variation);
  const count = {nodes:0, leaves:0, duals:0, farkas:0};
  const witnesses = Array.from({length:m},()=>[null,null]);
  const filtered = array(proof.tree).length === 1 && proof.tree[0] === 'I';
  function guard() {
    must(count.nodes <= maxNodes && process.hrtime.bigint() < end, 'budget');
  }
  if (filtered) {
    ++count.nodes;
    must(op !== 'EXACT', 'IBP pour optimum');
    ibp(net,box).forEach(([a,b],k) =>
      must(eq(a,declared[k][0]) && eq(b,declared[k][1]), 'IBP incohérent'));
  } else {
    // Une pile explicite porte les points du repère propagés couche par couche.
    // Les activations sont FORCÉES selon le chemin et non selon le signe aux sondes.
    const pending = [{node:proof.tree, rows:root, layer:0, pop:probes, partial:[]}];
    while (pending.length) {
      let {node,rows,layer,pop,partial} = pending.pop();
      ++count.nodes;
      guard();
      const tag = array(node)[0];
      if (tag === 'X') {
        array(node,2);
        const combination = combine(rows,node[1]);
        must(combination[0].n < 0n && combination.every(x => eq(x,combination[0])), 'Farkas');
        ++count.farkas;
        continue;
      }
      if (layer === net.length-1) {
        must(tag === 'L' && partial.length === 0, 'feuille attendue');
        array(node,2);
        ++count.leaves;
        array(node[1],m).forEach((pair,k) => {
          const y = pop.map(p => dot(net[layer][k],p));
          array(pair,2).forEach((evidence,s) => {
            const [pt,vector] = array(evidence,2);
            const p = vec(pt,d);
            const residues = rows.map(r => evaluate(r,p));
            must(residues.every(x => x.n >= 0n), 'témoin infaisable');
            const val = direct(net,p)[k];
            must(eq(evaluate(y,p),val), 'sortie incompatible');
            // Vérification KKT exacte pour la feuille. Chaque contrainte de
            // multiplicateur positif doit être saturée au témoin.
            sameSlope(s === 0 ? y : y.map(neg),combine(rows,vector,residues));
            ++count.duals;
            // Une borne globale doit dominer chaque optimum local et être atteinte.
            const claim = declared[k][s];
            must(s === 0 ? !less(val,claim) : !less(claim,val), 'borne globale fausse');
            if (eq(val,claim) && witnesses[k][s] === null) witnesses[k][s] = p.map(str);
          });
        });
        continue;
      }
      const z = pop.map(p => dot(net[layer][partial.length],p));
      const next = (child,active,H) => {
        const part = [...partial, active ? z : z.map(() => ZERO)];
        if (part.length < net[layer].length) {
          pending.push({node:child, rows:H, layer, pop, partial:part});
        } else {
          const newPop = pop.map((_,j) => part.map(col => col[j]));
          pending.push({node:child, rows:H, layer:layer+1, pop:newPop, partial:[]});
        }
      };
      switch (tag) {
        case 'S':
          array(node,3);
          next(node[2],false,[...rows,z.map(neg)]);
          next(node[1],true,[...rows,z]);
          break;
        case 'A': case 'Z': {
          array(node,3);
          const delta = sameSlope(tag === 'A' ? z : z.map(neg),combine(rows,node[1]));
          must(delta.n >= 0n, 'implication locale');
          count.implications = (count.implications ?? 0)+1;
          next(node[2],tag === 'A',rows);
          break;
        }
        case '+': case '-': {
          array(node,2);
          const signed = tag === '+' ? z : z.map(neg);
          const [lo] = interval([...slopes(signed),signed[0]],box);
          must(lo.n >= 0n, 'signe sur boîte');
          next(node[1],tag === '+',rows);
          break;
        }
        default: throw new Error('instruction inconnue ou feuille prématurée');
      }
    }
    must(count.leaves > 0 && witnesses.every(pair => pair.every(p => p !== null)), 'atteinte manquante');
  }
  let S = ZERO;
  declared.forEach(([a,b],k) => {
    must(!less(nominal[k],a) && !less(b,nominal[k]), 'ancre non couverte');
    S = max(S,max(sub(nominal[k],a),sub(b,nominal[k])));
  });
  must(eq(S,variation), 'variation');
  let verdict = 'CERTIFIÉ sous H_P', property = 'EXTREMA EXACTS';
  if (op === 'BOUND') {
    if (less(target,S)) {
      must(!filtered, 'filtre non concluant');
      verdict = 'RÉFUTATION SUR P';
      property = 'DÉPASSEMENT PROUVÉ';
    } else property = 'BORNE RESPECTÉE';
  }
  if (op === 'THRESHOLD') {
    if (less(target,declared[0][0])) property = 'STABLE signalé';
    else if (!less(target,declared[0][1])) property = 'STABLE non signalé';
    else {
      must(!filtered, 'filtre non concluant');
      verdict = 'RÉFUTATION SUR P';
      property = 'INSTABLE prouvé sur P';
    }
  }
  const answer = {verdict, property, profile:'réel idéal MT1',
    hypothesis:'H_P : P contient toutes les perturbations admissibles. Les témoins portent sur P.',
    instance:hash, method:filtered?'IBP':'EXACT',
    bounds:declared.map(v=>v.map(str)), nominal:nominal.map(str),
    variation:str(S), variation_kind:filtered?'majoration':'maximum atteint',
    witnesses:filtered?null:witnesses, checks:count};
  guard();
  return answer;
}

function bytes(file,limit) {
  const fd = openSync(file,'r');
  try {
    const st = fstatSync(fd);
    must(st.isFile() && st.size > 0 && st.size <= limit,'fichier ou taille');
    const buf = Buffer.alloc(st.size);
    let at = 0;
    while (at < buf.length) {
      const n = readSync(fd,buf,at,buf.length-at,null);
      must(n > 0,'lecture tronquée');
      at += n;
    }
    must(readSync(fd,Buffer.alloc(1),0,1,null) === 0,'données supplémentaires');
    return buf;
  } finally { closeSync(fd); }
}
function refusal(e) {
  return {verdict:e instanceof Outside ? 'HORS_DOMAINE':'INCONCLUSIVE',reason:e.message};
}
if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  const args = process.argv.slice(2);
  if (args.length === 1 && args[0] === '--lab') {
    // Pilote des tests, données générées localement. Un couple de lignes encodées par appel.
    for await (const line of createInterface({input:process.stdin,crlfDelay:Infinity})) {
      try {
        const pair = array(JSON.parse(line),2).map(s => Buffer.from(s,'base64'));
        console.log(JSON.stringify(verify(...pair)));
      } catch (e) { console.log(JSON.stringify(refusal(e))); }
    }
  } else {
    try {
      must(args.length === 2,'usage: node frame.mjs INSTANCE PREUVE');
      console.log(JSON.stringify(verify(bytes(args[0],MAX_TASK),bytes(args[1],MAX_PROOF))));
    } catch (e) {
      console.log(JSON.stringify(refusal(e)));
      process.exitCode = 2;
    }
  }
}

