"""EX-14 et EX-18 : sable, terre et argile sous le même ciel, banc `deux_terres`.

EX-14 : quatre semaines de pluie imposée, puis du sec. EX-18 : printemps pluvieux (jusqu'à la
semaine 13), puis été sans pluie. La nature de la terre se lit dans `world.tiles[].soil`.
"""
from client_pont import Pont
from commun import (GRAINES, Absent, exiger_champs, exiger_cle, garder, juger, moyenne, ouvrir,
                    par_graine, temps, temps_tenu, verdict, vivantes)
from verdict import moteur_vise, rendre

TERRES = ("sable", "terre", "argile")
moteur = moteur_vise()


def jouer(graine, semaines, pluie):
    """`pluie` : nombre de semaines de pluie imposée au début ; le reste est sec."""
    with Pont(moteur) as pont:
        monde = ouvrir(pont, "deux_terres", graine)["world"]
        debut = pont.snapshot()["week"]
        plan = temps(pluie=range(debut + 1, debut + 1 + pluie),
                     sec=range(debut + 1 + pluie, debut + 1 + semaines))
        ouvrir(pont, "deux_terres", graine, temps_impose=plan)
        terre = {t["id"]: t["soil"] for t in monde["tiles"]}
        exiger_champs(pont, "eau_haut")
        suite = []
        for s in range(1, semaines + 1):
            snap = pont.semaine()
            temps_tenu(snap, "pluie" if s <= pluie else "sec")
            eau, gagne = pont.champ("eau_haut"), dict.fromkeys(TERRES, 0.0)
            plantains = [p for p in vivantes(snap) if p["name"].startswith("Plantain")]
            exiger_cle(plantains, "bilan")
            for p in plantains:
                gagne[terre[p["tile"]]] += p["bilan"]
            suite.append({"semaine": snap["week_in_year"], "gagne": gagne, "eau": {
                n: moyenne(v for t, g in eau.items() if terre[t] == n for v in g["values"])
                for n in TERRES}})
        return suite


# ── Lecture ────────────────────────────────────────────────────────────────
def ex14():
    parties = par_graine(lambda g: garder(moteur, "ressuyage", jouer, g, 12, 4))
    delais = {g: [next((n for n, s in enumerate(p[4:], 1) if s["eau"][t] < 1), 99)
                  for t in TERRES] for g, p in parties.items()}
    if any(p[3]["eau"][t] < 1 for p in parties.values() for t in TERRES):
        raise Absent("quatre semaines de pluie n'ont pas rempli le haut")
    rendre("EX-14", verdict(all(s <= t <= a and a >= s + 1 for s, t, a in delais.values())),
           "semaines pour repasser sous la réserve pleine (sable, terre, argile) : " + ", ".join(
               f"{g} → {d}" for g, d in delais.items()), GRAINES)


def ex18():
    parties = par_graine(lambda g: garder(moteur, "saisons", jouer, g, 26, 13))
    r = {}
    for g, p in parties.items():
        printemps, ete = ({t: sum(s["gagne"][t] for s in p if (s["semaine"] <= 13) == avant)
                           for t in TERRES} for avant in (True, False))
        r[g] = (printemps["sable"] / printemps["argile"], ete["argile"] / ete["sable"])
    rendre("EX-18", verdict(all(min(x) >= 1.1 for x in r.values())),
           "sable/argile au printemps, argile/sable l'été : " + ", ".join(
               f"{g} → {a:.2f} et {b:.2f}" for g, (a, b) in r.items()), GRAINES)


juger(("EX-14",), GRAINES, ex14)
juger(("EX-18",), GRAINES, ex18)
