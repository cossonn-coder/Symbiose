# qui alloue ce qui reste entre l'an 5 et l'an 8, conflits réglés et graines retirés
import sys,gc,tracemalloc
sys.path.insert(0,'.')
from tools.simserver.server import SimServer
tracemalloc.start(8)
srv=SimServer(); srv.cmd_init({"config":"full","seed":42})
for s in range(1,52*8+1):
    srv.cmd_step_week({}); gs=srv.engine.game_state
    for ti in gs['tiles']: ti.conflicts[:]=[c for c in ti.conflicts if not c.resolved]
    if s%52==0: gs["player_seed_bank"].lots.clear()
    if s==260: gc.collect(); a=tracemalloc.take_snapshot()
gc.collect(); b=tracemalloc.take_snapshot()
d=b.compare_to(a,'lineno'); print("total Mo",sum(x.size_diff for x in d)/1e6)
for x in d[:25]: print(round(x.size_diff/1e6,2),x.count_diff,x.traceback[0])
print('--- piles')
for x in b.compare_to(a,'traceback')[:6]: print(round(x.size_diff/1e6,2)); print('\n'.join(x.traceback.format()))
