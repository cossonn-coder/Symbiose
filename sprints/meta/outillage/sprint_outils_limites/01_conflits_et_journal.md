# 01 — Oublier sans rien changer (EX-14, EX-34)
Lire `00_etat.md` et la conception.

## Pour le joueur
Rien ne change au jardin. Il perd le détail des gestes de l'automate de plus de trois ans, remplacé par des comptes (DEC-31, EX-34). Il gagne un jeu qui grossit moins.

## Conflits
`tile.conflicts` (`world/tile.py`) ne fait que grandir. `_resoudre_conflits` (`sim/engine/mortalite.py`, vers la ligne 366) marque `resolved` les conflits périmés « pour qu'ils soient élaguables », et personne ne les retire. Les retirer à la fin de cette fonction, dans la même liste (`conflicts[:] = …`). `detect_conflicts` ignore déjà les conflits réglés ; personne d'autre ne les lit [grep du 2027-01-02 : `tile.py`, `mortalite.py`]. Essayé sur dix ans : même jardin plante par plante.

## Journal de l'automate
`game_state["automate_journal"]` (`tools/jardinier_auto/trace.py`), une liste jamais vidée : 69515 entrées à l'an 20 [graine 42, une partie].
Ses lecteurs :
- `rapport.agreger_impasses` : compte les impasses par (cause, facteur, tuile) depuis toujours ;
- `onglet.onglet` : toutes les lignes d'un objectif (gestes, mais aussi `plan`, `diagnostic`, `veille`, `resultat`…). Appelé par un banc et des tests, jamais par le pont : la vue C# filtre elle-même les 60 lignes de `trace` ;
- `automate_cmd` : les 60 dernières entrées, et `perf.memoire` : leur nombre ;
- des tests, et `tools/bancs/culture_depuis_rien.py`, `automate_demo.py`.

À faire, dans un module neuf de `tools/jardinier_auto/` :
1. Une fois par an, retirer les entrées de plus de 156 semaines et les ajouter à `game_state["automate_resume"]` : par année, le compte des impasses par (cause, facteur, tuile) ; par objectif, le compte des gestes par (geste, résultat), première et dernière semaine, et à part le compte de ses autres lignes par catégorie. Les lignes sans objectif ni impasse (conséquences…) sont retirées sans résumé : personne ne les relit.
2. `agreger_impasses` additionne le résumé : même total qu'avant, toujours. `onglet` garde `gestes` pour les trois dernières années et gagne une clé `resume`. Vue C# : rien à faire, le bloc `automate` du snapshot ne change pas.
3. Le résumé ne doit pas grossir à son tour sans fin : ses clés sont des causes et des tuiles, en nombre borné, mais une ligne par année. Au-delà de dix ans, fondre les années en une seule.
4. Déterministe : mêmes entrées, même résumé. `test_automate_determinisme` reste vert.
5. Pont : `automate` `{"op": "rapport"}`, décrit dans « Interfaces des outils », pour qu'EX-34 se juge de dehors. `cmd_automate` (`tools/simserver/automate_cmd.py`) ne l'a pas encore. Il répond aussi automate éteint. Le contrat additionne : gestes + résumé = gestes montrés. Donc `gestes` n'y porte que les lignes de catégorie `geste` (la sortie brute d'`onglet` en compterait trop), et `resume` est un dictionnaire plat `{"<geste> <résultat>": nombre}`, toutes années additionnées ; semaines et autres catégories vont dans des clés à part, à côté de `resume`.

`game_state["log"]`, lu par `onglet`, ne grossit pas : le pont le vide à chaque semaine (`cmd_step_week`, `commands.py`). Rien à faire.

## Critères
Golden et seconde référence inchangés. EX-14, EX-34. Sur un test à journal factice de six ans : totaux égaux avant et après le résumé. `suites.py` à 0.

DEC-31 : à ce tronçon, l'automate joue encore comme au jeu de départ ; ses totaux doivent donc y être identiques. Le chef d'orchestre, pas le codeur, le rejoue avant de commiter, avec l'ancien test : `git show c7bd9104:sprints/meta/outillage/epic_outils/verif/ex_automate_resume.py`, dans un fichier temporaire hors de `verif/` [pas essayé avec les outils d'aujourd'hui].
