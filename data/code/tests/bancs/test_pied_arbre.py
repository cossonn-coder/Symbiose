"""
SYMBIOSE — tests/bancs/test_pied_arbre.py
Oracle du banc `pied_arbre` (sous-sol commun ⑤), joué PAR LE PONT comme le fera le
testeur : EX-7, une graine lève au pied d'un arbre. On compte les plantains apparus en
trente semaines de chaque côté du milieu de la tuile, par leur position.

Les vivantes d'octobre (EX-8) sont comptées et AFFICHÉES, pas jugées : l'exigence est au
sprint `sprint_nourriture_racines`. Ici on vérifie seulement que le banc s'y prête : il
tient trente semaines, l'arbre vit, et il reste des plantes à compter des deux côtés.

Lancement (depuis data/code/) :  python3 -m tests.bancs.test_pied_arbre [graine …]   (les
trois graines d'EX-7 par défaut : 42 7 2026)
"""
import sys
from collections import Counter
from math import dist

from bancs import sous_sol as B
from constants import PLOT_CM
from tests.simserver.harness import ServerProc

SEUIL_EX7 = 0.60
MILIEU_CM = B.COLS_PIED * PLOT_CM / 2
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail else ""))


def cote(x_cm):
    return "arbre" if x_cm < MILIEU_CM else "libre"


def test_ronds():
    print("\n[mise en scène] deux fois le même semis")
    ronds = [B.rond_de_graines(plot) for plot in (B.ARBRE, B.LIBRE)]
    centres = [((c + 0.5) * PLOT_CM, (r + 0.5) * PLOT_CM) for r, c in (B.ARBRE, B.LIBRE)]
    check("60 graines à moins de 1,5 m, chacune à sa place",
          all(len(set(rond)) == 60 and max(dist(g, centre) for g in rond) < 150.0
              for rond, centre in zip(ronds, centres)))
    parcelles = [Counter((int(y // PLOT_CM) - r, int(x // PLOT_CM) - c) for x, y in rond)
                 for rond, (r, c) in zip(ronds, (B.ARBRE, B.LIBRE))]
    check("autant de graines dans chaque parcelle des deux côtés",
          parcelles[0] == parcelles[1],
          f"{len(parcelles[0])} parcelles, {max(parcelles[0].values())} graines au plus")


def test_levees(graine):
    print(f"\n[EX-7] graine {graine}, 30 semaines")
    s = ServerProc()
    rep = s.send(cmd="init", config="pied_arbre", seed=graine)
    assert rep["ok"], rep
    levees = set()
    for _ in range(30):
        snap = s.send(cmd="step_week")["snapshot"]
        plantains = [p for p in snap["plants"] if p["name"] == "Plantain lancéolé"]
        levees |= {(p["x_cm"], p["y_cm"]) for p in plantains}
    s.send(cmd="quit")
    s.close()
    n = Counter(cote(x) for x, _ in levees)
    vivantes = Counter(cote(p["x_cm"]) for p in plantains if not p["dead"])
    check("sous l'arbre, au moins 60 % des levées de la terre libre",
          n["libre"] >= 30 and n["arbre"] >= SEUIL_EX7 * n["libre"],
          f"{n['arbre']} contre {n['libre']}, sur 60 graines : {n['arbre'] / n['libre']:.0%}")
    arbres = [p for p in snap["plants"] if p["name"] == "Pommier"]
    check("en octobre le pommier vit, seul arbre, et rien d'autre n'a poussé",
          snap["week"] == 31 and [p["dead"] for p in arbres] == [False]
          and len(snap["plants"]) == len(plantains) + 1)
    check("il reste des plantains à compter des deux côtés (EX-8)",
          vivantes["arbre"] > 0 and vivantes["libre"] > 0,
          ", ".join(f"{c} {vivantes[c]} sur {n[c]} ({vivantes[c] / n[c]:.0%})"
                    for c in ("arbre", "libre")))


def main(graines):
    test_ronds()
    for graine in graines:
        test_levees(graine)
    n_ok = sum(ok for _, ok in _results)
    print(f"\n[test_pied_arbre] {n_ok}/{len(_results)} OK")
    sys.exit(0 if n_ok == len(_results) else 1)


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or [42, 7, 2026])
