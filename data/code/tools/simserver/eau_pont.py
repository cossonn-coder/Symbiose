"""
SYMBIOSE — tools/simserver/eau_pont.py
L'EAU DU SOL au pont (sprint TROIS PROFONDEURS ⑤, 0.6.52) : ce que la terre garde à
chaque étage, et ce que les plantes en ont eu.

  - champs `eau_haut`, `eau_milieu`, `eau_fond` de la commande `fields`, et la carte
    `eau_haut` du snapshot : la PART DE LA RÉSERVE. 0 = vide, 1 = pleine, au-delà l'eau est
    dans les gros pores et l'air manque. Se compare d'une terre à l'autre, à l'inverse de
    `humidite` (échelle 0 à 3) ;
  - `plants[].eau_recue`, `plants[].bilan`, `plants[].soif_fond`.

📖 Pédagogie — ces trois champs ne sont rangés nulle part dans le moteur : il tient des
millimètres. La part se calcule à la demande, comme `vitalite` dans `cmd_fields`.

Lecture : ni plante ni champ n'est modifié.
"""
from __future__ import annotations

from fields.sous_sol import lire_eau, part_reserve, racines_de
from fields.sous_sol.eau import etages_dessous
from sim.semiologie import SOIF_VISIBLE

CHAMPS_EAU = ("eau_haut", "eau_milieu", "eau_fond")
SOIF_AU_FOND = 0.5       # le fond offre moins de la moitié de ce qu'il peut


def carte_eau(eco, champ: str, decimales: int) -> list[list[float]]:
    """Un des `CHAMPS_EAU` sur toute la tuile, rang par rang."""
    if champ == "eau_haut":
        return [[round(part_reserve(eco, r, c), decimales) for c in range(eco.cols)]
                for r in range(eco.rows)]
    milieu, fond = etages_dessous(eco.profil)[:2]
    etage, reserve = ((eco.mm_milieu, milieu) if champ == "eau_milieu"
                      else (eco.mm_fond, fond))
    return [[round(mm / reserve, decimales) for mm in ligne] for ligne in etage]


def marquer_eau(base: dict, plant, eco) -> None:
    """Ajoute à `base` ce que l'eau de la semaine a fait à une plante en pleine terre."""
    recue = plant.eau_recue
    base["eau_recue"] = None if recue is None else round(recue, 3)
    base["bilan"] = round(plant.bilan_net, 4)
    if soif_fond(plant, eco):
        base["soif_fond"] = True


def marquer_eau_pot(base: dict, plant) -> None:
    """En pot : un seul étage, que le sous-sol ne sert pas ; le gain de la semaine, lui, y est."""
    base["eau_recue"] = None
    base["bilan"] = round(plant.bilan_net, 4)


def soif_fond(plant, eco) -> bool:
    """La plante a soif, et la terre n'a presque plus d'eau tout en bas non plus : arroser
    le dessus ne suffira pas longtemps.

    « En bas » = le dernier étage de TERRE sous chaque racine : le fond, ou ce qui le
    remplace quand la roche commence plus haut. Une terre gorgée n'est pas sèche, même si
    des racines ordinaires n'y prennent rien : on lit l'offre des plantes de marais."""
    if plant.eau_recue is None or 1.0 - plant.eau_recue <= SOIF_VISIBLE:
        return False
    offre = 0.0
    racines = racines_de(plant, eco)
    for cellule, poids in racines:
        _, gorgee, etages, *_ = lire_eau(eco.sous_sol.sous_sol, cellule)
        offre += poids * gorgee[etages - 1]
    return offre < SOIF_AU_FOND
