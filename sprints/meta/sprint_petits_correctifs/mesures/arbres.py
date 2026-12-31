import sys,collections
sys.path.insert(0,'/home/nico/Nextcloud/projects/symbiose/data/code'); sys.dont_write_bytecode=True
from tools.simserver.server import SimServer
from sim.reproduction import recrue_par_fruits, is_seed_bearing
import sim.engine.passe_vivant as PV
g=int(sys.argv[1]); s=SimServer(); s.cmd_init({"config":"full","seed":g}); gs=s.engine.game_state
ar=[(t,p) for t in gs['tiles'] for p in t.plants if recrue_par_fruits(p.plant_class) and p.name not in('Fraisier','Framboisier')]
print(g,[(t.tile_id,p.name,round(p.age_years,1),p.current_stage,p.plant_class.maturity_years) for t,p in ar],flush=True)
C=collections.defaultdict(collections.Counter)
o=PV.est_phase_recolte; ph=[False]
def f(*a):
    r=o(*a)
    if r and ph[0]!=gs['week']:
        ph[0]=gs['week']
        for t,p in ar:
            c=C[p.name]; c['sem récolte']+=1; c['vivant']+=p.is_alive; c['porte-graine']+=bool(is_seed_bearing(p)); c['fécondé']+=p.fecondation>0; c['fruits']+=bool(p.fruits); c['les deux']+=bool(is_seed_bearing(p) and p.fecondation>0)
    return r
PV.est_phase_recolte=f
for i in range(52): s.cmd_step_week({})
for k,v in C.items(): print(g,k,dict(v))
