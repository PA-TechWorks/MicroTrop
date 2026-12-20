# MicroTrop

MicroTrop calcule la variation maximale de la sortie d’un petit réseau ReLU autour d’une entrée de référence. Le calcul se fait en arithmétique rationnelle sur un polytope. Chaque résultat s’accompagne d’un certificat qu’on peut vérifier sans solveur.

[Exemples](examples/) · [Format MT1](docs/MT1.md) · [Résultats expérimentaux](docs/MicroTrop-controle-croise.md) · [Licence MIT](LICENSE)

## Vérifier un certificat

Depuis la racine du dépôt, avec Python 3.12 et sa bibliothèque standard, lancez la commande suivante.

```sh
python3 -I -S verifier/check.py examples/farkas.json examples/farkas.proof.json
```

Cet exemple étudie le réseau à deux neurones cachés

$$
f(x)=\max(0,x-1/2)-2\max(0,x+1/2)+1,\qquad -1\le x\le 1.
$$

Au point de référence $x_0=0$, la sortie vaut 0. Le minimum $-3/2$ est atteint en $x=1$ et le maximum $1$ en $x=-1/2$. La variation maximale vaut donc **3/2**. Le [rapport complet](examples/farkas.report.json) donne aussi les témoins et le nombre de branches écartées.

Que se passe-t-il si on impose une variation maximale de 1 au même réseau ?

```sh
python3 -I -S verifier/check.py examples/refutation.json examples/refutation.proof.json
```

Le point $x=1$ suffit à réfuter la borne. Le lecteur renvoie `RÉFUTATION SUR P`. Un code de sortie 0 signifie que la preuve a été acceptée. Consultez le champ `verdict` pour connaître la conclusion.

| Verdict | Interprétation |
|---|---|
| `CERTIFIÉ sous H_P` | La propriété est établie sur le polytope $P$. Une garantie universelle vaut pour les perturbations admissibles si elles appartiennent toutes à $P$. |
| `RÉFUTATION SUR P` | Un témoin dans $P$ contredit la propriété. Sa réalisabilité dans le système étudié reste à vérifier. |
| `INCONCLUSIVE` | La vérification n’a pas abouti. |
| `HORS_DOMAINE` | L’entrée dépasse le domaine admis par le modèle. |

Les deux derniers verdicts donnent le code 2. Pour tester un refus, associez volontairement une instance au certificat d’un autre réseau.

```sh
python3 -I -S verifier/check.py examples/annulation.json examples/farkas.proof.json
```

## Produire une preuve

Préparez une [instance MT1](docs/MT1.md) et choisissez un nom de sortie libre. Conservez votre instance de référence séparément du certificat.

```sh
python3 -I -S src/produce.py examples/segment.json ma-preuve.json
python3 -I -S verifier/check.py examples/segment.json ma-preuve.json
```

Le producteur découpe le domaine selon le signe des préactivations. Sur chaque cellule, la sortie est affine. Des témoins et des multiplicateurs duaux établissent les extrema. Les certificats de Farkas justifient les branches vides.

L’option `--local` exploite les contraintes de la cellule courante pour éviter des découpages. Sur [un réseau à neurones répétés](examples/repetitions.json), elle ramène l’arbre de 130 569 à 33 nœuds. Sans cette option, l’exemple dépasse le budget par défaut de 100 000 nœuds.

```sh
python3 -I -S src/produce.py --local examples/repetitions.json preuve-locale.json
python3 -I -S verifier/check.py examples/repetitions.json preuve-locale.json
```

## Domaine de validité

Le profil MT1 traite les poids et biais binaires32 ou binaires64 finis comme des rationnels exacts. La garantie porte sur le réseau réel idéal. Les arrondis d’une exécution sur processeur ou GPU, la quantification et le prétraitement restent hors du certificat.

- **Réseau** — 1 à 4 entrées, jusqu’à 2 couches cachées ReLU, 8 neurones par couche au maximum et 1 à 8 sorties affines.
- **Domaine** — une boîte rationnelle fermée, éventuellement dégénérée, et jusqu’à 16 contraintes affines supplémentaires. La boîte doit être incluse dans le domaine déclaré.
- **Requêtes** — `EXACT` pour les extrema, `BOUND` pour une limite de variation, `THRESHOLD` pour une décision scalaire au-dessus d’un seuil strict.

Pour les deux dernières requêtes, une propagation d’intervalles peut suffire. Le champ `variation_kind` distingue alors une majoration d’un maximum atteint.

## Comparer les lecteurs

Le lecteur Python vérifie les identités affines coefficient par coefficient. Le lecteur JavaScript utilise des rationnels construits avec `BigInt` et contrôle la saturation des contraintes au témoin. Le superviseur exige deux rapports identiques.

```sh
node cross/frame.mjs examples/repetitions.json examples/repetitions.local.proof.json
python3 -I -S cross/consensus.py examples/farkas.json examples/farkas.proof.json
```

Les deux lecteurs donnent les mêmes rapports sur les [3 000 certificats synthétiques](results/cross/crosscheck.json) du dépôt. Le [rapport de contrôle croisé](docs/MicroTrop-controle-croise.md) décrit les tests de falsification et les limites de cette comparaison.

## Reproduire les expériences

Les essais ont été exécutés sous Linux x86-64 avec Python 3.12.16 et Node.js v24.24.0. Les deux premières commandes ci-dessous utilisent uniquement Python. La troisième ajoute le lecteur JavaScript, sans paquet npm.

```sh
python3 -I -S reproduce.py --integrity
python3 -m unittest -v tests.test_core
python3 -I -S cross/reproduce.py ../controle-simple
```

Le premier script vérifie les empreintes des fichiers puis rejoue les certificats. Les tests couvrent notamment les 2 187 configurations d’une famille de réseaux à une entrée. Pour les expériences suivantes, choisissez des dossiers de sortie qui n’existent pas encore.

| Expérience | Commande | Dépendances |
|---|---|---|
| Contrôle croisé, formules symboliques et stress | `python3 -I -S cross/reproduce.py ../controle-complet --logic --stress` | Python, Node.js, libz3 4.13.3.0 |
| Campagne initiale, entraînement, SMT, MILP et arrondis | `python3 reproduce.py --full ../nouvelle-campagne` | [Environnement](results/environment.json), [paquets](validation/requirements.txt) et libz3 |

Si nécessaire, indiquez le chemin de la bibliothèque native dans `Z3_LIB`. Les scripts individuels de `cross/` peuvent réécrire les mesures de référence. Le pilote `cross/reproduce.py` utilise un répertoire neuf.

## Documents de recherche

- [Spécification v4.4.1](docs/MicroTrop-v4.4.1.md) et [règles du certificat MT1-P](docs/MT1.md)
- [Évaluation du prototype et comparaison avec la littérature](docs/MicroTrop-reevaluation.md)
- [Relecture de la v4.3](docs/historique/Relecture-MicroTrop-v4.3.md) et [premier banc d’essai](baseline/)

## Licence et citation

MicroTrop est distribué sous [licence MIT](LICENSE). Conservez l’avis de copyright et le texte de la licence dans les copies ou parties substantielles du logiciel. Les [dépendances externes](THIRD_PARTY_NOTICES.md) conservent leurs licences respectives.

Si vous utilisez MicroTrop dans un projet ou une publication, merci de citer **PA-TechWorks** et d’indiquer la version utilisée. Cette citation est facultative. Vous pouvez reprendre la référence ci-dessous ou utiliser [CITATION.cff](CITATION.cff).

> PA-TechWorks (2026). *MicroTrop* (version 1.1). https://github.com/PA-TechWorks/MicroTrop
