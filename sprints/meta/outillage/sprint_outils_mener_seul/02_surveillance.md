# 02 — Repérer un agent figé (EX-11 ; D203 i, m)
Lire `00_etat.md`, la conception, et « Interfaces des outils » dans `epic_outils/02_exigences.md`.

## Ce qu'on sait
Trois codeurs et un auditeur se sont figés pendant l'epic Sous-sol ; l'un a coûté 3 h 19. Chaque fois, une commande n'a jamais démarré ; une fois, c'était la dernière de trois lancées ensemble. Un script d'essai a réveillé deux fois l'orchestrateur :
```bash
# D = dossier `subagents` de la session ; arguments = numéros d'agents
while [ $SECONDS -lt $fin ]; do sleep 60
  for a in "$@"; do f=$D/agent-$a.jsonl; [ -f "$f" ] || continue
    age=$(( $(date +%s) - $(stat -c %Y "$f") ))
    [ $age -gt ${SEUIL:-1200} ] && { echo "agent $a muet depuis $((age/60)) min"; exit 0; }
  done; done
```
Un agent écrit une ligne dans son journal à chaque échange. Une commande au premier plan dure dix minutes au plus : vingt minutes de silence ne sont donc pas un travail long.

## À faire
**`tools/verif/guette.py`** : reprend ce script.
- Il prend des chemins de journaux, ou `--agent ID`, cherché sous `~/.claude/projects/*/*/subagents/agent-ID.jsonl`.
- Un agent FINI n'est pas figé : sa dernière ligne est un message `assistant` avec `stop_reason` à `end_turn` [59 des 60 derniers journaux, 2027-01-02 ; le dernier était encore en route]. Ne lire que la fin du fichier, jamais le reste : il peut peser plusieurs mégaoctets.
- Un journal qui n'existe pas encore : compter le silence depuis le lancement de la surveillance.
- Il s'arrête au premier muet, quand tous ont fini, ou à la durée maximale (3 h).
- Seuil par `--seuil` en secondes, 1200 par défaut ; il regarde toutes les 60 s, ou tous les dixièmes du seuil si c'est plus court, pour que l'essai tienne en quelques secondes.

## Critères
EX-11. En plus : un journal fini puis silencieux n'est jamais signalé. `EX-11.patch` : le silence n'est plus mesuré.
