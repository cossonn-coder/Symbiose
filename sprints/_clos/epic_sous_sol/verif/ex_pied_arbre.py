"""EX-7 et EX-8 : soixante graines de plantain au pied d'un pommier, soixante en terre libre.

« Au pied » = à moins de 1,5 m d'un pommier adulte. Une levée = un plantain apparu à une place
où il n'y en avait pas. SUPPOSÉ : le banc `pied_arbre` sème lui-même ses 2 × 60 graines.
"""
from client_pont import Pont
from commun import (GRAINES, OCTOBRE, Absent, garder, juger, ouvrir, par_graine, verdict,
                    vivantes)
from verdict import moteur_vise, rendre

SEMAINES = 30
moteur = moteur_vise()


def jouer(graine):
    with Pont(moteur) as pont:
        ouvrir(pont, "pied_arbre", graine)
        semaines = []
        for s in range(SEMAINES + 1):
            snap = pont.semaine() if s else pont.snapshot()
            troncs = [(p["tile"], p["x_cm"], p["y_cm"]) for p in vivantes(snap, "Pommier")
                      if p["stage_name"] == "arbre"]
            if not troncs:
                raise Absent("banc `pied_arbre` : aucun pommier adulte")
            semaines.append([snap["week_in_year"], {
                f"{p['tile']}|{p['x_cm']}|{p['y_cm']}": any(
                    t == p["tile"] and (p["x_cm"] - x) ** 2 + (p["y_cm"] - y) ** 2 < 150 ** 2
                    for t, x, y in troncs)
                for p in vivantes(snap) if p["name"].startswith("Plantain")}])
        return semaines


# ── Lecture ────────────────────────────────────────────────────────────────
def tout():
    parties = par_graine(lambda g: garder(moteur, "pied_arbre", jouer, g))
    levees, survie = {}, {}
    for g, semaines in parties.items():
        leves = {k: v for _, pieds in semaines for k, v in pieds.items()}
        octobre = [p for w, p in semaines if w in OCTOBRE] or [semaines[-1][1]]
        levees[g] = [sum(v == ici for v in leves.values()) for ici in (True, False)]
        survie[g] = [sum(k in octobre[-1] for k, v in leves.items() if v == ici)
                     / max(1, levees[g][not ici]) for ici in (True, False)]
    if not all(n[1] for n in levees.values()):
        raise Absent("aucune levée en terre libre : le banc ne sème pas")
    rendre("EX-7", verdict(all(a >= 0.6 * b for a, b in levees.values())),
           "levées sous l'arbre / en terre libre : " + ", ".join(
               f"{g} → {a}/{b}" for g, (a, b) in levees.items()), GRAINES)
    rendre("EX-8", verdict(all(0.25 <= a < b for a, b in survie.values())),
           "vivantes en octobre sous l'arbre / en terre libre : " + ", ".join(
               f"{g} → {a:.0%}/{b:.0%}" for g, (a, b) in survie.items()), GRAINES)


juger(("EX-7", "EX-8"), GRAINES, tout)
