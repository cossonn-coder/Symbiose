"""EX-34 : résumer le vieux journal de l'automate ne change aucun total.

Le jeu de départ ne sert ni rapport ni journal entier : seulement, chaque semaine, les 60
dernières lignes (`automate.trace`) et la longueur du journal (`perf_report`). On compte donc ce
qu'il montre ; une semaine à 60 lignes ou plus est coupée, son compte est un minimum.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from client_pont import Pont, PontErreur
from commun import jeu_de_depart, juger, memo
from verdict import graines_visees, moteur_vise

MOTEUR, DEPART = moteur_vise(), jeu_de_depart()
GRAINES = graines_visees(42, 7)
SEMAINES, COUPE = 260, 60
OBJECTIFS = (("arroser", 100000, "basilic"), ("recolter", 1000, "ble"))


def partie(moteur, g):
    with Pont(moteur) as p:
        p.init("full", g)
        p.envoyer("automate", op="on")
        for geste, quantite, cible in OBJECTIFS:
            p.envoyer("automate", op="objectif", geste=geste, quantite=quantite, cible=cible)
        impasses, gestes, coupees = Counter(), Counter(), 0
        for _ in range(SEMAINES):
            s = p.semaine()
            neuves = [t for t in s["automate"]["trace"] if t["semaine"] == s["week"]]
            coupees += len(neuves) >= COUPE
            impasses.update(f"{t['cause']}, {t['facteur_limitant']}, {t['tile_id']}"
                            for t in neuves if t["categorie"] == "impasse")
            gestes.update(t["objectif_id"] for t in neuves
                          if t["categorie"] == "geste" and t["objectif_id"])
        try:
            rapport = p.envoyer("automate", op="rapport")
        except PontErreur as e:
            if "inconnu" not in str(e):
                raise
            rapport = None
        journal = p.envoyer("perf_report", sans_chronique=True)["memoire"]["listes"]["automate_journal"]
        return {"impasses": impasses, "gestes": gestes, "coupees": coupees, "journal": journal,
                "onglet": s["automate"]["objectifs"], "rapport": rapport}


def nombre(x):
    return len(x) if isinstance(x, (list, dict)) else int(x or 0)


def total_objectif(o):
    """Gestes encore détaillés, plus ceux du résumé (un nombre, ou des nombres par semaine)."""
    r = o.get("resume")
    if isinstance(r, dict):
        r = sum(v for v in r.values() if isinstance(v, (int, float)))
    return nombre(o.get("gestes")) + nombre(r)


def comparer(vise, depart):
    """Les écarts entre le rapport du jeu visé et ce qu'une partie a montré semaine par semaine."""
    dit = {f"{i['cause']}, {i['facteur']}, {i['tuile']}": i["nombre"] for i in vise["rapport"]["impasses"]}
    exact = not depart["coupees"]
    ecarts = [f"{k} : rapport {dit.get(k, 0)}, vu {n}" for k, n in depart["impasses"].items()
              if (dit.get(k, 0) != n if exact else dit.get(k, 0) < n)]
    if exact:
        ecarts += [f"{k} : rapport {n}, jamais vu" for k, n in dit.items() if k not in depart["impasses"]]
    for nom, n in depart["gestes"].items():
        t = total_objectif(vise["rapport"]["objectifs"].get(nom, {}))
        if t != n if exact else t < n:
            ecarts.append(f"objectif {nom} : rapport {t}, vu {n}")
    return ecarts


with ThreadPoolExecutor() as fils:
    def parties(moteur, role):
        return dict(zip(GRAINES, fils.map(
            lambda g: memo(moteur, ["resume", role, g], lambda: partie(moteur, g)), GRAINES)))
    with ThreadPoolExecutor(2) as deux:
        VISE, AVANT = deux.map(lambda x: parties(*x), ((MOTEUR, "visé"), (DEPART, "départ")))


def essai():
    ecarts, soi, details = [], [], []
    for g in GRAINES:
        v, a = VISE[g], AVANT[g]
        if v["onglet"] != a["onglet"]:
            ecarts.append(f"graine {g} : avancement des objectifs différent")
        details.append(f"{sum(a['impasses'].values())} impasses vues, {a['coupees']} semaines coupées, "
                       f"journal {v['journal']} lignes contre {a['journal']}")
        if v["rapport"] is None:
            # Sans rapport servi, seul un journal resté entier prouve que rien n'a été résumé.
            if v["journal"] != a["journal"]:
                return None, f"graine {g} : journal raccourci, mais aucun rapport servi ; {details[-1]}"
            if v["impasses"] != a["impasses"] or v["gestes"] != a["gestes"]:
                ecarts.append(f"graine {g} : comptes vus différents")
        else:
            ecarts += [f"graine {g}, {x}" for x in comparer(v, a)]
            soi += comparer(v, v)
    mesure = " ; ".join(details)
    if VISE[GRAINES[0]]["rapport"] is None:
        mesure += " ; rapport non servi, journal entier : rien n'est résumé"
    elif ecarts:
        mesure += f" ; comparé à sa propre partie : {len(soi)} écart(s)"
    return not ecarts, (f"{len(ecarts)} écart(s), dont {ecarts[0]} ; " if ecarts else "") + mesure


juger("EX-34", GRAINES, "full", "automate en marche, deux objectifs", essai)
