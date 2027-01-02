---
name: audit-epic
description: >-
  Audite le travail d'un epic Symbiose : promesses tenues, choses disparues sans que Nico le sache, effet en
  jeu, justesse, propreté, solidité des preuves, efficacité, franchise. Compare le jeu d'avant et d'après
  par script, puis lance des auditeurs qui n'ont pas pris part au travail. Écrit un rapport rouge / jaune /
  vert avec ses preuves, ne corrige rien. Lancé par /epic quand tous les sprints sont conformes, avant la
  recette ; utilisable à la main, aussi en cours d'epic. Usage : /audit-epic <epic>
---

# /audit-epic — l'epic a-t-il été bien mené ?

`/verifier` répond « ce qui est écrit dans les exigences est-il tenu ? ». Ici on cherche ce que les exigences **ne disent pas** : ce qui a disparu,
ce qui est sale, ce qui ne sert à rien, ce que Nico ne sait pas. Demandé par Nico le 2026-12-24, après la perte du vent et de la chaleur (DEC-39).

**Tu es juge et partie** si tu as mené l'epic. Donc : les auditeurs notent, tu recopies leurs notes telles quelles, tu ne discutes pas dans leur rapport.

## 0. Argument
`<epic>` : nom ou dossier (`find sprints -maxdepth 4 -type d -name 'epic_<nom>'`). Des sprints pas `conforme` → audit d'étape, sur ce qui est fini : le dire en tête du rapport.

## 1. Le relevé
`python3 -B tools/verif/releve_epic.py <epic> > <epic>/audit/releve_<AAAA-MM-JJ>.md` (créer `audit/`). Il lit le jeu d'avant à la ligne **Départ** de `00_epic.md`.
Arbre sale : commiter ou laisser finir le travail en cours d'abord, sinon l'audit juge un jeu à moitié écrit.

## 2. Les auditeurs
Quota d'abord (`tools/verif/quota.sh <epic>`). Puis **deux agents `auditeur` neufs, en parallèle**, surveillés (`/epic`, « Agents et messages »), un par mission, « jeu » et « travail ». Agent absent de la session :
`general-purpose` avec le texte de `.claude/agents/auditeur.md` en consigne. Leur consigne contient **seulement** : le dossier de l'epic, la mission, les sprints à juger, le relevé,
le gabarit `.claude/skills/audit-epic/gabarit.md`, le fichier à écrire (`<epic>/audit/<AAAA-MM-JJ>_<mission>.md`). Jamais ton avis, ni ce que tu crois être un problème, ni ce que tu crois réglé.

## 3. Contre-vérifier
Rejouer toi-même la preuve de **chaque rouge**, et d'un vert par mission. Tu ne changes jamais une note. Preuve fausse ou introuvable : l'écrire dans la synthèse, à côté, avec la tienne.

## 4. La synthèse
`<epic>/audit/audit_<AAAA-MM-JJ>.md` : une ligne par axe (note, une phrase), puis tous les rouges, puis les jaunes en liste courte, puis « pas vérifié », puis « pour la prochaine fois ».
Commit de `audit/`. L'audit s'arrête là : il ne corrige rien.

## 5. La suite, dans /epic
- **Rouge** : se corrige avant la recette. C'est du code → le verdict « à corriger » du dernier sprint (`correction 1`). C'est une décision de Nico qui ne tient pas, ou une chose perdue → question
  à Nico, avec les options et le conseil (règle des 30 minutes de `/epic`). Corrigé → l'auditeur de cette mission, neuf, revérifie ce point seul.
- **Jaune** → `DETTE.md`, après avoir cherché si la dette existe.
- **Pour la prochaine fois** → la dette d'outillage de l'epic.

## 6. À Nico
Simple et court : la note de chaque axe, tous les rouges en clair (ce que ça change en jeu, ce qu'on fait), le nombre de jaunes, ce qui n'a pas été vérifié. Un axe rouge ne se présente jamais comme
« globalement bon ». Il lit cela **avant** de jouer la recette.

## Interdits
Noter soi-même le travail qu'on a mené ; adoucir ou retirer un constat ; corriger pendant l'audit ; dire « rien à signaler » d'un axe que personne n'a regardé.
