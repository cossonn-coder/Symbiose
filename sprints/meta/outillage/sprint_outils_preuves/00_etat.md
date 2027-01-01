# Sprint OUTILS, LES PREUVES
**Figé le 2027-01-01** avec l'[epic Outils](../epic_outils/00_epic.md). Conception : [`conception_preuves_captures.md`](../../../../docs/meta/outillage/conception_preuves_captures.md). Exigences : EX-3 à EX-9, EX-31, EX-32. Outillage seul : golden `5c8dec87…` et pont intouchés d'un bout à l'autre, rien à essayer en jeu, pas de tronçon vue.

| Tronçon | Quoi | État |
|---|---|---|
| `01_socle_du_testeur.md` | DEC-25 : les tests peuvent lancer nos outils. **Codé AVANT la ligne de base de l'epic** | fait, commité (`ababa2e2`) |
| `02_verdicts.md` | coupure d'essai, conditions, tri par sprint, graine neuve, jeu de départ (EX-3, 4, 5, 31) | fait ; **test d'EX-3 à reprendre** |
| `03_toutes_les_suites.md` | un outil, puis zéro suite rouge (EX-6) | fait |
| `04_bancs_honnetes.md` | bancs qui ne testent pas ce qu'ils disent ; `test_croissance` scindé | fait |
| `05_seconde_reference.md` | le jardin planté (EX-7), `/curator` réparé | fait |
| `06_captures.md` | écran libre, échec bruyant, 16 prises, banc de la pièce, fiche F2 (EX-8, 9, 32) | fait |
| `07_jasmin.md` | le jasmin rejoint l'arbre (D226 a ; EX-6), ajouté le 2027-01-01 avec l'accord de Nico ; seul tronçon qui touche au moteur | fait |

Ordre : tel quel. Le 04 et le 05 supposent le 03.

## Règles communes
- **Interfaces des outils** : elles sont écrites dans `02_exigences.md` de l'epic, « Interfaces des outils ». Le testeur écrit ses tests dessus avant le code : options, clés de sortie et codes ne changent pas. Un vrai empêchement se signale, il ne se contourne pas.
- Codeur : ne rien écrire dans `verif/` de l'epic.
- Un vrai défaut du JEU trouvé en réparant une suite : ne pas le corriger, ne pas adoucir le test. L'écrire ici, « Défauts du jeu trouvés », avec sa mesure ; le chef d'orchestre le dit à Nico et ouvre la dette.
- `test_epaisseur_500ans` ne se lance JAMAIS (Nico).
- Mesures longues : en parallèle, 8 à la fois au plus (16 cœurs, 11 Go de mémoire).

## Hors du sprint
D199 (c), la faune qui dépend de l'ordre des tuiles : défaut du moteur, reste en dette.

## Défauts du jeu trouvés
1. **Réparé au tronçon 07.** **Le jasmin n'arrive pas toujours en haut de son treillis, et ne passe donc pas sur l'arbre voisin** (tronçon 03, `bancs.test_liane_relais`, laissé rouge). Banc `liane_relais`, treillis de 180 cm comme en jeu, pommier de 3,5 m à 50 cm : le jasmin s'arrête à 174 cm dès la semaine 56 environ et n'en bouge plus jusqu'à la fin des 3 ans, bloqué à son plafond de 80 segments, répartis sur une trentaine de pointes [graine 42]. Il passe sur l'arbre en graines 2026, 1, 2, 5, pas en 42, 7, 3, 4 [8 graines, 3 ans]. Le lierre passe sur les 8. Au sprint Houppier ② il montait à 274 cm [graine 42]. Bascule trouvée en rejouant les commits : `58c4c632` (2026-11-19, plante vivante ②, la vitalité vient du bilan). Le relais lui-même marche : avec un treillis de 150 cm, le jasmin passe en semaine 37 [graine 42]. Au choix de Nico : le réparer (plafond de segments, ou pointes basses élaguées d'abord), ou l'accepter et juger le test en part sur plusieurs graines.
2. **Un cerisier de 15 ans meurt d'un coup de gel début avril** (trouvé en passant, aucune suite rouge). Banc `nucleation`, semaine 3, gelée tardive à −9,25 °C : « bourgeons et collet gelés », l'arbre entier meurt et rejette de souche. Graines 1 et 5 sur 15 essayées [graines 1 à 13, 42, 2026 ; arbre posé adulte à l'ouverture du banc]. Un vrai cerisier y perdrait ses fleurs, pas sa vie. Cause non cherchée : peut-être l'arbre posé sans endurcissement d'hiver, donc le banc et non le jeu.

3. **L'ombre seule ne tue pas le poivron, il lui faut une canicule** (tronçon 04, les morsures enfin coupées dans le banc). Banc `plante_vivante`, trois poivrons au pied du mur nord, départ semaine 12, 20 semaines : ils meurent de faim graine 42 (canicule en semaine 16) et 101 (canicule en semaine 14), et vivent encore sur les six autres, 7, 2026, 102 à 105, bilan proche de zéro [graine 7, seule lue] ; aucun n'est mort sans canicule, mais 104 et 105 en ont eu et ont survécu [8 graines, une partie chacune]. Même compte au banc `stress_au_bilan`. Avant la réparation, 3 graines sur 8 : la 104 tenait aux morsures. Le banc et le carnet, eux, promettent une mort d'ombre. Au choix de Nico : l'accepter (un poivron à l'ombre végète), ou revoir le poids de l'ombre.

4. **La lettre qui apprend à tresser l'osier peut ne jamais venir** (tronçon 06, banc de l'atelier). Le courrier tient six lettres ouvertes au plus (`PLAFOND_QUETES_ACTIVES`). En `full`, les six sont prises dès la semaine 24 : bac à compost, cageot de tomates, essaim, kiwi, pots, tournesol. Le tournesol se libère en semaine 30, la lettre du ciel prend la place. De l'osier à l'appentis à partir de la semaine 29, aucune lettre de vannerie en 8 semaines ; trois cueillettes de basilic, qui finissent la lettre des pots, et elle arrive la semaine d'après [graine 42, une partie par cas, sans autre geste]. En attendant, l'établi répond « tu ne sais pas encore tresser l'osier ». Le kiwi n'est pas au catalogue : sa lettre garde une place pour toujours. Au choix de Nico : ne plus compter le kiwi, ou faire passer devant les lettres nées d'un geste du joueur.
5. **La fiche F2 déborde de son cadre** (tronçon 06, vu à l'image) : la liste des gènes sort du fond sombre puis du bas de l'écran [poivron, 1920 × 1080]. Écran de débogage seulement.

## Tronçon 01 : ce qui a été codé
`tools/verif/depot_jetable.py` (neuf), `controle.py`, `garde_testeur.py`, `verdict.py`, `.claude/agents/testeur.md`, gabarit `ex_arrosage.py`. Golden inchangé, `5c8dec87…`.

Écarts au kickoff :
- **Deux commits dans le dépôt jetable, pas un** : la ligne « Départ » doit citer un commit qui existe (`releve_epic.py`, puis `preparer.py` au 02), et un commit ne peut pas contenir sa propre empreinte. Le premier est le jeu de départ, le second l'epic.
- **Rien d'ajouté pour les `.sh`** dans `controle.py` : il ne refusait déjà pas `tools/capture_vm.sh` ni `tools/perf_vm.sh`. Les fichiers `.sh` d'un `verif/` suivent la même règle que les `.py`.
- `tests/ex_a.py` et `verif/ex_a.py` restent refusés : seul le nom nu passe.

À savoir pour la suite :
- Lancé depuis la vraie racine, `verdict.py` vise le vrai jeu : sur un dépôt jetable, lancer sa copie (`cwd` = le dépôt) ou donner `--moteur`. Écrit dans la docstring.
- `depot_jetable` met tous les sprints « à faire », sans « Dépend de ». Pour EX-10, EX-12 et EX-28, le test réécrit `00_epic.md` après coup.
- **Le gabarit `ex_arrosage.py` ne passe plus sur le jeu d'aujourd'hui**, déjà avant ce tronçon (même sortie avec les fichiers de HEAD) : EX-1 et EX-2 échouent, écart d'humidité 0,000 [graines 42 et 7]. Le geste est accepté (« arrosé au pied, la terre boit », 15 de Vigueur) ; la parcelle visée est déjà à 2,21 d'humidité à l'ouverture [graine 42]. Cause non cherchée : terre déjà pleine, ou `humidite` qui ne dit plus l'eau versée. Non corrigé, à trier : le testeur s'en sert d'exemple.

Essais à la main :
```
controle.py   permis : tools/verif/verdict.py · ex_bon.py · tools/capture_vm.sh · tools/perf_vm.sh · import depot_jetable
              refusé : data/code/sim/eau.py · "tools/verif/verdict.py data/code/sim/eau.py" · sim/eau.py · eau.py
                       tests/ex_a.py · data/code/tools/verif/x.py · tools/verif/../../data/code/sim/eau.py · tools/splat/x.py
garde         24 autres cas essayés, identiques avant et après ; seuls changés, en lecture : tools/perf_vm.sh, tools/lib_vm_godot.sh
              toujours refusés : leur écriture, data/code/sim/eau.py, 00_epic.md, 00_etat.md, coupures/, git, grep -r
              permis : python3 -B tools/verif/verdict.py <epic> --sprint S --base
graines       (42, 7) ; avec SYMBIOSE_GRAINE_NEUVE=1234 : (42, 7, 1234) ; avec 7 : (42, 7)
faux epic     contrôle exigences : conforme ; contrôle imports : conforme
epic_outils   contrôle exigences : conforme
verdict.py    faux epic de deux sprints, sortie identique à celle de HEAD : sans option, --sprint sprint_un, --base
| Exigence | Genre | Verdict | Mesure | Graines |
| EX-1 — L'effet est là | nouveauté | passe | effet 1 | 42 |
| EX-2 — Reste vert | non-régression | passe | effet 1 | 42 |
patch de couper_effet() appliqué : EX-1 échoue, effet 0, sortie 1
refus         dossier non vide ; nom de test « ../x.py »
```

## Tronçon 02 : ce qui a été codé
Neufs : `tools/verif/coupure.py`, `tools/verif/preparer.py`, `epic_outils/coupures/EX-3, 4, 5, 31.patch`. Modifiés : `verdict.py`, `controle.py`, `exigences.py` (`dispense`), `garde_testeur.py`, skills `verifier` et `sprint-auto`, `testeur.md`, gabarit `02_exigences.md` (les deux champs facultatifs). Golden inchangé, `5c8dec87…`.

**Test d'EX-3 à reprendre par un testeur.** `verif/ex_verdicts.py`, `ligne(s, ex)` rend la première ligne de la sortie qui cite l'exigence : c'est celle du tableau des verdicts, alors que « accepté / refusé » est dans le tableau `Exigence, Coupure, Raison`, imprimé ensuite. Il échoue donc, 3/5 points, sur un outil qui répond juste. L'interface ne dit pas l'ordre des deux tableaux, le kickoff dit « second ». L'outil n'a pas été plié au test. Sur une copie hors dépôt où ce seul point est corrigé (lire la ligne du bon tableau) : 5/5, et la coupure d'EX-3 est acceptée.

Résultats, vrai `verdict.py --sprint sprint_outils_preuves --graine-neuve 4321 --coupures`, epic réduit à `ex_verdicts.py` [graines 42 et 4321] : EX-4, EX-5, EX-31 passent avec le test tel quel, leurs trois coupures acceptées. Essayés en plus sur dépôt jetable : patch périmé ou absent, test planté, « non observable », aucun verdict sous coupure, dispense avec et sans raison, graine héritée sans l'option (rien n'est refusé), TMPDIR rangé dans un dépôt git. `_empreinte` : copie = original, copie coupée différente.

Ajouts au kickoff :
- Une exigence qui ne passe déjà pas sur le jeu entier a sa coupure refusée (« ne passe pas sur le jeu entier ») : sinon un test toujours rouge serait « accepté ».
- `--coupures` sans `--sprint`, ou avec `--base` : refusé, sortie 2.
- Les colonnes neuves sont à la fin du tableau : `page_epic.py` lit les cinq premières par leur rang.

À savoir :
- Les patches d'EX-3, 4, 5 et 31 visent `verdict.py`, `coupure.py` et `preparer.py` : un tronçon suivant qui touche ces lignes doit les refaire. Les relire avant la vérification du sprint.
- `_empreinte` ne hache que les `.py` : une coupure qui ne toucherait qu'un autre fichier relirait l'ancienne partie. Aucun fichier de données suivi par git n'est lu par le moteur aujourd'hui (relevé au `grep`, non exhaustif).
- Les tests de l'epic Sous-sol, clos, ne disent ni monde ni valeurs forcées : relancés, ils seraient `refusé`.
- `preparer.py` n'a pas pu être joué sur le vrai dépôt, qui a du travail non commité : il le refuse, comme prévu. Sa copie du jeu de départ réel a été essayée seule.
- Chaque essai d'EX-31 laisse un petit dossier `depart_<commit>` dans `/tmp/symbiose_verif`.

## Tronçon 03 : ce qui a été codé
Neuf : `tools/verif/suites.py`. Modifiés, tests seuls : `test_auxiliaires`, `test_infobulle_vivant`, `peripherie/flux`, `diag_morts_field`, et dans `bancs` `test_acces_gestes`, `test_nucleation`, `test_verger_mur` ; skills `refactor` et `audit-projet`. Aucun fichier de `plants/`, `world/`, `fields/`, `sim/`. Golden inchangé, `5c8dec87…`.

`suites.py` sur tout : **229 vertes, 1 rouge (`bancs.test_liane_relais`), 0 muette, 1 écartée, 622 s** [une fois, machine partagée], donc sortie 1. Avant le tronçon, même outil : 223 vertes, 6 rouges, 1 muette, 1 écartée, 1 025 s ; `test_peripherie` y était déjà corrigée, et `test_sim_server` rouge par le seul délai.

| Suite | Cause | Ce qui a changé |
|---|---|---|
| `test_infobulle_vivant` | faux monde sans `seed` ; la liste des clés, elle, était déjà complète | graine ajoutée, 34/34 |
| `test_peripherie` | `mulot`, lisière 0,25, voulu à la zoochorie ⑥ (`69ea8888`) ; c'est un disperseur, pas un ravageur | ajouté à la liste, 72/72 |
| `bancs.test_acces_gestes` | `pierre` (D185 ①) n'ouvre aucun geste ; au catalogue de ce banc sans outils-objets, absente de celui de `full` | ajoutée à l'oracle, 66/66 |
| `bancs.test_nucleation` | graine 42 : 8 dépôts de la forêt sur 9 tombent au dernier automne, la partie finit avant leur printemps | part levée, parmi les grains qui ont eu un printemps, au moins 0,25 ; mesuré 21 sur 42, 0,50 [graines 42, 7, 2026, 1, 2, 3] |
| `bancs.test_verger_mur` | le figuier se féconde lui-même pour 0,15 (gène `autofecondation`, D139 ①b), pollen reçu 0 : ni insecte, ni voisin | 280 figues en `self`, 42 en `insect`, 0 gène à 0 [graine 42] ; les trois sont vérifiés |
| `test_auxiliaires` | compteur mort, et scène morte : les tomates semées le 20 mars mouraient de froid en 3 semaines [graine 42] | voir dessous |
| `bancs.test_liane_relais` | défaut du jeu n° 1 | rien, reste rouge |
| `diag_morts_field` | signature de `weather_state` | suit `pluie_forcee`, tourne en 3 s |

**`test_auxiliaires`, à relire.** Compteur rebranché sur la scène d'origine, le total allait à l'envers : 150 de feuillage perdu côté auxiliaires contre 91 [graine 42, 5 ans, toutes plantes]. Ce n'étaient pas les tomates, mais la friche, deux fois plus fournie de ce côté. J'ai donc changé la scène (semis au 1ᵉʳ juin, succession coupée, six graines, 3 ans au lieu de 30) et la mesure (par semaine de tomate vivante), après avoir vu ces chiffres. Résultat : rapport moyen 0,954, de 0,901 à 0,999 selon la graine. L'effet en jeu est petit, environ 5 % de feuilles sauvées [six graines, 3 ans]. Relu par le chef d'orchestre, le seuil ayant été posé sur les graines du test : sur douze graines neuves (101 à 112), 12 sur 12 dans le bon sens, rapport moyen 0,926 [3 ans].

Effet retiré à la main, en mémoire :
```
nucleation    grains de la forêt jamais levés      → échoue, part 0,00 (6/7)
verger_mur    plus d'autofécondation partielle     → échoue, 0 figue en `insect`
verger_mur    toute fleur noue, pollen ou non      → échoue, 280 figues gène à 0
auxiliaires   rondelle `auxiliaire` muette         → échoue, rapport 1,003 (0,993 à 1,010)
liane_relais  `relais_appui` sans effet            → le lierre reste au treillis, au mur comme à l'arbre : ses deux vérifications échoueraient
```
Essai de l'outil sur un faux dépôt, délai réduit à 3 s : la rouge, la muette (`assert` en commentaire seulement) et la trop longue sont vues, son processus enfant est tué ; une entrée qui vérifie par un module voisin est verte ; `test_epaisseur_500ans` n'est jamais lancé, même nommé.

Écarts au kickoff :
- **`test_sim_server` a 1 200 s, pas 600.** Il passe, 528/528, mais demande 530 s de calcul : à 8 de front il dépassait. Il part en premier. Il grossit à chaque sprint du pont, à scinder un jour.
- `test_nucleation` joue 3 parties à la fois : jusqu'à 10 calculs ensemble pendant ce temps.
- `muette` se juge sur le code, pas sur le texte : un `assert` en commentaire ne compte pas.
- `diag_morts_field` tourne, mais sa courgette témoin meurt broutée en semaine 11 : son climat de labo ne coupe plus les ravageurs. Non corrigé, à trier.

## Tronçon 04 : ce qui a été codé
Rien dans `plants/`, `world/`, `fields/`, `sim/`. Golden inchangé, `5c8dec87…`. Aucune exigence livrée, donc aucun patch ; les quatre patches présents s'appliquent encore. `suites.py` : 230 vertes, 1 rouges, 0 muettes, 1 écartées, 644 s [une fois] ; la rouge est `bancs.test_liane_relais`, défaut n° 1

| Point | Fichiers | Ce qui a changé |
|---|---|---|
| 1. `sans_herbivorie` (D199 e) | `bancs/base.py`, `tests/bancs/test_sans_herbivorie.py` (neuf) | la seconde porte des morsures est fermée sur l'`eco` du banc : `.get(nom)` rend le champ vivant, mais son `at_plot` dit 0. Neuf mâches infestées à 0,6 : protégées, elles étaient toutes mangées avant, aucune morsure maintenant [graines 42, 7, 2026, 8 semaines]. 18/18 |
| 2. `secheresse_sable` (D199 f) | `bancs/__init__.py`, `tests/bancs/test_climatique.py` | départ 13, attente 0 ; vérifié par le pont : basilic vivant et signe `secheresse` aux semaines 13 et 14 [graine de l'oracle ; aussi 42, 7, 2026 à la main] |
| 3. `pluie_continue` (D199 h) | `bancs/climatique.py`, un commentaire de `bancs/__init__.py`, `tests/bancs/test_climatique.py` | `temps_impose` toute l'année ; tick, vent, ciel et annonces contrôlés sur 104 semaines. Avec l'ancien drapeau, le contrôle échoue : vent faux 5, 9 et 10 semaines, ciel 85 à 94 [graines 42, 7, 2026]. Eau du haut à la semaine 12 : 1,1313 et 1,1327, avant comme après [graines 42 et 7, une partie chacune] |
| 4. `_lignees` (D199) | `tests/test_racines_vivantes.py` | à 20 cm (`ALT_BASE`) au lieu de 0,5, l'arrosage (EX-22) reste au creux ; 38/38 |
| 5. `test_moutarde_ble` (D210 d) | `tests/bancs/test_moutarde_ble.py` | EX-29 sur son vrai semis, 100 pourpres de plus ; sucres imprimés sans verdict ; 56/56 |
| 6. `test_croissance` (D97) | `tests/test_croissance.py`, `tests/croissance/` (neuf) | entrée et cinq modules ; 134 vérifications avant, 134 après, sortie identique à la lettre |

**Deux suites ne tenaient que grâce aux morsures** : `test_banc_plante_vivante` et `test_banc_stress_au_bilan`. Le poivron à l'ombre mourait en semaine 19, mordu en cachette ; il meurt en semaine 20, de faim seule [graine 42]. Elles jouent 9 semaines au lieu de 8 et le disent. Ce n'est vrai que sur la graine de la vue : voir « Défauts du jeu trouvés », n° 3. Fichiers du point 1 en plus : ces deux tests, `bancs/plante_vivante.py`, `tests/simserver/tiges.py` et un commentaire de `bancs/__init__.py` (textes seuls).

Les points 1, 2 et 3 touchent `bancs/__init__.py`. Les points 2 et 3 partagent `bancs/__init__.py` et `test_climatique.py` : un seul commit pour 1, 2 et 3, un pour chacun des trois autres.

**Preuve du point 5**, `FAMILLES_SANS_MYCORHIZE` vidé dans une copie : EX-29 échoue sur les trois graines. Pourpres de plus après la moutarde, semis d'EX-29 [une partie par graine] :
```
                 42     7    2026   |  graines neuves 101 à 106
jeu livré      +221  +212  +228   |  +164 +202 +215 +192 +210 +215
effet coupé     +17    +7    +32   |   +7    0   +9    0  +23  +16
```
Le seuil de 100 vient de l'exigence, il n'a pas été réglé ici. « Plus de plantains pourpres » (neuf pieds, serrés) reste vert effet coupé : c'est un contrôle de sens, la preuve est EX-29 et EX-28.

**Point 4, à savoir : le seuil de 5 % en terre arrosée est au bord.** La courte gagne 11 à 12 % de plus sur 42, 7, 2026. Sur huit graines neuves (101 à 108), elle gagne toujours plus, mais deux sont sous les 5 % : 1,046 en 107 et en 108 [une partie chacune]. Au creux, c'était pire : 1,022 en 105, 1,008 en 108, et la profonde gagnait en 107, 0,947. Sur le sable sec, 8 graines neuves sur 8 passent. Seuil laissé tel quel.

À savoir :
- Première idée écartée au point 1 : rendre `at_plot` nul sur le vrai champ. `peindre_presence` le lit aussi, les bêtes disparaissaient de l'écran.
- Dans les dix-huit bancs protégés, les plantes gardent maintenant leurs feuilles : au F5, ils ne ressemblent plus tout à fait à ce qu'ils étaient.
- Commentaires périmés laissés, le tronçon ne touche pas à `sim/` : `sim/weather.py`, `sim/temps_impose.py` et `sim/engine/boucle.py` disent encore que `pluie_continue` pose `pluie_forcee`. Plus aucun banc ne pose ce drapeau ; seul `test_temps_impose` s'en sert.
- La docstring de `bancs/reseaux.py` dit encore de juger EX-29 à neuf plantains et sur les sucres. À aligner.

## Tronçon 05 : ce qui a été codé
Neufs : `tests/test_golden_jardin.py`, `golden_jardin_hash.txt`, `tools/verif/references.py`, `tools/verif/coupures/perchoir_sous_arbre.patch`, `epic_outils/coupures/EX-7.patch`. Modifiés : `coupure.py` (`copie_coupee` sortie de `_couper`, pour que les deux outils s'en servent), `EX-3.patch` refait en conséquence, `CLAUDE.md`, skills `sprint-auto` et `refactor`. Rien dans `plants/`, `world/`, `fields/`, `sim/`. Golden inchangé, `5c8dec87…`.

Seconde référence : **`db4b0294…`** (re-figée au 07, `79a8238d…`), la même dans quatre processus lancés à la main, dont un avec `PYTHONHASHSEED=7`.

| `references.py` | ancienne | neuve |
|---|---|---|
| jeu entier | `5c8dec87…` | `db4b0294…` |
| `--coupe` perchoir sous un arbre | inchangée | `5879b260…` |
| `--coupe` `EX-7.patch` | inchangée | `5c8dec87…`, celle des deux tuiles |

Durée : 34 s [n=1, lancée seule, machine peu chargée], 51 à 71 s [quatre autres lancers, machine partagée].

Vrai `verdict.py --coupures`, epic réduit à deux fichiers de test, copié hors dépôt : EX-7 passe, sa coupure est acceptée ; celles d'EX-4, 5 et 31 aussi, avec `coupure.py` modifié. EX-3 échoue pour la raison déjà connue, son test. `suites.py golden` ramasse la neuve sans réglage, verte ; `suites.py` entier n'a pas été relancé.

**`/curator`, hors dépôt** (`~/.claude/skills/curator/`) : `profile_cost.py` et `ablate.py` traversent les deux passes ; les scripts d'avant sont à côté, `profile_cost.py.avant` et `ablate.py.avant`. Une phrase de son `SKILL.md` corrigée, sans copie. Sur un an [monde golden] : 113 phases au lieu de 43, et 24 phases coupées une à une au lieu de 2.

Écarts au kickoff :
- Le critère « plus de dix phases » était déjà tenu avant, 43. Ce qui clochait : deux d'entre elles étaient les passes, 78 % du temps à elles deux. Elles n'apparaissent plus.
- Référence absente : la neuve plante, l'ancienne la capture toute seule et passe au vert. Voulu, un fichier perdu ne doit pas se refaire en silence.

À savoir :
- `ablate.py` saute toujours sans le dire les phases qui sont des méthodes d'`Engine` : `_prelever`, `_update_physiology`, `_avancer_reseaux`, `_effets_hebdo`, `_tick_butineurs`, `_sortir_champignons` et quatre plus petites. Le kickoff ne les demandait pas. Une ligne dans `_resoudre` suffirait sans doute.
- Son `impact` est un écart relatif : un champ à zéro dans la partie de référence le fait exploser, `tick_thermique` y vaut 8,8 milliards sur `T1.n_alive`. À lire avec l'effet, pas seul. Déjà là avant.
- La neuve passe par le pont, qui peut écrire un dump de tick lent dans `data/code/perf_dumps/` (ignoré par git, plus de 27 000 fichiers déjà là). Un lancer sur deux en a ajouté un [n=2].
- La coupure du perchoir change aussi `sim/caches.py`, qui importe la même constante : les repères du geai disparaissent avec les perchoirs du merle.

## Tronçon 06 : ce qui a été codé
Neuf : `world/WorldView.BancFiche.cs`. Modifiés : `tools/capture_vm.sh`, `lib_vm_godot.sh`, `perf_vm.sh`, `seize_prises.c`, une ligne de `/sprint-auto` §2a, et côté C# des bancs seulement : `WorldView.Capture.cs`, `BancPiece`, `BancPieceReel`, `BancPieceAtelier`, `BancAffuter`, `BancEmmancher`, `BancEntretien`, `BancConstruireReel`. Rien du jeu, aucun shader. Références inchangées, `5c8dec87…` et `db4b0294…`.

`verif/ex_captures.py`, lancé tel quel : EX-8, EX-9 et EX-32 passent [n=1].

| Point | Ce qui a changé |
|---|---|
| 1. Écran | `-displayfd` partout, même avec un numéro imposé : un écran déjà pris est une erreur, plus un faux départ. Verrou `DOSSIER.verrou`, à côté du dossier |
| 2. Échec | code de Godot gardé ; 0 sur toutes les captures saines, 1 quand l'écran est coupé. `-C` et `-Y` quittent avant `-n` images : jugés sur leur verdict, `-Y` exige `OK` |
| 3. `--seize` | préchargé aussi sans l'option ; mêmes images avec, sans et à 16 prises, à l'heure affichée près [`smoke`, 2 images sur 8 comparées] |
| 4. Banc de la pièce | voir dessous |
| 5. `--fiche` | fiche ouverte sur un poivron, ligne lue à l'image : « racines : haut 64 % · milieu 36 % · fond 0 % » |

Écarts au kickoff :
- **Le second `perf_vm.sh` attend son tour au lieu de refuser** : le critère veut que les deux finissent, et deux mesures ensemble se fausseraient.
- Sans mémoire des shaders, une capture dit qu'aucune `--seize` n'a été faite, sans dire « shader changé ». La mémoire de cette machine est posée : `full`, ×0,5, 16 prises, image regardée, terre brune, pas de blanc.
- D199 (g) est bien réglée : `vm_build` passe avec `env -i HOME=$HOME PATH=/usr/bin:/bin`.

**Banc de la pièce : quatre causes, toutes dans le banc, pas une.** Lancé avant le tronçon, l'abri et l'appentis étaient rouges, et l'atelier n'avait pas fini en 570 s.
- Broyeur : depuis la brouette (D153), il est trop lourd à porter. Le refus en mots est maintenant ce que le banc attend ; le broyeur poussé est jugé par `--brouette`.
- Affûter à la souris, `q` 0,03 à 0,08 : la main du banc suivait la montre, or sous 7,5 images par seconde le temps reçu par les mini-jeux est plafonné. Elle suit le temps du jeu (`_tempsBanc`) ; `q` = 1,000, trois bancs ensemble.
- Dérouiller : l'arrosoir ne rouille plus depuis que les outils partent à l'abri (D149). Le banc le laisse dehors pendant le chantier.
- Panier : le banc moyennait la grosseur du brin par la longueur, le moteur par la masse, et son « osier » devenait un fagot trop gros ; plus le courrier plein, défaut du jeu n° 4, contourné en finissant la lettre du basilic.

Résultat, aucun ÉCHEC, sortie 0 [n=1 par pièce] : abri 5 min 4 s, appentis 4 min 45 s, atelier 19 min 22 s. L'atelier est le long : ses mini-jeux se jouent image par image. Avant ses deux derniers correctifs, il avait tourné avec les deux autres ; il est passé au vert lancé à part, avec deux `perf_vm.sh` et une capture à côté, tous finis.

## Tronçon 07 : ce qui a été codé
Modifiés : `plants/species/grimpantes.py` (`Jasmine.max_segments` 80 → 110 et ses commentaires), `tests/golden_jardin_hash.txt`. Rien d'autre : le lierre garde 80, `test_liane_relais` n'a pas une ligne changée. Le défaut n° 1 est réparé.

Jasmin palissé du banc `liane_relais`, au pied du pommier [3 ans, une partie par graine] :
| | 80, avant | 110, maintenant |
|---|---|---|
| passe sur le pommier, graines 42, 7, 3, 4, 2026 | 1 sur 5 | 5 sur 5 |
| passe sur le pommier, graines neuves 101 à 108 | 6 sur 8 | **8 sur 8** |
| semaine du passage, quand il passe | 57 | 57 |
| hauteur à trois ans [13 graines] | 174 à 191 cm | 210 à 302 cm |
| jasmin sans appui, plus haut en trois ans [13 graines] | 127 à 146 cm | 127 à 146 cm |

**Références.** Golden `5c8dec87…` inchangé. Jardin planté re-figé, `db4b0294…` → **`79a8238d…`**. Raison, vérifiée semaine par semaine sur les deux versions : `full` a un jasmin au sud (375, 525), posé sans appui. En semaine 26, il est la seule plante qui diffère (68 segments au lieu de 67) ; en semaine 29 un fraisier voisin suit, puis un autre et une lavande ; 34 plantes sur 139 en semaine 52 [graine 42].

**Coût** d'une semaine de `full`, temps processeur du pont, avant et après avancés tour à tour, machine au calme [156 semaines, une partie par graine] : 682 → 665 ms (42), 804 → 779 (7), 653 → 646 (2026), rapport moyen 0,977. Pas plus cher ; l'écart est du même ordre que le bruit : 0,990 sur 20 semaines où les deux parties sont encore identiques [graine 42].

**Images** [banc `liane_relais`, graine 42, 156 semaines, ×2 et ×4, même cadre, regardées]. Avant : une touffe basse à gauche du tronc, une seule tige fine au-dessus du treillis. Après : le haut du treillis est garni, des rameaux vont au tronc et dans le bas du houppier. Le jasmin près du mur est plus haut et plus touffu en tête. Le jasmin du treillis isolé est un peu plus étalé. Pas de changement de dessin : seules les plantes ont poussé autrement.

À savoir :
- Dans `full`, le jasmin n'a pas d'appui : le joueur ne verra le passage à l'arbre que s'il le palisse près d'un arbre plus haut que le treillis.
- **Outil, défaut du tronçon 06, réparé le 2027-01-02** (`9>&-` à la compilation ; deux captures de suite dans le même dossier, compilation comprise : sortie 0) : après une capture qui compile, le serveur de compilation `dotnet` reste vivant et garde le verrou du dossier de sortie (descripteur 9). Relancer aussitôt `capture_vm.sh` sur le même `-o` est refusé, « pris par une autre capture », alors qu'aucune ne tourne [n=1]. Contourner : un autre `-o`. Réparer : fermer le descripteur 9 pour `dotnet build`, comme c'est fait pour Xvfb et Godot.

`suites.py` entier : **232 vertes, 0 rouge, 0 muette, 1 écartée, sortie 0**, 610 s [une fois]. Les patches de `epic_outils/coupures/` s’appliquent tous.

## §REPRISE
**Sprint clos côté code le 2027-01-02.** `/refactor` : rien au-dessus de 400. Prochain geste : `/verifier`. Le test d'EX-3 reste à reprendre par un testeur.

Tronçon 06 commité (`8da761ea`).

Tronçon 05 codé, à commiter. Ensuite le 06.

Tronçon 04 commité (`ccb471ef`, `f2f528b2`, `0eb3e2f7`, `d7e784ef`).

Tronçon 03 commité (`9f11b801`). EX-6 attendait le jasmin (défaut n° 1), réparé au 07.

Tronçon 02 commité (`9a557c9e`). Le test d'EX-3 reste à reprendre par un testeur.

Tronçon 01 fait et commité (`ababa2e2`). Ligne de base de l'epic faite et conforme (`../epic_outils/verif/verdicts_2027-01-01_base.md`). Kickoffs 02 à 06 relus par le scrummaster le 2027-01-01, corrigés sur le comment seulement.

À savoir, de la ligne de base : deux captures lancées à la même seconde réussissent déjà toutes les deux ; la faute d'EX-8 se voit quand l'une finit avant l'autre (7 images sur 40, sortie 0) [n=1]. Essayer le 06 ainsi.
