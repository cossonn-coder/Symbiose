# 2026-12-17 — Sprint FINITIONS INVENTAIRE clos côté code (D163 + D167)

`/sprint-auto sprint_finitions_inventaire` — correctif inséré entre `sprint_appentis_visible` et
`sprint_atelier_batiment`. Conception : `docs/joueur/outils/conception_finitions_inventaire.md`.

## ① inventaire (pont 0.6.38) — `a4fa3ba3`
- Bug ramassage (D6) : un geste armé sur une plante/un pot passe avant l'outil voisin ; rayon de clic
  outil 35 → 15 cm centré sur la silhouette. L'automate n'y était pour rien.
- Curseur = l'outil armé avec son usure, point chaud par outil (D2) ; cases d'inventaire en poche de
  cuir, plus de surlignage (D3) ; clic droit jardin = désarmer (D4) ; « Prendre » à l'onglet Atelier
  arme le 1ᵉʳ geste **débloqué** de l'outil (D5) ; option « Panier offert (test) » (D7).
- Banc `world/WorldView.BancFinitions.cs`.

## ② appentis & automate — `ec503cae`
- Vrais outils (pièces cuites, usure) couchés sous l'abri sur 2 rangs ; clic → en main + geste armé (D1).
- Pignon (D8) : cause = bout de faîte choisi « le plus proche à l'écran », faux sur le corps raccourci ;
  choix désormais en monde (`HouseNode.CoteApex`).
- Gestes de l'automate à taille écran constante (×2) à tous les paliers (D9).
- Disposition des outils provisoire : broyeur qui masque des longs (vue 2), manche sur le tas (vue 1).

Golden `bce813af…` intact sur les 2 tronçons, build C# vert. Refactor auto-léger : rien à scinder
(max `SimBridge.cs` 359 LDC 🟡 préexistant). F5 attendu : §F5 ① et ② de `00_etat.md`.
