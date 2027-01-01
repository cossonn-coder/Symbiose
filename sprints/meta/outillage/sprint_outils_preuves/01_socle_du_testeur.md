# 01 — Le socle du testeur (DEC-25)
**Codé avant la ligne de base de l'epic** : sans lui, le testeur ne peut pas écrire les tests de nos outils. Lire `00_etat.md` et, dans `epic_outils/02_exigences.md`, « Interfaces des outils ».

## But
Un test `verif/ex_*.py` a le droit de lancer nos outils, sur un dépôt jetable, et rien de plus. Ce tronçon n'apporte AUCUNE des nouveautés du 02 : EX-3, 4, 5 et 31 doivent encore échouer après lui.

## À faire
1. **`tools/verif/controle.py`** (`SOURCE`, `fautes_python`) : accepter dans une chaîne les chemins `tools/verif/<nom>.py`, `tools/capture_vm.sh`, `tools/perf_vm.sh`, et un nom de test seul (`ex_<mot>.py`). Le reste de `data/code/`, et tout autre `.py`, reste refusé. Retirer les chemins permis de la chaîne avant de chercher `SOURCE`, pour qu'un chemin permis n'en cache pas un interdit à côté. Même règle pour les `.sh`.
   `PERMIS` : ajouter `depot_jetable`.
2. **`tools/verif/garde_testeur.py`** : `LISIBLE` accepte `tools/perf_vm.sh` et `tools/lib_vm_godot.sh`. Vérifier que le testeur peut lancer `python3 -B tools/verif/verdict.py …`. Ne rien ouvrir d'autre.
3. **`tools/verif/verdict.py`**, sans changer aucun tableau ni aucune sortie :
   - `rendre(ex, verdict, mesure, graines, monde=None, forces=None)` : les deux nouveaux champs partent dans la ligne JSON, rien ne les lit encore ;
   - `graines_visees(*graines)` : rend le tuple, plus la graine de la variable `SYMBIOSE_GRAINE_NEUVE` si elle existe et n'y est pas déjà ;
   - `racine_visee()` : la racine du dépôt visé, soit `Path(moteur_vise()).resolve().parents[1]`. C'est par elle qu'un test trouve l'outil à lancer : `racine_visee() / "tools/verif/verdict.py"`.
4. **`tools/verif/depot_jetable.py`**, neuf : `depot_jetable(dossier, sprints, exigences, tests, coupures=None)` monte un faux dépôt git et rend le chemin de son epic (`<dossier>/sprints/meta/essai/epic_essai`).
   - `tools/verif/` : copie de celui de `racine_visee()`, pour que le faux epic soit jugé par l'outil testé.
   - `data/code/effet.txt`, contenu `1` : le faux moteur. Un faux test lit `Path(moteur_vise()) / "effet.txt"`. Couper l'effet, c'est y mettre `0`.
   - `00_epic.md` (ligne `**Départ**`, tableau des sprints au format de `exigences.py`), `01_cahier_des_charges.md` (un UC-1 qui cite toutes les exigences), `02_exigences.md`. `exigences` = liste de dictionnaires `{"id", "phrase", "sprint"}` plus les champs à remplacer ; les champs absents prennent une valeur recevable.
   - `tests` = `{nom_de_fichier: source}`, écrits dans `verif/` ; `coupures` = `{id: texte du patch}`, écrits dans `coupures/<id>.patch`.
   - `git init`, identité locale factice, un commit. Jamais d'écriture hors de `dossier` ; refuser un dossier non vide.
   - `couper_effet()` rend le texte du patch qui passe `effet.txt` de 1 à 0.
5. **Testeur** : `.claude/agents/testeur.md` gagne trois lignes : ces aides, l'interface des outils à lire, et « un test d'outil se joue sur un dépôt jetable, jamais sur le vrai ». Gabarit `ex_arrosage.py` : passer `monde` et `forces` (`"aucune"`).

## Critères
- `controle.py exigences` conforme sur un faux epic, et sur `epic_outils`.
- Essais à la main, collés dans `00_etat.md` : une chaîne `tools/verif/verdict.py` passe ; `data/code/sim/eau.py` et `"tools/verif/verdict.py data/code/sim/eau.py"` sont refusées ; `sim/eau.py` aussi.
- `verdict.py` rend sur un faux epic de deux sprints le même tableau qu'avant, colonnes comprises.
- Golden inchangé.

## Ne pas faire
Ni option neuve à `verdict.py`, ni colonne neuve, ni refus neuf : c'est le 02.
