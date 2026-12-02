# Conception — structures et maison en splats (famille (d))

> Conçue en `/conception` le 2026-12-02 avec Nico (lot 1 arbitré, conception consolidée validée « ok »).
> Famille (d) du programme D7 (`conception_precuisson_splats.md`). Patrons réutilisés : matériaux pavables de (e)
> (`conception_sol_meteo_splats.md` §3.1, `tools/splat/recettes/tapis_flanc.js` = matériau VERTICAL), ruban de
> bois de S2 (`conception_bois_arbres.md`, `visuals/RubanTexture.cs`, écorces cuites `cuire_ecorces.js`), pièces de
> (c) (`conception_faune_champignons_splats.md`, `visuals/FaunePieces.cs`, `visuals/PiecesSol.cs`).
> Sprint : `sprints/rendu/splatting/sprint_structures_maison_splats/`.
> **Vue et outillage seuls : `data/code/` (pont `tools/simserver` compris) n'est jamais modifié, golden
> `bce813af…` intact.** F5 complet différé jusqu'à (d)+(f) ; ce sprint livre une liste F5 (d).

## 1. Constat (lu au code le 2026-12-02)

Toutes les structures sont des `_Draw` procéduraux à **couleurs littérales, hors palette indexée** : elles ne
suivent pas le soleil réel. Chacune porte des **signaux du moteur** à conserver :

| Nœud | Objets | Signaux (snapshot, lecture seule) |
|---|---|---|
| `visuals/CompostStructure.cs` (`WorldView.Compost.cs`) | bac (caisse 34 cm, paroi 26 cm), pile (rondins), ruche (3 hausses) | masse = `contenu + compost_mur` (remplissage, saturé `MasseRef` 6) ; humus sous la pile ; `colonisation` (voile fongique) ; `miel` (/10) et `essaim` [0,1] |
| `visuals/ContainerStructure.cs` (`WorldView.Conteneurs.cs`) | pot (tronc-cône, hauteur ∝ √volume), bac N×M (cellules 44 cm, paroi 28 cm) | `substrat` (teinte de surface, 6 recettes), `fond_ouvert` (racines vers le sol), effet nain (racines tassées), `interieur` (pot sur l'appui d'une fenêtre de la maison) |
| `visuals/SupportRenderer.cs` (`WorldView.Support.cs`) | tuteur, treillis, pergola (+ ombre au sol), perchoir | **hauteur variable** (moteur) |
| `visuals/HabitatAuxiliaire.cs` (`WorldView.Habitats.cs`) | tige + 1-3 rondelles rouges pointées de noir | nombre de rondelles (`habitats_auxiliaires`) |
| `visuals/CoverLayer.cs` (`WorldView.Ciel.cs`) | voile/cloche (aplat clair), ombrière (filet hachuré), par plot | `couvert_pose` / `ombre_pose` = dose ]0,1] (le moteur ne distingue **pas** voile et cloche) |
| `visuals/HouseNode.cs` (`WorldView.Maison.cs`) | maison normande granite + ardoise, un lot de triangles, 4 orientations D35 | dimensions **paramétrables** ; éclairage **fixe par mur** (`WallLight`) |

Échelle : 0,39 px/cm à ×1 (`WorldView.Projection`) → maison de 8 m ≈ 312 px à ×1, **≈ 10 000 px à ×32**, au-delà
de la limite d'atlas (2048 × 16 384, `PiecesSol`). `CoverLayer` n'était listé ni en (d) ni en (e).

## 2. Décisions

| | Décision | Raison |
|---|---|---|
| **S1** (Nico) | `CoverLayer` **entre dans (d)**. Une seule image « voile » (translucide, opacité ∝ dose) ; ombrière = filet tendu. | Structure posée par le joueur ; sans elle le style n'est pas homogène pour le F5 complet. Le moteur ne distingue pas voile et cloche : la vue n'invente pas la différence. |
| **S2** (Nico) | **Maison modulaire** : matériaux pavables verticaux (moellons de granite, chaînages d'angle, essentage d'ardoise du pignon ouest) + matériau de toit (ardoise) + **pièces** (fenêtre, porte, lucarne, souche de cheminée, faîtage). **Palette indexée** : orientation = normale de chaque face, le soleil réel l'éclaire (`WallLight` abandonné). Dimensions toujours lues au moteur. | Seule voie qui tient à ×32 et suit des dimensions paramétrables ; la maison suit enfin le soleil. |
| **S3** (Nico) | **Ruche = corps + 1 → 3 hausses selon `miel`** ; plus de miel vu à travers les parois ; `essaim` = abeilles de (c) au trou de vol. | Indice réel (l'apiculteur ajoute des hausses à une colonie forte) ; philo #5 sans faux-semblant. |
| S4 | **Habitat d'auxiliaires = bûche percée** sur sa tige (1-3 rondelles du moteur), trous d'osmie ; une **osmie de (c)** posée à un trou quand la pièce est lisible (≥ 3 px). | Un vrai hôtel à insectes ; la rondelle rouge à points était un symbole. Interconnexion faune ↔ structure. |
| S5 | **Bois d'œuvre** (piquets, poteaux, planches, tige, traverses) = primitive `RubanTexture` + matériau **« bois scié »** cuit (patron des écorces de S2, tons + orientation). Hauteurs du moteur servies sans étirer (le ruban est coupé à la hauteur). Rondins de la pile = écorce cuite existante (essence générique). | Une seule source pour tout le bois ; zooms entiers, pas de mise à l'échelle. |
| S6 | **Remplissages** (compost, humus, substrats de pot/bac) = **matériaux de (e)** (`TapisMateriaux`) posés à la hauteur de la jauge, palette par substrat. | Un seul langage du sol ; zéro recette neuve. |
| S7 | **Voile fongique** = brins d'hyphes cuits avec la grammaire de `recettes/mycelium.js` (sa lib de croissance, pas la scène de chargement) ; le point « jeune carpophore » = stade `bouton` d'un champignon de (c). | Interconnexion champignon ↔ structure, réutilisation. |
| S8 | **Pot intérieur** : la fenêtre derrière le pot = la pièce `fenetre` de la maison (S2). | Unité visuelle maison ↔ godet. |
| S9 | Interrupteur **Maj+F11 / `SYMBIOSE_SPLATS=0`** conservé (anciens dessins intacts) ; repli silencieux sur l'ancien dessin si planche absente ; adaptateurs en partials `*.Splats.cs` ; paliers ×0,5→×32 (×64 hors jeu). | Comparaison avant/après au F5, repli sûr ; fichiers ≤ 300 LDC. |

## 3. Modèle

### 3.1 Bois scié et pièces de structure (①②)
- Matériau **bois scié** : planche à fil droit (veinage, nœuds rares, bout scié), cuit comme les écorces (bande de
  ruban, u en travers, v le long, période en cm), 2-3 variantes au hash ; teintes bois clair / grisé posées par
  la palette (le bois ancien grise : option de palette, pas de donnée neuve).
- Fabrique `tools/splat/recettes/structure.js` + `structure_<objet>.js` (patron `faune.js` / `sol.js`) : une
  recette par objet, **variantes = états** choisis par la vue (jamais au hash, comme les poses de (c)) :
  - **bac à compost** : caisse en planches ajourées, intérieur vide (le remplissage est posé par la vue, S6) ;
  - **pile** : rondins empilés (2 tailles) ; l'assise d'humus = matériau de (e) ;
  - **ruche** : plateau + corps + **hausse** (pièce répétée 1-3 fois par la vue) + toit + trou de vol ;
  - **pot** : terre cuite, 3 classes de volume (lèvre, flanc, ombre interne), 4 lacets inutiles (symétrique) → 1 ;
  - **bac de culture** : module de paroi (une cellule de 44 cm, faces gauche/droite) + coin ; la vue assemble N×M ;
  - **supports** : tête de tuteur (pointe), nœud de treillis, chevron de pergola, traverse de perchoir — le
    fût lui-même est du ruban (S5) ;
  - **habitat** : bûche percée (1 rondelle = 1 variante de face), tige = ruban ;
  - **racines** : chevelu pâle (fond ouvert) et racines tassées (nain), petites pièces ;
  - **voile** : matériau pavable « drap » (plis lâches) ; **ombrière** : matériau « filet » (maille) + poteau de
    coin = ruban.
- Empreintes au sol (bac, pot, ruche) : les faces suivent la rotation D35 → cuire les faces dans les 2 sens
  d'oblique (gauche/droite de l'écran) comme `tapis_flanc` (le ① vérifie au code comment le flanc gère l'oblique
  et s'aligne dessus).

### 3.2 Maison (③⑤)
- **Matériaux verticaux pavables** (patron `tapis_flanc` + `lib/flanc.js`, étendu au pavage **2D** : en u le long
  du mur ET en v vers le haut) : `mur_moellons` (granite, joints chaux, variété rousse), `mur_chainage`
  (pierres harpées d'angle, bande verticale), `mur_essentage` (écailles d'ardoise). Cuits dans le repère du mur,
  dans les 2 obliques écran, par palier, période ≤ 1 m (période divisée par 2 si l'atlas déborde, règle de (e)).
- **Toit** : matériau `toit_ardoise` (rangs d'écailles au pureau serré) cuit dans le plan d'un pan **incliné** ; la
  pente vient de la géométrie du moteur (`WorldView.Maison` calcule faîte et hauts de mur) → le ③ mesure si une
  cuisson par oblique suffit pour les 2 grands pans et les 2 croupes, sinon cuisson par pente-type (bornée, 4 max).
- **Pièces** : `fenetre` (petits carreaux, encadrement granite, appui à larmier), `porte` (planches + encadrement),
  `lucarne` (à bâtière), `cheminee` (souche de brique), `faitage`. Posées par la vue au même endroit
  qu'aujourd'hui dans le repère (u, v) de la façade (`HouseNode.QuadPoint`, `DrawOpenings`).
- Palette indexée : n° de palette par matériau (granite, chaux, ardoise, brique, menuiserie, vitre) ; l'orientation
  cuite dit la normale **de la face** → le shader l'éclaire selon le soleil réel. La vitre reste sombre (ton bas).
- **Ombre portée** (`WorldView.Maison.UpdateHouseShadow`) : inchangée.

### 3.3 Vue (④⑤)
- **Atelier commun** : `PiecesSol.JeuDe` (un jeu « structures », un jeu « maison »), `TapisMateriaux` pour les
  matériaux pavables, `RubanTexture` pour le bois, `FaunePieces` pour l'abeille et l'osmie, pièces de (c) pour le
  bouton de champignon. Un seul palier vivant, compté dans `BudgetCuisson`.
- Adaptateurs partials : `CompostStructure.Splats.cs`, `ContainerStructure.Splats.cs`, `SupportRenderer.Splats.cs`,
  `HabitatAuxiliaire.Splats.cs`, `CoverLayer.Splats.cs`, `HouseNode.Splats.cs`. Le `_Draw` actuel devient le repli.
- **Signaux** :
  - bac : surface du compost (matériau de (e)) à la hauteur ∝ masse (règle `MasseRef` inchangée) ;
  - pile : assise d'humus ∝ masse ; voile fongique ∝ colonisation (brins + bouton) ;
  - ruche : `hausses = 1 + floor(2 × clamp(miel / 10))` (1 → 3, seuils au 1/2 et au plein — calibrable par une
    constante) ; abeilles de (c) au trou de vol, nombre ∝ essaim (règle actuelle), `vol_a`/`vol_b` à cadence lente
    (patron `ForagerLayer.Splats`) ;
  - pot/bac : substrat à la surface, racines (règles actuelles inchangées), pot intérieur sur la `fenetre` ;
  - supports : ruban coupé à la hauteur du moteur ; ombre de la pergola gardée (aplat) ;
  - habitat : 1-3 bûches percées, osmie posée à un trou (choix au hash, fixe) ;
  - couvertures : voile translucide (opacité ∝ dose, l'alpha du lot module la pièce — le ④ vérifie au shader
    `objets_sol` comment porter un alpha global sans casser le code A = posé/vide) ; filet d'ombrière idem.
- Maison : un lot par atlas (matériaux + pièces), recalculé à la rotation D35, au palier et au snapshot
  (dimensions) seulement — jamais par image.
- Sous 3 px : la pièce n'est pas posée, l'aplat de palette (texel réservé, patron `PiecesSol`) la remplace.

## 4. Tronçons

| # | Tronçon | Golden |
|---|---|---|
| ① | Atelier des structures : bois scié + 2 témoins (bac à compost, tuteur 2 hauteurs) — **porte de décision** | intact |
| ② | Recettes des petites structures (compost, pile, ruche, pot, bac, supports, habitat, racines, voile, filet) | intact |
| ③ | Recettes de la maison (matériaux de mur et de toit, pièces) — **porte atlas ×32** | intact |
| ④ | Vue petites structures (5 adaptateurs, signaux, couvertures) | intact |
| ⑤ | Vue maison (palette indexée, soleil réel, pot intérieur) | intact |
| ⑥ | Revue ×0,5→×32, liste F5 (d), clôture | intact |

Ordre : ① → (②, ③ indépendants) ; ④ après ② ; ⑤ après ③ (et après ④ si le pot intérieur passe par ④) ; ⑥ en dernier.

## 5. Coût et garde-fous

- **Cuisson** [estimé, non mesuré] : 2-4 h murales en parallèle ; le ① mesure. **Porte** : > 12 h ou > 60 Mo git
  extrapolés → retour conception.
- **Poids git** [estimé] : +15 à 30 Mo → `assets/splats/` ~110-125 Mo (alerte 200).
- **Par image** : quelques envois par atlas ; redessin au snapshot, au palier, à la rotation, et pendant un signal
  animé (abeilles de la ruche) seulement.
- Déterminisme : zéro `Random`, hash seulement ; deux cuissons = mêmes octets.
- Philo #5 : aucun chiffre ; chaque signal se lit à l'œil (remplissage, hausses, abeilles, voile, racines).
- Interdits : `data/code/` (sauf lecture), `tools/simserver`, `test_epaisseur_500ans`, DeepSeek dans les
  sous-agents, `tools/splat/vendor/`. Fichiers neufs ≤ 300 LDC ; adaptateurs en partials.
- Rangement : D144 (sous-dossiers de `assets/splats/`) non fait → nommer les fichiers `struct_*`, `maison_*`.
