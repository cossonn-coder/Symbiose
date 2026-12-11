"""Banc de calibrage usure ② : seed full, 104 semaines. Sécateur rangé + 5 coupes/sem ;
arrosoir et bêche laissés dehors, bêche utilisée 5 fois/sem (becher)."""
import contextlib, sys
sys.path.insert(0, ".")
from tools.simserver.server import SimServer
from sim import outils_objets as OO, outils_usure as OU
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 42
srv = SimServer()
with contextlib.redirect_stdout(sys.stderr):
    srv.cmd_init({"config": "full", "seed": seed})
gs = srv.engine.game_state
J = gs["current_player"]
objs = OO.objets(gs, J)
objs["secateur"].update(lieu="atelier", x_cm=None, y_cm=None)
evts = {}
def note(k, w):
    evts.setdefault(k, w)
for w in range(104):
    for _ in range(5):
        OU.user_au_geste(gs, J, "tailler")
        OU.user_au_geste(gs, J, "becher")
    with contextlib.redirect_stdout(sys.stderr):
        srv.cmd_step_week({})
    s, a, b = objs["secateur"]["pieces"], objs["arrosoir"]["pieces"], objs["beche"]["pieces"]
    if s["lame"] < OU.SEUIL_EMOUSSE: note("secateur emousse (range, 5/sem)", w + 1)
    if a["metal"] < OU.SEUIL_ROUILLE: note("arrosoir rouille (dehors)", w + 1)
    if b["metal"] < OU.SEUIL_ROUILLE: note("beche rouille (dehors)", w + 1)
    if b["lame"] < OU.SEUIL_EMOUSSE: note("beche emoussee (dehors, 5/sem)", w + 1)
    if b["manche"] < OU.SEUIL_MANCHE_USE: note("beche manche_use", w + 1)
    if b["manche"] <= 0: note("beche manche_casse", w + 1)
    if (w + 1) in (13, 26, 52, 104):
        print("sem", w + 1, "start_week", gs["week"], "sec", s, "arr", a, "bec", b)
for k, v in evts.items():
    print(f"{k}: semaine {v}")
