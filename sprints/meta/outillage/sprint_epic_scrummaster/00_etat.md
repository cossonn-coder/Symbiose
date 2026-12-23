# Sprint EPIC + SCRUMMASTER (D196) — carnet de conception

**Phase A : en conversation, RIEN n'est figé.** Ouvert le 2026-12-23. Priorité n° 1 de Nico.

## Demandé par Nico (2026-12-23)
1. Cahier des charges, use cases à valider, spécifications, exigences à vérifier.
2. Plusieurs conceptions pensées **ensemble et intégralement**, figées toutes, avant le premier sprint.
3. Un **agent scrummaster** qui coordonne et facilite la création des conceptions, puis les ordonne.
4. Un **skill `epic`** qui enchaîne les sprints ; chacun vérifie ses exigences.
5. À la fin, Nico **joue les use cases et valide l'epic**. Donc pas de F5 entre les sprints.
But : ne plus dériver dans des sous-projets.

## Constats
- Dérive réelle : récolte (D137) → Vigueur (D192) → racines (D195) → eau du sol suspendue, 1er volet de D187. Le sprint eau du sol a été
  figé puis suspendu le même jour : figé seul, il ignorait les racines.
- `/conception` fige UN sprint, `/sprint-auto` exécute UN sprint. Rien au-dessus. Aucun `.claude/agents`.
- `/sprint-auto` s'arrête déjà sur un échec bloquant : golden imprévu, build rouge, décision non prévue.
- Coût d'un sprint : 33 à 125 M de tokens bruts, médiane 53 M [n=12 derniers runs mesurés, surtout des relectures de contexte].
- Agents : un sous-agent peut en lancer d'autres, trois niveaux au plus [résumé de la doc, à essayer] ; il ne peut PAS poser de question à Nico
  [résumé de la doc, à essayer]. Donc le dialogue reste dans le skill, le scrummaster est un contrôleur au regard neuf.
- Un kickoff écrit longtemps avant son exécution vieillit : le code a bougé (mémoire `feedback_kickoff_prescription_verifiee`).

## Modèle proposé (PAS validé)
Un seul skill, `/epic <sujet>`, qui lit l'état et reprend à la bonne étape :
1. **Cadrer** : cahier des charges (but, dedans, dehors) + use cases joués par Nico. Porte : accord de Nico.
2. **Concevoir** : la liste des conceptions, menées ensemble avec la méthode de `/conception`, exigences numérotées. Contrôle de cohérence par le
   scrummaster. Porte : accord de Nico, tout est figé d'un coup.
3. **Dérouler** : `/sprint-auto` sprint après sprint. Après chacun, le scrummaster vérifie les exigences avec leur preuve et trie les découvertes.
4. **Recette** : Nico joue les use cases. Un use case raté se corrige dans l'epic ; le reste va en dette.

- **Exigence** : un numéro, une phrase vérifiable, le use case servi, le sprint qui la livre, la preuve (test, mesure, F5), l'état.
- **Scrummaster** (`.claude/agents/scrummaster.md`) : relit, ordonne, vérifie, trie. N'écrit pas de code, ne change pas une décision.
- **Tri d'une découverte** : bloque une exigence → dans l'epic ; sinon → une ligne de dette, lue après l'epic. Jamais un nouveau sprint d'elle-même.
- Dossier `epic_<nom>/` : `00_epic.md` (état), `01_cahier_des_charges.md` (use cases), `02_exigences.md`. Les sprints restent à leur place.
- Pas de tronçon vue Godot : c'est de l'outillage de développement (exception à la règle permanente, à signaler).

## Questions ouvertes (posées le 2026-12-23)
- Q1 : que fige-t-on ? Reco : décisions et exigences figées ; le détail technique d'un kickoff est relu juste avant son sprint.
- Q2 : que faire si une découverte contredit une décision figée ? Reco : arrêt et question à Nico ; tout le reste continue sans lui.
- Q3 : premier epic = le sous-sol (racines, champignons, eau, relève des vivaces) ? Reco : oui.

## §REPRISE
Lire `CLAUDE.md` et ce carnet. Reprendre aux réponses Q1-Q3, puis figer : skill, agent, gabarits, essai à blanc sur le premier epic.
