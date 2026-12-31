# La terre versée dans la mare d'ouverture la comble-t-elle ? Et que devient un trou gagné, rebouché ?
# python3 combler.py graine cas [semaines]
#   cas : temoin | une (centre, 2 pelletées) | bord (une parcelle du bord, 2) | tout (9 parcelles, 2 chacune)
#         | trou (berge (8,7) creusée au fond, gagnée, puis rebouchée après 20 semaines)
# La terre vient d'un tas forgé dans un coin de la tuile (0,0), l'altitude de la tuile n'est pas conservée ici.
import sys
sys.path.insert(0,'/home/nico/Nextcloud/projects/symbiose/data/code'); sys.dont_write_bytecode=True
from tools.simserver.server import SimServer
from sim import trous as T, tas_de_terre as TT
from sim.coup_de_beche import porter_pelletee, refus_de_porter, refus_de_creuser, deplacer_terre
from sim.mare_initiale import MARE_FOND
from fields.ecofields.constants import SEUIL_FLAQUE
g,cas=int(sys.argv[1]),sys.argv[2]; n=int(sys.argv[3]) if len(sys.argv)>3 else 52
s=SimServer(); s.cmd_init({"config":"full","seed":g}); gs=s.engine.game_state
t=next(t for t in gs['tiles'] if t.tile_id=='NE'); e=gs['eco']['NE']; S=(0,0)
def verser(p,k):
    for _ in range(k):
        e.altitude.set(*S,30.0);
        TT.oter(gs,'NE',*S,99); TT.ajouter(gs,'NE',*S,15.0)
        r=refus_de_porter(gs,t,e,S,p); assert r is None,r
        porter_pelletee(gs,t,e,S,p)
P={'temoin':[],'une':[(8,5)],'bord':[(7,5)],'tout':MARE_FOND,'trou':[(8,7)]}[cas]
if cas=='trou':
    while refus_de_creuser(gs,t,e,8,7) is None: deplacer_terre(gs,t,e,8,7)
else:
    for p in P: verser(p,2)
voir=P or [(8,5),(7,5)]; H={p:[] for p in set(voir)|set(MARE_FOND)}
for w in range(n):
    if cas=='trou' and w==20:
        print(' avant',T.trou_en(gs,'NE',8,7)); verser((8,7),1); print(' après une pelletée',T.trou_en(gs,'NE',8,7),TT.tas_en(gs,'NE',8,7),e.altitude.at_plot(8,7))
    s.cmd_step_week({})
    for p,h in H.items(): h.append(e.eau_surface.at_plot(*p))
print(g,cas,'| semaines en eau sur',n,{p:sum(x>SEUIL_FLAQUE for x in H[p]) for p in voir},'lame moy.',{p:round(sum(H[p])/n,2) for p in voir},
 '| fond : parcelles×sem',sum(x>SEUIL_FLAQUE for p in MARE_FOND for x in H[p]),'lame totale',round(sum(x for p in MARE_FOND for x in H[p])/n,1),'marais',sum(e.est_marais(*p) for p in MARE_FOND),'altitudes',[round(e.altitude.at_plot(*p),1) for p in voir])
