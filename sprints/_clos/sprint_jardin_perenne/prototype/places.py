import sys; sys.path.insert(0,'.')
from tools.simserver.server import SimServer
s=SimServer(); s.cmd_init({"config":"full","seed":42})
for _ in range(5): s.cmd_step_week({})
g=s.engine.game_state
for tid,want in(("N",(.3,.6)),("SO",(.55,1)),("SE",(.8,1)),("O",(.3,.6))):
    t=next(t for t in g["tiles"] if t.tile_id==tid); e=g["eco"][tid]; occ=set()
    for p in t.plants: occ.update(p.root_plots)
    l=[(r,c,round(e.lumiere.at_plot(r,c),2),round(e.humidite.at_plot(r,c),1)) for r in range(e.rows) for c in range(e.cols) if t.is_valid_plot(r,c) and (r,c) not in occ and want[0]<=e.lumiere.at_plot(r,c)<=want[1]]
    print(tid,(e.rows,e.cols),len(l),l[::max(1,len(l)//14)])
