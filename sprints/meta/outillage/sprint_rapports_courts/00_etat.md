# Sprint RAPPORTS COURTS — état
**Accord de Nico le 2026-12-30** (« oui ») : petit sprint d'outillage, quatre points et pas plus, joué à la reprise de l'epic Sous-sol, AVANT le tronçon 05 de la relève.
**Pourquoi** : le collage de 162 ans fait 247 Ko, presque tout en chronique ; il ne dit pas quelle version tourne ; `hors_tick` mêle le joueur et l'automate, sans âge ; la mémoire est un pic sans détail.
Cas d'essai réel : `sprints/champs/sol/epic_sous_sol/mesures/resultats/rapport_nico_162ans.txt`. Second cas, version à jour, 22 ans : `rapport_nico_22ans_1bdc3c23.txt`, même dossier.

| Tronçon | Golden | État |
|---|---|---|
| `01_moteur_du_rapport.md` | INCHANGÉ (`cb09c404…`) | codé le 2026-12-30, à relire et commiter |
| `02_mesures_du_sous_sol.md` | INCHANGÉ (après le tick) | à faire |
| `03_vue_maj_c.md` | INCHANGÉ | à faire |

**Hors du sprint** : vider le journal de l'automate, épargner les jeunes arbres, réparer les pages de dessin, les suites rouges (D199). Ces constats se trient avec l'epic.
**À la fin** : journal, `BACKLOG.md`, puis reprise de l'epic au tronçon 05.

## §REPRISE
**Tronçon 01 codé le 2026-12-30, prochain : 02.** Le 02 (page « sous-sol », même page sur la VM, comparaison de deux parties) a été ajouté le 30/12, accord de Nico (« oui »), aux quatre points du départ ; la vue est le 03.

**Ce que le pont dit maintenant (0.6.57)** :
- `init.lancement` et `perf_report.lancement` = `{commit, date}` : `"3526499b"` ou `"inconnu"`, `"2026-12-30 11:05"` (heure locale). Constante `LANCEMENT` de `tools/simserver/lancement.py`, lue au démarrage du serveur. Les fichiers modifiés et non commités ne se voient pas.
- `perf_report.chronique` = `{resume, texte, brut}`. `resume` : la page, déjà en-tête compris ; `texte` : le détail, inchangé.
- `chronique.brut` = `{annees, en_cours, registre}`. Neuf : `en_cours` (année entamée, avec sa `semaine` ; `null` juste après une clôture) et `morts_jeunes` dans chaque bilan (moins d'un an, même forme que `morts`).
- Causes `joueur` et `automate` ; `hors_tick` n'existe plus que dans les rapports rangés avant.
- `perf_report.memoire` = `{pic_mo, actuelle_mo, listes: {automate_journal, journal, player_seed_bank}}`. `rss_mo`, ailleurs, reste le pic.

**Pour le 02** : `resumer(brut, lancement)` (`chronique_resume.py`) est pure, elle refait la page depuis un JSON ; `ARBRES` y donne les clés d'arbres. La graine est dans `game_state["seed"]`, mais **le nom du monde (`config`) n'est gardé nulle part** : à retenir dans `cmd_init`. Le nombre de semaines jouées avec l'automate n'est pas compté non plus ; l'endroit est `Chronique.apres_automate`. `commands.py` est à 289 lignes de code : peu de place.
**Pour le 03** : aucun lecteur C# de `hors_tick` ; la vue d'aujourd'hui marche sans changement avec le pont 0.6.57.

**Mesures** : résumé du cas de 162 ans 4,2 Ko au lieu de 247 [refait depuis le texte collé, 148 bilans sur 161, morts de moins d'un an supposées] ; cas fabriqué de 160 ans, plus lourd, 4977 octets. `full`, graine 42, trois ans avec l'automate : monde identique avant et après, bit à bit.
**À savoir** : `journal` (le carnet) est borné à 200 entrées par joueur, il ne grossit pas ; il reste compté, comme témoin. Au bout de ces trois ans : journal de l'automate 14 508 entrées, banque de graines 669 [une partie].
