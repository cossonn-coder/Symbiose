# ② Anémomètre sur le faîtage + clôture du sprint — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (§①), `docs/joueur/interface/conception_fenetre_meteo_rose.md` §7,
`sprints/joueur/interface/sprint_fenetre_meteo_rose/00_etat.md` §⑥ (instruments, banc `-i`).
Code : `world/WorldView.Instruments.cs` (`BuildInstruments`, constantes `AnemometreDecalCm/AvantCm`),
`world/WorldView.Maison.cs` (~l. 138 : appel avec `apexA.Lerp(apexB, HouseNode.PosCheminee)`),
`visuals/HouseNode.Splats.cs` (`PosCheminee` 0,3, `_apexA/_apexB`, commentaire D146 l sur le tri du faîtage),
`visuals/AnemometreNode.cs`, `visuals/GirouetteNode.cs` (modèle : enfant de `_house`), `world/WorldView.BancInstruments.cs`,
`tools/capture_vm.sh`. Golden attendu : **`bce813af…` INTACT**. Filet : `dotnet build Symbiose.csproj`.
Ne JAMAIS lancer `test_epaisseur_500ans`.

## A. Déplacement
- L'anémomètre quitte `_objects` (sol devant la porte) et devient **enfant de `_house`**, ajouté après la maison
  comme le coq (peint par-dessus le toit). Pied = point du faîte à **~0,75 depuis `apexA`** (la souche est à 0,3) :
  constante nommée (ex. `HouseNode.PosAnemometre` ou dans `WorldView.Instruments.cs`). `BuildInstruments` reçoit
  aujourd'hui la souche ; lui passer aussi ce second point (ou `apexA`/`apexB`) — choisir le plus simple, vérifier
  que `apexA/apexB` sont bien dans le repère local de `_house` (c'est le cas de la souche passée au coq).
- `MondeCm` (risée) = centre de la maison, comme le coq. Retirer `ZIndex = ZObjet(…)` et les constantes devenues
  orphelines (`AnemometreDecalCm`, `AnemometreAvantCm`) ; mettre à jour les commentaires d'en-tête (« devant la
  porte » → « sur le faîtage ») dans `WorldView.Instruments.cs` et `AnemometreNode.cs`.
- Mât : pièce `anemometre_mat` inchangée (150 cm) ; si au banc il paraît démesuré sur le toit, le signaler (calibrage
  F5), ne pas recuire.
- Vérifier aux **4 orientations** : pied sur le faîte (pas en l'air, pas sous les tuiles), ne chevauche pas la
  cheminée ni le coq, visible à toutes les vues (avant, il était caché aux vues 2-3).

## B. Banc
`tools/capture_vm.sh -b smoke -i` (4 vues × vents) → planche `planche/instruments.png` dans le dossier de CE sprint ;
LIRE la planche ; consigner le verdict par vue au §② de `00_etat.md` [VM llvmpipe, n=1].

## C. Clôture du sprint
- `00_etat.md` : §② + **§F5** (checklist courte : ① gros soleil plein sans halo par beau temps, ciel nu ; ② nuages
  qui reviennent quand un composé approche, soleil voilé + halo inchangé ; ③ anémomètre sur le faîtage aux 4 vues,
  coupelles qui tournent ; ④ recliquer les liens des lettres de Gaston « regarder le ciel » et « dresser
  l'anémomètre » (D150 a)) ; REPRISE = F5 de Nico.
- `DETTE.md` D150 : (b) et (c) « faits côté code, F5 attendu » ; `BACKLOG.md` ; entrée `journal/` + ligne `journal.md`.
- Commit.

## Ne PAS faire
Toucher au moteur, au pont, au coq ; recuire l'anémomètre ; ajouter un chiffre (philo #5).
