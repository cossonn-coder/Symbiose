"""
SYMBIOSE — tests/test_sans_abri.py
Le même jardin où RIEN n'arrête le vent qui sèche (option d'init `sans_abri`, « l'air qui
sèche » ③). Un instrument de mesure : comparer les deux jardins dit ce que gardent les
haies et les murs. Ce que le pont refuse : `tests/simserver/air.py`.

  A. les deux lectures : la terre et les plantes prennent le vent de la masse d'air, au
     lieu de celui de leur parcelle, et rien de plus ;
  B. la partie : même ouverture, même carte du vent la première semaine ; la terre abritée
     sèche plus vite ; ce que le vent fait d'AUTRE (froid, casse, litière, abeilles) lit
     toujours l'abri ;
  C. le même jardin sans une plante : l'air seul vide la terre. En B, des plantes qui boivent
     davantage suffiraient à la sécher, même si l'option ne touchait plus qu'elles.

Exécutable : python3 -m tests.test_sans_abri
"""
import json
import re
import sys

from fields import init_eco
from fields.sous_sol import ouvrir_haut, sous_sol_du_monde
from plants import Tomato
from sim.engine.boire import boire
from tests.simserver.harness import _scrub
from tests.test_sous_sol import _monde
from tools.simserver import SimServer

GRAINE = 7
_results: list[bool] = []


def check(nom: str, ok: bool, detail="") -> None:
    _results.append(bool(ok))
    print(f"  {'✅' if ok else '❌'} {nom}" + (f"  [{detail}]" if detail != "" else ""))


# --- A. les deux lectures --------------------------------------------------------
def _terre(vent_local: float, vent_partout=None) -> list:
    eco = init_eco("N", 4, 4)
    ouvrir_haut(eco)
    eco.lumiere.fill(1.0)
    eco.vent.fill(vent_local)
    eco.tick_hydrology(semaine=14, soif=10.0, vent_partout=vent_partout)
    return eco.humidite.data


def _herbe(vent_local: float, sans_abri: bool) -> float:
    eng, (plante,) = _monde([(0, 0)], [(0, Tomato, 2, 2)])
    eco = eng.game_state["eco"]["T0"]
    eco.vent.fill(vent_local)
    return boire(sous_sol_du_monde(eng.game_state), [(eco, [plante])], "ete", 14,
                 soif=10.0, vent_force=0.8, sans_abri=sans_abri)[id(plante)]


def test_lectures():
    print("\n[A] la terre et les plantes")
    check("la terre à l'abri sèche exactement comme en plein vent",
          _terre(0.1, vent_partout=0.8) == _terre(0.8) != _terre(0.1))
    check("l'herbe à l'abri boit exactement comme en plein vent",
          _herbe(0.1, True) == _herbe(0.8, False) > _herbe(0.1, False))


# --- B. la partie ------------------------------------------------------------------
# Ce que l'eau de la semaine n'a pas encore pu toucher : le vent, la lumière et la chaleur
# sont calculés avant elle.
AVANT_L_EAU = ("vent", "turbulence", "lumiere", "temperature", "temperature_sol")


def _partie(**option):
    srv = SimServer()
    init = srv.cmd_init({"config": "full", "seed": GRAINE, **option,
                         "temps_impose": {str(s): "vent" for s in (11, 12, 13)}})
    return srv, _dire(init), _dire(srv.cmd_snapshot({}))


def _dire(reponse: dict) -> str:
    return _scrub(json.dumps(reponse))


def _champ(srv, nom: str) -> dict:
    return {t: g["values"] for t, g in srv.cmd_fields({"field": nom})["tiles"].items()}


def test_partie():
    print("\n[B] la partie")
    jeu, faux, ouvert = _partie(), _partie(sans_abri=False), _partie(sans_abri=True)
    check("absente ou fausse : le même jardin, sans marque",
          jeu[1:] == faux[1:] and "sans_abri" not in faux[0].engine.game_state)
    check("vraie : tout s'ouvre identique", jeu[1:] == ouvert[1:])
    # Le tick seul, sans passer par `cmd_step_week` : il rend son journal, que le pont vide.
    journaux = [srv.engine.tick_semaine() for srv, *_ in (jeu, ouvert)]
    snaps = [srv.cmd_snapshot({})["snapshot"] for srv, *_ in (jeu, ouvert)]
    check("première semaine : même vent, même lumière, même chaleur",
          all(_champ(jeu[0], f) == _champ(ouvert[0], f) for f in AVANT_L_EAU))
    check("le pont annonce le même vent", snaps[0]["weather"] == snaps[1]["weather"])
    casse = [[(p["tile"], p["x_cm"], p["y_cm"], p["dead"]) for p in s["plants"]] for s in snaps]
    check("aucune plante de plus ni de moins : le vent ne casse pas davantage",
          casse[0] == casse[1], f"{len(casse[0])} plantes")

    vent, garde, perdu = (_champ(jeu[0], "vent"), _champ(jeu[0], "eau_haut"),
                          _champ(ouvert[0], "eau_haut"))
    masse_d_air = snaps[0]["weather"]["wind"]["force"]
    abri = [(garde[t][i], perdu[t][i]) for t, vals in vent.items()
            if not jeu[0].engine.game_state["eco"][t].sources
            for i, v in enumerate(vals) if v < 0.5 * masse_d_air]
    avec, sans = (sum(x) / len(x) for x in zip(*abri))
    check("hors de la mare, la terre abritée garde plus d'eau que la même à découvert",
          avec > sans, f"{avec:.3f} contre {sans:.3f}, {len(abri)} parcelles")
    check("aucune n'y gagne d'eau", all(a >= s for a, s in abri))
    bu = [sum(map(float, re.findall(r"eau↓([\d.]+)", "\n".join(j)))) for j in journaux]
    check("les plantes, elles, boivent davantage à découvert", bu[1] > bu[0] > 0.0,
          f"{bu[0]:.0f} puis {bu[1]:.0f} mm, toutes ensemble")


# --- C. la terre seule ---------------------------------------------------------------
def test_terre_nue():
    print("\n[C] la terre seule")
    vents, hauts = [], []
    for option in (False, True):
        srv = _partie(sans_abri=option)[0]
        for tuile in srv.engine.tiles:
            tuile.plants.clear()
        srv.engine.tick_semaine()
        vents.append(_champ(srv, "vent"))
        hauts.append(_champ(srv, "eau_haut"))
    masse_d_air = srv.cmd_snapshot({})["snapshot"]["weather"]["wind"]["force"]
    # Hors de l'abri, rien à attendre : dans un couloir le vent est PLUS fort que la masse d'air.
    abri = [hauts[0][t][i] - hauts[1][t][i] for t, vals in vents[0].items()
            for i, v in enumerate(vals) if v < 0.5 * masse_d_air]
    check("sans une plante, la terre abritée sèche plus vite à découvert",
          vents[0] == vents[1] and min(abri) >= 0.0 and sum(abri) / len(abri) > 0.01,
          f"{sum(abri) / len(abri):.3f} de réserve en une semaine, {len(abri)} parcelles")


def main() -> int:
    test_lectures()
    test_partie()
    test_terre_nue()
    print(f"\n[test_sans_abri] {'PASS' if all(_results) else 'FAIL'} — "
          f"{sum(_results)}/{len(_results)} checks verts")
    return 0 if all(_results) else 1


if __name__ == "__main__":
    sys.exit(main())
