# La mémoire du moteur
Un jardin éternel doit oublier ce qui ne sert plus.

## La nature
- Une graine gardée perd peu à peu son pouvoir de lever : d'abord elle lève moins bien, puis plus du tout. Durées par espèce sous DEC-21.

## Le jeu aujourd'hui
- La mémoire monte de 4 Mo par an sans automate, 6 avec [VM, dix ans, graine 42, une partie chacune].
- Ce qui grossit le plus : le journal de l'automate, 3,5 Mo, et les graines du joueur, 2,2 Mo [an 10, taille une fois rangée, même mesure].
- Le journal de l'automate n'est jamais vidé ; les graines ne vieillissent jamais.
- Les conflits entre plantes ne sont jamais jetés une fois réglés, et retiennent des plantes mortes : environ un tiers de la hausse sans automate [dix ans, graine 42, une partie]. Les retirer ne change pas le jardin.
- Le reste de la hausse suit en partie le nombre de plantes ; pas encore expliqué en entier.

## Les options
- Journal de l'automate : garder les dernières années, résumer les autres. Choix technique, pris par Claude.
- Graines : les laisser vieillir, ou en plafonner le nombre.

## Effets sur les autres thèmes
- Génétique et gestes : des graines qui vieillissent donnent un sens à ressemer.

## Le coût
- Non mesuré.

## Le conseil
- Faire vieillir les graines : la limite vient alors de la nature, pas d'un chiffre arbitraire.

## Après la critique
- Trois limites : conflits réglés jetés, graines qui vieillissent, journal de l'automate gardé trois ans puis résumé par année.
- Le rapport de l'automate et l'onglet des objectifs relisent son journal : ils doivent afficher la même chose avant et après.

## Essai des limites, vingt ans avec automate
- De l'an 12 à l'an 20, la mémoire monte de 0,1 à 0,2 Mo par an avec les limites, de 3,9 à 4,1 sans [VM, graines 42, 7, 2026, une partie chacune ; `mesures/essai_limites.py`].
- À l'an 20 : 103 à 108 Mo avec, 166 à 172 sans [mêmes parties].
- Essai approché : toutes les graines y meurent à dix ans, alors que DEC-21 va de 2 à 14 ans selon l'espèce.

## Décisions
### DEC-12 — Trouver une limite, quitte à repenser le moteur
- **État** : prise le 2027-01-01

### DEC-13 — Les graines en réserve vieillissent, sans sévérité
- **État** : prise le 2027-01-01
- **Ses mots** : « oui mais tranquille pas trop sévère ».
- **Détail proposé** : une graine se garde plusieurs années, perd sa force peu à peu, jamais d'un coup ; les dernières graines d'une espèce ne disparaissent pas sans que le joueur ait été prévenu. Durées par espèce à sourcer, puis à lui montrer avant de figer.

### DEC-21 — Combien de temps se garde chaque graine, et comment elle faiblit
- **État** : prise le 2027-01-01
- **Ses mots, par ntfy** : « oui c'est une bonne donnée de départ ».
- **Détail** : pleine force pendant toute la durée haute de sa source ; ensuite elle lève de plus en plus difficilement, et meurt au double de cette durée (une tomate : intacte 7 ans, morte à 14). Le semeur prend les plus vieilles d'abord, c'est déjà le cas. Le carnet prévient quand un lot commence à faiblir, donc des années avant la perte.
- **Où ça agit** : la force multiplie l'indice de niche dans `_lever_grains_en_attente` (`sim/succession.py`) ; une graine affaiblie attend plus longtemps en terre, sans règle à part.
- **Durées hautes, en années** [stockage frais et sec, moyennes de semenciers] : tomate 7 ; courgette 6 ; poivron, basilic, trèfle, tournesol, achillée, fraisier, blé, armoise 5 [armoise : genre Artemisia] ; haricot, carotte, moutarde, lavande, thym, bourrache 4 ; menthe 4 [menthe des montagnes, plante voisine] ; seigle 3 ; violette 2 [pensée, même genre] : Johnny's Selected Seeds. Mâche 5 et phacélie 4 : Jardins de l'écoumène [lues dans un extrait de recherche, tableau non ouvert].
- **Chanvre** : 3 proposé ; 46 % de levée après 3 ans à température ambiante, contre 96 % au départ [étude slovène de 2004, lue dans un extrait de recherche].
- **Sans source trouvée** : consoude, ail, ortie, myrtille, framboisier, les sauvages, le lierre, le jasmin, le bambou. Proposé : 4 ans, valeur courante du tableau ; l'ail 1 an, car on replante un caïeu et non une graine [de mémoire, à sourcer].
- **Arbres** : laissés à l'epic Arbres, on ne peut pas encore en semer.
- **Limite obtenue** : le stock d'une espèce ne dépasse plus ce qu'on récolte en deux fois sa durée. Effet sur la mémoire non mesuré.
- **Sources** : https://www.johnnyseeds.com/growers-library/tools-supplies/harvesting-handling-storage/seed-storage-guide.html ; https://bm.ecoumene.com/wp-content/uploads/2019/06/Tableau_de_conservation_semences.pdf ; https://agris.fao.org/search/en/records/6472413ee17b74d2224f0e0a

### DEC-31 — Mesure mal posée : le rapport de l'automate se compare à sa propre partie
- **État** : prise le 2027-01-01
- **À confirmer** : prise par défaut par Claude, Nico la confirme à la recette
- **Options** : (a) comparer au jeu de départ, comme écrit d'abord ; (b) comparer à ce que la même partie a montré semaine après semaine.
- **Pourquoi** : (b). DEC-23 change exprès les gestes de l'automate (356 à 524 jeunes plants arrachés en dix ans avant l'epic [n=3 graines]) : sa partie s'écarte du jeu de départ sans que le résumé y soit pour rien. Le seuil, « mêmes totaux », ne change pas.
- **Garde** : une semaine montre 60 lignes au plus, son compte est alors un minimum. Donc, après le tronçon 01 de `sprint_outils_limites` et AVANT le 03, qui change l'automate, le chef d'orchestre rejoue aussi la comparaison au jeu de départ, sur l'ancien test (commit de la ligne de base).

### DEC-32 — Mesure mal posée : oublier se compare au jeu d'avant ce sprint, pas d'avant l'epic
- **État** : prise le 2027-01-02
- **À confirmer** : prise par défaut par Claude, Nico la confirme à la recette
- **Options** : (a) EX-14 comparée au jeu de départ de l'epic, comme écrit d'abord ; (b) comparée au commit de départ de `sprint_outils_limites`.
- **Pourquoi** : (b). Nico a fait réparer le jasmin entre les deux (`2e0484c3`, seul changement du moteur) : son jardin s'écarte du jeu de départ dès la semaine 73 [graine 42] sans que l'oubli y soit pour rien. Contre le commit d'avant le tronçon 01 : aucune différence sur 156 semaines [graines 42 et 7]. Le seuil, « aucune différence », ne change pas.

### DEC-33 — Une récolte gâtée que personne ne porte au compost pourrit sur place, puis disparaît
- **État** : prise le 2027-01-02
- **Ses mots, par ntfy, 11:03** : « une récolte gâchée que personne ne porte au compost pourri et se composte sur place. puis disparaît. »
- **Lecture de Claude, dite à Nico, à confirmer à la recette** : le lot gâté reste un an sur l'étagère, la bulle dit qu'il pourrit et se change en compost, puis il s'en va. D'ici là on peut encore le porter au bac. Sa matière n'est pas versée au sol. Les mouches et les autres signes d'odeur (Nico, 11:04) : D229, pas dans ce sprint.
- **Pourquoi** : sans bac, ni l'automate ni le joueur ne peuvent le porter, et la réserve grossit de 190 à 310 lots par an [an 12 à 20, trois parties].

### DEC-34 — La mémoire d'un vieux jardin peut monter de 1,5 Mo par an, pas plus
- **État** : prise le 2027-01-02
- **Sa réponse, par ntfy, 15:23** : « 1.a »
- **Options** : (a) relever la limite d'EX-13 de 0,5 à 1,5 Mo par an, conseillé ; (b) garder 0,5 et limiter les plantes ou les graines du jardin.
- **Pourquoi** : aucune fuite trouvée, c'est le jardin qui se remplit, 0,22 à 1,19 Mo par an [quatre graines, une partie chacune]. La limite attrape encore le défaut réparé, 1,92 à 2,92 avec les conflits réglés gardés [trois graines, une partie chacune, avant la correction 1]. L'essai d'avant accord (0,1 à 0,2) portait sur un jardin de 204 à 258 plantes [trois parties], contre 376 à 643 aujourd'hui [quatre parties].
