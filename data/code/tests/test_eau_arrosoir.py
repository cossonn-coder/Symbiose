"""
SYMBIOSE — tests/test_eau_arrosoir.py
Test ciblé de l'EAU DE L'ARROSOIR (sprint EAU DE L'ARROSOIR ①, D153 §6).

Vérifie, sur un monde `full` monté par le pont :
  1. Contenance : plein au départ, quatre arrosages, refus à vide sans Vigueur ni eau au
     sol ; rien n'est consommé quand l'arrosage n'est pas payé ; mots du pont.
  2. Remplir : puits, rivière (absente, gelée, libre), tonne, refus sans dépense.
  3. Fuite : arrosoir percé, même rangé ; un arrosoir sain ne perd rien.
  4. Automate : remplit au puits quand c'est vide ; budget qui compte l'aller.
  5. Puits : déterministe, 2-5 m d'une façade, hors de tout plot, loin des troncs, de la
     mare et de la boîte (30 graines) ; l'Atelier ne se bâtit pas dessus.
  6. Opt-in : sans outils incarnés ou sous dispense, eau illimitée, aucune écriture.

Lancement (depuis data/code) :
  python3 -m tests.test_eau_arrosoir
"""
import contextlib
import math
import sys
from types import SimpleNamespace

from constants import PLOT_CM
from fields.peripherie import generer_ceinture, porte_riviere
from sim import actions as ACT
from sim import atelier_batiment as AB
from sim import boite_aux_lettres as BAL
from sim import eau_arrosoir as EA
from sim import outils_objets as OO
from sim import puits as PU
from sim import vigueur as V
from sim.weather import weather_state
from tools.jardinier_auto.boucle import JardinierAutomate
from tools.jardinier_auto.execution import executer
from tools.simserver.server import SimServer

J = "joueur_1"
_results: list[tuple[str, bool]] = []
_srv = SimServer()


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail else ""))


def _monde(eau=EA.CONTENANCE, vig=100.0):
    """Le monde full de la session, arrosoir en main à `eau` doses."""
    gs = _srv.engine.game_state
    gs.pop("options", None)
    gs["outils_objets"] = {}
    gs["week"] = 1
    OO.init_outils_depart(gs, J)
    OO.saisir(gs, J, "arrosoir")
    OO.objets(gs, J)["arrosoir"]["eau"] = eau
    V.ensure_player(gs, J)["courante"] = vig
    return gs


def _vig(gs):
    return V.ensure_player(gs, J)["courante"]


def _eau(gs):
    return OO.objets(gs, J)["arrosoir"]["eau"]


def _mot():
    return next(o["eau"] for o in _srv._snapshot()["player"]["outils"] if o["id"] == "arrosoir")


def _arroser():
    return _srv.cmd_action({"verb": "arroser", "target": {"tile": "N", "x_cm": 25.0, "y_cm": 25.0},
                            "params": {}})["result"]


def test_contenance():
    print("\n[1] contenance")
    gs = _monde(vig=1000.0)
    eco = gs["eco"]["N"]
    neuf = OO.init_outils_depart({**gs, "outils_objets": {}}, J)
    check("créé plein ; les autres outils ne contiennent rien",
          neuf["arrosoir"]["eau"] == EA.CONTENANCE and "eau" not in neuf["beche"])
    mots, ok = [_mot()], []
    for _ in range(EA.CONTENANCE):
        eco.humidite.set(0, 0, 0.5)
        ok.append(_arroser()["applied"])
        mots.append(_mot())
    check("quatre arrosages, un mot par niveau",
          all(ok) and mots == ["plein", "à moitié", "à moitié", "bas", "vide"], mots)
    v, h = _vig(gs), eco.humidite.at_plot(0, 0)
    r = _arroser()
    check("à vide : refus `arrosoir_vide`, ni Vigueur ni eau au sol",
          not r["applied"] and r.get("refus") == "arrosoir_vide" and r["message"] == EA.REFUS_VIDE
          and _vig(gs) == v and eco.humidite.at_plot(0, 0) == h, r)
    check("façade à vide : False sans Vigueur",
          not ACT.arroser(gs, J, eco, 0, 0) and _vig(gs) == v)
    gs = _monde(vig=0.5)
    check("arrosage impayé : l'eau reste dans l'arrosoir",
          not _arroser()["applied"] and _eau(gs) == EA.CONTENANCE)


def test_remplir():
    print("\n[2] remplir")
    gs = _monde(eau=0)
    r = _srv.cmd_remplir({"source": "puits"})["result"]
    check("puits : plein, coût modéré", r["applied"] and _mot() == "plein"
          and math.isclose(_vig(gs), 100.0 - EA.COUT_REMPLIR["puits"]), r)

    def refus(nom, gs, source, mot):
        v, e = _vig(gs), _eau(gs)
        fait, msg = EA.remplir(gs, J, source)
        check(nom, not fait and mot in msg and _vig(gs) == v and _eau(gs) == e, msg)

    refus("déjà plein", gs, "puits", "déjà plein")
    refus("aucune tonne posée", _monde(eau=0), "tonne", "pas de tonne")
    refus("source inconnue", _monde(eau=0), "mer", "mer")
    refus("trop las : aucune Vigueur drainée", _monde(eau=0, vig=2.0), "puits", "trop las")
    gs = _monde(eau=0)
    OO.poser(gs, J, "arrosoir", 100.0, 100.0)
    refus("arrosoir pas sur soi", gs, "puits", "pas l'outil")
    gs = _monde(eau=0)
    OO.saisir(gs, J, "beche")
    check("arrosoir porté : il passe en main",
          EA.remplir(gs, J, "puits")[0] and OO.en_main(gs, J) == "arrosoir")
    check("commande sans source → erreur", not _srv.cmd_remplir({})["ok"])

    ceinture = gs["ceinture"]
    gs = _monde(eau=0)
    gs["ceinture"] = [dict(s, type="prairie") for s in ceinture]
    refus("pas de rivière", gs, "riviere", "pas de rivière")
    gs["ceinture"][1]["type"] = "riviere"
    froid = next(w for w in range(1, 1000) if weather_state(gs["seed"], w)[1] < EA.T_GEL_RIVIERE - 0.1)
    gs["week"] = froid + 1
    refus("rivière gelée", gs, "riviere", "glace")
    gs["week"] = 27
    check("rivière libre : plein, plus cher que le puits",
          EA.remplir(gs, J, "riviere")[0] and _eau(gs) == EA.CONTENANCE
          and math.isclose(_vig(gs), 100.0 - EA.COUT_REMPLIR["riviere"])
          and EA.COUT_REMPLIR["riviere"] > EA.COUT_REMPLIR["puits"])
    gs["ceinture"], gs["week"] = ceinture, 1


def test_fuite():
    print("\n[3] fuite")
    gs = _monde()
    EA.tick_fuite(gs)
    check("arrosoir sain : rien ne se perd", _eau(gs) == EA.CONTENANCE)
    arr = OO.objets(gs, J)["arrosoir"]
    arr["pieces"]["metal"] = 0.5
    arr["lieu"] = "abri"
    niveaux = []
    for _ in range(EA.CONTENANCE + 1):
        EA.tick_fuite(gs)
        niveaux.append(_eau(gs))
    check("percé, même rangé : une dose par semaine, jamais sous zéro",
          niveaux == [3, 2, 1, 0, 0], niveaux)
    arr["eau"] = EA.CONTENANCE
    with contextlib.redirect_stdout(sys.stderr):
        _srv.engine.tick_semaine()
    check("branché au tick hebdomadaire", _eau(gs) == EA.CONTENANCE - EA.FUITE)


def test_automate():
    print("\n[4] automate")
    gs = _monde(eau=0)
    tile = gs["tiles"][0]
    plant = next(p for p in tile.plants if p.is_alive)
    plan = SimpleNamespace(verbe="arroser", cible_obj=None, nature=None)
    res, _ = executer(gs, J, gs["eco"][tile.tile_id], plant, plan)
    check("vide : il remplit au puits puis arrose",
          res == "ok" and _eau(gs) == EA.CONTENANCE - 1, res)
    cout = ACT.cout_action(gs, J, "arroser", None)
    plans = [(i, None, None, None, plan) for i in range(3)]
    auto = JardinierAutomate.__new__(JardinierAutomate)

    def retenus(eau, vig):
        return len(auto._couper_au_budget(_monde(eau=eau, vig=vig), J, plans))
    check("budget : l'aller au puits est compté à l'arrosage qui le demande",
          retenus(4, 3 * cout) == 3 and retenus(1, 3 * cout) == 2
          and retenus(1, 3 * cout + EA.COUT_REMPLIR["puits"]) == 3)


def _dans_un_plot(gs, x, y):
    return any(0 <= x - t.origin_x_cm < t.grid_cols * PLOT_CM
               and 0 <= y - t.origin_y_cm < t.grid_rows * PLOT_CM for t in gs["tiles"])


def test_puits():
    print("\n[5] puits")
    gs = _monde()
    p = dict(PU.lire(gs))
    check("exposé dans le monde statique", _srv._world_static()["puits"] == p, p)
    seed, x0y0 = gs["seed"], gs["house"].footprint_bounds
    vus, distances, dehors = set(), [], []
    for s in range(1, 31):
        gs["seed"] = s
        b = BAL.geometrie(gs)
        a = dict(PU.poser(gs, [(b["x_cm"], b["y_cm"])]))
        if a != PU.poser(gs, [(b["x_cm"], b["y_cm"])]):
            dehors.append((s, "non déterministe"))
        x, y = a["x_cm"], a["y_cm"]
        vus.add((x, y))
        distances.append(math.sqrt(PU._dist2_rect(x, y, *x0y0)))
        if _dans_un_plot(gs, x, y) or not (0 < x < 2000 and 0 < y < 2000):
            dehors.append((s, "plot"))
        if math.hypot(x - b["x_cm"], y - b["y_cm"]) < PU.RAYON_CM + PU.DEGAGEMENT_CM:
            dehors.append((s, "boîte"))
        if not PU._libre(gs, x, y, ()):
            dehors.append((s, "tronc ou mare"))
    check("30 graines : sur une allée, dans le jardin, place libre", not dehors, dehors)
    check("à 2-5 m d'une façade", all(199.0 <= d <= 502.0 for d in distances),
          f"{min(distances):.0f}-{max(distances):.0f} cm")
    check("deux jardins, deux puits (philo #7)", len(vus) >= 25, len(vus))
    gs["seed"] = seed
    # Mare (tuile NE) : un bras qui la longe est refusé.
    check("la mare repousse le puits", not PU._libre(gs, 1700.0, 575.0, ()))
    # Atelier : l'emprise de la tuile N qui touche l'allée est refusée sous la margelle.
    gs[PU.CLE] = {"x_cm": 575.0, "y_cm": 300.0, "rayon_cm": PU.RAYON_CM}
    tile = next(t for t in gs["tiles"] if t.tile_id == "N")
    eco = SimpleNamespace(structures=(), sources=(), marais_memory=None)
    nue = SimpleNamespace(plants=[], supports=[], origin_x_cm=tile.origin_x_cm,
                          origin_y_cm=tile.origin_y_cm)
    au_bord, plus_loin = (AB._obstacle(gs, nue, eco, AB.plots_de(4, c, 4, 6)) for c in (0, 1))
    check("l'Atelier ne se bâtit pas sur le puits",
          "puits" in (au_bord or "") and plus_loin is None, au_bord)
    gs[PU.CLE] = p


def test_opt_in():
    print("\n[6] opt-in")
    gs = _monde(eau=0)
    OO.dispenser(gs, J)
    check("dispense debug : eau illimitée",
          ACT.arroser(gs, J, gs["eco"]["N"], 1, 1) and _eau(gs) == 0)
    srv = SimServer()
    srv.cmd_init({"config": "smoke", "seed": 42})
    gs = srv.engine.game_state
    V.ensure_player(gs, J)["courante"] = 1000.0
    eco = next(iter(gs["eco"].values()))
    check("smoke : ni puits ni outils, dix arrosages de suite",
          PU.lire(gs) is None and "outils_objets" not in gs
          and srv._world_static()["puits"] is None
          and all(ACT.arroser(gs, J, eco, 0, 0) for _ in range(10))
          and "outils_objets" not in gs)


if __name__ == "__main__":
    with contextlib.redirect_stdout(sys.stderr):
        _srv.cmd_init({"config": "full", "seed": 42})
    assert porte_riviere(generer_ceinture(1)) and not porte_riviere(None)
    for t in (test_contenance, test_remplir, test_fuite, test_automate, test_puits, test_opt_in):
        t()
    ok = all(c for _, c in _results)
    print(f"\n[test_eau_arrosoir] {'PASS' if ok else 'FAIL'} "
          f"({sum(c for _, c in _results)}/{len(_results)})")
    sys.exit(0 if ok else 1)
