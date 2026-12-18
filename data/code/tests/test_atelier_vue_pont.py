"""
SYMBIOSE — tests/test_atelier_vue_pont.py
Pont de la VUE de l'Atelier bâti (sprint ATELIER BÂTI ③, protocole 0.6.42) :
  [1] `sonder_atelier` = le verdict de `poser_atelier`, sans rien dépenser
      (balayage de points : même acceptation, même message) ;
  [2] `player.atelier.semaines` suit le chantier (1, 2, 3, puis bâti sans clé) ;
  [3] `debug_atelier` : lettre, puis perches + permis ; la pose devient possible.

Lancement : `cd data/code && python3 -m tests.test_atelier_vue_pont`.
"""
from __future__ import annotations

import contextlib
import sys

from sim import atelier_batiment as AB
from sim import quetes as Q
from sim import vigueur as V
from tests.test_atelier_batiment import _perches, _site, _srv, check, _results

J = "joueur_1"


def test_sonder():
    print("\n[1] sonder_atelier = verdict de poser_atelier, lecture pure")
    srv, gs = _srv()
    rep = srv.cmd_sonder_atelier({"tile": gs["tiles"][0].tile_id, "x_cm": 200, "y_cm": 200})
    check("sans permis : refus dit par le moteur", rep["ok"] and not rep["possible"]
          and "personne" in rep["message"], rep)
    AB_marquer(gs)
    _perches(gs)
    t, _eco, x, y, _plots = _site(gs, 0)
    ok = srv.cmd_sonder_atelier({"tile": t.tile_id, "x_cm": x, "y_cm": y, "orientation": 0})
    check("site libre : possible + rect 300×200", ok["possible"]
          and ok["rect"]["x1_cm"] - ok["rect"]["x0_cm"] == 300, ok)
    check("rien n'est dépensé ni posé", AB.lire(gs, J) is None
          and AB.perches_disponibles(gs, J) >= AB.N_PERCHES)
    # Balayage : un refus sondé = le même refus à la pose (un refus ne dépense rien,
    # la pose est donc rejouable sur l'état réel) ; le premier « possible » se pose.
    accords, n, possible = 0, 0, None
    for tile in gs["tiles"][:3]:
        for o in range(4):
            for k in range(6):
                xs, ys = 60.0 + 170.0 * k, 90.0 + 130.0 * ((k + o) % 6)
                sonde = sonder_brut(srv, tile.tile_id, xs, ys, o)
                n += 1
                if sonde["possible"]:
                    accords += 1
                    possible = possible or (tile, xs, ys, o)
                    continue
                fait, msg = AB.poser_atelier(gs, J, tile, gs["eco"][tile.tile_id], xs, ys, o)
                accords += int(not fait and msg == sonde["message"])
    check("refus sondé == refus de la pose sur tout le balayage", accords == n, f"{accords}/{n}")
    tile, xs, ys, o = possible
    fait, msg = AB.poser_atelier(gs, J, tile, gs["eco"][tile.tile_id], xs, ys, o)
    check("« possible » sondé → la pose passe", fait, msg)

def AB_marquer(gs):
    from sim.actions.deblocage import marquer_evenement
    marquer_evenement(gs, J, AB.MARQUEUR_PERMIS)


def sonder_brut(srv, tile_id, x, y, o):
    return srv.cmd_sonder_atelier({"tile": tile_id, "x_cm": x, "y_cm": y, "orientation": o})


def test_semaines():
    print("\n[2] semaines de chantier exposées à la vue")
    srv, gs = _srv()
    AB_marquer(gs)
    _perches(gs)
    t, _eco, x, y, _ = _site(gs, 1)
    srv.cmd_poser_atelier({"tile": t.tile_id, "x_cm": x, "y_cm": y, "orientation": 1})
    vus = []
    for _ in range(4):
        at = srv.cmd_snapshot({})["snapshot"]["player"]["atelier"]
        vus.append((at["etat"], at.get("semaines")))
        with contextlib.redirect_stdout(sys.stderr):
            srv.cmd_step_week({})
    check("chantier 1 → 2 → 3 → bâti (sans semaines)",
          vus == [("chantier", 1), ("chantier", 2), ("chantier", 3), ("bati", None)], vus)


def test_debug():
    print("\n[3] debug_atelier : lettre, puis perches + permis")
    srv, gs = _srv()
    r1 = srv.cmd_debug_atelier({})
    check("1ʳᵉ pression : la lettre est posée", "lettre_atelier_gaston" in gs.get(Q.CLE_QUETES, {})
          and not r1["snapshot"]["player"]["atelier"]["permis"], r1["result"]["message"])
    r2 = srv.cmd_debug_atelier({})
    at = r2["snapshot"]["player"]["atelier"]
    check("2ᵉ pression : permis + perches prêtes", at["permis"] and at["perches"], at)
    check("lettre close", Q.est_accomplie(gs, "lettre_atelier_gaston"))
    t, _eco, x, y, _ = _site(gs, 0)
    V.ensure_player(gs, J)["courante"] = 100.0
    rep = srv.cmd_poser_atelier({"tile": t.tile_id, "x_cm": x, "y_cm": y, "orientation": 0})
    check("la pose passe ensuite", rep["result"]["applied"], rep["result"]["message"])
    srv.cmd_demonter_atelier({})
    r3 = srv.cmd_debug_atelier({})
    check("3ᵉ pression : les perches reviennent", r3["snapshot"]["player"]["atelier"]["perches"])


if __name__ == "__main__":
    for fn in (test_sonder, test_semaines, test_debug):
        fn()
    ok = sum(1 for _, r in _results if r)
    print(f"\n{'=' * 60}\nRÉSULTAT : {ok}/{len(_results)} vérifications passées\n{'=' * 60}")
    sys.exit(0 if ok == len(_results) else 1)
