# Exigences — epic OUTILS
Accordées par Nico le 2027-01-01. Format lu par `tools/verif/controle.py exigences`. Chaque seuil dit « essayé » a été mesuré sur le jeu du 2027-01-01 (`mesures/`).
Les exigences sur nos outils (EX-3 à EX-12) se jouent sur un faux epic et un faux dépôt jetables, jamais sur un vrai (critique, point 9).

### EX-1 — La même graine de monde donne deux fois le même jardin
- **Sert** : règle : golden
- **Sprint** : `sprint_outils_limites`
- **Genre** : non-régression
- **Preuve** : machine
- **Observer** : le snapshot complet de deux parties identiques, automate en marche
- **Où** : `step_week` → `snapshot`, moins `perf`
- **Monde** : full
- **Graines** : 42, 7
- **Durée** : 30 semaines
- **Seuil** : aucune différence
- **État** : à tester

### EX-2 — Une semaine du jeu ne coûte pas plus de 5 % de plus qu'avant l'epic
- **Sert** : règle : budget de tick
- **Sprint** : `sprint_outils_essais`
- **Genre** : non-régression
- **Preuve** : machine
- **Observer** : temps processeur du serveur, rapporté à la même partie sur le commit de départ, les deux lancées ensemble
- **Où** : temps processeur du sous-processus du pont, automate éteint, journal fermé
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 156 semaines
- **Seuil** : moyenne des trois rapports ≤ 1,05
- **État** : à tester

### EX-3 — Un test qui reste vert quand on coupe la nouveauté est refusé
- **Sert** : UC-2
- **Sprint** : `sprint_outils_preuves`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : le verdict rendu sur deux faux tests : l'un échoue quand l'effet est coupé, l'autre non
- **Où** : sortie de `verdict`, option de coupure, sur un faux epic
- **Monde** : sans monde, faux epic jetable
- **Graines** : 42
- **Durée** : 0 semaine
- **Seuil** : 1 accepté, 1 refusé avec sa raison
- **État** : à tester

### EX-4 — Chaque verdict dit à quelles conditions il est vrai
- **Sert** : UC-2
- **Sprint** : `sprint_outils_preuves`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : le tableau des verdicts
- **Où** : sortie de `verdict`, colonnes monde, graines, valeurs forcées
- **Monde** : sans monde, faux epic jetable
- **Graines** : 42
- **Durée** : 0 semaine
- **Seuil** : 100 % des lignes ont les trois ; un verdict sans elles est refusé
- **État** : à tester

### EX-5 — Juger un sprint ne lance que les tests dont il a besoin
- **Sert** : UC-2
- **Sprint** : `sprint_outils_preuves`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : les fichiers de test lancés, sur un faux epic de deux sprints, un fichier chacun
- **Où** : sortie de `verdict` avec l'option du premier sprint
- **Monde** : sans monde, faux epic jetable
- **Graines** : 42
- **Durée** : 0 semaine
- **Seuil** : 1 fichier lancé, pas 2
- **État** : à tester

### EX-6 — Plus aucune suite rouge sans explication
- **Sert** : UC-2
- **Sprint** : `sprint_outils_preuves`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : le code de sortie de toutes les suites, lancées par un seul outil
- **Où** : sortie de l'outil « toutes les suites », à ajouter dans `tools/verif/` par `sprint_outils_preuves`
- **Monde** : ceux des suites
- **Graines** : 42
- **Durée** : celle des suites
- **Seuil** : 0 rouge ; un vrai défaut du jeu trouvé là est une dette dite à Nico, jamais un test adouci (relancé le 2027-01-01, une fois : 4 rouges ; `bancs` nucleation, verger_mur et touffes_allee coupées à 110 s, machine chargée, à rejouer seules ; banc de la pièce, D219 g, non relancé)
- **Graine neuve** : non, les suites ont leurs propres graines
- **Coupure** : non, l'exigence juge l'état des suites ; les suites réparées sont coupées une à une par le codeur
- **État** : à tester

### EX-7 — La seconde référence, sur un jardin planté, voit un changement que l'ancienne ne voit pas
- **Sert** : UC-2
- **Sprint** : `sprint_outils_preuves`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : les deux empreintes, avec et sans un effet coupé qui n'agit que sous un arbre
- **Où** : sortie des deux références, coupure de l'effet comprise, par un outil à ajouter dans `tools/verif/` par `sprint_outils_preuves`
- **Monde** : full pour la neuve, deux tuiles pour l'ancienne
- **Graines** : 42
- **Durée** : 52 semaines
- **Seuil** : la neuve change, l'ancienne non ; la neuve dure 2 minutes au plus
- **Graine neuve** : non, une référence n'a qu'une graine
- **État** : à tester

### EX-8 — Deux captures lancées ensemble réussissent toutes les deux
- **Sert** : UC-2
- **Sprint** : `sprint_outils_preuves`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : le nombre d'images et le code de sortie de deux captures simultanées
- **Où** : les deux dossiers de sortie
- **Monde** : smoke
- **Graines** : 42
- **Durée** : 12 semaines
- **Seuil** : toutes les images demandées, 2 sorties à 0
- **Graine neuve** : non, `smoke` ne change pas avec la graine
- **Coupure** : non, il faudrait copier tout le projet Godot ; la ligne de base fait foi
- **État** : à tester

### EX-9 — Une capture incomplète le dit
- **Sert** : UC-2
- **Sprint** : `sprint_outils_preuves`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : le code de sortie d'une capture dont on coupe l'écran virtuel en route
- **Où** : sortie de la capture
- **Monde** : smoke
- **Graines** : 42
- **Durée** : 12 semaines
- **Seuil** : sortie différente de 0, et le nombre d'images manquantes écrit
- **Graine neuve** : non, `smoke` ne change pas avec la graine
- **Coupure** : non, il faudrait copier tout le projet Godot ; la ligne de base fait foi
- **État** : à tester

### EX-10 — Un sprint bloqué n'arrête pas ceux qui n'en dépendent pas
- **Sert** : UC-1
- **Sprint** : `sprint_outils_mener_seul`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : le sprint choisi ensuite, sur un faux epic de trois sprints : le 1 bloqué, le 2 en dépend, le 3 non
- **Où** : sortie de l'outil « sprint suivant », à ajouter par `sprint_outils_mener_seul`
- **Monde** : sans monde, faux epic jetable
- **Graines** : 42
- **Durée** : 0 semaine
- **Seuil** : il rend le 3 ; puis, le 3 fini, « rien à faire, Nico nécessaire »
- **État** : à tester

### EX-11 — Un agent figé est signalé en moins de 25 minutes
- **Sert** : UC-1
- **Sprint** : `sprint_outils_mener_seul`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : la sortie de la surveillance sur un faux journal d'agent muet, puis sur un journal qui avance
- **Où** : sortie de l'outil de surveillance, délai réduit pour l'essai
- **Monde** : sans monde, faux journaux jetables
- **Graines** : 42
- **Durée** : 0 semaine
- **Seuil** : le muet est signalé au délai fixé, 20 minutes en service, plus 5 au plus ; l'autre jamais
- **État** : à tester

### EX-12 — Un blocage prévient Nico une fois, avec la question et le conseil
- **Sert** : UC-1
- **Sprint** : `sprint_outils_mener_seul`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : les messages reçus sur un canal d'essai, pendant le faux epic d'EX-10
- **Où** : canal jetable, jamais celui de Nico ; envoi par l'outil « sprint suivant » d'EX-10, à ajouter par `sprint_outils_mener_seul`
- **Monde** : sans monde, faux epic jetable
- **Graines** : 42
- **Durée** : 0 semaine
- **Seuil** : 1 message par blocage, avec question et conseil ; 0 nom du projet, 0 signe secret
- **État** : à tester

### EX-13 — Un vieux jardin ne fait plus gonfler le moteur
- **Sert** : UC-4
- **Sprint** : `sprint_outils_limites`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : mémoire du processus du serveur, moyenne des ans 11-12 et 19-20
- **Où** : mémoire résidente du sous-processus du pont, automate en marche
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 1040 semaines
- **Seuil** : hausse ≤ 0,5 Mo par an entre les deux moyennes, pour chaque graine (essayé : 0,1 à 0,2 de l'an 12 à l'an 20 avec les limites, 3,9 à 4,1 sans)
- **État** : à tester

### EX-14 — Oublier ne change pas le jardin
- **Sert** : UC-4
- **Sprint** : `sprint_outils_limites`
- **Genre** : non-régression
- **Preuve** : machine
- **Observer** : espèce, place et stade de chaque plante, comparés au jeu de départ
- **Où** : snapshot → `plants`, automate éteint
- **Monde** : full
- **Graines** : 42, 7
- **Durée** : 156 semaines
- **Seuil** : aucune différence
- **État** : à tester

### EX-15 — L'automate n'arrache plus un arbre venu seul
- **Sert** : UC-4
- **Sprint** : `sprint_outils_limites`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : les arbres, arbustes et jeunes des espèces posées tués par l'automate
- **Où** : `perf_report` → `chronique.brut`, cause `automate`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 520 semaines
- **Seuil** : 0 ligneux et 0 jeune d'une espèce posée arrachés ; des herbes encore arrachées, au moins 1 par an
- **État** : à tester

### EX-16 — Une graine gardée trop longtemps lève moins bien, puis plus du tout
- **Sert** : UC-4
- **Sprint** : `sprint_outils_limites`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : levées de tomates semées à trois âges, dans la même terre la même semaine
- **Où** : âge des lots de graines, et option d'ouverture qui vieillit la réserve, à ajouter au pont par `sprint_outils_limites`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 12 semaines
- **Seuil** : à 7 ans, autant de levées qu'à 0 an ; à 11 ans, moins ou plus tard ; à 14 ans, 0
- **État** : à tester

### EX-17 — Le carnet prévient avant qu'un lot soit perdu
- **Sert** : UC-4
- **Sprint** : `sprint_outils_limites`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : les lignes du carnet pour un lot de tomates vieilli à 7 ans
- **Où** : `carnet`, avec l'option de vieillissement à ajouter au pont par `sprint_outils_limites`
- **Monde** : full
- **Graines** : 42
- **Durée** : 52 semaines
- **Seuil** : 1 avertissement, qui nomme l'espèce, au moins 5 ans avant la perte
- **État** : à tester

### EX-18 — Un temps commandé mouille, sèche ou gèle vraiment la terre
- **Sert** : UC-5
- **Sprint** : `sprint_outils_temps`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : eau du haut et température de la terre, moyenne du jardin, contre la partie jumelle laissée à la nature
- **Où** : `fields` → `eau_haut`, `temperature_sol` ; commande en cours de partie, à ajouter au pont par `sprint_outils_temps`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 4 semaines commandées, lues semaine 17
- **Seuil** : pluie, eau ≥ nature + 0,4 ; sec, eau ≤ nature × 0,8 ; gel, terre ≥ 8 °C plus froide (essayé avec l'option d'ouverture : + 0,77 au moins ; × 0,60 au plus ; 13,8 °C au moins)
- **État** : à tester

### EX-19 — Tout le jeu voit le même temps commandé
- **Sert** : UC-5
- **Sprint** : `sprint_outils_temps`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : température de l'air, vent, pluie et humidité de l'air, lus à chaque endroit du snapshot qui les montre
- **Où** : `weather`, `ciel`, `fields` → `vent` ; quatre curseurs, et la lecture de l'humidité de l'air, à ajouter au pont par `sprint_outils_temps`
- **Monde** : full
- **Graines** : 42, 7
- **Durée** : 1 semaine après la commande
- **Seuil** : chaque lecture suit le curseur ; 0 endroit resté à l'ancien temps
- **État** : à tester

### EX-20 — Rendu à la nature, le ciel reprend son cours, et la partie se rejoue
- **Sert** : UC-5
- **Sprint** : `sprint_outils_temps`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : le temps des semaines suivantes contre la partie jumelle ; puis deux parties avec les mêmes commandes
- **Où** : `weather` ; commande à ajouter au pont par `sprint_outils_temps`
- **Monde** : full
- **Graines** : 42, 7
- **Durée** : 12 semaines
- **Seuil** : même temps que la jumelle dès la semaine rendue ; deux parties identiques
- **État** : à tester

### EX-21 — F12 : Nico commande un orage et le voit agir
- **Sert** : UC-5
- **Sprint** : `sprint_outils_temps`
- **Genre** : nouveauté
- **Preuve** : Nico
- **Observer** : le ciel tout de suite, la terre à la semaine suivante ; l'écran le dit
- **Où** : écran de jeu, panneau F12
- **Monde** : full
- **Graines** : sans objet
- **Durée** : 2 semaines
- **Seuil** : Nico trouve ses boutons sans aide et voit la terre changer
- **État** : à jouer par Nico

### EX-22 — Le journal nomme chaque plante, sa place et ce qu'elle ressent
- **Sert** : UC-3
- **Sprint** : `sprint_outils_journal`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : les lignes du journal après un psilocybe, contre les plantes du snapshot
- **Où** : commande du journal, à ajouter au pont par `sprint_outils_journal`
- **Monde** : full
- **Graines** : 42, 7
- **Durée** : 30 semaines
- **Seuil** : 1 ligne par plante vivante, avec nom français, place, ressenti, depuis quand ; les plus mal en point d'abord ; vide sans psilocybe
- **État** : à tester

### EX-23 — Le journal ne se contredit pas
- **Sert** : UC-3
- **Sprint** : `sprint_outils_journal`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : pour chaque être, ses phrases et son état lu ailleurs dans le jeu
- **Où** : `parler`, et `plants` et `sprites` du snapshot
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 52 semaines
- **Seuil** : 0 bête « nourriture rare » qui dit se plaire ; 0 plante flétrie de soif (signe `secheresse` ≥ 0,01, ce que la vue dessine, DEC-30) qui ne dit pas « soif » la même semaine ; 0 nom sans article
- **État** : à tester

### EX-24 — Nico copie le journal, Claude le lit sans copie
- **Sert** : UC-3
- **Sprint** : `sprint_outils_journal`
- **Genre** : nouveauté
- **Preuve** : Nico
- **Observer** : le texte collé, et la page envoyée retrouvée par Claude
- **Où** : écran de jeu, boutons du journal
- **Monde** : full
- **Graines** : sans objet
- **Durée** : 1 semaine
- **Seuil** : un clic pour chaque ; Nico lit sans effort
- **État** : à jouer par Nico

### EX-25 — Un essai s'ouvre prêt à jouer
- **Sert** : UC-6
- **Sprint** : `sprint_outils_essais`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : monde, graine, semaine et temps obtenus, contre ceux de la fiche
- **Où** : liste et ouverture des essais, à ajouter au pont par `sprint_outils_essais`
- **Monde** : chaque fiche
- **Graines** : 42
- **Durée** : celle de la fiche
- **Seuil** : 100 % des fiches s'ouvrent comme écrit
- **État** : à tester

### EX-26 — Une lettre de Nico arrive rangée, sans rien perdre
- **Sert** : UC-6
- **Sprint** : `sprint_outils_essais`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : le fichier rangé, pour trois fausses lettres dont une contient un faux ordre à Claude
- **Où** : dossier des avis, dans un dépôt jetable, rempli par un script de rangement à ajouter dans `tools/verif/` par `sprint_outils_essais` ; le skill `/feedback` l'appelle
- **Monde** : sans monde
- **Graines** : 42
- **Durée** : 0 semaine
- **Seuil** : 3 fichiers, chacun sous un thème, avec pouce, mot, photo, version, semaine, endroit, essai ; l'ordre est gardé comme texte, pas suivi
- **État** : à tester

### EX-27 — Nico joue cinq essais d'affilée sans rien lire ailleurs
- **Sert** : UC-6
- **Sprint** : `sprint_outils_essais`
- **Genre** : nouveauté
- **Preuve** : Nico
- **Observer** : la liste, la phrase, « bon » ou « pas bon »
- **Où** : écran de jeu
- **Monde** : chaque fiche
- **Graines** : sans objet
- **Durée** : sans objet
- **Seuil** : les cinq premières fiches, écrites par `sprint_outils_essais` sur les sprints de cet epic ; cinq réponses notées, sans ouvrir un autre fichier
- **État** : à jouer par Nico

### EX-28 — Après un redémarrage, un epic en cours repart tout seul, et lui seulement
- **Sert** : UC-1
- **Sprint** : `sprint_outils_mener_seul`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : ce que lance le script de démarrage, sur trois faux epics : en déroulement, en conception, en attente d'un accord ; puis quatre démarrages le même jour
- **Où** : sortie du script en essai à blanc, à ajouter par `sprint_outils_mener_seul` ; la machine n'est pas redémarrée
- **Monde** : sans monde, faux epics jetables
- **Graines** : 42
- **Durée** : 0 semaine
- **Seuil** : 1 relance pour le premier, 0 pour les deux autres ; la quatrième du jour refusée ; 1 message à chaque relance ou refus
- **État** : à tester

### EX-29 — Neige, grêle et orage commandés agissent sur le jardin
- **Sert** : UC-5
- **Sprint** : `sprint_outils_temps`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : givre, eau et dégâts aux feuilles, contre la partie jumelle laissée à la nature
- **Où** : `temperature` → `snow`, `t_sol` ; `fields` → `eau_haut` ; `weather` → `wind` ; `plants` → `feuillage_bilan` (essayé le 2027-01-01 : une neige froide ne laisse pas de givre, le manteau est dans `snow`) ; commande à ajouter au pont par `sprint_outils_temps`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 2 semaines
- **Seuil** : neige, sol blanc et froid ; grêle, des feuilles abîmées ; orage, eau et vent plus forts ; chacun sur les 3 graines, et rien de tel chez la jumelle
- **État** : à tester

### EX-30 — F12 reste un outil d'essai, et son temps compte pour la maîtrise
- **Sert** : UC-5
- **Sprint** : `sprint_outils_temps`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : la maîtrise du temps après un gel commandé ; puis la même commande sans le mode d'essai
- **Où** : état de maîtrise du joueur ; refus de la commande, à ajouter au pont par `sprint_outils_temps`
- **Monde** : full
- **Graines** : 42
- **Durée** : 4 semaines
- **Seuil** : la maîtrise monte comme pour un gel naturel ; hors mode d'essai, commande refusée avec sa raison
- **État** : à tester

### EX-31 — Le testeur reçoit le jeu de départ et une graine que le codeur n'a pas vue
- **Sert** : UC-2
- **Sprint** : `sprint_outils_preuves`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : ce que `/verifier` donne au testeur, et ce qu'un codeur peut lire, sur un faux epic
- **Où** : sortie de l'outil qui prépare la vérification, à ajouter dans `tools/verif/` par `sprint_outils_preuves`
- **Monde** : sans monde, faux epic jetable
- **Graines** : 42
- **Durée** : 0 semaine
- **Seuil** : copie du jeu de départ présente ; 1 graine neuve, tirée après le dernier commit du codeur ; chaque nouveauté jugée aussi sur elle
- **État** : à tester

### EX-32 — Une capture peut imiter les 16 prises de texture du PC de Nico
- **Sert** : UC-2
- **Sprint** : `sprint_outils_preuves`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : le nombre de prises vu par le jeu, et le rappel quand un shader a changé
- **Où** : journal de la capture, option à ajouter par `sprint_outils_preuves`
- **Monde** : smoke
- **Graines** : 42
- **Durée** : 12 semaines
- **Seuil** : 16 avec l'option, 32 sans ; une capture sans l'option après un changement de shader le signale
- **Graine neuve** : non, `smoke` ne change pas avec la graine
- **Coupure** : non, il faudrait copier tout le projet Godot ; la ligne de base fait foi
- **État** : à tester

### EX-33 — Une conception non essayée sur le jeu ne peut pas être présentée à l'accord
- **Sert** : UC-1
- **Sprint** : `sprint_outils_mener_seul`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : la réponse du contrôle, sur deux faux epics : exigences essayées, et non essayées
- **Où** : `controle`, contrôle neuf à ajouter par `sprint_outils_mener_seul`
- **Monde** : sans monde, faux epics jetables
- **Graines** : 42
- **Durée** : 0 semaine
- **Seuil** : le premier passe, le second est refusé en nommant les exigences sans essai
- **État** : à tester

### EX-34 — Le rapport et l'onglet de l'automate disent la même chose quand son journal est résumé
- **Sert** : UC-4
- **Sprint** : `sprint_outils_limites`
- **Genre** : non-régression
- **Preuve** : machine
- **Observer** : le rapport des impasses et l'onglet d'un objectif, comparés à ce que la même partie a montré semaine après semaine (DEC-31)
- **Où** : bloc `automate` du snapshot, et rapport de l'automate
- **Monde** : full
- **Graines** : 42, 7
- **Durée** : 260 semaines
- **Seuil** : mêmes totaux ; seul le détail de plus de trois ans est remplacé par son résumé
- **État** : à tester

### EX-35 — Les petits restes des panneaux d'essai sont réglés
- **Sert** : UC-7
- **Sprint** : `sprint_outils_temps`
- **Genre** : nouveauté
- **Preuve** : Nico
- **Observer** : cartes du sol, info-bulle technique, panneau de l'automate
- **Où** : écran de jeu
- **Monde** : full
- **Graines** : sans objet
- **Durée** : sans objet
- **Seuil** : on voit les plantes sous une carte ; on revient à la carte d'avant ; la température du sol est dans le même cycle ; l'info-bulle a un fond ; C copie le panneau ; onglet fermé, un signe dit que l'automate joue
- **État** : à jouer par Nico

## Interfaces des outils
Ajouté le 2027-01-01 pour le testeur : il écrit ses tests avant le code et ne lit pas les kickoffs. Aucun seuil ne change. Les sprints suivants y ajoutent leurs outils en s'écrivant. Tout se lance depuis la racine, en `python3 -B` ; sortie 0 = bon, 1 = mauvais, 2 = impossible.

**Aides pour écrire un test** (là dès la ligne de base) : `verdict.rendre(ex, verdict, mesure, graines, monde, forces)`, `verdict.graines_visees(42, 7)`, `verdict.racine_visee()`, `depot_jetable.depot_jetable(dossier, sprints, exigences, tests, coupures)` et `depot_jetable.couper_effet()` : leur docstring dit tout. Passer toujours `monde` et `forces` (« aucune » s'il n'y en a pas). Un outil se lance à partir de `racine_visee()`.

| Exigence | Commande | Ce qu'on y lit |
|---|---|---|
| EX-3 | `tools/verif/verdict.py <epic> --sprint S --coupures` ; un patch par exigence dans `<epic>/coupures/EX-n.patch` | un tableau `Exigence, Coupure, Raison` ; `accepté` ou `refusé : …` ; sortie 1 dès un refus |
| EX-4 | `tools/verif/verdict.py <epic>` | colonnes `Monde`, `Graines`, `Valeurs forcées` ; verdict `refusé` et sortie 1 s'il en manque une |
| EX-5 | `tools/verif/verdict.py <epic> --sprint S` | la ligne `Fichiers lancés : a.py, b.py` |
| EX-6 | `tools/verif/suites.py [mot]` ; `mot` ne garde que les suites dont le nom le contient | une ligne par suite, `verte`, `rouge`, `muette` ou `écartée`, avec sa durée ; dernière ligne `Bilan : N vertes, N rouges, N muettes, N écartées` ; sortie 1 dès une rouge ou une muette |
| EX-7 | `tools/verif/references.py [--coupe FICHIER.patch]` ; coupure livrée : `tools/verif/coupures/perchoir_sous_arbre.patch` | une ligne JSON : `{"deux_tuiles": empreinte, "jardin": empreinte, "secondes_jardin": n}` ; sortie 0 si les empreintes ont pu être calculées |
| EX-8 | `tools/capture_vm.sh --no-build -o DOSSIER -n 8`, deux fois ensemble, deux dossiers | `frame*.png` dans chaque dossier |
| EX-9 | la même ; au départ, elle écrit `[capture] écran :N, processus P`, P étant l'écran virtuel à couper | sortie différente de 0 et `image(s) manquante(s) : N` |
| EX-31 | `tools/verif/preparer.py <epic> <sprint>` ; puis `tools/verif/verdict.py <epic> --sprint S --graine-neuve N` | une ligne JSON : `{"depart": dossier, "commit_depart": c, "graine": n}` ; un nouveau commit change la graine, le même la garde ; une nouveauté jugée sans la graine neuve est `refusé` |
| EX-32 | `tools/capture_vm.sh [--seize] …` ; la mémoire des shaders est le fichier `shaders.sha256` du dossier `CAPTURE_CACHE` ; y écrire autre chose revient à changer un shader | dans `godot.log`, `prises de texture : 16` ou `32` ; sans `--seize` après un changement, la sortie contient `shader changé` |
| EX-10 | `tools/verif/suivant.py <epic>` ; les dépendances sont la colonne « Dépend de » du tableau des sprints (`rien`, ou des noms de sprint), l'état `bloqué (en cours)` | une ligne JSON : `{"action": "lancer", "sprint": nom}`, `{"action": "nico", …}` (rien à faire, Nico nécessaire) ou `{"action": "fini", …}` ; sortie 0 |
| EX-11 | `tools/verif/guette.py JOURNAL… [--seuil SECONDES] [--duree SECONDES]` ; 1200 et 10800 par défaut ; un journal = un fichier `.jsonl`, une ligne JSON par échange ; celui d'un agent fini se termine par `{"type": "assistant", "message": {"stop_reason": "end_turn"}}` | au premier muet, `muet : JOURNAL, N s` et sortie 1 ; sinon, à la fin, `rien de figé` et sortie 0 |
| EX-12 | `tools/verif/suivant.py <epic> --prevenir` ; questions dans « ## Questions à Nico » de `00_epic.md`, colonnes `Sprint, Question, Conseil, Posée le, Réponse`. Essai sans vrai réseau : `NTFY_SERVEUR=http://127.0.0.1:PORT`, et `ALERTES_DOSSIER`, un dossier qui contient un fichier `canal` | un envoi HTTP POST, le texte dans le corps |
| EX-28 | `tools/verif/relance.py --essai [--racine DÉPÔT]`, avec `RELANCE_ETAT`, le fichier du compteur | une ligne JSON : `{"relance": vrai ou faux, "epics": [noms], "raison": texte, "message": texte ou null}` ; un epic en déroulement a `**Étape** : 3.` et ses deux accords datés ; sortie 0 |
| EX-33 | `tools/verif/controle.py essais <epic>` ; champ `- **Essayé** : …` dans l'exigence | sortie 0, ou 1 avec une ligne par exigence fautive, qui la nomme |
| EX-13 | `init` `full`, puis `automate` `{"op": "on"}` ; mémoire lue de dehors, `VmRSS` du processus du pont, ou `perf_report` → `memoire.actuelle_mo` | moyennes des ans 11-12 et 19-20, écart divisé par 8 |
| EX-16, EX-17 | option d'`init` `vieillir_graines: ANNÉES` (entier) : toute la réserve de graines du joueur prend cet âge ; mal écrite, `ok: false` | graines restantes et faibles dans le bloc du joueur ; semer une espèce sans graine est refusé |
| EX-34 | bloc `automate` du snapshot ; le reste (rapport des impasses, onglet d'un objectif) n'est servi par le pont que si `sprint_outils_limites` l'y ajoute : commande `automate` `{"op": "rapport"}` → `{"impasses": [{cause, facteur, tuile, nombre}], "objectifs": {id: {gestes, resume}}}` | mêmes nombres d'impasses, et pour chaque objectif gestes + résumé = gestes montrés par la même partie, semaine après semaine (DEC-31) |
| EX-18 à EX-20, EX-29, EX-30 | option d'`init` `essai_temps: true`, puis `temps` `{"op": "commander", "evenement": G, "curseurs": {…}}`, l'un des deux suffit. G : `beau`, `sec`, `canicule`, `pluie`, `orage`, `grele`, `vent`, `neige`, `gel`, `redoux`. Curseurs, tous facultatifs : `air_c` (−25 à 45), `humidite` (0 à 1), `vent` (0 à 1,5), `pluie_mm` (0 à 120, pour la semaine). `{"op": "rendre"}` ; `{"op": "lire"}`. Prend effet à la prochaine semaine simulée | `commander` : `{"ok": true, "commande", "weather", "ciel"}`, les deux derniers au format du snapshot ; sans `essai_temps`, ou mal écrite : `ok: false` et `error`. `lire` : `{"commandes": [{de, a, evenement, curseurs}]}` |
| EX-19 | snapshot | `weather` → `t_air`, `wind.force`, `humidite_air`, `pluie_mm` (les deux derniers neufs) ; `ciel` → `evenement_courant` ; clé `temps_commande` tant qu'une commande dure |
| EX-20 | option d'`init` `temps_commandes` : la liste rendue par `lire`, avec `essai_temps: true` | la même partie |
| EX-22 | `journal_plantes`, sans argument ; une vision s'obtient en mangeant un psilocybe, que `debug` `{"op": "carpophore", "tile", "r", "c"}` fait pousser | `{"ok": true, "vision": vrai ou faux, "semaine": n, "lignes": [{"nom", "tile", "x_cm", "y_cm", "place", "phrases": [texte], "gravite": 0 à 1, "depuis": semaines, "environ": vrai ou faux}], "texte": page}` ; sans vision, `lignes` vide et `texte` vide |
| EX-25 | `essai` `{"op": "liste"}`, possible avant `init` ; `essai` `{"op": "ouvrir", "id": I}` | `{"essais": [{"id", "titre", "theme", "sprint", "monde", "graine", "semaine", "temps", "lieu", "fais", "regarde", "defaut": texte ou null}]}` ; `ouvrir` : `{"ok": true, "fiche", "snapshot"}`, `semaine` = `week` du snapshot |
| EX-26 | `tools/verif/avis.py ranger DOSSIER [--racine DÉPÔT]` ; DOSSIER contient des `lettre_<date>.json` et `lettre_<date>.png` ; champs : `pouce` (`haut` ou `bas`), `mot`, `version`, `graine`, `semaine`, `monde`, `endroit` (`tile`, `r`, `c`), `essai` (identifiant ou null), `theme` (ou null), `date` | `docs/meta/avis/<thème>/<date>.md`, photo à côté ; une ligne par lettre ; sortie 0, ou 1 si une lettre est illisible (elle est gardée) |
