# 2026-12-10 — sprint CUISSON CADRÉE (D146 t) CLOS côté code

`/sprint-auto sprint_cuisson_cadree` (①②④ faits, ③ sauté (porte fermée [VM])). Doc :
`docs/rendu/splatting/conception_cuisson_cadree.md` §8 ; état et F5 :
`sprints/rendu/splatting/sprint_cuisson_cadree/00_etat.md`. Pure vue C# + outillage, golden `bce813af…` intact.

- **① Outillage** : ligne « pire fenêtre » (cause) par palier au rapport C, ventilation peints / réservés vides /
  hors cadre, banc de pan `--capture-banc-pan` (`capture_vm.sh -N`). Le pinceau de cuisson est compté dans
  « plantes _Draw », pas dans « cuisson (file) » (écart de prémisse).
- **Portes** : ② ouverte (réservés vides 72-75 % sous vent [VM llvmpipe, n=1]) ; ③ fermée (à-coups de pan
  dominés par le pinceau CPU, recadrer recuirait au pan → contraire au critère fluidité).
- **② Poses réservées = atteignables** (`PlantBaker.Begin`, hystérésis) : réservés vides → 0 %, rectangles ×16
  210 → 42 Mo, pire fenêtre immobile ×16 863 → 213 ms [VM, n=1] ; p95 du pan ×16 424 → 500 ms [VM, n=1,
  charges différentes], à relire au PC.
- **③ sauté**, aucun code, kickoff conservé : rouvrable si le rapport C du PC montre des à-coups dominés par le
  rendu / les pages neuves.
- **Dette** : D146 (t) partiellement résolu ; reste = pinceau CPU au pan (à concevoir). Aucune dette neuve.
- **Suite** : F5 de Nico (rapport C ×8/×16/×32 immobile + pan, rapport Z, vent qui forcit/faiblit à ×16).
