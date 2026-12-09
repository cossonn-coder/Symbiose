# ④ Sol retravaillé + allées en dalles/gravier (P2, D146 c, d) — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_passe_pixelart.md` (§2 P2, §3.3),
`docs/rendu/splatting/conception_sol_meteo_splats.md` (E1 tapis pavables + kit de pièces éparses, E7),
lignes **D146** de `DETTE.md`, `visuals/TapisMateriaux.cs`, recettes `tools/splat/recettes/tapis_*.js` et
`sol_*.js`, planche `sprints/meta/outillage/sprint_rapport_perf/planche/sol_x*.png`.
Golden attendu : **`bce813af…` INTACT**.

## Objectif
1. **Sol nu lisible comme nu** (D146 c « le sol a l'air paillé partout ») : trouver au code quelle(s)
   recette(s)/pièce(s) habillent un plot SANS paillis (tapis `terre_fine` / `terre_motteuse`, fragments,
   mottes ?) et quel état du snapshot choisit le tapis ; le sol nu = terre fine, grain discret, presque uni à
   ×1-×4 ; la matière fibreuse n'existe QUE là où le moteur dit paillis/litière (philo #5 : l'indice dit la
   vérité). Ne PAS changer la lecture de l'état côté moteur.
2. **Galets** (« tas de patates ») : plus rares, **anguleux** (polyèdres à 4-6 faces vus de dessus, pas des
   ellipsoïdes), en aplats (ton par élément du ③). Densité par plot à régler sur planche.
3. **Allées** (D146 d, « espaces entre tuiles vert uni, c'est moche ») : les chemins de 50 cm entre tuiles
   (non simulés, cf. `CLAUDE.md` échelle spatiale) reçoivent un tapis de **dalles de pierre** ou de **gravier**
   (partir de `tapis_sable_gravier.js` ; dalles = nouvelle recette). Choisir l'un, ou dalles près de la maison
   et gravier ailleurs, et le justifier. Localiser au code ce qui peint aujourd'hui ce vert uni.
4. **Planche avant/après** sol + allées (×1 → ×32), lue (Read) et commentée dans `planche/README.md`.

## Vérification
- Banc `sol_canvas` : un plot nu et un plot paillé côte à côte se distinguent à ×1 et ×4 (décrire).
- Poids et VRAM tapis (rapport C) avant/après dans `00_etat.md`.
- `dotnet build` vert ; golden `bce813af…`.

## Ne PAS faire
- Simuler les allées (elles restent décor).
- Toucher `data/code/` ou le pont.
- Lancer `test_epaisseur_500ans`.
