# Sprint L'AIR QUI SÈCHE — état
Dans l'epic `sprints/champs/sol/epic_sous_sol`, après `sprint_trois_profondeurs`, avant `sprint_nourriture_racines`. Conception : `docs/champs/sol/conception_air_qui_seche.md`.
**Exigences** : EX-46 à EX-50 (`epic_sous_sol/02_exigences.md`) ; EX-9 à EX-18 doivent rester tenues. Ne rien écrire dans `epic_sous_sol/verif/`, ne pas s'en servir.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_la_soif_de_l_air.md` | re-figé (`f82ef1b9…`), annoncé ; population aussi (`db6b2784…`) | fait |
| 02 | `02_l_air_des_racines.md` | re-figé (`2ec91ffb…`), annoncé ; population inchangée | fait |
| 03 | `03_pont_gestes_et_textes.md` | INCHANGÉ (`2ec91ffb…`) | fait |
| 04 | `04_vue_godot.md` | INCHANGÉ (`2ec91ffb…`) | fait |

En série. Les empreintes de `test_population` et `test_vigueur` peuvent bouger avec le golden aux 01 et 02 : re-figer avec la raison, et noter les valeurs ici.

## Point de départ
Golden `5dabf913…`, population `28f6db08…`, vigueur 137/137, pont `0.6.53`.

## Lancer et mesurer
- Tests depuis `data/code/` : `python3 -m tests.test_X` ; golden, population : `--capture` pour re-figer. JAMAIS `test_epaisseur_500ans`. Suites en parallèle, `xargs -P 6` ; `test_automate_determinisme` : ses sept fonctions séparément.
- Mesure en jeu : monde `full`, automate éteint, graines 42, 7 et 2026 lancées ensemble en arrière-plan. Charge : `uptime`, jamais `ps aux` ni `pgrep -f`. Un chiffre fragile porte sa limite collée : 12 % [n=2 graines].
- L'essai d'où viennent les réglages : `/tmp/claude-1000/s/101894282272/scratchpad/proto_air/v2/data/code` (`sim/soif_air.py`, `fields/sous_sol/eau.py`, `sim/engine/boire.py`). Un essai, pas un modèle de code : ses `os.environ` et ses imports de fortune ne se recopient pas.

## Relu contre le code le 2026-12-24 (scrummaster), avant le 01
Fichiers, lignes, suites et ordre du tick vérifiés ; les kickoffs sont corrigés. À ne pas perdre :
- **Un pot ne se reconnaît à rien aujourd'hui** : marque à poser dans `make_container` (02). L'essai `v2` lisait les pots sur l'échelle commune ; ici ils gardent la leur.
- **Convertir une seule fois** : `sim/bilan.py` et `gorge` reçoivent déjà la valeur lue par `_update_physiology` (02).
- **`WIND_TRANSPI_COEF` reste**, voulu en juin (D37) ; `sans_abri` ne le touche pas (01, 03).
- **À mesurer et à écrire, sans rien régler** : les plantes de plus de 80 cm boiront 13 à 14 % de plus sur l'année [calcul hors jeu, trente ans, graines 42, 7, 2026] (01) ; sable et terre ordinaire manqueront d'air un peu plus tôt qu'aujourd'hui (02).

## Suites déjà rouges au départ (D199), à ne pas réparer ici
Du 01 au 02, en plus : `bancs.test_deux_terres` (12/13). Vert depuis le 03 (13/13).
`test_infobulle_vivant`, `test_peripherie`, `bancs.test_edaphique` (`carence_npk`), `bancs.test_biotique`, `bancs.test_liane_relais`, `bancs.test_verger_mur`, `bancs.test_bancs_grimpe`, `bancs.test_acces_gestes` (64/65), `bancs.test_nucleation` (6/7).

## 01 — codé le 2026-12-24
- **Où lire** : `sim/soif_air.py`, `soif_de_lair(graine, semaine, t_air, nebulosite)` = mm de la semaine, SANS vent. Le vent s'ajoute sur place par `vent_seche` (`fields/sous_sol/eau.py`), en DEUX endroits : `semaine_tuile` (parcelle par parcelle)
  et `_vent_sur` (`sim/engine/boire.py`). Ce sont les deux lectures que `sans_abri` (03) doit toucher. Sans l'argument `soif`, terre et plantes font le calcul d'avant (`etp`, sans vent).
- **`frein_secheresse` s'applique toujours** dans `boire`, argument ou pas. Ni lui ni le vent n'entrent dans `eau_recue`, sauf là où une cellule se vide : le manque se partage alors au prorata de ce que chacune voulait boire.
- **Normale** : 0,13 à 0,14 s à la première semaine d'une partie [VM, 4 graines, une mesure chacune]. Sur trente ans, soif × 1,001 au vent d'un jardin, × 1,13 à 1,14 en plein vent [hors jeu, graines 42, 7, 2026].
- **Golden** `5dabf913…` → `f82ef1b9…`, population `28f6db08…` → `db6b2784…`, vigueur inchangée (137/137). Eau du monde du golden, moyenne des deux ans, avant / après : haut 0,757 / 0,740 de la réserve, 0,374 / 0,355 l'été ; milieu 0,994 / 0,982 ; fond 1,015 / 1,014.
- **Temps imposé**, soif rapportée à `etp`, printemps puis été : `sec` × 1,16 à 1,21 puis 1,07 à 1,09 ; `pluie` × 0,63 à 0,69 puis 0,56 à 0,58 [hors jeu, vent de jardin, graines 42, 7, 2026].
- **Tick** : aucun écart visible, 713 et 667 ms avant, 602 et 728 après [40 semaines, graine 7, n=2, machine chargée].

### En jeu, avant / après [`full`, 104 semaines, automate éteint, une partie par graine]
« Soif » = signe `secheresse` visible ; part des plantes, toutes semaines confondues.
| | graine 42 | graine 7 | graine 2026 |
|---|---|---|---|
| Eau du haut (part de réserve) | 0,726 / 0,716 | 0,709 / 0,692 | 0,827 / 0,814 |
| Eau du milieu | 0,761 / 0,752 | 0,702 / 0,676 | 0,854 / 0,843 |
| Eau du fond | 0,976 / 0,964 | 1,012 / 0,995 | 0,981 / 0,974 |
| Plantes, en moyenne | 291 / 270 | 265 / 262 | 276 / 261 |
| Plantes, à la fin | 402 / 374 | 429 / 412 | 222 / 195 |
| Soif, toutes | 6,3 / 6,7 % | 3,2 / 4,0 % | 2,2 / 3,1 % |
| Soif, été de l'an 2 | 32,3 / 35,2 % | 14,5 / 17,1 % | 11,7 / 15,0 % |
| Soif, bambou | 12,1 / 10,7 % | 0,6 / 0,9 % | 0,8 / 1,7 % |
| Soif, trèfle | 5,3 / 6,5 % | 3,9 / 4,4 % | 3,8 / 4,8 % |
| **Plus de 80 cm** : soif | 12,4 / 11,5 % | 3,2 / 4,6 % | 1,4 / 2,6 % |
| **Plus de 80 cm** : bu, mm par plante et par semaine | 83,4 / 92,7 | 71,0 / 78,1 | 47,8 / 53,5 |
| Moins de 80 cm : bu, idem | 1,98 / 1,96 | 2,17 / 2,18 | 2,01 / 2,00 |

- **Les plantes de plus de 80 cm boivent 10 à 12 % de plus** [mêmes parties ; les plantes ne sont plus les mêmes après deux ans], un peu moins que les 13 à 14 % calculés hors jeu. Voulu (§2.2), rien réglé.
- **Ordre de la soif** (EX-10, sec imposé, première semaine où la moitié du groupe est flétrie, ma mesure et non celle du testeur) : herbes 15 / 15, 16 / 16, 19 / 18 ; arbres 19 / 18, 20 / 19, 23 / 21 [graines 42, 7, 2026]. L'écart passe de 4 à 3 semaines, il en faut 2.
  Consoude : jamais, 22 / 21, jamais ; après les arbres. EX-9 : haut sous 0,3 trois à cinq semaines avant le milieu sous 0,6, fond à 0,88 au moins [mêmes graines].

### Découvertes du 01
- **UN ROUGE NEUF, à trancher : `bancs.test_deux_terres`, 12/13**, « jamais la nourriture ne freine ». Au banc, treize semaines de pluie imposée : l'air gris boit un tiers de moins, plus d'eau descend, elle emporte plus d'azote. Le sable, parti du plafond (3,0),
  finit le printemps à 0,29-0,34 au lieu de 0,72-0,73 ; ses plantains sont nourris à 0,70-0,76 au pire, freinés de la semaine 9 ou 10 à la fin [graines 42, 7, 2026]. La terre ordinaire est touchée aussi, l'argile non. **L'essai `v2` faisait pareil** : personne ne l'avait relevé.
  Le seuil d'EX-18 tient encore (printemps, sable / argile 1,29, 1,48, 1,27 ; été, argile / sable 2,35, 2,73, 2,18 [mêmes graines]), mais plus « à nourriture égale » : une part de l'écart d'été vient sans doute de l'azote (non séparé de l'eau). Rien déplacé, ni test ni banc.
  Deux sorties : remettre l'azote au plafond chaque semaine dans le banc, ou attendre `sprint_nourriture_racines`, qui refait l'azote sur trois étages.
- **Au jardin, l'azote ne bouge pas** : sable 0,378 / 0,377, 0,317 / 0,322, 0,321 / 0,318, terre et argile à 0,005 près [104 semaines, graines 42, 7, 2026]. Seule une longue pluie imposée le montre.
- **Écart au kickoff** : `test_vent` n'a que la mesure du vent (299 lignes de code) ; canicule, ciel couvert, plantes, frein et normale sont dans `tests/test_soif_air.py`, neuf. Tout dans `test_vent` le portait à 360. Câble coupé exprès : la suite tombe.
- **Toutes les suites** lancées, avant et après côte à côte : les rouges de D199, mêmes messages, plus `test_deux_terres`. `bancs.test_nucleation` passe (7/7 au lieu de 6/7) [une graine, à ne pas tenir pour réparé].

## 02 — codé le 2026-12-24
- **Où lire** : `eau_et_air(h, cc)` (`fields/sous_sol/eau.py`), la formule ; `EcoFields.eau_et_air(r, c)` (`hydrologie.py`), qui choisit entre tuile et pot ; `manque_air(eau, t_air)` (`sim/engine/racines.py`), le froid. Un pot est marqué `en_pot`, posé par `make_container` seul.
  Trois lecteurs convertis, pas un de plus : `facteurs_sol`, la terre hors tuile, `_update_physiology` (une lecture pour la mémoire et le bilan). Les consignes tenaient toutes contre le code.
- **Golden** `f82ef1b9…` → `2ec91ffb…`, population inchangée (`db6b2784…`), vigueur inchangée (137/137). La dérive est sur la tuile d'argile seule, à partir de la semaine 33 : ses plantes prennent plus de minéraux et ne perdent plus de racines (0,09 à 0,13 perdues à la fin, 0 maintenant) [5 plantes]. La tuile de terre ordinaire n'a pas une plante de changée.
- **Tick** : aucun écart visible, 646 et 624 ms avant, 686 et 619 après [40 semaines, graine 7, n=2].

### En jeu, avant / après [`full`, automate éteint, une partie par graine, tuile de la mare à part]
« Étouffe » = signe `asphyxie` ; part des plantes, toutes semaines confondues. Avant = après le 01.
| | graine 42 | graine 7 | graine 2026 |
|---|---|---|---|
| **Ans 2 et 3** : argile | 32,7 / 0 % | 9,7 / 0 % | 22,0 / 0 % |
| … herbes d'argile, bambou à part [4 à 10 plantes] | 56 / 0 % | 30 / 0 % | 70 / 0 % |
| … terre ordinaire | 0 / 0 % | 0,1 / 0 % | 16,3 / 0 % |
| … sable [5 à 17 plantes] | 0 / 0 % | 0 / 0 % | 0 / 0 % |
| … plantes, en moyenne | 374 / 366 | 423 / 420 | 295 / 286 |
| **Pluie imposée 11 à 26**, semaine 26 : argile | 26 / 18 % | 56 / 32 % | 54 / 20 % |
| … terre ordinaire | 2 / 1 % | 27 / 22 % | 16 / 15 % |
| … sable [6 ou 7 plantes] | 0 / 0 % | 0 / 0 % | 0 / 0 % |
| Tuile de la mare, trois ans [12 à 58 plantes] | 35 / 15 % | 35 / 20 % | 43 / 21 % |

- Sous la pluie imposée, l'essai est retrouvé au point près (argile 18, 32, 20 %, terre 1, 22, 15 %).
- **Qui fait quoi** : l'échelle seule, froid coupé, laisse 18, 3 et 11 % sur l'argile et 0, 0,2 et 17 % sur la terre [ans 2 et 3, graines 42, 7, 2026]. L'excès y commence bien un peu plus tôt, comme annoncé (16,3 → 17,4 % en graine 2026) ; c'est le froid qui ramène tout à 0 : dans une partie ordinaire, le manque d'air venait surtout des semaines froides.

### Découvertes du 02
- **À DIRE À NICO : hors de la mare, le signe `asphyxie` ne se montre plus du tout dans une partie ordinaire**, ni en argile ni en terre, dès la première année [trois ans, graines 42, 7, 2026, automate éteint]. Avant, il touchait 12 à 33 % des plantes d'argile [mêmes parties, trois ans]. EX-48 le demande, mais « trop d'eau étouffe » ne s'apprend plus qu'à la mare ou sous une très longue pluie.
  Trop arroser ne le montre guère non plus, avant comme après : un arrosoir par parcelle et par semaine, tout l'été, donne 0 ou 1 plante d'argile qui étouffe, contre 1 à 4 avant [semaine 26, 36 à 55 plantes par graine]. Rien réglé.
- **`test_eau` partie 5** : « la santé baisse » était vrai pour une mauvaise raison, une tomate juste semée perd 0,09 la première semaine, noyée ou non. Le test impose 20 °C et regarde les racines perdues, contre une jumelle en terre fraîche. Aucun seuil déplacé. Parties 4 et 6 : relues, inchangées.
- **Kozlowski 1997 reste « à relire »** : l'article existe (Tree Physiology 17, p. 490), son texte est payant et n'a pas été lu. Qu'un arbre au repos supporte mieux l'eau est dit ailleurs (service de vulgarisation de l'université du Wisconsin, « Effects of flooding on woody landscape plants ») ; « deux à trois fois moins tous les dix degrés » n'a pas de source lue.
- **Toutes les suites** lancées, avant et après côte à côte : les mêmes rouges, mêmes messages (D199 et `test_deux_terres`, 12/13). `bancs.test_nucleation` passe encore. Test neuf : `tests/test_air_racines.py`, 26/26.

## 03 — codé le 2026-12-25 (un premier codeur s'est figé, un second a relu, complété et mesuré)
- **Golden** `2ec91ffb…`, population `db6b2784…`, vigueur 137/137 : inchangés. Pont `0.6.54`.
- **Où lire** : `GENRES` (`sim/temps_impose.py`) ; `game_state["sans_abri"]`, lu par `passe_milieu` (la terre, argument `vent_partout`) et par `prelevement` (les plantes, argument `sans_abri` de `boire`) ; `eau_en_trop` et `ressuyer` (`fields/sous_sol/eau.py`) ; `drainage_en_mots` (`tools/simserver/mots.py`) ;
  `game_state["richesse_tenue"]`, posé par le banc `deux_terres` seul, lu par `tick_semaine` seul.
- **Tests neufs** : `tests/test_sans_abri.py` (11/11), section 34 du pont (`tests/simserver/air.py`), les six genres dans `test_temps_impose` (67/67). Douze câbles coupés exprès dans une copie : les suites tombent à chaque fois. Le premier jet laissait passer l'option débranchée de la TERRE, les plantes suffisaient à la sécher : ajouté le même jardin sans une plante.
- **Toutes les suites** lancées, avant et après côte à côte (`test_sim_server` section par section, 32 sur 32) : les rouges de D199, mêmes messages ; `test_deux_terres` revenu au vert, aucune vérification touchée. `bancs.test_nucleation` passe avant comme après.
- **Tick** : aucun écart visible, 676 et 652 ms avant, 695 et 624 après [médiane de 20 semaines, graine 7, n=2].

### Mesures
| | graine 42 | graine 7 | graine 2026 |
|---|---|---|---|
| EX-46, eau perdue, canicule / beau temps (≥ 1,10) | 1,17 | 1,17 | 1,20 |
| … part de réserve perdue : beau, canicule, sec | 0,55, 0,64, 0,72 | 0,51, 0,60, 0,69 | 0,44, 0,53, 0,64 |
| EX-47, eau qui reste à l'abri / sans abri (≥ 1,10) | 1,28 | 1,28 | 1,28 |
| **EX-18**, printemps, sable / argile, avant → après (≥ 1,1) | 1,25 → 1,55 | 1,40 → 1,64 | 1,24 → 1,43 |
| **EX-18**, été, argile / sable, avant → après (≥ 1,1) | 2,35 → 1,35 | 2,73 → 1,65 | 2,17 → 1,47 |
| Banc, azote du sable au plus bas, avant → après | 0,15 → 2,30 | 0,17 → 2,30 | 0,18 → 2,30 |

[ma mesure, pas celle du testeur ; une partie par graine ; EX-46 et 47 : `full`, hors mare]

- **EX-50, juste après** : 1,00 en haut et au milieu, sur les 13 parcelles drainées de chaque graine [42, 7, 2026]. **Une semaine après** : voir ci-dessous.

### Écarts au kickoff
- **« De l'eau en trop » commence à 1 mm** (`_EGOUTTAGE_MM`), pas à zéro : la terre s'égoutte par moitiés, il en traîne toujours une trace et le joueur aurait lu « l'air revient » pour rien. Le geste, lui, vide tout. Gros trous d'une argile, haut et milieu : 26 mm.
- **Cinq tests portaient le numéro du pont en dur**, pas deux : `conteneurs`, `emission` et `voix` aussi.
- La fiche de `deriver` dit que l'abaisser encore « n'y ajoute **presque** rien » : un lit plus creux tire un peu plus vite l'eau en trop. Mesuré sous sept semaines de pluie, un geste de plus sur une rivière déjà en creux : 0,02 à 0,08 de réserve en moins sur la parcelle la plus touchée, 0,002 à 0,012 en moyenne [graines 7 et 2026 ; la 42 n'a pas de rivière]. Le message du kickoff tient.

### Textes relus (point 6)
Corrigés : `drainer` (niveau 2), `deriver` (trois niveaux), son carnet (deux phrases), le signe `asphyxie` (niveau 2 : la même terre gorgée se supporte l'hiver). Relus et justes : anémomètre, paillage, ombrière, arrosage, concepts `eau` et `météo`, voix des plantes, quêtes, pages.
Laissé : « ce qui se gorge ici manque en aval » (`endiguer`, carnet, terrassement) ; le jeu ne calcule pas l'aval, la phrase ne contredit rien.

### Découvertes du 03
- **EX-50 passe ou non SELON LA PARCELLE CHOISIE, à dire au testeur.** Une semaine après, 56, 37 et 56 % des parcelles d'argile drainées sont au moins 0,05 plus basses que sans le geste [32, 52 et 55 parcelles, graines 42, 7, 2026]. Les plus gorgées (1,27 et plus) : 0,09 à 0,17 [4 par graine]. Une argile rend seule la moitié de son excès dans la semaine : une parcelle à 1,05 ne peut pas faire mieux que 0,03.
  Au bord d'une rivière en creux l'écart tombe à zéro, la rive se ressuie seule. Rien réglé, aucun seuil touché.
- **Une bonne part de l'écart d'été d'EX-18 venait de l'azote** : à nourriture égale il passe de 2,17 à 2,73 à 1,35 à 1,65 [graines 42, 7, 2026]. L'eau seule suffit encore, des deux côtés.
- **Banc `gestes_lisibles`** : sa parcelle « détrempée » est à 1,0 d'humidité, ce qui, depuis les trois profondeurs, fait une terre à moitié sèche. `drainer` y répond maintenant « la terre n'avait pas d'eau en trop », la bonne réponse, mais le banc ne montre plus le geste utile. Un chiffre à changer (`eco.humidite.set(*DETREMPE, …)`), hors de ce tronçon : à trier avant la recette.
- **Pour le 04** : le commentaire de `drainer` dans `world/WorldView.Actions.cs` (l. 59) ne cite que la flaque et le marais.
- **Ce que le joueur ne lit plus** : « drainé : le sol s'assèche » (faux, rien ne séchait) et la promesse que dériver assèche les premiers rangs (faux depuis DEC-11). Aucun geste ni effet retiré.

## 04 — codé le 2026-12-25
- **Golden** `2ec91ffb…` inchangé. `dotnet build` vert, aucun avertissement, avant comme après.
- **Touché** : la pastille d'`asphyxie` (`world/WorldView.InfoBulle.cs`), lue à l'image, `2f6fd0`, le bleu d'`eau_haut` ; le commentaire de `drainer` (`world/WorldView.Actions.cs`) ; la parcelle gorgée du banc `gestes_lisibles`, haut et milieu à leur plafond : `drainer` y répond « l'eau en trop s'en va, l'air revient ».
- **Suites** : `test_gestes_lisibles` 37/37, l'oracle du banc (`bancs.test_gestes_lisibles`) 26/26, `test_automate_visible`, `bancs.test_deux_terres` 13/13, `test_eau`, `test_eau_etages`, `test_air_racines`, `test_sans_abri` : vertes, aucune vérification touchée. Pas toutes les suites : le moteur n'a pas changé.
- **Messages de `drainer` et `deriver`** : entiers, sur une ligne. Le plus long s'arrête à 1 660 pixels sur 1 904 [Vigueur à trois chiffres, « affamé, rouillé, reposé »].

### Captures (`captures/`), regardées une à une
| Fichier | Ce qu'on y voit | Défauts |
|---|---|---|
| `argile_semaine_60_x8` | tuile E, graine 42 : terre brune, flaques, info-bulle technique d'une achillée | aucune ligne `asphyxie` (EX-48 le veut) ; texte sans fond, peu lisible ; le curseur cache un mot |
| `pastille_etouffe_mare_x8` | un rossolis de la mare, ligne `asphyxie`, carré bleu | la pastille fait 4 pixels |
| `f6_vent_automne_13`, `f6_eau_haut_automne_13` | tuile S : calme et mouillé devant la maison, venté et sec sur les bords | la maison cache une partie du jardin |
| `canicule_avant`, `canicule_apres` | graine 2, étés 10 et 11 : la terre passe de sombre à claire, craquelée par endroits | rien ne dit que c'est la canicule |
| `drainer_argile_f6_hiver` | la parcelle drainée, grise au milieu du bleu, et la phrase | sans F6, le sol ne change pas |
| `deriver_riviere_en_creux` | graine 7 : le canal et ses fascines, la phrase entière | « deriver » sans accent |

Les deux captures de gestes au monde `full` viennent d'une copie du dépôt où les outils sont donnés d'office et « creuser » déjà fait ; le reste est identique.

### Découvertes du 04
- **Le vent et l'eau se comparent en F6, mais pas en été.** Quatre appuis de `vent` à `eau_haut`, 59 pour revenir (le cycle n'avance que dans un sens, 63 cartes). Automne 13, graine 42, tuile S, terre claire : 0,81 de réserve à l'abri (0,69 sans abri), 0,50 en plein vent.
  L'été, la terre nue est au plancher de l'air (`AIR_PLANCHER`, 0,40) ou dessous : le vent n'y change plus rien [0,30 à 0,43 à l'abri, 0,34 à 0,41 au vent, semaines d'été sans averse, graines 42, 7, 2026]. Là où il y a des plantes, l'abri est même souvent plus SEC, elles y boivent [graine 42].
- **La canicule du jeu ne se distingue pas d'un beau temps à l'œil** : 51 % de la tuile S craquelle, 45 % si la même semaine est au beau, 0,43 contre 0,47 de réserve [graine 2, une partie]. EX-46 se mesure sur une canicule imposée, plus forte que celles du jeu. Rien réglé.
- **Drainer l'hiver ne dure pas** : une semaine sèche plus tard, 1,00 à 1,03 contre 1,07 à 1,08 sans le geste ; après la première pluie, 0,01 à 0,02 d'écart [graine 42, 3 parcelles, drainées en semaine 50].
- **« La flaque s'écoule, le marais recule » se lit sans marais**, dès qu'un fond d'eau traîne : 21 à 40 % des parcelles d'argile à drainer, de la semaine 27 à la 62 [graines 42, 7, 2026]. La phrase neuve se lit sur les autres. À trier.
- **Anciens, vus au passage, pas touchés** : le pont écrit les verbes bruts, sans accent (« deriver au bord sud », « pas l'outil sur toi (beche) »), et l'horloge « ete ».

## §REPRISE
Les quatre tronçons sont commités. Le sprint est fini côté code : reste la vérification du testeur (EX-46 à EX-50, EX-9 à EX-18), puis `sprint_nourriture_racines`. À trier avant la recette : les découvertes du 04.
