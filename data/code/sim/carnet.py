"""
SYMBIOSE — sim/carnet.py
Le CARNET AUTO — première des quatre voix narratives (sprint Voix narratives,
tronçon ③, dettes D14 + D43).
Spec de référence : `docs/narration/voix/conception_voix_narratives.md` §2.1 + §5.

Voix « je », à la première personne. Le carnet est un LECTEUR read-only du ledger
②  (`sim/journal.py`) : il ne consigne RIEN, n'avance aucun tick, n'utilise aucun
RNG. Pour chaque entrée du ledger il choisit un CONCEPT (table `CONCEPT_DE`, §5.0)
puis un REGISTRE :

  - DESCRIPTIF tant que le concept n'est pas maîtrisé (palier < SEUIL_CARNET) —
    « Le plant de tomate fait grise mine. »
  - INTERPRÉTATIF dès que le palier du CONCEPT atteint le seuil — « Encore la
    soif : ce sol draine trop vite, je le sais maintenant. »

Le registre se recalcule À LA CONSULTATION (révélation rétroactive, décision B du
doc §0) : une vieille note « se comprend » quand on finit par maîtriser sa cause.
Le palier lu est celui du CONCEPT de l'entrée (pas de l'espèce) — maîtriser
*l'eau* éclaire toutes les notes de soif, pas seulement celles d'une espèce.

GARDE-FOU DE COUCHE (identique à `journal.py` / `maitrise.py`) : `carnet` est au
niveau `sim`, AU-DESSUS du tick. **`engine`/`fields`/`plants` ne l'importent
JAMAIS.** Il lit `game_state["journal"]` (②) et `maitrise.palier` (D12). Pas de
joueur consigné → `carnet_lire` renvoie `[]` (no-op golden, jamais de crash).

CORPUS = LIVRABLE ÉDITORIAL (doc §5) : les tables ci-dessous sont de la DONNÉE
recopiée fidèlement du doc, pas de la logique. Ne pas réécrire les gabarits.
"""
from __future__ import annotations

from sim import maitrise
from sim.vision import palier_lu   # vision (sol qui respire ⑥) : lecture transcendante le temps de l'effet
from sim.signes_corpus import SIGNES
from sim.champignon_encyclo import FICHES_CHAMPIGNON
from sim.premieres_fois import PREMIERES
from sim.arbre_venu_seul import CARNET as VENU_SEUL, CONCEPT as SUCCESSION, KIND as KIND_VENU_SEUL
from sim import conservation, trous

# --- Calibrage (PLACEHOLDER NOMMÉ, à régler post-test D12.4) ------------------
# Palier du CONCEPT à partir duquel la note bascule en interprétatif (décision B
# du doc §0). Le réglage d'aide « interprétatif anticipé » (Options, défaut NON,
# cf. CLAUDE.md) ramène ce seuil à 1 pour le joueur concerné — voir `_seuil`.
SEUIL_CARNET = 3
SEUIL_ANTICIPE = 1

# Concept de repli quand une paire (kind, cause) n'est pas tabulée (§5.0) : on ne
# crashe JAMAIS sur un événement inattendu (kickoff « Pièges »), on le range sous
# un concept neutre et on garde un gabarit générique (cf. _GABARIT_FALLBACK).
CONCEPT_FALLBACK = "observation"


# --- Table CONCEPT_DE[(kind, cause)] → concept (doc §5.0, VERBATIM) -----------
# Quel concept de maîtrise « gate » le registre de chaque entrée. Les causes de
# reproduction (auto/biparental/introgr.) mappent toutes vers `reproduction`,
# comme le doc l'écrit en une seule ligne ; la « levée (reprise) » est un cas
# spécial dont le concept EST sa cause (eau/lumière/météo) → traité par code dans
# `_concept_de` plutôt que par une entrée figée.
CONCEPT_DE: dict[tuple[str, str | None], str] = {
    ("germination", None):        "succession",
    ("stagnation", "sec"):        "eau",
    ("stagnation", "noyé"):       "eau",
    ("stagnation", "ombre"):      "lumière",
    ("stagnation", "froid"):      "météo",
    ("floraison", None):          "pollinisation",
    ("nouaison", None):           "pollinisation",
    ("reproduction", "auto"):        "reproduction",
    ("reproduction", "biparental"):  "reproduction",
    ("reproduction", "introgr."):    "reproduction",
    ("reproduction", None):          "reproduction",
    # Émission clonale (sprint LUXURIANCE ②/④) : la colonie perpétue la lignée SANS
    # graine (clone). Cause = le MODE (stolon/rhizome/drageon) → même concept
    # « reproduction », mais le gabarit distingue le tapissage doux (stolon) de la
    # colonie qui court (rhizome, « envahissante à surveiller »).
    ("ramet", "stolon"):             "reproduction",
    ("ramet", "rhizome"):            "reproduction",
    ("ramet", "drageon"):            "reproduction",
    ("ramet", "touffe"):             "reproduction",   # celles qui courent sans être « clonales »
    # Bouture PAR LE JOUEUR (sprint PALETTE DE GESTES ②) : multiplication végétative
    # DÉLIBÉRÉE — le greffon prélevé est un clone, comme le ramet spontané, mais
    # l'acte est volontaire. Même concept « reproduction » → le carnet bascule en
    # interprétatif au seuil du concept (§6). Câblé ici pour quand le pont journalise
    # une bouture réussie au ledger ; texte via le gabarit générique (gracieux).
    ("bouture", None):               "reproduction",
    # Greffe PAR LE JOUEUR (sprint PALETTE DE GESTES ③) : soudure aérien/racinaire —
    # le porte-greffe adopte l'identité aérienne du greffon (D8). Comme la bouture,
    # c'est une multiplication VÉGÉTATIVE délibérée (pas de graine, pas de brassage)
    # → même concept « reproduction ». Le carnet bascule en interprétatif au seuil du
    # concept (§6) ; texte via un gabarit dédié ci-dessous (le découplage aérien/
    # racinaire mérite sa note distincte du clonage à l'identique de la bouture).
    ("greffe", None):                "reproduction",
    ("mort", "sénescence"):       "sénescence",
    ("mort", "asphyxie"):         "eau",
    ("mort", "gel"):              "météo",
    ("mort", "conflit"):          "compétition",   # plus produit (chronique ①), gardé
    # Causes de mort lues dans `[raison]` des lignes ✗ (chronique des espèces ①,
    # `evenements.CAUSE_DE_RAISON`). Concepts EXISTANTS : ravageurs, maladie (propre
    # au carnet), météo, eau, lumière, sénescence. `usure` (mortalité de fond) et
    # `autre` (raison non classée) n'ont PAS de concept → CONCEPT_FALLBACK.
    ("mort", "herbivorie"):       "ravageurs",
    ("mort", "maladie"):          "maladie",
    ("mort", "grele"):            "météo",
    ("mort", "froid"):            "météo",   # famine après lésions de froid (stress au bilan ⑤)
    ("mort", "vent"):             "météo",
    ("mort", "secheresse"):       "eau",
    ("mort", "ombre"):            "lumière",
    ("mort", "fin_de_cycle"):     "sénescence",
    ("ravageur", None):           "ravageurs",
    # Herbivorie RACINAIRE du campagnol (sommet trophique ①) : même concept de
    # maîtrise « ravageurs » que le nuisible de saison — le joueur y apprend la
    # régulation top-down (le super-prédateur ② en fera une boucle). Le carnet
    # bascule en interprétatif au seuil du concept « ravageurs » (§6).
    ("ravageur", "rongeur_racinaire"): "ravageurs",
    ("abscission", None):         "décomposition",
    ("acclimatation", None):      "adaptation",          # D43 (doc §5.1 dernière ligne)
    # Rosée & gelée blanche (sprint météo→champs ⑤) : aléas CLIMATIQUES nocturnes,
    # gatés par le concept « météo » → le carnet bascule en interprétatif au seuil
    # météo (D12), exactement comme le froid/gel (cohérent §6 du doc de conception).
    ("rosee", None):              "météo",
    ("gelee_blanche", None):      "météo",
    # Transport éolien de la litière (sprint VENT ⑦, §5.6) : le vent charrie la
    # matière de surface et la dépose sous le vent → un fait de DÉCOMPOSITION (la
    # litière qui s'amasse au pied d'un abri amorce l'humus de demain), gaté par le
    # concept « décomposition » comme l'abscission.
    ("transport_litiere", None):  "décomposition",
    # Carnivorie végétale (hydrologie & marécages ⑥) : la Drosera prélève la nuée
    # de moustiques → azote INTERNE (elle échappe à la faim d'azote). Concept NEUF
    # « carnivorie » (gate le registre du carnet ; palier défaut → descriptif tant
    # qu'il n'est pas maîtrisé). Le joueur y apprend le flux insectes→azote et la
    # niche du manque comblé par la chasse (§5, doc voix).
    ("carnivorie", None):         "carnivorie",
    # Levée de la molène sur terre viciée (sprint MÉMOIRE D'INOCULUM ③) : l'indicatrice
    # ne germe QUE sur inoculum élevé (porte `arch_inoculum`) → sa germination porte la
    # cause `sol_vicie` (posée par `evenements.py`) et gate le registre sous le concept
    # NEUF « maladie ». Concept propre au carnet (comme carnivorie/sénescence, hors
    # `encyclopedie_types.CONCEPTS`) : reste descriptif tant que non maîtrisé.
    ("germination", "sol_vicie"): "maladie",
    # Flore de prairie (sprint TRÈFLE DOMINANT ②) : la levée dit l'azote du plot. Dactyle
    # et ortie lèvent sur sol riche, la fétuque sur sol moyen ou pauvre (`FLORE_SPONTANEE`).
    # Concept « azote », propre au carnet comme « maladie » ; c'est lui qui révèle le cycle.
    ("germination", "sol_riche"): "azote",
    ("germination", "sol_maigre"): "azote",
    # Trèfle à quatre feuilles cueilli (sprint TRÈFLE DOMINANT ③, `sim/quatre_feuilles.py`) :
    # une variation d'un seul pied, que ses stolons ne reçoivent pas → « reproduction ».
    ("quatre_feuilles", None):     "reproduction",
    # PAYSAGE de la ceinture (sprint PÉRIPHÉRIE ⑥) : les gestes de lisière, d'eau et de
    # roche, et les réponses du terrain. Quatre concepts NEUFS propres au carnet (comme
    # carnivorie/maladie, hors `encyclopedie_types.CONCEPTS`) → la note reste descriptive
    # tant qu'ils ne sont pas maîtrisés. Le concept est choisi sur ce que le geste
    # ENSEIGNE, pas sur l'outil employé :
    #   - abattre → `brise_vent` : ce qu'on perd d'abord, c'est l'écran (le vent entre,
    #     la rafale décroche derrière ce qui reste) ;
    #   - receper → `rejet_de_souche` : la souche vit ou meurt, toute la leçon du taillis ;
    #   - eteter  → `lisiere` : la seule coupe qui prélève SANS défaire la lisière
    #     (densité conservée : abri, corridor et ombre restent) ;
    #   - endiguer/deriver/creuser + rupture d'ouvrage → `eau` (concept existant : on
    #     déplace l'eau, on ne la crée pas) ;
    #   - entailler + éboulis → `erosion` : la terre qui descend, seule trace lisible
    #     de l'irréversible.
    ("coupe", "abattre"):         "brise_vent",
    ("coupe", "receper"):         "rejet_de_souche",
    # Rejets de souche SPONTANÉS (sprint frein rejets figuier ④) : même leçon que le
    # recépage — la souche vit ou meurt. Cause `souche` = l'arbre est mort ;
    # `perte_couronne` = il vit mais a perdu sa tête (casse, neige, taille au ras).
    ("rejet", "souche"):          "rejet_de_souche",
    ("rejet", "perte_couronne"):  "rejet_de_souche",
    ("coupe", "eteter"):          "lisiere",
    ("terrassement", "endiguer"): "eau",
    ("terrassement", "deriver"):  "eau",
    ("terrassement", "creuser"):  "eau",
    ("terrassement", "entailler"): "erosion",
    ("rupture", None):            "eau",
    ("eboulis", None):            "erosion",
    # ZOOCHORIE (sprint zoochorie ⑦) — concept neuf `dispersion` : qui sème quoi, où.
    # La graine tombée au PIED de la mère (`chute`) n'est pas une dispersion : c'est la
    # lignée qui se ressème → `reproduction` (la voix qu'avait la recrue abstraite
    # `🌰 Reproduction` de ces espèces avant le ②). La GLANDÉE est rattachée à
    # `dispersion` plutôt qu'à un concept à part : elle n'a de sens que par ce qu'elle
    # fait aux mangeurs de graines (satiation → les glands échappent et lèvent) ; un
    # 2ᵉ concept serait un 2ᵉ palier jamais crédité (cf. D95).
    ("semis_spontane", "chute"):    "reproduction",
    ("semis_spontane", "merle"):    "dispersion",
    ("semis_spontane", "geai"):     "dispersion",
    ("semis_spontane", "ecureuil"): "dispersion",
    ("semis_spontane", "mulot"):    "dispersion",
    ("semis_spontane", "ceinture"): "dispersion",
    ("frugivorie", "merle"):        "dispersion",
    ("frugivorie", "geai"):         "dispersion",
    ("frugivorie", "ecureuil"):     "dispersion",
    ("cache", "mulot"):             "dispersion",
    ("glandee", None):              "dispersion",
    # LIGNÉE (D139 ④) : le joueur ressème une graine de SA récolte (`planter`, ligne
    # `sim/lignee`). Cause = où en est la lignée (F de la graine) ; concept neuf
    # « lignée » (encyclopédie + palier), descriptif tant qu'il n'est pas maîtrisé.
    ("lignee", "fixee"):            "lignée",
    ("lignee", "en_voie"):          "lignée",
    ("lignee", "melangee"):         "lignée",
    # GOÛT (D139 caractères vivants ②, `sim/gout.py`) : une bouchée amère ou toxique
    # du jardinier (`manger`). Concept NEUF « comestibilité », propre au carnet (comme
    # maladie) : descriptif = ce qu'on a senti ; interprétatif = la défense de la plante.
    ("gout", "amer_feuille"):       "comestibilité",
    ("gout", "amer_fruit"):         "comestibilité",
    ("gout", "toxique_feuille"):    "comestibilité",
    ("gout", "toxique_fruit"):      "comestibilité",
    # Fleurs fanées SANS GRAINES (D139 caractères ⑤, `sim/fanaison.py`) : la cause se
    # comprend au palier de la POLLINISATION (le manque de butineurs).
    ("fanaison", "sans_graines"):   "pollinisation",
    ("fanaison", "sans_graines_vent"): "pollinisation",
    # REPIQUAGE (départ du jardin ④, `sim/repiquage.py`) : sortir un plant du pot, c'est
    # l'issue du jardinage HORS-SOL (concept existant) — la leçon : le pot donne de
    # l'avance, mais un pot trop longtemps habité se paie au repiquage.
    ("repiquage", "motte"):         "jardinage_hors_sol",
    ("repiquage", "chignon"):       "jardinage_hors_sol",
}

# Concept de la « levée (reprise) » : doc §5.0 dit « = la cause (eau / lumière /
# météo) ». La reprise hérite donc du concept de ce qui la bloquait. On mappe la
# cause de reprise (sec/noyé → eau, ombre → lumière, froid → météo) ; cause None
# → succession (reprise spontanée).
_CONCEPT_LEVEE: dict[str | None, str] = {
    "sec": "eau", "noyé": "eau", "ombre": "lumière", "froid": "météo",
    None: "succession",
}


def _concept_de(kind: str, cause: str | None) -> str:
    """Concept qui gate le registre d'une entrée (§5.0). Cas spécial « levée » :
    son concept EST sa cause (la reprise se comprend quand on maîtrise ce qui
    bloquait). Toute paire inconnue → CONCEPT_FALLBACK (jamais de crash, kickoff
    « Pièges »)."""
    if kind == "levée":
        return _CONCEPT_LEVEE.get(cause, "succession")
    return CONCEPT_DE.get((kind, cause), CONCEPT_FALLBACK)


# --- Table GABARIT[(kind, cause, registre)] → texte (doc §5.1, VERBATIM) ------
# Voix interne 1ʳᵉ personne. Slots : {e} = espèce, {l} = lieu (dérivé de la zone),
# {s} = saison/semaine. Recopié des 2 colonnes du doc §5.1 (descriptif | interpré-
# tatif). La « levée (reprise) » porte la cause `=cause levée` dans le doc → on la
# tabule sous cause None (le gabarit ne dépend pas finement de la cause de reprise).
_D = "descriptif"
_I = "interprétatif"
GABARIT: dict[tuple[str, str | None, str], str] = {
    ("germination", None, _D): "Une pousse de {e} a levé {l}.",
    ("germination", None, _I): "{e} a germé {l} : le sol a enfin atteint sa chaleur de réveil — et mes lignées semblent lever un peu plus tôt chaque année.",

    # Molène sur terre viciée (sprint MÉMOIRE D'INOCULUM ③) — descriptif = ce qu'on VOIT
    # (elle prospère là où le reste peine, philo #5) ; interprétatif = la cause comprise
    # au seuil « maladie » (le sol chargé d'inoculum qu'il faut faire reposer/tourner).
    ("germination", "sol_vicie", _D): "Une rosette laineuse de {e} s'est installée {l}, là où le reste peine.",
    ("germination", "sol_vicie", _I): "{e} lève {l} : elle prospère sur cette terre lasse que les maladies passées ont chargée — le signe qu'il faut la laisser reposer, ou y tourner les familles.",
    ("germination", "sol_riche", _D): "{e} a levé {l}, drue et d'un vert sombre.",
    ("germination", "sol_riche", _I): "{e} lève {l} : la terre y est grasse d'azote, souvent celui du trèfle. Son ombre le fera reculer, puis le sol s'appauvrira et il reviendra.",
    ("germination", "sol_maigre", _D): "Une herbe fine, {e}, a levé {l}.",
    ("germination", "sol_maigre", _I): "{e} lève {l} : le sol y est encore maigre en azote, et elle s'en contente.",
    ("quatre_feuilles", None, _D): "Un trèfle à quatre feuilles {l}. Je l'ai cueilli, et ma fatigue est tombée d'un coup.",
    ("quatre_feuilles", None, _I): "Un trèfle à quatre feuilles {l}, seul de son tapis. Une variation de ce pied-là : ses stolons n'en héritent pas et le sol n'y est pour rien. Je l'ai cueilli quand même, et ma fatigue est tombée d'un coup.",

    ("stagnation", "sec", _D): "Le plant de {e} {l} fait grise mine, feuilles molles.",
    ("stagnation", "sec", _I): "Encore la soif {l} — ce sol draine trop vite pour {e}, je le sais maintenant.",
    ("stagnation", "noyé", _D): "{e} {l} a le pied dans l'eau, plus rien ne bouge.",
    ("stagnation", "noyé", _I): "Trop d'eau {l} : les racines de {e} étouffent, le sol ne ressuie pas.",
    ("stagnation", "ombre", _D): "{e} {l} s'étire, pâle, tiges filantes.",
    ("stagnation", "ombre", _I): "L'ombre {l} bride {e} — elle file chercher la lumière qu'on lui vole.",
    ("stagnation", "froid", _D): "{e} {l} est figée depuis le coup de froid.",
    ("stagnation", "froid", _I): "Le froid {l} a mis {e} en pause : sous son seuil, rien ne pousse.",

    ("levée", None, _D): "{e} {l}, longtemps à l'arrêt, est repartie.",
    ("levée", None, _I): "{e} {l} repart — j'ai levé ce qui la bloquait, et ça a payé.",

    ("floraison", None, _D): "{e} {l} s'est couverte de fleurs.",
    ("floraison", None, _I): "{e} fleurit {l} : la table est mise pour les butineurs, la nouaison se joue là.",
    ("nouaison", None, _D): "Des fruits se forment sur {e} {l}.",
    ("nouaison", None, _I): "Nouaison {l} — le pollen reçu a porté, le fruit grossira.",

    ("reproduction", None, _D): "{e} a essaimé alentour {l}.",
    ("reproduction", None, _I): "{e} se ressème {l} : la lignée se perpétue, le brassage a eu lieu.",

    # Émission clonale (sprint LUXURIANCE ②/④) : gabarits PAR MODE — le stolon
    # tapisse doucement (auto-limité par la lumière), le rhizome COURT (à surveiller).
    ("ramet", "stolon", _D): "{e} {l} a poussé un coulant : une jeune pousse s'y enracine.",
    ("ramet", "stolon", _I): "{e} tapisse {l} par stolons — un clone de la mère, tant que la lumière atteint le sol ; le couvert se densifie tout seul.",
    ("ramet", "drageon", _D): "Un rejet de {e} a percé le sol tout près {l}.",
    ("ramet", "drageon", _I): "{e} drageonne {l} : la souche relance des clones à ses pieds, la touffe s'épaissit.",
    ("ramet", "rhizome", _D): "{e} {l} a ressurgi un peu plus loin, hors de la touffe mère.",
    ("ramet", "rhizome", _I): "{e} court {l} par ses rhizomes — un clone loin de la mère, même à l'ombre : à surveiller, la colonie gagne vite.",
    ("ramet", "touffe", _D): "La touffe de {e} s'est élargie {l} : une jeune pousse sort au bord.",
    ("ramet", "touffe", _I): "{e} avance {l} par son bord, un peu chaque printemps : la même plante, qui marche.",

    # Greffe PAR LE JOUEUR (sprint PALETTE DE GESTES ③) : soudure aérien/racinaire.
    # Descriptif = ce qu'on VOIT (la reprise, philo #5) ; interprétatif = le découplage
    # compris au seuil du concept reproduction (racines de l'un, couronne de l'autre).
    ("greffe", None, _D): "La greffe de {e} {l} a pris : le rameau soudé repart.",
    ("greffe", None, _I): "{e} greffé {l} : les racines de l'hôte portent désormais une autre couronne — j'ai marié deux plantes en une, ce que la graine ne sait pas faire.",

    ("mort", "sénescence", _D): "Le vieux pied de {e} {l} s'est éteint.",
    ("mort", "sénescence", _I): "{e} {l} a bouclé son cycle — la sénescence, pas un accident ; sa nécromasse nourrit déjà le sol.",
    ("mort", "asphyxie", _D): "{e} {l} a dépéri puis succombé.",
    ("mort", "asphyxie", _I): "Noyée {l} : l'excès d'eau prolongé a fini par tuer {e}.",
    ("mort", "gel", _D): "{e} {l} a été emportée par le gel.",
    ("mort", "gel", _I): "Le gel {l} a eu {e} — au-delà de sa rusticité, rien à faire.",
    ("mort", "conflit", _D): "{e} {l} a cédé la place à plus vigoureux.",
    ("mort", "conflit", _I): "Éclaircissage naturel {l} : {e} a perdu la course à la lumière et aux ressources.",
    # Causes lues dans `[raison]` (chronique des espèces ①). Descriptif = ce que je
    # VOIS au pied mort (philo #5) ; interprétatif = la cause comprise au seuil du
    # concept, première personne. `usure`/`autre` sans concept : même texte, sobre.
    ("mort", "herbivorie", _D): "{e} {l} n'est plus qu'une tige rongée ; elle n'a pas repris.",
    ("mort", "herbivorie", _I): "Mangée {l} : les brouteurs ont eu {e} plus vite qu'elle ne repoussait — personne ne les tenait en respect.",
    ("mort", "maladie", _D): "{e} {l} s'est tachée, a noirci, puis s'est affaissée.",
    ("mort", "maladie", _I): "La maladie a emporté {e} {l} : l'humidité stagnante et un sol chargé d'inoculum lui ont donné prise.",
    ("mort", "grele", _D): "{e} {l} gît hachée après l'averse de grêle.",
    ("mort", "grele", _I): "La grêle {l} a eu {e} — un plant tendre et découvert, rien ne l'abritait.",
    ("mort", "froid", _D): "{e} {l}, ses feuilles détrempées par le froid, ne s'en est pas remise.",
    ("mort", "froid", _I): "Le froid {l} a eu {e} : chaque nuit trop fraîche lui ôtait des feuilles, et sans feuilles elle s'est épuisée.",
    ("mort", "vent", _D): "{e} {l} est cassée net au collet après le coup de vent.",
    ("mort", "vent", _I): "Le vent {l} a brisé {e} : une tige filée, jamais secouée, sans abri pour casser la rafale.",
    ("mort", "secheresse", _D): "{e} {l} s'est desséchée sur pied.",
    ("mort", "secheresse", _I): "La soif {l} a tué {e} : le sol nu a perdu son eau plus vite qu'il ne la recevait.",
    ("mort", "ombre", _D): "{e} {l}, pâle et filante, a fini par s'éteindre.",
    ("mort", "ombre", _I): "Affamée de lumière {l} : sous le couvert des plus grands, {e} n'a jamais pu se nourrir.",
    # Famine carbonée (D140 G ②) : réserves vidées par un bilan négatif durable
    # (ombre, défoliation, sécheresse). Pas de concept propre (repli observation).
    ("mort", "famine", _D): "{e} {l} a pâli, s'est dégarnie, puis s'est éteinte.",
    ("mort", "famine", _I): "{e} {l} s'est épuisée : elle dépensait plus qu'elle ne produisait, et ses réserves ont fini par manquer.",
    ("mort", "usure", _D): "{e} {l} s'est éteinte sans signe clair.",
    ("mort", "usure", _I): "{e} {l} s'est éteinte sans signe clair.",
    ("mort", "fin_de_cycle", _D): "{e} {l} a séché sur pied après avoir donné ses graines.",
    ("mort", "fin_de_cycle", _I): "{e} {l} a fini son cycle : ses graines sont au sol, la lignée attend le printemps.",
    ("mort", "autre", _D): "{e} {l} est morte.",
    ("mort", "autre", _I): "{e} {l} est morte, d'une cause que je ne sais pas encore lire.",

    ("ravageur", None, _D): "Des bestioles s'affairent sur {e} {l}.",
    ("ravageur", None, _I): "Pression de ravageurs {l} — si les auxiliaires sont là, l'équilibre se rétablit seul.",
    ("abscission", None, _D): "{e} {l} laisse tomber ses feuilles.",
    ("abscission", None, _I): "Abscission {l} : {e} se déleste avant l'hiver, sa litière amorce l'humus de l'an prochain.",

    ("acclimatation", None, _D): "Le feuillage de {e} {l} a pris un éclat cireux, glauque.",
    ("acclimatation", None, _I): "{e} {l} s'est acclimatée — et ses descendants naîtront pré-armés contre ce stress.",

    # Rosée & gelée blanche (sprint météo→champs ⑤) — aléas de tuile, sans espèce
    # ({e} = « le couvert »). Descriptif = ce qu'on VOIT le matin (philo #5) ;
    # interprétatif = la cause comprise au seuil météo (le sol nu/clair condense).
    ("rosee", None, _D): "Au matin {l}, le couvert perlait de gouttes scintillantes.",
    ("rosee", None, _I): "Rosée {l} — la nuit claire a fait condenser l'air sur le sol froid ; cette eau du matin freine la soif et abreuve la petite faune.",
    ("gelee_blanche", None, _D): "Une fine pellicule de givre blanc couvrait le sol {l} ce matin.",
    ("gelee_blanche", None, _I): "Gelée blanche {l} : sous le ciel dégagé le sol a gelé sa rosée ; le givre fondra et rendra son eau au réchauffement.",

    # Transport éolien de la litière (sprint VENT ⑦) — phénomène de tuile, sans
    # espèce ({e} = « le couvert »). Descriptif = ce qu'on VOIT après le coup de vent
    # (philo #5) ; interprétatif = la cause comprise au seuil décomposition (l'abri
    # piège la matière, qui s'y décompose et enrichit le coin).
    ("transport_litiere", None, _D): "Après le coup de vent {l}, les feuilles mortes s'étaient amassées le long de l'abri.",
    ("transport_litiere", None, _I): "Le vent {l} a charrié la litière jusqu'à l'abri : là où il ralentit, la matière s'amasse et nourrira ce coin de terre.",

    # Carnivorie végétale (hydrologie & marécages ⑥). Descriptif = ce qu'on VOIT
    # (la nuée qui se creuse au-dessus du rossolis, philo #5) ; interprétatif = la
    # cause comprise au seuil « carnivorie » (le flux insectes→azote qui affranchit
    # la plante de la faim d'azote sur la tourbe pauvre).
    # PAYSAGE de la ceinture (sprint PÉRIPHÉRIE ⑥) — faits de SECTEUR : ni plot ni
    # tuile (le côté du terrain est dans la ligne de log, pas dans la zone) → ces
    # gabarits n'emploient PAS le slot {l}, sauf l'éboulis qui est bien tenu par une
    # tuile. {e} = l'essence coupée (« le couvert » si le bord n'en portait pas).
    # Descriptif = ce que je VOIS le jour même (philo #5) ; interprétatif = la cause
    # comprise au seuil du concept (le vent, la souche, l'eau déplacée, la terre nue).
    ("coupe", "abattre", _D): "J'ai abattu la lisière d'un bord — {e}. Tout est à terre, le bois jonche le sol.",
    ("coupe", "abattre", _I): "Abattu, ce bord de {e} : avec lui tombe l'écran qui coupait le vent — ce qui reste debout prendra les rafales de plein fouet, et la trouée mettra une vie d'homme à se refermer.",
    ("coupe", "receper", _D): "J'ai recépé un bord au ras du sol — {e}. Il ne reste que les souches.",
    ("coupe", "receper", _I): "Recépé, ce bord de {e} : la souche est vivante, elle relancera des rejets plus drus que la tige que j'ai prise — couper, chez lui, c'est faire durer.",
    # Rejets de souche (frein rejets ④) — descriptif = ce que je VOIS au pied ;
    # interprétatif = la réserve racinaire, et la souche épuisée qui ne repart pas.
    ("rejet", "souche", _D): "Des rejets de {e} partent au pied de l'arbre mort {l}.",
    ("rejet", "souche", _I): "La souche de {e} repart {l} : l'arbre est tombé, mais ses racines gardaient leurs réserves. Un arbre mort d'ombre ou de soif, lui, ne repart pas — sa souche s'est épuisée avec lui.",
    ("rejet", "perte_couronne", _D): "Des rejets de {e} ont jailli au pied de l'arbre {l}, depuis qu'il a perdu sa tête.",
    ("rejet", "perte_couronne", _I): "{e} a perdu sa couronne {l}, et la souche répond par des rejets : les racines, trop grandes pour ce qui reste, relancent du bois neuf. Taillé au ras, il se recèpe ; épuisé, il ne répondrait plus.",
    ("coupe", "eteter", _D): "J'ai rabattu la tête des arbres d'un bord — {e}. Les troncs sont restés debout.",
    ("coupe", "eteter", _I): "Étêté, ce bord de {e} : le rideau tient, le sol reste couvert, et la tête sera refaite dans quelques années — c'est le prélèvement qui ne défait rien.",

    ("terrassement", "endiguer", _D): "J'ai relevé l'eau au bord ; la terre des premiers rangs est plus sombre.",
    ("terrassement", "endiguer", _I): "J'ai endigué : je n'ai pas fait d'eau, je l'ai retenue ici — elle manquera en aval, et mon barrage ne tiendra pas si je ne reviens pas.",
    ("terrassement", "deriver", _D): "J'ai fait descendre l'eau du bord ; si la terre des premiers rangs était gorgée, elle va se ressuyer.",
    ("terrassement", "deriver", _I): "J'ai dérivé : l'eau du bord ne prend à la terre que ce qu'elle a en trop. Une rive gorgée se ressuie, une autre ne change pas — et ce qu'on retire ici manque là.",
    ("terrassement", "creuser", _D): "J'ai creusé au bord ; le fond est encore sec, mais il est plus bas que tout le reste.",
    ("terrassement", "creuser", _I): "J'ai creusé une mare : l'eau viendra seule au point le plus bas, et elle restera — un creux, contrairement à une digue, ne rompt jamais.",
    ("terrassement", "entailler", _D): "J'ai entamé la roche à la pioche ; la paroi a reculé, la pierre est à vif.",
    ("terrassement", "entailler", _I): "J'ai entaillé la falaise : rien ne la fera revenir, l'ombre qu'elle portait est perdue, et la roche nue descendra sur mes rangs des années durant.",

    ("rupture", None, _D): "L'ouvrage d'eau du bord a lâché ; l'eau a changé de niveau toute seule.",
    ("rupture", None, _I): "Ma digue a rompu : je l'avais laissée sans y revenir et l'eau a repris ses aises — un ouvrage se surveille, une forme se contente d'exister.",

    ("eboulis", None, _D): "De la terre nue est descendue sur les premiers rangs {l}.",
    ("eboulis", None, _I): "Le sol part {l} : le bord que j'ai dénudé n'a plus rien pour le tenir, et il descend chez moi — grumeaux enfouis, humus dilué.",

    ("carnivorie", None, _D): "La nuée de moustiques se raréfie au-dessus de {e} {l}.",
    ("carnivorie", None, _I): "{e} chasse {l} : ses feuilles gluantes piègent les insectes, et cet azote de proies la nourrit là où le sol tourbeux, trop pauvre, n'offre rien — elle mange ce qu'elle ne peut puiser.",

    # Zoochorie (⑦) — descriptif = ce que je VOIS (un jeune arbre que je n'ai pas
    # semé, une bête dans les fruits) ; interprétatif = qui l'a semé, et comment.
    ("semis_spontane", "chute", _D): "Un jeune {e} a levé {l}, sous la couronne de ses aînés.",
    ("semis_spontane", "chute", _I): "{e} se ressème {l} : le fruit tombé a donné sa graine au pied de la mère — à l'ombre de son parent, le jeune devra attendre qu'une trouée s'ouvre.",
    ("semis_spontane", "merle", _D): "Un jeune {e} a levé {l} — je n'en ai pas semé.",
    ("semis_spontane", "merle", _I): "{e} a levé {l} : le merle a mangé les fruits et rendu le noyau sous un perchoir — un arbre, un piquet, un mort debout. Là où l'oiseau se pose, le bois revient.",
    ("semis_spontane", "geai", _D): "Un petit {e} a percé {l}, en terrain découvert, loin des arbres.",
    ("semis_spontane", "geai", _I): "{e} lève {l} : un geai a enterré là sa récolte d'automne et ne l'a jamais reprise. La forêt avance ainsi, à la vitesse de ses oublis.",
    ("semis_spontane", "ecureuil", _D): "Un jeune {e} a levé {l}, au bord d'une couronne.",
    ("semis_spontane", "ecureuil", _I): "{e} lève {l} : l'écureuil cache ses provisions à la lisière des arbres et en oublie toujours — le bosquet appelle l'écureuil, l'écureuil plante le bosquet.",
    ("semis_spontane", "mulot", _D): "Un jeune {e} a levé {l}, sous le couvert.",
    ("semis_spontane", "mulot", _I): "{e} lève {l}, d'une cache de mulot oubliée sous la litière : le mangeur de graines en plante aussi, quand il ne peut tout finir.",
    ("semis_spontane", "ceinture", _D): "Un jeune {e} a levé {l} — aucun arbre de son espèce ne pousse au jardin.",
    ("semis_spontane", "ceinture", _I): "{e} lève {l} : la forêt du bord est entrée chez moi, portée par le geai. Le jardin se boise par ses lisières.",
    ("frugivorie", "merle", _D): "Le merle se gave des fruits de {e} {l}.",
    ("frugivorie", "merle", _I): "Le merle mange les fruits de {e} {l} : il emporte les noyaux et les sèmera sous ses perchoirs.",
    ("frugivorie", "geai", _D): "Un geai emporte les fruits de {e} {l}, un à un.",
    ("frugivorie", "geai", _I): "Le geai récolte {e} {l} pour ses caches d'hiver : il en oubliera, et l'oubli fait des arbres.",
    ("frugivorie", "ecureuil", _D): "Un écureuil s'affaire dans {e} {l}.",
    ("frugivorie", "ecureuil", _I): "L'écureuil cueille {e} {l} et enterre sa récolte alentour — ce qu'il ne retrouve pas lèvera au printemps.",
    ("cache", "mulot", _D): "Sous la litière, des graines ont disparu ; quelques-unes sont enterrées un peu plus loin.",
    ("cache", "mulot", _I): "Le mulot fait ses provisions : il mange presque tout ce qui tombe au sol, et ne cache que ce qu'il ne peut finir.",
    ("glandee", None, _D): "{e} ploie sous les fruits cette année, tous les pieds à la fois.",
    ("glandee", None, _I): "Année de glandée chez {e} : tous les pieds chargent ensemble, et les mangeurs de graines n'en viennent pas à bout — c'est l'année où la relève passe.",

    # LIGNÉE (D139 ④) — descriptif = le geste et ce qu'on a vu chez les parents ;
    # interprétatif = pourquoi les frères se ressemblent (ou pas), au seuil « lignée ».
    ("lignee", "fixee", _D): "J'ai semé {l} des graines de {e} tirées de ma récolte. Les pieds dont elles viennent se ressemblaient comme des frères.",
    ("lignee", "fixee", _I): "J'ai ressemé {e} {l} : cette lignée se féconde elle-même depuis des générations, elle est fixée. Ses enfants seront la copie des parents — fiables, mais elle ne saura plus s'adapter seule ; un croisement lui rendrait de la marge.",
    ("lignee", "en_voie", _D): "J'ai semé {l} des graines de {e} tirées de ma récolte. Les parents commençaient à se ressembler.",
    ("lignee", "en_voie", _I): "J'ai ressemé {e} {l} : la lignée se resserre à chaque génération qui se féconde elle-même. Encore quelques ressemis, et ses pieds seront tous pareils.",
    ("lignee", "melangee", _D): "J'ai semé {l} des graines de {e} tirées de ma récolte. Les parents ne se ressemblaient guère : on verra ce qui lève.",
    ("lignee", "melangee", _I): "J'ai ressemé {e} {l} : ses fleurs se croisent d'un pied à l'autre, la lignée reste mêlée. Chaque graine rebat les cartes — c'est sa réserve d'adaptation, et je peux trier en ne gardant que les meilleurs.",

    # GOÛT (D139 caractères vivants ②) — descriptif = la bouche et le ventre ;
    # interprétatif = la plante qui se défend, organe par organe, au seuil « comestibilité ».
    ("gout", "amer_feuille", _D): "J'ai mâché une feuille de {e} {l}. C'était amer.",
    ("gout", "amer_feuille", _I): "Feuille de {e} {l}, amère : la plante y met juste assez de défense pour décourager les brouteurs. Ça se mange, mais ça nourrit peu.",
    ("gout", "amer_fruit", _D): "J'ai goûté un fruit de {e} {l}. C'était amer.",
    ("gout", "amer_fruit", _I): "Fruit de {e} {l}, amer : ce pied-là ne gâte pas ses fruits. On peut garder les graines des plus doux.",
    ("gout", "toxique_feuille", _D): "J'ai mâché une feuille de {e} {l}. J'ai eu mal au ventre, et la force s'en est allée.",
    ("gout", "toxique_feuille", _I): "Feuille de {e} {l} : un poison de défense, qui détourne aussi les ravageurs. On ne la mange pas — même si le fruit, lui, peut être délicieux.",
    ("gout", "toxique_fruit", _D): "J'ai goûté un fruit de {e} {l}. J'ai eu mal au ventre, et la force s'en est allée.",
    ("gout", "toxique_fruit", _I): "Fruit de {e} {l} : toxique pour moi, pas pour les oiseaux, qui le mangent et sèment ses graines plus loin.",
    ("repiquage", "motte", _D): "J'ai mis {e} en pleine terre {l}, avec sa motte. Il pique un peu du nez.",
    ("repiquage", "motte", _I): "J'ai repiqué {e} {l} : la motte a laissé quelques radicelles au pot. Le temps qu'il refasse son chevelu, il boit mal et pousse peu — puis il repart.",
    ("repiquage", "chignon", _D): "En dépotant {e} {l}, j'ai trouvé ses racines enroulées contre la paroi. Il a fallu les défaire ; il reste prostré.",
    ("repiquage", "chignon", _I): "{e} était à l'étroit dans son pot : en défaisant le chignon j'ai cassé la plupart de ses racines. Il lui faudra des semaines pour les refaire ; un pot plus grand, ou un repiquage plus tôt, lui aurait épargné ce choc.",
    ("fanaison", "sans_graines", _D): "{e} {l} a fleuri, mais n'a presque rien grainé : les fleurs ont fané à vide.",
    ("fanaison", "sans_graines", _I): "{e} {l} a fané sans graines : peu de butineurs sont passés, ses fleurs n'ont pas reçu de pollen. Plus de fleurs alentour, un abri pour les abeilles, et elle grainerait.",
    ("fanaison", "sans_graines_vent", _D): "{e} {l} a fleuri, mais n'a presque rien grainé : ses fleurs ont séché à vide.",
    ("fanaison", "sans_graines_vent", _I): "{e} {l} a fané sans graines : son pollen voyage au vent, et trop peu de congénères poussent assez près — ou sous le vent — pour la féconder.",
}

# Signes OBSERVÉS au survol (sprint PLANTE ASSEMBLÉE ⑥, `sim/signes.py`) : une note
# `kind="signe"`, `cause=<signe>`. Concept et gabarits D/I vivent dans le corpus
# éditorial des signes (source unique, partagée avec l'encyclopédie et la vue) ; on
# les VERSE ici dans les deux tables, le reste du carnet ne change pas.
for _signe, _corpus in SIGNES.items():
    CONCEPT_DE[("signe", _signe)] = _corpus["concept"]
    for _reg, _gabarit in _corpus["carnet"].items():
        GABARIT[("signe", _signe, _reg)] = _gabarit

# Fructifications OBSERVÉES au survol d'un carpophore (sol qui respire ⑤,
# `sim/champignon_voix.py`) : une note `kind="fructification"`, `cause=<espèce>`.
# Concept (saprophytie/mycorhize/parasitisme/sosies) et gabarits D/I vivent dans le
# corpus fongique (source unique) ; les gabarits n'emploient pas {e} — la note ne
# nomme jamais le champignon (le nom se mérite dans l'info-bulle).
for _cle, _fiche in FICHES_CHAMPIGNON.items():
    CONCEPT_DE[("fructification", _cle)] = _fiche["concept"]
    for _reg, _gabarit in _fiche["carnet"].items():
        GABARIT[("fructification", _cle, _reg)] = _gabarit

# PREMIÈRES FOIS (lire sous terre ①, `sim/premieres_fois.py`) : soif, pourpre, réseau cassé.
# Même versement ; ces notes-là ne se replient jamais (`sim/journal.py`).
for (_kind, _cause), _fiche in PREMIERES.items():
    CONCEPT_DE[(_kind, _cause)] = _fiche["concept"]
    for _reg in (_D, _I):
        GABARIT[(_kind, _cause, _reg)] = _fiche[_reg]

# ARBRE VENU SEUL (petits correctifs ②, `sim/arbre_venu_seul.py`) : même versement.
CONCEPT_DE[(KIND_VENU_SEUL, None)] = SUCCESSION
for _reg, _gabarit in VENU_SEUL.items():
    GABARIT[(KIND_VENU_SEUL, None, _reg)] = _gabarit

# TROU REFERMÉ (petits correctifs ④, `sim/trous.py`) : même versement.
CONCEPT_DE[(trous.KIND, None)] = trous.CONCEPT
for _reg, _gabarit in trous.CARNET.items():
    GABARIT[(trous.KIND, None, _reg)] = _gabarit

# GRAINES QUI FAIBLISSENT (outils, les limites ②, `sim/conservation.py`) : même versement.
CONCEPT_DE[(conservation.KIND, None)] = conservation.CONCEPT
for _reg, _gabarit in conservation.CARNET.items():
    GABARIT[(conservation.KIND, None, _reg)] = _gabarit

# Gabarit générique quand la paire (kind, cause) n'a pas de texte dédié (§5.0 ne
# tabule pas tous les croisements possibles). Jamais un crash, jamais une chaîne
# vide — une note neutre mais lisible.
_GABARIT_FALLBACK = {
    _D: "Quelque chose s'est passé du côté de {e} {l}.",
    _I: "{e} {l} — un événement que je commence à comprendre.",
}

# Reproduction : les 3 causes (auto/biparental/introgr.) partagent le gabarit
# `reproduction None` ci-dessus → on neutralise la cause pour la clé de gabarit.
_KIND_CAUSE_NEUTRE = {"reproduction"}


# --- Lieu lisible dérivé de la zone (slot {l}) -------------------------------
def _lieu(zone: tuple) -> str:
    """Libellé de lieu (slot `{l}`) dérivé de la `zone` du ledger : `(tile_id, r,
    c)` ou `(tile_id,)`. On reste FACTUEL et stable (« sur T0 en (2,3) ») plutôt
    que de prétendre un « coin nord-est » qui supposerait de connaître la
    géométrie réelle de la tuile (hors périmètre ③). L'UI Godot (D24) pourra
    enjoliver ce libellé ; le carnet Python garde une zone non ambiguë."""
    if not zone:
        return "au jardin"
    tid = zone[0]
    # Événement HORS TUILE (marqueur émis avant tout en-tête `[T0]` : geste de
    # paysage sur la ceinture, ouvrage rompu…) → `tile_id` est None. On rend « au
    # jardin » plutôt que « sur None » (le libellé reste factuel, jamais faux).
    if tid is None:
        return "au jardin"
    if len(zone) >= 3:
        return f"sur {tid} en ({zone[1]},{zone[2]})"
    return f"sur {tid}"


# --- Sélection du registre ---------------------------------------------------
def _reglage_anticipe(game_state: dict, player: str) -> bool:
    """Flag du réglage d'aide « interprétatif anticipé » (Options, défaut NON, cf.
    CLAUDE.md). Quand il est ON, le carnet bascule en interprétatif dès le palier
    1 (`SEUIL_ANTICIPE`) — pour qui veut révéler les causes tôt, au prix de la
    méthode scientifique. Le menu Options n'est pas encore exposé en Python : on
    lit un flag OPTIONNEL `game_state["options"][player]["carnet_anticipe"]` posé
    par le driver, défaut False.
    # TODO(options): brancher le flag réel quand le menu Options sera implémenté."""
    opts = game_state.get("options", {})
    return bool(opts.get(player, {}).get("carnet_anticipe", False))


def _seuil(game_state: dict, player: str) -> int:
    """Seuil de bascule effectif pour ce joueur : SEUIL_CARNET, ou SEUIL_ANTICIPE
    si le réglage d'aide est actif."""
    return SEUIL_ANTICIPE if _reglage_anticipe(game_state, player) else SEUIL_CARNET


def _registre(game_state: dict, player: str, concept: str) -> str:
    """Registre d'une entrée selon le palier du CONCEPT (révélation rétroactive,
    décision B) : interprétatif dès que `palier(concept) ≥ seuil`, descriptif
    sinon. Lecture pure de `maitrise.palier` (ne crée aucune clé) — via
    `vision.palier_lu` : pendant une vision (⑥), tout se lit interprétatif."""
    if palier_lu(game_state, player, concept) >= _seuil(game_state, player):
        return _I
    return _D


def _texte(kind: str, cause: str | None, registre: str, espece: str | None,
           zone: tuple, semaine: int) -> str:
    """Texte final d'une entrée : gabarit `(kind, cause, registre)` avec ses slots
    remplis (`{e}`/`{l}`/`{s}`). La reproduction neutralise sa cause pour la clé.
    Paire absente du corpus → gabarit générique (jamais de crash, kickoff)."""
    cle_cause = None if kind in _KIND_CAUSE_NEUTRE else cause
    gabarit = GABARIT.get((kind, cle_cause, registre)) or _GABARIT_FALLBACK[registre]
    # Espèce absente (aléa sans plante : ravageur de saison) → libellé neutre.
    nom = espece if espece else "le couvert"
    return gabarit.format(e=nom, l=_lieu(zone), s=semaine)


# --- API publique ------------------------------------------------------------
def carnet_lire(game_state: dict, player: str, filtre: dict | None = None) -> list[dict]:
    """Renvoie le carnet FORMATÉ d'un joueur (doc §2.1) : une liste d'entrées
    `{semaine, zone, concept, registre, texte}`, dans l'ordre chronologique du
    ledger. PUR (lecture seule). Sans tranche `journal` pour ce joueur → `[]`
    (golden-safe). Le registre est recalculé MAINTENANT (révélation rétroactive).

    `filtre` optionnel (indexation §2.1), tout champ est ET-combiné :
      - `{"concept": "eau"}`     → seulement les notes du concept donné ;
      - `{"espece": "tomate"}`   → seulement les notes d'une espèce (clé catalogue,
                                    retour F5 : suivre une espèce découverte) ;
      - `{"zone": (tid, r, c)}`  → seulement une zone ;
      - `{"saison": s}`          → seulement une semaine (slot {s})."""
    journal = game_state.get("journal")
    if not journal:
        return []
    st = journal.get(player)
    if not st:
        return []

    out: list[dict] = []
    for e in st["entries"]:
        concept = _concept_de(e["kind"], e["cause"])
        if not _passe_filtre(e, concept, filtre):
            continue
        registre = _registre(game_state, player, concept)
        out.append({
            "semaine": e["semaine"],
            "zone": e["zone"],
            "concept": concept,
            "registre": registre,
            "texte": _texte(e["kind"], e["cause"], registre,
                            e["espece"], e["zone"], e["semaine"]),
        })
    return out


def _passe_filtre(entree: dict, concept: str, filtre: dict | None) -> bool:
    """Indexation §2.1 : une entrée passe si elle satisfait TOUS les critères du
    `filtre` (concept / zone / saison). `filtre` None ou vide → tout passe."""
    if not filtre:
        return True
    if "concept" in filtre and concept != filtre["concept"]:
        return False
    if "espece" in filtre and entree["espece"] != filtre["espece"]:
        return False
    if "zone" in filtre and entree["zone"] != filtre["zone"]:
        return False
    if "saison" in filtre and entree["semaine"] != filtre["saison"]:
        return False
    return True
