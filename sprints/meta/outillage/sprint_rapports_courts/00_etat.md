# Sprint RAPPORTS COURTS — état
**Accord de Nico le 2026-12-30** (« oui ») : petit sprint d'outillage, quatre points et pas plus, joué à la reprise de l'epic Sous-sol, AVANT le tronçon 05 de la relève.
**Pourquoi** : le collage de 162 ans fait 247 Ko, presque tout en chronique ; il ne dit pas quelle version tourne ; `hors_tick` mêle le joueur et l'automate, sans âge ; la mémoire est un pic sans détail.
Cas d'essai réel : `sprints/champs/sol/epic_sous_sol/mesures/resultats/rapport_nico_162ans.txt`. Second cas, version à jour, 22 ans : `rapport_nico_22ans_1bdc3c23.txt`, même dossier.

| Tronçon | Golden | État |
|---|---|---|
| `01_moteur_du_rapport.md` | INCHANGÉ (`cb09c404…`) | codé le 2026-12-30, à relire et commiter |
| `02_mesures_du_sous_sol.md` | INCHANGÉ (`cb09c404…`) | codé et mesuré le 2026-12-30, à relire et commiter |
| `03_vue_maj_c.md` | INCHANGÉ | à faire |

**Hors du sprint** : vider le journal de l'automate, épargner les jeunes arbres, réparer les pages de dessin, les suites rouges (D199). Ces constats se trient avec l'epic.
**À la fin** : journal, `BACKLOG.md`, puis reprise de l'epic au tronçon 05.

## §REPRISE
**Tronçons 01 et 02 codés le 2026-12-30, prochain : 03 (vue C#).** Le 02 (page « sous-sol », même page sur la VM, comparaison de deux parties) a été ajouté le 30/12, accord de Nico (« oui »), aux quatre points du départ ; la vue est le 03.

**Ce que le pont dit maintenant (0.6.57)** :
- `init.lancement` et `perf_report.lancement` = `{commit, date}` : `"3526499b"` ou `"inconnu"`, `"2026-12-30 11:05"` (heure locale). Constante `LANCEMENT` de `tools/simserver/lancement.py`, lue au démarrage du serveur. Les fichiers modifiés et non commités ne se voient pas.
- `perf_report.chronique` = `{resume, texte, brut}`. `resume` : la page, déjà en-tête compris ; `texte` : le détail, inchangé.
- `chronique.brut` = `{annees, en_cours, registre}`. Neuf : `en_cours` (année entamée, avec sa `semaine` ; `null` juste après une clôture) et `morts_jeunes` dans chaque bilan (moins d'un an, même forme que `morts`).
- Causes `joueur` et `automate` ; `hors_tick` n'existe plus que dans les rapports rangés avant.
- `perf_report.memoire` = `{pic_mo, actuelle_mo, listes: {automate_journal, journal, player_seed_bank}}`. `rss_mo`, ailleurs, reste le pic.

**Pour le 03, les clés neuves du 02 (pont 0.6.58)** :
- `perf_report.sous_sol` = `{texte, brut}`. `texte` : la page entière, en-tête compris, à coller telle quelle après `chronique.resume`, une ligne vide entre les deux. 4 Ko au plus.
- **Le second fichier à écrire** est exactement `{"chronique": <chronique.brut>, "sous_sol": <sous_sol.brut>}`, sans rien retoucher : c'est ce que lit `tools/comparer_parties.py`, qui refuse tout autre fichier. Sur la VM, `tools/chronique_run.py` l'écrit déjà (`partie.json`, avec `sous_sol.txt`).
- `sous_sol.brut` = `{conditions, colonnes, releves}`, un relevé par saison ; `releves[].arbres` et `.releve` sont des lignes de tableau, leurs noms de colonnes sont dans `colonnes`.

**Pour le 03** : aucun lecteur C# de `hors_tick` ; la vue d'aujourd'hui marche sans changement avec le pont 0.6.57.

**Mesures** : résumé du cas de 162 ans 4,2 Ko au lieu de 247 [refait depuis le texte collé, 148 bilans sur 161, morts de moins d'un an supposées] ; cas fabriqué de 160 ans, plus lourd, 4977 octets. `full`, graine 42, trois ans avec l'automate : monde identique avant et après, bit à bit.
**À savoir** : `journal` (le carnet) est borné à 200 entrées par joueur, il ne grossit pas ; il reste compté, comme témoin. Au bout de ces trois ans : journal de l'automate 14 508 entrées, banque de graines 669 [une partie].

## Tronçon 02 : ce qu'il faut savoir
**Fichiers** : `tools/simserver/sous_sol_mesures.py` (relève), `sous_sol_page.py` (texte et séries), `tools/comparer_parties.py`, `tests/test_mesures_sous_sol.py`.
**Comparer** : `python3 -m tools.comparer_parties --avant A.json B.json --apres C.json` depuis `data/code/`.
**Écarts au kickoff** :
- `racines_de` ÉCRIT (elle refait la liste de la plante et peut ajouter une cellule) : la mesure relit les racines que le tick vient de poser. Preuve par l'absurde : avec `racines_de` à la place, le test « lire sans écrire » rougit.
- `eco.coupes` : `None` = jamais bêchée, 0 = à l'instant, puis +1 par semaine. Ce sont les semaines depuis la DERNIÈRE bêche.
- `cause_bilan` est presque toujours vide pour un arbre debout. La page y ajoute ce qui l'a bridé la dernière semaine (`limitant`) et le minéral qui lui manque.
- Une année se juge sur son ÉTÉ. L'eau, la soif et l'étouffement du tableau excluent la tuile de la mare. Le pourpre se lit aux quatre saisons : il culmine l'hiver, l'été seul le sous-estimerait.
- Le tableau de la page montre 13 lignes, et le détail 3 arbres, faute de place ; `comparer_parties` montre les 22 mesures, le brut garde tout.
**Limites** : les pots ne sont pas comptés ; « prise » = densité de 1 % ou plus ; aucune parcelle n'est bêchée sans joueur ni automate, donc ces parties ne disent rien d'UC-5.
**Preuve « lire sans écrire »** : 104 semaines de `full`, graine 42, avec et sans la page : le pont identique chaque semaine, et l'état entier du jeu, caches compris, identique toutes les 4 semaines [26 empreintes]. Le témoin (deux fois le même code) est identique aussi ; il a fallu remplacer les clés de `LightField.received`, qui sont des adresses mémoire et changent à chaque lancement.
**Coût** : 0,97 à 1,03 % du pas la dixième année, 16 à 18 ms par semaine de jeu [`full`, trois parties en parallèle], pour 3 % permis : aucun relevé n'est espacé.
**Poids** : le brut prend environ 20 Ko par année de jeu, 0,5 Mo pour 25 ans, soit ~3 Mo pour 160 ans [extrapolé de 25 ans]. À savoir pour le 03 : c'est la réponse du pont à la touche du rapport qui grossit d'autant.

## La première mesure : 25 ans de `full`, sans automate
Graines 42, 7 et 2026, dans `sprints/champs/sol/epic_sous_sol/mesures/resultats/` : `partie_25ans_<graine>.json` (bruts) et `sous_sol_25ans_<graine>.txt` (pages). Commit `3d66bd8b` plus les fichiers de ce tronçon, qui ne touchent pas au moteur. Les fourchettes vont de la plus petite à la plus grande des trois parties [n=3, une par graine].
- **Relève, à dix ans** : 34 à 35 des 36 espèces de vivaces et d'arbres posées sont encore là, 16 ou 17 avec un pied de moins d'un an. Des 62 pieds posés, il reste 20 ou 21 : les 14 arbres, et 6 ou 7 autres plantes.
- **Relève, à vingt-cinq ans** : 26 à 29 espèces sur 36, 12 à 13 des 14 arbres posés. Achillée, armoise, lavande, thym et trèfle ont disparu dans les trois parties.
- **Une espèce prend de la place** : la plus nombreuse fait 10 à 11 % des plantes l'an 1, 17 à 18 % l'an 10, 31 à 49 % l'an 25. Ce n'est pas la même partout : ortie (42), violette (7), bambou (2026).
- **Le pourpre** : l'hiver de l'an 10, 69 à 81 % des plantes en feuilles sont pourpres, et 37 à 57 % ont le signe au-dessus de 90 %. L'an 25 : 44 à 61 %, et 19 à 31 %. L'été de l'an 10 : encore 31 à 44 %.
- **Phosphore et azote** : le phosphore est le seul minéral qui freine un arbre, dans 21 à 25 % des relevés d'arbres. L'azote s'amasse au fond : 25 à 26 % d'une terre du haut au repos l'an 1, 145 à 174 % l'an 10, 222 à 372 % l'an 25.
- **Eau** : hors de la mare, 2 % des plantes au plus étouffent la pire semaine des 25 ans. La soif dépend beaucoup de la graine : 2 à 32 % des plantes l'été de l'an 25.
- **Champignons** : le parasite va de 3 à 5 % des parcelles l'an 1 à 9 % (42), 23 % (2026) et 45 % (7) l'an 25.
- **Racines hors de la tuile** : 23 à 27 % des racines des arbres [moyenne de tous les relevés, allée, voisine et ceinture ensemble].
- **Non mesuré** : la bêche (UC-5), aucune parcelle n'a été bêchée.
