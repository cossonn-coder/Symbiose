# ③ Capteur de quota, arrêt propre, reprise

**Lire** : `CLAUDE.md`, `00_etat.md`, conception §6, `~/.claude/hooks/context-monitor.sh` et `context-warn.sh`.
**Golden** : intact. **Touche des fichiers hors dépôt** (`~/.claude/hooks/`), accepté par Nico le 2026-12-23 : en garder une copie avant modification.

## À faire
1. `context-monitor.sh` écrit aussi l'usage et la remise à zéro des fenêtres de 5 h et 7 jours, dans un fichier que toutes les sessions partagent. Champs absents → ne rien
   écrire, la barre d'état reste intacte. L'afficher aussi dans la barre.
2. `tools/verif/quota.sh` : dit « continuer » ou « s'arrêter, reprise à HH:MM », d'après l'usage, l'ancienneté du relevé et le coût en pourcentage du plus gros tronçon déjà
   vu. Relevé absent ou trop vieux → le dire, ne pas inventer.
3. Relever l'usage avant et après chaque tronçon, dans `00_epic.md`, pour calibrer la marge. Départ prudent.
4. Avertissement en cours de tronçon : sur le modèle de `context-warn.sh`, une seule fois par agent, sans rien bloquer.
5. Reporter la règle d'arrêt et de reprise dans `/epic`.

## À mesurer, pas à supposer
- La barre d'état se met-elle à jour pendant qu'un sous-agent travaille ?
- Le hook se déclenche-t-il dans un sous-agent, et avec quel `session_id` ?
Réponses et preuve dans `00_etat.md`. Si l'une est non : marge plus large avant de lancer, et le dire à Nico.

## Fini quand
Avec un relevé simulé (faible, haut, absent, périmé), `quota.sh` répond juste ; les deux scripts existants gardent leur comportement d'avant sur une entrée sans quota.
