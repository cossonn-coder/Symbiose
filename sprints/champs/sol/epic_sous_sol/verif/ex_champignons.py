"""EX-24, 28, 29, 30 et 45 : les réseaux, sur les bancs `souches` et `moutarde_ble`.

Vérifié au pont 0.6.56 : une souche par tuile, l'occupée étant celle où `reseau_bois` est le
plus fort à l'ouverture ; un carré = les parcelles qui portent la culture à l'ouverture.
Le banc `moutarde_ble` ne plante pas le plantain : il en donne 36 graines, que le test sème par
moitié sur chaque carré, aux mêmes places, la première semaine de l'an 2 (UC-6 : c'est Nico qui
met le plantain).
"""
from client_pont import Pont
from commun import (GRAINES, Absent, exiger_champs, exiger_cle, garder, geste, juger, moyenne,
                    ouvrir, par_graine, signes, sous, verdict, vivantes)
from verdict import moteur_vise, rendre

SEMIS = [(r, c) for r in range(6) for c in (1, 3, 5)]      # 18 places, trois rangs à un mètre

moteur = moteur_vise()


def parcelle(p):
    return p["tile"], int(p["y_cm"] // 50), int(p["x_cm"] // 50)


def au_carre(pont, champ, carre):
    grilles = pont.champ(champ)
    return moyenne(grilles[t]["values"][r * grilles[t]["cols"] + c] for t, r, c in carre)


def souches(graine):
    with Pont(moteur) as pont:
        ouvrir(pont, "souches", graine)
        exiger_champs(pont, "reseau_parasite", "reseau_bois")
        bois = {t: sum(g["values"]) for t, g in pont.champ("reseau_bois").items()}
        if len(bois) < 2:
            raise Absent("banc `souches` : une seule tuile, souches indiscernables")
        occupee, libre = max(bois, key=bois.get), min(bois, key=bois.get)
        for _ in range(104):
            pont.semaine()
        fin = {t: sum(g["values"]) for t, g in pont.champ("reseau_parasite").items()}
        return {"occupee": fin[occupee], "libre": fin[libre]}


def arbres(graine):
    with Pont(moteur) as pont:
        ouvrir(pont, "souches_arbres", graine)
        exiger_champs(pont, "reseau_parasite")
        pieds = sorted(vivantes(pont.snapshot(), "Pommier"), key=lambda p: p["reserves"])
        if len(pieds) != 4:
            raise Absent(f"banc `souches_arbres` : {len(pieds)} pommiers au lieu de 4")
        paires = {}
        for nom, deux in (("affaibli", pieds[:2]), ("sain", pieds[2:])):
            sans, avec = sorted(deux, key=lambda p: sous(pont, "reseau_parasite", p))
            paires[nom] = [(p["tile"], p["x_cm"], p["y_cm"]) for p in (sans, avec)]
        for _ in range(26):
            snap = pont.semaine()
        fin = {(p["tile"], p["x_cm"], p["y_cm"]): p["reserves"] for p in vivantes(snap, "Pommier")}
        return {n: [fin.get(k, 0.0) for k in deux] for n, deux in paires.items()}


def rotation(graine):
    """An 1 de moutarde ou de blé ; an 2, le plantain sur les deux carrés."""
    with Pont(moteur) as pont:
        ouvrir(pont, "moutarde_ble", graine, vigueur_infinie=True)
        exiger_champs(pont, "reseau_racines")
        ouverture = pont.snapshot()
        carres = {n: sorted({parcelle(p) for p in vivantes(ouverture, n)}) for n in ("Moutarde", "Blé")}
        if not all(carres.values()):
            raise Absent("banc `moutarde_ble` : un carré est vide à l'ouverture")
        res = {n: {"sucres": 0.0, "pourpres": 0} for n in carres}
        for s in range(1, 79):
            snap = pont.semaine()
            if s == 52:
                for t in sorted({t for carre in carres.values() for t, _, _ in carre}):
                    for r, c in SEMIS:
                        geste(pont, "planter", {"tile": t, "x_cm": c * 50 + 25,
                                                "y_cm": r * 50 + 25}, species="plantain")
            if s == 56:
                for n, carre in carres.items():
                    res[n]["reseau"] = au_carre(pont, "reseau_racines", carre)
            if snap["year"] == ouverture["year"] + 1 and 4 <= snap["week_in_year"] <= 26:
                for n, carre in carres.items():
                    ps = [p for p in vivantes(snap) if p["name"].startswith("Plantain")
                          and parcelle(p) in carre]
                    exiger_cle(ps, "bilan")
                    res[n]["sucres"] += sum(p["bilan"] for p in ps)
                    res[n]["pourpres"] += sum("pourpre" in signes(p) for p in ps)
        return res


def couvert(graine):
    with Pont(moteur) as pont:
        ouvrir(pont, "moutarde_ble_couvert", graine)
        exiger_champs(pont, "n_milieu", "n_fond")
        snap, carre = pont.snapshot(), []
        while snap["week_in_year"] < 52:
            snap = pont.semaine()
            # Le couvert lève après le semis : son carré est pris à son plus grand.
            carre = max(carre, sorted({parcelle(p) for p in vivantes(snap, "Moutarde")}), key=len)
        if not carre:
            raise Absent("banc `moutarde_ble_couvert` : aucune moutarde levée")
        milieu = pont.champ("n_milieu")
        nue = [(t, i // g["cols"], i % g["cols"]) for t, g in milieu.items()
               for i in range(len(g["values"]))]
        nue = [q for q in nue if q not in set(carre)]
        return [au_carre(pont, "n_milieu", carre), au_carre(pont, "n_milieu", nue)]


# ── Lecture ────────────────────────────────────────────────────────────────
def ex24():
    fin = par_graine(lambda g: garder(moteur, "souches", souches, g))
    rendre("EX-24", verdict(all(p["libre"] and p["occupee"] <= 0.5 * p["libre"]
                                for p in fin.values())),
           "parasite sur la souche occupée / libre : " + ", ".join(
               f"{g} → {p['occupee']:.2f}/{p['libre']:.2f}" for g, p in fin.items()), GRAINES)


def ex45():
    fin = par_graine(lambda g: garder(moteur, "arbres", arbres, g))
    perte = {g: (1 - p["affaibli"][1] / p["affaibli"][0], abs(p["sain"][1] - p["sain"][0]))
             for g, p in fin.items()}
    rendre("EX-45", verdict(all(a >= 0.05 and s < 0.001 for a, s in perte.values())),
           "affaibli : réserves en moins avec le parasite ; sain : écart : " + ", ".join(
               f"{g} → {a:.1%} ; {s:.4f}" for g, (a, s) in perte.items()), GRAINES)


def ex28_29():
    parties = par_graine(lambda g: garder(moteur, "rotation", rotation, g))
    reseau = {g: (p["Moutarde"]["reseau"], p["Blé"]["reseau"]) for g, p in parties.items()}
    rendre("EX-28", verdict(all(b > 0 and m <= b / 2 for m, b in reseau.values())),
           "réseau après moutarde / après blé : " + ", ".join(
               f"{g} → {m:.2f}/{b:.2f}" for g, (m, b) in reseau.items()), GRAINES)
    # Les sucres ne jugent pas : ils sont donnés pour information (DEC-64).
    sucres = {g: (p["Moutarde"]["sucres"], p["Blé"]["sucres"]) for g, p in parties.items()}
    pourpres = {g: (p["Moutarde"]["pourpres"], p["Blé"]["pourpres"]) for g, p in parties.items()}
    rendre("EX-29", verdict(all(m - b >= 100 for m, b in pourpres.values())),
           "plantains × semaines pourpres après moutarde / après blé : " + ", ".join(
               f"{g} → {m}/{b}, soit {m - b:+d} (sucres, pour information : "
               f"{sucres[g][0]:.1f}/{sucres[g][1]:.1f})" for g, (m, b) in pourpres.items()), GRAINES)


def ex30():
    n = par_graine(lambda g: garder(moteur, "couvert", couvert, g))
    rendre("EX-30", verdict(all(m <= 0.8 * nue for m, nue in n.values())),
           "azote du milieu fin d'hiver, sous moutarde / terre nue : " + ", ".join(
               f"{g} → {m:.3f}/{nue:.3f}" for g, (m, nue) in n.items()), GRAINES)


for exs, juge in ((("EX-24",), ex24), (("EX-45",), ex45), (("EX-28", "EX-29"), ex28_29),
                  (("EX-30",), ex30)):
    juger(exs, GRAINES, juge)
