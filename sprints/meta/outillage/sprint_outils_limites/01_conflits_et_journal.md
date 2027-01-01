# 01 — Oublier sans rien changer (EX-14, EX-34)
Lire `00_etat.md` et la conception.

## Conflits
`tile.conflicts` (`world/tile.py`) ne fait que grandir. `_resolve_conflicts` (`sim/engine/mortalite.py`, vers la ligne 375) marque `resolved` les conflits périmés « pour qu'ils soient élaguables », et personne ne les retire. Les retirer à la fin de cette fonction, dans la même liste (`conflicts[:] = …`). `detect_conflicts` ignore déjà les conflits réglés ; personne d'autre ne les lit [grep du 2027-01-01 : `tile.py`, `mortalite.py`]. Essayé sur dix ans : même jardin plante par plante.

## Journal de l'automate
`game_state["automate_journal"]` (`tools/jardinier_auto/trace.py`), une liste jamais vidée : 69515 entrées à l'an 20 [graine 42, une partie].
Ses lecteurs :
- `rapport.agreger_impasses` : compte les impasses par (cause, facteur, tuile) depuis toujours ;
- `onglet.onglet` : les gestes d'un objectif ;
- `automate_cmd` : les 60 dernières entrées, et `perf.memoire` : leur nombre ;
- des tests, et `tools/bancs/culture_depuis_rien.py`.

À faire, dans un module neuf de `tools/jardinier_auto/` :
1. Une fois par an, retirer les entrées de plus de 156 semaines et les ajouter à `game_state["automate_resume"]` : par année, le compte des impasses par (cause, facteur, tuile) ; par objectif, le compte des gestes par (geste, résultat), première et dernière semaine.
2. `agreger_impasses` additionne le résumé : même total qu'avant, toujours. `onglet` garde `gestes` pour les trois dernières années et gagne une clé `resume`. Vue C# : le sprint `sprint_outils_temps` touche ce panneau ; ici, ne rien casser.
3. Le résumé ne doit pas grossir à son tour sans fin : ses clés sont des causes et des tuiles, en nombre borné, mais une ligne par année. Au-delà de dix ans, fondre les années en une seule.
4. Déterministe : mêmes entrées, même résumé. `test_automate_determinisme` reste vert.
5. Pont : `automate` `{"op": "rapport"}`, décrit dans « Interfaces des outils », pour qu'EX-34 se juge de dehors. Vérifier d'abord que `cmd_automate` n'a pas déjà cet `op`. Le jeu de départ ne l'a pas : le testeur y compare ce que le bloc `automate` montre, et refait le compte semaine par semaine.

Vérifier aussi `game_state["log"]`, lu par `onglet` : le pont le vide-t-il ? S'il grossit, le dire avec sa mesure, et le borner de la même façon.

## Critères
Golden et seconde référence inchangés. EX-14, EX-34. Sur un test à journal factice de six ans : totaux égaux avant et après le résumé. `suites.py` à 0.

DEC-31 : à ce tronçon, l'automate joue encore comme au jeu de départ ; ses totaux doivent donc y être identiques. Le chef d'orchestre le rejoue avant de commiter.
