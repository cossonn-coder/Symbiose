"""EX-46 et EX-47 : ce que l'air prend à la terre, par la chaleur puis par le vent.

Pluie imposée les semaines 12 et 13, puis deux semaines d'un même temps (14 et 15).
EX-46 : canicule contre beau temps, avec pour témoin une partie sans une goutte (`sec`) : la canicule
garde la petite pluie de fond, elle doit donc vider plus que le beau temps et moins que le témoin.
EX-47 : grand vent, avec et sans les abris (`sans_abri` : le vent sèche partout comme en terrain
découvert). Une parcelle est abritée si le vent y reste sous la moitié du plus fort du jardin les
deux semaines de vent, lu dans la partie normale.
"""
from client_pont import Pont
from commun import (GRAINES, Absent, exiger_champs, garder, juger, moyenne, par_graine, temps,
                    verdict)
from commun_air import mares, moyenne_jardin, ouvrir_sous, semaine_sous
from verdict import moteur_vise, rendre

PLUIE, APRES = (12, 13), (14, 15)
moteur = moteur_vise()


def jouer(graine, genre, **options):
    plan = temps(**{"pluie": PLUIE, genre: APRES})
    with Pont(moteur) as pont:
        ouvrir_sous(pont, graine, plan, **options)
        snap = pont.snapshot()
        exiger_champs(pont, "eau_haut", "vent")
        partie = {"mares": mares(snap), "semaines": {}}
        while snap["week"] < APRES[-1]:
            snap = semaine_sous(pont, plan)
            partie["semaines"][snap["week"]] = {
                "eau": pont.champ("eau_haut"), "vent": pont.champ("vent"),
                "force": snap["weather"]["wind"]["force"]}
        return partie


def jouer_sans_abri(graine):
    return jouer(graine, "vent", sans_abri=True)


# ── Lecture ────────────────────────────────────────────────────────────────
def ex46():
    genres = ("canicule", "beau", "sec")
    perdue = {}
    for genre in genres:
        parties = par_graine(lambda g: garder(moteur, "air", jouer, g, genre))
        for g, p in parties.items():
            avant, apres = (moyenne_jardin(p["semaines"][s]["eau"], p["mares"])
                            for s in (str(PLUIE[-1]), str(APRES[-1])))
            perdue[g, genre] = avant - apres
    tenu = all(perdue[g, "beau"] > 0 and perdue[g, "canicule"] >= 1.1 * perdue[g, "beau"]
               and perdue[g, "canicule"] < perdue[g, "sec"] for g in GRAINES)
    rendre("EX-46", verdict(tenu), "eau du haut perdue en deux semaines (canicule, beau temps, "
           "témoin sec) : " + " ; ".join(
               f"{g} → " + ", ".join(f"{perdue[g, k]:.3f}" for k in genres)
               + f", canicule/beau {perdue[g, 'canicule'] / (perdue[g, 'beau'] or 1e-9):.2f}"
               for g in GRAINES),
           GRAINES)


def ex47():
    parties = par_graine(lambda g: garder(moteur, "air", jouer, g, "vent"))
    ouvertes = par_graine(lambda g: garder(moteur, "sans_abri", jouer_sans_abri, g))
    mesures, tenu = [], True
    for g in GRAINES:
        avec, sans, fin = parties[g]["semaines"], ouvertes[g]["semaines"], str(APRES[-1])
        if avec[fin]["eau"] == sans[fin]["eau"]:
            raise Absent(f"graine {g} : `sans_abri` ne change rien à l'eau (option absente du pont, "
                         "ou vent sans effet)")
        abritees, total = None, 0
        for s in map(str, APRES):
            vent = {(t, i): v for t, grille in avec[s]["vent"].items()
                    for i, v in enumerate(grille["values"])}
            plus_fort = max(vent.values())
            if plus_fort <= 0:
                raise Absent(f"graine {g} : aucun vent en semaine {s}")
            ici = {c for c, v in vent.items()
                   if v < plus_fort / 2 and c[0] not in parties[g]["mares"]}
            abritees = ici if abritees is None else abritees & ici
            total = sum(c[0] not in parties[g]["mares"] for c in vent)
        if not abritees:
            raise Absent(f"graine {g} : aucune parcelle abritée")
        a, b = (moyenne(p[fin]["eau"][t]["values"][i] for t, i in abritees) for p in (avec, sans))
        tenu &= a > b and a >= 1.1 * b      # deux terres vides (0 et 0) ne prouvent rien
        mesures.append(f"{g} → {a:.3f} contre {b:.3f} sans abri, rapport "
                       f"{a / b if b else float('inf'):.2f}, {len(abritees)} parcelles abritées "
                       f"sur {total}")
    rendre("EX-47", verdict(tenu), "eau du haut restante à l'abri, semaine 15 : "
           + " ; ".join(mesures), GRAINES)


juger(("EX-46",), GRAINES, ex46)
juger(("EX-47",), GRAINES, ex47)
