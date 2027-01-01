# EPIC OUTILS — état
**Étape** : 2. Concevoir, AVEC Nico
**Accords de Nico** : cadre : **oui, le 2027-01-01** (« oui et on fera la conception ensemble ») ; conception : en attente ; recette : en attente.
**Page** : https://claude.ai/artifact/TP5kDA5NJuut9MNeW7KUog, slug `d5a2e46e-2305-42d7-8ec1-9aa50418f96f`, privée
**Départ** : pas encore codé

« Outils » = NOS outils de travail (automatisme, tests, mesures, debug), pas ceux du jardinier. Mots de Nico : « l'outillage prime » (2026-12-03), D203, D213.

## Dettes liées
Proposé. Relevé du 2026-12-31 : D203, D199, D206, D213 et D170 lues en entier ; les autres par leur début et par la [répartition](../../../../docs/meta/backlog/repartition_dettes_2026-12-31.md), à lire en entier avant la conception.

| Dette | Dans l'epic ? | Pourquoi |
|---|---|---|
| D203 un epic va jusqu'à la recette sans Nico | dans | le cœur |
| D199 le filet de tests a des trous | dans | un « conforme » ne vaut que ce que valent les tests ; tous les epics suivants s'appuient dessus |
| D213 le psilocybe ouvre un journal des plantes | dans | Nico et moi lisons enfin la même chose |
| D218 (g) six suites rouges et un outil cassé | dans | même travail que D199 (a) |
| D210 (d) le test de la moutarde reste vert effet coupé | dans | cas d'école : couper l'effet doit faire échouer le test |
| D97 fichier de tests trop long | dans | on y touche avec D199 |
| D206 la mémoire du moteur grossit sans fin | dans (Nico, 2027-01-01) | trouver une limite, quitte à repenser le moteur |
| D170, désherbage seulement | dans | l'automate arrache les jeunes arbres : les parties d'essai de l'équilibre mentiraient |
| D138 (a) F12 peint le temps sans que le jardin le vive | dans | essayer un temps sans attendre la saison |
| D45, D80 (a), D81, D201 (i)(l) petits restes de debug | dans, en un lot | petits, même sujet |
| D36 (b) jouer plusieurs semaines d'un coup | en partie | mesurer d'abord ce qu'on y gagnerait ; coder seulement si ça vaut le coup |
| D164, D191 brouette et rangement | dehors (Nico, 2027-01-01) | outils du JARDINIER : epic Gestes, avec l'inventaire (D168) |
| D170, le reste (planter, commander, mener une culture) ; D171 | dehors | c'est du jeu, pas de l'outillage |
| D205 images par seconde | dehors | epic Ergonomie |
| D100, D101, D102 mesures de la faune et du phosphore | dehors | elles suivent les epics Faune et Champignons, qui changent ces parties |

## Sprints, dans l'ordre
Aucun : ils viennent avec la conception.

## Arrêts de l'epic
| N° | Quand | Durée | Raison | Nico nécessaire ? |
|---|---|---|---|---|

## §REPRISE
Cadre accordé le 2027-01-01. Étape 2, EN CONVERSATION avec Nico, qui l'a demandé : pas de conception menée seul puis présentée finie, malgré le mandat autonome, et pas de délai de 30 minutes. Carte écrite. Coder attend son accord sur la conception et la clôture de « Récolte gardée ».
**Décidé le 2027-01-01** : DEC-2 (ntfy), DEC-3, DEC-4, DEC-5 (liste d'essais dans le jeu), DEC-6, DEC-7 (l'alpha), DEC-8 (sauvegarde au chantier 12), DEC-9 (courrier et `/feedback`), DEC-12.
**Page** : refaite à la main à la demande de Nico, pour des gens qui découvrent la conception : `page/presentation.html`, publiée comme `index.html`. Ne PAS publier la sortie de `page_epic.py` à sa place. Il compte l'affiner en plusieurs tours : schéma hiérarchisé, une icône différente par idée, peu de texte.
**Décidé ensuite, même jour** : DEC-10 (courrier et `/feedback` dans cet epic), DEC-11 (journal : la semaine, une ligne par plante), DEC-13 (graines qui vieillissent, « pas trop sévère »).
**Les sept dossiers sont écrits.** Pris par Claude, sans effet en jeu : DEC-15, DEC-16.
DEC-14 prise : F12 agit sur le vrai jardin, tous les événements.
DEC-17 et DEC-18 prises (curseurs, durée, déblocage au palier transcendant).
**DEC-19 à DEC-21 prises** le 2027-01-01 (réponses par ntfy, texte des questions compris ; durées des graines).
**Critique faite** : `critique.md`, douze points ; dossier 08 ajouté (essais et courrier, sans dossier jusque-là).
**DEC-22 à DEC-24 prises** le 2027-01-01 (courrier ; automate qui épargne les jeunes arbres ; F12 compte pour la maîtrise, comme outil d'essai). Plus aucune question ouverte.
**Mémoire** : hausse expliquée aux quatre cinquièmes sans automate (conflits réglés, graines) ; chiffres dans `critique.md`. Borner les deux, plus le journal de l'automate.
**Nico ne lit plus la console, 2027-01-01 au soir, « jusqu'à nouvel ordre »** : tout lui dire par `ntfy.py dire`, questions et conseil compris, et garder une écoute en route. Les accords de conception et de recette attendent son retour à l'écran (DEC-19).
**ntfy** : à la reprise, lancer `python3 -B tools/verif/ntfy.py ecouter` en arrière-plan. Nico répond par là depuis le 2027-01-01 au soir.
**Ensuite** : reporter les points de la critique dans les dossiers et les use cases (un de plus, essais et courrier), `02_exigences.md` (essayées sur le jeu AVANT l'accord, c'est la leçon du sous-sol), tableau des sprints, scrummaster, page à republier (`page/presentation.html`), récit, accord.
