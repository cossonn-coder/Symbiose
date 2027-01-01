# Sprint OUTILS, LES PREUVES
**Figé le 2027-01-01** avec l'[epic Outils](../epic_outils/00_epic.md). Conception : [`conception_preuves_captures.md`](../../../../docs/meta/outillage/conception_preuves_captures.md). Exigences : EX-3 à EX-9, EX-31, EX-32. Outillage seul : golden `5c8dec87…` et pont intouchés d'un bout à l'autre, rien à essayer en jeu, pas de tronçon vue.

| Tronçon | Quoi | État |
|---|---|---|
| `01_socle_du_testeur.md` | DEC-25 : les tests peuvent lancer nos outils. **Codé AVANT la ligne de base de l'epic** | fait, commité (`ababa2e2`) |
| `02_verdicts.md` | coupure d'essai, conditions, tri par sprint, graine neuve, jeu de départ (EX-3, 4, 5, 31) | codé, non commité ; **test d'EX-3 à reprendre** |
| `03_toutes_les_suites.md` | un outil, puis zéro suite rouge (EX-6) | à faire |
| `04_bancs_honnetes.md` | bancs qui ne testent pas ce qu'ils disent ; `test_croissance` scindé | à faire |
| `05_seconde_reference.md` | le jardin planté (EX-7), `/curator` réparé | à faire |
| `06_captures.md` | écran libre, échec bruyant, 16 prises, banc de la pièce, fiche F2 (EX-8, 9, 32) | à faire |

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
Aucun à ce jour.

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

## §REPRISE
Tronçon 02 codé, à commiter. Puis faire reprendre le test d'EX-3 par un testeur, et lancer le 03.

Tronçon 01 fait et commité (`ababa2e2`). Ligne de base de l'epic faite et conforme (`../epic_outils/verif/verdicts_2027-01-01_base.md`). Kickoffs 02 à 06 relus par le scrummaster le 2027-01-01, corrigés sur le comment seulement.

À savoir, de la ligne de base : deux captures lancées à la même seconde réussissent déjà toutes les deux ; la faute d'EX-8 se voit quand l'une finit avant l'autre (7 images sur 40, sortie 0) [n=1]. Essayer le 06 ainsi.
