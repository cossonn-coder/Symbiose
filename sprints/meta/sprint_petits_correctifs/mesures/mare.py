# La mare d'ouverture remplit-elle les trous creusés sur sa berge ? Et que devient son eau ?
# python3 mare.py graine cas [années] [glisse]
#   cas    : temoin | un (berge ouest) | quatre (un trou par côté) | tout (les 16 berges)
#            | proche (une file de trois trous vers l'est) | anneau (les 16 berges, jusqu'au fond)
#   glisse : cm par semaine mouillée ; 0 = sans effondrement
# ~2 minutes pour 2 ans : un cas et une graine par processus, en parallèle.
import sys
sys.path.insert(0,'/home/nico/Nextcloud/projects/symbiose/data/code'); sys.dont_write_bytecode=True
from tools.simserver.server import SimServer
from sim import trous as T
from sim.coup_de_beche import refus_de_creuser, deplacer_terre, _place_du_tas
from sim.mare_initiale import MARE_FOND, MARE_BERGE
from fields.ecofields.constants import SEUIL_FLAQUE
g,cas=int(sys.argv[1]),sys.argv[2]
ans=int(sys.argv[3]) if len(sys.argv)>3 else 2
if len(sys.argv)>4: T.GLISSE_CM=float(sys.argv[4]) or 1e-9
s=SimServer(); s.cmd_init({"config":"full","seed":g}); gs=s.engine.game_state
t=next(t for t in gs['tiles'] if t.tile_id=='NE'); e=gs['eco']['NE']
P={'temoin':[],'un':[(8,3)],'quatre':[(6,5),(8,3),(8,7),(10,5)],'tout':MARE_BERGE,'proche':[(8,7),(8,8),(8,8),(8,8),(8,9),(8,9),(8,9)],'anneau':MARE_BERGE*4}[cas]
total=e.altitude.total(); dans_mare=0
for p in P:
    refus=refus_de_creuser(gs,t,e,*p)
    if refus:
        if 'plus bas' not in refus: print(g,cas,p,'refus',refus)
        continue
    dans_mare+=_place_du_tas(gs,t,e,*p) in MARE_FOND
    deplacer_terre(gs,t,e,*p)
voir=list(dict.fromkeys(P)) or [(6,5),(8,3),(8,7),(10,5)]
H={p:[] for p in set(voir)|set(MARE_FOND)}; vol=[]; fonds=[]
for w in range(ans*52):
    s.cmd_step_week({})
    for p,h in H.items(): h.append(e.eau_surface.at_plot(*p))
    vol.append(sum(e.eau_surface.at_plot(*p) for p in MARE_FOND))
    fonds.append(sum(H[p][-1]>SEUIL_FLAQUE for p in MARE_FOND))
an=lambda p:[sum(x>SEUIL_FLAQUE for x in H[p][52*a:52*a+52]) for a in range(ans)]
print(g,cas,'glisse',T.GLISSE_CM,'tas dans la mare',dans_mare,'ecart de terre',round(abs(e.altitude.total()-total),6))
for p in voir:
    x=T.trou_en(gs,'NE',*p); pre=next((i+1 for i,v in enumerate(H[p]) if v>SEUIL_FLAQUE),None)
    print('  trou' if P else '  berge',p,'en eau/an',an(p),'première semaine',pre,'lame moy.',round(sum(H[p])/len(H[p]),2),'altitude',round(e.altitude.at_plot(*p),1),'registre',x)
print('  fond en eau/an',{p:an(p) for p in MARE_FOND})
print('  fond : lame totale moyenne par an',[round(sum(vol[52*a:52*a+52])/52,2) for a in range(ans)],'semaines à moins de 9 parcelles en eau',sum(f<9 for f in fonds),'aucune en eau',sum(f==0 for f in fonds),'altitudes',[round(e.altitude.at_plot(*p),1) for p in MARE_FOND])
