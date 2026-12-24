# 02 — L'eau en trois étages (golden re-figé, annoncé)
**But** : la terre garde l'eau, l'excès descend et sort par le fond. Conception, points 2 à 7. EX-9, EX-13, EX-14, EX-16.
## À faire
1. `fields/sous_sol/eau.py` : conversions `en_mm` / `en_h`, réserves, descente entre étages. Modèle : `bornes`, `en_mm`, `en_h`, `hydro` dans `epic_sous_sol/mesures/proto_sol.py` (l. 40 à 105). Constantes en tête du même
   fichier (`RY`, `CM`, `PAR_CM`, `PART`, `TROUS`), à ranger avec leur source ou « supposé » : un seul réglage de rythme.
2. `tick_hydrology` des tuiles l'appelle. Avec `drainage_override` non nul (pots, bacs) : ancien calcul, inchangé au bit près. Garder l'ancien code des tuiles en commentaire, pour mémoire.
3. **Bornes à changer aussi** : `tick_berge` ne prend plus que l'eau au-dessus de la réserve pleine (DEC-11) ; `tick_source` et la mare tiennent milieu et fond pleins ; `BASE_RAIN` et `PLUIE_APPORT` alimentent encore la tonne
   (`sim/tonne.py`) et l'égout du toit : garder leurs unités, convertir au point d'entrée du sol.
4. `drainage_last` = eau descendue du haut, 10 mm = lessivage plein : `matiere_organique.py` la lit sans changement. L'azote emporté reste perdu jusqu'au sprint suivant.
5. Milieu et fond : deux grilles par tuile, pleines à l'ouverture. Cellules hors tuile du sprint 1 : même part de réserve que la moyenne des tuiles, corrigée du facteur du côté.
   Une simple lecture (voix, champignons) peut créer une cellule hors tuile (`fields/sous_sol/cellules.py`, `cellule`). Aujourd'hui sans effet : une cellule où personne ne puise reste à l'équilibre. À garder vrai pour les trois
   étages, sinon regarder le jardin le change (EX-1).
6. Les plantes boivent encore en haut seulement dans ce tronçon : elles auront soif plus tôt ou plus tard qu'il ne faut. Ne RIEN recalibrer pour cela.
## Golden
Il BOUGE largement (eau de chaque parcelle). Re-figeage annoncé ; donner l'eau moyenne avant et après.
## Preuve
Bilan : ce qui entre = ce qui sort + ce qui reste, à 0,001 mm près par parcelle. Sable, terre et argile gorgés quatre semaines : le sable s'égoutte d'abord, l'argile en dernier. Terre sur roche : jamais gorgée toute l'année.
`test_eau`, `test_ruissellement`, `test_marais`, `test_mare_vivante`, `test_peripherie_eau_roche`, `test_rosee`, `test_lessivage`, `test_tonne` verts, ou attente mise à jour avec sa raison.
Deux tests passent de peu depuis le sprint 1 et l'eau peut les faire tomber : `test_place_en_surface` (EX-7, 61 % pour 60 exigés [graine 42]) et `test_parasite` (0,09 pour moins de 0,10 [n=1]). Rejouer EX-7 par le pont avant de
conclure ; ne pas déplacer le seuil.
