# EPIC OUTILS — état
**Étape** : 3. Dérouler : `sprint_outils_preuves` conforme, `sprint_outils_mener_seul` ensuite
**Accords de Nico** : cadre : **oui, le 2027-01-01** (« oui et on fera la conception ensemble ») ; conception : **oui, le 2027-01-01**, dans la conversation (« oui on fige ») ; recette : en attente.
**Page** : https://claude.ai/artifact/TP5kDA5NJuut9MNeW7KUog, slug `d5a2e46e-2305-42d7-8ec1-9aa50418f96f`, privée
**Départ** : `a05f3f60`

« Outils » = NOS outils de travail (automatisme, tests, mesures, debug), pas ceux du jardinier. Mots de Nico : « l'outillage prime » (2026-12-03), D203, D213.

## Dettes liées
Proposé. Relevé du 2026-12-31 : D203, D199, D206, D213 et D170 lues en entier ; les autres par leur début et par la [répartition](../../../../docs/meta/backlog/repartition_dettes_2026-12-31.md), à lire en entier avant la conception.

| Dette | Dans l'epic ? | Pourquoi |
|---|---|---|
| D203 un epic va jusqu'à la recette sans Nico | dans | le cœur |
| D199 le filet de tests a des trous | dans | un « conforme » ne vaut que ce que valent les tests ; tous les epics suivants s'appuient dessus |
| D199 (c) la faune dépend de l'ordre des tuiles | dehors | défaut du moteur, pas du filet ; aucun effet à graine égale |
| D206 (d)(e) pic de mémoire faux sous Linux, parties gardées jamais vidées | dans | `sprint_outils_limites` ; on ne vide que ce qui dépasse, Nico prévenu avant |
| D219 (c)(d)(g) tailles ratées de l'automate, onglet à 60 lignes, banc rouge | dans | (c) avec les limites, (d) avec les petits restes, (g) avec les suites rouges |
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
Accordé le 2027-01-01. Golden : aucun re-figeage prévu, sauf vérification de la seconde référence, neuve.

| Sprint | Dossier | État | Commit de départ | Dépend de |
|---|---|---|---|---|
| `sprint_outils_preuves` | DEC-25 en premier ; thèmes 3 et 4 ; D199 sauf (c), D219 (g), D218 (g), D210 (d), D97 | conforme | `23d976a7` | rien |
| `sprint_outils_mener_seul` | thèmes 1 et 2 ; D203 | conforme | `acc9a030` | `sprint_outils_preuves` |
| `sprint_outils_limites` | thème 6, et l'automate du thème 7 ; D206, D170, D219 (c) | à vérifier, 1 | `f4d7df07`, `22f3739c`, `bc5370e8` | `sprint_outils_preuves` |
| `sprint_outils_temps` | thème 7 ; D138 (a), D45, D80 (a), D81, D201 (i)(l), D219 (d), D36 (b) en mesure seule | à faire | | rien |
| `sprint_outils_journal` | thème 5 ; D213, D201 (c) | à faire | | rien |
| `sprint_outils_essais` | thème 8 | à faire | | `sprint_outils_temps`, `sprint_outils_journal` |

## Questions à Nico
| Sprint | Question | Conseil | Posée le | Réponse |
|---|---|---|---|---|
| `sprint_outils_preuves` | D226 (a) : réparer le jasmin qui n'atteint plus toujours l'arbre, ou l'accepter et juger le test en part ? | le réparer, en dernier tronçon du sprint (07) : c'est un effet déjà voulu, et EX-6 ne peut passer sans | 2027-01-01, par ntfy | **A, le réparer** (Nico, ntfy, 2027-01-01 22:20) |
| `sprint_outils_mener_seul` | Installer la reprise automatique du travail après un redémarrage de la machine ? La ligne exacte et ses droits sont à l'écran. | attendre ton oui : rien ne s'installe sans lui | 2027-01-02 05:30, conversation et ntfy | **oui** (Nico, ntfy, 2027-01-02 05:39) ; installée et activée aussitôt, pas démarrée |
| `sprint_outils_limites` | Que devient une récolte gâtée que personne ne porte au compost ? Aujourd'hui elle reste pour toujours dans la réserve et alourdit les longues parties. | la laisser disparaître un an après qu'elle s'est gâtée : il reste un an pour la composter, et rien d'utile ne se perd | 2027-01-02 10:10 | **« une récolte gâchée que personne ne porte au compost pourri et se composte sur place. puis disparaît. »** (Nico, ntfy, 2027-01-02 11:03, DEC-33 ; remplace le conseil) |
| `sprint_outils_limites` | EX-13 : la mémoire d'un vieux jardin monte encore de 0,22 à 1,19 Mo par an [quatre graines, une partie chacune] pour 0,5 permis, sans fuite : c'est le jardin qui se remplit. Relever la limite, ou limiter le jardin ? | relever la limite à 1,5 Mo par an : elle attrape encore le défaut réparé (1,92 au moins [trois graines, une partie chacune]), et rien ne change en jeu. Se défait en réécrivant un chiffre | 2027-01-02 15:21, conversation et ntfy | **A, relever à 1,5** (Nico, ntfy, 2027-01-02 15:23, DEC-34) |

## Arrêts de l'epic
| N° | Quand | Durée | Raison | Nico nécessaire ? |
|---|---|---|---|---|
| 1 | 2027-01-01 20:22 | 20 min | quota : 75 % des 5 h | non |
| 2 | 2027-01-02 00:45 | 30 min au plus | fenêtre `/clear`, contexte bas | non |
| 3 | 2027-01-02 01:40 | 30 min | fenêtre avant `sprint_outils_mener_seul` | non |
| 4 | 2027-01-02 02:29 | 2 h 34 | codeur du tronçon 04 figé sur une commande, vu à 5:03 seulement parce que Nico a demandé où on en était ; cause probable : voir la ligne 5 | non |
| 5 | 2027-01-02 05:04 | 21 min | deuxième codeur du 04 figé, vu par `guette.py`. Cause probable [2 cas sur 2, commande jamais démarrée, pas vue à l'écran] : un `rm` avec variable ou `*` demande une confirmation, même avec tous les droits, et sans limite de temps pour un agent en arrière-plan | non |
| 6 | 2027-01-02 06:12 | 30 min | fenêtre avant `sprint_outils_limites` | non |
| 7 | 2027-01-02 10:15 | 30 min au plus | contexte bas, fenêtre avant la vérification de `sprint_outils_limites` ; question sur les récoltes gâtées | non |
| 8 | 2027-01-02 12:22 | 20 min | contexte bas, fenêtre avant la correction 1 de `sprint_outils_limites` | non |
| 9 | 2027-01-02 15:21 | 30 min au plus | limite d'EX-13 hors d'atteinte sans fuite : question à Nico, seul à pouvoir baisser une exigence | oui |
| 10 | 2027-01-02 15:22 | 1 min | quota : 90 % des 7 jours ; Nico a dit de continuer pour la vérification | oui |

## Découvertes triées
| Découverte | Où va-t-elle |
|---|---|
| Le test d'exemple `ex_arrosage.py` échoue sur le jeu actuel : arroser n'ajoute rien, la parcelle est déjà gorgée d'eau à l'ouverture (écart 0,000 [graines 42 et 7]) ; cause non cherchée | `DETTE.md`, D228 (a) |
| La garde du testeur refuse toute commande contenant « journal », même une clé du pont : gênera les tests de `sprint_outils_journal` | dans l'epic, EX-22 : `sprint_outils_journal` 02, point 7 |
| Poivron à l'ombre : végète au lieu de mourir, 6 graines sur 8 [20 semaines] | D226 (c), epic Équilibre |
| EX-22 du Sous-sol en terre arrosée (`test_racines_vivantes`) : 2 graines neuves sur 8 sous le seuil de 5 % [une partie chacune] ; textes périmés sur `pluie_forcee` dans `sim/` et sur EX-29 dans `bancs/reseaux.py` | `DETTE.md`, D228 (d) et (e) |
| `/curator` : `ablate.py` saute sans le dire une dizaine de phases, méthodes d'`Engine` ; son `impact` explose quand la référence vaut zéro | `DETTE.md`, D228 (c) |
| `data/code/perf_dumps/` : plus de 27 000 fichiers, ignorés par git | `DETTE.md`, D206 (f) : aucune exigence ne le demande, aucun kickoff de `sprint_outils_limites` n'en parlait ; on ne vide rien sans prévenir Nico |
| Relancés aujourd'hui, les tests de l'epic Sous-sol (clos) seraient `refusé` : ils ne disent ni monde ni valeurs forcées | `DETTE.md`, D228 (b) |
| `test_sim_server` demande 530 s [une fois] ; la courgette témoin de `diag_morts_field` meurt broutée | `DETTE.md`, D228 (f) et (g) |
| Trois petits défauts des outils du testeur : empreinte des seuls `.py`, `ex_mener_seul.py` lancé pour rien, dossiers laissés dans `/tmp` | `DETTE.md`, D228 (h) |
| Les plantes à auxiliaires n'épargnent qu'environ 5 % des feuilles de tomate [six graines, 3 ans] | `DETTE.md`, D228 (i), epic Faune |
| Courrier plein qui bloque des lettres ; fiche F2 qui déborde | `DETTE.md`, D227 |
| Un cerisier de 15 ans tué par un gel d'avril, 2 graines sur 15 [banc `nucleation`] | `DETTE.md`, D226 (b), epic Arbres |
| Conflits et graines bornés, la mémoire monte encore d'environ 1 Mo par an de l'an 5 à l'an 10 [graine 42, sans automate, une partie] | dans l'epic, EX-13 : déjà dans les règles communes de `sprint_outils_limites`, à juger à son tronçon 04 |
| `guette.py` croit fini un agent qui attend sa propre tâche de fond, et ne le surveille plus [un cas vu] | `DETTE.md`, D203 (p) : EX-11 passe, aucun sprint à venir ne touche à cet outil |
| Reprise au démarrage : epic au tableau illisible écarté sans message ; `--essai` ne regarde pas tmux | `DETTE.md`, D203 (q) |
| La première vraie reprise après un redémarrage reste à voir ; installée et activée le 2027-01-02 | `DETTE.md`, D203 (b), reste ouverte |
| `ntfy.py` reconnaît le projet au nom du dossier, certains chemins passent ; EX-12 n'essaie pas une question qui contient ce nom | `DETTE.md`, D228 (j) |
| Les avertissements de `controle.py essais` lisent des mots et en manquent | `DETTE.md`, D228 (k) |
| Consignes des tronçons 01 à 04 pour le 05 : question écrite avec l'état `bloqué`, limite d'usage, agent relancé, essais avant l'accord, `rm` risqué | déjà dans `/epic` (§2, §3), relu le 2027-01-02 : rien à porter |

## À regarder à la recette
| Use case | À regarder | Vient de |
|---|---|---|
| hors use case | Le jasmin palissé passe du treillis à l'arbre voisin, un peu plus fourni qu'avant (D226 a) | `sprint_outils_preuves` 07 |
| UC-4 | DEC-31, à confirmer : le rapport de l'automate est comparé à sa propre partie, plus au jeu de départ | ligne de base |
| UC-4 | DEC-32, à confirmer : « oublier ne change pas le jardin » se compare au jeu d'avant ce sprint, où le jasmin est déjà réparé | `sprint_outils_limites` 01 |
| UC-4 | La note du carnet sur les graines qui faiblissent : ton, place, et elle reste même quand les graines sont semées ou perdues. À l'essai : ouverture avec `vieillir_graines` | `sprint_outils_limites` 02 |
| UC-4 | Automate allumé : jardin plus dense à l'an 10, 56, 36 et 25 % de plantes en plus [graines 42, 7, 2026, une partie chacune] ; il épargne les herbes des espèces posées jusqu'à un an, seuil choisi par Claude. Trop touffu ? | `sprint_outils_limites` 03 |
| UC-4 | Les rides sur la pastille d'une vieille graine, dans `planter` : se voient-elles, se comprennent-elles ? | `sprint_outils_limites` 04 |
| hors use case | Un second Maj+C dans les dix secondes retire les plus vieilles parties gardées, au-delà de 200 Mo seulement | `sprint_outils_limites` 04 |
| UC-4 | DEC-33, lecture à confirmer : une récolte gâtée pourrit un an sur l'étagère, puis disparaît, sans rien donner au sol | `sprint_outils_limites`, correction 1 |
| UC-4 | Une vieille graine semée en pot lève comme une neuve : seul le semis en pleine terre est freiné. À freiner aussi ? | `sprint_outils_limites`, relecture |

## Quota mesuré
| Tronçon | 5 h avant | 5 h après | 7 j avant | 7 j après |
|---|---|---|---|---|
| sprint_outils_preuves ① | 57 | 59 | 63 | 64 |
| sprint_outils_preuves ② | 5 | 9 | 67 | 67 |
| sprint_outils_preuves ③ | 9 | 15 | 67 | 68 |
| sprint_outils_preuves ④ | 15 | 24 | 68 | 69 |
| sprint_outils_preuves ⑤ | 24 | 27 | 69 | 69 |
| sprint_outils_preuves ⑥ | 27 | 46 | 69 | 72 |
| sprint_outils_preuves ⑦ | 46 | 54 | 72 | 73 |
| sprint_outils_mener_seul ① | 2 | 5 | 74 | 74 |
| sprint_outils_mener_seul ② | 5 | 7 | 74 | 75 |
| sprint_outils_mener_seul ③ | 7 | 9 | 75 | 75 |
| sprint_outils_mener_seul ④ (trois codeurs) | 9 | 19 | 75 | 76 |
| sprint_outils_mener_seul ⑤ | 19 | 24 | 76 | 77 |
| sprint_outils_limites ① | 31 | remise | 78 | 79 |
| sprint_outils_limites ② | 3 | 18 | 79 | 81 |
| sprint_outils_limites ③ | 18 | 24 | 81 | 81 |
| sprint_outils_limites ④ | 24 | 36 | 81 | 83 |
| sprint_outils_limites, correction 1 [conversation avec Nico comprise] | 1 | 40 | 84 | 90 |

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
**Fait le 2027-01-01 au soir** : critique reportée, UC-6, `02_exigences.md` (35 exigences, format conforme), six sprints proposés, DEC-25.
**DEC-26 prise** par ntfy le 2027-01-01 : Claude repart tout seul après un redémarrage. Rien posé sur la machine avant l'accord ; lui montrer alors la ligne et les droits. Plus de question ouverte.
**Essai des limites fini** (`mesures/essai_limites.txt`) : EX-13 a son seuil ; les arbres épargnés sont 1,7 à 2,7 fois plus nombreux à l'an 20 [3 graines, une partie chacune], Nico garde (ntfy, 2027-01-01, DEC-23). Scrummaster, missions 1 et 2 : fait, ses trous sont corrigés le même soir (EX-28 à EX-35, UC-7).
**Page mise à jour** le 2027-01-01 (six sprints, récit d'une journée, résultats des essais) ; pas vue à l'écran, aucun navigateur sur la VM. Epic Sons et musique ajouté.
**Conception accordée le 2027-01-01** : docs et kickoffs s'écrivent, un sprint après l'autre, dans l'ordre du tableau (`/conception`, « dans l'epic »). Un sprint qui n'a pas ses kickoffs dans son dossier reste à écrire. Ensuite : étape 3, ligne de base, DEC-25 d'abord.
**Droits de la relance (DEC-26)** : A, les mêmes qu'aujourd'hui.
**Kickoffs écrits, tous, le 2027-01-01** : six sprints, vingt-sept tronçons. Chaque sprint a ses outils dans « Interfaces des outils » de `02_exigences.md` : le testeur écrit ses tests dessus.
**Essayé avant d'écrire les trois derniers** : neige, orage et grêle commandés (EX-29 lit maintenant le manteau, pas le givre, qui reste à zéro ; seuil inchangé) ; aucune plante flétrie ne dit « soif » (4, 13 et 19 plantes [graines 2026, 42, 7, une partie chacune]). DEC-27 à DEC-29, techniques, prises par Claude.
**Prochain geste** : étape 3, commencée le 2027-01-01 à 19:10.
1. `sprint_outils_preuves` 01 : fait, vérifié, commité.
2. Ligne de base : faite, conforme (`verif/verdicts_2027-01-01_base.md`). DEC-30 et DEC-31 prises.
3. Scrummaster mission 3 et test d'EX-34 repris : faits (`verif/verdicts_2027-01-01_base_2.md`).
4. `sprint_outils_preuves` : **conforme**, 9 exigences sur 9 (`verif/verdicts_2027-01-02_sprint_outils_preuves.md`), découvertes triées, dettes D97 et D199 fermées sauf (c), rien de débranché en jeu.
5. `sprint_outils_mener_seul` : **conforme**, 14 exigences sur 14 (`verif/verdicts_2027-01-02_sprint_outils_mener_seul.md`), découvertes triées, rien de débranché en jeu.
   **Nico répond par ntfy depuis le 2027-01-02, 14:55 environ** : tout lui dire par `ntfy.py dire`, questions et conseil compris, écoute toujours en route ; l'alerter à chaque `/clear` utile. Sa réponse « clear » lance la session neuve (`/epic` §3 h, essayé une fois).
   **Prochain geste** : DEC-34 prise, seuil écrit ; `/verifier` en route, avec `--coupures`, EX-6 et EX-7 joués sans rien d'autre en même temps. Ensuite tri, fusion dans `main`, push.
   **Testeur en route depuis 15:25**, surveillé par `guette.py` : graine neuve 281956, dossier `/tmp/testeur_cx7Kye`, départ `/tmp/symbiose_verif/depart_a05f3f60`. À son retour, `/verifier` §3 à §5 : `controle.py imports`, puis `verdict.py <epic> --sprint sprint_outils_limites --graine-neuve 281956 --coupures` (EX-6 et EX-7 rejouées seules si rouges), `git status` limité à `verif/`, `verdicts_2027-01-02_sprint_outils_limites_2.md`, États des exigences, commit. Conforme → tri (scrummaster mission 4, quota d'abord), fusion dans `main`, push, puis `.claude/settings.json` ajouté sur `main`.
   **Quota dépassé en connaissance de cause** : Nico a répondu « 2.b » par ntfy à 15:23, lancer la vérification malgré les 90 % de la semaine. Cela vaut pour cette vérification, pas pour la suite : ensuite `quota.sh` refait foi, remise à zéro le 06/01 à 11:00. Session coupée : un testeur neuf.
   Correction 1 commitée sur la branche (compte rendu du `00_etat.md` du sprint) : DEC-33 et relevés comprimés faits. **Pas de `/clear` avant la fusion** : une session neuve partirait de `main`, sans ce travail.
   **Session neuve en place à 12:43**, sur « clear » de Nico par ntfy (premier essai, réussi) : fenêtre refermée, écoute ntfy relancée, codeur de la correction 1 lancé. Session lancée par `claude --bg` : elle ne peut pas modifier le dossier principal, tout le travail est donc dans `.claude/worktrees/limites-correction-1`, branche `worktree-limites-correction-1`, **à fusionner dans `main` et à pousser par Claude une fois la correction vérifiée** (« oui » de Nico, conversation, 2027-01-02). Le 2027-01-02, à sa demande, `.claude/settings.json` créé dans le dossier principal (`worktree.bgIsolation: none`) : les prochaines sessions de fond y écriront directement. Fichier pas encore commité : à ajouter sur `main` après la fusion. Session coupée : « Reprise après une coupure ».
6. Reprise au démarrage **installée le 2027-01-02** après le oui de Nico (`~/.config/systemd/user/relance_epic.service`, activée, jamais démarrée). Première vraie reprise : au prochain redémarrage. Annulation : « À montrer à Nico » du `00_etat.md` du sprint.
7. Défauts du jeu trouvés par ce sprint, déjà dits à Nico dans la conversation : jasmin (réparé), cerisier et poivron (D226 b, c), courrier plein et fiche F2 (D227).
À chaque reprise, relancer l'écoute ntfy.
