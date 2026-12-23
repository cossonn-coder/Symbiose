"""EX-36 et EX-37 : la touffe qui passe l'allée, le menu des ravageurs.

`touffes_allee`, cinq ans, deux parties jumelles : dans l'une, on bêche chaque printemps le
rang du bord des tuiles mères, là où elles font face à une voisine. Une traversée = un pied d'une
espèce qui court, sur une tuile qui n'en portait pas à l'ouverture.
`menu_ravageurs` SUPPOSÉ : une tuile par ravageur, reconnue au champ `limace` à l'ouverture ;
l'autre porte la chenille.
"""
from client_pont import Pont
from commun import (GRAINES, MARS, Absent, garder, geste, juger, moyenne, ouvrir, par_graine,
                    verdict, vivantes)
from verdict import moteur_vise, rendre

COUREUSES = ("Bambou traçant", "Ortie", "Menthe", "Framboisier")
moteur = moteur_vise()


def bords(tuiles, meres):
    """Parcelles du rang de bord des tuiles mères, face à une voisine (une allée entre les deux)."""
    def cotes(t):
        x, y = t["origin_x_cm"], t["origin_y_cm"]
        return x, y, x + t["cols"] * 50, y + t["rows"] * 50

    for a in (t for t in tuiles if t["id"] in meres):
        ax0, ay0, ax1, ay1 = cotes(a)
        for b in (t for t in tuiles if t["id"] != a["id"]):
            bx0, by0, bx1, by1 = cotes(b)
            L, C = range(a["rows"]), range(a["cols"])
            if min(ay1, by1) > max(ay0, by0):        # côte à côte
                if 0 <= bx0 - ax1 <= 100:
                    yield from ((a["id"], r, C[-1]) for r in L)
                if 0 <= ax0 - bx1 <= 100:
                    yield from ((a["id"], r, 0) for r in L)
            if min(ax1, bx1) > max(ax0, bx0):        # l'une au-dessus de l'autre
                if 0 <= by0 - ay1 <= 100:
                    yield from ((a["id"], L[-1], c) for c in C)
                if 0 <= ay0 - by1 <= 100:
                    yield from ((a["id"], 0, c) for c in C)


def touffes(graine, beche):
    with Pont(moteur) as pont:
        monde = ouvrir(pont, "touffes_allee", graine, vigueur_infinie=True)["world"]
        snap = pont.snapshot()
        chez = {(p["name"], p["tile"]) for p in vivantes(snap, *COUREUSES)}
        rang = sorted(set(bords(monde["tiles"], {t for _, t in chez})))
        passees = {}
        for s in range(261):
            snap = pont.semaine() if s else snap
            for p in vivantes(snap, *COUREUSES):
                if (p["name"], p["tile"]) not in chez:
                    passees.setdefault(f"{p['name']} vers {p['tile']}", s)
            if beche and (s == 0 or snap["week_in_year"] == MARS):
                for t, r, c in rang:
                    geste(pont, "becher", {"tile": t, "r": r, "c": c})
        return passees


def menu(graine):
    with Pont(moteur) as pont:
        ouvrir(pont, "menu_ravageurs", graine)
        limaces = {t: sum(g["values"]) for t, g in pont.champ("limace").items()}
        tuile_limace = max(limaces, key=limaces.get)
        pertes = {}
        for _ in range(26):
            snap = pont.semaine()
            for p in snap["plants"]:
                qui = "limace" if p["tile"] == tuile_limace else "chenille"
                pertes.setdefault(f"{qui}|{p['name']}", []).append(
                    1.0 if p["dead"] else 1 - p["feuillage_bilan"])
        return {k: moyenne(v) for k, v in pertes.items()}


# ── Lecture ────────────────────────────────────────────────────────────────
def ex36():
    libres = par_graine(lambda g: garder(moteur, "touffes", touffes, g, False))
    beches = par_graine(lambda g: garder(moteur, "touffes", touffes, g, True))
    rendre("EX-36", verdict(all(libres.values()) and not any(beches.values())),
           "traversées sans bêche / avec : " + ", ".join(
               f"{g} → {len(libres[g])}/{len(beches[g])}" for g in GRAINES), GRAINES)


def ex37():
    parties = par_graine(lambda g: garder(moteur, "menu", menu, g))
    tenu, mesures = True, []
    for g, p in parties.items():
        tendre = max((p[k] for k in ("limace|Laitue", "limace|Basilic") if k in p), default=None)
        if tendre is None or not {"chenille|Ortie", "chenille|Thym", "limace|Thym"} <= p.keys():
            raise Absent(f"banc `menu_ravageurs` : plantes ou ravageurs non reconnus ({sorted(p)})")
        tenu &= p["chenille|Ortie"] >= 4 * p["chenille|Thym"] and p["chenille|Ortie"] > 0 \
            and tendre >= 3 * p["limace|Thym"] and tendre > 0
        mesures.append(f"{g} → chenille : ortie {p['chenille|Ortie']:.0%}, thym "
                       f"{p['chenille|Thym']:.0%} ; limace : laitue ou basilic {tendre:.0%}, "
                       f"thym {p['limace|Thym']:.0%}")
    rendre("EX-37", verdict(tenu), "feuillage perdu : " + " ; ".join(mesures), GRAINES)


juger(("EX-36",), GRAINES, ex36)
juger(("EX-37",), GRAINES, ex37)
