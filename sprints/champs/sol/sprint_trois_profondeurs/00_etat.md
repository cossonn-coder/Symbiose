# Sprint TROIS PROFONDEURS (l'eau) — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 2 sur 6, après `sprint_sous_sol_commun`). Conception : `docs/champs/sol/conception_trois_profondeurs.md`. Remplace `sprints/champs/eau/sprint_eau_du_sol`.
**Exigences** : EX-3, EX-9 à EX-18 (`epic_sous_sol/02_exigences.md`). Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_profils_et_terrain.md` | re-figé (`ae6f52ba…`), annoncé | fait le 2026-12-24 |
| 02 | `02_eau_en_trois_etages.md` | re-figé (`99374e6b…`), annoncé ; population aussi (`5fc2501c…`) | fait le 2026-12-24 |
| 03 | `03_la_soif.md` | re-figé (`5dabf913…`), annoncé ; population aussi (`28f6db08…`) | fait le 2026-12-24 |
| 04 | `04_mare_et_arrosoir.md` | INCHANGÉ | fait le 2026-12-24 |
| 05 | `05_pont_temps_impose_et_banc.md` | INCHANGÉ | fait le 2026-12-24 |
| 06 | `06_vue_godot.md` | INCHANGÉ | fait le 2026-12-24 |

## Point de départ (code de `574b93b1`, relu le 2026-12-24)
Golden `5f4df380…`, population `898ac9cf…`, pont `0.6.51`. Le tick (`sim/engine/boucle.py`) : `_passe_milieu` sur toutes les tuiles (étapes 2 à 6, l'eau est l'étape 3, `passe_milieu.py`) → `_effets_hebdo` (7, `apports.py`, y avance
la terre hors tuile) → `_prelever` (8, `prelevement.py`) → `_exsuder` (8b) → `_passe_vivant` (9 à 17, `passe_vivant.py`, commence par `_update_physiology`).
- `fields/sous_sol/` : `cellules.py` (index, terre hors tuile, `racines_de`), `service.py` (`servir`), `depots.py`, `presence.py`. `racines_de(plante, eco)` rend `[(numéro, poids)]` ; `index.lieux[numéro]` = `(eco, r, c)` si
  `numéro < len(index.lieux)`, sinon la cellule hors tuile `index.hors[numéro - len(index.lieux)]`.
- `tick_hydrology` est dans `fields/ecofields/hydrologie.py` ; les pots l'appellent avec `drainage_override` non nul : leur calcul ne change PAS.
- Lisent l'eau du haut : `f_eau` et `HUM_NOYE` (`sim/bilan.py`), `HUM_CONFORT` 0,5 (`sim/engine/feuille.py`), `eau_percue` (`sim/engine/racines.py`), lessivage par `drainage_last` (`matiere_organique.py` l. 249).
- Écrivent dans l'eau du haut, hors de `tick_hydrology` : `tick_berge`, `tick_source`, `tick_rosee`, `tick_ruissellement`, `tick_diffusion` (elle étale l'eau entre parcelles), `service.py`, `depots.py`, `sim/effects/resolution.py`,
  `world/container.py` (pot à fond percé), `arroser` (`sim/actions/gestes.py`), `sim/tonne.py`.

## Comment lancer et mesurer
- Tests depuis `data/code/` : `python3 -m tests.test_X`. Golden : `python3 -m tests.test_golden` (`--capture` pour re-figer), de même `tests.test_population`, `tests.test_vigueur`. JAMAIS `test_epaisseur_500ans`.
- Mesure en jeu : monde `full`, automate éteint, graines 42, 7 et 2026, lancées ensemble en arrière-plan. Un temps de tick ne se compare qu'à une copie du départ (`git worktree add <dossier jetable> 574b93b1`) lancée en même temps.
  Charge de la machine : `uptime`, jamais `ps aux` ni `pgrep -f`.
- Un chiffre fragile porte sa limite collée : 12 % [n=2 graines]. Fichiers : 300 lignes de code au plus (`python3 tools/compte_ldc.py`) ; `serialize.py` est à 376, `container.py` à 321, `instance.py` à 303 : n'y mettre que le branchement.

## Ce que l'essai a donné, à retrouver
Été sans pluie : haut au quart en 4 à 5 semaines, milieu à moitié en 8 à 14 ; soif des racines courtes après 5 à 7 semaines, des arbres après 8 à 13 [n=3 graines]. Argile gorgée 8 à 13 semaines par an, sable profond 0 [cinq ans, n=3 graines].
Plantes en soif à la mi-juillet : 2 à 6 % [cinq ans, n=3 graines]. « En soif » = eau reçue sous 0,6.

## Relu au code le 2026-12-24
- Rien du sprint n'était déjà fait. Aucune décision contredite.
- **D199** (`DETTE.md`) : quatre des cinq bancs morts repassent en changeant la semaine de départ dans le test, attentes intactes : premier pas du 02. Le cinquième, `carence_npk`, est un vrai écart : la terre pauvre se refait seule
  (azote 0,36 après 12 semaines, le test veut moins de 0,30 [semaine 10, n=1 graine]). Il ne parle pas d'eau : il reste rouge, et en dette.
- **À caler avec le testeur**, pas ici : (a) `verif/commun.py` suppose une forme pour `temps_impose` : le 05 la prend telle quelle ; (b) EX-14 : `verif/ex_deux_terres.py` déclare l'exigence non observable si le haut n'est pas à 1 au
  moins sur les TROIS terres après la pluie. Or le sable rend tout son excès dans la semaine, puis les plantes boivent : il finit vers 0,96 à 0,99 [calcul d'une parcelle, hors moteur]. Ne pas tordre le modèle pour ce test.
- **À noter si ça gêne** : `sim/voix_etres.py` (l. 94) dit « soif » d'après `drought_memory`, donc plusieurs semaines après le port flétri. Aucune décision n'en parle : le relever ici, ne pas le changer.

## 01 — fait le 2026-12-24
- **Où lire le profil** : `eco.profil` = `(surface, milieu, fond)`, toujours rempli (uniforme sans tirage, pots compris). Fiches et tirage : `fields/sous_sol/profils.py` (`PROFILS`, `tirer_profil(surface, rang, graine)`). Personne ne le lit encore dans le tick.
- **Graine** : `init_eco(…, graine, profil)`, `build_tile`, `build_world_full(graine=SEED)` ; `full` et `propre` donnent la leur. `graine=None` = terrain d'avant, au bit près. Le banc `pluie_continue` monte le monde complet : il passe `graine=None`.
- **Golden** `5f4df380…` → `ae6f52ba…`, par le seul terrain : sans `graine` dans `test_golden.build_world`, l'ancien hash revient. Population et vigueur inchangées. Pont inchangé.
- **EX-3** : relief différent sur 8 tuiles sur 8 pour chaque paire de graines (42, 7, 2026), 12 profils différents. **EX-4** : tenue.
- **Plantes posées, première année, avant / après** : morts 99 / 99, 106 / 106, 99 / 99, dont hors fin de cycle 43 / 43, 64 / 64, 47 / 47 [graines 42, 7, 2026]. Arbres posés morts : 0, 1, 0, comme avant. Aucune mort par excès d'eau dans les causes relevées.
- **Tests** : neuf `tests/test_profils_terrain.py`. Toutes les suites lancées : les dix rouges de D199, mêmes messages, aucun rouge neuf.
- **Un test corrigé** (`tests/simserver/racines.py`) : il refaisait la mesure de nourriture APRÈS le tick, alors que les ligneux y ont poussé et goûtent un peu plus loin. Écart jusqu'à 0,005 déjà avant ce tronçon [graine 3, n=8 graines] ;
  il passait par chance à la graine 7. Il compare maintenant les plantes dont les racines n'ont pas bougé : écart nul [n=4 graines].
- **Pour le testeur** : EX-3 cite `om_active` pour l'humus ; à l'ouverture il vaut 0 partout. L'humus qui suit la graine est `om_stable`. Le seuil, lui, ne parle que du relief et des profils.
- `container.py` est à 329 lignes de code (321 avant) : le 02 ne doit y mettre que ses deux grilles (335 après le 02).

## 02 — fait le 2026-12-24
- **Où lire et écrire l'eau** : `fields/sous_sol/eau.py`. `bornes_haut(eco, r, c)` = (capacité au champ, réserve, gros pores) du haut ; `en_mm` / `en_h` passent des mm à l'échelle 0-3 ; `etages_dessous(profil)` =
  (K1, K2, M1, M2, v0, v1, v2) ; `etp(semaine)` et `RYTHME`. Milieu et fond : `eco.mm_milieu[r][c]`, `eco.mm_fond[r][c]`, en mm. Hors tuile : `h["eau"]` (0-3), `h["mm_milieu"]`, `h["mm_fond"]`.
- **Signature neuve** : `tick_hydrology(*, semaine=1, evenement="Beau temps", plots_secs=None, apport_plots=None, drainage_override=None)`, tout par nom. Les pots gardent l'ancien calcul, au bit près [1 200 semaines tirées au sort, ancien et neuf comparés].
- **D199, avant de toucher à l'eau** : `test_climatique` 20/20, `test_edaphique` 6/7 (`carence_npk`, n = 0,36). **Avec l'eau neuve** : 20/20 et 6/7 (n = 0,44) ; `secheresse_sable` et `acclimatation` tiennent.
- **Golden** `ae6f52ba…` → `99374e6b…`, population `898ac9cf…` → `5fc2501c…`, vigueur inchangée. Eau moyenne en fin de run, avant / après : golden 1,43 / 2,16 (terre) et 2,13 / 2,91 [fin d'hiver] ; population 2,49 / 1,23 et 2,87 / 1,20.
- **Bilan** : pire écart 1e-13 mm par parcelle [64 profils, deux ans]. Calcul d'eau : 0,95 ms [n=1 machine] par tuile de 144 parcelles, contre 0,92 [idem].
- **En jeu**, `full`, automate éteint, 60 semaines, avant / après [graines 42, 7, 2026] : eau du haut 1,53 / 1,89, 1,01 / 1,75, 1,45 / 1,98. Milieu et fond ne passent jamais sous la réserve pleine : les plantes n'y boivent pas encore (03).
  Plantes posées mortes la première année, hors fin de cycle : 43 / 36, 64 / 33, 47 / 32. Aucun arbre posé mort (1 avant, graine 7), aucune mort par excès d'eau.
- **À titre indicatif** [trois ans, n=3 graines] : EX-13, 2 à 5 % de parcelles gorgées l'été pour 10 permis. EX-16, rive à 90-96 % du reste de la tuile ; tuile de la mare (2026) : 71 %, car le reste compte la mare, 89 % sans les parcelles gorgées.
  Semaines par an où le haut d'une tuile dépasse 1,2 en moyenne : argile 4 à 24, terre sur argile dès 20 cm 4 à 18, terre sur roche 0 à 9, terre ou sable plus profonds 0 à 2.
- **Tests** : neuf `tests/test_eau_etages.py`. Attentes changées, raison écrite dans chaque test : rive basse (`peripherie/flux.py`, `test_peripherie_eau_roche`, DEC-11), `test_substrat`, `test_eau`, `test_vent`, `test_sous_sol`.
  Mise en scène corrigée : `test_climatique` (la semaine « calme » de référence était une averse), `test_vieillesse_cycle` (une morsure prenait les 0,04 dernières réserves de la lavande avant l'âge).
- **Toutes les suites** lancées : neuf des dix rouges de D199, mêmes messages (`bancs.test_climatique` est redevenu vert), et un rouge neuf.
- **Un rouge neuf, à remettre en scène au 03 avec `secheresse_sable`** : `test_banc_stress_au_bilan`, scène `HYDRAULIQUE`. Le chêne sensible doit mourir de dessèchement sous 0,15 d'eau ; une pluie ordinaire remonte maintenant un sable vide à 0,3. Rien n'a été recalibré.

### Découvertes du 02
- **L'argile fabrique des marais loin de la mare.** Un hiver humide y pose une lame d'eau, donc `marais_etat` : 57 et 64 parcelles après 60 semaines [graines 42 et 2026 ; 0 graine 7], 0 avant. Comme le kickoff compte `marais_etat` dans la nappe, rien n'y descend plus et ils
  durent : tuile E, 26 parcelles sur 176, encore 24 deux ans plus tard [graine 2026] ; sans les compter dans la nappe, 0 à 2 la troisième année. La conception (§6) ne cite que mare, source et rive. **TRANCHÉ le 2026-12-24 (orchestrateur)** : la conception accordée par Nico fait foi, « nappe (mare, source, rive) ». Un marais ne compte dans la nappe que sur une tuile qui a une source (`eco.sources`). Premier pas du 03.
- **Une argile simplement pleine compte déjà en « excès d'eau »** : sa capacité au champ vaut 2,2 à 2,5, `HUM_EXCES` 2,3. 43 à 74 % des parcelles d'argile y sont en moyenne [60 semaines, n=3 graines], contre 4 % au plus avant. Rien recalibré ; à regarder au 03.
- **Paillis** : la formule du kickoff oubliait la nature du paillis (`humidite_w`) ; gardée, la paille retient mieux que le BRF.
- **Ne pèsent plus sur l'eau des tuiles** : vent, ciel clair, canicule, `soil_memory`. `DRAINAGE_PAR_SOL` et ses voisines ne servent plus qu'aux pots.
- Un pot percé verse encore sa perte dans l'échelle 0-3 de la tuile (`world/container.py`), sans passer par les mm.
- `bancs.base.sans_herbivorie` ne coupe plus les morsures (`sim/effects/herbivorie.py` lit les champs en direct) : les bancs qui s'en servent ne sont pas isolés. Déjà vrai avant ce tronçon.

## 03 — fait le 2026-12-24
- **Où lire** : `plant.eau_recue` (0 à 1, part de sa demande reçue dans la semaine ; `None` en pot et avant le premier service). Calcul : `sim/engine/boire.py` (`boire`) ; terre lue et vidée par `lire_eau` et `servir_eau` (`fields/sous_sol/service.py`).
  Table des racines : `racines_etages`, une ligne sourcée par espèce, 53 espèces. `RESSOURCES` n'a plus l'eau : `("microbiome", "n", "p", "k")`. Journal du tick : `eau↓` en mm sur une parcelle.
- **Golden** `99374e6b…` → `5dabf913…`, population `5fc2501c…` → `28f6db08…`, vigueur inchangée : les plantes boivent aux trois étages, et la soif se lit sur l'eau reçue.
- **Restes du 02** :
  1. *Marais* : nappe seulement sur une tuile qui a une source. Parcelles en marais hors tuile de la mare, fin des années 1, 2, 3 : 51 / 21 / 48 avant, 51 / 7 / 41 la nappe corrigée seule, 34 / 0 / 25 avec la soif
     [graine 42] ; 64 / 51 / 41, puis 64 / 3 / 8, puis 52 / 1 / 3 [graine 2026] ; 0 partout [graine 7]. Ce sont des lames d'hiver, plus des marais qui durent.
     *Cuvette creusée à la bêche* dans l'argile, neuf parcelles, un ou quatre coups : **elle se vide chaque été** (aucune semaine avec une lame d'eau sur 14, trois tuiles, deux étés) et se remplit l'hiver (0,2 à 1,0 la première année,
     0 à 0,2 la seconde) [graines 42, 7, 2026]. Avant ce tronçon elle gardait sa lame le deuxième été (11 à 14 semaines sur 14) [graine 2026]. Rien réglé.
  2. *`HYDRAULIQUE`* : milieu vide, fond aux trois dixièmes (`FOND_RESTANT`). Le chêne sensible meurt desséché en semaine 17, le tolérant vit. Attente intacte. Aide neuve `bancs/base.secher_dessous`.
  3. *`HUM_EXCES`* : l'essai gardait 2,3 (`proto_sol.py` importe la constante). Rien changé.
- **EX-9** tenue : haut sous 0,3 en semaine 13 / 14 / 14, le milieu ne passe sous 0,6 qu'en 16 / 17 / 20 ; fond à la fin 0,90 / 0,94 / 0,94 [graines 42, 7, 2026, tuiles hors mare].
- **EX-10** tenue : moitié des racines courtes flétries en semaine 16 / 16 / 18, des arbres en 18 / 19 / 22, soit 2, 3 et 4 semaines d'avance ; consoude jamais / 21 / jamais. **Marge nulle en graine 42** : 2 semaines pour 2 exigées.
- **EX-11** tenue : 82 / 93 / 94 % des herbacées flétries redressées après la pluie. Celles qui restent ont des vaisseaux rompus (`embolie`). **Marge mince en graine 42** : 27 pieds sur 33.
- **EX-5** rejouée, bac réparti sur dix parcelles puis arrosé : +15,7 / +15,7 / +16,8 % d'azote reçu. **EX-7** : 96 / 106 / 88 % des levées en terre libre.
- **EX-8, relevé sans juger** : survie sous l'arbre 66 / 58 / 80 %, en terre libre 98 / 100 / 100 % [30 semaines, une partie par graine].
- **Été sans pluie, contre ce carnet** : haut au quart en 2 à 4 semaines (4 à 5 dans l'essai), milieu à moitié en 7 à 13 (8 à 14), soif des racines courtes en 5 à 7 (5 à 7), des arbres en 7 à 11 (8 à 13).
- **Cinq ans** [`full`, automate éteint, n=3 graines] : les 14 arbres posés vivent tous. Argile gorgée 2 à 18 semaines par an, sable profond 0.
- **Temps de calcul** : boire coûte 4 % du tick [semaine 60, graine 7, n=1 machine]. Mais le tick entier sur cinq ans monte de **+14 / +29 / +28 %** contre `574b93b1` lancé en même temps, **au-delà des 8 % demandés**, parce que le jardin
  porte plus de plantes : 374 contre 350, 326 contre 192, 244 contre 140 à cinq ans. Par plante, le tick coûte +6 / −28 / −27 % [cinquième année].
- **Bancs** : `secheresse_sable` s'ouvre sec aux trois étages et part en semaine 13 (52 départs essayés ; 9, 10, 13, 14, 16, 21 conviennent) ; `acclimatation` tient sans changement en semaine 41.
- **Tests** : neuf `tests/test_soif.py`. Mise en scène changée, raison écrite dans chaque test, attentes intactes : `test_racines_donnent` (le noyer mourait de soif au pied du pommier), `test_parasite` (sec imposé aux trois étages),
  `test_senescence` (un ciel sans averse assoiffait le pommier à 23 ans). `test_sous_sol` ne compare plus que les minéraux à `plant_uptake`.
- **Toutes les suites** lancées : neuf rouges, les mêmes que D199, mêmes messages ; `test_banc_stress_au_bilan` est redevenu vert. Aucun rouge neuf.

### Découvertes du 03
- **Pour le 04 : la tuile de la mare a moins de marais**, 14 / 12 / 16 parcelles à trois ans contre 25 / 23 / 27 avant la soif [graines 42, 7, 2026] : ses plantes boivent. À regarder pour la sphaigne et le rossolis (EX-17).
- **Plus de soif à la mi-juillet que prévu : 1 à 29 %** des plantes selon l'année, 20 / 14 / 7 % en moyenne [cinq ans, graines 42, 7, 2026], pour 2 à 6 % dans l'essai. Surtout des tapis de bambou et de trèfle : 64 bambous sur 96 assoiffés
  [graine 42, an 4]. L'essai portait déjà les freins de ces deux plantes, prévus au sprint de la relève (9 bambous à cinq ans, 97 ici [graine 42]). Lien probable, pas isolé. À remesurer après ce sprint-là.
- **Le bambou envahit** : 97 / 118 / 101 pieds à cinq ans, contre 68 / 13 / 0 au départ du sprint [graines 42, 7, 2026].
- **Le pied d'un arbre adulte se vide** : au ras d'un pommier de 12 ans, le haut tombe à zéro en deux semaines de printemps [banc de test, une tuile]. Un jeune arbre planté à 50 cm y meurt de soif.
- **La cuvette du joueur n'est plus une mare** (ci-dessus). Le carnet dit pourtant « l'eau viendra seule […] et elle restera » (`sim/carnet.py`, l. 377). À trier avec D202.
- **Écart au kickoff** : les parts de racines suivent le profil de la CELLULE où elles sont, pas celui de la tuile du pied : une racine passée sous l'allée n'hérite pas de la roche de chez elle.
- `demande_climatique` ne sert plus au tick (gardée, notée « supplantée ») : le vent et le ciel ne pèsent plus sur ce que boit une plante, seule la semaine de l'année compte.
- `sim/voix_etres.py` (l. 94) dit toujours « soif » d'après `drought_memory`, donc après le port flétri. Pas changé.
- Au F5, le banc `secheresse_sable` ouvre encore en semaine 1, où le basilic meurt de froid (D199) : seul le test part en semaine 13.
- Taille : `cultivees.py` 394 lignes de code, `sauvages.py` 387, `compagnes.py` 323 (une ligne de plus par espèce) : la prochaine espèce demandera de scinder.

## 04 — fait le 2026-12-24
- **Où lire** : `verser(eco, r, c, mm)`, `DOSE_MM` (40) et `part_reserve(eco, r, c)` (eau du haut, 1 = réserve pleine) dans `fields/sous_sol/eau.py`. `verser` rend les mm que rien ne peut plus tenir. `arroser` et la tonne renversée y passent.
- **Golden** `5dabf913…`, population `28f6db08…`, vigueur : inchangés.
- **EX-17** tenue : à 104 semaines, 3 sphaignes sur 3 et 2 rossolis sur 2 vivants, la mare en eau toute l'année [graines 42, 7, 2026]. À cinq ans : 3 / 1 / 4 sphaignes, 2 / 2 / 3 rossolis, la mare n'a jamais été à sec.
  Avant ce tronçon, les trois sphaignes mouraient en semaine 8 à 12, d'**ombre** (saule et aulnes de la berge sud), pas de soif.
- **EX-12** tenue : semaine 20 en sécheresse, tuile O, parcelle (3, 3). Haut 0,03 → 1,00 et 0,31 → 1,00 juste après ; une semaine plus tard, milieu à 0,59 contre 0,37 sans arroser, et 1,07 contre 1,00 [graines 42, 7].
- **EX-9 à EX-11** rejouées, tenues : racines courtes flétries en semaine 15 / 16 / 18, arbres en 17 / 19 / 22 ; redressées 82 / 93 / 96 % [graines 42, 7, 2026]. La marge reste nulle en graine 42 (2 semaines pour 2 exigées).
- **Mare** : `DEBIT_FOND` 0,30 → 1,2. Depuis le 03 les arbres boivent dans la mare et elle était **à sec 9 à 15 semaines par été** [graines 42 et 7 ; 0 en 2026]. Essayés sur 104 semaines : 0,6 et 0,9 la laissaient encore sécher.
  Elle baisse maintenant l'été et se remplit l'hiver ; les marais autour ne changent pas.
- **Automate** : il lit le haut en part de réserve, `RESERVE_BASSE` 0,4 (l'ancien 0,8 valait 0,39 en terre) et `RESERVE_HAUTE` 1,25 (début du manque d'air en terre).

  | `full`, mode libre, deux ans [graines 42 / 7 / 2026] | début du sprint | avant le 04 | après |
  |---|---|---|---|
  | arrosages, an 1 | 9 / 40 / 16 | 204 / 242 / 3 | 131 / 177 / 3 |
  | arrosages, an 2 | 12 / 82 / 10 | 68 / 0 / 2 | 42 / 38 / 0 |
  | plantes cultivées vivantes à la fin | 86 / 66 / 58 | 102 / 147 / 86 | 94 / 150 / 92 |
  | plantes-semaines en soif | non mesuré | 3,5 / 3,4 / 1,8 % | 3,6 / 2,2 / 1,9 % |

  Seuil bas à 0,33 : 92 / 143 / 86 vivantes, 38 / 227 / 3 arrosages en deux ans ; à 0,5 : 110 / 150 / 91 vivantes, 260 / 139 / 6 arrosages [mêmes graines, seuil haut à 1,4]. Gardé 0,4, l'équivalent de l'ancien repère en terre ;
  0,5 reste une piste si Nico trouve l'automate avare. Il ne noie pas : le haut finit à 1,03 en moyenne après son geste. Ses constats « excès d'eau » doublent presque (278 → 526 [graine 42]) :
  210 des 500 plantes-semaines gorgées sont la sphaigne et le rossolis, qui vivent là maintenant ; sur l'argile, 309 → 284.
- **Tests** : `verser` dans `test_eau_etages`, l'automate sur trois terres dans `test_automate_troncon2`. Attentes changées, raison écrite : `test_eau`, `test_tonne`, `simserver/planter.py`, et `test_usure_outils`, **que le kickoff ne citait pas** (l'arrosoir percé se mesurait sur
  l'échelle 0-3 du haut ; en mm il livre bien 16 pour 40). `test_humectation` vert tel quel.
- **Toutes les suites** lancées : neuf rouges, ceux de D199. Aucun rouge neuf restant.

### Découvertes du 04
- **Kickoff incomplet** : il ne donnait que deux réglages du rossolis. Le reste (froid, goût, noyade, `photo_max` de la sphaigne, aulnes au nord, tourbe au sud) vient de `sprints/champs/eau/sprint_eau_du_sol/03_tourbe.md`, validé ENSEMBLE (DEC-11).
  Les arbres et la tourbe du monde `full` ont donc **changé de place** autour de la mare.
- **La berge s'essuie l'été** : 0,5 à 1,5 d'humidité moyenne, contre 2,1 à 2,5 toute l'année au début du sprint ; au plus bas 0,23 [graine 42]. La tourbe y tient. `DEBIT_BERGE` laissé à 0,03 : 0,4 la garde humide mais ajoute des marais (25 à 27 parcelles contre 13 à 19).
- **D202 à relire** : elle dit que la mare ne baisse jamais l'été. C'est faux depuis le 03, à cause des racines, pas de l'air. L'évaporation de l'eau libre, elle, ne suit toujours pas la saison.
- **Des plantes poussent dans l'eau** : 15 / 0 / 10 pieds dans le fond de la mare à cinq ans [graines 42, 7, 2026], espèces non regardées.
- **L'automate arrive tard** : quand il arrose, le haut est déjà à 0,15 de sa réserve en moyenne, pour un seuil à 0,4 [graines 42 et 7]. Au printemps, une semaine suffit à passer de l'un à l'autre.
- **Aucun chemin n'arrose un pot** : `arroser` ne reçoit que la terre d'une tuile (D148 (3), déjà en dette). « Pot : ancienne dose » n'a donc demandé aucun code.
- `sauvages.py` est à 391 lignes de code sur 400 : la prochaine espèce demande de scinder.

## 05 — fait le 2026-12-24
- **Golden** `5dabf913…`, population `28f6db08…`, vigueur : inchangés. Le snapshot d'avant et celui d'après sont identiques, clés neuves et `sol_sec` mis à part [`full` graines 42 et 7 et `pluie_continue`, 60 semaines ; `smoke`, 104].
- **Où lire** : pont **0.6.52**, tout est dit dans l'en-tête de `version.py`. L'eau au pont : `tools/simserver/eau_pont.py`. Le temps imposé : `sim/temps_impose.py`. Le banc : `bancs/deux_terres.py`.
- **Ce que le 06 doit savoir** :
  - snapshot `eau_haut` = `{tuile: grille rows × cols}`, part de la réserve, 2 décimales ; à part 6 ko sur 794, et 4 ms de calcul sur un snapshot de 81 [n=1 machine, graine 42] ;
  - `sol_sec` a **changé d'unité** : `[r, c, part]` sous 0,5 de cette même carte. `TracesSolLayer.cs` naît encore à 0,35, réglé sur l'ancienne humidité : d'ici au 06, la terre craquelle plus souvent à l'écran ;
  - la phrase est `legende.voix_soif_fond`, « la terre est sèche jusqu'au fond » ; le fait est `plants[].soif_fond` (absent = non). « Le fond » = le dernier étage de terre sous chaque racine : sur roche, c'est ce qu'il y a au-dessus d'elle.
    Un fond gorgé n'est pas sec, même si les racines ordinaires n'y prennent rien. En semaine 24 d'un été sans pluie : 6 / 12 / 2 plantes sur 47 / 42 / 63 assoiffées [graines 42, 7, 2026].
- **Temps imposé** : la clé est la semaine AFFICHÉE ; `"12"` agit sur la semaine 11 du moteur, `"1"` sur la 52. `lire_option` fait le décalage une fois, tout le reste compte en semaines du moteur. Mal écrit → `ok: false`.
  `weather_state` garde sa signature : son troisième argument accepte aussi un événement. Le gel descend sous zéro la nuit, sur terre nue, jusqu'à la semaine 9 du moteur au moins ; le jour, l'air reste au-dessus de zéro à partir de la semaine 4.
- **Tests** : neufs `tests/test_temps_impose.py` (34), `tests/bancs/test_deux_terres.py` (13), section 33 de `test_sim_server` (`simserver/eau.py`, 17). Chaque lecteur de la météo débranché à tour de rôle dans une copie : le test le voit [16 essais].
  Attentes changées : `test_gestes_lisibles` (`sol_sec` en part), `test_infobulle_vivant` (une clé de plus à la légende), version dans cinq fichiers.
- **Toutes les suites** lancées : neuf rouges, ceux de D199, mêmes messages. Aucun rouge neuf.

**Exigences jouées par le pont** [graines 42 / 7 / 2026, scripts à moi, hors dépôt]

| | Mesure | Seuil | |
|---|---|---|---|
| EX-3 | relief différent sur 8 tuiles sur 8 ; 12 profils en tout | 6 ; 5 | tenue |
| EX-9 | haut sous 0,3 en semaine 14 / 14 / 15, milieu sous 0,6 en 17 / 18 / 20 ; fond 0,90 / 0,95 / 0,94 | haut d'abord ; > 0,7 | tenue |
| EX-10 | racines courtes en 15 / 16 / 19, arbres en 18 / 20 / 23, consoude jamais / 22 / jamais | 2 semaines d'écart | tenue |
| EX-11 | redressées en une semaine : 27 sur 28 / 22 sur 27 / 36 sur 39 | 80 % | tenue, **juste en graine 7 (81 %)** |
| EX-12 | haut à 1,0 ; milieu 0,56 contre 0,36 / 1,07 contre 1,00 [graines 42, 7] | 0,9 ; plus haut | tenue |
| EX-13 | parcelles gorgées l'été, pire semaine : 0,6 / 2,9 / 0,8 % | 10 % | tenue |
| EX-14 | semaines de sec avant de repasser sous 1 : sable 0, terre 1, argile 1, les trois graines | argile ≥ sable + 1 | **tenue seulement si on compte 0 pour le sable** |
| EX-15 | image : attend le 06 | | non mesurée |
| EX-16 | rives ensemble : 101 % / 106 % du reste [graines 7, 2026, hors mare] ; **tuile par tuile, 80 % (SO, sud) et 84 % (SE, sud) en graine 7**, les autres 92 à 124 %, la mare 60 % (2026) | 90 % | **manquée sur deux tuiles** |
| EX-17 | à 104 semaines : 3 sphaignes, 2 rossolis, la mare en eau, les trois graines | 1 et 1 | tenue |
| EX-18 | printemps, sable / argile : 1,40 / 1,40 / 1,37 ; été, argile / sable : 1,20 / 1,20 / 1,19 | 1,1 | tenue, **avec l'azote du banc au plafond** (voir dessous) |

### Découvertes du 05
- **EX-18 tient à l'azote de départ.** Avec 1,1 partout (l'équilibre d'une terre riche), le sable PERD au printemps : 0,82 / 0,82 / 0,81 fois l'argile. La pluie lui emporte son azote, de 1,1 à 0,33 en dix semaines, et les plantains y ont faim.
  Le kickoff veut que le banc mesure l'eau, pas la nourriture : l'azote y part donc au plafond du champ (3,0). Contre-épreuve : la faim neutralisée partout donne les mêmes sommes. **Mais au jardin, sous une longue pluie, un sable ordinaire ne gagnera pas** : à Nico de dire si UC-9 parle de l'eau seule.
- **EX-14** : le sable est déjà à 0,99 quand la pluie s'arrête, l'argile à 1,27 ; une semaine de sec ramène l'argile à 0,95. L'ordre est bon, l'écart tient à une semaine et à la façon de compter. Rien n'a été tordu.
- **EX-16** : ni le 05 (monde identique) ni la rivière n'y sont pour quelque chose. Au sud de SO et SE, c'est toute la moitié extérieure qui est plus sèche, sur 5 rangs et non 2. Le bord y est plus au soleil (0,71 contre 0,3 à 0,4 en SO) ; cause probable, non démontrée.
  Le 02 mesurait 90 à 96 %, avant que les racines ne boivent (03).
- **Kickoff incomplet** : `vent_pont.wind_block` lit aussi la météo, il n'était pas dans la liste.
- **Le banc `pluie_continue`** force la pluie du tick mais garde le vent et les signes du jeu : sa fenêtre peut annoncer autre chose que sa pluie. Laissé tel quel ; `temps_impose` ferait mieux.
- `serialize.py` est à 383 lignes de code sur 400 : la prochaine clé demande de scinder.

## 06 — fait le 2026-12-24
- **Golden** `5dabf913…`, population `28f6db08…` : inchangés. Pont Python non touché. Build C# sans avertissement.
- **Terre, trois états** : un plot fonce quand `eau_haut` atteint 0,85 et ne s'éclaircit que sous 0,7 ; il craquelle sous 0,45 et cesse au-dessus de 0,5. Seuils et teintes : `visuals/TapisSol.Eau.cs` (`SeuilMouille`, `SeuilRessuye`, `OmbreMouille`, `EclatClair`)
  et `visuals/TracesSolLayer.cs` (`SeuilApparition`). L'état mouillé voyage dans le canal A de `carte_q`, qui était libre : ni texture ni lecture de plus. Un nouveau monde remet les états à zéro.
- **EX-15**, ma mesure (luminosité moyenne, images de la semaine 13 et de la semaine 16) : sol 95,9 contre 111,5, soit **13,9 % plus sombre** [6 zones à l'œil, graine 42]. Cinq zones vont de 14 à 21 % ; la sixième ne donne que 1,8 % : ses deux parcelles n'atteignent
  que 0,81 et 0,84 après la pluie et restent claires. Le toit témoin va dans l'autre sens : la pluie l'éclaircit de 3 %.
- **Été sec** : le craquelé apparaît bien sur une terre nue restée à 0,4, mais à moitié : des plaques claires, peu de fentes noires. Les fentes franches viennent là où les racines ont vidé le haut (sous 0,2).
- **Port flétri** : il part la semaine d'après la pluie. Sur 47 / 42 / 63 plantes flétries en semaine 24, 5 / 7 / 4 le sont encore en semaine 25, toutes avec assez d'eau et des vaisseaux rompus (`embolie`) [graines 42, 7, 2026]. Rien à changer dans la vue.
- **F6** : `eau_haut`, `eau_milieu`, `eau_fond` se suivent juste après les racines, mêmes couleurs, bornes 0 à 1,6. La pastille du signe `secheresse` montre `eau_haut`.
- **Info-bulle** : « la terre est sèche jusqu'au fond » s'ajoute sous une plante qui a `soif_fond`, une fois le signe de la soif appris. Vue à l'image sur le basilic de la tuile O, semaine 21 [graine 42].
- **Regardé à l'image** : ×1 au printemps, en été et en hiver, ×4 vue tournée, ×8. Pas de damier entre parcelles voisines.

### Découvertes du 06
- **Assombrir la terre ne suffisait pas.** Le voile gris de la pluie éclaircit les sombres : avec 28 % d'ombre, le sol mouillé n'était que 4 % plus sombre à l'écran. D'où trois choix que le kickoff ne prévoyait pas : ombre de 45 %, terre claire relevée de 6 %,
  litière fine et flancs qui foncent avec leur terre (à ce moment-là, des brins de litière couvrent plus de la moitié des parcelles). La tourbe part maintenant de la terre mouillée, sinon elle aurait été plus claire qu'elle.
- **Le jardin est sombre tout l'hiver** : 97 à 99 % des parcelles sont mouillées, 72 à 75 % au printemps, 5 à 23 % en été [deux ans, 3 graines]. À juger par Nico.
- **`WorldView.Conteneurs.cs` n'a pas changé** : le pont n'envoie jamais `soif_fond` pour un pot.
- **L'ancien sol (Maj+F11) et les allées** ne foncent pas : le premier sert aux comparaisons, les secondes ne sont pas simulées.
- **Des plantes gardent le signe `secheresse` tout l'hiver** alors qu'elles boivent à leur faim : 16 en semaine 50, 47 en semaine 86 [graine 42]. Le moteur l'envoie dès la moindre embolie (0,01 suffit). Pas regardé à l'écran, pas changé.
- `tools/capture_vm.sh` plante (« Abandon ») si `dotnet` n'est pas dans le PATH, ce qui arrive dans un shell non interactif : `export PATH=$HOME/.dotnet:$PATH` d'abord.
- `WorldView.Snapshot.cs` est à 315 lignes de code (314 avant).

### Ce qui reste des dettes
- **D138 (f)**, craquelé jamais vu : il se voit maintenant **chaque été dans une partie normale**. Premier été : 80 / 81 / 48 % des parcelles, et 72 / 77 / 29 % de celles qui sont nues ; aucune l'hiver [semaines cumulées, graines 42, 7, 2026]. Plus besoin d'un banc aride pour l'observer. Reste l'œil de Nico : est-ce trop ?
- **D44** : sol craquelé et sol assombri par la pluie, faits. Neige au sol et sprites de la faune : pas touchés ici.
- **D108** : mouillé, clair et craquelé, faits. Restent les états qui ne parlent pas d'eau : humus, vie du sol.

## Correction 1 — faite le 2026-12-24 (EX-11, EX-16)
- **Golden** `5dabf913…`, population `28f6db08…`, vigueur 137/137 : inchangés. Pont **0.6.53**. Aucun C# touché. Hors du signe `secheresse`, les snapshots sont identiques au bit près à ceux d'avant
  [`full` graines 42, 7, 2026 et `pluie_continue`, 60 semaines ; `smoke`, 104 ; `peripherie`, 40].
- **Cause d'EX-11** : le signe `secheresse` s'allumait à la moindre trace d'embolie. Les dix plantes restées flétries [graines 42, 7, 2026] buvaient à 95-100 % et regagnaient des sucres, avec 2 à 40 % de vaisseaux rompus.
  Or le bilan (`f_eau`) dit que cela ne coûte rien en terre fraîche. Le signe disait donc « soif » d'une plante qui n'en a pas.
- **Le signe lit maintenant l'eau qui arrive aux feuilles**, `eau_recue × conduction` (`sim/semiologie.secheresse`), avec les seuils déjà en place : le produit même que lit la photosynthèse. Au-delà de quatre vaisseaux perdus
  sur dix, la plante reste flétrie après la pluie. Rien d'autre ne change : ni la soif, ni l'embolie, ni la mort.
- **Écart au kickoff 03**, qui gardait l'embolie « dans le maximum » : la conception (point 10) dit que le flétrissement « part avec la pluie ».

| | graine 42 | graine 7 | graine 2026 |
|---|---|---|---|
| EX-11, redressées deux semaines après, avant | 28 sur 29 | 22 sur 28 | 37 sur 40 |
| EX-11, après | 29 sur 29 | 27 sur 28 | 40 sur 40 |
| EX-10, courtes / arbres / consoude, avant | 15 / 18 / jamais | 16 / 20 / 22 | 19 / 23 / jamais |
| EX-10, après | identique | identique | identique |

  Six autres graines (1, 3, 5, 11, 12, 99) : 89 à 95 % avant, 100 % après ; EX-10 y est identique avant et après.
- **EX-16, option `sans_riviere`** (`true` ou `false`) de `init` : marque les rivières (`fields/peripherie.couper_eau_rivieres`). Deux lecteurs : `tick_berge` (la nappe) et `SousSol.terre_hors` (la berge, 1,3 fois plus humide, où boivent les racines
  qui sortent du jardin). Le reste s'ouvre identique, bloc `ceinture` compris ; une mare creusée sur un autre bord garde son eau. Autre chose qu'un booléen → `ok: false`.
  Eau de chaque rive, avec / sans [an 2, une partie par graine] : NO 95 %, N 99 %, NE 96 % [graine 2026] ; NO 96 %, O 99 %, SO 100 %, S 96 %, SE 95 % [graine 7]. Couper la nappe seule donne la même chose, à 0,002 près.
- **EX-14** ne demande aucun code. Sous 0,7 en moyenne : sable 1 semaine, terre 2, argile 2 [banc `deux_terres`, graines 42, 7, 2026].
- **Tests** : neuf `tests/test_sans_riviere.py` (13) ; trois vérifications de plus dans `test_soif`, qui échouent toutes les trois sur l'ancien code. Version dans cinq fichiers de `tests/simserver/`.
- **Toutes les suites** lancées : neuf rouges, ceux de D199, sorties identiques à celles d'avant. Aucun rouge neuf.

### Découvertes de la correction 1
- **La moitié des plantes flétries à l'écran ne l'étaient pas** : sur deux ans, 1 878 / 1 009 / 1 022 plantes-semaines sur 3 826 / 2 002 / 1 763 buvaient à 95 % ou plus [graines 42, 7, 2026]. Il en reste 100 / 0 / 0, aux vaisseaux vraiment rompus.
  Les plantes flétries tout l'hiver (découverte du 06) venaient de là : 16 / 14 / 12 en semaine 50, plus aucune maintenant.
- **EX-10 ne tiendrait pas en graine 5** : la consoude y flétrit en semaine 16, avant les arbres (19) [graine hors exigence, déjà vrai avant la correction]. Pas regardé plus loin.
- **En pot, le signe garde l'ancienne lecture** : une trace d'embolie y fait encore flétrir. Laissé tel quel, `test_causes_bilan` l'attend ainsi.

## §REPRISE
Les six tronçons et la correction 1 sont faits (correction non commitée). Golden `5dabf913…`, population `28f6db08…`, pont `0.6.53`. Prochain geste : le testeur rejoue EX-11, EX-14 et EX-16 (reformulées, DEC-37 et DEC-38), puis recette (UC-3, UC-4, UC-9).
**Tranché le 2026-12-24 (orchestrateur), rien à demander à Nico** : (a) EX-18, l'azote du banc reste au plafond : le banc compare l'eau, pas la nourriture, c'est la consigne du 05 ; que le sable du jardin s'appauvrisse sous une longue pluie est à regarder à la recette (UC-9).
(b) EX-16 et EX-14 : reformulées depuis par Nico (DEC-37, DEC-38).
