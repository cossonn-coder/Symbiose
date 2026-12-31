# tools/splat — atelier de précuisson des pièces en gaussian splats

Sprint `sprints/rendu/splatting/sprint_precuisson_splats/` (conception :
`docs/rendu/splatting/conception_precuisson_splats.md`). Outil **VM seulement**
(Node ≥ 18, aucune dépendance npm) : il produit des images versionnées que la vue
Godot affiche. Le moteur Python n'est pas concerné (golden intact).

## Provenance d'ink-studio (copie figée, ne pas modifier)

`vendor/ink/` = <https://github.com/siliconjungle/shapeshift-labs-ink-studio>,
commit `fb9403158198400df87f49c169ce42d0cf7345fa` (2026-11-20), copié le
2026-11-20 sans `.git`, licence MIT (`vendor/ink/LICENSE`). 11 Mo, 1 004 fichiers.
Au premier lancement, ink-studio compile `vendor/ink/dist/standalone.js` (ignoré
par son propre `.gitignore`). Une limite d'ink-studio se NOTE, elle ne se corrige
pas dans la copie.

`tools/splat/.gdignore` : Godot n'importe rien de ce dossier (fichiers `.obj`,
`.js` d'ink-studio).

## État courant (clôture RETOURS F5 SPLATS ⑦, 2026-12-09) — à lire avant les sections historiques

- **Densité max ×8** (`lib/iso.js DENSITE_MAX`, `SYMBIOSE_DENSITE_MAX=4` = l'ancien plafond) ; `plafonner`
  ajoute ×8 partout où ×4 est cuit → une recuisson ne perd plus le ×8. Toutes les familles lues par la vue
  ont leurs planches ×8, **sauf** `lisiere_*_hauts` (repli atlas ×4 agrandi, D146 (w)). La vue lit : palier
  ×0,5 ×1 ×2 ×4 ×8 ×16 ×32 → densité 0,5 1 2 2 4 8 8 (`world/WorldView.Camera.cs`, table).
- **×0,5 en aplats** par défaut (`--aplats 0` = ancien ×0,5 tramé). Recuisson partielle : `--delta` +
  `fusionner_paliers.js`. Une recette modifiée se recuit ENTIÈRE (×0,5 → ×8, ~1,8× le temps d'avant ×4).
- **Portraits au soleil sud** (`cuire_portraits.js SOLEIL_SUD`, repris par `cuire_portraits_fiches.js`).
- Les mentions « densité max ×4 », « les ×8 disparaissent à la recuisson », « portraits sud-ouest » des
  sections STYLISATION ci-dessous sont **historiques**.

## Ouvrages de lisière (RIVIÈRE & CHEMIN EN SPLATS ②, 2026-12-15)

- **5 recettes** (`recettes/lisiere_<objet>.js`, briques communes `recettes/ouvrage.js` : pierre, pieu
  entier/cassé, brin de fagot, planche couchée) : `lisiere_seuil` (endiguer, poses `court` 250 / `long`
  400 cm), `lisiere_fascine` (segment de plessis 160 cm à répéter, poses `a`/`b`), `lisiere_restes`
  (ouvrage rompu, poses `a`/`b`/`c`), `lisiere_passerelle` (cuite par SEGMENTS de 100 cm, poses `milieu_a`/`milieu_b`/`bout` que la vue
  compose à toute portée : bout + n × milieu + bout retourné ; deux garde-corps ajourés depuis D157 ②), `lisiere_marches` (poses = nombre de marches `m4`/`m5`/`m6`). Préfixe `lisiere_`
  → `assets/splats/lisiere/` (aucune famille neuve). Dimensions et attache au manifeste (`notes.dims_cm`).
- **Repère** : l'ouvrage s'allonge le long de +x ; **4 lacets** (0/90/180/270°) = sa direction À L'ÉCRAN
  (la vue choisit par `LacetEcran`) ; ATTACHE = centre au sol de l'emprise. Soleil cuit, 4 vues, ×0,5 → ×8.
- **Pas d'échantillonnage fixe 5 mm** (`ouvrage.js RES`) : au pas des petites pièces, un ouvrage de 2 à
  5 m passait 0,4 à 1,6 M splats ; aucun solide négatif (testé contre tous les splats à la cuisson).
- Cuisson : `node tools/splat/cuire.js lisiere_<objet> --liste` → `--seulement <prise> --cache D` en
  parallèle puis assemblage (patron ③). Planche : `node tools/splat/controle_lisiere_ouvrages.js DOSSIER`.
- **Palettes de sol** (décision E5, une géométrie de tapis, plusieurs palettes) : `gravier_riviere`,
  `terre_battue`, `orniere` dans `visuals/RampesDa.cs` `Matieres` (lues par `PaletteIndexee.PaletteNommee`).

## Soleil cuit « style tomate » (STYLISATION PIXEL-ART ①, conception `docs/rendu/splatting/conception_stylisation_pixelart.md`)

- **Par défaut, `cuire.js` cuit AU SOLEIL** (`lib/soleil.js`) : soleil **plein sud, 45°**, fixe au
  MONDE, `sunK 0,6 · amb 0,4 · sky 0,22` (réglages de la tomate prototype). Ni filtre majoritaire
  ni contour (S2). `--soleil 0` = l'ancienne cuisson (volume seul, modelé du shader).
- **Format** (inchangé côté octets) : G = `128 | ton << 4 | 8` — ton **0-4 cuit** (creux → éclat,
  seuils de lumière `SEUILS`, tramage ordonné Bayer 4×4 d'amplitude ¼ de ton), orientation
  **toujours 8 = plate** : `palette_indexee.gdshader` lit ce ton tel quel (aucun ±1/2 ton).
- **4 jeux d'orientation de vue** (D35, quart de tour anti-horaire `WorldView._orientation`) :
  vue 0 → `<recette>.json` + `<recette>_x<z>.png` (noms d'avant : la vue actuelle les lit) ;
  vue o = 1, 2, 3 → `<recette>_o<o>.json` + `<recette>_o<o>_x<z>[_k…].png`. Le manifeste porte
  `vue_orientation` (0-3), `vues: 4` et `soleil` (azimut, élévation, réglages, seuils, trame).
  Même règle pour `<recette>_details[_o<o>]`. Le lacet d'une pièce reste celui de sa direction À
  L'ÉCRAN dans la vue tournée (`PlantRenderer.Splats.cs LacetEcran`) : la vue o lit le jeu `_o<o>`
  avec le même calcul de lacet (② branche cette lecture).
- **Coût** : la lumière dépend de (lacet − quart de tour) → une recuisson `S.bake` par soleil
  DISTINCT dans le repère de l'organe (8 pour 8 lacets × 4 vues), photos ×4.
- Planche avant/après : `node tools/splat/planche_soleil.js <avant> <après> <sortie.png> recette…`.

## Recuisson des plantes (STYLISATION PIXEL-ART ③)

- **Organes** (`plantes/organes/` : têtes, fruits, épis, gousses, chatons, panicules, boutons, bouquets,
  rameau aplati, touffes et fleurons du kit) et leurs sur-couches `--details` recuits au soleil, 4 vues,
  ×0,5 → ×4 ; les ×8 disparaissent à la recuisson (planche.ecrire efface les planches non reproduites).
  Cuisson par PRISE en parallèle (jamais une recette par processus) :
  `node tools/splat/cuire.js R --liste` → une tâche `node tools/splat/cuire.js R [--details] --seulement P
  --cache D/R[_details]` par prise (`xargs -P 14`), puis `node tools/splat/cuire.js R [--details] --cache
  D/R[_details]` (assemblage). Un cache PAR recette et par mode : le nom du cache ne distingue pas `--details`.
- **Kit** (touffes, fleurons) : un jeu par orientation aussi ; la vue relit le kit au quart de tour
  (`PlantRenderer.KitSplats.cs` `SuivreVueKit`).
- **Écorces et limbes** (`cuire_ecorces.js`) : SANS soleil cuit — la bande est enroulée sur un tube de
  direction quelconque dont la vue pose le modelé ; seul le plafond ×4 s'applique (×8 purgé :
  `node tools/splat/purger_densite.js ecorces limbes`). `struct_bois` (même cuiseur) : tronçon ④.
- **Manifestes compacts** (`lib/planche.js` `serialiser`) : une pièce par ligne (−36 % sur les feuilles) ;
  `purger_densite.js` lit les deux formats et prend des noms de jeux pour restreindre la purge.
- Portraits : soleil `[-0,55 ; 0,75 ; 0,45]` (ink) = sud-ouest à ~47°, PAS plein sud — noté, non recuits.

## Recuisson décor, faune, carpophores (STYLISATION PIXEL-ART ④)

- **Objets cuits par `cuire.js`** — structures (`structure_*` → `struct_*`), faune, carpophores, objets au sol
  (`sol_*`), météo, kit de lisière (`lisiere_*`, planche `kit`), pièces de la maison (cheminée, faîtage, fenêtre,
  lucarne, porte) : recuits au soleil (défaut), 4 vues, ×0,5 → ×4 ; le liseré (`contour: true`) et `elements`
  sont ignorés au soleil. Même recette parallèle qu'au ③ (`--seulement P --cache D/<recette>`, `xargs -P 14`).
  La vue lit le jeu de l'orientation par `SplatRangement.NomVue` (`PiecesSol`, `DecorLayer.KitSplats`).
- **Matériaux PAVÉS à normale codée** — murs et toit de la maison (`cuire_maison.js`, `lib/mur.js`), tapis
  (`cuire_tapis.js`, `lib/flanc.js`), bois scié (`struct_bois`), voile et filet : **SANS soleil cuit** (comme les
  écorces au ③) : une même cellule sert plusieurs faces (le mur droit est le MIROIR du gauche, normales
  permutées) et le sol se pave sous les 4 vues ; le ton reste la saillie / la hauteur (E6, relief des mottes
  lisible) et le modelé vient du shader. Seuls changent : filtre majoritaire retiré de `lib/mur.js`
  (`FILTRE_MAJORITAIRE = false`, murs recuits) et ×8 purgés (`purger_densite.js`).
- **Lisière `_hauts`** (atlas ×8-×32, `--echelles`) : supprimés — la densité plafonne à ×4, `DecorLayer.Hauts`
  n'en construit plus (k < 2 à tout palier) ; la maille du décor suit la densité (`ZoomMaille`).
- **Carpophores à taille NATURE** (S7) : le chapeau du gabarit de la vue (`CarpophoreLayer.Gabarit`, lu par
  `recettes/carpo.js`) est divisé par 2 ; le pied (cm) est inchangé, le cadrage garde ses cm d'avant
  (`H_AVANT`). Densités cuites ×1, ×2, ×4.
- `lib/planche.js serialiser` omet une clé `undefined` (avant : JSON invalide, `longueur_cm` des carpophores).

## Bilan des réglages à la clôture (STYLISATION PIXEL-ART ⑤⑥, 2026-12-09)

- **Ce que la cuisson produit désormais** : soleil cuit par défaut (`lib/soleil.js`, sud 45°, `--soleil 0` =
  ancienne cuisson), **4 orientations de vue** (`_o1` … `_o3`, la vue 0 garde les noms d'avant), densité
  **max ×4** (`lib/iso.js DENSITE_MAX`, `PALIERS` ×0,5 → ×4), aucun contour, aucun filtre majoritaire.
  Aucune planche > ×4 dans `assets/splats/` : ×8, ×16, ×32 sont des agrandissements Nearest faits par la vue.
- **Côté vue (pas un réglage d'outil, rappelé pour la cohérence)** : le soleil de l'IMAGE est le même sud 45°
  (`WorldView.Soleil.cs PoserSoleilCuit`) — l'ombre de la maison, le modelé shader des pavés (murs, tapis,
  bois, écorces, limbes) et les ombres en silhouette (`PlantShadow` + `ombre_silhouette.gdshader`) le suivent.
  Toute recette recuite doit garder `ELEVATION_DEG` de `lib/soleil.js` aligné avec ce soleil.
- **Hors style tomate (consigné en D146)** : portraits (`cuire_portraits*.js`, soleil ink sud-ouest),
  butineurs (taille ~×10 nature), pavés sans soleil cuit (modelé du shader au soleil fixe).

## Densité 8 et ×0,5 en aplats (RETOURS F5 SPLATS ⑤, 2026-12-09)

- **Bascule** : `lib/iso.js DENSITE_MAX` = **8** par défaut (`SYMBIOSE_DENSITE_MAX=4` = l'ancien plafond).
  Règle de `plafonner` : les paliers ≤ ×4 d'abord (une liste toute au-dessus devient [4]), puis **×8 partout
  où ×4 est cuit** — une recette dont la liste s'arrête à ×4 gagne son ×8 sans être touchée, et une
  recuisson ne perd jamais une planche lue par la vue (×4 sert ×8 affiché, ×8 sert ×16/×32).
  Trous D5 (`PALIERS_TROUS`) : cuits à ×8 (lus dès ×16) ; les trous ×4 déjà sur disque ne sont plus lus.
- **×0,5 en aplats (D146 k)** : `cuire.js` cuit les pièces ≤ `soleil.PALIER_APLATS` (×0,5) SANS trame
  (`soleil.seuiller`) puis un ton par couche (`style.aplat`, médiane). `--aplats 0` = l'ancien ×0,5 tramé.
- **Recuisson partielle** : `cuire.js <recette> [--details] --delta 0.5,8 --sortie D/splats [--cache C]`
  ne cuit que ces paliers du plan normal ; `node tools/splat/fusionner_paliers.js D/splats` les fusionne
  dans `assets/splats/` (pièces et planches des paliers recuits remplacées, trous unis, le reste gardé ;
  `--essai` = rien écrit). Vérifié : `--delta 0.5 --aplats 0` reproduit les planches ×0,5 à l'octet.
- Tapis, murs/toit de la maison : `--paliers 8` (→ [4, 8] par `plafonner`) ; leurs manifestes communs
  (`tapis.json`, `maison.json`) fusionnent déjà par palier — assemblages en SÉRIE (lecture-écriture du
  même fichier). Écorces, limbes, `struct_bois` : recuisson complète (secondes), ×≤4 identiques à l'octet.
- **Non cuit** : `lisiere_*_hauts` (atlas haut ×8 de la lisière) — `DecorLayer.Hauts` garde son repli
  (atlas ×4 agrandi) ; coût mesuré au ① ≈ 27 h CPU [borne haute, n=1], lisière vue aux bords du monde seuls.

## Plafond de densité ×4 (STYLISATION ①) — ex-×8 (PASSE PIXEL-ART ②, D145 P1 + D144)

- **STYLISATION ① : plafond ramené à ×4** (`DENSITE_MAX = 4`, `PALIERS` = ×0,5 → ×4) ; trous D5
  et sur-couches de détail cuits à ×4. Seules les feuilles sont recuites ainsi au ① ; les autres
  familles gardent leurs planches ×8 jusqu'aux ③④. Le texte ci-dessous (×8) est historique.
- **RETOURS F5 SPLATS ① : `SYMBIOSE_DENSITE_MAX=8`** (variable d'environnement) relève le plafond
  pour MESURER une cuisson ×8 — toujours avec `--sortie`/`--cache` HORS `assets/` (porte « densité 8 »,
  `sprints/rendu/splatting/sprint_retours_f5_splats/00_etat.md`). Sans la variable : ×4, inchangé.

- **Rien n'est cuit au-delà de ×8** : `lib/iso.js` (`DENSITE_MAX`, `PALIERS` = ×0,5 → ×8,
  `plafonner`) est la règle unique de `cuire.js`, `cuire_tapis.js`, `cuire_maison.js`,
  `cuire_ecorces.js` (paliers d'une recette ou d'un `--paliers` > 8 retirés ; une liste qui
  n'avait que des paliers hauts devient `[8]`). La vue agrandit la cuisson ×8 en Nearest à
  ×16 / ×32 (`WorldView.Camera.cs`). Trous D5 (`PALIERS_TROUS`) cuits à ×8, lus dès ×16.
  Les paliers ×16 / ×32 cités plus bas sont historiques.
- **Rangement** : `assets/splats/<famille>/` selon le PRÉFIXE du fichier (`lib/rangement.js`,
  miroir C# `visuals/SplatRangement.cs`) : `plantes/feuilles` (feuille_), `plantes/organes`
  (touffe, fleuron, tete, fruit, gousse, chaton, epi, panicule, bouton, bouquet, rameau,
  limbes), `ecorces`, `tapis`, `sol`, `meteo`, `lisiere`, `maison`, `structures` (struct_),
  `faune`, `carpo`, `icones`. Les chemins `assets/splats/<nom>` de ce README s'entendent dans
  le sous-dossier de la famille ; les manifestes ne citent que des noms de fichiers.
  `--sortie` ailleurs qu'un dossier `splats` (POC `splats_x64`) reste à plat.
- `purger_densite.js [--essai]` : retire des manifestes les entrées ×16 / ×32 et `git rm` leurs
  PNG (fait au ②, équivalent à une recuisson plafonnée, cuisson déterministe).

## Stylisation à la cuisson (PASSE PIXEL-ART ③, D145 §3.2)

`lib/style.js`, appelée par `cuire.js` (toute pièce sauf sur-couches de détail) et `lib/mur.js`
(matériaux de la maison) : **filtre majoritaire 3×3** (un pixel dont ton ou orientation n'est partagé
que par ≤ 1 voisin de sa couche prend la valeur majoritaire ; silhouette intacte) ; **ton par élément**
(`elements` d'une recette : `true` = un élément par couche, ou fonction ; `element(s, v)` d'un relief
de mur : ton médian de la pierre, creux francs gardés) ; **rampe par matériau** (`RAMPES`, jamais
l'éclat 4 cuit) ; **contour** (`contour: true` : liseré 4-connexe ton 0 plat porté par la couche 0,
objets seulement — maison, structures, faune, carpophores ; `--contour 0` le coupe à la cuisson).
`cuire_tapis.js` et `cuire_ecorces.js` ne passent pas par là (sol : tronçon ④).

## Usage

```sh
# cuire une recette → assets/splats/<recette>_x<palier>.png + <recette>.json
node tools/splat/cuire.js feuille_composee --controle sprints/…/mesures
# mesurer le nombre de vues (lacets / inclinaisons) d'une recette
node tools/splat/mesurer_vues.js feuille_composee
# planche de contrôle de toute la bibliothèque (relit assets/splats, ne recuit rien)
node tools/splat/controle_feuilles.js sprints/…/mesures/controle_feuilles.png
```

Portraits (⑥, ~10 processus) : `node tools/splat/cuire_portraits.js --liste | xargs -P 10 -n 1 node tools/splat/cuire_portraits.js` puis `node tools/splat/cuire_portraits.js --manifeste` et `node tools/splat/controle_portraits.js <dossier>`.

Cuire toute la bibliothèque (② : 24 recettes, ~12 processus en parallèle) :
`ls tools/splat/recettes | sed 's/\.js$//' | grep -v '^touffe$' | grep -v '^lisiere$' | xargs -P 12 -I{} node tools/splat/cuire.js {}`.
Ne recuire que les recettes modifiées (D2 : chaque régénération grossit l'historique git).
Organes (③, 22 recettes) : même commande filtrée par
`grep -E '^(tete_|fruit_|gousse|chaton|epi_|panicule|bouton|fleuron)'`.

Classes de taille (RELIQUATS ②) : `lib/classes.js` fixe, par recette, 1 à 3 échelles k
(planche `<recette>_x<z>.png` pour k = 1, inchangée à l'octet ; `<recette>_x<z>_k<100·k>.png`
sinon) ; `node tools/splat/inventaire_tailles.js` relit les fiches de la vue et propose les k.
Une classe retirée efface ses planches ; une planche neuve reçoit son `.png.import` (« keep »).

Détails (RELIQUATS ③) : `node tools/splat/cuire.js <recette> --details [--controle DOSSIER]` cuit les
SUR-COUCHES de détail de la recette (`lib/details.js` : nervures, duvet, poils, éclat, revers, pruine,
glandes, gouttes, étamines) → `<recette>_details.json` + `<recette>_details_x<z>[_k…].png`, mêmes vues
et classes que la pièce de base, sans la recuire. Toute la table (17 recettes, ~12 processus) :
`node -e "console.log(Object.keys(require('./tools/splat/lib/details').DETAILS).join('\n'))" | xargs -P 12 -I{} node tools/splat/cuire.js {} --details`.

Options de `cuire.js` : `--sortie` (défaut `assets/splats`), `--controle DOSSIER`
(planche de contrôle humaine), `--lacets N` (défaut : la recette, sinon 8),
`--inclinaisons` (défaut : la recette, sinon `-30,0,30`),
`--paliers 0.5,1,…`, `--actuel capture.png:x,y,w,h` (pièce actuelle de la vue
collée sous le contrôle). Deux cuissons donnent des fichiers identiques à l'octet
(`sha256sum assets/splats/*`).

## Fichiers

| Fichier | Rôle |
|---|---|
| `cuire.js` | orchestration : sculpter une fois, photographier N fois, écrire |
| `mesurer_vues.js` | mesure des sauts de silhouette selon le nombre de vues |
| `lib/iso.js` | caméra de cuisson calée sur `WorldView.Projection.cs` (0,39 px/cm × palier) |
| `lib/codes.js` | passes ink-studio → codes de palette indexée (ton + orientation) |
| `lib/style.js` | PASSE PIXEL-ART ③ : filtre majoritaire, ton par élément, rampes par matériau, contour (objets) |
| `lib/planche.js` | rangement en planches (une par palier) + manifeste JSON |
| `lib/classes.js` | RELIQUATS ② : classes de taille par recette (k, taille nominale dans la mesure de la vue, correction √2 des organes ronds) |
| `inventaire_tailles.js` | RELIQUATS ② : tailles réelles demandées par la vue (fiches lues par `portraits/table_cs.js`) → k proposés |
| `lib/details.js` | RELIQUATS ③ : détails des feuilles et organes en sur-couches (table recette → détails + paliers, un sculpteur par détail posé sur les sites des limbes) |
| `lib/controle.js` | planche de contrôle : rampe 5 tons + soleil fixe (règle du shader) |
| `controle_feuilles.js` | planche de contrôle de toute la bibliothèque (relue sur disque) |
| `lib/limbe.js` | un limbe en volume depuis un contour 2D de la vue (pli, gaufrage, pétiole) |
| `lib/feuille.js` | fabrique de recettes de feuille (fiche → recette) |
| `lib/trous.js` | degrés de trous D5 : morsures (bord) et grêle (criblage), solides négatifs |
| `recettes/*.js` | une recette = un organe sculpté (contrat en tête de `feuille_composee.js`) |
| `recettes/touffe.js` | fabrique des touffes du kit (`touffe_<forme>.js`, une par `LeafShape`) |
| `lib/organe.js` | ③ fabrique des recettes d'organes (têtes, fruits, boutons, bois) : couches, axe tassé à l'oblique de la vue, briques pétale/boule/tige/corolle |
| `recettes/tete_*.js`, `fruit_*.js`, `gousse`, `chaton`, `epi_*`, `panicule`, `bouton`, `fleuron` | ③ organes (une recette par forme dessinée par la vue, champ `vue` du manifeste) |
| `controle_organes.js` | ③ planche de contrôle des organes (relue sur disque, couches superposées) |
| `recettes/bois.js` + `couture_bois.js` | ③ tronçons d'écorce + MESURE de couture sur le pommier an 10 — bois NON livré (joints visibles), cf. 00_etat ③ |
| `recettes/ecorce.js` + `cuire_ecorces.js` | BOIS & ARBRES ② : écorces 13 essences (12 arbres + Generique) × 3 âges, cylindre périodique photographié de face → `assets/splats/ecorces_x{4,8,16,32}.png` + `ecorces.json` (bandes de tons, couture mesurée). Parallèle : `node tools/splat/cuire_ecorces.js --liste \| xargs -P 8 -I{} node tools/splat/cuire_ecorces.js --seulement {} --cache D` puis `node tools/splat/cuire_ecorces.js --cache D [--controle DOSSIER]` |
| `recettes/limbe_graminee.js` | BOIS & ARBRES ③ : limbes des graminées (« large » 1,5 cm, « etroit » 0,6 cm : nervures en ombre, cœur clair, bords), même contrat de bande, cuits par `node tools/splat/cuire_ecorces.js --jeu limbes [--controle DOSSIER]` (~6 s) → `assets/splats/limbes_x{4,8,16,32}.png` + `limbes.json` |
| `recettes/bouquet_corolles.js`, `bouquet_boutons.js` | BOIS & ARBRES ④ : bouquet de fleurs d'arbre (11 corolles en dôme, couches pétales + cœur) et bouquet de boutons, palier ×4 seul (4 lacets, 3 variantes) → `PlantRenderer.BouquetsArbre.cs`. `node tools/splat/cuire.js bouquet_corolles` (~10 s) |
| `recettes/lisiere.js` + `lisiere_<forme>.js` | LISIÈRE ① : kit de la lisière (10 formes de `DecorLayer.Kit.cs`, `boites` = ses `Tailles` × 3 variantes ; la cuisson ajuste le zoom pour remplir la case) → `assets/splats/lisiere_<forme>_kit.png` + `.json`, lus par `visuals/DecorLayer.KitSplats.cs`. `lisiere.js` est une fabrique (ne se cuit pas seule). Les 10 : `ls tools/splat/recettes \| grep '^lisiere_' \| sed 's/\.js$//' \| xargs -P 10 -I{} node tools/splat/cuire.js {}` |
| `recettes/rameau_aplati.js` | LISIÈRE ① (L4) : rameau aplati du sapin (aiguilles plates en peigne, couche `stomates` dessous) ; sert le bouquet `Conifere` de la lisière et le sapin du jardin ×8-×32 (②) |
| `cuire_mycelium.js` + `recettes/mycelium.js` | LISIÈRE & CHARGEMENT ④ : écran de chargement en mycélium (coupe de sol : spore → hyphes → manteau mycorhizien → carpophore), chaque splat âgé par `born` → `assets/chargement/mycelium_couleur.png` (960×270 : fond \| mycélium) + `mycelium_ages.png` (480×270, âge × 255). `node tools/splat/cuire_mycelium.js [--maquette DOSSIER]` (~2,5 min ; maquette = porte de décision, vue vs vérité à p = 0,1/0,4/0,7/1) |
| `cuire_tapis.js` + `lib/tore.js` + `lib/tapis.js` + `lib/flanc.js` + `recettes/tapis_*.js` | SOL & MÉTÉO ①② (12 géométries : terre fine/motteuse, sable-gravier, sable fin (DEC-66), herbe rase, paille, BRF, aiguilles, feuilles mortes, neige, craquelé, flanc — `flanc: true` = mur vu de face, bande pavée en longueur seulement, faces gauche/droite empilées ; `pasMaxCm` = pas plafonné plus fin) ① : matériaux PAVABLES (tore de côté P = 1 m, 50 cm à ×64), cellule = boîte du losange (78×39 px à ×1 ; 39×39 à ×0,5), variantes à bord commun (4 / 2 / 1), ton = hauteur → `assets/splats/tapis_<recette>_x<z>.png` (variantes côte à côte) + `tapis.json` (couture, écart entre variantes, histogramme des tons). Parallèle : `node tools/splat/cuire_tapis.js tapis_terre_motteuse --liste \| xargs -P 3 -I{} node tools/splat/cuire_tapis.js tapis_terre_motteuse --seulement {} --cache D` puis sans `--seulement` (`--controle DOSSIER` : pavage 3×3 à ×1/×4/×8), ~3 min |
| `recettes/sol.js` + `sol_<forme>.js` | SOL & MÉTÉO ⑤ : objets épars au sol (tige, brindille, branche, souche, fragments, motte, sillon, empreinte), posés à plat, 8 lacets (motte 4), couches `mousse`/`coeur`, classes de taille du bois (`lib/classes.js`) → `assets/splats/sol_<forme>_x<z>[_k…].png`, lus par `visuals/PiecesSol.cs`. Les 8 : `ls tools/splat/recettes \| grep '^sol_' \| sed 's/\.js$//' \| xargs -P 8 -I{} node tools/splat/cuire.js {}` (~30 min murales, bois en tête) |
| `recettes/meteo.js` + `meteo_<forme>.js` | SOL & MÉTÉO ⑥ : pièces de météo (goutte-strie 3 inclinaisons, flocon 4 poses, grêlon + `reflet`, couronne d'éclaboussure 4 temps) ; la VARIANTE est une POSE choisie par la vue ; cuites ×0,5→×8 (la vue plafonne à ×8) → `assets/splats/meteo_<forme>_x<z>.png`, lues par `visuals/PiecesSol.cs`. Les 4 : `printf "goutte\nflocon\ngrelon\ncouronne\n" \| xargs -P4 -I{} node tools/splat/cuire.js meteo_{}` (~2 s) |
| `recettes/faune.js` + `faune_<espece>.js` + `controle_faune.js` | FAUNE & CHAMPIGNONS ① : bêtes sculptées à la main (une recette par espèce, repère du corps de `FauneSilhouettes`, longueur LUE dans `MacroLife.Especes` / `ForagerLayer.Guilds`) ; la VARIANTE est une POSE (`poses` du manifeste : `repos`, `alerte`, `vol_a`, `vol_b`, `pose`), une couche par couleur de partie (`teintes` = [indice de couleur FauneSilhouettes, ton], −1 = dôme), 8 lacets, paliers où la bête fait ≥ 3 px → `assets/splats/faune_<espece>_x<z>.png`. `node tools/splat/cuire.js faune_merle` ; contrôle (poses × lacets + icône actuelle à gauche, capture `tools/capture_vm.sh -K`) : `node tools/splat/controle_faune.js faune_merle SORTIE.png --capture frame.png`. ② : `paliers` imposés (puceron ×16-×32), pollen (taille lue dans l'appel `Poser(… "pollen" …)` de ForagerLayer), `horsJeu` (lombric, portrait seul : longueur et couleurs posées dans la recette). ③ : 7 vertébrés (hérisson, geai, écureuil, mulot, campagnol, rapace — envergure sculptée, cuit sans altitude —, couleuvre) |
| `recettes/carpo.js` + `carpo_<espece>.js` + `controle_carpo.js` | FAUNE & CHAMPIGNONS ④ : 13 champignons sculptés à la main ; la VARIANTE est un STADE (`poses` : `bouton`, `mi`, `ouvert`, `putride`) ; teintes = [champ de `CarpophoreStyles` (0 Chapeau, 1 Ombre, 2 Pied, 3 Detail), ton] ; gabarit LU dans `CarpophoreLayer.DrawChampignon` (densité 0,5) × `Taille`, 3 classes rondes k = 0,71/1/1,41 enregistrées par la fabrique ; 1 lacet (4 : pleurote, polypore), ×2-×32 → `assets/splats/carpo_<espece>_x<z>[_k…].png`. Parallèle : `--liste \| xargs -P 12` + `--seulement {} --cache D`, puis assemblage. Contrôle (4 stades + chapeau actuel ×4 de `capture_vivant.sh planche`) : `node tools/splat/controle_carpo.js carpo_cepe SORTIE.png --capture actuels_x4.png`. Solides de révolution à distance corrigée de la pente (S.lathe d'ink : anneaux de tons sur un dôme) ; déchirures = solides négatifs |
| `recettes/structure.js` + `structure_<objet>.js` + `recettes/bois_scie.js` + `controle_structures.js` | STRUCTURES & MAISON ① : fabrique des structures posées (dimensions LUES dans le C# de la vue, `dimCm` ; la VARIANTE est un ÉTAT ; couches `arriere`/`avant` d'un contenant → la vue pose le remplissage entre les deux), 1 lacet, inclinaison 0 → `assets/splats/struct_<objet>_x<z>.png` (`node tools/splat/cuire.js structure_bac_compost`, ~2 min 20 ; `structure_tete_tuteur`, ~10 s). Bois scié du ruban (poteau carré vu par l'arête, fil + nœuds, contrat de bande des écorces) : `node tools/splat/cuire_ecorces.js --jeu struct_bois` (parallèle `--liste \| xargs -P 3` + `--seulement {} --cache D`, ~70 s murales) → `struct_bois_x<z>.png` + `struct_bois.json`. Contrôle (dessin actuel rejoué en JS à côté) : `node tools/splat/controle_structures.js DOSSIER` → `cs_x<z>.png` |
| `recettes/structure_<objet>.js` (②) + `controle_petites_structures.js` + `recettes/tapis_voile.js`, `tapis_filet.js` | STRUCTURES & MAISON ② : petites structures en PIÈCES que la vue assemble (états = `poses` du manifeste) — `rondin` (pile : 2 diamètres × 2 obliques, couches `ecorce`/`bout`), `ruche` (`plateau`/`corps`/`hausse`/`toit`, couches `bois`/`sombre`/`tole`), `pot` (3 classes de volume, couches `arriere`/`avant`), `bac_culture` (paroi × 2 obliques + coin), `supports` (nœud de treillis, chevron, traverse × 2 obliques), `habitat` (bûche percée a/b/c, couches `ecorce`/`bout`/`trous`), `racines` (chevelu/tassées, ×4-×32), `voile_fongique` (léger/moyen/dense, lib `reseau` de `mycelium.js`, ×4-×32). Obliques : `gauche` = axe ∥ est (longe la face avant gauche), `droite` = axe ∥ sud. Les 8 : `printf "rondin\nruche\npot\nbac_culture\nsupports\nhabitat\nracines\nvoile_fongique\n" \| xargs -P 8 -I{} node tools/splat/cuire.js structure_{}`. Voile (`couvert_pose`) et filet d'ombrière (`ombre_pose`, `sansSol` : jours vides) = matériaux pavables de `cuire_tapis.js` (`struct_voile_x<z>.png`, `struct_filet_x<z>.png`, géométries `voile`/`filet` de `tapis.json`). Contrôle : `node tools/splat/controle_petites_structures.js DOSSIER` → `cps_x<z>.png` |
| `cuire_icones.js` + `lib/icones.js` + `recettes/icone.js` + `recettes/icone_<objet>.js` + `controle_icones.js` | ICÔNES EN SPLATS ① : icônes de gestes = la recette rendue SANS soleil, réduite à 16 px par couverture (couche majoritaire, ton et normale moyens), SOLEIL FIXE haut-gauche, lettre = rampe du MATÉRIAU (table unique `RAMPES` de `lib/icones.js`, lettres de `visuals/IconeGeste.cs` lues dans le C#), contour K extérieur 4-connexe, point chaud = `pointe` 3D projetée sur un pixel peint → `assets/splats/icones/icones.json` (`icones` verbe → grille + point chaud, `mains` pose → idem, `animations`/`pastilles` réservés ④/③), lu par `visuals/IconesSplats.cs` (repli : grilles C#, Maj+F11). Fabrique : `recette(objet, …)` (outil sculpté, caméra `outil` en diagonale SNES via `le_long`) ou `depuis(recette de (d)/(c)/(a)/(e), …)` (objet importé, caméra `iso`). `node tools/splat/cuire_icones.js [icone_x …]` (sans argument : toutes ; les autres entrées sont gardées), contrôle ancien/neuf ×4 ×2 gazon/terre : `node tools/splat/controle_icones.js DOSSIER` → `ci_icones.png` |
| `recettes/ciel.js` + `ciel_<forme>.js` | FENÊTRE MÉTÉO ④ : pièces de l'encart du ciel (`cumulus`, `banc`, `lambeau` × 2 variantes, `astre`, `halo`, `brume` × 2), sculptées en px d'art à densité 8 dans le repère écran, une couche (`nuage`/`astre`/`halo`/`brume`, teinte = palette de la vue, non cuite), **une seule vue** au `soleilFixe` (option de recette de `cuire.js` : vue 0 seule, soleil haut-gauche) → `assets/splats/ciel/ciel_<forme>_x{4,8}.png`. Les 6 : `printf "cumulus\nbanc\nlambeau\nastre\nhalo\nbrume\n" \| xargs -P 6 -I{} node tools/splat/cuire.js ciel_{}` (~2 s chacune) |
| `recettes/girouette.js` + `girouette_coq.js`, `girouette_croix.js` | FENÊTRE MÉTÉO ④ : girouette sur la souche de cheminée — `girouette_coq` (coq + flèche + douille, **16 lacets** × 4 vues, attache = pivot) et `girouette_croix` (axe + croix cardinale fixe, 1 lacet, attache = centre de la croix) ; hauteurs au-dessus du chapeau dans `notes.dims_cm` ; rangées dans `maison/` (préfixe `girouette`). `node tools/splat/cuire.js girouette_coq` |
| `recettes/anemometre.js` + `anemometre_mat.js`, `anemometre_tete.js` | FENÊTRE MÉTÉO ④ : anémomètre devant la porte — mât fixe (attache = milieu du mât) + tête à 3 coupelles en **4 poses de rotation** (30°, symétrie d'ordre 3), 4 vues ; rangés dans `structures/` (préfixe `anemometre`). Contrôle des trois familles : `node tools/splat/controle_fenetre_meteo.js DOSSIER` |
| `recettes/interieur_appentis_etageres.js`, `interieur_appentis_recolte.js` + `interieur_appentis_recolte_<famille>.js`, `interieur_recolte_{formes,contenants,bottes}.js` | RÉCOLTE GARDÉE ⑤ : étagères et perche de l'appentis (table des places des récoltes), contenants par famille (`cageot`, `panier`, `caisse`, `sac_noix`, `sac_grain`, `botte`, `tresse`), poses `<etat>_<niveau>_z<zone>` (mots du pont ; 3 zones cuites, la vue translate) → `assets/splats/interieur/`. Parallèle : `--liste \| xargs -P 14` + `--seulement {} --cache D`, puis assemblage (~3 min pour les 7). Contrôle : `node tools/splat/controle_perspective_recolte.js DOSSIER` → `recolte_familles.png`, `recolte_piece.png` |
| `cuire_portraits.js` | ⑥ PORTRAITS : 3 par espèce (jeune · mûre · fin de cycle / hiver), plante entière en pleine couleur → `assets/portraits/<Espece>_<etat>.png` + `portraits.json` (`--manifeste`, `--liste`) |
| `controle_portraits.js` | ⑥ planches de contrôle des portraits (relues sur disque) |
| `portraits/table_cs.js` | ⑥ lit la table des espèces DANS le C# de la vue (littéraux FichePort, FicheLiane, RecetteRameaux, palettes…) — source unique |
| `portraits/moteur.py` | ⑥ cycle de vie, stades et squelettes (lianes, arbres) rejoués par le moteur Python, lecture seule |
| `portraits/sculpteur.js` | ⑥ sculpteur mandataire (pose une recette ②③ déplacée/tournée/à l'échelle) + palettes pleine couleur |
| `portraits/organes.js` | ⑥ index « nom vue → recette » lu dans les recettes + contexte d'un portrait (boîte englobante) |
| `portraits/etats.js` | ⑥ les 3 états (D6) depuis `life_cycle` / `deciduous` du moteur, couleurs d'état |
| `portraits/ports_bas.js`, `ports_hauts.js`, `arbres.js` | ⑥ les ports en 3D : rosette, tapis, rampante, prairie · tige, chaume, buisson, volubile · arbres et lianes sur segments moteur |

## Format d'une pièce (= atlas du kit actuel, `PlantRenderer.Kit.cs`)

PNG RGBA8 : **R** = niveau du kit (2 ombre · 3 base · 4 lumière, éclairé vers le
bas — rendu littéral F11 OFF) ; **G** = code indexé `128 | ton << 4 | orientation`
(`visuals/PaletteIndexee.cs`) ; **B** = 0 ; **A** = 255 posé / 0 vide. Le n° de
palette (R,G du pixel final) est posé à l'assemblage par `modulate`.
Manifeste : `vue` (noms de la vue servis par la recette = table « nom vue →
recette »), `trous` (paliers, variantes et degrés cuits) ; par pièce `palier`,
`taille_px` (touffes du kit, planche `kit`), `trou` + `degre` (pièces trouées), `inclinaison_deg`, `variante`, `lacet_deg`
(0 = organe vers l'est, sens trigo vu du dessus), `planche`, `rect` [x, y, w, h],
`attache` [x, y] en px de la pièce (là où l'organe tient à sa tige).
RELIQUATS ② : `classes` [{ `echelle`, `taille_cm` }], `taille_nominale_cm`, `rond` (manifeste) et
`echelle` + `taille_cm` (pièce) — `taille_cm` est dans la MESURE DE LA VUE (cf. `lib/classes.js`).
③ : `couches` (manifeste) et `couche` (pièce) — un organe multicolore donne une pièce
PAR COUCHE et par vue, même attache ; la vue pose une palette par couche.
