import sys,collections
sys.path.insert(0,'/home/nico/Nextcloud/projects/symbiose/data/code'); sys.dont_write_bytecode=True
g=int(sys.argv[1])
from tools.simserver.server import SimServer
from sim.evenements import evenements
from sim.reproduction import recrue_par_fruits
s=SimServer(); s.cmd_init({"config":"full","seed":g}); e=s.engine
print(g,'fruitiers',sorted({p.name for t in e.game_state['tiles'] for p in t.plants if recrue_par_fruits(p.plant_class)}))
o=e.tick_semaine; C=collections.Counter(); an=collections.defaultdict(set); k=[0]
def tick(*a,**kw):
    log=o(*a,**kw); k[0]+=1
    for l in log:
        if 'semé par' in l:
            C[l.strip().split('@')[0][:70]]+=1; an[l.strip().split('@')[0][:70]].add(k[0]//52)
            if C['ex']<4 and 'spontan' in l: C['ex']+=1; print(l)
    return log
e.tick_semaine=tick
for i in range(104): s.cmd_step_week({})
for a,b in sorted(C.items()): print(a,b,sorted(an[a]))
