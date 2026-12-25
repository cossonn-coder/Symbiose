"""
SYMBIOSE — tests/bancs/test_lignees_racines.py
Le banc `lignees_racines` (nourriture et racines ④, exigence EX-19), joué par le pont.

  A. la mise en scène : deux lignées que rien ne sépare, sauf le gène ;
  B. ce qu'il montre : l'été sec sur le sable, la profonde tient mieux ; l'été arrosé, la
     courte gagne au moins 5 % de sucres de plus, toutes terres ensemble.

Lancement (depuis data/code/) :  python3 -m tests.bancs.test_lignees_racines [graine …]
(les trois graines d'EX-19 par défaut : 42 7 2026)
"""
import sys
from collections import Counter

from bancs import BANCS
from bancs.racines import COURTE, DAMIER, JARDIN, PROFONDE
from tools.simserver import SimServer

ETE = range(14, 27)
SEUIL_EX19 = 1.05
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail != "" else ""))


def _monte(graine, ciel=None):
    srv = SimServer()
    msg = {"config": "lignees_racines", "seed": graine}
    if ciel:
        msg["temps_impose"] = {str(s): ciel for s in ETE}
    rep = srv.cmd_init(msg)
    assert rep["ok"], rep
    return srv, rep


def _place(p):
    return p["tile"], p["x_cm"], p["y_cm"]


def _lignees(srv) -> dict:
    """{place du pied: son gène}, lu au pont avant la première semaine."""
    return {_place(p): p["genes"]["profondeur_racines"]
            for p in srv.cmd_snapshot({})["snapshot"]["plants"]}


def test_mise_en_scene():
    print("\n[A] deux lignées que rien ne sépare, sauf le gène")
    srv, rep = _monte(42)
    gs = srv.engine.game_state
    check("au registre des bancs", "lignees_racines" in BANCS)
    check("départ en semaine 1, sans attente, ni herbes sauvages ni ceinture",
          gs["week"] == 1 and rep["warmup"] == 0 and gs["feral_off"]
          and gs.get("ceinture") is None)
    check("une tuile de sable, une de terre franche",
          sorted(t["soil"] for t in rep["world"]["tiles"]) == sorted(JARDIN))
    genes = _lignees(srv)
    check("huit pieds de chaque lignée sur chaque tuile",
          Counter((t, h) for (t, _, _), h in genes.items())
          == {(sol.upper(), h): 8 for sol in JARDIN for h in (COURTE, PROFONDE)})
    check("autant de l'une que de l'autre dans chaque rang et chaque colonne",
          all(len({Counter(q[axe] for q, h in DAMIER.items() if h == lignee)[i]
                   for lignee in (COURTE, PROFONDE)}) == 1
              for axe in (0, 1) for i in {q[axe] for q in DAMIER}))
    check("à part le gène, les mêmes plantes",
          len({(type(p).__name__, p.plant_class, p.age_weeks, p.current_stage, p.current_height)
               for t in gs["tiles"] for p in t.plants}) == 1)
    lus = {t.soil_type: {nom: {v for rang in gs["eco"][t.tile_id].get_field(nom).data
                               for v in rang} for nom in ("n", "p", "k", "ph")}
           for t in gs["tiles"]}
    check("la nourriture et l'acidité du jardin, pas une de plus",
          lus == {sol: {nom: {valeurs[nom]} for nom in ("n", "p", "k", "ph")}
                  for sol, valeurs in JARDIN.items()}, lus)
    check("et rien ne la tient à niveau", "richesse_tenue" not in gs)


def _ete(graine, ciel):
    """{(tuile, gène): [vivantes à la fin, sucres gagnés l'été]}."""
    srv, _ = _monte(graine, ciel)
    genes = _lignees(srv)
    lu = {(t, h): [0, 0.0] for (t, _, _), h in genes.items()}
    for _ in range(26):
        snap = srv.cmd_step_week({})["snapshot"]
        vivantes = [p for p in snap["plants"] if not p["dead"]]
        if snap["week_in_year"] in ETE:
            for p in vivantes:
                lu[p["tile"], genes[_place(p)]][1] += p["bilan"]
    for p in vivantes:
        lu[p["tile"], genes[_place(p)]][0] += 1
    return lu


def _dire(lu):
    return ", ".join(f"{t} {h} : {n} vivantes, {s:.0f}" for (t, h), (n, s) in sorted(lu.items()))


def test_ex19(graine):
    print(f"\n[B] EX-19, graine {graine}")
    lu = _ete(graine, "sec")
    courte, profonde = lu["SABLE", COURTE], lu["SABLE", PROFONDE]
    check("été sec, sable : la profonde a autant de survivantes ou plus, et plus de sucres",
          profonde[0] >= courte[0] and profonde[1] > courte[1], _dire(lu))
    lu = _ete(graine, "pluie")
    courte, profonde = (sum(s for (_, h), (_, s) in lu.items() if h == lignee)
                        for lignee in (COURTE, PROFONDE))
    check("été arrosé : la courte gagne au moins 5 % de plus",
          courte >= SEUIL_EX19 * profonde, f"{courte / profonde - 1:+.1%} ; {_dire(lu)}")


def main(graines) -> int:
    test_mise_en_scene()
    for graine in graines:
        test_ex19(graine)
    n_ok = sum(ok for _, ok in _results)
    print(f"\n[test_lignees_racines] {n_ok}/{len(_results)} OK")
    return 0 if n_ok == len(_results) else 1


if __name__ == "__main__":
    sys.exit(main([int(a) for a in sys.argv[1:]] or [42, 7, 2026]))
