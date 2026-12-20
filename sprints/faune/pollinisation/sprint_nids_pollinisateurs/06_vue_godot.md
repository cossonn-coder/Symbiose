# ⑥ Vue Godot — hampes, bouchons de terre, nichoir, overlay NID (sprint NIDS POLLINISATEURS, D177)

Lire d'abord : `CLAUDE.md`, `00_etat.md` de ce dossier (clés de pont ajoutées par ①-④),
`docs/faune/pollinisation/conception_nids_pollinisateurs.md` §4-5. C# + éventuelle cuisson splats. Golden
**INCHANGÉ** (aucun changement moteur ; si le pont doit bouger, +1 patch sur la version COURANTE).

## Objectif
Le jardin d'hiver montre ses tiges sèches ; les cannes occupées se voient ; le joueur peut couper une hampe,
poser son nichoir et voir où ses pollinisateurs peuvent nicher en mode debug.

## À faire
1. **Hampes sèches** dessinées depuis le snapshot (position, espèce, hauteur) : silhouettes sèches brun-paille,
   fines, au style du jardin actuel (splats ou procédural, suivre ce qui dessine aujourd'hui les plantes et le
   décor — vérifier `visuals/` et `world/WorldView*.cs`). Ombres au soleil comme le reste.
2. **Bouchons de terre** : sur les hampes et le nichoir `occupee`, l'extrémité des tiges/cannes fermée d'un point
   terre. Indice visuel seul, **aucun chiffre** (philo #5).
3. **Nichoir en cannes** : objet posé dessiné (fagot de cannes sous un petit toit), pose depuis l'interface comme
   les autres objets posables (suivre le patron existant de pose) ; cannes visibles dans l'appentis.
4. **Couper une hampe** : le geste `couper` vise aussi une hampe sous la souris (envoyer la cible au pont).
5. **Overlay debug F6** : couche « nid » (osmie / bourdon) dans `visuals/FieldOverlay.cs`, si le pont expose la
   grille ; sinon l'exposer côté pont en lecture pure (+1 patch).
6. **Banc F5** : un monde de banc (suivre `tools/capture_vm.sh` et les bancs existants) avec hampes en hiver, une
   hampe occupée, un nichoir posé ; captures VM.
7. `dotnet build Symbiose.csproj` vert. Rédiger le **§F5** (checklist pour Nico) dans `00_etat.md`.

## Ne PAS faire
- Pas de chiffre ni de jauge de couvain. Pas de neige retenue (dette). Pas de GDScript.

## Vérifier
`dotnet build` vert ; `python3 -m tests.test_golden` (hash inchangé) ; captures du banc ; §F5 écrit.
Clore le sprint : `00_etat.md`, `journal.md` (+ entrée `journal/`), `BACKLOG.md`, `DETTE.md` (D177 close côté code).
