"""
SYMBIOSE — sim/reseau_encyclo.py
Les fiches d'encyclopédie des RÉSEAUX DE CHAMPIGNONS (lire sous terre ②, EX-42) : une par
fiche de `fields/sous_sol/fiches_reseaux.py`, à l'onglet « champignon », à côté des treize
espèces. Conception : `docs/champs/sol/conception_lire_sous_terre.md`, point 2.

📖 Pédagogie — l'espèce est le fruit, le réseau est l'arbre. Cèpe et amanite ont chacun leur
fiche (`champignon_encyclo.py`) ; dessous, c'est le même réseau des racines. Ces quatre-là ne
rejoignent pas `REGISTRE_FONGIQUE` : le moteur y tire les champignons qui sortent.

Trois niveaux : 1 ce qu'on voit, 2 de quoi il vit, 3 ce qu'il fait au jardin. Aucune fiche ne
nomme une espèce de champignon : un nom se mérite en regardant l'espèce (`champignon_voix.py`).
Quand elles s'ouvrent : `tools/simserver/terre_pont.py`.

DONNÉE éditoriale, jamais lue par le tick. Chaque phrase dit ce que fait le moteur : si un
réseau change, sa fiche change avec lui.
"""
from __future__ import annotations

from fields.sous_sol.fiches_reseaux import FICHES


def cle_reseau(nom: str) -> str:
    """La clé de maîtrise d'un réseau. Même forme que ses cartes au pont (`reseaux_pont.py`)."""
    return f"reseau_{nom}"


CLES_RESEAUX = tuple(cle_reseau(nom) for nom in FICHES)

FICHES_RESEAU: dict[str, dict] = {
    "reseau_racines": {
        "titre": "le réseau des racines",
        "fiche": {
            1: "Des fils blancs, très fins, mêlés aux racines : c'est la bêche qui les "
               "découvre. Au pied des herbes, ils ne montrent jamais de champignon. Sous "
               "certains arbres, si : après une pluie, de la fin du printemps à l'automne, "
               "un chapeau sort là où le réseau est serré.",
            2: "Il vit des sucres que les plantes laissent autour de leurs racines, et elles en "
               "laissent davantage en terre pauvre. Presque toutes le nourrissent ; la "
               "moutarde et sa famille, non. Il avance de proche en proche, sous les allées "
               "aussi, quand la terre est douce et fraîche. Le froid l'arrête, une terre sèche "
               "le ralentit, et sans plante à son goût il recule.",
            3: "Il va chercher le phosphore plus loin que les racines, et n'en donne que s'il en "
               "manque : en terre riche, la plante paie peu et ne reçoit rien ; affamée, elle "
               "reçoit beaucoup. Un coup de bêche l'efface. Il revient en quelques mois, depuis "
               "le bord resté intact, mais il ne montre plus de champignon à cet endroit "
               "pendant deux ans.",
        },
    },
    "reseau_bois": {
        "titre": "le réseau du bois",
        "fiche": {
            1: "Des fils blancs dans le bois tombé et sur les souches. Ses champignons sortent "
               "à la saison froide, de l'automne au début du printemps, sur le bois mort. En "
               "plein hiver, ce sont les seuls du jardin.",
            2: "Il mange le bois mort, et un peu les feuilles à demi pourries. Il lui faut de "
               "l'eau et de la douceur ; au sec, ou quand il n'a plus rien à manger, il recule. "
               "Du bois posé contre une souche déjà prise est gagné plus vite.",
            3: "Là où il est serré, le bois pourrit bien plus vite, et ses fils lient la terre, "
               "un peu chaque année. Il n'aide pas les racines : le phosphore vient d'un autre "
               "réseau. Il dispute les souches au parasite des arbres. Une souche qu'il tient "
               "tout entière est bien gardée ; à moitié prise, elle n'est qu'à moitié défendue.",
        },
    },
    "reseau_humus": {
        "titre": "le réseau de l'humus",
        "fiche": {
            1: "Des fils blancs sous les feuilles qui se défont. Ses champignons sortent après "
               "la pluie, du printemps à la fin de l'automne, dans l'herbe ou sur une terre "
               "grasse.",
            2: "Il mange la matière à demi digérée : feuilles, paille et compost qui ne sont "
               "déjà plus eux-mêmes et pas encore de la terre. Là où il n'y en a plus, il "
               "recule. Après une sortie, il lui faut plus d'un an pour en refaire une au même "
               "endroit.",
            3: "Ses champignons montrent où la terre a de quoi manger. Il ne porte rien aux "
               "racines et ne dispute rien aux autres réseaux. Ses chapeaux ne se valent pas : "
               "dans la même herbe, l'un se mange, un autre tue. La bêche le coupe comme les "
               "autres, et il ne ressort pas à cet endroit avant près de deux ans.",
        },
    },
    "reseau_parasite": {
        "titre": "le réseau parasite",
        "fiche": {
            1: "Il ne se montre qu'autour d'un arbre qui va mal, ou de bois mort : des "
               "touffes au pied, des consoles sur le tronc, à l'automne. Dans la terre, ses cordons sont "
               "noirs, quand ceux des autres réseaux sont blancs.",
            2: "Il mange les racines d'un arbre affaibli, puis sa souche. Un arbre en bonne "
               "santé ne lui offre rien. Au jardin, il prend le pommier, le cerisier, le chêne, "
               "le hêtre et le bouleau. Une forêt en garde toujours, et il en sort de proche en "
               "proche ; loin d'elle, il peut s'éteindre, faute d'arbre faible.",
            3: "Il pourrit les racines, et l'arbre boit de moins en moins. Si l'arbre reprend des "
               "forces, l'attaque cesse et les racines repoussent : c'est l'arbre qu'on soigne, "
               "pas le champignon. Les champignons du bois lui disputent les souches : du "
               "bois mort laissé au jardin nourrit ses rivaux.",
        },
    },
}
