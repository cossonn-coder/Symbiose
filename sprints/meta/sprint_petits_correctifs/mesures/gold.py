import sys
sys.path.insert(0,'/home/nico/Nextcloud/projects/symbiose/data/code'); sys.dont_write_bytecode=True
var=sys.argv[1]
import fields.population.resources as R
from fields.ecofields import marais as M
from fields.population.registry import TrophicSpec
mx=[0.,0.]
if 'm' in var:
    R.MOUSTIQUE_MARAIS_W=0.0
    def hab(eco,tile,plants):
        return [[R._clamp01(R.MARE_HABITAT_W*min(1.0,l/R.EAU_SURFACE_REF)) for l in rg] for rg in eco.eau_surface.data]
    ini=TrophicSpec.__init__
    def init(self,*a,**k):
        if k.get('name') in('moustique','libellule'): k['habitat_fn']=hab
        ini(self,*a,**k)
    TrophicSpec.__init__=init
UP,DN=(.015,.03) if 't' in var else (.05,.05)
def tick(self):
    mem,etat=self.marais_memory,self.marais_etat
    for r in range(self.rows):
        for c in range(self.cols):
            eau=self.eau_surface.data[r][c]>M.SEUIL_FLAQUE
            cur=mem.data[r][c]
            if eau or cur!=0.0:
                cur=cur+((1.0 if eau else 0.0)-cur)*(UP if eau else DN)
                mem.set(r,c,cur); cur=mem.data[r][c]
            mx[0]=max(mx[0],cur); mx[1]+=eau
            if cur>=M.MARAIS_ON: etat[r][c]=True
            elif cur<M.MARAIS_OFF: etat[r][c]=False
M.MaraisMixin.tick_marais=tick
from tests import test_golden as G
print(var,G.compute_hash()[:12],'mémoire max',round(mx[0],3),'parcelles×sem en eau',mx[1])
