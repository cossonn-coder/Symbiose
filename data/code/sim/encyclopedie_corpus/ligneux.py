"""
SYMBIOSE — sim/encyclopedie_corpus/ligneux.py
Fiches des LIGNEUX et de la guilde humide : arbres pérennes, essences
forestières, guilde marécageuse (HYDROLOGIE ⑤), arbre de la trogne (PÉRIPHÉRIE ⑥).
DONNÉE éditoriale pure — aucune logique, aucun import moteur. Éclaté de
l'ex-monolithe `sim/encyclopedie_corpus.py` (402 LDC, zone rouge) au refactor de
clôture du sprint PÉRIPHÉRIE ; `__init__.py` réassemble `FICHES` dans le MÊME
ordre, l'API publique lue par les appelants est inchangée.

Voix « naturaliste qui observe » (3ᵉ personne, descriptive et factuelle), 3 niveaux
par entrée — cf. le docstring du paquet pour le contrat complet.
"""
from __future__ import annotations

FICHES_LIGNEUX: dict[str, dict[int, str]] = {
    # === Arbres pérennes ===
    "figuier": {
        1: "Petit arbre à grandes feuilles lobées, écorce grise lisse, figues "
           "vertes/violettes.",
        2: "Pérenne caduc méditerranéen, résistant à la sécheresse une fois établi ; "
           "aime la chaleur réverbérée d'un mur. Méridional, il ne lève spontanément de "
           "graine que sur sol bien chaud — contrairement aux ligneux tempérés qui "
           "germent au frais du printemps. Figue commune : elle noue sans pollinisateur et mûrit "
           "de la fin d'été au début de l'automne. Mais sa graine n'est fertile que "
           "fécondée par le blastophage, une minuscule guêpe des pays à hiver doux ; "
           "loin d'elle, la figue n'a que des graines vides et l'arbre ne se renouvelle "
           "que par sa souche : il ne drageonne pas en continu, mais quand il meurt ou "
           "perd sa tête (gel, casse, coupe au ras), elle relance de vigoureux rejets "
           "à ses pieds — si elle n'est pas elle-même épuisée.",
        3: "Idéal en espalier sud (microclimat chaud, albédo du mur) ; figues = manne "
           "pour oiseaux et insectes en fin d'été. Ombre dense estivale.",
    },
    "pommier": {
        1: "Arbre à houppier arrondi, floraison blanche-rosée au printemps, pommes.",
        2: "Pérenne caduc nécessitant du froid hivernal (vernalisation) et une "
           "pollinisation croisée (deux variétés). Pommes mûres en septembre-octobre. "
           "Longévité de plusieurs décennies. Coupé ou tombé, il rejette un peu de "
           "souche — moins qu'une essence de taillis.",
        3: "Cœur du verger : fleurs = ressource pollinisatrice majeure du printemps ; "
           "sensible au carpocapse (guetter les auxiliaires/mésanges). Porte tout un "
           "cortège d'espèces.",
    },
    "cerisier": {
        1: "Arbre élancé, écorce annelée brillante, floraison blanche abondante, "
           "cerises.",
        2: "Pérenne caduc à floraison très précoce, sensible aux gelées tardives ; "
           "croissance rapide. Cerises mûres dès le début de l'été, vite tombées. "
           "Sa souche rejette fort quand l'arbre meurt ou qu'on le coupe.",
        3: "Sa floraison hâtive est une des premières grandes tables des "
           "pollinisateurs ; cerises = aimant à oiseaux. Le merle les avale sur "
           "l'arbre et rend les noyaux sous ses perchoirs — grands arbres, arbres "
           "morts debout, piquets : c'est là, loin de la mère, que lèvent les jeunes "
           "cerisiers, quand le mulot ne les a pas trouvés avant.",
    },
    "noyer": {
        1: "Grand arbre à large couronne, feuilles composées aromatiques, noix en brou.",
        2: "Pérenne caduc de grande taille, croissance lente, longévité séculaire ; "
           "émet de la juglone. Pollen porté par le vent : un noyer seul noue peu. Noix "
           "mûres en automne. Il rejette un peu de souche, surtout jeune.",
        3: "Allélopathique : la juglone inhibe nombre de plantes sous sa couronne — crée "
           "une niche particulière. Ombre profonde ; noix nourrissent la faune : "
           "l'écureuil les enterre à la lisière des arbres, le geai plus loin, et les "
           "noix oubliées font les jeunes noyers.",
    },
    "chene": {
        1: "Arbre massif à couronne étalée, feuilles lobées, glands.",
        2: "Pérenne caduc de très longue vie, croissance lente ; symbiose "
           "ectomycorhizienne étendue. Recépé, sa souche rejette fort : c'est l'arbre "
           "des taillis-sous-futaie. Ses glands mûrissent à l'automne et tombent au "
           "pied ; certaines années, tous les chênes en croulent ensemble (glandée), "
           "puis plusieurs années maigres suivent.",
        3: "Espèce clé de voûte : héberge une biodiversité immense (insectes, oiseaux, "
           "champignons) ; glands = ressource majeure ; pivot du wood-wide-web de la "
           "lisière. Le geai enterre les glands un à un en terrain découvert et en "
           "oublie : c'est lui qui plante la chênaie, jusque dans la prairie. Le mulot "
           "mange presque tout ce qui tombe — sauf les années de glandée, trop "
           "abondantes pour lui : c'est alors que les chênes lèvent.",
    },
    # Essences forestières normandes (sprint RENDU AMBIANCE T1, D58)
    "hetre": {
        1: "Grand arbre au houppier ovoïde très dense, écorce lisse gris argenté, "
           "feuilles ovales luisantes bordées de cils, faînes en bogue hérissée.",
        2: "Pérenne caduc de grande taille, croissance lente et longévité séculaire ; "
           "anémophile (chatons). Son houppier fermé projette une ombre profonde : "
           "peu de choses poussent sous une hêtraie. Aime les sols frais et bien "
           "drainés ; marcescent, il garde souvent ses feuilles rousses tout l'hiver. "
           "Sa souche rejette mal : on recèpe un charme, pas un hêtre. Ses faînes "
           "tombent à l'automne, abondantes une année sur plusieurs (faînée), rares "
           "entre deux.",
        3: "Bâtisseur de la « hêtraie cathédrale » : son ombre dense trie la flore du "
           "sous-bois (sciaphiles strictes) et étouffe la concurrence. Ses faînes "
           "nourrissent la faune les années de fainée ; sa litière lente et son réseau "
           "ectomycorhizien tissent un humus forestier profond — climax de nos forêts. "
           "Geai et écureuil cachent ses faînes et en oublient ; les années de faînée "
           "rassasient les mulots, et la relève passe.",
    },
    "bouleau": {
        1: "Arbre élancé à écorce blanche se détachant en lambeaux, houppier léger et "
           "retombant, petites feuilles triangulaires qui frémissent au moindre vent.",
        2: "Pérenne caduc PIONNIER à croissance rapide et vie brève (pour un arbre) ; "
           "anémophile. Ses graines ailées, produites en masse, colonisent au loin les "
           "sols nus et remués. Houppier clairsemé → ombre légère, sous-bois lumineux. "
           "Rustique, frugal, il s'installe là où rien d'autre ne tient encore. Sa "
           "souche rejette peu : il revient par la graine plus que par le pied.",
        3: "Éclaireur de la succession forestière : premier arbre à gagner une friche "
           "ou une trouée, il abrite et ombrage légèrement les essences climaciques "
           "(chêne, hêtre) qui le remplaceront. Son couvert clair, sa litière rapide à "
           "se décomposer et ses nombreux hôtes (insectes, champignons) amorcent le "
           "sol forestier. Arbre de lisière par excellence.",
    },
    # Arbuste des caches (sprint ZOOCHORIE ③, D42). N1 = ce qu'on voit, le recépage et
    # le rôle des noisettes oubliées ne viennent qu'aux niveaux suivants (philo #6).
    "noisetier": {
        1: "Arbuste en touffe de nombreuses tiges droites et lisses, brun-gris luisant, "
           "grandes feuilles rondes et duveteuses ; en plein hiver, sur le bois nu, "
           "pendent des chatons jaunes qui fument de pollen au moindre souffle.",
        2: "Pérenne caduc de lisière et de sous-bois clair, il supporte une ombre "
           "légère. Anémophile et le premier à fleurir de l'année : les chatons mâles "
           "lâchent leur pollen au vent, qui le porte jusqu'aux fleurs femelles, "
           "minuscules bourgeons d'où sortent quelques filaments rouges. Un pied seul "
           "noue mal ; plusieurs pieds proches se fécondent. Les noisettes, vertes "
           "dans leur collerette, mûrissent en septembre et tombent en octobre, "
           "abondantes une année sur deux. Coupée au ras, la souche repart en gerbe.",
        3: "Garde-manger de la faune : écureuil, mulot et geai récoltent les noisettes "
           "et les cachent pour l'hiver ; celles qu'ils oublient lèvent au printemps, "
           "loin du pied — ce sont ces étourderies qui plantent les haies. Recépé tous "
           "les sept à dix ans, il donne des perches droites (piquets, vannerie, "
           "claies) et repart plus dru : la souche vit des siècles quand les tiges ne "
           "passent pas le demi-siècle. Ses chatons précoces sont aussi la première "
           "manne de pollen des abeilles à la sortie de l'hiver.",
    },
    # Arbre de haie, bois de manche (sprint OUTILS INCARNÉS ⑤, D149). N1 = la
    # silhouette ; le recépage et le bois de manche ne viennent qu'aux niveaux suivants.
    "frene": {
        1: "Grand arbre élancé à l'écorce gris clair, lisse puis finement crevassée, "
           "aux branches qui remontent en candélabre ; feuilles composées de folioles "
           "dentées, bourgeons d'un NOIR de velours ; tout l'hiver pendent des grappes "
           "de graines ailées, brunes et sèches comme du papier.",
        2: "Pérenne caduc de haie et de lisière, il aime les sols frais, riches, plutôt "
           "calcaires, et supporte que l'eau y passe sans y croupir. C'est le dernier à "
           "feuiller au printemps et l'un des premiers à perdre ses feuilles, souvent "
           "encore vertes. Anémophile : ses fleurs nues, sans pétales, s'ouvrent avant "
           "les feuilles et lâchent leur pollen au vent. Ses samares mûrissent en "
           "grappes et partent sous le vent ; elles passent un hiver au sol avant de "
           "lever. Cousin inattendu du jasmin et de l'olivier.",
        3: "Le bois des manches : dur, nerveux, il plie sous le choc sans se fendre — "
           "bêche, hache, fourche, brancard et timon sortaient du frêne. Recépé ou "
           "étêté, la souche repart en tiges droites qu'on laisse grossir pour les "
           "manches ; émondé, il nourrissait les bêtes de ses feuilles en été sec. Son "
           "houppier clair laisse pousser l'herbe dessous, d'où sa place dans les prés "
           "et les haies. Sa litière, riche et vite décomposée, fait un humus doux où "
           "travaillent les vers. Mais un manche de frêne laissé dehors pourrit vite : "
           "on le range.",
    },
    "charme": {
        1: "Arbre moyen au tronc CANNELÉ, sinueux et « musclé », écorce grise lisse, "
           "feuilles ovales plissées et doublement dentées, fruits en grappes d'ailettes.",
        2: "Pérenne caduc du bocage, à bois très dur et dense ; anémophile. Houppier de "
           "densité moyenne, ombre modérée. Supporte remarquablement la taille répétée — "
           "d'où son emploi ancestral en haies et charmilles. Marcescent comme le hêtre. "
           "Croissance moyenne, longévité intermédiaire. Coupé au ras, sa souche "
           "rejette en cépée : c'est l'essence de taillis par excellence.",
        3: "Charpente vivante du bocage normand : conduit en haie ou en têtard, il "
           "structure le paysage, brise le vent et abrite une faune dense (oiseaux "
           "nicheurs, auxiliaires). Compagnon fréquent du chêne dans la chênaie-charmaie. "
           "Son bois dur fut le bois de feu et d'outil des campagnes.",
    },

    # === Guilde marécageuse (sprint HYDROLOGIE & MARÉCAGES ⑤) ===
    "aulne": {
        1: "Arbre de bord d'eau au tronc droit, écorce sombre crevassée, feuilles "
           "arrondies au bout comme échancré, petits « cônes » ligneux persistant "
           "l'hiver et chatons pendants.",
        2: "Pérenne caduc PIONNIER des berges et sols gorgés, anémophile (chatons). "
           "Il pousse LES PIEDS DANS L'EAU là où les autres arbres pourrissent : ses "
           "racines abritent des nodosités où vit la bactérie Frankia, qui FIXE "
           "l'azote de l'air — comme une légumineuse, mais un arbre. Il enrichit ainsi "
           "un sol pauvre et noyé. Recépé ou tombé, sa souche rejette fort.",
        3: "Bâtisseur des ripisylves : il stabilise les berges, ombrage l'eau, et sa "
           "fixation d'azote AMÉLIORE le sol autour de lui — un vrai pionnier "
           "améliorateur des terrains humides que rien ne colonise. Sa litière et son "
           "azote amorcent une zone humide vivante ; ses graines flottantes essaiment "
           "au fil de l'eau. Là où une cuvette se gorge, l'aulne prospère quand le "
           "fruitier de terrain sec dépérit — il RÉVÈLE l'eau qui stagne.",
    },
    # === L'arbre de la trogne (sprint PÉRIPHÉRIE ⑥) ===
    # N1 = la SILHOUETTE seule (philo #6 : le rejet de souche est une DÉCOUVERTE, pas
    # une consigne — il n'apparaît qu'au N2, quand le joueur a fait le cycle).
    "saule": {
        1: "Arbre de bord d'eau au houppier ample et retombant, longues feuilles "
           "étroites d'un vert argenté au revers, rameaux souples et flexibles ; "
           "au sortir de l'hiver, des chatons duveteux couvrent le bois encore nu.",
        2: "Pérenne caduc de ripisylve, à croissance TRÈS rapide et à vie brève pour un "
           "arbre. Il pousse les pieds dans l'eau, là où les racines des autres "
           "pourrissent. Ses chatons s'ouvrent AVANT les feuilles et donnent nectar et "
           "pollen quand presque rien d'autre n'est fleuri — les butineurs sortis "
           "d'hibernation y trouvent leur première table. Un rameau cassé, tombé dans "
           "la vase, refait des racines tout seul : il se bouture sans qu'on l'aide.",
        3: "Arbre-atelier du bocage : coupé au ras, il ne meurt pas — la souche rejette "
           "en une gerbe de tiges droites, bonnes à la vannerie et au chauffage, "
           "indéfiniment. Étêté haut et régulièrement, il devient une TROGNE : un fût "
           "trapu qui se creuse avec les années et abrite chouettes, chauves-souris et "
           "insectes du bois mort. Paradoxe qui fut le savoir des paysans : le saule "
           "qu'on prélève tous les dix ans vit bien plus vieux que celui qu'on laisse "
           "libre — la coupe le rajeunit là où sa tête, trop lourde, finirait par le "
           "fendre. Ses racines tiennent la berge, son ombre tempère l'eau.",
    },
    "sphaigne": {
        1: "Coussin ras et spongieux d'un vert glauque à roussâtre, gorgé d'eau, sans "
           "vraie tige ni racine — une mousse molle qui tapisse les creux détrempés.",
        2: "Mousse (bryophyte) INGÉNIEUR des tourbières : elle ne prend pas racine, "
           "elle POMPE l'eau par capillarité et en retient des dizaines de fois son "
           "poids. En échangeant ses ions, elle ACIDIFIE le sol sous elle ; sa "
           "nécromasse antiseptique ne se décompose presque pas et s'accumule.",
        3: "Elle FABRIQUE son propre milieu : en retenant l'eau, en acidifiant et en "
           "empilant une litière imputrescible, elle transforme lentement une flaque "
           "en TOURBIÈRE — un sol acide, gorgé, où seules les acidophiles (myrtille, "
           "carnivores) tiennent. La tourbe qu'elle bâtit, couche après couche sur des "
           "siècles, est une mémoire du sol et un puits de carbone. Là où elle "
           "s'installe, elle ferme la porte aux plantes de sol riche et l'ouvre à un "
           "tout autre cortège.",
    },
    "drosera": {
        1: "Minuscule rosette rouge plaquée au sol, aux feuilles rondes hérissées de "
           "poils luisants coiffés d'une gouttelette gluante ; au-dessus, une frêle "
           "hampe portant de petites fleurs blanches.",
        2: "Petite carnivore des tourbières acides : ses poils gluants CAPTURENT les "
           "insectes (moustiques, moucherons) qu'elle digère. C'est ainsi qu'elle se "
           "procure l'AZOTE que le sol tourbeux, très pauvre, ne lui offre pas — elle "
           "chasse au lieu de puiser. Acidophile stricte, elle vit les pieds dans la "
           "tourbe gorgée que la sphaigne a fabriquée.",
        3: "Végétal-prédateur : en prélevant la nuée de moustiques au-dessus d'elle, "
           "elle RARÉFIE la faune de mare autour de son tapis — un flux insectes→azote "
           "qui l'AFFRANCHIT de la faim d'azote. Elle prospère précisément là où toute "
           "herbacée ordinaire dépérirait, faute d'azote, sur la tourbe acide et "
           "maigre : sa niche est un manque que sa chasse comble. Là où le rossolis "
           "abonde, l'eau dort acide et pauvre depuis longtemps — il SIGNE la "
           "tourbière mûre.",
    },
}
