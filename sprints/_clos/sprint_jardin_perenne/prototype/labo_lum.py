import sys; sys.path.insert(0,'.')
from plants import PLANT_CATALOGUE, PERENNIAL_CATALOGUE
from sim.bilan import semaine_bilan
from sim.weather import temp_norm
from sim.engine.transpiration import feuillage_present
from sim.engine.calendrier import saison_de
from sim.engine.feuille import t_feuille_de, t_max_jour
from sim.seeds import semer_fondateur
from plants.physiologie import capacite_reserve
from tools.simserver.server import SimServer
s=SimServer(); s.cmd_init({"config":"full","seed":42})
seen={}
for t in s.engine.game_state["tiles"]:
    for p in t.plants:
        k=p.plant_class
        if k.life_cycle in('annual','biennial') or k in seen: continue
        seen[k]=p
cle={v:k for k,v in {**PLANT_CATALOGUE,**PERENNIAL_CATALOGUE}.items()}
def annee(p,L,hum=1.4,ans=3):
    p.feuillage=1.;p.reserves=1.;p.oidium=0.;p.embolie=0.;p.racines_coupees=0.;mini=1.;net=0
    tol=p.plant_class.shade_tolerance_base()*p.expressed_gene("tolerance_ombre")
    for w in range(10,10+52*ans):
        wiy=(w-1)%52+1; T=temp_norm(wiy); sa=saison_de(wiy); pr=feuillage_present(p,sa,wiy)
        semaine_bilan(p,saison=sa,presence=pr,light_eff=min(1,L*tol),hum_percue=hum,temp=T,t_feuille=t_feuille_de(t_max_jour(T,.6),L,hum),t_air=T,f_nut=1.,f_allelo=1.)
        if w>=10+52*(ans-1): net+=p.bilan_net
        mini=min(mini,p.reserves)
        if p.reserves<=0: return w-9,net,mini
    return None,net,mini
rows=[]
for k,p in seen.items():
    c=next((L/100 for L in range(5,101,1) if annee(p,L/100)[0] is None),None)
    m,_,_=annee(p,.15); _,_,mini=annee(p,1.)
    rows.append((c or 9,cle[k],round(k.shade_tolerance_base(),2),k.winter_strategy,k.temp_min_growth,round(capacite_reserve(p),1),m,round(mini,2)))
print("L_min(3 ans) espèce tol_ombre hiver tmin réserve mort_sem@0.15 réserve_mini@plein_soleil")
for r in sorted(rows,reverse=True): print(*r)
