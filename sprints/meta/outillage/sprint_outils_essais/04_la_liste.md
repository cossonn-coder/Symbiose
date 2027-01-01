# 04 — La liste d'essais (EX-27)
Lire `00_etat.md`, la conception, les comptes rendus précédents. Vue C#, et des fiches.

1. **La liste**, à l'écran d'accueil, à côté des bancs (`WorldView.Selecteur.cs`) : par sprint, le plus récent d'abord ; un signe pour « à faire », « bon », « pas bon ». Réponses gardées dans `user://essais.json`.
2. **Un clic ouvre la scène** : caméra sur le lieu, zoom de la fiche, un mot pendant l'attente. Le jeu reste en pause jusqu'au premier geste.
3. **Un bandeau** porte « fais » et « regarde », et trois boutons : « bon », « pas bon », « plus tard ». Il se replie. Il ne cache pas le lieu visé.
4. **« Bon »** envoie une lettre sans rien demander. **« Pas bon »** prend la photo et ouvre la feuille, pouce en bas déjà mis. Puis l'essai suivant est proposé d'un clic, sans repasser par l'accueil.
5. **Fiches** : une pour chaque exigence de preuve « Nico » de l'epic (EX-21, EX-24, EX-35), une pour les vieilles graines (note du carnet et signe), une pour les jeunes arbres épargnés, puis les points « à essayer » des chantiers 1 et 3 qui tiennent en une scène (listes : `sprint_petits_correctifs/00_etat.md`, `sprint_recolte_gardee/00_etat.md`). Ce qui n'y tient pas reste dans sa liste, avec la raison.
6. **`/epic` §4, `/sprint-auto` et `/conception`** : tout point à voir en jeu s'écrit désormais comme une fiche.
7. **Points pour la recette** dans `00_epic.md` : « ouvre la liste d'essais ».

## Critères
Build vert, EX-25 rejouée sur toutes les fiches. Captures : la liste, le bandeau, chaque scène à l'ouverture, regardées. EX-27 se joue par Nico.
