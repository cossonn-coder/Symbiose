"""Relève : qui mange le thym, la menthe, le fraisier, la violette (et la lavande) ? Deux ans, automate éteint, monde `full`.
Depuis une copie du moteur (cf. releve_vraie_vitesse.py) :  python3 -B causes.py <graine> <variante>
variante : rien | sans_limace | sans_puceron | sans_chenille | sans_grele | sans_ravageur | sans_lasse | sans_ravageur_ni_lasse
La cause retirée ne l'est QUE pour ces plantes : le reste du jardin ne change pas. Brouillon de mesure."""
import sys; sys.path.insert(0, '.')
from collections import defaultdict, Counter
seed, var = int(sys.argv[1]), sys.argv[2]
SUIVIES = ('thym', 'menthe', 'fraisier', 'violette', 'lavande')
import sim.monde_complet as MC
NV = dict(violette=("N",6,1),menthe=("N",8,15),consoude=("N",3,3),framboisier=("N",1,13),myrtille=("SO",7,0),thym=("S",10,13))
MC.PLACEMENTS = [(x[0],)+NV.get(x[0],tuple(x[1:])) for x in MC.PLACEMENTS]
import sim.effects.herbivorie as H, sim.engine.croissance as Cr
from tools.simserver.server import SimServer
from tools.simserver.chronique import _cle
s = SimServer(); s.cmd_init({"config":"full","seed":seed}); g = s.engine.game_state
f = {id(p): (p, _cle(p), t.tile_id) for t in g["tiles"] for p in t.plants if _cle(p) in SUIVIES}
perte = defaultdict(Counter); dens = defaultdict(lambda: defaultdict(list)); mort = {}
hors = {'sans_limace':{'limace'},'sans_puceron':{'puceron'},'sans_chenille':{'chenille'}}.get(var, set())
if var.startswith('sans_ravageur'): hors = {r.nom for r in H.RAVAGEURS}
tous, ha = H.RAVAGEURS, H.herbivorie_atteinte
def seul(ravs, *a):
    H.RAVAGEURS = ravs
    try: return ha(*a)
    finally: H.RAVAGEURS = tous
def atteinte(plant, eco, sommes, saison):
    if id(plant) not in f: return ha(plant, eco, sommes, saison)
    for r in tous:
        if r.nom in hors: continue
        ch = H._champ(eco, r)
        if ch is not None: dens[id(plant)][r.nom].append(sum(ch.at_plot(*q) for q in plant.foliar_plots)/max(1,len(plant.foliar_plots)))
        for m in seul((r,), plant, eco, sommes, saison):
            perte[id(plant)][r.nom] += m.feuillage; perte[id(plant)][r.nom+' (sucres)'] += m.reserves
    return seul(tuple(r for r in tous if r.nom not in hors), plant, eco, sommes, saison)
n = 0
for m in list(sys.modules.values()):
    if m and getattr(m, 'herbivorie_atteinte', None) is ha and m is not H: m.herbivorie_atteinte = atteinte; n += 1
assert n, "herbivorie_atteinte non branchée"
import sim.effects.resolution as Re
am = Re.apply_mutations
def appl(muts, gs):
    out = []
    for m in muts:
        pl = getattr(m, 'plant', None)
        if id(pl) in f and hasattr(m, 'feuillage'):
            r = m.reason.split(' ')[0]
            if r == 'grêle' and var == 'sans_grele': continue
            if r != 'herbivorie': perte[id(pl)][r] += m.feuillage
        out.append(m)
    return am(out, gs)
n = 0
for m in list(sys.modules.values()):
    if m and getattr(m, 'apply_mutations', None) is am: m.apply_mutations = appl; n += 1
assert n, "apply_mutations non branchée"
sb = Cr.semaine_bilan
def bilan(p, **k):
    if id(p) in f and var.endswith('lasse'): k['f_allelo'] = 1.0
    return sb(p, **k)
Cr.semaine_bilan = bilan
for w in range(104):
    s.cmd_step_week({})
    for i, (p, k, t) in f.items():
        if not p.is_alive and i not in mort: mort[i] = g["week"]
for i, (p, k, t) in f.items():
    d = ' '.join(f"{a} {sum(v)/len(v):.2f}" for a, v in dens[i].items() if v)
    print(f"{seed} {var} {k} {t}{p.position} mort {mort.get(i,'-')} | feuilles perdues {', '.join(f'{a} {b:.2f}' for a,b in perte[i].most_common(6) if b>.01)} | densité {d}")
