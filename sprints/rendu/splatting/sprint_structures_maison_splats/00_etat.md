# sprint_structures_maison_splats — état (famille (d) du programme splats)

**Conception FIGÉE le 2026-12-02** (Nico : lot 1 arbitré, conception consolidée « ok ») →
`docs/rendu/splatting/conception_structures_maison_splats.md` (LIRE §2 décisions S1-S9, §3 modèle). Ouvert le 2026-12-02 (`/conception`).
Golden attendu : **`bce813af…` INTACT partout** (vue + outillage ; `data/code/` et pont jamais modifiés).
F5 en pause jusqu'au nouveau PC → le sprint livre une liste F5 (d), pas de F5.

## Contexte
- Famille (d) de D7 (`docs/rendu/splatting/conception_precuisson_splats.md`), backlog
  `docs/rendu/splatting/backlog_splatting.md`, patron le plus récent = (c)
  `conception_faune_champignons_splats.md` ; matériaux pavables = (e) `conception_sol_meteo_splats.md` §3.1
  (tore iso, variantes à bord commun ; `tapis_flanc.js` = précédent d'un matériau VERTICAL) ; tube de bois
  lissé + écorce cuite = S2 `conception_bois_arbres.md` ; infra pièces = `visuals/PiecesSol.cs`.

## Constat lu au code (2026-12-02)
- `visuals/CompostStructure.cs` (245 l.) : bac (caisse 34 cm, paroi 26 cm, se remplit ∝ masse), pile (rondins +
  assise d'humus), ruche (3 hausses, faces remplies de miel ∝ miel/10, abeilles au trou de vol ∝ essaim), voile
  fongique (9 brins ∝ colonisation + point « jeune carpophore »). Couleurs littérales, hors palette indexée.
- `visuals/ContainerStructure.cs` (294 l.) : pot (tronc-cône, hauteur ∝ √volume), bac N×M (cellules 44 cm, paroi
  28 cm), surface teintée par substrat (6 recettes), racines fond ouvert, racines tassées (nain), pot dans la maison
  posé sur l'appui d'une fenêtre (`interieur`).
- `visuals/SupportRenderer.cs` (140 l.) : tuteur, treillis, pergola (+ ombre), perchoir ; **hauteur variable** (moteur).
- `visuals/HabitatAuxiliaire.cs` (49 l.) : tige + 1-3 rondelles rouges pointées de noir (signe, pas un objet réel).
- `visuals/HouseNode.cs` (361 l.) : maison granite + ardoise en `_Draw` (un lot), dimensions **paramétrables**
  (moteur), 4 orientations D35, éclairage **fixe par mur** (`WallLight` : sud 1,10 … nord 0,72) → ne suit pas
  le soleil réel. Ombre portée animée = `WorldView.Maison.cs` (hors périmètre).
- **Hors liste mais même nature** : `visuals/CoverLayer.cs` (146 l.) voile/cloche (`couvert_pose`) + ombrière
  (`ombre_pose`), aplats translucides par plot ; ni (d) ni (e) ne le couvrent.
- Échelle : 0,39 px/cm à ×1 → maison 8 m ≈ 312 px à ×1, **≈ 10 000 px à ×32** (atlas GPU ≤ 2048 × 16 384).
- `assets/splats/` = 94 Mo (alerte 200).

## Décisions arrêtées
- **S1 (Nico, lot 1)** : `CoverLayer` (voile/cloche + ombrière) ENTRE dans (d). Le moteur ne distingue pas voile et
  cloche (`couvert_pose` = dose seule) → une seule image « voile », translucide, opacité ∝ dose ; ombrière = filet.
- **S2 (Nico, lot 1)** : maison **modulaire** — matériaux pavables verticaux (moellons, chaînages, essentage) +
  toit (ardoise) + pièces (fenêtres, porte, lucarne, cheminée), palette indexée (suit le soleil réel, `WallLight`
  fixe abandonné), dimensions lues au moteur comme aujourd'hui. Ombre portée (`WorldView.Maison.cs`) inchangée.
- **S3 (Nico, lot 1)** : ruche = **1 → 3 hausses selon miel** (geste apicole réel, plus de miel vu à travers les
  parois) ; essaim = abeilles de (c) au trou de vol.
- **S4 (Claude, sans objection)** : habitat d'auxiliaires = **bûche percée** sur sa tige (1-3 rondelles du moteur),
  osmie de (c) posée à un trou comme signal d'habitation ; plus de rondelle rouge symbolique.
- **S5 (Claude)** : bois d'œuvre (piquets, poteaux, planches, tige) = primitive `RubanTexture` de S2 + matériau
  « bois scié » cuit (patron écorces) → hauteurs du moteur servies sans étirer ; remplissages (compost, humus,
  substrats) = matériaux de (e) ; voile fongique = grammaire d'hyphes de `mycelium.js` (la lib, pas la scène) +
  stade `bouton` de (c) ; pot intérieur = fenêtre de la maison (S2).
- **S6 (Claude)** : interrupteur Maj+F11 / `SYMBIOSE_SPLATS=0` conservé (anciens dessins intacts) ; adaptateurs
  en partials `*.Splats.cs` ; paliers ×0,5→×32.

## Tronçons (golden `bce813af…` intact partout)
| # | Kickoff | État |
|---|---|---|
| ① | `01_atelier_structures.md` — bois scié + bac à compost + tuteur 2 hauteurs, **porte de décision** | **FAIT 2026-12-03 — porte PASSÉE** (commité `8b253d7c`) |
| ② | `02_petites_structures.md` — pile, ruche, pot, bac, supports, habitat, racines, voile, filet, voile fongique | **FAIT 2026-12-03** (commité `774442ad`) |
| ③ | `03_maison.md` — matériaux de mur/toit pavés en 2D + pièces, **porte atlas ×32** | **FAIT 2026-12-03 — porte atlas PASSÉE** (non commité) |
| ④ | `04_vue_structures.md` — 5 adaptateurs `*.Splats.cs`, signaux, couvertures | **FAIT 2026-12-03** (non commité) |
| ⑤ | `05_vue_maison.md` — `HouseNode.Splats.cs`, soleil réel, pot intérieur | **FAIT 2026-12-03** (non commité) |
| ⑥ | `06_revue_f5.md` — revue ×0,5→×32, liste F5 (d), clôture | **FAIT 2026-12-03** (non commité) — sprint CLOS côté code |
Ordre : ① → (②, ③) ; ④ après ② ; ⑤ après ③ et ④ ; ⑥ en dernier.

## Comptes rendus
### ① Atelier des structures — FAIT 2026-12-03, porte de décision PASSÉE
- **Livré** (outillage seul, aucun C#) : `tools/splat/recettes/structure.js` (fabrique : `dimCm` lit les constantes
  C#, `boite`/`planche` = bois d'œuvre avec fil + nœud, couches de profondeur), `structure_bac_compost.js` (4 poteaux,
  3 planches ajourées par paroi, couches **`arriere` / `avant`** : la vue posera le compost ENTRE les deux → caché par
  les parois avant sans tri), `structure_tete_tuteur.js` (pointe taillée 4 pans inégaux + méplat ; attache = base de
  la tête, `notes.dims_cm.tete` = 11 cm à retrancher au ruban), `bois_scie.js` (bande du ruban, 3 variantes, période
  40 cm) cuite par `cuire_ecorces.js --jeu struct_bois` (+6 lignes), `controle_structures.js` → `mesures/cs_x*.png`.
  Atlas : `struct_bac_compost_*`, `struct_bois_*`, `struct_tete_tuteur_*` (+ `.json`, `.import`).
- **Dessin actuel = rendu équivalent** (pas de capture `capture_vm.sh`) : `DrawBac`/`DrawTuteur` rejoués en JS
  (polygones sans anticrénelage, constantes et couleurs LUES dans le C#, orientation 0, tout × palier).
- **Lisibilité** (`cs_x0_5`, `cs_x1`) : bac ×0,5 (13×9 px) se lit comme une caisse ouverte, aussi bien que l'aplat
  actuel (un peu plus moucheté) ; dès ×1 nettement mieux (planches, intérieur). Bois scié ≠ écorce dès ×4 (fil
  droit parallèle + nœud sombre + arête médiane vs fissures en fuseau) ; à ×0,5 aucune bande (2 texels) et à ×1-×2
  les deux sont quasi lisses (règles des paliers bas des écorces : v0 ×2 non cuite, muette).
- **Couture** du fût 150 cm : 0 texel jusqu'à ×4 ; ×16 ≤ 23/9 576, ×32 ≤ 102/37 500 [3 variantes] — **pas 0** :
  poteau nu = 0 (mesuré), le reste vient des motifs creusés (arrondi flottant au seuil de creusement, copies à ±P
  exactes ; veines recoupées en 3 tubes d'une période : inchangé). Les écorces livrées vont jusqu'à 1 129/37 500.
  Invisible sur `cs_x16`/`cs_x32`. Accepté, signalé.
- **Coût** [VM 16 cœurs, charge `uptime` 2,4-7,1] : bac 139 s (1 processus ; photo ×32 = 49 s, sculpture 34 s) ;
  bandes 68 s murales (3 processus) ; tête 10 s. Poids : 122 ko pour les 3 jeux. Atlas max : bac ×32 1 659×550
  (2 couches côte à côte), bois ×32 452×500 — ≤ 2 048 × 16 384. Deux cuissons de la tête = mêmes octets.
- **Extrapolation** [estimé, non mesuré] : ② ≈ 12 recettes ≤ 3 états ≈ 36 prises × ~140 s → **~10-15 min
  murales** à `xargs -P 12`, **≤ 3 Mo** ; ③ 5 matériaux 2D (repère `tapis_flanc` = 283 ko, ×2,5 pour 1 m de
  haut) + 5 pièces → **≤ 1 h murale, ≤ 7 Mo**. Total **≈ 10 Mo** (≤ 20 Mo avec une recuisson) ≪ 60 Mo ; ≪ 12 h.
  `assets/splats/` 94 Mo → ~105 Mo attendus.
- **Écarts au kickoff** : (a) orientation de la bande **plate** (contrat écorces C3), pas « normale » — le modelé
  des 2 faces vient de la moitié du ruban (gauche = face sud, droite = face est) : proposition pour ④, appliquée
  dans la planche ; (b) largeur de la bande = **diagonale iso** du poteau (2 × côté × 0,39 px/cm = 4,7 px à ×1,
  12 cm-écran) : poteau carré vu par l'arête ; l'actuel dessine 2,3 px → **le tuteur s'épaissit** (point F5) ;
  (c) bac et tête : **1 lacet** (carré, invariant aux 4 rotations D35), inclinaison 0.
- **Golden** `bce813af…` INTACT. Aucun C# touché.

### ② Recettes des petites structures — FAIT 2026-12-03
- **Livré** (outillage seul, aucun C#, `data/code/` lu seulement) : 8 recettes `recettes/structure_<objet>.js`, ÉTATS =
  `poses` du manifeste (la vue choisit, jamais au hash), 1 lacet, inclinaison 0 :
  `rondin` (pile : `fin|gros` × `gauche|droite`, couches `ecorce`/`bout`, attache = centre de l'axe, la vue empile la
  pyramide 4-3-2-1 de DrawPile) · `ruche` (`plateau`/`corps`/`hausse`/`toit`, couches `bois`/`sombre`/`tole`, attache =
  centre de la base, hauteurs `notes.dims_cm.hauteurs` ; trou de vol face sud) · `pot` (`godet`/`moyen`/`grand` =
  VOLUME_GODET du moteur 2 L / moyenne géom. 12,25 L / PotVolumeRefL 75 L → h 4,9 / 12,1 / 30 cm ; couches
  `arriere`/`avant`, l'intérieur seulement dans `arriere`) · `bac_culture` (`paroi_gauche|droite` 44 × 28 cm + `coin`) ·
  `supports` (`noeud`/`chevron`/`traverse` × 2 obliques, couches `bois`/`fer`) · `habitat` (bûche percée `a|b|c` =
  rang de la rondelle, couches `ecorce`/`bout`/`trous`) · `racines` (`chevelu`/`tassees`, ×4-×32) · `voile_fongique`
  (`leger`/`moyen`/`dense` = même colonie coupée à l'âge 0,4/0,7/1, ×4-×32). Obliques (`structure.js OBLIQUES`) :
  `gauche` = axe ∥ est (longe la face avant gauche), `droite` = axe ∥ sud. Fabrique : + `cylindre` (axe couché, section
  tassée, bouts plats en couche à part). Matériaux pavables (`cuire_tapis.js`) : `tapis_voile.js` → `struct_voile`
  (plis = ondes entières, couture **0** à tous paliers), `tapis_filet.js` → `struct_filet` (maille 4 cm, fils
  dessus-dessous, option neuve **`sansSol`** = pas de terrain, jours VIDES ; couture 0 sauf ×32 9/1 265 472).
  Contrôle : `controle_petites_structures.js` → `mesures/cps_x<z>.png` (actuel | splats assemblés comme ④) +
  `controle_struct_voile_x4.png`, `controle_struct_filet_x16.png` ; `controle_structures.js` exporte ses outils.
- **Lecture à l'œil** (`cps_x*`) : ruche 1/2/3 hausses distinctes dès ×1 (aussi ×0,5) ; bûche percée = tronçon
  d'écorce dès ×2, trous lisibles dès ×8 seulement (Ø 8-12 mm = 0,6-1 px à ×2) — « hôtel » à ×2 tient à la forme +
  l'osmie que posera ④ ; pile, pot (lèvre, ombre interne), bac de culture assemblé, treillis (nœuds), pergola
  (chevrons), perchoir : nettement mieux que l'actuel dès ×2.
- **Coût** [VM 16 cœurs, 8 recettes + 5 tâches de tapis en parallèle, charge `uptime` 3,5-4,7] : ruche 400 s, pot 355 s
  (recuit 210 s), supports 351 s, bac 254 s, voile fongique 197 s, rondin 194 s, habitat 68 s, racines 54 s ; tapis
  voile + filet ≈ 15 min murales (filet ×32 le plus long). **Poids : 1,5 Mo** (82 PNG + manifestes) ;
  `assets/splats/` 94 → **96 Mo**. Déterminisme : recuisson de `racines` = mêmes octets.
- **Écarts au kickoff / décisions** : (a) `mycelium.js` : `reseau(h, cfg)` paramétré (départ, pointes, domaine,
  cible facultative) et exporté — défaut = la scène ; **écran de chargement recuit = mêmes octets** (sha256 vérifié) ;
  (b) filet : un fil d'1 m recopié 9 fois par l'atelier était trop lourd (> 10 min à ×4, abandonné) → fils en
  tronçons d'une maille ; maille 4 cm (pas 2,5) ; sous ×1 le filet est plein (maille < 1 px) ; (c) cordons fongiques
  et racines (2-3 mm) cuits **dès ×4** seulement (en dessous : traits actuels gardés par ④) ; (d) pot : largeur =
  `PotHalfCm` pour les 3 classes comme aujourd'hui → le godet de 2 L est une soucoupe de 32 cm × 5 cm (point F5 ;
  le moteur ne donne pas de largeur) ; (e) aucun gabarit de bois scié ajouté : poteaux de pergola, montants de
  treillis et tige d'habitat servis par la bande `piquet` (largeur du ruban = ④) ; (f) dimensions non-constantes du
  C# (facteur 0,9 de DrawPile, 0,72 de DrawPot) recopiées et signalées ; px de HabitatAuxiliaire convertis à 0,39 px/cm.
- **Golden** `bce813af…` INTACT. Aucun C# touché.

### ③ Recettes de la maison — FAIT 2026-12-03, porte atlas ×32 PASSÉE
- **Livré** (outillage seul, aucun C#, `data/code/` lu seulement) :
  - `lib/mur.js` (neuf) : MUR PAVÉ EN 2D. Repère CISAILLÉ de la vue : X̃ = x − y, Ỹ = z − y (cm) → écran
    X = 0,39·X̃, Y − X/2 = −0,39·Ỹ (face gauche ; droite = miroir écran). Une face verticale s'y lit sans
    déformation (photo de face, comme le flanc) ; un PAN INCLINÉ aussi, par une transvection (`cadre`
    `pan_avant` : X̃ = s + r, Ỹ = r(1 + t) ; `pan_arriere` : X̃ = s − r, Ỹ = −r(1 − t)) → cellule RECTANGULAIRE
    P × P(1 ± t). Reliefs = champs de hauteur par couche (le plus saillant possède le point) ; normales vraies
    rendues par la transposée. Faces dérivées : `droite` = colonnes inversées + normales x ↔ z ; chaînage
    `*_coin_g|d` (coin à la 1re / dernière colonne). Texel : **B = n° de couche** (neuf : un matériau pavé porte
    plusieurs palettes), R/G comme les planches.
  - `lib/tore.js` : `repliquer(…, { py })` = période en x ET y (les deux anciens modes : **octets identiques**,
    `tapis_flanc` ×0,5-×4 et `struct_voile` ×0,5-×1 recuits = `cmp` égal).
  - `cuire_maison.js` (neuf, patron cuire_tapis) → `assets/splats/maison_<matériau>_x<z>.png` + `maison.json`.
  - Matériaux : `maison_mur_moellons` (5 assises/m, granite + **variété rousse 28 %** + joints de chaux en
    retrait ; couches `granite`/`granite_roux`/`chaux` ; **4/2/1 variantes à bord commun**, joints montants
    intérieurs re-tirés), `maison_mur_chainage` (bande 60 cm, 4 pierres/m harpées 56/33 cm, `granite_clair` +
    lits `chaux`, texels vides hors pierres → posé SUR les moellons ; faces droites décalées d'une pierre :
    harpage), `maison_mur_essentage` (écailles à bas arrondi, 12 rangs/m), `maison_toit_ardoise` (14 rangs par
    mètre de course, joints montants, cadres `pan_avant` + `pan_arriere`).
  - Pièces (cuire.js, poses `gauche`/`droite` = miroir écran, `recettes/maison.js` fabrique ; `structure.js`
    reçoit `prefixe`/`vue`/`notes`, sorties des recettes existantes inchangées) : `maison_fenetre` (112 × 141,
    encadrement 3 pierres + linteau + appui à larmier, 2 vantaux × 3 carreaux), `maison_porte` (96 × 223, linteau
    monolithe, seuil, planches), `maison_lucarne` (à bâtière, 90 × 60 + faîtage 45°, creusée sous le pan),
    `maison_cheminee` (souche 90 × 60 × 160 cm, assises croisées, chapeau de chaux, pied creusé par les 2 pans),
    `maison_faitage` (tronçon d'1 m de lignolet, répété). ATTACHES : centre de la baie (fenêtre, porte), pied de
    façade SUR le pan (lucarne), point du faîte (cheminée, faîtage). `sousPlan` = creux sous un pan (plan tassé
    à OBLIQUE·t, exact pour un plan).
  - Contrôle : `controle_maison.js` → `mesures/cm_x<z>.png` = capture actuelle (`capture_vm.sh -z z -c` cible
    du palier) | même vue rendue avec les matériaux + pièces (maison par défaut complète, orientation 0).
- **Vérifié au code (prémisse du kickoff réfutée)** : les « 2 croupes » de HouseNode sont des **TRIANGLES
  VERTICAUX** (WorldView.Maison : faîte d'un pignon à l'autre, à l'aplomb du milieu du mur) → **pas de croupe**,
  2 pans inclinés seulement, **une seule pente-type** ; les pignons = matériau de MUR (contrôle : essentage, qui
  garde l'aspect ardoise d'aujourd'hui). **Pente cuite QUANTIFIÉE t = 22/39 (29,4°)** au lieu de 0,57 (29,7°) :
  0,39·(1 ± t) doit être entier (61 / 17 px par m de course à ×1) → le ⑤ pose le faîte à `mur + D/2 · 22/39`
  (−2,4 cm sur la maison par défaut) ou accepte ce glissement.
- **Porte atlas** (critère : ≤ 2048 × 16 384, période ≤ 1 m, couture 0) — **PASSÉE sans réduire la période** :
  période 1 m partout ; plus grandes planches ×32 : chaînage 749 × 4 992, toit 1 248 × 4 992 (4 faces : avant 1 952
  + arrière 544, × gauche/droite), moellons/essentage 1 248 × 2 496 ; ×16 ≤ 624 × 2 496. Couture **0 texel** sur
  tous les matériaux et paliers sauf toit ×16 **1/339 488** (hauteur de cellule non dyadique 15,641 u : arrondi
  flottant de la recopie) ; écart entre variantes des moellons **0** (×1-×8). Matériaux : **1,9 Mo**, 264 s
  murales [VM 16 cœurs, `xargs -P 12`, charge 5-13]. **Pièces** (planches ×32, largeur ≤ 2 048) : fenêtre
  2 002 × 15 011, porte 1 990 × 14 315, faîtage 1 661 × 1 775, cheminée ≤ 2 048 (chapeau ramené de 5 à 2 cm de
  débord : 2 109 px avant), fenêtre (appui ramené de 4 à 2 cm : 2 052 px avant). **Lucarne : ×0,5-×16 seulement**
  — à ×32 elle ferait 3 280 px de large (son toit file 190 cm jusqu'au pan de 29°) ; la couper en ≥ 4 morceaux
  par oblique doublerait la cuisson → **repli S9 au ⑤ : planche absente → ancien dessin à ×32** (seul écart à la
  porte, signalé ; si Nico la veut à ×32 : découpe en quartiers, ½ journée de cuisson). Poids pièces ≈ 3 Mo ;
  cuisson ≈ 37 min murales pour fenêtre + porte + faîtage (`-P 10`), ~1 h pour lucarne + cheminée [charge 6-13,
  RAM 11 Go : ~2 Go par prise ×32 → pas plus de 4-6 prises en parallèle]. Caches des pièces (80-120 Mo par prise)
  sur `~/.cache/symbiose_splat_maison3` : le `/tmp` tmpfs était plein (cf. (f)).
- **Lisibilité** (`cm_x*`, témoins Palette16, soleil fixe haut-gauche) : ×0,5 la maison se lit « pierre + ardoise
  normande » (appareil fin, chaînages clairs aux angles, pignon d'écailles) ; dès ×2 nettement plus riche que les
  aplats (moellons bombés, joints, harpage, rangs d'ardoise) ; le pan arrière (17 px/m) se lit en stries. Tons de
  l'ardoise limités à 0-3 : un pan tourné vers le soleil monte de 2 crans (règle du shader), sinon il sature
  (vu au contrôle ×1, corrigé). Pièces : fenêtres à petits carreaux, porte à planches, encadrements clairs se
  lisent dès ×1 ; à ×8-×32 jambages en pierres, larmier, croisillons en retrait, vitre sombre.
- **Écarts au kickoff / décisions** : (a) la maison ne cuit **pas de croupe** (cf. ci-dessus) ; (b) B = couche
  (nouveau canal, à lire au ⑤) ; (c) lucarne plus petite que l'actuelle (90 × 60 contre ~115 × 73) : son toit
  file jusqu'au pan (190 cm de recul), coût ∝ profondeur ; (d) chaînage 60 cm de large (l'actuel 13 % du mur =
  104 cm) ; (e) aucune variante pour chaînage/essentage/ardoise (motifs réguliers) ; (f) `/tmp` (tmpfs 5,7 Go)
  plein à 98 % par d'autres sessions (`…/6235938d…` 4,2 Go) — nettoyé seulement mes fichiers.
- **Golden** `bce813af…` INTACT. Aucun C# touché.


### ④ Vue des petites structures — FAIT 2026-12-03
- **Livré** (vue C# seule, `data/code/` et pont non touchés) : atelier `visuals/StructuresSplats.cs` (jeux « toutes
  variantes = états », `Oblique(dx, dy)` = sens écran de l'axe monde → `gauche`/`droite`, `Poser` toutes couches,
  `Dim` = `notes.dims_cm` des manifestes, fût de **bois scié** `Bois()`/`Fut()` = bande `piquet` v0 recopiée avec
  l'orientation PLATE remplacée par la FACE (moitié gauche 3 = sud, droite 1 = est, proposition ① a) + texel (0, 0)
  plat pour les aplats, une période par quad coupée en haut ; `Pave()`/`Paver()` = matériau pavé en UV continus ;
  `Surface()` = compost/humus/substrat au matériau du TAPIS résident (TapisMateriaux, (e)), aplat sinon ; classe
  `Passes` = un lot par texture CONSÉCUTIVE, peints dans l'ordre d'appel). 5 partials `CompostStructure.Splats.cs`,
  `ContainerStructure.Splats.cs`, `SupportRenderer.Splats.cs`, `HabitatAuxiliaire.Splats.cs`, `CoverLayer.Splats.cs`
  (une ligne `if (DessinerSplats()) return;` en tête de chaque `_Draw` ; `_Process` = redessin à la signature
  Tic + palier). Repli = l'ancien `_Draw` entier (Maj+F11, planche absente, pièce < 3 texels, ×0,5 pour fûts/rondins).
- **Shader** `objets_sol.gdshader` : texel REPLIÉ (modulo positif) → pavage en UV > 1, sans effet sur les pièces.
  **Alpha global vérifié** : le shader sort `v_mod.a` (alpha du SOMMET) et ne lit le A du texel que comme posé/vide
  → opacité ∝ dose par la couleur de sommet, jours du filet intacts. Aucune proposition à faire.
- **Signaux** (règles d'avant) : bac = `arriere` → compost (`terre_motteuse`, palette CompostCol, hauteur ∝ masse,
  plancher 12 %) → voile fongique SUR le compost → `avant` ; pile = assise d'humus pavée (alpha ∝ masse) + 1-10
  rondins (gros/fin par rang, triés fond → avant) ; voile fongique `leger|moyen|dense` (seuils 0,55 / 0,85 ; dès ×4,
  traits d'avant dessous) + 0-3 boutons `carpo_coprin` (coprin chevelu = champignon du compost) en VoileCol ;
  ruche = plateau + corps + `1 + floor(HaussesEnPlus=2 × miel/10)` hausses + toit, abeilles `faune_abeille` au trou
  de vol (face sud fixe à l'écran), n = round(6 × essaim), `vol_a`/`vol_b` à 2 Hz déphasées au rang (redessin de la
  seule ruche) ; pot = classe la plus proche (log) du volume, `arriere` → disque de substrat → `avant`, racines
  tassées à la lèvre avant ; bac N×M = modules (coins + parois) triés par profondeur écran, substrat entre fond et
  devant, cellules du fond vers l'avant ; fond ouvert = 2 `chevelu`, fermé = liseré ; supports = fûts coupés à la
  hauteur du moteur + tête / traverse / nœuds / chevrons cuits, ombre de pergola gardée ; habitat = tige ruban
  (0,6 bande ≈ 3 px) + 1-3 bûches `a|b|c` + osmie à un trou au hash de la position (si ≥ 3 px) ; couvertures =
  losanges pavés voile/filet (cellule de la variante 0 seule : ×32 = 12 Mo au lieu de 50), alpha 0,55 / 0,85 ×
  (0,5 + 0,5 dose). Pot intérieur : fenêtre actuelle gardée en aplats (le ⑤ la remplace par `maison_fenetre`).
- **Captures VM** (`tools/capture_vm.sh -w 1 -n 3 --no-build`, image 3 → `mesures/vue4/`) : `gestes_lisibles`
  (bac, pile, ruche, pot) ×1/×4 ON+OFF, ×4 orientation 1, ×16 ruche ON+OFF, ×16 pot (orientations 0 et 2), ×32 bac ;
  `objet_en_main` ×8 habitat ON+OFF ; `nucleation` ×8 perchoir orientation 2 ON+OFF ; `niche_thermique` voile ×4
  ON+OFF, ×16. **Non capturés** (aucun banc ne les pose, `data/code/` interdit) : bac de culture N×M, tuteur,
  treillis, pergola, ombrière (filet) → F5. Lecture : bac/pot/ruche/pile/voile nettement plus riches que les aplats
  dès ×4 ; bac ×32 (planches, compost, voile) propre ; voile continu d'un plot à l'autre ; ON/OFF bascule entier.
- **Écarts au kickoff / décisions** : (a) voile fongique du BAC posé sur le compost (l'ancien flottait à 6 cm, devant
  les planches) ; (b) disque de substrat du pot = lèvre − 1,9 cm (débord + paroi de `structure_pot.js`) : le −0,9 du
  contrôle ② masquait la lèvre arrière ; (c) pots : hauteur = la classe cuite (3 hauteurs) et non plus √volume
  continu ; (d) nouvel atelier `StructuresSplats.cs` (6ᵉ fichier) : les 5 adaptateurs partagent jeux, fût, pavage et
  passes ; (e) PalierLisible sert de règle « sous 3 px » au niveau du nœud (repli entier), les sous-pièces
  (racines, voile fongique, abeilles) ont leur repli propre en aplats ; (f) bouton = `carpo_coprin` en palette
  VoileCol (un jeu « structures_bouton », classe 1 seule).
- **Envois GPU** (`tools/perf_vm.sh -b gestes_lisibles -z 4 -c 1875,1625 -w 1 -n 6`, journal hors /tmp) : splats ON
  **59 draw calls** [banc entier, n=6 relevés, VM charge 3,6-4] contre **87** splats OFF [idem — OFF coupe AUSSI le
  sol et les plantes en splats : l'écart n'est pas celui des seules structures]. Par nœud (lu au code) : bac 3 passes
  (+1 bouton), ruche 2, pot 3, pile 2, support 2, habitat 2-3, couvertures 2 au total — contre 1 envoi par
  DrawColoredPolygon/DrawLine avant (bac ≈ 12).
- **Taille** (`compte_ldc.py`, code pur) : StructuresSplats 167, CompostStructure.Splats 147, ContainerStructure.Splats
  129, SupportRenderer.Splats 80, HabitatAuxiliaire.Splats 54, CoverLayer.Splats 41 — tous ≤ 300.
- **Golden** `bce813af…` INTACT. `dotnet build` : 0 erreur, 0 avertissement.
- **Points F5 (④)** : (1) ABEILLES et OSMIE à l'échelle de la faune du jeu (`longueur_cm` 13 / 12 cm « taille vue »,
  comme les butineurs) : sur la ruche ×16 six abeilles grandes comme une hausse, l'osmie grande comme la bûche — à
  trancher (garder la cohérence avec ForagerLayer, ou une échelle réelle propre aux structures) ; (2) fût de tuteur /
  perchoir 4,7 px à ×1 (l'ancien 2,3 px, ① b) ; poteau de pergola ×1,5, tige d'habitat ×0,6 ; (3) opacités du voile
  (0,55) et du filet (0,85) ; (4) seuils du voile fongique (0,55 / 0,85) et `HaussesEnPlus` ; (5) bac de culture
  N×M, tuteur, treillis, pergola, ombrière jamais vus à l'écran (pas de banc) ; (6) les couvertures ignorent le relief
  des plots (comme avant) ; (7) lumière des faces de la ruche/du pot cuites à 1 lacet : le soleil réel les module.


### ⑤ Vue de la maison — FAIT 2026-12-03
- **Livré** (vue C# seule, `data/code/` et pont non touchés) : `visuals/MaisonSplats.cs` (chargeur : cellules
  cadre × face × variante de `maison.json` découpées en petites textures REPLIÉES par le shader → pavage en UV
  continus ; un jeu PiecesSol PAR pièce — à ×32 fenêtre 2 004 × 15 011, ensemble elles dépasseraient 16 384 ;
  pièce non cuite au palier → palier inférieur, texels doublés ; teintes de couche = couleurs Palette16 de l'ancien
  dessin) ; `visuals/HouseNode.Splats.cs` (partial : REPÈRE DE FACE col = X − X₀, rangée = Y − Y₀ ∓ col/2 en
  texels → un mur est un rectangle, découpé par Sutherland-Hodgman en cases de moellons (variante au hash par
  case), bandes de chaînage (coin_g à col 0, coin_d à la dernière colonne), moitié basse du mur ouest-monde en
  essentage (règle de l'ancien dessin), PIGNON (mur sans pan) en essentage, pans `pan_arriere` / `pan_avant`
  ancrés à l'égout ; pièces : fenêtres/porte aux (u, v) de DrawOpenings, lucarne à 42 % de la course du pan sud,
  faîtage 1 tronçon/m + cheminée à 30 % triés fond → avant ; `_Process` redessine à la signature palier/LUT/
  interrupteur seulement). `HouseNode.cs` : une ligne `if (DessinerSplats()) return;` ; repli = ancien `_Draw`
  entier (Maj+F11, matériau absent). `objets_sol.gdshader` : **filtre de couche** (octet B du sommet = couche + 1,
  0 = inchangé ; B des sommets existants = 0, vérifié) → un polygone posé une fois par couche, sans dédoubler les
  textures. `BudgetCuisson` compte `MaisonSplats.Octets`. Pot intérieur (S8) : `ContainerStructure.FenetreMaison`
  pose `maison_fenetre` (taille réelle, bas de baie au pied du pot), repli = aplats du ④.
- **Captures** (`mesures/vue5/`, `lancer.sh`) : ×0,5 orientations 0-3, ×1 ON/OFF, ×1 orientation 2, ×1 soleil
  −60/+60, ×4, ×16 (fenêtre), ×32 (fenêtre, toit). Rotation propre aux 4 orientations ; **le mur au soleil
  change** (−60 : mur est clair, pan sud sombre ; +60 : l'inverse) ; mur nord/ouest ombré quand vu ; détail
  ×16/×32 net (moellons, jambages, ardoises). Pan arrière visible en stries derrière le faîte (pente 29° < élévation
  de la vue, comme avant).
- **Mémoire** (journal `[MaisonSplats]` + `[PiecesSol]`) : matériaux ×0,5-×4 ≤ 1,5 Mo, ×16 15,5 Mo, ×32 61,8 Mo ;
  pièces ×32 ≈ 120 (fenêtre) + 114 (porte) + 60 (cheminée) + 36 (lucarne ×16) + 12 (faîtage) Mo → **≈ 400 Mo à ×32**
  [calculé des tailles d'atlas, n=1] sur le budget de 1 Go ; chargement ×32 ≈ 2,5 s [VM, n=2].
- **Envois GPU** (`perf_vm.sh -b smoke -z 1 -c 1000,1000 -n 3`, différence avec `-x Objects`) : maison ≈ **24
  envois ON contre ≈ 4 OFF** [n=3 relevés, VM, « Objects » contient aussi les autres objets du banc] — une passe
  par texture consécutive (pans, 1-4 variantes de moellons, 4 bandes de chaînage, essentage, 5 pièces).
- **Clic sur le mur** (`-M`) : 0/0 sur le banc par défaut ; BancClicMur ne lit pas HouseNode et la géométrie
  (WorldView.Maison, zone de clic, ombre) n'a pas changé → verdict inchangé par construction.
- **Écarts au kickoff / décisions** : (a) pas de croupe (cf. ③) : 1 pan avant + 1 pan arrière + pignon visible en
  essentage ; pente géométrique 0,57 gardée (aucune retouche de WorldView.Maison), texture cuite à 22/39 ;
  (b) lucarne ×32 = pièce ×16 aux texels doublés (au lieu de l'ancien dessin : jamais d'aplat mêlé aux splats) ;
  (c) lucarne posée seulement si le pan SUD est le pan avant (avant : sur le mur 2 même pignon) ; (d) filtre de
  couche ajouté au shader partagé ; (e) faîtage : round(longueur / 1 m) tronçons.
- **Taille** (code pur) : HouseNode.Splats 194, MaisonSplats 125, ContainerStructure.Splats 138 ; HouseNode.cs 238.
- **Golden** `bce813af…` INTACT. `dotnet build` : 0 erreur, 0 avertissement.
- **Points F5 (⑤)** : (1) mémoire ≈ 400 Mo à ×32 et ~2,5 s de chargement au passage ×32 (à surveiller sur le PC,
  piste ⑥ : ne charger que la pose utile, ou plafonner les pièces à ×16) ; (2) ≈ 20 envois pour la maison contre 1 ;
  (3) lucarne : toit sombre très présent à ×0,5-×1 (forme cuite au ③) et ×32 en texels doublés ; (4) fenêtre du
  pot intérieur à taille réelle (112 cm) derrière un godet de 32 cm ; (5) essentage à la fois sur la moitié basse
  du mur ouest ET sur les pignons ; (6) contraste des faces au soleil (ardoise saturée ? granite au nord ?) ;
  (7) fines coutures entre pièces de l'encadrement visibles à ×16.

### ⑥ Revue ×0,5→×32, liste F5 (d), clôture — FAIT 2026-12-03 (non commité, golden `bce813af…` INTACT, build 0 avert.)
- **Fait** : 24 captures (`mesures/vue6/lancer.sh` les rejoue) complétant `vue4/` et `vue5/` → la revue couvre ×0,5, ×1,
  ×2, ×4, ×8, ×16, ×32 pour bac / pile / ruche / pot (banc `gestes_lisibles`) et la maison (banc `smoke`), en
  orientations 0 + 1 (et 2-3 pour la maison), splats ON / OFF ; mesures draw calls, mémoire, poids, taille ; liste F5 (d) ;
  clôture (`backlog_splatting.md` (d) → CLOSE côté code, D144 complétée). **Aucun code modifié** : aucun défaut évident
  à corriger à l'œil (pas de trou, pas de pièce mal posée, rotation propre, ON/OFF entier).
- **Lecture** [jugée par l'agent sur captures VM llvmpipe, n=1 par cas, pas par Nico] :
  - ×0,5 : bac, pot, ruche (toit clair), pile se distinguent comme de petits objets ; l'aplat OFF est plus net mais plat.
  - ×2 : bac à planches et compost, pile de rondins, pot à lèvre, ruche 1 hausse + abeilles ; nettement plus riches
    qu'OFF ; à l'orientation 1, la face éclairée du bac passe à l'autre côté (la lumière suit la rotation).
  - ×16 bac : planches, fil, nœuds, voile fongique sur le compost ; faces gauche/droite inversées en orientation 1 ✓.
  - ×32 : pile = rondin à fil net mais **le voile fongique de la pile passe DEVANT le rondin** (translucide, il croise
    l'écorce — sur le bac il est posé sur le compost depuis le ④ (a), sur la pile il reste au-dessus des rondins comme
    l'ancien dessin) → point F5 ; ruche = **abeilles plus grosses qu'une planche** (point ④ (1), confirmé) ; pot ×32 =
    terre cuite lisse en 2 tons (aucun grain : juste, ou trop nu ?).
  - Maison ×2 (orientations 0, 1) : moellons, chaînage clair aux angles, pignon d'écailles ; ×4 orientation 3 : pan
    sombre côté ombre ✓ ; ×8 : coutures fines dans l'encadrement de fenêtre (point ⑤ (7), confirmé) ; ×16 orientation 2 :
    essentage du pignon jointif avec l'ardoise ✓.
- **Draw calls** [`perf_vm.sh -n 4`, VM llvmpipe, n=4 relevés de 1 s, n=1 run par cas, charge `uptime` 3,9-7,4 ; Δ =
  avec − couche `Objects` masquée ; OFF = `SYMBIOSE_SPLATS=0`, qui coupe aussi sol et plantes en splats] :

  | cas | ON (Δ Objects) | OFF (Δ Objects) |
  |---|---|---|
  | `gestes_lisibles` ×4 (④, n=6) | 59 | 87 |
  | `gestes_lisibles` ×16, bac | 47 (**+5**) | 54 (+12) |
  | maison `smoke` ×4 | 68 (**+21**) | 50 (+1) |
  | maison `smoke` ×16 | 62 (**+15**) | 49 (+1) |

  Lecture : les petites structures coûtent MOINS d'envois qu'avant (lots par texture au lieu d'un envoi par polygone) ;
  la maison coûte +15 à +21 envois (une passe par texture consécutive : pans, variantes de moellons, chaînages,
  essentage, 5 pièces) au lieu de 1. Totaux sous la référence PC de 143 [cadrage différent de la référence].
- **Mémoire des atlas** [calculée des tailles d'atlas des journaux, RGBA8, n=1 banc] — petites structures (`gestes_lisibles` :
  compost + conteneurs + bouton ; supports/habitat/couvertures absents du banc) : ×0,5 < 0,1 Mo · ×2 0,1 · ×8 2,8 ·
  ×16 11,3 · ×32 30,4 Mo. Maison : matériaux ×0,5 0,1 · ×2 0,4 · ×4 1,5 · ×8 4,6 · ×16 15,5 · ×32 61,8 Mo ; + pièces
  ×16 ≈ 108 Mo, ×32 ≈ 340 Mo → **maison ≈ 124 Mo à ×16, ≈ 400 Mo à ×32** sur le budget de 1 Go. Construction au passage
  ×32 : fenêtre/porte ≈ 0,75-0,87 s chacune [VM chargée, n=4] → à-coup ≈ 2,5 s (⑤). **Non optimisé ici** (le kickoff
  interdit toute nouvelle fonctionnalité) : piste (ne charger que les poses visibles, ou plafonner les pièces à ×16)
  laissée au F5 / à une dette si le PC le confirme.
- **Poids** [`du`] : `assets/splats/` **101 Mo** (3 264 fichiers ; alerte 200 Mo) dont `struct_*` + `maison_*` 6,5 Mo
  (304 fichiers PNG + JSON + `.import`) — conforme à l'extrapolation du ① (≈ 10 Mo).
- **Taille** (`tools/compte_ldc.py`, code pur) : tous les fichiers du sprint ≤ 300 — le plus gros HouseNode.cs 237,
  HouseNode.Splats 194, controle_petites_structures.js 186, ContainerStructure.cs 176, StructuresSplats 167 → aucun `/refactor`.
- **Écarts au kickoff** : (a) captures 2 orientations faites sur bac / pile / ruche / pot / maison seulement : bac de
  culture N×M, tuteur, treillis, pergola, ombrière n'ont aucun banc (cf. ④) et l'habitat / le perchoir / le voile ne sont
  vus qu'aux paliers du ④ → F5 ; (b) `journal/`, `journal.md`, mémoire projet laissés à l'orchestrateur (consigne de
  l'orchestrateur) ; (c) aucun correctif de code (rien d'évident) ; (d) première mesure ×16 ON faite à charge 7,4 (ms
  aberrantes, le compte d'envois reste valide).

## F5 (d) — à jouer AVEC S1-S3 (`sprint_lisiere_chargement/00_etat.md` §« F5 EXHAUSTIF »), (e) (`sprint_sol_meteo_splats/00_etat.md` §« F5 (e) ») et (c) (`sprint_faune_champignons_splats/00_etat.md` §« F5 (c) »)
F5 complet **différé** jusqu'à ce que la famille (f) soit faite (style splat homogène partout). Outils : **Maj+F11**
avant/après (splats ↔ anciens dessins) · **PgUp/PgDn** rotation · **C** rapport (ligne « précuisson X/1024 Mo ») · **F4**
perf. Bancs : `gestes_lisibles` (bac, pile, ruche, pot), `objet_en_main` (habitat), `nucleation` (perchoir), `niche_thermique`
(voile), monde par défaut (maison). Captures de référence : `mesures/vue4/`, `vue5/`, `vue6/`. Chiffres VM non transposables au PC.

### 24. Compost : bac, pile, voile fongique (②④)
- [ ] **Remplissage du bac** : composter plusieurs fois → le compost monte entre les parois (plancher 12 %), caché par les
      planches avant ; retourner / épandre → il baisse.
- [ ] **Pile de bois** : empiler → 1 à 10 rondins en pyramide (gros au fond, fins devant), assise d'humus qui fonce avec la masse.
- [ ] **Voile fongique** léger → moyen → dense (seuils 0,55 / 0,85 à juger) dès ×4, traits fins sous ×4 ; 0-3 boutons de
      coprin. Sur le bac il est posé SUR le compost ; **sur la pile il passe devant le rondin à ×16-×32** (⑥) : gênant ?
- [ ] Bac à ×0,5-×1 : caisse lisible ? bois scié ≠ écorce dès ×4 (fil droit + nœud) ?

### 25. Ruche et abeilles (②④)
- [ ] **Hausses 1 → 3 selon le miel** (miel 0 → 10 ; `HaussesEnPlus` = 2) ; récolter le miel → les hausses redescendent.
- [ ] **Abeilles au trou de vol** ∝ essaim (0-6), battement 2 Hz déphasé : vivant ? **Taille** : à ×16-×32 une abeille
      fait plus qu'une planche de hausse (échelle « vue » de la faune) — garder la cohérence avec les butineurs (c) ou
      passer à l'échelle réelle pour les structures ?
- [ ] Trou de vol toujours face sud à l'écran : juste aux 4 orientations ?

### 26. Conteneurs : pot, bac de culture, racines, pot à la fenêtre (②④⑤)
- [ ] **Pot** : 3 classes (godet 2 L / moyen / grand 75 L) ; le godet = soucoupe de 32 × 5 cm (largeur fixe) : choquant ?
      Pot ×32 en terre cuite lisse : trop nu ? Substrat teinté par recette (6 recettes) au matériau du tapis.
- [ ] **Racines** : fond ouvert → chevelu sous le pot (dès ×4) ; nain → racines tassées à la lèvre avant.
- [ ] **Bac de culture N×M** (jamais vu à l'écran, aucun banc) : parois et coins jointifs, substrat entre fond et devant.
- [ ] **Pot à la fenêtre** (semis intérieur) : la vraie fenêtre de la maison (112 cm) derrière un godet de 32 cm : échelle ?

### 27. Supports, habitat, couvertures (②④)
- [ ] **Hauteurs de supports** : tuteur, treillis, pergola, perchoir coupés à la hauteur du moteur sans étirer le bois ; tête
      de tuteur taillée ; nœuds du treillis, chevrons de pergola + ombre gardée. Fûts 4,7 px à ×1 (avant 2,3) : trop épais ?
      (tuteur, treillis, pergola jamais vus à l'écran — aucun banc ; perchoir : `nucleation`.)
- [ ] **Bûche percée + osmie** : 1-3 bûches selon les rondelles ; trous lisibles dès ×8 ; osmie à un trou (≥ 3 px) =
      signe d'habitation ; osmie grande comme la bûche à ×8+ (même question d'échelle que les abeilles).
- [ ] **Voile et filet selon la dose** : voile translucide (0,55) et ombrière en filet (0,85) × (0,5 + 0,5 dose) — opacités ?
      continuité d'un plot à l'autre ; les couvertures ignorent le relief des plots (comme avant).

### 28. Maison (③⑤)
- [ ] **Soleil du matin / du soir** : le mur est s'éclaire le matin, l'ouest le soir ; pan d'ardoise saturé ? granite nord trop sombre ?
- [ ] **4 orientations** (PgUp/PgDn) : pignon d'écailles, pans avant/arrière, chaînages aux angles, fenêtres et porte suivent.
- [ ] Essentage à la fois sur la moitié basse du mur ouest ET sur les pignons : voulu ?
- [ ] **Lucarne** : toit sombre très présent à ×0,5-×1 ; posée seulement si le pan sud est devant ; ×32 = texels ×16 doublés.
- [ ] ×8-×16 : fines coutures entre pièces de l'encadrement de fenêtre (vues sur la VM) — visibles au PC ?
- [ ] Ombre portée de la maison et clic sur le mur : inchangés (géométrie non touchée).

### 29. Paliers, mémoire, bascule (④⑤⑥ — rapport C sur le PC)
- [ ] **×32 sur la maison** : à-coup au premier passage (≈ 2,5 s [VM, n=2]) et ligne « précuisson » (maison ≈ 400 Mo à ×32,
      124 Mo à ×16 [calculé, n=1]) ; si gênant : ne charger que les pièces visibles, ou plafonner les pièces à ×16.
- [ ] Rapport C au PC ×4 près de la maison : envois (maison +15 à +21 [VM] au lieu de +1 ; référence ≤ 143).
- [ ] **Maj+F11** : bascule immédiate splats ↔ anciens dessins pour TOUTES les structures et la maison, sans trou.
- [ ] Paliers ×0,5 → ×32 sur chaque structure : rien ne disparaît sous 3 px (repli aux anciens dessins), pas de saut de taille.

## §REPRISE
**Famille (d) CLOSE côté code le 2026-12-03** (①→⑥, golden `bce813af…` intact, build 0 avertissement). ⑥ non
commités : commit `feat(structures⑥) : revue ×0,5→×32, liste F5 (d), clôture du sprint` par l'orchestrateur (fichiers du ⑥ :
ce `00_etat.md`, `mesures/vue6/` (24 captures + `lancer.sh` + `perf_*.txt` + journaux), `docs/rendu/splatting/backlog_splatting.md`,
`DETTE.md` (D144)) ; restent à l'orchestrateur : `journal/` + `journal.md`, mémoire `project_refonte_splatting`. F5 (d) :
sections 24-29 ci-dessus, à jouer avec S1-S3, (c) et (e) quand (f) sera faite. **Prochain = `/conception` de (f) icônes.**
