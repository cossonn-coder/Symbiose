import sys; S=sys.argv[1]; sys.path.insert(0,'.'); sys.argv=['x','.','off','0','proto','42']
exec(open(S+'/proto.py').read().split("exec(compile")[0])
from collections import defaultdict
from tools.simserver.server import SimServer
from tools.simserver.chronique import _cle
from sim.reproduction import *
from sim.succession import bell, T_GERM_FLOOR
import sim.engine.croissance as Cr
B=[]; sb=Cr.semaine_bilan
def esp(p,**k):
    a=(p.reserves,p.feuillage); r=sb(p,**k)
    if _cle(p) in('sphaigne','drosera'): B.append((_cle(p),p.position,round(a[0],2),round(a[1],2),round(p.bilan_net,2),p.limitant,{x:round(k[x],2) for x in('light_eff','hum_percue','hum_sol','t_feuille','f_nut','f_allelo')}))
    return r
Cr.semaine_bilan=esp
s=SimServer(); s.cmd_init({"config":"full","seed":42}); g=s.engine.game_state; A=defaultdict(lambda:defaultdict(list))
for _ in range(27):
    s.cmd_step_week({})
    for t in g["tiles"]:
        e=g["eco"][t.tile_id]; occ=set()
        for p in t.plants: occ.update(p.root_plots); occ.add(p.position)
        for p in t.plants:
            k=_cle(p); c=p.plant_class
            if k not in('lavande','thym','achillee','consoude','violette','menthe','myrtille','ortie'): continue
            for r,q in t.plots_within_radius(*p.position,3):
                if not t.is_valid_plot(r,q): continue
                nb=t.neighbors(r,q); L=e.lumiere.at_plot(r,q); T=e.temperature_sol.at_plot(r,q)
                f=dict(lum=min(1,L*c.shade_tolerance_base()),place=1-sum(n in occ for n in nb)/max(1,len(nb)),perturb=e.disturbance.at_plot(r,q),sol=1-.5*e.soil_memory_deep.at_plot(r,q),pH=bell(e.ph.at_plot(r,q),c.ph_opt,c.ph_tol),T=0 if T<T_GERM_FLOOR else bell(T,c.t_germ_opt,c.t_germ_tol))
                n=1
                for v in f.values(): n*=v
                for x,v in f.items(): A[k][x].append(v)
                A[k]['niche'].append(n); A[k]['ok'].append(n>=.01)
print('facteurs moyens de levée (s10-s36)')
for k,d in A.items(): print(f'{k:9}',*[f"{x}={sum(v)/len(v):.3f}" for x,v in d.items()])
print('bilan tourbe : esp plot réserve feuillage net limitant'); pos=sorted({b[:2] for b in B})
for q in pos[:1]+pos[2:5]:
    for b in [b for b in B if b[:2]==q][::2]: print(*b)
