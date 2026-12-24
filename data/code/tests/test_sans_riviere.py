"""
SYMBIOSE — tests/test_sans_riviere.py
Le même jardin SANS l'effet de ses rivières (option d'init `sans_riviere`,
`fields/peripherie.couper_eau_rivieres`, trois profondeurs, correction 1).

  A. l'option au pont : ce qui est refusé, ce qui revient à ne rien demander ;
  B. l'eau : ni nappe ni lit en creux, une berge comme une terre ordinaire ; les autres
     bords ne changent pas ;
  C. la partie : tout le reste s'ouvre identique, puis la rivière ne tire plus sur sa rive.

Exécutable : python3 -m tests.test_sans_riviere
"""
import json
import sys

from fields import init_eco
from fields.peripherie import COTES, NORD, OUEST, SUD, couper_eau_rivieres, secteur_neutre
from fields.sous_sol import sous_sol_du_monde
from fields.sous_sol.cellules import TERRE_HORS_TUILE
from tests.simserver.harness import ServerProc, _scrub
from tools.simserver import SimServer

GRAINE = 7                    # rivières en creux au sud et à l'ouest
_results: list[bool] = []


def check(nom: str, ok: bool, detail="") -> None:
    _results.append(bool(ok))
    print(f"  {'✅' if ok else '❌'} {nom}" + (f"  [{detail}]" if detail != "" and not ok else ""))


# --- A. l'option ---------------------------------------------------------------
def test_option():
    print("\n[A] l'option")
    srv = ServerProc()
    refus = [srv.send(cmd="init", config="smoke", sans_riviere=v)
             for v in ("oui", "true", 1, 0, [], {})]
    check("mal écrite : `ok: false`, et l'erreur dit quoi écrire",
          all(r["ok"] is False and "true ou false" in r["error"] for r in refus), refus)
    check("le pont y survit, et un monde sans rivière l'accepte",
          srv.send(cmd="init", config="smoke", sans_riviere=True)["ok"] is True)
    srv.close()


# --- B. l'eau ------------------------------------------------------------------
def _ceinture(riviere, mare=0.0):
    """Une rivière au nord et, si `mare`, une mare creusée dans la prairie de l'ouest."""
    ceinture = [secteur_neutre(cote) for cote in COTES]
    ceinture[NORD].update(type="riviere", ligne_eau=riviere)
    ceinture[OUEST].update(ligne_eau=mare)
    return ceinture


def _apres_berge(ceinture, humidite):
    eco = init_eco("E", 8, 8, humidite=humidite)
    eco.tick_berge(ceinture)
    return eco


def test_eau():
    print("\n[B] l'eau")
    for nom, ligne, humidite in (("en creux", -80.0, 3.0), ("haute", 40.0, 2.8)):
        ceinture = _ceinture(ligne)
        avant = _apres_berge(None, humidite)
        avec = _apres_berge(ceinture, humidite)
        couper_eau_rivieres(ceinture)
        sans = _apres_berge(ceinture, humidite)
        check(f"rivière {nom} : elle agit, puis plus du tout",
              avec.humidite.data != avant.humidite.data == sans.humidite.data
              and sans.eau_surface.data == avant.eau_surface.data and not sans.nappe_berge)
        check(f"rivière {nom} : sa ligne d'eau reste celle du terrain",
              (ceinture[NORD]["type"], ceinture[NORD]["ligne_eau"]) == ("riviere", ligne))
    ceinture = _ceinture(-80.0, mare=40.0)
    couper_eau_rivieres(ceinture)
    check("une mare creusée sur un autre bord garde son eau",
          {c for _, c in _apres_berge(ceinture, 1.0).nappe_berge} == {0, 1, 2})


# --- C. la partie ---------------------------------------------------------------
def _partie(**option):
    srv = SimServer()
    init = srv.cmd_init({"config": "full", "seed": GRAINE, **option})
    return srv, _dire(init), _dire(srv.cmd_snapshot({}))


def _dire(reponse: dict) -> str:
    return _scrub(json.dumps(reponse))


def _rive(srv) -> float:
    """Eau du haut du rang qui touche la rivière du sud, en moyenne."""
    gs = srv.engine.game_state
    rangs = [gs["eco"][t.tile_id].humidite.data[-1] for t in gs["tiles"]
             if t.origin_y_cm + gs["eco"][t.tile_id].rows * 50 >= 2000]
    return sum(map(sum, rangs)) / sum(map(len, rangs))


def test_partie():
    print("\n[C] la partie")
    jeu, faux, coupe = _partie(), _partie(sans_riviere=False), _partie(sans_riviere=True)
    check("fausse ou absente : le même jardin", jeu[1:] == faux[1:])
    check("coupée : tout s'ouvre identique, le bord de rivière compris", jeu[1:] == coupe[1:])
    sols = [sous_sol_du_monde(srv.engine.game_state) for srv, *_ in (jeu, coupe)]
    check("la berge a l'eau d'une terre ordinaire, et reste une berge",
          [s.terre_hors(SUD) for s in sols]
          == [TERRE_HORS_TUILE["riviere"], (1.0, TERRE_HORS_TUILE["riviere"][1])]
          and sols[1].type_hors(SUD) == "riviere")
    check("les autres bords et les allées ne changent pas",
          all(sols[0].terre_hors(c) == sols[1].terre_hors(c) for c in (0, 1, None)))
    pareil = True
    for _ in range(4):
        semaines = [_dire(srv.cmd_step_week({})) for srv, *_ in (jeu, faux)]
        coupe[0].cmd_step_week({})
        pareil &= semaines[0] == semaines[1]
    check("fausse : quatre semaines plus tard, toujours le même jardin", pareil)
    for srv, *_ in (jeu, coupe):
        for eco in srv.engine.game_state["eco"].values():
            eco.humidite.fill(3.0)                    # une terre gorgée : la rivière tire
        srv.cmd_step_week({})
    check("la rive gorgée garde plus d'eau sans la rivière",
          _rive(coupe[0]) > _rive(jeu[0]) + 0.05, f"{_rive(jeu[0]):.2f} et {_rive(coupe[0]):.2f}")


def main() -> int:
    test_option()
    test_eau()
    test_partie()
    print(f"\n[test_sans_riviere] {'PASS' if all(_results) else 'FAIL'} — "
          f"{sum(_results)}/{len(_results)} checks verts")
    return 0 if all(_results) else 1


if __name__ == "__main__":
    sys.exit(main())
