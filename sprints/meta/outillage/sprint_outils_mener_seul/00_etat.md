# Sprint OUTILS, MENER SEUL
**Figé le 2027-01-01** avec l'[epic Outils](../epic_outils/00_epic.md). Conception : [`conception_mener_seul.md`](../../../../docs/meta/outillage/conception_mener_seul.md). Exigences : EX-10, EX-11, EX-12, EX-28, EX-33. Dette : D203. Outillage seul : golden et pont intouchés, rien à essayer en jeu, pas de tronçon vue.

| Tronçon | Quoi | État |
|---|---|---|
| `01_sprint_suivant_et_alerte.md` | choisir le sprint suivant, prévenir une fois (EX-10, EX-12) | codé le 2027-01-02, pas encore jugé par le testeur |
| `02_surveillance.md` | repérer un agent figé (EX-11) | codé le 2027-01-02, pas encore jugé par le testeur |
| `03_essais_avant_accord.md` | refuser une conception non essayée (EX-33) | codé le 2027-01-02, pas encore jugé par le testeur |
| `04_reprise_au_demarrage.md` | repartir après un redémarrage (EX-28) ; **l'installation attend l'accord de Nico**, le reste non | à faire |
| `05_skills.md` | brancher le tout dans `/epic`, `/direction`, `/verifier`, et les leçons des audits | à faire |

## Règles communes
- **Jamais de `rm` avec une variable ou un `*`** (`rm -rf $T`, `rm -rf "$D"/*`, `rm *.log`) chez un agent. Claude Code demande alors confirmation, même avec tous les droits, et l'attend sans limite pour un agent en arrière-plan (documentation « permission-modes », lue le 2027-01-02). Deux codeurs du 04 s'y sont sans doute figés. Effacer par Python (`tempfile.TemporaryDirectory`, `shutil.rmtree`), ou par un chemin écrit en entier. Ne pas désactiver ce garde-fou. **À porter par le 05** dans les consignes de tous les agents (`/sprint-auto`, `/epic`, `/verifier`, `testeur`, `scrummaster`, `auditeur`).
- Interfaces : « Interfaces des outils » de `epic_outils/02_exigences.md`. Options, clés et codes de sortie ne changent pas.
- **Jamais un vrai message à Nico pendant un essai.** Essais sur un serveur local, par `ALERTES_DOSSIER` et `NTFY_SERVEUR`. Ne jamais afficher le contenu de `~/.config/alertes/canal`.
- Essais sur faux epics jetables (`tools/verif/depot_jetable.py`, sprint des preuves 01), jamais sur un vrai.
- Chaque exigence a son patch dans `epic_outils/coupures/` (sprint des preuves 02). Un tronçon qui retouche les mêmes lignes refait le patch ; au 05, vérifier que les cinq s'appliquent encore.
- **Rien ne se pose sur la machine hors du dépôt** (`~/.config`, service, démarrage) sans que Nico ait vu la ligne exacte et les droits, et dit oui. Son silence n'est pas un oui. Aucune exigence n'en a besoin : EX-28 se juge en `--essai`.

## Découvertes
- (01) Le nom du projet est celui du dossier du dépôt : `ntfy.py` lancé depuis une copie nommée autrement ne reconnaît plus « symbiose ». Sans effet depuis le vrai dépôt.
- (01) « docs/meta » s'écrit comme « oui/non » : `dire` y voit un chemin si le dossier existe à la racine du dépôt. Un chemin de deux mots, sans extension ni `_`, qui part d'ailleurs, passe encore. Les liens web passent.
- (01) `suivant.py` refuse (sortie 2) un état hors de la liste du gabarit ; « Dépend de » vide vaut « tous ceux d'avant », comme la colonne absente.
- (01) Un sprint `bloqué` sans ligne dans « Questions à Nico » n'envoie aucun message : au 05, `/epic` doit écrire la question en même temps que l'état.
- (02) Claude Code ajoute parfois des lignes de service après le dernier échange [3 des 400 derniers journaux, 2027-01-02] : `guette.py` juge la fin sur la dernière ligne `user` ou `assistant`, pas sur la dernière ligne tout court.
- (02) Un agent coupé par la limite d'usage (`stop_sequence`, erreur `rate_limit`) [3 cas sur 400 journaux] n'est pas « fini » : il est signalé muet, et c'est voulu. Au 05 : regarder si la limite est levée avant de lancer un remplaçant.
- (02) Pour le 05 : un agent fini puis relancé par message garde son ancien `end_turn` tant qu'il n'a rien écrit ; surveillé seul à cet instant, il passe pour fini. Lancer `guette.py` une fois sa première ligne écrite. Après une alerte, relancer la surveillance sans l'agent signalé, sinon elle le redit aussitôt.
- (03) Une jumelle se déclare en citant l'autre exigence (« jumelle : EX-n »), dans un champ de l'une ou de l'autre ; elle se joue dans `full` ou `propre`, sans temps imposé. Écrit dans le gabarit.
- (03) Les avertissements lisent des mots : une plante citée par son nom (« 5 % des plantains ») ou un temps forcé écrit autrement leur échappe. Essayés sur l'epic Sous-sol, clos : EX-48 est bien signalée (part sans minimum), EX-46 et EX-47 aussi (temps imposé).
- (03) Une date ou un identifiant seuls ne comptent pas comme une mesure. Le tiers se compte sur les nouveautés de preuve machine ou image ; celles que Nico juge n'ont pas le champ.
- (03) Pour le 05 : `/epic` §2 doit lancer `controle.py essais` avant de demander l'accord ; rien ne l'appelle encore. `/verifier` ne doit pas le lancer sur un epic accordé avant.

## §REPRISE
Tronçon 01 codé et essayé sur faux epics et serveur local : `tools/verif/suivant.py`, `exigences.lire_sprints` et `questions_en_attente`, `ntfy.py` (`ALERTES_DOSSIER`, `NTFY_SERVEUR`, refus), gabarit `00_epic.md`, patches EX-10 et EX-12. Golden `5c8dec87…` inchangé. `relance.py` (04) attrape les mêmes erreurs d'envoi que `suivant.prevenir`, sans citer leur texte : il contiendrait le nom du canal.

Tronçon 02 codé et essayé sur faux journaux : `tools/verif/guette.py` (journaux ou `--agent ID`), patch EX-11. Golden inchangé, tous les patches s'appliquent.

Tronçon 03 codé et essayé sur faux epics : `controle.py essais`, gabarit `02_exigences.md` (champ « Essayé »), patch EX-33. Golden inchangé, tous les patches s'appliquent. Prochain geste : tronçon 04.
