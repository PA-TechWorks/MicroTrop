# MicroTrop

**Vérification exacte de la robustesse locale des petits réseaux ReLU** · Prototype MT1, révision logicielle 1.1

Projet de recherche non qualifié. Ce dépôt vérifie des propriétés de petits MLP ReLU **dans le modèle réel idéal** à paramètres binaires exacts. L’entrée est un polytope rationnel fermé. Le périmètre couvre des données synthétiques exclusivement. Aucun résultat de ce programme n’atteste une exécution PyTorch, un pilote GPU ou un modèle quantifié.

## Contrôle croisé sans solveur

La [fiche v4.4.1](docs/MicroTrop-v4.4.1.md) fixe le projet. Le [contrat MT1](docs/MT1.md) décrit le sous-profil implémenté. Le [rapport du contrôle croisé](docs/MicroTrop-controle-croise.md) documente les corrections, les tests et leurs limites. La [réévaluation précédente](docs/MicroTrop-reevaluation.md) contient le banc initial, les mesures et la littérature. La [première relecture](docs/historique/Relecture-MicroTrop-v4.3.md) porte sur la fiche v4.3.

Le format MT1-P reste identique. Pour deux lectures sur les mêmes octets, installer Python et Node.js. Versions testées sous Linux x86-64, Python 3.12.16 et Node.js v24.24.0. Aucun paquet npm n'est nécessaire.

```sh
python3 -I -S cross/consensus.py examples/farkas.json examples/farkas.proof.json
python3 -I -S cross/consensus.py examples/refutation.json examples/refutation.proof.json
node cross/frame.mjs examples/repetitions.json examples/repetitions.local.proof.json
```

Le premier résultat doit donner les extrema exacts. Le deuxième est une réfutation sur le polytope. La troisième commande utilise uniquement le lecteur JavaScript. Le superviseur exige deux rapports identiques pour admettre une preuve. Le lecteur Python reste disponible seul.

Pour refaire les nouvelles expériences, choisir l'une de ces commandes et un dossier neuf. La seconde ajoute les lemmes symboliques avec la bibliothèque native Z3 4.13.3.0 et le test de stress au budget relevé. La variable facultative `Z3_LIB` désigne la bibliothèque. Les scripts unitaires de `cross/` sont des outils de laboratoire qui réécrivent leurs résultats par défaut. Utiliser le pilote ci-dessous pour préserver les fichiers fournis.

```sh
python3 -I -S cross/reproduce.py ../controle-simple
python3 -I -S cross/reproduce.py ../controle-complet --logic --stress
```

## Démarrage avec Python seul

À la racine du dossier extrait, avec Python standard. Version testée 3.12.16 sous Linux x86-64. Les commandes de référence emploient `python3`.

```sh
python3 -I -S verifier/check.py examples/farkas.json examples/farkas.proof.json
python3 -I -S verifier/check.py examples/filtre.json examples/filtre.proof.json
python3 -I -S verifier/check.py examples/refutation.json examples/refutation.proof.json
```

Le premier exemple doit donner $[-3/2,1]$ et une variation exacte $3/2$. Le deuxième donne une majoration par intervalles égale à 1. Le troisième prouve le dépassement sur le polytope. Un code de sortie 0 indique une preuve acceptée. Lire le champ `verdict` pour distinguer certification et réfutation. Un code 2 signale un refus. Le fichier d’instance est un argument indépendant de la preuve. Pour une nouvelle analyse, il doit être fourni par le demandeur de la vérification.

Test négatif volontaire, le vérificateur doit retourner `INCONCLUSIVE` et sortir avec le code 2.

```sh
python3 -I -S verifier/check.py examples/annulation.json examples/farkas.proof.json
```

Produire de nouvelles preuves vers des noms qui n’existent pas encore. Le producteur refuse d’écraser un fichier existant. Il n’émet aucun verdict positif.

```sh
python3 -I -S src/produce.py examples/segment.json ma-preuve.json
python3 -I -S verifier/check.py examples/segment.json ma-preuve.json
python3 -I -S src/produce.py --local examples/repetitions.json preuve-locale.json
python3 -I -S verifier/check.py examples/repetitions.json preuve-locale.json
```

Le mode `--local` justifie certains signes sur la cellule courante, en plus du pré-test de boîte. La version sans cette option fournit la comparaison avec séparation fermée. Sur l’exemple `repetitions`, la limite par défaut de 100 000 nœuds est délibérément insuffisante sans l’option. Le banc de stress fixe explicitement une limite supérieure pour les deux programmes.

## Contrôle des expériences

```sh
python3 -I -S reproduce.py --integrity
python3 -m unittest -v tests.test_core
python3 -m validation.summary
```

La première commande contrôle les sommes de fichiers puis rejoue, dans trois processus Python isolés, deux séries de 1 000 preuves sur les mêmes réseaux et 1 000 preuves de décision sur le même modèle entraîné. Les sommes de contrôle facilitent la détection d’erreurs de copie. Elles supposent un manifeste de référence digne de confiance.

La suite standard comprend des tests ciblés, un balayage exhaustif de 2 187 configurations d’un réseau 1D et 1 000 falsifications de la variation annoncée. Elle recrée des preuves et implique donc le producteur. Le lecteur isolé, lui, n’utilise aucun module de production. Une campagne plus longue inclut les comparateurs externes.

## Recalcul des expériences initiales

Employer les versions de `results/environment.json` et `validation/requirements.txt` ainsi que libz3 native 4.13.3.0. Si nécessaire, définir `Z3_LIB` vers la bibliothèque dynamique locale. Toutes les dépendances expérimentales doivent déjà être installées. L’exécution ne requiert ni téléchargement ni clé. Les données synthétiques sont générées localement.

```sh
python3 reproduce.py --full ../nouvelle-campagne
```

La commande crée un nouveau dossier et refuse un chemin existant. Elle relance le banc antérieur, les oracles, le contrôle d’arrondi, l’étude synthétique, les tests et la vérification des preuves. Les temps et les compteurs expérimentaux ne font pas partie des théorèmes. L’entraînement et les solveurs externes peuvent varier d’une version ou d’une machine à l’autre. En cas de divergence, conserver la campagne et comparer les instances exportées. Ne pas modifier le résultat de référence pour faire réussir le test.

## Périmètre du profil

- Une à trois couches affines denses, ReLU entre couches, une à quatre entrées, une à huit sorties et au plus huit lignes par couche. Les poids et biais sont des mots IEEE binaires32 ou binaires64 finis décrits en hexadécimal. Un seul format par instance.
- Boîte rationnelle, éventuellement dégénérée, augmentée d’au plus seize contraintes affines. Le sous-profil impose que la boîte déclarée soit elle-même incluse dans le domaine. Un polytope inclus dans le domaine peut toujours être présenté avec cette boîte après preuve de l’équivalence de la représentation.
- Requêtes `EXACT`, `BOUND` et `THRESHOLD`. Centre $f(x_0)$ dans le modèle idéal. Les nombres binaires sont décodés rationnellement. Les certificats d’optimum couvrent tous les extrema à la fois. Les certificats d’intervalles suffisent seulement à certaines bornes et décisions.
- La condition **H_P** signifie que toutes les perturbations admissibles sont contenues dans le polytope annoncé. L’appartenance d’un témoin à ce polytope ne suffit pas à prouver sa réalisabilité dans un système extérieur.
- Récurrence flottante, logarithme et rayon font l’objet de bancs numériques ou algébriques distincts. Aucune preuve MT1 ne couvre ces extensions. Une requête inconnue est refusée.

## Organisation

| Dossier | Contenu |
|---|---|
| `src/` | Production de l’arbre et des preuves par découpage exact |
| `verifier/` | Lecteur indépendant et rejeu par lots, bibliothèque standard |
| `cross/` | Lecteur JavaScript, superviseur, comparaisons, réfutations et tests symboliques |
| `results/cross/` | Rapports de la révision 1.1, résultats par preuve, formules SMT et contre-exemples |
| `examples/` | Instances synthétiques, certificats et comptes rendus |
| `tests/` | Contrôles d’acceptation, de rejet et de budget |
| `validation/` | Campagne indépendante SMT et MILP, mesures, démonstration synthétique |
| `baseline/` | Premier banc Fraction/Z3, conservé pour comparaison et réexécution |
| `results/` | Données agrégées, résultats par instance, fichiers attendus et preuves JSONL |
| `docs/` | Spécification, rapport scientifique, règles du format et limites de diffusion |

**Statut de diffusion.** Aucun choix de licence n’a été fait au nom du porteur du projet. Les dépendances externes de validation ne sont pas redistribuées. Voir le relevé de provenance.
