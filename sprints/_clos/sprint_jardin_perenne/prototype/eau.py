# équilibre d'un plot nu : météo réelle, sans plante ; mémoire et épaisseur imposées
import sys; sys.path.insert(0,'.')
from fields.ecofields.constants import *
from fields.ecofields.nutriments import cec_norm_at
from sim.weather import weather_state
def run(sol,mem,ep,om,struct=.8,ans=8,seed=42):
    h=1.2; ent=dict(pluie=0,ret=0,epais=0); moy=[]
    for w in range(1,52*ans+1):
        ev,T,neb=weather_state(seed,w,False)
        e=EVAPORATION-EVAP_TEMP_COEF*max(0,T-EVAP_TEMP_REF)-EVAP_RAD_COEF*(1-neb)-EVAP_WIND_COEF*.3
        e=max(EVAP_MIN,e); h*=e
        p=max(0,BASE_RAIN+PLUIE_APPORT.get(ev.kind,0))*struct; m=mem*SOIL_RETENTION
        q=min(1,ep/EPAISSEUR_NORM_REF)*EPAISSEUR_RETENTION*cec_norm_at(sol,om/5)
        h=min(3,(h+p+m+q)*DRAINAGE_PAR_SOL[sol])
        if w>52*(ans-1): moy.append(h); ent['pluie']+=p; ent['ret']+=m; ent['epais']+=q
    return sum(moy)/52,{k:round(v,2) for k,v in ent.items()}
for sol in("terre","argile","sable"):
    for mem,ep,om in((0,0,0),(.4,3,.5),(.8,10,2),(1,20,5)):
        h,e=run(sol,mem,ep,om); print(sol,"mémoire",mem,"épaisseur",ep,"→ hum moy %.2f"%h,"apports/an",e)
