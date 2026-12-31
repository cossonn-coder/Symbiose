# tourbe au soleil : tolérance base vs relevée, 80 semaines
import sys; sys.path.insert(0,'.')
seed,tolS,tolD,photo=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4])
import sim.mare_initiale as M, plants.physiologie as Ph
from plants.species.sauvages import Drosera; import plants.species.sauvages as Sv
from tools.simserver.server import SimServer
from tools.simserver.chronique import _cle
Sp=next(v for v in vars(Sv).values() if isinstance(v,type) and getattr(v,'genus','')=='Sphagnum')
Sp.asphyxie_tolerance_base=tolS; Drosera.asphyxie_tolerance_base=tolD
Sp.genetique={**(getattr(Sp,'genetique',None) or {}),"appetence_feuille":{"neutre":-1.0}}; Drosera.genetique={**(getattr(Drosera,'genetique',None) or {}),"appetence_feuille":{"neutre":-0.8}}
Sp.temp_min_growth=float(sys.argv[6]); Ph.SURCHARGES["Sphagnum"]["photo_max"]=photo
M.SEMIS_MARE=[("aulne",0,3),("aulne",0,8),("sphaigne",10,4),("sphaigne",10,5),("sphaigne",9,3),("drosera",10,6),("drosera",9,7)]
s=SimServer(); s.cmd_init({"config":"full","seed":seed}); g=s.engine.game_state
t=next(t for t in g["tiles"] if t.tile_id=="NE"); f=[p for p in t.plants if _cle(p) in('sphaigne','drosera')]; mort={}
N=int(sys.argv[5])
import sim.engine.croissance as Cr; sb=Cr.semaine_bilan; TR=[]
def esp(p,**k):
    a=p.reserves; r=sb(p,**k)
    if p is f[2]: TR.append((s.engine.game_state["week"],round(a,2),round(p.reserves,2),round(p.feuillage,2),round(p.bilan_net,2),p.limitant,round(k["temp"],1),round(k["t_feuille"],1),round(k["t_air"],1),round(k["light_eff"],2)))
    return r
Cr.semaine_bilan=esp
for w in range(N):
    s.cmd_step_week({})
    for p in f:
        if p not in t.plants and id(p) not in mort: mort[id(p)]=w+1
e=g["eco"]["NE"]
print(sys.argv[1:5],[(_cle(p),p.position,'†s%d'%mort[id(p)] if id(p) in mort else 'viv %.2f'%p.reserves, 'pourri %.2f'%p.pourriture_memory,'hum %.2f'%e.humidite.at_plot(*p.position)) for p in f])

for x in TR[-16:]: print(*x)
