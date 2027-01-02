# 04 — Repartir après un redémarrage (EX-28 ; DEC-26 ; D203 b)
Lire `00_etat.md`, la conception, DEC-26 dans `epic_outils/dossiers/01_mener_seul.md`, et « Interfaces des outils ».

## Ce qu'on sait de la machine (2027-01-01)
- `loginctl` : `Linger=yes`. Les services de l'utilisateur démarrent donc avec la machine, sans connexion. Aucun droit d'administrateur nécessaire.
- Les sessions ont aujourd'hui leurs droits par le réglage de Claude Code (`permissions.defaultMode`), pas par une option de la commande. Lancer `claude` dans le dossier du projet donne donc les mêmes droits : `bypassPermissions`, c'est-à-dire tout, sans demander, avec le compte de Nico et sans administrateur. **Décidé par Nico : les mêmes, rien de plus.** N'ajouter aucune option de droits à la commande.

## À faire
1. **`tools/verif/relance.py`** :
   - il regarde tous les `epic_*` sous `sprints/`, hors `_clos` : ligne « Étape » à 3, les deux accords donnés, et `suivant.py` qui rend un sprint. Alors seulement il y a de quoi repartir ;
   - au plus trois relances par jour, comptées dans `~/.local/state/relance_epic.json` (`RELANCE_ETAT` pour les essais) ;
   - il ne lance rien si une session tmux du même nom existe ;
   - il attend le réseau, deux minutes au plus ;
   - il lance UNE session, même pour plusieurs epics : `tmux new-session -d -s direction -c <dépôt> claude "/direction"` ;
   - accords : une date après « cadre », une autre après « conception », chacune avant le « ; » suivant. Deux écritures existent : « cadre le 2026-01-05 » et « cadre : **oui, le 2027-01-01** (…) » ;
   - un message à chaque relance et à chaque refus pour cause de limite, par `ntfy.dire` ; rien quand il n'y a rien à faire ;
   - `--essai` : ne lance rien, n'envoie rien, n'attend pas le réseau, écrit ce qu'il ferait. Le compteur avance quand même dans le fichier d'essai, sinon la limite ne se teste pas.
2. **Service** : `tools/verif/relance_epic.service`, modèle pour `~/.config/systemd/user/`, `Type=oneshot`, `RemainAfterExit=yes`, `WantedBy=default.target`. tmux doit survivre à la fin du script : vérifier (`KillMode=process`). `claude` et `tmux` sont dans `/usr/bin`. `dotnet` est dans `~/.dotnet`, ajouté par `~/.bashrc` pour les seuls terminaux : le service doit donner lui-même `PATH` et `DOTNET_ROOT`, sinon la session relancée ne peut pas compiler le C#.
3. **Ne pas installer.** Le codeur n'écrit rien dans `~/.config` et ne lance aucun `systemctl --user enable`. DEC-26 a accordé l'idée et les droits ; Nico doit encore voir la ligne exacte (`00_epic.md`, §REPRISE). Le codeur écrit dans `00_etat.md`, sous « À montrer à Nico », prêt à recopier :
   - ce qui serait posé : le texte entier du service, et son emplacement `~/.config/systemd/user/relance_epic.service` ;
   - les commandes : `cp tools/verif/relance_epic.service ~/.config/systemd/user/`, puis `systemctl --user enable relance_epic`, sans démarrer ;
   - ce qui part au démarrage : `relance.py`, puis la ligne `tmux … claude "/direction"` telle quelle ;
   - les droits, comme ci-dessus ; trois relances par jour au plus ;
   - pour annuler : `systemctl --user disable relance_epic`, puis effacer le fichier.
   Le chef d'orchestre le montre à Nico **dans la conversation** (la ligne contient un chemin, `ntfy.py dire` la refuse ; par ntfy, seulement « une ligne à relire t'attend à l'écran »). Question dans « Questions à Nico », conseil commençant par « attendre » : jamais appliqué au bout de 30 minutes. Le sprint n'est pas `bloqué` pour autant : 05 et vérification continuent. Après son oui, le chef d'orchestre installe.
4. Essai réel sans redémarrer ni rien poser : un service passager, `systemd-run --user` avec les mêmes propriétés que le modèle, qui disparaît ensuite. Un faux `claude` (un simple `sleep`) en tête de `PATH`, `--racine` sur un dépôt jetable, `RELANCE_ETAT`, `ALERTES_DOSSIER` et `NTFY_SERVEUR` jetables, et `TMUX_TMPDIR` jetable pour ne pas toucher aux sessions de Nico. La session tmux s'ouvre et survit au script ; tout arrêter à la fin. Ne jamais ouvrir une vraie session `claude` pendant l'essai. Ne pas redémarrer la machine.

## À vérifier
Une coupure en plein travail laisse l'arbre sale : `/epic`, « Reprise après une coupure », s'en charge. Une session Claude demande-t-elle, à l'ouverture, une confirmation qui la laisserait bloquée ? Vu le 2027-01-02 : dossier déjà approuvé et avertissement des droits déjà passé dans les réglages de Claude Code. Chercher dans la documentation s'il en reste une autre ; si c'est possible, le message envoyé à Nico le dit.

## Critères
EX-28, en `--essai`, sans rien d'installé. `EX-28.patch` : les deux **accords** ne sont plus regardés. Couper l'étape seule ne se verrait pas : un epic en conception est déjà écarté par son accord manquant, et la coupure serait refusée.
