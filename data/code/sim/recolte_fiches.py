"""
SYMBIOSE — sim/recolte_fiches.py
Ce qu'on CUEILLE sur chaque espèce (D137, `docs/joueur/gestes/conception_recolte_gardee.md`
§3.1 et §3.3) : l'organe, son nom, l'effort, ce qu'il nourrit, combien de temps il se garde.

Quatre organes, et « rien » :
  - FRUIT   : un vrai fruit compté par le moteur (`plant.fruits`), mûr ;
  - BRIN    : une feuille, un rameau, une fleur, une gousse. Le pied en offre un nombre fixe
              (`brins`), et chacun repousse après la cueillette ;
  - PIED    : la racine ou le bulbe : la plante part avec ;
  - MOISSON : les grains et la paille : la plante part aussi ;
  - RIEN    : rien à cueillir, le geste est refusé sans dépense.

📖 Pourquoi des « brins » de poivron ou de myrtille ? Le moteur ne compte pas leurs fruits
(le poivron n'a pas de squelette pour les porter). Le brin donne le même geste au joueur
sans toucher au tick ; de vrais fruits comptés sont une dette à part.

Nombres passés au banc de récolte (`tools/banc_recolte.py`, tronçon ④ du sprint).
L'effort et la valeur des FRUITS ne sont pas ici : ils viennent de `sim/nourriture.py`.

Module de DONNÉES : aucun effet de bord, zéro RNG.
"""
from __future__ import annotations

from typing import NamedTuple

from sim import nourriture

FRUIT, BRIN, PIED, MOISSON, RIEN = "fruit", "brin", "pied", "moisson", "rien"


class FicheRecolte(NamedTuple):
    organe: str
    un: str = ""              # « une pomme »
    plusieurs: str = ""       # « pommes »
    effort: float = 0.0       # Vigueur pour cueillir UNE pièce
    nourrit: float = 0.0      # Vigueur rendue par UNE pièce, plante éclatante, ventre vide
    garde: int = 0            # semaines avant de se gâter (doc §3.3)
    sechable: bool = False
    stade: str = ""           # stade à partir duquel l'organe existe (non-fruits)
    brins: int = 0            # places du pied (BRIN seulement)
    en_fleur: bool = False    # l'organe est une fleur : il faut que la plante fleurisse
    gout: str = "feuille"     # quel goût de la plante : gène `appetence_<gout>`


# --- Réglés au banc (④, `tools/banc_recolte.py`) ; le ressenti reste à juger en jeu ---
# 📖 La terre du jardin ne donne qu'un quart de sa pleine valeur à un organe (`qi_local`
# ~0,25 [sol du monde full, 2 seeds]) : une fiche qui ne nourrirait que trois fois son effort
# ferait perdre de la Vigueur à qui cueille. Le bon ordre de grandeur est six à dix fois.
EFFORT_BRIN = 0.05
GARDE_BRIN = 1
GARDE_FRUIT_BRIN = 3          # poivron, haricot, myrtille
EFFORT_PIED = 0.15            # tirer une carotte : la terre résiste un peu
EFFORT_MOISSON = 0.3          # faucher et lier un pied de céréale
NOURRIT_GRAINS = 3.0


def _fruit(cle: str, un: str, plusieurs: str, garde: int, sechable: bool = True):
    f = nourriture.FICHES[cle]
    return FicheRecolte(FRUIT, un, plusieurs, f.effort, f.nourrit, garde, sechable,
                        gout="fruit")


def _brin(un: str, plusieurs: str, brins: int, stade: str = "adulte", *,
          effort: float = EFFORT_BRIN, nourrit: float = nourriture.FEUILLE,
          garde: int = GARDE_BRIN, en_fleur: bool = False, gout: str = "feuille"):
    return FicheRecolte(BRIN, un, plusieurs, effort, nourrit, garde, True, stade, brins,
                        en_fleur, gout)


def _grains(un: str, plusieurs: str):
    return FicheRecolte(MOISSON, un, plusieurs, EFFORT_MOISSON, NOURRIT_GRAINS, 52,
                        stade="mature")


_RIEN = FicheRecolte(RIEN)

# Toute espèce du catalogue a sa ligne, même « rien » (`tests/test_recolte.py`).
FICHES: dict[str, FicheRecolte] = {
    # Fruits comptés
    "fraisier":    _fruit("fraisier", "une fraise", "fraises", 1),
    "framboisier": _fruit("framboisier", "une framboise", "framboises", 1),
    "cerisier":    _fruit("cerisier", "une cerise", "cerises", 2),
    "figuier":     _fruit("figuier", "une figue", "figues", 2),
    "tomate":      _fruit("tomate", "une tomate", "tomates", 3),
    "courgette":   _fruit("courgette", "une courgette", "courgettes", 4),
    "pommier":     _fruit("pommier", "une pomme", "pommes", 20),
    "noyer":       _fruit("noyer", "une noix", "noix", 40, sechable=False),
    "noisetier":   _fruit("noisetier", "une noisette", "noisettes", 40, sechable=False),
    "chene":       _fruit("chene", "un gland", "glands", 40, sechable=False),
    "hetre":       _fruit("hetre", "une faîne", "faînes", 40, sechable=False),
    # Fruits que le moteur ne compte pas, cueillis comme des brins
    "poivron":  _brin("un poivron", "poivrons", 4, "mature", effort=0.15, nourrit=1.2,
                      garde=GARDE_FRUIT_BRIN, gout="fruit"),
    "haricot":  _brin("une gousse de haricot", "gousses de haricot", 12, "mature",
                      effort=0.02, nourrit=0.3, garde=GARDE_FRUIT_BRIN, gout="fruit"),
    "myrtille": _brin("une myrtille", "myrtilles", 20, effort=0.02, nourrit=0.15,
                      garde=GARDE_FRUIT_BRIN, gout="fruit"),
    # Aromates et feuilles
    "basilic":   _brin("un brin de basilic", "brins de basilic", 8),
    "thym":      _brin("un brin de thym", "brins de thym", 10),
    "menthe":    _brin("un brin de menthe", "brins de menthe", 8),
    "bourrache": _brin("une feuille de bourrache", "feuilles de bourrache", 8),
    "mache":     _brin("une feuille de mâche", "feuilles de mâche", 6),
    "moutarde":  _brin("une feuille de moutarde", "feuilles de moutarde", 6),
    "ortie":     _brin("une pousse d'ortie", "pousses d'ortie", 6),
    "pissenlit": _brin("une feuille de pissenlit", "feuilles de pissenlit", 6, "rosette"),
    "plantain":  _brin("une feuille de plantain", "feuilles de plantain", 6, "rosette"),
    # Fleurs à cueillir
    "lavande":   _brin("un brin de lavande", "brins de lavande", 10, en_fleur=True),
    "achillee":  _brin("une fleur d'achillée", "fleurs d'achillée", 6, en_fleur=True),
    "violette":  _brin("une violette", "violettes", 6, en_fleur=True),
    "jasmin":    _brin("une fleur de jasmin", "fleurs de jasmin", 12, en_fleur=True),
    # La plante entière. 📖 Bisannuelles : la racine se fait la première année, en rosette ;
    # la seconde, la plante monte en graine et vit dessus.
    "carotte": FicheRecolte(PIED, "une carotte", "carottes", EFFORT_PIED, 2.0, 12,
                            stade="rosette"),
    "ail":     FicheRecolte(PIED, "une tête d'ail", "têtes d'ail", EFFORT_PIED, 1.0, 26,
                            stade="feuilles"),
    "ble":     _grains("une poignée de grains de blé", "poignées de grains de blé"),
    "seigle":  _grains("une poignée de grains de seigle", "poignées de grains de seigle"),
    # Rien à cueillir
    **dict.fromkeys((
        "trefle", "tournesol", "phacelie", "consoude", "bambou", "lierre", "chanvre",
        "armoise", "sphaigne", "drosera", "bourse_pasteur", "minette", "paturin", "molene",
        "dactyle", "fetuque", "sapin", "bouleau", "charme", "aulne", "saule", "frene"), _RIEN),
}
