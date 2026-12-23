# ② Agent scrummaster, skill `/epic`, raccords

**Lire** : `CLAUDE.md`, `00_etat.md`, conception (§3 fait foi), les skills `conception` et `sprint-auto`, les livrables de ①.
**Golden** : intact.

## À faire
1. **Agent** `.claude/agents/scrummaster.md` : quatre missions (cohérence des conceptions, ordre des sprints, relecture d'un kickoff contre le code, tri des
   découvertes), rapport court à chacune, interdits de la conception §5.
2. **Skill** `.claude/skills/epic/SKILL.md` : les quatre étapes, les deux accords explicites avant l'automatique, la boucle, les causes d'arrêt, la reprise à froid. Bref :
   renvoyer à `/conception` et `/sprint-auto` au lieu de recopier. E6 y est écrit en règles : carte d'abord, dossiers, questions par 3 sans limite de tours,
   liste de ce qui reste à trancher, récit de bout en bout avant de figer.
3. **Raccord `/conception`** : dans un epic, écrire les docs et kickoffs mais ne pas proposer `/clear` ni `/sprint-auto` ; repère de 100 échanges par tronçon.
4. **Raccord `/sprint-auto`** : dans un epic, points F5 versés aux use cases, retour à `/epic` à la fin ou sur échec bloquant, `verif/` interdit aux
   codeurs. **Hors epic, son comportement ne change pas.**

## Contraintes
- `/epic` et `/sprint-auto` vivent dans la session principale ; les codeurs, testeur et scrummaster sont des sous-agents. Jamais deux codeurs à la fois.
- Un sous-agent ne peut sans doute pas poser de question à Nico [doc résumée] : toute question passe par `/epic`.
- La lecture du quota est livrée en ③ : ici, écrire « lancer `tools/verif/quota.sh` ; absent ou muet = continuer en le disant ».
- Commits : un par étape de boucle ; attribution donnée par la session ; fichiers nommés un par un.

## Fini quand
Lecture à froid : un agent qui ne reçoit que `/epic` et un `00_epic.md` d'exemple sait dire l'étape suivante, pour chacune des quatre étapes et pour une reprise après coupure.
