# 2026-12-25 — Sprint NOURRITURE ET RACINES, codé, vérification à venir (epic sous-sol, 4 sur 7)

`/sprint-auto` dans `/epic sous-sol`, 5 tronçons, de nuit, sans Nico. Golden → `cc4d916c…` (①) → `b154a118…` (②) → `895fbf92…` (③), annoncés. Population `143a9e17…`. Vigueur 137/137. Pont 0.6.55.

## Livré
- ① Azote, phosphore et potassium existent à trois profondeurs. La pluie les descend, les arbres les remontent, l'allée se sent pauvre.
- ② Une terre froide retient son phosphore : les feuilles rougissent, puis reverdissent quand elle se réchauffe.
- ③ Les racines glissent vers la profondeur qui donne. Les graines transmettent des racines plus courtes ou plus profondes.
- ④ Le pont dit la nourriture des trois étages, les racines de chaque plante et la cause du pourpre. Bancs `lignees_racines`, `phosphore`, `arrosages`.
- ⑤ Les feuilles pourpres se voient, les plus vieilles d'abord, et cèdent la place aux vrais dégâts.

## Mesuré par les codeurs (le testeur juge à part) [graines 42, 7, 2026, une partie chacune]
- Gros arrosage rare : +8 % de racines profondes au banc ; sur un fond d'argile, −2,9 à −5,3 % au jardin (DEC-47).
- Lignée courte : +12 à +16 % de sucres par temps ordinaire ; la profonde gagne sur le sable un été sec, ou au pied des arbres (DEC-46).
- Pourpres au deuxième été : 42 à 56 % des plantes, surtout le trèfle, presque jamais montrées à l'écran ; le début de printemps, lui, est très rouge (DEC-45).
- La terre froide ne ralentit presque pas la pousse, contrairement à DEC-28.

## Appris
- Un banc sans arbres a fait croire qu'une lignée gagnait partout : le jardin a dit le contraire le lendemain. Mesurer au jardin avant de conclure.
- Mélanger une teinte rouge à un vert donne du kaki : la couleur se pose feuille par feuille.
- Une règle d'affichage se juge sur ce qui reste visible : le pourpre d'été cède au campagnol, présent presque partout.

## Reste
Vérification par le testeur, tri des découvertes (`sprint_nourriture_racines/00_etat.md`), DEC-44 à DEC-47 à confirmer à la recette.
