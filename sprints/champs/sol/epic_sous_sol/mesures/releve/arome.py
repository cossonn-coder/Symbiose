# Ce qui prend leurs feuilles et leurs sucres aux petites vivaces, 104 semaines (hors dépôt)
import sys; sys.path.insert(0,'.')
from collections import defaultdict, Counter
import sim.monde_complet as MC
NV=dict(violette=("N",6,1),menthe=("N",8,15),consoude=("N",3,3),framboisier=("N",1,13),myrtille=("SO",7,0),thym=("S",10,13))
MC.PLACEMENTS=[(x[0],)+NV.get(x[0],tuple(x[1:])) for x in MC.PLACEMENTS]
from plants import PLANT_CATALOGUE as PC
for k in ('thym','lavande','menthe'): PC[k].genetique={**(getattr(PC[k],'genetique',None) or {}),'appetence_feuille':{'neutre':-0.5}}
from tools.simserver.server import SimServer
from tools.simserver.chronique import _cle
import sim.engine.croissance as Cr, traceback
from plants.base.instance import PlantInstance as PI
s=SimServer(); s.cmd_init({"config":"full","seed":int(sys.argv[1])}); g=s.engine.game_state
f={id(p):(p,_cle(p)) for t in g["tiles"] for p in t.plants if _cle(p) in('thym','lavande','menthe','fraisier','violette','myrtille','framboisier','armoise')}
P=defaultdict(Counter); A=defaultdict(lambda: defaultdict(list)); sb=Cr.semaine_bilan
def esp(p,**k):
    r=sb(p,**k)
    if id(p) in f: A[id(p)][g["week"]//13].append((k['f_allelo'],p.oidium,p.bilan_net,k['light_eff'],k['f_nut'],k['hum_sol'],p.reserves,p.feuillage))
    return r
Cr.semaine_bilan=esp
nom={'perdre_feuillage','encaisser','_perdre'}
vieux=PI.__setattr__
def sa(self,n,v):
    if n in('feuillage','reserves') and id(self) in f and hasattr(self,n):
        d=getattr(self,n)-v
        if d>1e-6:
            fr=sys._getframe(1)
            while fr and fr.f_code.co_filename.endswith('instance.py'): fr=fr.f_back
            P[id(self)][(n,g["week"]//26,fr.f_code.co_name)]+=d
    vieux(self,n,v)
PI.__setattr__=sa; m={}
for w in range(208):
    s.cmd_step_week({})
    for i,(p,k) in f.items():
        if not p.is_alive and i not in m: m[i]=g["week"]
for i,(p,k) in f.items():
    print('==',sys.argv[1],k,p.position,'mort',m.get(i))
    for t,v in A[i].items(): print('  trim',t,' allelo %.2f oidium %.2f net %.2f lum %.2f nut %.2f eau %.2f rés %.2f feuil %.2f'%tuple(sum(x[j] for x in v)/len(v) for j in range(8)))
    print('  pertes', {f'{n[:4]} s{h} {c}':round(x,2) for (n,h,c),x in P[i].most_common(8)})
