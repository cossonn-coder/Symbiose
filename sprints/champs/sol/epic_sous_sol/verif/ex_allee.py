"""EX-5 et EX-6 : la terre soignée de l'autre côté de l'allée, le pot, le mur de la maison.

Deux parties jumelles du banc `allee`, avec et sans apport. L'apport (compost épandu, puis
arrosé) va sur la tuile en face du pommier et sur les parcelles qui touchent le pot.
SUPPOSÉ, à caler sur l'en-tête du protocole quand le banc existera : `nourriture` = {part, n,
p, k} ; `parcelles` = [[tuile, rang, colonne], …] ; le banc fournit un tas de compost.
"""
from client_pont import Pont
from commun import (GRAINES, Absent, exiger_cle, garder, geste, ouvrir, par_graine, verdict,
                    vivantes)
from verdict import moteur_vise, rendre

SEMAINES = 30
moteur = moteur_vise()


def distance(tuile, x, y):
    """Du point MONDE au bord de la tuile (0 dedans)."""
    dx = max(tuile["origin_x_cm"] - x, 0, x - tuile["origin_x_cm"] - tuile["cols"] * 50)
    dy = max(tuile["origin_y_cm"] - y, 0, y - tuile["origin_y_cm"] - tuile["rows"] * 50)
    return max(dx, dy)


def monde_xy(tuiles, tuile, x, y):
    return tuiles[tuile]["origin_x_cm"] + x, tuiles[tuile]["origin_y_cm"] + y


def pommier(snapshot, tuiles):
    """(plante, tuile d'en face) : le pommier le plus près d'une autre tuile, à moins d'une
    allée (50 cm) et du demi-mètre que l'exigence laisse entre le tronc et le bord."""
    choix = [(distance(t, *monde_xy(tuiles, p["tile"], p["x_cm"], p["y_cm"])), n, p)
             for p in vivantes(snapshot, "Pommier") if p["stage_name"] == "arbre"
             for n, t in tuiles.items() if n != p["tile"]]
    d, face, p = min(choix, key=lambda c: c[0], default=(9e9, None, None))
    if d > 100:
        raise Absent("banc `allee` : pas de pommier adulte à moins de 50 cm du bord")
    return p, face


def jouer(graine, apport):
    with Pont(moteur) as pont:
        monde = ouvrir(pont, "allee", graine, vigueur_infinie=True)["world"]
        tuiles = {t["id"]: t for t in monde["tiles"]}
        snap = pont.snapshot()
        exiger_cle(snap["plants"], "nourriture", "parcelles")
        arbre, face = pommier(snap, tuiles)
        if apport:
            xp, yp = monde_xy(tuiles, arbre["tile"], arbre["x_cm"], arbre["y_cm"])
            tas = [(t, i) for t, ss in snap["structures"].items() for i in range(len(ss))]
            if not tas:
                raise Absent("banc `allee` : aucun compost à épandre")
            for n, t in tuiles.items():
                for r in range(t["rows"]):
                    for c in range(t["cols"]):
                        x, y = monde_xy(tuiles, n, c * 50 + 25, r * 50 + 25)
                        pres_pot = any(max(abs(x - k["x_cm"]), abs(y - k["y_cm"])) <= 75
                                       for k in snap["containers"])
                        if pres_pot or n == face and max(abs(x - xp), abs(y - yp)) <= 250:
                            geste(pont, "epandre", {"tile": n, "r": r, "c": c,
                                                    "structure": tas[0][1]})
                            geste(pont, "arroser", {"tile": n, "x_cm": c * 50 + 25,
                                                    "y_cm": r * 50 + 25})
        recu, pots, puise = [], [], set()
        maison = monde["house"]["footprint_cm"] if monde.get("house") else None
        for s in range(1, SEMAINES + 1):
            snap = pont.semaine()
            recu += [p["nourriture"] for p in vivantes(snap, "Pommier")
                     if (p["tile"], p["x_cm"], p["y_cm"])
                     == (arbre["tile"], arbre["x_cm"], arbre["y_cm"])]
            if s <= 10:                 # EX-6 dure dix semaines
                pots.append([p["nourriture"] for k in snap["containers"] for p in k["plants"]])
                puise |= {tuple(q) for p in vivantes(snap) for q in p["parcelles"]}
        dessous = []
        if maison:
            x0, y0, x1, y1 = maison
            for t, r, c in puise:
                x, y = monde_xy(tuiles, t, c * 50 + 25, r * 50 + 25)
                if x0 < x < x1 and y0 < y < y1:
                    dessous.append([t, r, c])
        return {"recu": recu, "pots": pots, "dessous": dessous, "maison": bool(maison)}


# ── Lecture ────────────────────────────────────────────────────────────────
def tout():
    sans = par_graine(lambda g: garder(moteur, "allee", jouer, g, False))
    avec = par_graine(lambda g: garder(moteur, "allee", jouer, g, True))
    gains = {}
    for g in GRAINES:
        total = {c: sum(n[c] for n in sans[g]["recu"]) for c in ("n", "p", "k")}
        manque = min(total, key=total.get)
        gains[g] = (manque, sum(n[manque] for n in avec[g]["recu"]) / total[manque] - 1)
    rendre("EX-5", verdict(min(x for _, x in gains.values()) >= 0.05), "part reçue en plus : "
           + ", ".join(f"{g} → {x:+.1%} ({m.upper()})" for g, (m, x) in gains.items()), GRAINES)

    deux = (42, 7)
    ecart = max((abs(a[c] - b[c]) for g in deux for x, y in zip(sans[g]["pots"], avec[g]["pots"])
                 for a, b in zip(x, y) for c in a), default=None)
    if ecart is None or not all(sans[g]["maison"] for g in deux):
        rendre("EX-6", "non observable", "banc `allee` sans plante en pot ou sans maison", deux)
        return
    dessous = [d for g in deux for p in (sans[g], avec[g]) for d in p["dessous"]]
    rendre("EX-6", verdict(ecart < 0.001 and not dessous),
           f"plante en pot : écart {ecart:.4f} ; parcelles sous la maison : {len(dessous)}", deux)


try:
    tout()
except Absent as a:             # deux exigences, deux jeux de graines : pas de `juger` ici
    rendre("EX-5", "non observable", str(a), GRAINES)
    rendre("EX-6", "non observable", str(a), (42, 7))
