# Mechanics Atlas : ce qui peut servir au jardin

Étude demandée par Nico, 2027-01-01. Source : « Mechanics Atlas by Mario Savovski », [mechanicsatlas.app](https://mechanicsatlas.app/), licence CC BY 4.0, idées reformulées ici. Rien n'est décidé : ce sont des propositions.

## Résumé
1. La page de Nico dit : un lieu ne porte qu'un nombre limité d'animaux, selon la place, le terrain, l'eau, l'abri et la compagnie. Dès qu'un seul besoin manque, ils vont mal.
2. Le moteur a déjà une capacité par parcelle, mais il **additionne** nourriture et abri : un hérisson parfaitement abrité garde 45 % de la capacité sans une seule limace [lu dans la formule, hors saison et prédateurs].
3. Il ne connaît pas non plus la **place qu'il faut à une bête** : l'écran montre de 1 à 4 hérissons par tuile où il y en a, donc jusqu’à 32 sur huit tuiles [maximum du code, pas un relevé en jeu]. C’est une cause probable de « trop de hérissons » (D119).
4. Conseil pour l'epic Faune : le besoin le plus rare fixe la limite, et chaque bête visible cherche un territoire à sa taille, qui peut dépasser le jardin.
5. Pas de jauge de bonheur ni de panneau « 3 places sur 5 » : le manque se voit dans ce que fait la bête.
6. Le site compte 1 373 mécaniques, plus 266 fiches annexes. Tous les titres et débuts de résumé ont été lus, et 65 fiches en entier.
7. 17 idées sont retenues, dont 7 pour l'epic Faune.
8. Les cinq meilleures : des bêtes qui choisissent selon leurs besoins, des traces à lire, des sons, une installation par étapes, des conditions pour se reproduire.
9. Le plus gros manque trouvé hors faune : **le jeu n'a aucun son**, et aucune dette ni aucun epic n'en parle.
10. 23 mécaniques du site sont déjà dans le jeu, souvent en plus poussé (maladies, consanguinité, rotation).

---

## Partie 1 : la capacité d'un habitat

Page : [Habitat capacity](https://mechanicsatlas.app/m/ecology-habitat-capacity), lue en entier.

### Ce qu'elle propose
- Chaque animal ajouté demande de la place, de la nourriture, de l'eau, un abri. Si **un** de ces besoins manque, tous les résidents en souffrent.
- Certaines espèces ont aussi un **minimum** : seules, elles vont mal.
- Trois pièges signalés : trop de besoins cachés, une capacité réduite à la surface, une punition qui arrive trop longtemps après la cause.
- Elle vient des jeux de zoo (Zoo Tycoon, Planet Zoo) : le joueur y **place** les animaux et lit leur bien-être. Chez nous, ils **viennent** seuls. On garde la règle écologique, pas le zoo.

### Ce que le moteur fait déjà (vérifié au code)
| Sujet | Où | Ce qui se passe |
|---|---|---|
| Capacité | `fields/population/field.py`, `PopulationField.tick` | `0,80 × nourriture + 0,45 × abri`, bornée à 1, parcelle par parcelle |
| Survie | même fonction | saison × chaleur × prédateurs × calme ; la population monte lentement et baisse vite |
| Abris | `resources.py`, `nichoirs.py`, `gites.py` | paillage, piles, nichoirs, eau des tonnes |
| Lisière | `spec.py`, `lisiere_w` | les bords du jardin aident certaines espèces |
| La bête dit son manque | `sim/voix_etres.py`, `besoins_bete` | faim, abri, prédateur, sécheresse, mais seulement sous vision |
| Nombre à l'écran | `perception.py`, `peindre_presence` | un individu par tuile occupée, trois de plus au maximum (davantage pour les colonies) |

### Ce qui manque
1. **Le besoin le plus rare ne limite rien.** Seuls le rapace et la couleuvre ne vivent jamais d'un abri vide (`habitat_w=0`). La règle du plus rare est déjà conçue pour l'osmie et le bourdon (`sprint_nids_pollinisateurs`, D177), pour eux seuls.
2. **Aucun territoire.** Une parcelle de 50 cm juge seule. Or un hérisson parcourt plusieurs hectares, et le jardin fait 400 m² (D119).
3. **Pas de concurrence.** Coccinelle et chrysope lisent les mêmes pucerons sans se gêner ; carabe, hérisson et couleuvre, les mêmes limaces.
4. **Pas de compagnie.** Aucun partenaire, aucun groupe minimum, alors que Nico veut des bêtes qui se cherchent pour s'accoupler.
5. **Peu de signes.** Hors vision, rien ne montre pourquoi une espèce ne vient pas ou s'en va.

### Trois façons de l'inclure
| | A. Le plus rare limite | B. A + territoires | C. Le zoo |
|---|---|---|---|
| Idée | Nourriture, abri et calme ne se remplacent plus | Chaque bête visible cherche un domaine qui couvre ses besoins. Pas de place : elle repart | Capacité affichée, bonheur, panneau |
| Pour qui | Toutes les espèces | Individus pour les visibles, densités pour les minuscules (accord de Nico) | – |
| Effort | moyen : formule courte, mais tout l'équilibre de la faune à refaire | gros : c'est le socle de l'epic | moyen |
| Philosophie | conforme | conforme | contredit les n° 2 et 5 : **écarté** |

**Conseil : B, en commençant par A.** La capacité n'est jamais un nombre écrit quelque part. Elle émerge : si la haie, l'eau et les limaces suffisent pour un hérisson, le second ne trouve pas son compte et passe son chemin. La ceinture autour du jardin fournit le reste du domaine, donc les grands animaux sont surtout des **visiteurs**.

### Conséquences sur les autres
- **Ravageurs** : avec moins de hérissons et de carabes, les limaces montent. À mesurer avant de figer ; cela touche le chantier 8 (Équilibre), qui passe avant.
- **Plantes et arbres** : moins de geais, d'écureuils et de mulots, c'est moins de graines cachées, donc moins d'arbres venus seuls.
- **Campagnols et prédateurs** : un rapace qui couvre tout le jardin chasse partout, pas dans une tuile.
- **Fleurs** : ne rien refaire pour l'osmie et le bourdon, D177 le règle déjà.
- **Gestes** : un tas de bois, une haie, une mare ou un coin laissé tranquille prennent une vraie valeur, sans donner de bonus à personne.
- **Ce que Nico verra disparaître** : beaucoup de bêtes à l'écran. À lui dire avant, et à compenser par des bêtes qui bougent.
- **Technique** : la référence du moteur (golden) change, à annoncer. Coût en calcul à mesurer sur un banc.

### Comment le joueur le lit
La bête explore, renifle un abri, hésite, repart. Le carnet note « un hérisson est passé, il n'est pas resté ». Avec la maîtrise, il ajoute la raison : « rien pour dormir au sec ».

### Questions à poser à Nico
1. **Quand un besoin manque, la bête part, s'affaiblit ou meurt ?** Conseil : elle part d'abord. Elle ne meurt que d'un prédateur, de l'hiver ou de vieillesse. Cela suit sa règle : mortalité partielle oui, hécatombe non.
2. **Un jardin avec zéro ou un hérisson, vu certaines nuits seulement, lui va-t-il ?** Conseil : oui, et un bon gîte fait durer ses visites.
3. Plus tard, en conception : faut-il toujours un partenaire venu de la ceinture pour se reproduire ? Conseil : oui, sinon une espèce rare s'éteint pour de bon.

---

## Partie 2 : les 17 idées retenues, par valeur

Effort : petit = un sprint court, moyen = un sprint de plusieurs étapes, gros = plusieurs sprints [estimations, rien n'est conçu]. « Au code » : vérifié par recherche ciblée le 2027-01-01.

### Pour l'epic Faune (chantier 10)

**1. Des bêtes qui choisissent selon leurs besoins.** [Needs-driven autonomy](https://mechanicsatlas.app/m/lifesim-needs-autonomy) · gros
- *Idée* : chaque être a des besoins qui montent, et les objets autour « offrent » de les calmer. Il va vers la meilleure offre, selon l'urgence et la distance.
- *Au code* : les bêtes sont posées par un calcul et restent sur place, sauf un sursaut (`MacroLife.Signal`). Les butineurs marchent de fleur en fleur, mais sont recréés chaque semaine (`fields/foragers.py`).
- *Pour le joueur* : on comprend une bête en la regardant. C'est la « mission de vie » que Nico demande. Garder peu de besoins : faim, soif, peur, abri, partenaire.

**2. Lire les traces.** [Hunting and tracking](https://mechanicsatlas.app/m/fishing-prey-tracking) et [Dig spots](https://mechanicsatlas.app/m/gathering-hidden-deposit-clues) · moyen
- *Idée* : empreintes, crottes et restes de repas disent qui est passé et quand. Le sol a son vocabulaire, qu'on apprend à lire. On garde l'enquête, pas la chasse.
- *Au code* : `sim/traces_sol.py` garde les traces du **jardinier** et les efface avec le temps. Rien pour les bêtes.
- *Pour le joueur* : il découvre la nuit du hérisson au matin. Une bête rare devient présente sans être visible, ce qui rend la question 2 acceptable.

**3. Passer, rester, se reproduire.** [Habitat restoration](https://mechanicsatlas.app/m/ecology-restoration) · moyen
- *Idée* : on répare un lieu couche par couche, et chaque espèce revient quand ses besoins sont couverts. Dans une variante, l'animal visite d'abord, puis s'installe.
- *Au code* : une espèce n'a qu'une densité qui monte ou descend, sans étape.
- *Pour le joueur* : la première couvée devient un événement du carnet, mérité par le milieu. Sans liste de conditions à cocher.

**4. Les conditions pour se reproduire.** [Breeding conditions](https://mechanicsatlas.app/m/ecology-breeding-conditions) · moyen
- *Idée* : deux parents ne suffisent pas. Il faut la saison, le nid, la bonne nourriture, puis de quoi élever les petits.
- *Au code* : ponts larve → adulte pour deux pollinisateurs (`build_lifecycle_bridges`), couvain de l'osmie conçu (D177). Rien pour les autres.
- *Pour le joueur* : tailler la haie en mai a une conséquence visible, le nid abandonné.

**5. Partager la récolte.** [Crop protection](https://mechanicsatlas.app/m/farming-crop-protection) · moyen
- *Idée* : des animaux mangent les cultures, et on couvre ce qu'on veut garder. Une perte sans cause visible passe pour un bug.
- *Au code* : le merle prend déjà les fruits mûrs (`sim/zoochorie.py`, `merle_prend`), mais aucun filet à oiseaux n’existe. Le mulot ne touche jamais aux graines semées par le joueur (`sim/mulot.py`).
- *Pour le joueur* : filet, récolte à temps ou part laissée aux oiseaux, qui sèment en retour. Va avec D222 (réserve, rongeurs et chat).

**6. Gagner la confiance.** [Taming](https://mechanicsatlas.app/m/ecology-animal-taming) · moyen
- *Idée* : une bête sauvage s'habitue par la patience et le calme ; la brusquer fait reculer. **Transformée** : ni barre, ni animal qui sert ou se bat.
- *Au code* : rien, seulement le sursaut.
- *Pour le joueur* : le rouge-gorge qui suit la bêche, le chat de D222 qui choisit l'appentis. Cela récompense la présence tranquille.

**7. Guider des canards.** [Herding](https://mechanicsatlas.app/m/ai-herding) et [Livestock care](https://mechanicsatlas.app/m/farming-livestock-care) · gros
- *Idée* : on ne commande pas un troupeau, on le pousse en se plaçant. **Transformée** : pas de production quotidienne ni de bête qui dépérit parce qu'on a oublié un clic.
- *Au code* : aucune volaille ; un poulailler est évoqué pour plus tard (D166).
- *Pour le joueur* : des canards coureurs mangent les limaces, mais piétinent et goûtent les salades. À garder pour la fin de l'epic.

### Pour d'autres chantiers

**8. Des sons.** [Spatial audio](https://mechanicsatlas.app/#feel-spatial-audio) et [Adaptive music](https://mechanicsatlas.app/#feel-adaptive-music) · moyen à gros · *aucun chantier, à créer ou à ranger avec 4 Ergonomie et 10 Faune*
- *Idée* : le son dit où et quoi, et l'ambiance suit l'état du monde.
- *Au code* : aucun lecteur audio, aucun fichier son dans le projet.
- *Pour le joueur* : un jardin qui se remplit s'entend. Un chant apprend qu'un oiseau est là avant qu'on le voie, et le silence d'un sol mort parle aussi. Toujours doubler par un signe visible.

**9. Garder l'eau avant le sec.** [Water management](https://mechanicsatlas.app/m/building-water-engineering) et [Channel digging](https://mechanicsatlas.app/m/classic-dig-channels) · moyen · *7 Le temps et l'eau*
- *Idée* : l'eau suit la pente. On la retient, on la guide, on la lâche au bon moment.
- *Au code* : `creuser`, `drainer`, ruissellement, mare, tonne et puits existent. Aucune rigole ni vanne : drainer fait sortir l'eau du jardin.
- *Pour le joueur* : une rigole mène l'orage à la mare, et la mare sert en août.

**10. Le mot du retour.** [Previously-on recap](https://mechanicsatlas.app/#onboarding-return-recap) · petit · *12 Sortie de l'alpha, avec la sauvegarde*
- *Idée* : après une vraie pause, un court rappel remet en contexte. Jamais à chaque lancement.
- *Au code* : le journal garde tout (`sim/journal.py`), mais rien n'est montré au retour.
- *Pour le joueur* : trois lignes du carnet (« tu avais semé les fèves, le pommier allait fleurir »), sans consigne ni reproche.

**11. Examiner une plante.** [Injury diagnosis](https://mechanicsatlas.app/m/survival-body-inspection) · moyen · *9 Gestes*
- *Idée* : le mal se trouve en regardant partie par partie, avant de choisir un soin.
- *Au code* : les signes du feuillage existent (`sim/semiologie.py`) et l'info-bulle les donne au survol. Aucun geste pour regarder de près.
- *Pour le joueur* : retourner une feuille et y trouver les pucerons, gratter le pied et voir la racine rongée. Regarder devient un geste.

**12. L'écho d'un geste ancien.** [Delayed consequences](https://mechanicsatlas.app/#narrative-delayed-choice-consequences) · moyen · *9 Gestes, utile au 6 Arbres*
- *Idée* : une décision compte bien plus tard, et le récit rappelle le moment d'origine, sinon personne ne fait le lien.
- *Au code* : le carnet donne la cause du moment (`sim/carnet.py`, `sim/premieres_fois.py`). Aucun lien trouvé entre un effet et un geste vieux de plusieurs saisons.
- *Pour le joueur* : « Ici tu n'as plus bêché depuis trois ans. Le réseau de champignons est revenu. » Réservé à la maîtrise, et seulement quand le moteur sait que c'est vrai.

**13. Une aide par degrés.** [Hint systems](https://mechanicsatlas.app/#pacing-hints) · petit · *4 Ergonomie*
- *Idée* : d'abord où regarder, puis quoi essayer, enfin la réponse. Le joueur choisit jusqu'où aller.
- *Au code* : `sim/aide.py` donne directement le remède (« Arroser, et pailler ») ; son verrou par maîtrise est prévu mais pas appliqué.
- *Pour le joueur* : l'aide garde le plaisir de trouver. Gratuite, et seulement sur demande.

**14. Le croquis du naturaliste.** [Photography](https://mechanicsatlas.app/m/exploration-photography) · moyen · *10 Faune ou 4 Ergonomie*
- *Idée* : observer devient un acte ; on garde le meilleur portrait de chaque être. **Transformée** : ni note, ni commande, ni pellicule.
- *Au code* : la touche S prend une photo d'écran, mais pour Claude. L'encyclopédie se remplit sans geste d'observation choisi.
- *Pour le joueur* : il compose son propre herbier, daté. La même vue un an plus tôt montre ce qui a changé.

**15. Lisible pour tous.** [Colour-blind modes](https://mechanicsatlas.app/#accessibility-colour-blind), [Hold alternatives](https://mechanicsatlas.app/#accessibility-hold-alternatives), [Sound visualisation](https://mechanicsatlas.app/#accessibility-sound-visualisation) · petit · *4 Ergonomie*
- *Idée* : ne jamais confier une information à la seule couleur, et remplacer un clic maintenu par deux clics.
- *Au code* : aucun réglage de ce type ; tirer à la main demande un clic maintenu (`world/WorldView.Main.cs`), un refus clignote en rouge.
- *Pour le joueur* : environ un homme sur douze voit mal certaines couleurs [chiffre du site]. Or nos signes de carence sont des couleurs de feuilles.

**16. Ses propres notes dans le jardin.** [Player-drawn maps](https://mechanicsatlas.app/m/exploration-player-cartography) · petit à moyen · *4 Ergonomie*
- *Idée* : le joueur annote lui-même sa carte, qui devient la trace de son exploration.
- *Au code* : les étiquettes de F3 viennent du jeu. Le joueur ne peut rien écrire.
- *Pour le joueur* : un piquet avec « ail, essai sans paillage ». C'est l'outil qui manque à « formuler, tester, conclure ».

**17. La manière du jardinier.** [Conducts](https://mechanicsatlas.app/m/progression-conduct-tracking) · petit · *9 Gestes*
- *Idée* : le jeu remarque ce que le joueur s'interdit de lui-même. **Transformée** : ni titre ni récompense, sinon cela devient une quête.
- *Au code* : on compte les gestes réussis (`sim/actions/deblocage.py`), pas ce qu'on n'a pas fait.
- *Pour le joueur* : « Une année entière sans retourner la terre. » Cela rend visible la non-action, le sommet de la maîtrise.

### En réserve, non retenues
- [Procedural history](https://mechanicsatlas.app/m/roguelike-world-history) : le passé d'un jardin abandonné, à retrouver en creusant. Belle idée, à reprendre avec les écoles de départ.
- [Auto-buyers](https://mechanicsatlas.app/m/incremental-auto-buyers) : des règles simples pour un geste devenu automatique. Nico a déjà décidé que le joueur choisit ; à relire au chantier 9.

### Le tri des 1 373 mécaniques
| Classe | Nombre |
|---|---|
| Page de la partie 1 | 1 |
| Retenues, dans les 17 fiches (8 fiches annexes s'y ajoutent) | 15 |
| Déjà dans le jeu | 23 |
| Hors sujet, par familles entières | 1 076 |
| Proches par le thème, mais sans apport ou contraires à la philosophie | 258 |

**Hors sujet** : combat, infiltration et équipement 277 · cartes, dés, mots et casse-tête 263 · plusieurs joueurs et conquête 173 · adresse, course, sport et musique 159 · argent, gains et fidélisation 99 · casque, capteurs et corps 54 · parties à recommencer, niveaux et difficulté 51 [compté par famille, à titre et résumé ; quelques fiches isolées peuvent mériter mieux].

**Proches mais écartées**, les cas parlants :
- [Undo](https://mechanicsatlas.app/m/saves-undo) : contraire au jardin éternel.
- [Real-time clock](https://mechanicsatlas.app/m/time-real-clock) : punit l'absence.
- [Real-world weather](https://mechanicsatlas.app/m/location-weather-sync) : casse le déterminisme.
- [Community standing](https://mechanicsatlas.app/m/relationships-town-standing) : un score. Le troc prévu se passe de réputation.
- [Corruption](https://mechanicsatlas.app/m/simulation-corruption) : un ennemi à repousser, pas un milieu à comprendre.

**Déjà dans le jeu** (23) : soin des cultures, saisons de semis, engrais et compost, graines gardées, plantes qui redonnent, types de sol, arbres de long terme, rotation (les spores d'une famille restent dans le sol), culture abritée (cloche et voile), pollinisation, maladies qui se propagent, conservation, pourriture des récoltes, usure des outils, terrassement, météo qui change les règles, saisons, vitesse du temps, croisements de plantes, choix des parents, consanguinité (`sim/reproduction.py`), réseau alimentaire, progrès par la pratique.

### Ce qui a été lu, et comment
- Le site autorise les robots et offre toutes ses données en un fichier : téléchargé une fois, aucun refus, rien d'inaccessible.
- **1 373 mécaniques et 266 fiches annexes** (« dynamiques » et détails d'interface) : titre et début du résumé lus pour toutes, 150 et 110 caractères au plus.
- **65 lues en entier** : 49 mécaniques et 16 fiches annexes.
- Les 147 genres et les 21 objectifs du site n'ont pas été parcourus : ils regroupent les mêmes fiches.
