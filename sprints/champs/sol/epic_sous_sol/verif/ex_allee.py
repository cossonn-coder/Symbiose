"""EX-5 et EX-6 : la terre soignée de l'autre côté de l'allée, le pot, le mur de la maison.

Trois parties jumelles du banc `allee` : sans apport, compost en face du pommier, compost
autour du pot. L'apport d'EX-5, dose et endroit, est écrit dans l'exigence depuis le
2026-12-24 (DEC-36) : un bac de 40, à parts égales entre les parcelles d'en face où le pommier
puise, puis arrosées. EX-6 reprend la même dose autour du pot.
Protocole 0.6.51 : `nourriture` = {n, p, k} ou null ; `parcelles` = [[ligne, colonne], …] en
cellules de 50 cm du MONDE, avec l'option d'init `sous_sol`.
"""
from client_pont import Pont
from commun import (GRAINES, Absent, exiger_cle, garder, geste, ouvrir, par_graine, verdict,
                    vivantes)
from verdict import moteur_vise, rendre

SEMAINES = 30
BAC = 40                       # la dose écrite dans EX-5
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


def soigner(pont, snap, tuile, parcelles):
    """Le bac de la tuile, à parts égales entre ces parcelles (rang, colonne), puis l'arrosoir."""
    if not parcelles or not snap["structures"].get(tuile):
        raise Absent(f"banc `allee` : rien à épandre, ou nulle part où le faire ({tuile})")
    mur = snap["structures"][tuile][0]["compost_mur"]
    if abs(mur - BAC) > 0.01:
        raise Absent(f"banc `allee` : le bac de {tuile} contient {mur}, l'exigence dit {BAC}")
    for r, c in parcelles:
        geste(pont, "epandre", {"tile": tuile, "r": r, "c": c, "structure": 0},
              q=BAC / len(parcelles))
    for r, c in parcelles:
        geste(pont, "arroser", {"tile": tuile, "x_cm": c * 50 + 25, "y_cm": r * 50 + 25})


def jouer(graine, apport):
    with Pont(moteur) as pont:
        monde = ouvrir(pont, "allee", graine, vigueur_infinie=True, sous_sol=True)["world"]
        tuiles = {t["id"]: t for t in monde["tiles"]}
        snap = pont.snapshot()
        exiger_cle(snap["plants"], "nourriture", "parcelles")
        arbre, face = pommier(snap, tuiles)
        if apport == "face":
            t = tuiles[face]
            locales = [(r - int(t["origin_y_cm"] // 50), c - int(t["origin_x_cm"] // 50))
                       for r, c in arbre["parcelles"]]
            soigner(pont, snap, face, [(r, c) for r, c in locales
                                       if 0 <= r < t["rows"] and 0 <= c < t["cols"]])
        elif apport == "pot":
            for k in snap["containers"]:
                n, t = next((n, t) for n, t in tuiles.items()
                            if distance(t, k["x_cm"], k["y_cm"]) == 0)
                soigner(pont, snap, n, [
                    (r, c) for r in range(t["rows"]) for c in range(t["cols"])
                    if max(abs(t["origin_x_cm"] + c * 50 + 25 - k["x_cm"]),
                           abs(t["origin_y_cm"] + r * 50 + 25 - k["y_cm"])) <= 75])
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
            for r, c in puise:
                if x0 < c * 50 + 25 < x1 and y0 < r * 50 + 25 < y1:
                    dessous.append([r, c])
        return {"recu": recu, "pots": pots, "dessous": dessous, "maison": bool(maison),
                "puise": len(puise)}


# ── Lecture ────────────────────────────────────────────────────────────────
def tout():
    sans, face, pot = (par_graine(lambda g, a=a: garder(moteur, "allee", jouer, g, a))
                       for a in ("", "face", "pot"))
    gains = {}
    for g in GRAINES:
        total = {c: sum(n[c] for n in sans[g]["recu"] if n) for c in ("n", "p", "k")}
        manque = min(total, key=total.get)
        gains[g] = (manque, sum(n[manque] for n in face[g]["recu"] if n) / total[manque] - 1)
    rendre("EX-5", verdict(min(x for _, x in gains.values()) >= 0.05), "part reçue en plus : "
           + ", ".join(f"{g} → {x:+.1%} ({m.upper()})" for g, (m, x) in gains.items())
           + " [un bac de 40 partagé entre les parcelles d'en face où l'arbre puise]", GRAINES)

    deux = (42, 7)
    paires = [(a, b) for g in deux for x, y in zip(sans[g]["pots"], pot[g]["pots"])
              for a, b in zip(x, y) if a and b]
    if not paires or not all(sans[g]["maison"] and sans[g]["puise"] for g in deux):
        rendre("EX-6", "non observable", "banc `allee` sans plante en pot ou sans maison", deux)
        return
    ecart = max(abs(a[c] - b[c]) for a, b in paires for c in a)
    creux = min(min(a.values()) for a, _ in paires)
    dessous = [d for g in deux for p in (sans[g], face[g], pot[g]) for d in p["dessous"]]
    rendre("EX-6", verdict(ecart < 0.001 and not dessous),
           f"plante en pot : écart {ecart:.4f} (sa part descend à {creux:.2f} : une fuite se "
           f"verrait) ; parcelles sous la maison : {len(dessous)}", deux)


try:
    tout()
except Absent as a:             # deux exigences, deux jeux de graines : pas de `juger` ici
    rendre("EX-5", "non observable", str(a), GRAINES)
    rendre("EX-6", "non observable", str(a), (42, 7))
