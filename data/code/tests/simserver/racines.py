"""
SYMBIOSE — tests/simserver/racines.py
Section 32 : les RACINES au pont (sous-sol commun ⑤, protocole 0.6.51).

`plants[].nourriture`, toujours ; `plants[].parcelles` et la clé `sous_sol` sur la seule
option d'init `sous_sol`. On vérifie la forme, la valeur (celle que la croissance a lue),
et que demander le sous-sol ne change ni le jardin ni le reste du snapshot.
"""
import contextlib
import io

from fields.sous_sol import etages_de, racines_de, sous_sol_du_monde
from fields.sous_sol.cellules import TERRE_HORS_TUILE
from sim.nutrition_plante import nutrition_plante
from tools.simserver.server import SimServer

from .harness import check, ServerProc

_SUR_OPTION = ("parcelles", "sous_sol")


def _sans_option(snap: dict) -> dict:
    """Le snapshot privé des deux clés de l'option et des chronos."""
    return {**{k: v for k, v in snap.items() if k not in ("perf", *_SUR_OPTION)},
            "plants": [{k: v for k, v in p.items() if k not in _SUR_OPTION}
                       for p in snap["plants"]]}


def _vivantes(snap: dict) -> list:
    return [p for p in snap["plants"] if not p["dead"]]


def test_racines_pont():
    print("[racines au pont — sous-sol commun ⑤, 0.6.51]")
    sans, avec = ServerProc(), ServerProc()
    for s, options in ((sans, {}), (avec, {"sous_sol": True})):
        s.send(cmd="init", seed=42, config="full", **options)
    premier = sans.send(cmd="snapshot")["snapshot"]
    check("avant le premier tick : la clé existe, nulle",
          all(p.get("nourriture", 0) is None for p in _vivantes(premier)))
    check("un pot est lu sur sa terre, dès l'ouverture",
          all(set(p["nourriture"]) == {"n", "p", "k"}
              for c in premier["containers"] for p in c["plants"]))
    pareils = True
    for _ in range(12):
        a = sans.send(cmd="step_week")["snapshot"]
        b = avec.send(cmd="step_week")["snapshot"]
        pareils &= a.keys() | {"sous_sol"} == b.keys() and _sans_option(a) == _sans_option(b)
    check("avec ou sans l'option : même jardin, douze semaines", pareils)
    check("sans l'option : ni `parcelles` ni `sous_sol`",
          "sous_sol" not in a and not any("parcelles" in p for p in a["plants"]))

    nourries = [p["nourriture"] for p in _vivantes(b) if p["nourriture"]]
    check("trois parts entre 0 et 1, pour presque toutes les plantes",
          len(nourries) > 0.9 * len(_vivantes(b)) and all(
              set(n) == {"n", "p", "k"} and all(0.0 <= v <= 1.0 for v in n.values())
              for n in nourries), f"{len(nourries)} plantes sur {len(_vivantes(b))}")

    monde = avec.send(cmd="init", seed=42, config="full", sous_sol=True)["world"]
    b = avec.send(cmd="step_week")["snapshot"]
    x0, y0, x1, y1 = (v // 50 for v in monde["house"]["footprint_cm"])
    tuiles = {(t["origin_y_cm"] // 50 + r, t["origin_x_cm"] // 50 + c)
              for t in monde["tiles"] for r in range(t["rows"]) for c in range(t["cols"])}
    hors = {(l, c): genre for l, c, genre in b["sous_sol"]}
    racines = {tuple(q) for p in _vivantes(b) for q in p["parcelles"]}
    check("chaque plante a ses parcelles", all(p["parcelles"] for p in _vivantes(b)))
    check("jamais sous la maison",
          not any(y0 <= l < y1 and x0 <= c < x1 for l, c in racines))
    check("hors tuile = ce que dit `sous_sol`, avec un type de terre connu",
          hors and racines - tuiles <= set(hors) and not set(hors) & tuiles
          and set(hors.values()) <= set(TERRE_HORS_TUILE), f"{len(hors)} cellules")
    check("des racines passent sous l'allée", "allee" in hors.values())
    for s in (sans, avec):
        s.send(cmd="quit")
        check("quit racines → exit 0", s.close() == 0)

    # La part montrée = celle que le tick a gardée pour la croissance. Un ligneux pousse
    # APRÈS cette mesure, dans le même tick : ses racines vont alors un peu plus loin, et
    # refaire la mesure goûterait une autre terre. On la refait donc sur les plantes dont
    # les racines n'ont pas bougé, et avec les champignons d'avant, qui avancent après elle.
    # Bouger, c'est aussi glisser d'un étage à l'autre : une plante en manque le fait juste après
    # la mesure (les consoudes de l'ouverture, depuis qu'elles sont sur la tuile O).
    srv = SimServer()
    srv.cmd_init({"config": "full", "seed": 7})
    gs = srv.engine.game_state
    avant = {id(p): (list(racines_de(p, gs["eco"][t.tile_id])), etages_de(p))
             for t in gs["tiles"] for p in t.plants}
    reseaux = {tid: dict(e.reseaux) for tid, e in gs["eco"].items()}
    reseaux_hors = [(h, h["reseaux"]) for h in sous_sol_du_monde(gs).hors]
    with contextlib.redirect_stderr(io.StringIO()):
        snap = srv.cmd_step_week({})["snapshot"]
    for tid, e in gs["eco"].items():
        e.reseaux = reseaux[tid]
    for h, d_avant in reseaux_hors:
        h["reseaux"] = d_avant
    par_place = {(p["tile"], p["species"], p["x_cm"], p["y_cm"]): p["nourriture"]
                 for p in _vivantes(snap)}
    immobiles = [(t.tile_id, p) for t in gs["tiles"] for p in t.plants
                 if p.is_alive and p.nutrition_sentie and p.nutrition_sentie[2]
                 and (list(racines_de(p, gs["eco"][t.tile_id])), etages_de(p)) == avant.get(id(p))]
    ecarts = [(p.name, part, vu) for tid, p in immobiles
              for part, vu in zip(nutrition_plante(p, gs["eco"][tid])[2],
                                  par_place[(tid, p.plant_class.__name__,
                                             p.x_cm, p.y_cm)].values())
              if abs(part - vu) > 0.0006]
    check("la part montrée est celle du sol juste servi",
          len(immobiles) > 100 and not ecarts, f"{len(immobiles)} plantes, {ecarts[:3]}")
