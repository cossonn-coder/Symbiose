# ③ Objets posés, objets en main, pastilles de réglage — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (①②), `docs/rendu/splatting/conception_icones_splats.md` §2 (I5, I6),
§3, §5 ; `visuals/icones/IconesStructures.cs`, `IconesCompost.cs`, `visuals/icones/ObjetsEnMain.cs` +
`world/WorldView.ObjetEnMain.cs` (consommation), `world/ReglagePastille.cs` (formes Graine/Substrat/Paillis/Vide,
`_Draw`) + `world/WorldView.Reglages.cs` (d'où viennent l'espèce et ses couleurs, ~l.173 ; substrats ; natures de
paillis via `MulchLayer.CouleurNature`) ; recettes (d) `recettes/structure_*.js`, (c) `faune_abeille.js`,
(a) `fruit_*`, `tete_*`, `feuille_*`, (e) `tapis_*` ; `tools/splat/cuire_portraits*.js` / `portraits/` (comment
les portraits de (a) obtiennent la fiche d'une espèce : MÊME source à réutiliser, jamais une table recopiée).
Golden attendu : **`bce813af…` INTACT**.

## Objectif
1. **Objets posés** (familles structures + compost, ~17 verbes) : icône = la recette du jardin (d)/(c)/(e)
   importée, vue comme au jardin (I6), cadrée 16 px. La ruche de l'icône = la ruche du jardin.
2. **Objets en main** (`ObjetsEnMain.Grilles`) : mêmes recettes ; manifeste + chargeur étendus (repli = grilles C#).
3. **Pastilles** (32 px écran = 16 px ×2) passent d'un `_Draw` à une grille cuite quand les splats sont actifs
   (repli = `_Draw` actuel, gardé) :
   - **graine** = organe emblématique de l'espèce (I5) : fruit si l'espèce en porte un visible, sinon fleur, sinon
     feuille — règle de choix écrite dans l'outil, lue sur la fiche de l'espèce (même source que les portraits) ;
     une grille PAR ESPÈCE de la banque (catalogue : ~54) ; couleurs = celles de l'espèce ramenées à
     `Palette16.Maitre` ; étendre l'alphabet (nouvelle lettre → rang existant, ex. rose 32, violet 33) si besoin ;
   - **substrat** = motte de la recette de terre correspondante (e) ; **paillis** = brins/copeaux du tapis (e) de
     la nature ; **vide** inchangé.
   Intention : l'état « estompé » et le cadre « courant » restent dessinés par `ReglagePastille` (seul le motif change).

## Vérification
Planche `-I` + `controle_icones.js` étendue (objets en main, une planche des pastilles graines de TOUTES les espèces
pour vérifier qu'aucune paire ne se confond). Regarder les PNG. Douteux → liste F5.

## Ne PAS faire
Idem ①. Ne pas toucher les animations (④). Ne supprimer ni grilles C# ni `_Draw` des pastilles.

## Fin
`dotnet build` vert, golden vérifié, `00_etat.md`, commit `feat(icones③) : …`.
