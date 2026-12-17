# Sprint APPENTIS VISIBLE — état partagé

Série ATELIER & EAU (D153), sprint **②/9**. Conception FIGÉE le 2026-12-16 :
`docs/joueur/outils/conception_atelier_eau.md` §3. Golden **intact** attendu. Pas de DeepSeek.

## Décisions (Nico, 2026-12-16)
- Les outils se rangent au départ dans un **coin modeste de la maison** = **l'appentis**, objet visible
  adossé à un pignon, **pris sur l'emprise de la maison** (aucun plot du jardin consommé).
- Tas de bois qui grandit avec le stock ; on y range et on y **affûte** ; on n'y construit rien (l'Atelier
  bâti, sprint ③, est le seul lieu de construction).

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_pont.md` — lieu `appentis`, géométrie au pignon, abri, affûter, pont | **FAIT** 2026-12-17 (golden intact `bce813af…`, pont 0.6.37) |
| ② | `02_vue.md` — appentis en splats, tas de bois, outils rangés au mur, banc, §F5 | à faire |

## Verdict ① (2026-12-17)
- `sim/appentis_lieu.py` (NEUF) : `geometrie(house, seed)` pignon est/ouest au hash (canal 7933),
  300×150 cm dans l'emprise, faîtage 220 cm ; `poser` (pont init full/propre, clé `appentis_lieu`) ;
  `refus_construire` → « il te faudrait un atelier » en monde de jeu.
- Lieu rangé `atelier` → `appentis` : `outils_usure.RANGES = (APPENTIS,)`, `ABRIS = RANGES + boite` ;
  `outils_objets.LIEU_RANGEMENT` (ranger, automate, catalogue, `livrer`). Affûter : `lieu in RANGES`.
  Emmancher : `lieu in RANGES` (sous la dispense).
- **Dispense** des bancs = monde SANS `appentis_lieu` (smoke, bancs, tests) → construire comme avant.
  `test_appentis` retire la clé après avoir vérifié le refus.
- **Migration douce** : `outils_usure.migrer_lieux` (lu par `objets()`/`_objets()`/tick d'usure) renomme
  `atelier` → `appentis`. ⚠ **Le sprint ③ doit retirer `_LIEUX_ANCIENS`** quand `atelier` redevient un
  lieu réel, et ajouter `atelier` à `RANGES` + lever `refus_construire` quand l'Atelier est bâti.
- Pont 0.6.37 : `world.appentis` (init) ; `player.appentis.tas` ∈ vide|maigre|moyen|gros (seuils
  masse 0 / 5 / 20, placeholders F5) dans `appentis_pont.py`. Snapshot full seed 42 ×3 sem HEAD vs
  après : identique hors clés neuves, version et chronos perf.
- **Écart au kickoff** : C# touché a minima (4 littéraux `"atelier"` → `"appentis"` dans
  `AtelierPanel.cs`, `WorldView.Outils.cs`) sinon l'affûtage/l'emmanchage/la saisie d'un outil rangé
  cassaient au F5 entre ① et ②. Build vert, 0 avertissement.
- Oracle d'atteignabilité : inchangé (provenance `atelier` lue « Atelier bâti, ③ ») ; commentaire posé.
  Entre ② et ③, `posseder_tuteurs`/panier/manche sont inobtenables en monde de jeu (écart voulu, AP3).
- Tests : `test_appentis_lieu` (NEUF, 14/14), appentis 34/34, outils_objets, usure, catalogue_objets,
  acquisition, atteignabilité, acces_gestes verts ; `test_sim_server` 375/375.

## §REPRISE
`/sprint-auto sprint_appentis_visible` — lire `CLAUDE.md`, ce fichier, puis le premier kickoff « à faire »
(**②** `02_vue.md` : lire `world.appentis` + `player.appentis.tas` ; les outils rangés ont `lieu = appentis`).
Prérequis : `sprint_inventaire_outils` clos.
