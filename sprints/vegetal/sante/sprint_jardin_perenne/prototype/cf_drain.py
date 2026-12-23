# contrefactuel : drainage GRAVITAIRE au-dessus de la capacité au champ, sauf sous une lame d'eau (nappe affleurante)
import sys; sys.path.insert(0, sys.argv[1])
from fields.ecofields import EcoFields
import fields.ecofields.constants as K
FC={"terre":1.9,"argile":2.2,"sable":1.3,"roche":1.5}; VIT={"terre":.8,"argile":.5,"sable":1.,"roche":.8}
orig=EcoFields.tick_hydrology
def tick(self, soil_type="terre", *a, **k):
    r_=orig(self, soil_type, *a, **k)
    if self.rows < 5: return r_                       # pots : inchangés
    fc,v=FC.get(soil_type,1.9),VIT.get(soil_type,.8)
    for r in range(self.rows):
        for c in range(self.cols):
            h=self.humidite.data[r][c]
            if h>fc and self.eau_surface.data[r][c]<=K.SEUIL_FLAQUE: self.humidite.set(r,c,h-(h-fc)*v)
    return r_
EcoFields.tick_hydrology=tick
exec(compile(open(sys.path[0] and sys.argv[0].replace("cf_drain","diag187")).read(),"diag187","exec"))
