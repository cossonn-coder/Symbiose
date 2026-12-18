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
| ② | `02_effets_milieu.md` — ombre, mur chaud, vent, égout du toit, nichoirs osmie | à faire |
| ③ | `03_vue.md` — bâtiment + chantier en splats, pose fantôme orientable, banc, §F5 | à faire |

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

## §REPRISE
`/sprint-auto sprint_atelier_batiment` — lire `CLAUDE.md`, ce fichier (verdict ① ci-dessus), puis
`02_effets_milieu.md` (prochain « à faire »). Emprise d'un Atelier : `atelier_batiment.plots_de(r0, c0,
*dimensions(orientation))`, rect monde `rect_monde`, façade d'avant-toit `ORIENTATIONS[orientation]`.
Prérequis : `sprint_inventaire_outils` et `sprint_appentis_visible` clos.
