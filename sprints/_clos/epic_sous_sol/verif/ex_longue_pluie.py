"""EX-49 et EX-50 : l'argile sous une très longue pluie, et ce que drainer y change.

EX-49 : pluie imposée des semaines 11 à 26, signe `asphyxie` relevé en semaine 26.
EX-50 : pluie des semaines 11 à 16, puis beau temps. En semaine 16, on draine la parcelle d'argile
la plus gorgée parmi celles sans flaque ; une partie jumelle ne la draine pas. Tant que le genre
`beau` manque au pont, la suite garde la météo du jeu, la même dans les deux parties : seul le
premier seuil (juste après le geste) peut alors faire échouer l'exigence, jamais la faire passer.
"""
from client_pont import Pont
from commun import GRAINES, Absent, exiger_champs, garder, geste, juger, par_graine, temps, verdict
from commun_air import etouffees, mares, ouvrir_sous, part, semaine_sous
from verdict import moteur_vise, rendre

LONGUE, COURTE, BEAU = range(11, 27), range(11, 17), (17, 18)
GORGEE = 1.05
moteur = moteur_vise()


def pluie(graine):
    plan = temps(pluie=LONGUE)
    with Pont(moteur) as pont:
        tuiles = ouvrir_sous(pont, graine, plan)
        noyees, suite = mares(pont.snapshot()), []
        for _ in LONGUE:
            snap = semaine_sous(pont, plan)
            suite.append({terre: etouffees(snap, [t["id"] for t in tuiles if t["soil"] == terre
                                                  and t["id"] not in noyees])
                          for terre in ("argile", "sable")})
        return {"semaine": snap["week_in_year"], "suite": suite}


def drainage(graine, draine, beau):
    plan = temps(pluie=COURTE, **({"beau": BEAU} if beau else {}))
    with Pont(moteur) as pont:
        tuiles = ouvrir_sous(pont, graine, plan, vigueur_infinie=True)
        exiger_champs(pont, "eau_haut")
        noyees = mares(pont.snapshot())
        for _ in COURTE:
            snap = semaine_sous(pont, plan)
        eau, gorgees = pont.champ("eau_haut"), []
        for t in tuiles:
            if t["soil"] == "argile" and t["id"] not in noyees:
                flaques = {(f[0], f[1]) for f in snap["eau_surface"][t["id"]]}
                gorgees += [(v, t["id"], *divmod(i, t["cols"]))
                            for i, v in enumerate(eau[t["id"]]["values"])
                            if v > GORGEE and divmod(i, t["cols"]) not in flaques]
        if not gorgees:
            raise Absent(f"graine {graine} : aucune parcelle d'argile au-dessus de {GORGEE} sans "
                         "flaque après six semaines de pluie")
        avant, tuile, r, c = max(gorgees)

        def ici():
            g = pont.champ("eau_haut")[tuile]
            return g["values"][r * g["cols"] + c]
        if draine:
            geste(pont, "drainer", {"tile": tuile, "r": r, "c": c}, "beche")
        juste_apres = ici()
        semaine_sous(pont, plan)
        return {"parcelle": [tuile, r, c], "avant": avant, "juste_apres": juste_apres,
                "semaine_apres": ici()}


# ── Lecture ────────────────────────────────────────────────────────────────
def ex49():
    parties = par_graine(lambda g: garder(moteur, "longue_pluie", pluie, g))
    fin = {g: p["suite"][-1] for g, p in parties.items()}
    if any(p["semaine"] != LONGUE[-1] for p in parties.values()):
        raise Absent("la partie ne finit pas en semaine 26")
    # Sur le sable, une plante au plus ; un sable sans plante ne prouve rien.
    tenu = all(part(f["argile"]) >= 0.1 and f["sable"][1] and f["sable"][0] <= 1
               for f in fin.values())
    rendre("EX-49", verdict(tenu), "plantes qui étouffent en semaine 26 : " + " ; ".join(
        f"{g} → " + ", ".join(f"{t} {part(c):.0%} ({c[0]} sur {c[1]})" for t, c in f.items())
        for g, f in fin.items()), GRAINES)


def ex50():
    deux = (42, 7)

    def les_deux(beau):
        return {d: par_graine(lambda g: garder(moteur, "drainage", drainage, g, d, beau), deux)
                for d in (True, False)}
    try:
        parties, beau = les_deux(True), True
    except Absent as a:
        if "genre de temps" not in str(a):
            raise
        parties, beau = les_deux(False), False
    mesures, aere, plus_basse = [], True, True
    for g in deux:
        avec, sans = parties[True][g], parties[False][g]
        if avec["parcelle"] != sans["parcelle"]:
            raise Absent(f"graine {g} : les deux parties diffèrent avant le geste")
        aere &= 0.9 <= avec["juste_apres"] <= 1
        plus_basse &= round(sans["semaine_apres"] - avec["semaine_apres"], 4) >= 0.05
        mesures.append(f"{g} → {avec['avant']:.3f} avant, {avec['juste_apres']:.3f} juste après ; "
                       f"une semaine plus tard {avec['semaine_apres']:.3f}, contre "
                       f"{sans['semaine_apres']:.3f} sans drainer")
    mesure = " ; ".join(mesures) + ("" if beau else " ; genre `beau` absent du pont, météo du jeu")
    if aere and not beau:
        raise Absent(mesure)
    rendre("EX-50", verdict(aere and plus_basse), mesure, deux)


juger(("EX-49",), GRAINES, ex49)
juger(("EX-50",), (42, 7), ex50)
