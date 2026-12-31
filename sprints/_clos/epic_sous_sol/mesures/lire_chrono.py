"""Résume les sorties de chrono_tick.py : part de chaque étape (an 4) et ce qui grandit avec le nombre de plantes."""
import glob, json, os
from statistics import mean, linear_regression, correlation
R=[json.load(open(f)) for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__))+"/resultats/*.json"))]
A=[a for r in R for a in r["ans"]]; D=[r["ans"][-1] for r in R]
print("dernier an, moyenne et étendue sur", len(R), "graines ; pente = ms par semaine et par plante sur", len(A), "années-graines")
x=[a["plantes"] for a in A]; noms={k for a in A for k in a["etapes"]}
def ligne(n,g):
    v=[g(a) for a in D]; y=[g(a) for a in A]; p=linear_regression(x,y).slope; p1=[g(r["ans"][0]) for r in R]
    return mean(v),f"{n:28s} {mean(v):6.0f} ms  {min(v):4.0f}-{max(v):4.0f}  part {100*mean([g(a)/a['tick_ms'] for a in D]):4.1f} %  pente {p:5.2f}  corr {(correlation(x,y) if len(set(y))>1 else 0):5.2f}  an 1 {mean(p1):4.0f}"
print(ligne("TICK",lambda a:a["tick_ms"])[1])
for _,l in sorted((ligne(n,lambda a,n=n:a["etapes"].get(n,0)) for n in noms),reverse=True)[:18]: print(l)
print("parcelles racinées", [round(a["parcelles_racinees"]) for a in D])
