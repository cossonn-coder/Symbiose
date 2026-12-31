"""Où part le temps de la faune, et quelle part tourne pour rien (guilde endormie : lumière du jour sous son seuil) ?
Usage, depuis data/code/ : PYTHONPATH=. python3 -B <ce fichier> <graine>. Lecture seule."""
import sys, time
from collections import defaultdict
from tools.profile_monde import _build_engine_full
from fields.population.field import PopulationField
from fields.population.constants import _smoothstep, daylength
m = _build_engine_full(int(sys.argv[1])); ON = [0]; T = defaultdict(float); N = defaultdict(int)
import dataclasses
def chrono(cle, f):
    def g(*a):
        if not ON[0]: return f(*a)
        t = time.process_time(); r = f(*a); T[cle] += time.process_time()-t; return r
    return g
fait = set()
for e in m.game_state["eco"].values():
    for nom, pf in e.populations.items():
        s = pf.spec; d = {k: chrono((nom, k), getattr(s, k)) for k in ("resource_fn", "habitat_fn", "signal_fn") if getattr(s, k)}
        pf.spec = dataclasses.replace(s, **d)
o = PopulationField.tick
def tick(self, eco, tile, plants, preds, w=25):
    if not ON[0]: return o(self, eco, tile, plants, preds, w)
    ph = _smoothstep(daylength(w), self.spec.daylen_min, self.spec.daylen_full); vide = not any(map(any, self.data))
    t = time.process_time(); o(self, eco, tile, plants, preds, w); dt = time.process_time()-t
    T["total"] += dt; k = "endormie" if ph <= 0 else ("éveillée, tuile vide" if vide else "éveillée"); T[k] += dt; N[k] += 1; T["g_"+self.spec.name] += dt
PopulationField.tick = tick
t0 = time.process_time()
for w in range(208):
    ON[0] = w >= 156; m.tick_semaine()
    if w == 155: t0 = time.process_time()
tot = time.process_time()-t0
print("graine", sys.argv[1], "tick an 4 %.0f ms, faune %.0f ms" % (1000*tot/52, 1000*T["total"]/52))
f = {k: sum(v for c, v in T.items() if isinstance(c, tuple) and c[1] == k) for k in ("resource_fn", "habitat_fn", "signal_fn")}
print("parts :", {k: "%.0f %%" % (100*v/T["total"]) for k, v in f.items()}, {k: "%.0f %% (%d)" % (100*T[k]/T["total"], N[k]) for k in N})
print("guildes :", [(k[2:], round(1000*v/52, 1)) for k, v in sorted(((k, v) for k, v in T.items() if isinstance(k, str) and k[:2] == "g_"), key=lambda x: -x[1])][:12])
print("fonctions :", [(k, round(1000*v/52, 1)) for k, v in sorted(((k, v) for k, v in T.items() if isinstance(k, tuple)), key=lambda x: -x[1])][:12])
