# MicroTrop v4.4.1 — Spécification de recherche et profil MT1

**Robustesse locale de petits MLP ReLU · Optimisation rationnelle · Certificats rejouables sans solveur**

Spécification du 19 décembre 2026. Le profil MT1 décrit les fonctions testées sur des réseaux synthétiques. Les garanties concernent le modèle réel idéal.

[Journal](#0-journal-des-changements) · [Objet](#1-objet) · [Cadre](#2-cadre) · [Garanties](#3-garanties-et-verdicts) · [Architecture](#4-architecture) · [Phases](#5-phases) · [Validation](#6-validation) · [Risques](#7-risques) · [Planning](#8-planning) · [Limites](#9-hors-périmètre) · [Prototype](#prototype-minimal-en-une-semaine)

## Statut de cette révision

La révision logicielle 1.1 comprend un producteur de certificats, deux lecteurs autonomes et un corpus synthétique. Le tableau distingue les fonctions disponibles des extensions de recherche. Voir les [résultats du contrôle croisé](MicroTrop-controle-croise.md).

| Élément | État du profil exécuté |
|---|---|
| Réel idéal | Réseaux affines–ReLU décrits par mots binaires32 ou binaires64 finis, jusqu’à deux couches cachées, largeur 8, $1\le d\le4$ et $1\le m\le8$. |
| Domaine | Boîte fermée incluse dans $D$, au plus seize lignes supplémentaires, $x_0$ faisable. Les égalités et les singletons sont acceptés sans substitution obligatoire. |
| Demandes | `EXACT` pour les extrema et la variation autour de $f(x_0)$, `BOUND` pour une borne, `THRESHOLD` pour la stabilité du label d’une sortie. |
| Production | Rationnels et entiers Python, sommets mis à jour lors des coupes, duaux produits par bases actives, Farkas et preuves locales de signe facultatives. Aucun solveur externe. |
| Rejeu B | Recalcul indépendant sans solveur dans le vérificateur de référence. Ni la base de confiance Python ni le code ne sont mécanisés dans un assistant de preuve. |
| Validation séparée | Oracles Z3 et MILP, profils séquentiels d’arrondi, logarithme mathématique encadré, rayon sur petits exemples et étude de décision synthétique. |
| Exclus des verdicts MT1 | Import PyTorch, garanties matérielles, prétraitement exécuté, E1, entier quantifié, rayon et géométrie certifiés, entrée directement fournie sous une présentation H quelconque sans boîte attestée. |

Le format et la preuve des règles sont décrits dans `docs/MT1.md` du prototype. Le terme « exact » désigne toujours le modèle et la propriété précisés. Les bits décrivent des coefficients idéaux. Aucun chemin d’exécution machine d’un réseau tiers n’est assimilé à ce modèle.

## 0. Journal des changements

### De v4.4 à v4.4.1

| ID | Défaut ou constat | Explication et correction | Sections touchées |
|---|---|---|---|
| C27 | L’optimum d’une enveloppe peut être confondu avec l’optimum accessible. | H_P transmet une garantie universelle. Une atteinte sur un sous-ensemble demande un témoin dans ce sous-ensemble. | §§2–3, C.4 |
| C28 | « Intérieur relatif » peut désigner celui de la cellule elle-même. | Prendre toujours l’intérieur dans l’enveloppe affine de la racine pour les gradients et Lipschitz. | Phases 3, 7 |
| C29 | La formule de distance demande un centre explicite. | Préciser le centre de la boule et prouver le statut du franchissement strict à rayon positif. | Phase 7 |
| C30 | Une scission fermée peut répliquer une face de très nombreuses fois. | Autoriser un nœud d’implication locale avec vecteur dual vérifié. Maintenir une comparaison sans cette option. | Phases 3, 4, 8 |
| C31 | Aucun lecteur exécutable ni schéma concret ne fixait la frontière des affirmations. | Livrer MT1, ses limites, ses mutations et la distinction entre acceptation d’une preuve et vérité de la propriété. | §§3–4, phases 2, 8, D |
| C32 | Un optimum numérique MILP peut dépasser l’optimum exact. | Conserver les résidus, le seuil d’alerte et les deux profils de tolérance. Ne jamais corriger les extrema rationnels à partir de cette sortie. | Phase 5, §6 |
| C33 | Choix du moteur et calendrier non validés. | Mesurer le découpage entier, les preuves et le rejeu. L’intégration native reste suspendue faute d’audit des appels exacts. | §§4, 7–8, D |
| C34 | L’étude et le premier jalon étaient entièrement prospectifs. | Séparer bilan exécuté, limites de reproduction et travaux futurs. Comparer les erreurs de classification stables. | §§6, 8, C, plan final |

### Historique v4.3 vers v4.4

Les repères B, I et M permettent de retrouver les constats bloquants, importants et mineurs de la revue v4.3. Les décisions plus anciennes restent résumées en annexe A. Les numéros C1 à C15 désignent l’ancien journal.

| ID | Défaut et explication | Correction | Sections |
|---|---|---|---|
| C16 · B1, C1/C9 | Le prétraitement déplace les deux entrées. Le facteur 2 couvre seulement les arrondis du réseau. | Définir les ensembles variable et nominal, la référence réellement utilisée et la borne croisée. | §§2–3, phases 0, 6, 8, C.3 |
| C17 · B2, C3/C11 | Un axe fixe peut varier après élargissement. Des égalités obliques survivent aux substitutions. | Fixer le polytope analysé avant toute réduction, prouver chaque axe et l’inclusion dans le domaine. | §2, phases 3, 7, 8 |
| C18 · B3, C13 | IBP perd des corrélations et peut terminer avant l’optimum. | Séparer borne, optimum et décision, ainsi que méthode de calcul et type d’artefact. | §§1–3, phases 3a, 4, 8 |
| C19 · B4, I7, C5 | Un plateau au seuil peut produire une fausse bascule. Le bruit fixe ne suit pas une homothétie. | Test strict par feuille, infimum et atteinte séparés, domaine augmenté, carte de décision renommée. | Phases 7–8, C.4 |
| C20 · B5, I3, M3, C11 | L’auto-empreinte ne fixe pas la requête. Témoins et raccourcis demandent des contrôles propres. | Instance externe, dérivation de tout le système, règles de preuve explicites et mutations invalides ciblées. | Phases 2–5 et 8 |
| C21 · B6, I5, M1, C2/C9/C10 | L’arrondi dépend des chemins, du brut et de la cible. Un test ne donne pas une garantie uniforme. | Profil A limité, logarithme encadré, opérations non couvertes refusées. Maintien du cas entier comme extension distincte. | Phases 0, 6, C.3 |
| C22 · B7, I12, C6/C15 | La somme des erreurs diffère de leur maximum. Une marge indécise ne prouve aucune bascule. | E1 idéal expérimental, témoins de décisions opposées, trois partitions synthétiques. | §§2–3, phases 4, 6, C |
| C23 · I1, I6, I8, C4/C7 | Les chambres ne majorent pas les chemins fermés et les pentes ambiantes peuvent être fictives. | Budgets séparés, intérieur rationnel et géométrie intrinsèque. | Phases 3, 4, 7 |
| C24 · I2, I4, C4 | L’atteinte du maximum global est existentielle sur les sorties. Une tolérance absolue ne valide pas les bits. | SMT par extremum et disjonction globale, import par décodage, tests d’erreur adaptés. | Phases 1, 2, 5 |
| C25 · I9, I13, C7 | Le nom GMP seul ne précise ni la voie interne ni l’artefact distribué. | Voie rationnelle auditée, repli exact, inventaire de licences par version. | §4, phase 4, D |
| C26 · I10, I11, M2/M4, C8/C14 | Antériorités manquantes, objectifs de durée et de taille sans mesures, renvois périmés. | Comparaisons documentées, jalons conditionnels, questions réfutables. | §§1, 6–9, A–D, plan final |

## 1. Objet

Pour un réseau affine–ReLU à poids finis et un polytope rationnel compact non vide, calculer chaque extremum réel et la variation maximale autour d’une référence rationnelle fixée. Pour une simple demande de borne ou de stabilité, permettre une preuve plus courte par intervalles. Une extension fournit des garanties conditionnelles sur certaines exécutions flottantes.

La sortie attendue est un **certificat rejouable sans solveur**. La génération peut employer des LP exacts. La vérification ne fait que décoder, reconstruire et comparer des données exactes, parcourir un arbre et vérifier des identités et inégalités rationnelles. La géométrie tropicale sert à l’analyse des résultats.

**Question scientifique.** Quel coût impose la production de preuves d’optimalité, de couverture et d’arrondi pour ces petites instances, et quelle part de ce coût un filtre certifié évite-t-il sur des requêtes de décision ? L’annexe B décrit les antériorités. La valeur de cette intégration est une hypothèse expérimentale. Aucune priorité du principe de certificat rationnel n’est revendiquée.

## 2. Cadre

### 2.1 Réseau et données d’entrée

- $d,m\ge1$. Un graphe séquentiel finit par une couche affine. Pour $\ell=0,\ldots,L-1$, $z_{\ell+1}=W_\ell h_\ell+b_\ell$, $h_0=x$, $h_{\ell+1}=\max(0,z_{\ell+1})$ sauf $h_L=z_L=f(x)$. Les maximums sont composante par composante. Une couche sans biais déclaré reçoit le biais nul exact.
- Export pris en charge depuis `nn.Sequential` de `nn.Linear` et `nn.ReLU` alternés. Paramètres binaires32 ou binaires64 finis, sans transformation. Le profil de départ vise $d\le4$, une ou deux couches cachées, largeur au plus 8, au plus 16 ReLU. Ce sont des valeurs de budget ajustables. Les cas purement affines servent aussi de tests.
- Domaine $D=\prod_i[d_i^-,d_i^+]$ à bornes rationnelles finies, par défaut $[-1,1]^d$. Point d’ancrage déclaré $x_0\in\mathbb Q^d$. Polytope idéal $P=\{x:Gx\le h\}$ rationnel, avec $x_0\in P\subseteq D$. L’inclusion accepte l’égalité. Une boîte à demi-largeurs asymétriques inclut comme cas particulier la boule de norme infinie. Aucune intersection silencieuse avec $D$.
- Les solutions $x$ des problèmes d’optimisation sont réelles. Des témoins rationnels existent pour les LP considérés. Les poids lus sont des dyadiques. Le domaine et les sommets peuvent avoir d’autres dénominateurs.
- **E1**, option expérimentale pour $m=d$, remplace les sorties analysées par le score scalaire $s(x)=\sum_{k=1}^d |f_k(x)-x_k|$. La priorité va au score réel idéal. Le même $x$ alimente le réseau et le résidu.

### 2.2 Ensembles à distinguer

| Symbole | Sens et obligation |
|---|---|
| $P$ | Ensemble idéal déclaré avant les erreurs additionnelles. Les incertitudes physiques choisies pour le construire sont inventoriées. |
| $\Delta\ge0$ | Vecteur rationnel d’erreurs d’entrée uniformes encore à couvrir, dans les unités normalisées. Chaque source est comptée une fois. |
| $P_{\mathrm{eff}}$ | Enveloppe rationnelle $\{x:Gx\le h+\operatorname{abs}(G)\Delta\}$ des entrées lues, où la valeur absolue est coefficient par coefficient. |
| $B$ | Racine exacte de l’analyse en cours. $P$ pour le problème idéal, $P_{\mathrm{eff}}$ pour le profil exécuté par inflation. Aucun changement de racine en cours de preuve. |
| $B_0$ | Ensemble certifié contenant l’entrée nominale réellement lue. Singleton si elle est fixée, boîte issue de l’ancre et de son erreur sinon, ou $B$ par défaut si cette couverture est justifiée. |

Pour $x=q+e$, $q\in P$ et $|e|\le\Delta$, on a $Gx\le h+|G|\Delta$. L’enveloppe contient donc $P\oplus[-\Delta,\Delta]$. L’égalité vaut pour la présentation canonique d’une boîte. Elle peut échouer pour un polytope général. Une autre présentation de $P$ peut donner une autre enveloppe. Conserver les lignes d’origine. La variante exacte de Minkowski garde les variables $q,e$ et leur relation avec $x$.

L’inclusion de $P$, de $B$ et, si nécessaire, de $B_0$ dans $D$ est établie avant d’analyser le réseau. Si des coordonnées fixes sont substituées, l’opération a lieu **après** ces contrôles, séparément par ensemble. Le moteur MT1 les conserve dans les coordonnées d’origine avec leurs deux inégalités. Prouver les deux inégalités d’une égalité avant substitution et remonter chaque témoin dans les coordonnées originales. Appeler $d_{\mathrm{libre}}$ le nombre d’axes restants et $r$ la dimension affine. Il peut arriver que $r<d_{\mathrm{libre}}$. Un point unique est un cas valide.

## 3. Garanties et verdicts

### 3.1 Requêtes

Pour la sortie analysée $y$ (réseau ou E1), les extrema et la variation autour d’une valeur exacte donnée $c$ sont

$$
l_k(B)=\min_{x\in B}y_k(x),\qquad u_k(B)=\max_{x\in B}y_k(x),
$$

$$
S(B,c)=\max_k\max\{u_k(B)-c_k,\ c_k-l_k(B)\}.
$$

L’intervalle est exact pour chaque composante. Le produit des intervalles ne décrit pas nécessairement l’image conjointe. Par défaut $S_{\max}=S(P,y(x_0))$. Un autre centre ou ensemble figure explicitement dans le résultat. La convention de seuil est $>$ contre $\le$ et le seuil du profil de base est rationnel. Une valeur flottante observée peut servir de constante rationnelle fixée si ses bits attendus sont fournis.

| Requête | Résultat recevable |
|---|---|
| `EXACT` | Tous les $l_k,u_k$, témoins d’atteinte et $S(B,c)$ réels exacts. Niveau 2 requis dans cette version. |
| `BORNE(R)` | Preuve de $S\le R$ ou de la borne exécutée demandée. Une majoration $U\le R$ suffit. Un dépassement de $U$ au-dessus de $R$ ne réfute rien. |
| `SEUIL` | Décision $y>\tau$ sur un score scalaire, égalité classée non signalée. Préciser s’il s’agit du modèle idéal ou de la cible exécutée. |
| `RAYON` | Infimum d’une perte de stabilité ou de garantie sous marge, statut d’atteinte, plage $0\le t\le1$. Extension de preuve distincte. |
| `ANALYSE` | Empreinte, comptages, gradients et Lipschitz. Étiqueter les calculs sans règles de rejeu comme diagnostics. |

### 3.2 Hypothèses et portée

- **H_P** — Toutes les perturbations admissibles de la spécification extérieure sont contenues dans l’ensemble déclaré avant les erreurs additionnelles. Le certificat peut vérifier la dérivation mathématique d’une enveloppe à partir de paramètres. La pertinence universelle de ces paramètres reste extérieure.
- **H_modèle** — Le graphe exporté, les paramètres, l’ordre des entrées, la normalisation et la requête attendue correspondent au système visé. L’égalité aux octets attendus est contrôlée. Leur provenance relève de la procédure d’export.
- **H_pré** — Le contrat de lecture, de capteur, de prétraitement et de référence nominale s’applique uniformément. **H_log** identifie, si nécessaire, la garantie documentaire sur la fonction de bibliothèque.
- **H_fp** — Le schéma d’opérations, la précision, les modes d’arrondi, les bornes de plage et le traitement des sous-normaux satisfont la phase 6. **H_cmp** fixe le seuil effectivement représenté et la règle de comparaison.
- **H_entier** — Pour une future extension uniquement, la sémantique bit à bit de l’exécutable doit correspondre à celle du modèle quantifié.

Chaque hypothèse utilisée reçoit un identifiant, une portée, une justification et un statut *démontrée dans la preuve* ou *contrat externe identifié*. Une inconnue nécessaire, une contradiction observée ou une hypothèse vide ne peut être convertie en hypothèse favorable improvisée. Le profil idéal abstrait ne requiert aucune hypothèse de calcul flottant.

**Sens logique de H_P.** Si l’ensemble admissible réel $A$ est inclus dans $P$, on a $S(A,c)\le S(P,c)$ à référence identique. Par exemple $A=\{0\}$, $P=[-1,1]$, $f(x)=x$, $c=0$ donnent 0 et 1. H_P ne prouve donc ni l’égalité des deux optima ni l’admissibilité extérieure d’un témoin extrémal. Pour transférer une égalité d’optimum, une possibilité suffisante est de démontrer que l’un des témoins optimaux est réalisable dans $A$. Appliquer la même règle aux deux extrémités si les deux sont revendiquées.

### 3.3 Verdicts

1. **CERTIFIÉ sous H_P** accompagne l’énoncé exact rejoué et toutes les autres hypothèses applicables. Le théorème mathématique sur la racine déclarée est distingué de son application aux perturbations admissibles. Afficher requête, cible, référence, domaine, niveau de calcul et portée de la preuve. Une majoration est toujours identifiée comme telle. MT1 utilise `variation_kind` égal à `majoration` et `method` égal à `IBP` pour le niveau 1.
2. **INCONCLUSIVE(raison)** couvre épuisement d’un budget, calcul interrompu, contrat indispensable absent, profil inconnu, erreur interne, preuve manquante ou rejetée, ou stabilité exécutée indécise. Un échec du filtre déclenche d’abord le niveau 2 s’il est disponible. Un rapport partiel ne contient aucun verdict positif pour la requête interrompue.
3. **HORS_DOMAINE(raison)** signale une entrée explicitement hors du cadre, un graphe interdit, un paramètre non fini, un modèle de perturbation invalide, $x_0\notin P$, une violation établie de l’inclusion demandée dans $D$ ou un logarithme hors domaine. Si seule l’enveloppe choisie déborde, attribuer le rejet à cette enveloppe. Une inclusion inconnue donne INCONCLUSIVE.
4. Le statut de propriété est distinct. Une **RÉFUTATION** requiert un témoin valide du contraire, identifié comme tel, jamais une certification de la proposition réfutée. Pour `SEUIL`, on rapporte **STABLE signalé**, **STABLE non signalé**, **INSTABLE prouvé** avec les deux décisions, ou **INCONCLUSIVE**. Un contre-exemple sur une sur-approximation réfute au plus la propriété sur cette sur-approximation. Une affirmation sur l’exécution exige des entrées admissibles et des résultats de cible justifiés pour cette affirmation.

**Soundness.** Sous les hypothèses énoncées, chaque conclusion acceptée par les règles de preuve vaut pour la requête correspondante. **Complétude.** Pour une entrée idéale valide, arithmétique et LP exacts terminants, ressources sans limite et énumération exhaustive, les extrema et $S$ sont obtenus. Le filtre, les marges flottantes, les enveloppes physiques et un programme interrompu ne bénéficient pas de cette garantie d’optimalité. Aucune correction formelle du code Python n’est présumée.

**Convention d’interface MT1.** Une preuve d’une valeur exacte est une conclusion quantitative. Une preuve que la variation dépasse $R$ ou que deux décisions opposées sont possibles sur $P$ est une réfutation sur $P$. La réussite technique du rejeu inclut les deux situations. Consulter le verdict et la propriété ensemble. Un dépassement de budget ou une preuve rejetée n’établit aucun des deux. Si le processus est interrompu brutalement, le superviseur doit traiter l’absence de réponse complète comme INCONCLUSIVE. Les budgets de temps du prototype sont coopératifs.

## 4. Architecture

Séparer le producteur de preuves, le vérificateur indépendant et les oracles expérimentaux. La voie certifiée travaille sur des rationnels, y compris les majorants de l’arrondi. Le décodage des bits ne fait aucun calcul approché. Les outils flottants de comparaison, l’entraînement et les mesures de matériel restent isolés.

Conserver l’énumération paresseuse par signes, le pré-test par intervalles, les témoins faisables réutilisés, les extrema par LP ou sommets et la représentation tropicale en sortie. Stocker les preuves de Farkas et de dualité dans un format indépendant du moteur. Prévoir un adaptateur cddlib/pycddlib avec GMP, utilisable uniquement après vérification de la voie réellement appelée. La référence de départ peut fonctionner entièrement en `Fraction`.

Les niveaux **1/2** décrivent la méthode mathématique. **A** est le rapport obligatoire. **B** est la preuve rejouable, y compris pour le filtre. Pour les publications du prototype, réserver le label public **CERTIFIÉ sous H_P** aux conclusions dont la preuve B a été acceptée. Avant B, A contient des résultats calculés à contrôler. Ce choix de diffusion empêche de confondre résultats du producteur et preuve indépendante.


## 5. Phases

### Phase 0 — Spécification et modèle de menace

Écrire la requête en une phrase quantifiée avant de choisir l’algorithme. Fixer la cible, la racine, la référence, les sorties, le seuil, les égalités, la norme, les unités, les budgets et les hypothèses. Exemples de questions distinctes, pour une entrée $v$ et une entrée nominale $v_0$ réellement lues,

$$
\forall x\in P,\quad \|f(x)-f(x_0)\|_\infty\le R,
\qquad
\forall (v,v_0)\in B\times B_0,\quad
\|\widehat f(v)-\widehat f(v_0)\|_\infty\le R
$$

où la seconde quantification est restreinte aux exécutions autorisées. Le produit peut oublier des corrélations, ce qui élargit la question. Décrire le modèle brut variable par variable, l’origine des perturbations et les arrondis. Justifier les bornes par calcul rationnel extérieur. Pour un polytope fourni directement, le certificat vérifie le polytope fourni, sous H_P. Pour une dérivation depuis le brut, le profil de dérivation doit être pris en charge.

Traiter le producteur et le certificat comme potentiellement erronés. Le vérificateur reçoit séparément l’instance attendue. Il ne fait confiance ni au solveur, ni aux chiffres du rapport, ni à une géométrie simplement annoncée.

**Acceptation.** Une fiche d’instance courte distingue les variables quantifiées, les données exactes, les contrats externes et la propriété qui serait réfutée par un témoin.

### Phase 1 — Socle arithmétique

Utiliser des couples d’entiers normalisés, dénominateur strictement positif, via `Fraction`. Pour un format de précision $p$, une fraction stockée $F$ et un exposant codé $E$, le décodage d’un nombre normal donne $(-1)^s(2^{p-1}+F)2^{E-\mathrm{biais}-(p-1)}$. Pour un sous-normal, supprimer le bit implicite et fixer l’exposant non biaisé à $1-\mathrm{biais}$. Les deux zéros coïncident dans le calcul réel, leurs bits restent conservés. Exclure les exposants réservés à NaN et aux infinis.

Le producteur peut valider sa conversion par `Fraction.from_float` après élargissement exact de binaire32 vers binaire64, en vérifiant que le transfert a préservé les sous-normaux. Le vérificateur décode les octets indépendamment. Aucun plafond de dénominateur et aucun arrondi des poids. Numérateurs, dénominateurs et intermédiaires sont journalisés par module. Un dépassement de capacité interrompt la tâche.

Après profilage seulement, tester une puissance de deux commune par couche, en alignant aussi les biais et en propageant les échelles, puis `gmpy2.mpq` de bout en bout. Les données LP générales restent rationnelles. Aucun réglage automatique du ramasse-miettes sans mesure.

**Acceptation.** Comparer les rationnels décodés sur des motifs de bits ciblés et au moins 100 réseaux synthétiques de test. Vérifier les sous-normaux d’import, les puissances de deux, les extrêmes finis, les zéros signés et le refus des non-finis. La lecture correcte d’un sous-normal n’autorise pas à elle seule une exécution sous H_fp.

### Phase 2 — Export du modèle et évaluateur exact

Exporter uniquement les opérateurs et connexions pris en charge, les dimensions ordonnées, poids en ordre sortie–entrée, biais et types de stockage. Rejeter formes incompatibles, surcharges, crochets modifiant les valeurs, paramétrisations non matérialisées et traitements implicites hors du graphe déclaré. Une vérification d’objet Python ne garantit pas la sémantique de code arbitraire. Le théorème porte sur l’export canonique.

Définir un manifeste versionné précisant tailles, ordre des octets, ordre des tenseurs et des axes, types, biais absents, opérateurs et longueurs. Conserver les octets exacts et leur empreinte SHA-256 dans le rapport. Comparer graphe et données à la copie externe attendue. La requête et ses paramètres ont leur propre représentation canonique. Évaluer `forward_exact` sur les rationnels dans l’ordre du graphe.

**Acceptation.** Tests différentiels de décodage et calculs à la main. Le rapprochement avec PyTorch porte sur les entrées effectivement lues et une borne d’erreur justifiée. Une simple tolérance décimale fixe ne valide pas l’export.

### Phase 3a — Filtre rationnel de niveau 1

Pour chaque racine demandée, obtenir une boîte $[\ell,u]$ prouvée englobante. Sur une boîte déclarée, reprendre ses bornes. Sinon utiliser des bornes certifiées par dualité sur les coordonnées originales. Une boîte plus large reste suffisante pour les signes et les erreurs si toutes les conditions de domaine sont prouvées. Pour chaque ligne $w$, poser $w^+=\max(w,0)$ et $w^-=\max(-w,0)$.

$$
\underline z=b+w^+\ell-w^-u,\qquad
\overline z=b+w^+u-w^-\ell .
$$

Chacun des produits est encadré par ses extrémités selon le signe. Additionner les encadrements, puis appliquer ReLU aux deux bornes dans les seules couches cachées. Pour E1, un résidu appartient à $[l_k^1-u_k^{\mathrm{entrée}},u_k^1-\ell_k^{\mathrm{entrée}}]$. L’image absolue d’un intervalle $[a,b]$ a pour minimum 0 s’il contient 0, sinon $\min(|a|,|b|)$, et pour maximum $\max(|a|,|b|)$. Additionner les intervalles obtenus.

En déduire $U(B,c)$ par la formule de $S$ avec ces bornes. Par inclusion, $U\ge S$. Pour une référence exécutée, appliquer la phase 6. Pour une demande de borne supérieure, conclure si la majoration suffit. Pour une décision, appliquer les tests de l’annexe C.4. Pour `EXACT`, toujours lancer le niveau 2. Un échec du filtre n’est ni une réfutation ni un indice de bascule.

Le certificat contient les justifications de la boîte et les paramètres nécessaires au recalcul. Une relaxation affine rationnelle inspirée de DeepPoly reste une option ultérieure, avec règles formelles et tests propres si la mesure du filtre le justifie.

**Acceptation.** Sur la campagne synthétique du §6, vérifier l’inclusion sortie par sortie et publier le taux de requêtes effectivement tranchées pour des seuils définis à l’avance.

### Phase 3 — Énumération exacte de niveau 2

Un nœud porte un système $Ax\le b$, un témoin faisable rationnel et les expressions affines des activations déjà fixées. Les formes d’une même couche sont calculées depuis la couche précédente, sans remplacer ses entrées en cours de calcul. Initialiser avec la racine et un témoin contrôlé, typiquement $x_0$ pour $P$ ou $P_{\mathrm{eff}}$.

1. Prendre le prochain neurone dans l’ordre couche–indice. Recalculer $z=a^\top x+c$ sur le chemin.
2. Si une boîte certifiée implique $z\ge0$, fixer la sortie à $z$. Sinon, si elle implique $z\le0$, la fixer à 0. Si les deux sont prouvés, choisir la première convention. Autoriser aussi une implication prouvée par multiplicateurs sur la cellule. Un saut n’exclut aucun point.
3. Sinon visiter les deux fils fermés. Ajouter $-a^\top x\le c$ avec activation $z$, puis $a^\top x\le-c$ avec activation 0. Les deux valeurs sont égales sur la frontière.
4. Si le témoin courant satisfait la contrainte du fils, le réutiliser. À $z(p)=0$, il convient aux deux. Pour l’autre fils éventuel, résoudre la faisabilité exactement et garder le nouveau témoin ou une preuve de Farkas. Un état inconnu n’autorise aucun élagage.
5. À la fin des ReLU, calculer la sortie affine. Avec E1, procéder aux mêmes séparations sur les résidus, avec contributions $r_k$ ou $-r_k$. Envoyer la feuille à la phase 4.

**Option locale effectivement implémentée.** Si les valeurs de $z$ aux sommets indiquent un signe constant sur la cellule, rechercher un dual pour $v=z$ ou $v=-z$. Pour les lignes $r_i(x)\ge0$, vérifier $v=\sum_i\lambda_i r_i+\beta$ avec $\lambda\ge0,\ \beta\ge0$. Le lecteur reproduit l’identité sans voir les sommets. Il conserve exactement le même domaine et une seule activation valide sur toute la cellule. À la frontière $z=0$, ce choix ne retire aucun point. En cas d’échec de la démonstration, utiliser les deux branches ou s’abstenir. Le nombre de feuilles dépend désormais aussi des règles d’implication activées.

**Preuve de recouvrement.** L’identité est exacte à la racine. Le calcul affine préserve l’invariant du chemin. Une implication prouvée conserve la cellule entière. À chaque séparation, l’union des fils est la cellule mère et les formules coïncident sur l’intersection. Seules les cellules vides sont élaguées. Une induction finie donne $B$ comme union des feuilles exactes, y compris les faces. Il n’est jamais nécessaire de retirer les doublons pour optimiser.

En mode B, ne pas supprimer une feuille parce qu’elle est de dimension inférieure. En mode diagnostic, l’union des cellules de dimension relative maximale recouvre le polytope compact si ces dimensions sont correctement identifiées. En effet, les autres cellules forment une union finie de sous-espaces affines propres ou de parties de ceux-ci, d’intérieur relatif vide. Leur complément est dense et l’union des grandes cellules fermées est fermée. En l’absence de preuve de la dimension, garder toutes les cellules.

**Comptage.** Pour une couche de largeur $n$ en dimension $r$, une partition en chambres pleines par hyperplans a au plus $\sum_{j=0}^{\min(n,r)}\binom nj$ chambres par cellule mère pleine. Un nouvel hyperplan ajoute au plus le nombre de chambres de l’arrangement induit sur lui. Pour deux couches de 8 en dimension 4, cela donne $163^2=26\,569$. Une forme identiquement nulle ne coupe aucune chambre. Les chemins fermés peuvent se superposer et restent bornés par $2^N$ pour $N$ ReLU, donc 65 536 pour 16, avec un facteur supplémentaire d’au plus $2^d$ pour E1. La boîte globale et les copies de $x_1$ de la revue produisent 65 281 chemins faisables. Mesurer séparément chemins, chambres géométriques après traitement des égalités et pièces affines distinctes.

**Acceptation.** Valeurs et recouvrement sur ReLU, valeur absolue, neurones coïncidents, hyperplans opposés, préactivation identiquement nulle, segment oblique et singleton. Rejouer les deux cas de signe et le saut prouvé.

### Phase 4 — Extrema, preuves et budget

Sur une feuille $C$ non vide, $y_k=a_k^\top x+c_k$. Calculer les deux extrema par LP rationnel ou par tous les sommets exacts. Sur un polytope compact non vide, une face optimale contient un sommet, y compris en dimension relative inférieure. Les données étant rationnelles, il existe des optimiseurs rationnels. Agréger minima et maxima par sortie, conserver les témoins, puis calculer $S(B,c)$. La variation maximale est atteinte par au moins une sortie et un de ces témoins. Avec E1, optimiser le score sur les sous-feuilles.

Pour B, même la voie par sommets doit fournir des multiplicateurs qui prouvent les bornes ou implémenter une autre règle explicitement vérifiable. Dans la présente version, exiger les multiplicateurs. Une liste de sommets non certifiée ne prouve pas l’exhaustivité. L’obtention de preuves supplémentaires compte dans le budget.

**Moteurs.** Pour les très petites instances, calculer les intersections de contraintes de rang plein, puis filtrer exactement sur un domaine prouvé borné. À titre expérimental, conserver les sommets lors de chaque scission et calculer les nouvelles intersections de la face coupée. Comparer cette variante à la reconstruction par feuille avant de l’adopter. Prévoir un simplexe rationnel à deux phases avec règle de Bland, contrôlé séparément. L’adaptateur cddlib vérifie signes, indices, bornes, égalités et convention $b-Ax\ge0$. Épingler l’API utilisée, par exemple `cdd.gmp` dans la série 3.x. Le manuel historique de `dd_LPSolve` décrit une première recherche en double, puis contrôle GMP. Pour respecter le périmètre, vérifier la voie exacte sans cette recherche, par exemple l’équivalent de `dd_LPSolve0` si disponible et audité. Dans le doute, employer le moteur rationnel de référence. Si aucun rayon d’infaisabilité exploitable n’est accessible, chercher $\lambda\ge0$ tel que $A^\top\lambda=0$ et $b^\top\lambda=-1$ par un LP exact auxiliaire.

**Comptabilité.** Pour une racine dont le contenant n’est pas connu, prévoir jusqu’à $2d$ optimisations de coordonnées pour la boîte dans la voie directe. Une boîte resserrée localement peut demander $2d_{\mathrm{libre}}$ objectifs de plus par nœud. Pour la variante de recherche LP, sur $J$ scissions binaires avec témoin parent, au plus $J$ nouvelles recherches de faisabilité des fils, hors auxiliaires. Pour $F$ feuilles terminales faisables et $m'$ sorties analysées, la voie directe résout $2m'F$ objectifs avant réutilisation éventuelle. Ajouter faisabilité initiale, domaine, extraction des duaux, Farkas, référence, géométrie et rayon. Si tous les fils à zéro réutilisent le même témoin, le coût des objectifs demeure. Les sommets, leur conversion et les preuves ont leur propre coût. Pour $p$ lignes après substitution et $q$ variables, le test naïf de tous les systèmes carrés examine jusqu’à $\binom{p}{q}$ sous-ensembles par polytope. Ce chiffre ne borne pas le coût en bits d’une résolution.

Un décompte séparé suit LP par catégorie, nœuds, profondeur, feuilles, sommets, taille des systèmes, bits, temps, mémoire, octets écrits et durée de rejeu. Fixer avant exécution les plafonds correspondants et le comportement à interruption. Un plafond dépassé donne INCONCLUSIVE pour la requête concernée, même après un optimum local. Ne jamais arrondir un entier pour rester dans le budget.

**Acceptation.** Les témoins atteignent les objectifs annoncés et les multiplicateurs ferment les deux écarts. Une panne forcée ou l’épuisement du budget ne produit aucun certificat partiel déclaré complet.


**État du moteur livré.** MT1 ne compte pas les appels d’un simplexe. Il compte des objectifs optimisés par sommets, des recherches de bases actives et des combinaisons vérifiées. Pour une contrainte impossible $r\ge0$, obtenir $a=\min(-r)>0$ sur le parent. Un dual donne $-r-a=\sum_i\lambda_i r_i$. Ajouter la ligne $r$ puis diviser tous les coefficients par $a$ donne la constante $-1$. Cette construction explique pourquoi aucun LP auxiliaire externe n’est imposé sur cette voie.

### Phase 5 — Oracles indépendants

Le premier oracle encode directement dans Z3 QF_LRA chaque affine avec les rationnels d’origine et chaque ReLU par `If(z > 0, z, 0)`. Ne pas recopier les cellules de l’énumérateur. Pour chaque sortie $k$, demander sur $B$ l’insatisfaisabilité de $y_k<l_k$ et de $y_k>u_k$, puis la satisfaisabilité de $y_k=l_k$ et de $y_k=u_k$. Il peut falloir deux points différents. Pour $S$, demander

$$
\exists x\in B,\ \bigvee_k |y_k(x)-c_k|>S
\quad\text{(UNSAT)},\qquad
\exists x\in B,\ \bigvee_k |y_k(x)-c_k|\ge S
\quad\text{(SAT)} .
$$

Le test de variation et ceux des extrema sont redondants intentionnellement. Une réponse `unknown`, une erreur ou une limite de temps reste non résolue dans le bilan. L’oracle ne délivre aucun verdict du chemin certifié.

- En complément, encoder les ReLU dans un MILP distinct, avec bornes big-M démontrées et signes fixes simplifiés. Documenter les tolérances, statuts et écarts numériques de HiGHS ou de l’outil choisi. Comparer les témoins par réévaluation rationnelle.
- Comparer à DeepPoly, CROWN ou auto_LiRPA sur la même propriété et un ensemble d’entrée compatible. Une vraie borne supérieure sur un sur-ensemble doit aussi majorer l’optimum. Une tolérance sert au diagnostic du programme testé. Toute divergence impose d’examiner l’encodage, les hypothèses d’arrondi et l’implémentation.
- Vérifier les égalités sur tous les sommets disponibles après preuve de l’affinité locale. Des sondes intérieures et frontières complètent le diagnostic. Une vérification sur un échantillon ne prouve aucune couverture.

**Acceptation.** Chaque divergence est conservée et minimisée en cas de test. Rapporter séparément tests conclusifs, non résolus, échecs et écarts attribués. Ne jamais comptabiliser un test non exécuté comme réussi.

**Contrôle MILP de la présente révision.** Pour un même modèle et une même optimisation, archiver la valeur, l’entrée, les variables internes si l’écart est signalé, le résidu des contraintes et la valeur après réévaluation rationnelle. Séparer écart d’objectif, intégralité et faisabilité. Un écart relatif d’optimisation réglé à zéro ne modifie pas à lui seul les tolérances de faisabilité. L’expérience du profil MT1 teste un seuil d’alerte absolu de $10^{-7}$, sans lui conférer de rôle logique.

### Phase 6 — Passage du modèle idéal à l’exécution

#### A. Profil flottant pris en charge

Fixer le calcul réellement visé. Les entrées lues sont représentables, les poids et biais sont utilisés sans arrondi supplémentaire. Pour chaque ligne, le graphe admis calcule $n$ produits et additionne ces termes et le biais une seule fois chacun, dans un arbre binaire quelconque. Les FMA qui contractent ces mêmes opérations sont admises si elles réalisent un seul arrondi au plus proche du résultat fusionné. Pas de transformation algébrique différente, de conversion cachée, de clipping, de mode fast-math non analysé ni d’arrondi intermédiaire non compté. ReLU sélectionne exactement 0 ou l’opérande. L’ordre de sommation seul peut varier dans cette famille.

L’unité d’arrondi $u$ vaut $2^{-24}$ en binaire32 et $2^{-53}$ en binaire64, au plus proche pair. Pour chaque opération admise de résultat réel $v$, il faut $\mathrm{fl}(v)=v(1+\varepsilon)$, $|\varepsilon|\le u$. Garantir l’absence de dépassement, d’opération invalide, de perte par sous-dépassement hors modèle et de mise à zéro forcée. Le zéro exact est admis. Fournir l’argument de plage ou le contrat de cible identifié. Un test sur la cible ne suffit pas à lui seul. Si l’hypothèse relative ne peut être justifiée pour ce profil, renvoyer INCONCLUSIVE. Une future extension absolue pour les sous-normaux devra compter les erreurs de chaque opération.

Pour les entrées de la couche $\ell$, $M_\ell$ majore composante par composante $|h_\ell(v)|$ sur la racine, par la phase 3a. Prendre le maximum des valeurs absolues des deux extrémités des **activations transmises**. La couche d’entrée utilise la boîte de $B$. $E_\ell$ majore $|\widehat h_\ell(v)-h_\ell(v)|$ pour les exécutions autorisées. Le réseau idéal est ici évalué au même $v$ que le réseau exécuté. L’erreur d’entrée a été absorbée dans le domaine. Poser $E_0=0$.

Pour $n_\ell$ entrées et $(n_\ell+1)u<1$, définir $\gamma_j=ju/(1-ju)$ et calculer exactement

$$
E_{\ell+1}=|W_\ell|E_\ell+
\gamma_{n_\ell+1}\left(|W_\ell|(M_\ell+E_\ell)+|b_\ell|\right).
$$

**Preuve.** Chaque terme du produit scalaire passe par au plus une multiplication arrondie et $n_\ell$ additions arrondies. Un produit de $j$ facteurs $(1+\varepsilon)$ diffère de 1 d’au plus $\gamma_j$, car $(1-u)^j\ge1-ju$ et $(1+u)^j\le1/(1-ju)$. Développer l’arbre de somme donne l’erreur locale sur les entrées calculées, majorées par $M_\ell+E_\ell$. Le changement de ces entrées par rapport à l’idéal ajoute $|W_\ell|E_\ell$. Enfin $|\max(0,a)-\max(0,b)|\le|a-b|$, même si les signes divergent. L’activation cachée n’ajoute donc aucun terme. La dernière couche est affine. Poser $e_k(B)=E_{L,k}$ et $\delta_{\mathrm{fp}}(B)=\max_k e_k(B)$.

Des conversions TF32, fp16 ou bf16, des réductions à précision réduite ou un algorithme de produit matriciel différent exigent un nouveau décompte et un contrat de plage propre. Le simple remplacement de $u$ ne suffit pas. Conserver type de stockage, type des produits, accumulation, conversions, ordre admissible, version de bibliothèque, périphérique, réglages et comparaison. Bloquer les profils non pris en charge. La preuve reste conditionnelle à H_fp.

#### Référence et facteur de marge

Pour $B$ et $B_0$, noter $[l_k,u_k]$ et $[l_k^0,u_k^0]$ des intervalles prouvés du modèle idéal, au niveau indiqué. Les bornes d’erreur respectives sont $e_k$ et $e_k^0$. Calculer les formules ci-dessous composante par composante, puis prendre le maximum sur $k$. Elles concernent les sorties du réseau. Pour une référence exécutée, les bornes sur $B_0$ sont recalculées ou déduites par inclusion prouvée dans $B$.

| Référence demandée | Majoration de la variation exécutée pour la composante $k$ |
|---|---|
| Constante exacte $c_k$, éventuellement une valeur déjà observée dont les bits sont imposés | $\max(u_k-c_k,c_k-l_k)+e_k$ |
| Exécution au point lu et fixé $v_0$ | $\max(u_k-f_k(v_0),f_k(v_0)-l_k)+e_k+e_k^0$ |
| Exécution à une entrée nominale incertaine dans $B_0$ | $\max(u_k-l_k^0,u_k^0-l_k)+e_k+e_k^0$ |

**Justification.** Deux nombres dans deux intervalles diffèrent en valeur absolue d’au plus le maximum des deux écarts croisés. Ajouter les erreurs d’évaluation par inégalité triangulaire. Si $v_0=x_0$ est effectivement fixé et couvert par la même borne uniforme, on retrouve $S(B,f(x_0))+2\delta_{\mathrm{fp}}$ au niveau 2. Pour une référence exacte on retrouve $S(B,c)+\delta_{\mathrm{fp}}$. Si les deux entrées ne sont connues que dans $B$, on peut prendre $B_0=B$, d’où $\max_k(u_k-l_k+2e_k)$. Un seuil compare une seule évaluation, donc une seule marge de score. La majoration choisie porte le nom $S_{\mathrm{total}}$ et n’est pas déclarée optimale.

Pour E1, la seule propagation des erreurs de sorties, à entrée de résidu identique et score ensuite exact, donne $\sum_k e_k$ par l’inégalité triangulaire inverse. Toute exécution réelle du score demande en plus les arrondis des soustractions, des valeurs absolues, des sommes et les éventuelles conversions d’entrée. L’extension exécutée reste INCONCLUSIVE tant que cette chaîne n’a pas ses propres règles de preuve.

#### B. Modèle entier quantifié

Conserver la décision d’étudier directement le modèle entier. Décrire échelles, décalages de zéro, représentation des poids et entrées, largeurs, débordements, revendication de non-débordement ou sémantique du débordement, ordre des calculs, requantifications, règles aux demi-entiers et saturation. Une telle fonction peut être discontinue. Le seul moteur de cellules affines continues ne la certifie pas. Un moteur exact dédié, par exemple une énumération d’un domaine discret fini avec couverture prouvée, est nécessaire. La mention $\delta_{\mathrm{fp}}=0$ signifierait alors absence d’écart entre l’exécutable et **ce modèle entier**. Aucune conclusion sur le réseau réel initial n’en découle. Profil différé, réponse INCONCLUSIVE pour cette cible.

#### C. Capteurs, normalisation et logarithme

Les erreurs capteur et prétraitement se composent avec A ou avec un futur modèle B. Elles ne constituent pas à elles seules une sémantique d’exécution. Ramener chaque erreur dans les unités normalisées, y compris les conversions des constantes et du brut. Définir $P$ et $\Delta$ sans double comptage. Le cas de capteur uniformément quantifié nécessite de justifier aussi la plage, la saturation et la convention de reconstruction.

Pour le profil $x=(\phi(a)-c)/s$ avec $s>0$, encadrer la lecture, puis $\phi$, la soustraction et la division. Une règle de référence prudente est de calculer en parallèle des intervalles rationnels extérieurs $I$ de la valeur idéale et $J$ de la valeur exécutée. Pour une opération élémentaire admise, calculer son intervalle exact $K$ sur les opérandes déjà encadrés, puis l’élargir de $u\sup_{v\in K}|v|$ de chaque côté sous le contrat relatif. Une division exige un dénominateur séparé de 0. Une borne de $|j-i|$ pour tous $j\in J$ et $i\in I$, obtenue par les extrémités croisées, est sûre, parfois large. Un découpage fini avec couverture prouvée peut la resserrer. Déclarer explicitement les constantes binaires réellement utilisées.

Quand $\phi=\log$, exiger des entrées strictement positives pour les deux voies. L’annexe C.3 donne la borne relative de perturbation. Pour encadrer $\log q$ aux extrémités rationnelles positives, poser $q=2^j v$ avec $1\le v<2$, $z=(v-1)/(v+1)$. Pour $N\ge1$,

$$
0\le \log v-2\sum_{i=0}^{N-1}\frac{z^{2i+1}}{2i+1}
\le \frac{2z^{2N+1}}{(2N+1)(1-z^2)} .
$$

Intégrer la série géométrique de $2/(1-z^2)$ et majorer le reste par une série géométrique. La formule fonctionne aussi pour $v=2$ afin d’encadrer $\log 2$. Ajouter $j\log 2$ avec échange des extrémités si $j<0$. Ce calcul rationnel encadre le logarithme mathématique. Pour le logarithme exécuté, exiger en outre un contrat documentaire uniforme H_log sur l’intervalle lu. Une borne en ulp doit être convertie vers une erreur absolue majorante sur toute la plage selon la définition d’ulp de ce contrat, y compris au voisinage de zéro. Vérifier la conversion ou exiger une borne absolue justifiée. Sinon INCONCLUSIVE(prétraitement non borné).

Une ancre idéale irrationnelle ne peut figurer comme rationnel exact. Choisir une ancre rationnelle déclarée et une enveloppe contenant la véritable valeur nominale. Intégrer le décalage d’ancrage à la construction de $P$ et de $B_0$. La demande d’une variation exacte par rapport au logarithme irrationnel lui-même sort du profil rationnel. Ne jamais présenter l’optimum sur l’enveloppe comme l’optimum du pipeline brut.

**Acceptation.** Rejouer les bornes, la dérivation de $\Delta$, la référence et les facteurs. Tester notamment le contre-exemple $a=2^{23}+x$, $x\in[1/2,3/2]$, conversion binaire32 puis soustraction de $2^{23}$. Pour le réseau identité sur $[0,2]$, la variation exécutée vaut 2. Le cas doit être couvert ou refusé. Ajouter sous-dépassement, annulation et changement de signe. Mesurer séparément le matériel et le prétraitement si des profils sont disponibles.


### Phase 7 — Analyse géométrique et rayon

#### Pièces, gradients et lecture tropicale

Pour une racine fixée, compter distinctement les chemins visités, les cellules géométriques de dimension maximale et les couples affines distincts. Un test d’intérieur en pleine dimension utilise

$$
\max \rho\quad\text{sous}\quad A_i x+\rho\|A_i\|_1\le b_i,\quad 0\le\rho\le1 .
$$

Le terme de norme 1 est le maximum de $A_i e$ sur une boule infinie de rayon 1. L’optimum est positif exactement lorsqu’une telle boule de rayon positif tient dans la cellule. En dimension affine inférieure, calculer une paramétrisation rationnelle injective de l’enveloppe affine $x=p+Tq$ et appliquer le test dans les coordonnées $q$. Prouver l’enveloppe par les égalités valides sur $B$ et $r+1$ points de $B$ affinement indépendants dans celle-ci. Une méthode consiste à rechercher les inégalités de la racine qui sont des égalités partout en maximisant chaque écart. La moyenne de témoins stricts pour les autres lignes est strictement intérieure relativement aux égalités. À dimension nulle, traiter le singleton séparément.

- Sur un même domaine de dimension pleine, l’empreinte de $y_k$ est l’ensemble des couples $(a,c)$ tels que $a^\top x+c$ est réalisé sur une cellule d’intérieur non vide. En dimension réduite, employer des restrictions exprimées dans la même carte fixée. L’égalité des fonctions implique l’égalité de ces ensembles, car tout ouvert d’une partition rencontre l’intérieur d’une pièce de l’autre. La réciproque échoue pour $|x|$ et $-|x|$ sur $[-1,1]$.
- Les formes de pente rationnelle relèvent de la convention max-plus généralisée. Une affine est différence de deux maxima d’une forme chacun. Sommes et combinaisons rationnelles préservent les différences de maxima finis d’affines par distribution et échange des deux termes pour un coefficient négatif. Si $g=H-Q$, alors $\max(g,0)=\max(H,Q)-Q$. Cette preuve d’existence ne construit aucun moteur symbolique. Les polynômes tropicaux à exposants entiers demandent une convention ou une mise à l’échelle explicite.
- L’enveloppe convexe des gradients réalisés est un diagnostic. Aucun polytope de Newton canonique ni zonotope général n’est revendiqué. À une frontière, fournir les gradients incidents des cellules pleines. Ne donner un gradient unique que si son existence est établie. Une fusion pour le comptage ou la visualisation exige l’égalité des formes restreintes et la convexité vérifiée de l’union pour la représenter par un seul polytope.

**Convention impérative de dimension.** Pour retenir une pièce ou un gradient, une cellule $C$ doit contenir un ouvert de $\operatorname{aff}(B)$. L’intérieur dans $\operatorname{aff}(C)$ ne suffit pas. Pour deux copies de ReLU soustraites sur $[-1,1]$, les motifs mixtes ne valent qu’en 0 et leurs pentes ambiantes $\pm1$ donneraient à tort une constante de Lipschitz positive pour la fonction nulle.

**Constante de Lipschitz sur $B$ convexe**, entrée et sortie en norme infinie. Pour $V=\operatorname{span}(B-B)$ et les cellules vérifiant $\operatorname{int}_{\operatorname{aff}(B)}C\ne\varnothing$,

$$
L_B=\max_{C,k}\ \max_{v\in V,\ \|v\|_\infty\le1} a_{C,k}^\top v .
$$

Le domaine des directions est symétrique. En pleine dimension, le maximum intérieur vaut $\|a_{C,k}\|_1$. En dimension réduite, garder la norme dans les coordonnées d’origine, par exemple $v=Tq$, $-1\le Tq\le1$. Le segment entre deux points de $B$ se subdivise en un nombre fini de morceaux couverts par des cellules relatives pleines fermées. Additionner les variations donne la majoration. Une petite translation dans une direction optimale depuis un point relativement intérieur donne l’égalité pour une direction unitaire si $L_B>0$. Pour une fonction constante ou un singleton, fixer $L_B=0$. Cette constante concerne toutes les paires dans $B$, pas seulement les écarts depuis $x_0$.

#### Rayon pour une décision strictement positive au-dessus du seuil

Le score scalaire idéal est $s$. Fixer $P_t=x_0+t(P-x_0)$ pour $0\le t\le1$. Le résultat est un **rapport** relatif à la forme de $P$. Pour une boule de rayon $\epsilon$ centrée en $x_0$, la distance radiale limite associée est $\epsilon t$ dans la même norme. Pour un autre centre, indiquer uniquement le rapport ou recalculer la distance. L’emboîtement vient de la convexité et de $x_0\in P$. Avec $q$ l’entrée idéale, la contrainte est

$$
G(q-x_0)\le t(h-Gx_0),\qquad 0\le t\le1 .
$$

Pour $t>0$, diviser par $t$ prouve l’équivalence. À zéro, le cône de récession d’un polytope borné se réduit à $\{0\}$. Si l’erreur d’entrée est fixe, ajouter $x=q+e$, $-\Delta\le e\le\Delta$. Sinon poser $x=q$. Énumérer sur une racine contenant toutes les entrées $x$ jusqu’à $t=1$. L’ensemble relevé exact de ces contraintes est conservé dans chaque LP. Ne pas homothétiser une enveloppe déjà élargie par un bruit constant.

Fixer la décision de référence à examiner, en général celle de $s(x_0)$ dans le problème idéal. Pour une cible exécutée, la justifier par une référence connue ou par le test nominal sur $B_0$. Une décision nominale non justifiée donne INCONCLUSIVE pour la stabilité par rapport à cette décision. On peut néanmoins étudier un label prescrit et le signaler. Utiliser une marge scalaire uniforme $\eta\ge0$ sur toute la racine, nulle pour l’idéal, et le seuil $\tau$ réellement comparé.

Sur chaque feuille, $K$ désigne le polytope compact des contraintes ci-dessus et de la cellule sur $x$, et $s(x)=a^\top x+c$. Ignorer un $K$ vide uniquement avec preuve.

| Label à préserver | Condition mauvaise dans le modèle de marge | Algorithme sur $K$ |
|---|---|---|
| Signalé | $s(x)\le\tau+\eta$ | Minimiser $t$ sous cette inégalité fermée. Si faisable, minimum atteint. |
| Non signalé | $s(x)>\tau-\eta$ | Maximiser d’abord $s$ sur $K$. Si le maximum est inférieur ou égal à $\tau-\eta$, aucune violation. Sinon minimiser $t$ sous $s(x)\ge\tau-\eta$, puis tester l’atteinte stricte sur la tranche optimale. |

**Pourquoi fermer seulement après le test strict.** S’il existe un point strict $w$ de la feuille, pour tout point $p$ du problème fermé, $(1-\lambda)p+\lambda w$ est strict dès que $0<\lambda\le1$. Les valeurs de $t$ convergent vers celle de $p$. Le minimum fermé est donc l’infimum exact. Pour savoir si celui-ci est atteint, maximiser $s$ avec $t$ fixé à l’optimum et comparer strictement. Le contrôle par tranche reste valide même si l’on étend ultérieurement la forme des perturbations.

**Agrégation.** Si toutes les feuilles sont exclues, déclarer « stable jusqu’à 1 inclus », rayon de violation $+\infty$ sur la plage explorée, sans extrapolation. Sinon prendre le plus petit infimum $r_*$. Il est atteint si au moins une feuille minimisante admet un point mauvais à $r_*$. Garantie pour $t<r_*$ et aussi à $r_*$ si l’infimum n’est pas atteint. Pour tout $r_*<t\le1$, l’emboîtement assure l’existence d’un point mauvais du modèle étudié. En cas d’infimum ouvert, fournir un point limite et un point strict de la même feuille, ou un témoin à une amplitude strictement supérieure. Ne pas étiqueter le point limite comme bascule.

**Contrôle supplémentaire.** Pour la famille homothétique décrite, le bruit indépendant de taille fixe et une marge uniforme, un franchissement strict ne peut atteindre un premier rapport global $r_*>0$. En effet, si une violation stricte est atteinte en $x=x_0+r_*(p-x_0)+e$ avec $p\in P$, conserver $p,e$ et diminuer légèrement $r_*$. La continuité du score maintient la violation, contradiction. Le raisonnement vaut globalement même en changeant de feuille. À $r_*=0$, un label prescrit et le bruit peuvent rendre la violation stricte immédiatement réalisable. Conserver le test de tranche comme contrôle indépendant et pour les autres familles.

Le cas $r_*=0$ exige aussi un statut d’atteinte. Avec $\eta>0$ ou erreur d’entrée enveloppée, il s’agit d’un rayon de **perte de garantie**, exact pour le modèle d’incertitude annoncé. Une exécution particulière peut rester stable. Avec $\eta=0$ et entrée idéale sans élargissement, le rayon est celui de la décision réelle du réseau sur la famille $P_t$.

**Coût et acceptation.** Ajouter les tests de faisabilité, d’existence stricte, d’optimalité, de tranche et leurs preuves. Un LP par feuille n’est pas un budget général. Sur $P=[0,1]$, $x_0=0$ et $\tau=1/2$, tester le plateau $1/2$ sans bascule, $s(x)=x$ avec infimum $1/2$ non atteint, et $s(x)=1-x$ avec minimum $1/2$ atteint. Pour des analyses de masse, sélectionner à l’avance les points étudiés et déclarer la sélection.

### Phase 8 — Rapport A et preuve B

#### A. Rapport de chaque exécution

Écrire version du schéma, empreintes, manifeste du modèle, versions et options, graine, requête, $x_0$, $P$, $D$, $\Delta$, $B$, $B_0$, référence, cible, hypothèses textuelles, verdict et raison. Détailler niveau de calcul, type des bornes, témoins utiles, marges, filtres, coûts, limites et statuts des oracles. Les rationnels font foi. Pour la lecture, arrondir les bornes inférieures vers le bas et supérieures vers le haut et signaler les approximations. Conserver les rapports d’échec. Ne pas attribuer une validation B à un diagnostic A.

#### B. Contrat de rejeu indépendant

Deux entrées distinctes, **instance attendue** et **preuve candidate**. L’instance fixe le modèle, la requête, le profil autorisé et tous les paramètres auxquels la conclusion est liée. Le vérificateur doit pouvoir fonctionner hors ligne sans solveur, sans PyTorch, sans appel au producteur. Les rationnels sérialisés sont des couples de chaînes d’entiers décimaux en forme irréductible. Rejeter les signes et dénominateurs invalides, clés dupliquées, champs critiques inconnus, dimensions incohérentes, données surnuméraires, graphes cycliques et références pendantes. Définir les limites de lecture avant allocation. Une limite atteinte ne vaut jamais acceptation.

1. **Liaison.** Comparer le manifeste canonique, les octets et la requête à l’attendu, recalculer les empreintes, décoder tous les paramètres. Vérifier les prédicats du profil. Rejeter toute substitution de racine, d’objectif ou de seuil. La comparaison de deux valeurs contenues dans le même fichier ne suffit pas.
2. **Racines.** Recalculer $P$ si un profil de dérivation est revendiqué, puis $\Delta,B,B_0$ et les inclusions dans $D$. Pour les polytopes directement fournis, comparer les lignes attendues. Rejouer les témoins initiaux, boîtes et substitutions. Pour chaque borne de coordonnée générale, utiliser les objectifs $e_i,-e_i$ dans les coordonnées originales, ou des contraintes explicites équivalentes. Les duaux suffisent à l’inclusion. Une boîte déclarée optimale exige aussi atteinte.
3. **Calcul.** Recalculer les intervalles, signes et erreurs. Pour le niveau 1, vérifier directement l’inégalité suffisante. Pour le niveau 2, reconstruire le prochain neurone et chaque ligne locale dans l’ordre prévu. Un nœud est soit une implication de signe justifiée, soit une séparation avec exactement deux enfants opposés, soit un rejet par Farkas, soit une feuille terminale. Le vérificateur refuse une feuille prématurée, un saut injustifié et une contrainte supplémentaire non dérivée.
4. **Règles LP.** Réécrire chaque égalité en deux inégalités, garder les variables libres et l’ordre des lignes. Sur le système **local complet** $Ax\le b$, contrôler par rationnels les identités ci-dessous. Une feuille faisable porte un témoin appartenant au système. Une preuve d’optimalité locale contient un témoin faisable à égalité pour chaque objectif. Chaque témoin de sortie est aussi réévalué sur le réseau original après reconstruction.
5. **Conclusion.** Refaire agrégation, calcul de la référence, des marges et des comparaisons. Ne publier que les champs dérivés. Une erreur de preuve entraîne un rejet du fichier et INCONCLUSIVE pour la demande, sans conclure que la propriété est fausse.

| Proposition | Vérification locale |
|---|---|
| Infaisabilité | $\lambda\ge0$, $A^\top\lambda=0$, $b^\top\lambda<0$. Multiplier les lignes donnerait $0\le b^\top\lambda<0$. |
| $a^\top x+c\le U$ | $\mu\ge0$, $A^\top\mu=a$, $b^\top\mu+c\le U$. Multiplier puis sommer les contraintes suffit. |
| $a^\top x+c\ge L$ | $\nu\ge0$, $A^\top\nu=-a$, $b^\top\nu-c\le-L$. |
| Atteinte | $Ax^*\le b$ et valeur exactement égale à la borne correspondante. Vérifier l’objectif dans sa sémantique originale. |

Sur un système rationnel infaisable, le lemme de Farkas fournit les multiplicateurs, que l’on peut normaliser à second membre $-1$. Sur une feuille compacte faisable, la dualité forte des LP et la rationalité donnent des preuves exactes d’optimalité même en présence d’égalités. Pour un point seul ou une forme constante, une valeur directement substituée et un témoin peuvent suffire. La preuve du calcul global se déduit de ces règles et de l’induction de recouvrement de la phase 3.

**Modules supplémentaires.** Le rayon exige les lignes relevées, les exclusions de feuilles, les bornes des objectifs $s$ et $-t$, l’existence stricte, et au besoin les deux inégalités $t=r$ et le contrôle de tranche. Une valeur $+\infty$ exige l’exclusion de toutes les feuilles. Le niveau B ordinaire de sortie n’autorise pas à certifier automatiquement ce module, le comptage, la carte, le logarithme ou une exécution entière. Avant implémentation et contrôle des règles correspondantes, marquer les analyses disponibles comme diagnostics et répondre INCONCLUSIVE aux demandes de certification de ces extensions.

**Base de confiance.** Le lecteur dépend du format, du décodage, des règles de calcul, de l’arithmétique multiprécision, de l’environnement d’exécution du vérificateur et de l’instance de référence. Il ne valide pas l’origine physique de H_P, la sincérité d’un export, les garanties d’une bibliothèque opaque, une configuration de matériel non attestée ni la pertinence du modèle. La preuve mathématique des règles ne mécanise pas leur implémentation. Mesurer la taille du code en précisant les composants inclus, sans objectif arbitraire de lignes.

**Acceptation.** Rejouer sur une installation sans solveur. Rejeter les substitutions de modèle ou de requête, signes ou fils manquants, faux duaux, témoins hors cellule, boîte réduite à tort, erreur ou seuil altéré et conclusion trop forte. Une preuve différente mais valide doit rester recevable si elle respecte le format et les budgets du lecteur.


## 6. Validation

**Les nombres de cas ci-dessous sont des objectifs de campagne.** Ils ne décrivent aucun résultat déjà acquis pour le logiciel.

| Campagne | Procédure et critère de passage |
|---|---|
| Arithmétique et export | 100 réseaux synthétiques minimum, décodage exact et tests dirigés des formats. Le jeu aléatoire ne remplace pas les cas limites. |
| Noyau et filtre | Viser 1 000 réseaux avec $d=1$ à 4, une ou deux couches, largeurs de 4 à 8, sorties scalaires et multiples. Inclure boîtes asymétriques, racines obliques, singleton, centres aux bords, égalités et doublons. Contrôler l’inclusion niveau 1, les extrema, les atteintes et le rejeu B. |
| Oracles | Exécuter le SMT exact sur les mêmes instances que le producteur. Planifier explicitement les sous-ensembles MILP et relaxations. Compter les accords sur les cas conclusifs et rendre visible chaque abandon. |
| Exécution | Pour chaque profil revendiqué, viser 1 000 couples réseau–point avec comparaison exacte couche par couche, une et deux références, profils refusés et écarts de prétraitement. Ne conclure que sous le contrat annoncé. |
| Certificat | Corpus valide et mutations invalides par règle. Au moins une preuve d’infaisabilité, une borne négative, des témoins distincts, un chemin dégénéré et un certificat du filtre. |
| Coût | Publier par famille les compteurs de phase 4, les temps de production et de rejeu, la taille des fichiers et la répartition des verdicts. Mesurer aussi les échecs. |

Utiliser des graines fixées, des instances exportées et des versions verrouillées. Archiver les cas minimisés qui réfutent une assertion. Une contradiction exacte impose d’arrêter la publication de la garantie touchée jusqu’à correction et rejeu. Les limites de ressources sont des résultats à publier.

**Expériences comparatives.** Faire varier séparément réutilisation des témoins, pré-test global ou local, calcul par sommets ou LP et filtre ou énumération directe. Comparer à domaine, objectif et budget identiques. Inclure le temps de génération des multiplicateurs et isoler le coût de confiance du rejeu. Pour comparer à un solveur de satisfaisabilité, lui demander l’absence de dépassement d’une borne commune avec la même convention stricte. Ne pas confondre ce test et le calcul préalable de tous les extrema.

## 7. Risques

| Échec possible | Signal à suivre | Réponse |
|---|---|---|
| Racine ou référence sous-estimée | Entrées admissibles hors enveloppe, comparaison nominale incohérente | Invalider le profil, corriger la dérivation et recertifier. |
| Mauvaise exécution présumée | Conversion implicite, mode de réduction inconnu, écart supérieur à la borne | Exclure la cible concernée et conserver séparément l’analyse idéale. |
| Branche omise ou preuve locale détournée | Mutation invalide acceptée, désaccord SMT, témoin hors cellule | Bloquer le verdict et minimiser l’exemple en test permanent. |
| Explosion des chemins ou des entiers | Croissance des LP, tailles de bits, mémoire, taille de preuve | Budgets stricts, INCONCLUSIVE, profilage puis évaluation des optimisations exactes. |
| Dépendance ou licence mal identifiée | Versions divergentes, code natif non audité | Repli rationnel, inventaire et validation avant diffusion. |
| Conclusion de détection injustifiée | Fuite entre partitions, sélection sur le test, absence de gain | Restreindre l’étude à la démonstration méthodologique. |

Paralléliser par sous-arbres uniquement après mesure du coût séquentiel. Préserver un ordre de sérialisation déterministe, le budget global et un recouvrement contrôlé. La taille des entiers n’est pas présumée négligeable.

## 8. Planning

**Bilan de mise en œuvre.** Le prototype idéal a dépassé le premier jalon 1D et traite des instances jusqu’à quatre entrées. Le format, les deux niveaux, la production, le rejeu indépendant, le banc Z3/MILP et une démonstration synthétique ont été exécutés. L’estimation initiale ne constitue pas un relevé de temps humain. Il reste à réaliser notamment l’import contrôlé, les extensions de preuve et un audit externe. Le tableau suivant reste l’hypothèse historique de planification.

Le calendrier suivant est une **hypothèse de planification** à recalibrer après la première semaine. Les durées de trois à quatre semaines pour A et de six à sept pour B proposées précédemment deviennent des points de revue. Les modules étendus ne sont pas inclus dans une promesse à sept semaines.

| Point de revue proposé | Travail | Condition pour avancer |
|---|---|---|
| Fin de semaine 1 | Prototype étroit décrit en fin de fiche | Au moins un exemple reproductible avec preuve rejouée ou un obstacle documenté et minimisé. |
| Semaines 2–3 | Export, polytopes généraux, boîtes, deux niveaux, oracles et rapport A | Essais d’export, vérification des extrema, première courbe de coût et analyse des limites. |
| Semaine 4 | Révision du périmètre et du format | Décider d’après les mesures quels profils seront effectivement publiés. |
| Semaines 5–7 | Généralisation de B idéal, liaison externe, auxiliaires, CI et mutations | Rejeu sans solveur, tests de substitution, compatibilité des versions et bilan des échecs. |
| Après validation du noyau | Profil A flottant, prétraitement, preuve de rayon, géométrie, E1 | Chaque module a son contrat, ses contre-exemples et ses règles de rejeu avant activation. |
| Chantier indépendant | Quantification entière | Spécification bit à bit et preuve dédiée avant toute revendication. |

L’annexe C peut avancer en parallèle sur les données synthétiques et les bases. La certification de l’étude ne commence qu’après C.0. Si les moyens manquent, réduire les extensions annoncées et garder les cas refusés visibles.

## 9. Hors périmètre

Aucun moteur de polynômes classiques, Bernstein, Taylor, idéaux ou triangulation. Aucun moteur tropical biminimal, développement distribué de $H-Q$ ou canonisation revendiquée. Aucun poids approché ni solveur flottant dans le chemin certifié. Une optimisation de performance ne peut modifier ces décisions sans une nouvelle spécification.

Pas de convolution, activations lisses, normalisation interne variable ou boule euclidienne exacte dans le noyau. Une enveloppe polyédrique explicitement choisie change l’ensemble optimisé. Les grands réseaux restent admissibles à l’algorithme idéal dans les ressources fixées. Les méthodes incomplètes ou de branch-and-bound peuvent faire l’objet de comparaisons séparées. Toute dérive de normalisation nécessite une nouvelle instance. Aucun cas d’usage de production ni donnée réelle ou personnelle.

## Annexe A — Décisions historiques maintenues

La transition v3.10 → v4.0 a remplacé l’algèbre polynomiale et l’approximation des poids par les cellules affines exactes et des budgets explicites. La v4.1 a renforcé la marge, les perturbations et la lecture géométrique. La v4.2 a ajouté le prétraitement, la précision d’exécution, le filtre et des preuves de boîte. La v4.3 a fixé le cadre synthétique et la préparation GitHub. La v4.4 conserve ces directions et restreint les conclusions aux profils démontrés. Le journal du §0 explique chaque restriction.

## Annexe B — Repères scientifiques et techniques

Sources à consulter avec leur cadre et leurs hypothèses. Les documents arXiv sont indiqués comme versions accessibles, sans présumer une validation indépendante de tous leurs résultats.

- **Programmation linéaire.** [Farkas et dualité forte](https://www.princeton.edu/~aaa/Public/Teaching/ORF523/ORF523_Lec5.pdf), [calcul polyédrique et systèmes rationnels](https://people.inf.ethz.ch/fukudak/lect/pclect/notes2016/PolyComp2016.pdf).
- **SMT et optimisation.** Katz et al., [Reluplex](https://arxiv.org/abs/1702.01135), CAV 2017, et [Marabou](https://link.springer.com/chapter/10.1007/978-3-030-25540-4_26), CAV 2019. Tjeng, Xiao et Tedrake, [robustesse par programmation mixte entière](https://openreview.net/pdf?id=HyGIdiRqtm), ICLR 2019.
- **Énumération et complexité.** Vincent et Schwager, [Reachable Polyhedral Marching](https://arxiv.org/abs/2210.08339). Serra, Tjandraatmadja et Ramalingam, [Bounding and Counting Linear Regions](https://arxiv.org/abs/1711.02114). Hanin et Rolnick, [Complexity of Linear Regions](https://proceedings.mlr.press/v97/hanin19a.html), ICML 2019. Ces références motivent la distinction entre cas extrêmes et coût observé.
- **Bornes.** Singh et al., [DeepZ](https://papers.neurips.cc/paper/2018/file/f2f446980d8e971ef3da97af089481c3-Paper.pdf), NeurIPS 2018, et [DeepPoly](https://files.sri.inf.ethz.ch/website/papers/DeepPoly.pdf), POPL 2019. Zhang et al., [CROWN](https://arxiv.org/abs/1811.00866), NeurIPS 2018. Ce sont des comparateurs de bornes, à distinguer d’un calcul de toutes les atteintes.
- **Preuves.** Isac et al., [Neural Network Verification with Proof Production](https://arxiv.org/abs/2206.00512), et [Marabou 2.0](https://link.springer.com/chapter/10.1007/978-3-031-65630-9_13). Desmartin et al., [contrôle dans Imandra](https://doi.org/10.4230/LIPIcs.ITP.2025.1), ITP 2025. [APTP](https://proceedings.neurips.cc/paper_files/paper/2025/file/5f326d2e040a20d52438873f5d727e58-Paper-Conference.pdf) et [PICID](https://arxiv.org/abs/2503.12083v2) pour les formats et le contrôle indépendant.
- **Antériorité rationnelle directe.** Gokavarapu, [Proof-Carrying Verification for ReLU Networks via Rational Certificates](https://arxiv.org/abs/2512.24339v2), prépublication v2, 2026. Le calcul d’implications linéaires rationnelles et de preuves de Farkas a déjà été proposé. Comparer les règles de preuve, les objets optimisés et la taille des artefacts avant toute revendication de nouveauté.
- **Arrondi.** Higham, *Accuracy and Stability of Numerical Algorithms*, et [modèle de calcul avec $\gamma_n$](https://nhigham.com/wp-content/uploads/2023/10/high99n.pdf). Murray, [robustesse sous exécution flottante](https://arxiv.org/abs/2603.13334), prépublication. [Sémantique CUDA de PyTorch](https://docs.pytorch.org/docs/stable/notes/cuda) à contrôler pour la version et la configuration réelles.
- **Géométrie tropicale.** Zhang, Naitzat et Lim, [Tropical Geometry of Deep Neural Networks](https://proceedings.mlr.press/v80/zhang18i.html), ICML 2018. Charisopoulos et Maragos, [A Tropical Approach to Neural Networks with Piecewise Linear Activations](https://arxiv.org/abs/1805.08749), 2018.
- **Moteur polyédrique.** Fukuda, [cddlib](https://github.com/cddlib/cddlib), [manuel des appels LP](https://www.cs.mcgill.ca/~fukuda/soft/cddlibman/node6.html), [module rationnel de pycddlib](https://pycddlib.readthedocs.io/en/stable/cddgmp.html). Vérifier l’API native et les options du paquet verrouillé.

## Annexe C — Étude exclusivement synthétique

### C.0 Bases et protocole avant certification

Écrire un générateur local à graine fixée pour $d\le4$. Définir les composantes d’un mélange gaussien, les proportions, écarts, corrélations, décalages de moyenne, points isolés et valeurs extrêmes injectés. Pour les variables positives, employer une transformation positive documentée, ou définir le rejet et son décompte. Définir la plage du générateur ou enregistrer les cas hors domaine sans écrasement. Les données d’étude sont générées par script. Aucune donnée ni trajectoire réelle, même anonymisée, n’entre dans les exemples, tests, rapports ou fichiers publiés.

Avant l’entraînement, fixer les graines, le partage entraînement–validation–test, les coûts d’erreur, la métrique principale, le choix du seuil et le critère de gain. Ajuster $c_i,s_i$ sur l’entraînement et les figer sous forme rationnelle effective. Régler seuils, hyperparamètres et choix de modèle sur validation. Ouvrir le test final une fois pour la comparaison déclarée. Conserver les dénominateurs et l’incertitude entre graines.

Comparer au moins une règle à seuil sur une variable, un score robuste médiane–écart absolu médian avec convention si l’écart est nul, un arbre peu profond et une forêt d’isolement. Documenter les scores, les seuils et les données de réglage. Mesurer précision, rappel et aire sous la courbe précision–rappel selon une convention fixée. Toute métrique indéfinie est signalée.

Deux variantes MLP sont retenues. La première apprend un logit scalaire par entropie croisée pondérée. La décision compare directement le logit à $\tau$. La seconde est un autoencodeur de score E1, seuil fixé sur les scores normaux de validation. Publier le MLP comme démonstration de vérification si le gain prédéfini sur la meilleure base n’est pas établi. Aucun réajustement sur les données de test.

**Réalisation pilote.** Une seule variante supervisée est exécutée avec un entraînement NumPy CPU à huit ReLU, faute de PyTorch dans l’environnement. Le modèle exporté est binaire32 et l’analyse de ses paramètres est idéale. La base principale de comparaison est le F1, le seuil étant fixé sur validation. La précision moyenne AP est rapportée selon la somme pondérée des précisions par incrément de rappel. Elle ne doit pas être confondue avec une intégrale trapézoïdale. Le pilote reste une démonstration. La comparaison entre graines, l’export PyTorch, les données log-transformées et E1 restent à faire.

### C.1 Objectif

Évaluer la stabilité d’une décision de détection d’anomalie dans une population simulée. La qualité de prédiction et la stabilité sont des propriétés distinctes. Un détecteur constant peut être stable et inutile.

### C.2 Chaîne reproductible

Générer les partitions, exécuter C.0, geler le modèle PyTorch CPU et son export, définir les perturbations C.3, enregistrer les requêtes, produire le rapport puis rejouer les certificats acceptés. Chaque étape consomme un artefact versionné. Ce qui a servi au réglage reste séparé du test final.

### C.3 Variables et perturbations

Avec $x_i=(\phi_i(a_i)-c_i)/s_i$, $s_i>0$ rationnel fixé, déclarer la plage des bruts et les unités. Une variation absolue $\pm b$ d’un axe non transformé donne une demi-largeur $b/s_i$. Une variable discrète est gelée ou enveloppée par un intervalle contenant ses voisins autorisés. Signaler toute relaxation du discret. Les variables issues d’une même mesure peuvent être enveloppées axe par axe. Une enveloppe corrélée plus petite demande une preuve d’inclusion.

Si $\phi=\log$, $a>0$, $a'\in[a(1-\delta),a(1+\delta)]$ et $0\le\delta<1$,

$$
\log(1-\delta)\le\log a'-\log a\le\log(1+\delta),
\qquad
\log(1+\delta)\le-\log(1-\delta)
=\int_0^\delta\frac{dt}{1-t}\le\frac{\delta}{1-\delta}.
$$

Une demi-largeur rationnelle valide est donc $\delta/((1-\delta)s_i)$. Pour $\delta=1/10$ et $s_i=1$, conserver $1/9$ ou afficher 0,1112 par excès. Une variante asymétrique utilise les intervalles de la phase 6. Une incertitude absolue supplémentaire doit être incluse avant de vérifier la positivité du brut. Si la plage déclarée autorise zéro ou un négatif, HORS_DOMAINE. Si la bibliothèque d’exécution ne fournit pas de borne sur la plage employée, INCONCLUSIVE pour cette exécution.

Pour une ancre encadrée $x_{\mathrm{nom}}\in[L_0,U_0]$ et une variation idéale $\in[-b^-,b^+]$, choisir un $x_0$ rationnel dans cet encadrement et construire par exemple $P=[L_0-b^-,U_0+b^+]$ coordonnée par coordonnée. Pour l’entrée nominale lue, élargir $[L_0,U_0]$ par l’erreur de lecture justifiée. Appliquer la phase 6 pour $P_{\mathrm{eff}}$ et $B_0$. Conserver H_P en toutes lettres. Comparer les perturbations effectivement générées à leurs enveloppes et rapporter la fraction couverte. Une exception invalide la construction concernée.

### C.4 Propriétés et cartes

Pour le score scalaire sur la racine appropriée, $[l,u]$ prouvé et une marge uniforme $\eta$, la règle de décision est « anomalie si score strictement supérieur à $\tau$ ».

- Si $l-\eta>\tau$, la décision est **STABLE signalé**.
- Si $u+\eta\le\tau$, elle est **STABLE non signalé**.
- Sinon, tenter le niveau 2 s’il manque. Dans l’idéal exact, $l\le\tau<u$ donne **INSTABLE prouvé sur la racine** avec deux témoins. Pour des entrées brutes ou exécutées, la bascule exige deux décisions admissibles justifiées. En l’absence de cette preuve, **INCONCLUSIVE**.

Rapporter séparément $S_{\max}$ idéal, une éventuelle borne $S_{\mathrm{total}}$ et le rayon de la phase 7. Le superniveau strict par feuille fournit une **carte des décisions positives**, avec plateaux au seuil classés non signalés. Une carte de stabilité exige une perturbation pour chaque centre et un raisonnement supplémentaire, par exemple une projection de couples centre–point de labels opposés avec leurs contraintes de perturbation. Les coupes 2D et les points testés sont identifiés comme tels. Aucun coloriage par interpolation n’est une preuve.

### C.5 Données et exécution

Tous les jeux, modèles d’exemple, points, témoins, rapports et certificats sont synthétiques. Le dépôt et son historique ne contiennent ni données personnelles ni secrets. Après installation des dépendances autorisées, exécution locale sans télémétrie ni appel réseau. Tester ce comportement dans un environnement sans réseau.

### C.6 Limites

Aucune extrapolation à une population réelle. Une normalisation ou une distribution modifiée exige une nouvelle étude. Une décision stable peut être erronée. Les optima sur une boîte continue peuvent être inaccessibles si les variables sont discrètes ou corrélées.

### C.7 Acceptation de l’étude

Rapporter les résultats de C.0 et le statut démonstratif éventuel. Viser 1 000 points synthétiques présélectionnés sans utiliser le résultat de certification. Rapprocher les décisions idéales des oracles exacts, tester les profils exécutés sous leurs hypothèses et dénombrer à part les refus, limites, instabilités prouvées et garanties. Publier taux de couverture des perturbations observées, temps et proportion tranchée au niveau 1. L’absence de contre-exemple empirique ne démontre ni H_P ni H_log. Vérifier la reproduction locale sans réseau.


## Annexe D — Publication GitHub

### D.1 Message d’ouverture proposé

> Projet de recherche sur des réseaux ReLU de petite taille et des exemples synthétiques. Le modèle idéal est défini par les octets exportés. Chaque résultat précise la propriété, le domaine, la référence et les hypothèses nécessaires. Les profils non couverts ne reçoivent aucun verdict positif. Aucune qualification pour un système critique ou de production.

Le README indique pour chaque fonction son état *spécifiée*, *implémentée*, *testée* ou *rejouée indépendamment*, avec la commande et la preuve correspondantes. Réserver le terme *vérifié formellement* au périmètre réellement démontré. Séparer preuves des règles, essais du logiciel, hypothèses de cible et performances exploratoires. Afficher un échec et une réussite dans le guide de prise en main.

### D.2 Structure proposée

| Emplacement | Contenu |
|---|---|
| `README.md`, `CITATION.cff` | Propriété, limites, procédure minimale, citation et version du projet |
| `docs/`, `schemas/` | Fiche, sémantique, contrats, règles de preuve, formats versionnés et journal |
| `src/microtrop/` | Export, rationnels, intervalles, LP, énumération, production des preuves |
| `verifier/` | Lecteur et noyau autonomes, dépendances explicites, sans import du producteur |
| `tests/`, `validation/` | Tests déterministes, propriétés, mutations, cas réductibles et oracles isolés |
| `examples/`, `benchmarks/` | Générateurs synthétiques, modèles attendus, requêtes, preuves validées, échecs et indicateurs |
| `LICENSE`, `THIRD_PARTY_NOTICES`, fichiers de verrouillage | Conditions de diffusion, notices, provenance et versions des dépendances Python et natives |
| `.github/workflows/` | Contrôles de conformité, compilation, tests et rejeu isolé |

### D.3 Licences et provenance

Le code et la documentation de MicroTrop sont sous [licence MIT](../LICENSE). Les [notices des dépendances](../THIRD_PARTY_NOTICES.md) précisent les versions utilisées pour les expériences.
Le projet [cddlib](https://github.com/cddlib/cddlib) est diffusé sous GPL. La [documentation de pycddlib](https://pycddlib.readthedocs.io/en/latest/license.html) précise GPL v2 ou ultérieure. Vérifier les en-têtes et textes de chaque version épinglée, ainsi que GMP, les bibliothèques liées, les dépendances de test et les fichiers distribués. Préparer un inventaire distinguant sources, roues binaires, conteneurs et dépendances obtenues séparément. Pour une distribution combinée soumise à la GPL, appliquer la version compatible, joindre les notices, le texte et les moyens requis d’obtenir les sources correspondantes. Examiner les [conditions de la GPL v2](https://spdx.org/licenses/GPL-2.0-only.html), notamment ses sections 1 à 3.

Ne tirer aucune conclusion juridique automatique de la seule présence d’un import. Pour une voie permissive, évaluer la distribution d’une implémentation rationnelle indépendante, sans code GPL incorporé, après contrôle de toutes ses autres dépendances. Une licence séparée du vérificateur requiert sa propre analyse. La décision de licence reste à prendre sur les artefacts réels avant publication.

### D.4 Reproductibilité et ouverture du dépôt

1. Verrouiller interpréteur, paquets et composants natifs, options de compilation, graines et profils. Sauvegarder les modèles synthétiques attendus pour pouvoir reproduire le rejeu sans réentraînement.
2. En intégration continue, installer les dépendances déclarées, puis tester le chemin hors ligne. Exécuter le vérificateur seul dans un environnement sans solveur et sans package du producteur. Faire échouer la tâche CI si une preuve invalide est acceptée.
3. Vérifier que les exemples ne proviennent que du générateur synthétique. Inspecter les fichiers suivis, l’historique, les journaux et les artefacts publiés. Exclure les chemins personnels, secrets et données externes.
4. Associer chaque résultat publié à une version du producteur, du vérificateur, du schéma et de l’instance. Documenter les budgets, échecs et plateformes effectivement testées. Éviter les promesses de temps ou de taille de code avant mesure.

## Résultats reliés au prototype

Les résultats publiés dans cette révision s’appliquent aux instances fournies. Le rapport de réévaluation et les fichiers de résultats font partie du dossier. Les deux modes d’énumération ont donné les mêmes extrema sur la campagne factorielle de 1 000 réseaux de quatre à seize neurones cachés. Dans cette dernière campagne, le lecteur a rejoué 32 454 duaux de feuilles et 20 170 preuves de Farkas en mode de référence. Les 8 000 requêtes Z3 ont confirmé les extrema et variations. Dans le cas à huit copies puis huit copies de leur somme, le même réseau a nécessité 65 281 feuilles dans ce mode et 2 avec les implications locales, dans les deux cas avec la même plage $[0,64]$.

Sur 1 000 points de test du détecteur synthétique, 982 ont une décision stable pour la boîte testée, dont 22 erreurs stables. Ce résultat ne conclut rien sur un détecteur réel. La vérification autonome du profil MT1 et les tests d’arrondi sont distincts. Aucune certification d’une exécution flottante n’est livrée.

## Questions ouvertes et prochains tests

| Question | Test susceptible de changer la décision |
|---|---|
| Quelle contribution subsiste par rapport aux preuves rationnelles existantes ? | Prolonger la correspondance algébrique de MT1 par une traduction exécutable vers un format de preuve externe. Relever les objets supplémentaires nécessaires pour les extrema atteints et la référence exécutée. |
| Le filtre est-il rentable sur les requêtes pertinentes ? | Comparer coût total avec et sans filtre, à seuils gelés et budgets identiques. Inclure la construction de la boîte et le rejeu. |
| Le moteur natif est-il entièrement rationnel dans la configuration retenue ? | Auditer l’appel réel et les options de compilation. Tester un LP dégénéré, une contradiction rationnelle, une égalité et un dual de signe sensible. Comparer à la voie de référence. |
| Combien de preuves sont dominées par les frontières ? | Comparer chemins, chambres et taille de fichier sur copies de neurones, biais nuls, égalités cachées et petits décalages rationnels des hyperplans. |
| Faut-il conserver la relaxation $P_{\mathrm{eff}}$ ? | Comparer au modèle relevé de Minkowski sur le losange et des polytopes à lignes redondantes. Mesurer les faux refus de domaine dus à l’enveloppe. |
| Quel contrat d’exécution peut être défendu ? | Identifier une cible séquentielle documentée, tester sous-normaux, conversions, annulation et référence décalée. Une contradiction impose d’écarter le profil. |
| Quel module vient après le noyau ? | Comparer le coût et la valeur du rayon avec preuve, d’E1 idéal et de l’analyse géométrique. L’activation dépend des tests et des règles de rejeu disponibles. |

## Prototype minimal en une semaine

**Plan initial conservé pour réplication.** Le premier jalon a été exécuté. Une semaine de cinq jours pour une expérience réfutable. Périmètre volontairement étroit, entrée 1D, boîte rationnelle, une couche cachée, sortie scalaire, modèle idéal, ancre rationnelle. Le calcul principal utilise les points de coupure et les contraintes de chemin en `Fraction`. Les duaux sont contrôlables à la main. Le parseur PyTorch complet, la cible flottante générale et les grandes campagnes restent hors de ce jalon. Un exercice 2D et un cas à deux sorties s’ajoutent si le chemin principal est achevé.

| Jour | Réalisation | Condition de réfutation ou d’arrêt |
|---|---|---|
| 1 | Figer le schéma minimal, octets d’un modèle synthétique, requête externe et évaluateur exact. | Une modification du graphe, du seuil, des octets ou de l’ancre acceptée comme même instance bloque le jalon. |
| 2 | IBP, arbre à signes fermés et extrema 1D. Inclure ReLU, valeur absolue, singleton, deux copies qui s’annulent et deux seuils distincts. | Un résultat hors intervalle, une face perdue, un faux témoin ou une majoration rendue comme optimum invalide la méthode implémentée. |
| 3 | Produire et rejouer les certificats 1D indépendamment. Forcer une branche contradictoire avec deux seuils. | Supprimer un fils, changer le sens d’une ligne, rendre un multiplicateur négatif, substituer une boîte plus petite ou sortir un témoin de la cellule. Chaque mutation invalide doit échouer. |
| 4 | Oracle Z3 par extrema et variation, tests du rayon, reproduction du contre-exemple de référence en flottant hors chemin certifié. | Un désaccord exact, une bascule annoncée sur le plateau ou une borne inférieure à 2 sur l’exemple exécuté impose une correction. Une réponse inconnue reste ouverte. |
| 5 | Rejeu isolé, limites de temps et de taille forcées, mesure du coût et publication des exemples synthétiques après contrôle des licences. | Une preuve acceptée après interruption, une dépendance cachée au solveur ou un résultat non reproductible interdit de présenter le jalon comme acquis. |

**Exemple obligatoire pour le jour 3.** Sur $[-1,1]$, prendre les deux préactivations $x-1/2$ et $x+1/2$. Le chemin « première active, seconde inactive » impose $-x\le-1/2$ et $x\le-1/2$. Les deux multiplicateurs 1, avec zéro ailleurs, donnent $0\le-1$. Pour le maximum de $x$ sur $[-1,1]$, la ligne $x\le1$ et le témoin 1 suffisent. Pour le minimum, employer $-x\le1$ et le témoin $-1$. Un multiple positif de la preuve de Farkas reste valable.

**Sortie de semaine.** Livrer au minimum l’instance rationnelle de référence, une preuve complète et son lecteur indépendant si les contrôles passent, les mutations, les commandes de reproduction et un tableau des limites. En cas d’échec, livrer le plus petit contre-exemple et retirer la garantie correspondante. Le résultat recherché est une frontière de validité vérifiable.

