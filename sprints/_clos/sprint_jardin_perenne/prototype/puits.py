import sys; sys.path.insert(0,'.')
from collections import defaultdict
from fields.ecofields import EcoFields
from tools.simserver.server import SimServer
s=SimServer(); s.cmd_init({"config":"full","seed":int(sys.argv[1])}); g=s.engine.game_state
nom={id(e):t for t,e in g["eco"].items()}; F=defaultdict(lambda:defaultdict(float)); tot=lambda e:sum(map(sum,e.humidite.data))/(e.rows*e.cols); prof=[0]
def enr(n,o):
    def f(self,*a,**k):
        if id(self) not in nom or prof[0]: return o(self,*a,**k)
        prof[0]=1; x=tot(self)
        try: return o(self,*a,**k)
        finally: prof[0]=0; F[nom[id(self)]][n]+=tot(self)-x
    return f
for n in dir(EcoFields):
    if n.startswith(('tick_','apport','appliquer','plant_uptake')) and callable(getattr(EcoFields,n)): setattr(EcoFields,n,enr(n,getattr(EcoFields,n)))
for _ in range(26): s.cmd_step_week({})
print([(c if isinstance(c,str) else getattr(c,'cote',None), getattr(c,'type',None) or getattr(c,'nature',None), getattr(c,'ligne_eau',None)) for c in (g.get('ceinture') or g.get('peripherie') or [])])
for t,f in F.items(): print(sys.argv[1],t,{k:round(v,2) for k,v in f.items() if abs(v)>.01})
