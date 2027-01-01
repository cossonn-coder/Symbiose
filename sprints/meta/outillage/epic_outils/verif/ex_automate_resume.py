"""EX-34 : résumer le vieux journal de l'automate ne change aucun total (DEC-31).

Une seule partie par graine, comparée à elle-même. Chaque semaine on note ce que l'automate MONTRE
(`automate.trace`) et ce que son rapport DIT. D'une semaine à l'autre, le rapport doit monter
exactement de ce qui a été montré ; un résumé qui perd ou compte deux fois se voit la semaine où il
passe. Limite : `trace` garde 60 lignes ; une semaine à 60 lignes ou plus est coupée, et le rapport
doit alors monter d'au moins ce qu'on a vu, et de pas plus de lignes que la semaine la plus chargée
des trois premières années (rien n'est encore résumé : la longueur du journal les compte toutes).

Tant que le pont ne sert pas de rapport, on prouve que rien n'est résumé : le journal
(`perf_report`) grandit, chaque semaine, des lignes montrées.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from client_pont import Pont, PontErreur
from commun import juger, memo
from verdict import graines_visees, moteur_vise

MOTEUR = moteur_vise()
GRAINES = graines_visees(42, 7)
SEMAINES, COUPE, TROIS_ANS = 260, 60, 156
# Récoltes et tailles : des gestes qu'on voit aussi les semaines creuses, donc entières.
OBJECTIFS = (("arroser", 100000, "basilic"), ("recolter", 1000, "ble"),
             ("recolter", 100000, "thym"), ("recolter", 100000, "menthe"),
             ("recolter", 100000, "pissenlit"), ("tailler", 100000, "pommier"))


def lire_rapport(p):
    """Le rapport, ou None si ce pont ne le sert pas."""
    try:
        r = p.envoyer("automate", op="rapport")
    except PontErreur as e:
        if "inconnu" not in str(e):
            raise
        return None
    return {"impasses": r["impasses"], "objectifs": r["objectifs"]}


def partie(g):
    """Une ligne par semaine : ce qui a été montré, ce que le rapport dit, la longueur du journal."""
    semaines = []
    with Pont(MOTEUR) as p:
        p.init("full", g)
        p.envoyer("automate", op="on")
        for geste, quantite, cible in OBJECTIFS:
            p.envoyer("automate", op="objectif", geste=geste, quantite=quantite, cible=cible)
        servi = lire_rapport(p) is not None
        for _ in range(SEMAINES):
            s = p.semaine()
            neuves = [t for t in s["automate"]["trace"] if t["semaine"] == s["week"]]
            listes = p.envoyer("perf_report", sans_chronique=True)["memoire"]["listes"]
            semaines.append({
                "week": s["week"], "lignes": len(neuves), "journal": listes["automate_journal"],
                "impasses": Counter(f"{t['cause']}, {t['facteur_limitant']}, {t['tile_id']}"
                                    for t in neuves if t["categorie"] == "impasse"),
                "gestes": Counter(t["objectif_id"] for t in neuves
                                  if t["categorie"] == "geste" and t["objectif_id"]),
                "rapport": lire_rapport(p) if servi else None})
    return semaines


def nombre(x):
    """Un nombre, une liste de gestes, ou des nombres par semaine ou par an."""
    if isinstance(x, dict):
        return sum(v for v in x.values() if isinstance(v, (int, float)))
    return len(x) if isinstance(x, list) else int(x or 0)


def dit(rapport):
    """(impasses, gestes par objectif) selon le rapport, au format de ce qui est montré."""
    impasses = Counter()
    for i in rapport["impasses"]:
        impasses[f"{i['cause']}, {i['facteur']}, {i['tuile']}"] += i["nombre"]
    return impasses, {k: nombre(o.get("gestes")) + nombre(o.get("resume"))
                      for k, o in rapport["objectifs"].items()}


def ecarts_rapport(semaines):
    """Les semaines où le rapport ne monte pas de ce que la partie a montré."""
    ecarts, avant = [], ({}, {})
    longueurs = [0] + [s["journal"] for s in semaines[:TROIS_ANS]]
    plafond = max(b - a for a, b in zip(longueurs, longueurs[1:]))
    for n, s in enumerate(semaines):
        apres = dit(s["rapport"])
        for quoi, vu, a, b in (("impasse", s["impasses"], avant[0], apres[0]),
                               ("objectif", s["gestes"], avant[1], apres[1])):
            for k in sorted({*vu, *a, *b}):
                monte, attendu = b.get(k, 0) - a.get(k, 0), vu.get(k, 0)
                if monte < attendu or (s["lignes"] < COUPE and monte != attendu):
                    ecarts.append(f"semaine {s['week']}, {quoi} {k} : rapport {monte:+d}, "
                                  f"montré {attendu}")
        monte = sum(sum(b.values()) - sum(a.values()) for a, b in zip(avant, apres))
        if monte > plafond:
            ecarts.append(f"semaine {s['week']} : rapport {monte:+d}, jamais plus de {plafond} "
                          "lignes par semaine")
        # Le détail des trois dernières années doit rester entier.
        recentes = semaines[max(0, n + 1 - TROIS_ANS):n + 1]
        for k, o in s["rapport"]["objectifs"].items():
            garde, vus = nombre(o.get("gestes")), sum(r["gestes"].get(k, 0) for r in recentes)
            if garde < vus:
                ecarts.append(f"semaine {s['week']}, objectif {k} : {garde} gestes détaillés, "
                              f"{vus} montrés en trois ans")
        vus = sum(r["lignes"] for r in recentes)
        if s["journal"] < vus:
            ecarts.append(f"semaine {s['week']} : journal de {s['journal']} lignes, "
                          f"{vus} montrées en trois ans")
        avant = apres
    return ecarts


def ecarts_journal(semaines):
    """Les semaines où le journal ne grandit pas des lignes montrées : il a été raccourci."""
    ecarts, avant = [], 0
    for s in semaines:
        monte = s["journal"] - avant
        if monte < s["lignes"] or (s["lignes"] < COUPE and monte != s["lignes"]):
            ecarts.append(f"semaine {s['week']} : journal {monte:+d}, montré {s['lignes']}")
        avant = s["journal"]
    return ecarts


def essai():
    with ThreadPoolExecutor() as fils:
        parties = dict(zip(GRAINES, fils.map(
            lambda g: memo(MOTEUR, ["resume", g], lambda: partie(g)), GRAINES)))
    servi = all(sem[-1]["rapport"] for sem in parties.values())
    ecarts, details = [], []
    for g, sem in parties.items():
        ecarts += [f"graine {g}, {x}" for x in (ecarts_rapport if servi else ecarts_journal)(sem)]
        gestes = sum(sum(s["gestes"].values()) for s in sem)
        details.append(
            f"graine {g} : {sum(sum(s['impasses'].values()) for s in sem)} impasses et "
            f"{gestes} gestes d'objectif montrés "
            f"[{sum(s['lignes'] >= COUPE for s in sem)} semaines coupées sur {len(sem)}], "
            f"journal {sem[-1]['journal']} lignes")
    mesure = " ; ".join([f"{len(ecarts)} écart(s)" + (f", dont {ecarts[0]}" if ecarts else "")]
                        + details)
    if servi:
        return not ecarts, mesure
    if ecarts:
        return None, f"journal raccourci, mais aucun rapport servi ; {mesure}"
    return True, f"{mesure} ; rapport non servi, journal entier : rien n'est résumé"


if __name__ == "__main__":
    juger("EX-34", GRAINES, "full", "automate en marche, six objectifs", essai)
