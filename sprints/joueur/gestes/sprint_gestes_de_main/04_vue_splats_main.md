# ④ Vue — la main se crispe (5 états), la plante se tend et plie (splats)

Conception : `docs/joueur/outils/conception_bornes_outils.md` §3.4. C# + recettes splats.
Golden **intact**. Filet : `dotnet build Symbiose.csproj`. F5 = Nico. Prérequis : ③.

## Contexte (à revérifier)
- Splats : recettes `tools/splat/recettes/`, cuisson `tools/splat/cuire.js` /
  `cuire_icones.js`, contrôles `controle_icones.js` ; README `tools/splat/README.md`.
- Curseur : `world/WorldView.Curseur.cs` (images de curseur précuites).
- Flexion de plante : poses de vent précuites (`visuals/PlantRenderer.Wind.cs`, 8 poses) —
  piste de réutilisation pour la tension, à confirmer au code.

## À faire (intention)
1. **Main en 5 états** (ouverte → crispée), cuits en splats dans la DA, branchés sur l'état de
   force de ③ (curseur).
2. **Tension de la plante** pendant le maintien : elle se tend puis plie selon la force ; au
   palier « déforme » on la voit plier franchement, au palier « arrache » elle cède. Aperçu
   purement visuel (le moteur ne tranche qu'au relâchement). Réutiliser les poses de flexion
   si possible plutôt que recuire chaque plante ; signaler sinon.
3. **Banc F5** : plan qui tire un pissenlit en sol humide et en sol sec, une branche fine,
   un chêne (refus), pince une pointe ; captures PNG lues ; §F5 dans `00_etat.md`.
4. **Clôture** : DETTE.md (D165 close côté code ; dettes ouvertes : bornes des autres outils,
   recherche au catalogue), BACKLOG.md, journal, `00_etat.md` final.

## Ne PAS faire
Toucher au moteur/pont. Barre ou chiffre en jeu normal.
