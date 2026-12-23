# Pourquoi le rossolis meurt avant 8 ans : bilan mensuel moyen, par saison, de chaque pied (hors dépôt)
import sys; sys.path.insert(0,'.')
from collections import defaultdict
from tools.simserver.server import SimServer
from tools.simserver.chronique import _cle
import sim.engine.croissance as Cr
from calendrier import saison_de, wiy_de
from plants import PLANT_CATALOGUE as P
from plants import physiologie as Ph
P["drosera"].temp_min_growth=float(sys.argv[3]); Ph.SURCHARGES["Drosera"]["photo_max"]=float(sys.argv[4]); print("essai froid",sys.argv[3],"photo",sys.argv[4])
s=SimServer(); s.cmd_init({"config":"full","seed":int(sys.argv[1])}); g=s.engine.game_state
t=next(t for t in g["tiles"] if t.tile_id=="NE"); f=[p for p in t.plants if _cle(p) in('drosera','sphaigne')]
S=defaultdict(list); sb=Cr.semaine_bilan
def esp(p,**k):
    r=sb(p,**k)
    if any(p is q for q in f):
        w=g["week"]; S[(id(p),w//52,saison_de(wiy_de(w)))].append((p.bilan_net,p.reserves,p.feuillage,k['light_eff'],k['hum_sol'],k['temp'],k['f_nut'],p.limitant,p.pourriture_memory))
    return r
Cr.semaine_bilan=esp; mort={}
for w in range(int(sys.argv[2])):
    s.cmd_step_week({})
    for p in f:
        if p not in t.plants and id(p) not in mort: mort[id(p)]=(g["week"],p.age_weeks)
print('seed',sys.argv[1],'| net réserve feuillage lumière eau temp nutrition pourri, moyenne de saison')
for p in f:
    print(_cle(p),p.position,'mort',mort.get(id(p)))
    for (i,a,sa),v in S.items():
        if i==id(p):
            m=lambda j: sum(x[j] for x in v)/len(v)
            lim=max({x[7] for x in v},key=[x[7] for x in v].count)
            print(f'   an{a+1} {sa:10s}', *(f'{m(j):6.2f}' for j in (0,1,2,3,4,5,6,8)), lim)
