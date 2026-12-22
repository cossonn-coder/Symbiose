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
| ② | `02_vue.md` — puits en splats, niveau de l'arrosoir lisible, remplir au clic, banc, §F5 | **FAIT** (2026-12-22) |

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

## §② — fait (2026-12-22)
- **Puits en splats** (`tools/splat/recettes/puits.js`, `visuals/PuitsNode.cs`) : margelle de pierre, eau au fond, treuil,
  seau ; 4 vues, ×0,5 → ×8. Il ne tarit pas, donc une seule pièce, sans état.
- **`world/WorldView.EauArrosoir.cs`** (neuf) : survol et clic du puits et de la rivière → `remplir`. La rivière réutilise la
  géométrie du décor (`DecorLayer.EauRiviereA`).
- **Niveau d'eau** : le col de l'arrosoir est ouvert et montre l'eau (vide, bas, à moitié, plein), dans la case et au curseur
  (`visuals/icones/IconesOutils.Eau.cs`). La grille de l'arrosoir a été redessinée pour ça.
- **À vide** : geste de refus et « l'arrosoir est vide ». Remplir joue un petit geste, pas l'eau qui coule.
- **Banc** : `tools/capture_vm.sh -b full -S 1 --eau`, vrais clics au vrai pont, puis le puits aux 4 vues ×2, ×4, ×8.

### Règles de clic (choix de vue)
- Mains libres ou « arroser » armé : le clic remplit, et « arroser » se retrouve armé. Un autre geste armé garde son clic, car
  remplir coûte de la Vigueur.
- Le puits répond toujours (le moteur dit pourquoi il refuse) ; la rivière seulement si l'arrosoir est sur soi.
- Zone du puits : la margelle et le seau, pas tout le rectangle (on vise les plantes entre les montants).

## §F5 — checklist (Nico)
Il faut une graine avec rivière pour les deux points « rivière » (1, 2 ou 3 ; la 42 n'en a pas).
- [ ] Le puits se trouve-t-il ? Dans la vue de départ du monde `full`, un arbre le cache (graines 1 et 42 [n=2]) : tourner la vue.
- [ ] Il se lit en ×4 et en ×8 ; teintes de la pierre et de l'eau.
- [ ] Sa taille : margelle 60 cm, treuil 160 cm [placeholders].
- [ ] Vues tournées : il passe bien derrière et devant les plantes et la maison.
- [ ] L'arrosoir dans la case : les quatre niveaux se distinguent d'un coup d'œil ; au curseur aussi.
- [ ] Quatre arrosages, puis le refus : le geste et la phrase suffisent à comprendre qu'il faut de l'eau.
- [ ] Clic sur le puits, « arroser » armé puis mains libres : l'arrosoir se remplit, on peut arroser aussitôt.
- [ ] Clic sur la rivière : l'eau réagit au survol, la berge non.
- [ ] Un autre geste armé au-dessus du puits : il ne remplit pas ; est-ce ce que tu attends ?
- [ ] Coûts 3 (puits) et 6 (rivière), contenance 4 doses [placeholders] : va-et-vient supportable en été ?
- [ ] Arrosoir percé : il se vide, le niveau baisse à la case.

## §REPRISE
**Sprint CLOS côté code le 2026-12-22** (①②), F5 attendu. Reliquats : [D193](../../../../DETTE.md).
Prochain de la série : `sprint_tonne_eau` → `/sprint-auto sprint_tonne_eau`.
