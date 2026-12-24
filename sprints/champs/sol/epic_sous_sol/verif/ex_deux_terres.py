"""EX-14 et EX-18 : sable, terre et argile sous le même ciel, banc `deux_terres`.

EX-14 : quatre semaines de pluie imposée, puis du sec. On compte les semaines, depuis la fin de la
pluie, pour que le haut passe sous 0,7 de sa réserve, en moyenne sur la tuile : seuil et lecture
écrits dans l'exigence le 2026-12-24 (DEC-38). 0 semaine = déjà dessous quand la pluie cesse.
EX-18 : printemps pluvieux (jusqu'à la semaine 13), puis été sans pluie. La nature de la terre se
lit dans `world.tiles[].soil`.
"""
from client_pont import Pont
from commun import (GRAINES, exiger_champs, exiger_cle, garder, juger, moyenne, ouvrir,
                    par_graine, temps, temps_tenu, verdict, vivantes)
from verdict import moteur_vise, rendre

TERRES = ("sable", "terre", "argile")
CLAIR = 0.7                    # part de la réserve où la terre s'éclaircit à l'écran (EX-14)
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
            # Une tuile par nature de terre : la moyenne est bien celle de la tuile.
            suite.append({"semaine": snap["week_in_year"], "gagne": gagne,
                          "eau": {terre[t]: moyenne(g["values"]) for t, g in eau.items()}})
        return suite


# ── Lecture ────────────────────────────────────────────────────────────────
def ex14():
    parties = par_graine(lambda g: garder(moteur, "ressuyage", jouer, g, 12, 4))
    delais = {g: [next((n for n, s in enumerate(p[3:]) if s["eau"][t] < CLAIR), 99)
                  for t in TERRES] for g, p in parties.items()}
    tenu = all(s <= t <= a and a >= s + 1 for s, t, a in delais.values())
    rendre("EX-14", verdict(tenu),
           f"semaines après la pluie pour passer sous {CLAIR} (sable, terre, argile) : " + " ; ".join(
               f"{g} → " + ", ".join("jamais" if n == 99 else str(n) for n in d)
               + " (haut à la fin des pluies puis chaque semaine : "
               + ", ".join(f"{t} " + " ".join(f"{s['eau'][t]:.2f}" for s in parties[g][3:7])
                           for t in TERRES) + ")" for g, d in delais.items()), GRAINES)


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
