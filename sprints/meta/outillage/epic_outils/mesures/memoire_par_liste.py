# Ce qui grossit dans le moteur, année par année : part du RSS, blocs Python, taille de chaque clé, types d'objets.
import sys,gc,pickle,collections
sys.path.insert(0,'.')
from tools.simserver.server import SimServer
AUTO=sys.argv[1]=='1'; ANS=int(sys.argv[2])
srv=SimServer(); srv.cmd_init({"config":"full","seed":42})
if AUTO: srv.cmd_automate({"op":"on"})
def rss(): return int(next(l for l in open('/proc/self/status') if l.startswith('VmRSS')).split()[1])/1024
def t(v):
    try: return len(pickle.dumps(v,-1))/1e6
    except Exception: return -1
prec={}
for s in range(1,52*ANS+1):
    srv.cmd_step_week({})
    if s%52==0:
        gc.collect(); gs=srv.engine.game_state
        d={}
        for k,v in gs.items(): d['gs.'+k]=t(v)
        for o,n in ((srv,'srv'),(srv.engine,'eng')):
            for k,v in vars(o).items():
                if k not in('engine','game_state'): d[n+'.'+k]=t(v)
        pl=[p for ti in gs['tiles'] for p in getattr(ti,'plants',[])]
        ty=collections.Counter(type(x).__name__ for x in gc.get_objects())
        print(f"AN {s//52} rss {rss():.0f} blocs {sys.getallocatedblocks()} plantes {len(pl)}",flush=True)
        print('  ',[(k,round(v,2),round(v-prec.get(k,0),2)) for k,v in sorted(d.items(),key=lambda x:-abs(x[1]))[:12]],flush=True)
        print('  ',ty.most_common(8),flush=True)
        print('   non picklables',[k for k,v in d.items() if v<0],flush=True)
        prec=d
