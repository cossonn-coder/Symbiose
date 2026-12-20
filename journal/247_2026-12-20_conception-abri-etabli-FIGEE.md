# 247 — 2026-12-20 — Conception D185 FIGÉE : abri de jardin, pièces en perspective, établi, mini-jeux

`/conception D185` (retour de Nico sur la planche de `sprint_interieur_appentis` : pièce plate, pas d'établi).
Doc : `docs/joueur/outils/conception_abri_etabli.md` ; carnet des arbitrages P1-P15 :
`sprints/rendu/splatting/sprint_perspective_interieurs/conception/carnet_phase_A.md`.

## Décisions (Nico)
- **Perspective** : œil debout 170 cm, point de fuite au tiers droit, douce (fond ≈ 75 % de l'ouverture) ; une
  caméra par pièce, chaque objet cuit à sa place (le moteur ink fait déjà la perspective).
- **Trois lieux** : appentis = ressources ; **abri de jardin neuf** au pignon opposé, présent dès le départ = outils ;
  atelier = construire / entretenir / réparer, **un seul établi complet, à gauche**.
- **Objets d'établi** : pierre au kit de départ (affûter à l'abri) ; meule, étau, brosse, huile de lin (petites
  mécaniques sur l'outil ou le jardinier, jamais une plante), enclumette, lime (bulle) — au catalogue.
- **Un mini-jeu par action** (« pas juste cliquer ») : qualité `q` envoyée au moteur (déterminisme tenu), l'adresse
  compte (angle cible PAR OUTIL, force, régularité, juste emploi), jamais de dégât ; la main apprend, geste sûr à la
  maîtrise. Affûter = glisser la lame en jouant l'angle d'un geste ; tuteur = branche ébranchée au ras + base appointée.

## Suite
4 sprints, golden `bce813af…` intact : `sprint_abri_jardin` → `sprint_perspective_interieurs` →
`sprint_interieur_atelier` (réécrit, kickoffs D166 sous `supplante/`) → `sprint_minijeux_atelier`. Dettes à ouvrir au
sprint atelier ① : effet de la qualité du panier/tuteurs ; faux + battage à l'enclumette.
