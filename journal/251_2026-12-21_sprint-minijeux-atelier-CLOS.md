# 2026-12-21 — Sprint MINI-JEUX DE L'ATELIER clos côté code (D185, série 4/4)

`/sprint-auto sprint_minijeux_atelier`. Détail, formules, mesures et checklist F5 de toute la série :
`sprints/joueur/gestes/sprint_minijeux_atelier/00_etat.md`.

## ① moteur
`sim/mains.py` : par action, la tolérance s'élargit à la répétition ; au palier 3 du savoir-faire, le **geste sûr** en un clic. Savoir neuf
`entretien-des-outils`. Pont 0.6.46.

## ②③④⑤ vue
- Cadre commun `world/MiniJeu.cs` : un médaillon sur la pièce ; la commande ne part qu'à la fin, Échap et clic droit n'envoient rien.
- Affûter (angle, allure), emmancher (étau, plane, maillet, cheville), dérouiller, huiler, tresser (dessus, dessous), tailler des tuteurs (ébrancher au
  ras, appointer). Le geste donne une qualité `q` ; aucune jauge, tout se lit sur la matière.
- Refus déjà connu du pont (pas d'osier, pas de fagot, tuteurs déjà taillés) : dit tout de suite, sans faire jouer.
- À l'abri, la bulle du panier et celle des tuteurs disent le soin mis (« serré », « mal ébranchés »…).

**Décision de Nico (2026-12-21)** : après l'affûtage, les mots suivent le fil obtenu. C'est la seule prise pendant ce sprint.

## Dettes
D185 close côté code. **D190** ouverte : reliquats des mini-jeux (gestes joués pour rien, mots, dessin). D188 (effet de la qualité) et D189 (faux) restent.

Golden `bce813af…` intact, build C# vert. **F5 de toute la série attendu** ; ni la main humaine, ni le succès du geste sûr n'ont été vus au banc.
