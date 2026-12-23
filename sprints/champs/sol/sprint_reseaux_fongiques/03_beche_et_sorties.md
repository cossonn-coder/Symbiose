# 03 — La bêche, et des champignons qui ont chacun leur moment (golden INCHANGÉ)
**But** : EX-23, EX-25, EX-27, EX-31. Conception, points 7 et 8.
## À faire
1. **Bêche** : `becher` vide les réseaux des racines, de l'humus et du bois sur la parcelle (moins de 0,1 après). Elle coupe aussi le parasite, mais pas le bois où il vit. `grelinette` ne touche à aucun. Le résultat du geste dit s'il y
   avait un réseau (0 à 1) : la vue en fera des fils blancs.
2. **Quel réseau pour quelle espèce** : un champ `reseau` dans `EspeceFongique` (`fields/fongique.py`), rempli d'après le point 8. Un champignon ne sort que si SON réseau est là, assez dense.
3. **Le moment** : la fiche du réseau donne chaleur, eau, délai après la pluie (en semaines) et réserve. La réserve, une par cellule, se remplit avec le réseau et se vide à la sortie : c'est un état, il se met à jour dans le tick et
   n'est lu que par la perception. Le délai varie de 0 à 2 semaines selon le coin (carré de 3 m, `_hash_noise` sur la graine).
   Réutiliser `semaine_pluvieuse` pour les pluies passées. Garder les fenêtres de saison par espèce.
4. **Seuils à relire** : `CARPO_HUMIDE_MIN` (1,2) et `CARPO_MYCEL_MIN` (0,20) datent de l'ancienne eau et de l'ancien champ unique.
5. `champignon_role`, `champignon_manger`, info-bulle : même source pour le réseau ; un champignon mangé reste mangé.
## Golden
Il ne devrait PAS bouger : ni geste ni champignon dans le smoke, et la réserve n'entre pas dans l'empreinte. S'il bouge, chercher.
## Preuve
Deux ans, trois graines : EX-23, EX-25, EX-31 au niveau du moteur. Compter les champignons visibles par automne avant et après : le jardin ne doit pas s'en vider. `test_champignon_voix`, `test_fongique`, `test_gestes_manuels` verts.
