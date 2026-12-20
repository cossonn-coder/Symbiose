# ② Cuisson — décor de l'appentis + outils DEBOUT de face (sprint INTÉRIEUR APPENTIS, D166)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_interieurs_splats.md` §3 et §6.
Pure cuisson (JS + assets). Golden **INCHANGÉ**. Pas de C# sauf, si nécessaire, le miroir de rangement
`visuals/SplatRangement.cs` (une famille neuve doit y être ajoutée comme dans `tools/splat/lib/rangement.js`).

## Objectif
Produire les pièces cuites de la scène frontale de l'appentis et les 11 outils incarnés vus DEBOUT de face.

## Contexte vérifié
- Chaîne : `node tools/splat/cuire.js <recette>` ; recettes sous `tools/splat/recettes/`, assets sous `assets/splats/`.
- `recette.soleilFixe` existe (FENÊTRE MÉTÉO ④) : UNE seule vue, soleil fixe. Patron d'une scène plate : `ciel_*.js`.
- Outils existants : `recettes/outil.js` + `outil_formes.js` + `outil_<nom>.js` (11 : secateur, coupe_branches, scie,
  greffoir, serpe, hache, pioche, beche, grelinette, arrosoir, broyeur), cuits COUCHÉS en iso, poses
  `manche`/`moignon`/`tete`/`tete_nette`/`tete_emoussee`, couches dont `metal` (rouille = teinte, `visuals/OutilNode.cs`).
- Échelle : 1 px d'art = 4 px écran ; pièce ≈ 480 × 270 px d'art ; largeur intérieure 300 cm ≈ 440 px d'art.
  Pièces cuites au palier ×8 et lues à 1 texel = 1 px d'art (patron `visuals/CielSplats.cs`). Si ce rapport ne
  tombe pas juste avec le palier ×8 de `cuire.js`, choisir le palier qui le donne et le CONSIGNER (échelle unique pour
  toute la pièce, le ③ et le sprint atelier la reprendront).

## À faire
1. **Outils de face** : une variante d'orientation « debout, vue de face, soleil fixe » des recettes `outil_*`
   (réutiliser les formes ; intention : ne pas dupliquer `outil_formes.js`). Mêmes poses et couches qu'au sol, pour
   que la vue compose les états comme `OutilNode`. Tête EN HAUT pour les longs manches (râtelier), suspendus pour
   les outils du mur (orientation de bon sens : sécateur pendu par l'anneau, scie par la poignée). Hache : plantée
   dans le billot (tête en bas, de biais) — une pose dédiée suffit.
2. **Décor en panneaux** (soleil fixe venu de la face ouverte, haut-gauche) : mur du fond en planches (pignon),
   pan de toit vu de dessous + poutre, sol de terre battue, **planche à outils** (crochets), **étagère**, **râtelier**,
   **billot**, **pierre à aiguiser**. Famille de rangement à choisir (`interieur`, neuve — l'ajouter aux deux miroirs).
3. **Porte de cuisson** : chaque pièce ≤ 30 min CPU [VM] ; au-delà, SCINDER (leçon D178 (f)). Lancer les cuissons
   longues en arrière-plan ; noter le temps mural et la charge (`uptime`).
4. **Planche de contrôle** (`tools/splat/controle_interieur.js` ou extension d'un contrôle existant) →
   `sprints/rendu/splatting/sprint_interieur_appentis/planche/decor_outils.png` : la scène composée (décor + outils à
   leur place, un outil rouillé, un émoussé, un manche cassé) à ×4. La LIRE : échelles cohérentes (sécateur ≈ 20 cm,
   bêche ≈ 110 cm, porte de maison pour repère si utile), outils reconnaissables, lumière homogène.
5. Mesurer le poids ajouté (`du -b`) et le consigner.

## Ne PAS faire
- Ne pas modifier les sorties des recettes existantes (vérifier à l'octet une pièce `outil_*` couchée HEAD vs après).
- Pas de fagots ni de stock (③). Pas de vue C# (④).

## Vérifier
Golden intact ; `dotnet build Symbiose.csproj` vert si un `.cs` est touché. `00_etat.md` §② : échelle retenue, liste des
pièces + attaches, temps de cuisson [VM, n=1], poids, écarts au kickoff.
