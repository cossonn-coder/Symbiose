# 02 — Des verdicts qui prouvent (EX-3, EX-4, EX-5, EX-31)
Lire `00_etat.md` et « Interfaces des outils » dans `epic_outils/02_exigences.md`. Socle : tronçon 01 (`depot_jetable`, `graines_visees`, `racine_visee`).

## À faire
1. **Ne lancer que les tests utiles (EX-5).** `rassembler` (`tools/verif/verdict.py`) lance tous les `ex_*.py`, même avec `--sprint`. Trouver, sans l'exécuter, quelles exigences un fichier rend : les `EX-n` de ses chaînes, docstrings exclues (même lecture par `ast` que `controle._docstrings`). Ne lancer que ceux qui en rendent une due. Un fichier sans aucun `EX-n` lisible est lancé, avec une alerte. Un verdict rendu pour une exigence non due est ignoré. Un fichier peut citer l'exigence d'un autre dans une chaîne ordinaire (c'est le cas dans cet epic) : il est alors lancé pour rien, sans gravité. Garder, pour chaque verdict, le fichier qui l'a rendu : le point 3 en a besoin. Sortie : une ligne `Fichiers lancés : a.py, b.py` avant le tableau.
2. **Les conditions (EX-4).** Deux colonnes, `Monde` et `Valeurs forcées`. Un verdict de machine sans monde ou sans valeurs forcées devient `refusé`, avec une alerte. « Aucune » est une réponse valable, le vide non. `refusé` n'est jamais « comme attendu », ligne de base comprise.
3. **La coupure (EX-3).** Option `--coupures`, avec `--sprint`. Pour chaque nouveauté de preuve machine de CE sprint, pas des précédents (leurs patches vieillissent) :
   - lire `<epic>/coupures/<EX>.patch`, format git, chemins depuis la racine ;
   - copier `data/code` et `tools` du dépôt visé dans un dossier jetable, sans `__pycache__`, `perf_dumps`, `build` ni `dist` ; `git apply` y marche hors dépôt ;
   - relancer sur la copie le seul fichier qui a rendu ce verdict (point 1), pas tous ceux qui citent l'exigence (`--moteur <copie>/data/code`) ;
   - `échoue` → `accepté`. `passe` → `refusé : reste vert quand on coupe`. Test planté, `non observable` ou aucun verdict → `refusé : la coupure casse le test`. Patch absent ou qui ne s'applique plus → `refusé`, avec sa raison.
   - Exigence dispensée : champ `- **Coupure** : non, <raison>` ; la raison est imprimée. Sans raison, refus.
   Les copies sont effacées à la fin. Quatre à la fois au plus. Sortie : un second tableau, `Exigence | Coupure | Raison`.
   `client_pont._empreinte` hache les sources visées : une copie coupée n'est donc jamais confondue avec l'original dans les parties enregistrées. Le vérifier.
4. **La graine neuve et le jeu de départ (EX-31).** `tools/verif/preparer.py`, neuf : voir son interface.
   - Départ : ligne `**Départ**` de `00_epic.md`, lue comme dans `releve_epic.py`. `git archive` de ce commit, `data/code` et `tools`, vers `<tmp>/symbiose_verif/depart_<commit>` ; déjà là, on le réutilise. Extraire à côté, puis renommer : une copie coupée en route ne doit pas passer pour complète. Un dossier déjà là sans `tools` est refait. Ce n'est pas la colonne « Commit de départ » du sprint, qui avance à chaque correction.
   - Graine : tirée de l'empreinte du dernier commit et du nom du sprint, entre 1000 et 999999. Le codeur ne peut pas la connaître avant d'avoir commité, et l'essai se rejoue. Refus si `data/code` ou `tools` ont des changements non commités.
   - `verdict.py --graine-neuve N` pose `SYMBIOSE_GRAINE_NEUVE` pour les tests. Une nouveauté de preuve machine dont les graines rendues ne contiennent pas N devient `refusé`, sauf champ `- **Graine neuve** : non, <raison>`. Pas d'exception pour « sans monde » : l'interface et EX-31 disent chaque nouveauté, et le faux epic d'EX-31 est justement « sans monde » (corrigé à la relecture du 2027-01-01). Le refus dépend de l'option, jamais de la variable héritée : un `verdict.py` lancé par un test, lui-même lancé avec une graine neuve, ne refuse rien de lui-même.
5. **Brancher.** `.claude/skills/verifier/SKILL.md` §1 (préparer), §2 (donner au testeur le dossier de départ et la graine, rien d'autre), §3 (`--graine-neuve`, `--coupures`), §5 : une coupure refusée par le test → « test à reprendre » ; par le patch → « à corriger ». `.claude/agents/testeur.md` : `graines_visees`, et son tableau. `.claude/skills/sprint-auto/SKILL.md` §1bis (« Dans un epic »), « Consigne de chaque sous-agent » : le codeur écrit `coupures/<EX>.patch` pour chaque nouveauté de son tronçon, le plus petit changement qui retire l'effet. `garde_testeur.py` refuse `<epic>/coupures/` à Read et Write, mais PAS à Bash (essayé : `cat …/coupures/EX-3.patch` passe) : ajouter le motif `epic_\w+/coupures` à sa liste `BASH`. `tools/verif/coupures/` reste permis, EX-7 s'en sert.
6. `controle.py exigences` : `Coupure` et `Graine neuve`, s'ils existent, commencent par « non, » et ont une raison.
7. Les patches des exigences de ce tronçon : `epic_outils/coupures/EX-3.patch`, `EX-4`, `EX-5`, `EX-31`.

## Critères
EX-3, EX-4, EX-5, EX-31 sur dépôt jetable. En plus : patch périmé refusé ; un test planté sous coupure refusé ; sans option neuve, seules les deux colonnes et la ligne « Fichiers lancés » changent. Golden inchangé.

## Taille
`verdict.py` a 127 lignes, 85 de code. Mettre la coupure dans son propre module (`coupure.py`).
