# 2026-12-21 — Sprint ABRI DE JARDIN clos côté code (D185, série 1/4)

`/sprint-auto sprint_abri_jardin`.

## ① moteur + pont (0.6.44)
`sim/abri_lieu.py` : abri 300 × 150 cm pris sur l'emprise, au pignon opposé à l'appentis ; `ranger` par défaut à l'abri ;
pierre à aiguiser au kit de départ, requise pour affûter à l'abri.

## ② vue
- Splats neufs `abri` (cabane fermée à clin, porte en Z, toit de feutre sur liteaux, 4 lacets) — cuisson 162 min CPU [VM, n=1].
- `visuals/AbriNode.cs` + `world/WorldView.Abri.cs` : corps de la maison rogné des deux côtés, outils rangés couchés sous
  l'avant-toit, ombres des plantes reçues (boîte), clic → onglet « Abri » (`AppentisPanel` en mode abri, avec « Prendre »).
- Banc : `tools/capture_vm.sh -b full -X -o DIR` → `abri_o{v}_*.png`.

Golden `bce813af…` intact, build C# vert. F5 en fin de série (checklist au `00_etat.md`).
