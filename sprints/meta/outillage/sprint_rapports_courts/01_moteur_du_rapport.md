# 01 — Ce que le serveur sait dire (Python, golden INCHANGÉ)
Tout est hors tick, dans `data/code/tools/simserver/`. `chronique.py` (238 lignes) et `perf.py` (264) : si l'un gonfle, un fichier neuf pour le résumé.
## 1. Un résumé d'une page
`Chronique.texte()` rend aujourd'hui un bloc par année marquante, plus tout le registre. Le garder tel quel : c'est le détail. Ajouter à côté un résumé, **5 Ko au plus pour 160 ans** :
- une ligne tous les dix ans, plus la première et la dernière : plantes, espèces, trois premières, nombre d'arbres ;
- les espèces éteintes à ce jour (pas les allers-retours) : année, cause, âge ; pour les espèces à éclipses, un nombre d'allers-retours ;
- causes de mort, toutes années ; arbres : levées, morts par cause, par espèce.
## 2. Qui a tué, et à quel âge
Lu au code : `cmd_step_week` fait jouer l'automate APRÈS le tick, et `avant_tick` du tour suivant ramasse tout sous `hors_tick`. Recenser une fois de plus juste après `self._automate.jouer_tick` : ces morts-là prennent la cause `automate`, le reste des morts entre deux ticks devient `joueur`.
Garder l'âge : compter à part les morts de moins d'un an (`age_years`, jamais `age_weeks`, qui repart à zéro à chaque stade).
Chercher les autres lecteurs de `hors_tick` (tests et `tools/`) avant de changer le mot.
## 3. Quelle version tourne
Commit court et date de lancement, dans la réponse d'`init` et dans l'en-tête du rapport. Lire `.git` sans lancer `git` ; hors dépôt (jeu empaqueté), dire « inconnu », ne jamais échouer.
## 4. La mémoire
`rss_mo()` est un PIC. Ajouter la mémoire du moment (Linux : `VmRSS` ; Windows : à prendre dans la structure déjà lue par `_memoire_windows`, champ à vérifier) et le nombre d'éléments des listes qui grossissent : `automate_journal`, `journal`, `player_seed_bank`.
Le commentaire de `rss_mo` dit qu'aucune fuite n'existe : c'est faux, le corriger (+5,5 Mo par an [une partie, pic]).
## Preuve
Golden, population et vigueur inchangés. Suites `test_chronique` et `test_perf_rapport` vertes, avec en plus : résumé d'une chronique fabriquée de 160 ans sous 5 Ko ; un déracinement par l'automate compté `automate`, un par le joueur compté `joueur` ; hors dépôt, pas d'erreur. Suites lancées en parallèle.
