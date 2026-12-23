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

from sim.tempo import semaine_abscission
def net(p,L,hum=1.4,dT=0.):
    tol=p.plant_class.shade_tolerance_base()*p.expressed_gene("tolerance_ombre"); n=0
    for wiy in range(1,53):
        p.feuillage=1.;p.reserves=.5;p.oidium=0.;p.embolie=0.;p.racines_coupees=0.
        T=temp_norm(wiy)+dT; sa=saison_de(wiy); pr=feuillage_present(p,sa,wiy)
        semaine_bilan(p,saison=sa,presence=pr,light_eff=min(1,L*tol),hum_percue=hum,temp=T,t_feuille=t_feuille_de(t_max_jour(T,.6),L,hum),t_air=T,f_nut=1.,f_allelo=1.)
        n+=p.bilan_net
    return n
print("compensation annuelle: L espèce tol gène_ombre | net/an à .15 / plein soleil / ans pour vider à .15")
R=[]
for k,p in seen.items():
    c=next((L/100 for L in range(5,101) if net(p,L/100)>=0),9); a=net(p,.15)
    R.append((c,cle[k],round(k.shade_tolerance_base(),2),round(p.expressed_gene("tolerance_ombre"),2),round(a,1),round(net(p,1.),1),round(capacite_reserve(p)/-a,1) if a<0 else "-"))
for r in sorted(R): print(*r)
