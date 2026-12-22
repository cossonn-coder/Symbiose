# ② La faim et les fiches — ce que rend la nourriture (moteur)

## Objectif
Doc §3 « La faim » et « Ce que nourrit un aliment ». Une cerise ne nourrit plus autant qu'une pomme.

## Existant vérifié (2026-12-22)
- `sim/actions/gestes.py` `manger` : mode fruit ciblé (retire 1 fruit de la cohorte) et mode feuille (ne retire rien) ; base `HARVEST_GAIN_FULL` (15)
  pour tous ; goût par `gout.valeur_bouchee(base, appetence, HARVEST_GAIN_FULL)` : le 3ᵉ argument est la perte des poisons → le GARDER à 15.
- `HARVEST_GAIN_FULL` sert aussi à `recolter`, au gain de la taille et aux champignons : ne pas changer sa valeur.
- `sim/champignon_manger.py` : gain 15 × densité. `sim/actions/ruche.py` `recolter_miel` : gain 6 × quantité.
- Le message du champignon écrit un chiffre (« +x Vigueur ») ; `tools/simserver/mots.py` `vigueur_en_mots` : sous 1,0 = « à peine un frisson de force ».
- Espèces `fruitier = True` : potageres.py (courgette, fraisier), cultivees.py (tomate), sauvages.py (framboisier), fruitiers.py (figuier, pommier,
  cerisier, noyer), forestiers.py (chêne, hêtre, noisetier).

## À faire
1. Module neuf `sim/nourriture.py` : la table du doc (effort, nourrit) par clé de catalogue + valeurs feuille et champignon. Un test vérifie que
   TOUTE espèce `fruitier` du catalogue a sa fiche.
2. Dans `sim/corps.py` : la formule de la faim ; dans `sim/vigueur.py` : `nourrir(game_state, player, v)` qui rend le gain réel et crédite.
   Sans `corps` (tests de façade) : gain = v, pas de faim.
3. Brancher fruit, feuille, champignon comestible, miel sur `nourrir`. Poisons : perte inchangée, ne rassasient pas.
4. `manger` renvoie toujours la valeur SIGNÉE, désormais le gain réel après la faim (la route du pont l'affiche en mots).
5. Mots : revoir les paliers de `vigueur_en_mots` pour les nouvelles grandeurs (une pomme mangée avec faim doit se SENTIR) ; phrase « ventre plein » quand
   la faim est basse ; chiffre retiré du message du champignon.
6. Tests : `tests/test_nourriture.py` (dix bouchées = une grosse ; rassasié → presque rien ; la faim revient ; poison à toute faim). Mettre à jour les
   attentes devenues fausses par conception : `tests/vigueur/manger.py` D1, `test_fruits.py`, `test_caracteres_fruits.py`, `test_vision.py`.

## Ne PAS faire
Changer `recolter` (D137), retirer la feuille mangée (D137), brancher la colonne « effort » (D137 ; elle ne sert ici qu'au banc ③).

## Cadre commun
- Lire d’abord : `CLAUDE.md`, le `00_etat.md` de ce sprint, `docs/joueur/vigueur/conception_economie_vigueur.md`.
- **Golden** (depuis `data/code/`) : `python3 -m tests.test_golden` et `python3 -m tests.test_vigueur` ; `golden_hash.txt` ET `vigueur_hash.txt` INCHANGÉS.
  Aucun re-figeage prévu : si un hash bouge, c’est un bug.
- Zéro RNG ; aucun effet sur une plante ; pas de DeepSeek ; ne JAMAIS lancer `test_epaisseur_500ans`.
- Tests lents : lancer les suites indépendantes en parallèle, sans saturer la machine.
- Taille : `tools/compte_ldc.py` ; code neuf dans des modules neufs, commentaires pédagogiques en français.
- Fin : `00_etat.md` à jour (verdict, mesures, écarts), commit nommé fichier par fichier, push. Ne pas toucher aux dossiers
  `sprint_recolte_gardee` et `sprint_jardin_perenne` (autres conceptions en cours).
