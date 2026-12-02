# ⑦ Portraits faune et champignons + encyclopédie — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (comptes rendus ②③④ : recettes disponibles),
`docs/rendu/splatting/conception_faune_champignons_splats.md` (§2 C3, §3.4), `tools/splat/cuire_portraits.js`
(rendu des portraits de plantes : palette pleine, lumière cuite, cadrage ortho, 240×240, fond transparent ;
`--manifeste`), `tools/splat/portraits/` (sculpteur, palette, états), `assets/portraits/portraits.json`,
`visuals/Portraits.cs`, `world/EncyclopediePanel.cs` (`AfficherFicheMono`, `AfficherFicheNiveaux`),
`world/WorldView.BancPortraits.cs`, `data/code/fields/faune_encyclo.py`, `data/code/sim/champignon_encyclo.py`
(LECTURE seule : les clés des fiches).
Golden attendu : **`bce813af…` INTACT**. Build vert, 0 avertissement.

## Objectif
36 portraits — 23 bêtes (`FAUNE_ENCYCLO`, lombric compris) + 13 champignons (`FICHES_CHAMPIGNON`) — rendus
**comme les portraits de plantes** à partir des recettes de ②③④ (bête en pose `repos`, rapace en vol, papillon
ailes ouvertes ; champignon au stade `ouvert`, touffe composée pour les cespiteux), couleurs pleines prises
des tables C# (`FauneSilhouettes`, `CarpophoreStyles`), cadrés sur le sujet (pas d'échelle commune).
Affichés en tête de la fiche mono-niveau (au-dessus du blurb), à échelle entière, filtre Nearest.

## À faire
1. Outil : étendre `cuire_portraits.js` (ou outil frère `cuire_portraits_faune.js` s'il dépasserait 300 LDC)
   pour les recettes faune/carpo ; parallèle `--liste | xargs -P`.
2. Manifeste : entrées indexées par la **clé de fiche** (lue dans les modules Python, jamais recopiée), dans
   `portraits.json` (section distincte) ou un fichier frère — au choix, justifié. Rien ne doit casser pour les
   plantes (même chargeur, `Portraits.cs`).
3. `EncyclopediePanel.AfficherFicheMono` : afficher le portrait unique (une seule image, pas de rangée de
   niveaux). Une fiche sans portrait → rien, jamais de crash.
4. Banc : `--capture-portraits=encyclo:<clé>` sur 3 bêtes et 2 champignons (dont un sosie) ; planche de
   contrôle des 36 dans `mesures/07_portraits.png`.

## Ne PAS faire
`data/code/` (lecture seule), `test_epaisseur_500ans`, DeepSeek, `tools/splat/vendor/` ; toucher aux portraits
de plantes (pas de recuisson). Aucun nom affiché en jeu ne change (les fiches nomment déjà).

## Fin
`00_etat.md` (compte rendu ⑦ + points F5), commit `feat(portraits⑦) : …`.
