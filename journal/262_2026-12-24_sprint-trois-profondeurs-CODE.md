# 2026-12-24 — Sprint TROIS PROFONDEURS, codé, vérification à venir (epic sous-sol, 2 sur 6)

`/sprint-auto` dans `/epic sous-sol`, 6 tronçons. Golden `5f4df380…` → `5dabf913…`, re-figé trois fois (①②③), chaque fois annoncé. Population `898ac9cf…` → `28f6db08…`. Pont 0.6.52.

## Livré
- ① Chaque graine de monde a son relief et son sous-sol : terre profonde, argile à faible profondeur, roche.
- ② L'eau vit sur trois étages (0-20, 20-60, 60-200 cm). L'excès descend et sort par le fond.
- ③ Les plantes boivent là où sont leurs racines : l'herbe a soif avant l'arbre, et la soif se lit sur l'eau vraiment reçue.
- ④ L'arrosoir verse ses 10 litres. La sphaigne et le rossolis vivent au sud de la mare, la mare baisse l'été sans sécher.
- ⑤ Le pont dit l'eau des trois étages ; on peut commander le temps qu'il fait ; banc `deux_terres`.
- ⑥ La terre se voit sombre (mouillée), claire ou craquelée ; F6 montre les trois étages ; l'info-bulle dit quand la terre est sèche jusqu'au fond.

## Mesuré par les codeurs (le testeur juge à part)
- Racines courtes flétries 2, 3 et 4 semaines avant les arbres [graines 42, 7, 2026] ; 82, 93, 96 % des herbes redressées après la pluie [mêmes graines].
- Sol mouillé 13,9 % plus sombre que trois semaines sèches plus tard [6 zones, graine 42].
- Rives trop sèches sur deux tuiles : 80 et 84 % pour 90 % demandés [graine 7]. Le testeur tranche.
- Tick sur cinq ans : +14, +29, +28 % [VM, graines 42, 7, 2026], parce que le jardin porte plus de plantes. À tenir au sprint de la relève (DEC-3).

## Appris
- Donner de l'eau en profondeur garde plus de plantes en vie, donc coûte du calcul : le budget se juge par plante ET au total.
- Le voile gris de la pluie cache un sol assombri : une couleur se règle sur l'image finie, pas sur la teinte choisie.
- L'argile fabriquait des marais loin de la mare : seule une tuile qui a une source porte une nappe.

## Reste
Vérification par le testeur, puis tri des découvertes (`sprint_trois_profondeurs/00_etat.md`). Points à l'écran : tableau « À regarder à la recette » de `epic_sous_sol/00_epic.md`.
