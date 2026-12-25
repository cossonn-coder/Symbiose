# 03 — La bêche, et des champignons qui ont chacun leur moment (golden INCHANGÉ)
**But** : EX-23, EX-25, EX-27, EX-31. Conception, points 7 et 8.
## À faire
1. **Bêche** (`sim/actions/gestes.py` 686-710) : elle vide les réseaux des racines, de l'humus et du bois sur la parcelle (moins de 0,1 après). Aujourd'hui elle retire 0,5 au bois : d'un réseau à 0,7 il resterait 0,2. Garder l'ancienne ligne et
   `BECHAGE_MYCELIUM_MALUS` pour mémoire, adapter `test_mycelium` 323-332. Elle coupe aussi le parasite, mais pas le bois où il vit. `grelinette` ne touche à aucun.
   **`becher` continue de rendre un booléen « payé »** : `tools/simserver/actions.py` 338-342 lit ce résultat, et une part de réseau nulle y passerait pour un refus. La part coupée (0 à 1, la plus forte des trois) se lit AVANT le geste, par une
   fonction à part ; le 04 l'envoie, la vue en fera des fils blancs.
2. **Quel réseau pour quelle espèce** : un champ `reseau` dans `EspeceFongique` (`fields/fongique.py`), d'après le point 8. Un champignon ne sort que si SON réseau est là, assez dense.
   - `reseau` ne remplace pas `substrats` : rosé, clitocybe et psilocybe gardent leur niche près des graminées, mais montrent l'humus.
   - Le 5ᵉ champ du pont (densité, qui règle aussi la Vigueur mangée) devient celle du réseau de l'espèce.
   - Le rôle (`b`, `r`, `h`, 6ᵉ champ ; `role_carpophore`, textes de `signes_corpus.CHAMPIGNON_ROLE`, `tools/simserver/vision_cmds.py` 64) suit ce même réseau, sinon l'info-bulle se contredit.
3. **Le moment** : la fiche du réseau donne chaleur, eau, délai après la pluie (0 à 2 semaines selon le coin : carré de 3 m, `_hash_noise` sur la graine) et réserve. Garder les fenêtres de saison par espèce.
   - **La sortie se décide dans le tick** et s'y range, avec la réserve. La perception ne fait que lire : le pont la rappelle plusieurs fois par semaine (snapshot, manger, vision), et vider la réserve en lisant ferait disparaître des champignons.
   - Ne vider la réserve que si une espèce de ce réseau est en saison (`especes_de_saison`), sinon elle se perd l'été pour rien.
   - **Pluies passées** : `pluie_prec` est aujourd'hui un oui ou non, et ferme la porte à trois endroits (`serialize.py` ~421, `champignon_manger.carpophores_tuile`, `sample_carpophores`). Il faut les pluies des trois dernières semaines, données par
     l'appelant : `semaine_pluvieuse` est dans `sim/champignon_role.py`, que `fields/` n'importe pas ; elle suit déjà le temps imposé par un banc.
4. **Seuils** : ils datent d'un seul champ et de l'ancienne eau.
   - `CARPO_HUMIDE_MIN` (1,2) vaut 92 % de la réserve du sable, 61 % de celle de la terre, 52 % de celle de l'argile [calcul] : passer à la part de réserve (`part_reserve`, `fields/sous_sol/eau.py`).
   - `CARPO_MYCEL_MIN` (0,20) : seules 19, 54 et 38 parcelles sur 1188 l'atteignent aujourd'hui [semaine 106, graines 42, 7, 2026], alors que les réseaux neufs ouvrent à 0,3 et 0,2 partout. Un seuil par fiche.
   - **EX-23 demande deux choses au premier automne** : au moins un champignon de l'humus en terre intacte, aucun là où l'on a bêché en mars. Aujourd'hui il en sort 0, 1 et 0 dans tout le jardin cet automne-là [mêmes graines], et le réseau revient
     en 17 semaines au mieux : régler le seuil de l'humus entre les deux.
   - **EX-31** veut au plus quatre tuiles sur huit la même semaine ; aujourd'hui jusqu'à 5, 8 et 8 [mêmes graines, deux ans].
5. `champignon_role`, `champignon_manger`, info-bulle : même source pour le réseau ; un champignon mangé reste mangé.
6. **Relevé du 01** : au premier automne le réseau de l'humus est au creux, 0,2 à l'ouverture puis 0,09 en moyenne ; 11, 5 et 2 parcelles sur 1188 à plus de 0,2 [semaine 39, graines 42, 7, 2026, une partie chacune]. Le seuil de sortie de l'humus fait avec.
   La vitesse de retour après la bêche (EX-25) se règle au 02 : ici, on la mesure avec le vrai geste, on n'y touche plus.
## Golden
Il ne doit PAS bouger : ni geste ni champignon dans le smoke, et la réserve n'entre pas dans l'empreinte. S'il bouge, chercher. Attention au journal du tick, que le golden lit ligne à ligne : ne rien y écrire de neuf.
## Preuve
Deux ans, trois graines : EX-23, EX-25, EX-27, EX-31 au niveau du moteur. Compter les champignons par automne ET par réseau, contre le tableau de `00_etat.md` : le jardin ne doit pas s'en vider. Regarder l'armillaire à part : il sort aujourd'hui sur
tout bois mort frais, il ne sortira plus que là où vit le parasite.
Verts : `test_champignon_voix`, `test_fongique`, `test_gestes_manuels`, `test_mycelium`, `test_parasite`, `test_vision`, `test_structures`, `test_temps_impose`, `test_fenetre_meteo`, `test_infobulle_vivant`.
