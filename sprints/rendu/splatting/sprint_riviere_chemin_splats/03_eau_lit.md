# ③ Eau de rivière au shader + lit en matériaux

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_riviere_chemin_splats.md` (R1, R3,
§3), puis `visuals/DecorLayer.Eau.cs`, `visuals/EauScintillement.cs`, `visuals/eau_mare.gdshader`,
`visuals/PuddleLayer.Eau.cs`, `visuals/TapisMateriaux.cs`, `visuals/tapis_sol.gdshader` +
`tapis_eau.gdshaderinc`.

## Objectif
La rivière de lisière cesse d'être 7 bandes d'aplats : **lit en matériaux de tapis** + **eau au shader** de la
famille mare, avec un **courant**.

## Modèle
- **Géométrie inchangée** : on garde l'axe sinueux `AxeLit` et la demi-largeur pilotée par `FacteurLit`
  (ligne d'eau du pont). Le tracé produit désormais (a) un ruban LIT (berge → berge) et (b) un ruban EAU.
- **Lit** : fond `sable_gravier` palette « gravier de rivière » (②), bandes de bord `terre_fine` palette VASE,
  haut de berge raccordé au tapis du secteur. Échantillonne `TapisMateriaux.Courant` (déjà résident, rechargé
  par palier) — ne PAS cuire de nouveau matériau.
- **Eau** : shader `eau_riviere.gdshader` ; factoriser ce qui est commun avec `eau_mare.gdshader` (rampe +
  Bayer 4×4, scintillement, rides au vent, ronds de pluie, glace) en un include partagé. **La mare ne doit pas
  changer d'aspect** (capture avant/après d'une mare, p. ex. banc de la mare vivante).
  - **Courant** : traits de reflet qui défilent vers l'aval (TIME), sens déterministe par secteur (hash du
    secteur), vitesse fixe calibrable (constante « placeholder F5 ») ; plus visibles au chenal qu'aux bords.
  - **Glace de bord** (R3) : lue de `weather.t_air` (snapshot, `serialize.py` ~l. 497). Sous un seuil nommé
    (p. ex. −2 °C) les bords se prennent, la bande gelée s'élargit avec le froid, **le chenal reste ouvert**.
    Uniform posée au snapshot, pas recalculée par image.
  - Pluie : ronds (`MeteoPlantes.Pluie`) ; vent : rides (même source que la mare).
  - Couleurs depuis `RampesDa.Matieres` (une seule source chromatique).
- **Un lot** (1 draw call) pour toute l'eau de rivière de la ceinture ; reconstruit seulement quand le décor
  l'est (changement de palier / snapshot qui change la ligne d'eau) — jamais par image.
- **Recouvrement** : ni les touffes de prairie du kit, ni les arbres ne doivent recouvrir l'eau. Vérifier au code
  comment le décor ordonne ses couches (`DecorLayer.cs` : `DrawTapis`, `EnHaut`, `DecorLayer.Devant.cs`) puis
  choisir : nœud intercalé, ou semis du kit qui évite la bande (patron `SurChemin`). Galets/roseaux de berge :
  inchangés ici (densifiés au ④).
- **Ancien rendu CONSERVÉ** : l'aplat actuel et `EauScintillement` restent dans le code, sélectionnés par
  l'interrupteur splats existant (Maj+F11 / `SYMBIOSE_SPLATS=0`, `PlantRenderer.SplatsActifs`). Rien n'est
  supprimé.

## Vérification
`tools/capture_vm.sh -b full -S 7 -z 1 -c 1000,2450` puis `-z 4` et `-z 8` (rivière sud) ; avec `-m "Pluie
prolongée"` ; avec `-v 3,0` (vent). Ouvre les PNG avec Read. Glace : si aucun moyen de forcer `t_air`,
documenter et laisser au banc du ⑥. Mesure le temps de reconstruction du décor (log existant) avant/après.

## Golden / build
Golden INCHANGÉ (vue). `dotnet build Symbiose.csproj` vert.

## Ne PAS faire
Pas d'ouvrages (④), pas de chemin (⑤). Pas de lecture/écriture moteur. Fichiers ≤ ~300 LDC (partials).
