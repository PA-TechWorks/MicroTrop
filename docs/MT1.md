# MT1 — Contrat du démonstrateur et preuve de correction des règles

Le lecteur `verifier/check.py` ne dépend que de Python standard. Les objets traités sont finis et l’énoncé porte sur le réseau exporté, avec les paramètres vus comme rationnels exacts. Cette note donne une preuve mathématique des règles. La correspondance exhaustive entre cette preuve et les instructions de la machine Python reste à formaliser.

## 1. Instance

Les deux fichiers sont des objets JSON ASCII canoniques, non indentés, clés triées, sans espaces hors chaînes, sans retour final. Le canon de référence est `json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(',', ':')).encode('ascii')`. Toute différence après relecture, y compris les clés répétées, est rejetée. Les lignes JSONL du banc ajoutent exactement un séparateur LF que le lecteur de lots retire.

Un rationnel est une paire de chaînes d’entiers décimaux réduite. L’écriture de zéro est `["0","1"]`. Dénominateur strictement positif, pas de signe plus ni zéros non significatifs, limite de 2 048 caractères par entier de cette représentation. Les indices entiers JSON ont six caractères au plus. Les types ne sont pas convertis implicitement en nombres réels.

| Champ | Convention |
|---|---|
| `format`, `model` | `MT1` et `REAL_RELU` |
| `bits` | Entier 32 ou 64 pour tous les paramètres |
| `layers` | Liste de matrices, une ligne par neurone, biais après les poids. Chaque mot est en hexadécimal minuscule, bit de signe en tête, 8 ou 16 caractères. La dernière couche est affine sans ReLU. |
| `D`, `box` | Une paire de rationnels par coordonnée, intervalles fermés |
| `x0` | Point rationnel dans la boîte et les contraintes supplémentaires |
| `extra` | Formes affines $r_i(x)=u_i^\top x+c_i\ge0$, tableau de $d+1$ rationnels par forme |
| `query` | `["EXACT"]`, `["BOUND",R]` avec $R\ge0$, ou `["THRESHOLD",t]` pour une seule sortie. La décision positive est strictement supérieure à $t$. |

Chaque variable d’entrée est libre dans les inégalités. La boîte donne, pour chaque axe dans l’ordre, les lignes $x_i-l_i\ge0$ et $u_i-x_i\ge0$. Les lignes supplémentaires suivent. L’instance doit être externe à la preuve. L’égalité canonique intégrale, puis la cohérence de l’empreinte SHA-256 sont vérifiées. L’empreinte ne prouve ni l’origine des paramètres ni la représentativité de l’instance.

## 2. Preuve

L’objet `MT1-P` a exactement six champs. `schema` vaut `MT1-P`, `instance` réplique l’attendu, `sha256` désigne les octets de l’instance, `tree` contient l’arbre. `bounds` contient les paires par sortie. `variation` indique la valeur $S$ ou une majoration $U$ selon l’arbre.

Un vecteur creux a la forme d’une liste de paires `[indice, rationnel]` par indice strictement croissant à partir de zéro, coefficients strictement positifs, zéros omis. Les références portent uniquement sur les lignes déjà présentes dans le chemin courant. Une nouvelle ligne n’est ajoutée que lors d’un nœud `S`.

| Code | Données après le code | Règle |
|---|---|---|
| `I` | Aucune | Seulement à la racine pour une requête de borne ou seuil tranchée par intervalles. |
| `+`, `-` | Un enfant | Le signe de la prochaine préactivation est établi sur la boîte initiale. À zéro les deux choix coïncident. |
| `A`, `Z` | Un vecteur creux et un enfant | Implication locale de $z\ge0$ ou $-z\ge0$ respectivement. Aucune ligne ajoutée. |
| `S` | Deux enfants ordonnés | D’abord $z\ge0$, puis $-z\ge0$, avec activation $z$ ou 0. |
| `X` | Un vecteur creux | Incompatibilité démontrée par Farkas sur les lignes locales. |
| `L` | Une liste par sortie de deux preuves ordonnées minimum et maximum | Chaque preuve est un couple point rationnel, vecteur creux. Les côtés sont prouvés et atteints. |

Le lecteur reconstitue la forme de chaque neurone dans l’ordre couche–indice. Les unités d’une même couche accèdent aux mêmes entrées de couche. Le lecteur ne prend jamais une forme de sortie fournie par le producteur pour une donnée de confiance.

## 3. Soundness par induction

Toute ligne courante $r_i(x)$ est positive ou nulle sur le chemin. Toute combinaison $g=\sum_i\lambda_i r_i$, $\lambda_i\ge0$, est donc positive ou nulle.

- Pour `X`, $g$ a une pente nulle et une constante strictement négative. Aucun point n’est compatible.
- Pour `A` et `Z`, la forme visée $v$ est $z$ ou $-z$. Les pentes de $v$ et $g$ doivent coïncider et la constante de $v$ doit être au moins celle de $g$. Alors $v(x)=g(x)+\beta$ avec $\beta\ge0$. Le sous-arbre reste valide sur **toute** la cellule. À $v=0$, les deux formules d’activation sont égales. Omettre l’autre choix ne supprime aucun point de calcul.
- Pour `L`, soit $w$ un point vérifié sur toutes les lignes. Le lecteur exige $g(x)=y(x)-y(w)$ pour le minimum ou $g(x)=y(w)-y(x)$ pour le maximum, identité coefficient par coefficient. Il réévalue également $f(w)$ dans le graphe original. Le témoin et la borne suffisent à l’optimalité, même en dimension relative inférieure.
- Les scissions `S` recouvrent le parent et les raccourcis préservent toutes ses valeurs. Par induction sur l’arbre, toute entrée de la racine est traitée au moins une fois. Le lecteur impose au moins une feuille non vide, puisque $x_0$ est faisable. La racine compacte assure l’existence des extrema et les témoins donnent l’atteinte. L’agrégation des deux côtés pour toutes les sorties donne exactement la variation maximale autour de $f(x_0)$.
- Pour `I`, chaque affine est encadrée par addition des minima et maxima de ses termes puis, sauf à la dernière couche, par monotonie de ReLU. Les dépendances peuvent être perdues. Le lecteur refuse de conclure à partir d’une enveloppe ambiguë, refuse une réfutation par simple majoration et refuse `I` pour `EXACT`.

Un verdict **CERTIFIÉ sous H_P** établit la conclusion mathématique sur la racine. Son extension à un ensemble admissible inclus concerne les garanties universelles. L’égalité de son optimum avec l’optimum sur un sous-ensemble admissible plus petit ne suit pas de cette inclusion.

## 4. Production exacte

Au départ, énumérer les coins distincts de la boîte avec les lignes actives, puis couper par les lignes supplémentaires et les signes. Les points sont homogènes entiers normalisés, dernière coordonnée positive. Pour une nouvelle inégalité, conserver les anciens sommets satisfaisants et ajouter les intersections avec les arêtes traversées. Pour deux sommets distincts, l’intersection des égalités actives communes est la face minimale qui les contient. L’intérieur du segment est strict sur toute autre ligne. La dimension de cette face est donc $d$ moins le rang des normales communes. Le rang $d-1$ caractérise une arête, même en présence d’égalités de la racine. Un nouveau sommet qui n’est pas ancien appartient à l’intérieur relatif d’une face de dimension un, une seule nouvelle égalité ne pouvant retirer plus d’une dimension.

Pour un objectif affine minimisé, prendre un sommet optimal puis chercher une base active qui exprime sa pente comme combinaison conique de normales entrantes. La dualité forte et la complémentarité donnent une telle combinaison. Un support minimal est libre, car une dépendance permet de supprimer un coefficient en gardant les autres positifs ou nuls. Compléter le support par des normales actives de coefficient nul jusqu’au rang $d$ est possible à un sommet. Le producteur énumère ces bases. Une pente nulle n’a besoin d’aucun multiplicateur.

Pour une branche $r\ge0$ impossible, minimiser $-r$ chez son parent, de valeur $a>0$. L’identité $-r-a=\sum\lambda_i r_i$ entraîne $r+\sum\lambda_i r_i=-a$. Diviser par $a$ produit un certificat de constante $-1$. L’absence d’un multiplicateur ou une contradiction interne interrompt la tâche. Le lecteur n’a besoin ni de l’énumération des arêtes ni du calcul des bases.

## 5. Comparaison exacte des conventions

Une ligne MT1 $r_i=u_i^\top x+c_i\ge0$ s’écrit $A_i x\le b_i$ avec $A_i=-u_i^\top$ et $b_i=c_i$. Un `X` est alors exactement le prédicat de la définition 4.1 de [Gokavarapu, v2](https://arxiv.org/abs/2512.24339v2). Pour le majorant $a^\top x+c\le U$, le vecteur satisfait $A^\top\mu=a$ et $b^\top\mu=U-c$. C’est la définition 4.2 avec égalité, accompagnée du témoin primal. Le minimum utilise $-a$. Les règles de signe locales sont des implications de même nature.

L’exemple `farkas` calcule $y=\max(0,x-1/2)-2\max(0,x+1/2)+1$ sur $[-1,1]$. Dans la branche première unité active et seconde inactive, additionner $-x\le-1/2$ et $x\le-1/2$ donne $0\le-1$. Dans les trois autres branches, on obtient $-x-1/2$, $-2x$ et $1$. Les valeurs globales sont $-3/2$ en 1 et 1 en $-1/2$. Cela établit aussi UNSAT pour $y>1$ et $y<-3/2$. Dans une représentation SMT à variables internes, les substitutions affines utilisées ici devraient être justifiées avec les équations et les bornes du système de départ. C’est une correspondance logique avec les explications de bornes de [Marabou](https://link.springer.com/chapter/10.1007/978-3-031-65630-9_13). Aucun import ou export de format de solveur n’est revendiqué.

## 6. Limites opérationnelles

Les valeurs usuelles sont 100 000 nœuds, 120 secondes, 262 144 octets d’instance et 16 777 216 octets de preuve. Les budgets temporels sont coopératifs. Le lecteur borne la lecture binaire avant décodage. La construction de l’arbre et sa sérialisation en mémoire précèdent le contrôle final de taille chez le producteur. Il n’existe pas ici de plafond dur du RSS ni de garantie contre un processus tué par le système. Un superviseur doit traiter signal, plantage, absence de fichier ou interruption comme INCONCLUSIVE. Seule une réponse complète et acceptée sur la bonne instance autorise la conclusion. Le producteur écrit un nouveau fichier par lien atomique dans le même répertoire.

Une exception du lecteur conduit au refus. Les contrôles essentiels sont des appels explicites, actifs sous `python -O`. Les assertions sont conservées dans les bancs de validation qui doivent fonctionner sans mode optimisé. Le corpus ne donne aucune autorisation de traiter comme sûr un fichier externe hostile d’une taille arbitraire. Aucune preuve de correction du parseur, du langage Python ou du système d’exploitation n’est fournie.

## 7. Révision logicielle 1.1

La grammaire MT1-P ne change pas. Le producteur vérifie la taille des rationnels avant de publier une preuve. Une entrée conforme n'implique pas que les extrema ou les témoins soient représentables dans le budget de sortie. La limite de 2 048 caractères porte sur les entiers écrits dans une instance ou un certificat. Le nominal du rapport est une **valeur calculée**, qui peut être plus longue. Le lecteur Python l'affiche exactement par blocs. Les opérations du noyau mathématique restent inchangées.

Le lecteur JavaScript `cross/frame.mjs` représente les affines par leurs valeurs forcées sur un repère de l'espace ambiant. Il contrôle l'égalité des pentes et la saturation des contraintes portant des multiplicateurs strictement positifs. Pour les deux objectifs de chaque sortie il exige la domination des extrema locaux et l'atteinte d'au moins un témoin global. L'équivalence avec le §3 est justifiée dans le [rapport de contrôle croisé](MicroTrop-controle-croise.md). La commande de double lecture `cross/consensus.py` ne laisse passer une conclusion que si les rapports structurés concordent. Les lectures qui échouent ne livrent aucune preuve. Deux refus hors domaine donnent HORS_DOMAINE. Les autres échecs donnent INCONCLUSIVE. Les tests qui utilisent Z3 ou appellent le producteur sont séparés de cette commande.

