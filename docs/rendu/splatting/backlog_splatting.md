# Backlog — rendu en gaussian splats

Programme « tout en splats » (conception `conception_precuisson_splats.md`, D7,
Nico 2026-11-20) — un sprint par famille, F5 entre chaque :

- **(a) plantes** — **CLOS côté code le 2026-11-25** → `sprints/rendu/splatting/sprint_precuisson_splats/`
  (①→⑦ + ④bis ⑤bis, golden `bce813af…` intact). Reliquats : bois non livré (couture
  visible, ③) ; reste dessiné listé au ④bis (trèfle, brins de graminées, masses de
  buisson…) ; portraits ratés au ⑥ (sapin sans cône, bouleau brun, tournesol à tête
  minuscule, thym, molène sans hampe, rossolis générique, cerisier sans fleurs ni
  fruits, myrtille sans baies, chanvre, lavande, tuteur trop présent sur haricot /
  jasmin / lierre).
  **Retour F5 partiel de Nico (2026-11-25, ④⑤ poussés)** : « les splats sont beaux,
  globalement positif ». Reliquats à reprendre :
  - **×32 : les splats disparaissent, les anciens dessins reviennent**. Piste lue au
    code (NON vérifiée par capture) : les pièces ne se posent que si la plante est
    PRÉCUITE (`SplatsIci` = `Indexe` = `IsBrush && PaletteIndexee.Active`,
    `PlantRenderer.Assemblee.cs:61`) ; or `PlantBaker.Begin` renonce à précuire dès
    qu'une pose dépasse `MaxSidePx` 2048 px ou que l'atlas des poses dépasse
    `MaxAtlasPx` 4096 px (`visuals/PlantBaker.cs`) → à ×32 la plante passe en dessin
    direct, sans splats. À confirmer par une capture ×32, puis décider : poser les
    pièces aussi en dessin direct, ou relever les plafonds ;
  - **trèfle** : fleurs en splats, mais feuilles toujours dessinées grossièrement sur
    une tache verte (connu : reliquat ④bis n°1, pas de recette 3-4 folioles à 3 cm).
    Les autres reliquats dessinés du ④bis (brins de graminées, masses de buisson,
    bois…) sont du même ordre.
  - **F5 complet DIFFÉRÉ** : Nico fera un rapport d'observation complet quand le
    style splat sera homogène partout ; Claude lui fournira alors la liste exhaustive
    de ce qu'il faut vérifier.
- **Séquence « style homogène »** (conçue le 2026-11-25, `conception_reliquats_plantes.md`) —
  trois sprints sans F5 intermédiaire, F5 complet de Nico à la fin :
  - **S1 reliquats plantes** — **CLOS côté code le 2026-11-25** (①→⑥, golden intact, F5 consolidé dans son `00_etat.md`, à jouer après S3 ; restes : recette dédiée plantain, framboisier caduc au moteur, myrtille fruitière = D134) → `sprints/rendu/splatting/sprint_reliquats_plantes/`
    (×32 confirmé par capture puis corrigé sous un budget de précuisson de 1 Go, 3 classes de
    taille, tous les détails des feuilles cuits, trèfle/thym/lavande/fétuque, portraits non-arbres) ;
  - **S2 arbres** — **CLOS côté code le 2026-11-26** (①→⑥, golden `bce813af…` intact, F5 consolidé S2 dans son `00_etat.md`, à jouer après S3 ; restes : rendu ×8-×32 des aiguilles du sapin = recette « rameau aplati » à cuire, figuier en cépée = moteur) (`conception_bois_arbres.md`) → `sprints/rendu/splatting/sprint_bois_arbres/` : RENDU seul (moteur intact), tube lissé sans angles abrupts +
    écorce cuite par essence, brins/rubans des graminées (même technique), masses ×4 des
    arbres, portraits d'arbres (sapin, bouleau, cerisier, figuier), fleurs d'arbre ×4 clairsemées ;
  - **S3 = (b) + (g)** — **CLOS côté code le 2026-11-26** (①→⑤, golden `bce813af…` intact ; restes : à-coup 1ʳᵉ arrivée ×32, roche de falaise ×16-×32, ripisylve non capturée, phases du chargement à recaler au PC) (`conception_lisiere_chargement.md`) → `sprints/rendu/splatting/sprint_lisiere_chargement/` : kit de lisière en splats + rameau aplati du sapin, arbres de lisière sur le bois de S2, atlas par palier ×8-×32, écran de chargement en mycélium (carte des âges, mycorhize), liste F5 exhaustive S1-S3.
  - **SÉQUENCE CLOSE côté code le 2026-11-26.** **Prochain = F5 complet de Nico** sur la liste exhaustive S1+S2+S3 (`sprints/rendu/splatting/sprint_lisiere_chargement/00_etat.md` §« F5 EXHAUSTIF »), puis le proof of concept ×64.
  - **Premiers retours F5 de Nico (2026-11-26, pont 0.6.26, PC i5-4200H / HD 4600)** :
    - « l'écorce n'apparaît qu'à partir de ×4 » : c'est le seuil posé au ② (`EcorceReductionMax` =
      2 dans `DecorLayer.Charpente.cs`, `EcorceMinPx` côté jardin). Seules les bandes ×4 (et ×8-×32
      au ③) sont cuites ; réduites pour ×0,5-×2, elles donnaient un bouleau gris tacheté. Piste :
      cuire aussi les bandes d'écorce aux petits paliers (×0,5/×1/×2), comme le ③ l'a fait vers le haut ;
    - « les tuiles, les maisons d'auxiliaires, les événements météo, entre autres, ne sont pas encore
      en splats » : c'est le reste du programme, familles (c)-(f). Le style n'est donc pas encore
      homogène PARTOUT, alors que c'était la condition du F5 complet.
- **Après S1-S3 : proof of concept ×64** — **FAIT le 2026-12-02** (⑧ de `sprint_sol_meteo_splats`) sur une plante entière (chanvre), mesure du coût (sonde
  d'une feuille au ③ de S1). Un palier ×64 suppose que sol, faune, paillage… soient eux aussi
  cuits par palier (familles c-e).
- (b) décor de lisière (`visuals/DecorLayer.*`, même kit indexé) — S3, **CLOS côté code le 2026-11-26**.
- (c) faune + champignons (`FauneSilhouettes`, `MacroLife`, `Carpophore*`) — **CONÇUE le 2026-12-02**
  (`conception_faune_champignons_splats.md`) → `sprints/rendu/splatting/sprint_faune_champignons_splats/` (8 tronçons,
  golden intact) : une recette sculptée par espèce (23 bêtes + 13 champignons), poses = signaux (repos, alerte,
  vol A/B + posé, champignons bouton → mi → ouvert → putréfaction), champignons passés en palette indexée,
  **+ 36 portraits d'encyclopédie** (fiches animal/champignon).
  **CLOSE côté code le 2026-12-02** (①→⑧, golden `bce813af…` intact, build 0 avertissement) ; liste F5 (c) dans son
  `00_etat.md` §« F5 (c) » (sections 18-23), à jouer avec S1-S3 et (e) quand (d) et (f) seront faites. Mesures [VM] :
  +14 à +17 draw calls pour la faune à ×4-×8 (un envoi par espèce posée), atlas de faune 3,7 Mo à ×4, 34 Mo à ×16
  [n=1] ; `assets/splats/` 94 Mo. Reliquats à trancher au F5 : butineurs à taille « vue » exagérée, rapace posé au sol,
  champignons absents du monde `full` à l'automne an 1.
  (d) faite depuis (cf. ci-dessous).
- (d) structures + maison (`CompostStructure`, `ContainerStructure`, `SupportRenderer`,
  `HabitatAuxiliaire`, `HouseNode` **+ `CoverLayer`** voile/cloche/ombrière, oublié par (d) et (e)) — **CONÇUE le
  2026-12-02** (`conception_structures_maison_splats.md`) → `sprints/rendu/splatting/sprint_structures_maison_splats/`
  (6 tronçons, golden intact) : bois scié en ruban (hauteurs du moteur sans étirer), remplissages en matériaux de (e),
  ruche à 1→3 hausses selon le miel + abeilles de (c), bûche percée + osmie pour l'habitat, voile fongique en hyphes ;
  **maison modulaire** (matériaux de mur et de toit pavés + pièces, palette indexée → suit le soleil réel).
  **CLOSE côté code le 2026-12-03** (①→⑥, golden `bce813af…` intact, build 0 avertissement) ; liste F5 (d) dans son
  `00_etat.md` §« F5 (d) » (sections 24-29), à jouer avec S1-S3, (c) et (e) quand (f) sera faite. Mesures [VM] : atlas
  `struct_*` + `maison_*` 6,5 Mo (`assets/splats/` 101 Mo) ; maison ≈ 124 Mo d'atlas à ×16, ≈ 400 Mo à ×32 [calculé des
  tailles d'atlas, n=1] ; une passe par texture consécutive (maison ≈ 20 envois au lieu de 1). Reliquats à trancher au
  F5 : abeilles/osmie à l'échelle « vue » de la faune, épaisseur des fûts, opacités voile/filet, lucarne, mémoire ×32.
  **Prochain = `/sprint-auto sprint_icones_splats`** (f), puis `/conception` D145, puis F5 complet.
- (e) sol, litière, eau, neige, météo (`world/Sol*`, `*Litter*`, `Mulch*`, `Puddle*`,
  `SnowLayer`, `WeatherLayer`) — **CONÇUE le 2026-11-26** (`conception_sol_meteo_splats.md`) →
  `sprints/rendu/splatting/sprint_sol_meteo_splats/` (9 tronçons, golden intact) : tapis de matériaux
  pavables cuits par palier (tore iso, variantes à bord commun) mêlés au shader par une carte des champs
  et un seuil par hauteur ; objets épars en pièces ; eau au shader ; météo cuite à taille par palier
  (plafond ×8) ; **+ reliquat écorce sous ×4 (⑦) + POC chanvre ×64 (⑧)**.
  **CLOSE côté code le 2026-12-02** (①→⑨, golden `bce813af…` intact, build 0 avertissement) ; liste F5 (e)
  dans son `00_etat.md` §« F5 (e) », à jouer avec la liste exhaustive S1-S3 quand les familles (c), (d), (f)
  seront faites (F5 complet différé). **POC ×64 FAIT** (⑧) : verdict proposé « ×64 hors jeu » (limbes en
  festons de splats, cuisson catalogue estimée 60-410 h CPU, planches > budget 1 Go) — décision à Nico ;
  banc `SYMBIOSE_X64=1` gardé, `assets/splats_x64/` exclu de l'export (`export_presets.cfg`).
  (c) faite depuis (cf. ci-dessus).
- (f) icônes de gestes en petits objets splats (D8) — **CONÇUE le 2026-12-03** (`conception_icones_splats.md`) →
  `sprints/rendu/splatting/sprint_icones_splats/` (5 tronçons, golden intact) : la cuisson produit les mêmes grilles
  16×16 de lettres (soleil fixe, rampe par matériau, contour K), tout recuit (animations, main, objets en main,
  pastilles), sans porte de lisibilité ; ⑤ livre `sprints/rendu/splatting/F5_EXHAUSTIF.md` (a)→(f). « Icônes de faune »
  = déjà faites par (c).
- **D145 (2026-12-03)** : passe pixel-art de toutes les familles + poids des atlas ×16/×32 (« tas de patates »,
  images trop lourdes) → `/conception` dédiée après (f).
  Passe pixel-art close à ③ (2026-12-04) ; stylisation « style tomate » conçue le 2026-12-04 →
  `sprints/_clos/sprint_stylisation_pixelart/` (`conception_stylisation_pixelart.md`).
  **Stylisation FAITE côté code le 2026-12-09** (①→⑥, golden intact) : soleil sud cuit, 4 orientations,
  densité max ×4, ×16/×32 agrandis, ombres en silhouette ; planche jeu vs maquette
  `sprints/_clos/sprint_stylisation_pixelart/planche/06_jeu_vs_maquette_x*.png` ; F5 attendu
  (nouveau PC) ; reliquats → D146 (g)-(j).
- **D146 + D148 (2026-12-09)** : retours F5 au nouveau style → `sprints/rendu/splatting/sprint_retours_f5_splats/`
  (`conception_retours_f5_splats.md`). **CLOS côté code le 2026-12-09** (①→⑦, golden intact) : rapport C par
  palier × famille + porte « densité 8 » (①), ×2 en densité 2 + réserve rendue (②), sol nu sombre, allées en
  gravier, ombres 0,45, liseré du vivant Maj+O (③), fruits, pollen, cheminée (④), **densité 8 cuite** — ×16/×32
  agrandis ×2/×4 de la densité 8 — et ×0,5 en aplats (⑤), onglet Semis intérieur, encart ciel pixel-art,
  navigation des portraits (⑥) ; planche jeu ↔ maquette `planche/07_jeu_vs_maquette_x*.png` (⑦). F5 complet
  attendu (liste au §F5 de son `00_etat.md`) ; reliquats → D146 (r)(t)(u)(v)(w), D148, D143.
- **D146 (t) cuisson cadrée** → `sprints/_clos/sprint_cuisson_cadree/` : **CLOS + F5 validé le 2026-12-10**
  (poses réservées = atteignables, ③ recadrage non retenu, pan fluide au PC) ; reste le pinceau CPU des à-coups de
  zoom (D146 (t)), fenêtre météo en splats ×32 + rose des vents (D146 (q)(x)).
- **D155 rivière & chemin de lisière en splats** → `sprints/rendu/splatting/sprint_riviere_chemin_splats/`
  (`conception_riviere_chemin_splats.md`). **CLOS CÔTÉ CODE le 2026-12-16, F5 attendu** (bancs `chemin_riviere`,
  `chemin_falaise`, `ouvrages_lisiere` ; checklist §F5 de `00_etat.md`). Conçu le 2026-12-15, 6 tronçons : lit en
  matériaux + eau au shader avec courant/glace, ouvrages visibles (seuil, rigole, mare de lisière, restes —
  pont 0.6.35), chemin en terre battue + passerelle/marches + flaques/neige, plus de vert uni au bord du
  jardin ; golden intact partout. Absorbe D118 (C) et le reliquat D149 « chemin côté rivière/falaise ».
- **D157 retouches rivière & chemin** → `sprints/rendu/splatting/sprint_retouches_riviere_chemin/`
  (`conception_retouches_riviere_chemin.md`). **CLOS CÔTÉ CODE le 2026-12-16, F5 attendu** (bancs `chemin_riviere`,
  `chemin_falaise` témoin, `rivieres_confluence` ; checklist §F5 de `00_etat.md`) : chemin jamais côté falaise,
  passerelle à 2 garde-corps + lampions, piste à 2 traces effacées, marches en dormance, rivière bord à bord +
  confluence ; golden intact partout.
- **Soleil mobile + ombres recalculées à l'écran** (Nico, 2026-12-04) : la stylisation cuit un soleil fixe
  sud et des ombres au sol fixes ; faire suivre au rendu le soleil réel du moteur (modelé + ombres portées)
  demande une carte graphique → avec le nouveau PC (cf. horizon vraie 3D ci-dessous).
- (g) **écran de chargement** (Nico 2026-11-25 : « devenu moche ») — S3, **CLOS côté code le 2026-11-26** : un **filament de
  mycélium qui s'arborise petit à petit, en splats, et sert de barre de progression** (philo #5
  = pendant le jeu seulement ; on charge planches splats, portraits, cuisson du cadre).
- Horizon : vraie 3D temps réel (splats dans Godot, addon gdgs ou rendu C#), banc de
  vérité à faire sur le nouveau PC de Nico (carte 8 Go probable) — les recettes de (a)-(f)
  resservent telles quelles.
