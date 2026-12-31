# Un trou de bêche se remplit-il ? Mêmes parcelles, avec et sans trou (coups = 0, 1, 2), 1 an.
import sys
sys.path.insert(0,'/home/nico/Nextcloud/projects/symbiose/data/code'); sys.dont_write_bytecode=True
from tools.simserver.server import SimServer
from sim.trous import marquer_trou
from fields.ecofields.constants import CREUSER_DELTA, SEUIL_FLAQUE
g,coups=int(sys.argv[1]),int(sys.argv[2])
s=SimServer(); s.cmd_init({"config":"full","seed":g}); gs=s.engine.game_state
P=[(2,2),(2,5),(4,3)]; sol={t.tile_id:t.soil_type for t in gs['tiles']}
for t,e in gs['eco'].items():
    for p in P:
        for _ in range(coups): e.altitude.set(*p,max(0.,e.altitude.at_plot(*p)-CREUSER_DELTA))
        if coups: marquer_trou(gs,e,*p)
H={(t,p):[] for t in gs['eco'] for p in P}
for w in range(52):
    s.cmd_step_week({})
    for (t,p),h in H.items(): h.append(gs['eco'][t].eau_surface.at_plot(*p))
for t in gs['eco']:
    print(g,coups,t,sol[t],'semaines en eau par trou',[sum(x>SEUIL_FLAQUE for x in H[t,p]) for p in P],'lame max',[round(max(H[t,p]),2) for p in P])
