"""EX-9, 10, 11 et 12 : un été sans pluie de la semaine 12 à la semaine 24, puis deux semaines
de pluie. Une partie jumelle reçoit en plus un arrosoir en semaine 20, en pleine sécheresse :
le reste du sec ne la regarde pas, elle ne sert qu'à EX-12.
"""
from client_pont import Pont
from commun import (ARBRES, GRAINES, LIGNEUSES, exiger_champs, garder, geste, juger, moyenne,
                    par_graine, signes, temps, temps_tenu, verdict)
from verdict import moteur_vise, rendre

SEC, PLUIE, ARROSAGE = range(12, 25), (25, 26), 20
ETAGES = ("eau_haut", "eau_milieu", "eau_fond")
VISEE = {"tile": "O", "x_cm": 175, "y_cm": 175}      # parcelle 3, 3
COURTES = {"Achillée millefeuille", "Fraisier", "Pissenlit", "Violette odorante", "Menthe", "Thym"}
moteur = moteur_vise()


def jouer(graine, arrose):
    with Pont(moteur) as pont:
        pont.init("full", graine, vigueur_infinie=True, temps_impose=temps(sec=SEC, pluie=PLUIE))
        snap = pont.snapshot()
        mares = [t for t, flaques in snap["eau_surface"].items() if flaques]
        semaines, juste_apres = [], None
        while snap["week"] < PLUIE[-1]:
            snap = pont.semaine()
            if snap["week"] in SEC:
                temps_tenu(snap, "sec")
            elif snap["week"] in PLUIE:
                temps_tenu(snap, "pluie")
            if snap["week"] == SEC[0]:
                exiger_champs(pont, *ETAGES)
            if snap["week"] < SEC[0]:
                continue
            eau = {e: pont.champ(e) for e in ETAGES}
            i = 3 * eau["eau_haut"]["O"]["cols"] + 3
            if arrose and snap["week"] == ARROSAGE:
                geste(pont, "arroser", VISEE, "arrosoir")
                juste_apres = pont.champ("eau_haut")["O"]["values"][i]
            semaines.append({
                "semaine": snap["week"], "visee": [eau[e]["O"]["values"][i] for e in ETAGES],
                "eau": [moyenne(v for t, g in eau[e].items() if t not in mares
                                for v in g["values"]) for e in ETAGES],
                "pieds": {f"{p['name']}|{p['tile']}|{p['x_cm']}|{p['y_cm']}":
                          "secheresse" in signes(p) for p in snap["plants"] if not p["dead"]}})
        return {"semaines": semaines, "juste_apres": juste_apres}


# ── Lecture ────────────────────────────────────────────────────────────────
def premiere(semaines, condition):
    return next((s["semaine"] for s in semaines if condition(s)), 99)


def dit(semaine):
    return "jamais" if semaine == 99 else f"semaine {semaine}"


def tout():
    parties = par_graine(lambda g: garder(moteur, "sec", jouer, g, False))
    sec = {g: [s for s in p["semaines"] if s["semaine"] in SEC] for g, p in parties.items()}

    mesures, tenu = [], True
    for g, semaines in sec.items():
        haut = premiere(semaines, lambda s: s["eau"][0] < 0.3)
        milieu = premiere(semaines, lambda s: s["eau"][1] < 0.6)
        fond = semaines[-1]["eau"][2]
        tenu &= haut < milieu and fond > 0.7
        mesures.append(f"{g} → haut sous 0,3 {dit(haut)}, milieu sous 0,6 {dit(milieu)}, "
                       f"fond {fond:.2f} à la fin du sec")
    rendre("EX-9", verdict(tenu), " ; ".join(mesures), GRAINES)

    mesures, tenu = [], True
    for g, semaines in sec.items():
        debut = {}
        for groupe, noms in (("courtes", COURTES), ("arbres", ARBRES), ("consoude", {"Consoude"})):
            pieds = [p for p in semaines[0]["pieds"] if p.split("|")[0] in noms]
            # Une plante morte pendant le sec compte comme flétrie.
            debut[groupe] = premiere(semaines, lambda s: pieds and 2 * sum(
                s["pieds"].get(p, True) for p in pieds) >= len(pieds))
        tenu &= debut["courtes"] + 2 <= debut["arbres"] <= debut["consoude"]   # 99 = jamais
        mesures.append(f"{g} → " + ", ".join(f"{k} {dit(v)}" for k, v in debut.items()))
    rendre("EX-10", verdict(tenu), "moitié du groupe flétrie : " + " ; ".join(mesures), GRAINES)

    parts = {}
    for g, p in parties.items():
        fin_sec, apres = p["semaines"][-1 - len(PLUIE)]["pieds"], p["semaines"][-1]["pieds"]
        suivis = [k for k, fletrie in fin_sec.items()
                  if fletrie and k.split("|")[0] not in LIGNEUSES and k in apres]
        parts[g] = (sum(not apres[k] for k in suivis), len(suivis))
    rendre("EX-11", verdict(all(n and r / n >= 0.8 for r, n in parts.values())),
           "herbacées redressées : " + ", ".join(f"{g} → {r} sur {n}"
                                                 for g, (r, n) in parts.items()), GRAINES)

    deux = (42, 7)
    arrosees = par_graine(lambda g: garder(moteur, "sec", jouer, g, True), deux)
    mesures, tenu = [], True
    for g in deux:
        n = ARROSAGE + 1 - SEC[0]
        avec, sans = (p["semaines"][n]["visee"][1] for p in (arrosees[g], parties[g]))
        haut = arrosees[g]["juste_apres"]
        tenu &= haut >= 0.9 and avec > sans
        mesures.append(f"{g} → haut {haut:.2f} juste après ; milieu une semaine après "
                       f"{avec:.3f}, contre {sans:.3f} sans arroser")
    rendre("EX-12", verdict(tenu), " ; ".join(mesures), deux)


juger(("EX-9", "EX-10", "EX-11", "EX-12"), GRAINES, tout)
