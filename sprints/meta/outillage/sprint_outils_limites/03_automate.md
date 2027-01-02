# 03 — Un automate qui laisse vivre la relève (DEC-23 ; EX-15 ; D219 c, D81 c)
Lire `00_etat.md` et la conception.

## Pour le joueur (DEC-23, gardé par Nico le 2027-01-01)
- **Il gagne** : ses arbres ont une relève même automate allumé, et les tailles et repiquages de l'automate LIBRE ne ratent plus.
- **Il perd** : l'automate ne dégage plus les jeunes arbres autour des cultures. 90, 68 et 55 ligneux à l'an 20 au lieu de 33, 41 et 28 [graines 42, 7, 2026, une partie chacune] ; l'effet sur les récoltes n'est pas mesuré.

## Désherbage
`est_ferale` (`tools/jardinier_auto/tutelle.py`) prend pour mauvaise herbe toute plante dont la parcelle n'a pas été plantée. Son seul lecteur est `_ferale_cible` (`perception.py`), qui choisit ce qu'on arrache.
1. Une fonction neuve, à côté : à arracher = férale, ni ligneuse (`plant_class.ligneux`, absent de certaines classes : lire par `getattr` ; arbres, mais aussi thym, lavande, myrtille, framboisier, lierre, jasmin), ni d'une espèce posée. `_ferale_cible` l'utilise, pour le compte et pour la cible. `est_ferale` garde son sens.
2. **Espèce posée** : une espèce que le joueur ou l'ouverture a plantée, même morte depuis. `cultivees` ne garde que des parcelles : tenir à côté un ensemble d'espèces. Il se remplit (a) à la fin de `cmd_init` (`simserver/commands.py`, là où `MesuresSousSol` retient déjà qui est là) : plantes vivantes et grains plantés de l'ouverture ; (b) en cours de partie, là où une parcelle est marquée, `marquer_replante` (`sim/maitrise_detection.py`), appelé par `succession.py` et `actions/conteneurs.py`, qui connaissent l'espèce ; (c) pour les bancs sans pont, `marquer_jardin_cultive`, s'il n'existe pas encore d'ensemble. Ne pas le déduire de qui pousse aujourd'hui sur la parcelle : une herbe peut y lever. Attention, `marquer_jardin_cultive` déclare TOUT ce qui vit au moment où on allume l'automate : allumé tard, il rendrait intouchables les herbes déjà là ; d'où le relevé à l'ouverture. Ne pas se fier à `origine` : `None` y vaut aussi bien pour une plante d'ouverture que pour le rejet d'une herbe sauvage, et une plante n'a pas de champ `cultive`.
3. Autres chemins par lesquels il tue un jeune arbre : `tailler` un voisin qui fait de l'ombre, faucher, bêcher. EX-15 compte toutes les morts de cause `automate`.

## Vigueur en LIBRE
Hors `paie_vigueur`, l'automate reçoit 1e9 ; un geste qui rend de la Vigueur passe par `vigueur.gain`, qui le rabat au plafond du joueur (`tailler` lui-même le fait, `sim/actions/gestes.py` ; `recolter` n'en rend plus), et les tailles suivantes échouent (426 échecs en 60 semaines [graine 42, une partie]). `boucle.py` rend déjà au joueur sa Vigueur en fin de passage : garder cela. Remettre le solde sans fin (`CPT.assurer_solde_libre`) avant chaque geste, réactif ou créatif, au lieu de deux fois par passage. Les gestes qui rataient réussissent : le jardin avec automate change aussi par là, le dire avec un compte. Ne pas toucher à `sim/vigueur.py`.

## Critères
EX-15. Zéro « Vigueur insuffisante » au journal en LIBRE sur 60 semaines ; la Vigueur du joueur est la même avant et après chaque passage. Golden et seconde référence inchangés (ni l'un ni l'autre n'a d'automate). `test_automate_*` verts ; une attente changée se dit. Noter aussi combien d'herbes il arrache par an, avant et après. Dix ans durent une dizaine de minutes [VM] : « Lancer un calcul long » de `00_etat.md`.
