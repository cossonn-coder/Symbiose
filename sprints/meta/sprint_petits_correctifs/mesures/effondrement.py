# Un trou se referme-t-il ? Trous isolés (un coup) sur chaque tuile, et une mare de 3×3.
# python3 effondrement.py graine mode glisse [années]   mode = seuls | mare | mare_nue
#   seuls    : 3 trous par tuile, monde `full` joué sans autre geste
#   mare     : 3×3 creusé jusqu'au fond sur chaque tuile d'argile, couverture des berges forcée à 1 ;
#   mare_nue : la même, couverture forcée à 0. glisse = cm par semaine mouillée ; 1e-9 = témoin sans effondrement
# ~3 minutes pour 3 ans : une graine et un mode par processus, en parallèle.
import sys
sys.path.insert(0,'/home/nico/Nextcloud/projects/symbiose/data/code'); sys.dont_write_bytecode=True
from tools.simserver.server import SimServer
from sim import trous as T
from sim.coup_de_beche import refus_de_creuser, deplacer_terre
from fields.ecofields.constants import SEUIL_FLAQUE, PLUIE_APPORT
from sim.weather import weather_state
g,mode,T.GLISSE_CM=int(sys.argv[1]),sys.argv[2],float(sys.argv[3])
ans=int(sys.argv[4]) if len(sys.argv)>4 else 3
s=SimServer(); s.cmd_init({"config":"full","seed":g}); gs=s.engine.game_state
sol={t.tile_id:t.soil_type for t in gs['tiles']}
def creuse(t,p):
    e=gs['eco'][t.tile_id]; refus=refus_de_creuser(gs,t,e,*p)
    if refus is None: deplacer_terre(gs,t,e,*p)
    return refus
if mode=='seuls':
    suivis=[]
    for t in gs['tiles']:
        for p in [(2,2),(2,5),(5,3)]:
            refus=creuse(t,p)
            if refus: print(g,t.tile_id,p,'refus',refus)
            else: suivis.append((t.tile_id,p))
    ouvert={(t,p):round(T.trou_en(gs,t,*p)[2],1) for t,p in suivis}
    fin={k:None for k in suivis}; mouille={k:0 for k in suivis}; averses=0; couv={k:[] for k in suivis}
    for w in range(1,ans*52+1):
        s.cmd_step_week({}); averses+=PLUIE_APPORT.get(weather_state(g,w,None)[0].kind,0)>0
        for (t,p) in suivis:
            if fin[t,p] is None:
                e=gs['eco'][t]
                mouille[t,p]+=e.eau_surface.at_plot(*p)>SEUIL_FLAQUE
                couv[t,p].append(sum(e.couverture_sol.at_plot(p[0]+a,p[1]+b) for a,b in T.COTES)/4)
                if not T.est_un_trou(gs,t,*p): fin[t,p]=w
    print(g,'semaines d averse',averses)
    for (t,p) in suivis:
        r=T.trou_en(gs,t,*p)
        print(g,T.GLISSE_CM,sol[t],t,p,'ouvert',ouvert[t,p],'refermé semaine',fin[t,p],'reste',r and round(r[2],1),
              'sem. en eau',mouille[t,p],'berges couvertes',round(sum(couv[t,p])/len(couv[t,p]),2))
else:
    C=[(r,c) for r in (4,5,6) for c in (4,5,6)]
    for t in [t for t in gs['tiles'] if t.soil_type=='argile']:
        e=gs['eco'][t.tile_id]
        # une vraie mare : tout le carré creusé jusqu'au fond (0 cm), le centre d'abord
        dep={p:e.altitude.at_plot(*p) for p in C}; coups=0
        for _ in range(12):
            for p in [(5,5),(4,5),(5,4),(5,6),(6,5),(4,4),(4,6),(6,4),(6,6)]:
                while e.altitude.at_plot(*p)>1 and creuse(t,p) is None: coups+=1
        ici={(r+a,c+b) for r,c in C for a,b in T.COTES}-set(C)
        t0=t.tile_id
        print(g,mode,t0,'coups',coups,'altitudes',[round(e.altitude.at_plot(*p)) for p in C],'net',[round(e.altitude.at_plot(*p)-dep[p]) for p in C])
        # berges tenues : la couverture est recalculée chaque semaine, on la fixe après coup
        val=1.0 if mode=='mare' else 0.0
        orig=e.tick_couverture
        def tenu(*a,_o=orig,_e=e,**k):
            _o(*a,**k)
            for p in ici: _e.couverture_sol.set(*p,val)
        e.tick_couverture=tenu
    eau={}
    for w in range(1,ans*52+1):
        s.cmd_step_week({})
        for t in gs['tiles']:
            if t.soil_type=='argile': eau.setdefault(t.tile_id,[]).append(gs['eco'][t.tile_id].eau_surface.at_plot(5,5)>SEUIL_FLAQUE)
    for t0,h in eau.items():
        an=[sum(h[52*a:52*a+52]) for a in range(ans)]; hiver=[sum(h[52*a+39:52*a+52]) for a in range(ans)]
        print(g,T.GLISSE_CM,mode,t0,'centre en eau, semaines par an',an,'dont hiver /13',hiver,
              'profondeurs',{(x[0],x[1]):round(x[2],1) for x in gs.get('trous',{}).get(t0,[])})
