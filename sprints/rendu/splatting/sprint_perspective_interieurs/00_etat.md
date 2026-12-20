# Sprint PERSPECTIVE DES INTÉRIEURS (D185, 2ᵉ des 4 sprints) — état partagé

Conception FIGÉE le 2026-12-20 : `docs/joueur/outils/conception_abri_etabli.md` (§2, §3). Carnet des arbitrages
P1-P15 : `conception/carnet_phase_A.md`. **Préalable : `sprints/joueur/outils/sprint_abri_jardin/` CLOS** (lieu
`abri` au moteur et au pont). Suite : `sprint_interieur_atelier` puis `sprints/joueur/gestes/sprint_minijeux_atelier/`.
Golden `bce813af…` **intact à tous les tronçons**. Pas de DeepSeek. Ne jamais lancer `test_epaisseur_500ans`.

## Décisions clés
- **Perspective** : œil debout ~170 cm ; point de fuite au **tiers DROIT** (mur gauche plus visible) ; **douce**
  (fond ≈ 75 % de la largeur de l'ouverture). **Une caméra par pièce**, chaque objet **cuit à sa place**.
- Abri = outils (mur à crochets + silhouettes, râtelier, arrosoir, étagère, pierre) ; appentis = ressources
  (fagots, osier, bois mêlé, feuilles, billot + hache, broyeur).
- Acquis D166 réutilisés : `world/PieceInterieure.cs` (`IContenuPiece`), `visuals/InterieurSplats.cs`,
  `visuals/ToileInterieure.cs`, bulles/menus/silhouettes ; recettes `tools/splat/recettes/interieur*.js`
  (formes, meubles, stock) ; référence `sprints/rendu/splatting/sprint_interieur_appentis/00_etat.md`.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_camera_decor_abri.md` — caméra perspective commune + décor de l'abri | à faire |
| ② | `02_outils_en_place.md` — outils (et pierre) cuits à leur place dans l'abri | à faire |
| ③ | `03_appentis_ressources.md` — appentis recuit : décor + stock à leur place | à faire |
| ④ | `04_vue_pieces.md` — tables de places abri + appentis, accès, banc, §F5 | à faire |

## REPRISE
Vérifier que `sprint_abri_jardin` est clos, puis lancer ① (`/sprint-auto sprint_perspective_interieurs`).
