"""
SYMBIOSE — tools/banc_vigueur.py
BANC DE CALIBRAGE du corps du jardinier (sprint ÉCONOMIE DE LA VIGUEUR ③, D192 §3).

Fait vivre la couche joueur SEULE (ni monde ni plantes → quelques millisecondes) pendant
trois ans, par les vraies fonctions de `sim.vigueur` : le banc ne recopie aucune formule,
il ne fait que jouer des semaines. Cinq jardiniers types, chacun sans manger puis en
mangeant à sa faim.

La semaine du banc, dans l'ordre du jeu : la recharge tombe (ou le plein, au début d'une
saison), puis le joueur travaille, puis il mange. Il mange APRÈS le travail : la Vigueur
est plafonnée, manger quand elle est pleine gâcherait le repas. Ce que rend le repas sert
donc la semaine suivante.

📖 On additionne les DÉBITS et les GAINS un par un, jamais « solde de fin − solde de
début » : le plafond et le plein de saison effacent la différence.

Lancement (depuis data/code) :  python3 -m tools.banc_vigueur
"""
from __future__ import annotations

import math
from typing import NamedTuple

from calendrier import est_debut_saison, saison_de, wiy_de
from sim import corps as C, vigueur as V
# On mange « à sa faim » quand on s'arrête au ventre plein : le seuil que le joueur LIT.
from tools.simserver.mots import _FAIM_BASSE as VENTRE_PLEIN

J = "joueur_1"
ANS, SEMAINES = 3, 52
DEPENSE_AVANT = 48 * V.REGEN_BASE + 4 * V.MAX_BASE   # plafond annuel d'avant D192 : 880

# Effort hebdo du jardinier régulier : à peu près ce que sa recharge permet de tenir
# toute l'année sans manger. HYPOTHÈSE du banc, pas une règle du jeu.
REGULIER = 25.0
TOUT = math.inf      # dépenser tout le solde / manger sans limite de provisions

# Profil : semaine absolue → Vigueur que le jardinier VEUT dépenser (bornée au solde).
PROFILS = {
    "calme":      lambda s: 0.0,
    "régulier":   lambda s: REGULIER,
    "acharné":    lambda s: TOUT,
    "alterné":    lambda s: 0.0 if s % 4 == 0 else TOUT,    # 3 semaines de travail, 1 de repos
    "saisonnier": lambda s: 0.0 if saison_de(wiy_de(s)) == "hiver" else REGULIER,
}


class Bilan(NamedTuple):
    depense: list    # Vigueur débitée, par an
    mange: list      # Vigueur créditée par les repas (après plafonnement), par an
    recharge: float  # recharge moyenne d'une semaine ordinaire (hors plein de saison)
    formes: list     # forme après chaque passage de semaine


def simuler(profil, provisions: float = 0.0) -> Bilan:
    """Trois ans d'un jardinier neuf. `provisions` = ce qu'il a à manger par semaine, en
    valeur nourrissante ventre vide (0 = il ne mange pas, `TOUT` = à sa faim)."""
    gs: dict = {}
    st, corps = V.ensure_player(gs, J), V.ensure_corps(gs, J)
    depense, mange = [0.0] * ANS, [0.0] * ANS
    recharges, formes = [], []
    for semaine in range(1, ANS * SEMAINES + 1):
        an = (semaine - 1) // SEMAINES
        if est_debut_saison(wiy_de(semaine)):
            V.refill_saison(gs)
        else:
            # Recharge lue joueur à sec, puis rendue : sinon le plafond la cacherait.
            solde, st["courante"] = st["courante"], 0.0
            V.tick_player_vigueur(gs)
            recharges.append(st["courante"])
            st["courante"] = min(V.vigueur_max(gs, J), solde + st["courante"])
        formes.append(corps["forme"])

        travail = min(profil(semaine), st["courante"])
        V.spend(gs, J, travail)
        depense[an] += travail

        if corps["faim"] > VENTRE_PLEIN:
            jusqu_au_plein = C.RENDU_VENTRE * math.log(corps["faim"] / VENTRE_PLEIN)
            avant = st["courante"]
            V.nourrir(gs, J, min(provisions, jusqu_au_plein))
            mange[an] += st["courante"] - avant
    return Bilan(depense, mange, sum(recharges) / len(recharges), formes)


def perte_de_forme(semaines: int) -> float:
    """Part de la forme perdue après `semaines` sans aucun effort."""
    corps = {**C.nouveau(), "forme": 0.8, "forme_record": 0.8}
    for _ in range(semaines):
        C.avancer_semaine(corps)
    return 1.0 - corps["forme"] / 0.8


def montees(formes: list, part: float = 0.9) -> tuple[int, int]:
    """(première montée, remontée après l'hiver) en semaines, vers le MÊME niveau : `part`
    de la forme d'avant le premier hiver. Pas 100 % : la forme s'approche de son plafond
    sans jamais l'atteindre, le temps mesuré n'aurait pas de sens.

    À lire sur le saisonnier NOURRI : il a toujours de quoi payer son effort, donc on mesure
    le corps seul. Sans manger, sa bourse à sec ralentit la première montée et le rapport
    dit surtout cela."""
    hiver = next(i for i in range(SEMAINES) if saison_de(wiy_de(i + 1)) == "hiver")
    niveau = part * formes[hiver]
    premiere = next(i for i, f in enumerate(formes) if f >= niveau)
    # formes[i] suit l'effort de la semaine i : départ = première semaine travaillée de l'an 2.
    reprise = SEMAINES
    retour = next(i for i in range(reprise + 1, len(formes)) if formes[i] >= niveau) - reprise
    return premiere, retour


def main() -> None:
    print(f"{'profil':<11} {'repas':<10} {'dépense/an':>21} {'repas/an':>9} "
          f"{'recharge':>9} {'forme max':>10}")
    for nom, profil in PROFILS.items():
        for repas, provisions in (("sans", 0.0), ("à sa faim", TOUT)):
            b = simuler(profil, provisions)
            print(f"{nom:<11} {repas:<10} {' '.join(f'{d:6.0f}' for d in b.depense):>21} "
                  f"{sum(b.mange) / ANS:9.0f} {b.recharge:9.1f} {max(b.formes):10.2f}")
    print(f"\nplafond de dépense avant D192 : {DEPENSE_AVANT:.0f} par an")
    print(f"forme perdue : 1 semaine {perte_de_forme(1):.0%}, un hiver {perte_de_forme(13):.0%}")
    for repas, provisions in (("à sa faim", TOUT), ("sans manger", 0.0)):
        for part in (0.8, 0.9, 0.95):
            premiere, retour = montees(simuler(PROFILS["saisonnier"], provisions).formes, part)
            print(f"forme regagnée à {part:.0%}, {repas} : {premiere} semaines la première "
                  f"fois, {retour} après l'hiver ({retour / premiere:.2f})")


if __name__ == "__main__":
    main()
