import sys,pickle; S=sys.argv[1]; sys.path.insert(0,S+'/head/data/code')
from collections import Counter,defaultdict
from plants import PLANT_CATALOGUE, PERENNIAL_CATALOGUE
C={**PLANT_CATALOGUE,**PERENNIAL_CATALOGUE}; an=lambda w:(w-1)//52+1
r=sys.argv[2]; d=pickle.load(open(f'{S}/out/{r}.pkl','rb'))
viv=lambda e:e in C and C[e].life_cycle not in('annual','biennial')
o=[f'### {r}']
fv=[f for f in d['fond'] if viv(f['esp'])]; fin=Counter(x[0] for x in d['fin'])
o.append(f"fondateurs vivaces {len(fv)} morts {sum(f['mort'] is not None for f in fv)} ; esp vivaces départ {len({f['esp'] for f in fv})} fin {len({e for e in fin if viv(e)})} ; total esp fin {len(fin)} plantes {sum(fin.values())}")
o.append('vivaces éteintes: '+', '.join(sorted({f['esp'] for f in fv}-set(fin))))
# cause intégrée : facteur limitant dominant hors hiver sur les 52 dernières semaines
det=[]
for f in fv:
    if f['mort']:
        h=[x for x in f['h'][-52:] if (x[0]-1)%52<39]; l=Counter(x[4] for x in h).most_common(1)[0]
        det.append((f['mort'],f"{f['esp']}/{f['tuile']} an{an(f['mort'])} dominant={l[0] or 'aucun'}({l[1]}/{len(h)}) asph{f['h'][-1][6]} pour{f['h'][-1][7]} emb{f['h'][-1][9]} hum{f['h'][-1][11]} lum{sum(x[12] for x in h)/len(h):.2f}"))
o+=[x for _,x in sorted(det)]
a=defaultdict(Counter)
for m in d['morts']: a[an(m[0])][m[4]]+=1
o+=[f"an{k} "+str(dict(v)) for k,v in sorted(a.items())]
lv=defaultdict(Counter); mo=Counter()
for l in d['levees']:
    if l[1] in C and hasattr(C[l[1]],'age_curve'): lv['levées arbres'][l[1]]+=1
o.append(str({k:dict(v) for k,v in lv.items()})+' arbres fin '+str({e:n for e,n in fin.items() if hasattr(C.get(e),'age_curve')}))
o.append('asphyxie par tuile '+str(dict(Counter((m[2],an(m[0])) for m in d['morts'] if m[4]=='asphyxie').most_common(6)))+' esp '+str(Counter(m[1] for m in d['morts'] if m[4]=='asphyxie').most_common(5)))
print('\n'.join(o))
