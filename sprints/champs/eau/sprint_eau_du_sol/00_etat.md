# Sprint EAU DU SOL — état partagé (D187, 1er volet)
> **Remplacé le 2026-12-23** par l'epic `sprints/champs/sol/epic_sous_sol/`, `sprint_trois_profondeurs`. Gardé pour ses mesures et ses prototypes : ne pas l'exécuter.

**⛔ SUSPENDU le 2026-12-23 : NE PAS lancer `/sprint-auto`.** Le sol passe à trois profondeurs (D195) ; conception à rouvrir avec
`sprints/champs/sol/sprint_racines_sous_terre/00_etat.md`. Les mesures et réglages ci-dessous restent la base.

**Conception** : `docs/champs/eau/conception_eau_du_sol.md` (figée le 2026-12-23). Le diagnostic complet
et les prototypes de D187 sont dans `sprints/vegetal/sante/sprint_jardin_perenne/00_etat.md`.

## Décisions de Nico (2026-12-22)
- L'eau AVANT la relève des vivaces, dans deux sprints séparés ; regarder stockage ET drainage.
- Modèle validé : réserve par type de sol, agrandie par l'humus et la profondeur ; excès drainé ; rivière qui
  ne prend que l'excès ; plantes qui ne vident pas le sol.
- Plantes de tourbe réglées dans ce sprint ; propagation du bambou laissée au sprint relève.

## Tronçons
| N° | Kickoff | Golden | État |
|---|---|---|---|
| ① | `01_reserve_drainage.md` : réserve, drainage, nappe, rivière | **re-figé, annoncé** | ⏳ |
| ② | `02_fletrissement.md` : arrêt à 0,10, Poacées comprises | re-figeage autorisé, annoncé | ⏳ |
| ③ | `03_tourbe.md` : sphaigne, rossolis, placements de la mare | intact | ⏳ |
| ④ | `04_vue.md` : terre mouillée qui se ressuie, pont | intact | ⏳ |

Golden de départ : celui de `data/code/tests/golden_hash.txt` au lancement (`bce813af…` le 2026-12-23). Pont de départ : 0.6.48.

## Pièges connus
- Sans l'exception « nappe », plus aucun marécage de berge ne naît.
- Les pots et bacs gardent l'ancien calcul (`drainage_override`).
- `mesures/prototype.diff` (`git apply -p0` sur le commit `7a3bf107`) = version mesurée, brouillon ;
  `mesures/run10.py <seed> <semaines>` = script de validation, à lancer depuis `data/code/`.
- `test_peripherie` avait déjà 1 échec avant le sprint (guildes à 0,0) : hors sujet.

## Critère de fin
`full`, automate OFF, 10 ans, seeds 42, 7, 2026 (en parallèle, en arrière-plan) : hors mare, ≤ 2 % de plots sous
0,15 et aucun au-dessus de 2,6 en été ; plantes de tourbe comme en conception §5 ; coût du tick mesuré.

## §REPRISE
Rien n'est implémenté. Aucun fichier commun prévu avec `sprint_economie_vigueur` ni `sprint_recolte_gardee`, sauf le
pont (version à incrémenter) ; ne pas les exécuter en même temps : le golden change ici. Commencer par ①. Après ④ : reprendre la conception de la relève (`/conception D187`).
