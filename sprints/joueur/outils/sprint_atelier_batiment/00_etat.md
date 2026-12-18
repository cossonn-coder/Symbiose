# Sprint ATELIER BÂTI — état partagé (D153)

Série ATELIER & EAU, sprint **③/9**. Conception FIGÉE le 2026-12-16 :
`docs/joueur/outils/conception_atelier_eau.md` §4 et §4.1. Golden **intact** attendu. Pas de DeepSeek.

## Décisions (Nico, 2026-12-16)
- L'Atelier est une dépendance **posée par le joueur sur des plots du jardin** (« le plus fun, ça fait
  réfléchir et prendre une décision ») : surface cultivable sacrifiée ↔ effets de milieu.
- Déclenché par une **lettre de Gaston** après les premières casses (manche cassé / lame affûtée) et un
  usage suffisant des outils ; il « vient aider » (hors écran, patron des voisins qui viennent montrer).
  Construit avec le **bois de l'appentis** (perches droites et sèches) + Vigueur.
- Effets **par le milieu seulement** : ombre, mur chaud, abri du vent, égout du toit, nichoirs à osmies.
  Taille unique ~300×200 cm, orientation au choix, **démontable/déplaçable** (50 % du bois rendu).
- Hirondelle (nid sous l'avant-toit) = espèce neuve → dette séparée, pas ici.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_gaston_pose.md` — lettre, `poser_atelier`, chantier, plots couverts, démonter, abri, construire | **FAIT** 2026-12-18 (golden intact `bce813af…`, pont 0.6.41) |
| ② | `02_effets_milieu.md` — ombre, mur chaud, vent, égout du toit, nichoirs osmie | **FAIT** 2026-12-18 (golden intact `bce813af…`, pont inchangé 0.6.41) |
| ③ | `03_vue.md` — bâtiment + chantier en splats, pose fantôme orientable, banc, §F5 | **FAIT** 2026-12-18 (golden intact `bce813af…`, pont 0.6.42) — **sprint CLOS côté code, F5 attendu** |

## Verdict ① (2026-12-18)
Moteur `sim/atelier_batiment.py` + pont `tools/simserver/atelier_pont.py` + 51 tests
(`tests/test_atelier_batiment.py`). Golden intact ; snapshot full seed 42 / 3 sem. identique
hors clé neuve `player.atelier`. Écarts au kickoff (à lire par ② et ③) :
- **Masque sur `Tile.plots_couverts`** (pas sur `EcoFields`) : `Tile.add_plant` refuse
  → couvre d'un point toute levée (succession, grains, ramets, rejets, semis de chute,
  bouture) ; `planter`/`repiquer` refusent sans Vigueur ; la boucle passe le masque à
  `tick_hydrology(plots_secs=…)` (pluie nulle). Posé dès la pose (chantier compris).
- **Perches comptées en MASSE** (`MASSE_PERCHE` 3,0) et non en fagots : les brins coupés
  la même semaine fusionnent en un fagot. Perche = droit, sec 1,0, Ø ≥ 4 cm.
- **Pas de verbe de palette** : `poser_atelier`/`demonter_atelier` sont des COMMANDES du pont
  (patron `construire`), hors `COUTS`/`GESTE_UNLOCK` → pas de fiche `geste_corpus` (l'ajout
  d'un verbe gaté cascade sur 6 tables : technique, phrase pressentie, famille…). La vue
  lit `player.atelier.permis`. Coûts fixes `COUT_ATELIER` 40 / `COUT_DEMONTER` 15, vérifiés
  avant débit (pas de drainage à vide). Voix = lettre + lignes de log 🔨/🏠/🪵.
- **`world.atelier` non créé** : le bloc `world` est statique (init) ; tout est dans
  `player.atelier` = {permis, perches} + si posé {tile, orientation, face, etat, rect MONDE}.
- Récompense NEUVE `("marqueur", m)` ; condition NEUVE `perches_appentis` ; déclencheur
  NEUF `("outils","premiere_casse")` lu sur `game_state["outils_histoire"]` (compteur
  neuf `{gestes, casse, affute}`, `outils_usure`). Lieu `atelier` réel : migration
  `atelier→appentis` retirée (`_LIEUX_ANCIENS` vide), `RANGES` = appentis + atelier.
- Emprise centrée sur le point cliqué, une seule tuile ; mare = source ou `marais_memory`
  ≥ 0,5 ; ligneux = `plant_class.ligneux` (thym/lavande inclus).
- `sim/quetes.py` passe à 324 LDC (🟡, une seule responsabilité).
- **Bug de déterminisme pré-existant corrigé** (`sim/grimpe._hote_candidats`) : départage
  des hôtes à égale distance par `id(other)` (adresse mémoire, varie d'un process à
  l'autre) → rang dans `tile.plants`. Révélé par ce tronçon (layout mémoire décalé) : le
  test pont « 2 runs même seed » échouait ~2 fois sur 5. Golden et snapshot inchangés.

## Verdict ② (2026-12-18)
Module neuf `sim/atelier_milieu.py` (traduit `game_state["atelier"]` en géométrie ; la couche
`fields` n'importe pas `sim`) + `fields/population/nichoirs.py` (wrapper d'habitat) + 27 tests
(`tests/test_atelier_milieu.py`) + banc `mesures/banc_effets.py` → `RESULTATS_banc_effets.txt`.
Plomberie : kwarg `batis=()` de `light.compute`/`tick_light` (ombre = rejoint `lisieres`, albédo =
`_wall_albedo_bonus` sans `parts`, entre dans `geom_key`) et de `compute_abri`/`tick_abri` (mur
plein, porosité None = branche maison) ; kwarg `apport_plots` de `tick_hydrology` (ajouté à la pluie
du plot, même instant, infiltré ∝ structure) ; champ `Tile.nichoirs` (posé au passage `bati`, retiré
au démontage, comme `plots_couverts`). Import de `sim.atelier_milieu` PARESSEUX dans la boucle
(cycle au load `sim.atelier_* → sim.actions → world`). Chantier : demi-ombre seule (ni albédo, ni
vent, ni égout, ni nichoir). Pont : rien de neuf (effets dans les champs).

Banc seed 42 `full`, tuile N, façade sud, pose sem. 10, 52 sem. [n=1 seed] — écart Atelier − témoin :
lumière-sol nord (1 plot) −0,074, nord (3 plots) −0,118, sud +0,008 ; humidité gouttière +0,264,
bord nord −0,128 (sol couvert sec voisin [hypothèse, non isolée]) ; vent anneau −0,136 ; tick
−8 % [VM, charge 1,5, bruit] (cible ≤ +10 % tenue).
Écarts au kickoff :
- **Nichoirs INERTES en monde full** : l'habitat de l'osmie est déjà SATURÉ (rondelle pollinisateur
  3/3, posée par les fleurs vers la sem. 10 → habitat 1,0 partout ; le bump est écrêté, comme celui
  de la pile de bois). Effet réel seulement hors saturation (test [6] : 0,1 → 0,63). **À trancher
  par Nico** (dette candidate) : l'habitat pollinisateur additif borné ne sait pas dire « les
  cavités de nidification manquent » — faut-il un terme nid distinct de la rondelle ?
- **Mur chaud** : bonus de lumière-sol plafonné à 1 → invisible sur sol nu en plein soleil (façade
  sud) ; visible au pied des façades à mi-ombre (E/O : +0,05 l'été) ou sous un couvert. Même
  comportement que la maison (mécanique réutilisée telle quelle).

## Verdict ③ (2026-12-18)
Pont 0.6.42 (`tools/simserver/atelier_pont.py`) : `player.atelier.semaines` (chantier) ; `sonder_atelier`
(verdict de pose LECTURE PURE, composé des fonctions du moteur dans le même ordre que `poser_atelier`,
Vigueur exceptée) ; `debug_atelier` (debug). Tests `tests/test_atelier_vue_pont.py` 11/11 (dont balayage
72 points : refus sondé == refus de la pose), `tests.test_sim_server` 414/414, snapshot full seed 42
3 sem. HEAD vs après identique (hors `perf`). Vue : pièce `atelier` (`tools/splat/recettes/atelier.js`,
3 poses × 4 lacets × 4 vues, couches bois/toit/porte/écorce/trou), `visuals/AtelierNode.cs`,
`visuals/AtelierFantome.cs`, `world/WorldView.Atelier.cs`, `world/WorldView.PoseAtelier.cs`,
`core/SimBridge.Atelier.cs`, section « Le bâtiment » de l'onglet Atelier, icône `poser_atelier`,
banc `world/WorldView.BancAtelier.cs` (`tools/capture_vm.sh -b full --atelier`).
Écarts au kickoff :
- **Armer `poser_atelier`** = bouton « Bâtir l'atelier au jardin… » de l'onglet Atelier (ce n'est pas un
  geste de palette, cf. ①) ; l'icône sert de curseur pendant la pose.
- **Rotation = Maj+molette** (molette = zoom, Ctrl+molette = palette, PageUp/PageDown = caméra).
- **Chantier** : le moteur bâtit au bout de 3 semaines → poses `chantier_1` (semaine 1), `chantier_2`
  (semaines 2-3), `bati` ; le pont expose `semaines` (n'apparaît jamais en chiffre).
- **Ombres reçues** (D156) branchées en BOÎTE (dessus à la hauteur des murs + face sud) → [D178](../../../../DETTE.md) (a).
- Outils rangés à l'Atelier couchés sous l'avant-toit, non cliquables → [D178](../../../../DETTE.md) (b).
- **Cuisson NON TERMINÉE à la clôture** : 3 prises parallèles lancées, > 2 h de calcul chacune sans finir
  [VM, n=1] (l'appentis avait pris 170 min). **Aucune planche `assets/splats/structures/atelier*` livrée** :
  la vue dessine le REPLI en aplats (boîte + toit), validé au banc. À FAIRE avant le F5 visuel :
  `node tools/splat/cuire.js atelier --liste | xargs -P 3 -I{} node tools/splat/cuire.js atelier --seulement {} --cache D`
  puis `node tools/splat/cuire.js atelier --cache D` (assemblage), puis `tools/capture_vm.sh -b full --atelier`.
  Piste si trop lent : retirer le palier ×8 ou fusionner des couches (5 couches dans la recette).
- Nichoirs écrêtés (②) consignés en [D177](../../../../DETTE.md), non tranchés.

## §F5 (checklist, Nico)
0. **DEBUG Maj+F10** : 1ʳᵉ pression → « une lettre de Gaston t'attend au courrier » (onglet Courrier) ;
   2ᵉ pression → six perches sèches à l'appentis, Gaston vient aider (permis). Pressions suivantes : les
   perches reviennent si elles manquent (pour reposer après un démontage).
1. Lettre de Gaston lisible au Courrier (sans debug : après une casse et assez de gestes à outil).
2. Onglet Atelier → « Le bâtiment » : phrase sans chiffre, puis « Bâtir l'atelier au jardin… ».
3. Pose fantôme : l'emprise suit la souris, verte = accepté, rouge = refusé (raison au HUD : ligneux,
   structure, mare, bord de parcelle, perches) ; Maj+molette tourne la façade (trait épais + flèche).
4. Clic gauche → chantier (sole + poteaux + perches), puis ossature, puis bâti (3 semaines) ; herbacées
   arrachées en litière sous l'emprise.
5. Bâtiment aux 4 façades × 4 vues (PageUp/PageDown) : porte, avant-toit, bûches percées côté façade.
6. F6 lumière : ombre au nord du bâtiment ; F6 humidité : bande humide au pied de la façade (égout).
7. Osmies : viennent aux bûches hors saturation (cf. D177 en monde full).
8. Clic sur le bâtiment → onglet Atelier ; « Démonter » → bois à l'appentis (moitié), sol tassé (F6
   `structure_sol`), plots à nouveau cultivables.
9. Curseur = icône de l'Atelier pendant la pose ; clic droit / Échap annulent.

## §REPRISE
**Sprint CLOS côté code** (①②③). Prochain : F5 de Nico (§F5 ci-dessus), puis `/sprint-auto sprint_brouette`.
Historique : `/sprint-auto sprint_atelier_batiment` — lire `CLAUDE.md`, ce fichier (verdicts ① ② ③ ci-dessus). Effets de milieu : `sim/atelier_milieu.py` (rien de neuf au pont). Emprise d'un Atelier : `atelier_batiment.plots_de(r0, c0,
*dimensions(orientation))`, rect monde `rect_monde`, façade d'avant-toit `ORIENTATIONS[orientation]`.
Prérequis : `sprint_inventaire_outils` et `sprint_appentis_visible` clos.
