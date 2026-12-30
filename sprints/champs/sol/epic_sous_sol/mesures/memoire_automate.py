# Taille du journal de l'automate et mémoire du serveur, fin de chaque année.
import sys,gc,json,pickle,time
sys.path.insert(0,'.')
import tools.simserver.commands as C
from tools.simserver.server import *  # noqa
from tools.jardinier_auto import trace
from tools.simserver.server import SimServer
AUTO=sys.argv[1]=='1'
srv=SimServer(); print(str(srv.cmd_init({"config":"full","seed":42}))[:80],flush=True)
if AUTO: print(srv.cmd_automate({"op":"on"}),flush=True)
def taille(v):
    try: return round(len(pickle.dumps(v,-1))/1e6,2)
    except Exception: return -1
def courant():
    return int(next(l for l in open('/proc/self/status') if l.startswith('VmRSS')).split()[1])/1024
t=time.time()
for s in range(1,157):
    srv.cmd_step_week({})
    if s%52==0:
        gc.collect(); gs=srv.engine.game_state; j=trace.journal(gs)
        tailles=sorted(((taille(v),k) for k,v in gs.items() if k not in('tiles','eco')),reverse=True)[:5]
        print(s//52,'an',f'{courant():.0f} Mo',len(j),'entrées automate',f'{len(pickle.dumps(j,-1))/1e6:.2f} Mo',tailles,f'{time.time()-t:.0f}s',flush=True)
