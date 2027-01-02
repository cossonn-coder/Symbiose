# 02 — Le journal au pont (EX-22, EX-2)
Lire `00_etat.md`, la conception et le compte rendu du 01.

1. **Commande `journal_plantes`**, à côté de `parler` (`tools/simserver/vision_cmds.py`). Forme exacte dans « Interfaces des outils ». Sans vision : `lignes` vide, rien n'est calculé. Elle ne compte pas comme un survol (`noter_survol`) : sinon ouvrir le journal ferait monter la maîtrise de tout le jardin.
2. **Une ligne par plante vivante**, pots compris : nom, place, phrases, gravité, `depuis`. Gravité = le plus fort besoin dit. Tri : gravité décroissante, puis tuile et position. Une plante qui va bien a sa ligne, à la fin.
3. **La place** en mots : la tuile par son côté du monde (« au nord-est »), et la parcelle (« rang 3, colonne 7 »), comme ailleurs dans le jeu s'il existe déjà une façon de le dire.
4. **Depuis quand** (DEC-29) : chaque semaine, hors du moteur, noter pour chaque plante la semaine où chaque besoin a passé le seuil ; l'effacer quand il repasse dessous ou quand la plante meurt. Séparer pour cela l'intensité d'un besoin et la recherche du voisin en cause. But : 1 % du temps d'une semaine au plus [VM, `full`, semaine 30, graine 42]. Au-dessus, ne noter qu'une plante sur quatre chaque semaine et écrire « depuis environ ». Noter aussi sans vision, sinon le journal ne saurait rien du passé.
5. **Le texte** : la commande rend aussi la page entière, prête à coller : date du jeu, graine, nombre de plantes, puis une ligne chacune. C'est Python qui met en forme.
6. Version du pont et sa note.
7. **La garde du testeur** (`tools/verif/garde_testeur.py`) refuse toute commande Bash où un mot commence par « journal » : il ne pourrait pas essayer `journal_plantes` à la main. Laisser passer ce nom exact, et lui seul ; `journal.md`, `journal/` et `journal_archive/` restent refusés. Essayer les quatre cas. Trouvé par `sprint_outils_preuves`.

## Critères
EX-22 ; EX-2 mesurée avec le reste de l'epic. Golden inchangé. Test interne : une plante assoiffée puis arrosée perd sa date ; la mémoire de ces dates ne grandit pas avec les morts.
