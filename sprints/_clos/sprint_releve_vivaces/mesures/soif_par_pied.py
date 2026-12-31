"""EX-10 pied par pied : première semaine de soif, par tuile (DEC-58).
Depuis `data/code/` : python3 -B <ce fichier> <chemin de exigences_pont.py> <graine>"""
import sys, importlib.util
from collections import defaultdict
s=importlib.util.spec_from_file_location("e",sys.argv[1]); e=importlib.util.module_from_spec(s); s.loader.exec_module(e)
g=int(sys.argv[2])
srv,_=e.ouvrir("full",g,temps_impose={**{str(k):"sec" for k in range(12,25)},"25":"pluie","26":"pluie"})
snap=e.image(srv); deb={}; mort=set(); grp=None
while snap["week"]<24:
    snap=e.semaine(srv)
    if snap["week"]<12: continue
    now={e.pied(p):p for p in e.vivantes(snap)}
    if grp is None: grp={k:p for k,p in now.items() if k[0] in e.COURTES|e.ARBRES|{"Consoude"}}
    for k in grp:
        if (k not in now or e.signe(now[k],"secheresse")): 
            deb.setdefault(k,snap["week"])
            if k not in now: mort.add(k)
par=defaultdict(lambda:([],[]))
for k in grp:
    if k[0]=="Consoude": continue
    par[k[1]][k[0] in e.ARBRES].append((deb.get(k,99),k[0][:9]))
out=[f"== graine {g}"]
paires=0; ok=0
for t,(c,a) in sorted(par.items()):
    out.append(f"{t}: courtes {sorted(c)} | arbres {sorted(a)}")
    for x,_ in c:
        for y,_ in a:
            paires+=1; ok+= x+2<=y
def med(v): v=sorted(v); return v[(len(v)+1)//2-1] if v else None
out.append(f"paires meme tuile : {ok}/{paires} courte 2 sem avant")
out.append("medianes par tuile : "+", ".join(f"{t} {med([x for x,_ in c])}/{med([x for x,_ in a])}" for t,(c,a) in sorted(par.items()) if c and a))
print("\n".join(out))
