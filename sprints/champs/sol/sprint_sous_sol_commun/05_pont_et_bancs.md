# 05 — Le pont et les deux bancs (golden INCHANGÉ)
**But** : tout ce que les exigences EX-5, EX-6, EX-7 et EX-8 observent existe dans le pont (EX-8 se juge au sprint `sprint_nourriture_racines`, sur le banc `pied_arbre` livré ici). Le testeur ne lit que lui.

## Le pont (`data/code/tools/simserver/`)
- `plants[].nourriture` : `{"n", "p", "k"}`, part reçue de chaque minéral, 0 à 1 ; `null` si la plante ne demande rien, ou avant le premier tick (la clé existe dès le premier snapshot).
  **Calcul** : la part que la plante RESSENT, celle qui règle sa croissance et la faim dite à l'écran, soit par minéral `min(1, Σ poids × stock / équilibre)`, mycorhize comprise pour P : les trois rapports de `nutrition_plante`.
  Pas « servi / demandé » : il vaut 1,000 pour un pommier adulte même sur une terre vidée [30 semaines, n=3 graines], EX-5 ne pourrait pas bouger.
  Plante en pot : même calcul sur la terre du pot, à ajouter dans `_containers_snapshot` (`serialize.py`), qui écrit ces plantes à part.
- `plants[].parcelles` : liste `[ligne, colonne]` en cellules du monde où la plante puise, hors tuile comprises.
- **Poids** : `parcelles` est lourd. L'émettre seulement si `init` a reçu l'option `sous_sol: true` (lue dans `cmd_init`, `commands.py`, patron `vigueur_infinie`), à documenter dans `version.py`. `nourriture` est émise toujours, arrondie à 3 décimales.
- Une clé `sous_sol` du snapshot, sous la même option : cellules hors tuile, `[ligne, colonne, type]` (allée, forêt, rivière…), pour la vue du tronçon 06.
- `serialize.py` a déjà 369 lignes de code : écrire tout cela dans un fichier neuf à côté (patron `accroche_pont.py`).
- Version du pont incrémentée ; les tests qui la citent en dur sont à jour (`tests/simserver/emission.py`, `delta.py`, `voix.py`, `structures.py`, `conteneurs.py`).

## Les bancs (`data/code/bancs/`, registre `BANCS` dans `__init__.py`, outils dans `base.py`)
Une fabrique de `BANCS` ne reçoit AUCUN argument. Ce qui dépend de la graine de monde, les pots (`game_state["containers"]`, patron `ombre_mur.py`) et l'arrêt des herbes sauvages (`game_state["feral_off"] = True`)
se posent dans `BANC_POST_INIT[nom](game_state, player)`. Semaine d'ouverture : `BANC_WEEK_DEPART`. Origines des tuiles : multiples de 50 cm.
- **`allee`** : deux tuiles séparées par une allée d'une cellule, et la maison. Un pommier adulte à moins de 50 cm du bord, terre pauvre chez lui ; un second pommier identique, loin de tout, en témoin ; une plante en pot ;
  deux plantes le long du mur. L'apport d'en face se fait par les gestes du pont, pas par une variante.
  - Le geste est `epandre`. Il prend le tas d'une structure de la tuile VISÉE, et le compost n'apporte que de l'AZOTE (ni P ni K). Donc terre du pommier pauvre en azote seul, P et K à l'équilibre : c'est « le nutriment qui manque ».
    Un `Structure(kind="bac", compost_mur=…)` bien plein, première structure de la tuile d'en face, et un autre sur la tuile qui touche le pot (EX-6). Patron : `gestes_lisibles.py`.
    Sans quantité donnée, `epandre` vide tout le tas. Vérifier que le geste est ouvert au joueur sur ce banc (`sim/actions/deblocage.py`).
  - Le pot est de genre `pot`, fermé : un bac à fond ouvert descend dans la tuile. Loin de la couronne du pommier, sa plante déjà à un stade qui se nourrit.
- **`pied_arbre`** : un pommier adulte, 60 graines de plantain semées à moins de 1,5 m, 60 autres en terre libre sur la même tuile ou sa jumelle, même terre. Sans herbes sauvages. Ouvert au printemps.
  - Une seule graine lève par parcelle et par semaine : étaler les 60 graines, de la même façon des deux côtés.
  - **Pour EX-8** : le banc tient 30 semaines, jusqu'en octobre, et on y compte les vivantes sous l'arbre et en terre libre par leur position. L'espèce s'appelle « Plantain lancéolé » au pont (classe `PlantainLanceole`).
Chaque banc reçoit la graine de monde (`init seed`), sa catégorie, et une phrase d'usage dans son en-tête. Fichiers sous 300 lignes.

## Preuve
Golden inchangé. `test_sim_server` vert. Un test par banc : il s'ouvre, tourne dix semaines (`pied_arbre` : trente), ce qu'il promet est là. Jouer soi-même EX-5, EX-6 et EX-7 par le pont et noter les chiffres dans `00_etat.md`,
sans rien écrire dans `epic_sous_sol/verif/`.
Si EX-5 n'atteint pas 5 %, le dire avec la mesure : l'essai n'avait mesuré que 1 à 2 % de sucres en plus en BONNE terre ; ici la terre du pommier est pauvre.
