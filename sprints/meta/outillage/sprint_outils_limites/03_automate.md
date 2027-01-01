# 03 — Un automate qui laisse vivre la relève (DEC-23 ; EX-15 ; D219 c, D81 c)
Lire `00_etat.md` et la conception.

## Désherbage
`est_ferale` (`tools/jardinier_auto/tutelle.py`) prend pour mauvaise herbe toute plante dont la parcelle n'a pas été plantée. Son seul lecteur est `_ferale_cible` (`perception.py`), qui choisit ce qu'on arrache.
1. Une fonction neuve, à côté : à arracher = férale, ni ligneuse (`plant_class.ligneux`), ni d'une espèce posée. `_ferale_cible` l'utilise, pour le compte et pour la cible. `est_ferale` garde son sens.
2. **Espèce posée** : une espèce que le joueur ou l'ouverture a plantée, même morte depuis. `cultivees` ne garde que des parcelles : tenir à côté un ensemble d'espèces, rempli là où une parcelle est marquée (`marquer_jardin_cultive`, et les gestes qui marquent pendant la partie). Ne pas le déduire de qui pousse aujourd'hui sur la parcelle : une herbe peut y lever. Attention, `marquer_jardin_cultive` déclare TOUT ce qui vit au moment où on allume l'automate : allumé tard, il rendrait intouchables les herbes déjà là. Dans ce cas, ne compter comme posées que les espèces que le moteur sait plantées ; vérifier ce qui le dit (`origine`, tag `cultive`), et signaler si rien ne le dit.
3. Autres chemins par lesquels il tue un jeune arbre : `tailler` un voisin qui fait de l'ombre, faucher, bêcher. EX-15 compte toutes les morts de cause `automate`.

## Vigueur en LIBRE
Hors `paie_vigueur`, l'automate reçoit 1e9 ; la première récolte passe par `vigueur.gain`, qui le rabat au plafond du joueur, et ses tailles échouent ensuite (426 échecs en 60 semaines [graine 42, une partie]). `boucle.py` rend déjà au joueur sa Vigueur en fin de passage : garder cela. Remettre le solde sans fin après tout geste qui en rend, au lieu d'une fois par passage. Ne pas toucher à `sim/vigueur.py`.

## Critères
EX-15. Zéro « Vigueur insuffisante » au journal en LIBRE sur 60 semaines ; la Vigueur du joueur est la même avant et après chaque passage. Golden inchangé. `test_automate_*` verts ; une attente changée se dit. Noter aussi combien d'herbes il arrache par an, avant et après.
