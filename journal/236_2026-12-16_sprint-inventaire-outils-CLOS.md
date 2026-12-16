# 2026-12-16 — Sprint INVENTAIRE DES OUTILS clos côté code (D153, série ①/9)

`/sprint-auto sprint_inventaire_outils` — retour F5 de D149 : l'outil ramassé reste sur soi.

## ① moteur + pont (0.6.36)
Lieu neuf `porte` ; capacité 2 (+1 panier) ; saisir ne repose plus rien (refus « les mains pleines ») ;
`poser_outil {outil, x_cm, y_cm}` (point MONDE, 0 Vigueur) ; `ranger_outil {outil?}` ; le geste ARME
l'outil porté ; un outil porté ne rouille plus. `reposer_outil` gardé, obsolète.

## ② vue
- Changer de geste ne repose plus rien ; armer un geste dont l'outil est rangé le saisit (refus si plein).
- Palette : grisé seulement si l'outil n'est pas sur soi (« au jardin », « rangé », « à la boîte aux lettres »).
- Inventaire visible (`world/CaseOutil.cs`, `world/WorldView.Inventaire.cs`) : une rangée de cases sous la
  palette (autant que `capacite_outils`), icône dans son état d'usure, l'outil armé surligné, cases vides.
- Poser : glisser une case sur le jardin, ou clic droit → « Poser au sol » (clic suivant = le point ; clic
  droit annule) ; « Ranger à l'Atelier » depuis le même menu (et depuis l'onglet Atelier pour tout outil porté).
- Curseur : l'outil ARMÉ (celui du geste courant s'il est porté, sinon le tenu).
- Banc : `tools/capture_vm.sh -b full -X` joue d'abord `inventaire_0/1/2/refus/cap3/pose.png` + `pose_sol_x4.png`.

Golden `bce813af…` intact, build C# vert. F5 attendu (checklist dans `00_etat.md`).
