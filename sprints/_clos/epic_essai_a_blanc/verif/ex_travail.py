"""EX-1, EX-2, EX-3, EX-6 : la recharge hebdomadaire, sur la partie « travail ».

3 arrosages par semaine (semaines 1 à 7), rien (8 à 12), 4 par semaine (13 et 14).
"""
from concurrent.futures import ThreadPoolExecutor

from client_pont import Pont
from verdict import moteur_vise, rendre

GRAINES = (42, 7)
POINTS_X = (75, 125, 175)
ARROSAGES = {**{s: 3 for s in range(1, 8)}, 13: 4, 14: 4}
moteur = moteur_vise()


def partie(graine):
    """{n: (joueur avant le passage n, joueur après, saison de la semaine n)}, refus."""
    passages, refus, rang = {}, [], 0
    with Pont(moteur) as pont:
        pont.init("smoke", graine)
        for n in range(1, 15):
            for _ in range(ARROSAGES.get(n, 0)):
                r = pont.action("arroser", {"tile": "T0", "x_cm": POINTS_X[rang % 3], "y_cm": 75})
                rang += 1
                if not r["applied"]:
                    refus.append((n, r["message"]))
            avant = pont.snapshot()
            assert avant["week"] == n, f"semaine {avant['week']} au lieu de {n}"
            passages[n] = (avant["player"], pont.semaine()["player"], avant["season"])
    return passages, refus


with ThreadPoolExecutor() as fils:
    parties = dict(zip(GRAINES, fils.map(partie, GRAINES)))


def recharge(g, n):
    avant, apres, _ = parties[g][0][n]
    return (apres["vigueur"] - avant["vigueur"]) / apres["vigueur_max"] * 100


def empeche(jusqu_a, lus=()):
    """Raison de ne pas conclure : geste refusé, ou recharge lue tronquée par le plein."""
    for g in GRAINES:
        for n, message in parties[g][1]:
            if n <= jusqu_a:
                return f"graine {g}, semaine {n}, arrosage refusé : {message}"
        for n in lus:
            apres = parties[g][0][n][1]
            if apres["vigueur"] >= apres["vigueur_max"] - 1e-6:
                return f"graine {g}, passage {n} : Vigueur au plafond, recharge tronquée"
    return None


def juger(ex, raison, reussi, mesure):
    if raison:
        rendre(ex, "non observable", raison, GRAINES)
    else:
        rendre(ex, "passe" if reussi() else "échoue", mesure(), GRAINES)


def par_graine(f, d=2):
    return " ; ".join(f"graine {g} : {f(g):.{d}f}" for g in GRAINES)


def ecart(g):
    return recharge(g, 8) - recharge(g, 7)


def conserve(g):
    # Sans endurance acquise, il n'y a rien à conserver : la part vaut 0.
    acquis = recharge(g, 8) - 20
    return (recharge(g, 9) - 20) / acquis if acquis > 0.01 else 0.0


def part(g, i):
    joueur = parties[g][0][14][i]
    return joueur["vigueur"] / joueur["vigueur_max"]


juger("EX-1", empeche(8, (7, 8)), lambda: all(ecart(g) >= 6 for g in GRAINES),
      lambda: f"écart de recharge {par_graine(ecart)}, seuil 6")
juger("EX-2", empeche(8, (8,)), lambda: all(recharge(g, 8) >= 23 for g in GRAINES),
      lambda: f"recharge du passage 8 {par_graine(lambda g: recharge(g, 8))}, seuil 23")
juger("EX-3", empeche(9, (8, 9)), lambda: all(conserve(g) >= 0.85 for g in GRAINES),
      lambda: f"part conservée {par_graine(conserve, 3)}, seuil 0,85 ; "
              f"recharge du passage 9 {par_graine(lambda g: recharge(g, 9))}")
saisons = {parties[g][0][14][2] for g in GRAINES}
juger("EX-6", empeche(14) or (None if saisons == {"ete"} else f"semaine 14 en {saisons}"),
      lambda: all(part(g, 0) <= 0.8 and part(g, 1) >= 0.99 for g in GRAINES),
      lambda: f"avant {par_graine(lambda g: part(g, 0), 3)} (seuil 0,8) ; "
              f"après {par_graine(lambda g: part(g, 1), 3)} (seuil 0,99)")
