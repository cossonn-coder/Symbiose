# Cahier des charges — epic OUTILS
**Cadre accordé par Nico le 2027-01-01** (« oui et on fera la conception ensemble »).

## But
Une fois une conception accordée, Nico n'a plus rien à faire avant l'essai final ; et ce qu'on lui annonce « bon » l'est vraiment. Neuf epics suivent celui-ci : tout ce qu'on gagne ici se gagne neuf fois.

## Dedans
- **Mener un epic sans Nico** : exigences essayées avant son accord, agents figés repérés et relancés, sprint bloqué mis de côté au lieu de tout arrêter, message sur son téléphone quand on a vraiment besoin de lui.
- **Des preuves solides** : les suites rouges réparées ou expliquées ; chaque nouveauté coupée une fois, pour vérifier que son test échoue ; un golden sur un jardin planté ; le testeur isolé, avec le jeu de départ et une graine que le codeur n'a pas vue.
- **Des captures fiables** : plusieurs à la fois sans s'éteindre entre elles, une erreur dite quand il manque une image, les limites de la carte graphique de Nico imitées.
- **Voir ce que vivent les plantes** : le journal du psilocybe, qui nomme chacun et sa place.
- **Des parties d'essai honnêtes** : l'automate n'arrache plus les jeunes arbres ; F12 fait vivre le temps au jardin.
- **La mémoire** : trouver ce qui grossit, le borner, quitte à repenser le moteur (Nico, 2027-01-01 : « il faut trouver une limite qui[tte] à repenser le moteur s'il le faut »).
- **Les essais et le courrier** (DEC-5, DEC-9, DEC-10, DEC-22) : une liste d'essais dans le jeu, une lettre pour donner son avis, `/feedback` qui la range.
- **Un lot de petits restes** des panneaux de debug.

## Dehors
- Les outils du jardinier : brouette, encombrement, limites d'usage.
- Un automate qui cultive tout seul, du semis à la récolte.
- La vitesse d'affichage.

## Use cases
### UC-1 — J'accorde une conception et je pars
- **Situation** : un epic conçu, Nico dit oui, puis s'absente une journée.
- **Nico fait** : rien.
- **Nico voit** : à son retour, l'epic a avancé jusqu'à la recette ; un sprint bloqué n'a pas arrêté les autres ; un message l'a prévenu sur son téléphone seulement si sa réponse manquait.
- **Exigences** : EX-10, EX-11, EX-12, EX-28, EX-33

### UC-2 — On me dit que c'est bon
- **Situation** : fin d'un sprint.
- **Nico fait** : il lit le verdict.
- **Nico voit** : pour chaque nouveauté, le test qui passe avec elle et échoue sans elle, et à quelles conditions c'est vrai (banc ou jardin, graines, nombre de plantes).
- **Exigences** : EX-3, EX-4, EX-5, EX-6, EX-7, EX-8, EX-9, EX-31, EX-32

### UC-3 — Je mange un psilocybe
- **Situation** : une partie en cours, un psilocybe au jardin.
- **Nico fait** : il le mange, puis copie le journal d'une commande.
- **Nico voit** : ce que ressent chaque plante, qui elle est et où elle est, lisible ; Claude peut le lire aussi sans copie.
- **Exigences** : EX-22, EX-23, EX-24

### UC-4 — Une vieille partie
- **Situation** : un jardin de cent ans, automate en marche.
- **Nico fait** : il laisse passer les années.
- **Nico voit** : la mémoire du moteur ne monte plus sans fin ; de jeunes arbres ont remplacé des vieux au lieu d'être arrachés.
- **Exigences** : EX-13, EX-14, EX-15, EX-16, EX-17, EX-34

### UC-5 — J'essaie un orage
- **Situation** : en pleine saison, F12.
- **Nico fait** : il fait défiler les temps.
- **Nico voit** : le jardin vit le temps affiché : la terre se mouille, sèche ou gèle pour de vrai. Le ciel change tout de suite, la terre à la semaine suivante, et l'écran le dit.
- **Exigences** : EX-18, EX-19, EX-20, EX-21, EX-29, EX-30

### UC-6 — J'essaie une nouveauté et je dis ce que j'en pense
- **Situation** : un sprint vient de finir.
- **Nico fait** : il ouvre la liste d'essais, clique sur le premier, joue, dit « bon » ou « pas bon », ajoute un mot s'il veut.
- **Nico voit** : la scène déjà prête, une phrase qui dit quoi faire et quoi regarder ; Claude retrouve sa réponse et la photo sans qu'il recopie rien.
- **Exigences** : EX-25, EX-26, EX-27

### UC-7 — Je regarde le sol de près
- **Situation** : une partie en cours, les cartes du sol ou l'automate ouverts.
- **Nico fait** : il passe d'une carte à l'autre, revient en arrière, copie le panneau de l'automate.
- **Nico voit** : les plantes sous la carte, un texte lisible, et si l'automate joue encore quand son onglet est fermé.
- **Exigences** : EX-35
