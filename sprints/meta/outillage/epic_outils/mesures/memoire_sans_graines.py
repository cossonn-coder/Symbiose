# mémoire avec / sans les conflits résolus ; argv : purge(0/1) ans automate(0/1)
import sys,gc,hashlib,json,time
sys.path.insert(0,'.')
from tools.simserver.server import SimServer
from plants.base import PlantInstance
purge,ans,auto=sys.argv[1]=='1',int(sys.argv[2]),sys.argv[3]=='1'
srv=SimServer(); srv.cmd_init({"config":"full","seed":42})
if auto: srv.cmd_automate({"op":"on"})
rss=lambda:int(next(l for l in open('/proc/self/status') if l.startswith('VmRSS')).split()[1])/1024
t=time.time()
for s in range(1,52*ans+1):
    srv.cmd_step_week({})
    gs=srv.engine.game_state
    if purge:
        for ti in gs['tiles']: ti.conflicts[:]=[c for c in ti.conflicts if not c.resolved]
    if s%52==0:
        gs["player_seed_bank"].lots.clear()
        gc.collect()
        viv=sum(len(ti.plants) for ti in gs['tiles']); tot=sum(isinstance(o,PlantInstance) for o in gc.get_objects())
        h=hashlib.sha1(repr([(p.plant_class.__name__,round(p.x_cm,3),p.current_stage) for ti in gs['tiles'] for p in ti.plants]).encode()).hexdigest()[:8]
        print(f"an {s//52} rss {rss():.1f} blocs {sys.getallocatedblocks()} plantes {viv} en memoire {tot} conflits {sum(len(ti.conflicts) for ti in gs['tiles'])} empreinte {h} {time.time()-t:.0f}s",flush=True)
