# Sprint PASSE PIXEL-ART (D145 + D146 + D144) — état partagé

**État** : ✅ **CLOS à ③ le 2026-12-04** — stylisation reprise par `sprint_stylisation_pixelart` (style de la
tomate prototype, conception `docs/rendu/splatting/conception_stylisation_pixelart.md`, qui retire le liseré et le
filtre majoritaire du ③ et amende P1 : densité max ×4). ④⑤ rendus à D146 ; stash « pixelart④ partiel » conservé ; ⑥ sans objet.
Avant : ⏸ **SUSPENDU le 2026-12-04 (Nico)** après ③ — planche ③ jugée quasi identique à l'avant (seul un liseré
noir apparaît) : la stylisation est à **reconcevoir ensemble** (`/conception`) avant ④-⑥. ①, ② et ③ CLOS et commités.
Conception : `docs/rendu/splatting/conception_passe_pixelart.md`. Golden attendu : **`bce813af…` INTACT
partout** (vue + outillage ; `data/code/` et pont jamais touchés).

## Décisions (Nico, 2026-12-03)
- P1 plafond de densité ×8 pour TOUT (plantes comprises) : ×16 / ×32 = cuisson ×8 agrandie ×2 / ×4 en Nearest.
- P2 sol en splats retravaillés (galets rares, anguleux, en aplats ; sol nu ≠ paillis).
- P3 D146 entier dans le sprint (porte, fenêtres à semis, sol paillé, allées, pollen déposé).
- P4 seuils d'information inchangés (symptômes ×16, intime ×32) ; seule la densité plafonne.
- P5 contour 1 px sur les objets = ESSAI jugé sur planche (sans retour : l'agent garde où il aide, le signale).
- P6 D144 (rangement `assets/splats/`) absorbée au ②.

## Mesures de départ [du, 2026-12-03]
PNG `assets/splats/` : 70 Mo / 1 550 fichiers ; ×32 45,0 · ×16 16,9 · ×8 5,3 · ×4 2,0 Mo.
×16+×32 par famille : feuilles 31,9 · tapis 8,6 · têtes 4,5 · sol 4,0 · maison 3,9 · faune 3,7 Mo. `.git` 291 Mo.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_vue_densite_x8.md` — zoom de densité min(z, 8) + agrandissement partout, VRAM mesurée | **fait** |
| ② | `02_cuiseurs_purge_rangement.md` — cuiseurs ≤ ×8, trous à ×8, purge ×16/×32, D144 | **fait** |
| ③ | `03_stylisation_contour.md` — anti-moucheté + contour (essai), planche avant/après | **fait** |
| ④ | `04_sol_allees.md` — sol nu ≠ paillis, galets anguleux, allées dalles/gravier | ⏸ interrompu (stash) |
| ⑤ | `05_porte_fenetres_pollen.md` — D146 a, b, e | rendu à D146 (à refaire au nouveau style) |
| ⑥ | `06_vue_cloture.md` — planche finale, bilan, liste F5, docs, dette (tronçon vue) | sans objet — repris par `sprint_stylisation_pixelart` ⑥ (2026-12-09) |

## Journal des tronçons
### ① vue densité ×8 (2026-12-03) — golden `bce813af…` intact, `dotnet build` vert
- Point de vérité : `WorldView.Camera.cs` (`DensiteMax = 8`, `Densite(z)`, `Agrandissement(z)`, `ZoomDensite`).
  Règle appliquée : toute ÉCHELLE (px interne, palier de pièce, cuisson, uniform `zoom` de shader) lit
  `ZoomDensite` ; tout SEUIL (`AuPalier`, `>= Palier…`, LOD, tolérances de clic en px écran) garde `CurrentZoom`.
- L'agrandissement n'a pas de code propre : l'image cuite à ×8 est posée en canvas, la Camera2D la grossit ×2/×4
  en Nearest (filtre projet). Accroche : coin sur pixel ÉCRAN (règle existante, snap_2d) et non sur la grille ×8 —
  tout bouge ensemble au défilement, comme un sprite sur un fond qui défile ; pas de saut de 2 px.
- Touchés : BakeQueue (cuisson à la densité), ~35 lignes PlantRenderer.* (échelles), SplatsDetails (seuils des
  sur-couches remis sur le zoom AFFICHÉ, P4), PiecesSol.JeuDe (plafond défensif), TapisMateriaux (manifeste lu
  ≤ ×8 seulement), DecorLayer.Hauts (atlas k ≤ 2) + Vent / PuddleLayer.Eau (grille shader), Maison, structures,
  faune, carpophores, litières, traces, éclaboussures, météo, PlancheFaune (colonnes ×16/×32 = ×8 agrandi), BancX64 (commentaire).
- Clic/survol : lisent la GÉOMÉTRIE (`SegmentPickTolPx` = px écran / Camera.Zoom, `BoisSous` sur les segments) — vérifié au code.
- Journal Godot (5 captures après) : **0** chargement `_x16`/`_x32` (Splats, PiecesSol, tapis, maison, lisière).
- **Mesure précuisson par famille** [banc full c=1720,720 / smoke c=1027,1155, rapport C à 6 s, n=1 par cas, VM] :
  | cas | avant total | après total | détail après (plantes · maison/struct · sol · lisière · faune) |
  |---|---|---|---|
  | full ×8 | 214 Mo | 214 Mo | identique (non-régression) |
  | full ×16 | 673 Mo | 193 Mo | 115 · 35 · 32 · 6 · 4 (avant 453 · 129 · 53 · 25 · 13) |
  | full ×32 | 980 Mo | 158 Mo | 80 · 35 · 32 · 6 · 4 (avant 221 · 398 · 211 · 101 · 49) |
  | smoke ×16 | 184 Mo | 59 Mo | 0 · 35 · 18 · 6 · 0,5 |
  | smoke ×32 | 629 Mo | 59 Mo | 0 · 35 · 18 · 6 · 0,5 |
- Captures lues : ×16/×32 full (feuilles, sol, galets) et smoke (moellons) en gros pixels francs de 2/4 px.
- **Écart attendu jusqu'au ②** : les trous D5 (morsure/grêle) et les sur-couches de détail (nervures ×16, poils/
  étamines/pruine ×32) n'existent qu'en planches ×16/×32 → à ×16/×32 la feuille saine est posée sans eux. Le seuil
  d'information est bon (CurrentZoom) ; il manque les pièces ×8 (« trous à ×8 » du ②, y ajouter les `_details`).
- Fleurs d'arbre procédurales de repli (`PiecesFleur`, pièce 13 px) : plus d'anneau d'étamines à ×16 (il vivait
  dans la pièce 25 px ×16) — repli seulement (les splats passent avant) ; à reprendre au ② si visible.
- `PiecesSol.PalierUneVariante = 16` devient inerte (densité ≤ 8) : variantes complètes à ×16/×32, coût négligeable.
- Mesure hors dépôt : captures et journaux dans `~/.cache/symbiose_d145/` (à jeter). /tmp plein (scratchpad
  d'une autre session, 4,2 Go) : captures déplacées hors /tmp.

### ② cuiseurs ≤ ×8, trous à ×8, purge, rangement D144 (2026-12-03) — golden `bce813af…` intact
- **Plafond** : règle unique `tools/splat/lib/iso.js` (`DENSITE_MAX = 8`, `PALIERS` ×0,5→×8, `plafonner` :
  paliers > 8 retirés, liste vide → `[8]`), appliquée par `cuire.js` (+ `--echelles` des `_hauts` : 4k ≤ 8),
  `cuire_tapis.js`, `cuire_maison.js`, `cuire_ecorces.js` (`[4, 8]`) ; contrôles (`controle_*`,
  `mesurer_vues`) relus ≤ ×8. Recettes à paliers propres (`maison.js`, `bois.js`, puceron…) NON éditées : le
  plafond central les borne. `PALIERS_TROUS = [8]`.
- **Recuits (seuls)** : 20 feuilles à trous (trous D5 dans la planche ×8 ; planches ×0,5→×4 identiques à
  l'octet — vérifié git sur `feuille_trefle`) ; `faune_puceron/coccinelle/moustique` (n'existaient qu'à
  ×16/×32) ; détails `feuille_ruban`, `fruit_globe`, `feuille_thym`, `feuille_lavande` (idem). Les autres
  `_details` avaient DÉJÀ une planche ×8 (table `lib/details.js`, ×8 inclus) : l'écart annoncé au ① ne
  concernait que ces 4. **Vue vérifiée au code** : `TrouFeuille` lit le seuil `AuPalier` (zoom affiché),
  `Trouver(…, ZoomDensite, …, trou)` cherche la pièce trouée sur la planche ×8 ; détails idem (`exacte`).
- **Perte assumée (P1)** : pruine de `feuille_ruban` à ×8 = 177 pièces vides sur 216 (sous le pixel) → à ×32
  l'ail n'a presque plus de pruine ; poils thym/lavande et puceron ×8 = 1-2 px agrandis.
- **Purge** : `tools/splat/purger_densite.js` (NOUVEAU) — élague 141 manifestes (42 797 entrées ×16/×32 :
  `pieces`, `bandes`, `planches`, `paliers` de tapis/maison, `echelles` des `_hauts`, `trous.paliers`) et
  `git rm` 551 PNG + 551 `.import`. Équivalent à une recuisson plafonnée (cuisson déterministe) : vérifié sur
  `bouton` (planches identiques à l'octet ; le JSON recuit diffère seulement par `classes`/`echelle`, dérive
  ANTÉRIEURE de `lib/classes.js`, pas la purge). `assets/splats_x64/` laissé tel quel (plus lu, exclu de
  l'export ; `WorldView.BancX64.cs` le dit).
- **Rangement D144** : `git mv` des 3 265 fichiers en `plantes/feuilles`, `plantes/organes`, `ecorces`,
  `tapis`, `sol`, `meteo`, `lisiere`, `maison`, `structures`, `faune`, `carpo` (+ `icones` existant) selon le
  PRÉFIXE du nom. Une table, deux miroirs : `tools/splat/lib/rangement.js` (écriture : `planche.ecrire`,
  cuiseurs tapis/maison/écorces ; lecture des contrôles) et `visuals/SplatRangement.cs` (`Chemin(nom)`,
  lu par SplatPlanches, TapisMateriaux, BandesCuites, PiecesSol, StructuresSplats, MaisonSplats,
  DecorLayer.KitSplats, PlantRenderer.KitSplats, SplatsDetails). Les manifestes ne changent pas (noms seuls).
  README `tools/splat` mis à jour (§ plafond et rangement).
- **Écart au kickoff** : les manifestes non recuits sont élagués par script et non « re-générés par les
  cuiseurs » (des heures de recuisson pour un résultat identique à l'octet) ; justifié ci-dessus.
- Incident : un `require` de contrôle a lancé des cuiseurs (portraits, icônes…) ; sorties parasites supprimées,
  aucun fichier suivi modifié (git vérifié). Un `ecorces_x0_5.png` réapparu à la racine (sync ?) supprimé.

### ③ stylisation anti-moucheté + contour (2026-12-04) — golden `bce813af…` intact, C# non touché
- Reprise d'un premier essai interrompu (redémarrage VM) : sources audités et gardés (cohérents, non tronqués),
  PNG partiels JETÉS (`git checkout`) puis TOUT recuit depuis les sources finales (cuisson déterministe :
  `struct_racines` cuit deux fois = identique à l'octet).
- **`tools/splat/lib/style.js`** (neuf) : filtre majoritaire 3×3 (pixel dont ton OU orientation n'est partagé
  que par ≤ 1 voisin de sa couche → vote ; silhouette intacte), ton par élément (médiane, creux ≥ 2 tons
  gardés — écart au « constant » du kickoff : sans liseré la pierre devient molle), `RAMPES` par matériau
  (ardoise/granite 0-3, chaux 1-3), contour 4-connexe ton 0 plat sur la couche 0. Branché dans `lib/codes.js`
  (`piece` = `grille` → filtre → `decouper`), `cuire.js` (`styliser`, `--contour 0`), `lib/mur.js` (rampe,
  `element(s, v)` d'un relief, filtre par face sur la grille à débord : pavage sans couture).
- Recettes : `elements` = moellons (par pierre), chaînage (par pierre), lisière galet/bloc, toutes les
  structures et pièces de maison (une couche = un élément : rondins, planches) ; `contour` = carpo, faune
  (sauf pollen), structures + pièces de maison (sauf racines, voile fongique). Grain des moellons et du
  chaînage adouci (sa normale bruitée mouchetait une fois le ton constant).
- **Écarts au kickoff** : (a) ardoise (toit, essentage) SANS ton par élément — essayé, damier aléatoire qui
  efface les rangs (planche maison ×2/×4) ; rampe + filtre seuls. (b) « galets `sol_*` » : aucune recette
  `sol_*` n'a de galet (ils sont dans le tapis `sable_gravier`) → ④. (c) Le filtre étant générique, TOUT ce
  que cuit `cuire.js` a été recuit pour que les PNG suivent les sources : maison, structures, faune, carpo,
  lisière (kit + hauts), feuilles, organes, objets `sol_*`, météo (pas tapis/écorces/icônes : autres cuiseurs).
  `faune_lombric` (portrait seul, jamais livré) recuit par erreur puis retiré.
- **Moucheté** [n=1 planche ×8 chacune] : moellons pixels à ton isolé 414 → 70, à orientation isolée
  510 → 70 (/389 376) ; chaînage orientation 85 → 6 ; galet hauts ton 2 → 0, orientation 19 → 14 (/309) ;
  bloc orientation 52 → 16 (/961).
- **Poids** `assets/splats/` 24,13 → 23,77 Mo (−1,5 %) ; PNG : carpo +13 %, faune +15 % (contour),
  maison −14 %, plantes −9 %.
- **Contour (P5) gardé** sur maison (pièces), structures, faune, carpophores : il détache surtout les
  carpophores du sol (même valeur) et les objets à ×1-×4 ; à ×8+ trait fin discret. Jamais sol, tapis,
  feuilles, organes, lisière. Planche : `planche/avant_apres_<famille>_x<N>.png` + `planche/README.md`.
- **F5 (à valider par Nico)** : contour des carpophores et bêtes (lisible ou trop sombre ?) ; murs en aplats
  (moellons, chaînage) ; toit qui garde ses rangs ; feuilles sans perte de forme aux petits paliers.
- Coût : cuisson complète ≈ 3 h murales [VM chargée par un autre calcul, load 15].

## §REPRISE
**⏸ SPRINT SUSPENDU (2026-12-04).** Verdict Nico sur `planche/` : « les mêmes images, à part un petit liseré
noir autour des objets ». Constat orchestrateur : plantes avant ≈ après ; maison = moucheté des moellons réduit ;
contour presque invisible à ×8. Le kickoff ③ ne visait que le moucheté (format/shader intouchés) → le travers
« trop réaliste » des splats reste entier. **Prochaine étape = `/conception` de la stylisation pixel-art** avec
Nico ; ④-⑥ seront à réécrire ou confirmer après. Travail partiel du ④ (tapis gravier, `cuire_tapis.js`→style,
`TapisSol`/`TapisMateriaux`/`WorldView.Monde`/`.TapisSol` C#, NON vérifié) conservé dans
`git stash` « pixelart④ partiel (sol/allées) interrompu 2026-12-04 ». Contour ③ : laissé tel quel, à trancher
dans la reconception.

`/sprint-auto sprint_passe_pixelart` : lire `CLAUDE.md` + ce fichier + le premier kickoff « à faire » (= ④).
① commité `fc8a3705`, ② commité `90026599`, ③ fait (golden `bce813af…`, C# non touché). Chemins des PNG :
`assets/splats/<famille>/` (D144). Stylisation : `tools/splat/lib/style.js` (le ④ recuit les tapis par
`cuire_tapis.js`, qui n'y passe PAS encore : à brancher si le sol doit aussi être filtré).
F5 en pause jusqu'au nouveau PC : chaque tronçon valide par captures VM lues (Read) et mesures.
