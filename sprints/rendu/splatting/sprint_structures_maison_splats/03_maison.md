# ③ Recettes de la maison : matériaux de mur et de toit + pièces (porte atlas ×32) — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (compte rendu ①), `docs/rendu/splatting/conception_structures_maison_splats.md`
(§2 S2, §3.2), `visuals/HouseNode.cs` (EN ENTIER : repère (u,v) `QuadPoint`, `DrawWall` assises/moellons,
chaînages, `DrawGableCladding`, `DrawOpenings`/`DrawWindow`/`DrawDoor` = positions des baies, `DrawRoof`/
`DrawRoofPane` rangs d'écailles, lucarne, cheminée), `world/WorldView.Maison.cs` (géométrie : dimensions du
moteur, hauts de mur ~0,62·hauteur, faîte, croupes), `tools/splat/recettes/tapis_flanc.js` + `lib/flanc.js` +
`cuire_tapis.js` (matériau vertical), `tools/splat/lib/tore.js`.
Golden attendu : **`bce813af…` INTACT**. Aucun fichier C# touché.

## Objectif
1. **Matériaux verticaux pavables en 2D** (u le long du mur ET v vers le haut — le flanc ne pave qu'en u : étendre
   la lib, sans casser le flanc existant), cuits dans le repère du mur, dans les **2 obliques écran**, par palier :
   `maison_mur_moellons` (granite, joints chaux, variété rousse au hash), `maison_mur_chainage` (bande verticale de
   pierres harpées, pavée en v), `maison_mur_essentage` (écailles d'ardoise du pignon ouest).
2. **Toit** : `maison_toit_ardoise` (rangs d'écailles, pureau serré) cuit dans le plan d'un pan incliné. La pente
   vient de la géométrie (`WorldView.Maison`) : **vérifier au code** combien de plans distincts (2 grands pans +
   2 croupes × 4 orientations) se ramènent à des cuissons communes ; si une cuisson par oblique ne suffit pas,
   cuire par pente-type (4 max) et le consigner.
3. **Pièces** (`maison_fenetre`, `maison_porte`, `maison_lucarne`, `maison_cheminee`, `maison_faitage`) aux tailles
   relatives actuelles des baies pour la maison par défaut 8×8×6 m ; dans les 2 obliques.
4. Palette indexée : couches par matériau (granite, chaux, ardoise, brique, menuiserie, vitre), orientation cuite =
   normale de la face (le soleil réel l'éclairera au ⑤).

## Porte atlas (écrire dans `00_etat.md`)
- Taille d'atlas par matériau et par palier, ×32 compris (≤ 2048 × 16 384) ; période ≤ 1 m, divisée par 2 si
  ça déborde (règle de (e)) ; variantes à bord commun 4 → 1 selon le palier.
- Couture des matériaux (0 texel attendu), au flanc ET au pavage vertical.
- Planche de contrôle : un pan de mur 2 m × 2 m + une fenêtre + un coin de toit par palier, à côté de la capture
  actuelle (`tools/capture_vm.sh -z N -c <centre maison>`). Lisible « maison normande » dès ×0,5 ?
**Porte** : un matériau qui ne tient pas sous la limite même à période 25 cm, ou une maison illisible à ×0,5-×1
→ **s'arrêter et consigner** (retour conception).

## Ne PAS faire
- La vue C# (⑤). Modifier `tapis_flanc` au point de changer ses octets cuits (vérifier sha256 avant/après si la lib
  est touchée). `data/code/`, `tools/simserver`, `test_epaisseur_500ans`, DeepSeek, `vendor/`.

## Fin
`00_etat.md` (compte rendu + verdict de porte), commit `feat(structures③) : …`.
