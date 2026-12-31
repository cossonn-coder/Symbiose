"""EX-48 : trois ans de `full` sans jardinier ; part des plantes d'argile qui étouffent, ans 2 et 3.

La part se relève chaque semaine, puis on en fait la moyenne : toutes tuiles d'argile ensemble, et
tuile par tuile. Une semaine où la tuile est vide ne compte pas ; une tuile vide deux ans échoue.
La mesure cite aussi le nombre de plantes : une plante morte étouffée quitte le compte.
"""
from client_pont import Pont
from commun import GRAINES, garder, juger, moyenne, par_graine, verdict
from commun_air import etouffees, mares, part
from verdict import moteur_vise, rendre

SEMAINES = 156
moteur = moteur_vise()


def jouer(graine):
    with Pont(moteur) as pont:
        tuiles = pont.init("full", graine)["world"]["tiles"]
        noyees = mares(pont.snapshot())
        argiles = [t["id"] for t in tuiles if t["soil"] == "argile" and t["id"] not in noyees]
        semaines = []
        for _ in range(SEMAINES):
            snap = pont.semaine()
            semaines.append({"an": snap["year"], "semaine": snap["week_in_year"],
                             "tuiles": {t: etouffees(snap, [t]) for t in argiles}})
        return semaines


# ── Lecture ────────────────────────────────────────────────────────────────
def ex48():
    mesures, tenu = [], True
    for g, semaines in par_graine(lambda g: garder(moteur, "etouffe", jouer, g)).items():
        suivies = [s["tuiles"] for s in semaines if s["an"] in (2, 3)]
        ensemble = [[sum(c[k] for c in s.values()) for k in (0, 1)] for s in suivies]
        parts = [part(c) for c in ensemble if c[1]]
        tuiles = {t: moyenne(part(s[t]) for s in suivies if s[t][1]) for t in suivies[0]}
        tenu &= bool(parts) and moyenne(parts) <= 0.1 and all(p <= 0.2 for p in tuiles.values())
        mesures.append(f"{g} → ensemble {moyenne(parts):.1%}, " + ", ".join(
            f"{t} {p:.0%} [{moyenne(s[t][1] for s in suivies):.0f} plantes]"
            for t, p in tuiles.items()))
    rendre("EX-48", verdict(tenu), "plantes d'argile qui étouffent, ans 2 et 3 : "
           + " ; ".join(mesures), GRAINES)


juger(("EX-48",), GRAINES, ex48)
