import sys; sys.path.insert(0,'.')
from collections import defaultdict
from tools.simserver.server import SimServer
from tools.simserver.chronique import _cle
from sim.reproduction import is_seed_bearing, graine_fertile, recrue_par_fruits
from sim.engine.mortalite import MortaliteMixin as M
from fields.grids import GridField
G=defaultdict(lambda: defaultdict(float)); orig=M._reproduction
def rep(self,tile,eco,week,*a,**k):
    occ=set()
    for p in tile.plants:
        if p.is_alive: occ.update(p.root_plots); occ.add(p.position)
    for p in tile.plants:
        c=p.plant_class
        if not p.is_alive or c.life_cycle!='perennial' or hasattr(c,'age_curve') or c.archetype is not None: continue
        g=G[_cle(p)]; g['sem']+=1
        if not is_seed_bearing(p): continue
        g['mure']+=1; g['taux']+=p.taux_graines(); g['fec']+=p.fecondation; r=p.taux_graines()*p.fecondation; g['attendu']+=r
        if recrue_par_fruits(c): g['via_fruits']+=1
        if r>0:
            lib=[eco.lumiere.at_plot(*q) for q in tile.plots_within_radius(*p.position,4) if tile.is_valid_plot(*q) and q not in occ]
            g['sem_r']+=1; g['libres']+=len(lib); g['clairs']+=sum(l>.35 for l in lib); g['attendu_place']+=r*(max(lib,default=0)>.35)
    return orig(self,tile,eco,week,*a,**k)
M._reproduction=rep
s=SimServer(); s.cmd_init({"config":"full","seed":42})
for _ in range(78): s.cmd_step_week({})
print("espèce | sem·plante mûres taux_graines_moy fécondation_moy | graines attendues, avec place | plots libres / clairs moyens")
for e,g in sorted(G.items()):
    m=g['mure'] or 1; n=g['sem_r'] or 1
    print(f"{e:12} {g['sem']:.0f} {g['mure']:.0f} taux {g['taux']/m:.4f} fec {g['fec']/m:.3f} | {g['attendu']:.2f} {g['attendu_place']:.2f} | {g['libres']/n:.1f}/{g['clairs']/n:.1f} fruits={g['via_fruits']:.0f}")
