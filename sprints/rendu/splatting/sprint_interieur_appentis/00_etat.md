# Sprint INTÉRIEUR APPENTIS (D166, 1ᵉʳ sprint) — état partagé

Conception FIGÉE le 2026-12-20 : `docs/rendu/splatting/conception_interieurs_splats.md`. Suite :
`sprints/rendu/splatting/sprint_interieur_atelier/` (2 tronçons). Golden `bce813af…` **intact à tous les tronçons**.
Pas de DeepSeek. Ne jamais lancer `test_epaisseur_500ans`.

## Décisions clés (Nico, 2026-12-20 ; détail §2 du doc)
- I1 vue DE FACE ; I2 la pièce REMPLACE le texte (bulle au survol, menu au clic) ; I3 appentis puis atelier (abri,
  poulailler plus tard) ; I4 accès = clic au jardin OU onglet ; I5 rangement de bon sens (petits outils au mur avec
  silhouette, gros objets au sol, étagère/billot/râtelier) ; I6 lumière fixe, pas de dehors (→ D179).
- Seul changement moteur : `ranger(..., lieu=None)` (①).
- Grain 1 px d'art = 4 px écran, pièce ≈ 480×270 px d'art ; porte de cuisson ≤ 30 min CPU [VM] par pièce.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_pont.md` — ranger à un lieu choisi, pont +1 patch | **FAIT** 2026-12-20 (pont 0.6.43, golden intact) |
| ② | `02_cuisson_decor_outils.md` — décor en panneaux + 11 outils debout de face | à faire |
| ③ | `03_cuisson_stock.md` — fagots, osier, bois mêlé, feuilles, objets d'étagère | à faire |
| ④ | `04_vue_piece.md` — nœud de pièce générique, places, silhouettes, bulles, menus, banc, §F5 | à faire |

## Mesures / verdicts
- **①** : `sim/outils_objets.ranger(..., lieu=None)` — `lieu` ∈ `RANGES` ; `atelier` refusé (« pas d'atelier bâti »)
  s'il n'est pas bâti ; `appentis` toujours accepté (c'est déjà le lieu par défaut de tout monde, opt-in
  `appentis_lieu` ou non) ; refus AVANT dépense. Pont `ranger_outil {outil?, lieu?}` (type invalide → erreur).
  Bloc joueur : `outils[*]` avait déjà id/lieu/etat (mots) ; pots/voile/composteur SONT des objets (livrés par
  colis) ; manquaient les possédés SANS objet → clé neuve `player.materiel_possede` = [noms] (tuteurs construits,
  girouette ; `OO.possedes_sans_objet`). Pont **0.6.43**. Test `tests/test_ranger_lieu.py` 14/14 ; suites
  outils vertes ; golden `bce813af…` intact.

## REPRISE
① FAIT. `/sprint-auto sprint_interieur_appentis` (② → ④), puis `/sprint-auto sprint_interieur_atelier`.
