# 04 — Le pont et les bancs (golden INCHANGÉ)
**But** : tout ce qu'observent EX-8 et EX-19 à EX-22 existe dans le pont. Le testeur ne lit que lui : les noms sont ceux de `epic_sous_sol/verif/` (`ex_racines.py`, `ex_beche.py`, `ex_champignons.py`), au caractère près.
## Le pont (`data/code/tools/simserver/`), version suivante
`version.py` porte l'en-tête (`0.6.54` aujourd'hui) ; la citent en dur, dans `tests/simserver/` : `emission.py`, `delta.py`, `voix.py`, `structures.py`, `conteneurs.py`.
| Clé | Contenu | Où |
|---|---|---|
| `fields` → `n_milieu`, `n_fond`, et de même `p_`, `k_` | l'état du 01, même unité que `n`, `p`, `k` | fichier neuf `mineraux_pont.py` (patron `eau_pont.py`) ; deux branchements dans `cmd_fields` (`commands.py` l. 500 et 520) |
| `plants[].racines_etages` | trois parts, somme 1 : l'espèce, le gène et l'adaptation ensemble | `racines_pont.marquer_racines`, donc rien dans `serialize.py` |
| `plants[].genes` → `profondeur_racines` | arrive seul, avec les autres gènes | libellé et groupe « sol » dans `genes_pont.py` (l. 63 et 76) |
| la cause du pourpre, sur la plante, et ses phrases dans `legende` | froid ou pauvre, absente si le signe est absent ; noms libres, patron `soif_fond` et `voix_soif_fond` | à côté de `eau_pont.marquer_eau`, et `maitrise_cmds.py` l. 113. **Le 05 en a besoin** |

`serialize.py` est à 383 lignes de code sur 400 : n'y mettre au plus qu'un appel.
## Les bancs (`data/code/bancs/racines.py`, neuf), chacun avec la graine de monde, sans herbes sauvages
**Nourriture : celle du jardin.** Un banc ne force que ce qu'il étudie ; tout le reste garde la valeur d'ouverture de sa terre (tableau de `00_etat.md`), sans `n=`, `p=` ni `k=` au plafond, et sans `richesse_tenue`, réservée à `deux_terres`. Tout écart s'écrit dans le docstring, avec la valeur du jardin en face.
À inscrire dans `bancs/__init__.py` : `BANCS`, `BANC_POST_INIT` (`feral_off`), `BANC_WARMUP` 0, `BANC_WEEK_DEPART`. Réutiliser `_installee` (`bancs/sous_sol.py`) et `ouvrir_haut`, patron `deux_terres.py`. Plantains déjà là à l'ouverture, jamais des graines.
- **`lignees_racines`** : deux lignées de plantain, profondeur basse et haute (0,7 et 1,3, celles de l'essai), sur sable sec et en terre arrosée ; ouvert semaine 1. Une tuile au moins de sol `sable` ; autant de pieds de chaque lignée sur chaque tuile, à des places
  équivalentes. Le test lit le gène au premier snapshot, joue 26 semaines et impose l'été (semaines 14 à 26), sec puis pluvieux ; le printemps suit le climat.
- **`phosphore`** : plantains en terre riche et en terre pauvre en phosphore, ouvert semaine 1. Le test reconnaît les deux terres au champ `p` du haut, à l'ouverture. **Terre sortie d'hiver** : `temperature_sol=0.0`, comme le jardin en mars ; à 11 °C, l'ouverture
  ordinaire, le pourpre ne vient pas (tableau du 02). « Riche » = le haut à l'équilibre, 0,8, pas au plafond. Au 02, la preuve a pu demander un milieu et un fond pauvres : les reprendre.
- **`arrosages`** : deux carrés de plantain en mai (semaine 7), sans pluie ; les deux arrosages se font par le geste du pont. C'est le TEST qui impose le sec et qui arrose, chaque plante, 20 semaines. Il trie les plantes par `(tile, x_cm, y_cm)` et coupe la liste en
  deux : deux carrés égaux, l'un à l'ouest de l'autre ou sur deux tuiles, un plantain par parcelle. Pas d'arrosoir-objet dans ce banc : sans lui, l'eau versée est illimitée (`sim/eau_arrosoir.py`).
- **Trois graines, ou une seule mesure ?** (tri du sprint 2) Au banc `deux_terres`, les trois graines donnent la même courbe d'eau (EX-14) : cela vaut une mesure. Dire pour chaque banc neuf ce que la graine y change (EX-19, EX-20, EX-22) ;
  si c'est rien, écrire `[une seule mesure]` à côté du chiffre.
- `bancs/base.sans_herbivorie` ne coupe plus les morsures (D199) : ne pas compter dessus pour isoler un banc.
## EX-8, au banc `pied_arbre` (sprint 1)
Il tient 30 semaines, le vérifier de nouveau.
- **EX-8 va dans le bon sens** : 70, 46 et 68 % de survie sous l'arbre contre 98, 98 et 100 % en terre libre [30 semaines, graines 42, 7, 2026, 1 partie chacune, relevé du 2026-12-25 après « l'air qui sèche » ; c'était 66, 58 et 80 % contre 98, 100 et 100 % avant].
  C'est l'eau qui fait l'écart : 0,30 à 0,50 de l'eau demandée sous l'arbre en semaine 26, contre 0,65 à 0,83 en terre libre. La nourriture va à l'envers : l'azote reçu tombe à 0,17 à 0,44 en terre libre, où les plantains se serrent, et reste à 0,48 à 0,67 sous l'arbre [semaine 31, mêmes parties].
  Au ras d'un pommier de 12 ans, le haut tombe à zéro en deux semaines de printemps [banc de test, une tuile]. La nourriture peut encore déplacer ces chiffres ; plancher d'EX-8 : 25 %.
- **Avant l'eau neuve elle partait à l'envers** (tri du sprint 1, 2026-12-24) : 100 % de survie sous l'arbre contre 63, 34 et 67 % en terre libre [graines 42, 7, 2026, 1 partie chacune].
  - Ce n'est PAS la grêle, comme le dit le carnet du sprint 1 : sans elle, encore 100 % contre 65, 42 et 67 % [mêmes graines]. La couronne n'en protège pas ; `sim/weather.patch_local` frappe un coin de la tuile, tombé côté terre libre.
  - Cause probable, l'eau d'abord : en semaine 25, humidité 0,21, 0,18 et 0,32 en terre libre contre 0,56, 0,43 et 0,77 sous l'arbre [mêmes parties]. Le phosphore reçu y est aussi plus bas, 0,17, 0,17 et 0,14 contre 0,64, 0,28 et 0,55 :
    l'arbre en prend peu (`BESOIN`, stade 0 : N 0,01, P 0,02, K 0,01).
  - L'essai à trois profondeurs allait dans le bon sens : 79, 43 et 58 % sous l'arbre contre 100 % [mêmes graines, une saison, copie du moteur, autre banc].
- À relever ici : survie, eau et nourriture reçues, de chaque côté, au banc puis dans `full` (tableau plus bas). Encore à l'envers : le dire dans `00_etat.md` et s'arrêter, la question va à Nico. Ne déplacer ni le banc ni le seuil.
## Les cinq exigences avec les valeurs du JARDIN
Un banc peut réussir là où le jardin échoue (audit, EX-18). Pour chacune, une seconde mesure dans le monde `full`, automate éteint, graines 42, 7, 2026, par un script de mesure et non par un banc de plus. Elle ne juge pas l'exigence : elle dit à Nico ce qu'il verra. Contraire au banc : en tête de `00_etat.md`.
| Exigence | Dans `full` | Ce qu'on compare |
|---|---|---|
| EX-8 | 60 graines de plantain autour du pommier de la tuile S, 60 au large sur la même tuile (`grains_en_attente`, comme `post_init_pied_arbre`), de l'ouverture (semaine 10) à la semaine 31 | part des levées vivantes ; eau et nourriture reçues |
| EX-19 | neuf plantains de chaque lignée (0,7 et 1,3) sur une tuile de sable (NE ou SO) et sur la terre franche (S), de la semaine 10 à la 26, ciel du jardin ; puis avec l'été imposé, sec, puis pluvieux | survie, somme de `bilan`, nourriture reçue |
| EX-20 | rien à planter : toutes les plantes en feuilles, deux ans (relevé du 02, refait par le pont) | part qui porte `pourpre`, par saison et par cause |
| EX-21 | l'exigence se joue déjà dans `full`, à l'ouverture. La refaire en semaine 10 de l'an 2, quand les étages ne sont plus à leur valeur de départ | eau et azote du milieu et du fond, écart < 0,001 |
| EX-22 | deux carrés de plantain sur la tuile S, l'été de l'an 1, même eau versée, ciel du jardin | parts de racines au milieu et au fond |

## Preuve
Golden inchangé, `test_sim_server` vert, un test par banc (un fichier par banc : ils tournent en parallèle). Jouer les cinq exigences par le pont, chiffres dans `00_etat.md`. Rejouer aussi EX-5, EX-7, EX-10, EX-11 et EX-18 : la nourriture a pu les déplacer.
- **EX-11** a repris de la marge : 23 sur 23, 27 sur 28, 36 sur 36 [verdict du 2026-12-25, graines 42, 7, 2026].
- **EX-18, deux mesures.** Au banc, nourriture tenue sur les trois étages (01) : c'est l'exigence ; 1,69, 1,81 et 1,53 au printemps, 1,31, 1,56 et 1,41 l'été [verdict du 2026-12-25, graines 42, 7, 2026].
  Puis **avec la nourriture du jardin** (DEC-40), à écrire dans `00_etat.md` pour la recette : même banc, sans `richesse_tenue`, N, P et K à 0,6 sur sable, 1,0 sur terre, 1,2 sur argile, milieu et fond à leur part de départ ; et une seconde fois avec aussi l'acidité (5,7, 6,8, 7,0) et la vie du sol (0,2, 0,3, 0,3) du jardin.
  Aujourd'hui, sans étages : sable / argile au printemps 0,34, 0,39 et 0,36, argile / sable l'été 5,7, 11,7 et 6,1 ; avec l'acidité et la vie du sol, 0,51, 0,57 et 0,51, puis 3,0, 4,3 et 3,2 [graines 42, 7, 2026, une partie chacune]. Le 0,51 de l'audit, sans l'acidité, date d'avant l'air qui sèche.
  Le lessivage garde maintenant l'azote au milieu : le sable devrait y gagner. Il n'a pas à dépasser l'argile (DEC-40 : l'écart de nourriture entre les terres est normal).
- **EX-10 n'a plus de marge en graine 42** : herbes en semaine 15, arbres en semaine 17, pour 2 semaines exigées [verdict du 2026-12-25]. Les racines vivantes (03) la touchent : la rejouer dès la fin du 03, sans attendre le testeur. Sous 2 semaines : le dire et s'arrêter, ne rien régler.
- **EX-10**, graine 5, hors exigence : la consoude flétrit en semaine 16, les arbres en 19 [1 partie]. Cause probable, non mesurée : sa tuile N y est en terre sur roche dès 20 cm (`tirer_profil`), donc toutes ses racines restent en haut.
  C'est ce que veut DEC-5 : rien à régler, et rien à conclure si une autre graine fait pareil sur la roche.
