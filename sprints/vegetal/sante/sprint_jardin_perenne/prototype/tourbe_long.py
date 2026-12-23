import sys; sys.path.insert(0,'.')
from tools.simserver.server import SimServer
from tools.simserver.chronique import _cle
import sim.engine.croissance as Cr
from collections import deque
s=SimServer(); s.cmd_init({"config":"full","seed":int(sys.argv[1])}); g=s.engine.game_state
t=next(t for t in g["tiles"] if t.tile_id=="NE"); f=[p for p in t.plants if _cle(p) in('sphaigne','drosera')]; H={id(p):deque(maxlen=60) for p in f}
sb=Cr.semaine_bilan
def esp(p,**k):
    a=p.reserves; r=sb(p,**k)
    if id(p) in H: H[id(p)].append((g["week"],round(a,2),round(p.feuillage,2),round(p.bilan_net,2),p.limitant,*(round(k[x],2) for x in('light_eff','hum_sol','temp','t_feuille','f_nut'))))
    return r
Cr.semaine_bilan=esp; vus=set()
for w in range(int(sys.argv[2])):
    s.cmd_step_week({})
    for p in f:
        if p not in t.plants and id(p) not in vus:
            vus.add(id(p)); print('SEED',sys.argv[1],_cle(p),p.position,'morte sem',g["week"],'âge',p.age_weeks,'vieil',getattr(p,'vieillesse',None),'pourri %.2f'%p.pourriture_memory)
            for x in list(H[id(p)])[-40::5]: print('   ',*x)
print('SEED',sys.argv[1],'vivantes',[(_cle(p),p.position) for p in f if p in t.plants])
