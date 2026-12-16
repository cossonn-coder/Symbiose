# 2026-12-16 — Sprint RETOUCHES RIVIÈRE & CHEMIN (D157) CLOS côté code (①→⑤)

Sprint : `sprints/rendu/splatting/sprint_retouches_riviere_chemin/` · conception
`docs/rendu/splatting/conception_retouches_riviere_chemin.md`. Exécuté par `/sprint-auto`. Retours F5 de D155.
Golden **`bce813af…` intact** aux 5 tronçons, build C# vert, pont inchangé (0.6.35).

## Tronçons
- ① `011198be` — Python : le chemin ne part jamais d'une falaise (tirage au hash gardé, glissement horaire au
  prochain bord non-falaise) ; 184 graines sur 1000 glissent [graines 0-999] ; banc `chemin_falaise` devenu témoin ;
  `test_boite_chemin` 7/7.
- ② `70073dbf` — recettes : passerelle à 2 garde-corps ajourés symétriques ; lampion (éteint, 2 poses) cuit ×0,5→×8.
- ③ `47a317bc` — vue : piste forestière effacée (ruban splats 180 cm, évasement 30 cm, 2 traces intermittentes au
  bruit monde), lampions en diagonale aux bouts de la passerelle, marches en dormance (`MarchesActives=false`).
- ④ `5d0a5e1f` — vue : rivière bord à bord (lit + eau + berges prolongés dans les carrés de coin) + confluence
  (principale au rang `SeedSecteur`, affluent arrêté rive par rive sur l'axe, courant forcé) ; maille ×4 +3 % temps
  [VM, n=2].
- ⑤ — banc F5 `rivieres_confluence` (rivières N + E), planche VM relue, perf, §F5 15 points.

## Mesures
- Perf ×4 banc `chemin_riviere` : 11,5 FPS / 58 draw calls au centre passerelle [VM llvmpipe, n=8, charge 1,3] ;
  7,4 FPS / 60 draw calls au centre maison [VM, n=8, charge 3,5] ; D155 : 10,0 / 58 [VM, n=8] → draw calls
  inchangés.

## Décisions en route (agent, à juger au F5)
- `CheminLargeCm` gardé à 220 (aplats, dégagement des arbres, mare) ; seule la piste splats passe à 180.
- Tronçon de coin d'un affluent peint dans la tranche de la principale ; arrêt sur l'axe par rive.
- Sens des ouvrages (seuil, rigole) sur un affluent NON forcé.

## Reste
F5 : 15 points au §F5 de `00_etat.md`. Défauts ouverts : carré de coin intérieur entre deux rivières en aplat uni
(pré-existant, devenu visible) ; résidus de gravier au coin graines 7 / 13 ; rose des vents (D146 (x)).
