# 254 — 2026-12-22 — Conception D137 FIGÉE : la récolte gardée

`/conception D137`, reprise après D192. Doc : `docs/joueur/gestes/conception_recolte_gardee.md`.

## Décisions (Nico)
- Ce qu'on prend quitte la plante ; la réserve se perd ; sécher et extraire des graines à l'appentis.
- Un clic = un fruit, la maîtrise en prend davantage, au même prix par fruit.
- Troc avec les voisins par colis, contre du travail sur une tâche, des outils ou des récoltes d'ailleurs.
- Le don automatique de graines à l'automne reste (contre la reco) : extraire est un plus.
- Panier jusqu'à 60 de travail, voisin servi 4 semaines, un coup de main à la fois : provisoire, à revoir au F5.
- Trois sprints en série.

## Constat
Poivron, haricot et myrtille n'ont pas de fruits comptés au moteur : cueillis par brins, vrais fruits en dette.

## Suite
`sprint_economie_vigueur` d'abord, puis `sprint_recolte_gardee` (6 tronçons, dont un pour l'automate, golden `bce813af…` intact).
