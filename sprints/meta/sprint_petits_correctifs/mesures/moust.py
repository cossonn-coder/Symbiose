import sys,pickle,os
sys.path.insert(0,'/home/nico/Nextcloud/projects/symbiose/data/code')
sys.dont_write_bytecode=True
graine,var,N=int(sys.argv[1]),sys.argv[2],int(sys.argv[3])
import fields.population.resources as R
if var in 'BCD':
    R.MOUSTIQUE_MARAIS_W=0.0
    def hab(eco,tile,plants):
        s=eco.eau_surface
        return [[R._clamp01(R.MARE_HABITAT_W*min(1.0,l/R.EAU_SURFACE_REF)) for l in rg] for rg in s.data]
    from fields.population.registry import TrophicSpec
    ini=TrophicSpec.__init__; n=[0]
    def init(self,*a,**k):
        if k.get('name') in(('moustique','libellule') if var=='B' else ('moustique',)): k['habitat_fn']=hab; n[0]+=1
        ini(self,*a,**k)
    TrophicSpec.__init__=init
if var=='D':   # C + tourbe lente (montée 0,015, descente 0,03)
    from fields.ecofields import marais as M
    def tick(self):
        mem,etat=self.marais_memory,self.marais_etat
        for r in range(self.rows):
            for c in range(self.cols):
                eau=self.eau_surface.data[r][c]>M.SEUIL_FLAQUE; cur=mem.data[r][c]
                if eau or cur!=0.0:
                    mem.set(r,c,cur+((1.0 if eau else 0.0)-cur)*(.015 if eau else .03)); cur=mem.data[r][c]
                if cur>=M.MARAIS_ON: etat[r][c]=True
                elif cur<M.MARAIS_OFF: etat[r][c]=False
    M.MaraisMixin.tick_marais=tick
from tools.simserver.server import SimServer
from fields.population.perception import SEUIL_PRESENCE
s=SimServer()
r=s.cmd_init({"config":"full","seed":graine})
gs=s.engine.game_state
out=[]
for k in range(N):
    s.cmd_step_week({})
    sem={}
    ecos=gs['eco']
    for t in gs['tiles']:
        e=(ecos[t.tile_id] if ecos is not None else t.eco)
        sem[t.tile_id]=([list(x) for x in e.eau_surface.data],[list(x) for x in e.marais_memory.data],[[d>=SEUIL_PRESENCE for d in x] for x in e.populations['moustique'].data],[[d>=SEUIL_PRESENCE for d in x] for x in e.populations['libellule'].data])
    out.append(((gs.get('week') or gs.get('semaine')),sem))
    if k==1: print(out[-1][0],flush=True)
if var in 'BCD': print('specs',n)
nom={t.tile_id:(getattr(t,'name',None),str(getattr(t,'soil_type',''))) for t in gs['tiles']}
droz=[(t.tile_id,p.position,p.name) for t in gs['tiles'] for p in t.plants if p.name in('Rossolis','Sphaigne') and p.is_alive]
pickle.dump((nom,out,droz),open(f"{os.path.dirname(__file__)}/m_{graine}_{var}.pkl",'wb'))
