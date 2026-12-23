"""Le parasite mord-il ? Même jardin, parasite partout (0,6) ou nulle part ; un hôte sur deux affaibli de force au départ (réserves et feuillage)."""
import sys
g, plein = int(sys.argv[1]), float(sys.argv[2]); faible = sys.argv[3] == "faible"
sys.argv = ["x", "sol", "reseaux", "allee", "fiches"]
import proto_sol as PS
from tools.profile_monde import _build_engine_full
import sim.engine.racines as Ra
m = _build_engine_full(g); PS.installer(m, {"sol", "reseaux", "allee", "fiches"})
hotes = [p for t in m.tiles for p in t.plants if Ra.est_hote(p)]
vu = 0
for w in range(40):
    if faible and w == 14:
        for p in hotes:
            if p.is_alive: p.reserves *= .1
    PS.G["myc"][1] = {i: plein for i in range(PS.G["nt"])} if plein else {}
    m.tick_semaine()
    vu += sum(Ra.faiblesse(p) > 0 for p in hotes if p.is_alive)
v = [p for p in hotes if p.is_alive]
print(g, "parasite", plein, "affaiblis" if faible else "laissés", "| hôtes %d vivants %d | semaines-arbres faibles %d | vitalité %.3f réserves %.3f" % (len(hotes), len(v), vu, sum(p.vitalite for p in v)/max(1,len(v)), sum(getattr(p,'reserves',0) for p in v)/max(1,len(v))))
