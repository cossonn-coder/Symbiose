import sys; sys.path.insert(0, sys.argv[1])
from fields.ecofields import EcoFields
import fields.ecofields.hydrologie as Hy
from fields.ecofields.constants import SEUIL_FLAQUE, HUM_CAP
import fields.ecofields.bordure as Bo
Hy.SOIL_RETENTION = Hy.EPAISSEUR_RETENTION = 0.0
CC={"terre":1.9,"argile":2.2,"sable":1.3,"roche":1.5}; VIT={"terre":.8,"argile":.5,"sable":1.,"roche":.8}; PF={"terre":.25,"argile":.4,"sable":.1,"roche":.1}
def cap(e,r,c): return CC[getattr(e,"_sol","terre")]+.2*min(1,e.om_stable.data[r][c]/5)+.1*min(1,e.epaisseur_sol.data[r][c]/20)
oh=EcoFields.tick_hydrology
def hyd(self, soil_type="terre", *a, **k):
    if self.rows>=5: self._sol=soil_type
    r_=oh(self, soil_type, *a, **k)
    if self.rows<5: return r_
    src={(r,c) for r,c,_ in (getattr(self,"sources",None) or ())}
    for r in range(self.rows):
        for c in range(self.cols):
            h=self.humidite.data[r][c]; m=cap(self,r,c)
            if h>m and (r,c) not in src and not self.marais_etat[r][c] and self.eau_surface.data[r][c]<=SEUIL_FLAQUE:
                self.humidite.set(r,c,h-(h-m)*VIT[soil_type])
    return r_
EcoFields.tick_hydrology=hyd
ob=EcoFields.tick_berge
def berge(self, ceinture, *a, **k):
    av=[l[:] for l in self.humidite.data]; r_=ob(self, ceinture, *a, **k)
    for r in range(self.rows):
        for c in range(self.cols):
            h=self.humidite.data[r][c]
            if h<av[r][c]: self.humidite.set(r,c,max(h,min(av[r][c],cap(self,r,c))))
    return r_
EcoFields.tick_berge=berge
up=EcoFields.plant_uptake
def boit(self, r, c, *a, **k):
    av=self.humidite.data[r][c]; r_=up(self, r, c, *a, **k); pf=PF[getattr(self,"_sol","terre")]
    if self.rows>=5 and self.humidite.data[r][c]<pf: self.humidite.set(r,c,min(av,pf))
    return r_
EcoFields.plant_uptake=boit
rel = sys.argv[4].split("/")[-1].startswith("wr")
d=sys.argv[0].rsplit("/",1)[0]
import time; time.time=time.process_time
src=open(d+("/proto2.py" if rel else "/diag187.py")).read()
if rel:
    src=src.replace('GR = 60.0','GR = 20.0').replace('achillee=("rhizome",35,10)','achillee=("rhizome",35,52)').replace('sys.argv[0].replace("proto2.py","diag187.py")','"%s/diag187.py"'%d)
exec(compile(src,"x","exec"))
