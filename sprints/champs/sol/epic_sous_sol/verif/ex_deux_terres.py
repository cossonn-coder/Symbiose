"""EX-14 et EX-18 : sable, terre et argile sous le même ciel, banc `deux_terres`.

EX-14 : quatre semaines de pluie imposée, puis du sec. Le texte ne dit pas comment lire « le haut »
d'une terre : en moyenne, ou sur la plupart des parcelles. Le test fait les deux et ne conclut que
si elles donnent le même verdict. 0 semaine = déjà sous la réserve pleine quand la pluie cesse.
EX-18 : printemps pluvieux (jusqu'à la semaine 13), puis été sans pluie. La nature de la terre se
lit dans `world.tiles[].soil`.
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
            valeurs = {n: [v for t, g in eau.items() if terre[t] == n for v in g["values"]]
                       for n in TERRES}
            suite.append({"semaine": snap["week_in_year"], "gagne": gagne,
                          "eau": {n: moyenne(v) for n, v in valeurs.items()},
                          "sous": {n: moyenne(x < 1 for x in v) for n, v in valeurs.items()}})
        return suite


# ── Lecture ────────────────────────────────────────────────────────────────
def ex14():
    parties = par_graine(lambda g: garder(moteur, "ressuyage", jouer, g, 12, 4))
    lectures = {"en moyenne": lambda s, t: s["eau"][t] < 1,
                "sur plus de la moitié des parcelles": lambda s, t: s["sous"][t] > 0.5}
    delais = {nom: {g: [next((n for n, s in enumerate(p[3:]) if sous(s, t)), 99) for t in TERRES]
                    for g, p in parties.items()} for nom, sous in lectures.items()}
    tenus = {nom: all(s <= t <= a and a >= s + 1 for s, t, a in d.values())
             for nom, d in delais.items()}
    mesure = "semaines pour repasser sous la réserve pleine (sable, terre, argile) : " + " ; ".join(
        f"{nom} " + ", ".join(f"{g} → {x}" for g, x in d.items()) + f" ({verdict(tenus[nom])})"
        for nom, d in delais.items())
    if len(set(tenus.values())) > 1:
        fin = " ; ".join(f"{g} → " + ", ".join(f"{t} {p[3]['eau'][t]:.3f}" for t in TERRES)
                         for g, p in parties.items())
        raise Absent(f"exigence en cause, deux lectures opposées. {mesure}. "
                     f"Haut à la fin des pluies : {fin}")
    rendre("EX-14", verdict(all(tenus.values())), mesure, GRAINES)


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
