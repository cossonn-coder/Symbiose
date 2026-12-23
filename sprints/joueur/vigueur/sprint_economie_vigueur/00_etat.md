# Sprint ÉCONOMIE DE LA VIGUEUR (D192) — carnet de conception

**CONCEPTION FIGÉE le 2026-12-22 (accord de Nico). Prêt pour `/sprint-auto sprint_economie_vigueur`.**
Doc qui fait foi : `docs/joueur/vigueur/conception_economie_vigueur.md`. Golden `bce813af…` et hash joueur INCHANGÉS à chaque tronçon.

| Tronçon | Kickoff | État |
|---|---|---|
| ① le corps (effort, forme, repos, recharge) | `01_corps.md` | FAIT (moteur) |
| ② la faim et les fiches | `02_faim.md` | FAIT (moteur + phrases du pont) |
| ③ banc de calibrage | `03_banc_calibrage.md` | à faire |
| ④ pont + vue + recette F5 | `04_pont_vue.md` | à faire |

## Sujet
D'où vient la Vigueur du joueur, ce que coûtent les gestes, ce que rend une récolte. Débloque D137
(`sprints/joueur/gestes/sprint_recolte_gardee/00_etat.md`, en pause). Absorbe D85 (régen lente, maximum qui monte peu).

## Donné par Nico avant ce carnet (2026-12-22, D192 et D137)
1. Vigueur = « travail × temps × énergie ».
2. Elle peut s'obtenir en troquant des récoltes : un voisin fait UNE tâche, avec un budget de travail fini, même unité.
3. Récolter coûte la Vigueur de CHAQUE fruit pris ; la maîtrise fait gagner des clics, pas de la Vigueur.
4. Ce qu'on prend disparaît de la plante.

## Constats au code (lus)
- `sim/vigueur.py` : maximum 100, +10 par semaine, plein à chaque début de saison. Au mieux 880 par an [calcul : 48 × 10 + 4 × 100, sans maîtrise].
- `recolter` : coût 5, gain 15 × maturité de la plante, rien de retiré → source sans fin. `manger` une feuille : gratuit, rien de retiré.
- `manger` un fruit : gain ≤ ~15 × gènes QUELLE QUE SOIT l'espèce ; une cerise nourrit autant qu'une pomme, alors que
  la masse d'un fruit existe déjà (`fruit_masse` : pomme 0,09, noix 0,05, figue 0,04, cerise 0,005).
- D85 (b) : le bonus de maîtrise agit bien sur le maximum ET la régen, mais il est faible : 1 + 0,05 × ln(1 + accumulation).
- Autres gains : miel, champignon comestible, découverte (+5), palier (+15), quêtes, trèfle (plein), taille (4,5 × maturité).
- Foyer / méditation : n'existe pas.
- « Vigueur infinie (test) » ON par défaut (`world/WorldView.Parametres.cs`).

## Mesures (monde `full`, seeds 42 et 7, 1 an, moteur `8ea49956`)
- Fruits mûrs par an, automate éteint : cerisier 1 864 / 961, figuier 357 / 298, pommier 107 / 115, noyer 119 / 29 [1 pied chacun, 1 an, n=2 seeds].
- Coût nominal des gestes de l'automate LIBRE : 58 025 / 49 184 par an, dont `tailler` 43 419 / 35 427
  [1 an, n=2 seeds, sans maîtrise, l'automate fait tout ce que ses règles proposent].
- Lecture : le jardinier peut payer moins d'un cinquantième de ce que fait l'automate [même mesure, contre le plafond de 880].
  C'est voulu (on choisit), mais un voisin à budget fini ne fera que quelques gestes.
- Conséquence : un prix fixe par fruit est impossible (cerisier à 5 l'unité = 9 320 / 4 805 [mêmes fruits]). Prix à la grosseur.
- **CORRECTION** : `Fruit.masse` ne peut PAS servir de grosseur. C'est une masse de litière ; les herbacées ont toutes la valeur
  provisoire 0,15 (`fields/ecofields/constants.py`) → une fraise pèserait plus qu'une pomme (0,09). Il faut une fiche par espèce.

## Décisions arrêtées
1. **Cueillir ne rend rien, cueillir coûte** (Nico, 2026-12-22, A1) : la Vigueur revient en mangeant ou en troquant.
2. **Le plein gratuit à chaque saison reste** (Nico, B « laisser »), contre la reco de Claude. Ne pas rouvrir.
3. **Ce que manger rend dépend de la faim** (Nico, C) : beaucoup quand on a faim, de moins en moins ensuite ; elle revient avec le temps.
4. **Le repos recharge aussi la Vigueur** (Nico, 2026-12-22). **Automatique** : une semaine calme
   recharge plus, une semaine chargée garde la recharge normale ; pas de bouton (Nico, D1).
5. **L'endurance** (Nico, 2026-12-22, ajout à D1) : à force de dépenser beaucoup, on s'habitue, et la recharge augmente.
6. **Un panier troqué = autant de travail que ce qu'il aurait rendu mangé avec faim** (Nico, E1). Pas de prime au troc.

7. **L'endurance se perd lentement quand on s'arrête, jamais sous la base ; ce qui a déjà été gagné se récupère plus vite**
   que la première fois (Nico, G1 + ajout, 2026-12-22).
8. **« Vigueur infinie » reste ON par défaut, réglable dans les Paramètres** (Nico, F, contre la reco). Ne pas rouvrir.
   Conséquence : la recette F5 doit commencer par « couper Vigueur infinie dans les Paramètres ».

## Proposition de Claude, acceptée (détail et formules : le doc)
- La récolte ne rend RIEN au moment de cueillir : elle coûte. Le fruit est de la Vigueur mise de côté ; on la retrouve
  en mangeant, ou en troquant.
- Fiche par espèce fruitière : effort pour cueillir UN fruit, et ce qu'il nourrit (une noix nourrit plus que sa taille).
- Coût par fruit selon cette fiche : environ 0,2 la pomme, 0,02 la cerise → un arbre entier = 20 à 40 [placeholder, à calibrer].
- Manger rend selon la fiche (gène `taille_fruit` compris), le goût, la fraîcheur, et la faim : on est vite rassasié, la semaine suivante on a de nouveau faim.
- Le voisin travaille en Vigueur : son budget paie les mêmes coûts de gestes que le joueur.

- Mémoire du corps (décision 7) : on garde la meilleure forme jamais atteinte ; sous ce niveau, la forme remonte environ 2× plus vite [placeholder].
- Une seule faim pour fruits, feuilles, miel et champignons comestibles. Les poisons gardent leur perte, faim ou pas.
- Le corps se dit en mots, pas en chiffres (philo #5) : faim, forme, repos. Emplacement à préciser au kickoff vue.
- **Ordre avec D137** : retirer le gain de `recolter` AVANT la réserve = cueillir pour rien. Donc D192 fait le corps
  (recharge, forme, repos, faim, fiches, manger) et D137 bascule `recolter` (coût par fruit, fruit retiré, réserve, troc).

## Tronçons (accord de Nico le 2026-12-22)
① le corps : forme, mémoire, repos, recharge (`sim/vigueur.py`, effort compté dans les gestes, pas les achats).
② la faim et les fiches : `manger` fruit et feuille, miel, champignons.
③ banc de calibrage : un an de jardinier simulé, avec et sans repos, avec et sans manger ; règle les placeholders.
④ pont + vue Godot + recette F5 (commence par couper « Vigueur infinie »). Golden `bce813af…` intact partout.

## Questions posées à Nico (lot 1) — TRANCHÉES (décisions 1 à 3)
A. Récolter ne rend rien sur le moment, seul manger ou troquer rend ? B. Garder le plein gratuit à chaque saison ?
C. Une limite de faim par semaine ?

- Endurance (forme de la décision 5) : une « forme » entre 0 et 1 qui suit lentement l'effort des dernières semaines.
  Recharge hebdo = 10 de base + jusqu'à 10 de forme + jusqu'à 10 de repos si la semaine est calme, le tout × maîtrise
  [placeholders, à calibrer]. Addition et plafond → pas d'emballement. Meilleur rythme : travailler puis souffler.
- Seuls les gestes entraînent, pas les achats (magazine, outils). Sous « Vigueur infinie », rien n'est débité → pas d'endurance.
- Foyer : laissé à D54 (défaut de Claude, annoncé à Nico).

## Questions posées à Nico (lot 3) — TRANCHÉES (décisions 7 et 8)
G. L'endurance se perd-elle quand on s'arrête (reco : oui, lentement, jamais sous la base) ? F. à confirmer (sans réponse au lot 2).

## Questions posées à Nico (lot 2) — D, E TRANCHÉES (décisions 4 à 6), F reposée au lot 3
D. Repos : automatique (semaine calme = recharge plus forte, reco), ou geste « se reposer » à la maison ?
E. Panier troqué : autant de travail que ce qu'il aurait rendu mangé avec faim (reco), ou plus ?
F. « Vigueur infinie » OFF par défaut dès le F5 de ce sprint (reco), ou plus tard ?

## Laissé dehors
Foyer (D54) ; feuille prise qui disparaît, réserve, troc, coût de cueillette (D137) ; coût de `tailler` et force du bonus de
maîtrise (D85 b) : regardés au banc ③, changés seulement si la mesure le demande.

## Coût perf estimé
~0 : comptes du joueur, hors boucle des plantes. Golden `bce813af…` intact visé (il n'a pas de joueur).

## Tronçon ① — le corps : FAIT
- `sim/corps.py` (neuf) : constantes et fonctions pures (`nouveau`, `noter_effort`, `avancer_semaine`). `sim/vigueur.py` : `ensure_corps`
  (opt-in, appelé par `cmd_init`), effort noté dans `spend`, recharge et plein font avancer le corps. `boucle.py` du moteur non touché.
- `spend(..., travail=False)` : `commander`, `acheter_au_magazine`, `acquerir_outil`, `acquerir_materiau`, champignon, organe toxique.
  Liste du kickoff revérifiée au grep : complète.
- Automate : l'effort du joueur est lu au début de `jouer_tick` et rendu à la fin (`comptabilite.py`), profils libre et payé.
- La faim revient chaque semaine mais ne sert encore à rien (tronçon ②).
- `regen_rate` reste le plancher (10 × maîtrise) ; seuls des tests la lisent.
- Tests : `tests/test_corps.py` 35/35. `tests/simserver/*` : aucune attente à changer (elles demandaient « au moins +10 »).
- **Précision au doc §3** : sous le record, le pas rapide bute sur le record, mais on ne fait jamais moins que le pas normal.
  Sinon, une forme au ras du record perdrait une semaine d'entraînement (contraire à la décision 7). Au plus un pas normal au-delà du record.
- **À savoir pour le ③** : en automate LIBRE, le premier `gain` du tick (récolte…) ramène le solde sentinelle (1e9) au maximum du joueur
  (`min(cap, …)`), donc la suite du tick peut manquer de Vigueur. Comportement d'avant, non corrigé ; ne pas mesurer une dépense par
  différence de solde, compter les débits.

- **Vérifié** : golden `bce813af…` et `vigueur_hash.txt` inchangés. 171 suites lancées (toutes sauf `test_epaisseur_500ans`), 168 vertes ;
  `test_infobulle_vivant`, `test_peripherie`, `test_population` rouges, avec la même erreur sur une copie de HEAD (`3e1a54f5`).

## Tronçon ② — la faim et les fiches : FAIT
- `sim/nourriture.py` (neuf) : fiches `(effort, nourrit)` par clé de catalogue, `FEUILLE`, `CHAMPIGNON`. `effort` n'est branché nulle part (D137).
- `sim/corps.py` `manger` (formule de la faim), `sim/vigueur.py` `nourrir` (crédite, renvoie le rendu avant plafonnement ; sans corps : pas de faim).
  Fruit, feuille, champignon comestible et miel passent par `nourrir` ; poisons inchangés, ils ne rassasient pas.
- Vigueur déjà pleine : on se rassasie quand même (le ventre s'est rempli).
- Phrases : `tools/simserver/mots.py` `repas_en_mots` (force + « le ventre est plein » sous une faim de 0,3 [placeholder]), pour les trois routes.
  Paliers de force abaissés à 0,1 / 1 / 3 [placeholders]. Message du champignon : chiffre du gain ET de la perte retirés (philo #5 ; le kickoff ne citait que le gain).
- **Écart** : une espèce sans fiche nourrit comme une cerise (`SANS_FICHE`). Seuls des tests posent des fruits au poivron et au lierre, non `fruitier`.
- **Attentes de test changées par conception** (base 15 remplacée par `FEUILLE` = 1,5) : `tests/vigueur/manger.py` D1, `tests/test_fruits.py` [9].
  `test_caracteres_fruits.py` et `test_vision.py`, cités au kickoff, restent justes sans modification.
- **À savoir pour le ③** : valeur médiane d'un fruit bien mûr mangé ventre vide, seeds 42 / 7 [monde `full`, 1 an, n=2 seeds, 2 à 9 relevés par espèce, maturité ≥ 0,8] :
  figue 0,47 / 0,57, noix 0,37 / 0,47, pomme 0,21 / 0,19, framboise 0,08 / 0,07, cerise 0,05 / 0,05, gland 0,02 / 0,08.
  La pomme ne rend donc qu'environ un dixième de sa fiche [mêmes relevés] et passe sous la figue et la noix : santé, Qi local et gènes la réduisent
  (part de chacun non mesurée). Elle dit « un peu de force revient ». Si la fiche ou les facteurs changent, revoir les paliers de `mots.py`.
- À ces valeurs, le ventre plein demande environ 24 de nourriture [calcul : 20 × ln(1/0,3)] : presque jamais atteint avec des fruits.
- **Vérifié** : golden `bce813af…` et `vigueur_hash.txt` inchangés ; `test_nourriture` 29/29. 184 suites lancées (`tests/` et `tests/bancs/`, sans
  `test_epaisseur_500ans`), 173 vertes. Les 11 rouges ont les mêmes échecs sur une copie de HEAD (`042c103c`) : `test_infobulle_vivant`, `test_peripherie`,
  `test_population`, et 8 de `tests/bancs/` (climatique, biotique, edaphique, acces_gestes, bancs_grimpe, liane_relais, nucleation, verger_mur).

## §REPRISE
Prochain tronçon : ③ `03_banc_calibrage.md`. Lire d'abord « À savoir pour le ③ » des tronçons ① et ②.
Lire `CLAUDE.md`, ce fichier, le doc de conception, puis le premier kickoff « à faire ». Après le sprint : `/conception D137`.
