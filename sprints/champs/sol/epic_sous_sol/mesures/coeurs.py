"""Que gagnerait-on à calculer les tuiles sur plusieurs cœurs ? Usage, depuis data/code/ : PYTHONPATH=. python3 -B <ce fichier> <graine> <semaines>
1. temps de chaque tuile (la plus lente borne le gain) et part commune, non découpable ;
2. passage à l'échelle réel des fils : 1, 2, 4 mondes INDÉPENDANTS calculés en même temps (borne haute : rien n'est partagé).
"""
import sys, sysconfig, threading, time
import sim.engine.boucle as B
from tools.profile_monde import _build_engine_full
g, sem = int(sys.argv[1]), int(sys.argv[2])
verrou = getattr(sys, "_is_gil_enabled", lambda: True)()
en = _build_engine_full(g); t0 = time.process_time()
for _ in range(sem): en.tick_semaine()
print(f"Python {sys.version.split()[0]}, verrou global {'oui' if verrou else 'NON'}, graine {g}, semaine {sem}, {1000*(time.process_time()-t0)/sem:.0f} ms/tick en moyenne")
Eco = type(next(iter(en.game_state["eco"].values()))); tl = Eco.tick_light; marques = []; TU = {id(e) for e in en.game_state["eco"].values()}
def marque(eco, *a, **k):            # les pots ont leur propre sol : on ne marque que les tuiles
    if id(eco) in TU: marques.append(time.perf_counter())
    return tl(eco, *a, **k)
Eco.tick_light = marque; N = 8; tot = 0; par = [0.] * len(en.tiles); avant = 0
for _ in range(N):
    marques.clear(); a = time.perf_counter(); en.tick_semaine(); z = time.perf_counter()
    tot += z - a; avant += marques[0] - a
    for i, (x, y) in enumerate(zip(marques, marques[1:] + [z], strict=True)): par[i] += y - x
Eco.tick_light = tl
p = [1000 * x / N for x in par]; T = 1000 * tot / N
print("par tuile, ms :", [round(x) for x in p], f"| commun avant la boucle {1000*avant/N:.0f} | total {T:.0f}")
def charge(n):
    c = [0.] * n
    for x in sorted(p, reverse=True): c[c.index(min(c))] += x
    return max(c) + 1000 * avant / N
print("borne idéale, sans aucun surcoût :", {n: f"{charge(n):.0f} ms (x{T/charge(n):.1f})" for n in (2, 3, 4, 8)})
def monde():
    e = _build_engine_full(g)
    for _ in range(4): e.tick_semaine()
    return e
K = 6
for n in (1, 2, 4):
    E = [monde() for _ in range(n)]      # mêmes mondes, même graine : même travail dans chaque fil
    F = [threading.Thread(target=lambda e=e: [e.tick_semaine() for _ in range(K)]) for e in E]
    a = time.perf_counter(); [f.start() for f in F]; [f.join() for f in F]; d = time.perf_counter() - a
    if n == 1: d1 = d
    print(f"  {n} monde(s) en {n} fil(s) : {1000*d/K:.0f} ms par semaine, débit x{n*d1/d:.2f}", flush=True)
