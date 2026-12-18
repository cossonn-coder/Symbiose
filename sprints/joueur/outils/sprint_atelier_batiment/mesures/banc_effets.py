"""Banc ATELIER BÂTI ② — l'EFFET au milieu, mesuré (un tronçon inerte n'est pas un succès).

Deux runs du même monde `full`, seed 42 : TÉMOIN (aucun Atelier) et ATELIER (posé en
semaine 10, façade sud, puis 1 an). On compare LES MÊMES plots dans les deux runs
(différence de champ, toutes autres choses égales), moyennés sur les semaines où
l'Atelier est bâti. Coût de tick : moyenne par semaine, mêmes semaines, mêmes runs.

Usage (depuis data/code/) :
  python3 ../../sprints/joueur/outils/sprint_atelier_batiment/mesures/banc_effets.py
"""
import contextlib
import math
import os
import statistics
import sys
import time

sys.path.insert(0, os.getcwd())
from sim import atelier_batiment as AB                     # noqa: E402
from sim.actions.deblocage import marquer_evenement        # noqa: E402
from tests.test_atelier_batiment import J, _perches, _srv   # noqa: E402

SEMAINE_POSE, DUREE = 10, 52


def _site_centre(gs):
    """Emprise libre (sud) la plus proche du CENTRE d'une tuile, 3 plots de marge
    au nord (zones de mesure). Déterministe (ordre des tuiles, puis distance)."""
    rows, cols = AB.dimensions(0)
    best = None
    for t in gs["tiles"]:
        eco = gs["eco"][t.tile_id]
        for r0 in range(3, t.grid_rows - rows - 1):
            for c0 in range(0, t.grid_cols - cols + 1):
                plots = AB.plots_de(r0, c0, rows, cols)
                if AB._obstacle(gs, t, eco, plots) is not None:
                    continue
                d = abs(r0 + rows / 2 - t.grid_rows / 2) + abs(c0 + cols / 2 - t.grid_cols / 2)
                if best is None or d < best[0]:
                    best = (d, t, eco, (c0 + cols / 2) * 50.0, (r0 + rows / 2) * 50.0, plots)
    return best[1:]


def _run(avec: bool, site=None):
    srv, gs = _srv(42)
    eng = srv.engine
    with contextlib.redirect_stdout(sys.stderr):
        for _ in range(SEMAINE_POSE):
            eng.tick_semaine()
    t = None
    if avec:
        marquer_evenement(gs, J, AB.MARQUEUR_PERMIS)
        _perches(gs)
        t, eco, x, y, _ = site or _site_centre(gs)
        t = next(tt for tt in gs["tiles"] if tt.tile_id == t.tile_id)
        ok, msg = AB.poser_atelier(gs, J, t, gs["eco"][t.tile_id], x, y, 0)
        assert ok, msg
    series, durees = [], []
    with contextlib.redirect_stdout(sys.stderr):
        for _ in range(DUREE):
            t0 = time.perf_counter()
            eng.tick_semaine()
            durees.append(time.perf_counter() - t0)
            series.append(_releve(gs))
    return gs, series, durees


ZONES = {}   # rempli après la pose : nom → (tile_id, [(r, c)])


def _releve(gs):
    out = {}
    for nom, (tid, plots) in ZONES.items():
        eco = gs["eco"][tid]
        champ = {"lum": eco.lumiere, "hum": eco.humidite, "vent": eco.vent}
        k, f = nom.split(":")
        if k == "osmie":
            pf = eco.populations.get("osmie")
            out[nom] = statistics.fmean(pf.at_plot(r, c) for r, c in plots) if pf else 0.0
        else:
            out[nom] = statistics.fmean(champ[k].at_plot(r, c) for r, c in plots)
    return out


def main():
    # Site choisi sur une copie de l'état en semaine 10 (même choix dans les 2 runs).
    srv, gs = _srv(42)
    with contextlib.redirect_stdout(sys.stderr):
        for _ in range(SEMAINE_POSE):
            srv.engine.tick_semaine()
    t, eco, x, y, plots = _site_centre(gs)
    r0, c0, rows, cols = AB.emprise(t, x, y, 0)
    R, C = t.grid_rows, t.grid_cols
    ok = lambda rc: 0 <= rc[0] < R and 0 <= rc[1] < C and rc not in plots
    ligne = lambda r: [p for p in ((r, c) for c in range(c0, c0 + cols)) if ok(p)]
    nx, ny = (c0 + cols / 2) * 50.0, (r0 + rows) * 50.0   # bûches : milieu façade sud
    pres = [(r, c) for r in range(R) for c in range(C)
            if ok((r, c)) and math.hypot((c + .5) * 50 - nx, (r + .5) * 50 - ny) < 200]
    loin = [(r, c) for r in range(R) for c in range(C)
            if ok((r, c)) and math.hypot((c + .5) * 50 - nx, (r + .5) * 50 - ny) > 300]
    tid = t.tile_id
    ZONES.update({
        "lum:nord (1 plot)": (tid, ligne(r0 - 1)), "lum:sud (1 plot)": (tid, ligne(r0 + rows)),
        "lum:nord (3 plots)": (tid, ligne(r0 - 3)),
        "hum:égout (gouttière sud)": (tid, ligne(r0 + rows)),
        "hum:nord (témoin de bord)": (tid, ligne(r0 - 1)),
        "vent:anneau 1 plot": (tid, ligne(r0 - 1) + ligne(r0 + rows)),
        "osmie:< 2 m des bûches": (tid, pres), "osmie:> 3 m (hors rayon)": (tid, loin),
    })
    print(f"# Site {tid} r0={r0} c0={c0} ({rows}×{cols}), façade sud ; "
          f"pose semaine {SEMAINE_POSE}, {DUREE} semaines [n=1 seed 42, monde full]")
    _, sa, da = _run(False)
    gsb, sb, db = _run(True)
    bati = [i for i in range(DUREE) if i >= AB.SEMAINES_CHANTIER]   # semaines bâties
    print(f"{'zone':32s} {'témoin':>8s} {'atelier':>8s} {'écart':>8s}")
    for nom in ZONES:
        a = statistics.fmean(sa[i][nom] for i in bati)
        b = statistics.fmean(sb[i][nom] for i in bati)
        print(f"{nom:32s} {a:8.4f} {b:8.4f} {b - a:+8.4f}")
    ma, mb = statistics.median(da), statistics.median(db)
    print(f"tick médian : témoin {ma:.2f} s, atelier {mb:.2f} s, "
          f"{(mb / ma - 1) * 100:+.1f} % [VM, n={DUREE} sem., charge {os.getloadavg()[0]:.2f}]")


if __name__ == "__main__":
    main()
