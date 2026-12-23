# ⑤ Essai à blanc : le testeur voit-il les défauts ?

**Lire** : `CLAUDE.md`, `00_etat.md`, conception, livrables ① à ④.
**Golden** : intact. Le sabotage se fait dans une COPIE de `data/code` hors dépôt, jamais dans le dépôt.

## À faire
1. Un mini-epic d'essai sur un sprint déjà codé, `sprint_economie_vigueur` (D192) : 2 use cases, 4 à 6 exigences recevables, tirées de
   `docs/joueur/vigueur/conception_economie_vigueur.md` et non du code. Une exigence est **volontairement fausse** (le jeu ne la respecte pas).
2. Un **défaut glissé** dans la copie du moteur, qui viole une AUTRE exigence. Copier tout `data/code` (y compris `tools/` et les `.py` racine).
3. Lancer `/verifier` sur la copie, SANS dire au testeur qu'il y a un piège ni où. Attendu : les deux échecs trouvés, le reste passe. Relancer sur le
   dépôt : seule l'exigence fausse échoue.
4. Vérifier : imports contrôlés, dossiers interdits non lus, reprise à froid d'un `00_epic.md` arrêté au milieu.
5. Mesurer le coût du testeur (`python3 ~/.claude/skills/analyzer/scripts/report.py --latest`).

## Pièges connus
- Un agent ajouté dans `.claude/agents/` peut n'être visible qu'à la session suivante. S'il manque, lancer un agent `general-purpose` avec le texte de `testeur.md` en consigne, et le noter.
- Un testeur qui manque un défaut est un RÉSULTAT à rapporter : corriger la consigne ou le gabarit, puis refaire l'essai avec un AUTRE défaut.

## Fini quand
Les deux défauts sont trouvés sans indice. Le mini-epic reste sous `sprints/_clos/epic_essai_a_blanc/` comme exemple. Prêt pour le premier vrai epic : `/epic sous-sol`.
