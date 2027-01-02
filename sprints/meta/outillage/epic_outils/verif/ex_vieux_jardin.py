"""EX-13 et EX-15 : vingt ans d'automate. Mémoire du serveur, et ce que l'automate a arraché.

Une partie par graine, 1040 semaines ; EX-15 n'en lit que les dix premiers bilans annuels.
"""
import re
from concurrent.futures import ThreadPoolExecutor

from client_pont import Pont
from commun import juger, memo
from verdict import graines_visees, moteur_vise

MOTEUR = moteur_vise()
GRAINES = graines_visees(42, 7, 2026)
# Arbres et arbustes du catalogue, aux noms de la chronique (`brut`).
LIGNEUX = {"aulne", "bouleau", "cerisier", "charme", "chene", "figuier", "framboisier", "frene",
           "hetre", "myrtille", "noisetier", "noyer", "pommier", "sapin", "saule"}


def memoire_mo(pont):
    with open(f"/proc/{pont._serveur.pid}/status") as f:
        return int(re.search(r"VmRSS:\s+(\d+) kB", f.read())[1]) / 1024


def partie(g):
    with Pont(MOTEUR) as p:
        p.init("full", g)
        p.envoyer("automate", op="on")
        releves = []
        for _ in range(1040):
            releves.append((p.semaine()["year"], memoire_mo(p)))
        r = p.envoyer("perf_report")
    return {"memoire": releves, "annees": r["chronique"]["brut"]["annees"],
            "posees": sorted(r["sous_sol"]["brut"]["conditions"]["posees"])}


with ThreadPoolExecutor() as fils:
    PARTIES = dict(zip(GRAINES, fils.map(
        lambda g: memo(MOTEUR, ["vieux", g], lambda: partie(g)), GRAINES)))


def ex13():
    def moyenne(releves, *ans):
        v = [mo for an, mo in releves if an in ans]
        return sum(v) / len(v)
    hausses = [(moyenne(p["memoire"], 19, 20) - moyenne(p["memoire"], 11, 12)) / 8
               for p in PARTIES.values()]
    return max(hausses) <= 1.5, (", ".join(f"{h:.2f}" for h in hausses)
                                 + " Mo par an [n=1 partie par graine], seuil 1,5")


def ex15():
    arbres, jeunes, herbes, noms = [], [], [], {}
    for p in PARTIES.values():
        a = j = h = 0
        for an in (x for x in p["annees"] if x["an"] <= 10):
            jeunes_morts = an["morts_jeunes"]
            for espece, causes in an["morts"].items():
                n = causes.get("automate", 0)
                petits = jeunes_morts.get(espece, {}).get("automate", 0)
                if espece in LIGNEUX:
                    a += n
                else:
                    h += n
                if espece in p["posees"]:
                    j += petits
                if n and (espece in LIGNEUX or (petits and espece in p["posees"])):
                    noms[espece] = noms.get(espece, 0) + n
        arbres.append(a)
        jeunes.append(j)
        herbes.append(h)
    pires = ", ".join(f"{e} {n}" for e, n in sorted(noms.items(), key=lambda x: -x[1])[:5])
    return (not any(arbres) and not any(jeunes) and min(herbes) >= 10,
            f"arrachés en 10 ans, par graine : ligneux {arbres}, jeunes d'espèces posées {jeunes}, "
            f"herbes {herbes} (au moins 10 attendues)" + (f" ; {pires}" if pires else ""))


juger("EX-13", GRAINES, "full", "automate en marche", ex13)
juger("EX-15", GRAINES, "full", "automate en marche", ex15)
