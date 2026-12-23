"""EX-19, 20 et 22 : trois bancs de plantains, un par propriété des racines.

- `lignees_racines` : deux lignées, séparées par leur gène `profondeur_racines` ; on joue un été
  sec (sable) puis un été arrosé, mêmes graines ;
- `phosphore` : la terre pauvre et la terre riche se reconnaissent au champ `p` à l'ouverture ;
- `arrosages` : deux carrés sans pluie. L'un reçoit un arrosage chaque semaine, l'autre quatre
  d'un coup toutes les quatre semaines : la même eau. SUPPOSÉ : c'est le test qui arrose.
"""
from client_pont import Pont
from commun import (GRAINES, Absent, exiger_cle, garder, geste, juger, moyenne, ouvrir,
                    par_graine, signes, sous, temps, temps_tenu, verdict, vivantes)
from verdict import moteur_vise, rendre

moteur = moteur_vise()


def plantains(snapshot):
    return [p for p in vivantes(snapshot) if p["name"].startswith("Plantain")]


def cle(p):
    return f"{p['tile']}|{p['x_cm']}|{p['y_cm']}"


def lignees(graine, ciel):
    with Pont(moteur) as pont:
        monde = ouvrir(pont, "lignees_racines", graine)["world"]
        debut = pont.snapshot()["week"]
        # Le printemps est laissé au climat ; seul l'été (semaines 14 à 26) est imposé.
        ouvrir(pont, "lignees_racines", graine, temps_impose=temps(**{ciel: range(14, 27)}))
        sable = {t["id"] for t in monde["tiles"] if t["soil"] == "sable"}
        depart = [p for p in plantains(pont.snapshot()) if ciel == "pluie" or p["tile"] in sable]
        if not any("profondeur_racines" in p.get("genes", {}) for p in depart):
            raise Absent("gène absent du pont : profondeur_racines")
        genes = {cle(p): p["genes"]["profondeur_racines"] for p in depart}
        milieu = (min(genes.values()) + max(genes.values())) / 2
        sucres = dict.fromkeys(genes, 0.0)
        for s in range(26):
            snap = pont.semaine()
            if snap["week_in_year"] in range(14, 27):
                temps_tenu(snap, ciel)
                exiger_cle(plantains(snap), "bilan")
                for p in plantains(snap):
                    if cle(p) in sucres:
                        sucres[cle(p)] += p["bilan"]
        reste = {cle(p) for p in plantains(snap)}
        return {n: {"sucres": sum(v for k, v in sucres.items() if (genes[k] > milieu) == profonde),
                    "vivantes": sum(k in reste for k in genes if (genes[k] > milieu) == profonde)}
                for n, profonde in (("profonde", True), ("courte", False))} | {"debut": debut}


def phosphore(graine):
    with Pont(moteur) as pont:
        ouvrir(pont, "phosphore", graine)
        snap = pont.snapshot()
        p_sol = {cle(p): sous(pont, "p", p) for p in plantains(snap)}
        if not p_sol:
            raise Absent("banc `phosphore` : aucun plantain à l'ouverture")
        milieu = (min(p_sol.values()) + max(p_sol.values())) / 2
        suite = []
        while snap["week_in_year"] < 20:
            snap = pont.semaine()
            suite.append([snap["week_in_year"]] + [
                [sum("pourpre" in signes(p) for p in ps), len(ps)] for ps in (
                    [p for p in plantains(snap) if (p_sol.get(cle(p), -1) > milieu) == riche
                     and cle(p) in p_sol] for riche in (True, False))])
        return {"suite": suite, "connu": "pourpre" in pont.envoyer("legende")["signes"]}


def arrosages(graine):
    with Pont(moteur) as pont:
        ouvrir(pont, "arrosages", graine)
        debut = pont.snapshot()["week"]
        ouvrir(pont, "arrosages", graine, vigueur_infinie=True,
               temps_impose=temps(sec=range(debut + 1, debut + 21)))
        snap = pont.snapshot()
        exiger_cle(plantains(snap), "racines_etages")
        places = sorted((p["tile"], p["x_cm"], p["y_cm"]) for p in plantains(snap))
        rare, frequent = places[:len(places) // 2], places[len(places) // 2:]
        for s in range(20):
            for carre, fois in ((rare, 0 if s % 4 else 4), (frequent, 1)):
                for t, x, y in carre * fois:
                    geste(pont, "arroser", {"tile": t, "x_cm": x, "y_cm": y})
            snap = pont.semaine()
            temps_tenu(snap, "sec")
        fond = {(p["tile"], p["x_cm"], p["y_cm"]): sum(p["racines_etages"][1:])
                for p in plantains(snap)}
        return [moyenne(fond[k] for k in carre if k in fond) for carre in (rare, frequent)]


# ── Lecture ────────────────────────────────────────────────────────────────
def ex19():
    sec = par_graine(lambda g: garder(moteur, "lignees", lignees, g, "sec"))
    eau = par_graine(lambda g: garder(moteur, "lignees", lignees, g, "pluie"))
    tenu, mesures = True, []
    for g in GRAINES:
        p, c = sec[g]["profonde"], sec[g]["courte"]
        gain = eau[g]["courte"]["sucres"] / eau[g]["profonde"]["sucres"] - 1
        tenu &= p["vivantes"] >= c["vivantes"] and p["sucres"] > c["sucres"] and gain >= 0.05
        mesures.append(f"{g} → sec : {p['vivantes']} contre {c['vivantes']} vivantes, sucres "
                       f"{p['sucres']:.2f} contre {c['sucres']:.2f} ; arrosé : courte {gain:+.1%}")
    rendre("EX-19", verdict(tenu), " ; ".join(mesures), GRAINES)


def ex20():
    parties = par_graine(lambda g: garder(moteur, "phosphore", phosphore, g))
    if not all(p["connu"] for p in parties.values()):
        raise Absent("signe absent du pont : pourpre")
    tenu, mesures = True, []
    for g, p in parties.items():
        tot = any(riche[0] for w, riche, _ in p["suite"] if w < 8)
        fin_riche, fin_pauvre = p["suite"][-1][1:]
        tenu &= tot and not fin_riche[0] and fin_pauvre[0] > 0
        mesures.append(f"{g} → riche : {'pourpre' if tot else 'jamais pourpre'} avant la semaine "
                       f"8, {fin_riche[0]} sur {fin_riche[1]} en semaine 20 ; pauvre : "
                       f"{fin_pauvre[0]} sur {fin_pauvre[1]} en semaine 20")
    rendre("EX-20", verdict(tenu), " ; ".join(mesures), GRAINES)


def ex22():
    parts = par_graine(lambda g: garder(moteur, "arrosages", arrosages, g))
    rendre("EX-22", verdict(all(a >= 1.05 * b for a, b in parts.values())),
           "racines au milieu et au fond, arrosage rare / fréquent : " + ", ".join(
               f"{g} → {a:.0%}/{b:.0%}" for g, (a, b) in parts.items()), GRAINES)


for ex, juge in (("EX-19", ex19), ("EX-20", ex20), ("EX-22", ex22)):
    juger((ex,), GRAINES, juge)
