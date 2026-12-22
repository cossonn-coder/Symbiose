# Sprint EAU DE L'ARROSOIR — état partagé

Série ATELIER & EAU (D153), sprint **⑤/9**. Conception FIGÉE le 2026-12-16 :
`docs/joueur/outils/conception_atelier_eau.md` §6. Golden **intact** attendu. Pas de DeepSeek.

## Décisions (Nico, 2026-12-16)
- L'eau de l'arrosoir devient une ressource : **contenance** (4 doses), geste **`remplir`** à une source.
- Sources : **puits** (objet NEUF près de la maison, illimité, coût modéré), **rivière** si la ceinture en a
  une (illimité, coût plus élevé, impossible gelée), **tonne** (sprint ⑥, faible coût, limitée).
- Hors mondes de jeu : arrosoir illimité comme avant (opt-in).

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_pont.md` — contenance, remplir (puits, rivière), fuite, automate, pont | **FAIT** (2026-12-22) |
| ② | `02_vue.md` — puits en splats, niveau de l'arrosoir lisible, remplir au clic, banc, §F5 | à faire |

## §① — fait (2026-12-22)
- `sim/eau_arrosoir.py` (neuf) : `CONTENANCE`, `reste`, `a_vide`, `eau_lisible`, `consommer`, `remplir`, `tick_fuite`,
  `riviere_gelee`. `sim/puits.py` (neuf) : `poser`, `lire`, `touche`.
- Branchements : `gestes.arroser`, boucle hebdo (après l'usure), `_obstacle` de l'Atelier, automate (exécution et budget),
  `peripherie.porte_riviere`, pont.
- Tests : `tests/test_eau_arrosoir.py` 29/29. Golden `bce813af…` inchangé. Pont **0.6.48**. Aucun C# touché.
- Snapshot HEAD vs après (`full` et `smoke`, seed 42, 5 semaines) : identique hors version, `perf`, `world.puits`,
  `outils[*].eau`.

### Contrat de pont (pour ②)
- `world.puits` = {x_cm, y_cm, rayon_cm} MONDE, centre de la margelle (null hors `full`/`propre`).
- `player.outils[]` est une LISTE : `eau` = `vide` | `bas` | `à moitié` | `plein` sur l'arrosoir, null sur les autres.
- `remplir {source: "puits"|"riviere"|"tonne"}` → réponse de `saisir_outil` (`result.applied`, `message`). Arrosoir porté :
  il passe en main. Refus sans dépense : pas sur soi, déjà plein, pas de rivière, rivière prise par la glace, pas de tonne,
  trop las. Seed 42 n'a PAS de rivière ; seeds 1, 2, 3 en ont une.
- `action arroser` à vide : `result.refus = "arrosoir_vide"`, message « l'arrosoir est vide », sans dépense.
- `poser_atelier` / `sonder_atelier` : « le puits est là, il faudrait bâtir ailleurs ».

### Écarts au kickoff et choix
- **Puits sur une ALLÉE** (non simulée), centré, à 2-5 m d'une façade : sur un plot, des plantes auraient poussé dedans, ou il
  aurait fallu masquer les plots (effet écologique exclu). Il évite troncs, mare, boîte et outils à l'ouverture. La margelle
  (rayon 45 cm) déborde de 20 cm sur chaque parcelle voisine : une plante levée au ras de l'allée peut la toucher.
- L'Atelier se pose APRÈS le puits : c'est l'Atelier qui refuse, pas le puits qui évite. Appentis et abri sont dans
  l'emprise de la maison, donc hors d'atteinte.
- **Gel de la rivière** : aucun état moteur n'existait (la vue dérive sa glace de bord de `t_air`). Même seuil que la vue,
  −2 °C d'air moyen, lu sur la météo de la semaine montrée : 0,52 semaine/an [50 seeds × 10 ans].
- « Payé en entier ou refus » : trop las ne draine PAS la Vigueur (patron de l'Atelier, pas de `ranger`).
- La fuite agit aussi à l'abri. Dispense debug « outils d'office » : eau illimitée.
- Automate : le budget compte l'aller au puits (sinon des gestes retenus devenaient impayables).

### Mesures (`full`, seed 42, 52 semaines, pont)
- Automate en Vigueur libre : 2 remplissages au puits en un an, tous réussis [n=1 seed]. En mode payé il n'arrose jamais
  (0 arrosage au journal, borné en taille) [n=1 seed] : l'eau n'y change rien.
- Arrosoir laissé dehors : percé (métal < 0,75) à la semaine 14, vide à la 17 [n=1 seed].
- Rivière au bord : 688 graines sur 1000 [seeds 0-999].
- Suites voisines vertes (35/36) ; `test_peripherie` a 1 check rouge (« guildes restent à 0.0 »), identique sur HEAD.
- Taille : `serialize.py` 365, `boucle.py` (moteur) 334, `gestes.py` 324 LDC, déjà en vigilance avant ce tronçon.

## §REPRISE
① clos, reste ② (`02_vue.md`). `/sprint-auto sprint_eau_arrosoir` — lire `CLAUDE.md`, ce fichier, puis le premier kickoff « à faire ».
Prérequis : sprints ①-④ de la série clos.
