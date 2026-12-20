# Dépendances et licences

Le code et la documentation de MicroTrop sont distribués sous [licence MIT](LICENSE). Les outils de validation utilisent des bibliothèques installées séparément. Le dépôt ne contient aucun binaire tiers.

| Composant | Usage | Vérification réalisée |
|---|---|---|
| Python 3.12.16 standard | Lecture et production | Aucune bibliothèque Python tierce requise pour les deux programmes. Voir [conditions Python](https://docs.python.org/3/license.html). |
| Node.js v24.24.0 | Second lecteur et banc de comparaison | Installation séparée, modules natifs uniquement. Aucun binaire Node.js ni paquet npm redistribué. |
| NumPy 2.3.5, SciPy 1.17.0 | Évaluation séquentielle des erreurs, entraînement, interface MILP | Métadonnées locales des paquets portant le classifieur BSD. Examiner aussi les licences des bibliothèques liées si une distribution binaire est envisagée. |
| scikit-learn 1.8.0, joblib 1.5.3, threadpoolctl 3.6.0 | Bases de comparaison sur données simulées | Métadonnées locales BSD-3-Clause. |
| [Z3](https://github.com/Z3Prover/z3/blob/master/LICENSE.txt) 4.13.3.0 et [HiGHS](https://github.com/ERGO-Code/HiGHS) 1.8.0 | Comparaisons et contrôle symbolique de formules hors vérification des certificats | Projets amont sous MIT. Les programmes sont appelés via une bibliothèque locale et via SciPy respectivement. |
| [cddlib](https://github.com/cddlib/cddlib) et [pycddlib](https://pycddlib.readthedocs.io/en/latest/license.html) | Aucun appel, aucune distribution | pycddlib annonce GPL v2 ou ultérieure. Le dépôt cddlib est étiqueté GPL-2.0. Contrôler les notices des versions visées et les conditions du paquet complet avant un ajout ultérieur. |
| PyTorch | Aucune dépendance du prototype | Import d’objet Python et validation d’un exécutable non implémentés. |

Les formats de preuve utilisent des identités mathématiques connues, avec références dans les documents. Le jeu synthétique est créé par les scripts. Les fichiers de la campagne initiale ont été conservés dans le même projet pour réexécution.

Pour distribuer un environnement préinstallé, vérifiez les notices des versions et des bibliothèques natives incluses.
