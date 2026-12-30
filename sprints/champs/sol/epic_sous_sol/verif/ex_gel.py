"""EX-38 et 39 : une semaine de gel tardif, tout début de printemps de l'an 2, puis huit semaines.

`full` s'ouvre fin mai : le premier début de printemps est celui de l'an 2. Le gel tombe la
semaine affichée 2 (la 3 était trop douce pour geler vraiment). Trois parties jumelles, même
graine : « gel », « témoin » (beau temps imposé la même semaine, qui prouve que la perte vient
du gel) et, pour EX-39, « paille » : un fraisier paillé la veille du gel. C'est le MÊME pied
qu'on compare avec et sans paille, pour que rien d'autre que le paillis ne les sépare.
"""
from client_pont import Pont
from commun import (GRAINES, Absent, commander, garder, geste, juger, moyenne, par_graine, temps,
                    temps_tenu, verdict, vivantes)
from verdict import moteur_vise, rendre

GEL, SUITE = 2, 8
SUIVIES = ("Fraisier", "Menthe", "Bambou traçant")
moteur = moteur_vise()


def feuillages(snapshot):
    return {f"{p['name']}|{p['tile']}|{p['x_cm']}|{p['y_cm']}": p["feuillage_bilan"]
            for p in vivantes(snapshot, *SUIVIES)}


def jouer(graine, paille, ciel="gel"):
    with Pont(moteur) as pont:
        pont.init("full", graine, vigueur_infinie=True, temps_impose=temps(**{ciel: (GEL,)}))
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
        temps_du_gel = [snap["weather"]["kind"], snap["weather"]["t_air"]]
        if ciel == "gel":
            temps_tenu(snap, "gel")
        juste_apres = feuillages(snap)
        for _ in range(SUITE):
            snap = pont.semaine()
        return {"avant": avant, "juste_apres": juste_apres, "apres": feuillages(snap), "pied": pied,
                "temps": temps_du_gel}


# ── Lecture ────────────────────────────────────────────────────────────────
def perte(p):
    return 1 - moyenne(p["juste_apres"].get(k, 0) for k in p["avant"]) / moyenne(p["avant"].values())


def tout():
    nues = par_graine(lambda g: garder(moteur, "gel", jouer, g, False))
    temoins = par_graine(lambda g: garder(moteur, "gel", jouer, g, False, "beau"))
    mesures, tenu = [], True
    for g, p in nues.items():
        if not p["avant"]:
            raise Absent(f"graine {g} : ni fraisier, ni menthe, ni bambou vivants avant le gel")
        if p["avant"] != temoins[g]["avant"]:
            raise Absent(f"graine {g} : le jardin témoin diffère déjà avant le gel")
        vivent = sum(k in p["apres"] for k in p["avant"]) / len(p["avant"])
        tenu &= perte(p) >= 0.5 and vivent >= 0.9
        mesures.append(f"{g} → {perte(p):.0%} de feuillage perdu ({p['temps'][0]}, "
                       f"{p['temps'][1]:.1f} °C), témoin sans gel {perte(temoins[g]):.0%} "
                       f"({temoins[g]['temps'][1]:.1f} °C) ; {vivent:.0%} des "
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
