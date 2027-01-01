# 03 — Toutes les suites, et plus une rouge (EX-6 ; D199 a, D218 g, D199 « merle »)
Lire `00_etat.md` et « Interfaces des outils » dans `epic_outils/02_exigences.md`.

## 1. L'outil `tools/verif/suites.py`
- Il trouve `data/code/tests/test_*.py` et `tests/bancs/test_*.py`, et lance chacun en `python3 -B -m tests.<nom>` ou `tests.bancs.<nom>`, depuis `data/code`, 8 à la fois. Jamais `test_epaisseur_500ans` : il le liste comme « écarté (Nico) », sans option pour le lancer.
- Rouge : sortie différente de 0 ou délai dépassé (600 s). Muette, comptée à part et aussi grave : sans `assert`, `check(`, `raise` ni `sys.exit` dans son fichier et ses modules voisins (`tests/peripherie/` et pareils sont appelés par leur entrée).
- Six fichiers n'ont pas de `__main__` : ils s'exécutent à l'import et cinq vérifient vraiment (`test_fongique`, `test_mycelium`, `test_parasite`, `test_substrat`, `test_bois_mort`). Vérifié : rien à y changer. Le sixième, `test_auxiliaires`, imprime des dégâts et ne vérifie rien.

## 2. Les rouges connues (relancées le 2027-01-01, une fois)
| Suite | Ce qu'on voit | À faire |
|---|---|---|
| `test_infobulle_vivant` | le faux monde n'a pas de `seed` ; ensuite la liste des clés attendues de la légende est incomplète (`voix_pourpre`…) | ajouter la graine, compléter depuis le registre des signes |
| `test_peripherie` | 71/72, « toutes les autres guildes restent à 0.0 » (`tests/peripherie/flux.py`, liste `attendus`) | trouver les guildes ajoutées depuis et qui a voulu leur poids de lisière (git, `DETTE.md`) ; voulu → compléter la liste ; un ravageur → défaut du jeu |
| `bancs.test_acces_gestes` | 64/65, l'outil « pierre » manque à l'oracle | compléter l'oracle |
| `bancs.test_liane_relais` | le jasmin attendu sur le pommier tient à un `Support` posé (`.support[0]` n'a pas de `name`) | regarder lequel et pourquoi ; un support posé par le banc plus près que l'arbre → corriger le test ou la scène ; sinon défaut du jeu |
| `bancs.test_nucleation` | 6/7, aucun chêne ni hêtre de la forêt ne lève [graine 42] | juger en part, sur plusieurs graines (règle de Nico : pas de nombre fixe) ; mesuré avant : 22 levées sur six graines |
| `bancs.test_verger_mur` | le figuier noue sans se féconder lui-même, le test attend l'inverse | trouver qui le féconde ; un autre figuier ou un insecte plausible → le test a tort, le dire dans son texte ; sinon défaut du jeu |
| `test_auxiliaires` | muette, et son compteur est mort : 0 dégât des deux côtés [3 ans, une partie]. Il enveloppe `effects.herbivory_pressure` et compte des `ReduceHealth` ; le tick appelle `herbivorie_atteinte`, qui rend des `PerteTissus` | d'abord rebrancher le compteur : envelopper `herbivorie_atteinte` là où le tick la lit (`sim/effects/perturbations.py`), compter le feuillage perdu, vérifier qu'il n'est pas nul. Ensuite la comparaison avec et sans auxiliaires devient une vérification ; si l'écart n'a pas le sens attendu, défaut du jeu |
| `diag_morts_field` (un outil, pas une suite) | plante : la fausse météo (`_make_meteo`) n'accepte pas le troisième argument de `weather_state`, `pluie_forcee` | suivre la signature de `sim/weather.py`, comme `_meteo_labo` de `tests/test_senescence.py` |

`touffes_allee` passe, 82 s seule : elle n'était que lente. Toute autre rouge trouvée par l'outil se traite pareil.

## Critères
- `suites.py` sort à 0. Durée totale notée dans `00_etat.md`.
- Chaque test modifié dit dans son texte pourquoi l'attente a changé. Aucun seuil baissé, aucune vérification retirée : `git diff` relu pour ça.
- Pour `nucleation`, `verger_mur`, `liane_relais` et `auxiliaires` : retirer l'effet une fois à la main, le test doit échouer. Écrire le résultat.
- Essai de l'outil : une suite rouge, une muette et une trop longue, factices et jetables, sont vues toutes les trois. Pas de patch de coupure pour EX-6, l'exigence en est dispensée.
- Golden inchangé ; aucun fichier de `plants/`, `world/`, `fields/` ni `sim/` touché.

## Ensuite
`.claude/skills/refactor` (§ vérification) et `/audit-projet` : citer `suites.py` là où ils lancent des suites à la main. `/sprint-auto` §3 n'en lance pas lui-même, il passe par `/refactor` : rien à y changer.
