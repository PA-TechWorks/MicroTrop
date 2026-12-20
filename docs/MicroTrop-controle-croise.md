# MicroTrop — Contrôle croisé du certificat MT1

**20 décembre 2026 · Révision logicielle 1.1 · Fiche v4.4.1 · Format MT1-P inchangé**

## 1. Synthèse et décision

Le profil réel idéal MT1 peut être présenté comme un démonstrateur expérimental de vérification exacte sur polytope.  
Les deux lecteurs rendent les mêmes rapports sur les 3 000 certificats archivés, y compris les témoins et les 18 réfutations.  
Les deux modes retrouvent les extrema analytiques des 2 187 réseaux d’une famille finie.  
Les deux lecteurs rejettent les 3 037 cas invalides et classent les 11 cas hors domaine comme prévu.  
Deux défauts de taille ont été reproduits puis corrigés. Ils conduisaient à des refus, sans fausse certification observée.  
Z3 valide 34 implications dans leur encodage réel. Les 13 variantes volontairement affaiblies ont chacune un contre-exemple.  
La soundness du logiciel complet reste à démontrer. Les deux implémentations ont un auteur et une spécification communs.  
Aucun certificat MT1 ne couvre le calcul flottant, la quantification, le logarithme ou le rayon de stabilité.

### Appréciation par axe

Notes de jugement, sur 5. Les constats de la réévaluation antérieure restent valables dans leur périmètre. Je conserve les sept notes après réexamen. Le nouveau travail réduit le risque d’une erreur spécifique au lecteur Python, sans établir l’absence d’erreur commune.

| Axe | Note | Motif déterminant |
|---|---:|---|
| Correction mathématique | 4 | Déduction par induction et contrôles symboliques des règles. La traduction du programme en formules et les conditions réelles d’exécution demeurent partielles. |
| Complétude et cohérence | 4 | Deux refus expliqués, une conversion corrigée, une limite de format rendue explicite. Une entrée admise peut toujours exiger un certificat trop long. |
| Faisabilité et coût | 4 | Trois séries régénérées. Sur un même exemple, deux preuves de 2 096 et 5 056 258 octets donnent le même résultat. Le plafond mémoire reste ouvert. |
| Vérifiabilité | 4 | Deux arithmétiques rationnelles et deux contrôles d’optimalité, avec obligation d’accord disponible. La revue par une équipe distincte et une preuve formelle du lecteur manquent encore. |
| Positionnement scientifique | 3 | L’expérience mesure la redondance de deux implémentations sur MT1. Elle n’établit ni priorité théorique ni supériorité sur les outils comparables. La bibliographie documentée dans les rapports précédents n’a pas été réactualisée pour cette itération logicielle. |
| Publication GitHub | 3 | Code, instances, contrôles et manifeste sont fournis. Le choix de licence appartient au titulaire. La CI hébergée et une publication distante restent ouverts. |
| Planning | 3 | Le second lecteur fonctionne. Aucun relevé ne permet d’estimer avec confiance le coût de la mécanisation complète ou des profils exécutés. |

### Périmètre et méthode

La première lecture de la v4.3 avant son journal est conservée dans `baseline/premiere_lecture.txt`. Cette itération porte sur la fiche corrigée et sur le code produit depuis cette lecture. Elle connaît les conclusions antérieures. Les anciennes versions sont identifiées dans `docs/historique/`. Les données sont exclusivement synthétiques.

**Démontré** désigne ci-dessous un argument sur les objets mathématiques. **Exécuté** renvoie aux données obtenues dans cet environnement. **Résultat SMT** désigne une réponse de Z3 à une formule disponible. **Non vérifié** qualifie une propriété absente du protocole. Les attentes de généralisation sont des conjectures non prouvées.

## 2. Défauts et journal des corrections

### Bloquant pour toute extension de la conclusion

**B1 · Fiche §§2–3, phases 6 et 8.** La portée des deux lecteurs est identique. Un accord sur le réseau idéal n’établit aucune garantie sur un moteur matériel. Même sur les réels, si $A=\{0\}\subset P=[-1,1]$ et $f(x)=x$, la variation autour de zéro vaut 0 sur $A$ et 1 sur $P$. L’hypothèse H_P est vraie. L’égalité d’optimum sur $A$ est pourtant fausse. Le statut **CERTIFIÉ sous H_P** transmet une garantie universelle à un sous-ensemble admissible couvert. Une **RÉFUTATION SUR P** fournit un témoin sur $P$ dont la réalisabilité extérieure reste à établir. Pour les requêtes inconnues, le refus est maintenu.

**B2 · MT1 §3, si le contrôle de saturation est omis.** Il s’agit d’un défaut expérimentalement injecté. Soit $f(x)=\max(0,x)$ sur $[-1,1]$. Pour majorer $f$ par 0 sur la branche positive, prendre le témoin $w=0$ et la ligne $1-x$ avec multiplicateur 1. La pente de $-f$ est correcte sur cette branche. La constante est fausse car $1-w=1$. Au point $x=1/2$, la sortie dépasse 0. Un lecteur qui n’exigerait que la pente et la faisabilité accepterait ce raisonnement invalide. Les deux lecteurs livrés refusent cette preuve. La variante du minimum de $-\max(0,x)$ est également refusée. Voir `controls.txt` et `integration.json` dans `results/cross/`.

### Importants pour la complétude opérationnelle

**I1 · Production et MT1 §§1, 6. Deux tailles décimales incompatibles.** Poser $D=10^{2048}-1$, $P=[0,1/D]$, $x_0=0$ et $f(x)=x/2$. L’entrée est admise. La variation $1/(2D)$ est déjà réduite et son dénominateur compte 2 049 chiffres. Le producteur initial écrivait une preuve que son lecteur refusait. La limite de 2 048 caractères par entier inclut le signe éventuel.

**Correction exécutée.** Le producteur teste les entiers avant conversion décimale et avant publication du fichier. Il renvoie INCONCLUSIVE pour ce cas et ne crée aucun fichier. La limite demeure une restriction réelle de complétude. Pour $D=10^{2047}-1$, les deux lecteurs admettent la preuve de dénominateur à 2 048 chiffres. Aucun arrondi ne remplace un rationnel trop long.

**I2 · Rapport du lecteur et MT1 §6. Une valeur calculée peut excéder la limite d’affichage de Python.** Avec $n=10^{1500}$, prendre $P=[-1,1]^4$ et

$$
x_0=\left(\frac1{n-1},\frac1n,\frac1{n+1},0\right),
\qquad f(x)=(x_1+x_2+x_3,\;10x_4).
$$

Les extrema sont $[-3,3]$ et $[-10,10]$. La variation maximale en norme infinie vaut 10. Les littéraux de la preuve sont courts. La première sortie nominale vaut

$$
\frac{3n^2-1}{n(n-1)(n+1)}.
$$

Le numérateur vaut $-1$ modulo $n$ et 2 modulo $n-1$ et $n+1$. Ces derniers sont impairs, donc la fraction est irréductible. Son dénominateur $n^3-n$ a 4 500 chiffres. Le lecteur initial échouait en formant le rapport avec un seuil Python de 4 300 chiffres.

**Correction exécutée.** Pour le seul affichage nominal, le lecteur découpe chaque entier en blocs décimaux de 500 chiffres. La limite de sécurité globale du processus reste inchangée. Les littéraux des preuves conservent leurs restrictions. Le lecteur JavaScript restitue exactement la même valeur. Les deux refus initiaux et les sorties actuelles sont reproduits par `cross/regression.py`.

### Mineur pour la production, important pour le contrat de lecture

**M1 · Frontière JSON, MT1 §1.** Une validation souple des paramètres du producteur, par exemple un champ `extra` égal à `{}`, pouvait traiter un tableau vide et un objet vide de la même façon. Le lecteur exige un tableau. La validation préalable des types et tailles a été renforcée. Les tests incluent `32.0`, un booléen à la place du nombre de bits et un objet à la place de la liste de contraintes. Une instance mal formée reste sans certificat utilisable.

| Changement | Origine et correction | Fichiers et sections |
|---|---|---|
| R1 | I1, M1. Limites décimales, structures et octets contrôlés avant publication. | `src/produce.py`, MT1 §§1, 6 |
| R2 | I2. Affichage exact par blocs de la valeur nominale dérivée. | `verifier/check.py`, MT1 §6 |
| R3 | B2. Contrôle distinct des pentes, de la complémentarité et de l’atteinte. | `cross/frame.mjs`, MT1 §§2–3, 7 |
| R4 | B1. Un profil unique, deux rapports exigés, aucune conversion de cible implicite. | `cross/consensus.py`, MT1 §7 |
| R5 | Assurer la réfutabilité. Exemples adverses, grille finie, obligations SMT, anciens fichiers et protocole. | `cross/`, `results/cross/`, `docs/historique/`, présent rapport §§4–6 |

Les fichiers `docs/historique/produce.py.txt` et `check.py.txt` servent uniquement à reproduire les deux défauts. Leurs empreintes sont contrôlées contre l’ancien manifeste. Le correctif détaillé est dans `docs/historique/modifications.patch`. Le manifeste courant se trouve à la racine.


## 3. Ce que prouve la seconde méthode de lecture

### 3.1. Représentation de la cellule

**Démontré.** Une affine $a$ sur $\mathbb R^d$ est déterminée par les valeurs sur le repère $(0,e_1,\dots,e_d)$ puisque

$$
a(x)=a(0)+\sum_{j=1}^d x_j\bigl(a(e_j)-a(0)\bigr).
$$

Le lecteur JavaScript propage ces $d+1$ évaluations rationnelles. Pour chaque branche, il **force** l’identité ou la valeur zéro à toutes les sondes selon le choix de la branche. Recalculer le signe de ReLU aux sondes serait faux dès que le repère traverse plusieurs cellules. Les sondes peuvent toutes être hors de la cellule. Par exemple, pour $\max(0,-x)$ sur $[-2,-1]$, la bonne extension est $-x$ alors qu’une ReLU évaluée ordinairement en 0 et en 1 donne deux zéros. Le test `hors_repere` exige la plage $[1,2]$.

Par induction dans les couches, la fonction affine ainsi reconstruite coïncide avec le réseau en tout point du chemin. Pour une scission `S`, $z\ge0$ et $-z\ge0$ recouvrent le parent et donnent la même activation au point de contact. Pour `+` et `-`, le signe est recalculé sur la boîte. Pour `A` et `Z`, la différence entre la forme signée et une combinaison conique des lignes doit être constante et positive ou nulle sur le repère. Elle l’est donc partout. Une exclusion `X` nécessite une combinaison constante strictement négative, ce qui contredit la faisabilité.

### 3.2. Les deux tests d’optimalité sont équivalents

Écrire $r_i(x)\ge0$ les lignes de la cellule, $g=\sum_i\lambda_i r_i$ avec $\lambda_i\ge0$, et $h=y$ pour un minimum ou $h=-y$ pour un maximum. Les deux lecteurs contrôlent la faisabilité du témoin $w$ et réévaluent directement le réseau en ce point.

Le lecteur Python impose l’identité affine $h(x)-h(w)=g(x)$. Le lecteur JavaScript vérifie que $h-g$ est constante sur le repère et que $r_i(w)=0$ pour chaque terme de poids strictement positif. Alors $g(w)=0$, d’où $h-g=h(w)$ partout. Réciproquement, l’identité et la faisabilité donnent une somme nulle de termes positifs ou nuls en $w$. Chaque ligne de poids positif est donc saturée. Ainsi $h(x)\ge h(w)$ sur la cellule. Le raisonnement vaut sans hypothèse d’intérieur ambiant non vide.

Le premier lecteur agrège les extrema locaux. Le second contrôle directement que les valeurs locales respectent les deux bouts annoncés et qu’au moins un témoin atteint chaque bout pour chaque sortie. Une simple enveloppe plus large ne passe pas ce test. Les deux stratégies préservent l’ordre de parcours pour choisir le premier témoin en cas d’égalité.

### 3.3. Intervalles et verdicts

Pour une ligne $a^\top x+b$ avec $x_j\in[l_j,u_j]$, le lecteur JavaScript calcule

$$
c=b+\sum_j a_j(l_j+u_j)/2,\qquad
r=\sum_j |a_j|(u_j-l_j)/2.
$$

L’intervalle $[c-r,c+r]$ est identique à la somme des minima et maxima par terme du lecteur Python. Les ReLU cachées s’appliquent aux deux extrémités, la sortie reste affine. Cette propagation peut perdre les dépendances. On obtient une majoration. Une preuve `I` ne peut ni réfuter une borne, ni démontrer une instabilité, ni répondre à `EXACT`. La classe positive exige strictement $y>t$.

La formule du maximum de variation sur $P$ est

$$
S=\max_k\max\{u_k-f_k(x_0),f_k(x_0)-l_k\}.
$$

Quand $l_k,u_k$ sont les vrais extrema, un témoin d’une des composantes maximisantes suffit. Quand ce sont les bornes du filtre, seule l’inégalité supérieure est acquise. Les deux rapports distinguent `maximum atteint` de `majoration`.

### 3.4. Base de confiance

Le nouveau lecteur ne fait aucun appel au producteur, au lecteur Python, à un solveur ou à une bibliothèque de calcul flottant pour les décisions mathématiques. Il utilise des quotients réduits de `BigInt`, une pile explicite et un décodeur de mots IEEE différent. Les nombres natifs servent à la structure et aux compteurs. Le profil de lecture utilise l’égalité des octets canoniques de l’instance puis la cohérence de son empreinte. Une empreinte seule ne prouve ni provenance ni autorisation de la requête.

Le superviseur `cross/consensus.py` lit l’instance attendue et la preuve avec plafonds, en copie les octets dans un répertoire temporaire privé et lance les deux lecteurs séparément. Il exige un code de succès et l’égalité des rapports structurés, y compris les témoins, le profil et l’empreinte attendue. Un désaccord, une réponse partielle, un lecteur absent, un délai dépassé ou un échec conduisent à INCONCLUSIVE. Deux refus concordants hors domaine donnent HORS_DOMAINE. Une réfutation admise a le code de processus 0, comme une certification. Il faut lire le champ `verdict`.

Le choix d’exiger l’accord ajoute une condition de disponibilité. Le lecteur Python reste utilisable seul. Les limites temporelles internes sont coopératives et le superviseur impose en outre un délai par sous-processus de 130 secondes par défaut. Ce délai ne fournit ni plafond mémoire ni garantie de terminaison des entrées-sorties du superviseur lui-même. Ne tirer aucune conclusion positive d’une interruption.

## 4. Ce qui a été exécuté

### 4.1. Preuves archivées

Les fichiers `results/cross/crosscheck.csv` et `crosscheck.json` décrivent l’accord des rapports. Le banc `challenge.py` régénère aussi chaque preuve depuis son instance archivée et compare les octets.

| Série | Rapports identiques | Nœuds | Feuilles d’optimalité | Duaux d’extrema | Farkas | Signes locaux |
|---|---:|---:|---:|---:|---:|---:|
| Découpage global | 1 000 | 76 128 | 10 828 | 32 454 | 20 170 | 0 |
| Signes locaux | 1 000 | 55 834 | 10 807 | 32 396 | 0 | 20 135 |
| Étude synthétique | 1 000 | 1 156 | 20 | 40 | 0 | 0 |

Les deux premières séries sont appariées sur les mêmes 1 000 réseaux. La dernière étudie 1 000 instances d’un même réseau. Elle contient 897 décisions stables non signalées, 85 stables signalées et 18 instabilités prouvées sur $P$. Les 982 décisions stables ont ici été traitées par intervalles. Il serait injustifié d’annoncer 3 000 réseaux indépendants ou une mesure de précision prédictive. Les temps JavaScript du tableau brut incluent le transport interprocessus. Aucun classement de vitesse n’en est déduit.

### 4.2. Falsifications et contrôles positifs

| Mutation appliquée une fois par entrée d’une série | Nombre | Cause du refus vérifiée |
|---|---:|---|
| Multiplicateurs d’un objectif non constant doublés | 715 | Pente incompatible |
| Borne IBP modifiée | 494 | Enveloppe différente du recalcul |
| Vecteur de Farkas annulé | 447 | Constante nulle |
| Preuve locale vidée | 447 | Pente perdue |
| Seuil ramené au bord inférieur d’un intervalle non ponctuel, instance et empreinte actualisées | 411 | Filtre indécis |
| Témoin déplacé hors boîte | 287 | Infaisabilité |
| Suppression d’un fils | 106 | Arbre incomplet |
| Variation du filtre augmentée | 77 | Valeur annoncée incorrecte |
| Majorant exact élargi | 16 | Aucune atteinte |
| **Total** | **3 000** | **Deux refus par cas** |

Les 37 autres cas invalides sont ciblés, dont des erreurs de format, des états de requête incohérents et des bornes mensongères. Les 11 cas hors domaine comprennent 8 paramètres non finis et 3 violations sur l’entrée. Les 41 contrôles positifs couvrent entre autres le changement légitime des témoins, une homothétie positive de Farkas, les seuils à égalité, les zéros signés et des extrêmes finis en 32 et 64 bits. Le détail figure dans `challenges.csv` et `challenges.json`. Les deux cas inspirés des modèles SMT figurent séparément dans `integration.json`. Les séries se recoupent, elles ne fournissent aucune fréquence statistique de faux positifs.

### 4.3. Oracle analytique indépendant de l’énumération

Pour

$$
f(x)=e\max(0,ax+b)+g\max(0,cx+d)+h,\quad
(a,b,c,d,e,g,h)\in\{-1,0,1\}^7,
$$

les préactivations non constantes ne s’annulent qu’en $-1,0,1$. Sur $[-2,2]$, il suffit d’évaluer $f$ aux cinq entiers, y compris les extrémités. Les constantes ne créent aucune rupture supplémentaire. L’oracle emploie seulement l’arithmétique entière. Les deux modes sur les $3^7=2\,187$ réseaux donnent 4 374 certificats confrontés chacun aux deux lecteurs, avec vérification de la valeur nominale en 0, des extrema et de la variation. Il s’agit d’une exhaustivité pour les sept coefficients spécifiés.

### 4.4. Budget et dégénérescence

| Réseau `repetitions` | Nœuds | Feuilles | Octets de preuve | Résultat croisé |
|---|---:|---:|---:|---|
| Découpage global | 130 569 | 65 281 | 5 056 258 | Deux refus à 100 000 nœuds, puis $[0,64]$ à 150 000 |
| Signes locaux | 33 | 2 | 2 096 | $[0,64]$, 22 implications locales |

Huit copies de $\max(0,x)$ suivies de huit copies de la ReLU de leur somme et d’une addition finale donnent $64\max(0,x)$. Les motifs fermés peuvent donc être très nombreux pour deux véritables morceaux. Les deux modes produisent ici $S=64$. Ce contraste ne prédit pas un gain général. Sur la série ordinaire, l’écart est de 21 feuilles. Le test de stress emploie explicitement une limite interne élargie de 600 secondes pour la preuve volumineuse lors du rejeu autorisé.

Les dix tests d’origine sont passés. Les 17 essais du superviseur comprennent des exécutions réelles et des injections contrôlées de désaccords, de réponses tronquées ou d’échecs. Le contrôle de désaccord n’implique aucune hypothèse de fiabilité d’un seul des deux rapports.


## 5. Contrôle symbolique et limites de la preuve

### 5.1. Protocole

Chaque obligation a la forme $H\Rightarrow C$. Le programme demande d’abord si $H$ est satisfaisable, puis cherche un modèle de $H\land\neg C$. Un contexte propre est créé pour chaque requête. Toute réponse indéterminée ou inattendue interrompt le test. Des variantes intentionnellement fausses servent de contrôles négatifs. Les variables libres sont réelles. Un résultat UNSAT écarte les contre-exemples pour la formule écrite sous les hypothèses indiquées.

| Requêtes Z3 4.13.3.0, arithmétique réelle polynomiale sans quantificateur | Résultat observé |
|---|---:|
| Hypothèses seules | 34 SAT |
| Négations sous hypothèses des règles MT1 et des deux objectifs du réseau à une ReLU | 22 UNSAT |
| Négations sous hypothèses de lemmes des extensions | 12 UNSAT |
| Contrôles négatifs | 13 SAT |
| **Total** | **81 requêtes** |

Les formules sont dans `results/cross/logic.smt2`, les réponses dans `logic.csv`, les valeurs des contre-exemples dans `controls.txt`. Les modèles des contrôles négatifs peuvent varier avec le solveur. Des hypothèses satisfaisables écartent la vacuité par contradiction, sans exclure une hypothèse trop forte ni une erreur de traduction. La preuve d’induction sur un arbre arbitraire et la correspondance avec le code source restent des arguments humains. Aucun certificat de preuve interne de Z3 n’est rejoué ici.

### 5.2. Un réseau symbolique complet de topologie fixée

Deux requêtes concernent directement $f(x)=a\max(0,x-k)+b$ pour $x,k\in[-1,1]$ et $a,b$ réels libres. Le morceau gauche a la valeur $b$ atteinte en $k$. Pour la partie droite, les lignes sont $x+1,1-x,x-k$. Le témoin $w$ est dans $[k,1]$. Les multiplicateurs $u,v,r$ sont positifs ou nuls et vérifient

$$
\sigma a=u-v+r,\qquad
u(w+1)=v(1-w)=r(w-k)=0,
$$

avec $\sigma=1$ au minimum et $-1$ au maximum. La valeur globale annoncée $m$ est l’une des deux valeurs locales et $\sigma m$ est inférieure ou égale à chacune des deux valeurs signées. Z3 écarte simultanément une violation de la borne par un $x$ quelconque ou l’échec du témoin global, choisi entre $k$ et $w$. Les cas $k=\pm1$ sont admis. Cette vérification encode les mathématiques de cette topologie, sans lecture d’un fichier JSON.

Après suppression des égalités de saturation, Z3 fournit entre autres $a=1$, $b=k=w=m=0$, $u=r=0$, $v=1$, $x=1/2$ pour le maximum. C’est le cas B2. Le test d’intégration convertit cette affectation et celle du minimum en deux demandes `BOUND 0`. Les certificats d’origine réfutent cette borne. Les certificats falsifiés tentent de la faire accepter et se heurtent respectivement aux diagnostics `dualité` et `complémentarité` des deux lecteurs.

### 5.3. Points de la fiche revisités hors du chemin MT1

**Phase 6.** Poser $t=ju$ et $p=\prod_{i=1}^{j}(1+\varepsilon_i)$. L’obligation `ext_gamma_pas` vérifie

$$
\begin{gathered}
t,u\ge0,\quad t+u<1,\quad |\varepsilon|\le u,\quad
(1-t)|p-1|\le t\\
\Longrightarrow
(1-t-u)|p(1+\varepsilon)-1|\le t+u.
\end{gathered}
$$

Le cas initial $p=1,t=0$ et l’induction donnent $\gamma_j=ju/(1-ju)$. La monotonie est testée séparément. Dans l’arbre autorisé de $n$ produits et du biais, un terme traverse au plus $n$ additions et une multiplication. Les bornes scalaires testées donnent $|\widehat h|\le M+E$, la perturbation $|W|E$ et une erreur locale majorée par $\gamma_{n+1}(|W|(M+E)+|b|)$. Additionner les contributions donne la récurrence de la fiche. La non-expansivité de ReLU est testée pour deux signes quelconques.

Pour deux évaluations avec intervalles idéaux $[l,h]$ et $[p,q]$ et erreurs $e,e_0$, le majorant testé est $\max(h-p,q-l)+e+e_0$. Deux évaluations sous la même borne donnent $2e$. Une référence exacte a $e_0=0$. Le contrôle négatif avec erreurs opposées réfute l’usage d’une seule marge dans le modèle à deux erreurs libres. Il ne prouve pas qu’un matériel donné réalise cette paire d’erreurs. **Non vérifié** par ces formules, le graphe réel des instructions, les sous-normaux, la plage et le contrat H_fp.

**Prétraitement et logarithme.** La récurrence scalaire $s\le b,\ |e|\le d\Rightarrow s+ge\le b+|g|d$ donne l’inclusion dans $Gx\le h+|G|\delta_{\mathrm{pré}}$ par addition terme à terme. Elle ne donne pas une égalité avec la somme de Minkowski. Pour $0\le\delta<1$ et $|z|\le\delta$, Z3 vérifie $0<1/(1+z)\le1/(1-\delta)$. L’intégration réelle entre 0 et une erreur relative $r$ telle que $|r|\le\delta$ donne $|\log(1+r)|\le\delta/(1-\delta)$. L’intégration est un argument analytique. Le solveur contrôle uniquement l’encadrement rationnel de l’intégrande. Aucune erreur de bibliothèque logarithmique n’est incluse.

**Rayon.** Pour $t>0$, l’équivalence d’une ligne soumise à l’homothétie et de sa contrainte relevée est vérifiée avec $q=a+t(v-a)$ en coordonnées projetées. À zéro, les contraintes d’une boîte bornée imposent le centre coordonnée par coordonnée. Un bruit indépendant fixe peut subsister à $t=0$. Un contrôle négatif réfute sa multiplication par $t$. Pour un seuil strict, si un point du même polytope atteint au moins le seuil et un autre le dépasse, tout mélange convexe donnant un poids strictement positif au second le dépasse. L’obligation teste cette interpolation. L’existence d’un point strict et l’atteinte du premier rapport critique demandent leurs tests propres. Aucune preuve MT1 ne porte sur un LP de rayon.

## 6. Reproduction, questions ouvertes et prochains tests

### Commandes

Depuis la racine du dossier extrait, sous Linux x86-64, Python 3.12.16 et Node.js v24.24.0 utilisés ici. La bibliothèque native Z3 4.13.3.0 ne sert qu’au contrôle symbolique parmi les nouvelles commandes. Les fichiers d’instance et de preuve des exemples sont distincts.

```sh
python3 -I -S reproduce.py --integrity
python3 -I -S cross/consensus.py examples/farkas.json examples/farkas.proof.json
python3 -I -S cross/consensus.py examples/refutation.json examples/refutation.proof.json
python3 -I -S cross/consensus.py examples/annulation.json examples/farkas.proof.json
```

La dernière commande est volontairement négative. Elle doit rendre INCONCLUSIVE et le code 2. Pour relancer les expériences, choisir un dossier neuf. Les commandes suivantes sont deux choix distincts.

```sh
python3 -I -S cross/reproduce.py ../controle-simple
python3 -I -S cross/reproduce.py ../controle-complet --logic --stress
```

Le recalcul complet a été exécuté dans un répertoire neuf. Le script compare les colonnes déterministes des deux tables, les agrégats des falsifications, les formules et statuts SMT et les résultats de stress. Le contrôle n’exige pas l’égalité des mesures de temps ni des textes d’erreur. Les bancs d’origine d’entraînement, de MILP et d’arrondi ont leurs propres commandes dans `README.md`. Leurs mesures sont historiques et n’ont pas été relancées pour cette révision. Les contrôles croisés utilisent leurs instances archivées.

### Questions ouvertes

1. Peut-on formaliser le théorème « acceptation implique propriété sur $P$ » pour l’arbre entier, avec une sémantique explicite des égalités de frontière, puis le relier à un lecteur exécutable ?
2. Comment borner la mémoire et le coût de conversion en fonction des dimensions et des bits réels des rationnels, y compris avant toute émission de preuve ?
3. Quelles divergences produit une implémentation conçue par une équipe distincte ne disposant que du contrat MT1-P ?
4. Sur quels réseaux l’implication locale réduit-elle assez la taille de l’arbre pour compenser la recherche des duaux supplémentaires ? Toute généralisation du cas `repetitions` est une conjecture non prouvée.
5. Quel profil d’exécution peut documenter séparément les contrats de prétraitement, d’arrondi et de comparaison, avec preuve de plage ? Tant que ces contrats manquent, garder le refus.

### Prochaine semaine expérimentale proposée

| Jour | Travail | Critère de réfutation ou d’arrêt |
|---|---|---|
| J1 | Figer une sémantique inductive des chemins, du point nominal et des trois requêtes. | Deux interprétations donnent des labels distincts au seuil ou au zéro d’une ReLU. |
| J2 | Formaliser les combinaisons coniques et l’équivalence des tests duaux. | Un objectif admis ne borne pas un point faisable ou un multiplicateur négatif passe. |
| J3 | Composer scission, signe local, branche vide et atteinte en un théorème sur des arbres finis. | Une branche manquante ou une cellule fictive suffit à obtenir un verdict. |
| J4 | Tester les correspondances entre preuve abstraite, fichier et lecteurs sur les modèles SMT et les nombres longs. | Un rapport positif survit à la suppression d’une condition essentielle. |
| J5 | Publier localement un bilan des obligations résolues, ouvertes et réfutées, avec les plus petits témoins. | Si la preuve du décodage reste ouverte, maintenir la mention « lecteur non formellement vérifié ». |

Ce calendrier est une proposition de travail réfutable. L’achèvement d’une preuve machine complète en cinq jours demeure une conjecture non prouvée. Le plan du prototype initial figure dans la fiche v4.4.1.

