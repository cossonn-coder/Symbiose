# sprint_icones_splats — état (famille (f) du programme splats)

> **⛔ ESSAI NON RETENU le 2026-12-03 (Nico)** : après ①②, icônes cuites jugées moins belles et moins claires que les grilles faites main (« essaient trop d'en faire »). **Grilles C# rétablies** (`IconesSplats.Retenu = false`, rien supprimé). ③ arrêté en cours → branche `essai/icones-splats-troncon3` ; ④⑤ non lancés. Leçon → D145, planche ancien↔splats → D147. Récit : `journal/212_2026-12-03_sprint-icones-splats-NON-RETENU.md`.

**Conception FIGÉE le 2026-12-03** (Nico : « c'est bon pour moi ») →
`docs/rendu/splatting/conception_icones_splats.md` (LIRE §2 décisions I1-I6, §3 modèle).
Golden attendu : **`bce813af…` INTACT partout** (vue + outillage ; `data/code/` et pont jamais modifiés).
F5 en pause jusqu'au nouveau PC → pas de F5 ; pas de porte de lisibilité (I1) : planches VM lues au Read.

## Décisions clés
- I1 pas de porte (douteux → liste F5) · I2 soleil fixe haut-gauche + alphabet `Palette16.Maitre` + contour K ·
  I3 tout recuit en 3D (icônes, animations, main, objets en main, silhouettes, pastilles) · I4 16 px ×2 ·
  I5 pastille graine = organe emblématique · I6 outils en diagonale SNES, objets posés vus comme au jardin.
- Modèle : la cuisson produit les MÊMES grilles de lettres qu'aujourd'hui (manifeste
  `assets/splats/icones/`) ; la chaîne C# ne change pas ; grilles C# = repli (Maj+F11 / `SYMBIOSE_SPLATS=0`).

## Constat lu au code (2026-12-03)
- 47 grilles 16×16 (`visuals/IconeGeste.cs`, `visuals/icones/Icones*.cs`), affichées ×2 partout ; points chauds
  `IconesPointsChauds.cs` ; suites d'animation `AnimationGeste.cs` + `icones/Anims*.cs` (étapes = grille ou
  transformation) ; objets en main `icones/ObjetsEnMain.cs` ; pastilles `world/ReglagePastille.cs` (32 px, `_Draw`).
- « Icônes de faune » = `FauneIcones` → déjà remplacées par (c), hors périmètre.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_atelier_icones.md` — outil de cuisson, chargeur C#, repli, 4 témoins | **FAIT 2026-12-03** (non commité) |
| ② | `02_outils_mains.md` — outils, main gantée, botte (~30 icônes) | **FAIT 2026-12-03** (non commité) |
| ③ | `03_objets_pastilles.md` — objets posés, objets en main, pastilles | à faire |
| ④ | `04_animations.md` — suites recuites en poses 3D | à faire |
| ⑤ | `05_vue_cloture.md` — vue complète, liste F5 (f) + `F5_EXHAUSTIF.md` (a)→(f), clôture | à faire |

## Interdits communs
`test_epaisseur_500ans`, `ps aux`/`pgrep -f`, DeepSeek, `tools/splat/vendor/`, `data/code/`, pont ; couleur hors
`Palette16.Maitre` ; GDScript ; suppression de code (grilles C#, `_Draw` des pastilles, suites gardés en repli).

## Lié
D145 (ouverte le 2026-12-03) : passe pixel-art de TOUTES les familles + poids des atlas ×16/×32 — le traitement
du §3 (rampe par matériau, contour) en est le prototype ; ne pas l'étendre aux autres familles dans ce sprint.

## Compte rendu ① (2026-12-03)
- **Outil** `tools/splat/cuire_icones.js` + `lib/icones.js` (réduction, soleil fixe, table `RAMPES`, contour,
  point chaud ; alphabet ET palette LUS dans `IconeGeste.cs` / `Palette16.cs`) + fabrique `recettes/icone.js`
  (`recette` = outil sculpté, caméra `outil` + `le_long` pour la diagonale ; `depuis` = recette d'une autre
  famille importée, caméra `iso`). Manifeste `assets/splats/icones/icones.json` : `icones`, `mains`,
  `animations` {} (④), `pastilles` {} (③). Recuire une seule recette garde les autres entrées.
- **C#** : `visuals/IconesSplats.cs` (chargeur paresseux, entrée mal formée écartée → repli) ;
  `IconeGeste.Grille` = cuite ?? `GrilleCs` ; `IconeGeste.PointChaud` (paire cohérente avec la grille rendue)
  remplace la lecture directe d'`IconesPointsChauds` aux 4 consommateurs (curseur, automate, AnimationGeste,
  PlancheAnimations) ; `Defauts` vérifie aussi le manifeste (écartées + icône cuite sans repli C#).
  Curseur : main cuite `mains.pointer` (tap = même image descendue d'1 px), point chaud lu ;
  **Maj+F11 → `WorldView.BasculerIcones`** (vide caches icônes + animations, recuit la main, repose l'icône
  armée, redessine barre + tiroir + témoin automate) — prémisse du kickoff confirmée au code.
- **Témoins** (`mesures/ci_icones.png` ancien|neuf ×4 ×2 gazon/terre ; `ci_capture_splats.png` /
  `ci_capture_repli.png` = `capture_vm.sh -I` avec et sans `SYMBIOSE_SPLATS=0`, repli vérifié) :
  `tailler` **franc** (poignées + lames en volume) ; `@main_pointer` **franc** (gant blanc, pouce moins
  marqué que l'ancien) ; `poser_bac` **franc** pour l'objet (vrai bac de (d), iso) mais **vide** (ancien :
  compost vert) → liste F5 ; `arroser` **nuancé** : bien un arrosoir, mais l'eau fait un pâté (leviers essayés :
  gouttes ×1,8, bec/pomme grossis) → liste F5.
- **Mesures** [VM, charge 2,1-2,4] : cuisson arrosoir ~2,5 s, sécateur ~1,6 s, main ~1,9 s, bac ~35 s
  [la recette (d) est fine : res 0,025] ; manifeste 3 083 o [4 entrées].
- **Liste F5 (f) — à reporter au ⑤** : eau de l'arrosoir ; bac vide ; main au curseur réel (pouce) ; les
  **animations ① sont des suites C# appliquées à la NOUVELLE grille** (pivots/effets calés sur l'ancien dessin :
  l'arrosoir pivote autour de (1,5), le sécateur `D(SecateurOuvert)` montre l'ancienne grille) → refaites au ④,
  ne pas juger avant.
- **Écart au kickoff** : le point chaud des outils passe en HAUT-DROITE (diagonale I6), l'ancien était en haut-
  gauche ; rien ne casse (point chaud lu), mais les suites ④ doivent le suivre.
- Golden `bce813af…` INTACT ; `dotnet build` vert, 0 avertissement.

## Compte rendu ② (2026-12-03)
- **26 verbes cuits** (eau, taille, sol, main, paysage, semis : toutes les clés des 6 fichiers) — 23 recettes
  neuves `recettes/icone_*.js` (scie, beche, grelinette, pelle, hache, serpe, pioche, botte, main_pince, poing,
  main_glane, coccinelle, panier, pomme, butte, bouture, greffe, pot_plantule, repiquage, plante_deracinee,
  drain, trogne, digue, rigole). Libs : `lib/main_gantee.js` (main en poses ouverte / pince / poing + manchette,
  `bout()` = point chaud sans sculpter) ; `lib/formes_icones.js` (feuille, plantule, racines). `RAMPES` +
  `sombre` (dents de scie, têtes de bête) et `verre`. Imports (aucune ligne recopiée) : coccinelle de (c)
  (+ feuille ajoutée), pot de (d) (`grand` pour planter_conteneur, `moyen` pour repiquer).
- Poses main = des FORMES des icônes, pas des entrées `mains` (aucun consommateur C# hors `pointer`).
- Leviers vus utiles : outils raccourcis + tête exagérée ; couche `sombre` pour crans ; bille `neg` = morsure
  de pomme (la taille prend la couleur de sa couche) — MAIS une `neg` creuse aussi l'eau (rigole : retirée).
- Vérif : `ci_icones.png` (28 lignes) + `ci_capture_splats.png` (`capture_vm.sh -I`) : « 27 icônes, 1 main,
  0 écartée ; 46 gestes, 0 défaut ». Golden `bce813af…` INTACT ; `dotnet build` vert (C# non touché).
- Mesures [VM, charge 2,5-3,2] : cuisson 1-7 s par icône, pot_plantule ~59 s et repiquage ~35 s [pot (d) fin] ;
  manifeste 16 680 o [28 entrées].
- **Liste F5 (f) ②** : `arracher` (poing = pavé blanc), `pincer` (pince lisible seulement à ×4), `glaner`
  (main = bloc), `favoriser_auxiliaire` (coccinelle sans points, feuille dominante), `deriver` (filet d'eau
  maigre sur pavé de terre), `endiguer` (pierres peu lisibles), `eteter` (rejets confus), `grelinette` (dents
  fondues) ; silhouettes `becher` / `creuser` / `couper` proches (couleur les sépare).
- Écart kickoff : aucun bloquant ; le point chaud reste lu (haut-droite des outils, cf. ①).

## §REPRISE
Sprint clos (non retenu). Rien à reprendre ici ; suite = D147 (outillage) puis `/conception` D145+D146.
