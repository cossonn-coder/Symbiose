# 2026-12-17 — F5 partiel de FINITIONS INVENTAIRE, sprint archivé

Nico a joué le F5 de `sprint_finitions_inventaire` (rapport C : pont 0.6.38, HD 4600, seed 7).

- **Validés** : une seule surbrillance, cases distinctes des gestes, clic droit qui désarme,
  « Prendre » qui met en main et arme le geste, panier offert (3 cases), clic sur un outil rangé,
  pignon aux 4 vues, gestes de l'automate à taille constante.
- **Non tenus** : le curseur ne montre pas l'outil tenu ; un outil posé près d'une plante est encore
  ramassé automatiquement (le correctif n'avait été vérifié qu'au banc).
- **Bugs neufs** : la hache prise à l'Atelier abat toute la forêt d'un coup ; le broyeur est mis
  d'office dans le panier en osier.
- **Design** : sous l'abri il n'y a pas la place de lire les outils et les arbres devant restent
  opaques → les onglets doivent prendre tout l'écran et montrer la pièce, objets cliquables (D166).

D163 et D167 fermées (`DETTE_ARCHIVE.md`) ; reliquats en **D172** ; D166 enrichie. Sprints
`sprint_finitions_inventaire` et `sprint_appentis_visible` archivés sous `sprints/_clos/`.
Suite : `/conception D172`, puis `/sprint-auto sprint_atelier_batiment`.
