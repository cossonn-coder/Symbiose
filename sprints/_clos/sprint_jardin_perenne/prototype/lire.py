import sys,pickle
from collections import Counter,defaultdict
sys.path.insert(0,sys.argv[1]+'/head/data/code')
from plants import PLANT_CATALOGUE, PERENNIAL_CATALOGUE
C={**PLANT_CATALOGUE,**PERENNIAL_CATALOGUE}
d=pickle.load(open(f'{sys.argv[1]}/out/{sys.argv[2]}.pkl','rb')); n=sys.argv[2]
an=lambda w:(w-1)//52+1
viv=lambda e: C[e].life_cycle not in('annual','biennial') if e in C else False
print('=====',n,'dernière sem',max(x[0] for x in d['tuiles']['N']))
print('-- humidité moyenne par an : moy / part de plots >2.6 / lame / vivants')
for t,h in d['tuiles'].items():
    a=defaultdict(list)
    for x in h:a[an(x[0])].append(x)
    print(f'{t:3}',' '.join(f"{sum(x[1] for x in v)/len(v):.2f}/{sum(x[2] for x in v)/len(v):.2f}/{sum(x[4] for x in v)/len(v):.2f}/{v[-1][5]}" for k,v in sorted(a.items())))
print('-- fondateurs vivaces/ligneux morts : esp tuile an sem | réserve feuil net limitant lum asph pourri soif embol âge')
cause={}
for m in d['morts']: cause[(m[0],m[1],m[2],tuple(m[3]))]=m[4]
g=defaultdict(list)
for f in d['fond']:
    if viv(f['esp']): g[f['esp']].append(f)
for e,fs in sorted(g.items()):
    s=[]
    for f in fs:
        if f['mort'] is None and f['h'][-1][0]>=max(x[0] for x in d['tuiles']['N'])-1: continue
        w=f['mort'] or f['h'][-1][0]; L=f['h'][-1]
        lim=Counter(x[4] for x in f['h'][-26:]).most_common(2)
        s.append(f"{f['tuile']}@an{an(w)}s{(w-1)%52+1}:{cause.get((w,e,f['tuile'],tuple(f['pos'])),'geste')} lum{sum(x[12] for x in f['h'][-26:])/len(f['h'][-26:]):.2f} asph{L[6]} pour{L[7]} soif{L[8]} emb{L[9]} hum{L[11]} lim{lim}")
    print(f"{e} {len(fs)-len(s)}/{len(fs)} vivants",*s[:4],sep='\n     ' if s else ' ')
print('-- morts par cause par an'); a=defaultdict(Counter)
for m in d['morts']: a[an(m[0])][m[4]]+=1
for k,v in sorted(a.items()): print(k,dict(v))
print('-- levées ligneux par an',{k:dict(v) for k,v in sorted((lambda q:[q[an(l[0])].update([l[1]]) for l in d['levees'] if l[1] in C and C[l[1]].ligneux] and q or q)(defaultdict(Counter)).items())})
