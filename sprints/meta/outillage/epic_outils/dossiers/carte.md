# Carte du système — epic OUTILS
Ici, le système n'est pas le jardin : c'est notre façon de le fabriquer. « Terre » et « étage » ne servent qu'à placer les acteurs sur la coupe.

## Acteurs
### AC-1 — Nico
- **Étage** : air
- **Dessin** : plante
- **Nature** : il accorde, il essaie en jeu, il tranche.
- **Existe** : règle des 30 minutes, fenêtre `/clear`, file de Nico (`.claude/skills/epic`, `.claude/skills/direction`).
- **Manque** : être prévenu sur son téléphone ; une recette courte.

### AC-2 — Chef d'orchestre
- **Étage** : surface
- **Dessin** : objet
- **Nature** : la session principale, qui lance les agents et parle à Nico.
- **Existe** : `/direction`, `/epic`, `/sprint-auto`, réveil après quota (`tools/verif/quota.sh`).
- **Manque** : repérer un agent figé (`guette.sh`, essayé pendant le sous-sol, n'est pas au dépôt) ; mettre un sprint bloqué de côté ; repartir si la VM redémarre.

### AC-3 — Codeur
- **Étage** : surface
- **Dessin** : bois
- **Nature** : un agent neuf par étape, qui écrit le code.
- **Existe** : consigne de `/sprint-auto` §2a.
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

## Flux
| De | Vers | Quoi | État |
|---|---|---|---|
| Nico | Chef d'orchestre | accords, décisions | existe |
| Chef d'orchestre | Nico | une alerte sur son téléphone | manque |
| Chef d'orchestre | Codeur | une étape à faire | existe |
| Codeur | Chef d'orchestre | un signe de vie | manque |
| Testeur | Nico | les exigences essayées avant son accord | manque |
| Testeur | Chef d'orchestre | un verdict et ses conditions | à moitié |
| Filet de tests | Codeur | « tu as cassé ceci » | à moitié |
| Captures | Testeur | des images à juger | à moitié |
| Moteur | Journal des plantes | ce que vit chaque plante | à moitié |
| Journal des plantes | Nico | un texte à lire et à copier | manque |
| Automate | Moteur | des années d'essai honnêtes | à moitié |
| Automate | Testeur | des parties qui laissent vivre les jeunes arbres | manque |
