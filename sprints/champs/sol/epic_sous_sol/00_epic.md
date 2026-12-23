# EPIC Sous-sol — état
**Étape** : 2. Concevoir (1 Cadrer · 2 Concevoir · 3 Dérouler · 4 Recette)
**Accords de Nico** : cadre le 2026-12-23 (« ok la terre au centre ») ; conception : en attente ; recette : en attente.
**Page** : slug `c0b439c5-bc24-4748-bd20-ae4f95c10f51`, https://claude.ai/artifact/QoAT318oqEfXparRSWNTR2 (privée)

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

Plusieurs cœurs (idée de Nico, 2026-12-23) : `mesures/coeurs.py`, `resultats/coeurs_*.txt`, résumé dans `dossiers/01_calcul.md`.

## Notes pour la suite (constats à reprendre dans les dossiers)
- PC de jeu de Nico : i5-4200H, 2 cœurs, confirmé le 2026-12-23. Chantier « plusieurs cœurs » : à écrire en dette à la clôture de l'epic (DEC-4).
- `docs/champs/eau/conception_eau_du_sol.md` §3 donne à l'argile (2,2) plus de réserve qu'à la terre (1,9), avec un flétrissement unique : l'eau UTILE y est donc
  à l'envers de la source (limon 1,40, argile 1,24, sable 0,88 mm par cm). À corriger au dossier eau.
- Réserve utile par étage, 0-20 / 20-60 / 60-200 cm : terre 31 / 56 / 196 mm, argile 28 / 50 / 174, sable 20 / 35 / 123 [calculé depuis la table de l'AFES, sans cailloux].
- Terrain identique d'une graine à l'autre : `init_eco` (`fields/ecofields/container.py`) ne sème que sur `tile_id`. Mesure : `mesures/resultats/sols_par_tuile.txt`.
- La recharge rapide des minéraux (`RECHARGE_DEMI_VIE_ANS`) compense l'absence de fond : à revoir quand les racines puiseront plus bas.
- Eau : `mesures/colonne_eau.py` (essai hors moteur) et `resultats/colonne_eau.txt`. Avant de figer, à mesurer DANS le moteur : mort de soif des vivaces au rythme choisi, coût
  du prélèvement sur trois étages. Terre nue : l'essai laisse l'air vider 20 cm, la source dit 10 à 15 ; ne pas citer ses lignes « nu ».
- **Prototype racines à ne pas reprendre tel quel** : `place_en_surface.diff` lit `foliar_plots` (toute la couronne), donc refuse une graine sous un arbre, contre UC-2.
  Lire `couverture_sol` (tapis bas seul). Ses mesures (plantes, tick +6 / -3 / +3 % [an 5, n=3 graines]) valent pour l'ancienne lecture seulement.
- **Essai DANS le moteur à faire avant de figer** (copie hors dépôt, 10 ans, 3 graines, en parallèle) : trois étages, eau au rythme moitié, partage, levée sur `couverture_sol` ;
  mesurer morts de soif, vivaces restantes, coût du tick.
- À écrire en dette à la clôture : plusieurs cœurs (DEC-4), eau remontée la nuit par les arbres (DEC-18).
- UC-6 vérifié hors moteur : `mesures/uc6_moutarde.py` et `resultats/uc6_moutarde.txt`. L'écart se lit dans le bilan du plantain, peu dans sa taille : prévoir un signe (dossier « ce qu'on voit »).
- Avantage de la moutarde (reprendre l'azote qui descend) : attendu, pas mesuré ; à lire dans l'essai DANS le moteur.
- **Génétique** (Nico, 2026-12-23) : tout ce que l'epic change doit se lire dans l'hérédité. Chaque dossier dit quels gènes il touche ; à reprendre dans la relève et les exigences. Lus au
  code : `tolerance_secheresse`, `tolerance_asphyxie`, `mycorhization`. Aucun gène de profondeur de racines ni d'acidité ; un gène neuf s'ajoute en queue du registre (`plants/caracteres.py`).
- Préférence de Nico, 2026-12-23 : parler simple. Dire la règle et son effet en jeu, pas le nom d'un prototype ni d'une variable.

## §REPRISE
Étape 2. Carte et cinq dossiers écrits (`01_calcul.md` à `05_champignons.md`). DEC-1 à DEC-21 prises.
**Trois questions attendent la réponse de Nico** : DEC-22 (quels champignons se disputent la place), DEC-23 (vitesse du retour après la bêche), DEC-24 (profondeur des racines
héritée, dans `04_racines.md`).
Après sa réponse : l'écrire dans `05_champignons.md`, régénérer et mettre à jour la page, commiter, puis dossiers suivants :
1. `06_releve.md` : achillée, ortie, bambou à brider ; rossolis qui meurt avant 8 ans ; graines et touffes. Matière : `sprints/vegetal/sante/sprint_jardin_perenne/00_etat.md`.
2. `07_ce_qu_on_voit.md` : terre sombre qui s'éclaircit, soif, réseau faible, champignons, info-bulle, carnet ; la vue dans le trou en dernier (DEC-2).
Puis : essai DANS une copie du moteur (voir Notes), critique des conceptions, `02_exigences.md`, tableau des sprints, scrummaster missions 1 et 2, récit, accord.
