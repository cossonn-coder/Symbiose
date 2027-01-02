# Sprint OUTILS, MENER SEUL
**CLOS côté code le 2027-01-02**, vérifié le même jour, conforme. La reprise au démarrage est installée depuis le oui de Nico.
**Figé le 2027-01-01** avec l'[epic Outils](../epic_outils/00_epic.md). Conception : [`conception_mener_seul.md`](../../../../docs/meta/outillage/conception_mener_seul.md). Exigences : EX-10, EX-11, EX-12, EX-28, EX-33. Dette : D203. Outillage seul : golden et pont intouchés, rien à essayer en jeu, pas de tronçon vue.

| Tronçon | Quoi | État |
|---|---|---|
| `01_sprint_suivant_et_alerte.md` | choisir le sprint suivant, prévenir une fois (EX-10, EX-12) | codé le 2027-01-02, pas encore jugé par le testeur |
| `02_surveillance.md` | repérer un agent figé (EX-11) | codé le 2027-01-02, pas encore jugé par le testeur |
| `03_essais_avant_accord.md` | refuser une conception non essayée (EX-33) | codé le 2027-01-02, pas encore jugé par le testeur |
| `04_reprise_au_demarrage.md` | repartir après un redémarrage (EX-28) ; **l'installation attend l'accord de Nico**, le reste non | codé le 2027-01-02, pas encore jugé par le testeur ; rien d'installé |
| `05_skills.md` | brancher le tout dans `/epic`, `/direction`, `/verifier`, et les leçons des audits | fait le 2027-01-02, textes seulement |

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
- (04) Essai réel par service passager, faux `claude`, tmux et serveur jetables : la session s'ouvre dans le dépôt avec `/direction`, trouve `dotnet`, et survit à l'arrêt du service. Session déjà ouverte : rien, sans message. `claude` qui meurt aussitôt : message d'échec, sortie 2. Limite atteinte : message, rien d'ouvert. Serveur des messages injoignable : on part quand même après deux minutes (essai du codeur précédent, d'après son journal).
- (04) `--essai` ne regarde pas tmux : une session `direction` ouverte sur la machine fausserait le jugement d'EX-28.
- (04) Un epic au tableau illisible est écarté avec une ligne d'erreur, sans message à Nico ; les autres repartent.
- (04) Confirmations encore possibles malgré tous les droits (documentation « permission-modes », lue en partie le 2027-01-02, non essayées) : effacement jugé dangereux ; question posée par l'outil prévu pour cela ; fichier de réglages illisible ; proposition unique de passer en mode automatique. Connexion expirée et limite d'usage : rien trouvé dans les pages lues. Dans la session principale, celle de l'effacement peut être refusée d'office après deux minutes ; chez un agent en arrière-plan, elle attend sans limite.

- (05) Aucun réglage par agent ne cache les titres des commits : seul `includeGitInstructions` les retire, pour toute la session (documentation « sub-agents », lue le 2027-01-02). Écrit dans la consigne du testeur de les ignorer ; il les voit toujours.
- (05) `verdict.py --sprint` juge tous les sprints placés AVANT dans le tableau, même bloqués ou à faire. D'où la règle neuve de `/epic` : au lancement, la ligne du sprint monte juste après le dernier `conforme`.
- (05) « Commit de départ » garde le premier et ajoute les suivants : le contrôle de `verif/` lit le dernier, l'audit retrouve le vrai début.
- (05) Exigence en cause dès la ligne de base : son sprint passe `bloqué (à faire)`, les autres partent. L'ancien texte arrêtait tout.
- (05) Longueur en mots, avant → après : epic 2919 → 3612, direction 1179 → 1274, verifier 803 → 855, sprint-auto 1938 → 2012, audit-epic 607 → 614, testeur 811 → 901, scrummaster 654 → 692, auditeur 681 → 707.
- (05) Les six cas lus par un agent neuf : bon geste dans les six [un agent, une lecture]. Ses ambiguïtés corrigées ensuite, sans nouvelle lecture : quelle question règle le réveil, conseil qui ne change rien après deux corrections, place du remplaçant d'un agent figé, travail inexpliqué, suppression par ntfy.

## À montrer à Nico
**Accordé par Nico le 2027-01-02 à 05:39 (« oui », ntfy), installé et activé aussitôt, pas démarré.**

**Ce que ça fait.** Après un redémarrage de la machine, si un epic se déroulait et qu'il reste un sprint à mener sans toi, une session Claude se rouvre seule et reprend. Tu reçois un message à chaque fois. Trois relances par jour au plus ; ensuite, un message et rien d'autre.

**Ce qui serait posé** : un seul fichier, `~/.config/systemd/user/relance_epic.service` :
```ini
# Modèle pour ~/.config/systemd/user/relance_epic.service. Ne s'installe qu'après l'accord de Nico
# (sprint_outils_mener_seul, 04). Au démarrage de la machine, rouvre la session de l'epic en cours.
[Unit]
Description=Reprendre l'epic en cours après un redémarrage

[Service]
Type=oneshot
RemainAfterExit=yes
# Arrêter le service ne ferme pas la session tmux qu'il a ouverte.
KillMode=process
# Un service ne lit pas ~/.bashrc : mêmes chemins que le terminal de Nico (claude, dotnet).
Environment=PATH=%h/.dotnet:%h/.npm-global/bin:%h/.local/bin:/usr/local/bin:/usr/bin:/bin
Environment=DOTNET_ROOT=%h/.dotnet
Environment=DOTNET_CLI_TELEMETRY_OPTOUT=1
ExecStart=/usr/bin/python3 -B %h/Nextcloud/projects/symbiose/tools/verif/relance.py

[Install]
WantedBy=default.target
```

**Les commandes**, depuis le dossier du projet. Rien ne démarre tout de suite, seulement au prochain redémarrage :
```
cp tools/verif/relance_epic.service ~/.config/systemd/user/
systemctl --user enable relance_epic
```

**Ce qui part au démarrage** : `relance.py`, qui vérifie qu'il y a de quoi reprendre, puis lance cette ligne :
```
tmux new-session -d -s direction -c /home/nico/Nextcloud/projects/symbiose claude "/direction"
```

**Les droits** : les mêmes qu'aujourd'hui, rien de plus. La session fait tout sans demander, avec ton compte, sans droits d'administrateur. Ils viennent de ton réglage de Claude Code, pas de cette ligne.

**Aucun autre réglage à changer** : tes services démarrent déjà avec la machine, sans que tu te connectes (`Linger=yes`, lu le 2027-01-02).

**Ce que ça ne garantit pas** :
- La session relancée peut rester arrêtée sur une confirmation, même avec tous les droits. Exemple : un effacement avec une variable ou un `*`. C'est la cause probable du blocage de deux agents le 2027-01-02. Elle peut aussi attendre une connexion à ton compte. Le message te dit de regarder si rien ne bouge : `tmux attach -t direction`.
- Après un redémarrage, regarde cette session avant d'en ouvrir une autre : deux sessions travailleraient sur les mêmes fichiers.
- L'essai s'est fait avec un faux Claude, sans redémarrer la machine. La première vraie reprise sera le vrai test.

**Pour annuler** :
```
systemctl --user disable relance_epic
rm ~/.config/systemd/user/relance_epic.service
```
Il reste alors un petit compteur sans effet, `~/.local/state/relance_epic.json`.

## §REPRISE
Tronçon 01 codé et essayé sur faux epics et serveur local : `tools/verif/suivant.py`, `exigences.lire_sprints` et `questions_en_attente`, `ntfy.py` (`ALERTES_DOSSIER`, `NTFY_SERVEUR`, refus), gabarit `00_epic.md`, patches EX-10 et EX-12. Golden `5c8dec87…` inchangé. `relance.py` (04) attrape les mêmes erreurs d'envoi que `suivant.prevenir`, sans citer leur texte : il contiendrait le nom du canal.

Tronçon 02 codé et essayé sur faux journaux : `tools/verif/guette.py` (journaux ou `--agent ID`), patch EX-11. Golden inchangé, tous les patches s'appliquent.

Tronçon 03 codé et essayé sur faux epics : `controle.py essais`, gabarit `02_exigences.md` (champ « Essayé »), patch EX-33. Golden inchangé, tous les patches s'appliquent.

Tronçon 04 codé et essayé : `tools/verif/relance.py`, modèle `tools/verif/relance_epic.service`, patch EX-28 (sans les accords, les epics en attente repartent aussi). Golden `5c8dec87…` inchangé, tous les patches s'appliquent. **Rien d'installé.** « À montrer à Nico » a été montré dans la conversation (§REPRISE de l'epic) ; attendre son oui.

Tronçon 05 fait : `/epic`, `/direction`, `/verifier`, `/sprint-auto`, `/audit-epic`, les trois agents, gabarit `00_epic.md`. D203 fermée sauf (b) et deux épreuves faibles du Sous-sol. Golden `5c8dec87…` inchangé, tous les patches s'appliquent.

**Prochain geste** : `/verifier` l'epic sur ce sprint (EX-10, 11, 12, 28, 33).

## Vu pendant la vérification (à trier)
- `guette.py` croit fini un agent qui attend sa propre tâche de fond : son dernier message rend la main (testeur du 2027-01-02, 05:39). Il n'est plus surveillé ensuite.
- `ntfy.py` reconnaît le nom du projet au nom du dossier du dépôt : une copie nommée autrement laisserait passer le nom.
- `EX-12` ne teste pas une question qui contient le nom du projet.
