# Sprint INTÉRIEUR ATELIER (D185, 3ᵉ des 4 sprints — réécrit) — état partagé

Conception FIGÉE le 2026-12-20 : `docs/joueur/outils/conception_abri_etabli.md` (§3, §4, §5 effets de `q`).
Les kickoffs D166 (vue de face) sont gardés sous `supplante/`, sauf `01_cuisson_atelier.md` (racine, bandeau ⛔ : à ignorer). **Préalable : `sprint_perspective_interieurs` CLOS**
(caméra en perspective, ancres, tables de places). Suite : `sprints/joueur/gestes/sprint_minijeux_atelier/`.
Golden `bce813af…` **intact à tous les tronçons**. Absorbe D178 (b). Pas de DeepSeek. Jamais `test_epaisseur_500ans`.

## Décisions clés
- Atelier = construire / entretenir / réparer. **Un seul établi complet, à GAUCHE** (mur le plus visible),
  une place par objet, vide tant qu'il n'est pas possédé (pas de silhouette : on ne révèle pas le catalogue).
- Objets d'établi : pierre (kit de départ, à l'abri — se range aussi à l'atelier), **meule, étau, brosse, huile de
  lin** (petite mécanique), enclumette, lime (bulle) — commandés au catalogue du Magazine.
- Les actions reçoivent une **qualité `q ∈ [0,1]`** (défaut 1.0 = comportement d'avant) ; les mini-jeux qui la
  produisent sont le sprint suivant. Ici la vue envoie `q = 1`.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_etabli.md` — objets d'établi, meule/étau/brosse/huile, paramètre `q`, pont | à faire |
| ② | `02_cuisson_decor_atelier.md` — décor de l'atelier + établi à gauche, places | à faire |
| ③ | `03_cuisson_objets_etabli.md` — objets d'établi et outils à leur place | à faire |
| ④ | `04_vue_atelier.md` — pièce de l'atelier, menus, banc, §F5 | à faire |

## REPRISE
Vérifier que `sprint_perspective_interieurs` est clos, puis lancer ① (`/sprint-auto sprint_interieur_atelier`).
