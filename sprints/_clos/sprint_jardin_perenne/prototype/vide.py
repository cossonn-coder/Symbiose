import sys,pickle; S=sys.argv[1]; sys.path.insert(0,S+'/head/data/code')
from collections import defaultdict
from plants import PLANT_CATALOGUE, PERENNIAL_CATALOGUE
C={**PLANT_CATALOGUE,**PERENNIAL_CATALOGUE}; an=lambda w:(w-1)//52+1
r=sys.argv[2]; d=pickle.load(open(f'{S}/out/{r}.pkl','rb')); print('###',r)
SA=['pri','ete','aut','hiv']
for f in sorted(d['fond'],key=lambda f:f['mort'] or 999):
    c=C.get(f['esp'])
    if not c or c.life_cycle in('annual','biennial') or not f['mort']: continue
    L=getattr(c,'longevity_years',None) or getattr(c,'lifespan_years',None)
    H=f['h']; u=H[-1]
    t=defaultdict(list)
    for x in H[-78:]: t[(an(x[0]),((x[0]-1)%52)//13)].append(x)
    tr=' '.join(f"a{k[0]}{SA[k[1]]}:R{v[-1][1]:.2f}/F{min(x[2] for x in v):.2f}/L{sum(x[12] for x in v)/len(v):.2f}/n{sum(x[3] for x in v):+.0f}" for k,v in sorted(t.items()))
    print(f"{f['esp']}/{f['tuile']} mort an{an(f['mort'])} âge {u[10]}/{L} | {tr}")
