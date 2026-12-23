"""Relève : de quoi meurent les vivaces et ligneux posés au départ ? Automate éteint, monde `full`, sans rien changer d'autre que les six placements.
Depuis une copie du moteur (cf. releve_vraie_vitesse.py) :  python3 -B morts_vivaces.py <graine> [semaines=260]
Pour chaque mort : moyenne des 52 dernières semaines de chaque frein (1 = aucun frein), et ce que les ravageurs ont mangé. Brouillon de mesure."""
import sys; sys.path.insert(0, '.')
from collections import defaultdict, Counter, deque
seed = int(sys.argv[1]); N = int(sys.argv[2]) if len(sys.argv) > 2 else 260
import sim.monde_complet as MC
NV = dict(violette=("N",6,1),menthe=("N",8,15),consoude=("N",3,3),framboisier=("N",1,13),myrtille=("SO",7,0),thym=("S",10,13))
MC.PLACEMENTS = [(x[0],)+NV.get(x[0],tuple(x[1:])) for x in MC.PLACEMENTS]
import sim.bilan as B, sim.engine.croissance as Cr, sim.effects.herbivorie as H, sim.effects.perturbations as Pe
from tools.simserver.server import SimServer
from tools.simserver.chronique import _cle
s = SimServer(); s.cmd_init({"config":"full","seed":seed}); s._snapshot = lambda *a, **k: {}; g = s.engine.game_state
f = {id(p): (p, _cle(p), t.tile_id) for t in g["tiles"] for p in t.plants if getattr(p.plant_class,'life_cycle','perennial') == 'perennial'}
suivi = defaultdict(lambda: deque(maxlen=52)); mange = defaultdict(lambda: deque(maxlen=52)); mort = {}
sb, ha = Cr.semaine_bilan, H.herbivorie_atteinte
def bilan(p, **k):
    r = sb(p, **k)
    if id(p) in f: suivi[id(p)].append((k['light_eff'], k['hum_sol'], k['f_nut'], k['f_allelo'], p.feuillage, p.reserves, p.asphyxie_memory, p.embolie))
    return r
def atteinte(plant, *a):
    m = ha(plant, *a)
    if id(plant) in f: mange[id(plant)].append(sum(x.feuillage for x in m))
    return m
Cr.semaine_bilan = bilan; Pe.herbivorie_atteinte = atteinte
for w in range(N):
    s.cmd_step_week({})
    for i, (p, k, t) in f.items():
        if not p.is_alive and i not in mort: mort[i] = (g["week"], p.age_weeks)
print(f"graine {seed}, {N} semaines : {len(mort)} morts sur {len(f)} posés")
for i in sorted(mort, key=lambda i: f[i][1]):
    p, k, t = f[i]; v = list(suivi[i])
    if not v: print(f"  {k} {t}{p.position} mort s{mort[i][0]} : jamais vu au bilan"); continue
    m = [sum(x[j] for x in v)/len(v) for j in range(8)]
    print(f"  {k:12s} {t}{p.position} mort s{mort[i][0]} âge {mort[i][1]/52:.1f} ans (longévité {getattr(p.plant_class,'longevity_years','-')}) | lumière {m[0]:.2f} humidité {m[1]:.2f} nourriture {m[2]:.2f} "
          f"terre lasse {m[3]:.2f} feuilles {m[4]:.2f} asphyxie {max(x[6] for x in v):.2f} soif {max(x[7] for x in v):.2f} | feuilles mangées {sum(mange[i]):.2f}")
