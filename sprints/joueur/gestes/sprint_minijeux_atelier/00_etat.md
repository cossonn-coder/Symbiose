# Sprint MINI-JEUX DE L'ATELIER (D185, 4ᵉ et dernier sprint) — état partagé

Conception FIGÉE le 2026-12-20 : `docs/joueur/outils/conception_abri_etabli.md` (§5). **Préalable :
`sprints/rendu/splatting/sprint_interieur_atelier/` CLOS** (actions avec paramètre `q`, pièce de l'atelier, point
d'entrée « action → mini-jeu → q »). Golden `bce813af…` **intact à tous les tronçons**. Pas de DeepSeek.
Jamais `test_epaisseur_500ans`.

## Décisions clés (Nico, 2026-12-20)
- Chaque action d'entretien / construction = un **mini-jeu** ; la vue en tire **`q ∈ [0,1]`**, le moteur applique
  (déterministe : le geste est un paramètre). Retour VISUEL, aucune jauge ni chiffre.
- **L'adresse compte** : angle, force, régularité, couverture, juste emploi. Résultat continu, **jamais de dégât**.
- **La main apprend** : tolérance par action qui s'élargit à la répétition ; maîtrise haute → **geste sûr** en 1 clic.
- Affûter : médaillon EN COUPE, **x = glisser, y = angle, vitesse = force** ; **angle cible par outil** (≈15° lames
  fines, 20-25° serpe/coupe-branches, 25-35° hache/bêche/pioche). Tuteur : branche droite de bonne grosseur,
  **ébrancher au ras**, **appointer la base**.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_main.md` — main qui apprend, geste sûr, pont | à faire |
| ② | `02_affuter.md` — médaillon pierre + meule (abri et atelier) | à faire |
| ③ | `03_emmancher.md` — étau, plane, maillet, cheville | à faire |
| ④ | `04_gratter_huiler.md` — brosse + pinceau | à faire |
| ⑤ | `05_panier_tuteur.md` — tresser ; choisir, ébrancher, appointer ; clôture §F5 de la série D185 | à faire |

## REPRISE
Vérifier que `sprint_interieur_atelier` est clos, puis lancer ① (`/sprint-auto sprint_minijeux_atelier`).
