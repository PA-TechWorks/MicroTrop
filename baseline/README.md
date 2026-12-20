# MicroTrop — Banc de réfutation synthétique

Ce dossier reproduit les calculs de la revue v4.3 et certains contrôles de la spécification v4.4. Il ne contient pas une implémentation du vérificateur de certificats. Les seules données sont générées par les scripts. Les fichiers JSON livrés sont les résultats attendus de la campagne décrite.

## Environnement constaté

Python 3.12.16, NumPy 2.3.5 et bibliothèque native Z3 4.13.3.0. Python charge la bibliothèque partagée avec `ctypes`. Aucun module Python `z3` n’est requis. Il faut une installation de libz3 exposant `Z3_eval_smtlib2_string`. Si sa détection échoue, fournir le chemin absolu de la bibliothèque dans la variable d’environnement `Z3_LIB`. Les commandes n’installent rien et n’envoient aucune donnée. Ne pas utiliser `python -O`.

## Rejeu

Après extraction, ouvrir un terminal dans ce dossier. Sur un système de type Unix avec les dépendances disponibles, exécuter les contrôles suivants.

```sh
python3 audit.py > obtenu.json
diff -u resultats.json obtenu.json
python3 cas_limites.py > obtenu_limites.json
diff -u cas_limites.json obtenu_limites.json
python3 rayon.py > obtenu_rayon.json
diff -u rayon.json obtenu_rayon.json
```

Toute assertion interrompue, erreur de chargement, limite de temps ou réponse `unknown` invalide le rejeu correspondant. Une différence de versions peut aussi modifier les métadonnées. Préférer le même environnement. Pour une vérification courte de l’installation, `python3 audit.py 12` exécute seulement les douze premiers réseaux. Les résultats agrégés de cette commande diffèrent du fichier complet.

## Méthodes et limites

- `audit.py` emploie la bibliothèque standard `Fraction` pour les formes affines, les sommets et les comparaisons. Une cellule est bornée dès la racine. Après une coupure, chaque nouveau sommet est un ancien sommet conservé ou l’intersection du nouvel hyperplan avec des contraintes précédentes de rang suffisant. Les chemins fermés peuvent se recouvrir. Le solveur Z3 reçoit uniquement le réseau et les contraintes de départ ainsi que les valeurs à vérifier, dans un autre encodage. Il ne génère ni sommets ni bornes. Le décompte des sommets inclut les réutilisations sur plusieurs feuilles.
- Le tirage des réseaux et des points suit la graine 440319, 1 440 instances, biais parfois forcés à zéro. Chaque valeur binaire testée est reconvertie exactement en rationnel. Les flottants NumPy ne servent qu’à générer et éprouver les profils binaire32 et binaire64 séquentiels, sans FMA. Le contrôle par couche est fait après l’activation ou après l’affine finale. Les bornes d’intervalles partent de la boîte de génération, qui peut être plus large que le polytope.
- `cas_limites.py` vérifie des cas de référence mal centrée, seuil strict, sous-dépassement hors contrat, perte de corrélation, somme de Minkowski et identités locales de preuve. Le nombre de chemins de l’exemple de largeur 8 est un dénombrement combinatoire. Aucun vérificateur de fichier complet n’est testé.
- `rayon.py` utilise la graine 4407 et 120 réseaux scalaires à deux ReLU. Il résout les LP par sommets, puis vérifie la propriété paramétrée dans Z3 par élimination des quantificateurs. Une première tentative sans cette tactique explicite avait donné une réponse `unknown` sur une requête quantifiée. Le script livré utilise la tactique concluante. Le bruit est une boîte fixe et la marge représente une erreur abstraite, sans garantie de réalisation matérielle.
- Les contrôles polytopiques partagent les mêmes données d’instance. Les oracles ont des modes de calcul différents. Cette redondance ne remplace ni preuve d’un programme, ni contrôle indépendant d’un déploiement.

La note brute `premiere_lecture.txt` conserve les objections formulées avant l’ouverture du journal de la v4.3. Elle a le statut de notes de travail. Les formulations précises et les conclusions sont celles de la revue.

