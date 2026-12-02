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
| ② | `02_petites_structures.md` — pile, ruche, pot, bac, supports, habitat, racines, voile, filet, voile fongique | **FAIT 2026-12-03** (non commité) |
| ③ | `03_maison.md` — matériaux de mur/toit pavés en 2D + pièces, **porte atlas ×32** | à faire |
| ④ | `04_vue_structures.md` — 5 adaptateurs `*.Splats.cs`, signaux, couvertures | à faire |
| ⑤ | `05_vue_maison.md` — `HouseNode.Splats.cs`, soleil réel, pot intérieur | à faire |
| ⑥ | `06_revue_f5.md` — revue ×0,5→×32, liste F5 (d), clôture | à faire |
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


## §REPRISE
① et ② faits → prochains : ③ (maison, indépendant) puis ④ (vue des petites structures, après ②). Pour ④ : tables
d'états aux manifestes `struct_*.json` (`poses`, `couches`, `notes.dims_cm`), obliques `gauche`/`droite`
(structure.js OBLIQUES), assemblage de référence = `controle_petites_structures.js` ; voile/filet = géométries
`voile`/`filet` de `tapis.json` (filet : texels vides = jours). Lire `CLAUDE.md` + ce fichier + le kickoff du
premier tronçon « à faire » ; exécution par `/sprint-auto sprint_structures_maison_splats`. Chaque tronçon met à
jour sa ligne et ajoute son compte rendu ici.
