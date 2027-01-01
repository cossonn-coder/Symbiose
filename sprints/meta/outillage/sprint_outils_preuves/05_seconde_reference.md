# 05 — Une seconde référence, sur un jardin planté (EX-7 ; D199 b, d)
Lire `00_etat.md` et « Interfaces des outils » dans `epic_outils/02_exigences.md`.

## Pourquoi
Le golden joue deux tuiles presque nues. « Golden inchangé » n'y dit rien de ce qui se passe sous un arbre.

## Essayé le 2027-01-01 [graine 42]
Jardin `full` ouvert par le pont, 52 semaines, puis `final_digest` de `tests/test_golden.py` sur l'état final.
| | ancienne | neuve |
|---|---|---|
| sans coupure | `5c8dec87…` | `93ce1a67…`, deux fois sur deux, en deux processus |
| `sim.zoochorie.HAUTEUR_PERCHOIR_CM` rendu inatteignable (plus de perchoir sous un arbre) | inchangée | changée |
| `fields.population.mulot.COURONNE_HABITAT` à 0 | changée | changée |

34 s de calcul. Le premier effet est donc l'exemple d'EX-7.

## À faire
1. **`data/code/tests/test_golden_jardin.py`**, référence dans `golden_jardin_hash.txt`, `--capture` comme l'ancien. Monde par `SimServer` (`init` `full`, graine 42), 52 `step_week` ; empreinte : `final_digest`, importé, pas recopié, aux semaines 13, 26, 39 et 52. Le journal de chaque semaine n'est pas lisible par ce chemin (vérifié) : `cmd_step_week` vide `game_state["log"]` avant de répondre. L'empreinte `93ce1a67…` du tableau, prise à la seule semaine 52, ne sera donc pas celle du fichier. Aucun `id()`, aucune durée ni mesure de mémoire dans l'empreinte : lancer deux fois, en deux processus.
2. **`tools/verif/references.py`** : les deux empreintes d'un coup, sur le jeu ou sur une copie coupée. Réutiliser la copie et l'application de patch du tronçon 02 (`coupure.py`). Coupure livrée : `tools/verif/coupures/perchoir_sous_arbre.patch`.
3. **Règle d'usage**, dans `CLAUDE.md` « Source de vérité », `/sprint-auto` §2a et `/refactor` :
   - l'ancienne reste seule soumise à « re-figeage annoncé » ;
   - la neuve se relance à la fin de chaque tronçon qui touche au moteur. Elle bouge et l'ancienne non : le rapport dit pourquoi, et la neuve se re-fige dans le même commit. Un refactor pur ne doit bouger aucune des deux.
4. **`/curator`** (D199 d), dans `~/.claude/skills/curator/scripts/`, hors dépôt : `profile_cost.py` et `ablate.py` ne connaissent que `tick_semaine` et `boucle`. Traverser aussi `_passe_milieu` et `_passe_vivant`. Le dépôt sait déjà le faire : `MERES` et `PASSES` (`data/code/tools/simserver/perf_tick.py`), lus par `tools/profile_phases.py`. Les importer. `ablate` cherche une phase dans `boucle`, puis dans `passe_milieu` et `passe_vivant`. Ce dossier n'est pas sous git : en garder une copie `.avant` à côté, et le dire.

## Critères
EX-7. La neuve dure 2 minutes au plus, seule. Les deux références vertes ; `golden_hash.txt` inchangé. `profile_cost.py` sur un an montre plus de dix phases. `suites.py` ramasse le nouveau test sans réglage.
`EX-7.patch` dans `epic_outils/coupures/` : la seconde référence ne regarde plus que les deux tuiles de l'ancienne.
