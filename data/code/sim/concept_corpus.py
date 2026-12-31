"""
SYMBIOSE — sim/concept_corpus.py
CORPUS de l'ENCYCLOPÉDIE, onglet CONCEPT — DONNÉE éditoriale pure (D60, ④).
Spec : `docs/faune/vie_macro/conception_vie_macro_identifiable.md` §5 + kickoff
`sprints/faune/vie_macro/sprint_vie_macro_identifiable/04_corpus_concept_technique.md`.

Miroir structurel de `sim/encyclopedie_corpus.py` (plantes) mais pour les CONCEPTS
transversaux — les grandes causes écologiques que la maîtrise crédite au fil des
événements (eau, lumière, météo, pollinisation). Ces clés NE sont PAS des espèces :
ce sont des idées que le jardinier finit par nommer. Elles ont donc leur corpus à
part, aligné SUR `sim/encyclopedie_types.CONCEPTS` (vérifié par le test).

`FICHES_CONCEPT[concept] = {1: "…N1…", 2: "…N2…", 3: "…N3…"}`
  - N1 (palier 1, découverte)     = ce qu'on OBSERVE : le phénomène visible.
  - N2 (palier 2, investissement) = le MÉCANISME : ce qui le produit, ses lois.
  - N3 (palier ≥ 3, maîtrise)     = le RÔLE ÉCOSYSTÉMIQUE : couplages, acteurs
                                     reliés, comment le milieu répond.

Voix « naturaliste qui observe » (3ᵉ personne, factuelle, descriptive — jamais
impérative, philo #6 ; aucun chiffre de gameplay, philo #5). Les interconnexions
sont TISSÉES dans le texte (eau↔stagnation/dessèchement, pollinisation↔butineurs↔
floraison↔fruits…). DONNÉE PURE : aucun import moteur, read-only, golden NEUTRE.
"""
from __future__ import annotations

from sim.encyclopedie_corpus.concepts import CONCEPTS as _PHENOMENES

# --- Les 4 concepts transversaux × 3 niveaux ---------------------------------
FICHES_CONCEPT: dict[str, dict[int, str]] = {

    "eau": {
        1: "L'eau va et vient dans le jardin : la terre fonce et luit après la "
           "pluie ou l'arrosage, puis s'éclaircit et se craquelle en séchant. Les "
           "plantes se dressent quand elle abonde, s'affaissent quand elle manque.",
        2: "L'eau du sol n'est pas un stock immobile. Elle s'infiltre, remonte par "
           "capillarité, s'évapore à la surface nue et repart par les feuilles "
           "(transpiration). Une terre couverte — paillis, feuillage — la retient ; "
           "une terre nue la perd. Chaque plante puise dans la réserve à portée de "
           "ses racines : les plus profondes trouvent encore à boire au fond, "
           "celles du dessus dépendent de la pluie récente.",
        3: "L'eau est le premier chef d'orchestre du vivant. Ni trop, ni trop peu : "
           "un sol détrempé chasse l'air des racines et les asphyxie, un sol qui "
           "sèche trop longtemps installe un STRESS chronique qui finit par tuer. "
           "Entre les deux, une plante bien alimentée résiste mieux au froid, à la "
           "maladie, aux ravageurs. La rosée du matin, un paillis, un sol vivant et "
           "grumeleux qui fait éponge : autant de manières dont le milieu tempère "
           "lui-même la soif, sans intervention.",
    },

    "lumière": {
        1: "Certaines plantes poussent en plein soleil, dressées et trapues ; "
           "d'autres, à l'ombre d'un mur ou d'un grand voisin, s'étirent, pâlissent "
           "et penchent leur cime vers la clarté.",
        2: "La lumière est la nourriture première : par les feuilles, la plante la "
           "transforme en matière (photosynthèse). Là où elle manque, la tige "
           "s'allonge en cherchant le jour et son sommet se courbe vers le gradient "
           "le plus lumineux (phototropisme). L'ombre se projette et se déplace au "
           "fil des heures et des saisons — celle de la maison, celle des grands "
           "arbres, et l'ombre que chaque plante se fait à elle-même en s'épaississant.",
        3: "La lumière sculpte l'étagement du jardin : des strates hautes qui "
           "captent le plein soleil aux couvre-sols d'ombre, chacun sa place. Un "
           "voisin trop dense prive les autres de jour et déclenche chez eux "
           "l'étirement, puis, s'il dure, un stress d'ombre qui les épuise. À "
           "l'inverse, une ombre bienvenue protège du dessèchement les plantes "
           "fraîches. Lire la course de l'ombre, c'est composer qui va où.",
    },

    "météo": {
        1: "Le temps change et le jardin le sent : une pluie, un coup de chaud, une "
           "nuit froide, un grand vent. Des signes précèdent parfois : un halo "
           "autour de la lune, une brume au ras du sol, l'agitation des oiseaux, la "
           "terre qui craquelle.",
        2: "La météo est la somme des flux qui traversent le jardin — pluie, "
           "chaleur, froid, vent, humidité de l'air. Elle commande la température du "
           "sol (donc les levées), l'évaporation (donc la soif), les gelées (donc "
           "les dégâts). Ses signes ne sont pas magiques : la brume dit un air "
           "saturé, l'anneau lunaire une couche de nuages hauts, la fuite des "
           "oiseaux une chute de pression. Qui apprend à les lire anticipe.",
        3: "La météo est le grand aléa que le jardinier ne maîtrise pas mais peut "
           "amortir. Se préparer par le milieu — paillage profond avant le gel, "
           "brise-vent, voiles, structures persistantes — coûte moins que réagir "
           "dans l'urgence. Un écosystème mûr encaisse mieux : sol couvert, "
           "diversité, strates qui se protègent. Plus la compréhension du climat "
           "s'affine, plus les surprises se raréfient — jusqu'à ce que presque tout "
           "devienne lisible d'avance.",
    },

    "pollinisation": {
        1: "Aux beaux jours, des insectes vont de fleur en fleur : abeilles, "
           "bourdons, syrphes, papillons. Là où ils passent, les fleurs se fanent et "
           "des fruits se forment ; là où ils manquent, les fleurs tombent sans rien "
           "nouer.",
        2: "Beaucoup de plantes ne peuvent faire graine ou fruit sans transporter "
           "leur pollen d'une fleur à l'autre. Les butineurs s'en chargent en "
           "cherchant le nectar : ce faisant, ils fécondent. Certaines cultures — la "
           "courgette, monoïque, aux fleurs mâles et femelles séparées — en dépendent "
           "entièrement. Chaque fleur a ses visiteurs de prédilection, selon sa "
           "forme, sa couleur, son parfum. Une fleur que personne ne visite fane "
           "quand même : elle ne garde alors que les rares graines qu'elle a pu "
           "féconder elle-même.",
        3: "La pollinisation relie tout un cortège : des fleurs ÉTALÉES dans le temps "
           "tiennent une table de nectar soutenue qui nourrit les butineurs sans "
           "à-coup ; des butineurs nombreux et divers assurent en retour la "
           "fructification. Nectarifères (phacélie, bourrache, trèfle, lavande) et "
           "ombellifères accessibles (achillée, carotte en fleur) sont les piliers de "
           "ce réseau. Pas de fleurs, pas de butineurs ; pas de butineurs, pas de "
           "fruits ni de graines : la floraison du jardin est l'indicateur vivant de "
           "sa fertilité future. Les fleurs, elles, guident leurs visiteurs : un "
           "œil plus sombre au centre, des lignes qui convergent vers le nectar, "
           "comme une piste d'atterrissage. Une part de ces guides ne se voit qu'en "
           "ultraviolet — l'abeille les lit, pas nous. Elle préfère le bleu, le "
           "violet et le jaune et ne voit pas le rouge, que le papillon recherche. "
           "Une fleur bien guidée est visitée plus vite et plus fidèlement ; au fil "
           "des graines, ce sont les butineurs qui choisissent la couleur des "
           "fleurs du jardin.",
    },

    # Lignée (D139 ④) : pourquoi des graines récoltées donnent des frères identiques
    # (autogames) ou une descendance bigarrée (allogames). Ni chiffre ni F (philo #5) :
    # le mécanisme est dit en mots, le chiffre reste au survol de debug.
    "lignée": {
        1: "Des graines tirées d'une même plante ne donnent pas toujours la même "
           "chose. Ressemées, celles de la tomate ou du haricot lèvent en pieds "
           "presque identiques ; celles de la courgette ou du maïs donnent des "
           "frères qui ne se ressemblent guère.",
        2: "Chaque graine reçoit la moitié de son héritage de chacun de ses parents. "
           "Une fleur qui se féconde elle-même — la tomate, le haricot, le blé — "
           "n'a qu'un seul parent : génération après génération, ses descendants "
           "deviennent des copies les uns des autres, la lignée se fixe. Une fleur "
           "qui reçoit le pollen d'un autre pied — courges, ortie, la plupart des "
           "arbres — rebat les cartes à chaque génération : la lignée reste mêlée. "
           "Le père, lui, n'est pas forcément le voisin le plus proche : c'est le "
           "pied dont le pollen a le plus voyagé, porté par les butineurs ou le "
           "vent. Et quand les visiteurs manquent, la fleur se rabat sur son propre "
           "pollen : moins de graines, et presque toutes d'un seul parent.",
        3: "Une lignée fixée est fiable : on sait ce qu'on sèmera. Mais elle a perdu "
           "sa réserve de différences, et si le climat ou le sol changent, rien en "
           "elle ne peut s'ajuster. Une lignée mêlée, au contraire, offre au milieu "
           "de quoi trier : chaque année le sol, le froid et les butineurs gardent "
           "un peu plus les pieds qui leur conviennent. Dans un sable qui sèche "
           "restent ceux dont les racines plongent ; là où l'eau vient souvent, "
           "ceux qui les gardent sous la surface, à moindres frais. Chez les "
           "plantes qui se croisent, trop de consanguinité affaiblit la "
           "descendance ; un pollen venu d'ailleurs lui rend sa vigueur. Garder ses "
           "graines, c'est choisir entre la constance et l'adaptation.",
    },

    # Comestibilité, « goût et défense » (D139 caractères vivants ②/⑤) : l'amertume
    # est une défense chimique, organe par organe ; ce que nous ne mangeons pas, un
    # oiseau peut le manger et semer. Découverte à la 1ʳᵉ bouchée amère (hook A),
    # créditée à chaque bouchée amère suivante (`maitrise_detection`). Sans chiffre.
    "comestibilité": {
        1: "Toutes les feuilles ne se valent pas sous la dent. Celle du basilic ou de "
           "la mâche est douce ; celle de la tomate est amère, et en manger fait "
           "mal au ventre. Un même pied peut porter une feuille amère et un fruit "
           "délicieux.",
        2: "L'amertume est une défense. La plante fabrique, organe par organe, des "
           "substances qui découragent ceux qui la broutent : la feuille de tomate "
           "protège la plante, son fruit mûr invite à être mangé pour semer ses "
           "graines. Le goût se transmet : d'un pied à l'autre, une feuille est un "
           "peu plus ou un peu moins amère, un fruit un peu plus ou moins doux.",
        3: "Se défendre coûte, et ce coût se paie : dans une même espèce, la feuille "
           "la plus amère est la moins rongée, la plus douce la plus broutée. D'une "
           "espèce à l'autre, notre goût ne dit plus rien, chaque bête a son menu : "
           "la chenille va à l'ortie et au chou, la limace laisse le thym, le "
           "doryphore vit sur la tomate. Ce qui est poison pour nous ne l'est pas pour tous — la "
           "baie du lierre nourrit le merle, qui en sème les graines plus loin. En "
           "gardant les graines des pieds les plus doux, le jardinier sélectionne "
           "le goût ; en laissant faire le milieu, ce sont les brouteurs qui "
           "trient, et la défense revient.",
    },

    # Phosphore (lire sous terre ①, DEC-28) : découvert aux premières feuilles pourpres. Ses
    # deux causes, et rien de plus que ce que le moteur fait : terre froide, terre pauvre, et
    # le réseau des racines qui n'en apporte que s'il en manque (DEC-53).
    "phosphore": {
        1: "À la fin de l'hiver, des feuilles tournent au pourpre, les plus vieilles "
           "d'abord, sans tache ni trou. Sur certaines plantes la couleur s'en va avec les "
           "beaux jours ; sur d'autres elle reste, et la plante grandit peu.",
        2: "Ces plantes manquent de phosphore, dont elles ont besoin pour faire du tissu "
           "neuf. Les sucres qu'elles n'emploient plus se changent en pigments rouges. Le "
           "phosphore voyage très mal dans la terre : la racine doit aller le toucher. Une "
           "terre froide le retient, et il suffit qu'elle se réchauffe ; une terre vidée "
           "n'en a plus à donner, et le beau temps n'y change rien.",
        3: "Le phosphore tourne en rond : la plante le prend, ses feuilles mortes et le "
           "compost le rendent. Là où il manque, les champignons des racines vont le "
           "chercher plus loin qu'elles, contre des sucres ; en terre riche, la plante s'en "
           "passe. Une bêche qui retourne la terre coupe ces fils, et la moutarde, qui ne "
           "les nourrit pas, laisse derrière elle une terre où ils ont reculé : la culture "
           "suivante peut rougir.",
    },

    # Les profondeurs (lire sous terre ②, EX-42) : découvertes au premier trou creusé ou à la
    # première soif (`tools/simserver/terre_pont.py`). Réserves et descente de l'eau :
    # `fields/sous_sol/eau.py` ; arrosage et fond d'argile : DEC-47.
    "profondeurs": {
        1: "Un trou montre trois étages. Le haut, sur la hauteur d'un fer de bêche, porte "
           "l'humus et la plupart des racines. Le milieu descend jusqu'au genou. Le fond va "
           "plus bas qu'un homme n'est grand. La surface ne dit pas ce qu'il y a dessous : une "
           "bonne terre peut reposer sur de l'argile, du sable ou de la roche.",
        2: "L'air ne sèche que le haut. Le milieu et le fond gardent leur eau tant qu'aucune "
           "racine ne vient la boire. La terre franche en a le plus à donner. L'argile en tient "
           "beaucoup mais la serre, et en rend un peu moins ; le sable, bien moins ; la roche, "
           "presque rien, et les racines s'y arrêtent. L'eau de trop descend : vite dans le "
           "sable, lentement dans l'argile, où elle prend la place de l'air.",
        3: "Les racines vont peu à peu vers l'étage qui les nourrit. Un gros arrosage de temps "
           "en temps descend, et les fait descendre avec lui ; un peu d'eau chaque semaine les "
           "garde en haut. Sur un fond d'argile, c'est l'inverse : l'eau n'y passe pas, elle "
           "chasse l'air, et les racines remontent. Mieux vaut y verser moins à la fois. L'eau "
           "de l'hiver emporte aussi l'azote vers le fond ; une terre couverte à l'automne en "
           "garde une bonne part.",
    },

    # Succession (petits correctifs ②) : découverte au premier arbre venu seul. Sa fiche était
    # écrite avec les phénomènes, sans jamais s'ouvrir ; on la sert telle quelle.
    "succession": _PHENOMENES["succession"],
}

# Nom affiché, quand la clé ne suffit pas.
TITRES: dict[str, str] = {"profondeurs": "les profondeurs de la terre"}
