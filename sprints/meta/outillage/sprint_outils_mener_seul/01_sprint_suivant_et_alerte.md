# 01 — Le sprint suivant, et l'alerte (EX-10, EX-12 ; DEC-2, 3, 20)
Lire `00_etat.md`, la conception, et « Interfaces des outils » dans `epic_outils/02_exigences.md`.

## À faire
1. **Lire l'état.** Dans `00_epic.md`, le tableau des sprints a déjà une colonne « État » et, dans cet epic, « Dépend de ». Les colonnes se trouvent par leur titre, pas par leur rang : les vieux epics n'ont pas « Dépend de », et un sprint y dépend alors de tous ceux qui le précèdent. « rien » = aucune dépendance. États : ceux du gabarit `.claude/skills/epic/gabarits/00_epic.md`.
   Ce lecteur va dans `tools/verif/exigences.py`, seul lecteur du format ; `lire_epic` ne change pas de signature.
   **À réparer au passage** : `lire_epic` prend toute ligne du fichier qui commence par un nom de sprint entre accents graves, donc aussi celles de « Questions à Nico ». Vu le 2027-01-02 : `sprint_outils_preuves` y sort deux fois. Ne lire que la section dont le titre commence par « ## Sprints ».
   Dans le gabarit, « Dépend de » se met en dernière colonne : `page_epic.py` lit l'état par son rang.
2. **Questions.** Nouveau tableau de `00_epic.md`, « ## Questions à Nico » : `| Sprint | Question | Conseil | Posée le | Réponse |`. Une ligne sans réponse = en attente. « Posée le » porte l'heure, `AAAA-MM-JJ HH:MM` : la règle des 30 minutes en a besoin ; une date seule reste lisible. Ajouter au gabarit ce tableau et la colonne « Dépend de ». L'epic outils a déjà les deux.
3. **`tools/verif/suivant.py`** : rend le premier sprint, dans l'ordre du tableau, qui n'est ni `conforme` ni `bloqué` et dont toutes les dépendances sont `conforme`. Un sprint entamé passe avant un `à faire`. Sinon : `fini` si tout est conforme, `nico` si le reste est bloqué ou dépend d'un bloqué. Une dépendance inconnue ou un cercle → sortie 2, avec le nom.
4. **`--prevenir`** : pour chaque question sans réponse, un message, une seule fois. Déjà envoyés : empreinte (epic, sprint, question) dans `envoyes.json`, à côté du canal. Enregistrer APRÈS l'envoi réussi ; un envoi raté se dit, sort à 0 et repart à l'appel suivant : une panne de réseau n'arrête pas un epic.
   Texte : « Question : … Conseil : … Sans réponse dans 30 minutes, je suis le conseil. » La dernière phrase seulement si le conseil ne commence pas par « attendre ».
5. **`tools/verif/ntfy.py`** : `ALERTES_DOSSIER` remplace `~/.config/alertes`, `NTFY_SERVEUR` remplace `https://ntfy.sh` ; sans eux, rien ne change. `dire` refuse aussi un message qui contient le nom du projet (le nom du dossier du dépôt, sans tenir compte des majuscules), un chemin ou une adresse de courrier ; « oui/non » n'est pas un chemin. Il refuse par `sys.exit` : `suivant.py` et `relance.py` l'attrapent, le disent sur la sortie d'erreur, et sortent quand même à 0. `suivant.py` remplace le nom du projet par « le jeu » avant d'envoyer.

## Critères
EX-10 et EX-12 sur dépôt jetable et serveur local. En plus : rejouer `--prevenir` n'envoie rien ; une question neuve envoie ; serveur coupé puis rétabli, le message part une fois. Sur `epic_sous_sol` (clos), `suivant.py` rend `fini`.
Patches : `EX-10.patch` ignore les dépendances ou l'état bloqué ; `EX-12.patch` oublie ce qui est déjà parti.
