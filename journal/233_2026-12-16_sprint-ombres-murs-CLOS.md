# 233 — 2026-12-16 — sprint OMBRES SUR LES MURS (D156) clos côté code

Sprint `sprints/rendu/ambiance/sprint_ombres_murs/` (conception
`docs/rendu/ambiance/conception_ombres_murs.md`), 3 tronçons, **golden `bce813af…` intact**
à chaque tronçon.

- **① moteur** (`fields/mur_ombre.py`) : l'ombre des plantes sur une face de la maison
  réduit l'effet espalier, colonne par colonne. Golden inchangé : dans le smoke aucune
  plante n'atteint le mur.
- **② vue maison** : brique `Recepteur` / `OmbresRecues` (`visuals/OmbresRecues.cs`),
  qui découpe la silhouette sur le CPU (le « clip children » n'est pas garanti en
  gl_compatibility). Façade sud + pan sud du toit, banc `ombre_mur`.
- **③ vue structures** : compost (bac, pile, ruche), pot, bac de culture et boîte aux
  lettres reçoivent les ombres. Une structure est une BOÎTE (`Recepteur.Boite` : dessus
  + face sud si visible) ; le pot est un tronc-cône (`Recepteur.Cylindre` : demi-disque
  de la lèvre + flanc), parce qu'une boîte débordait de sa silhouette ronde. Une plante
  dont le collet est dans l'emprise ne s'ombre pas. Seules les plantes du monde ombrent
  (comme au sol). Banc `ombre_mur` complété (4 structures, chacune à 1 m d'un pommier,
  + un pot témoin). Mesure : +14 draw calls sur le banc entier, maison comprise
  [×1, n=1, VM chargée 4-7].
- **Reste** : F5 de Nico (checklist §F5 du `00_etat.md`), planche
  `sprints/rendu/ambiance/sprint_ombres_murs/planche/`.
