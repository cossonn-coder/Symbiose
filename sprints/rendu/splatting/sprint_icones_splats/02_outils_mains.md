# ② Outils, main gantée, botte — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (compte rendu ① : outil, rampes, chargeur, leviers de lisibilité),
`docs/rendu/splatting/conception_icones_splats.md` §2-§3-§5, `tools/splat/cuire_icones.js` + `recettes/icone*.js`
(①), les grilles actuelles des familles visées (`visuals/icones/IconesEau.cs`, `IconesTaille.cs`, `IconesSol.cs`,
`IconesMain.cs`, `IconesPaysage.cs`, `IconesSemis.cs`) : ce qu'elles MONTRENT est la référence de sens (quel
objet, quelle pose), pas de forme.
Golden attendu : **`bce813af…` INTACT**.

## Objectif
Cuire en splats toutes les icônes des familles **eau, taille, sol, main, paysage, semis** (~30 verbes, liste
exacte = clés des dictionnaires ci-dessus, `grep '\["' visuals/icones/Icones*.cs`) :
- **outils à créer** (une recette par objet, réutilisée par plusieurs verbes si l'ancienne grille montrait le
  même objet) : arrosoir (fait au ①), sécateur, scie, bêche, grelinette, fourche/pelle, hache, greffoir,
  couteau, etc. selon ce que montrent les grilles ;
- **main gantée** en poses (pointer [①], ouverte, pince, poing qui saisit) pour `recolter`, `manger`, `glaner`,
  `pincer`, `arracher`… ; **botte** pour `ecraser` ; coccinelle de (c) pour `favoriser_auxiliaire` ;
- organes de (a) pour les gestes de semis (graine, pousse, greffon) quand l'ancienne grille en montre.
Retours F5 à honorer (D136) : `pincer` et `glaner` étaient INCOMPRIS → leur nouvelle icône doit montrer
l'action (pouce-index sur un bourgeon ; main qui ramasse des feuilles au sol).
Points chauds : pointe de l'outil / bout du doigt / milieu de la semelle, déclarés par la recette.

## Vérification
Planche `-I` + `controle_icones.js` ; **regarder chaque bloc** ; deux icônes d'une même famille ne doivent pas se
confondre à ×2 (ex. sécateur `tailler` vs scie `couper` vs `ecraser`). Consigner les icônes douteuses (→ liste F5).

## Ne PAS faire
Idem ① (vendor, `data/code/`, pont, 500 ans, `ps`, DeepSeek, couleurs hors palette). Ne pas toucher les objets
posés (③) ni les animations (④). Ne supprimer aucune grille C#.

## Fin
`dotnet build` vert, golden vérifié, `00_etat.md`, commit `feat(icones②) : …`.
