# 05 — Le pont et les deux bancs (golden INCHANGÉ)
**But** : tout ce que les exigences EX-5, EX-6 et EX-7 observent existe dans le pont. Le testeur ne lit que lui.

## Le pont (`data/code/tools/simserver/`)
- `plants[].nourriture` : `{"n", "p", "k"}`, part reçue de chaque minéral, 0 à 1 (servi / demandé dans la semaine) ; `null` si la plante ne demande rien. Aussi pour une plante en pot.
- `plants[].parcelles` : liste `[ligne, colonne]` en cellules du monde où la plante puise, hors tuile comprises.
- **Poids** : `parcelles` est lourd. L'émettre seulement si `init` a reçu l'option `sous_sol: true`, à documenter dans `version.py`. `nourriture` est émise toujours, arrondie à 3 décimales.
- Une clé `sous_sol` du snapshot, sous la même option : cellules hors tuile, `[ligne, colonne, type]` (allée, forêt, rivière…), pour la vue du tronçon 06.
- Version du pont incrémentée ; les tests qui la citent en dur sont à jour (`tests/simserver/emission.py`, `delta.py`, `voix.py`).

## Les bancs (`data/code/bancs/`, registre `BANCS` dans `__init__.py`, outils dans `base.py`)
- **`allee`** : deux tuiles séparées par une allée d'une cellule, et la maison. Un pommier adulte à moins de 50 cm du bord, terre pauvre chez lui ; un second pommier identique, loin de tout, en témoin ; une plante en pot ;
  deux plantes le long du mur. L'apport d'en face se fait par les gestes du pont, pas par une variante.
- **`pied_arbre`** : un pommier adulte, 60 graines de plantain semées à moins de 1,5 m, 60 autres en terre libre sur la même tuile ou sa jumelle, même terre. Sans herbes sauvages. Ouvert au printemps.
Chaque banc reçoit la graine de monde (`init seed`), sa catégorie, et une phrase d'usage dans son en-tête. Fichiers sous 300 lignes.

## Preuve
Golden inchangé. `test_sim_server` vert. Un test par banc : il s'ouvre, tourne dix semaines, ce qu'il promet est là. Jouer soi-même EX-5, EX-6 et EX-7 par le pont et noter les chiffres dans `00_etat.md`,
sans rien écrire dans `epic_sous_sol/verif/`.
Si EX-5 n'atteint pas 5 %, le dire avec la mesure : l'essai n'avait mesuré que 1 à 2 % de sucres en plus en BONNE terre ; ici la terre du pommier est pauvre.
