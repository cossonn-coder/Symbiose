# 01 — Un profil et un terrain par jardin (golden re-figé, annoncé)
**But** : deux graines de monde donnent deux terrains (EX-3), sans changer la nature de surface (EX-4).
## À faire
1. `fields/sous_sol/profils.py` : les fiches de profils, une ligne chacune (surface, milieu, fond, part), reprises de `PROFILS` dans `epic_sous_sol/mesures/proto_sol.py` (l. 26 et suivantes). Ajouter une fiche = ajouter une ligne.
   Tirage : `_hash_noise(graine du monde, rang de la tuile)`, jamais `hash()` de Python. La mare garde une source ; son profil n'a pas de roche au milieu.
2. `Tile` porte son profil. Bancs et tests sans graine : profil uniforme, la nature de surface sur toute la profondeur.
3. `init_eco` (`fields/ecofields/container.py`) reçoit la graine du monde : relief, humus et richesse de départ en dépendent. Même graine = même terrain. Appelants à passer en revue : `grep -rn init_eco`.
4. Personne ne lit encore le profil dans le tick : c'est le tronçon 02.
## Golden
Il BOUGE par le point 3 seulement (relief et humus de départ des deux tuiles). Re-figeage annoncé.
## Preuve
Test neuf : EX-3 et EX-4 au niveau du moteur, graines 42, 7, 2026 ; deux ouvertures de la même graine identiques. `test_ouverture_vivante`, `test_monde_full_complet`, `test_mare_vivante`, `test_ruissellement` verts.
Vérifier qu'aucune plante posée à l'ouverture ne tombe dans un creux neuf : comparer les morts de la première année à celles d'avant, trois graines.
