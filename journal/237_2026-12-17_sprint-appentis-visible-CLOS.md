# 2026-12-17 — Sprint APPENTIS VISIBLE clos côté code (D153, série ②/9)

`/sprint-auto sprint_appentis_visible` — l'appentis devient un lieu du monde, visible au pignon.

## ① moteur + pont (0.6.37)
`sim/appentis_lieu.py` : appentis 300 × 150 cm pris sur l'emprise de la maison, contre le pignon est ou
ouest (hash du seed) ; lieu rangé `atelier` → `appentis` (migration douce) ; on y range et on y affûte, on
n'y construit rien (« il te faudrait un atelier »). Pont : `world.appentis`, `player.appentis.tas`.

## ② vue
- Splats neufs `appentis` (abri à un pan d'ardoise, 4 lacets) et `appentis_tas` (maigre/moyen/gros).
- `visuals/AppentisNode.cs` : abri tourné hors de la maison, tas selon le pont, outils rangés pendus à la
  sablière (icône dans leur état d'usure). Clic sur l'abri → onglet Appentis.
- Décision de vue : le corps de la maison est raccourci de 1,5 m côté appentis (sinon la boîte des murs
  cachait l'abri) ; ombre portée et clic du hub gardent l'emprise du moteur. À valider au F5.
- Banc : `tools/capture_vm.sh -b full -X DIR` → `appentis_o{v}_*.png`.

Golden `bce813af…` intact, build C# vert. F5 attendu (checklist dans `00_etat.md`).
