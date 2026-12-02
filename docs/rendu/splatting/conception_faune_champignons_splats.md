# Conception — faune et champignons en splats (famille (c)) + portraits d'encyclopédie

> Conçue en `/conception` le 2026-12-02 avec Nico (lot 1 arbitré, découpage validé « ok »).
> Famille (c) du programme D7 (`conception_precuisson_splats.md`) ; patron d'infrastructure = ⑤ de la
> famille (e) (`conception_sol_meteo_splats.md` §3.3, `visuals/PiecesSol.cs`). Sprint :
> `sprints/rendu/splatting/sprint_faune_champignons_splats/`.
> **Vue et outillage seuls : `data/code/` (pont `tools/simserver` compris) n'est jamais modifié,
> golden `bce813af…` intact.** F5 complet différé jusqu'à (c)+(d)+(f) ; ce sprint livre une liste F5 (c).

## 1. Constat (lu au code le 2026-12-02)

- **Faune au sol** — `visuals/MacroLife.cs` (+ `.Mare.cs`, `NueeMoustiques.cs`) : 18 espèces du bloc `sprites`
  (couleur + taille réelle cm), bêtes **fixes** au repos, fondus d'entrée/sortie 0,6/0,9 s, **sursaut** 1,2 s
  autour d'un geste (`Signal`, rayon 1 m). Image = icône rastérisée au programme (`FauneIcones`) depuis des
  ellipses vues de dessus (`FauneSilhouettes`) : palette indexée, 8 caps au hash, < 3 px = point de couleur,
  écrasement 0,7 (« trois-quarts » simulé : à 0,5 le merle devenait un cigare). Libellule : taille plancher ;
  moustiques : nuée de points dansants (≥ ×4).
- **Butineurs** — `visuals/ForagerLayer.cs` (+ `.Bord`) : agents qui sautent de fleur en fleur (cycle
  `HopSec`, part posée `DwellRatio` 0,5), pollen porté en grain. Mêmes icônes.
- **Champignons** — `visuals/CarpophoreLayer.cs` + `CarpophoreStyles.cs` : 13 espèces (registre Python
  `fields/fongique`), 7 formes, touffes (cespiteuses), taille ∝ densité du réseau ±20 % au hash, peints
  à partir de ×4. **Couleurs littérales, HORS palette indexée** : ils ne suivent pas le soleil réel.
- **Données** : faune `[r, c, x, y, activite]` ; carpophore `[r, c, x, y, densite, role, espece, slot]`.
  Aucun état « mange / fuit / âge du chapeau ».
- **Encyclopédie** : fiches animal (23, `fields/faune_encyclo.FAUNE_ENCYCLO`, lombric compris) et champignon
  (13, `sim/champignon_encyclo.FICHES_CHAMPIGNON`) **mono-niveau, sans image** (`EncyclopediePanel.AfficherFicheMono`) ;
  les portraits D6 (`visuals/Portraits.cs`, `assets/portraits/`) ne servent que les plantes.

## 2. Décisions

| | Décision | Raison |
|---|---|---|
| **C1** (Nico) | **Une recette sculptée à la main par espèce** : 23 bêtes (22 en jeu + lombric pour son portrait) + 13 champignons. Pas de grammaire de plans de corps. | Fidélité maximale à la DA SNES mignon : chaque bête a sa silhouette propre (panache de l'écureuil, piquants du hérisson, bande bleue du geai…). |
| **C2** (Nico) | **Poses cuites = signaux** : repos (toutes) ; **alerte** (remplace le sursaut) ; **vol A / vol B + posé** (butineurs, libellule) ; champignons en **4 stades** : bouton → mi-ouvert → ouvert (pousse jouée à l'apparition) → **putréfaction** (jouée à la disparition, avant le fondu). | DA « l'animation est un signal » ; chaque pose se déduit d'un signal existant → zéro donnée neuve, golden intact. |
| **C3** (Nico) | **Portraits d'encyclopédie inclus** : 1 par fiche mono-niveau (36), visibles dès le niveau 1. | Le jeu entier passe au même style ; les fiches animal/champignon sont aujourd'hui sans image. |
| C4 | **Une couche cuite par couleur de partie** ; teinte posée par la vue via la palette indexée ; couleurs d'espèce = table existante (`MacroLife.Especes`, `FauneSilhouettes`, `CarpophoreStyles`). | Patron souche `mousse`/`coeur` de (e) ; « une géométrie, toutes les teintes » ; un seul langage avec la heatmap F6. |
| C5 | **La pose est une VARIANTE choisie par la vue** (jamais au hash), comme la météo de (e) ⑥. | Infrastructure existante (`cuire.js` variantes, `PiecesSol`). |
| C6 | Bêtes : **8 lacets**, inclinaison 0, taille adulte unique, taille réelle au palier (règle géométrique actuelle : invisible < 1 px, point de couleur < 3 px). Champignons : **1 lacet** (symétriques), **4** pour les consoles (pleurote, polypore) ; **3 classes de taille** (densité). | Comme aujourd'hui ; la vue iso fixe + rotation D35 = lacet relatif à la caméra. |
| C7 | **Champignons dans la palette indexée** ; putréfaction = pose cuite + palette assombrie. Seuil d'affichage ×4 gardé, sauf si ⑥ mesure une lecture ≥ 3 px plus tôt. | Ils suivent enfin le soleil réel. |
| C8 | **Nuée de moustiques gardée** (points dansants = le signal « moustiques là ») ; ses points passent en codes de palette. | Elle est déjà un signal lisible ; une pièce de 0,6 cm n'a de sens qu'à ×16+. |
| C9 | **Interrupteur conservé** : Maj+F11 / `SYMBIOSE_SPLATS=0` → anciennes icônes et anciens chapeaux, intacts. Paliers ×0,5→×32 (×64 hors jeu, ⑧ de (e)). | Comparaison avant/après au F5 ; repli sûr. |

## 3. Modèle

### 3.1 Recettes de bêtes (①②③)
- Fabrique `tools/splat/recettes/faune.js` (patron `sol.js` / `meteo.js` : une recette par espèce,
  `recettes/faune_<espece>.js`) : sculpture **en volume** (corps, tête, pattes, antennes, ailes, queue),
  couches par couleur de partie (ordre = indices de couleur de `FauneSilhouettes`), variantes = poses
  (table `POSES` exportée : `repos`, `alerte`, et pour les ailés `vol_a`, `vol_b`, `pose`).
- Échelle : longueur adulte = celle de `MacroLife.Especes` / `ForagerLayer.Guilds` (lue dans le C#, pas
  recopiée à la main — patron `portraits/table_cs.js`).
- Lisibilité : comme la lisière et le sol, les appendices fins (pattes, antennes) sont **épaissis au regard
  du vrai** pour rester lisibles au palier où la bête fait 6-20 px ; détails fins seulement aux paliers où ils
  tiennent (couches de détail ou recette par palier).
- Poses d'alerte par espèce (proposition, le tronçon ajuste à l'œil) : coléoptères élytres entrouvertes ;
  puceron/cloporte corps ramassé ; limace cornes rentrées ; chrysope ailes levées ; oiseaux ailes levées ;
  rongeurs dressés ; écureuil queue en point d'interrogation ; hérisson roulé en boule ; couleuvre lovée ;
  rapace (toujours en vol) ailes en battement haut ; libellule et butineurs : l'alerte = `vol_a`.
- Pollen : un grain (recette `faune_pollen`, 1 pose).

### 3.2 Recettes de champignons (④)
- Fabrique `tools/splat/recettes/carpo.js` + `carpo_<espece>.js` (13) : pied, chapeau, lames/pores,
  anneau/volve (amanites), mèches (coprin), alvéoles (morille), points (tue-mouches), consoles sans pied.
  Couches : `chapeau`, `pied`, `detail` (lames, points, mèches). Variantes = 4 stades
  (`bouton`, `mi`, `ouvert`, `putride`) ; touffes posées par la vue (plusieurs pièces), pas cuites.
- Putréfaction selon l'espèce : chapeau affaissé et bord déchiré ; coprin qui se liquéfie en encre ;
  console qui se dessèche (pas d'affaissement).

### 3.3 Vue (⑤⑥)
- **Atelier commun** : `PiecesSol.JeuDe(nom, recettes, palier)` + `PiecesSol.Poser` (atlas par couche et
  par palier, un seul palier vivant, compté dans `BudgetCuisson`). Un jeu « faune », un jeu « carpophores ».
- **MacroLife** : adaptateur partial `MacroLife.Splats.cs` ; repos par défaut ; pendant le signal d'un
  geste (`SignalAt`, 1,2 s) → pose `alerte` **sur place** (le déplacement du sursaut disparaît, sauf
  si ⑤ juge à l'œil qu'un petit recul reste utile). Lacet = cap au hash comme aujourd'hui, ramené au repère
  écran (rotation D35, `PlantRenderer.LacetEcran`).
- **ForagerLayer** : en vol, alternance `vol_a`/`vol_b` à cadence lente (~6-8 Hz SNES, au hash de phase) ;
  sur la fleur (part `DwellRatio`) → `pose`. Pollen = pièce.
- **CarpophoreLayer** : passage en palette indexée (palette par espèce × couche ; putréfaction = palette
  sombre) ; à l'apparition (fondu d'entrée) : `bouton` → `mi` → `ouvert` en ~1,5 s ; à la disparition :
  `putride` ~1,5 s puis fondu de sortie. Touffes = pièces décalées (règle actuelle).
- Sous 3 px : point de couleur encodé dans la palette (comme aujourd'hui). Repli : jeu absent → ancien dessin.

### 3.4 Portraits (⑦)
- 36 portraits, **240×240, fond transparent, palette pleine, lumière cuite** (même rendu que les portraits
  de plantes, `cuire_portraits.js`), cadrés sur la bête / le champignon (pose repos / stade ouvert ; le
  rapace en vol). Recettes de ②③④ réutilisées (lombric : recette de portrait seule).
- Manifeste : section neuve (ou fichier frère) indexée par la **clé de fiche** (`coccinelle`, `cepe`…), clés
  lues dans les modules Python (lecture seule). Affichage : `AfficherFicheMono` montre le portrait au-dessus
  du blurb.

## 4. Tronçons

| # | Tronçon | Golden |
|---|---|---|
| ① | Atelier faune + 3 témoins (coccinelle, merle, abeille) — **porte de décision** | intact |
| ② | Invertébrés + butineurs + pollen (13 espèces + grain) | intact |
| ③ | Vertébrés (7 espèces) | intact |
| ④ | Champignons (13 × 4 stades × 3 classes) | intact |
| ⑤ | Vue faune (MacroLife, ForagerLayer, PlancheFaune, nuée) | intact |
| ⑥ | Vue champignons (palette indexée, pousse, putréfaction) | intact |
| ⑦ | Portraits 36 + encyclopédie | intact |
| ⑧ | Revue ×0,5→×32, liste F5 (c), clôture | intact |

Ordre : ① → (②, ③, ④ indépendants) ; ⑤ après ②③ ; ⑥ après ④ ; ⑦ après ②③④ ; ⑧ en dernier.

## 5. Coût et garde-fous

- **Cuisson** [estimé, extrapolé de (e) ⑤ : 8 recettes ≈ 30 min murales] : ~4-8 h murales en parallèle ;
  ① mesure le vrai chiffre. **Porte** : > 24 h ou > 80 Mo git extrapolés → retour conception.
- **Poids git** [estimé] : ~40 Mo → `assets/splats/` ~125 Mo (alerte 200). Une variante (pose) par palier
  à ×16-×32 si l'atlas dépasse la limite GPU (règle `PalierUneVariante` de `PiecesSol`, à adapter : les poses
  ne sont pas des variantes facultatives — si ça déborde, découper l'atlas, pas les poses).
- **Par image** : inchangé, un envoi par couche ; redessin seulement au snapshot, au palier, et pendant un
  signal (alerte, vol, pousse, putréfaction).
- Déterminisme : zéro `Random`, hash seulement ; deux cuissons = mêmes octets.
- Philo #5 : aucun nom affiché en jeu ; chaque bête reste reconnaissable à l'œil avant d'être nommée ; les
  sosies de champignons restent des sosies (rosé des prés / clitocybe : seule la couleur des lames diffère).
- Interdits : `data/code/` (sauf lecture), `test_epaisseur_500ans`, DeepSeek dans les sous-agents,
  `tools/splat/vendor/`. Fichiers neufs ≤ 300 LDC ; adaptateurs en partials.
- Rangement : D144 (sous-dossiers de `assets/splats/`) non fait → nommer les fichiers `faune_*`, `carpo_*`.
