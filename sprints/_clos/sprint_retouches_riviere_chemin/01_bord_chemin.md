# ① Bord du chemin : jamais côté falaise (Python)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_retouches_riviere_chemin.md` §3.

## Objectif
Le chemin de lisière (et la boîte aux lettres à son bout) ne part **jamais** d'un côté dont le secteur de
ceinture est une `falaise`.

## Où
- `data/code/sim/boite_aux_lettres.py` `geometrie()` : le côté est tiré par
  `_hash_noise(seed, 0, _CANAL, 0)` parmi `("nord", "sud", "ouest", "est")`. **Garder ce tirage.** Puis,
  si `game_state.get("ceinture")` existe et que le secteur de ce côté a `type == "falaise"`, glisser au
  **prochain côté non-falaise en sens horaire** (nord → est → sud → ouest → nord). Sans ceinture :
  comportement actuel, à l'identique.
- ⚠️ **Deux ordres de côtés coexistent** : le tuple local de `geometrie` (nord, sud, ouest, est) et
  l'indexation de la ceinture (`fields/peripherie.COTES`, `NOMS_COTES` ; NORD=0, EST=1, SUD=2, OUEST=3 —
  à **vérifier** au code). Faire le glissement dans l'ordre de la ceinture, puis revenir au nom. Vérifier
  aussi le nom de la clé de type et de la clé d'état (`"ceinture"`, utilisé par
  `data/code/bancs/franchissements_lisiere.py`).
- Fonction PURE, zéro RNG, aucun import d'une couche haute (`sim` peut lire `fields`, pas l'inverse).
- Docstrings : expliquer la règle et **pourquoi glisser plutôt que re-tirer** (graines sans falaise
  inchangées ; bancs qui tournent la ceinture vers le chemin restent stables).

## Bancs
`data/code/bancs/franchissements_lisiere.py` : `_poser` appelle `geometrie` AVANT d'écrire la ceinture,
puis pose la `suite` tournée vers ce côté. Pour `chemin_falaise` la falaise tombe donc sur le côté tiré ;
avec la nouvelle règle, le chemin glissera vers le côté suivant (la rivière de la suite) → le banc devient
**banc TÉMOIN** sans changer la composition. Mettre à jour sa docstring (en-tête du module + fonctions) :
« la falaise est sur le côté tiré, le chemin doit partir ailleurs (passerelle sur la rivière voisine) ».
Vérifier (script ou test) que la `cote` finale de `chemin_falaise` n'est pas le côté falaise, et que
`chemin_riviere` est inchangé.

## Tests
Ajouter un test ciblé (nouvelle suite courte `data/code/tests/test_boite_chemin.py` ou section d'une suite
existante qui teste la boîte — `grep -rn geometrie data/code/tests` d'abord) :
1. sur ≥ 500 graines avec `generer_ceinture(seed)` : le côté retenu n'est jamais une falaise ;
2. graines sans falaise : côté identique à l'ancien tirage (recalculer l'ancien dans le test) ;
3. sans clé `ceinture` : côté = ancien tirage.
Relancer aussi les suites qui touchent la boîte (`test_outils_objets`, `test_acquisition_outils`,
`tests/simserver/*` si elles lisent `boite_aux_lettres`).

## Pont
Pas de clé neuve : la vue lit déjà `boite_aux_lettres` (`tools/simserver/serialize.py`). Seule la valeur
change pour les graines avec falaise. **Pas** de bump de version du pont sauf si une suite l'exige.

## Golden
**INCHANGÉ** `bce813af…` (`cd data/code && python3 -m tests.test_golden`) : le smoke n'a ni ceinture ni
boîte. S'il bouge, c'est un bug → annuler.

## Ne PAS faire
Pas de C#. Ne pas toucher `generer_ceinture`. Ne pas lancer `test_epaisseur_500ans`.
