"""EX-4 et EX-5 : un repas de 200 bouchées de trèfle en semaine 7, un autre en semaine 8."""
from concurrent.futures import ThreadPoolExecutor

from client_pont import Pont
from verdict import moteur_vise, rendre

GRAINES = (42, 7)
BOUCHEES = 200
moteur = moteur_vise()


def partie(graine):
    """{semaine: [gain de chaque bouchée]}, refus."""
    repas, refus = {}, []
    with Pont(moteur) as pont:
        snapshot = pont.init("smoke", graine) and pont.snapshot()
        while snapshot["week"] < 7:
            snapshot = pont.semaine()
        for n in (7, 8):
            assert snapshot["week"] == n, f"semaine {snapshot['week']} au lieu de {n}"
            trefle = next(p for p in snapshot["plants"]
                          if p["species"] == "Clover" and p["tile"] == "T0" and not p["dead"])
            cible = {"tile": "T0", "x_cm": trefle["x_cm"], "y_cm": trefle["y_cm"]}
            resultats = [pont.action("manger", cible) for _ in range(BOUCHEES)]
            repas[n] = [r["gain"] for r in resultats]
            refus += [(n, i + 1, r["message"]) for i, r in enumerate(resultats) if not r["applied"]]
            if n == 7:
                snapshot = pont.semaine()
    return repas, refus


with ThreadPoolExecutor() as fils:
    parties = dict(zip(GRAINES, fils.map(partie, GRAINES)))


def refuse(jusqu_a):
    for g in GRAINES:
        for n, i, message in parties[g][1]:
            if n <= jusqu_a:
                return f"graine {g}, semaine {n}, bouchée {i} refusée : {message}"
    return None


def total(g, n):
    return sum(parties[g][0][n])


def derniere(g):
    gains = parties[g][0][7]
    return gains[-1] / gains[0] if gains[0] > 0 else float("inf")


def rapport(g):
    return total(g, 8) / total(g, 7) if total(g, 7) > 0 else 0.0


def par_graine(f):
    return " ; ".join(f"graine {g} : {f(g):.3f}" for g in GRAINES)


for ex, raison, reussi, mesure in (
    ("EX-4", refuse(7), all(15 <= total(g, 7) <= 20.5 and derniere(g) <= 0.1 for g in GRAINES),
     f"total {par_graine(lambda g: total(g, 7))} (attendu 15 à 20,5) ; "
     f"dernière/première {par_graine(derniere)} (seuil 0,1)"),
    ("EX-5", refuse(8), all(rapport(g) >= 0.9 for g in GRAINES),
     f"repas 8 / repas 7 {par_graine(rapport)} (seuil 0,9) ; "
     f"total semaine 8 {par_graine(lambda g: total(g, 8))}"),
):
    if raison:
        rendre(ex, "non observable", raison, GRAINES)
    else:
        rendre(ex, "passe" if reussi else "échoue", mesure, GRAINES)
