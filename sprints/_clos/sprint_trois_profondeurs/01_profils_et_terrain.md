# 01 — Un profil et un terrain par jardin (golden re-figé, annoncé)
**But** : deux graines de monde donnent deux terrains (EX-3), sans changer la nature de surface (EX-4).
- EX-3, à l'ouverture de `full`, graines 42, 7, 2026 : `altitude` diffère sur au moins 6 tuiles sur 8 entre deux graines ; au moins 5 profils différents en tout.
- EX-4 : la nature du dessus reste NO argile, N terre, NE sable, O terre, E argile, SO sable, S terre, SE argile.

## À faire
1. **`fields/sous_sol/profils.py`** : les fiches, une ligne chacune, `(milieu, fond, part)` selon la surface. Ajouter une fiche = ajouter une ligne.
   ```
   terre  : terre terre .35 | terre argile .25 | argile argile .12 | terre sable .13 | terre roche .10 | roche roche .05
   argile : argile argile .45 | argile sable .25 | terre terre .15 | argile roche .15
   sable  : sable sable .40 | argile argile .25 | sable roche .20 | terre argile .15
   ```
   Tirage : `x = _hash_noise(graine, 0, 93_001 + 7919*i, 104_729*i)` (`fields/noise.py`), `i` = rang de la tuile dans `SECTORS` (`main.py`) ; première fiche dont la part cumulée dépasse `x`. Jamais `hash()` de Python.
   Avec ce tirage, les trois graines donnent 12 profils différents. La mare est sur NE (sable) : aucune fiche de sable n'a de roche au milieu, rien à coder pour elle.
2. **Où vit le profil** : sur `EcoFields`, `(surface, milieu, fond)`, posé par `init_eco(…, profil=None)`. `None` = profil uniforme, la nature de surface sur toute la profondeur. `tick_hydrology`, `service.py` et `cellules.py` ne voient que
   `eco`, jamais la `Tile` : une seule copie, celle-là ; le pont la lira par `gs["eco"][tile_id]`.
3. **Le terrain suit la graine** : `init_eco(…, graine=None)` (`fields/ecofields/container.py`, l. 675). Trois semis à lier, tous par `stable_str_hash` : `_init_heterogene` (humus `om_stable`, sur `tile_id`), l'altitude (`tile_id + "_alt"`),
   `_init_catena` (pH, N, P, K, structure, vie du sol, `tile_id + suffixe`). `None` = le texte d'aujourd'hui, au bit près : 216 appels dans `tests/` en dépendent.
4. **Faire passer la graine** : `build_world_full(graine=SEED)` → `build_tile` → `init_eco` (`main.py`), et `cmd_init` (`tools/simserver/commands.py`, configs `full` et `propre`) lui donne `seed`. Aujourd'hui elle n'en reçoit aucune.
   C'est `build_world_full` qui tire les profils. Les gènes des plantes fondatrices et `poser_mare` gardent `SEED`. `poser_mare` (`sim/mare_initiale.py`) réécrit le relief du fond et de la berge APRÈS `init_eco` : ordre à garder.
5. Les bancs (`bancs/base.py`) ne donnent ni graine ni profil : terrain d'aujourd'hui, profil uniforme.
6. Personne ne lit encore le profil dans le tick : c'est le tronçon 02.

## Golden
Il BOUGE par le point 3 seulement, si `tests/test_golden.build_world` passe `graine=SEED` à ses deux `init_eco` : le faire, le re-figeage est annoncé. Ses tuiles gardent un profil uniforme. La population (`test_population`, sans graine) et la
vigueur ne bougent pas.

## Preuve
Test neuf : EX-3 et EX-4 au niveau du moteur, graines 42, 7, 2026 ; deux ouvertures de la même graine identiques ; sans graine, terrain identique au commit d'avant. `test_ouverture_vivante`, `test_monde_full_complet`, `test_mare_vivante`,
`test_ruissellement`, `test_sim_server` verts.
Vérifier qu'aucune plante posée à l'ouverture ne tombe dans un creux neuf : comparer les morts de la première année à celles d'avant, trois graines.
