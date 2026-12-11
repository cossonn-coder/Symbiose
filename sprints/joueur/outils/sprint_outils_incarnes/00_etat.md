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
| ② | `02_usure_pieces.md` — lame/manche/métal, Vigueur, arrosoir percé, affûter | **FAIT** 2026-12-11 (non commité) |
| ③ | `03_appentis_atelier.md` — fagots tracés, bois mêlé, séchage, construire, lettre vannerie | à faire |
| ④ | `04_catalogue_boite.md` — commander, colis S+1, boîte aux lettres + chemin (géométrie) | à faire |
| ⑤ | `05_frene.md` — frêne + 5 voix + monde full (golden re-figé possible, annoncé) | à faire |
| ⑥ | `06_cuisson_icones.md` — splats pièces/boîte/colis, icônes grilles à variantes | à faire |
| ⑦ | `07_vue_cloture.md` — vue Godot, palette, onglets, boîte + chemin, banc, §F5, clôture | à faire |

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

## REPRISE
① commité (`185e7d49`), ② fait (non commité au moment de l'écriture). Prochain : ③
`03_appentis_atelier.md` — le bois du manche se lit via `obj.get("bois")` (forme `BOIS_DEFAUT` de
`sim/outils_usure.py`) : le remplacement de manche pose `obj["bois"]` et `pieces["manche"] = 1`
(+ bois VERT qui s'use plus vite, doc §3). `etat_lisible` sait déjà dire `sans_manche`.
