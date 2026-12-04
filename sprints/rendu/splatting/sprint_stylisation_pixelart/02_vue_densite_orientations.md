# ② Vue : densité, agrandissement, atlas par orientation de vue, shaders — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (verdict du ①, format des 4 orientations), 
`docs/rendu/splatting/conception_stylisation_pixelart.md` (§3.1, §3.2), `world/WorldView.Camera.cs`
(`DensiteMax`, `Densite`, `Agrandissement`, `ZoomDensite`, rotation `_orientation`), le journal du ① de
`sprints/rendu/splatting/sprint_passe_pixelart/00_etat.md` (règle ÉCHELLE vs SEUIL, liste des lecteurs de
`ZoomDensite`), `visuals/SplatPlanches.cs`, `visuals/palette_indexee.gdshader`.
Golden attendu : **`bce813af…` INTACT**. Filet : `dotnet build Symbiose.csproj` vert.

## Objectif
La vue affiche le nouveau format : pixel de dessin 4 px écran dès ×2, ×16/×32 agrandis, bon jeu d'atlas selon
l'orientation de vue, ton cuit lu tel quel.

1. **Table densité** (§3.1) : `Densite(z)` = z pour z ≤ 1, z/2 pour 2 ≤ z ≤ 8, 4 au-delà ; `Agrandissement`
   suit (2 dès ×2, 4 à ×16, 8 à ×32). Une seule règle, lue par tous ceux qui lisent déjà `ZoomDensite` (le ① de
   la passe pixel-art les a recensés) ; les SEUILS restent sur `CurrentZoom`. Vérifier le banc ×64
   (`WorldView.BancX64.cs`).
2. **Atlas par orientation de vue** : charger le jeu correspondant à `_orientation` ; tourner la vue (touches
   D35) recharge/invalide les pièces (comme un changement de palier). Un seul jeu en mémoire à la fois.
3. **Shaders** : plus de modelé par orientation — ton → palette seulement (`palette_indexee`, et les autres
   shaders qui le font : `decor_indexe`, `tapis_sol`, `objets_sol` — vérifier au code lesquels modulent). Les
   familles pas encore recuites (③④) doivent rester lisibles pendant la transition : soit l'ancien chemin reste
   actif pour l'ancien format, soit on vérifie qu'elles passent en « plat » sans casse — choisir et le noter.
4. **Mesures** (rapport C, touche C, `tools/capture_vm.sh -e`) : précuisson par famille et VRAM à ×1, ×8, ×32,
   banc `full` [VM, n=1, charge `uptime`], avant/après → `00_etat.md`.
5. **Captures** : `tools/capture_vm.sh -b full -z N -c 1000,1500 -w 14 -v 0 -n 200` aux 7 paliers et en
   orientation 0 et 2 (`-r`) ; lire (Read) ×2, ×8, ×32 ; constat dans `00_etat.md`.

## Ne PAS faire
- Recuire (③④). Toucher `data/code/` ou le pont.
- Supprimer les capsules d'ombre (c'est le ⑤).
- Lancer `test_epaisseur_500ans`.
