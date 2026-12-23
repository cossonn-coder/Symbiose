import sys; sys.path.insert(0,'.')
from collections import defaultdict
from fields.ecofields import EcoFields
from sim.engine.croissance import CroissanceMixin as Cm
from fields.ecofields.constants import *
from tools.simserver.server import SimServer
seed=int(sys.argv[1]); s=SimServer(); s.cmd_init({"config":"full","seed":seed}); g=s.engine.game_state
nom={id(e):t for t,e in g["eco"].items()}; F=defaultdict(lambda:defaultdict(float)); tot=lambda e:sum(map(sum,e.humidite.data))/(e.rows*e.cols)
oh=EcoFields.tick_hydrology; ou=Cm._apply_uptake; fin={}
def h(self,soil="terre",*a,**k):
    if id(self) not in nom: return oh(self,soil,*a,**k)
    n=nom[id(self)]; f=F[n]; f['sol']=soil; n2=self.rows*self.cols; x=tot(self)
    if n in fin: f['autres (nappe, ruissel., diffusion)']+=x-fin[n]
    pl=sum(max(0,BASE_RAIN+k.get('pluie_event',0))*v for r in self.structure_sol.data for v in r)/n2
    re=sum(v*SOIL_RETENTION for r in self.soil_memory.data for v in r)/n2
    r_=oh(self,soil,*a,**k); y=tot(self); dr=sum(p[2] for p in r_)/n2
    f['pluie']+=pl; f['retention+']+=re; f['drainage']-=dr; f['evap']+=y-x-pl-re+dr; return r_
def u(self,tile,eco,*a,**k):
    x=tot(eco); r_=ou(self,tile,eco,*a,**k); F[nom[id(eco)]]['plantes']+=tot(eco)-x; return r_
def cloture():
    for t,e in g["eco"].items(): fin[t]=tot(e)
EcoFields.tick_hydrology=h; Cm._apply_uptake=u
deb={t:tot(e) for t,e in g["eco"].items()}
for _ in range(43): s.cmd_step_week({})
print('seed',seed,'43 semaines (s10-s52), humidité moyenne par plot')
for t,f in F.items():
    e=g["eco"][t]; v=[x for r in e.humidite.data for x in r]
    print(f"{t:3}{f['sol']:7} stock {deb[t]:.2f}→{tot(e):.2f}",' '.join(f"{k} {x:+.2f}" for k,x in f.items() if k!='sol'),f"| plots secs(<.15) {sum(x<.15 for x in v)/len(v):.0%} noyés(>2.6) {sum(x>2.6 for x in v)/len(v):.0%}")
