import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from proto_myco import *
import sim.nutrition_plante as NP, fields.ecofields.uptake as UP
s=int(sys.argv[1]); b=float(sys.argv[2]); NP.MYCO_P_BONUS=b; UP.MYCO_P_BONUS=b
f=lambda a:(lambda an:[a])
for sp in ("Haricot","Plantain lancéolé"):
  for pv in (.2,1.):
    r=[]
    for m0 in (0.,.4):
        o=run({"x":f(sp)},s,1,myc0=m0,pr_={"x":pv},npk=True)["x"]
        r.append(moy(o,'net',0,8,30))
    print(f"{sp[:8]} bonus {b} P {pv} seed {s} : sans {r[0]:.3f} avec {r[1]:.3f} écart {100*(r[1]/r[0]-1):+.1f} %")
