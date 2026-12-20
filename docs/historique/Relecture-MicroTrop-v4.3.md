# MicroTrop v4.3 — Relecture scientifique

**Avis au 19 décembre 2026** · Fiche de projet fournie, lignes 1 à 334. Aucun dépôt ni exécutable MicroTrop n’a été soumis. Les résultats d’exécution concernent un banc d’essai indépendant.

## 1. Synthèse et notes

**Décision proposée** — Publier une spécification de recherche après correction. Suspendre toute présentation de la v4.3 comme vérificateur de bout en bout validé.  
L’énumération rationnelle fermée donne les vrais extrema sur un polytope compact explicitement fixé.  
Le déplacement de l’entrée de référence invalide une borne annoncée, même si le réseau est évalué exactement.  
Une borne d’intervalles, un supremum atteint et une décision sur machine requièrent trois conclusions différentes.  
Le rayon d’un point non signalé peut être un infimum non atteint. Une feuille de plateau peut fausser le résultat.  
Les multiplicateurs proposés sont corrects. Le protocole doit aussi fixer la requête externe et contrôler les raccourcis.  
La contribution scientifique à évaluer est l’intégration des preuves et la mesure de leur coût.  
Le premier jalon utile est un certificat idéal complet sur des exemples minuscules.

| Axe | Note / 5 | Justification déterminante |
|---|---:|---|
| Correction mathématique, soundness | **2** | Noyau idéal démontrable. Contre-exemple numérique à la garantie exécutée, sémantique du rayon incorrecte, E1 et quantifié incomplets. |
| Complétude et cohérence | **2** | Le filtre peut terminer sans valeur optimale. Le domaine, la référence et les témoins changent selon les sections. |
| Faisabilité et coût | **3** | L’algorithme termine en théorie sur les entrées valides. La borne de feuilles, le coût des preuves et le budget de calcul réel restent à reprendre. |
| Vérifiabilité du certificat | **3** | Les règles locales suffisent pour un noyau exact. Les hypothèses externes, les branches sautées et la portée des extensions restent insuffisamment spécifiées. |
| Positionnement scientifique | **2** | Antériorités directes en énumération, preuves SMT, vérification mécanisée et certificats rationnels absentes de la comparaison. |
| Préparation GitHub | **3** | Plan de dépôt exploitable. Audit des versions et des licences, format de preuve et expérience reproductible à fournir. Évaluation du plan uniquement. |
| Réalisme du planning | **2** | Plusieurs chemins critiques simultanés sans mesure de débit, de mémoire, de taille de preuve ou de taux d’échec. |

Échelle de jugement de cette revue, sans moyenne pondérée. 1 signifie que le mécanisme essentiel manque, 3 qu’un prototype est plausible après corrections, 5 que la spécification est publiable avec les éléments de validation annoncés.

### Ordre de lecture et statut des résultats

Les titres ont servi à délimiter le fichier. Première lecture des lignes 80–334, note d’objections conservée dans l’archive, puis lecture des lignes 1–79 et confrontation à C1–C15. Les références aux lignes visent la copie jointe. La v4.4 constitue la partie 3 du dossier. Ses questions et son protocole de semaine 1 en constituent la partie 4.

- **Preuve** indique une déduction sur les hypothèses écrites. **Contre-exemple** indique une instance réfutant une généralisation, parfois une lecture permise par une ambiguïté.
- **Exécuté** renvoie aux scripts et résultats en fin de revue. Les exemples sans cette mention sont des calculs sur papier.
- **Source** renvoie à une publication ou documentation liée. **Conjecture non prouvée** signale une attente à mesurer. Les notes et le périmètre de livraison proposé sont des jugements de revue.
- Une gravité **bloquant** indique qu’une conclusion demandée peut être fausse, ou validée sur une autre instance. Un blocage d’extension peut être levé en refusant explicitement cette extension.

## 2. Défauts par gravité

### Bloquants

#### B1 · La référence varie avec le prétraitement

**§§2–3, phases 3a et 6, C.3–C.4, C1 et C9, lignes 88–99, 144, 189–202, 304–311.** Le texte autorise à élargir le domaine tout en gardant $f(x_0)$ comme centre idéal et à se contenter de deux marges réseau. Or la seconde évaluation a éventuellement lieu en $\widehat x_0\ne x_0$.

**Contre-exemple exécuté en binaire32.** Soit $f(x)=\operatorname{ReLU}(x)$ suivi d’une sortie identité, $D=[0,2]$, $P=[1/2,3/2]$, $x_0=1/2$. L’entrée brute vaut $2^{23}+x$. Sa conversion au plus proche pair puis la soustraction de $2^{23}$ transforment les deux extrémités en 0 et 2. Le pas est 1, la soustraction est exacte et $\delta_{\mathrm{pre}}=1/2$ convient. Sur $P_{\mathrm{eff}}=[0,2]$, $S(f(x_0))=3/2$. La récurrence donne $\delta_{\mathrm{fp}}=33554430/70368727400449$. Donc

$$
3/2+2\delta_{\mathrm{fp}}<2
=\left|\widehat f(2)-\widehat f(0)\right|.
$$

La défaillance persiste avec les deux évaluations réseau exactes. Avec un centre fixé à l’entrée effectivement lue, C1 est correct. **Correction** — Fixer l’ancre lue ou borner séparément les deux ensembles d’entrées. Employer le diamètre à défaut de meilleure information.

#### B2 · Domaine du calcul et réduction de dimension

**§2, phases 3a, 3, 6, 8 et C.4, C3, C9 et C11.** Plusieurs passages demandent $B=P$ et d’autres $P_{\mathrm{eff}}$. La substitution est prescrite avant que l’on sache quelles coordonnées sont fixes pour la cible.

**Contre-exemple.** $P=\{0\}$, erreur d’entrée admissible $1/4$, $D=[-1,1]$, $f(x)=\operatorname{ReLU}(x)$. Substituer 0 puis borner donne 0. La sortie peut atteindre $1/4$. Même pour le modèle idéal, compter les largeurs positives ne donne pas la dimension affine de $\{(t,t):0\le t\le1\}$. Supprimer toutes ses feuilles d’intérieur ambiant vide fait disparaître le domaine. **Correction** — Construire le domaine de chaque requête dans les coordonnées originales, prouver son inclusion dans $D$, prouver les égalités, puis substituer. Conserver les faces en mode B.

#### B3 · Une borne supérieure peut être publiée comme supremum exact

**§§1, 3 et 6, phases 3a, 4 et 8, C13, lignes 81, 103, 144–147, 176, 219, 235.**

**Contre-exemple exécuté.** Sur $[-1,1]$ avec $x_0=0$, $f(x)=\operatorname{ReLU}(x)-\operatorname{ReLU}(x)$ a deux neurones distincts. La propagation donne $[-1,1]$, donc $U=1$, tandis que $S=0$. Une demande de variation au plus 1 est tranchée. Aucun témoin n’atteint 1. Les quatre chemins fermés réalisables incluent deux chemins réduits à zéro, de pentes affines opposées. **Correction** — Types de requête et de preuve distincts. Interdire la sortie anticipée pour un optimum. Propager une borne sans l’étiqueter exacte.

#### B4 · Un seuil strict est remplacé par un seuil fermé

**Phase 7, C.4, C5, lignes 211 et 304–312.** Pour « signalé si $f>\tau$ », une sortie non signalée bascule sous une inégalité stricte. La relaxation fermée seule est insuffisante.

**Deux contre-exemples exécutés.** À marge nulle, $P=[0,1]$, $x_0=0$, $\tau=1/2$. Le score constant $1/2$ ne bascule jamais. Le LP de la fiche retourne 0. Avec $f(x)=x$, le mauvais ensemble des rapports est $(1/2,1]$. Le point $1/2$ est sûr, aucun témoin n’y bascule. **Correction** — Tester l’existence stricte dans chaque feuille, prendre l’adhérence seulement après ce test et décider séparément l’atteinte à l’infimum. Distinguer une première perte de garantie sous marge d’un changement effectivement exécuté. Ne jamais dilater implicitement un bruit de taille fixe avec le rapport.

#### B5 · Le certificat peut porter sur le mauvais énoncé ou omettre une région

**Phases 2, 3, 4 et 8, C11, lignes 136–140, 155–158, 222–230.**

**Contre-exemples de protocole.** Remplacer modèle, empreinte et preuve par ceux du réseau nul conserve une auto-vérification cohérente. Modifier $P$ ou $\tau$ laisse même les poids inchangés. Pour $\operatorname{ReLU}(x)$ sur $[-1,1]$, accepter un saut « toujours inactif » sans preuve ferait accepter la borne 0. Pour $y=x$ sur $[0,1]$, le dual $(2,1)$ des contraintes $x\le1,-x\le0$ prouve $y\le2$. Évaluer le réseau en 2 ne prouve aucune atteinte sur le domaine. La fiche décrit des éléments utiles mais ne rend pas tous ces contrôles obligatoires. **Correction** — Comparer à l’instance attendue fournie séparément, rejouer chaque implication et signe, vérifier la faisabilité des témoins, reconstruire toutes les lignes et les deux sens d’optimisation. La confiance dans l’export effectif reste externe.

#### B6 · L’exécution promise dépasse le modèle d’arrondi démontré

**§§1, 3 et 4, phase 6, annexe C.3, C9–C10.** Le terme $\gamma_{n+1}$ compte des arrondis par chemin. Choisir le plus grand $u$ sans recompter conversions, produits et additions ne démontre pas la même borne. L’absence de sous-dépassement est déjà citée et doit devenir une condition contrôlée ou explicitement contractuelle. Une erreur de bibliothèque testée en quelques points n’est pas une garantie uniforme.

**Preuve et contre-exemple exécuté hors hypothèse.** Deux conversions d’opérandes peuvent ajouter deux facteurs avant le produit. À précision binaire32, $2^{-149}/2$ s’arrondit à 0, l’erreur vaut le résultat réel, strictement plus que $\gamma_2$ fois ce résultat. Cela ne réfute pas le cas A correctement restreint. Un arrondi entier au plus proche sur $[0,1]$ présente un saut, impossible pour une composition continue affine–ReLU. La seule largeur d’accumulateur ne justifie donc pas le cas B avec ce moteur. **Correction** — Profil explicite de calcul. Refuser les chemins non couverts, y compris les comparaisons ou scores additionnels. Séparer cible entière et bruit d’entrée.

#### B7 · L’extension E1 et les verdicts de décision excèdent la preuve

**§2, phases 4, 6 et 7, annexe C.0 et C.4, C6.**

La parenthèse « décision non garantie » de C.4 reconnaît l’incertitude, mais le mot INSTABLE assorti d’un témoin suggère un changement démontré. **Contre-exemples.** Deux résidus idéaux nuls et deux erreurs de sortie permises $e>0$ donnent un score exécuté $2e$, avant même les arrondis de soustraction et de somme. La seule norme maximale $e$ ne suffit pas. Un réseau constant $f=1$ calculé exactement, $\tau=1$ et une marge uniforme positive donnent un test indécis malgré une décision toujours non signalée. Un témoin extrémal sur une enveloppe peut aussi ne correspondre à aucune entrée brute. **Correction** — E1 idéal d’abord, chaîne de score spécifique pour toute extension. « INSTABLE » exige des décisions opposées vérifiées dans la sémantique demandée. À défaut, **INCONCLUSIVE** pour la question de stabilité.


### Importants

| ID et sections v4.3 | Défaut, preuve ou statut | Correction retenue |
|---|---|---|
| I1 · Phase 3, lignes 160–163, C4 et C7 | **Contre-exemple avec comptage exécuté.** Huit copies de $x_1$ puis huit copies de la somme des activations sur $[-1,1]^4$. Le témoin 0 appartient aux deux fils à chaque scission. Pour 255 premiers motifs, la seconde forme est $k x_1$, $k>0$, et le pré-test global laisse 256 choix. Pour le motif tout inactif, elle vaut 0 et ne branche pas. Total $255\cdot256+1=65\,281>26\,569$. | Distinguer chambres, chemins fermés et pièces fonctionnelles. Budgéter les nœuds, les feuilles et les preuves. |
| I2 · Phase 5, §6, lignes 180–185, 235 | **Contre-exemple.** $f(x)=(x,0)$ sur $[-1,1]$, $x_0=0$. $S=1$ ne peut pas être atteint par la seconde sortie. Tester l’égalité sur chaque sortie à la valeur globale ferait échouer un résultat juste. | Tests par sortie à ses deux propres extrema. Disjonction pour l’atteinte globale. Traiter `unknown` explicitement. |
| I3 · Phase 5, C4 | **Contre-exemple.** Sur $[-1,1]$, $\lvert x\rvert$ et la constante 1 coïncident aux sommets et diffèrent en 0. Une erreur de partition peut passer le test proposé. | L’égalité aux sommets suffit entre deux applications déjà affines sur la cellule. Prouver d’abord les phases et le recouvrement. |
| I4 · Phases 1 et 2, lignes 126–141 | **Contre-exemples.** Le maximum binaire32 a un numérateur entier de 128 bits. $2^{-1074}$ en binaire64 a un dénominateur de 1 075 bits. Dans l’ordre indiqué, $(2^{54}+1)-2^{54}$ donne 0 en binaire64 et 1 en rationnels. Une tolérance absolue $10^{-9}$ n’est pas un invariant. Un crochet PyTorch ajoutant 1 change la sortie à paramètres identiques. | Vérifier les bits et le graphe exporté, différencier conversion exacte et erreur d’exécution. Mesurer aussi les tailles dans les preuves et les LP. |
| I5 · Phases 0, 6, 8 et C.3, C2, C9 | **Preuve.** Le logarithme d’un rationnel positif n’est en général pas rationnel. Par exemple $\log 2$ ne peut être un rationnel non nul $p/q$, sinon $e^p=2^q$, en contradiction avec la transcendance de $e$. Les intervalles de variation de log ne définissent pas à eux seuls $x_0$. Pour $s<0$, diviser une demi-largeur par $s$ donne une valeur négative. | Ancre rationnelle déclarée et erreur absolue qui l’entoure, ou intervalle certifié de la référence. Positivité stricte du brut et de $s$ dans le profil. Ne jamais identifier un encadrement au logarithme exact. |
| I6 · Phases 3, 7, C.4 | **Preuve.** Le rayon euclidien de Tchebychev introduit par exemple $\sqrt 2$ pour une ligne $(1,1)$. Le gradient de ReLU n’existe pas en 0. Sur la diagonale $x_1=x_2$, la pente $(1,-1)$ a norme 2 pour une fonction restreinte nulle. | Test intérieur par boule infinie rationnelle, dimension démontrée, directions tangentes, gradients incidents. |
| I7 · Phase 7, C4 et C.4 | **Contre-exemples.** $f(x)=x$, $\tau=0$, perturbations de rayon 1/4. Le centre $1$ est positif stable et $-1/8$ négatif instable. Le superniveau ne donne aucun des deux diagnostics. Le triangle des pentes de $\max(0,x,y)$ n’est pas centralement symétrique, donc pas un zonotope. | Renommer carte de décision. Réserver les affirmations de zonotope aux constructions démontrées. Préciser le domaine et la convention d’exposants tropicaux. |
| I8 · Phases 3–4 et 8, §§7–8, C7–C8 | **Preuve de coût.** Si $F$ est le nombre de feuilles faisables et $m$ celui des sorties, les seuls objectifs coûtent $2mF$ LP dans la voie LP naïve. Réutiliser un témoin ne retire aucun de ces LP. Le nombre de facettes de $P$ et $m$ ne sont pas bornés par $d$. Une V-représentation en dimension 2 peut déjà avoir arbitrairement beaucoup de sommets. | Compter les appels réels par fonction, séparer génération et rejeu. Gain global d’un facteur deux, vitesse Python, petit simplexe « suffisant » et facilité systématique de Z3 sont des **conjectures non prouvées**. |
| I9 · Phase 4, §7 et D | **Source et limite.** Le [manuel historique de cddlib](https://www.cs.mcgill.ca/~fukuda/soft/cddlibman/node6.html) décrit un essai en double avant contrôle GMP pour `dd_LPSolve`. Le [module rationnel de pycddlib](https://pycddlib.readthedocs.io/en/stable/cddgmp.html) expose des fractions. Les [structures C](https://www.cs.mcgill.ca/~fukuda/soft/cddlibman/node3.html) ont des données d’incohérence. L’accès effectif à un rayon de Farkas complet via la version cible reste **non vérifié**. | Écarter toute voie interne flottante selon le cahier des charges. Auditer version, appel et options. Garder l’auxiliaire rationnel, contrôler chaque multiplicateur et compter son coût. |
| I10 · §1, §0 C8, annexe B | **Sources ci-dessous.** Des travaux publient déjà arbres, témoins algébriques et vérification rationnelle. La priorité scientifique du certificat générique est réfutée. « Tout vérificateur complet résout ces tailles » ne découle pas de la complétude, un budget peut expirer. | Distinguer résultat connu, spécification proposée et expérience à produire. Comparaison équitable sur une propriété commune. |
| I11 · Phase 8, §8, C11 et C14 | **Conjecture non prouvée.** 250–300 lignes et 6–7 semaines pour l’ensemble du niveau B ne reposent sur aucune mesure. Le §8 situe B en semaines 4–6 et C14 en 6–7. Les preuves du rayon, du logarithme, d’E1 et de la cible entière ne sont pas définies par les certificats des sorties. | Publier des jalons conditionnels et la base de confiance effective. Distinguer schéma accepté et extension d’analyse. |
| I12 · C.0, C.3 et C.7 | **Preuve.** Choisir le modèle au vu des labels de test réutilise le test pour la sélection. Le protocole ne sépare qu’entraînement et test tout en demandant un quantile de validation. Une gaussienne non dégénérée sort de tout intervalle borné avec probabilité positive. | Séparer entraînement, validation, test. Définir rejet hors domaine, seuils et taux de couverture avant le test. |
| I13 · §7 et D, C7 | **Source.** Le texte [GPL v2, §§1–3](https://spdx.org/licenses/GPL-2.0-only.html) distingue redistribution d’une œuvre combinée et agrégation. Un mot-clé `import` seul ne documente ni les versions ni l’artefact distribué. | Vérifier licences, notices, compatibilité et sources correspondantes selon le paquet livré. L’avis juridique sur un paquet précis reste **non vérifié**. |

### Mineurs

| ID et sections v4.3 | Preuve courte ou statut | Correction |
|---|---|---|
| M1 · C2, ligne 13 | $0{,}1111<1/9$. L’affichage est inférieur à la majoration rationnelle exacte, même s’il reste supérieur à $-\log(0{,}9)$. À $\delta=0$, les deux amplitudes sont égales. | Garder $1/9$, afficher au besoin 0,1112 par excès. |
| M2 · C4, C6, §2 et annexe A | Le journal annonce quatre corrections puis en énumère cinq, trois options pour deux décrites, et renvoie E1 au §3. L’historique s’arrête à v4.1. | Réindexer les renvois et conserver les deux options documentées. |
| M3 · Phase 8 | **Contre-exemple exécuté.** Si $\lambda$ démontre l’infaisabilité, $2\lambda$ aussi. Toute modification ne rend pas une preuve fausse. | Rejeter les mutations mathématiquement invalides. Accepter les autres preuves valides conformes au format. |
| M4 · §9, C8 et §0 C13 | **Conjectures non prouvées.** $128^8$ sans construction, précision systématiquement noyée par l’arrondi, et gain systématique du filtre ne caractérisent pas la méthode. Un réseau et une entrée nuls ont même une marge nulle. | Garder le périmètre et les alternatives écartées. Mesurer les quantités utiles. |

### Ce que les calculs confirment

1. **Intervalles.** Pour $w=w^+-w^-$, $w^\pm\ge0$, additionner les minima et maxima de chaque terme donne $b+w^+\ell-w^-u$ et $b+w^+u-w^-\ell$. La monotonie de ReLU préserve l’inclusion. La dernière affine reste linéaire avec biais. Le calcul rationnel exact d’une enveloppe peut perdre des dépendances.
2. **Inflation.** Pour $Gq\le h$ et $|e|\le\Delta$, $G(q+e)\le h+|G|\Delta$. L’inclusion peut être stricte. Pour $|x|+|y|\le1$ et $\Delta=(1,1)$, le système relâché admet $(3,0)$, la somme exacte impose $x\le2$. **Exécuté.** Ajouter à la présentation initiale l’inégalité redondante $x\le1$ élimine ce point après inflation. La présentation de $P$ importe.
3. **Arrondi.** Dans un arbre binaire standard de $n$ produits et du biais, chaque terme subit au plus un arrondi de multiplication puis $n$ additions. Pour $ku<1$, $(1+u)^k\le1/(1-ku)$, et $(1-u)^k\ge1-ku$. D’où $\gamma_k$. Appliquée aux entrées effectivement calculées puis combinée avec l’erreur transportée $|W|E$, cette borne donne exactement la récurrence v4.3. ReLU est non expansive même lors d’un changement de signe. Une référence exacte appelle une erreur, deux évaluations en appellent deux aux entrées correspondantes. Voir B1 pour la restriction essentielle.
4. **Homothétie.** Pour $t>0$, poser $q=x_0+(x-x_0)/t$. La contrainte de la fiche équivaut à $q\in P$. À zéro, $G(x-x_0)\le0$ impose $x=x_0$ par bornitude. Cela vaut aussi sur une face. La condition de bascule ouverte et le traitement du bruit demandent des corrections distinctes.
5. **[Farkas et dualité](https://www.princeton.edu/~aaa/Public/Teaching/ORF523/ORF523_Lec5.pdf).** Pour $Ax\le b$, $\lambda\ge0$, $A^\top\lambda=0$ et $b^\top\lambda<0$ impliqueraient $0<0$ en cas de faisabilité. Pour $\mu\ge0$, $A^\top\mu=a$ implique $a^\top x+c\le b^\top\mu+c$. Appliquer la même règle à $-a,-c$ pour le minimum. Un témoin faisable à égalité ferme l’écart. Ce sont bien les signes de la fiche pour la maximisation.
6. **Logarithme.** Pour $0\le\delta<1$, $\log(1+\delta)\le-\log(1-\delta)$ par $1-\delta^2\le1$. L’intégrale de $1/(1-t)$ entre 0 et $\delta$ est au plus $\delta/(1-\delta)$. Le brut doit être strictement positif sur tout l’intervalle.
7. **Régions.** Un hyperplan ajoute au plus le nombre de chambres découpées sur lui par ses prédécesseurs. L’induction de Pascal donne $\sum_{j=0}^4\binom8j=163$, puis $163^2=26\,569$ pour les chambres de pleine dimension distinctes obtenues par deux découpages successifs. Les formes identiquement nulles ne découpent pas. Les chemins fermés ont une borne différente, $2^{16}=65\,536$, avant E1.


### Confrontation au journal après la première lecture

| Entrée | Conclusion indépendante après relecture |
|---|---|
| C1 | Conserver la non-expansivité et les deux erreurs. Restreindre la formule scalaire à une référence correctement centrée, B1. |
| C2 | Démonstration valable. Ajouter domaine, échelle positive, référence encadrée et affichage extérieur, I5 et M1. |
| C3 | Conserver polytope, refus de clipping, discret enveloppé et hypothèse. Substituer seulement les axes encore fixes, B2. |
| C4 | Restreindre l’empreinte au même domaine plein ou aux restrictions intrinsèques. Exclure les pentes fictives. Les sommets ne justifient pas les signes. Réviser l’affirmation de zonotope, I3, I6 et I7. |
| C5 | Homothétie valide. Le test strict et la distinction seuil, frontière et témoin manquent. Un plateau entier peut être au seuil, B4. |
| C6 | Garder les bases et les deux voies d’entraînement présentes. Spécifier les partitions de données et isoler E1, B7, I12 et M2. |
| C7 | Garder réutilisation, arithmétique dyadique, V-rep optionnelle, Farkas auxiliaire et budget. Gain et compatibilité logicielle à mesurer, I8–I9 et I13. |
| C8 | Durées remplacées par C14. Antériorités et assertions générales à revoir, I10 et M4. |
| C9 | L’élargissement couvre l’entrée variable. Traiter aussi l’entrée nominale et les paramètres arrondis, B1 et I5. |
| C10 | Nommer la précision est nécessaire. Le modèle des opérations doit justifier chaque facteur, B6. |
| C11 | Les duals de boîte et les octets sont utiles. Il faut une instance externe, les égalités, le domaine et les règles de saut, B2 et B5. |
| C12 | Conserver « CERTIFIÉ sous H_P » et publier le taux observé avec dénominateur, sans en déduire une garantie externe. |
| C13 | Conserver le filtre pour les requêtes de borne. Séparer soundness de l’implémentation et tolérance de comparaison, B3. |
| C14 | Les durées sont des hypothèses de planification. Remplacer les dates de promesse par des conditions de passage, I11. |
| C15 | Conserver strictement le cas synthétique, sans donnée personnelle ni dérivé réel. Corriger la stabilité et le protocole. |

### Positionnement et antériorités vérifiées sur le Web

Les liens pointent vers des sources primaires ou les documents techniques des projets. Les prépublications établissent une antériorité documentaire. Leur présence ne valide pas toutes leurs conclusions.

| Référence | Ce qui existe déjà et conséquence pour MicroTrop |
|---|---|
| Katz et al., [Reluplex, CAV 2017](https://arxiv.org/abs/1702.01135), [Marabou, CAV 2019](https://link.springer.com/chapter/10.1007/978-3-030-25540-4_26) | Satisfaisabilité avec contraintes ReLU, raisonnement linéaire et séparation de cas. MicroTrop vise l’optimisation de toutes les sorties sur un petit domaine rationnel. |
| Isac et al., [production de preuves](https://arxiv.org/abs/2206.00512), [Marabou 2.0, CAV 2024](https://link.springer.com/chapter/10.1007/978-3-031-65630-9_13) | Arbres de preuve UNSAT, explication de bornes et variante constructive de Farkas. L’article indique des restrictions du mode preuve. Éviter de décrire Marabou comme dépourvu de certificats. |
| Desmartin et al., [Imandra, ITP 2025](https://doi.org/10.4230/LIPIcs.ITP.2025.1) | Formalisation du contrôle de preuves, dont un lemme de Farkas spécialisé. Un petit vérificateur Python relu et testé n’a pas ce niveau de garantie mécanisée. |
| [APTP, NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/file/5f326d2e040a20d52438873f5d727e58-Paper-Conference.pdf), [PICID, prépublication v2](https://arxiv.org/abs/2503.12083v2) | Arbres de motifs indépendants du producteur, ou export en Alethe. L’implémentation APTP décrite recourt à un solveur MILP externe pour le contrôle. Comparer les dépendances effectives de rejeu. |
| Gokavarapu, [Proof-Carrying Verification for ReLU Networks via Rational Certificates, v2](https://arxiv.org/abs/2512.24339v2), janvier 2026 | Antériorité la plus proche identifiée. Union de polyèdres, implications par multiplicateurs rationnels, Farkas et noyau exact. Ne pas revendiquer l’invention de ce calcul de preuve. L’équivalence complète des formats ou des implémentations reste non vérifiée. |
| Tjeng, Xiao et Tedrake, [ICLR 2019](https://openreview.net/pdf?id=HyGIdiRqtm) | Optimisation de la robustesse avec variables entières et resserrement de bornes. Exactitude de la formulation mathématique et statut numérique du solveur sont deux questions distinctes. |
| Vincent et Schwager, [RPM](https://arxiv.org/abs/2210.08339), Serra et al., [comptage](https://arxiv.org/abs/1711.02114) | Énumération polyédrique incrémentale et étude des régions déjà publiées. Un parcours en profondeur par signes est un choix de conception. |
| Singh et al., [DeepPoly, POPL 2019, §4.7](https://files.sri.inf.ethz.ch/website/papers/DeepPoly.pdf), Zhang et al., [CROWN, NeurIPS 2018](https://arxiv.org/abs/1811.00866) | Domaines abstraits et bornes par relaxations. Le filtre indépendant par intervalles perd davantage de corrélations dans certains cas. DeepPoly étudie explicitement la soundness flottante. « Sound à une tolérance près » ne décrit pas correctement ces travaux. |
| Higham, [modèle d’arrondi et produits de facteurs](https://nhigham.com/wp-content/uploads/2023/10/high99n.pdf), Murray, [robustesse sous exécution flottante, prépublication](https://arxiv.org/abs/2603.13334) | L’analyse d’arrondi et le transfert de garanties vers le flottant ont des précédents. Décrire le modèle cible, les limites et la méthode de validation. |
| Zhang, Naitzat et Lim, [ICML 2018](https://proceedings.mlr.press/v80/zhang18i/zhang18i.pdf), Charisopoulos et Maragos, [2018](https://arxiv.org/abs/1805.08749) | Lecture tropicale déjà établie. Distinguer les hypothèses de poids entiers des formes à pentes rationnelles et des constructions de zonotopes particulières. |

**Contribution candidate, conjecture non prouvée.** L’intérêt scientifique serait de livrer des intervalles optimaux avec atteinte, une liaison à l’instance, des hypothèses d’exécution explicites et une comparaison du coût de production et de rejeu. La nouveauté de cette combinaison reste à établir par confrontation des schémas et mesures sur un corpus commun. L’absence d’autre antériorité n’est pas établie.

**Dépendances.** La [licence de pycddlib](https://pycddlib.readthedocs.io/en/latest/license.html) indique GPL v2 ou ultérieure. Le [dépôt cddlib](https://github.com/cddlib/cddlib) est étiqueté GPL-2.0 et le [paquet vcpkg 0.94n](https://vcpkg.io/en/package/cddlib.html) indique GPL-2.0-or-later. Contrôler les notices des fichiers réellement distribués avant toute conclusion sur la clause « ou ultérieure ». Aucune archive binaire de distribution n’a été auditée.

### Résultats effectivement obtenus

**Campagne principale.** Python 3.12.16, NumPy 2.3.5, libz3 4.13.3.0 via son API C, graine 440319. Poids et biais pseudo-aléatoires sur $[-2,2]$, arrondis dans le type choisi puis lus exactement. 480 réseaux par dimension 1, 2 et 3. Une ou deux couches cachées de largeur initiale 2–4 et seconde largeur 2–3, une ou deux sorties. Boîtes asymétriques, axes fixés, égalités, demi-espaces et cas ponctuels. Les corrélations dans ce plan déterministe et la petite taille interdisent toute extrapolation statistique.

| Contrôle | Constat d’exécution |
|---|---|
| Énumération exacte | 1 440 réseaux, 10 373 feuilles fermées, maximum observé 128, 28 482 visites de sommets avec multiplicité. |
| Oracle Z3 QF_LRA | 5 760 SAT et 5 760 UNSAT conformes. Par sortie, deux dépassements exclus et deux atteintes. Par réseau, dépassement global exclu et atteinte disjonctive. |
| Intervalles | Les 2 160 intervalles contiennent les extrema. 1 595 sont strictement plus larges sur au moins un côté. Cette mesure ne donne pas un taux de décisions tranchées. |
| Flottant | 14 484 évaluations binaires32 et 14 524 binaires64, deux ordres séquentiels, biais en dernier. 166 666 comparaisons scalaires après couches, dont 90 979 erreurs non nulles. Aucune violation de $E$ ou des marges à entrée nominale fixée. |
| Taille mesurée | Sur coordonnées de sommets et sorties évaluées seulement, maximum 363 bits au numérateur et 362 au dénominateur. Pas de mesure des intermédiaires d’un simplexe. |

**Rayon corrigé.** Graine 4407, 120 autres réseaux scalaires, deux ReLU, $d=1,2,3$, boîte $[-t,t]^d$ avec bruit fixe de rayon 0 ou $1/8$ et marge 0 ou $1/16$. Les LP sont résolus par énumération rationnelle des sommets en dimension augmentée. Z3 contrôle directement le réseau, avec élimination des quantificateurs pour l’existence à tout $t>r$ dans la plage demandée. Un premier essai générique a renvoyé `unknown` sur une formule quantifiée. La tactique explicite `simplify → qe → smt` a ensuite permis d’achever les **378 requêtes**. 51 minima atteints, 35 infimums non atteints, 34 ensembles vides. Ces chiffres portent sur le modèle de marge déclaré.

**Cas dirigés.** Les tests reproduisent B1, B3, B4, un changement d’activation près de zéro, le sous-dépassement hors contrat, l’inclusion stricte du losange, le comptage combinatoire de I1 et huit contrôles locaux de multiplicateurs. Le comptage ne résout pas 65 281 LP. Un premier test exigeait à tort que toutes les pentes des chemins réduits au singleton soient nulles. Il a échoué. Le test corrigé vérifie que les valeurs coïncident sur la cellule et que les pentes ambiantes comprennent bien −1, 0 et 1.

**Portée.** Le banc calcule les sommets par intersections rationnelles, sans cddlib. L’oracle SMT partage les coefficients et la requête mais recalcule les sorties avec des `ite`. Les deux essais utilisent des données synthétiques. Aucun MILP, PyTorch, GPU, FMA, modèle quantifié, logarithme de plateforme, vérificateur complet de fichiers ni audit de dépôt n’a été exécuté. Les campagnes v4.3 de largeur 8 et dimension 4 restent à faire. Les résultats mesurent ce banc et ne certifient aucun logiciel tiers.

**Reproductibilité vérifiée.** Après extraction de l’archive, les trois scripts ont été relancés. Leurs sorties JSON coïncidaient octet pour octet avec les résultats livrés dans le même environnement. La comparaison interplateforme reste à faire.

**Suite du dossier** — La fiche autonome *MicroTrop v4.4* contient le journal correctif, les phases, les annexes A à D et le plan de réfutation sur une semaine.

