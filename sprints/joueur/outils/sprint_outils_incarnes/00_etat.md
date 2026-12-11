# Sprint OUTILS INCARNÉS & USURE (D149) — état partagé

Conception **FIGÉE le 2026-12-11** : `docs/joueur/outils/conception_outils_incarnes.md`. Golden **`bce813af…`
intact** à tous les tronçons **sauf ⑤** (frêne : re-figeage possible, prévu et annoncé). Pas de DeepSeek.

## Source
D149 (DETTE.md) : tout élément débloqué se voit (D11 de `conception_fenetre_meteo_rose.md`) ; un outil = OBJET
posé ; clic = saisir (arme le geste) ; changer de geste = reposé là où on s'en servait, sauf rangé à l'Atelier
où il s'abîme moins (usure, moteur). Croise BACKLOG `outils_atelier` (trouver/fabriquer/réparer, mini-jeu,
brouette) et D136 Q8 (arrosoir à prendre « avec tous les outils »).

## Constats au code (2026-12-11)
- `sim/outils.py` `OUTILS` : secateur, serpe, hache, pioche, broyeur, pots, tuteurs, greffoir, voile, girouette
  (marqueur `posseder_*` dans `actions_faites`, Vigueur seule). Aucun état d'objet, aucune usure.
- Gestes de BASE (`deblocage.GESTES_BASE`) dont `arroser`, `becher`, `grelinette`, `glaner` : AUCUN outil.
- Gradient main/outil (`conception_acquisition_outils.md` §A) : `arracher` = NET + `erode()` ; `couper`/`tailler`
  = NET sans erode. Levier naturel d'une lame émoussée.
- Aucune usure existante dans le moteur.

## Décisions arrêtées (Nico, 2026-12-11, lot 1)
- **D1 Périmètre** : D149 + réparation minimale (pas toute la fabrication/brouette d'`outils_atelier`).
- **D2 Tout outil est un objet** (tout ce qui n'est pas la main). AUCUN outil au départ : les premiers
  (sécateur, arrosoir…) sont **posés dans le jardin** ; les cliquer les **équipe**. Les gestes de BASE
  deviennent ceux d'un homme **à mains nues, sans savoir maraîcher** (arracher, écraser…) → `GESTES_BASE`
  à réviser (`arroser`, `becher`, `grelinette`, `creuser`, `drainer` en sortent a priori).
- **D3 Atelier = CONSTRUIRE** (ex. vannerie : panier en branches de saule récupérées) ; **catalogue =
  COMMANDER** (ex. composteur, qu'on ne fabrique pas). L'Atelier actuel (achat Vigueur d'`OUTILS`) est à
  redistribuer.
- **D4 Usure PAR PIÈCE** : le manche se casse et se remplace, la lame de hache s'émousse et s'affûte, etc.
  **La Vigueur paie l'action**, pas l'usure (pas de surcoût Vigueur d'un outil usé).
- **Hors sprint → D152 (à créer)** : **fenêtre de plantation** (profondeur de la graine, arrosage, substrat
  selon l'espèce, « paint » de terres/pierres/bois) ; un palier de maîtrise plus élevé l'automatise ; moment
  d'intimité avec la plante. Conception séparée.

## Décisions arrêtées (Nico, 2026-12-11, lot 2)
- **D5 Provenance** : trouvés au jardin = arrosoir, sécateur, **bêche** ; commandés au catalogue (= magazine
  étendu aux objets, Vigueur) = hache, serpe, pioche, broyeur, greffoir, voile, pots, composteur, girouette,
  **grelinette** ; construits à l'Atelier (ce sprint) = panier en osier (glaner), tuteurs, **manche de rechange**.
- **D6 Pièces** : lame / manche bois / métal. Manche : usure à l'effort + pourrit dehors humide → cassé = outil
  inutilisable (refus sans Vigueur), remplacé à l'Atelier avec du bois. Métal rouille dehors (arrosoir percé →
  moins d'eau livrée ; lame rouillée s'émousse plus vite). Rangé à l'Atelier = abri. Zéro RNG (casse au seuil).
- **D7 Lame émoussée = le geste coûte PLUS de Vigueur** (effort physique du joueur ; pas de blessure ajoutée à
  la plante) ; on l'**affûte**.
- **D8 Lisible à l'œil** : icône (et objet) en versions **avec manche / sans manche / manche cassé**, et **lame
  nette / émoussée** visible. Pas de chiffre.
- **D9 Saisie** : rangé à l'Atelier → palette (1 clic) ; au jardin → cliquer l'objet (grisé « au jardin » dans la
  palette) ; changer de geste repose l'outil au dernier clic.
- **D10 Appentis** : nouvel onglet = stock des ressources récoltées/glanées (branches, fruits, légumes…) que
  l'Atelier consomme pour construire (ex. pergola contre Vigueur).
- **Hors sprint → D153 (à créer)** : l'Atelier devient un **bâtiment du jardin**, à débloquer et construire.

## Décisions arrêtées (Nico, 2026-12-11, lot 3)
- **D11 Appentis (ce sprint)** : branches, osier, feuilles (`mulch_stock` affiché) ; fruits/légumes → D137 ;
  pergola & autres constructions → D153. Chaque lot de bois porte **tout ce qui compte** : espèce d'origine
  (densité/poids, solidité), diamètre, etc. (attributs proposés lot 4).
- **D12 Rendu** : icônes en grilles faites main (variantes manche entier/absent/cassé, lame nette/émoussée,
  teinte rouille) ; objets au jardin en splats cuits PAR PIÈCE, composés à l'affichage, rouille = teinte.
- **D13 Commande** : colis livré la semaine suivante à une **boîte aux lettres** devant la maison, en lisière,
  desservie par un **petit chemin carrosable en terre** ; on le prend puis on le range.
- **D14 Outil ≠ savoir** : un geste demande l'outil en main ET la maîtrise/le savoir (chaîne de déblocage et
  portes de technique existantes conservées). Glaner = base ; bouturer = appris.

## Constat au code (lot 3)
- La litière `bois` FUSIONNE par plot (`_fusion_parcelle` : masse, âge, diam moyennés) : **l'espèce d'origine est
  perdue**. La tracer dans la litière toucherait le tick (golden). → proposition lot 4 : le bois coupé par un
  geste peut aller en FAGOT tracé à l'appentis ; le bois mort glané au sol = « bois mêlé » anonyme, âgé.
- Ligneux au catalogue : chêne, hêtre, charme, noisetier, bouleau, sapin, aulne, saule, pommier, cerisier,
  noyer, figuier. **Pas de frêne** (bois de manche par excellence).

## Décisions arrêtées (Nico, 2026-12-11, lot 4)
- **D15 Bois tracé** : réglage « laisser / garder le bois » sur les gestes qui coupent ; gardé → FAGOT à
  l'appentis (espèce, diamètre, longueur, droiture, vert→sec) ; laissé → litière comme aujourd'hui ; bois mort
  glané = « bois mêlé » anonyme, vieilli, moins solide. Qualités par espèce : densité (poids → Vigueur du
  geste), résistance aux chocs, tenue dehors, souplesse. Vannerie apprise par une lettre de Gaston.
- **D16 Frêne** ajouté au catalogue avec ses 5 voix (bois de manche).
- **D17 Chemin + boîte aux lettres** : couloir dessiné en lisière (côté fixé par le seed), NON simulé ; boîte
  dont le drapeau se lève quand lettre/colis attend ; clic = prendre le colis / ouvrir le courrier.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_objets_outils.md` — lieux, outils de départ, saisir/reposer/ranger, gate en main, mains nues | **FAIT** 2026-12-11 (commit `185e7d49`) |
| ② | `02_usure_pieces.md` — lame/manche/métal, Vigueur, arrosoir percé, affûter | **FAIT** 2026-12-11 (commit `c3a90b9b`) |
| ③ | `03_appentis_atelier.md` — fagots tracés, bois mêlé, séchage, construire, lettre vannerie | **FAIT** 2026-12-11 (commit `37d173d7`) |
| ④ | `04_catalogue_boite.md` — commander, colis S+1, boîte aux lettres + chemin (géométrie) | **FAIT** 2026-12-11 (commit `30070f82`) |
| ⑤ | `05_frene.md` — frêne + 5 voix + monde full (golden re-figé possible, annoncé) | **FAIT** 2026-12-11 (commit `50e65ecd`, golden INTACT) |
| ⑥ | `06_cuisson_icones.md` — splats pièces/boîte/colis, icônes grilles à variantes | **FAIT** 2026-12-11 (commit `5dd482b7`) |
| ⑦ | `07_vue_cloture.md` — vue Godot, palette, onglets, boîte + chemin, banc, §F5, clôture | **FAIT** 2026-12-11 (non commité, golden intact, build vert) — voir §⑦ |

Hors sprint : **D152** fenêtre de plantation, **D153** Atelier bâtiment, D137 fruits à l'appentis.

## Mesures / verdicts

### ① Objets-outils (2026-12-11)
- **Formes choisies** : registre `sim/outils.py` étendu (`gestes`, `en_main`, `pieces`, `provenance`) +
  4 entrées (arrosoir, bêche trouvés `offre` False ; grelinette vendue à l'Atelier jusqu'au ④ ; composteur
  `offre` False, sert `poser_bac` sans le changer) ; index dérivé `OUTIL_DU_GESTE`. Module NEUF
  `sim/outils_objets.py` (état `game_state["outils_objets"][player][outil] = {lieu, x_cm, y_cm, retour,
  pieces}`, positions MONDE, saisir/reposer/ranger, `refus_outil`, `noter_usage`, `ramasser_pour`,
  `dispenser`, `bloc_outils`). `deblocage` : `GESTES_BASE` = 9 gestes mains nues ;
  `GESTES_SU_SANS_MAITRISE` = arroser/becher/grelinette/creuser/drainer ; `GESTES_OUVERTS_DEPART` =
  l'union (init, `est_debloque`, `gestes_debloques`) → la palette reste honnête (su) et l'outil en main
  est une info séparée (`player.outils` + `player.gestes_outil`).
- **Objets de pose** (pots, tuteurs, voile, composteur) et girouette : `en_main` False → aucune exigence
  en main (posséder suffit, comme avant, doc §2.2).
- **Opt-in** : l'état n'est créé qu'en `full`/`propre` (pont `cmd_init`, même périmètre que la ceinture).
  Smoke, bancs et tests de façades : aucune exigence d'outil (comportement d'avant). `acquerir_outil`
  livre à `atelier` seulement si l'état existe.
- **Gate** : en tête de `_do_action` (après les achats, avant tout routage) → refus SANS Vigueur,
  `result.refus = "outil_absent"`, `result.outil_requis`. Les façades `sim/actions` ne sont PAS gatées
  (l'automate et les tests les appellent directement) : la règle vit en Python (`refus_outil`), elle est
  appliquée à l'entrée joueur.
- **Écarts au kickoff** : (a) marqueur `posseder_*` des 3 outils de départ posé au **premier ramassage**
  (« trouvé »), pas à l'init ; (b) `reposer` est une commande appelée par la vue en armant un autre
  geste, pas un effet implicite d'`action` ; (c) `ranger` n'agit que sur l'outil EN MAIN (coût 2,
  placeholder) ; (d) automate : `ramasser_pour` va chercher un outil possédé, il joue sans l'outil qu'il
  n'a pas (façades non gatées = dispense de fait) ; (e) `debug palier3` pose le drapeau
  `options.outils_d_office` (aucun autre banc/op concerné au grep).
- **Pont 0.6.30** : `player.outils`, `player.gestes_outil`, commandes `saisir_outil`, `reposer_outil`,
  `ranger_outil`. Suites ajustées : test_deblocage, test_atteignabilite (départ = union),
  test_gestes_lisibles (dispense), tests/simserver taille + delta (saisir le sécateur) + versions,
  tests/bancs/test_acces_gestes (départ = union, grelinette en vente). Échecs PRÉEXISTANTS (vérifiés sur
  HEAD, hors sprint) : test_acces_gestes « l'oracle couvre tous les outils en vente » (girouette, depuis
  0.6.28) ; test_peripherie 70/71 (guildes à 0.0).
- **Golden** `bce813af…` **intact**. Suite neuve `tests/test_outils_objets.py` 36/36 ; test_sim_server 369/369.
- **Taille** : `tools/simserver/actions.py` 337 LDC et `serialize.py` 341 LDC = 🟡 (déjà 332/337 avant ;
  +5/+4 lignes ici) — à surveiller au `/refactor` de fin de sprint.

### ② Usure par pièce (2026-12-11)
- **Module NEUF** `sim/outils_usure.py` (129 LDC) : `user_au_geste` (lame −`U_LAME×dureté`, manche
  −`U_MANCHE×dureté÷(0,5+chocs)`), `tick_usure_outils` (hors abri atelier/boîte : manche
  −`P_POURRI×h÷(0,5+dehors)`, métal −`R_ROUILLE×h`, lame −`R_LAME×(1−metal)`), `facteur_vigueur`,
  `facteur_eau`, `casse`, `etat_lisible`, `affuter`. `h` = humidité du plot ÷ 2,0 bornée à 1 (plot
  de l'objet ; en main = plot du dernier usage ; sinon moyenne du jardin). Dureté = constante PAR
  VERBE (`DURETE`) — la masse coupée n'est pas lue (le ③ pourra la brancher). Bois du manche =
  `obj.get("bois")` ou `BOIS_DEFAUT` {densite, chocs, dehors: 0,5} : le ③ posera `obj["bois"]`.
- **Coefficients retenus** (placeholders F5) : U_LAME 0,006 · U_MANCHE 0,001 · P_POURRI 0,01 ·
  R_ROUILLE 0,02 · R_LAME 0,02 · K_LAME 1,0 · K_DENS 0,1 · EAU_MIN 0,4 · COUT_AFFUTER 3 · seuils
  emousse <0,6, rouille <0,75, manche_use <0,5, manche_casse ≤0.
- **Banc** (`mesures/banc_usure.py`, lancé depuis `data/code/`, seed 42 full, départ semaine 10, 5 tailles + 5 bêchages/sem) : sécateur
  RANGÉ émoussé à la sem. 14 [n=1 seed] ; arrosoir dehors `rouille` sem. 14 [n=1 seed, départ
  printemps — hiver non isolé] ; bêche dehors : rouille sem. 19, `manche_use` sem. 42, manche cassé
  sem. 77 (≈ 1,5 an) [n=1 seed]. Humidité mesurée : moyenne tuiles 1,3–1,85, max 2,15 sur 1 an
  [n=1 seed] — les outils au pied de la maison voient ~0,9-1 en normalisé.
- **Branchements** : `cout_action` × `facteur_vigueur` APRÈS f_globale·f_objets (gardé par la clé
  `outils_objets`, import paresseux) ; `A.arroser` dose × `facteur_eau` (humidité ET aspersion) ;
  boucle : couche joueur, après la Vigueur, gardé ; pont : `refus_sans_outil` ajoute
  `refus = "outil_casse"` (sans dépense), `retenir_point` → `apres_geste` (usure + point) ;
  automate (`execution.executer`) use l'outil après un geste non échoué.
- **Pont 0.6.31** : `player.outils[*].etat` (mots) + `pieces` (nombres, DEBUG seul) ; commande
  `affuter {outil}` (outil RANGÉ à l'atelier, sinon refus).
- **Écarts au kickoff** : (a) toute lame porte AUSSI `metal` (sécateur, serpe, hache, greffoir,
  bêche) — sans ça un sécateur ne pouvait pas rouiller (doc §3 : « Métal (arrosoir, lames) ») ;
  (b) **cycle d'import** : `sim.outils` importe `sim.actions` (→ `world`) ; un import en tête de
  `sim/engine/boucle.py` cassait `import world` → imports PARESSEUX dans la boucle, `couts` et
  `gestes` ; (c) normalisations `÷(0,5+qualité)` (bois moyen → ÷1) au lieu de `÷qualité` (évite
  la division par ~0) ; (d) `K_DENS×densité` s'applique même neuf : bêche/serpe/hache/greffoir/
  grelinette/pioche coûtent +5 % en monde de jeu ; (e) l'automate ne refuse pas un manche cassé
  (façades non gatées, même dispense de fait qu'au ①).
- **Golden** `bce813af…` **intact**. Suites : test_usure_outils 20/20, test_outils_objets 36/36,
  test_sim_server 369/369, deblocage 25/25, atteignabilite 36/36, gestes_lisibles 36/36,
  automate (determinisme, visible, troncon2) verts ; test_acces_gestes 56/57 (échec préexistant).

### ③ Appentis, bois tracé, Atelier qui construit (2026-12-11)
- **Modules NEUFS** : `sim/bois_qualites.py` (data : densite/chocs/dehors/souplesse ×13 ligneux dont
  `frene`, + `DEFAUT` moyen) ; `sim/appentis.py` (état `game_state["appentis"][player]` = fagots
  {id, espece, diam_cm, longueur_cm, droit, sec, masse} + `bois_mele` {masse, solidite} + `paniers` ;
  séchage `tick_sechage` 1/8 par sem., hook boucle juste après `tick_usure_outils`, gardé) ;
  `sim/atelier_construire.py` (`construire(recette, lot, outil)`) ; pont `tools/simserver/appentis_pont.py`
  (`bloc_appentis` EN MOTS + `cmd_construire`).
- **Gestes qui coupent** (vérifié au code) : `tailler` (et `couper`, qui le réutilise) ; `abattre`,
  `receper`, `eteter` (paysage, `_couper`). `arracher`/`ecraser` NON (main nue, hors doc §4.1).
  Gardé : la masse va au fagot, rien n'est déposé (test jumeau : masse fagot = masse litière de l'autre
  monde). **Ligneux** = classe dans `PERENNIAL_CATALOGUE` ; herbacée/lierre/jasmin : réglage sans effet.
- **Règle `droit`** : taille = TOUS les segments retirés montent à < 30° de la verticale (dir z ≥ 0,866) ;
  recépage = droit (rejets de taillis) ; abattre/étêter = tordu. `longueur_cm` = distance base de coupe →
  pointe la plus éloignée. **Secteurs de lisière** : espèce = `secteur["essence"]` ; friche sans essence →
  `espece None` = « bois de lisière mêlé ». Diamètre : abattre/étêter et recépage d'un peuplement mûr =
  `BOIS_COUPE_DIAM_CM` (6) ; recépage d'un taillis en repousse = `0,8 + 0,6 × années` (1 an → 1,4 cm =
  **osier** sur saule ; 3 ans → 2,6 cm = manche). Longueur = hauteur retirée bornée à 400 cm.
- **Glaner** : dans les mondes à appentis (opt-in `full`/`propre`), prend AUSSI une BRASSÉE de bois mort
  (`BRASSEE_BOIS` 1,0 ; ×2 avec un panier) via `retirer_litiere` → bois mêlé, solidité `1 − âge/104 sem`
  (plancher 0,1). Sans appentis : comportement d'avant (bois au sol).
- **Recettes / coûts** (placeholders F5) : manche 8 (fagot droit 2,5-4 cm, ≥ 80 cm, masse 1 ; outil RANGÉ
  à l'atelier ; `obj["bois"]` = qualités du fagot, vert → chocs/dehors × (1 − 0,5·(1−sec))) ;
  panier 10 (marqueur `lettre_vannerie` + osier 3) ; tuteurs 6 (fagot droit ≤ 2,5 cm, ≥ 100 cm, masse 2).
  Matière/savoir/outil manquant → refus sans Vigueur ; Vigueur insuffisante → patron `affuter`.
- **Tuteurs** : `poser_tuteur` ne consomme AUCUN stock (constat au code) ; les tuteurs = le marqueur
  `posseder_tuteurs` (porte `palissage` inchangée). Construire les tuteurs pose ce marqueur (+ réévalue
  les déblocages) ; refus s'ils sont déjà possédés. L'Atelier **vend encore** tuteurs & co : le retrait des
  ventes est laissé au ④ (catalogue), sinon des tests d'atteignabilité casseraient entre ③ et ④.
- **Vannerie** : lettre `lettre_vannerie_gaston` (déclencheur NEUF `("appentis", "osier")` dans
  `quetes._declencheur_satisfait` ; désir `("nombre_vivant_min", "saule", 1)` ; récompense
  `("technique", "vannerie", "lettre_vannerie")`). `vannerie` ajoutée à `TECHNIQUES` + fiche
  `FICHES_TECHNIQUE` (3 niveaux). **Pas de porte** `PORTES_TECHNIQUE` (le test d'atteignabilité exige un
  nom d'`OBJETS_TOUCHES`, et vannerie n'a pas de geste de palette) : la recette lit le marqueur, la
  technique est DÉCOUVERTE au premier panier (découverte à l'usage).
- **Panier** : compteur `appentis.paniers`, pas un objet-outil (pas d'entrée `OUTILS`) — il sert `glaner`
  qui est un geste de base à mains nues.
- **Pont 0.6.32** : `player.appentis` (None hors mondes de jeu) = {fagots [{id, texte, quantite,
  recettes}], bois_mele, osier, feuilles, paniers} — formatage en mots CÔTÉ PONT ; `params.garder_bois`
  sur tailler/couper/abattre/receper/eteter ; commande `construire {recette, lot?, outil?}` (pas de
  `remplacer_manche` distinct : recette `manche`). `glaner` : message « … et du bois mort ».
- **Tests** : `tests/test_appentis.py` 33/33. Ajustés : test_courrier_enseigne (5 lettres enseignent, jalon
  saison OU appentis) 42/42, test_peripherie_voix (lettres saule ≥ 1) 91/91, versions 0.6.32
  (tests/simserver delta/conteneurs/structures/voix). Verts : test_sim_server 369/369, usure_outils,
  outils_objets, ravitaillement_mulch, atteignabilite 36/36, deblocage 25/25, gestes_lisibles 36/36,
  encyclopedie 70/70, greffe 31/31, pressentis 49/49, automate troncon2/visible ;
  test_acces_gestes 56/57 (échec préexistant girouette).
- **Golden** `bce813af…` **intact**. Taille : `tools/simserver/actions.py` 340 LDC, `serialize.py` 343 =
  🟡 (+3/+2) ; nouveaux modules ≤ 96 LDC.

### ④ Catalogue, colis, boîte aux lettres (2026-12-11)
- **Modules NEUFS** : `sim/catalogue.py` (86 LDC : `offre_objets`, `commander`, hook `livrer_colis`,
  `prendre_colis`, état `game_state["boite"][player] = {en_route, colis, lues}`) ;
  `sim/boite_aux_lettres.py` (50 LDC : `geometrie`, `drapeau`, `marquer_lues`, `bloc_boite`) ; pont
  `tools/simserver/catalogue_pont.py` (commandes `commander_objet {objet}`, `prendre_colis`).
  Hook boucle juste après `tick_sechage`, gardé par la clé `boite`, import paresseux.
- **Registre** : `offre` veut désormais dire « au CATALOGUE ». `secateur` et `tuteurs` → `offre` False
  (trouvé / construit) ; `composteur` → True ; `arrosoir` 25 et `beche` 40 = prix du RACHAT (avant 0).
  `acquerir_outil` / `acquerir_materiau` GARDÉES, marquées OBSOLÈTES (achat à livraison immédiate pour
  tests/bancs : test_fenetre_meteo, courrier_enseigne, outils_objets, ravitaillement_mulch,
  banc_fenetre_meteo).
- **Règles tranchées** : (a) Vigueur payée en entier ou refus (patron `acheter_au_magazine` : `spend`
  draine quand même ce qu'il y a, comme partout) ; (b) refus d'un objet déjà en route / en colis ;
  (c) **rachat** : un outil possédé se recommande seulement si `metal < SEUIL_RACHAT` (0,25, placeholder)
  — le neuf REMPLACE l'ancien à la prise (l'ancien est jeté), jusque-là l'ancien reste utilisable ;
  (d) l'outil n'est À SOI (marqueur, déblocages, fiche girouette) qu'à la **prise** du colis ; à la
  livraison il existe comme objet `lieu = boite` (abri, `saisir` refuse) ; (e) `prendre_colis` prend
  TOUS les colis (ordre d'arrivée) ; outil à main → en main, `retour = atelier` ; celui qu'on tenait part
  à l'Atelier (rangé, 0 Vigueur) ; objets de pose → Atelier ; **girouette** → aucun objet (cheminée),
  marqueur seul ; matériau → `mulch_stock` ; (f) **monde sans outils incarnés** (bancs) : le catalogue
  offre AUSSI les outils `jardin`/`atelier` (comportement d'avant, sinon sécateur/tuteurs y seraient
  inobtenables).
- **Drapeau / « non lu »** : constat au code, AUCUN état « lu » n'existait (`etat_courrier` = actives/
  accomplies). Ajouté : `boite.lues` ; `cmd_courrier` marque toutes les lettres posées comme lues.
  Drapeau = colis OU lettre de `gs["quetes"]` absente de `lues`.
- **Géométrie** : côté de la maison = hash du seed (canal 7927) ; chemin = 2 points, milieu de la
  façade → bord du monde (20 m) ; boîte à 50 cm du bord, décalée de 100 cm du chemin (placeholders F5).
  Non simulé (rien écrit). **Écart doc** : §5 dit « chemin qui traverse la ceinture » ; le kickoff dit
  « de la façade au bord du monde » — suivi le kickoff, la vue (⑦) peut prolonger le tracé dans la
  ceinture.
- **Pont 0.6.33** : `acheter_outil`/`acheter_materiau` → refus sans dépense `refus =
  "atelier_ne_vend_plus"` ; `atelier` → listes vides (la vue C# AtelierPanel affichera « aucun outil »
  jusqu'au ⑦) ; `magazine` + `objets [{objet, type, cout_vigueur, rachat}]` ; `player.boite {drapeau,
  colis}` ; `world.boite_aux_lettres {x_cm, y_cm, cote, chemin}` (init). Snapshot HEAD vs après, full
  seed 42, 12 semaines delta + snapshot complet, hors clés neuves : **identique** (script scratch).
- **Tests** : `tests/test_catalogue_objets.py` 45/45. Ajustés : test_acquisition_outils (serpe au lieu
  du sécateur, tuteurs construits, vitrine vide) 31/31 ; test_atteignabilite (marqueurs obtenables =
  catalogue ∪ jardin ∪ atelier) 36/36 ; tests/bancs/test_acces_gestes (commande groupée + 1 semaine +
  prise ; Augustin peut venir pendant l'attente du colis [seed 42]) **63/63 — l'échec préexistant
  girouette est résolu** (l'offre du catalogue filtre `requiert`) ; versions 0.6.33 (tests/simserver).
- **Golden** `bce813af…` **intact**. Taille : `serialize.py` 346 LDC 🟡 (+3), `actions.py` 321 (−19).

### ⑤ Le frêne (2026-12-11)
- **Espèce** : `AshTree` (*Fraxinus excelsior*, Oleaceae — famille DÉJÀ déclarée par le jasmin, rien à
  créer ; `SOIL_SIGNATURE["Oleaceae"]` microbiome +0,04 s'applique aussi au frêne = litière douce, assumé ;
  goûts Oleaceae des butineurs sans prise car `nectar = 0`) dans `plants/perennials/forestiers.py` (après le
  noisetier), clé catalogue `frene` (= clé de `sim/bois_qualites`, vérifiée). Anémophile, samares
  `anemochore` (canal existant `seed_dispersal`), `bloom_forcing_gdd` 8 (mi-avril, avant les feuilles),
  `rejet_souche` 0,8, `foliage_density` 0,45 (houppier clair), pH 7,0 ± 1,5, asphyxie 1,5, maturité 20 ans,
  procédural (vitesse 1,3, dominance 2,2, angle 50°, 13 × 4,5 m) — placeholders F5.
- **Limite moteur NOTÉE (pas de gène neuf)** : feuillaison TARDIVE et chute PRÉCOCE des feuilles n'ont aucun
  levier PAR ESPÈCE (`foliage_density_at` saisonnier commun ; abscission = tempo de vie individuel sur une
  fenêtre commune). Écrit dans la docstring et dit par l'encyclopédie N2 ; pas modélisé.
- **5 voix** : encyclopédie 3 niveaux (`sim/encyclopedie_corpus/ligneux.py`) ; carnet = concept EXISTANT
  `rejet_de_souche` via `("rejet", "perte_couronne"/"souche")` (aucune ligne neuve à `CONCEPT_DE`) ; page
  **P51** « Le frêne des manches et des charrons » (voix C, concept `rejet_de_souche`) ; magazine = sœur du
  jasmin (offert à la maîtrise Oleaceae) ; ledger = parseur générique par `cls.name` (« Frêne » → `frene`).
- **Monde full** : `PLACEMENTS` + `("frene", "E", 3, 8)` (argile, à ~4 m du noyer). Suivi 60 sem. [seed 42] :
  vivant, ~7,5 m à 20 ans, fleurit au printemps 2.
- **Pont** : `_NOMS` retiré de `tools/simserver/appentis_pont.py` (le nom vient du catalogue : « fagot de
  frêne »). Aucune clé de pont neuve.
- **Tests** : `tests/test_frene.py` NEUF 14/14. Ajustés : test_encyclopedie (52 → 53 fiches) 70/70 ;
  tests/simserver/base.py (136 → 137 plantes posées) → test_sim_server 369/369. Verts : monde_full_complet
  7/7, pages 78/78, magazine 23/23, peripherie_voix 91/91, noisetier, appentis 33/33, evenements, carnet,
  maitrise, atteignabilite, chronique, courrier_enseigne, quêtes… (lot de 33 suites).
- **Golden** `bce813af…` **INTACT** (pas de re-figeage) : le frêne n'est ni archétype (`WEED_CATALOGUE`) ni
  semé par `build_world` ; rien dans le smoke n'itère le catalogue de façon à le voir.
- **Taille** : `forestiers.py` 246 LDC 🟢 ; `pages_corpus.py` 171 (corpus) ; ligneux 112.
- **Besoins de rendu pour ⑥/⑦** (rien écrit en C#) : la vue indexe par NOM DE CLASSE `AshTree` —
  `visuals/PlantRenderer.Leaf.cs` / `.LeafOutline.cs` (feuille composée pennée, folioles dentées),
  `.Organs.cs` (palette : vert moyen, bourgeons noirs, samares brunes en grappes), `.FleurSnes.cs` (fleurs
  nues anémophiles, avant feuilles), `.Rameaux.cs`, `.Arbres.cs`, `visuals/RampesDa.cs` ; écorce
  `tools/splat/recettes/ecorce.js` (gris clair lisse → crevassé en losanges) + re-cuisson `ecorces.json` ;
  portraits `assets/portraits/AshTree_{jeune,mure,fin}.png` + `portraits.json`. Optionnel : bancs
  `bancs/croissance.py` / `bancs/houppiers.py` (forêt de ports, 12 ligneux → 13) pour juger le port au F5.

### ⑥ Cuisson des pièces, icônes à variantes, rendu du frêne (2026-12-11)
- **Splats** (`tools/splat/recettes/`, cuits par `cuire.js` au soleil, 4 vues, ×0,5 → ×8, rangés dans
  `assets/splats/structures/` — préfixes NEUFS `outil`, `boite`, `colis` ajoutés à `lib/rangement.js` ET
  `visuals/SplatRangement.cs`) : fabrique `outil.js` + formes `outil_formes.js` + 9 enveloppes
  `outil_{secateur,greffoir,serpe,hache,pioche,beche,grelinette,arrosoir,broyeur}.js`. **Pièce = pose**, toutes
  à la MÊME attache : `tete_nette`/`tete_emoussee` (outil à lame ; la nette porte le liseré, couche
  `tranchant`) ou `tete` ; + `manche`/`moignon` (outil à manche ; moignon = 35 % côté tête + 3 éclats au hash).
  Sans manche = tête seule. Couches : `metal` (rouille = sa teinte à l'affichage, 0 recuisson), `bois`,
  `tranchant`, `poignee` (sécateur), `caisse` (broyeur). Attache : centre au sol (outil couché, axe ∥ est,
  tête à l'ouest) ; arrosoir/broyeur DEBOUT → milieu de la hauteur (`dims_cm.attache`).
  `boite_lettres.js` (boîte tunnel + drapeau, poses `bas`/`leve`, attache = haut du poteau 100 cm) +
  `boite_lettres_poteau.js` (attache = milieu) ; `colis.js` (carton ficelé, attache au sol).
- **Écarts** : aucun objet de pose recuit ; `struct_*` existants intacts. `cuire.js` non touché ;
  `controle_fenetre_meteo.js` : exports ajoutés seulement. Le broyeur est dessiné en machine debout (le
  registre le dit `en_main` — à trancher au ⑦ : il ne se « tient » pas).
- **Poids** ajouté (PNG + .import + JSON, 528 fichiers) : **0,51 Mo** [`du -b`]. **CPU** : prises 83 min CPU,
  7 min 50 s murales (14 en parallèle) + assemblage 8 s ; recuisson hache+pioche (fer en perles corrigé)
  15 min CPU / 2 min 32 s [VM, n=1, charge 0,3 → 14].
- **Planches** (lues) : `planche/planche_outils.png` (états × outil ×8, 4 vues ×4),
  `planche/planche_echelle_outils.png` (porte, boîte bas/levée, colis, outils au sol ×2/×4/×8 — échelles
  cohérentes : boîte ≈ ½ porte, bêche ≈ ½ porte couchée), outil `tools/splat/controle_outils.js DOSSIER`.
  Réserves F5 : arrosoir un peu « gélule », roues du broyeur peu lisibles, liseré du sécateur/greffoir à peine
  visible sous ×8.
- **Icônes** : `visuals/icones/IconesOutils.cs` (données, 314 LDC 🟡 — pure donnée, une responsabilité : 9
  grilles + 9 MASQUES `m`/`c`/`t`) + `visuals/IconeOutil.cs` (93 LDC : `Grille(outil, etats)` avec les mots
  du pont — emousse, rouille, manche_casse, sans_manche ; `manche_use` sans effet visuel (D8) ; `Texture` en
  cache ; `Variantes` ; `Defauts` branché dans `IconeGeste.Defauts` ; `Liberer` dans `IconeGeste.Liberer`).
  Rouille = taches S→O, M→B au motif `(x+2y)%3`. Planche `PlancheIcones` étendue (bloc outils sous les
  familles ; `planche/planche_icones.png`, capture `-I` : 0 défaut).
- **Frêne** (`AshTree`) : entrées C# ajoutées — `RampesDa.Arbres`, `PlantRenderer.Arbres` (ovoïde, écorce gris
  clair), `.Leaf` + `.LeafOutline` (composée pennée, 7 folioles dentées), `.Organs` (palette), `.Rameaux` ;
  portraits `assets/portraits/AshTree_{jeune,mure,fin}.png` (28 Ko, 80 s CPU) + `portraits.json` (+1 espèce,
  rien d'autre ne bouge ; `.import` à générer par Godot). **Non faits (reliquats)** : écorce `ecorce.js`
  (l'atlas `ecorces.json` se ré-assemble ENTIER = recuisson des essences existantes, interdite ici) ; fleurs
  nues (`FleurSnes` : ni chaton ni fleur dédiée) ; samares (`FruitsArbre`) ; bancs de ports.
- **Golden** `bce813af…` **intact** ; `dotnet build` **vert** (0 avertissement).

### ⑦ Vue Godot, banc, clôture (2026-12-11)
- **Fichiers NEUFS** : `core/SimBridge.Outils.cs` (SimBridge devient `partial` ; 7 commandes + `MagazineObjets` ;
  leurs snapshots passent en DELTA comme `action`), `world/WorldView.Outils.cs` (objets au jardin, clic = saisir,
  armement d'un geste = saisir l'outil rangé / reposer le tenu, palette grisée « au jardin », icône de l'outil
  tenu au curseur, `garder_bois`, `NomObjet` en français), `world/WorldView.Boite.cs` (boîte + clic = prendre
  les colis ET ouvrir le Courrier, chemin posé au décor), `visuals/OutilNode.cs` (manche|moignon PUIS tête,
  rouille = teinte du métal, repli en aplats), `visuals/BoiteAuxLettresNode.cs` (poteau, boîte bas/levé, colis
  au pied le long du bord), `visuals/DecorLayer.Chemin.cs` (bande de terre + 2 ornières + herbe, arbres et
  sous-bois sautés sur la bande), `world/AppentisPanel.cs` (onglet NEUF, en mots), `world/AtelierPanel.cs`
  refondu (outils : lieu + état en mots, affûter, emmancher avec un fagot choisi, ranger ; construire panier
  / tuteurs par fagot), `world/AtelierPanel.Vitrine.cs` (ancienne vitrine CONSERVÉE, plus appelée),
  `world/WorldView.BancOutils.cs` + option `tools/capture_vm.sh -X`.
- **Retouches** (une ligne chacune) : Snapshot (`AppliquerOutils`, `AppliquerBoite`), Controls (boîte puis
  outil avant le geste), Curseur, Actions (`SelectGeste` → `OutilAuChangementDeGeste`), ActionDispatch
  (`garder_bois`), Palette, Maison (`BuildBoiteAuxLettres`), WorldView (`PoserCheminDansLaLisiere` avant le
  Build du décor ; `cost` lu tolérant : les réponses d'outil n'en ont pas), Hub (onglets), MagazinePanel
  (section « Catalogue d'objets » en tête, bouton Commander), GesteIcon (`AuJardin`), Reglages +
  ReglagePastille (réglage Bois : brins épars / fagot lié), DecorLayer (`DrawChemin` sous les arbres),
  DecorLayer.Arbres/.Houppiers (filtre `SurChemin`).
- **Décisions / écarts** : (a) **broyeur** : le registre reste `en_main` (moteur intouché) — lu comme
  « poussé avec soi » : au jardin il est DEBOUT (pièce cuite), en main il est l'icône au curseur ; à juger F5.
  (b) **Chemin** : peint SEULEMENT dans la lisière (de 0 à 9 m hors du monde, dans l'axe du pont) — dans le
  jardin il passerait sur une tuile simulée (seed 42 : tuile O traversée), la vue mentirait ; pas peint côté
  rivière/falaise (ni gué ni rampe). (c) La boîte est À L'INTÉRIEUR du monde (50 cm du bord, géométrie du ④),
  sur la tuile de bord. (d) Drapeau : ouvrir le Courrier marque lu côté moteur, le drapeau ne retombe qu'au
  snapshot suivant (la vue ne décide pas). (e) Commandes d'outil depuis le monde = créneau `_pendingAction`
  (une à la fois ; occupé → « un geste est en cours ») ; depuis un panneau = appel synchrone + snapshot
  appliqué aussitôt. (f) Palette grisée seulement sur les CASES de la barre (pas dans le tiroir). (g) Affûter
  n'est proposé que si la lame est émoussée ; le manche que s'il est fatigué/cassé/absent.
- **Banc** `tools/capture_vm.sh --no-build -b full -X -o DIR` : 1 min 23 s murales [VM, n=1, charge ~3] →
  `planche/banc_07/` (outils_o{0-3}_x{4,8}.png, boite_o{0-3}_{bas,leve}.png), lues : 9 outils × 5 états
  lisibles à ×4 (rouille brune, moignon, sans manche), tri correct derrière la maison (vue 2), drapeau rouge
  levé visible, bande de chemin visible ; réserves : boîte en partie masquée par la végétation de lisière
  devant elle (vue 0), grille dense (les bêches de 100 cm se chevauchent — artefact du banc).
- **Golden** `bce813af…` **intact** (moteur non touché) ; `dotnet build` **vert** (0 avertissement).
- **Taille (LDC)** : `SimBridge.cs` 354 🟡 (+1), `WorldView.cs` 315 🟡 (+1), `WorldView.Snapshot.cs` 309 🟡 (+4),
  `ActionDispatch` 289, `MagazinePanel` 180, `WorldView.Outils.cs` 165 ; nouveaux ≤ 165. Aucun > 400.

## F5 (checklist exhaustive pour Nico — monde `full`)
⚠ **Vigueur infinie ON à repasser OFF avant packaging.**
1. **Départ** : arrosoir, sécateur, bêche posés au jardin près de la maison (pièces visibles, couchés ; arrosoir
   debout). Aucun outil en main ; gestes à mains nues (arracher, écraser, glaner…) marchent.
2. **Palette** : `arroser`/`couper`/`tailler`/`becher` grisés tant que leur outil est au jardin, info-bulle « —
   outil au jardin » ; les armer dit « … : au jardin, va le chercher » ; cliqués, le moteur refuse sans Vigueur
   (animation de refus).
3. **Saisir** : clic sur l'outil au sol → il disparaît du sol, son icône suit le curseur (en bas à gauche) ; le
   geste fonctionne ; zone de clic assez large aux paliers ×4/×8 ?
4. **Reposer** : armer un geste d'un autre outil (ou à mains nues) → l'outil retombe au dernier point d'usage.
5. **Ranger** : onglet Atelier → « Ranger … à l'abri » (outil en main) ; ensuite armer son geste le saisit
   en un clic depuis la palette (pas grisé).
6. **Usure visible** : lame émoussée (fil clair disparu, icône et sol), rouille brune au métal laissé dehors,
   manche cassé = moignon, sans manche = tête seule ; un geste à lame émoussée coûte plus (ressenti) ; manche
   cassé → refus sans Vigueur.
7. **Affûter** : outil émoussé rangé → bouton « Affûter » à l'Atelier, l'icône redevient nette.
8. **Bois** : tailler/couper/abattre/recéper/étêter montrent le réglage (brins épars / fagot lié) ; « garder »
   → l'onglet **Appentis** liste le fagot en mots (espèce, grosseur, droit/tordu, vert→sec en ~8 semaines) ;
   glaner ajoute du bois mort mêlé ; feuilles affichées.
9. **Manche** : bêche au manche cassé rangée + fagot droit 2,5-4 cm ≥ 80 cm → « Emmancher avec : … » ;
   tuteurs depuis un fagot fin ; panier d'osier après la lettre de vannerie de Gaston (saule recépé fin).
10. **Catalogue** : onglet Magazine, section « Catalogue d'objets » en tête : commander (Vigueur payée) →
    semaine suivante, drapeau levé + colis au pied de la boîte → clic sur la boîte : colis pris (outil en main)
    et Courrier ouvert ; drapeau baissé au snapshot suivant. Rachat d'un outil très rouillé proposé.
11. **Girouette** par le catalogue (après la fenêtre météo) → coq sur la cheminée à la prise du colis.
12. **Boîte + chemin** aux 4 orientations (touche de rotation) : boîte à sa place, lisible, pas noyée dans la
    lisière ; chemin de terre dans l'axe, sans arbres dessus ; côté rivière/falaise : pas de chemin (accepté ?).
13. **Broyeur** : commandé, il se tient « en main » (icône) et se pose DEBOUT au jardin — ça te va ?
14. **Frêne** au monde full (tuile est, argile) : port, feuille composée, portraits (écorce/fleurs/samares en
    reliquat).
15. Rotation de vue : outils et boîte restent à leur place ; aucun outil fantôme.

## REPRISE
**Sprint clos côté code** (①→⑦ ; ⑦ non commité, golden `bce813af…` intact, build vert). Reste : F5 de Nico
(§F5 ci-dessus) ; reliquats frêne (écorce, fleurs nues, samares) ; D152, D153 ouvertes. L'orchestrateur
écrit l'entrée `journal/` et lance la passe `/refactor`.
