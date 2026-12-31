import sys
sys.dont_write_bytecode=True
sys.path.insert(0,'/home/nico/.claude/jobs/9dfc5ce3/tmp/dec46/copie/data/code')
from tools.simserver import SimServer
sys.path[1:1]=['/home/nico/Nextcloud/projects/symbiose/sprints/champs/sol/epic_sous_sol/verif','/home/nico/Nextcloud/projects/symbiose/tools/verif']
from commun import signes
W=int(sys.argv[1]); g=int(sys.argv[2])
s=SimServer(); r=s.cmd_init({"config":"moutarde_ble","seed":g,"vigueur_infinie":True})
gs=s.engine.game_state
for _ in range(W): sn=s.cmd_step_week({})["snapshot"]
for p in sn["plants"]:
    if not p["dead"]: s.cmd_action({"verb":"deraciner","target":{"tile":p["tile"],"r":int(p["y_cm"]//50),"c":int(p["x_cm"]//50)}})
moy=lambda t:sum(map(sum,(gs["eco"][t].get_field("reseau_racines").data)))/49 if 0 else None
res={}
ok=0
for t in gs["tiles"]:
    eco=gs["eco"][t.tile_id]
    res[t.tile_id]=round(sum(eco.reseau_au_plot(a,b,"racines") for a in range(eco.rows) for b in range(eco.cols))/(eco.rows*eco.cols),2)
    for a in(1,3,5):
        for b in(1,3,5):
            x=s.cmd_action({"verb":"planter","target":{"tile":t.tile_id,"r":a,"c":b,"x_cm":b*50+25,"y_cm":a*50+25},"species":"plantain","params":{"species":"plantain"}}); ok+=bool(x.get("ok"))
            if not x.get("ok") and a==b==1: print(str(x)[:200])
L=[]
for k in range(1,27):
    sn=s.cmd_step_week({})["snapshot"]; c={"MOUTARDE":0,"BLE":0}
    for p in sn["plants"]:
        if not p["dead"]:
            c[p["tile"]]+= signes(p).__contains__("pourpre")
    L.append(f'{c["MOUTARDE"]}/{c["BLE"]}')
print('plantés après',W,'graine',g,'ok',ok,'réseau',res,'pourpres moutarde/blé, semaines 4 à 26:',' '.join(L[3:]))
