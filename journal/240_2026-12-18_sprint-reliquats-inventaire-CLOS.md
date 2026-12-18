# 2026-12-18 — sprint RELIQUATS INVENTAIRE (D172) clos côté code

Conception `docs/joueur/outils/conception_reliquats_inventaire.md`. Pure vue C#, golden
`bce813af…` intact, pont 0.6.38 inchangé.

- **① interaction** (commit `81a8b1c4`) : ramasser un outil au jardin ou cliquer sa case
  **arme son geste principal** (le curseur devient l'outil, avec son usure) ; outil en main, le
  clic gauche applique **toujours le geste**, même sur un outil posé (pour ramasser : clic droit
  puis clic gauche) ; mains libres, l'objet cliquable sous la souris **s'allume** (losange du
  plot) ; inventaire plein, l'outil cliqué **se soulève et retombe**. Boîte aux lettres et abri
  alignés sur la même règle (mains libres).
- **② banc** : `world/WorldView.BancReliquats.cs`, joué en fin du banc des finitions
  (`tools/capture_vm.sh -b full -X`), vrais événements souris ; images `reliquats_*.png`. Les
  5 plans tiennent R1-R4 (survol → sécateur seul surligné ; clic → en main, geste `couper`,
  curseur sécateur ; `couper` armé sur l'arrosoir posé → arrosoir resté au sol ; clic droit puis
  gauche → ramassé ; mains pleines → refus, soulevé ~4 px [ralenti ×10 VM] puis retour à 0).

Remarque au banc (non corrigée) : l'info-bulle de la plante voisine reste affichée pendant
qu'un outil posé est surligné. F5 attendu (§F5 de `sprints/joueur/outils/sprint_reliquats_inventaire/00_etat.md`).
Suite : `/sprint-auto sprint_atelier_batiment`.
