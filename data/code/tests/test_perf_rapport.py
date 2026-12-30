"""
SYMBIOSE — tests/test_perf_rapport.py
Rapport perf recentré (D147 ①) : ticks propres / contaminés, deux classements qui ne
s'éjectent pas, fenêtre d'un an, espèces compressées.

Lancement (depuis data/code/) : python3 -m tests.test_perf_rapport
"""
from __future__ import annotations

import json

from tools.simserver import perf_fenetre as pf
from tools.simserver.perf_fenetre import SuiviTicks, contamine, p95
from tools.simserver.server import SimServer


def check(nom, ok, detail=""):
    print(f"  {'OK ' if ok else 'ÉCHEC'} {nom} {detail}")
    assert ok, nom


def _sonde(cpu_ms, charge=None):
    return {"cpu_ms": cpu_ms,
            "machine": None if charge is None else {"charge_pct": charge}}


def test_contamine_bornes():
    check("attente 24 % → propre", not contamine(1000.0, _sonde(760.0, 10)))
    check("attente 26 % → contaminé", contamine(1000.0, _sonde(740.0, 10)))
    check("charge 84 % → propre", not contamine(1000.0, _sonde(1000.0, 84)))
    check("charge 85 % → contaminé", contamine(1000.0, _sonde(1000.0, 85)))
    check("machine None : seule l'attente juge (propre)",
          not contamine(1000.0, _sonde(900.0)))
    check("machine None : seule l'attente juge (contaminé)",
          contamine(1000.0, _sonde(500.0)))
    check("sans sonde → propre", not contamine(1000.0, None))


def test_classements_separes():
    """5 contaminés longs puis 2 propres courts : les 2 propres restent."""
    suivi = SuiviTicks()
    # Le dump appelle `diagnostic(engine…)` : on le neutralise, seul le tri compte ici.
    for wt in (suivi.propres, suivi.contamines):
        wt.persister = False
    import tools.simserver.perf as perf
    vrai = perf.diagnostic
    perf.diagnostic = lambda engine, ms, mesure=None: {"ms_tick": ms, "week": 1}
    try:
        for ms in (9000.0, 8000.0, 7000.0, 6000.0, 5000.0):
            suivi.consider(ms, None, _sonde(ms * 0.3))
        for ms in (120.0, 110.0):
            suivi.consider(ms, None, _sonde(ms))
    finally:
        perf.diagnostic = vrai
    check("2 propres gardés", [d["ms_tick"] for d in suivi.propres.dumps] == [120.0, 110.0],
          suivi.propres.dumps)
    check("3 pires contaminés", [d["ms_tick"] for d in suivi.contamines.dumps]
          == [9000.0, 8000.0, 7000.0])
    st = suivi.stats_fenetre()
    check("fenêtre : 7 ticks dont 5 contaminés",
          st["toutes"]["n"] == 7 and st["contamines"] == 5, st)
    check("fenêtre : médiane des propres", st["propres"]["mediane_ms"] == 115.0, st)


def test_p95_et_fenetre_bornee():
    check("p95 de 1..100 = 95", p95([float(i) for i in range(100, 0, -1)]) == 95.0)
    check("p95 de 1..52 = 50 (rang ceil(49,4))", p95([float(i) for i in range(1, 53)]) == 50.0)
    check("p95 d'un seul = lui-même", p95([7.0]) == 7.0)
    check("p95 vide = None", p95([]) is None)
    suivi = SuiviTicks()
    for i in range(60):
        suivi.fenetre.append((float(i), False))
    check("fenêtre bornée à 52", len(suivi.fenetre) == pf.FENETRE_TICKS)


def test_rapport_serveur():
    srv = SimServer()
    srv.cmd_init({"config": "full", "seed": 42})
    for _ in range(4):
        assert srv.cmd_step_week({}).get("ok")
    rep = srv.cmd_perf_report({})
    check("rapport sérialisable", bool(json.dumps(rep)))
    check("clés D147 présentes", all(k in rep for k in (
        "fenetre", "propres", "contamines", "worst", "annees", "current", "chronique")),
          sorted(rep))
    mem = rep["memoire"]
    check("mémoire du moment, sous le pic", 0 < mem["actuelle_mo"] <= mem["pic_mo"] + 1, mem)
    check("listes comptées : la banque de départ, pas de journal d'automate",
          mem["listes"]["player_seed_bank"] == srv.engine.game_state["player_seed_bank"].count()
          > 0 and mem["listes"]["automate_journal"] == 0
          and mem["listes"]["journal"] > 0, mem["listes"])
    srv.engine.game_state["automate_journal"] = [{}, {}, {}]
    check("journal de l'automate compté", srv.cmd_perf_report({})["memoire"]["listes"][
        "automate_journal"] == 3)
    check("worst = propres", rep["worst"] == rep["propres"])
    n_p, n_c = len(rep["propres"]), len(rep["contamines"])
    check("classements bornés à 3 et alimentés", n_p <= 3 and n_c <= 3 and n_p + n_c >= 3,
          (n_p, n_c))
    check("fenêtre : 4 ticks", rep["fenetre"]["toutes"]["n"] == 4, rep["fenetre"])
    cur = rep["current"]
    check("espèces compressées", "par_espece" not in cur and len(cur["dominantes"]) <= 3
          and cur["n_especes"] >= len(cur["dominantes"]), cur["dominantes"])


if __name__ == "__main__":
    test_contamine_bornes()
    test_classements_separes()
    test_p95_et_fenetre_bornee()
    test_rapport_serveur()
    print("tout vert")
