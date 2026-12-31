# 10 ans, automate OFF, sans prototype de relève : compteur par espèce vivace, CPU, sols
import sys,time,pickle; sys.path.insert(0,'.'); time0=time.process_time()
from collections import Counter
from tools.simserver.server import SimServer
from tools.simserver.chronique import _cle
seed=int(sys.argv[1]); N=int(sys.argv[2]); s=SimServer(); s.cmd_init({"config":"full","seed":seed}); g=s.engine.game_state
viv=lambda p: getattr(p.plant_class,'life_cycle','perennial')=='perennial'
f=[(p,_cle(p),t.tile_id) for t in g["tiles"] for p in t.plants if viv(p)]; dep={k for _,k,_ in f}
sol=[]; tb=[(p,k) for p,k,t in f if k in('sphaigne','drosera','aulne')]; dates={}
for w in range(N):
    s.cmd_step_week({})
    for p,k in tb:
        if not p.is_alive and id(p) not in dates: dates[id(p)]=w+1; print('  mort',k,p.position,'semaine',w+1,p.limitant,'réserve %.2f feuillage %.2f pourri %.2f'%(p.reserves,p.feuillage,p.pourriture_memory),flush=True)
    if w%52==25: sol.append({t:(round(sum(map(sum,e.humidite.data))/(e.rows*e.cols),2), round(sum(x<.15 for r in e.humidite.data for x in r)/(e.rows*e.cols),2), round(sum(x>2.6 for r in e.humidite.data for x in r)/(e.rows*e.cols),2), round(sum(map(sum,e.n.data))/(e.rows*e.cols),2)) for t,e in g["eco"].items()})
c=Counter(_cle(p) for t in g["tiles"] for p in t.plants); 
print(seed,'vivaces fin',sum(k in c for k in dep),'/',len(dep),'plantes',sum(c.values()),'cpu %.1f min'%((time.process_time()-time0)/60)); print(' disparues',sorted(dep-set(c)))
print(' top',c.most_common(6)); 
for i in (0,1,4,len(sol)-1):
    if i<len(sol) and sol: print(' été an',i+1,' '.join(f"{t}:{v[0]}/{v[1]}/{v[2]}/N{v[3]}" for t,v in sol[i].items()))
