# Carte du système — epic OUTILS
Ici, le système n'est pas le jardin : c'est notre façon de le fabriquer. « Terre » et « étage » ne servent qu'à placer les acteurs sur la coupe.

## Acteurs
### AC-1 — Nico
- **Étage** : air
- **Dessin** : plante
- **Nature** : il accorde, il essaie en jeu, il tranche.
- **Existe** : règle des 30 minutes, fenêtre `/clear`, file de Nico (`.claude/skills/epic`, `.claude/skills/direction`).
- **Manque** : être prévenu sur son téléphone ; une recette courte.

### AC-2 — Scrummaster
- **Étage** : air
- **Dessin** : objet
- **Nature** : il tient un epic : tous ses sprints, pensés ensemble dans une seule conception.
- **Existe** : `/epic`, réveil après quota (`tools/verif/quota.sh`).
- **Manque** : repérer un agent figé (`guette.sh`, essayé pendant le sous-sol, n'est pas au dépôt) ; mettre un sprint bloqué de côté ; repartir si la VM redémarre.

### AC-3 — Codeur
- **Étage** : surface
- **Dessin** : bois
- **Nature** : un agent neuf pour chaque tronçon d'un sprint, pour ne pas saturer le contexte.
- **Existe** : `/sprint-auto`, sa consigne de codeur §2a.
- **Manque** : la preuve, à chaque nouveauté, que son test échoue quand on coupe l'effet.

### AC-4 — Testeur
- **Étage** : surface
- **Dessin** : animal
- **Nature** : il juge le jeu sans lire le code.
- **Existe** : `tools/verif/verdict.py`, `garde_testeur.py` (lui refuse le moteur).
- **Manque** : essayer les exigences AVANT l'accord ; une graine inconnue du codeur ; le jeu de départ ; ne lancer que les tests du sprint ; dire à quelles conditions c'est vrai.

### AC-5 — Filet de tests
- **Étage** : sol
- **Dessin** : racines
- **Nature** : les suites qui disent si quelque chose a cassé.
- **Existe** : `tests/`, `bancs/`, le golden sur deux tuiles et deux ans (`tests/test_golden.py`).
- **Manque** : six suites rouges à trier ; un golden sur un jardin planté.

### AC-6 — Captures
- **Étage** : sol
- **Dessin** : objet
- **Nature** : des images du jeu prises sur la VM, sans écran.
- **Existe** : `tools/capture_vm.sh`, `tools/perf_vm.sh`, `tools/seize_prises.c`.
- **Manque** : un écran libre choisi tout seul (toujours :97 ou :96) ; une erreur quand il manque une image ; les 16 prises du PC de Nico en option.

### AC-7 — Moteur
- **Étage** : fond
- **Dessin** : terre
- **Nature** : le jardin calculé en Python, semaine après semaine.
- **Existe** : `sim/engine/`, et la mémoire lue par `tools/simserver/perf.py`.
- **Manque** : une limite à ce qu'il garde ; un temps imposé qu'il vive pour de vrai (F12 ne change que l'image, `world/WorldView.Defile.cs`).

### AC-8 — Automate
- **Étage** : surface
- **Dessin** : animal
- **Nature** : le jardinier automatique, qui sert à jouer des années d'essai.
- **Existe** : `tools/jardinier_auto/`, son journal complet (`trace.py`).
- **Manque** : épargner les jeunes arbres (`est_ferale`, dans `tutelle.py`, prend pour une mauvaise herbe tout ce qui n'a pas été planté) ; vider son journal.

### AC-9 — Journal des plantes
- **Étage** : air
- **Dessin** : champignon
- **Nature** : ce que chaque plante ressent, ouvert en mangeant un psilocybe.
- **Existe** : les phrases au-dessus des plantes (`world/WorldView.Champignon.cs`).
- **Manque** : le journal lui-même, qui nomme chacun et sa place.

### AC-10 — Directeur
- **Étage** : air
- **Dessin** : objet
- **Nature** : il tient une version entière (ici l'alpha) et met ses epics dans l'ordre : les premiers servent à faire les derniers.
- **Existe** : `/direction`, l'ordre des onze chantiers, ce que l'un laisse à l'autre, la file de Nico.
- **Manque** : le but de la version ; ce qui doit y être pour la dire finie.

### AC-11 — Jeu à l'écran
- **Étage** : surface
- **Dessin** : plante
- **Nature** : Godot, qui montre le jardin calculé par le moteur et reçoit les gestes de Nico.
- **Existe** : `world/WorldView.cs`, relié au moteur par `core/SimBridge.cs`.
- **Manque** : une liste d'essais faciles à faire, dans le jeu.

## Flux
| De | Vers | Quoi | État |
|---|---|---|---|
| Nico | Directeur | la version voulue, l'ordre des epics | à moitié |
| Directeur | Scrummaster | un epic à mener, et ce que les précédents lui laissent | existe |
| Scrummaster | Directeur | un epic fini, ce qu'il laisse aux suivants | existe |
| Nico | Scrummaster | accords, décisions | existe |
| Codeur | Moteur | du code neuf | existe |
| Codeur | Jeu à l'écran | du code neuf | existe |
| Moteur | Jeu à l'écran | l'état du jardin, chaque semaine | existe |
| Jeu à l'écran | Moteur | les gestes du joueur | existe |
| Jeu à l'écran | Nico | ce qu'il voit du jardin | existe |
| Nico | Jeu à l'écran | ses gestes, ses essais | existe |
| Jeu à l'écran | Scrummaster | le résultat des essais de Nico | manque |
| Jeu à l'écran | Captures | des images | existe |
| Codeur | Filet de tests | du code neuf à contrôler | existe |
| Scrummaster | Nico | une alerte sur son téléphone | manque |
| Scrummaster | Codeur | une étape à faire | existe |
| Codeur | Scrummaster | un signe de vie | manque |
| Testeur | Nico | les exigences essayées avant son accord | manque |
| Testeur | Scrummaster | un verdict et ses conditions | à moitié |
| Filet de tests | Codeur | « tu as cassé ceci » | à moitié |
| Captures | Testeur | des images à juger | à moitié |
| Moteur | Journal des plantes | ce que vit chaque plante | à moitié |
| Journal des plantes | Nico | un texte à lire et à copier | manque |
| Automate | Moteur | des années d'essai honnêtes | à moitié |
| Automate | Testeur | des parties qui laissent vivre les jeunes arbres | manque |
