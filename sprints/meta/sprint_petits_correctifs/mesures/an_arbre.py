# Les 13 jeunes arbres commandés au magazine (vrai pont), repiqués à 2 m les uns des autres et
# de tout ligneux, places les plus claires d'abord : combien vivent un an ? (tronçon 03)
# Usage : python3 an_arbre.py <graine> <volume du pot, L> <semaine de commande> <arrosage d'été 0/1> [détail]
import sys
sys.path.insert(0,'/home/nico/Nextcloud/projects/symbiose/data/code'); sys.dont_write_bytecode=True
from tools.simserver.server import SimServer
from sim import jeune_arbre as JA
from sim.actions import repiquer
from fields.sous_sol import verser, DOSE_MM
from calendrier import wiy_de
g,vol,sem,eau=int(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
det=len(sys.argv)>5
JA.VOLUME_POT_L=vol
s=SimServer(); s.cmd_init({"config":"full","seed":g,"vigueur_infinie":True}); gs=s.engine.game_state
pl=gs['current_player']
def pas(): return s.cmd_step_week({})
ref={}
while gs['week']<sem:
    pas()
    if gs['week']==min(sem,20): ref={t.tile_id:{(r,c):gs['eco'][t.tile_id].lumiere.at_plot(r,c) for r in range(gs['eco'][t.tile_id].rows) for c in range(gs['eco'][t.tile_id].cols)} for t in gs['tiles']}
for k in JA.PERENNIAL_CATALOGUE: assert s.cmd_commander_objet({"objet":k})["result"]["applied"]
pas(); s.cmd_prendre_colis({})
pots=[c for c in gs['containers'] if c.container_id.startswith('jeune_')]
pris=[]; suivi=[]
L=gs['tiles']
for ctn in sorted(pots,key=lambda c:c.container_id.split('_')[1] not in('aulne','saule')):
    k=ctn.container_id.split('_')[1]; best=None
    for t in L:
        e=gs['eco'][t.tile_id]
        if k in('aulne','saule') and t.soil_type=='sable': continue
        for r in range(1,e.rows-1):
            for c in range(1,e.cols-1):
                if not t.is_valid_plot(r,c) or (r,c) in t.plots_couverts: continue
                if any((r,c)==(a,b) for a,b,_ in e.sources or ()): continue
                X,Y=t.origin_x_cm+c*50+25,t.origin_y_cm+r*50+25
                if any((X-a)**2+(Y-b)**2<200**2 for a,b in pris): continue
                if any(p.is_alive and (p.position==(r,c) or getattr(p.plant_class,'ligneux',False) and (p.x_cm-c*50-25)**2+(p.y_cm-r*50-25)**2<200**2) for p in t.plants): continue
                l=ref[t.tile_id][(r,c)] if ref else e.lumiere.at_plot(r,c)
                if best is None or l>best[0]: best=(l,t,r,c,X,Y)
    if best is None: print('pas de place',k); continue
    l,t,r,c,X,Y=best; p=ctn.plants[0]; pris.append((X,Y)); sr=ctn.serrage(p)
    cause=repiquer(gs,pl,ctn,t,r,c); suivi.append((k,p,t,r,c,round(l,2),cause,[]))
w0=gs['week']
mort={}
for w in range(52):
    if eau and 14<=wiy_de(gs['week'])<=26:
        for k,p,t,r,c,*_ in suivi: verser(gs['eco'][t.tile_id],r,c,DOSE_MM)
    rep=pas()
    for k,p,t,r,c,l,ca,h in suivi:
        if k in mort: continue
        e=gs['eco'][t.tile_id]
        h.append((wiy_de(gs['week']-1),round(e.humidite.at_plot(r,c),2),round(e.lumiere.at_plot(r,c),2),round(p.bilan_net,2),round(p.reserves,2),round(p.feuillage,2),p.limitant,round(p.racines_coupees,2),round(p.embolie,2)))
        if not p.is_alive:
            mort[k]=wiy_de(gs['week']-1); 
            lg=[x for x in rep.get('log',[]) if '💀' in x or 'mort' in x.lower()]
            print(' MORT',g,k,t.tile_id,(r,c),'sem',mort[k],[x.strip() for x in lg if p.name in x][:3])
            if det:
                for x in h[-16:]: print('    ',x)
print(f'== graine {g} vol {vol} sem {sem} eau {eau}: vivants {len(suivi)-len(mort)}/{len(suivi)} morts {mort}', [(k,t.tile_id,t.soil_type,l,ca,round(p.vitalite,2)) for k,p,t,r,c,l,ca,h in suivi])
