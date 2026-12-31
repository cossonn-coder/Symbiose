"""EX-21, 23, 25 et 27 : bêcher la moitié d'une tuile, passer la grelinette ailleurs.

`full` s'ouvre fin mai : on attend mars (43 semaines), on bêche toute la moitié gauche d'une
tuile, puis on suit 40 semaines, donc le premier automne. Une partie jumelle sans geste dit où
les champignons de l'humus seraient sortis : la tuile bêchée pour EX-23 est celle où il y en a
des deux côtés. Si aucune tuile n'en a à gauche et à droite, on coupe dans l'autre sens
(graine 7 : tous à gauche, la moitié intacte ne dirait rien). Pour EX-25, c'est celle où le
réseau des racines est le plus fort en mars. EX-21 se lit à l'ouverture (0 semaine).
"""
from client_pont import Pont
from commun import (AUTOMNE, GRAINES, MARS, Absent, commander, exiger_champs, garder, geste,
                    juger, moyenne, par_graine, verdict)
from verdict import moteur_vise, rendre

ATTENTE, SUITE = 43, 40
COUPES = {"gauche": lambda r, c, R, C: c < C // 2, "haut": lambda r, c, R, C: r < R // 2}
PROFONDS = ("eau_milieu", "eau_fond", "n_milieu", "n_fond")
moteur = moteur_vise()


def champ_reseau(pont):
    return "reseau_racines" if "reseau_racines" in pont.champs() else "mycelium"


def humus(snapshot):
    """{tuile: [(rang, colonne)]} des champignons de l'humus visibles cette semaine."""
    return {t: [(c[0], c[1]) for c in cs if c[5] == "h" or "humus" in str(c[8:])]
            for t, cs in snapshot["carpophores"].items()}


def moitie(grille):
    """Indices de la moitié gauche, rangés par distance au bord intact (rang 1 = au bord)."""
    C, m = grille["cols"], grille["cols"] // 2
    return [[r * C + c for r in range(grille["rows"])] for c in range(m - 1, -1, -1)]


def partie(graine, tuile_humus, coupe="gauche"):
    """`tuile_humus` None = la partie jumelle, sans aucun geste au sol. `coupe` = la moitié
    bêchée de la tuile d'EX-23 ; la tuile d'EX-25 est toujours bêchée à gauche."""
    with Pont(moteur) as pont:
        pont.init("full", graine, vigueur_infinie=True)
        commander(pont, "grelinette")          # les deux jumelles commandent : même départ
        for _ in range(ATTENTE - 1):
            snap = pont.semaine()
        assert snap["week_in_year"] == MARS, snap["week_in_year"]
        nom = champ_reseau(pont)
        avant = pont.champ(nom)
        res = {"champ": nom, "sorties": [], "rangs": [], "tuile_humus": tuile_humus}
        if tuile_humus is not None:
            force = {t: moyenne(v for rang in moitie(g) for v in (g["values"][i] for i in rang))
                     for t, g in avant.items()}
            res["tuile_reseau"] = t0 = max(force, key=force.get)
            res["force"] = force[t0]
            for t in sorted({t0, tuile_humus} - {""}):
                R, C = avant[t]["rows"], avant[t]["cols"]
                for i in range(R * C):
                    r, c = divmod(i, C)
                    if t == t0 and COUPES["gauche"](r, c, R, C) \
                            or t == tuile_humus and COUPES[coupe](r, c, R, C):
                        geste(pont, "becher", {"tile": t, "r": r, "c": c}, "beche")
            apres = pont.champ(nom)
            res["juste_apres"] = max(apres[t0]["values"][i]
                                     for rang in moitie(apres[t0]) for i in rang)
            # La grelinette, sur une autre tuile, là où le réseau est le plus fort.
            v, t, i = max((v, t, i) for t, g in apres.items() if t not in (t0, tuile_humus)
                          for i, v in enumerate(g["values"]))
            geste(pont, "grelinette", {"tile": t, "r": i // apres[t]["cols"],
                                       "c": i % apres[t]["cols"]}, "grelinette")
            res["grelinette"] = [v, pont.champ(nom)[t]["values"][i]]
        for _ in range(SUITE):
            snap = pont.semaine()
            if snap["week_in_year"] in AUTOMNE:
                res["sorties"].append(humus(snap))
            if tuile_humus is not None:
                g = pont.champ(nom)[t0]
                gauche = moitie(g)
                intact = set(range(len(g["values"]))) - {i for rang in gauche for i in rang}
                res["rangs"].append([moyenne(g["values"][i] for i in rang) for rang in gauche[:3]]
                                    + [moyenne(g["values"][i] for i in intact)])
        res["taille"] = {t: (g["rows"], g["cols"]) for t, g in avant.items()}
        return res


def jumelles(graine):
    temoin = partie(graine, None)
    # Champignons de chaque moitié, sans geste : une tuile qui n'en a que d'un côté ne
    # départagerait rien (l'exigence en veut au moins un du côté intact).
    for coupe, dedans in COUPES.items():
        moities = {t: [sum(dedans(r, c, R, C) == beche
                           for s in temoin["sorties"] for r, c in s[t])
                       for beche in (True, False)] for t, (R, C) in temoin["taille"].items()}
        tuile = max(moities, key=lambda t: (min(moities[t]), moities[t][0]))
        if min(moities[tuile]):
            break
    return {"sans_beche": moities[tuile], "coupe": coupe,
            "beche": partie(graine, tuile if moities[tuile][0] else "", coupe)}


# ── Lecture ────────────────────────────────────────────────────────────────
def ex21():
    graines, ecarts = (42, 7), {}
    for g in graines:
        with Pont(moteur) as pont:
            pont.init("full", g, vigueur_infinie=True)
            exiger_champs(pont, *PROFONDS)
            avant = {c: pont.champ(c)["O"] for c in PROFONDS}
            geste(pont, "becher", {"tile": "O", "r": 3, "c": 3}, "beche")
            i = 3 * avant["n_fond"]["cols"] + 3
            ecarts[g] = max(abs(pont.champ(c)["O"]["values"][i] - avant[c]["values"][i])
                            for c in PROFONDS)
    rendre("EX-21", verdict(max(ecarts.values()) < 0.001), "plus grand écart : " + ", ".join(
        f"{g} → {e:.4f}" for g, e in ecarts.items()), graines)


juger(("EX-21",), (42, 7), ex21)
parties = par_graine(lambda g: garder(moteur, "beche", jumelles, g))
champ = parties[42]["beche"]["champ"]
aujourdhui = "" if champ == "reseau_racines" else \
    "champ absent du pont : reseau_racines ; aujourd'hui, sur `mycelium` : "


def ex23():
    mesures, tenu = [], True
    for g, p in parties.items():
        t = p["beche"]["tuile_humus"]
        if not t:
            tenu = False
            mesures.append(f"{g} → aucun champignon de l'humus à l'automne, même sans bêcher")
            continue
        R, C = p["beche"]["taille"][t]
        cotes = [COUPES[p["coupe"]](r, c, R, C) for s in p["beche"]["sorties"] for r, c in s[t]]
        beches, intacts = sum(cotes), len(cotes) - sum(cotes)
        tenu &= beches == 0 and intacts > 0
        mesures.append(f"{g} {t} {p['coupe']} → {beches} sur la moitié bêchée "
                       f"({p['sans_beche'][0]} sans "
                       f"bêcher), {intacts} sur l'intacte ({p['sans_beche'][1]})")
    rendre("EX-23", verdict(tenu), "champignons-semaines d'automne : " + " ; ".join(mesures),
           GRAINES)


def ex25():
    mesures, tenu = [], True
    for g, p in parties.items():
        p = p["beche"]
        retour = [next((s for s, r in enumerate(p["rangs"], 1) if r[k] >= 0.5 * r[3]), None)
                  for k in (0, 2)]
        tenu &= p["juste_apres"] < 0.1 and retour[0] is not None and 12 <= retour[0] <= 36 \
            and (retour[1] is None or retour[0] < retour[1])
        mesures.append(f"{g} {p['tuile_reseau']} → {p['force']:.2f} avant, au plus "
                       f"{p['juste_apres']:.2f} juste après, retour à la moitié du côté intact : "
                       f"rang 1 semaine {retour[0]}, rang 3 semaine {retour[1]}")
    if aujourdhui:
        raise Absent(aujourdhui + " ; ".join(mesures))
    rendre("EX-25", verdict(tenu), " ; ".join(mesures), GRAINES)


def ex27():
    """L'exigence nomme elle-même le champ à lire tant que `reseau_racines` manque : `mycelium`."""
    baisses = {g: 1 - parties[g]["beche"]["grelinette"][1] / parties[g]["beche"]["grelinette"][0]
               for g in (42, 7)}
    rendre("EX-27", verdict(max(baisses.values()) < 0.05), f"baisse de `{champ}` : " + ", ".join(
        f"{g} → {b:.1%} (de {parties[g]['beche']['grelinette'][0]:.2f})"
        for g, b in baisses.items()), (42, 7))


juger(("EX-23",), GRAINES, ex23)
juger(("EX-25",), GRAINES, ex25)
juger(("EX-27",), (42, 7), ex27)
