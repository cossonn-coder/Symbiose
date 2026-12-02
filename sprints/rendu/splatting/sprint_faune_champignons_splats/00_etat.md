# sprint_faune_champignons_splats — état (famille (c) du programme splats)

**Conception FIGÉE le 2026-12-02** (`/conception`, Nico : lot 1 arbitré, découpage « ok ») →
`docs/rendu/splatting/conception_faune_champignons_splats.md` (LIRE §2 décisions C1-C9, §3 modèle).
Golden attendu : **`bce813af…` INTACT à chaque tronçon** (vue + outillage ; `data/code/` et pont jamais modifiés).

## Contexte et contraintes (Nico, 2026-12-02)
- Famille (c) de D7 (`docs/rendu/splatting/conception_precuisson_splats.md`) ; liste des familles dans
  `docs/rendu/splatting/backlog_splatting.md` ; modèle le plus proche = famille (e)
  `conception_sol_meteo_splats.md` (son ⑤ « objets épars » → `visuals/PiecesSol.cs`, patron d'atlas par couche et par palier).
- **Golden `bce813af…` intact** : vue + outillage seuls, `data/code/` (pont compris) jamais modifié → aucune donnée neuve.
- **F5 complet différé** jusqu'à ce que (c), (d), (f) soient faites → ce sprint produit une liste F5 (c), pas de F5.
- **Animation = signal d'état** (DA SNES mignon) ; ×64 classé hors jeu au ⑧ de (e) → paliers ×0,5→×32.

## Constat lu au code (2026-12-02)
- `visuals/MacroLife.cs` (315 LDC, bande 🟡) : 18 espèces (table couleur + taille réelle cm), bêtes FIXES au repos,
  fondus in/out 0,6/0,9 s, **sursaut** 1,2 s sur geste (`Signal`), un lot ; icônes via `FauneIcones` (palette indexée,
  8 caps au hash, < 3 px = point de couleur, > 128 px = blocs k×k, écrasement 0,7 « trois-quarts »).
  `MacroLife.Mare.cs` : plancher de taille libellule, `NueeMoustiques` (4 px dansants par moustique, ≥ ×4).
- `visuals/FauneSilhouettes.cs` : 23 silhouettes (18 + 5 butineurs) + pollen, en ellipses de dessus, couleurs par
  partie (rampes RampesDa), tons, détails « Fin », motifs (bandes, segments, piquants, écailles), serpent ondulant.
- `visuals/ForagerLayer.cs` (+ `.Bord`) : butineurs qui sautent de fleur en fleur (mouvement = signal), pollen porté.
- `visuals/CarpophoreLayer.cs` + `CarpophoreStyles.cs` : 13 espèces, 7 formes (`FormeCarpo`), touffes, taille ∝ densité
  du réseau ±20 % au hash, **≥ ×4 seulement**, **couleurs LITTÉRALES (hors palette indexée → ne suivent pas le soleil)**.
- Snapshot : faune `[r, c, x, y, activite]` ; carpophore `[r, c, x, y, densite, role, espece, slot]`. Aucun état
  « mange / fuit / âge du chapeau » → toute pose doit se déduire de ce qui existe (geste, mouvement, fondu, densité).
- Encyclopédie : fiches animal/champignon MONO-niveau, sans portrait (portraits D6 = plantes seules, `visuals/Portraits.cs`).

## Décisions arrêtées
- **C1 (Nico, lot 1)** : **une recette sculptée à la main PAR ESPÈCE** (fidélité maximale à la DA), pas de grammaire
  de plans de corps. Étendu aux champignons par cohérence (13 recettes, Claude). Teintes = palette, une couche cuite
  par couleur de partie (patron souche `mousse`/`coeur` de (e)) ; table de couleurs de `FauneSilhouettes` = source des teintes.
- **C2 (Nico, lot 1)** : poses = **repos** (toutes) + **alerte** (remplace le sursaut sur geste) + **2 poses d'ailes en
  vol + posé** (butineurs, libellule) + champignons **4 stades : bouton → mi-ouvert → ouvert (pousse jouée à
  l'apparition) → putréfaction (jouée à la disparition, avant le fondu)**. Tout se déduit des signaux existants.
- **C3 (Nico, lot 1)** : **portraits encyclopédie inclus** : 1 par fiche mono-niveau = 23 faune (`FAUNE_ENCYCLO`, lombric
  compris — portrait seul, jamais en jeu) + 13 champignons (`FICHES_CHAMPIGNON`) = 36.
- Infra : réutiliser `PiecesSol` (atlas par couche et par palier) ; adaptateurs en partials (MacroLife 315 LDC).

## Tronçons (golden `bce813af…` intact partout)
| # | Kickoff | État |
|---|---|---|
| ① | `01_atelier_faune.md` — outil + 3 témoins (coccinelle, merle, abeille), **porte de décision** | **FAIT 2026-12-02, porte PASSE** (non commité) |
| ② | `02_invertebres_butineurs.md` — 13 espèces + pollen (lombric : portrait seul) | **FAIT 2026-12-02** (non commité) |
| ③ | `03_vertebres.md` — 7 espèces | **FAIT 2026-12-02** (non commité) |
| ④ | `04_champignons.md` — 13 × 4 stades × 3 classes | **FAIT 2026-12-02** (non commité) |
| ⑤ | `05_vue_faune.md` — MacroLife, ForagerLayer, PlancheFaune, nuée ; alerte, vol | **FAIT 2026-12-02** (non commité) |
| ⑥ | `06_vue_champignons.md` — palette indexée, pousse, putréfaction | **FAIT 2026-12-02** (non commité) |
| ⑦ | `07_portraits.md` — 36 portraits + fiche mono de l'encyclopédie | **FAIT 2026-12-02** (non commité) |
| ⑧ | `08_revue_f5.md` — revue ×0,5→×32, liste F5 (c), clôture | **FAIT 2026-12-02** (non commité) — sprint CLOS côté code |
Ordre : ① → (②, ③, ④) ; ⑤ après ②③ ; ⑥ après ④ ; ⑦ après ②③④ ; ⑧ en dernier.
Piège vérifié au code : `PiecesSol.Construire` ne garde que la variante 0 dès ×16 (`PalierUneVariante`) — ici
les variantes sont des POSES (⑤⑥ doivent lever cette réduction, jamais retirer une pose).

## Comptes rendus
### ① Atelier faune + 3 témoins — FAIT 2026-12-02 (non commité, golden `bce813af…` INTACT, aucun C#)
- **Fait** : fabrique `tools/splat/recettes/faune.js` (repère du corps de FauneSilhouettes, longueur LUE dans
  `MacroLife.Especes` / `ForagerLayer.Guilds` via `table_cs.dictionnaires`, désormais exporté ; couleurs lues dans
  `FauneSilhouettes`) ; recettes `faune_coccinelle` (repos/alerte), `faune_merle` (repos/alerte), `faune_abeille`
  (vol_a/vol_b/pose) ; 8 lacets, inclinaison 0, paliers où la bête fait ≥ 3 px (coccinelle ×16-×32, merle ×0,5-×32,
  abeille ×1-×32). Manifeste : `poses` (nom → variante), `teintes` (couche → [indice de couleur FauneSilhouettes, ton],
  −1 = dôme), `longueur_cm` (1 ligne ajoutée à `cuire.js`). Planche `tools/splat/controle_faune.js` (poses × 8 lacets
  par palier, icône actuelle découpée dans la capture `-K` à gauche, rampe témoin) → `mesures/cf_*.png`. README : 1 ligne.
  Atlas livrés dans `assets/splats/faune_{coccinelle,merle,abeille}*`. Deux cuissons = mêmes octets (sha256 vérifié, coccinelle).
- **Écarts au kickoff / décisions** : (a) les couches portent la langue `PartieFaune` `[couleur, ton]` ; les parties à ton
  fixe (taches, pattes, yeux = ton 0, membranes = ton 3-4) sont des couches à part (`sombre`, `ailes`, `oeil`) — la vue ⑤
  pose le ton fixe, pas le soleil. (b) Membranes de la coccinelle en alerte : aucune couleur dans sa table → ton 4 de la
  rampe rouge (à juger au F5). (c) **Taille** : la cuisson suit la vraie projection iso (comme les plantes) : une bête
  orientée en travers de l'écran est jusqu'à √2 plus longue que l'icône actuelle (qui pose `LongCm × 0,39` quel que soit
  le cap) ; et le grain des splats ajoute ~1 px par bord [mesuré sur une boule témoin de 0,3 et 3 cm] → coccinelle ×16 :
  ~7-9 px au lieu de 4,4. ⑤ doit choisir : garder (cohérent avec les plantes) ou compenser.
- **Mesures** [VM 16 cœurs, charge `uptime` 3,3-3,6, 3 cuissons en parallèle] : coccinelle 8,9 s, abeille 234 s,
  merle 414 s (×32 = 16 s/pièce merle, 4,5 s abeille : le gros palier domine). Poids PNG+JSON : coccinelle 24 Ko,
  abeille 377 Ko, merle 408 Ko. Atlas ×32 : merle 2013×1597, abeille 2005×946 (≪ 16 384).
- **Lisibilité** [jugée à l'œil par l'agent sur les planches agrandies, pas par Nico] : coccinelle ×16 = dôme rouge à
  points et tête sombres vs icône 4×2 px rouge/sombre → mieux ; merle ×1-×2 = oiseau en volume, bec orange vs cigare sombre
  → nettement mieux ; abeille ×1-×2 = insecte rayé ailé vs ovale → mieux. Poses distinctes dès ×4 (alerte merle en V,
  ailes hautes/basses/repliées de l'abeille, élytres ouvertes et membranes claires de la coccinelle) ; à 4-6 px l'alerte
  du merle reste lisible, les 3 poses de l'abeille se devinent. **Limite** : la planche `-K` n'a pas de colonne ×0,5/×1 →
  merle et abeille comparés à 4-6 px sans icône actuelle à côté (icône vue à ×2 seulement).
- **Extrapolation** [estimée depuis 3 témoins, hors mesure] : 23 bêtes (~53 poses) ≈ 2 h CPU, champignons (13 × 4 stades
  × 3 classes, 1-4 lacets) ≈ 1-1,5 h CPU → **≈ 3-4 h CPU, < 1 h murale à `xargs -P 12`** (seuil 24 h) ; git ≈ 12 Mo
  (≈ 8 bêtes + 3-4 champignons) → `assets/splats/` ≈ 96 Mo (seuil 80 Mo ajoutés, alerte 200).
- **Verdict de porte : PASSE** (plus lisible que les icônes ; ~4 h CPU ≪ 24 h ; ~12 Mo ≪ 80 Mo).
- **Points F5 (c)** : taille √2 + grain vs icônes (cf. c) ; ton 4 des membranes de coccinelle ; pattes de coccinelle
  repliées (sinon « grouille » à 5 px) ; ailes du merle claires au soleil (rampe `3a3850`).
- **Pour ②③** : `node tools/splat/cuire.js faune_<e>` ; parallèle par pose (`--liste | xargs … --seulement {} --cache D`)
  pour les grosses bêtes ; ×32 coûte ~75 % du temps.

### ② Invertébrés, butineurs, pollen — FAIT 2026-12-02 (non commité, golden `bce813af…` INTACT, aucun C#)
- **Fait** : 13 recettes sculptées (`recettes/faune_{puceron,limace,doryphore,chrysope,carabe,cloporte,libellule,
  moustique,syrphe,papillon,bourdon,osmie,pollen}.js`) + `faune_lombric.js` ; atlas `assets/splats/faune_<e>*` (13 bêtes,
  pas le lombric) ; planches de contrôle (poses × 8 lacets, icône `-K` du ① à gauche) `mesures/02_planches/cf_*.png` (14).
  Au sol `repos`/`alerte` ; ailés `vol_a`/`vol_b`/`pose` ; pollen `repos`. Signes gardés : cornicules, 3 rayures/élytre,
  dentelle (membrane + 3 nervures) et yeux d'or, stries irisées (ton 4 fixe), 7 tergites, abdomen annelé + ptérostigmas,
  bandes, ocelles cernés, queue blanche, fourrure de l'osmie (boules en relief), 2 ailes des diptères (syrphe, moustique).
- **Lombric** : recette seule pour ⑦ (portrait) ; cuite à ×4-×8 en scratch pour la planche `cf_lombric.png`, AUCUN atlas
  de jeu. Absent de toutes les tables de la vue → `horsJeu` (faune.js) : 10 cm, `#b0685a`/`#cc8a74` posés dans la
  recette (seules valeurs recopiées) — à migrer dans `FauneSilhouettes` si ⑦ l'y ajoute.
- **Écarts au kickoff / décisions** : (a) **kickoff incomplet** : pollen et lombric n'ont pas de longueur dans
  `MacroLife.Especes`/`ForagerLayer.Guilds` (faune.js levait) → faune.js lit la taille du pollen dans son appel
  `Poser(_lot, "pollen", …, 2.4f * z)` (6,15 cm « vus », ×2-×32) et accepte `horsJeu` + `paliers` imposés (+12 lignes).
  (b) **Puceron** : < 3 px réels à TOUS les paliers (×32 = 2,5 px) → la règle ne lui donnerait rien ; cuit à ×16-×32
  comme prescrit (pièces de 3-6 px, grain compris) — ⑤ tranche point ou pièce. (c) **Moustique** : ×16-×32 (≥ 3 px),
  pas ×8 (1,9 px). (d) **Libellule** : cuite à taille réelle ×2-×32 ; le PLANCHER de `MacroLife.Mare` (8/12/20 px à
  ×1/×2/×4 vs 2,7/5,5/11 réels) n'est pas cuit → ⑤ : icône à ×1 ou classes de taille. (e) Carabe « élytres entrouverts »
  gardé (kickoff) bien que beaucoup de carabes aient les élytres soudés. (f) Papillon posé = ailes OUVERTES (ocelles lisibles).
- **Mesures** [VM 16 cœurs, `xargs -P 12`, charge `uptime` 2,5-9] : 32 prises en **270 s murales** (assemblage depuis le
  cache ~1 min de plus). Poids git **+2,03 Mo** (`assets/splats/` 80,3 → 82,3 Mo, PNG+JSON+.import) ; bourdon 579 Ko,
  osmie 336, syrphe 322, papillon 303, libellule 154 Ko, les 8 autres < 90 Ko. Plus grand atlas ×32 : osmie 2040×579,
  bourdon 2028×1289 (≪ 16 384). Deux cuissons (scratch, assets) = mêmes octets (JSON comparés).
- **Poses peu distinctes à ×4-×8** [jugé à l'œil par l'agent sur les planches agrandies, pas par Nico] : doryphore
  (×8 : repos/alerte se confondent, rayures à peine), carabe (×4), puceron (×16-×32, tout est un amas de 3-6 px),
  moustique (×16 : `pose` ≈ tache sombre, ailes peu visibles même après correction), vol_a/vol_b des petits butineurs à ×1-×2.
  Bien distincts : chrysope (toit/V), limace (cornes/contractée), cloporte (plat/bosse roulée), libellule, papillon, bourdon, osmie.
- **Points F5 (c)** : taille √2 + grain (même écart que ①, pollen compris : boule ⇒ √2) ; plancher libellule ; puceron
  point ou pièce ; stries du carabe au ton 4 fixe ; couleurs du lombric ; nervures de la chrysope (ton 2 du vert).

### ③ Vertébrés — FAIT 2026-12-02 (non commité, golden `bce813af…` INTACT, aucun C#)
- **Fait** : 7 recettes sculptées `recettes/faune_{herisson,geai,ecureuil,mulot,campagnol,rapace,couleuvre}.js`,
  poses `repos`/`alerte` ; atlas `assets/splats/faune_<e>*` (×0,5-×32, campagnol ×1-×32) ; planches
  `mesures/03_planches/cf_*.png` (icône `-K` recapturée à gauche). README : la ligne faune complétée. Signes gardés :
  piquants à pointe claire semés en spirale de Fibonacci (alerte = boule, ni museau ni pattes) ; bande bleue barrée
  de noir + miroir et croupion blancs + moustache + huppe (geai, alerte = ailes en V) ; panache en chapelet de
  boules aussi large que le corps + pinceaux + cercle de l'œil (écureuil ; repos = 4 pattes queue en arc, alerte =
  dressé queue en « ? ») ; grandes oreilles, gros yeux, ventre clair, queue = corps (mulot, dressé en alerte) ; boule
  trapue, oreilles noyées, queue courte (campagnol, dressé) ; rémiges digitées + queue barrée (rapace : repos plané,
  alerte battement haut en V) ; chapelet d'œufs ondulant, taches dorsales alternées, collier clair bordé de noir
  (couleuvre ; alerte = lovée 1,7 tour, cou dressé).
- **Écarts au kickoff / décisions** : (a) **envergure du rapace** absente de toute table (silhouette ⑤ tassée à
  ~0,85 demi-longueur) → sculptée à l'échelle d'une buse, ±2,2 L = 66 cm pour 30 cm de long ; la longueur lue reste
  l'unique échelle. (b) Rapace cuit **sans altitude** (corps à w ≈ 0,3 L) : la hauteur de vol est l'affaire de ⑤.
  (c) Repos des rongeurs/écureuil = à quatre pattes, `alerte` = dressé (lecture du kickoff : la parenthèse décrit
  l'alerte comme pour le hérisson). (d) **Limite d'atlas tenue** : plus haut atlas ×32 = rapace 2013×8173
  (50 % de 16 384), puis geai 2024×3989, couleuvre 1965×2818 → aucun découpage à prévoir pour ⑤.
- **Mesures** [VM 16 cœurs, 14 prises à `xargs -P 12`, charge `uptime` 3,8 → 8,9] : **804 s murales** (assemblage
  depuis le cache 3 s). Poids **+3,29 Mo** [`du -sb`, PNG+JSON+.import] ; par bête : hérisson 654 Ko, rapace 665,
  geai 666, écureuil 514, couleuvre 448, mulot 204, campagnol 136. Déterminisme : l'atlas ×8 du hérisson cuit en
  essai (scratch) et celui des assets = mêmes octets (`cmp`).
- **Lisibilité** [jugée à l'œil par l'agent sur les planches ×8 agrandies, pas par Nico ; petits paliers ×0,5-×2
  NON inspectés (planches de 3 000-12 600 px de large, pas de recadreur sur la VM)] : les 7 se lisent et leurs deux
  poses sont distinctes à ×8 ; hérisson et couleuvre très nettement mieux que l'icône ; rapace : ailes claires au
  soleil (dessus en dôme), bras et main se lisent en deux « pilules ».
- **Points F5 (c)** : taille √2 + grain (même écart que ①②) ; envergure du rapace (66 cm) et son altitude ; ailes
  du rapace trop claires au dôme ? ; panache de l'écureuil un peu « boudin » (boules lisses) ; oreilles du mulot aux
  petits paliers ; vertébrés aux petits paliers (×0,5-×2) jamais vus à l'œil.

### ④ Champignons — FAIT 2026-12-02 (non commité, golden `bce813af…` INTACT, aucun C#)
- **Fait** : fabrique `tools/splat/recettes/carpo.js` + 13 recettes `carpo_<espece>.js`, variantes = **stades**
  (`poses` : bouton/mi/ouvert/putride), teintes `[champ de StyleCarpo (0 Chapeau, 1 Ombre, 2 Pied, 3 Detail), ton]`
  (couleurs LUES dans `CarpophoreStyles.Table`), 1 lacet (4 : pleurote, polypore), inclinaison 0, **×2-×32**.
  Atlas `assets/splats/carpo_*` (403 fichiers PNG+JSON+.import). Planche `tools/splat/controle_carpo.js` (4 stades
  par palier + chapeau actuel ×4 découpé dans `capture_vivant.sh planche` + rangée des 3 classes) →
  `mesures/04_planches/cf_*.png` (13) + `actuels_x4.png`. `controle_faune.js` exporte `rampe/vue/lirePlanche`
  (`require.main`). README : 1 ligne.
- **Échelle (unité vérifiée au code)** : `cap` de `DrawChampignon` = **px internes à ×1** (non multiplié par PxPerCm),
  `h` = cm. Gabarit LU par regex (densité de réf. 0,5) × `Taille` ; chapeau sculpté r = cap/(0,39·√2) (disque de la
  vue = boule iso, `rond`) ; classes **k = 0,71/1/1,41** enregistrées dans `CLASSES` PAR la fabrique (taille lue dans
  le C#, pas recopiée dans `lib/classes.js`) → `taille_cm` du manifeste = mesure de la vue (cap/0,39).
- **Écarts / décisions** : (a) **`S.lathe` d'ink inutilisable pour un dôme** (distance seulement horizontale → tons en
  anneaux concentriques sur le chapeau) → solide de révolution propre dans `carpo.js` (distance corrigée de la pente).
  (b) Le dessous d'un chapeau est invisible à 30° : lames = **jupe raide** + chapeau **penché ~10-15° en arrière** pour
  rosé, clitocybe, psilocybe, cèpe, amanites → bandeau rose/blanc/sombre sous le bord (signe des sosies gardé).
  (c) Putréfaction = profil `affaisse` (bord qui pend) + penché + **déchirures par solides négatifs** ; des rabats ou
  boules au bord se lisaient comme des pattes. Coprin : moignon noir, coulées et flaque d'encre ; consoles : secteurs
  secs écartés (fentes) ; morille : ratatinée, côtes en désordre. (d) Clitocybe : « creux » = couche Ombre posée au
  centre + bord relevé (comme l'ancien dessin). (e) Polypore : pas de bois sculpté, son dos touche le sol.
- **Mesures** [VM 16 cœurs, 52 prises à `xargs -P 12`, charge `uptime` 5,5 → 12,5] : **743 s murales** + assemblage 12 s.
  Poids **+2,79 Mo** [`du -sb`] (`assets/splats/` 85,6 → 88,4 Mo). Plus grand atlas : polypore ×32 k1,41 2025×1629.
  Déterminisme : `carpo_morille_x8.png` cuit en essai (scratch) et en assets = mêmes octets (`cmp`).
- **Lisibilité** [jugée à l'œil par l'agent sur les planches ×4-×16 agrandies, pas par Nico] : morille, tue-mouches,
  coprin, psilocybe, cèpe nettement mieux que les triangles ; 4 stades distincts dès ×4 pour les espèces à pied ; rosé
  (bandeau rose) vs clitocybe (centre creux, bord relevé) se distinguent. **Faibles** : pleurote (coquille = galet/feuille
  grise), polypore (pain), putride des petites espèces (hypholome, collybie) à ×2-×4 ; ×2 et ×32 peu inspectés.
- **Points F5 (c)** : pleurote/polypore peu lisibles ; inclinaison « en arrière » des chapeaux ; quelques verrues
  flottantes sous le chapeau putride du tue-mouches ; anneau/volve des amanites discrets ; seuil ×2 vs ×4 (C7, ⑥).

### ⑤ Vue faune — FAIT 2026-12-02 (non commité, golden `bce813af…` INTACT, build 0 avert.)
- **Fait** : atelier commun `visuals/FaunePieces.cs` (jeu par espèce, palettes par couche, `LotsFaune` = un lot par
  atlas) ; partials `MacroLife.Splats.cs` (mode, pose repos/alerte, ancien dessin déporté) et `ForagerLayer.Splats.cs`
  (vol_a/vol_b à 7 Hz déphasé au hash, `pose` sur la corolle, pollen en pièce) ; `.Bord.cs` (insectes de lisière en
  pièces) ; `MacroLife.Mare.cs` (`PalierPiece` du plancher libellule) ; `NueeMoustiques.cs` (points en aplats encodés
  sur l'atlas `faune_moustique`) ; `PlancheFaune.cs` (mode pièces + colonnes ×8 des autres poses) ; `PiecesSol.cs`
  (option `toutesVariantes`, lecture `poses`/`teintes`, `Pose`, `Existe`). Mode coupé (Maj+F11, manifeste absent) :
  icônes / rectangles d'avant, entiers (un nœud = un matériau → mode par COUCHE, jamais par bête).
- **Écarts au kickoff / décisions** : (a) **un jeu PAR ESPÈCE** (`faune_<e>`), pas un jeu « faune » : à ×32 la somme
  des atlas dépasse 16 384 px (rapace seul 8 173) → +1 envoi GPU par espèce à pièces présente ; les points (< 3 px)
  vont dans le 1er lot ouvert (pas d'envoi de plus). (b) **Ton fixe** d'une couche (taches, yeux, membranes) : la
  pièce porte des tons cuits relatifs → palette dérivée du k-ième ton de la rampe (le soleil module encore ±). (c)
  **Sursaut supprimé** en mode pièces (pose `alerte` sur place) ; gardé en mode coupé. (d) Cap au hash compris comme
  angle MONDE (`PiecesSol.Lacet`, D35). (e) Questions ouvertes tranchées au plus conservateur : **taille √2 + grain
  GARDÉE** (cohérente avec les plantes, aucune mise à l'échelle non entière) ; **puceron = point** (règle C6 < 3 px :
  ses pièces ×16-×32 ne servent pas, 1 ligne à changer) ; **plancher libellule = pièce du palier au-dessus posée à
  son grain** (×1 → ×2, ×2 → ×4, ×4 → ×8) ; **rapace sans altitude** (comme l'icône, D117). (f) `faune.js` lit
  `Poser(_lot, "pollen", … 2.4f * z` dans ForagerLayer.cs : ligne conservée intacte.
- **Banc** [VM, charge `uptime` 3,8-5,9] : planche `-K` en pièces OK (toutes poses, 4 paliers) ; en jeu (`full`,
  1650,950 et 300,1700) ×1, ×4, ×8 : merle, carabe, geai, couleuvre, rapace, butineurs ailés lus ; **alerte vue**
  (`-E arroser@300,1700`, ×8 : merle ailes levées, carabe élytres ouvertes, puis retour au repos) ; ×16/×32 :
  jeux construits sans débordement (bourdon ×32 = 385 ms de construction au 1er zoom [n=1]) mais AUCUNE bête cadrée ;
  rotation `-r 1` sans erreur, aucune bête cadrée → non jugée à l'œil.
- **Perf** : draw calls non isolés — `perf_vm` en ON vs ON masqué (MacroLife+ForagerLayer) = 145 / 145 [n=1 chacun,
  bruit d'état], banc E = hiver sans bête (MacroDraw 0,00 ms, inexploitable). Estimation : ≤ ~16 envois de plus à ×4
  au point 1650,950 [compté sur les jeux chargés, pas au compteur]. À mesurer au ⑧ (banc d'été avec bêtes cadrées).
- **Points F5 (c)** : taille √2 + grain vs icônes ; puceron point ou pièce ; plancher libellule ; rapace au sol (66 cm
  d'envergure, très grand à ×4) ; ton fixe des membranes/taches ; bête sous le feuillage (ordre de couche inchangé) ;
  battement 7 Hz ; un petit recul au geste est-il regretté ? ; cap des butineurs au hash (pas dans le sens du vol) ;
  à-coup au 1er zoom ×32 (construction des atlas).

### ⑥ Vue champignons — FAIT 2026-12-02 (non commité, golden `bce813af…` INTACT, build 0 avert.)
- **Fait** : partial `visuals/CarpophoreLayer.Splats.cs` (128 LDC) : mode pièces (matériau `PiecesSol`, un lot par
  espèce via `LotsFaune`), palette par (espèce × couche × putride) lue dans `teintes[couche] = [champ StyleCarpo, ton]`,
  **pousse** bouton → mi → ouvert en 1,5 s (0,75 s par stade, fondu d'entrée 0,6 s gardé), **putréfaction** = pose
  `putride` + couleur assombrie de 40 % pendant 1,5 s puis le fondu de sortie 0,9 s d'avant ; chargement (`fade` faux)
  et re-naissance pendant la mort → `ouvert` direct (champ `Ouvert`) ; classe la plus proche du gabarit
  (cap × Taille × k touffe / 0,39) ; touffes décalées comme l'ancien dessin ; consoles : lacet au hash parmi 4, angle
  monde. Retouches : `CarpophoreLayer.cs` (192 LDC : `Gabarit` extrait — formules LUES par `carpo.js`, texte gardé,
  regex vérifiée ; `DelaiSortie` ; redessin sur mode/palier/rotation/cadre), `CarpophoreStyles.Especes` (1 ligne),
  `LotsFaune.Lot` rendu `internal` (1 mot), banc `WorldView.BancVivant.cs` : `planche[,Z[,seq]]` (palier + 5 stades à
  horloge gelée, `CarpophoreLayer.BancPhase`, envois au journal). Repli Maj+F11 / manifeste absent = ancien dessin.
- **Écarts au kickoff / décisions** : (a) **seuil abaissé à ×2 en pièces** (×4 gardé pour l'ancien dessin) : chapeau
  ouvert ≥ 4 px de large à ×2 partout (psilocybe k0,71 = 5×4, manifeste) et lisible à la capture ×2 ; l'observation
  (survol, `manger`) reste à ×4 (`MacroObserveMinZoom`, non touché). (b) L'« ombre » du style n'est PAS inutile :
  le ④ l'a cuite comme couche (`centre`, `creux`, `meches` : champ 1) → lue telle quelle. (c) Culling passé au cadre
  commun `MargeVue.CadreCouche(40)` (les deux modes) : l'ancien rectangle n'était recalculé qu'au redessin, et la
  couche ne se redessinait ni au pan ni à la rotation (latent avant ⑥). (d) Une entrée sans espèce (pont pré-0.5.52)
  ou sans atlas : ancien dessin en aplats encodés dans un lot ouvert. (e) `texels` non passé (×64 hors jeu : pièces ×32
  agrandies, jamais réduites).
- **Banc** [VM, charge `uptime` 2,5 → 29,7 (captures en parallèle)] : planche avant (`SYMBIOSE_SPLATS=0`, ×4) / après
  ×2, ×4, ×8, ×16, ×32 × 5 stades ; rotation `--capture-orient=1` (×8) ; soleil `--capture-heure=-70` / `70` (×8 : le
  côté éclairé du chapeau change, discrètement). Captures en scratch (non versionnées). Construction des atlas :
  polypore ×32 = 413 ms, cèpe ×32 = 279 ms au 1er zoom [n=1, VM chargée].
- **Draw calls** : avant 1 envoi (un lot pour tous les chapeaux) ; après **1 par espèce présente à l'écran** (planche
  ×4 : 13 envois [compteur `EnvoisPieces`, n=1]) — à mesurer en jeu au ⑧ (automne, réseau dense).
- **Points F5 (c)** : seuil ×2 (vu sans pouvoir survoler avant ×4) ; bouton à demi transparent (fondu 0,6 s ⊂ bouton
  0,75 s) ; durées pousse/putride 1,5 s ; assombrissement 40 % ; verrues du tue-mouches qui débordent du bord à
  ×16-×32 (et grises côté ombre) ; lumière matin/soir peu marquée sur les chapeaux ; ordre de dessin par espèce (deux
  champignons d'espèces différentes qui se chevauchent ne sont pas triés en y) ; à-coup au 1er zoom ×32.

### ⑦ Portraits faune et champignons — FAIT 2026-12-02 (non commité, golden `bce813af…` INTACT, build 0 avert.)
- **Fait** : outil frère `tools/splat/cuire_portraits_fiches.js` (129 LDC) : clés lues dans `FAUNE_ENCYCLO` /
  `FICHES_CHAMPIGNON` (python, lecture seule), recettes de jeu ②③④ posées par le mandataire, même caméra/soleil/
  cadrage que les plantes (exportés de `cuire_portraits.js`, `principal()` gardé par `require.main`), 240×240 fond
  transparent ; bête au `repos` (sinon `pose` : butineurs, libellule, moustique, papillon ailes ouvertes ; rapace =
  repos plané, dos penché vers l'œil), tête vers la droite en trois quarts ; champignon `ouvert`, touffe des
  cespiteux (nombre lu dans `CarpophoreStyles`, `carpo.js` exporte `style` + champ `touffe`, décalages/tailles de
  `Dessiner`, phase fixe). `--manifeste` → `assets/portraits/portraits_fiches.json` (fichier FRÈRE : `portraits.json`
  est réécrit en entier par `cuire_portraits.js`) ; `--planche` → `mesures/07_portraits.png`. Mandataire
  `portraits/sculpteur.js` : + `torus`/`solid` (champignons) + plafond `resMax` (défaut ∞ : plantes inchangées, pas de
  recuisson). `Portraits.Fiche(cle)` (90 LDC) ; `EncyclopediePanel` (142 LDC) pose le portrait sous le titre.
  36 PNG `assets/portraits/{faune,carpo}_<clé>.png` + `.import` (`godot --headless --import`, parasites de `docs/`
  `sprints/` effacés).
- **Écarts au kickoff** : (a) **prémisse fausse** : la fiche CHAMPIGNON n'est plus mono-niveau (3 niveaux depuis
  « sol qui respire ⑤ », `encyclopedie._lire_champignon`, sans `interconnexions`) → elle passe par
  `AfficherFicheNiveaux` ; portrait posé dans `AfficherFiche` (commun), pas dans `AfficherFicheMono`. (b) Pas de
  `detasser` : les recettes posent leurs détails sur des points tassés ×0,816 avec des rayons ronds (points de la
  coccinelle, chapeau sur un pied de révolution) → verticale du jeu gardée. (c) Tons fixes = crans de la rampe
  TÉMOIN de `controle_faune.js` (la vraie rampe RampesDa est en C#).
- **Mesures** [VM 16 cœurs, `xargs -P 12`, charge `uptime` 2,8-7,7] : 36 portraits en **38 s murales** [n=1] ;
  deux cuissons = mêmes octets (`cmp` des 36). Poids **+204 Ko** [`du -cb`, PNG+.import+JSON] + planche 138 Ko.
- **Banc** : `-P -Z encyclo:<clé>` coccinelle, merle, rapace, rose_des_pres, clitocybe (sosie) → fiche ouverte,
  portrait affiché, 0 `ERROR` au journal (coccinelle et clitocybe vus à l'œil par l'agent, pas par Nico).
- **Points F5 (c)** : pleurote (lames grises) et polypore (galet) peu lisibles, comme en jeu ; rapace vu presque de
  dessus (inclinaison 0,8) ; sol des portraits peu visible sur le fond sombre du panneau ; tons fixes témoins ;
  sujets petits dans le cadre carré (bêtes allongées) ; points de la coccinelle en relief.

### ⑧ Revue des paliers, liste F5 (c), clôture — FAIT 2026-12-02 (non commité, golden `bce813af…` INTACT, build 0 avert.)
- **Fait** : revue capturée monde `full` (été an 1 ×1/×4, mare NE ×4/×8, automne an 1 ×0,5→×32 sous pluie, automne an 2
  ×4 avec champignons), planche `-K` avant/après, geste `arroser` près d'une bête ; mesures draw calls / mémoire / poids ;
  liste F5 (c) ci-dessous ; clôture (`journal/208_…`, `journal.md`, `backlog_splatting.md`, D144 complétée). **Un seul
  changement de code** : `BudgetCuisson.Ligne()` affiche la part `pièces` (`PiecesSol.Octets` : objets au sol + faune +
  champignons) — elle était déjà comptée dans le budget, mais invisible au rapport C / F4. Aucune recette recuite.
- **Écarts au kickoff** :
  - **Saisons** : `capture_vm.sh` monte `smoke` par défaut (tuiles vides au point 1650,950 → captures blanches au 1er
    essai) : toujours passer `-b full`. Monde `full` ouvert en s10 → `-w 7` = été an 1 (s17), `-w 20` = automne an 1 (s30),
    `-w 72` = automne an 2 (s82).
  - **Champignons en jeu** : AUCUN carpophore dans le monde `full` à l'automne an 1 (s30, même sous pluie) [n=1 capture] —
    mycélium lent (cf. D110 (h)) ; à l'automne an 2 (s82) : 4 espèces (coprin, pleurote, hypholome, armillaire). La
    pousse / putréfaction en jeu n'a pas été vue à l'œil : la planche du ⑥ (5 stades à horloge gelée) fait foi.
  - **Non jugés à l'œil** (comme au ⑤) : rotation D35 (`-r 1` ×8 à 1650,950 cadre le toit de la maison), bêtes à ×16/×32
    (aucune cadrée), nuée de moustiques (non vue à la mare ×4/×8, été an 1), alerte (le geste a été joué, l'image finale
    est déjà revenue au repos ; l'alerte est vue au ⑤).
  - **Planche `-K` en pièces** : à ×16 les grandes bêtes débordent sur les rangées voisines (hauteur de rangée bornée à
    90 px, pensée pour les icônes) et les dernières rangées (papillon…) sortent de l'écran 1080 → banc seulement, pas
    corrigé (lecture : poses ×8 à droite restent lisibles) ; point F5 / banc.
- **Captures gardées** `mesures/08_*.png` (9) [VM llvmpipe, n=1 capture par cas] : `ete_x4_avant/apres`, `ete_x1_apres`,
  `mare_x4/x8`, `aut_x32_apres`, `aut2_x4_apres`, `faune_K_avant/apres`. Lecture [jugée par l'agent, pas par Nico] :
  - ×1 : merles = petits oiseaux sombres à bec clair (vs cigares) ✓ ; ~10 merles sur deux tuiles (densité = D119).
  - ×4 : merle, geai, couleuvre ondulante, bourdon, abeille ailée, écureuil dressé, hérisson se lisent ; **le rapace posé
    au sol = grande croix beige de ~66 cm d'envergure**, la chose la plus étrange de l'image ; **les butineurs paraissent
    énormes** (abeille ≈ moitié d'un merle) : leur longueur est celle de `ForagerLayer.Guilds` (taille « vue » exagérée
    héritée des icônes), pas leur taille réelle.
  - Mare ×8 : merle posé sur l'eau (position moteur, pas la vue) ; libellule petite, info-bulle lue.
  - Automne an 2 ×4 : un champignon pâle en « M » au bord d'un plot (lecture du stade difficile à ×4).
  - ×32 sous pluie : pluie et sol cuits ✓, aucune bête cadrée.
- **Mesures** [VM llvmpipe 16 cœurs, charge `uptime` 4,2-6,6, `perf_vm.sh` monde `full` point 1650,950, n=8 relevés de 1 s
  après 6 ignorés, n=1 run par cas ; « masqué » = couches `MacroLife,ForagerLayer,Carpophores` cachées] :

  | cas | draw calls avec · masqué | Δ faune+champignons | ms/image avec · masqué |
  |---|---|---|---|
  | été an 1, ×4 | 71 · 56 | **+15** | 123 · 119 |
  | été an 1, ×8 | 69 · 52 | **+17** | 118 · 111 |
  | automne an 1, ×4 (aucun champignon) | 79 · 65 | **+14** | 101 · 100 |

  Lecture : +1 envoi par espèce POSÉE dans le cadre de culling (`MargeVue.CadreCouche`, marge comprise — lu au code :
  `LotsFaune.Lot` n'ouvre un lot qu'à la 1ʳᵉ bête posée) ; l'ancien dessin coûtait ~1 envoi par couche. Champignons : +1 par
  espèce présente (⑥) → +4 à l'automne an 2. **Total sous la référence PC de 143 draw calls** [cadrage différent de la
  référence] ; ms ≈ inchangées (+1 à +7 ms, dans le bruit VM).
- **Mémoire des atlas vivants** (somme des atlas `[PiecesSol] faune_*`, RGBA8, monde `full`, un palier par run) [n=1] :
  ×0,5 ≈ 0 Mo · ×1 0,2 · ×2 0,6 · ×4 3,7 · ×8 10,2 · ×16 34,1 · ×32 25,1 Mo (8 espèces présentes à ×32 vs 14 à ×16 →
  dépend des bêtes du monde ; toutes les espèces à ×32 estimées ~60-80 Mo [extrapolé, non mesuré]). Construction : 5-315 ms
  au total par palier, ≤ 64 ms par espèce [VM chargée]. Champignons ×4 : 4 atlas < 0,3 Mo. Le tout est dans le budget de
  précuisson 1 Go (`PiecesSol.Octets`), désormais lisible au rapport C (`pièces N`).
- **Poids** [`du`] : `assets/splats/` **94 Mo** (2 959 fichiers ; alerte 200 Mo) dont faune + champignons 8,9 Mo
  (666 fichiers PNG+JSON+.import) ; `assets/portraits/` 1,5 Mo (dont +204 Ko au ⑦) ; captures `mesures/` du sprint.
- **Points F5** : voir la liste (c) ci-dessous.

## F5 (c) — à jouer AVEC S1-S3 (`sprint_lisiere_chargement/00_etat.md` §« F5 EXHAUSTIF ») et (e) (`sprint_sol_meteo_splats/00_etat.md` §« F5 (e) »)
F5 complet **différé** jusqu'à ce que les familles (d) et (f) soient faites (style splat homogène partout). Outils :
**Maj+F11** avant/après (pièces ↔ icônes et anciens chapeaux) · **PgUp/PgDn** rotation · **C** rapport (part `pièces`) ·
**F4** perf. Bancs : `full` (été an 1 pour les bêtes, automne **an 2** pour les champignons — an 1 n'en a aucun),
`tools/capture_vm.sh -K` (planche faune), `capture_vivant.sh planche,Z,seq` (planche champignons), encyclopédie.
Chiffres VM non transposables au PC.

### 18. Taille des bêtes (①②③⑤)
- [ ] Les bêtes en pièces sont jusqu'à √2 plus grandes que les icônes d'avant (vraie projection iso + ~1 px de grain par
      bord) : gênant, ou plus juste ? (coccinelle ×16 : ~7-9 px au lieu de 4).
- [ ] **Butineurs énormes** : une abeille fait près de la moitié d'un merle à ×4 (taille « vue » de `ForagerLayer`,
      héritée des icônes) — garder la lisibilité ou revenir vers la taille réelle ?
- [ ] **Rapace posé au sol** : grande croix beige de 66 cm d'envergure, sans altitude — étrange ? Faut-il qu'il plane
      au-dessus du jardin (hauteur de vol = vue) ?
- [ ] Puceron : un point de couleur (choix du ⑤) ou ses pièces ×16-×32 ?
- [ ] Libellule à ×1-×4 : pièce du palier au-dessus (plancher de taille) — cohérente avec ses voisines ?

### 19. Bêtes au sol et poses (②③⑤)
- [ ] À ×1-×2, chaque vertébré doit se reconnaître (merle, geai, hérisson, écureuil, mulot, campagnol, couleuvre) —
      jamais vus à l'œil sous ×4 sauf le merle.
- [ ] Repos ↔ alerte au geste (arroser près d'une bête) : la pose change sur place ; le petit recul d'avant manque-t-il ?
- [ ] Poses peu distinctes à ×4-×8 : doryphore, carabe, puceron, moustique posé — acceptable ?
- [ ] Couleurs à ton fixe (membranes de la coccinelle ton 4, stries du carabe, nervures de la chrysope) : justes au soleil ?
- [ ] Ailes du merle et du rapace trop claires au soleil ? panache de l'écureuil « boudin » ? oreilles du mulot ?
- [ ] Bête sous le feuillage : elle doit passer dessous / derrière comme avant (ordre de couche inchangé).
- [ ] Rotation D35 à ×4-×8 : les bêtes gardent leur cap monde (jamais jugé à l'œil sur la VM).

### 20. Butineurs, vol, mare (②⑤)
- [ ] Battement d'ailes 7 Hz (vol_a/vol_b) : vivant ou agaçant ? posé sur la corolle : ailes repliées lisibles ?
- [ ] Cap des butineurs au hash, pas dans le sens du vol : choquant ?
- [ ] Pollen porté visible sur l'abeille / le bourdon chargés.
- [ ] Mare : libellule et nuée de moustiques (points dansants) — la nuée n'a pas été vue sur la VM, à chercher en été.

### 21. Champignons (④⑥) — automne an 2 ou plus
- [ ] Les champignons apparaissent dès ×2 (avant : ×4) mais ne se survolent qu'à ×4 : gênant ?
- [ ] Pousse bouton → mi → ouvert (1,5 s) et putréfaction (assombri 40 %, 1,5 s) puis fondu : durées et lecture.
- [ ] Bouton à demi transparent (fondu 0,6 s pendant le bouton 0,75 s) : visible ?
- [ ] Pleurote (coquille grise) et polypore (galet) peu lisibles ; anneau/volve des amanites discrets ; bandeau rosé vs
      creux du clitocybe ; chapeaux penchés « en arrière » 10-15°.
- [ ] Tue-mouches : verrues qui débordent du bord à ×16-×32, grises côté ombre, quelques-unes flottantes en putride.
- [ ] Les chapeaux suivent maintenant le soleil (palette indexée) : la lumière matin/soir se voit-elle ?
- [ ] Deux champignons d'espèces différentes qui se chevauchent ne sont pas triés en profondeur : visible ?

### 22. Portraits d'encyclopédie (⑦)
- [ ] Ouvrir 5-6 fiches (coccinelle, merle, rapace, rosé des prés, clitocybe, pleurote) : portrait juste et reconnaissable ?
- [ ] Rapace vu presque de dessus ; sujets allongés petits dans le cadre carré ; sol du portrait peu visible sur le fond sombre.

### 23. Paliers, perf, mémoire (⑤⑥⑧ — rapport C sur le PC)
- [ ] Au 1er passage à ×16 / ×32, l'à-coup de construction des atlas de faune (≤ ~0,4 s par espèce [VM]) est-il sensible ?
- [ ] Rapport C au PC, été an 1, ×4 et ×32 : draw calls (référence ≤ 143 ; ici +14 à +17 envois pour la faune [VM]) et
      ligne « précuisson X/1024 Mo » avec sa part `pièces` ; refaire ×4 après Maj+F11.
- [ ] Maj+F11 : bascule immédiate pièces ↔ icônes / anciens chapeaux, sans trou.

## REPRISE
**Famille (c) CLOSE côté code le 2026-12-02** (①→⑧, golden `bce813af…` intact, build 0 avertissement). ⑧ non commité :
commit `feat(faune⑧) : revue, liste F5 (c), clôture` par l'orchestrateur (fichiers : ce `00_etat.md`, `mesures/08_*.png`
(9), `visuals/BudgetCuisson.cs`, `journal/208_2026-12-02_sprint-faune-champignons-splats-CLOS.md`, `journal.md`,
`docs/rendu/splatting/backlog_splatting.md`, `DETTE.md` (D144)). F5 (c) : sections 18-23 ci-dessus, à jouer avec S1-S3 et
(e) quand (d) et (f) seront faites. **Prochain = `/conception` de (d) structures + maison ou (f) icônes.**
