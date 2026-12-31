import sys,collections
sys.path.insert(0,'/home/nico/Nextcloud/projects/symbiose/data/code'); sys.dont_write_bytecode=True
from tools.simserver.server import SimServer
g=int(sys.argv[1]); F={'fraisier','framboisier','pommier','cerisier','noyer','chene','hetre','noisetier'}
s=SimServer(); s.cmd_init({"config":"full","seed":g}); gs=s.engine.game_state; b=gs['player_seed_bank']
C=collections.Counter(); o=b.add
def add(x,*a,**k):
    if x.genes: C[x.species]+=1
    return o(x,*a,**k)
b.add=add
for i in range(104): s.cmd_step_week({})
print(g,'graines récoltées portant des gènes, 104 sem :',{k:C[k] for k in sorted(F)},'autres',sum(v for k,v in C.items() if k not in F))
