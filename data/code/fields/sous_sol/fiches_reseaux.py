"""
SYMBIOSE — fields/sous_sol/fiches_reseaux.py
Les FICHES des réseaux de champignons : ce que chacun mange, qui ne l'héberge pas, à quelle
vitesse il avance, devant qui il cède. Conception : `docs/champs/sol/
conception_reseaux_fongiques.md`, points 1 à 3.

📖 Pédagogie — sous terre, un « champignon » n'est pas un seul être. Quatre métiers se
croisent dans la même poignée de terre, et chacun a son réseau de fils :
  - RACINES  : il vit des sucres que les plantes lui versent. La famille de la moutarde ne
    lui en donne pas (DEC-21) ;
  - BOIS     : il mange le bois mort. C'est le champ `mycelium` d'avant ce sprint, avec sa
    formule et ses effets sur la terre (`fields/ecofields/mycelium.py`). Il n'aide plus les
    racines à trouver leur phosphore : ce rôle est celui du réseau des racines (DEC-19) ;
  - HUMUS    : il mange la matière à demi digérée ;
  - PARASITE : il mange les racines d'un arbre affaibli, puis la souche. Une forêt en garde
    toujours.

Ajouter un réseau = ajouter une fiche. L'avancée (`reseaux.py`) ne connaît aucun nom.
"""

from __future__ import annotations
from dataclasses import dataclass

from plants.caracteres import FAMILLES_SANS_MYCORHIZE


@dataclass(frozen=True)
class FicheReseau:
    nom: str
    # (aliment, part du plein régime qu'il apporte). Les aliments sont mesurés par
    # `reseaux.py` : sucres, bois, humus, hotes. Plusieurs : le meilleur compte seul.
    mange: tuple[tuple[str, float], ...]
    vitesse: float = 0.25                    # par semaine, dans les meilleures conditions [essai]
    ouverture: float = 0.0                   # densité à la naissance d'une tuile…
    une_sur: int = 1                         # …sur une parcelle sur tant
    non_hotes: frozenset = frozenset()       # familles qui ne lui versent rien
    cede_a: str | None = None                # le réseau qui lui dispute ses aliments communs…
    part_cedee: float = 0.0                  # …et ce qu'il en prend, là où il est dense
    en_foret: float = 0.0                    # densité que garde la lisière d'une forêt
    champ: str | None = None                 # il vit déjà dans ce champ, qui a sa formule


RACINES = FicheReseau("racines", (("sucres", 1.0),), ouverture=0.3,
                      non_hotes=FAMILLES_SANS_MYCORHIZE)
BOIS = FicheReseau("bois", (("bois", 1.0),), champ="mycelium")
HUMUS = FicheReseau("humus", (("humus", 1.0),), ouverture=0.2)
# Une souche le nourrit moins bien qu'un arbre à prendre (0,4) [essai]. Les champignons du
# bois lui en prennent jusqu'à 70 %, et rien de l'hôte vivant, qu'ils ne mangent pas (DEC-22).
PARASITE = FicheReseau("parasite", (("hotes", 1.0), ("bois", 0.4)), ouverture=0.02,
                       une_sur=37, cede_a="bois", part_cedee=0.7, en_foret=0.3)

FICHES = {fiche.nom: fiche for fiche in (RACINES, BOIS, HUMUS, PARASITE)}


def gene_du_reseau(plante) -> float:
    """Le gène `mycorhization` tel que le réseau des racines le voit : 0 pour une famille qui
    ne l'héberge pas (DEC-21). La seule porte : une telle plante n'en reçoit donc rien (ni
    phosphore, ni secours à ses racines rongées) et ne lui verse rien."""
    if plante.plant_class.family in RACINES.non_hotes:
        return 0.0
    return plante.gene("mycorhization")
