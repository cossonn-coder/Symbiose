# ① Atelier des structures : bois scié + 2 témoins (porte de décision) — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_structures_maison_splats.md`
(§2 décisions S1-S9, §3.1), `tools/splat/README.md`, `tools/splat/cuire.js` (en-tête : variantes, couches,
lacets, `--paliers`, classes, `--liste | xargs -P`), `tools/splat/cuire_ecorces.js` + `recettes/ecorce.js`
(patron d'un matériau de ruban), `tools/splat/recettes/tapis_flanc.js` + `lib/flanc.js` (matériau vertical :
comment l'oblique gauche/droite de l'écran est traitée), `tools/splat/recettes/faune.js` (patron fabrique,
« la variante est un ÉTAT choisi par la vue »), `visuals/RubanTexture.cs` + `visuals/Ecorces.cs` (comment la vue
consomme une bande cuite), `visuals/CompostStructure.cs` et `visuals/SupportRenderer.cs` (dessins actuels,
dimensions en cm = source des tailles, à LIRE dans le C#, jamais recopiées — patron `portraits/table_cs.js`).
Golden attendu : **`bce813af…` INTACT**. Aucun fichier C# touché.

## Objectif
Prouver que les structures passent en splats lisibles à tous les paliers ×0,5→×32 :
1. **Matériau « bois scié »** pour le ruban (S5) : planche à fil droit, veinage, nœuds rares, bout scié ; tons =
   volume, orientation = normale ; 2-3 variantes ; cuit comme les écorces (u en travers, v le long en cm).
2. **Témoin 1 — bac à compost** : recette `structure_bac_compost` (caisse de planches ajourées, 34 × 34 cm,
   paroi 26 cm — valeurs lues dans `CompostStructure.cs`), faces dans les 2 obliques écran, intérieur vide.
3. **Témoin 2 — tuteur** : pas de recette de fût (c'est du ruban bois scié) ; une petite pièce de tête (pointe
   taillée) ; démontrer **deux hauteurs** (60 et 150 cm) servies par le même matériau, sans étirement.

Fabrique `tools/splat/recettes/structure.js` (une recette = `recettes/structure_<objet>.js`), noms de fichiers
d'atlas `struct_*` (D144 non fait).

## Planche de contrôle
`tools/splat/controle_structures.js` (patron `controle_faune.js`) : par palier où l'objet fait ≥ 3 px, le bac
dans les 2 obliques + le tuteur aux 2 hauteurs (ruban posé à la main dans la planche avec le matériau) + **le
dessin actuel** à côté pour comparer (capture `tools/capture_vm.sh` d'une scène où un bac et un tuteur sont posés :
gestes `-E composter@X,Y` / support, ou plan de test `-R` ; sinon rendu équivalent — consigner la méthode).
Sortie : `mesures/cs_*.png`.

## Mesures (porte de décision — écrire dans `00_etat.md`)
- Lisibilité à 4-8 px (bac ×0,5-×1) : se lit-il comme une caisse, au moins aussi bien que le dessin actuel ?
  Le bois scié se distingue-t-il de l'écorce ?
- Couture du ruban le long d'un fût de 150 cm à ×16 et ×32 (0 texel attendu, outil `couture_bois.js` ou équivalent).
- Temps de cuisson [VM, charge via `uptime` — jamais `ps`], poids PNG, taille d'atlas par palier (≤ 2048 × 16 384).
- **Extrapolation** à ② (≈ 12 recettes) + ③ (≈ 5 matériaux + 5 pièces) : durée murale et Mo git
  (`assets/splats/` 94 Mo avant, alerte 200).

**Porte** : témoins moins lisibles que le dessin actuel à 4-8 px, ou extrapolation > 12 h de cuisson ou > 60 Mo
git → **s'arrêter et consigner** (retour conception), sans contournement.

## Ne PAS faire
- Toucher la vue (C#). `data/code/`, `tools/simserver`, `test_epaisseur_500ans`, DeepSeek, `tools/splat/vendor/`.

## Fin
`00_etat.md` (compte rendu ① + verdict de porte), une ligne au README de `tools/splat`,
commit `feat(structures①) : …`.
