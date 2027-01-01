# 04 — Repartir après un redémarrage (EX-28 ; DEC-26 ; D203 b)
Lire `00_etat.md`, la conception, DEC-26 dans `epic_outils/dossiers/01_mener_seul.md`, et « Interfaces des outils ».

## Ce qu'on sait de la machine (2027-01-01)
- `loginctl` : `Linger=yes`. Les services de l'utilisateur démarrent donc avec la machine, sans connexion. Aucun droit d'administrateur nécessaire.
- Les sessions ont aujourd'hui leurs droits par le réglage de Claude Code (`permissions.defaultMode`), pas par une option de la commande. Lancer `claude` dans le dossier du projet donne donc les mêmes droits. **Décidé par Nico : les mêmes, rien de plus.** N'ajouter aucune option de droits à la commande.

## À faire
1. **`tools/verif/relance.py`** :
   - il regarde tous les `epic_*` sous `sprints/`, hors `_clos` : ligne « Étape » à 3, les deux accords donnés, et `suivant.py` qui rend un sprint. Alors seulement il y a de quoi repartir ;
   - au plus trois relances par jour, comptées dans `~/.local/state/relance_epic.json` (`RELANCE_ETAT` pour les essais) ;
   - il ne lance rien si une session tmux du même nom existe ;
   - il attend le réseau, deux minutes au plus ;
   - il lance UNE session, même pour plusieurs epics : `tmux new-session -d -s direction -c <dépôt> claude "/direction"` ;
   - un message à chaque relance et à chaque refus pour cause de limite, par `ntfy.dire` ; rien quand il n'y a rien à faire ;
   - `--essai` : ne lance rien, n'envoie rien, n'attend pas le réseau, écrit ce qu'il ferait. Le compteur avance quand même dans le fichier d'essai, sinon la limite ne se teste pas.
2. **Service** : `tools/verif/relance_epic.service`, modèle pour `~/.config/systemd/user/`, `Type=oneshot`, `RemainAfterExit=yes`, `WantedBy=default.target`. tmux doit survivre à la fin du script : vérifier (`KillMode=process`). `PATH` du service : `claude` et `tmux` sont dans `/usr/bin`.
3. **Installer** : copier le modèle et l'activer (`systemctl --user enable`), sans le démarrer. Nico l'a accordé (DEC-26, droits le même jour). Le rapport lui donne la commande lancée et celle qui l'annule (`systemctl --user disable relance_epic`).
4. Essai réel sans redémarrer : le service, avec une commande inoffensive à la place de `claude` et des dossiers jetables, ouvre bien une session tmux qui lui survit. Ne jamais ouvrir une vraie session `claude` pendant l'essai. Ne pas redémarrer la machine.

## À vérifier
Une coupure en plein travail laisse l'arbre sale : `/epic`, « Reprise après une coupure », s'en charge. Une session Claude demande-t-elle, à l'ouverture, une confirmation qui la laisserait bloquée ? Chercher dans la documentation ; si c'est possible, le message envoyé à Nico le dit.

## Critères
EX-28. `EX-28.patch` : l'étape de l'epic n'est plus regardée.
