import sys, statistics as st
from tools.profile_monde import _build_engine_full
from fields.ecofields.nutriments import equilibre_roche
from sim.nutrition_plante import nutrition_plante
from collections import Counter
s=int(sys.argv[1]); en=_build_engine_full(s)
for w in range(104):
    en.tick_semaine()
    if w+1 in (14,26,52,66,78,104):
        ra=[];lim=Counter()
        for t in en.tiles:
            e=en._eco(t); eq=equilibre_roche(e.soil_type)[1]
            for p in t.plants:
                if not p.is_alive: continue
                q=[(r,c) for r,c in p.root_plots if 0<=r<e.rows and 0<=c<e.cols] or [p.position]
                ra.append(sum(e.p.at_plot(*x) for x in q)/len(q)/eq); lim[nutrition_plante(p,e)[1]]+=1
        ra.sort(); n=len(ra)
        print("FULL",s,"sem",w+1,"n",n,"P/eq min",round(ra[0],2),"d10",round(ra[n//10],2),"med",round(ra[n//2],2),"part<0,6",round(sum(x<.6 for x in ra)/n,3),"limitant",dict(lim),flush=True)
