# MicroTrop — Réévaluation scientifique après exécution

**19 décembre 2026 · Fiche v4.4, erratum v4.4.1 et prototype MT1**  
Tout le corpus est synthétique. Le dossier contient les instances, deux modes de preuve, un lecteur autonome, les résultats par instance et les scripts de reproduction.

## 1. Synthèse et notation

**Décision.** Le profil de vérification idéale MT1 justifie un dépôt de recherche après choix de licence. Toute annonce de certification d’une exécution matérielle reste prématurée.  
Les deux modes de preuve donnent les mêmes extrema sur 1 000 réseaux. Z3 confirme 8 000 réponses attendues sur ces instances.  
Le lecteur rejoue les certificats dans un processus sans solveur. Sa correction logicielle n’est pas démontrée mécaniquement.  
Les tests de réfutation rejettent notamment 1 000 falsifications du maximum annoncé.  
Le MILP avec réglage de faisabilité usuel dépasse notre seuil d’alerte sur 7 des 3 000 objectifs.  
La preuve locale de signe résout le cas dégénéré à 65 281 feuilles en 2 feuilles, mais réduit seulement de 21 le total des feuilles sur les 1 000 réseaux courants.  
La stabilité d’une décision ne mesure pas sa qualité. Parmi les 982 décisions stables de l’étude synthétique, 22 sont fausses.  
La priorité scientifique du calcul de certificats n’est pas établie. La contribution à défendre est une mise en œuvre reproductible et mesurée.

### Sept axes

Les anciennes notes portaient sur une fiche v4.3 sans code. Les nouvelles portent sur la spécification v4.4 corrigée **et le périmètre réellement exécuté**. Le changement de matériel évalué interdit d’interpréter l’écart comme une mesure statistique de progrès. Chaque note est un jugement argumenté.

| Axe | v4.3 | Après exécution / 5 | Justification et condition manquante pour 5 |
|---|---:|---:|---|
| Correction mathématique | 2 | **4** | Preuve des règles par induction, duaux et témoins exacts, contrôles indépendants. Hypothèses environnementales et quelques ambiguïtés corrigées. Les extensions n’ont pas la même couverture de preuve. |
| Complétude et cohérence | 2 | **4** | Profil, refus et objectifs distincts. La complétude théorique vaut pour l’idéal à ressources illimitées. La boîte d’entrée du profil, le nombre de lignes et les limites de lecture restreignent son implémentation. |
| Faisabilité et coût | 3 | **4** | Campagne 1–4D menée à terme et mesures appariées. Les paramètres simples de cette campagne et les petites coupures ne représentent pas toutes les tailles d’entiers. Pas de plafond mémoire dur. |
| Vérifiabilité | 3 | **4** | Rejeu isolé, instance externe, Farkas, duaux, deux sens, témoins, filtre et signes locaux. Implémentations différentes écrites au cours de la même étude. Relecture tierce et preuve du code encore absentes. |
| Positionnement scientifique | 2 | **3** | Correspondance algébrique avec une antériorité très proche et mesures nouvelles sur le prototype. Aucun avantage établi contre des outils concurrents exécutés sur des requêtes identiques. |
| Préparation GitHub | 3 | **3** | Sources, tests, données synthétiques, versions, notices et manifeste livrés. Licence du projet, contrôle d’un dépôt distant et CI hébergée encore ouverts. |
| Réalisme du planning | 2 | **3** | Premier jalon et une partie du noyau général réalisés. Aucun relevé de charge humaine ni preuve que l’intégralité des extensions tiendrait en sept semaines. |

### Méthode et indépendance

La première revue a bien dissocié le corps de la v4.3 et son journal. La note de première lecture est archivée. La présente réévaluation connaît les corrections précédentes. Elle ne prétend pas refaire une lecture aveugle avec un évaluateur différent. Les affirmations ont été réexaminées par dérivation, tests de réfutation, reproduction des anciennes campagnes et nouveaux programmes. Aucun code de dépôt préexistant de l’auteur n’a été inspecté.

**Preuve** signifie ici une déduction sur les objets mathématiques spécifiés. **Exécuté** renvoie à des données du dossier. **Conjecture non prouvée** qualifie une attente de généralisation ou de performance. **Non vérifié** signale une propriété non établie. Les deux programmes ont des fonctions distinctes de décodage, d’intervalle et de calcul des affines. Ils partagent l’arithmétique multiprécision de Python et la définition mathématique de la tâche. Le banc Z3 partage les données d’entrée et encode les ReLU indépendamment de l’arbre. C’est une redondance d’implémentation, avec des modes communs de défaillance possibles.

## 2. Défaillances, limites et réfutations par gravité

### Bloquant pour la revendication concernée

| Référence | Défaut ou scénario dangereux | Preuve, contre-exemple ou statut | Action |
|---|---|---|---|
| B1 · v4.4 §§2–3, C.4 | L’exactitude sur $P$ pourrait être reportée telle quelle sur les seules perturbations réalisables. | **Contre-exemple.** Pour $A=\{0\}\subset P=[-1,1]$, $f(x)=x$, $x_0=0$, les variations sont 0 et 1. H_P est vraie. L’égalité d’optimum extérieure est fausse. | Conserver la portée de l’optimum et de la réfutation sur $P$. H_P transmet une borne supérieure. C27. |
| B2 · v4.4 phases 6 et 8 | Attribuer le certificat idéal MT1 à une cible flottante ou quantifiée dépasserait le contrat. | **Contre-exemple reproduit.** Le brut $2^{23}+x$ arrondi en binaire32 et recentré déplace le nominal $1/2$ en 0 et l’entrée $3/2$ en 2. La formule v4.3 mal centrée reste inférieure à 2. Les erreurs réseau seules ne suffisent pas. L’ancienne correction de v4.4 par deux ensembles est valide. | Les requêtes d’exécution sont refusées. H_fp, H_pré, H_log et H_cmp restent des contrats distincts. |
| B3 · v4.4 phase 7 | « Intérieur relatif non vide » interprété dans l’enveloppe propre de chaque cellule inclut les faces fictives. | **Contre-exemple exécuté et calcul.** Deux copies de ReLU soustraites donnent 0 partout. Les motifs mixtes ne rencontrent que 0 mais portent des pentes $-1,1$. Le singleton a un intérieur relatif dans sa propre enveloppe. Une formule littérale rendrait 1 au lieu de 0 pour Lipschitz. | Imposer l’intérieur dans l’enveloppe affine de $B$. MT1 ne délivre aucun certificat de Lipschitz. C28. |

Il s’agit de limites de revendication ou d’ambiguïtés de spécification. **Aucun faux verdict positif de MT1 n’a été mis en évidence dans les essais décrits.** Cette phrase ne garantit pas qu’il n’en existe aucun.

### Importants

| Référence | Analyse et preuve | Traitement |
|---|---|---|
| I1 · Phase 3 | **Exécuté.** 130 569 nœuds pour une fonction à deux morceaux. La limite ordinaire de 100 000 est trop basse pour cette instance sans implication locale. | Ajouter le saut prouvé sur la cellule entière. Mesurer aussi les régressions. C30. |
| I2 · Phase 5 | **Exécuté.** Statut optimal et écart relatif d’optimisation réglé à zéro coexistent avec une erreur d’objectif de l’ordre de $10^{-6}$ sur sept cas. | Conserver le MILP hors certification. Recalculer les entrées, la sortie et les résidus. C32. |
| I3 · Phase 7 | **Contre-exemple.** Une boule $P=[-1,1]$ centrée en 0, homothétisée autour de $x_0=1$, donne $P_t=[1-2t,1]$. Atteindre 0 demande $t=1/2$, pour une distance 1 et non $1/2$. | Le facteur rayon de boule × rapport suppose une boule centrée en $x_0$. C29. |
| I4 · Phases 1 et 4 | **Contre-exemple à une extrapolation.** Un poids binaire64 de valeur $2^{-1074}$ requiert un dénominateur de 1 075 bits. Les 38 bits maximum mesurés dans les témoins et vecteurs du nouveau corpus ne bornent pas les calculs internes. | Tester et rapporter séparément les extrêmes IEEE, puis mesurer mémoire et tailles des intermédiaires. |
| I5 · Phases 4 et 8 | **Inspection du code.** Le délai est contrôlé à des points explicites et la taille finale du fichier après construction. Une très grosse sérialisation peut dépasser la mémoire avant ce contrôle. | Le superviseur doit traiter toute interruption comme INCONCLUSIVE. Un confinement mémoire robuste et une lecture en flux restent à faire. |
| I6 · Phase 2, annexe C | **Non vérifié.** Bibliothèque PyTorch absente de l’environnement. Un graphe externe avec crochet modifiant la sortie peut avoir les mêmes paramètres exportés. | Le modèle de confiance est le manifeste attendu. L’étude entraîne un MLP NumPy CPU et ne prétend pas tester un export PyTorch. |
| I7 · Phase 4, annexe D | **Source et limite.** Le manuel historique de cddlib décrit une voie interne en double. La présence d’interfaces rationnelles ne prouve pas l’absence d’une telle initialisation. Voie native précise non vérifiée faute de bibliothèque installée. | Aucune intégration de cddlib. Le démonstrateur utilise des entiers et fractions jusqu’aux multiplicateurs. |
| I8 · §8, D | **Conjecture non prouvée.** Deux passages dans un même environnement ne démontrent ni la reproductibilité multiarchitecture ni un calendrier complet. | Publier les commandes et les limites, préparer une deuxième plateforme, ne pas annoncer de calendrier garanti. |

### Mineurs

- **M1, phase 8.** Une modification de preuve n’est pas forcément frauduleuse. Les tests acceptent une preuve de Farkas multipliée par 7. La stricte négativité, les signes et les identités sont contrôlés.
- **M2, annexe C.** AP et aire trapézoïdale sous la courbe précision–rappel ne sont pas interchangeables. Par exemple, sur les deux points rappel–précision $(0,1)$ et $(1,1/2)$, la somme pondérée par les incréments de rappel vaut $1/2$ et l’intégrale trapézoïdale $3/4$. Le pilote annonce explicitement la précision moyenne AP.
- **M3, phase 8.** La taille de code visée en v4.3 ne quantifiait pas la base de confiance. Le lecteur unitaire compte ici 289 lignes physiques, auxquelles s’ajoute un pilote distinct pour les lots. Python, la bibliothèque standard, le système et le manifeste externe restent nécessaires.

## 3. Contrôles mathématiques repris

| Objet | Conclusion et justification |
|---|---|
| Intervalles | **Valide.** Additionner les minima et maxima de chaque terme selon le signe puis appliquer la monotonie de ReLU. La couche finale reste affine. L’exactitude des opérations rationnelles n’implique aucune conservation des corrélations. |
| Enveloppe d’entrée | **Valide comme inclusion.** Pour $x=q+e$, $Gq\le h$ et $\operatorname{abs}(e)\le\Delta$ donnent $Gx\le h+\operatorname{abs}(G)\Delta$. Sur le losange unité et le bruit carré unité, $(3,0)$ appartient au relâchement, alors que toute somme réelle a une première coordonnée au plus 2. Test reproduit. |
| Facteurs d’arrondi | **Valide sous H_fp.** Avec $n$ produits et le biais, un terme traverse au plus $n+1$ arrondis dans l’arbre standard. L’écart d’un produit de $j$ facteurs relatifs à 1 est majoré par $\gamma_j=ju/(1-ju)$ pour $ju<1$. Les conversions supplémentaires et les sous-dépassements demandent un autre modèle. |
| Propagation | **Valide.** Au changement des entrées, ajouter $\operatorname{abs}(W)E$. L’erreur locale est au plus $\gamma_{n+1}(\operatorname{abs}(W)(M+E)+\operatorname{abs}(b))$. ReLU ne dilate pas les différences, même quand les signes diffèrent. |
| Référence | **Valide en v4.4.** Si l’entrée exécutée varie dans $B$ et le nominal dans $B_0$, la borne par sortie est $\max(u-l_0,u_0-l)+e+e_0$. Le facteur 2 correspond à deux erreurs sous une borne uniforme lorsque les ancrages sont corrects. Une seule erreur suffit face à une valeur fixée. |
| Dualité et Farkas | **Valides.** Pour des lignes $r_i(x)\ge0$, une somme à coefficients positifs ou nuls est positive ou nulle. Si elle vaut une constante strictement négative, la branche est vide. Si elle vaut $y(x)-y(w)$ et si $w$ est faisable, $w$ est un minimiseur. Inverser le signe pour le maximum. |
| Logarithme | **Valide.** Sur $0\le\delta<1$, $-\log(1-\delta)$ est l’intégrale de $1/(1-t)$ entre 0 et $\delta$, donc au plus $\delta/(1-\delta)$. Le logarithme mathématique encadré par série et celui d’une bibliothèque cible sont deux objets distincts. |
| Comptage | **Valide après distinction.** $163^2=26\,569$ majore les chambres pleines issues de deux arrangements successifs en dimension 4 de largeur 8. Le majorant des chemins fermés est $2^{16}=65\,536$. Une cellule d’intérieur vide peut porter plusieurs chemins. |
| Score E1 | **Valide comme projet idéal.** Énumérer les signes des résidus rend la somme des valeurs absolues affine localement. Pour une exécution, les erreurs par composante s’additionnent avant les éventuels arrondis du score. E1 reste hors profil MT1. |
| Tropical | **Portée limitée.** Si $g=H-Q$ alors $\max(g,0)=\max(H,Q)-Q$. Les pentes rationnelles demandent la convention généralisée ou une remise à l’échelle. Une empreinte de formes seules ne distingue pas la valeur absolue de son opposé sur un intervalle symétrique. |

### Rayon et seuil strict

Pour $t>0$, substituer $p=x_0+(q-x_0)/t$ dans $Gp\le h$. À zéro, le cône de récession d’un polytope borné vaut $\{0\}$. Le LP relevé est donc fondé. Le bruit fixe $e$ est ajouté après l’homothétie. Sur une feuille convexe, la fermeture de $s>c$ par $s\ge c$ conserve l’infimum uniquement après preuve qu’un point strict existe. Les combinaisons convexes d’un point limite et de ce point strict approchent la limite par l’intérieur.

**Contrôle supplémentaire démontré.** Pour un score continu, une marge fixe et le même bruit admissible à toute échelle, un premier franchissement strict global à un rapport positif ne peut être atteint. Si $s(x_0+t(p-x_0)+e)>c$ à $t>0$, la même inégalité subsiste pour une diminution assez petite de $t$ à $p,e$ fixés. Il peut y avoir changement de feuille. À $t=0$, tester séparément la référence et le bruit. Cette propriété ne remplace pas le test d’existence stricte dans chaque feuille.

Les 120 cas du premier banc ont été rejoués. Les 378 requêtes Z3 avec élimination des quantificateurs donnent 51 minima atteints, 35 infimums non atteints et 34 ensembles vides. Ils couvrent le modèle de marge déclaré. Aucun certificat MT1 de rayon n’a été produit.

## 4. Expériences et coûts mesurés

### 4.1 Protocole reproductible

Linux x86-64, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, HiGHS 1.8.0, libz3 4.13.3.0 et scikit-learn 1.8.0. Les scripts ne nécessitent aucune donnée réelle. Le lecteur a été copié avec son seul pilote de lots dans un dossier isolé et lancé avec `python -I -S`. La campagne ne constitue pas un test de déconnexion physique du réseau.

**Réplication intégrale.** Une nouvelle exécution dans un répertoire neuf a reconstruit les données depuis leurs générateurs, les preuves puis les contrôles. Les fichiers d’instances et de preuves des deux modes, les données et preuves de l’étude synthétique, les deux CSV MILP et le bilan d’arrondi ont été comparés octet pour octet sans différence. Les trois fichiers JSON historiques concordent eux aussi. Les dix groupes de tests automatisés passent lors des deux exécutions. Les mesures de temps sont conservées séparément. Cette réplication concerne le même environnement logiciel et matériel.

**Banc antérieur.** Les trois fichiers JSON de référence de la première étude ont été reproduits octet pour octet. Le banc compte 1 440 réseaux de dimension 1–3, 11 520 requêtes Z3, 166 666 comparaisons scalaires et les 120 cas de rayon ci-dessus. Il sert de ligne de base. Il ne validait pas le nouveau lecteur de certificats.

**Nouveau plan.** Produit de quatre dimensions, cinq largeurs 4–8, deux profondeurs cachées, cinq familles de polytopes et cinq répétitions. Chaque instance a sa propre graine $441917+i$, $0\le i<1000$. Au total, 500 réseaux à une sortie et 500 à deux sorties. Le format de stockage est réparti en 500 binaires32 et 500 binaires64. Coefficients tirés sur une grille de pas $1/8$ entre $-2$ et 2, donc représentables dans les deux formats. Ils ne simulent pas la totalité des mantisses et des exposants. La largeur est constante entre les deux couches lorsqu’il y en a deux. Les combinaisons de format et de sorties ne sont pas un tirage indépendant de tous les facteurs.

Les racines sont des boîtes, éventuellement augmentées de lignes. La collecte initiale des 1 000 réseaux a été répartie en quatre processus de 250. Les coûts CPU instrumentés ci-dessous proviennent de passages séparés en série. Les calculs de réseau sont rationnels dans le producteur et le lecteur. Chaque entrée SMT emploie les coefficients d’origine et des conditions `ite`. Chaque sortie fait l’objet de deux impossibilités et de deux atteintes. Par réseau, deux requêtes supplémentaires testent le dépassement de $S$ et l’atteinte par au moins une composante.

### 4.2 Noyau exact et niveau 1

| Famille, 200 instances chacune | Feuilles de référence | Maximum par instance | Octets des preuves | Filtre décide $S\le1$ |
|---|---:|---:|---:|---:|
| Boîte asymétrique | 4 464 | 342 | 2 772 366 | 9 |
| Premier axe fixé | 1 910 | 83 | 1 280 010 | 64 |
| Égalité sur la somme des écarts | 1 794 | 169 | 1 450 501 | 6 |
| Deux coupures supplémentaires | 2 384 | 93 | 1 696 934 | 8 |
| Petite boîte de demi-largeur $1/32$ | 276 | 12 | 339 659 | 166 |
| **Total** | **10 828** | **342** | **7 539 470** | **253** |

Les 8 000 requêtes Z3 ont donné les réponses attendues, 4 000 SAT et 4 000 UNSAT. Les 1 500 composantes vérifiées sont incluses dans les intervalles, dont 1 320 strictement plus larges sur au moins un côté. Le filtre certifie directement 253 bornes $S\le1$. Le niveau 2 en ajoute 147 et prouve 600 dépassements sur les racines demandées. Sur les 500 tâches scalaires à seuil 0, le filtre tranche 220 décisions. Ces proportions ne sont pas des taux de succès universels.

**Exhaustivité finie supplémentaire.** Les $3^7=2\,187$ réseaux 1D de deux ReLU à sept paramètres dans $\{-1,0,1\}$ sur $[-2,2]$ ont été vérifiés dans les deux modes. L’oracle analytique évalue séparément les extrémités, 0 et les abscisses de rupture. Cette exhaustivité porte sur le gabarit et l’alphabet choisis.

### 4.3 Charge de preuve

| Mesure de référence | Total | Médiane par réseau | 95e centile empirique | Maximum |
|---|---:|---:|---:|---:|
| Nœuds | 76 128 | 21 | 339 | 1 975 |
| Feuilles | 10 828 | 3 | 47 | 342 |
| Farkas | 20 170 | 3 | 99 | 630 |
| Duaux de bornes | 32 454 | 6 | 134 | 720 |
| Objectifs résolus | 52 624 | 13 | 253 | 1 314 |
| Bases essayées | 98 904 | 18 | 416 | 3 891 |
| Octets par certificat, séparateur JSONL exclu | 7 539 470 | 2 363,5 | 31 248 | 194 034 |

Le 95e centile est la 950e valeur triée sur 1 000. Les objectifs additionnent les deux côtés de chaque sortie de chaque feuille et un objectif par exclusion. Ils ne sont pas des appels à cddlib. Le nombre d’appels à un solveur de production externe est nul. Les bornes d’entrée de base proviennent directement de la boîte déclarée.

Dans ces fichiers, les vecteurs de Farkas occupent 1 890 956 octets et les duaux des feuilles 2 139 478 octets, en sérialisation JSON compacte des listes de multiplicateurs seules. Les points d’atteinte occupent 1 537 891 octets. On compte 86 430 coefficients de Farkas et 101 046 coefficients duaux non nuls. Le maximum de 38 bits porte sur les entiers de ces vecteurs et points. Le banc antérieur à coefficients moins simples atteignait 363 bits au numérateur sur un autre ensemble d’objets. Il ne faut pas comparer ces deux maxima comme une amélioration algorithmique.

| Temps CPU cumulés de 1 000 instances | Passage 1 | Passage 2 |
|---|---:|---:|
| Production instrumentée | 9,837 s | 10,021 s |
| Dont minima de rejet et calcul de leur dual | 1,805 s | 1,864 s |
| Dont objectifs de feuille avec duaux | 2,928 s | 2,989 s |
| Rejeu instrumenté complet | 10,597 s | 10,617 s |
| Dont additions et contrôles des combinaisons locales | 1,622 s | 1,614 s |
| Variante de mesure sans extraction des multiplicateurs | 6,181 s | 6,130 s |
| Demande $S\le1$ avec filtre et rejeu | 20,096 s | 20,229 s |

La variante sans extraction sert à estimer un coût, ses objets ne sont pas des certificats acceptables. L’écart englobe aussi la sérialisation et l’instrumentation. Les deux lignes « dont » de production sont incluses dans le total et ne couvrent pas toute la gestion d’arbre. L’essai du filtre compare des requêtes différentes et ne suffit pas à isoler son gain causal. Le rejeu répète notamment les évaluations exactes aux témoins. **Aucune accélération générale du rejeu n’est démontrée.**

### 4.4 Optimisation mise à l’épreuve

La règle locale de v4.4 a été implémentée comme une option. Pour chaque tâche, exécuter les deux modes, dans un ordre alterné selon la parité de l’indice. Garder mêmes réseau, racine, objectif et lecteur. Les 1 000 paires ont les mêmes extrema, valeurs nominales et variations.

| Mesure | Pré-test global | Avec implication locale |
|---|---:|---:|
| Nœuds | 76 128 | 55 834 |
| Feuilles | 10 828 | 10 807 |
| Exclusions Farkas | 20 170 | 0 |
| Implications de signe locales | 0 | 20 135 |
| Duaux de feuilles | 32 454 | 32 396 |
| Taille totale des preuves | 7 539 470 octets | 6 814 585 octets |
| Production CPU, deux passages | 10,777 s et 10,025 s | 10,416 s et 9,726 s |
| Rejeu CPU, deux passages | 11,742 s et 10,937 s | 10,922 s et 10,091 s |

La taille diminue de **9,61 %** sur ce corpus. Les feuilles diminuent de **0,19 %**. La majorité des gains de structure vient du remplacement de branches impossibles par des implications. Une implication peut aussi éviter un double parcours de la frontière. Le premier passage a été plus lent à produire en mode local sur 448 instances. L’ordre alterné n’annule pas tous les biais, notamment parce que la dimension dépend de l’indice. Les durées sont descriptives.

**Cas adversarial exécuté.** Huit copies de $x$ sur $[-1,1]$, puis huit copies de la somme des activations, puis une somme en sortie. Le réseau représente $64\max(x,0)$. Pour toute première configuration autre que « tout inactif », le pré-test global voit une préactivation $kx$ avec $k>0$ et laisse 256 configurations. Toutes contiennent 0. Le motif tout inactif ne redécoupe pas. Résultat $255\cdot256+1=65\,281$. Cette construction 1D se plonge en 4D en ignorant trois axes.

| Résultat sur ce cas | Global | Local |
|---|---:|---:|
| Feuilles | 65 281 | 2 |
| Nœuds | 130 569 | 33 |
| Octets | 5 056 258 | 2 096 |
| Intervalle exact | $[0,64]$ | $[0,64]$ |

Le test a d’abord forcé une interruption à 500 nœuds, puis autorisé 150 000 et 600 secondes dans les deux étapes pour le cas long. La preuve locale de 2 096 octets est fournie. La preuve volumineuse est régénérable avec `validation.stress`.

### 4.5 Diagnostic MILP

Encodage big-M construit indépendamment avec les bornes par intervalles du réseau. Les coefficients sont ensuite convertis en nombres machine pour SciPy/HiGHS. Le seuil d’alerte absolu a été fixé à $10^{-7}$ pour la comparaison. Les deux passages conservent `mip_rel_gap=0` et une limite de 10 secondes par objectif. Le second modifie seulement `mip_feasibility_tolerance` de la valeur par défaut observée $10^{-6}$ à $10^{-9}$.

| 3 000 objectifs par réglage | Usuel | Resserré |
|---|---:|---:|
| Statut optimal rapporté | 3 000 | 3 000 |
| Écart absolu supérieur au seuil d’alerte | 7 | 0 |
| Écart absolu maximal observé | ≈ $10^{-6}$ | ≈ $10^{-9}$ |
| Entrées numériques légèrement hors de $P$ après lecture rationnelle | 350 | 347 |
| Plus grande violation d’une ligne d’entrée, échelle brute | ≈ $2,04\,10^{-14}$ | ≈ $1,12\,10^{-13}$ |

Cas déclenchant l’alerte initiale, indices 38, 85, 89, 630, 667, 751 et 913. L’objectif peut être numériquement proche avec un point rationnellement infaisable. Les lignes ne sont pas normalisées. La mesure est un résidu, pas une distance intrinsèque.

**Exemple 85.** Maximum exact $211/128=1{,}6484375$. L’entrée $(1/4,-3/8)$ est réalisable. Le MILP donne $1{,}6484385000000001$. La troisième préactivation vaut $1{,}46875$ mais sa variable ReLU vaut $1{,}4687505$, avec un résidu d’environ $5\,10^{-7}$ sur la ligne 10 numérotée à partir de zéro. Son poids de sortie vaut 2. L’écart d’environ $10^{-6}$ s’explique sans aucune erreur visible d’intégralité. Le passage resserré ramène ce résidu à environ $5\,10^{-10}$. Les deux traces figurent dans `results/diagnose.json`. La preuve et l’instance sont fournies sous `examples/ecart_milp…`.

### 4.6 Arrondis et prétraitement

En plus de la campagne initiale, 1 000 couples entrée–nominal ont été construits avec lecture $v=\operatorname{fl}(2^{p-1}+x)-2^{p-1}$, $p=24$ ou 53, et erreur uniforme de lecture $1/2$. L’évaluation en binaire32 et binaire64 est séquentielle sans FMA, avec ordre inversé sur le nominal. Les 917 déplacements effectifs de l’entrée nominale font de ce contrôle une épreuve de la correction de B1 de la première revue.

- 500 couples par précision et 2 000 comparaisons de paires par sortie pour chacune des formules testées.
- 17 040 contrôles scalaires couche par couche, 7 161 erreurs non nulles, aucune violation observée.
- 1 000 encadrements du logarithme positif par série comparés à `Decimal.ln` à 100 chiffres, aucune sortie de l’intervalle observée. La valeur de comparaison est arrondie. La justification mathématique repose sur le reste de série.
- Les tests des 10 020 motifs de bits, dont cas limites et mots aléatoires, contrôlent le décodage ou le rejet des valeurs non finies face à une troisième voie par `struct`. Ils n’épuisent pas les formats IEEE.

Aucun de ces essais ne vérifie uniformément la bibliothèque mathématique d’une autre machine ou le graphe détaillé d’un noyau matériel. Le cas de sous-dépassement du banc initial falsifie bien une extension inconditionnelle de la seule erreur relative.


## 5. Étude synthétique et interprétation

Un seul générateur à graine de départ 445100, mélange de deux populations bidimensionnelles avec bruit gaussien d’écart-type 0,22. Les décalages de la première variable valent $\pm0{,}43$. Les 10 % de points étiquetés anormaux reçoivent des décalages supplémentaires de signes indépendants et d’amplitudes 0,38 et 0,73. Les coordonnées sont construites sur une grille de pas $1/1024$. Les partitions comptent 3 000 points d’entraînement, 1 000 de validation et 1 000 de test. L’étude est une démonstration méthodologique sur un seul tirage.

Le MLP NumPy CPU comporte huit unités cachées. L’entraînement emploie la perte logistique pondérée par 9 pour les anomalies et 1 sinon, 1 200 mises à jour par lot complet au pas 0,25. Les paramètres finaux sont exportés en binaire32 et **interprétés exactement comme rationnels**. Chaque seuil a été choisi en maximisant le F1 sur validation, avec préférence au seuil le plus haut en cas d’égalité. Les ensembles de test ont été produits après gel des choix. La réplication de la même graine n’est pas une seconde expérience statistique indépendante.

| Méthode | Précision | Rappel | F1 | AP |
|---|---:|---:|---:|---:|
| Valeur absolue de la deuxième variable | 0,8925 | 0,8300 | 0,8601 | 0,9278 |
| Médiane et MAD | 0,8925 | 0,8300 | 0,8601 | 0,9270 |
| Arbre de profondeur maximale 3 | 0,9032 | 0,8400 | **0,8705** | 0,8403 |
| Forêt d’isolement | 0,8556 | 0,7700 | 0,8105 | 0,8486 |
| MLP à huit ReLU | 0,8830 | 0,8300 | **0,8557** | 0,9300 |

L’AP du MLP est légèrement supérieure à celle de la règle univariée mais le F1 est inférieur à celui de l’arbre. Aucune supériorité statistique n’est établie. La priorité de passage de l’annexe C conduit à classer cette étude comme **démonstration**, sans revendication d’avantage de détection.

Pour chacun des 1 000 points de test, la perturbation admise est par définition la boîte continue de demi-largeur $1/32$ sur chaque axe. Le domaine est $[-4,4]^2$. Les 1 000 boîtes satisfont le contrôle de domaine. Les extrema exacts calculés séparément sur chaque boîte ont été confrontés à 6 000 requêtes Z3. Les preuves de décision conservées utilisent le filtre quand il suffit.

| Conclusion idéale | Normal | Anomalie | Total |
|---|---:|---:|---:|
| STABLE non signalé | 882 | **15** | 897 |
| STABLE signalé | **7** | 78 | 85 |
| INSTABLE prouvé sur la boîte | 11 | 7 | 18 |
| **Total** | **900** | **100** | **1 000** |

Le filtre tranche les 982 décisions stables. Les 18 autres cas sont exactement instables sur le domaine continu choisi. **22 erreurs sur les points nominaux sont stables.** Les témoins de bascule appartiennent aux boîtes, sans exigence d’être eux-mêmes des tirages du générateur ou des points de la grille. Aucun résultat de performance n’est extrapolé.

## 6. Positionnement et audit des dépendances

### Références primaires consultées

| Travail | Ce que MicroTrop peut raisonnablement en déduire |
|---|---|
| Katz et al., [Reluplex](https://arxiv.org/abs/1702.01135) et [Marabou 2.0](https://link.springer.com/chapter/10.1007/978-3-031-65630-9_13) | La vérification complète par raisonnement linéaire et séparation de cas est ancienne. Le mode de preuve Marabou décrit des arbres UNSAT, des explications de bornes et des vecteurs de preuve. |
| Isac et al., [production de preuves](https://arxiv.org/abs/2206.00512), Desmartin et al., [Imandra, ITP 2025](https://doi.org/10.4230/LIPIcs.ITP.2025.1) et [PICID](https://arxiv.org/abs/2503.12083) | Antériorités sur l’indépendance du rejeu, la mécanisation de règles et les formats interopérables. Le lecteur Python n’offre aucune preuve formelle comparable de son code. |
| Gokavarapu, [Proof-Carrying Verification for ReLU Networks via Rational Certificates, v2, définitions 4.1 et 4.2](https://arxiv.org/pdf/2512.24339) | Le critère de Farkas et le critère d’implication rationnelle sont algébriquement les mêmes après changement de convention. La présente preuve associe aussi des témoins d’atteinte, des extrema multiples et une instance attendue. La priorité scientifique de cette combinaison est non vérifiée. |
| Tjeng, Xiao et Tedrake, [robustesse par MIP](https://arxiv.org/abs/1711.07356) | Le modèle de ReLU par big-M avec bornes est un comparateur naturel. La campagne utilise sa propre formulation avec SciPy/HiGHS. Les écarts observés ne réfutent pas la formulation mathématique de l’article. |
| Singh et al., [DeepPoly, §4.7](https://files.sri.inf.ethz.ch/website/papers/DeepPoly.pdf), Zhang et al., [CROWN](https://arxiv.org/abs/1811.00866) | Bornes par domaines abstraits et relaxations. Notre comparaison exécutée se limite à IBP rationnel. Aucun classement empirique contre ces outils. |
| Vincent et Schwager, [RPM](https://arxiv.org/abs/2210.08339), Zhang, Naitzat et Lim, [géométrie tropicale](https://proceedings.mlr.press/v80/zhang18i/zhang18i.pdf) | L’énumération de pièces et leur lecture géométrique ne sont pas des nouveautés. Les hypothèses de poids entiers du cadre tropical classique doivent être respectées ou généralisées explicitement. |
| Murray, [robustesse sous exécution flottante](https://arxiv.org/abs/2603.13334) | Autre exemple d’étude du transfert entre garanties idéales et exécution. Le contrat MT1 reste strictement idéal. |

**Correspondance contrôlable.** Une ligne MT1 $r_i=u_i^\top x+c_i\ge0$ correspond à $A_i=-u_i^\top$, $b_i=c_i$. Pour le majorant $a^\top x+c\le U$, le lecteur exige $A^\top\mu=a$ et $b^\top\mu=U-c$. C’est l’implication rationnelle avec égalité d’objectif, assortie d’un témoin primal. Un rejet de branche se traduit directement par $A^\top\lambda=0$ et $b^\top\lambda<0$. Le fichier de format développe un cas numérique où les branches prouvent l’absence de dépassement strict. Une traduction vers les structures de Marabou exigerait de justifier aussi l’élimination de ses variables et de ses lemmes. Aucun échange de fichier avec Marabou n’a été réalisé.

**Dépendances.** Le [manuel historique de cddlib](https://www.cs.mcgill.ca/~fukuda/soft/cddlibman/node6.html) décrit pour `dd_LPSolve` un passage en double avant contrôle GMP et mentionne une voie `dd_LPSolve0`. [pycddlib 3.0.2](https://pycddlib.readthedocs.io/en/stable/cddgmp.html) expose des fractions. Ces deux éléments ne permettent pas d’établir l’appel effectif d’un paquet non installé. Une bibliothèque native candidate doit être auditée par version, options et pile d’appels avant adoption. Le prototype fonctionne sans elle.

Le [dépôt cddlib](https://github.com/cddlib/cddlib) porte une étiquette GPL-2.0, [vcpkg](https://vcpkg.io/en/package/cddlib.html) annonce GPL-2.0-or-later et la [licence de pycddlib](https://pycddlib.readthedocs.io/en/latest/license.html) précise v2 ou ultérieure. Vérifier les notices concrètes et le périmètre de redistribution. L’archive ne contient aucun composant de ces projets. Les configurations numériques de comparaison sont documentées dans [SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html) et [HiGHS](https://ergo-code.github.io/HiGHS/dev/options/definitions/). Les valeurs par défaut de HiGHS ont également été lues sur l’installation locale.

## 7. Décision de diffusion et prochaines réfutations

**Diffusion recommandée.** Démonstrateur MT1 et corpus de vérification idéale, après choix explicite de la licence. Les versions, les preuves, le lecteur, les scripts, les tests et la spécification sont livrés. Aucune création de dépôt public, signature d’auteur, attribution de licence ou publication externe n’a été effectuée. Les vérifications locales ne remplacent pas une CI hébergée ni l’inspection de l’historique d’un futur dépôt.

**Jalon d’une semaine.** Les éléments essentiels sont exécutés. Le premier jour visait l’instance externe et les bits, le deuxième l’énumération et l’IBP, le troisième les preuves et les mutations, le quatrième les oracles et le cinquième le rejeu isolé. Le démonstrateur va au-delà du plan 1D. Aucune conclusion de durée humaine ne peut être tirée de cette réalisation.

| Priorité | Test suivant et condition de rejet |
|---|---|
| 1 | Réimplémenter le petit lecteur dans un autre langage ou mécaniser la règle de recouvrement, la substitution et la vérification des duaux. Tout désaccord de décision bloque la version concernée. |
| 2 | Exécuter le corpus gelé sur une autre plateforme, introduire des échelles extrêmes, limiter explicitement mémoire et temps de lecture. Un verdict positif après interruption invalide le superviseur. |
| 3 | Comparer à un outil complet et une relaxation publiés sur les mêmes questions et avec les mêmes budgets. Mesurer séparément recherche, taille, temps de vérification et nombre d’inconnus. |
| 4 | Définir un profil d’export PyTorch et une cible séquentielle contrôlée. Tester sous-normaux, conversions, seuil effectif et référence prétraitée. Tout écart hors modèle interdit la certification exécutée. |
| 5 | Généraliser le module de rayon à une preuve rejouable, puis valider les plateaux, centres excentrés, égalités et infimums ouverts. Répéter l’étude de détection sur d’autres graines sans retoucher le test initial. |

**Conclusion.** La question scientifique est désormais mesurable. Les preuves de signe locales réduisent fortement certains arbres dégénérés et réduisent plus modestement le volume du corpus ordinaire. Le prototype établit une voie de vérification indépendante pour le modèle idéal. Les comparaisons de priorité, la correction formelle du logiciel et le passage au matériel restent ouverts.
