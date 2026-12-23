"""EX-38 et 39 : une semaine de gel tardif, début avril de l'an 2, puis huit semaines.

`full` s'ouvre fin mai : le premier début de printemps est celui de l'an 2 (semaine 3). Pour
EX-39, la partie jumelle paille un fraisier la veille du gel ; c'est le MÊME pied qu'on compare
avec et sans paille, pour que rien d'autre que le paillis ne les sépare.
"""
from client_pont import Pont
from commun import (GRAINES, Absent, commander, garder, geste, juger, moyenne, par_graine, temps,
                    temps_tenu, verdict, vivantes)
from verdict import moteur_vise, rendre

GEL, SUITE = 3, 8
SUIVIES = ("Fraisier", "Menthe", "Bambou traçant")
moteur = moteur_vise()


def feuillages(snapshot):
    return {f"{p['name']}|{p['tile']}|{p['x_cm']}|{p['y_cm']}": p["feuillage_bilan"]
            for p in vivantes(snapshot, *SUIVIES)}


def jouer(graine, paille):
    with Pont(moteur) as pont:
        pont.init("full", graine, vigueur_infinie=True, temps_impose=temps(gel=(GEL,)))
        commander(pont, "botte_paille")
        snap = pont.snapshot()
        while not (snap["year"] == 2 and snap["week_in_year"] == GEL - 1):
            snap = pont.semaine()
        avant, pied = feuillages(snap), None
        fraisiers = sorted(k for k in avant if k.startswith("Fraisier"))
        if paille and fraisiers:
            pied = fraisiers[0]
            _, tuile, x, y = pied.split("|")
            geste(pont, "pailler", {"tile": tuile, "r": int(float(y) // 50),
                                    "c": int(float(x) // 50)}, nature="paille")
        snap = pont.semaine()
        temps_tenu(snap, "gel")
        juste_apres = feuillages(snap)
        for _ in range(SUITE):
            snap = pont.semaine()
        return {"avant": avant, "juste_apres": juste_apres, "apres": feuillages(snap), "pied": pied}


# ── Lecture ────────────────────────────────────────────────────────────────
def tout():
    nues = par_graine(lambda g: garder(moteur, "gel", jouer, g, False))
    mesures, tenu = [], True
    for g, p in nues.items():
        if not p["avant"]:
            raise Absent(f"graine {g} : ni fraisier, ni menthe, ni bambou vivants avant le gel")
        perte = 1 - moyenne(p["juste_apres"].get(k, 0) for k in p["avant"]) \
            / moyenne(p["avant"].values())
        vivent = sum(k in p["apres"] for k in p["avant"]) / len(p["avant"])
        tenu &= perte >= 0.5 and vivent >= 0.9
        mesures.append(f"{g} → {perte:.0%} de feuillage perdu, {vivent:.0%} des "
                       f"{len(p['avant'])} pieds vivants huit semaines après")
    rendre("EX-38", verdict(tenu), " ; ".join(mesures), GRAINES)

    paillees = par_graine(lambda g: garder(moteur, "gel", jouer, g, True))
    ecarts = {g: p["juste_apres"].get(p["pied"], 0) - nues[g]["juste_apres"].get(p["pied"], 0)
              for g, p in paillees.items() if p["pied"]}
    if len(ecarts) < len(GRAINES):
        sans = [g for g in GRAINES if g not in ecarts]
        rendre("EX-39", "non observable", f"pas de fraisier vivant avant le gel : {sans}", GRAINES)
        return
    rendre("EX-39", verdict(min(ecarts.values()) >= 0.10), "feuillage gardé en plus sous paille : "
           + ", ".join(f"{g} → {100 * e:.0f} points" for g, e in ecarts.items()), GRAINES)


juger(("EX-38", "EX-39"), GRAINES, tout)
