# Un arbre de 2 ans en pot (20 L), repiqué en juin par la vraie fonction : survit-il un an ?
import sys
sys.path.insert(0,'/home/nico/Nextcloud/projects/symbiose/data/code'); sys.dont_write_bytecode=True
from tools.simserver.server import SimServer
from plants.catalogue import PERENNIAL_CATALOGUE as P
from world.container import make_container
from sim.monde_complet import planter_dans, pre_croitre
from sim.actions import repiquer
from sim import vigueur
g=int(sys.argv[1]); s=SimServer(); s.cmd_init({"config":"full","seed":g}); gs=s.engine.game_state
pl=gs['current_player']; V=vigueur.ensure_player(gs,pl); suivi=[]
libre=[(t,r,c) for t in gs['tiles'] if t.tile_id in('S','N','O') for r in range(1,gs['eco'][t.tile_id].rows-1,3) for c in range(1,gs['eco'][t.tile_id].cols-1,4) if t.is_valid_plot(r,c) and not any(p.position==(r,c) for p in t.plants)]
import itertools
libre.sort(key=lambda x:-gs['eco'][x[0].tile_id].lumiere.at_plot(x[1],x[2]))
for k,(t,r,c) in zip(P,libre):
    ctn=make_container("pot","terreau",20.0,1000.,1500.,container_id="j_"+k)
    p=planter_dans(ctn,P[k]); pre_croitre(p,g,2.0); p.age_years=2.0
    gs['containers'].append(ctn); suivi.append((k,ctn,p,t,r,c))
for w in range(2): s.cmd_step_week({})
for k,ctn,p,t,r,c in suivi:
    V['courante' if 'courante' in V else 'current']=100.
    print(g,k,'en pot 2 sem: vivant',p.is_alive,'| repiqué:',repiquer(gs,pl,ctn,t,r,c),t.tile_id,(r,c))
for w in range(52): s.cmd_step_week({})
print(g,'un an après',[(k,'vivant' if p.is_alive else 'MORT',round(p.vitalite,2),round(p.age_years,1)) for k,_,p,*_ in suivi])
