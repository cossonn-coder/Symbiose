# 222 — 2026-12-10 — conception FENÊTRE MÉTÉO & GIROUETTE FIGÉE (D146 q/x, D54 a)

Doc : `docs/joueur/interface/conception_fenetre_meteo_rose.md`. Sprint :
`sprints/joueur/interface/sprint_fenetre_meteo_rose/` (6 tronçons, golden `bce813af…` intact).

Décisions de Nico :
- Encart météo refait en splats au grain du jardin à ×32 (densité 8, ×4), réductible en languette.
- Débloqué par une **lettre du vieux Gaston** arrivée au palier 1 `météo`, gagné en observant la pluie et son
  effet (survol pendant puis après une pluie, ou plante flétrie → pluie → redressée, premier venu) ; un lien
  « regarder le ciel » dans la lettre ouvre la fenêtre.
- La « rose des vents » devient une **girouette coq en métal sur la cheminée** (Atelier) ; **anémomètre** devant
  la porte au palier 2 `météo` (2ᵉ lettre de Gaston).
- **Principe général** : tout élément débloqué se voit dans le jardin ou la maison ; extension aux outils
  (saisir / reposer / ranger, usure) → D149, conception séparée.
- Vent : banc VM des sauts et plantes figées d'abord, remèdes sous portes.
