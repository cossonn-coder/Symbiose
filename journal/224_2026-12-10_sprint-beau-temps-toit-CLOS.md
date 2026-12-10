# 2026-12-10 — Sprint BEAU TEMPS & ANÉMOMÈTRE SUR LE TOIT CLOS côté code (①→②)

`/sprint-auto sprint_beau_temps_toit` (conception : `docs/joueur/interface/conception_fenetre_meteo_rose.md` §7,
état : `sprints/joueur/interface/sprint_beau_temps_toit/00_etat.md`). Source D150 (b)(c). Vue pure,
golden **`bce813af…` intact aux deux tronçons**, build C# vert, pas de DeepSeek.

## Tronçons
- ① `c1ce5d3e` — par beau temps (charge neb + ½·conv sous le premier palier, soit neb ≤ 0,1875 et non
  0,18 pile : seuils au 1/8 de l'encart) : ciel sans nuage + gros soleil plein sans halo, pièce neuve
  `ciel_soleil` (17×17 px d'art) ; la convergence ramène les nuages. Soleil voilé + halo inchangés.
  Banc `-Z ciel` : 7ᵉ état « beau mais ça converge » ; capture à `-n 30` (3 images ne suffisent pas à
  finir la transition des vignettes).
- ② `54941ca9` — anémomètre posé sur le faîtage, aux ¾ du faîte côté opposé à la cheminée, enfant de la
  maison comme le coq ; lit le vent au centre de la maison. Banc `-i` 4 vues + passe `-z 1` pour voir le
  pied [VM, n=1]. DETTE D150 (b)(c) faits côté code, BACKLOG.

## Reste
F5 Nico (4 points, `00_etat.md` §F5) : soleil plein (couleur, taille, passage au soleil voilé) ; retour
des nuages à l'approche d'un composé ; anémomètre sur le faîtage aux 4 vues (coupelles, taille du mât) ;
recliquer les deux liens des lettres de Gaston (D150 a).
