# ① Gabarits, agent testeur, skill `/verifier`

**Lire** : `CLAUDE.md`, `00_etat.md`, conception `docs/meta/outillage/conception_epic_scrummaster.md` (§4 et §5 font foi).
**Golden** : intact (aucun fichier de `data/code/` ni C# modifié).

## À faire
1. **Gabarits** sous `.claude/skills/epic/gabarits/` : `00_epic.md`, `01_cahier_des_charges.md`, `02_exigences.md`, remplis d'un exemple court et réaliste chacun.
   La table des exigences doit se lire par un script (une exigence = un bloc ou une ligne aux champs fixes) : le tronçon ④ s'en sert aussi.
2. **Client du pont** `tools/verif/client_pont.py` : lance `tools/sim_server.py` d'un dossier moteur donné (paramètre, défaut `data/code`), expose init / semaine /
   action / champ / snapshot, enregistre un run pour que plusieurs exigences le relisent. Aucun import du moteur. Le paramètre sert à viser une copie sabotée au ⑤.
3. **Contrôles mécaniques** `tools/verif/controle.py` : (a) aucun fichier de `verif/` n'importe `plants`, `world`, `fields`, `sim`, ni `tools.simserver`, ni ne lit leurs
   sources ; (b) exigences recevables (protocole complet, UC lié, sprint lié) et UC tous couverts ; (c) `verif/` inchangé depuis un commit donné.
4. **Agent** `.claude/agents/testeur.md` : ce qu'il lit, ce qu'il ne lit pas, ligne de base, verdicts, désaccords. Essayer un hook qui refuse la lecture des dossiers
   interdits ; s'il ne marche pas depuis l'agent, le dire dans `00_etat.md` et s'en tenir au contrôle (a) et à la consigne.
5. **Skill** `.claude/skills/verifier/SKILL.md` : `/verifier <epic> [sprint]`, deux modes (ligne de base ; vérification). Lance l'agent testeur, puis passe les contrôles
   lui-même, écrit `verif/verdicts_<date>_<etape>.md`, rend un résumé court.

## Pièges connus
- `CLAUDE.md` est chargé par les agents : il décrit le moteur en gros. Toléré ; l'interdit porte sur le code et les consignes du codeur.
- Le premier `init` de `full` prend environ 4,5 s, une semaine environ 0,7 s en début de partie [VM, n=1] : graines en parallèle, scripts visant une minute.
- Un champ se demande par son nom exact (`humidite`, sans accent) ; `{"cmd": "fields"}` donne la liste.
- Lancer Python avec `PYTHONDONTWRITEBYTECODE=1`.

## Fini quand
Deux exigences d'exemple tournent par le client sur le jeu actuel, l'une qui passe, l'une qui échoue, et chaque contrôle (a) (b) (c) refuse un cas fautif fabriqué.
