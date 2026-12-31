"""
SYMBIOSE — tests/test_terre_brouette.py
LA TERRE DANS LA BROUETTE (petits correctifs ④ d).
Règle : `docs/champs/sol/conception_trou_de_beche.md`, point 1 ter.

  - charger dix fois, refus à la onzième ; vider sur une autre tuile ; total du monde constant ;
  - le mélange : chaque pelletée reprise a la même proportion, et il se dit en mots ;
  - la place : outils, broyeur et pelletées, refus dans les deux sens ;
  - laissée, rangée, brancards cassés, plantes et graines du tas ;
  - sans brouette : rien ne change ;
  - au pont : le geste, la clé `terre`, les refus, dix semaines de jeu.

Usage (depuis data/code/) :
  python3 -m tests.test_terre_brouette
"""
import contextlib
import copy
import sys

from fields import init_eco
from fields.seedbank import GrainEnAttente
from plants import PLANT_CATALOGUE
from sim import brouette as BR, outils_objets as OO, tas_de_terre as TT, vigueur as V
from sim.actions import (OBJETS_TOUCHES, charger_brouette, cout_action, porter_terre,
                         vider_brouette)
from sim.terre_brouette import refus_de_charger, refus_de_vider
from tools.simserver.server import SimServer
from world import Tile

J1 = "j1"
TAS, LOIN = (3, 3), (6, 6)
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail and not cond else ""))


def _monde(brouette=True, avec=("beche",)):
    """Deux tuiles côte à côte, sable puis terre, un tas de 200 cm sur chacune (plafond du relief
    relevé d'autant : seul le compte importe ici)."""
    gs = {"tiles": [], "eco": {}, "current_player": J1, "week": 20, "log": [], "seed": 42}
    for i, sol in enumerate(("sable", "terre")):
        tile = Tile(tile_id=sol, soil_type=sol, grid_rows=8, grid_cols=8,
                    origin_x_cm=i * 450.0, origin_y_cm=0.0)
        eco = init_eco(sol, 8, 8, humidite=1.5, fertilite=1.0, microbiome=1.0)
        eco.altitude.fill(20.0)
        eco.epaisseur_sol.fill(0.0)
        eco.altitude.max_val = 400.0
        eco.altitude.add(*TAS, 200.0)
        TT.ajouter(gs, sol, *TAS, 200.0)
        gs["tiles"].append(tile)
        gs["eco"][sol] = eco
    V.ensure_player(gs, J1)["courante"] = 1000.0
    OO.init_outils_depart(gs, J1)
    for o in (*avec, *(("brouette",) if brouette else ())):
        OO.livrer(gs, J1, o, "atelier")
        OO.saisir(gs, J1, o)
    return gs


def _ou(gs, sol):
    return next(t for t in gs["tiles"] if t.tile_id == sol), gs["eco"][sol]


def _charger(gs, sol="sable", p=TAS):
    return charger_brouette(gs, J1, *_ou(gs, sol), p)


def _vider(gs, sol="terre", p=LOIN):
    return vider_brouette(gs, J1, *_ou(gs, sol), p)


def _obj(gs):
    return OO.objets(gs, J1)["brouette"]


def _vig(gs):
    return V.ensure_player(gs, J1)["courante"]


def _total(gs):
    return sum(e.altitude.total() for e in gs["eco"].values()) + BR.terre_cm(_obj(gs))


def _tas(gs, sol, p):
    return next((cm for r, c, cm in gs.get(TT.CLE, {}).get(sol, ()) if (r, c) == p), 0.0)


def test_dix_pelletees():
    print("[dix pelletées, d'une tuile à l'autre]")
    gs = _monde()
    total, v = _total(gs), _vig(gs)
    prix = cout_action(gs, J1, "porter_terre", OBJETS_TOUCHES["porter_terre"])
    check("jamais chargée : pas de clé `terre`", "terre" not in _obj(gs))
    check("dix chargements passent", all(_charger(gs) for _ in range(10)))
    check("150 cm de sable dans la caisse, autant de moins au tas",
          _obj(gs)["terre"] == {"sable": 150.0} and _tas(gs, "sable", TAS) == 50.0, _obj(gs))
    check("chaque pelletée au prix du geste", abs(v - _vig(gs) - 10 * prix) < 1e-6, (v - _vig(gs), prix))
    v, avant = _vig(gs), copy.deepcopy(gs["eco"]["sable"].altitude.data)
    refus = refus_de_charger(gs, J1, _ou(gs, "sable")[0], TAS)
    check("la onzième : refusée, rien ne bouge, Vigueur entière", not _charger(gs)
          and _vig(gs) == v and gs["eco"]["sable"].altitude.data == avant
          and refus == "la brouette est pleine", refus)
    check("la capacité d'outils est revenue à deux", OO.capacite(gs, J1) == 2)
    check("dix pelletées versées sur l'autre tuile", all(_vider(gs) for _ in range(10)))
    check("là-bas un tas de 150 cm, la caisse vide, plus de clé",
          abs(_tas(gs, "terre", LOIN) - 150.0) < 1e-9 and "terre" not in _obj(gs), _obj(gs))
    check("total du monde constant", abs(_total(gs) - total) < 1e-9, _total(gs) - total)
    check("vide : plus rien à verser, sans Vigueur",
          refus_de_vider(gs, J1, *_ou(gs, "terre"), LOIN) == "il n'y a pas de terre dans la brouette"
          and not _vider(gs))
    check("les brancards ont un peu fatigué", 0.9 < _obj(gs)["pieces"]["manche"] < 1.0)


def test_melange():
    print("[le mélange]")
    gs = _monde()
    total = _total(gs)
    for sol in ("sable", "sable", "terre"):
        _charger(gs, sol)
    check("un mélange, des cm par sorte", _obj(gs)["terre"] == {"sable": 30.0, "terre": 15.0})
    check("dit en mots", BR.terre_lisible(gs, J1)["mots"] == "deux parts de sable, une de terre")
    parts = []
    while "terre" in _obj(gs):
        avant = dict(_obj(gs)["terre"])
        _vider(gs)
        reste = _obj(gs).get("terre", {})
        pris = {s: avant[s] - reste.get(s, 0.0) for s in avant}
        parts.append(pris["sable"] / sum(pris.values()))
    check("trois reprises, deux tiers de sable à chacune",
          len(parts) == 3 and all(abs(p - 2 / 3) < 1e-9 for p in parts), parts)
    check("total du monde constant", abs(_total(gs) - total) < 1e-9)
    for terre, mots in (({"sable": 15.0}, "rien que du sable"),
                        ({"argile": 40.0, "sable": 40.0}, "une part d'argile, une de sable"),
                        ({"terre": 45.0, "argile": 15.0, "sable": 15.0},
                         "trois parts de terre, une d'argile, une de sable"),
                        ({"terre": 135.0, "argile": 15.0}, "surtout de la terre, un peu d'argile")):
        check(mots, BR.melange_en_mots(terre) == mots, BR.melange_en_mots(terre))
    # Des pelletées entamées : la charge est un mélange, elles ne prennent pas chacune leur place.
    gs = _monde()
    gs[TT.CLE]["sable"][0][2] = 7.0
    _charger(gs)
    un = OO.capacite(gs, J1)
    gs[TT.CLE]["sable"] = [[*TAS, 7.0]]
    _charger(gs)
    check("deux fois 7 cm : une seule place", (un, OO.capacite(gs, J1)) == (11, 11), _obj(gs))
    check("reprise d'un coup", _vider(gs) and "terre" not in _obj(gs))


def test_place():
    print("[la place : outils, broyeur, pelletées]")
    gs = _monde()
    for _ in range(9):
        _charger(gs)
    check("neuf pelletées : trois places d'outils", OO.capacite(gs, J1) == 3)
    for o in ("arrosoir", "secateur"):
        OO.saisir(gs, J1, o)
    refus, v = refus_de_charger(gs, J1, _ou(gs, "sable")[0], TAS), _vig(gs)
    check("trois outils portés : la dixième pelletée est refusée, la raison dite",
          not _charger(gs) and _vig(gs) == v and "des outils" in refus, refus)
    OO.livrer(gs, J1, "scie", "atelier")
    check("… et un quatrième outil aussi", not OO.saisir(gs, J1, "scie")[0])
    OO.poser(gs, J1, "secateur", 10, 10)
    check("un outil posé : elle entre", _charger(gs))

    gs = _monde(avec=("beche",))
    OO.livrer(gs, J1, "broyeur", "atelier")
    check("broyeur pris", OO.saisir(gs, J1, "broyeur")[0])
    n = 0
    while _charger(gs):
        n += 1
    check("avec le broyeur (deux places), huit pelletées puis refus", n == 8, n)
    OO.poser(gs, J1, "broyeur", 10, 10)
    check("sans lui, la neuvième entre", _charger(gs))
    ok, msg = OO.saisir(gs, J1, "broyeur")
    check("dans l'autre sens : neuf pelletées, le broyeur est refusé", not ok and "terre" in msg, msg)
    OO.ramasser_pour(gs, J1, "broyer")
    check("l'automate n'insiste pas, et garde sa bêche",
          OO.objets(gs, J1)["broyeur"]["lieu"] == "jardin" and "beche" in OO.portes(gs, J1))
    _vider(gs)
    check("une pelletée de moins : il monte", OO.saisir(gs, J1, "broyeur")[0]
          and OO.encombrement(gs, J1) <= OO.capacite(gs, J1))


def test_laissee_rangee_cassee():
    print("[laissée, rangée, cassée]")
    gs = _monde()
    _charger(gs)
    charge = {"sable": 15.0}
    check("chargée de terre, elle se laisse", OO.poser(gs, J1, "brouette", 175.0, 175.0)[0]
          and _obj(gs)["terre"] == charge)
    check("laissée, elle se charge et se vide à portée", _charger(gs) and _vider(gs, "sable", LOIN))
    refus, v = refus_de_vider(gs, J1, *_ou(gs, "terre"), LOIN), _vig(gs)
    check("trop loin : refus, Vigueur entière",
          refus == "la brouette est trop loin d'ici" and not _vider(gs) and _vig(gs) == v, refus)
    check("laissée, dix places de terre quoi qu'on porte", OO.capacite(gs, J1) == 2
          and all(_charger(gs) for _ in range(9)) and not _charger(gs))
    OO.saisir(gs, J1, "brouette")
    check("rangée, elle garde sa terre", OO.ranger(gs, J1, "brouette")[0]
          and _obj(gs)["lieu"] == "appentis" and BR.terre_cm(_obj(gs)) == 150.0, _obj(gs))
    check("rangée : on ne la vide pas à distance", "rangée" in
          refus_de_vider(gs, J1, *_ou(gs, "sable"), LOIN))
    OO.saisir(gs, J1, "brouette")
    check("reprise : la même terre", _obj(gs)["terre"] == {"sable": 150.0})

    gs = _monde()
    for _ in range(3):
        _charger(gs)
    ici = (_obj(gs)["x_cm"], _obj(gs)["y_cm"])
    check("elle est venue au tas", ici == (175.0, 175.0), ici)
    _obj(gs)["pieces"]["manche"] = 0.0
    check("cassée : elle ne se charge plus", not _charger(gs)
          and "brancards" in refus_de_charger(gs, J1, _ou(gs, "sable")[0], TAS))
    BR.suivre(gs, J1, "arroser", (800.0, 100.0))
    check("cassée et pleine, elle ne suit plus", (_obj(gs)["x_cm"], _obj(gs)["y_cm"]) == ici)
    check("on la vide sur place, pas au loin", not _vider(gs) and _vider(gs, "sable", LOIN))


def test_vivant():
    print("[plantes et graines du tas]")
    gs = _monde()
    tile, eco = _ou(gs, "sable")
    plante = tile.add_plant(PLANT_CATALOGUE["tomate"], *TAS)
    plante.current_stage = 3
    graine = GrainEnAttente(species="mache", semaine_depot=10, x_cm=160.0, y_cm=160.0)
    tile.grains_en_attente = {TAS: [graine]}
    litiere = sum(p.masse for p in eco.litiere[TAS[0]][TAS[1]])
    _charger(gs)
    check("la plante du tas est déterrée, sa litière reste là", plante not in tile.plants
          and sum(p.masse for p in eco.litiere[TAS[0]][TAS[1]]) > litiere)
    check("les graines aussi", tile.grains_en_attente == {TAS: [graine]}
          and (graine.x_cm, graine.y_cm) == (160.0, 160.0))
    _vider(gs)
    check("aucune n'a voyagé", _ou(gs, "terre")[0].grains_en_attente == {})


def test_sans_brouette():
    print("[sans brouette]")
    gs = _monde(brouette=False)
    v, avant = _vig(gs), copy.deepcopy(gs[TT.CLE])
    check("refus en clair, rien ne bouge", not _charger(gs) and not _vider(gs) and _vig(gs) == v
          and gs[TT.CLE] == avant
          and "pas de brouette" in refus_de_charger(gs, J1, _ou(gs, "sable")[0], TAS))
    check("capacité de base", OO.capacite(gs, J1) == 2)
    check("à la bêche seule, comme avant",
          porter_terre(gs, J1, *_ou(gs, "sable"), TAS, LOIN) and _tas(gs, "sable", LOIN) == 15.0)
    nu = {"tiles": gs["tiles"], "eco": gs["eco"], TT.CLE: gs[TT.CLE]}
    check("monde sans outils incarnés : refus, aucune clé écrite",
          "pas de brouette" in refus_de_charger(nu, J1, _ou(gs, "sable")[0], TAS)
          and OO.CLE not in nu and BR.terre_lisible(nu, J1) is None)


def test_pont():
    print("[au pont]")
    srv = SimServer()
    with contextlib.redirect_stdout(sys.stderr):
        srv.cmd_init({"config": "full", "seed": 42})
    gs = srv.engine.game_state
    j = gs["current_player"]
    V.ensure_player(gs, j)["courante"] = 1000.0
    for o in ("beche", "brouette"):
        OO.livrer(gs, j, o, "abri")
        OO.saisir(gs, j, o)

    def agir(verbe, tuile, p, **params):
        V.ensure_player(gs, j)["courante"] = 100.0
        return srv.cmd_action({"verb": verbe, "target": {"tile": tuile, "r": p[0], "c": p[1]},
                               "params": params})

    def brouette(rep):
        return next(o for o in rep["snapshot"]["player"]["outils"] if o["id"] == "brouette")

    def total():
        return (sum(e.altitude.total() for e in gs["eco"].values())
                + BR.terre_cm(OO.objets(gs, j)["brouette"]))

    a, b = gs["tiles"][0], gs["tiles"][-1]
    # Le premier endroit où la bêche entre, sur chaque bout du jardin.
    p = next((r, c) for r in range(a.grid_rows) for c in range(a.grid_cols)
             if agir("creuser", a.tile_id, (r, c))["result"]["applied"])
    r_tas, c_tas = gs["trous"][a.tile_id][0][3:5]
    avant = total()
    rep = agir("porter_terre", a.tile_id, (r_tas, c_tas), vers="brouette")
    check("chargée : le message dit le mélange", rep["result"]["applied"]
          and "dans la brouette : rien que" in rep["result"]["message"], rep["result"])
    t = brouette(rep).get("terre")
    check("clé `terre` de l'objet, capacité 11", t is not None and t["pelletees"] == 1
          and t["libre"] == 9 and list(t["sortes"]) == [a.soil_type]
          and rep["snapshot"]["player"]["capacite_outils"] == 11, t)
    rep = agir("porter_terre", b.tile_id, (4, 4), depuis="brouette")
    check("versée à l'autre bout du jardin", rep["result"]["applied"]
          and "terre" not in brouette(rep), rep["result"])
    check("elle a suivi", (brouette(rep)["x_cm"], brouette(rep)["y_cm"])
          == (b.origin_x_cm + 225.0, b.origin_y_cm + 225.0))
    check("total du monde constant", abs(total() - avant) < 1e-9)
    rep = agir("porter_terre", b.tile_id, (4, 4), depuis="brouette")
    check("vide : refus au pont, sans coût", not rep["result"]["applied"]
          and rep["result"]["cost"] == 0.0 and "pas de terre" in rep["result"]["message"], rep["result"])
    rep = agir("porter_terre", b.tile_id, (4, 4), r=2, c=2)
    check("la bêche seule reste sur sa tuile, comme au ④ c", rep["result"]["applied"], rep["result"])

    tas = gs[TT.CLE][b.tile_id][0]
    agir("porter_terre", b.tile_id, tuple(tas[:2]), vers="brouette")
    OO.poser(gs, j, "brouette", 1000.0, 1700.0)
    charge = copy.deepcopy(OO.objets(gs, j)["brouette"]["terre"])
    with contextlib.redirect_stdout(sys.stderr):
        for _ in range(10):
            srv.cmd_step_week({})
    check("dix semaines dehors : la même terre", OO.objets(gs, j)["brouette"]["terre"] == charge)


if __name__ == "__main__":
    for t in (test_dix_pelletees, test_melange, test_place, test_laissee_rangee_cassee,
              test_vivant, test_sans_brouette, test_pont):
        t()
    ok = all(c for _, c in _results)
    print(f"\n[test_terre_brouette] {'PASS' if ok else 'FAIL'} "
          f"({sum(c for _, c in _results)}/{len(_results)})")
    sys.exit(0 if ok else 1)
