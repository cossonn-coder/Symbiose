# EPIC Sous-sol — état
**Étape** : 1. Cadrer (1 Cadrer · 2 Concevoir · 3 Dérouler · 4 Recette)
**Accords de Nico** : cadre : en attente ; conception : en attente ; recette : en attente.
**Page** : pas encore publiée

## Matière déjà là : elle entre dans l'epic, elle ne se refait pas
- **Racines et champignons (D195)** : `sprints/champs/sol/sprint_racines_sous_terre/00_etat.md` (14 décisions de Nico, prototypes mesurés),
  étude `docs/champs/sol/etude_sous_sol_racines_mycelium.md` (sources, profondeur des racines par espèce).
- **Eau du sol (D187, 1er volet)** : `docs/champs/eau/conception_eau_du_sol.md`, `sprints/champs/eau/sprint_eau_du_sol/`. Suspendu, à rouvrir pour trois profondeurs.
- **Relève des vivaces (D187, 2e volet)** : `sprints/vegetal/sante/sprint_jardin_perenne/00_etat.md` (diagnostic, deux prototypes au critère NON tenu),
  scripts dans son dossier `prototype/`.
- **Réseau fongique qui ne reçoit pas les sucres payés par la plante** : D142 (a).

## Sprints, dans l'ordre
Pressentis, à fixer à l'étape 2 : sous-sol commun ; réseaux fongiques ; trois profondeurs et eau ; relève des vivaces ; ce qu'on en voit.

| Sprint | Dossier | État | Commit de départ |
|---|---|---|---|

## Découvertes triées
| Découverte | Où va-t-elle |
|---|---|

## À regarder à la recette
| Use case | À regarder | Vient de |
|---|---|---|

## Quota mesuré
| Tronçon | 5 h avant | 5 h après | 7 j avant | 7 j après |
|---|---|---|---|---|

## Budget de calcul : mesures du 2026-12-23
`mesures/chrono_tick.py` et `lire_chrono.py`, détail dans `mesures/resultats/resume.txt`. Monde `full`, automate éteint, VM, 4 ans, 3 graines (42, 7, 2026).
- Une semaine : 843 ms en an 4 [VM, n=3 graines], contre 616 ms en an 1 [VM, n=3 graines].
- Parts en an 4 [VM, n=3 graines] : faune 22 % ; lumière et ombre 10 % ; racines qui puisent 9 % ; décomposition 5 % ; eau 1 % ; réseau fongique 1 %.
- Une plante de plus va avec environ 1,6 ms de plus [corrélation 0,77, 12 années-graines, âge du jardin mêlé].
- Estimations par volet, PAS mesurées sauf la première : sous-sol commun −3 à +6 % [prototype, an 5, n=3 graines] ; trois profondeurs +5 à +18 % [estimé] ; quatre réseaux
  +3 à +6 % [estimé] ; relève : dépend du nombre de plantes, +13 % [prototype bridé avec eau, 1 graine, 10 ans] à +42 % [prototype non bridé, 1 graine, 10 ans].

## §REPRISE
Réponses de Nico le 2026-12-23 : (1) ne pas oublier la terre de la tuile, milieu où tout évolue → ajoutée au cahier, avec UC-9 ; ce n'est PAS un accord explicite.
(2) Voir le sous-sol : surtout par les signes en surface et l'info-bulle ; la vue dans le trou creusé vient en dernier → UC-8 réécrit. (3) Il a demandé de quoi juger
ce qui ralentit → mesures ci-dessus.
**Deux questions attendent sa réponse** :
1. **D'accord pour ce cadre ?** (accord n° 1, un « oui » explicite)
2. **Budget** : +20 % au plus au total, avec le droit d'accélérer l'existant (la faune d'abord) pour payer le neuf (conseil) ; ou +20 % sans toucher à l'existant,
   en simplifiant ; ou +30 %.
Après l'accord : le dater en tête, puis étape 2, à commencer par `dossiers/carte.md` (vérifiée au code), la terre en acteur central.
