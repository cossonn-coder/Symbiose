# ① Moteur + pont — « Ranger ici » (sprint INTÉRIEUR APPENTIS, D166)

Lire d'abord : `CLAUDE.md`, `00_etat.md` de ce dossier, `docs/rendu/splatting/conception_interieurs_splats.md` §4.
Petit tronçon. Golden `bce813af…` **INCHANGÉ** (le golden n'appelle aucun geste d'outil).

## Objectif
Le menu de la pièce proposera « Ranger ici » sur la silhouette d'un outil porté. Aujourd'hui
`sim/outils_objets.ranger(gs, player, outil=None)` choisit seul le lieu (`lieu_rangement` : Atelier s'il est bâti,
sinon appentis). Lui donner un **`lieu` optionnel**.

## À faire
1. `sim/outils_objets.ranger(..., lieu: str | None = None)` : `None` = comportement actuel À L'IDENTIQUE ; sinon
   `lieu` doit être dans `sim.outils_usure.RANGES` ET exister dans ce monde (atelier : bâti — lire
   `sim.outils_usure.atelier_bati` ou équivalent ; appentis : le lieu existe dans les mondes de jeu — vérifier au code
   ce qui fait foi, `sim/appentis_lieu.py`). Refus en mots sinon (« pas d'atelier bâti »…), Vigueur non payée.
   Coût inchangé (`COUT_RANGER`).
2. Pont `tools/simserver/outils_pont.cmd_ranger_outil` : clé `lieu` optionnelle (str), relayée ; type invalide →
   erreur comme pour `outil`.
3. Vérifier que le bloc `player.outils[*]` expose déjà ce dont la pièce a besoin : nom, `lieu`, état en mots
   (`etat_lisible`), possession. S'il manque la **possession des objets non incarnés** (pots, tuteurs, voile : marqueurs
   sans objet), l'ajouter sous une clé neuve, en MOTS ou booléens, sans rien renommer. Si tout y est, ne rien ajouter.
4. Version du pont : +1 patch sur la version COURANTE (`tools/simserver/version.py` `ENGINE_VERSION` ; mettre à jour
   les suites qui l'attendent — `grep -rl` la version courante dans `tests/`).
5. Tests : un test ciblé (nouveau fichier `tests/test_ranger_lieu.py` ou suite outils existante) : ranger sans lieu =
   inchangé ; ranger à `appentis` alors que l'Atelier est bâti → appentis ; ranger à `atelier` non bâti → refus sans
   coût ; lieu hors `RANGES` → refus ; pont : clé `lieu` relayée.

## Ne PAS faire
- Pas de C#. Pas de changement de `lieu_rangement` ni de `ramasser_pour` (le retour automatique garde sa règle).
- Ne pas lancer `test_epaisseur_500ans`.

## Vérifier
`python3 -m tests.test_golden` (hash `bce813af…`), suites outils/pont touchées vertes. Mettre à jour `00_etat.md`
(§Tronçons + §①).
