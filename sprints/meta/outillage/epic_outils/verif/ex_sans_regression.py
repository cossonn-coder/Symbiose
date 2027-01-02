"""EX-1, EX-2, EX-14 : le même jardin, au même coût, que le jeu de départ.

EX-2 : pour chaque graine, le jeu visé et le jeu de départ partent à la même seconde, pour subir
la même charge de machine. EX-14 reprend le jardin du jeu visé et le compare au jeu d'avant le
sprint des limites, joué ensuite, quand les mesures de temps sont finies.
"""
import hashlib
import json
import os
import threading
from concurrent.futures import ThreadPoolExecutor

from client_pont import Pont
from commun import jeu_de_depart, juger, memo, sans_perf
from verdict import graines_visees, moteur_vise

MOTEUR, DEPART = moteur_vise(), jeu_de_depart()
AVANT = jeu_de_depart("f4d7df07")    # le jeu d'avant le sprint des limites (DEC-32)
TIC = os.sysconf("SC_CLK_TCK")


def processeur(pont):
    """Secondes de processeur du serveur, système compris (champs 14 et 15 de /proc/N/stat)."""
    with open(f"/proc/{pont._serveur.pid}/stat") as f:
        champs = f.read().rsplit(")", 1)[1].split()
    return (int(champs[11]) + int(champs[12])) / TIC


def empreinte(objet):
    return hashlib.sha256(json.dumps(objet, sort_keys=True).encode()).hexdigest()


# ── EX-1 ───────────────────────────────────────────────────────────────────
def partie_automate(g, _):
    with Pont(MOTEUR) as p:
        p.init("full", g)
        p.envoyer("automate", op="on")
        gestes, rendus = 0, []
        for _ in range(30):
            s = p.semaine()
            gestes += sum(t["categorie"] == "geste" for t in s["automate"]["trace"])
            rendus.append({k: empreinte(v) for k, v in sans_perf(s).items()})
        return gestes, rendus


GRAINES_1 = graines_visees(42, 7)


def ex1():
    def deux(g):
        with ThreadPoolExecutor(2) as f:
            return list(f.map(lambda k: partie_automate(g, k), (1, 2)))
    with ThreadPoolExecutor() as f:
        paires = list(f.map(lambda g: memo(MOTEUR, ["ex1", g], lambda: deux(g)), GRAINES_1))
    ecarts = [f"graine {g}, semaine {i + 1} : {sorted(k for k in x if x[k] != y.get(k))}"
              for g, ((_, a), (_, b)) in zip(GRAINES_1, paires)
              for i, (x, y) in enumerate(zip(a, b)) if x != y]
    gestes = [a[0] for a, _ in paires]
    if not all(gestes):
        return None, "l'automate n'a rien fait"
    return not ecarts, (ecarts[0] if ecarts else f"aucune différence sur 30 semaines, "
                        f"{gestes} gestes de l'automate lus [n={len(paires)} graines]")


# ── EX-2 et EX-14 ──────────────────────────────────────────────────────────
GRAINES_2 = graines_visees(42, 7, 2026)
GRAINES_14 = graines_visees(42, 7)


def partie(moteur, g, depart):
    with Pont(moteur) as p:
        p.init("full", g)
        depart.wait()
        debut, semaines = processeur(p), []
        for _ in range(156):
            s = p.semaine()
            semaines.append((len(s["plants"]), empreinte(
                sorted([a["species"], a["tile"], a["x_cm"], a["y_cm"], a["stage"], a["dead"]]
                       for a in s["plants"]))))
        return processeur(p) - debut, semaines


def paire(g):
    depart = threading.Barrier(2)
    with ThreadPoolExecutor(2) as f:
        return list(f.map(lambda m: partie(m, g, depart), (MOTEUR, DEPART)))


with ThreadPoolExecutor() as fils:
    PAIRES = dict(zip(GRAINES_2, fils.map(
        lambda g: memo(MOTEUR, ["paire", g], lambda: paire(g)), GRAINES_2)))
    JARDINS_AVANT = dict(zip(GRAINES_14, fils.map(
        lambda g: memo(AVANT, ["avant", g], lambda: partie(AVANT, g, threading.Barrier(1))[1]),
        GRAINES_14)))


def ex2():
    rapports = [vise[0] / depart[0] for vise, depart in PAIRES.values()]
    moyenne = sum(rapports) / len(rapports)
    return moyenne <= 1.05, (f"rapport moyen {moyenne:.3f} [n={len(rapports)} graines], seuil 1,05 ; "
                             + ", ".join(f"{r:.3f}" for r in rapports) + " [n=1 chacun]")


def ex14():
    ecarts = [f"graine {g}, semaine {i + 1} : {x[0]} plantes contre {y[0]}"
              for g in GRAINES_14 for i, (x, y) in enumerate(zip(PAIRES[g][0][1], JARDINS_AVANT[g]))
              if x != y]
    return not ecarts, (ecarts[0] if ecarts else "aucune différence sur 156 semaines, "
                        f"{[PAIRES[g][0][1][-1][0] for g in GRAINES_14]} plantes à la fin "
                        f"[n={len(GRAINES_14)} graines]")


juger("EX-1", GRAINES_1, "full", "automate en marche", ex1)
juger("EX-2", GRAINES_2, "full", "aucune", ex2)
juger("EX-14", GRAINES_14, "full", "aucune", ex14)
