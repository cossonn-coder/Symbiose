# Sprint L'AIR QUI SÈCHE — état
Dans l'epic `sprints/champs/sol/epic_sous_sol`, après `sprint_trois_profondeurs`, avant `sprint_nourriture_racines`. Conception : `docs/champs/sol/conception_air_qui_seche.md`.
**Exigences** : EX-46 à EX-50 (`epic_sous_sol/02_exigences.md`) ; EX-9 à EX-18 doivent rester tenues. Ne rien écrire dans `epic_sous_sol/verif/`, ne pas s'en servir.

## Tronçons
| | Kickoff | Golden | État |
|---|---|---|---|
| 01 | `01_la_soif_de_l_air.md` | re-figé (`f82ef1b9…`), annoncé ; population aussi (`db6b2784…`) | fait |
| 02 | `02_l_air_des_racines.md` | re-figé, annoncé | à faire |
| 03 | `03_pont_gestes_et_textes.md` | INCHANGÉ | à faire |
| 04 | `04_vue_godot.md` | INCHANGÉ | à faire |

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
Depuis le 01, en plus : `bancs.test_deux_terres` (12/13), voir ses découvertes.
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

## §REPRISE
01 codé, relu et commité. Rouge neuf de `bancs.test_deux_terres` tranché : le banc garde la nourriture égale, au 03 (point 7) ; il reste rouge d'ici là, le 02 ne s'en occupe pas. Prochain geste : tronçon 02.
